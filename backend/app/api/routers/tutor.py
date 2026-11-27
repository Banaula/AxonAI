import io
import json
import hashlib
import os
import time
import re
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile
from sqlalchemy.orm import Session
from pypdf import PdfReader

from app.core.database import get_db
from app.api.deps import get_current_user, get_optional_current_user
from app.models.user import Student
from app.models.syllabus import Topic
from app.schemas.tutor import (
    TutorChatRequest,
    TutorChatResponse,
    CitationResponse,
    DocumentUploadResponse,
    UploadedDocumentInfo,
    DocumentSummaryRequest,
    DocumentSummaryResponse
)
from app.agents.tutor import run_tutor_agent
from app.services.retrieval import retrieval_service
from app.services.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger("axonai.tutor.api")

router = APIRouter()

def get_uploaded_docs_dir() -> Path:
    if os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"):
        upload_dir = Path("/tmp/axonai_data/uploaded_docs")
        upload_dir.mkdir(parents=True, exist_ok=True)
        return upload_dir
    project_root = Path(__file__).resolve().parents[4]
    upload_dir = project_root / "data" / "uploaded_docs"
    try:
        upload_dir.mkdir(parents=True, exist_ok=True)
        return upload_dir
    except OSError:
        fallback_dir = Path("/tmp/axonai_data/uploaded_docs")
        fallback_dir.mkdir(parents=True, exist_ok=True)
        return fallback_dir

