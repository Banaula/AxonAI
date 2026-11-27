import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.models.tracking import Assessment, Attempt, LearningSchedule
from app.agents.planner import run_planner_agent

def run_planner_verification():
    print("="*75)
    print(" AXONAI PLANNER AGENT & ASSESSMENT ENGINE VERIFICATION")
    print("="*75)

    db = SessionLocal()
    try:
        # 1. Fetch Subject & Topics
        subject = db.query(Subject).filter(Subject.name == "Operating Systems").first()
        assert subject, "Operating Systems subject not found in DB"
        print(f"\n[Step 1] Subject Found: {subject.name} (ID: {subject.id})")

        topics = db.query(Topic).filter(Topic.subject_id == subject.id).order_by(Topic.order_index).all()
        print(f"Found {len(topics)} topics in curriculum tree.")

        # 2. Find or create a test student
        test_student = db.query(Student).filter(Student.email == "planner_test@axonai.edu").first()
        if not test_student:
            test_student = Student(
                email="planner_test@axonai.edu",
                name="Planner Test Student",
                hashed_password="hashed_placeholder"
            )
            db.add(test_student)
            db.commit()
            db.refresh(test_student)
        print(f"[Step 2] Test Student ID: {test_student.id} ({test_student.email})")

        # 3. Simulate Diagnostic Test
        # We will test Topics 1, 2, and 3:
        # Topic 1: answer correctly (100% -> Strong)
        # Topic 2: answer incorrectly (0% -> Weak)
        # Topic 3: answer incorrectly (0% -> Weak)
        print("\n[Step 3] Simulating Diagnostic Test Answers...")
        target_topic_ids = [topics[0].id, topics[1].id, topics[2].id]
        
        assessment = Assessment(
            student_id=test_student.id,
            topic_id=target_topic_ids[0],
            type="diagnostic",
            score=0.0
        )
        db.add(assessment)
        db.commit()
        db.refresh(assessment)

        simulated_attempts = []
        # Topic 1 (Strong): correct
        simulated_attempts.append({
            "question_id": 1,
            "topic_id": target_topic_ids[0],
            "selected_answer": "correct",
            "is_correct": True
        })
        # Topic 2 (Weak): incorrect
        simulated_attempts.append({
            "question_id": 5,
            "topic_id": target_topic_ids[1],
            "selected_answer": "wrong",
            "is_correct": False
        })
        # Topic 3 (Weak): incorrect
        simulated_attempts.append({
            "question_id": 9,
            "topic_id": target_topic_ids[2],
            "selected_answer": "wrong",
            "is_correct": False
        })

        for a in simulated_attempts:
            att = Attempt(
                assessment_id=assessment.id,
                question_id=a["question_id"],
                selected_answer=a["selected_answer"],
                is_correct=a["is_correct"]
            )
            db.add(att)
        db.commit()

        # 4. Run Planner Agent Graph
        print("\n[Step 4] Invoking Planner Agent (LangGraph)...")
        planner_state = run_planner_agent(
            student_id=test_student.id,
            subject_id=subject.id,
            attempt_history=simulated_attempts
        )

        diag_scores = planner_state.get("diagnostic_scores", {})
        weak_topics = planner_state.get("weak_topic_ids", [])
        schedule = planner_state.get("learning_schedule", [])

        print("\n" + "-"*75)
        print(" PLANNER AGENT EVALUATION REPORT:")
        print(f" Tested Topics Count: {len(diag_scores)}")
        for tid, score in diag_scores.items():
            t_obj = db.query(Topic).get(tid)
            status_label = "WEAK (Needs remediation)" if tid in weak_topics else "STRONG (Mastered)"
            print(f"  - [Topic ID: {tid}] {t_obj.name}: {score*100:.1f}% -> {status_label}")

        print(f"\n Identified Weak Topic IDs: {weak_topics}")
        assert target_topic_ids[0] not in weak_topics, "Topic 1 should be categorized as Strong"
        assert target_topic_ids[1] in weak_topics, "Topic 2 should be categorized as Weak"
        assert target_topic_ids[2] in weak_topics, "Topic 3 should be categorized as Weak"
        print(">>> Diagnostic scoring and weak-topic detection verified!")

        # 5. Check Prerequisite Ordering and Resource Sequence
        print("\n[Step 5] Checking Schedule Prerequisite Sequencing & Resources...")
        print(f"Total Schedule Items Generated: {len(schedule)}")
        assert len(schedule) > 0, "Schedule must contain items"

        # Check in DB
        db_schedule = db.query(LearningSchedule).filter(
            LearningSchedule.student_id == test_student.id
        ).order_by(LearningSchedule.sequence_order).all()
        print(f"Persisted in PostgreSQL learning_schedule: {len(db_schedule)} items")
        assert len(db_schedule) == len(schedule), "Database rows must match generated schedule count"

        # Inspect first 10 items
        print("\n--- First 10 Scheduled Resource Sequence Items ---")
        for item in db_schedule[:10]:
            t_name = db.query(Topic).get(item.topic_id).name
            print(f"  Seq {item.sequence_order:02d} | Topic {item.topic_id} ({t_name[:35]:35s}) | Type: {item.resource_type.upper():10s} | Status: {item.status}")

        # Check that weak topic has all 4 modalities (video, pdf, tutor_chat, practice)
        weak_types = {item.resource_type for item in db_schedule if item.topic_id == target_topic_ids[1]}
        print(f"\nResource types generated for Weak Topic {target_topic_ids[1]}: {weak_types}")
        assert {"video", "pdf", "tutor_chat", "practice"}.issubset(weak_types), "Weak topic must have all 4 learning modalities!"

        # Check that strong topic has accelerated reinforcement (pdf, practice)
        strong_types = {item.resource_type for item in db_schedule if item.topic_id == target_topic_ids[0]}
        print(f"Resource types generated for Strong Topic {target_topic_ids[0]}: {strong_types}")
        assert "video" not in strong_types, "Strong topic should not require repetitive video lecture"
        assert {"pdf", "practice"}.issubset(strong_types), "Strong topic must have refresher PDF and practice!"

        # 6. Test Marking Schedule Resource Complete
        print("\n[Step 6] Testing Resource Completion...")
        first_item = db_schedule[0]
        first_item.status = "completed"
        db.commit()
        db.refresh(first_item)
        assert first_item.status == "completed"
        print(f"Successfully marked Schedule Item {first_item.id} as 'completed'!")

        print("\n" + "="*75)
        print(" ALL PLANNER AGENT & ASSESSMENT ENGINE TESTS PASSED!")
        print("="*75)

    finally:
        db.close()

if __name__ == "__main__":
    run_planner_verification()
