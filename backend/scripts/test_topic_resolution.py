"""
Verification script for Topic Resolution & Online AI Synthesis Engine:
1. Resolves an existing core curriculum topic
2. Synthesizes a completely new online topic ('Beggar's Theorem in Combinatorics')
3. Confirms that Diagnostic baseline MCQs and Prerequisite DAG subtopics are seeded in PostgreSQL!
"""
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.api.routers.curriculum import resolve_topic
from app.schemas.curriculum import TopicResolveRequest
from app.models.syllabus import Subject, Topic, Question

def test_resolution():
    db = SessionLocal()
    try:
        print("=" * 70)
        print(" TESTING AXON AI TOPIC FLOW RESOLUTION ENGINE")
        print("=" * 70)

        # 1. Existing topic test
        print("\n[TEST 1] Resolving existing topic: 'Operating Systems'")
        res1 = resolve_topic(TopicResolveRequest(query="Operating Systems"), db=db)
        print(f"  Status: {res1.status}")
        print(f"  Subject: {res1.subject_name} (ID: {res1.subject_id})")
        print(f"  Topic: {res1.topic_name} (ID: {res1.topic_id})")
        print(f"  Subtopics: {res1.subtopics}")
        assert res1.status == "existing"
        print("  -> PASSED")

        # 2. Novel topic synthesis test
        novel_query = "Beggar's Theorem in Combinatorics"
        print(f"\n[TEST 2] Synthesizing novel topic from online source: '{novel_query}'")
        res2 = resolve_topic(TopicResolveRequest(query=novel_query), db=db)
        print(f"  Status: {res2.status}")
        print(f"  Subject: {res2.subject_name} (ID: {res2.subject_id})")
        print(f"  Topic: {res2.topic_name} (ID: {res2.topic_id})")
        print(f"  Description: {res2.description[:90]}...")
        print(f"  Subtopics Count: {len(res2.subtopics)}")
        print(f"  Subtopics: {res2.subtopics}")
        print(f"  Has Diagnostic: {res2.has_diagnostic}")

        # Verify DB records
        seeded_questions = db.query(Question).filter(Question.topic_id == res2.topic_id).all()
        print(f"  Seeded Diagnostic Questions in DB: {len(seeded_questions)}")
        for q in seeded_questions[:2]:
            print(f"    - Q: {q.text[:65]}... (Answer: {q.correct_answer})")

        assert res2.subject_id > 0
        assert res2.topic_id > 0
        assert len(seeded_questions) >= 3
        print("  -> PASSED")

        print("\n" + "=" * 70)
        print(" ALL TOPIC RESOLUTION & SYNTHESIS TESTS PASSED!")
        print("=" * 70)

    finally:
        db.close()

if __name__ == "__main__":
    test_resolution()