def load_uploaded_metadata() -> List[Dict[str, Any]]:
    meta_file = get_uploaded_docs_dir() / "metadata.json"
    if meta_file.exists():
        try:
            with open(meta_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_uploaded_metadata(meta_list: List[Dict[str, Any]]) -> None:
    meta_file = get_uploaded_docs_dir() / "metadata.json"
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(meta_list, f, indent=2)

@router.get("/knowledge-base/stats", summary="Get Live RAG Knowledge Base Stats")
def get_knowledge_base_stats():
    """Returns vector index metadata, dimensions, indexed documents, and Pinecone health."""
    stats = retrieval_service.get_index_stats()
    
    # List local course documents in data/pdfs
    project_root = Path(__file__).resolve().parents[4]
    pdf_dir = project_root / "data" / "pdfs"
    indexed_documents = []
    if pdf_dir.exists():
        for file in sorted(pdf_dir.iterdir()):
            if file.suffix.lower() in [".txt", ".pdf", ".md"]:
                indexed_documents.append({
                    "filename": file.name,
                    "size_kb": round(file.stat().st_size / 1024, 1),
                    "type": file.suffix.replace(".", "").upper()
                })
                
    return {
        "index_stats": stats,
        "indexed_documents": indexed_documents,
        "total_documents": len(indexed_documents),
        "embedding_model": "models/gemini-embedding-001 (1536-dim)",
        "similarity_threshold": 0.52
    }

@router.get("/uploaded-documents", response_model=List[UploadedDocumentInfo], summary="List Uploaded PDFs")
def list_uploaded_documents(current_user: Student = Depends(get_optional_current_user)):
    """Returns list of student's uploaded documents available for document-scoped RAG."""
    docs = load_uploaded_metadata()
    results = []
    student_id = current_user.id if current_user else 0
    for d in docs:
        if d.get("student_id", 0) == student_id or student_id == 0 or d.get("student_id") is None:
            results.append(UploadedDocumentInfo(
                filename=d.get("filename", "document.pdf"),
                chunks_count=d.get("chunks_count", 0),
                pages_count=d.get("pages_count", 1),
                size_kb=d.get("size_kb", 0.0),
                uploaded_at=d.get("uploaded_at")
            ))
    return results

@router.delete("/uploaded-documents/{filename}", summary="Delete & Unindex Uploaded Document")
def delete_uploaded_document(
    filename: str,
    current_user: Student = Depends(get_optional_current_user)
):
    """Deletes document from disk, metadata registry, and removes vector embeddings from Pinecone."""
    student_id = current_user.id if current_user else 0
    
    # 1. Remove vectors from Pinecone
    retrieval_service.delete_uploaded_doc(filename, student_id=student_id if student_id != 0 else None)

    # 2. Remove file from disk
    upload_dir = get_uploaded_docs_dir()
    for candidate in [upload_dir / f"{student_id}_{filename}", upload_dir / filename]:
        if candidate.exists():
            try:
                candidate.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete file {candidate}: {e}")

    # 3. Update metadata registry
    meta_list = load_uploaded_metadata()
    updated = [
        m for m in meta_list
        if not (m.get("filename") == filename and (m.get("student_id", 0) == student_id or student_id == 0))
    ]
    save_uploaded_metadata(updated)

    return {"status": "success", "message": f"Document '{filename}' successfully unindexed and removed."}

@router.post("/uploaded-documents/summary", response_model=DocumentSummaryResponse, summary="Generate AI Study Guide from Uploaded PDF")
def summarize_uploaded_document(
    request: DocumentSummaryRequest,
    current_user: Student = Depends(get_optional_current_user)
):
    """Generates an executive study overview, key concepts, and suggested questions from an uploaded document."""
    student_id = current_user.id if current_user else 0
    upload_dir = get_uploaded_docs_dir()
    file_path = upload_dir / f"{student_id}_{request.filename}"
    if not file_path.exists():
        file_path = upload_dir / request.filename

    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{request.filename}' not found on server."
        )

    # Extract text sample (first 4 pages)
    extracted_text = ""
    try:
        reader = PdfReader(str(file_path))
        for page in reader.pages[:4]:
            text = page.extract_text() or ""
            if text:
                extracted_text += text + "\n\n"
    except Exception as e:
        logger.warning(f"Error reading PDF for summary: {e}")

    if not extracted_text.strip():
        return DocumentSummaryResponse(
            filename=request.filename,
            summary="Lecture document indexed and ready for interactive questions.",
            key_concepts=["Core Systems Architecture", "Algorithmic Analysis", "Engineering Principles"],
            suggested_questions=[
                "Explain the main mechanism discussed in these notes",
                "What are the key trade-offs mentioned in this lecture?",
                "Give me a practice interview problem based on this document"
            ]
        )

    prompt = (
        "You are Axon Neural Coach analyzing a student's uploaded lecture notes or slides.\n"
        "Generate a structured study guide based ONLY on this text excerpt:\n\n"
        f"{extracted_text[:3000]}\n\n"
        "Provide your output strictly in JSON format with keys:\n"
        "- 'summary': A clear, engaging 2-3 sentence overview of what these notes teach.\n"
        "- 'key_concepts': A list of 4-6 concise key technical topics/terms covered.\n"
        "- 'suggested_questions': A list of 3 high-yield questions the student should ask the AI tutor to master this material.\n"
        "Return ONLY the JSON string."
    )

    try:
        llm = get_llm(temperature=0.2)
        response = llm.invoke([SystemMessage(content=prompt)])
        raw = response.content if hasattr(response, "content") else str(response)
        
        # Clean JSON markdown if wrapped in ```json
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned)
        data = json.loads(cleaned)

        return DocumentSummaryResponse(
            filename=request.filename,
            summary=data.get("summary", "Lecture notes indexed and ready for study."),
            key_concepts=data.get("key_concepts", ["Core Concepts", "Architecture", "Design Patterns"]),
            suggested_questions=data.get("suggested_questions", [
                "Explain the primary concept in these notes",
                "What is a real-world application of this mechanism?",
                "Test me on the core formulas from this document"
            ])
        )
    except Exception as e:
        logger.warning(f"Error generating AI summary: {e}")
        return DocumentSummaryResponse(
            filename=request.filename,
            summary=f"Successfully indexed {request.filename}. Ready for interactive question answering with page-level citations.",
            key_concepts=["Lecture Overview", "Key Mechanisms", "Practical Applications"],
            suggested_questions=[
                "Explain the main mechanism from these slides",
                "What are the critical trade-offs covered?",
                "Give me a step-by-step example from page 1"
            ]
        )

