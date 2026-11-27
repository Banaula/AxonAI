# HUMAN_TODO.md - Required Setup & Review Items

This document tracks all external actions, API credentials, syllabus files, and verification steps that require human execution for the **AxonAI Adaptive Education Intelligence System**.

---

## 1. Required API Credentials & Secrets (.env)

The application requires external API keys to connect to remote services:

| Secret Key | Description | Status | Where to Obtain |
| :--- | :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL Connection String | **Active (Neon DB)** | [neon.tech](https://neon.tech) or AWS RDS |
| `GEMINI_API_KEY` | Google Gemini 1.5/2.0 API Key | **Active** | [aistudio.google.com](https://aistudio.google.com) |
| `PINECONE_API_KEY` | Pinecone Vector Database API Key | **Active** | [pinecone.io](https://www.pinecone.io) |
| `PINECONE_INDEX_NAME` | Vector index name (`axonai-index`, 1536-dim) | **Active** | Configured in Pinecone Console |
| `SECRET_KEY` | JWT Session Signing Key | **Default Staged** | Generate a 64-char random string for production |

---

## 2. Ingestion of Custom Syllabus & Notes PDFs

To ingest any university course notes or syllabus into the Pinecone RAG Knowledge Base:

1. **Local Files:**
   Drop your lecture notes (`.txt`, `.pdf`, `.md`) into `data/pdfs/`.
   Run the ingestion command:
   ```bash
   python backend/scripts/ingest_textbooks.py
   ```
2. **Single PDF / URL Ingestion:**
   ```bash
   python backend/scripts/ingest_pdf.py path/to/document.pdf --subject "Operating Systems"
   # or
   python backend/scripts/ingest_pdf.py https://example.edu/lecture_notes.pdf --subject "Computer Networks"
   ```

---

## 3. MCQ Question Verification Queue

By default, LLM-generated questions are marked `is_verified = False` to prevent hallucinated questions from reaching students without human oversight.

1. **Verify via Web Admin Panel:**
   - Log in as student/admin and navigate to **`/admin`** (or click **Admin Console** in the sidebar).
   - Click the **Question Verification Queue** tab.
   - Click **`✓ Approve & Verify Question`** to mark questions verified.
2. **Verify via CLI:**
   ```bash
   python backend/scripts/generate_questions.py --subject "Operating Systems"
   ```

---

## 4. Production Checklist Before Final Launch
- [ ] Set `SECRET_KEY` in `.env` to a secure random string.
- [ ] Run `python backend/scripts/generate_questions.py` for all 5 core subjects to populate verified questions.
- [ ] Run `npm run build` in `frontend/` to generate production assets.
- [ ] Verify health check at `http://localhost:8000/health`.
