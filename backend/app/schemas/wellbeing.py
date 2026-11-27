from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class WellbeingAlert(BaseModel):
    rule: str
    severity: str
    action: str
    adaptation_recommendation: str
    topic_id: Optional[int] = None
    topic_name: Optional[str] = None

class WellbeingStatusResponse(BaseModel):
    student_id: int
    is_healthy: bool
    active_alerts_count: int
    alerts: List[WellbeingAlert]
    signals: List[str]
    adaptive_actions: List[str]
    recommended_daily_topics: int
    consecutive_recent_mistakes: int

class QuestionHintResponse(BaseModel):
    eligible: bool
    attempts_made: int
    attempts_required: int = 2
    hint: str

class TopicMasteryProgress(BaseModel):
    topic_id: int
    topic_name: str
    unit: str
    mastery_score: float
    status: str # 'mastered', 'learning', 'struggling', 'not_started'
    mistake_count: int
    attempt_count: int

class ProgressReportResponse(BaseModel):
    student_id: int
    student_name: str
    subject_id: int
    subject_name: str
    overall_progress_percentage: float
    overall_mastery_percentage: float
    mastered_topics_count: int
    learning_topics_count: int
    struggling_topics_count: int
    unattempted_topics_count: int
    total_topics: int
    topic_details: List[TopicMasteryProgress]
    wellbeing_status: WellbeingStatusResponse
