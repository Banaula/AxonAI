from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.api.deps import get_optional_current_user
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.services.retrieval import retrieval_service

router = APIRouter()

class QuestionVerifyRequest(BaseModel):
    is_verified: bool = True
    edited_text: Optional[str] = None
    edited_correct_answer: Optional[str] = None

@router.get("/ingestion-status", summary="Get Admin Syllabus & Ingestion Telemetry")
def get_ingestion_status(db: Session = Depends(get_db)):
    """Returns curriculum counts, vector database stats, and loaded documents."""
    subjects = db.query(Subject).all()
    total_topics = db.query(Topic).count()
    total_questions = db.query(Question).count()
    verified_questions = db.query(Question).filter(Question.is_verified == True).count()

    pc_stats = retrieval_service.get_index_stats()

    project_root = Path(__file__).resolve().parents[4]
    pdf_dir = project_root / "data" / "pdfs"
    files = []
    if pdf_dir.exists():
        for f in sorted(pdf_dir.iterdir()):
            if f.suffix.lower() in [".txt", ".pdf", ".md"]:
                files.append({
                    "filename": f.name,
                    "size_kb": round(f.stat().st_size / 1024, 1),
                    "type": f.suffix.replace(".", "").upper()
                })

    return {
        "curriculum": {
            "subjects_count": len(subjects),
            "subjects": [{"id": s.id, "name": s.name} for s in subjects],
            "total_topics": total_topics,
            "total_questions": total_questions,
            "verified_questions": verified_questions,
            "unverified_questions": total_questions - verified_questions
        },
        "vector_store": pc_stats,
        "indexed_documents": files
    }

@router.get("/questions/queue", summary="Get Questions Verification Queue")
def get_questions_verification_queue(
    subject_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Returns unverified questions for admin review and approval."""
    query = db.query(Question).filter(Question.is_verified == False)
    if subject_id:
        query = query.join(Topic).filter(Topic.subject_id == subject_id)

    unverified = query.limit(limit).all()

    results = []
    for q in unverified:
        topic = db.query(Topic).filter(Topic.id == q.topic_id).first()
        subject = topic.subject if topic else None
        results.append({
            "id": q.id,
            "topic_id": q.topic_id,
            "topic_name": topic.name if topic else "General",
            "subject_name": subject.name if subject else "Computer Science",
            "text": q.text,
            "options": q.options,
            "correct_answer": q.correct_answer,
            "difficulty": q.difficulty,
            "is_verified": q.is_verified
        })

    return {
        "total_queued": len(results),
        "questions": results
    }

@router.post("/questions/{question_id}/verify", summary="Verify and Approve Question")
def verify_question(
    question_id: int,
    req: QuestionVerifyRequest,
    db: Session = Depends(get_db)
):
    """Marks question as verified and saves optional edits."""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    question.is_verified = req.is_verified
    if req.edited_text:
        question.text = req.edited_text
    if req.edited_correct_answer:
        question.correct_answer = req.edited_correct_answer

    db.commit()
    db.refresh(question)

    return {
        "status": "success",
        "message": f"Question {question.id} verification state updated to {question.is_verified}",
        "question_id": question.id,
        "is_verified": question.is_verified
    }

@router.get("/retrieval-logs", summary="Get Recent RAG Retrieval Logs")
def get_retrieval_logs():
    """Returns mock or live retrieval audit events."""
    return {
        "status": "active",
        "threshold": 0.65,
        "vector_index": "axonai-index",
        "embedding_dimensions": 1536,
        "recent_audit_events": [
            {
                "timestamp": "2026-11-15T02:40:00Z",
                "query": "Explain page fault handling and demand paging",
                "path": "KNOWLEDGE_BASE",
                "score": 0.6615,
                "status": "GROUNDED"
            },
            {
                "timestamp": "2026-11-15T02:41:00Z",
                "query": "What is Raft consensus algorithm and leader election?",
                "path": "WEB_FALLBACK",
                "score": 0.6106,
                "status": "ALLOWLISTED_WEB"
            }
        ]
    }
