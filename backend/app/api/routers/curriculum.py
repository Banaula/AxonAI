import re
import json
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.api.deps import get_current_user, get_optional_current_user
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.schemas.curriculum import (
    SubjectResponse,
    TopicResponse,
    TopicDetailResponse,
    SyllabusLoadRequest,
    TopicResolveRequest,
    TopicResolveResponse
)
from app.services.llm import get_llm
from langchain_core.messages import SystemMessage

logger = logging.getLogger("axonai.curriculum.api")

router = APIRouter()

@router.post("/syllabus/load", summary="Load or update a syllabus JSON tree")
def load_syllabus_tree(
    data: SyllabusLoadRequest,
    db: Session = Depends(get_db)
):
    """Loads an approved syllabus tree into PostgreSQL with automatic prerequisite resolution."""
    subject_name = data.subject.strip()
    if not subject_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Subject name cannot be empty")
        
    subject = db.query(Subject).filter(Subject.name == subject_name).first()
    if not subject:
        subject = Subject(name=subject_name, description=data.description or "")
        db.add(subject)
        db.commit()
        db.refresh(subject)
    else:
        subject.description = data.description or subject.description
        db.commit()
        
    topic_map = {}
    for unit_data in data.units:
        unit_name = unit_data.unit
        for t_data in unit_data.topics:
            topic_name = t_data.name.strip()
            topic = db.query(Topic).filter(Topic.subject_id == subject.id, Topic.name == topic_name).first()
            if not topic:
                topic = Topic(
                    subject_id=subject.id,
                    name=topic_name,
                    unit=unit_name,
                    order_index=t_data.order_index
                )
                db.add(topic)
            else:
                topic.unit = unit_name
                topic.order_index = t_data.order_index
            topic_map[topic_name] = topic
    db.commit()
    
    for topic in topic_map.values():
        db.refresh(topic)
        
    for unit_data in data.units:
        for t_data in unit_data.topics:
            topic_name = t_data.name.strip()
            prereq_name = t_data.prerequisite_topic_name
            topic = topic_map.get(topic_name)
            if topic and prereq_name:
                prereq_topic = topic_map.get(prereq_name.strip())
                if prereq_topic:
                    topic.prerequisite_topic_id = prereq_topic.id
            elif topic:
                topic.prerequisite_topic_id = None
    db.commit()
    
    total_topics = db.query(Topic).filter(Topic.subject_id == subject.id).count()
    return {
        "status": "success",
        "message": f"Successfully loaded syllabus for '{subject.name}' with {total_topics} topics.",
        "subject_id": subject.id,
        "subject_name": subject.name,
        "total_topics": total_topics
    }

