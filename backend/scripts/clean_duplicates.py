import hashlib
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.retrieval import retrieval_service

def clean_old():
    # Generate potential IDs for the old operating_systems_notes.txt
    old_ids = [
        f"kb_{hashlib.sha256(f'operating_systems_notes.txt:{i}'.encode()).hexdigest()[:20]}"
        for i in range(15)
    ]
    print(f"Deleting {len(old_ids)} potential old IDs...")
    try:
        retrieval_service.index.delete(ids=old_ids)
        print("Successfully cleaned old vector IDs from Pinecone!")
    except Exception as e:
        print("Delete error:", e)

    stats = retrieval_service.index.describe_index_stats()
    print("Pinecone current vector count:", stats.total_vector_count)

if __name__ == "__main__":
    clean_old()