@router.post("/upload-pdf", response_model=DocumentUploadResponse, summary="Upload & Embed Lecture PDF for RAG")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: Student = Depends(get_optional_current_user)
):
    """
    Extracts text from uploaded PDF, creates semantic chunks, generates 1536-dim embeddings,
    and upserts into Pinecone tagged with source_type='uploaded_pdf' and filename.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF documents (.pdf) are supported."
        )

    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds the 20MB limit."
        )

    try:
        reader = PdfReader(io.BytesIO(content))
        total_pages = len(reader.pages)
        if total_pages == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded PDF appears to be empty."
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to parse PDF: {str(e)}"
        )

    # 1. Extract text page-by-page
    extracted_pages = []
    for idx, page in enumerate(reader.pages):
        try:
            page_text = page.extract_text() or ""
            if page_text.strip():
                extracted_pages.append((idx + 1, page_text.strip()))
        except Exception:
            continue

    if not extracted_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No readable text found in this PDF. If it is a scanned image, please use a PDF with selectable text."
        )

    # 2. Chunk text with page tracking (300 words with 50-word overlap)
    chunks = []
    student_id = current_user.id if current_user else 0
    chunk_size = 300
    overlap = 50

    for page_num, text in extracted_pages:
        words = text.split()
        if len(words) <= chunk_size:
            chunk_text = " ".join(words)
            if len(chunk_text.strip()) > 30:
                chunk_id = hashlib.sha256(f"{student_id}_{file.filename}_{page_num}_0".encode()).hexdigest()[:18]
                chunks.append({
                    "id": f"doc_{chunk_id}",
                    "text": chunk_text,
                    "metadata": {
                        "source_type": "uploaded_pdf",
                        "filename": file.filename,
                        "student_id": student_id,
                        "page": page_num,
                        "source_url_or_filename": f"{file.filename} (Page {page_num})",
                        "text": chunk_text
                    }
                })
        else:
            c_idx = 0
            for i in range(0, len(words), chunk_size - overlap):
                chunk_words = words[i:i + chunk_size]
                if len(chunk_words) > 25:
                    chunk_text = " ".join(chunk_words)
                    chunk_id = hashlib.sha256(f"{student_id}_{file.filename}_{page_num}_{c_idx}".encode()).hexdigest()[:18]
                    chunks.append({
                        "id": f"doc_{chunk_id}",
                        "text": chunk_text,
                        "metadata": {
                            "source_type": "uploaded_pdf",
                            "filename": file.filename,
                            "student_id": student_id,
                            "page": page_num,
                            "source_url_or_filename": f"{file.filename} (Page {page_num})",
                            "text": chunk_text
                        }
                    })
                    c_idx += 1

    # Cap at 40 chunks max to respect Gemini quota and keep indexing quick
    chunks_to_index = chunks[:40]

    logger.info(
        f"[PDF Upload] File '{file.filename}' parsed: {total_pages} pages, {len(chunks)} chunks created. Indexing {len(chunks_to_index)} chunks..."
    )

    # 3. Embed and upsert into Pinecone
    try:
        upserted_count = retrieval_service.upsert_document_chunks(chunks_to_index)
    except Exception as e:
        logger.error(f"[PDF Upload] Embedding/Pinecone upsert failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate embeddings and index chunks into Pinecone: {str(e)}"
        )

    # 4. Save file and metadata
    try:
        upload_dir = get_uploaded_docs_dir()
        file_path = upload_dir / f"{student_id}_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(content)

        meta_list = load_uploaded_metadata()
        # Remove old entry if same filename and student_id
        meta_list = [
            m for m in meta_list
            if not (m.get("filename") == file.filename and m.get("student_id") == student_id)
        ]
        meta_list.append({
            "filename": file.filename,
            "student_id": student_id,
            "chunks_count": upserted_count,
            "pages_count": total_pages,
            "size_kb": round(len(content) / 1024, 1),
            "uploaded_at": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        save_uploaded_metadata(meta_list)
    except Exception as e:
        logger.warning(f"[PDF Upload] Failed to save metadata: {e}")

    return DocumentUploadResponse(
        status="success",
        filename=file.filename,
        chunks_count=upserted_count,
        pages_count=total_pages,
        message=f"Successfully extracted and indexed {upserted_count} chunks from {total_pages} pages into Pinecone."
    )

@router.post("/chat", response_model=TutorChatResponse, summary="Chat with the Adaptive Tutor Agent")
def chat_with_tutor(
    request: TutorChatRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_optional_current_user)
):
    """
    Tutor Agent Chat endpoint:
    - If uploaded_filename is specified, retrieves relevant chunks strictly from student's notes.
    - If no uploaded_filename, retrieves relevant chunks from core syllabus in Pinecone.
    - If similarity score >= threshold, answers using course knowledge base with citations.
    - If similarity score < threshold, falls back to direct generative AI reasoning.
    - Returns answer, citations, path taken, and retrieval similarity score.
    """
    # 1. Validate topic existence if specified
    effective_topic_id = request.topic_id
    if effective_topic_id:
        topic = db.query(Topic).filter(Topic.id == effective_topic_id).first()
        if not topic:
            effective_topic_id = None

    # 2. Invoke the Tutor agent graph with Axon Socratic pedagogical mode
    result = run_tutor_agent(
        query=request.message,
        topic_id=effective_topic_id,
        student_id=current_user.id if current_user else None,
        mode=request.mode or "explain",
        uploaded_filename=request.uploaded_filename
    )

    # 3. Format citations
    citations = [
        CitationResponse(
            source_type=c.get("source_type", "unknown"),
            source_url_or_filename=c.get("source_url_or_filename", ""),
            label=c.get("label", "Source"),
            text_snippet=c.get("text_snippet")
        )
        for c in result.get("citations", [])
    ]

    return TutorChatResponse(
        answer=result.get("answer", ""),
        citations=citations,
        source_path=result.get("source_path", "unknown"),
        similarity_score=result.get("best_similarity_score", 0.0)
    )
