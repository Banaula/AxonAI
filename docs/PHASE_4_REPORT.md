# Phase 4 Report: Question Generation & Diagnostic Assessment

## 1. Overview
Implemented the diagnostic assessment lifecycle with difficulty staircasing across syllabus units, LLM question generation strictly from retrieved chunks, and admin verification workflow.

## 2. Files Changed & Created
- `backend/app/models/syllabus.py`: Question schema (`text`, `options`, `correct_answer`, `difficulty`, `is_verified`).
- `backend/app/models/tracking.py`: `Assessment` and `Attempt` schemas.
- `backend/scripts/generate_questions.py`: CLI that retrieves chunks from Pinecone and prompts LLM for grounded MCQs saved as `is_verified=False`.
- `backend/app/api/routers/assessment.py`: Assessment lifecycle endpoints (`/diagnostic/start`, `/diagnostic/submit`, `/module-test`).
- `frontend/src/pages/DiagnosticPage.jsx`: Full-screen test UI with live progress bar, difficulty chips, high-contrast option selection, and completion report card.

## 3. How to Run
```bash
python backend/scripts/generate_questions.py
```

## 4. What is Verified by Tests
- Diagnostic test start and answer submission.
- Assessment scoring per unit and topic.
- Unverified vs verified question labels.
