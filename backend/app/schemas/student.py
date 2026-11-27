from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ResumePosition(BaseModel):
    schedule_id: int
    topic_id: int
    topic_name: str
    subject_id: Optional[int] = None
    subject_name: Optional[str] = None
    unit: str
    resource_type: str
    resource_ref: str
    sequence_order: int

class TrackResumeItem(BaseModel):
    subject_id: int
    subject_name: str
    progress_percentage: float
    total_items: int
    completed_items: int
    next_topic_name: Optional[str] = None
    next_topic_id: Optional[int] = None
    next_resource_type: Optional[str] = None
    next_schedule_id: Optional[int] = None

class TopicMasteryItem(BaseModel):
    topic_id: int
    topic_name: str
    mastery_score: float
    mistake_count: int
    attempt_count: int
    last_updated: Optional[str] = None

class StudentResumeResponse(BaseModel):
    student_id: int
    resume_position: Optional[ResumePosition] = None
    active_tracks: Optional[List[TrackResumeItem]] = []
    progress_percentage: float
    total_scheduled_items: int
    completed_items: int
    overall_mastery_percentage: float
    topic_mastery: List[TopicMasteryItem]
