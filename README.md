# ⚡ AxonAI — Adaptive Education Intelligence System

> **An Autonomous Multi-Disciplinary AI Tutoring & Adaptive Learning Platform**  
> Operating on the feedback loop: **`Assess → Plan → Learn → Evaluate → Remember → Adapt`**

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange.svg)](https://langchain.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon%20Serverless-4169E1.svg)](https://neon.tech)
[![Pinecone](https://img.shields.io/badge/Pinecone-1536%20dim%20Cosine-000000.svg)](https://pinecone.io)
[![React](https://img.shields.io/badge/React-19.2%20%7C%20Vite-61DAFB.svg)](https://vitejs.dev)

---

## 🎯 System Overview

**AxonAI** is an intelligent, self-adapting educational platform built for modern learners and students across diverse academic disciplines. Unlike conventional study portals that present static playlists or unguided chatbots, AxonAI orchestrates a closed feedback loop that diagnoses student understanding, generates topological prerequisite-aware schedules, provides source-cited RAG tutoring, evaluates performance with difficulty weighting, preserves state via a dedicated Memory Agent, and continuously regulates cognitive load using a deterministic Wellbeing engine.

---

## 🔄 The Closed-Loop Architecture

```mermaid
flowchart LR
    A["1. Assess\n(Diagnostic Exam)"] --> B["2. Plan\n(Topological Schedule)"]
    B --> C["3. Learn\n(Multi-Modal & AI Tutor)"]
    C --> D["4. Evaluate\n(Post-Module MCQs)"]
    D --> E["5. Remember\n(Memory Agent State)"]
    E --> F["6. Adapt\n(Wellbeing & Pace)"]
    F --> B
```

---

## 🤖 Multi-Agent Orchestration (LangGraph)

The platform is powered by modular, specialized agents governed by LangGraph and a unified `AgentState`:

```mermaid
flowchart TD
    subgraph Multi_Agent_Core ["AxonAI Multi-Agent System"]
        direction TB
        subgraph Tutor ["1. Tutor Agent"]
            T1["Semantic Retrieval (Pinecone)"]
            T2{"Score >= 0.65?"}
            T3["KB Grounded Answer\n+ Academic Citations"]
            T4["Web Fallback\n(Allowlisted Wikipedia API)"]
            T1 --> T2
            T2 -- Yes --> T3
            T2 -- No --> T4
        end

        subgraph Planner ["2. Planner Agent"]
            P1["Evaluate Diagnostic Scores"]
            P2["Topological Prerequisite Sort"]
            P3["Assign Multi-Modal Resources\n(Video, PDF, Tutor, Quiz)"]
            P1 --> P2 --> P3
        end

        subgraph Evaluator ["3. Evaluator Agent"]
            E1["Difficulty-Weighted Scoring\n(Easy 1.0, Med 1.5, Hard 2.0)"]
            E2["Exponential Moving Average Mastery\nM_new = 0.4*M_prev + 0.6*Score"]
            E1 --> E2
        end

        subgraph Memory ["4. Memory Agent (Sole Write Authority)"]
            M1["PostgreSQL State Persistence"]
            M2["Active Schedule Resume Pointer"]
        end

        subgraph Wellbeing ["5. Wellbeing Rule Engine (Deterministic)"]
            W1["Rule 1: Topic Struggle (>=3 fails)"]
            W2["Rule 2: Subject Pace (<50% avg)"]
            W3["Rule 3: Question Hint (>=2 errors)"]
            W4["Rule 4: Fatigue Break (>=4 consecutive)"]
        end
    end

    Planner --> Memory
    Evaluator --> Memory
    Memory --> Wellbeing
    Wellbeing --> Planner
```

---

## 🏗️ Technical Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, Vite 8, React Router v7, Recharts, Axios, Pure CSS Design System |
| **Backend API** | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| **Agent Framework** | LangGraph, LangChain Core |
| **Database & ORM** | PostgreSQL (Neon Cloud Serverless), SQLAlchemy 2.0, Alembic Migrations |
| **Vector Database** | Pinecone Serverless (`axonai-index`, 1536 dimensions, Cosine metric) |
| **AI / Embeddings** | Google Gemini (`gemini-flash-lite-latest` LLM, `models/gemini-embedding-001` at 1536 dim) |
| **Security & Auth** | OAuth2 Password Bearer, JWT Tokens (HS256), Direct `bcrypt` password hashing |

---

## 🗄️ Database & Vector Architecture

```mermaid
erDiagram
    STUDENTS ||--o{ ASSESSMENTS : takes
    STUDENTS ||--o{ LEARNING_SCHEDULE : assigned
    STUDENTS ||--o{ MASTERY_RECORDS : achieves
    SUBJECTS ||--o{ TOPICS : contains
    TOPICS ||--o{ TOPICS : prerequisite_of
    TOPICS ||--o{ QUESTIONS : includes
    TOPICS ||--o{ ASSESSMENTS : targets
    TOPICS ||--o{ LEARNING_SCHEDULE : schedules
    TOPICS ||--o{ MASTERY_RECORDS : tracks
    ASSESSMENTS ||--o{ ATTEMPTS : contains
    QUESTIONS ||--o{ ATTEMPTS : evaluates

    STUDENTS {
        int id PK
        string email UK
        string name
        string hashed_password
    }
    TOPICS {
        int id PK
        int subject_id FK
        string name
        string unit
        int order_index
        int prerequisite_topic_id FK
    }
    MASTERY_RECORDS {
        int id PK
        int student_id FK
        int topic_id FK
        float mastery_score
        int mistake_count
        int attempt_count
    }
```

---

## 📂 Project Structure

```
AxonAI/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── tutor/           # RAG retrieval + threshold fallback
│   │   │   ├── planner/         # Diagnostic grading + DAG scheduler
│   │   │   ├── evaluator/       # Difficulty weighting + EMA formula
│   │   │   ├── memory/          # Sole write authority PostgreSQL agent
│   │   │   ├── wellbeing/       # 4 deterministic pedagogical rules
│   │   │   ├── orchestrator.py  # LangGraph centralized execution
│   │   │   └── state.py         # Shared AgentState schema
│   │   ├── api/
│   │   │   ├── routers/         # auth, curriculum, assessment, schedule, tutor, student, wellbeing
│   │   │   └── deps.py          # JWT user dependency injection
│   │   ├── core/                # config, database, security
│   │   ├── models/              # SQLAlchemy models (user, syllabus, tracking)
│   │   ├── schemas/             # Pydantic request & response schemas
│   │   ├── services/            # llm (Gemini), retrieval (Pinecone)
│   │   └── main.py              # FastAPI application root & CORS
│   ├── alembic/                 # DB migrations
│   ├── scripts/                 # Ingestion & test verification scripts
│   ├── tests/                   # Mastery formula, wellbeing, & E2E integration tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # Axios API clients for all endpoints
│   │   ├── components/          # Navbar, ProtectedRoute, WellbeingBanner, MasteryBadge
│   │   ├── context/             # AuthContext (JWT session state)
│   │   ├── pages/               # Login, Register, SubjectSelect, Diagnostic, Dashboard,
│   │   │                        # Schedule, Tutor, ModuleTest, Progress
│   │   ├── App.jsx              # React Router v7 configuration
│   │   └── index.css            # Custom CSS system (pure modern CSS)
│   ├── package.json
│   └── vite.config.js           # Proxy /api to backend:8000
├── data/
│   ├── syllabus_os.json         # 15 topics across 5 units (Operating Systems)
│   └── pdfs/                    # Local reference text for vector chunking
└── README.md
```

---

## 🚀 Quickstart & Installation

### 1. Prerequisites
- Python 3.11+
- Node.js v20+ & npm
- PostgreSQL database (or Neon cloud connection string)
- Pinecone API Key & index (1536 dim, cosine metric)
- Google Gemini API Key

### 2. Environment Configuration
Create `.env` in the root and in `backend/.env`:
```env
PROJECT_NAME="AxonAI"
SECRET_KEY="your-jwt-secret-key"
DATABASE_URL="postgresql+psycopg2://<user>:<pass>@<host>/<dbname>?sslmode=require"

LLM_PROVIDER="gemini"
LLM_MODEL="gemini-flash-lite-latest"
EMBEDDING_PROVIDER="gemini"
EMBEDDING_MODEL="models/gemini-embedding-001"
EMBEDDING_DIMENSION=1536
GEMINI_API_KEY="your-gemini-api-key"

PINECONE_API_KEY="your-pinecone-api-key"
PINECONE_INDEX_NAME="axonai-index"
PINECONE_ENVIRONMENT="us-east-1"
TUTOR_SIMILARITY_THRESHOLD=0.65
```

### 3. Backend Setup
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Ingest syllabus & vector content
python scripts/load_syllabus.py
python scripts/ingest_content.py
python scripts/generate_questions.py

# Launch FastAPI server
uvicorn app.main:app --reload --port 8000
```
API Documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 4. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## 🧪 Testing Suite

AxonAI features a comprehensive, multi-layer verification suite:

```powershell
cd backend

# 1. Mastery formula unit test (weights, boundaries, EMA updates)
.\venv\Scripts\python.exe tests/test_mastery_formula.py

# 2. Deterministic wellbeing rule engine unit test (26 test cases)
.\venv\Scripts\python.exe tests/test_wellbeing_rules.py

# 3. Live wellbeing & progress report integration test
.\venv\Scripts\python.exe scripts/test_wellbeing_integration.py

# 4. Full closed-loop End-to-End integration test (25 test cases)
.\venv\Scripts\python.exe tests/test_e2e_integration.py

# 5. Frontend production build validation
cd ../frontend
npm run build
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Register student profile |
| `POST` | `/api/v1/auth/login` | OAuth2 password token exchange |
| `GET` | `/api/v1/curriculum/subjects` | List subjects |
| `GET` | `/api/v1/curriculum/subjects/{id}/topics` | Ordered topic DAG with prerequisites |
| `GET` | `/api/v1/assessment/diagnostic/start` | Generate diagnostic assessment across syllabus |
| `POST` | `/api/v1/assessment/diagnostic/submit` | Grade diagnostic & execute Planner Agent |
| `GET` | `/api/v1/schedule/my-schedule` | Retrieve personalized learning schedule |
| `POST` | `/api/v1/schedule/{id}/complete` | Mark schedule resource completed |
| `POST` | `/api/v1/tutor/chat` | RAG Tutor query with source citations |
| `GET` | `/api/v1/assessment/post-module/start` | Start post-module test for target topic |
| `POST` | `/api/v1/assessment/post-module/submit` | Evaluator difficulty-weighted mastery update |
| `GET` | `/api/v1/student/resume` | Memory Agent position restoration |
| `GET` | `/api/v1/wellbeing/status` | Active wellbeing alerts & daily load pace |
| `GET` | `/api/v1/wellbeing/question/{id}/hint` | Pedagogical hint (unlocked after 2 errors) |
| `GET` | `/api/v1/student/progress-report` | Full per-topic mastery and syllabus progress report |

---

## 🛡️ Pedagogical Rules & Guarantees

1. **Sole Write Authority**: Only the **Memory Agent** is authorized to mutate persistent mastery and schedule status records in PostgreSQL, guaranteeing state consistency.
2. **Deterministic Wellbeing**: Cognitive fatigue and pacing rules are 100% deterministic (NO sentiment models or LLM hallucinations).
3. **Retrieval Grounding**: RAG similarity threshold is strictly enforced ($\ge 0.65$ cosine similarity). Queries below threshold fall back to allowlisted Wikipedia articles with an explicit `[Web source]` badge.
