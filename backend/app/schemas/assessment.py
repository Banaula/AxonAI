from pydantic import BaseModel, Field
from typing import List, Optional

class DiagnosticStartRequest(BaseModel):
    subject_id: int = Field(..., description="ID of the subject to take the diagnostic test for")

class QuestionPublic(BaseModel):
    id: int
    topic_id: int
    text: str
    options: List[str]
    difficulty: str

    class Config:
        from_attributes = True

class DiagnosticStartResponse(BaseModel):
    assessment_id: int
    subject_id: int
    subject_name: str
    questions: List[QuestionPublic]

class AnswerSubmission(BaseModel):
    question_id: int
    selected_answer: str

class DiagnosticSubmitRequest(BaseModel):
    assessment_id: int
    answers: List[AnswerSubmission]

class TopicScoreSummary(BaseModel):
    topic_id: int
    topic_name: str
    accuracy: float
    correct_count: int
    total_count: int
    is_weak: bool

class DiagnosticSubmitResponse(BaseModel):
    assessment_id: int
    overall_score: float
    total_questions: int
    correct_answers: int
    topic_breakdown: List[TopicScoreSummary]
    weak_topic_ids: List[int]
    schedule_generated: bool

class PostModuleStartRequest(BaseModel):
    topic_id: int = Field(..., description="ID of the topic to test")

class PostModuleStartResponse(BaseModel):
    assessment_id: int
    topic_id: int
    topic_name: str
    questions: List[QuestionPublic]

class PostModuleSubmitRequest(BaseModel):
    assessment_id: int
    answers: List[AnswerSubmission]

class PostModuleSubmitResponse(BaseModel):
    assessment_id: int
    topic_id: int
    topic_name: str
    weighted_score: float
    new_mastery_percentage: float
    mistake_count: int
    passed: bool
    status_message: str
