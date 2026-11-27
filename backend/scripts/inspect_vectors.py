import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.retrieval import retrieval_service

def inspect():
    # Query with dummy zero vector or broad query to inspect metadata
    res = retrieval_service.index.query(
        vector=[0.0] * 1536,
        top_k=50,
        include_metadata=True
    )
    sources = {}
    for m in res.matches:
        src = m.metadata.get("source_url_or_filename", "unknown")
        sources[src] = sources.get(src, 0) + 1

    print("Pinecone Vector Sources Distribution:")
    for src, count in sorted(sources.items()):
        print(f" - {src}: {count} vectors")

if __name__ == "__main__":
    inspect()
