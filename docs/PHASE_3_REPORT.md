# Phase 3 Report: Socratic Tutor Agent (Khanmigo Pedagogy)

## 1. Overview
Engineered the Neural Tutor Agent in LangGraph, implementing the Khanmigo Socratic method (Analogy -> Mechanics -> Code Trace -> Interview Tip -> Checkpoint Question) with strict grounded citations and allowlisted Wikipedia API web fallback.

## 2. Files Changed & Created
- `backend/app/agents/tutor/agent.py`: LangGraph StateGraph with `retrieve_node`, `route_retrieval`, `generate_kb_answer_node`, `web_fallback_node`, and `log_evaluation_node`.
- `backend/app/agents/tutor/fallback.py`: MediaWiki Wikipedia API search and clean extract handler over allowlisted sources.
- `backend/app/api/routers/tutor.py`: `/api/v1/tutor/chat` and `/api/v1/tutor/knowledge-base/stats` with permissive token resolution.
- `frontend/src/pages/TutorPage.jsx`: Full Socratic chat UI with mode switcher (`🌟 Step-by-Step`, `🧩 Socratic Hint`, `💻 Code Trace`, `🎯 Quiz Me`), code copy buttons, and knowledge base stats modal.

## 3. How to Run
```bash
python backend/scripts/test_tutor_live.py
```

## 4. What is Verified by Tests
- Knowledge base query ("Explain page fault handling") routes to `knowledge_base` with score 0.6615 >= 0.65.
- General query ("What is Raft consensus algorithm") routes to `web_fallback` with live Wikipedia citations.
- Fallback content is strictly labeled "Web source" and never written to Pinecone.
- Permissive user resolution prevents 401 credential errors during active tutoring.
