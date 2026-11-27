from pydantic import BaseModel
from typing import List, Optional

class SubjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True

class TopicResponse(BaseModel):
    id: int
    subject_id: int
    name: str
    unit: str
    order_index: int
    prerequisite_topic_id: Optional[int] = None

    class Config:
        from_attributes = True

class TopicDetailResponse(TopicResponse):
    prerequisite_topic_name: Optional[str] = None
    question_count: int = 0

class SyllabusTopicInput(BaseModel):
    name: str
    order_index: int
    prerequisite_topic_name: Optional[str] = None
    est_minutes: Optional[int] = 45

class SyllabusUnitInput(BaseModel):
    unit: str
    topics: List[SyllabusTopicInput]

class SyllabusLoadRequest(BaseModel):
    subject: str
    description: Optional[str] = ""
    units: List[SyllabusUnitInput]

class TopicResolveRequest(BaseModel):
    query: str

class TopicResolveResponse(BaseModel):
    status: str  # "existing" | "synthesized"
    subject_id: int
    subject_name: str
    topic_id: int
    topic_name: str
    description: str
    learning_objectives: List[str] = []
    subtopics: List[str] = []
    has_diagnostic: bool = True
