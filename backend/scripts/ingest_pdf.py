import os
import sys
import hashlib
import argparse
import tempfile
import requests
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from pypdf import PdfReader
from app.services.retrieval import retrieval_service
from app.core.config import settings

def chunk_text(text: str, chunk_size: int = 350, overlap: int = 40):
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        if len(chunk.strip()) > 60:
            chunks.append(chunk)
        if end >= len(words):
            break
        start += (chunk_size - overlap)
    return chunks

def extract_pdf_from_path(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    text = ""
    for page in reader.pages:
        t = page.extract_text()
        if t:
            text += t + " "
    return text.strip()

def ingest_from_file_or_url(source: str, subject_name: str = "Computer Science"):
    print("=" * 65)
    print(" AXONAI CUSTOM RAG KNOWLEDGE INGESTOR")
    print(f" Source:  {source}")
    print(f" Subject: {subject_name}")
    print(f" Index:   {settings.PINECONE_INDEX_NAME} (1536-dim)")
    print("=" * 65)

    extracted_text = ""
    source_label = source

    if source.startswith("http://") or source.startswith("https://"):
        print(f"Downloading remote resource from {source}...")
        res = requests.get(source, headers={"User-Agent": "AxonAI-Ingestor/1.0"}, timeout=15)
        if res.status_code != 200:
            print(f"Error: HTTP {res.status_code} while downloading {source}")
            return

        # Check if PDF
        if source.lower().endswith(".pdf") or "application/pdf" in res.headers.get("Content-Type", ""):
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                tmp.write(res.content)
                tmp_path = Path(tmp.name)
            try:
                extracted_text = extract_pdf_from_path(tmp_path)
            finally:
                if tmp_path.exists():
                    tmp_path.unlink()
        else:
            # HTML or plain text
            extracted_text = res.text
            # Basic tag stripping
            import re
            extracted_text = re.sub(r'<[^>]+>', ' ', extracted_text)
            extracted_text = re.sub(r'\s+', ' ', extracted_text).strip()
    else:
        file_path = Path(source)
        if not file_path.exists():
            print(f"Error: File not found at '{source}'")
            return
        source_label = file_path.name
        if file_path.suffix.lower() == ".pdf":
            extracted_text = extract_pdf_from_path(file_path)
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as fp:
                extracted_text = fp.read()

    chunks = chunk_text(extracted_text)
    print(f"Extracted {len(extracted_text)} characters -> {len(chunks)} semantic chunks.")

    if not chunks:
        print("No valid text chunks to embed.")
        return

    vectors = []
    batch_size = 10
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        try:
            embeddings = retrieval_service.embeddings.embed_documents(batch)
            for c_idx, (chunk, emb) in enumerate(zip(batch, embeddings)):
                chunk_id = hashlib.sha256(f"{source_label}:{i + c_idx}".encode()).hexdigest()[:20]
                vectors.append({
                    "id": f"custom_{chunk_id}",
                    "values": emb,
                    "metadata": {
                        "subject": subject_name,
                        "source_type": "custom_ingestion",
                        "source_url_or_filename": source_label,
                        "text": chunk
                    }
                })
        except Exception as e:
            print(f"Batch embedding error: {e}")

    if vectors:
        retrieval_service.index.upsert(vectors=vectors)
        print(f"Successfully upserted {len(vectors)} vectors into Pinecone index '{settings.PINECONE_INDEX_NAME}'!")
        print("Knowledge base is updated and immediately queryable by Neural Tutor!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest local PDF or remote URL into Pinecone RAG")
    parser.add_argument("--source", type=str, required=True, help="Local PDF/TXT path or remote HTTP/HTTPS URL")
    parser.add_argument("--subject", type=str, default="Computer Science", help="Course subject name")
    args = parser.parse_args()

    ingest_from_file_or_url(args.source, args.subject)
