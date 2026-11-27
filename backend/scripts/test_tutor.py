import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.config import settings
from app.agents.tutor import run_tutor_agent

def test_tutor_agent():
    print("="*75)
    print(" AXONAI TUTOR AGENT VERIFICATION SUITE")
    print(f" LLM Provider: {settings.LLM_PROVIDER} ({settings.LLM_MODEL})")
    print(f" Configured Similarity Threshold: {settings.TUTOR_SIMILARITY_THRESHOLD}")
    print("="*75)

    # TEST CASE 1: In-Domain Query (Knowledge Base Path)
    # Topic 1: Operating System Functions, Types and Architecture
    print("\n" + "-"*75)
    print(" [TEST 1] In-Domain Query -> Expecting KNOWLEDGE_BASE Path")
    print("-" * 75)
    q1 = "What is the operating system kernel and what are its primary responsibilities?"
    print(f"Query: '{q1}' (Topic ID: 1)")
    
    result_kb = run_tutor_agent(query=q1, topic_id=1)
    
    print(f"\n[Result 1] Path Taken: {result_kb.get('source_path')}")
    print(f"[Result 1] Best Similarity Score: {result_kb.get('best_similarity_score', 0):.4f}")
    print(f"[Result 1] Citations Count: {len(result_kb.get('citations', []))}")
    for c in result_kb.get('citations', []):
        print(f"   -> [{c['label']}] {c['source_url_or_filename']}")
    print(f"\n[Result 1] Answer Excerpt:\n{result_kb.get('answer', '')[:350]}...\n")
    
    assert result_kb.get('source_path') == 'knowledge_base', f"Expected knowledge_base, got {result_kb.get('source_path')}"
    assert result_kb.get('best_similarity_score') >= settings.TUTOR_SIMILARITY_THRESHOLD
    print(">>> TEST 1 PASSED: Knowledge Base path successfully activated with citations!\n")

    # TEST CASE 2: Low-Relevance Query for Topic 1 -> Expecting WEB_FALLBACK Path
    # Asking something about Quantum Computing / Superconductors under OS Topic 1
    print("\n" + "-"*75)
    print(" [TEST 2] Out-of-Domain Query -> Expecting WEB_FALLBACK Path")
    print("-" * 75)
    q2 = "Explain the Josephson junction and Cooper pairs in quantum superconducting circuits."
    print(f"Query: '{q2}' (Topic ID: 1)")

    result_web = run_tutor_agent(query=q2, topic_id=1)

    print(f"\n[Result 2] Path Taken: {result_web.get('source_path')}")
    print(f"[Result 2] Best Similarity Score: {result_web.get('best_similarity_score', 0):.4f}")
    print(f"[Result 2] Citations Count: {len(result_web.get('citations', []))}")
    for c in result_web.get('citations', []):
        print(f"   -> [{c['label']}] {c['source_url_or_filename']}")
    print(f"\n[Result 2] Answer Excerpt:\n{result_web.get('answer', '')[:350]}...\n")

    assert result_web.get('source_path') == 'web_fallback', f"Expected web_fallback, got {result_web.get('source_path')}"
    assert any("Web source" in c.get('label', '') for c in result_web.get('citations', []))
    print(">>> TEST 2 PASSED: Web Fallback path successfully activated with 'Web source' citation!\n")

    print("="*75)
    print(" ALL TUTOR AGENT TESTS COMPLETED SUCCESSFULLY!")
    print("="*75)

if __name__ == "__main__":
    test_tutor_agent()
