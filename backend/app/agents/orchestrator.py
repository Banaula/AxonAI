"""
AxonAI Central LangGraph Orchestrator
====================================
Coordinates multi-agent workflows using a shared state schema:
- Tutor Agent (RAG + citations + web fallback)
- Planner Agent (diagnostic evaluation + prerequisite topological scheduling)
- Evaluator Agent (difficulty-weighted post-module scoring)
- Memory Agent (sole write authority for PostgreSQL student state persistence)
"""

from typing import Dict, Any, List
from langgraph.graph import StateGraph, END

from app.agents.state import AgentState
from app.agents.tutor.agent import retrieve_node, route_retrieval, generate_kb_answer_node, web_fallback_node, log_evaluation_node
from app.agents.planner.agent import evaluate_diagnostic_node, build_schedule_node, persist_schedule_node
from app.agents.evaluator.agent import evaluate_post_module_node
from app.agents.memory.agent import memory_writer_node
from app.agents.wellbeing.agent import wellbeing_monitor_node

# Unified Orchestrator Graph Definition
unified_builder = StateGraph(AgentState)

# 1. Tutor nodes
unified_builder.add_node("tutor_retrieve", retrieve_node)
unified_builder.add_node("tutor_kb_answer", generate_kb_answer_node)
unified_builder.add_node("tutor_web_fallback", web_fallback_node)
unified_builder.add_node("tutor_log", log_evaluation_node)

# 2. Planner nodes
unified_builder.add_node("planner_evaluate", evaluate_diagnostic_node)
unified_builder.add_node("planner_build_schedule", build_schedule_node)
unified_builder.add_node("planner_persist", persist_schedule_node)

# 3. Evaluator nodes
unified_builder.add_node("evaluator_score", evaluate_post_module_node)

# 4. Memory node
unified_builder.add_node("memory_writer", memory_writer_node)

# 5. Wellbeing node
unified_builder.add_node("wellbeing_monitor", wellbeing_monitor_node)

# Routing edges for Tutor
unified_builder.add_conditional_edges(
    "tutor_retrieve",
    route_retrieval,
    {
        "generate_kb_answer": "tutor_kb_answer",
        "web_fallback": "tutor_web_fallback"
    }
)
unified_builder.add_edge("tutor_kb_answer", "tutor_log")
unified_builder.add_edge("tutor_web_fallback", "tutor_log")
unified_builder.add_edge("tutor_log", END)

# Edges for Planner
unified_builder.add_edge("planner_evaluate", "planner_build_schedule")
unified_builder.add_edge("planner_build_schedule", "planner_persist")
unified_builder.add_edge("planner_persist", "wellbeing_monitor")

# Edges for Evaluator -> Memory -> Wellbeing
unified_builder.add_edge("evaluator_score", "memory_writer")
unified_builder.add_edge("memory_writer", "wellbeing_monitor")
unified_builder.add_edge("wellbeing_monitor", END)

# Entry point defaults to tutor_retrieve, but specialized graphs are compiled per task
axonai_orchestrator = unified_builder.compile()