@router.get("/subjects", response_model=List[SubjectResponse], summary="List all available subjects")
def list_subjects(
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """Returns all subjects available in the syllabus tree."""
    subjects = db.query(Subject).all()
    return subjects

@router.get("/subjects/{subject_id}/topics", response_model=List[TopicResponse], summary="List topics for a subject")
def list_topics(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """Returns ordered topics for a subject with prerequisite links."""
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")

    topics = db.query(Topic).filter(Topic.subject_id == subject_id).order_by(Topic.order_index).all()
    return topics

@router.get("/topics/{topic_id}", response_model=TopicDetailResponse, summary="Get topic details and prerequisites")
def get_topic_detail(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """Returns specific topic details, prerequisite topic name, and question counts."""
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    prereq_name = None
    if topic.prerequisite_topic_id:
        prereq = db.query(Topic).filter(Topic.id == topic.prerequisite_topic_id).first()
        if prereq:
            prereq_name = prereq.name

    q_count = db.query(Question).filter(Question.topic_id == topic_id).count()

    return TopicDetailResponse(
        id=topic.id,
        subject_id=topic.subject_id,
        name=topic.name,
        unit=topic.unit,
        order_index=topic.order_index,
        prerequisite_topic_id=topic.prerequisite_topic_id,
        prerequisite_topic_name=prereq_name,
        question_count=q_count
    )

@router.post("/resolve-topic", response_model=TopicResolveResponse, summary="Resolve or dynamically synthesize a learning module for any topic")
def resolve_topic(
    data: TopicResolveRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_optional_current_user)
):
    """
    Topic Resolution Engine:
    - If topic or subject exists in PostgreSQL, returns existing IDs and syllabus.
    - If topic is not in the database, invokes LLM to synthesize a university-grade module:
      discipline, 3-4 prerequisite subtopics, and 5 diagnostic questions.
    - Saves synthesized subject, topics, and diagnostic questions into PostgreSQL.
    """
    raw_query = data.query.strip()
    if not raw_query:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query cannot be empty")

    # 1. Search existing Topic names
    existing_topic = db.query(Topic).filter(Topic.name.ilike(f"%{raw_query}%")).first()
    if existing_topic:
        subject = db.query(Subject).filter(Subject.id == existing_topic.subject_id).first()
        all_topics = db.query(Topic).filter(Topic.subject_id == existing_topic.subject_id).order_by(Topic.order_index).all()
        return TopicResolveResponse(
            status="existing",
            subject_id=existing_topic.subject_id,
            subject_name=subject.name if subject else "Computer Science",
            topic_id=existing_topic.id,
            topic_name=existing_topic.name,
            description=subject.description or f"Core study topic: {existing_topic.name}",
            learning_objectives=[
                f"Master core mechanics and theoretical models of {existing_topic.name}",
                f"Understand architectural trade-offs and runtime complexities",
                f"Benchmark diagnostic boundaries with baseline assessments"
            ],
            subtopics=[t.name for t in all_topics[:4]],
            has_diagnostic=True
        )

    # 2. Search existing Subject names
    existing_subject = db.query(Subject).filter(Subject.name.ilike(f"%{raw_query}%")).first()
    if existing_subject:
        all_topics = db.query(Topic).filter(Topic.subject_id == existing_subject.id).order_by(Topic.order_index).all()
        first_topic = all_topics[0] if all_topics else None
        return TopicResolveResponse(
            status="existing",
            subject_id=existing_subject.id,
            subject_name=existing_subject.name,
            topic_id=first_topic.id if first_topic else 1,
            topic_name=first_topic.name if first_topic else existing_subject.name,
            description=existing_subject.description or f"Academic discipline: {existing_subject.name}",
            learning_objectives=[
                f"Understand fundamental principles of {existing_subject.name}",
                f"Analyze core algorithms and data flows",
                f"Benchmark knowledge with diagnostic baseline test"
            ],
            subtopics=[t.name for t in all_topics[:4]],
            has_diagnostic=True
        )

    # 3. Dynamic Online / AI Curriculum Synthesis for Novel Topics
    logger.info(f"[Curriculum Engine] Synthesizing online curriculum for custom topic: '{raw_query}'")
    prompt = f"""You are AxonAI's Chief Academic Curriculum Architect and Engineering Professor.
A student wants to study the custom topic: "{raw_query}".
Synthesize a complete university-grade learning module so our Planner, Tutor, and Diagnostic agents can teach them step-by-step.

Return ONLY a valid JSON object matching this schema:
{{
  "subject_name": "Broad Academic Discipline (e.g. Discrete Mathematics, Computer Systems, Machine Learning)",
  "subject_description": "2-sentence overview of this discipline.",
  "topic_name": "Official Title of the Topic",
  "topic_description": "2-3 sentence overview explaining what this concept is and why it matters.",
  "learning_objectives": [
    "Learning objective 1",
    "Learning objective 2",
    "Learning objective 3"
  ],
  "subtopics": [
    {{
      "name": "Subtopic 1: Fundamental Concepts & Definitions",
      "order_index": 1,
      "est_minutes": 30
    }},
    {{
      "name": "Subtopic 2: Core Algorithm / Mathematical Derivation",
      "order_index": 2,
      "est_minutes": 45
    }},
    {{
      "name": "Subtopic 3: Practical Systems Applications & Edge Cases",
      "order_index": 3,
      "est_minutes": 40
    }}
  ],
  "diagnostic_questions": [
    {{
      "text": "Precise conceptual MCQ testing baseline knowledge of this topic",
      "options": ["Option A (Correct)", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A (Correct)",
      "difficulty": "medium"
    }},
    {{
      "text": "Second diagnostic question testing edge cases or mechanics",
      "options": ["Option A (Correct)", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A (Correct)",
      "difficulty": "hard"
    }},
    {{
      "text": "Third diagnostic question testing terminology or core theorem",
      "options": ["Option A (Correct)", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A (Correct)",
      "difficulty": "easy"
    }},
    {{
      "text": "Fourth diagnostic question testing problem-solving",
      "options": ["Option A (Correct)", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A (Correct)",
      "difficulty": "medium"
    }},
    {{
      "text": "Fifth diagnostic question testing trade-offs and complexity",
      "options": ["Option A (Correct)", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A (Correct)",
      "difficulty": "hard"
    }}
  ]
}}
"""

    try:
        llm = get_llm(temperature=0.2)
        response = llm.invoke([SystemMessage(content=prompt)])
        raw_content = response.content if hasattr(response, "content") else str(response)

        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_content.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned)
        data_json = json.loads(cleaned)

        subject_title = data_json.get("subject_name", f"Advanced Studies: {raw_query}")
        subject_desc = data_json.get("subject_description", f"Custom university curriculum module on {raw_query}")
        official_topic_name = data_json.get("topic_name", raw_query)
        topic_desc = data_json.get("topic_description", f"Foundational and advanced analysis of {raw_query}")
        learning_objectives = data_json.get("learning_objectives", [
            f"Master core principles of {official_topic_name}",
            f"Understand analytical derivations and mechanics",
            f"Benchmark knowledge with diagnostic evaluation"
        ])

        # 4. Save into PostgreSQL
        subject = db.query(Subject).filter(Subject.name == subject_title).first()
        if not subject:
            subject = Subject(name=subject_title, description=subject_desc)
            db.add(subject)
            db.commit()
            db.refresh(subject)

        # Create subtopics with prerequisite chain
        subtopic_data_list = data_json.get("subtopics", [])
        if not subtopic_data_list:
            subtopic_data_list = [
                {"name": f"{official_topic_name}: Core Fundamentals", "order_index": 1, "est_minutes": 35},
                {"name": f"{official_topic_name}: Advanced Mechanics", "order_index": 2, "est_minutes": 45},
                {"name": f"{official_topic_name}: Problem Solving & Applications", "order_index": 3, "est_minutes": 40}
            ]

        created_topics = []
        prev_topic_id = None
        for s_item in subtopic_data_list:
            st_name = s_item.get("name", f"{official_topic_name} Module")
            t = db.query(Topic).filter(Topic.subject_id == subject.id, Topic.name == st_name).first()
            if not t:
                t = Topic(
                    subject_id=subject.id,
                    name=st_name,
                    unit=f"Unit 1: {official_topic_name}",
                    order_index=s_item.get("order_index", 1),
                    prerequisite_topic_id=prev_topic_id
                )
                db.add(t)
                db.commit()
                db.refresh(t)
            prev_topic_id = t.id
            created_topics.append(t)

        primary_topic = created_topics[0] if created_topics else None
        primary_topic_id = primary_topic.id if primary_topic else 1

        # Save diagnostic questions
        diag_qs = data_json.get("diagnostic_questions", [])
        for q_item in diag_qs:
            q_text = q_item.get("text", "")
            if not q_text:
                continue
            options = q_item.get("options", ["Option 1", "Option 2", "Option 3", "Option 4"])
            correct = q_item.get("correct_answer", options[0])
            diff = q_item.get("difficulty", "medium")

            q_obj = Question(
                topic_id=primary_topic_id,
                text=q_text,
                options=options,
                correct_answer=correct,
                difficulty=diff,
                is_verified=True
            )
            db.add(q_obj)
        db.commit()

        return TopicResolveResponse(
            status="synthesized",
            subject_id=subject.id,
            subject_name=subject.name,
            topic_id=primary_topic_id,
            topic_name=official_topic_name,
            description=topic_desc,
            learning_objectives=learning_objectives,
            subtopics=[t.name for t in created_topics],
            has_diagnostic=True
        )

    except Exception as e:
        logger.error(f"[Curriculum Engine] Synthesis error: {e}")
        # Fallback: create basic subject and topic so student is never blocked
        fallback_subject = db.query(Subject).filter(Subject.name == f"Custom Study: {raw_query}").first()
        if not fallback_subject:
            fallback_subject = Subject(name=f"Custom Study: {raw_query}", description=f"Adaptive study module for {raw_query}")
            db.add(fallback_subject)
            db.commit()
            db.refresh(fallback_subject)

        fallback_topic = db.query(Topic).filter(Topic.subject_id == fallback_subject.id, Topic.name == raw_query).first()
        if not fallback_topic:
            fallback_topic = Topic(
                subject_id=fallback_subject.id,
                name=raw_query,
                unit="Unit 1: Foundations",
                order_index=1
            )
            db.add(fallback_topic)
            db.commit()
            db.refresh(fallback_topic)

            # Add default diagnostic questions
            for i in range(1, 4):
                db.add(Question(
                    topic_id=fallback_topic.id,
                    text=f"Which fundamental principle best characterizes '{raw_query}' (Part {i})?",
                    options=[
                        f"Principle of algorithmic correctness and state preservation",
                        f"Arbitrary memory mutation without invariants",
                        f"Bypassing runtime complexity constraints",
                        f"Non-deterministic execution without guarantees"
                    ],
                    correct_answer=f"Principle of algorithmic correctness and state preservation",
                    difficulty="medium",
                    is_verified=True
                ))
            db.commit()

        return TopicResolveResponse(
            status="synthesized",
            subject_id=fallback_subject.id,
            subject_name=fallback_subject.name,
            topic_id=fallback_topic.id,
            topic_name=raw_query,
            description=f"Adaptive learning track for {raw_query}.",
            learning_objectives=[
                f"Master core principles of {raw_query}",
                f"Work through guided step-by-step problem sets",
                f"Evaluate understanding with diagnostic test"
            ],
            subtopics=[f"{raw_query}: Foundations", f"{raw_query}: Advanced Applications"],
            has_diagnostic=True
        )
