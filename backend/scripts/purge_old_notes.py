import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.services.retrieval import retrieval_service

def purge_old():
    res = retrieval_service.index.query(
        vector=[0.0] * 1536,
        top_k=50,
        include_metadata=True
    )
    ids_to_delete = []
    for m in res.matches:
        src = m.metadata.get("source_url_or_filename", "")
        if src == "operating_systems_notes.txt":
            ids_to_delete.append(m.id)

    print(f"Found {len(ids_to_delete)} vectors to delete from operating_systems_notes.txt: {ids_to_delete}")
    if ids_to_delete:
        retrieval_service.index.delete(ids=ids_to_delete)
        print("Deleted!")

if __name__ == "__main__":
    purge_old()
