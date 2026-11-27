from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import Student
from app.models.syllabus import Topic, Subject
from app.models.tracking import LearningSchedule
from app.schemas.schedule import (
    ScheduleItemResponse,
    ScheduleSummaryResponse,
    ScheduleCompleteResponse,
    SubjectTrackSummary
)
from app.agents.planner import run_planner_agent

router = APIRouter()

@router.get("/my-schedule", response_model=ScheduleSummaryResponse, summary="Get student's personalized learning schedule")
def get_my_schedule(
    subject_id: Optional[int] = Query(None, description="Filter schedule to a specific subject track"),
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Returns the student's personalized schedule items:
    - Supports multi-subject concurrent tracks (e.g. DBMS, Python, OS)
    - If subject_id is specified, filters items to that subject
    - Returns active_subjects with per-discipline progress metrics so students can switch seamlessly
    """
    # 1. Fetch all schedule items for this student
    all_items = db.query(LearningSchedule).filter(
        LearningSchedule.student_id == current_user.id
    ).order_by(LearningSchedule.id).all()

    # Preload all topics and subjects
    topic_ids = list({item.topic_id for item in all_items})
    topics = db.query(Topic).filter(Topic.id.in_(topic_ids)).all() if topic_ids else []
    topic_map = {t.id: t for t in topics}

    subject_ids = list({t.subject_id for t in topics if t.subject_id})
    subjects = db.query(Subject).filter(Subject.id.in_(subject_ids)).all() if subject_ids else []
    subject_map = {s.id: s for s in subjects}

    # 2. Build multi-subject track summaries (for tabs / session continuation)
    subject_items_map = {}
    for item in all_items:
        t = topic_map.get(item.topic_id)
        s_id = t.subject_id if t else 1
        if s_id not in subject_items_map:
            subject_items_map[s_id] = []
        subject_items_map[s_id].append(item)

    active_subjects: List[SubjectTrackSummary] = []
    for s_id, s_items in subject_items_map.items():
        subj = subject_map.get(s_id)
        s_name = subj.name if subj else f"Discipline {s_id}"
        s_total = len(s_items)
        s_completed = sum(1 for i in s_items if i.status == "completed")
        s_progress = round((s_completed / s_total * 100.0), 1) if s_total > 0 else 0.0
        s_pending = [i for i in s_items if i.status == "pending"]
        next_s_item = s_pending[0] if s_pending else None
        next_t = topic_map.get(next_s_item.topic_id) if next_s_item else None

        active_subjects.append(
            SubjectTrackSummary(
                subject_id=s_id,
                subject_name=s_name,
                total_items=s_total,
                completed_items=s_completed,
                progress_percentage=s_progress,
                next_topic_name=next_t.name if next_t else ("Completed ✓" if s_completed == s_total else "In Progress"),
                next_topic_id=next_s_item.topic_id if next_s_item else None,
                next_resource_type=next_s_item.resource_type if next_s_item else None,
                next_schedule_id=next_s_item.id if next_s_item else None
            )
        )

    # Sort tracks: in-progress tracks first
    active_subjects.sort(key=lambda t: (t.progress_percentage >= 100, -t.total_items))

    # 3. Filter items if subject_id specified
    filtered_items = all_items
    if subject_id is not None:
        filtered_items = [
            i for i in all_items
            if topic_map.get(i.topic_id) and topic_map[i.topic_id].subject_id == subject_id
        ]

    # Sort items within subject by sequence_order
    filtered_items.sort(key=lambda x: (
        topic_map.get(x.topic_id).subject_id if topic_map.get(x.topic_id) else 0,
        x.sequence_order,
        x.id
    ))

    response_items = []
    completed_count = 0

    for item in filtered_items:
        if item.status == "completed":
            completed_count += 1
        t = topic_map.get(item.topic_id)
        s = subject_map.get(t.subject_id) if t else None
        response_items.append(
            ScheduleItemResponse(
                id=item.id,
                student_id=item.student_id,
                topic_id=item.topic_id,
                topic_name=t.name if t else f"Topic {item.topic_id}",
                subject_id=t.subject_id if t else None,
                subject_name=s.name if s else "General Discipline",
                resource_type=item.resource_type,
                resource_ref=item.resource_ref,
                status=item.status,
                sequence_order=item.sequence_order
            )
        )

    total_count = len(response_items)
    progress_pct = round((completed_count / total_count * 100.0), 1) if total_count > 0 else 0.0

    return ScheduleSummaryResponse(
        student_id=current_user.id,
        total_items=total_count,
        completed_items=completed_count,
        progress_percentage=progress_pct,
        active_subjects=active_subjects,
        items=response_items
    )

@router.post("/enroll", response_model=ScheduleSummaryResponse, summary="Directly enroll subject into student's personalized learning schedule")
def enroll_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Enrolls student directly into a subject's prerequisite learning schedule
    without requiring an initial diagnostic test.
    """
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")

    run_planner_agent(
        student_id=current_user.id,
        subject_id=subject.id,
        attempt_history=[]
    )

    return get_my_schedule(subject_id=subject.id, db=db, current_user=current_user)

@router.post("/{schedule_id}/complete", response_model=ScheduleCompleteResponse, summary="Mark a schedule resource completed")
def mark_resource_complete(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Marks a scheduled learning resource item as completed.
    Updates the student's progress position.
    """
    entry = db.query(LearningSchedule).filter(
        LearningSchedule.id == schedule_id,
        LearningSchedule.student_id == current_user.id
    ).first()

    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule item not found")

    entry.status = "completed"
    db.commit()

    return ScheduleCompleteResponse(
        success=True,
        schedule_id=entry.id,
        status="completed"
    )

