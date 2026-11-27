import logging
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END

from app.core.database import SessionLocal
from app.models.tracking import MasteryRecord, Assessment, Attempt
from app.models.syllabus import Topic, Subject, Question
from app.agents.state import AgentState
from app.agents.wellbeing.rules import WellbeingRuleEngine

logger = logging.getLogger("axonai.wellbeing")

class WellbeingService:
    @staticmethod
    def inspect_student_wellbeing(student_id: int, subject_id: int = 1) -> Dict[str, Any]:
        """
        Runs the deterministic rule engine over the student's historical state in PostgreSQL.
        Returns triggered alerts, fatigue status, load recommendation, and hint-eligible questions.
        """
        db = SessionLocal()
        try:
            alerts: List[Dict[str, Any]] = []
            signals: List[str] = []
            adaptive_actions: List[str] = []

            # 1. Evaluate Rule 1: Topic-level struggle detection
            records = db.query(MasteryRecord).filter(
                MasteryRecord.student_id == student_id
            ).all()

            topic_ids = [record.topic_id for record in records]
            topic_names = {
                topic.id: topic.name
                for topic in db.query(Topic.id, Topic.name).filter(
                    Topic.id.in_(topic_ids)
                ).all()
            } if topic_ids else {}

            for r in records:
                topic_name = topic_names.get(r.topic_id, f"Topic {r.topic_id}")
                alert = WellbeingRuleEngine.evaluate_topic_struggle(
                    topic_id=r.topic_id,
                    topic_name=topic_name,
                    attempt_count=r.attempt_count,
                    mistake_count=r.mistake_count,
                    current_mastery=r.mastery_score
                )
                if alert:
                    alerts.append(alert)
                    signals.append(f"STRUGGLE_TOPIC_{r.topic_id}")
                    adaptive_actions.append(f"Switch resource for '{topic_name}'")

            # 2. Evaluate Rule 2: Subject-level accuracy & daily load
            subject = db.query(Subject).filter(Subject.id == subject_id).first()
            subject_name = subject.name if subject else "Computer Science"

            # Compute average mastery across attempted topics
            if records:
                avg_mastery = sum(r.mastery_score for r in records) / len(records)
                subject_alert = WellbeingRuleEngine.evaluate_subject_pace(
                    subject_id=subject_id,
                    subject_name=subject_name,
                    average_accuracy=avg_mastery,
                    total_topics_attempted=len(records)
                )
                if subject_alert:
                    alerts.append(subject_alert)
                    signals.append("LOW_SUBJECT_ACCURACY")
                    adaptive_actions.append("Reduce daily topic load to 1 topic/day")

            # 3. Evaluate Rule 4: Recent session fatigue / consecutive errors
            recent_attempts = db.query(Attempt).join(Assessment).filter(
                Assessment.student_id == student_id
            ).order_by(Attempt.id.desc()).limit(10).all()

            consecutive_errors = 0
            for att in recent_attempts:
                if not att.is_correct:
                    consecutive_errors += 1
                else:
                    break

            fatigue_alert = WellbeingRuleEngine.evaluate_session_fatigue(consecutive_errors)
            if fatigue_alert:
                alerts.append(fatigue_alert)
                signals.append("FATIGUE_BREAK_RECOMMENDED")
                adaptive_actions.append("Take a 10-minute break")

            daily_load_recommended = 1 if "LOW_SUBJECT_ACCURACY" in signals else 3

            status_summary = {
                "student_id": student_id,
                "is_healthy": len(alerts) == 0,
                "active_alerts_count": len(alerts),
                "alerts": alerts,
                "signals": signals,
                "adaptive_actions": adaptive_actions,
                "recommended_daily_topics": daily_load_recommended,
                "consecutive_recent_mistakes": consecutive_errors
            }

            logger.info(
                f"[Wellbeing Agent] Student {student_id} Status: Healthy={status_summary['is_healthy']}, "
                f"Alerts={len(alerts)}, DailyLoad={daily_load_recommended} topics/day"
            )
            return status_summary
        finally:
            db.close()

    @staticmethod
    def get_question_hint(student_id: int, question_id: int) -> Dict[str, Any]:
        """
        Rule 3: If student has failed the same question >= 2 times, provides a pedagogical hint.
        """
        db = SessionLocal()
        try:
            q = db.query(Question).filter(Question.id == question_id).first()
            if not q:
                return {"eligible": False, "hint": "Question not found"}

            # Count incorrect attempts by this student on this question
            incorrect_count = db.query(Attempt).join(Assessment).filter(
                Assessment.student_id == student_id,
                Attempt.question_id == question_id,
                Attempt.is_correct == False
            ).count()

            eligible = WellbeingRuleEngine.evaluate_question_hint_eligibility(
                question_id=question_id,
                incorrect_attempt_count=incorrect_count
            )

            if not eligible:
                return {
                    "eligible": False,
                    "attempts_made": incorrect_count,
                    "attempts_required": 2,
                    "hint": f"Hint unlocks after 2 incorrect attempts ({incorrect_count}/2 attempted)."
                }

            # Generate pedagogical hint from question text & topic
            topic = db.query(Topic).filter(Topic.id == q.topic_id).first()
            topic_name = topic.name if topic else "this topic"

            # Formulate structured hint without giving away the full answer
            hint_text = (
                f"Pedagogical Hint for '{topic_name}': Think about the core definitions of the concepts mentioned. "
                f"Recall that in '{q.text[:80]}...', consider which option aligns with kernel architectural principles."
            )

            return {
                "eligible": True,
                "attempts_made": incorrect_count,
                "hint": hint_text
            }
        finally:
            db.close()

def wellbeing_monitor_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: monitors student state and updates wellbeing signals and adaptive actions."""
    student_id = state.get("student_id")
    subject_id = state.get("subject_id", 1)

    if not student_id:
        return {"wellbeing_signals": [], "adaptive_actions": []}

    status = WellbeingService.inspect_student_wellbeing(student_id=student_id, subject_id=subject_id)
    return {
        "wellbeing_signals": status.get("signals", []),
        "adaptive_actions": status.get("adaptive_actions", [])
    }

# Build Wellbeing LangGraph Subgraph
wellbeing_builder = StateGraph(AgentState)
wellbeing_builder.add_node("monitor", wellbeing_monitor_node)
wellbeing_builder.set_entry_point("monitor")
wellbeing_builder.add_edge("monitor", END)

wellbeing_graph = wellbeing_builder.compile()

def run_wellbeing_agent(student_id: int, subject_id: int = 1) -> AgentState:
    """Invokes Wellbeing Agent graph."""
    initial_state: AgentState = {
        "student_id": student_id,
        "subject_id": subject_id,
        "wellbeing_signals": [],
        "adaptive_actions": []
    }
    return wellbeing_graph.invoke(initial_state)
