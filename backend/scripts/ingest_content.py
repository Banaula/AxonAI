import os
import sys
import re
import hashlib
import argparse
import requests
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from pypdf import PdfReader
from app.core.config import settings
from app.core.database import SessionLocal
from app.models.syllabus import Subject, Topic
from app.services.retrieval import retrieval_service

ALLOWLISTED_DOMAINS = [
    "en.wikipedia.org",
    "nptel.ac.in",
    "openstax.org"
]

def clean_text(text: str) -> str:
    """Removes excessive newlines, whitespace, and non-printable characters."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\[\d+\]', '', text) # Remove Wikipedia reference brackets like [1], [2]
    return text.strip()

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Chunks text into ~chunk_size tokens (approx 0.75 words per token -> ~375 words)
    with overlap.
    """
    words = text.split()
    # Approx 375 words for ~500 tokens
    words_per_chunk = int(chunk_size * 0.75)
    overlap_words = int(overlap * 0.75)

    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + words_per_chunk, len(words))
        chunk = " ".join(words[start:end])
        if len(chunk.strip()) > 50: # Avoid tiny tail chunks
            chunks.append(chunk)
        if end >= len(words):
            break
        start += (words_per_chunk - overlap_words)
    return chunks

def fetch_wikipedia_content(topic_name: str) -> Optional[Dict[str, str]]:
    """Fetches full introductory & section text for a topic from allowlisted Wikipedia API."""
    try:
        headers = {"User-Agent": "AxonAI-AdaptiveTutor/1.0 (educational research; contact@axonai.edu)"}
        # Step 1: Search for most relevant title
        search_url = "https://en.wikipedia.org/w/api.php"
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": f"{topic_name}",
            "format": "json",
            "utf8": 1
        }
        res = requests.get(search_url, params=search_params, headers=headers, timeout=10)
        data = res.json()
        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            return None

        title = search_results[0]["title"]

        # Step 2: Fetch plain text extract
        extract_params = {
            "action": "query",
            "prop": "extracts",
            "explaintext": 1,
            "titles": title,
            "format": "json"
        }
        res = requests.get(search_url, params=extract_params, headers=headers, timeout=10)
        pages = res.json().get("query", {}).get("pages", {})
        for _, page in pages.items():
            extract = page.get("extract", "")
            if extract:
                return {
                    "text": clean_text(extract),
                    "source_url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                }
    except Exception as e:
        print(f"  [Warning] Failed to fetch Wikipedia for '{topic_name}': {e}")
    return None

def extract_pdf_content(pdf_path: Path) -> str:
    """Extracts text from a local PDF file."""
    reader = PdfReader(str(pdf_path))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + " "
    return clean_text(text)

def ingest_for_topic(topic: Topic, subject_name: str, pdf_dir: Path):
    print(f"\n---> Ingesting Topic {topic.order_index}: '{topic.name}'")
    chunks_to_upsert = []

    # 1. Fetch from allowlisted web source (Wikipedia)
    wiki_data = fetch_wikipedia_content(topic.name)
    if wiki_data:
        text = wiki_data["text"]
        source_url = wiki_data["source_url"]
        chunks = chunk_text(text)
        print(f"  [Web] Fetched {len(chunks)} chunks from {source_url}")
        for idx, chunk in enumerate(chunks):
            # Deterministic ID for idempotency
            chunk_id = hashlib.sha256(f"{topic.id}:{source_url}:{idx}".encode()).hexdigest()[:24]
            chunks_to_upsert.append({
                "id": f"t_{topic.id}_{chunk_id}",
                "text": chunk,
                "metadata": {
                    "topic_id": topic.id,
                    "subject": subject_name,
                    "source_type": "web",
                    "source_url_or_filename": source_url,
                    "text": chunk
                }
            })

    # 2. Ingest matching PDFs or notes from /data/pdfs
    if pdf_dir.exists():
        for file in pdf_dir.iterdir():
            # Check if file name matches topic keywords or subject
            topic_keywords = [w.lower() for w in topic.name.split() if len(w) > 3]
            file_name_lower = file.name.lower()
            
            # Match if topic keyword is in filename or if generic subject notes
            is_match = any(kw in file_name_lower for kw in topic_keywords) or ("operating_systems" in file_name_lower) or ("notes" in file_name_lower)
            if is_match:
                extracted_text = ""
                if file.suffix.lower() == ".pdf":
                    try:
                        extracted_text = extract_pdf_content(file)
                    except Exception as e:
                        print(f"  [PDF Error] {file.name}: {e}")
                elif file.suffix.lower() in [".txt", ".md"]:
                    with open(file, "r", encoding="utf-8") as f:
                        extracted_text = clean_text(f.read())

                if extracted_text:
                    pdf_chunks = chunk_text(extracted_text)
                    print(f"  [Local File] Ingested {len(pdf_chunks)} chunks from local file '{file.name}'")
                    for idx, chunk in enumerate(pdf_chunks[:6]): # Limit local note sample chunks per topic
                        chunk_id = hashlib.sha256(f"{topic.id}:{file.name}:{idx}".encode()).hexdigest()[:24]
                        chunks_to_upsert.append({
                            "id": f"t_{topic.id}_{chunk_id}",
                            "text": chunk,
                            "metadata": {
                                "topic_id": topic.id,
                                "subject": subject_name,
                                "source_type": "pdf",
                                "source_url_or_filename": file.name,
                                "text": chunk
                            }
                        })

    if not chunks_to_upsert:
        print(f"  [Info] No content found for topic '{topic.name}'")
        return 0

    # 3. Generate embeddings & idempotent upsert into Pinecone
    print(f"  Embedding and upserting {len(chunks_to_upsert)} chunks into Pinecone...")
    texts = [c["text"] for c in chunks_to_upsert]
    embeddings = retrieval_service.embeddings.embed_documents(texts)

    vectors = []
    for c, vec in zip(chunks_to_upsert, embeddings):
        vectors.append({
            "id": c["id"],
            "values": vec,
            "metadata": c["metadata"]
        })

    # Batch upsert in chunks of 50
    batch_size = 50
    for i in range(0, len(vectors), batch_size):
        batch = vectors[i:i + batch_size]
        retrieval_service.index.upsert(vectors=batch)

    print(f"  Successfully upserted {len(vectors)} chunks for topic '{topic.name}'.")
    return len(vectors)

def run_ingestion(subject_name: str = "Operating Systems", max_topics: Optional[int] = None):
    db = SessionLocal()
    try:
        subject = db.query(Subject).filter(Subject.name == subject_name).first()
        if not subject:
            print(f"Error: Subject '{subject_name}' not found in database. Run load_syllabus.py first.")
            sys.exit(1)

        topics = db.query(Topic).filter(Topic.subject_id == subject.id).order_by(Topic.order_index).all()
        if max_topics:
            topics = topics[:max_topics]

        pdf_dir = Path(__file__).resolve().parent.parent.parent / "data" / "pdfs"

        print("="*70)
        print(f" STARTING CONTENT INGESTION PIPELINE: {subject.name}")
        print(f" Target topics: {len(topics)}")
        print(f" Local PDFs directory: {pdf_dir}")
        print("="*70)

        total_chunks = 0
        for topic in topics:
            count = ingest_for_topic(topic, subject.name, pdf_dir)
            total_chunks += count

        print("\n" + "="*70)
        print(f" INGESTION PIPELINE FINISHED")
        print(f" Total chunks upserted into Pinecone: {total_chunks}")
        print("="*70)
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest trusted study content into Pinecone for a subject")
    parser.add_argument("--subject", type=str, default="Operating Systems", help="Subject name")
    parser.add_argument("--max-topics", type=int, default=None, help="Limit number of topics to ingest (optional)")
    args = parser.parse_args()

    run_ingestion(args.subject, args.max_topics)
