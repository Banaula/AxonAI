import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.tracking import MasteryRecord, LearningSchedule, Assessment, Attempt
from app.models.syllabus import Topic, Subject
from app.agents.state import AgentState

logger = logging.getLogger("axonai.memory")

class MemoryService:
    """
    The Memory Agent is the ONLY agent with write access to student state in PostgreSQL:
    - Mastery levels (mastery_records)
    - Mistakes and attempt histories
    - Schedule position & completion (learning_schedule)
    - State restoration on login (resume where student left off)
    """

    @staticmethod
    def update_mastery(
        db: Session,
        student_id: int,
        topic_id: int,
        new_mastery_score: float,
        new_mistakes: int = 0
    ) -> MasteryRecord:
        record = db.query(MasteryRecord).filter(
            MasteryRecord.student_id == student_id,
            MasteryRecord.topic_id == topic_id
        ).first()

        if not record:
            record = MasteryRecord(
                student_id=student_id,
                topic_id=topic_id,
                mastery_score=new_mastery_score,
                mistake_count=new_mistakes,
                attempt_count=1
            )
            db.add(record)
        else:
            record.mastery_score = new_mastery_score
            record.mistake_count += new_mistakes
            record.attempt_count += 1
            record.last_updated = datetime.now(timezone.utc)

        db.commit()
        db.refresh(record)
        logger.info(
            f"[Memory Agent] Saved Mastery for Student {student_id}, Topic {topic_id}: "
            f"Score={record.mastery_score:.4f}, Total Mistakes={record.mistake_count}, Attempts={record.attempt_count}"
        )
        return record

    @staticmethod
    def update_schedule_status(
        db: Session,
        student_id: int,
        topic_id: int,
        resource_type: Optional[str] = None,
        new_status: str = "completed"
    ) -> int:
        query = db.query(LearningSchedule).filter(
            LearningSchedule.student_id == student_id,
            LearningSchedule.topic_id == topic_id
        )
        if resource_type:
            query = query.filter(LearningSchedule.resource_type == resource_type)

        items = query.all()
        for item in items:
            item.status = new_status
        db.commit()
        logger.info(f"[Memory Agent] Updated {len(items)} schedule items for Student {student_id}, Topic {topic_id} to '{new_status}'")
        return len(items)

    @staticmethod
    def restore_student_position(student_id: int) -> Dict[str, Any]:
        """
        Restores student's exact learning position across sessions:
        - Finds current pending schedule item ordered by sequence_order
        - Groups multi-subject study tracks (e.g. DBMS, Python, OS) so students can continue any enrolled track
        - Aggregates topic mastery levels and progress statistics
        """
        db = SessionLocal()
        try:
            # 1. Fetch learning schedule items
            schedule_items = db.query(LearningSchedule).filter(
                LearningSchedule.student_id == student_id
            ).order_by(LearningSchedule.id).all()

            total_items = len(schedule_items)
            completed_items = sum(1 for item in schedule_items if item.status == "completed")
            pending_items = [item for item in schedule_items if item.status == "pending"]

            # Batch load all topics and subjects
            all_topic_ids = list({item.topic_id for item in schedule_items})
            topics_db = db.query(Topic).filter(Topic.id.in_(all_topic_ids)).all() if all_topic_ids else []
            topic_db_map = {t.id: t for t in topics_db}

            subject_ids = list({t.subject_id for t in topics_db if t.subject_id})
            subjects_db = db.query(Subject).filter(Subject.id.in_(subject_ids)).all() if subject_ids else []
            subject_db_map = {s.id: s for s in subjects_db}

            # Build multi-subject active tracks
            subject_items_map = {}
            for item in schedule_items:
                t = topic_db_map.get(item.topic_id)
                s_id = t.subject_id if t else 1
                if s_id not in subject_items_map:
                    subject_items_map[s_id] = []
                subject_items_map[s_id].append(item)

            active_tracks = []
            for s_id, s_items in subject_items_map.items():
                subj = subject_db_map.get(s_id)
                s_name = subj.name if subj else f"Discipline {s_id}"
                s_total = len(s_items)
                s_completed = sum(1 for i in s_items if i.status == "completed")
                s_progress = round((s_completed / s_total * 100.0), 1) if s_total > 0 else 0.0
                s_pending = [i for i in s_items if i.status == "pending"]
                next_s_item = s_pending[0] if s_pending else None
                next_t = topic_db_map.get(next_s_item.topic_id) if next_s_item else None

                active_tracks.append({
                    "subject_id": s_id,
                    "subject_name": s_name,
                    "progress_percentage": s_progress,
                    "total_items": s_total,
                    "completed_items": s_completed,
                    "next_topic_name": next_t.name if next_t else ("All Milestones Completed ✓" if s_completed == s_total else "In Progress"),
                    "next_topic_id": next_s_item.topic_id if next_s_item else None,
                    "next_resource_type": next_s_item.resource_type if next_s_item else None,
                    "next_schedule_id": next_s_item.id if next_s_item else None
                })

            # Show in-progress tracks first, then completed tracks
            active_tracks.sort(key=lambda t: (t["progress_percentage"] >= 100, -t["total_items"]))

            # Next primary item where student resumes
            next_resume_item = None
            if pending_items:
                first_pending = pending_items[0]
                topic = topic_db_map.get(first_pending.topic_id)
                subj = subject_db_map.get(topic.subject_id) if topic else None
                next_resume_item = {
                    "schedule_id": first_pending.id,
                    "topic_id": first_pending.topic_id,
                    "topic_name": topic.name if topic else f"Topic {first_pending.topic_id}",
                    "subject_id": topic.subject_id if topic else None,
                    "subject_name": subj.name if subj else "General Discipline",
                    "unit": topic.unit if topic else "",
                    "resource_type": first_pending.resource_type,
                    "resource_ref": first_pending.resource_ref,
                    "sequence_order": first_pending.sequence_order
                }

            # 2. Fetch all mastery records for student
            mastery_records = db.query(MasteryRecord).filter(
                MasteryRecord.student_id == student_id
            ).all()

            topic_ids = [m.topic_id for m in mastery_records]
            topics = db.query(Topic).filter(Topic.id.in_(topic_ids)).all() if topic_ids else []
            topic_map = {t.id: t.name for t in topics}

            mastery_summary = [
                {
                    "topic_id": m.topic_id,
                    "topic_name": topic_map.get(m.topic_id, f"Topic {m.topic_id}"),
                    "mastery_score": round(m.mastery_score * 100, 1),
                    "mistake_count": m.mistake_count,
                    "attempt_count": m.attempt_count,
                    "last_updated": m.last_updated.isoformat() if m.last_updated else None
                }
                for m in mastery_records
            ]

            overall_mastery = (
                sum(m.mastery_score for m in mastery_records) / len(mastery_records) * 100
                if mastery_records else 0.0
            )

            progress_pct = (completed_items / total_items * 100.0) if total_items > 0 else 0.0

            return {
                "student_id": student_id,
                "resume_position": next_resume_item,
                "active_tracks": active_tracks,
                "progress_percentage": round(progress_pct, 1),
                "total_scheduled_items": total_items,
                "completed_items": completed_items,
                "overall_mastery_percentage": round(overall_mastery, 1),
                "topic_mastery": mastery_summary
            }
        finally:
            db.close()

def memory_writer_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: writes updated student evaluation and mastery state to PostgreSQL."""
    student_id = state.get("student_id")
    topic_id = state.get("topic_id")
    mastery_updates = state.get("mastery_records", {})

    if not student_id or not topic_id:
        return {}

    new_score = mastery_updates.get("new_mastery_score")
    new_mistakes = mastery_updates.get("new_mistakes", 0)

    if new_score is not None:
        db = SessionLocal()
        try:
            record = MemoryService.update_mastery(
                db=db,
                student_id=student_id,
                topic_id=topic_id,
                new_mastery_score=new_score,
                new_mistakes=new_mistakes
            )
            # If student passed post-module test (> 70%), mark practice/tutor_chat as completed
            if new_score >= 0.70:
                MemoryService.update_schedule_status(
                    db=db,
                    student_id=student_id,
                    topic_id=topic_id,
                    new_status="completed"
                )
        finally:
            db.close()

    return {}
