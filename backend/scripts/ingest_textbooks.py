import os
import sys
import hashlib
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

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

def ingest_all():
    pdf_dir = Path(__file__).resolve().parent.parent.parent / "data" / "pdfs"
    print("=" * 65)
    print(" AXONAI CURRICULUM RAG KNOWLEDGE BASE INGESTION")
    print(f" Directory: {pdf_dir}")
    print(f" Pinecone Index: {settings.PINECONE_INDEX_NAME}")
    print("=" * 65)

    files = [f for f in sorted(pdf_dir.iterdir()) if f.suffix.lower() in [".txt", ".md"]]
    print(f"Found {len(files)} course knowledge base files.")

    total_chunks = 0
    for f in files:
        subject_name = "Computer Science"
        fname = f.name.lower()
        if "os" in fname or "operating" in fname:
            subject_name = "Operating Systems"
        elif "dbms" in fname or "database" in fname:
            subject_name = "Database Management Systems"
        elif "network" in fname:
            subject_name = "Computer Networks"
        elif "dsa" in fname or "algorithm" in fname:
            subject_name = "Data Structures & Algorithms"
        elif "system_design" in fname or "design" in fname:
            subject_name = "System Design & Distributed Systems"

        with open(f, "r", encoding="utf-8") as fp:
            content = fp.read()

        chunks = chunk_text(content)
        print(f"\nProcessing '{f.name}' [{subject_name}]: {len(chunks)} chunks")

        # Process in batches of 10 for reliability
        vectors = []
        batch_size = 10
        for i in range(0, len(chunks), batch_size):
            batch_chunks = chunks[i:i + batch_size]
            try:
                embeddings = retrieval_service.embeddings.embed_documents(batch_chunks)
                for c_idx, (chunk, emb) in enumerate(zip(batch_chunks, embeddings)):
                    chunk_id = hashlib.sha256(f"{f.name}:{i + c_idx}".encode()).hexdigest()[:20]
                    vectors.append({
                        "id": f"kb_{chunk_id}",
                        "values": emb,
                        "metadata": {
                            "subject": subject_name,
                            "source_type": "textbook_notes",
                            "source_url_or_filename": f.name,
                            "text": chunk
                        }
                    })
            except Exception as e:
                print(f"  [Warning] Batch embedding failed: {e}")

        if vectors:
            retrieval_service.index.upsert(vectors=vectors)
            print(f"  -> Successfully upserted {len(vectors)} vectors into Pinecone.")
            total_chunks += len(vectors)

    print("\n" + "=" * 65)
    print(f" INGESTION COMPLETE: {total_chunks} total knowledge base chunks in Pinecone.")
    print("=" * 65)

if __name__ == "__main__":
    ingest_all()
