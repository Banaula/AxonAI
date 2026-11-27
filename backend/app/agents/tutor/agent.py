import re
import logging
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.config import settings
from app.agents.state import AgentState, Citation
from app.services.retrieval import retrieval_service
from app.services.llm import get_llm
from app.core.database import SessionLocal
from app.models.syllabus import Topic

logger = logging.getLogger("axonai.tutor")

# Comprehensive pattern matching for conversational greetings and common pleasantries
GREETING_PATTERN = re.compile(
    r'^(h+e+l+l*o+|h+i+|h+e+y+|h+l+o+|h+o+l+a+|y+o+|s+u+p+|greetings|'
    r'good\s+(morning|afternoon|evening|day|night)|namaste|salaam|'
    r'who\s+are\s+you|what\s+can\s+you\s+do|how\s+are\s+you|help\s+me|start|'
    r'thank\s+you|thanks|thx|ok|okay|bye|goodbye)[\s!.,?]*$',
    re.IGNORECASE
)

AXON_TUTOR_SYSTEM_PROMPT = """You are Axon Neural Coach, an elite, highly capable AI Academic Mentor & Learning Companion.
You behave like a modern, responsive AI chatbot (similar to ChatGPT and Gemini) tailored for students and learners across all academic disciplines.

### Core Directives:
1. **Adaptive & Universal**: Answer ANY question asked to you—spanning any subject, computer science, mathematics, quantitative aptitude, reasoning, sciences, coding, or custom topics from uploaded notes.
2. **Intuitive & Clear**: Use crisp real-world analogies where helpful. If the student asks to "explain like I am 10 years old", use delightful everyday language.
3. **Structured Explanations**: Use clean formatting with bold headings, numbered steps, and syntax-highlighted code where appropriate.
4. **Engaging Socratic Tone**: Conclude with a short, friendly checkpoint question, next step, or follow-up problem to test their understanding.
5. **Fast & High-Value**: Be direct, accurate, and concise. Avoid unnecessary preamble or excessive filler text.
"""

def retrieve_node(state: AgentState) -> Dict[str, Any]:
    """Retrieves top relevant chunks from Pinecone vector index (uploaded document or syllabus)."""
    query = state.get("query", "")
    topic_id = state.get("topic_id")
    uploaded_filename = state.get("uploaded_filename")

    # Fast check: If query is very generic/short conversational, skip vector search
    words = query.strip().split()
    if len(words) <= 2 and query.lower() in ["hi", "hello", "hlo", "hey", "help", "thanks", "ok"]:
        return {
            "retrieved_chunks": [],
            "best_similarity_score": 0.0,
        }

    unique_chunks = []
    # 1. Document-Scoped RAG: If student has an active uploaded document, query only that document
    if uploaded_filename:
        try:
            doc_chunks = retrieval_service.query_uploaded_doc_chunks(
                filename=uploaded_filename,
                query=query,
                top_k=4,
                student_id=state.get("student_id")
            )
            for c in doc_chunks:
                unique_chunks.append(c)
        except Exception as e:
            logger.warning(f"[Tutor RAG] Uploaded doc vector search error for '{uploaded_filename}': {e}")

    # 2. Pre-Indexed Syllabus RAG: If no uploaded doc active, query core curriculum index
    if not uploaded_filename:
        try:
            raw_chunks = retrieval_service.query_topic_chunks(topic_id=topic_id, query=query, top_k=4)
        except Exception as e:
            logger.warning(f"[Tutor RAG] Vector search error: {e}")
            raw_chunks = []

        seen_fingerprints = set()
        for c in raw_chunks:
            text_fingerprint = "".join(c.get("text", "")[:100].lower().split())
            if not text_fingerprint or text_fingerprint in seen_fingerprints:
                continue
            seen_fingerprints.add(text_fingerprint)
            unique_chunks.append(c)

    best_score = max([c["score"] for c in unique_chunks], default=0.0)

    logger.info(
        f"[Tutor RAG] Query: '{query}' | uploaded_filename: {uploaded_filename} | topic_id: {topic_id} | Chunks: {len(unique_chunks)} | Top score: {best_score:.4f}"
    )

    return {
        "retrieved_chunks": unique_chunks[:3],
        "best_similarity_score": best_score,
    }

def route_retrieval(state: AgentState) -> str:
    """
    Decides whether to generate grounded answer from Pinecone KB
    or directly generate answer using the LLM's comprehensive reasoning.
    Threshold: settings.TUTOR_SIMILARITY_THRESHOLD (default 0.52)
    """
    score = state.get("best_similarity_score", 0.0)
    chunks = state.get("retrieved_chunks", [])
    uploaded_filename = state.get("uploaded_filename")

    # If querying an active uploaded document and we found relevant chunks, always ground in notes
    if uploaded_filename and chunks and score >= 0.35:
        return "generate_kb_answer"

    threshold = getattr(settings, "TUTOR_SIMILARITY_THRESHOLD", 0.52)
    if chunks and score >= threshold:
        return "generate_kb_answer"
    return "direct_ai_answer"

