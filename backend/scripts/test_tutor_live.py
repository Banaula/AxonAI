import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.agents.tutor.agent import run_tutor_agent

def test_tutor():
    print("=" * 70)
    print("TEST 1: KNOWLEDGE BASE RAG QUERY")
    print("Question: Explain page fault handling and demand paging")
    print("=" * 70)
    res1 = run_tutor_agent("Explain page fault handling and demand paging", topic_id=None, mode="explain")
    print(f"Path taken: {res1.get('source_path')}")
    print(f"Top similarity score: {res1.get('best_similarity_score'):.4f}")
    print(f"Citations ({len(res1.get('citations', []))}):")
    for c in res1.get('citations', []):
        print(f" - {c.get('label')} ({c.get('source_url_or_filename')})")
    print("\nAnswer preview (first 300 chars):")
    print(res1.get('answer', '')[:300] + "...\n")

    print("=" * 70)
    print("TEST 2: ONLINE WEB FALLBACK QUERY")
    print("Question: What is Raft consensus algorithm and leader election?")
    print("=" * 70)
    res2 = run_tutor_agent("What is Raft consensus algorithm and leader election?", topic_id=None, mode="explain")
    print(f"Path taken: {res2.get('source_path')}")
    print(f"Top similarity score: {res2.get('best_similarity_score'):.4f}")
    print(f"Citations ({len(res2.get('citations', []))}):")
    for c in res2.get('citations', []):
        print(f" - {c.get('label')} ({c.get('source_url_or_filename')})")
    print("\nAnswer preview (first 300 chars):")
    print(res2.get('answer', '')[:300] + "...\n")

if __name__ == "__main__":
    test_tutor()
