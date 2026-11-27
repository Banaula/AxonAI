import logging
from typing import Dict, Any, List, Set
from collections import defaultdict, deque
from langgraph.graph import StateGraph, END

from app.core.database import SessionLocal
from app.models.syllabus import Topic, Question, Subject
from app.models.tracking import Assessment, Attempt, LearningSchedule
from app.agents.state import AgentState
from app.agents.planner.resources import (
    resolve_topic_video_resource,
    resolve_topic_pdf_resource,
    resolve_tutor_chat_resource,
    resolve_practice_resource
)

logger = logging.getLogger("axonai.planner")

def evaluate_diagnostic_node(state: AgentState) -> Dict[str, Any]:
    """
    Evaluates student attempts on diagnostic test:
    - Calculates accuracy per topic
    - Flags topics with accuracy < 70% as weak
    """
    attempt_history = state.get("attempt_history", [])
    topic_stats: Dict[int, Dict[str, int]] = defaultdict(lambda: {"correct": 0, "total": 0})

    for attempt in attempt_history:
        topic_id = attempt.get("topic_id")
        is_correct = attempt.get("is_correct", False)
        if topic_id:
            topic_stats[topic_id]["total"] += 1
            if is_correct:
                topic_stats[topic_id]["correct"] += 1

    diagnostic_scores: Dict[int, float] = {}
    weak_topic_ids: List[int] = []

    for t_id, stat in topic_stats.items():
        total = stat["total"]
        correct = stat["correct"]
        acc = (correct / total) if total > 0 else 0.0
        diagnostic_scores[t_id] = acc
        if acc < 0.70:
            weak_topic_ids.append(t_id)

    logger.info(f"[Planner] Diagnostic Evaluated: {len(topic_stats)} topics tested. Weak topics: {weak_topic_ids}")
    return {
        "diagnostic_scores": diagnostic_scores,
        "weak_topic_ids": weak_topic_ids
    }

def topological_sort_prerequisites(topics: List[Topic]) -> List[Topic]:
    """
    Sorts topics respecting prerequisite order (DAG).
    If Topic A is a prerequisite for Topic B, Topic A appears strictly before Topic B.
    """
    topic_by_id = {t.id: t for t in topics}
    in_degree = {t.id: 0 for t in topics}
    graph = defaultdict(list)

    for t in topics:
        if t.prerequisite_topic_id and t.prerequisite_topic_id in topic_by_id:
            graph[t.prerequisite_topic_id].append(t.id)
            in_degree[t.id] += 1

    # Kahn's algorithm
    queue = deque([t.id for t in topics if in_degree[t.id] == 0])
    # Fallback secondary sort by original order_index
    sorted_ids = []

    while queue:
        curr = queue.popleft()
        sorted_ids.append(curr)
        for neighbor in graph[curr]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    # In case of any disconnected or cyclic anomaly, append remaining
    for t in topics:
        if t.id not in sorted_ids:
            sorted_ids.append(t.id)

    return [topic_by_id[tid] for tid in sorted_ids]

def build_schedule_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates personalized learning schedule:
    - Follows prerequisite order
    - Assigns multi-resource loop for weak topics (video -> pdf -> tutor_chat -> practice)
    - Assigns accelerated review for strong topics (pdf -> practice)
    """
    subject_id = state.get("subject_id")
    student_id = state.get("student_id")
    weak_ids = set(state.get("weak_topic_ids", []))

    db = SessionLocal()
    try:
        # Fetch all topics for subject
        topics = db.query(Topic).filter(Topic.subject_id == subject_id).all()
        if not topics:
            return {"learning_schedule": []}

        # Topologically sort topics by prerequisites
        ordered_topics = topological_sort_prerequisites(topics)

        schedule_items = []
        seq = 1

        for topic in ordered_topics:
            is_weak = topic.id in weak_ids

            if is_weak:
                # Full 4-step adaptive learning loop for weak topics
                # 1. Video
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "video",
                    "resource_ref": resolve_topic_video_resource(topic.name),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1

                # 2. PDF / Notes
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "pdf",
                    "resource_ref": resolve_topic_pdf_resource(topic.name, topic.id),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1

                # 3. Tutor Chat
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "tutor_chat",
                    "resource_ref": resolve_tutor_chat_resource(topic.id),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1

                # 4. Practice Questions
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "practice",
                    "resource_ref": resolve_practice_resource(topic.id),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1
            else:
                # Accelerated reinforcement for strong topics
                # 1. Quick PDF refresher
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "pdf",
                    "resource_ref": resolve_topic_pdf_resource(topic.name, topic.id),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1

                # 2. Practice questions
                schedule_items.append({
                    "student_id": student_id,
                    "topic_id": topic.id,
                    "topic_name": topic.name,
                    "resource_type": "practice",
                    "resource_ref": resolve_practice_resource(topic.id),
                    "status": "pending",
                    "sequence_order": seq
                })
                seq += 1

        logger.info(f"[Planner] Generated {len(schedule_items)} schedule items across {len(ordered_topics)} topics.")
        return {"learning_schedule": schedule_items}
    finally:
        db.close()

def persist_schedule_node(state: AgentState) -> Dict[str, Any]:
    """Persists the generated schedule to the PostgreSQL learning_schedule table."""
    schedule_items = state.get("learning_schedule", [])
    student_id = state.get("student_id")
    subject_id = state.get("subject_id")

    if not schedule_items or not student_id:
        return {}

    db = SessionLocal()
    try:
        # Delete previous pending schedule items for these topics
        topic_ids = [item["topic_id"] for item in schedule_items]
        db.query(LearningSchedule).filter(
            LearningSchedule.student_id == student_id,
            LearningSchedule.topic_id.in_(topic_ids),
            LearningSchedule.status == "pending"
        ).delete(synchronize_session=False)

        # Insert new schedule items
        for item in schedule_items:
            entry = LearningSchedule(
                student_id=student_id,
                topic_id=item["topic_id"],
                resource_type=item["resource_type"],
                resource_ref=item["resource_ref"],
                status=item["status"],
                sequence_order=item["sequence_order"]
            )
            db.add(entry)

        db.commit()
        logger.info(f"[Planner] Persisted {len(schedule_items)} schedule entries to PostgreSQL.")
    finally:
        db.close()

    return {}

# Build Planner LangGraph StateGraph
planner_builder = StateGraph(AgentState)

planner_builder.add_node("evaluate_diagnostic", evaluate_diagnostic_node)
planner_builder.add_node("build_schedule", build_schedule_node)
planner_builder.add_node("persist_schedule", persist_schedule_node)

planner_builder.set_entry_point("evaluate_diagnostic")
planner_builder.add_edge("evaluate_diagnostic", "build_schedule")
planner_builder.add_edge("build_schedule", "persist_schedule")
planner_builder.add_edge("persist_schedule", END)

planner_graph = planner_builder.compile()

def run_planner_agent(student_id: int, subject_id: int, attempt_history: List[Dict[str, Any]]) -> AgentState:
    """Invokes Planner Agent graph to generate student learning schedule."""
    initial_state: AgentState = {
        "student_id": student_id,
        "subject_id": subject_id,
        "attempt_history": attempt_history,
        "diagnostic_scores": {},
        "weak_topic_ids": [],
        "learning_schedule": []
    }
    return planner_graph.invoke(initial_state)