def generate_kb_answer_node(state: AgentState) -> Dict[str, Any]:
    """Generates grounded answer using strictly the Pinecone knowledge base chunks with verified citations."""
    query = state.get("query", "")
    chunks = state.get("retrieved_chunks", [])
    mode = (state.get("mode") or "explain").lower()
    uploaded_filename = state.get("uploaded_filename")
    is_uploaded_doc = bool(uploaded_filename and any(c.get("source_type") == "uploaded_pdf" for c in chunks))

    llm = get_llm(temperature=0.3)

    context_str = "\n\n---\n\n".join([
        f"[Source: {c['source_url_or_filename']} ({c['source_type']})] (Similarity: {c['score']:.4f})\n{c['text']}"
        for c in chunks
    ])

    mode_instruction = ""
    if mode == "overview":
        mode_instruction = "\nMODE: OVERVIEW - Provide a concise conceptual summary highlighting the core intuition and main use cases in 2-3 clear paragraphs."
    elif mode == "reasoning":
        mode_instruction = "\nMODE: REASONING - Provide a rigorous, step-by-step logical breakdown of how and why this mechanism works."
    elif mode in ["deep_dive", "deep_explanation"]:
        mode_instruction = "\nMODE: DEEP DIVE - Provide a comprehensive architectural analysis with practical code examples and engineering trade-offs."
    elif mode == "quiz":
        mode_instruction = "\nMODE: QUIZ ME - Formulate a targeted technical question with 4 options to test the student's mastery."

    if is_uploaded_doc:
        grounding_title = f"Verified Student Uploaded Lecture Notes / Slides ({uploaded_filename}):"
        doc_instruction = (
            "\n### Directives for Uploaded Notes:\n"
            "- Ground your explanation directly and faithfully in the student's uploaded notes/slides provided below.\n"
            "- Reference specific pages or slides when citing concepts.\n"
            "- If the student asks something covered in their notes, synthesize the answer directly from them."
        )
        system_content = AXON_TUTOR_SYSTEM_PROMPT + doc_instruction + mode_instruction
    else:
        grounding_title = "Verified Course Textbook Grounding:"
        system_content = AXON_TUTOR_SYSTEM_PROMPT + mode_instruction

    messages = [
        SystemMessage(content=system_content),
        HumanMessage(content=f"Student Question: {query}\n\n{grounding_title}\n{context_str}\n\nExplain clearly and cite the concepts accurately.")
    ]

    response = llm.invoke(messages)
    answer_text = response.content if hasattr(response, "content") else str(response)

    citations: List[Citation] = []
    seen_sources = set()
    for c in chunks:
        source_key = c['source_url_or_filename']
        if source_key not in seen_sources:
            seen_sources.add(source_key)
            if is_uploaded_doc:
                label = f"📄 Your Notes: {source_key}"
            else:
                label = f"Verified Syllabus: {source_key}"
            citations.append({
                "source_type": c["source_type"],
                "source_url_or_filename": source_key,
                "label": label,
                "text_snippet": c["text"][:160] + "..."
            })

    return {
        "answer": answer_text,
        "citations": citations,
        "source_path": "uploaded_pdf" if is_uploaded_doc else "knowledge_base"
    }

def direct_ai_answer_node(state: AgentState) -> Dict[str, Any]:
    """
    Direct high-speed generative answer for open topics, aptitude, math,
    coding challenges, and general queries outside pre-indexed core CS syllabi.
    """
    query = state.get("query", "")
    topic_id = state.get("topic_id")
    mode = (state.get("mode") or "explain").lower()

    topic_name = None
    if topic_id:
        db = SessionLocal()
        try:
            topic = db.query(Topic).filter(Topic.id == topic_id).first()
            if topic:
                topic_name = topic.name
        finally:
            db.close()

    llm = get_llm(temperature=0.3)

    mode_instruction = ""
    if mode == "overview":
        mode_instruction = "\nMODE: OVERVIEW - Provide a crisp, high-level summary in 2-3 clear paragraphs."
    elif mode == "reasoning":
        mode_instruction = "\nMODE: REASONING - Provide a step-by-step analytical breakdown."
    elif mode in ["deep_dive", "deep_explanation"]:
        mode_instruction = "\nMODE: DEEP DIVE - Provide a detailed breakdown with practical code or problem solutions."

    topic_context = f"\nTopic Context: {topic_name}" if topic_name else ""

    messages = [
        SystemMessage(content=AXON_TUTOR_SYSTEM_PROMPT + mode_instruction),
        HumanMessage(content=f"Student Question: {query}{topic_context}\n\nAnswer directly, clearly, and helpfully as an expert AI tutor.")
    ]

    response = llm.invoke(messages)
    answer_text = response.content if hasattr(response, "content") else str(response)

    return {
        "answer": answer_text,
        "citations": [],
        "source_path": "direct_ai"
    }

