from pydantic import BaseModel, Field, model_validator
from typing import List, Optional

class TutorChatRequest(BaseModel):
    topic_id: Optional[int] = Field(default=None, description="Optional ID of the topic being studied")
    message: Optional[str] = Field(default=None, description="Student doubt or question")
    question: Optional[str] = Field(default=None, description="Alternative field name for doubt")
    mode: Optional[str] = Field(default="explain", description="Tutor persona mode: explain, hint, quiz, code")
    uploaded_filename: Optional[str] = Field(default=None, description="Optional uploaded document filename for student-scoped RAG")

    @model_validator(mode="after")
    def validate_message(self):
        text = (self.message or self.question or "").strip()
        if len(text) < 2:
            raise ValueError("Student question must be at least 2 characters long")
        self.message = text
        self.question = text
        return self

class CitationResponse(BaseModel):
    source_type: str
    source_url_or_filename: str
    label: str
    text_snippet: Optional[str] = None

class TutorChatResponse(BaseModel):
    answer: str
    citations: List[CitationResponse]
    source_path: str = Field(..., description="'knowledge_base', 'uploaded_pdf', or 'direct_ai'")
    similarity_score: float = Field(..., description="Highest similarity score from knowledge base retrieval")

class DocumentUploadResponse(BaseModel):
    status: str
    filename: str
    chunks_count: int
    pages_count: int
    message: str

class UploadedDocumentInfo(BaseModel):
    filename: str
    chunks_count: int
    pages_count: int
    size_kb: float
    uploaded_at: Optional[str] = None

class DocumentSummaryRequest(BaseModel):
    filename: str

class DocumentSummaryResponse(BaseModel):
    filename: str
    summary: str
    key_concepts: List[str]
    suggested_questions: List[str]
