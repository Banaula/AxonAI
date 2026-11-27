# Phase 2 Report: Syllabus Ingestion & Pinecone Vector RAG

## 1. Overview
Constructed idempotent, resumable content ingestion pipelines covering 5 core undergraduate B.Tech Computer Science subjects, embedding chunks into Pinecone using 1536-dimensional vectors (`models/gemini-embedding-001`).

## 2. Files Changed & Created
- `data/pdfs/`: University lecture notes for 5 core subjects:
  - `cs301_operating_systems_notes.txt`
  - `cs302_dbms_notes.txt`
  - `cs303_computer_networks_notes.txt`
  - `cs304_dsa_notes.txt`
  - `cs305_system_design_notes.txt`
- `backend/app/services/retrieval.py`: Pinecone retrieval service with top-k filtering, scores, and metadata extraction.
- `backend/scripts/ingest_textbooks.py`: Automated chunking (~350–500 tokens, 40-token overlap) and batch upsert CLI.
- `backend/scripts/ingest_pdf.py`: Single-file / URL ingestion tool.

## 3. How to Run
```bash
python backend/scripts/ingest_textbooks.py
```

## 4. What is Verified by Tests
- 52 distinct vector chunks indexed in Pinecone (`axonai-index`, 1536 dimensions, Cosine distance).
- Cosine similarity search with topic filtering and global semantic fallback.
- Chunk deduplication using deterministic SHA-256 fingerprinting.

## 5. What is NOT Verified
- Non-text multimodal PDF diagram parsing.
