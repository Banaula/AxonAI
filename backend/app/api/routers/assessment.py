from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from collections import defaultdict

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.models.tracking import Assessment, Attempt
from app.schemas.assessment import (
    DiagnosticStartRequest,
    DiagnosticStartResponse,
    QuestionPublic,
    DiagnosticSubmitRequest,
    DiagnosticSubmitResponse,
    TopicScoreSummary,
    PostModuleStartRequest,
    PostModuleStartResponse,
    PostModuleSubmitRequest,
    PostModuleSubmitResponse
)
from app.agents.planner import run_planner_agent
from app.agents.evaluator import run_evaluator_agent

router = APIRouter()

@router.post("/diagnostic/start", response_model=DiagnosticStartResponse, summary="Start a diagnostic assessment")
def start_diagnostic(
    request: DiagnosticStartRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Initiates diagnostic assessment for a selected subject:
    - Selects representative MCQs across topics in the subject
    - Creates an Assessment session in PostgreSQL
    - Returns sanitized questions (excluding correct answers)
    """
    subject = db.query(Subject).filter(Subject.id == request.subject_id).first()
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")

    topics = db.query(Topic).filter(Topic.subject_id == subject.id).order_by(Topic.order_index).all()
    if not topics:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No topics found for this subject")

    topic_ids = [t.id for t in topics]

    # Efficient single-query batch retrieval of questions across all topics
    all_questions = db.query(Question).filter(Question.topic_id.in_(topic_ids)).all()
    
    # Pick up to 2 representative questions per topic in memory
    qs_by_topic = defaultdict(list)
    for q in all_questions:
        if len(qs_by_topic[q.topic_id]) < 2:
            qs_by_topic[q.topic_id].append(q)
            
    selected_questions = [q for qs in qs_by_topic.values() for q in qs]

    if not selected_questions:
        # Auto-generate baseline diagnostic questions for topics so newly loaded syllabi can always be assessed
        for t in topics[:5]:
            default_q = Question(
                topic_id=t.id,
                text=f"Which fundamental computer science principle best defines '{t.name}'?",
                options=[
                    f"Architectural modularity, state management, and optimized execution invariants",
                    f"Arbitrary memory mutation without bounds checking",
                    f"Disabling kernel interrupts and hardware clocks",
                    f"Bypassing all data structure time complexity bounds"
                ],
                correct_answer=f"Architectural modularity, state management, and optimized execution invariants",
                difficulty="medium",
                is_verified=True
            )
            db.add(default_q)
            selected_questions.append(default_q)
        db.commit()

    # Create Assessment session
    # For subject-level diagnostic, use the first topic id
    assessment = Assessment(
        student_id=current_user.id,
        topic_id=topics[0].id,
        type="diagnostic",
        score=0.0
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    public_questions = [
        QuestionPublic(
            id=q.id,
            topic_id=q.topic_id,
            text=q.text,
            options=q.options,
            difficulty=q.difficulty
        )
        for q in selected_questions
    ]

    return DiagnosticStartResponse(
        assessment_id=assessment.id,
        subject_id=subject.id,
        subject_name=subject.name,
        questions=public_questions
    )

@router.get("/diagnostic/start", response_model=DiagnosticStartResponse, summary="Start diagnostic via GET query param")
def get_start_diagnostic(
    subject_id: int = 1,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    return start_diagnostic(DiagnosticStartRequest(subject_id=subject_id), db=db, current_user=current_user)

@router.post("/diagnostic/submit", response_model=DiagnosticSubmitResponse, summary="Submit diagnostic test and generate schedule")
def submit_diagnostic(
    request: DiagnosticSubmitRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Submits student diagnostic answers:
    - Verifies correctness and creates Attempt records
    - Updates Assessment score
    - Invokes Planner Agent to build a prerequisite-aware learning schedule
    """
    assessment = db.query(Assessment).filter(
        Assessment.id == request.assessment_id,
        Assessment.student_id == current_user.id
    ).first()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment session not found")

    if not request.answers:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No answers submitted")

    # Batch fetch all answered questions in a single database roundtrip
    question_ids = [ans.question_id for ans in request.answers]
    questions_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(question_ids)).all()}

    total_questions = len(request.answers)
    correct_count = 0
    attempt_history_for_planner = []
    topic_scores = defaultdict(lambda: {"correct": 0, "total": 0})
    attempts_to_insert = []

    for ans in request.answers:
        q = questions_map.get(ans.question_id)
        if not q:
            continue

        is_correct = (ans.selected_answer.strip().lower() == q.correct_answer.strip().lower())
        if is_correct:
            correct_count += 1
            topic_scores[q.topic_id]["correct"] += 1
        topic_scores[q.topic_id]["total"] += 1

        attempts_to_insert.append(
            Attempt(
                assessment_id=assessment.id,
                question_id=q.id,
                selected_answer=ans.selected_answer,
                is_correct=is_correct
            )
        )

        attempt_history_for_planner.append({
            "question_id": q.id,
            "topic_id": q.topic_id,
            "selected_answer": ans.selected_answer,
            "is_correct": is_correct
        })

    if attempts_to_insert:
        db.add_all(attempts_to_insert)

    # Update Assessment score
    final_score = (correct_count / total_questions) * 100.0 if total_questions > 0 else 0.0
    assessment.score = round(final_score, 2)
    db.commit()

    # Find subject_id
    sample_topic = db.query(Topic).filter(Topic.id == assessment.topic_id).first()
    subject_id = sample_topic.subject_id if sample_topic else 1

    # Run Planner Agent
    planner_result = run_planner_agent(
        student_id=current_user.id,
        subject_id=subject_id,
        attempt_history=attempt_history_for_planner
    )

    weak_topic_ids = planner_result.get("weak_topic_ids", [])

    # Batch fetch all topics in topic_scores
    unique_t_ids = list(topic_scores.keys())
    topics_map = {t.id: t.name for t in db.query(Topic).filter(Topic.id.in_(unique_t_ids)).all()}

    # Format topic breakdown
    topic_breakdown = []
    for t_id, data in topic_scores.items():
        t_name = topics_map.get(t_id, f"Topic {t_id}")
        acc = (data["correct"] / data["total"]) if data["total"] > 0 else 0.0
        topic_breakdown.append(
            TopicScoreSummary(
                topic_id=t_id,
                topic_name=t_name,
                accuracy=round(acc, 2),
                correct_count=data["correct"],
                total_count=data["total"],
                is_weak=(t_id in weak_topic_ids)
            )
        )

    return DiagnosticSubmitResponse(
        assessment_id=assessment.id,
        overall_score=round(final_score, 2),
        total_questions=total_questions,
        correct_answers=correct_count,
        topic_breakdown=topic_breakdown,
        weak_topic_ids=weak_topic_ids,
        schedule_generated=bool(planner_result.get("learning_schedule"))
    )

