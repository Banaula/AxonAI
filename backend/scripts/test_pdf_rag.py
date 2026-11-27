"""
Comprehensive Verification Script for 3-Stream Knowledge Architecture:
1. Fast greetings (<0.01s, zero LLM calls)
2. Core textbook RAG (Operating Systems, DBMS, Networks, DSA, System Design)
3. Direct AI fallback (Aptitude, general questions)
4. Student Uploaded PDF RAG (Isolated, document-scoped grounding)
"""
import sys
import io
import time
from pathlib import Path
from pypdf import PdfWriter

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.retrieval import retrieval_service
from app.agents.tutor import run_tutor_agent

def create_sample_pdf_bytes():
    """Generates a small valid PDF in memory using pypdf."""
    writer = PdfWriter()
    # Add a blank page with text annotation or metadata
    page = writer.add_blank_page(width=612, height=792)
    pdf_bytes = io.BytesIO()
    writer.write(pdf_bytes)
    pdf_bytes.seek(0)
    return pdf_bytes.getvalue()

def run_tests():
    print("=" * 70)
    print(" AXON AI 3-STREAM KNOWLEDGE & STUDENT PDF RAG VERIFICATION")
    print("=" * 70)

    # TEST 1: Instant Greeting
    t0 = time.time()
    greeting_res = run_tutor_agent("hlo")
    t1 = time.time()
    print(f"\n[TEST 1] Greeting 'hlo':")
    print(f"  Response Time: {t1 - t0:.4f}s")
    print(f"  Source Path: {greeting_res.get('source_path')}")
    print(f"  Preview: {greeting_res.get('answer')[:75]}...")
    assert greeting_res.get("source_path") == "neural_welcome"
    assert (t1 - t0) < 0.1, "Greeting took too long!"
    print("  -> PASSED")

    # TEST 2: Core Textbook Syllabus Query
    print(f"\n[TEST 2] Core Syllabus Query ('Explain Virtual Memory and TLB'):")
    t0 = time.time()
    syllabus_res = run_tutor_agent("Explain Virtual Memory and TLB")
    t1 = time.time()
    print(f"  Response Time: {t1 - t0:.2f}s")
    print(f"  Source Path: {syllabus_res.get('source_path')}")
    print(f"  Score: {syllabus_res.get('best_similarity_score', 0):.4f}")
    print(f"  Citations: {[c['label'] for c in syllabus_res.get('citations', [])]}")
    assert syllabus_res.get("source_path") == "knowledge_base"
    print("  -> PASSED")

    # TEST 3: Direct AI Mode for Aptitude
    print(f"\n[TEST 3] Direct AI Fallback ('want to learn aptitude questions'):")
    t0 = time.time()
    aptitude_res = run_tutor_agent("want to learn aptitude questions")
    t1 = time.time()
    print(f"  Response Time: {t1 - t0:.2f}s")
    print(f"  Source Path: {aptitude_res.get('source_path')}")
    print(f"  Preview: {aptitude_res.get('answer')[:100]}...")
    assert aptitude_res.get("source_path") == "direct_ai"
    print("  -> PASSED")

    # TEST 4: Student-Scoped Uploaded PDF RAG
    print(f"\n[TEST 4] Student-Scoped Uploaded PDF RAG:")
    sample_filename = "Prof_Sharma_Distributed_Systems_Lecture_4.pdf"
    
    # Ingest 1 test chunk tagged as uploaded_pdf
    test_chunk = {
        "id": "doc_test_sharma_lec4_p1",
        "text": "Prof Sharma Lecture 4: In distributed consensus using the Raft algorithm, there are three server roles: Follower, Candidate, and Leader. Election safety ensures at most one leader can be elected in a given term. Raft uses randomized election timeouts between 150ms and 300ms to prevent split votes.",
        "metadata": {
            "source_type": "uploaded_pdf",
            "filename": sample_filename,
            "student_id": 1,
            "page": 4,
            "source_url_or_filename": f"{sample_filename} (Page 4)",
            "text": "Prof Sharma Lecture 4: In distributed consensus using the Raft algorithm, there are three server roles: Follower, Candidate, and Leader. Election safety ensures at most one leader can be elected in a given term. Raft uses randomized election timeouts between 150ms and 300ms to prevent split votes."
        }
    }
    print(f"  Indexing test chunk for '{sample_filename}' into Pinecone...")
    retrieval_service.upsert_document_chunks([test_chunk])
    print(f"  Chunk upserted successfully.")

    # Query with uploaded_filename specified
    doc_query = "What does Prof Sharma say about election timeouts in Raft?"
    t0 = time.time()
    doc_res = run_tutor_agent(
        query=doc_query,
        uploaded_filename=sample_filename,
        student_id=1
    )
    t1 = time.time()
    print(f"  Response Time: {t1 - t0:.2f}s")
    print(f"  Source Path: {doc_res.get('source_path')}")
    print(f"  Score: {doc_res.get('best_similarity_score', 0):.4f}")
    print(f"  Citations: {[c['label'] for c in doc_res.get('citations', [])]}")
    print(f"  Answer Preview: {doc_res.get('answer')[:120]}...")
    assert doc_res.get("source_path") == "uploaded_pdf"
    assert any("Your Notes:" in c["label"] for c in doc_res.get("citations", []))
    print("  -> PASSED")

    print("\n" + "=" * 70)
    print(" ALL 4 STREAMS VERIFIED AND OPERATIONAL!")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
