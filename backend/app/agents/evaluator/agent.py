import logging
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END

from app.core.database import SessionLocal
from app.models.tracking import MasteryRecord
from app.agents.state import AgentState
from app.agents.evaluator.formula import calculate_weighted_score, compute_updated_mastery
from app.agents.memory.agent import memory_writer_node

logger = logging.getLogger("axonai.evaluator")

def evaluate_post_module_node(state: AgentState) -> Dict[str, Any]:
    """
    Evaluator Agent Node:
    - Analyzes student post-module assessment attempts
    - Weights score by question difficulty (easy: 1.0, medium: 1.5, hard: 2.0)
    - Updates mastery score using exponential moving average
    """
    student_id = state.get("student_id")
    topic_id = state.get("topic_id")
    attempts = state.get("attempt_history", [])

    weighted_score, correct_count, mistakes = calculate_weighted_score(attempts)

    db = SessionLocal()
    prev_mastery = 0.0
    try:
        record = db.query(MasteryRecord).filter(
            MasteryRecord.student_id == student_id,
            MasteryRecord.topic_id == topic_id
        ).first()
        if record:
            prev_mastery = record.mastery_score
    finally:
        db.close()

    new_mastery = compute_updated_mastery(
        previous_mastery=prev_mastery,
        raw_weighted_score=weighted_score
    )

    logger.info(
        f"[Evaluator] Topic {topic_id} Evaluation: Weighted Score={weighted_score:.4f}, "
        f"Prev Mastery={prev_mastery:.4f} -> New Mastery={new_mastery:.4f} (Mistakes: {mistakes})"
    )

    return {
        "evaluation_score": weighted_score,
        "mastery_records": {
            "new_mastery_score": new_mastery,
            "new_mistakes": mistakes,
            "weighted_score": weighted_score
        }
    }

# Build LangGraph orchestrator subgraph for Evaluator -> Memory
evaluator_builder = StateGraph(AgentState)

evaluator_builder.add_node("evaluate", evaluate_post_module_node)
evaluator_builder.add_node("memory_writer", memory_writer_node)

evaluator_builder.set_entry_point("evaluate")
evaluator_builder.add_edge("evaluate", "memory_writer")
evaluator_builder.add_edge("memory_writer", END)

evaluator_graph = evaluator_builder.compile()

def run_evaluator_agent(student_id: int, topic_id: int, attempts: List[Dict[str, Any]]) -> AgentState:
    """Invokes the Evaluator -> Memory LangGraph workflow."""
    initial_state: AgentState = {
        "student_id": student_id,
        "topic_id": topic_id,
        "attempt_history": attempts,
        "mastery_records": {}
    }
    return evaluator_graph.invoke(initial_state)
