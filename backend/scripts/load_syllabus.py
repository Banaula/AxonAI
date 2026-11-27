import os
import sys
import json
import argparse
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.syllabus import Subject, Topic

def load_syllabus(file_path: str):
    file_path = Path(file_path)
    if not file_path.exists():
        print(f"Error: File {file_path} does not exist.")
        sys.exit(1)

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    subject_name = data["subject"]
    description = data.get("description", "")
    units = data.get("units", [])

    db = SessionLocal()
    try:
        # 1. Get or create Subject
        subject = db.query(Subject).filter(Subject.name == subject_name).first()
        if not subject:
            subject = Subject(name=subject_name, description=description)
            db.add(subject)
            db.commit()
            db.refresh(subject)
            print(f"Created Subject: {subject.name} (ID: {subject.id})")
        else:
            subject.description = description
            db.commit()
            print(f"Found existing Subject: {subject.name} (ID: {subject.id})")

        # 2. Pass 1: Upsert Topics (without prerequisite links yet)
        topic_map = {} # name -> Topic object
        for unit_data in units:
            unit_name = unit_data["unit"]
            for t_data in unit_data["topics"]:
                topic_name = t_data["name"]
                order_index = t_data["order_index"]

                topic = db.query(Topic).filter(
                    Topic.subject_id == subject.id,
                    Topic.name == topic_name
                ).first()

                if not topic:
                    topic = Topic(
                        subject_id=subject.id,
                        name=topic_name,
                        unit=unit_name,
                        order_index=order_index,
                        prerequisite_topic_id=None
                    )
                    db.add(topic)
                else:
                    topic.unit = unit_name
                    topic.order_index = order_index

                topic_map[topic_name] = topic

        db.commit()

        # Refresh all topics to get assigned database IDs
        for topic in topic_map.values():
            db.refresh(topic)

        # 3. Pass 2: Resolve prerequisite_topic_id links
        for unit_data in units:
            for t_data in unit_data["topics"]:
                topic_name = t_data["name"]
                prereq_name = t_data.get("prerequisite_topic_name")

                topic = topic_map.get(topic_name)
                if topic and prereq_name:
                    prereq_topic = topic_map.get(prereq_name)
                    if prereq_topic:
                        topic.prerequisite_topic_id = prereq_topic.id
                    else:
                        print(f"Warning: Prerequisite topic '{prereq_name}' not found for '{topic_name}'")
                elif topic and not prereq_name:
                    topic.prerequisite_topic_id = None

        db.commit()

        # 4. Display loaded syllabus tree
        print("\n" + "="*70)
        print(f" SYLLABUS TREE LOADED FOR: {subject.name}")
        print("="*70)
        loaded_topics = db.query(Topic).filter(Topic.subject_id == subject.id).order_index_desc() if hasattr(Topic, "order_index_desc") else db.query(Topic).filter(Topic.subject_id == subject.id).order_by(Topic.order_index).all()
        
        current_unit = None
        for t in loaded_topics:
            if t.unit != current_unit:
                current_unit = t.unit
                print(f"\n[{current_unit}]")
            prereq_str = f" (Prerequisite Topic ID: {t.prerequisite_topic_id})" if t.prerequisite_topic_id else " (No prerequisite)"
            print(f"  {t.order_index}. [Topic ID: {t.id}] {t.name}{prereq_str}")

        print("\n" + "="*70)
        print(f"Total topics loaded: {len(loaded_topics)}")
        print("="*70)

    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load approved syllabus JSON into PostgreSQL")
    parser.add_argument("--file", type=str, default="../../data/syllabus_os.json", help="Path to approved syllabus JSON file")
    args = parser.parse_args()

    load_syllabus(args.file)
