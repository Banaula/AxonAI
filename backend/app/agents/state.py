from typing import List, Dict, Any, Optional, Annotated
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
import operator

class Citation(TypedDict):
    source_type: str # "web", "pdf", or "allowlisted_web"
    source_url_or_filename: str
    label: str # e.g. "Source: https://...", "Web source"
    text_snippet: Optional[str]

class AgentState(TypedDict, total=False):
    """
    Shared orchestrator state schema for AxonAI LangGraph agents:
    - Tutor Agent (Phase 3)
    - Planner Agent (Phase 4)
    - Evaluator Agent (Phase 5)
    - Memory Agent (Phase 5)
    - Wellbeing Agent (Phase 6)
    """
    # Student & Session Identity
    student_id: Optional[int]
    subject_id: Optional[int]
    topic_id: Optional[int]
    uploaded_filename: Optional[str]

    # Conversation & Interaction
    query: str
    messages: Annotated[List[BaseMessage], operator.add]
    
    # RAG & Tutor State
    retrieved_chunks: List[Dict[str, Any]]
    best_similarity_score: float
    source_path: str # "knowledge_base" | "web_fallback"
    answer: str
    citations: List[Citation]

    # Assessment & Planning State (Phase 4)
    diagnostic_scores: Dict[int, float]
    weak_topic_ids: List[int]
    learning_schedule: List[Dict[str, Any]]

    # Evaluation & Memory State (Phase 5)
    evaluation_score: Optional[float]
    attempt_history: List[Dict[str, Any]]
    mastery_records: Dict[int, float]

    # Wellbeing & Adaptation State (Phase 6)
    wellbeing_signals: List[str]
    adaptive_actions: List[str]
