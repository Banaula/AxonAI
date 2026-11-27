import sys
from pathlib import Path
from fastapi.testclient import TestClient

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.main import app
from app.core.security import create_access_token

client = TestClient(app)

def test_api():
    print("=" * 65)
    print("1. Testing /api/v1/tutor/chat WITHOUT TOKEN (Permissive Mode)")
    print("=" * 65)
    res_no_token = client.post("/api/v1/tutor/chat", json={
        "message": "Explain B+ Trees and why they are better than binary trees",
        "question": "Explain B+ Trees and why they are better than binary trees",
        "topic_id": None,
        "mode": "explain"
    })
    print(f"Status Code: {res_no_token.status_code}")
    if res_no_token.status_code == 200:
        data = res_no_token.json()
        print(f"Path: {data.get('source_path')}")
        print(f"Answer Preview: {data.get('answer')[:180]}...")
    else:
        print(f"Error: {res_no_token.text}")

    print("\n" + "=" * 65)
    print("2. Testing /api/v1/tutor/chat WITH TOKEN")
    print("=" * 65)
    token = create_access_token(subject=2)
    res_with_token = client.post(
        "/api/v1/tutor/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": "What is TCP 3-way handshake?",
            "question": "What is TCP 3-way handshake?",
            "topic_id": None,
            "mode": "explain"
        }
    )
    print(f"Status Code: {res_with_token.status_code}")
    if res_with_token.status_code == 200:
        data = res_with_token.json()
        print(f"Path: {data.get('source_path')}")
        print(f"Answer Preview: {data.get('answer')[:180]}...")
    else:
        print(f"Error: {res_with_token.text}")

if __name__ == "__main__":
    test_api()
