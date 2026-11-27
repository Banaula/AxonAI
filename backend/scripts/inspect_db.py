import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.config import settings
from app.core.database import SessionLocal, engine
from sqlalchemy import text
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.models.tracking import Assessment, Attempt, MasteryRecord, LearningSchedule, WellbeingEvent

def inspect_neon_database():
    print("=" * 70)
    print("         AXONAI - NEON POSTGRESQL DATABASE INSPECTOR")
    print("=" * 70)
    
    # Hide password in displayed URL
    uri = settings.SQLALCHEMY_DATABASE_URI
    if "@" in uri:
        prefix, host_part = uri.split("@", 1)
        safe_uri = prefix.split("://")[0] + "://****:****@" + host_part
    else:
        safe_uri = uri
    print(f"\n[+] Connected to: {safe_uri}\n")

    db = SessionLocal()
    try:
        # Check raw PostgreSQL version
        res = db.execute(text("SELECT version();")).scalar()
        print(f"[+] PostgreSQL Engine: {res}\n")

        print("-" * 70)
        print("TABLE SUMMARY & ROW COUNTS:")
        print("-" * 70)
        
        tables = [
            ("students", Student),
            ("subjects", Subject),
            ("topics", Topic),
            ("questions", Question),
            ("assessments", Assessment),
            ("attempts", Attempt),
            ("mastery_records", MasteryRecord),
            ("learning_schedules", LearningSchedule),
            ("wellbeing_events", WellbeingEvent)
        ]

        for table_name, model in tables:
            try:
                count = db.query(model).count()
                print(f"  • {table_name:<24} : {count:>5} rows")
            except Exception as e:
                print(f"  • {table_name:<24} : Error reading ({e})")

        print("\n" + "-" * 70)
        print("REGISTERED STUDENTS (users table):")
        print("-" * 70)
        students = db.query(Student).all()
        if students:
            for s in students:
                print(f"  ID: {s.id:<3} | Name: {s.name:<20} | Email: {s.email}")
        else:
            print("  (No students registered yet)")

        print("\n" + "-" * 70)
        print("SUBJECTS & TOPIC COUNTS:")
        print("-" * 70)
        subjects = db.query(Subject).all()
        if subjects:
            for subj in subjects:
                t_count = db.query(Topic).filter(Topic.subject_id == subj.id).count()
                q_count = db.query(Question).join(Topic).filter(Topic.subject_id == subj.id).count()
                print(f"  ID: {subj.id:<3} | {subj.name:<38} | Topics: {t_count:>3} | MCQs: {q_count:>3}")
        else:
            print("  (No subjects loaded)")

        print("\n" + "-" * 70)
        print("RECENT ASSESSMENTS TAKEN:")
        print("-" * 70)
        assessments = db.query(Assessment).order_by(Assessment.created_at.desc()).limit(5).all()
        if assessments:
            for a in assessments:
                score_str = f"{a.score:.1%}" if a.score is not None else "In Progress"
                print(f"  Assessment #{a.id:<3} | Type: {a.type:<12} | Score: {score_str:<12} | Date: {a.created_at}")
        else:
            print("  (No assessments taken yet)")

        print("\n" + "=" * 70)
        print(" [✓] Neon PostgreSQL is connected, healthy, and persisting data!")
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"\n[!] Connection Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    inspect_neon_database()
