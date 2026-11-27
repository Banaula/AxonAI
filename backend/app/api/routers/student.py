from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import Student
from app.models.syllabus import Topic
from app.models.tracking import MasteryRecord
from app.agents.memory import MemoryService
from app.schemas.student import StudentResumeResponse, TopicMasteryItem

router = APIRouter()

@router.get("/resume", response_model=StudentResumeResponse, summary="Resume learning session where student left off")
def resume_student_session(
    current_user: Student = Depends(get_current_user)
):
    """
    On login or session restore, recovers the student's exact learning position:
    - Current pending schedule resource item
    - Overall syllabus progress percentage
    - Historical topic mastery scores and mistake counts
    Powered by the Memory Agent.
    """
    state_data = MemoryService.restore_student_position(student_id=current_user.id)
    return state_data

@router.get("/mastery", response_model=List[TopicMasteryItem], summary="Get student topic mastery records")
def get_student_mastery(
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """Returns topic mastery scores without loading unrelated schedule state."""
    records = db.query(MasteryRecord, Topic.name).join(
        Topic, Topic.id == MasteryRecord.topic_id
    ).filter(
        MasteryRecord.student_id == current_user.id
    ).all()

    return [
        TopicMasteryItem(
            topic_id=record.topic_id,
            topic_name=topic_name,
            mastery_score=round(record.mastery_score * 100, 1),
            mistake_count=record.mistake_count,
            attempt_count=record.attempt_count,
            last_updated=record.last_updated.isoformat() if record.last_updated else None,
        )
        for record, topic_name in records
    ]
