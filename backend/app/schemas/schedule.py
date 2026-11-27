from pydantic import BaseModel
from typing import List, Optional

class ScheduleItemResponse(BaseModel):
    id: int
    student_id: int
    topic_id: int
    topic_name: Optional[str] = None
    subject_id: Optional[int] = None
    subject_name: Optional[str] = None
    resource_type: str # video, pdf, tutor_chat, practice
    resource_ref: str
    status: str # pending, completed
    sequence_order: int

    class Config:
        from_attributes = True

class SubjectTrackSummary(BaseModel):
    subject_id: int
    subject_name: str
    total_items: int
    completed_items: int
    progress_percentage: float
    next_topic_name: Optional[str] = None
    next_topic_id: Optional[int] = None
    next_resource_type: Optional[str] = None
    next_schedule_id: Optional[int] = None

class ScheduleSummaryResponse(BaseModel):
    student_id: int
    total_items: int
    completed_items: int
    progress_percentage: float
    active_subjects: Optional[List[SubjectTrackSummary]] = []
    items: List[ScheduleItemResponse]

class ScheduleCompleteResponse(BaseModel):
    success: bool
    schedule_id: int
    status: str