@router.post("/post-module/start", response_model=PostModuleStartResponse, summary="Start a post-module test for a topic")
def start_post_module(
    request: PostModuleStartRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Initiates a post-module test for a topic:
    - Selects up to 4 questions for this topic
    - Creates an Assessment record with type='post_module'
    - Returns sanitized questions
    """
    topic = db.query(Topic).filter(Topic.id == request.topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    questions = db.query(Question).filter(Question.topic_id == topic.id).limit(4).all()
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No questions found for topic '{topic.name}'. Run generate_questions.py first."
        )

    assessment = Assessment(
        student_id=current_user.id,
        topic_id=topic.id,
        type="post_module",
        score=0.0
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    public_questions = [
        QuestionPublic(
            id=q.id,
            topic_id=q.topic_id,
            text=q.text,
            options=q.options,
            difficulty=q.difficulty
        )
        for q in questions
    ]

    return PostModuleStartResponse(
        assessment_id=assessment.id,
        topic_id=topic.id,
        topic_name=topic.name,
        questions=public_questions
    )

@router.get("/post-module/start", response_model=PostModuleStartResponse, summary="Start post-module via GET query param")
def get_start_post_module(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    return start_post_module(PostModuleStartRequest(topic_id=topic_id), db=db, current_user=current_user)

@router.post("/post-module/submit", response_model=PostModuleSubmitResponse, summary="Submit post-module test and update mastery")
def submit_post_module(
    request: PostModuleSubmitRequest,
    db: Session = Depends(get_db),
    current_user: Student = Depends(get_current_user)
):
    """
    Submits post-module test answers:
    - Evaluates question correctness and difficulty weighting
    - Evaluator Agent & Memory Agent update student topic mastery in PostgreSQL
    - Marks topic schedule items completed if mastery threshold is met
    """
    assessment = db.query(Assessment).filter(
        Assessment.id == request.assessment_id,
        Assessment.student_id == current_user.id
    ).first()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment session not found")

    if not request.answers:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No answers submitted")

    topic = db.query(Topic).filter(Topic.id == assessment.topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    # Batch fetch questions in single query
    q_ids = [ans.question_id for ans in request.answers]
    q_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(q_ids)).all()}

    graded_attempts = []
    correct_count = 0
    attempts_to_add = []

    for ans in request.answers:
        q = q_map.get(ans.question_id)
        if not q:
            continue

        is_correct = (ans.selected_answer.strip().lower() == q.correct_answer.strip().lower())
        if is_correct:
            correct_count += 1

        attempt = Attempt(
            assessment_id=assessment.id,
            question_id=q.id,
            selected_answer=ans.selected_answer,
            is_correct=is_correct
        )
        attempts_to_add.append(attempt)

        graded_attempts.append({
            "question_id": q.id,
            "topic_id": q.topic_id,
            "difficulty": q.difficulty,
            "selected_answer": ans.selected_answer,
            "is_correct": is_correct
        })

    if attempts_to_add:
        db.add_all(attempts_to_add)

    # Record overall raw assessment score
    raw_score = (correct_count / len(request.answers)) * 100.0 if request.answers else 0.0
    assessment.score = round(raw_score, 2)
    db.commit()

    # Invoke Evaluator & Memory Agent Orchestrated Workflow
    eval_state = run_evaluator_agent(
        student_id=current_user.id,
        topic_id=topic.id,
        attempts=graded_attempts
    )

    mastery_info = eval_state.get("mastery_records", {})
    new_mastery = mastery_info.get("new_mastery_score", 0.0)
    weighted_score = mastery_info.get("weighted_score", 0.0)
    mistakes = mastery_info.get("new_mistakes", 0)

    passed = (new_mastery >= 0.70)
    status_msg = (
        f"Mastery verified at {new_mastery*100:.1f}%. Topic completed successfully!"
        if passed
        else f"Mastery stands at {new_mastery*100:.1f}%. Recommended to review difficult sub-topics with the Tutor Agent."
    )

    return PostModuleSubmitResponse(
        assessment_id=assessment.id,
        topic_id=topic.id,
        topic_name=topic.name,
        weighted_score=round(weighted_score * 100, 1),
        new_mastery_percentage=round(new_mastery * 100, 1),
        mistake_count=mistakes,
        passed=passed,
        status_message=status_msg
    )
