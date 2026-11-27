import os
import sys
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import SessionLocal
from app.models.syllabus import Subject, Topic, Question
from app.services.retrieval import retrieval_service
from app.services.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

QUESTION_PROMPT = """You are a senior computer science professor designing multiple-choice assessment questions for B.Tech CSE students.
Generate high quality multiple-choice questions (MCQs) for the specified topic strictly grounded in the provided study context.

Requirements:
1. Generate between 3 and 5 MCQs per topic.
2. For each question, assign a difficulty: 'easy', 'medium', or 'hard'. Include a balanced mix.
3. Provide 4 clear options for each question.
4. Set "correct_answer" to the exact string matching one of the 4 options.
5. Ground the questions strictly on the provided context material.
6. Return ONLY a valid JSON array of question objects, with NO surrounding markdown or extra text:
[
  {
    "text": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "Option A",
    "difficulty": "easy"
  }
]
"""

def generate_questions_for_topic(topic: Topic, subject_name: str, db) -> int:
    print(f"\n---> Generating Questions for Topic {topic.order_index}: '{topic.name}'")

    # 1. Retrieve top chunks for this topic from Pinecone
    chunks = retrieval_service.query_topic_chunks(
        topic_id=topic.id,
        query=f"Core concepts, definitions, mechanisms, and architectural principles of {topic.name}",
        top_k=4
    )

    if not chunks:
        print(f"  [Skip] No chunks found in Pinecone for topic '{topic.name}'. Run ingest_content.py first.")
        return 0

    context_text = "\n\n---\n\n".join([f"Source ({c['source_type']}: {c['source_url_or_filename']}):\n{c['text']}" for c in chunks])

    # 2. Call LLM
    llm = get_llm(temperature=0.2)
    messages = [
        SystemMessage(content=QUESTION_PROMPT),
        HumanMessage(content=f"Topic: {topic.name}\nSubject: {subject_name}\n\nStudy Context:\n{context_text}")
    ]

    response = llm.invoke(messages)
    content = response.content
    if isinstance(content, list):
        content = "".join([part.get("text", "") if isinstance(part, dict) else str(part) for part in content])

    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    try:
        questions_data = json.loads(content)
    except json.JSONDecodeError as e:
        print(f"  [Error] Failed to parse LLM questions as JSON: {e}")
        return 0

    # 3. Insert into database with is_verified=False
    saved_count = 0
    for q_data in questions_data:
        text = q_data.get("text")
        options = q_data.get("options", [])
        correct_answer = q_data.get("correct_answer")
        difficulty = q_data.get("difficulty", "medium").lower()

        if difficulty not in ["easy", "medium", "hard"]:
            difficulty = "medium"

        if not text or len(options) < 2 or correct_answer not in options:
            continue

        # Check if identical question already exists for this topic
        existing = db.query(Question).filter(
            Question.topic_id == topic.id,
            Question.text == text
        ).first()

        if not existing:
            q = Question(
                topic_id=topic.id,
                text=text,
                options=options,
                correct_answer=correct_answer,
                difficulty=difficulty,
                is_verified=False # Flagged unverified until developer reviews
            )
            db.add(q)
            saved_count += 1

    db.commit()
    print(f"  Saved {saved_count} unverified questions to database for review.")
    return saved_count

def run_question_generation(subject_name: str = "Operating Systems", max_topics: Optional[int] = None):
    db = SessionLocal()
    try:
        subject = db.query(Subject).filter(Subject.name == subject_name).first()
        if not subject:
            print(f"Error: Subject '{subject_name}' not found.")
            sys.exit(1)

        topics = db.query(Topic).filter(Topic.subject_id == subject.id).order_by(Topic.order_index).all()
        if max_topics:
            topics = topics[:max_topics]

        print("="*70)
        print(f" GENERATING QUESTIONS FOR: {subject.name}")
        print(f" Processing topics: {len(topics)}")
        print("="*70)

        total_questions = 0
        for topic in topics:
            count = generate_questions_for_topic(topic, subject.name, db)
            total_questions += count

        print("\n" + "="*70)
        print(f" QUESTION GENERATION COMPLETE")
        print(f" Total questions created (flagged unverified): {total_questions}")
        print("="*70)
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate MCQs for topics from ingested Pinecone chunks")
    parser.add_argument("--subject", type=str, default="Operating Systems", help="Subject name")
    parser.add_argument("--max-topics", type=int, default=None, help="Limit number of topics (optional)")
    args = parser.parse_args()

    run_question_generation(args.subject, args.max_topics)