def log_evaluation_node(state: AgentState) -> Dict[str, Any]:
    """Logs retrieval score and which path was taken for monitoring and analysis."""
    topic_id = state.get("topic_id")
    best_score = state.get("best_similarity_score", 0.0)
    source_path = state.get("source_path", "unknown")
    query = state.get("query", "")

    log_entry = (
        f"[Tutor Audit Log] Topic ID: {topic_id} | "
        f"Score: {best_score:.4f} | "
        f"Path: {source_path.upper()} | "
        f"Query: '{query}'"
    )
    logger.info(log_entry)
    return {}

# Build the LangGraph StateGraph
builder = StateGraph(AgentState)

builder.add_node("retrieve", retrieve_node)
builder.add_node("generate_kb_answer", generate_kb_answer_node)
builder.add_node("direct_ai_answer", direct_ai_answer_node)
builder.add_node("log_evaluation", log_evaluation_node)

builder.set_entry_point("retrieve")

builder.add_conditional_edges(
    "retrieve",
    route_retrieval,
    {
        "generate_kb_answer": "generate_kb_answer",
        "direct_ai_answer": "direct_ai_answer"
    }
)

builder.add_edge("generate_kb_answer", "log_evaluation")
builder.add_edge("direct_ai_answer", "log_evaluation")
builder.add_edge("log_evaluation", END)

tutor_agent_graph = builder.compile()

def run_tutor_agent(
    query: str,
    topic_id: int = None,
    student_id: int = None,
    mode: str = "explain",
    uploaded_filename: str = None
) -> AgentState:
    """Helper function to execute the Tutor agent graph with instant conversational handling and document-scoped RAG."""
    raw_query = (query or "").strip()
    cleaned = raw_query.lower()

    # Fast conversational greeting handler (< 0.01s response time, zero API calls)
    if GREETING_PATTERN.match(cleaned):
        if any(w in cleaned for w in ["thank", "thx"]):
            greeting_body = (
                "You're very welcome! 🙌 Keep up the great work.\n\n"
                "What concept, algorithm, or practice question should we tackle next?"
            )
        elif any(w in cleaned for w in ["bye", "goodbye"]):
            greeting_body = (
                "Great session today! 🚀 Review your notes and keep up the momentum. "
                "I'll be right here whenever you're ready to learn more."
            )
        elif any(w in cleaned for w in ["who are you", "what can you do"]):
            greeting_body = (
                "I am **Axon Neural Coach**, your universal AI Academic Mentor & Learning Companion! ⚡\n\n"
                "Here is what I can do for you:\n"
                "- 📚 **Master any academic topic or curriculum** with structured explanations and grounded knowledge\n"
                "- 📄 **Ground answers in your uploaded notes & slides** (PDF Notes & RAG)\n"
                "- 💡 **Break down complex concepts** using intuitive analogies (\"explain like I'm 10\")\n"
                "- 🧩 **Practice Aptitude, Logic & Problem Solving**\n"
                "- 💻 **Code, debug, and trace system mechanics**\n\n"
                "What would you like to explore today?"
            )
        else:
            greeting_body = (
                "Hello! 👋 Welcome to your **Axon Neural Coach** session.\n\n"
                "I'm here to help you master any subject, understand complex concepts, analyze uploaded notes, and solve problems step by step.\n\n"
                "### What would you like to explore today?\n"
                "- 🌟 **Break down an abstract concept** with an intuitive real-world analogy\n"
                "- 📄 **Ask questions from your uploaded notes & slides** using the paperclip 📎 button below\n"
                "- 🧩 **Practice Aptitude, Problem Solving & Logic**\n"
                "- 💻 **Inspect technical mechanics or code** under the hood\n"
                "- 🎯 **Test your knowledge** with a quick conceptual check\n\n"
                "Ask any question or pick a topic to get started!"
            )

        return {
            "query": query,
            "topic_id": topic_id,
            "student_id": student_id,
            "uploaded_filename": uploaded_filename,
            "mode": mode or "explain",
            "retrieved_chunks": [],
            "best_similarity_score": 1.0,
            "citations": [],
            "source_path": "neural_welcome",
            "answer": greeting_body
        }

    initial_state: AgentState = {
        "query": query,
        "topic_id": topic_id,
        "student_id": student_id,
        "uploaded_filename": uploaded_filename,
        "mode": mode or "explain",
        "retrieved_chunks": [],
        "best_similarity_score": 0.0,
        "citations": [],
        "answer": "",
        "source_path": ""
    }
    result = tutor_agent_graph.invoke(initial_state)
    return result
