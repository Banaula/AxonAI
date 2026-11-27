import os
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.user import Student
from app.models.syllabus import Topic
from app.models.tracking import MasteryRecord, LearningSchedule
from app.agents.evaluator import run_evaluator_agent
from app.agents.memory import MemoryService

def run_evaluator_memory_integration():
    print("="*75)
    print(" AXONAI EVALUATOR & MEMORY AGENTS INTEGRATION SUITE")
    print("="*75)

    db = SessionLocal()
    try:
        # 1. Identify test student and Topic 2
        student = db.query(Student).filter(Student.email == "planner_test@axonai.edu").first()
        assert student, "Test student not found. Run test_planner.py first."

        topic_2 = db.query(Topic).filter(Topic.id == 2).first()
        assert topic_2, "Topic 2 not found in database."

        print(f"\n[Step 1] Loaded Student: {student.name} (ID: {student.id})")
        print(f"Target Evaluation Topic: '{topic_2.name}' (ID: {topic_2.id})")

        # Clean prior mastery record for topic 2 to test fresh evolution
        db.query(MasteryRecord).filter(
            MasteryRecord.student_id == student.id,
            MasteryRecord.topic_id == topic_2.id
        ).delete()
        db.commit()

        # 2. First Evaluation Run: Partial Success (1 mistake)
        print("\n[Step 2] Executing Post-Module Test Attempt #1...")
        # 3 questions:
        # Easy (weight 1.0): correct
        # Medium (weight 1.5): incorrect (mistake)
        # Hard (weight 2.0): correct
        # Total weight = 4.5 | Earned = 3.0 -> Raw = 0.6667
        attempts_1 = [
            {"is_correct": True, "difficulty": "easy"},
            {"is_correct": False, "difficulty": "medium"},
            {"is_correct": True, "difficulty": "hard"}
        ]

        state_1 = run_evaluator_agent(
            student_id=student.id,
            topic_id=topic_2.id,
            attempts=attempts_1
        )

        record_1 = db.query(MasteryRecord).filter(
            MasteryRecord.student_id == student.id,
            MasteryRecord.topic_id == topic_2.id
        ).first()

        assert record_1 is not None, "Memory Agent must have created mastery_record in PostgreSQL"
        print(f"  Attempt 1 Weighted Score: {state_1['mastery_records']['weighted_score']:.4f}")
        print(f"  Memory Agent Persisted Mastery: {record_1.mastery_score*100:.1f}%")
        print(f"  Mistakes Logged: {record_1.mistake_count}")
        print(f"  Attempts Count: {record_1.attempt_count}")
        self_assert_1 = (record_1.attempt_count == 1 and record_1.mistake_count == 1)
        assert self_assert_1, "Expected attempt 1 and mistake 1"
        print(">>> Attempt #1 successfully evaluated and persisted by Memory Agent!")

        # 3. Second Evaluation Run: Mastery Demonstration (0 mistakes, 100%)
        print("\n[Step 3] Executing Post-Module Test Attempt #2 (After Tutor remediation)...")
        attempts_2 = [
            {"is_correct": True, "difficulty": "easy"},
            {"is_correct": True, "difficulty": "medium"},
            {"is_correct": True, "difficulty": "hard"}
        ]

        state_2 = run_evaluator_agent(
            student_id=student.id,
            topic_id=topic_2.id,
            attempts=attempts_2
        )

        db.refresh(record_1)
        print(f"  Attempt 2 Weighted Score: {state_2['mastery_records']['weighted_score']:.4f}")
        print(f"  Memory Agent Updated Mastery: {record_1.mastery_score*100:.1f}%")
        print(f"  Cumulative Mistakes: {record_1.mistake_count}")
        print(f"  Total Attempts: {record_1.attempt_count}")

        # Expected: 0.4 * 0.6667 + 0.6 * 1.00 = 0.2667 + 0.60 = 0.8667
        assert record_1.attempt_count == 2
        assert record_1.mistake_count == 1 # mistakes did not increase
        assert record_1.mastery_score >= 0.85
        print(">>> Attempt #2 updated mastery with exponential smoothing and verified mastery passing threshold (>70%)!")

        # 4. Check Schedule Auto-Advancement
        print("\n[Step 4] Checking Schedule Position Updates...")
        topic_2_items = db.query(LearningSchedule).filter(
            LearningSchedule.student_id == student.id,
            LearningSchedule.topic_id == topic_2.id
        ).all()
        completed_count = sum(1 for item in topic_2_items if item.status == "completed")
        print(f"  Topic 2 Schedule Items Marked Completed: {completed_count}/{len(topic_2_items)}")
        assert completed_count == len(topic_2_items), "All Topic 2 items should be completed on mastery attainment"

        # 5. Test Resume-Where-You-Left-Off on Login
        print("\n[Step 5] Testing State Restoration on Login (Resume Endpoint)...")
        # Mark Topic 1 remaining practice item completed so we verify transition to Topic 3
        db.query(LearningSchedule).filter(
            LearningSchedule.student_id == student.id,
            LearningSchedule.topic_id == 1
        ).update({"status": "completed"})
        db.commit()

        resume_data = MemoryService.restore_student_position(student_id=student.id)

        next_pos = resume_data.get("resume_position")
        print(f"  Overall Progress: {resume_data['progress_percentage']}%")
        print(f"  Total Scheduled Items: {resume_data['total_scheduled_items']}")
        print(f"  Completed Items: {resume_data['completed_items']}")
        print(f"  Average Mastery: {resume_data['overall_mastery_percentage']}%")

        assert next_pos is not None, "Resume position must identify next pending module"
        print(f"  -> Exact Resume Position:")
        print(f"     Next Topic ID: {next_pos['topic_id']} ({next_pos['topic_name']})")
        print(f"     Next Resource: {next_pos['resource_type'].upper()} ({next_pos['resource_ref']})")
        print(f"     Sequence Order: {next_pos['sequence_order']}")

        # Topic 1 and 2 are finished, next pending must be Topic 3!
        assert next_pos['topic_id'] == 3, f"Expected student to resume at Topic 3, but got Topic {next_pos['topic_id']}"
        print(">>> State restoration accurately pinpointed next module where student left off!")

        print("\n" + "="*75)
        print(" ALL EVALUATOR & MEMORY AGENT INTEGRATION TESTS PASSED!")
        print("="*75)

    finally:
        db.close()

if __name__ == "__main__":
    run_evaluator_memory_integration()
