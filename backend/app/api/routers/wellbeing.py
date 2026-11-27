"""
AxonAI Wellbeing & Progress Report API Router
==============================================
Endpoints:
  GET /api/v1/wellbeing/status
      - Returns the student's current wellbeing status, active alerts, and adaptive recommendations.
  GET /api/v1/wellbeing/question/{question_id}/hint
      - Returns a pedagogical hint if the student has failed this question >= 2 times (Rule 3).
  GET /api/v1/student/progress-report
      - Returns a full per-topic progress breakdown and subject mastery overview.
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db, SessionLocal
from app.api.deps import get_current_user
from app.models.user import Student
from app.models.syllabus import Subject, Topic
from app.models.tracking import MasteryRecord, LearningSchedule
from app.agents.wellbeing.agent import WellbeingService
from app.agents.wellbeing.rules import (
    MAX_FAILED_TOPIC_ATTEMPTS,
    MASTERY_PASS_THRESHOLD,
)
from app.schemas.wellbeing import (
    WellbeingStatusResponse,
    QuestionHintResponse,
    ProgressReportResponse,
    TopicMasteryProgress,
    WellbeingAlert,
)

logger = logging.getLogger("axonai.wellbeing_router")

router = APIRouter()


# ---------------------------------------------------------------------------
# GET /api/v1/wellbeing/status
# ---------------------------------------------------------------------------
@router.get(
    "/status",
    response_model=WellbeingStatusResponse,
    summary="Get student wellbeing status & adaptive recommendations",
)
def get_wellbeing_status(
    current_user: Student = Depends(get_current_user),
):
    """
    Runs the deterministic wellbeing rule engine against the student's historical
    PostgreSQL state.  Returns triggered alerts (topic struggle, low accuracy,
    fatigue) together with adaptive action recommendations and daily load advice.

    Rules applied:
      - Rule 1: Topic struggle  (>= 3 attempts/mistakes, mastery < 70%)
      - Rule 2: Low subject accuracy  (avg mastery < 50% across >= 2 topics)
      - Rule 4: Session fatigue  (>= 4 consecutive mistakes)
    """
    raw = WellbeingService.inspect_student_wellbeing(student_id=current_user.id)

    # Coerce raw alert dicts into WellbeingAlert Pydantic models
    alerts: list[WellbeingAlert] = []
    for a in raw.get("alerts", []):
        alerts.append(
            WellbeingAlert(
                rule=a.get("rule", "UNKNOWN"),
                severity=a.get("severity", "LOW"),
                action=a.get("action", "NONE"),
                adaptation_recommendation=a.get("adaptation_recommendation", ""),
                topic_id=a.get("topic_id"),
                topic_name=a.get("topic_name"),
            )
        )

    return WellbeingStatusResponse(
        student_id=raw["student_id"],
        is_healthy=raw["is_healthy"],
        active_alerts_count=raw["active_alerts_count"],
        alerts=alerts,
        signals=raw["signals"],
        adaptive_actions=raw["adaptive_actions"],
        recommended_daily_topics=raw["recommended_daily_topics"],
        consecutive_recent_mistakes=raw["consecutive_recent_mistakes"],
    )


# ---------------------------------------------------------------------------
# GET /api/v1/wellbeing/question/{question_id}/hint
# ---------------------------------------------------------------------------
@router.get(
    "/question/{question_id}/hint",
    response_model=QuestionHintResponse,
    summary="Get a pedagogical hint for a question (Rule 3 — unlocks after 2 wrong attempts)",
)
def get_question_hint(
    question_id: int,
    current_user: Student = Depends(get_current_user),
):
    """
    Rule 3: If the authenticated student has answered the given question
    incorrectly >= 2 times, returns a pedagogical hint without revealing the
    full answer.  Otherwise returns the current attempts count and the threshold.
    """
    result = WellbeingService.get_question_hint(
        student_id=current_user.id,
        question_id=question_id,
    )

    # get_question_hint always returns 'eligible', coerce optional keys
    return QuestionHintResponse(
        eligible=result["eligible"],
        attempts_made=result.get("attempts_made", 0),
        attempts_required=result.get("attempts_required", 2),
        hint=result["hint"],
    )


# ---------------------------------------------------------------------------
# GET /api/v1/student/progress-report   (mounted on the student router prefix)
# ---------------------------------------------------------------------------
progress_router = APIRouter()


@progress_router.get(
    "/progress-report",
    response_model=ProgressReportResponse,
    summary="Full subject progress report with per-topic mastery breakdown",
)
def get_progress_report(
    subject_id: int = 1,
    current_user: Student = Depends(get_current_user),
):
    """
    Calculates and returns a detailed progress report for the authenticated student:

    Topic categorisation (deterministic, rule-based):
      - mastered:     mastery_score >= 70%
      - struggling:   mastery_score < 70%  AND  mistake_count >= 3
      - learning:     mastery_score > 0%   AND  mastery_score < 70%  (without struggle)
      - not_started:  no mastery record found

    Overall progress_percentage: % of total topics that have any attempt.
    Overall mastery_percentage:  avg mastery across ALL topics (incl. 0 for unattempted).
    """
    db: Session = SessionLocal()
    try:
        subject = db.query(Subject).filter(Subject.id == subject_id).first()
        if not subject:
            raise HTTPException(status_code=404, detail=f"Subject {subject_id} not found")

        topics = db.query(Topic).filter(Topic.subject_id == subject_id).all()
        total_topics = len(topics)
        if total_topics == 0:
            raise HTTPException(status_code=404, detail="No topics found for this subject")

        mastery_map: dict[int, MasteryRecord] = {}
        records = db.query(MasteryRecord).filter(
            MasteryRecord.student_id == current_user.id
        ).all()
        for rec in records:
            mastery_map[rec.topic_id] = rec

        topic_details: list[TopicMasteryProgress] = []
        total_mastery_sum = 0.0
        attempted_count = 0
        mastered_count = 0
        learning_count = 0
        struggling_count = 0
        not_started_count = 0

        for topic in topics:
            rec = mastery_map.get(topic.id)
            if rec is None:
                status = "not_started"
                mastery_score = 0.0
                mistake_count = 0
                attempt_count = 0
                not_started_count += 1
            else:
                mastery_score = rec.mastery_score
                mistake_count = rec.mistake_count
                attempt_count = rec.attempt_count
                attempted_count += 1
                total_mastery_sum += mastery_score

                if mastery_score >= MASTERY_PASS_THRESHOLD:
                    status = "mastered"
                    mastered_count += 1
                elif mistake_count >= MAX_FAILED_TOPIC_ATTEMPTS:
                    status = "struggling"
                    struggling_count += 1
                else:
                    status = "learning"
                    learning_count += 1

            topic_details.append(
                TopicMasteryProgress(
                    topic_id=topic.id,
                    topic_name=topic.name,
                    unit=topic.unit,
                    mastery_score=round(mastery_score * 100, 1),
                    status=status,
                    mistake_count=mistake_count,
                    attempt_count=attempt_count,
                )
            )

        overall_progress_pct = round((attempted_count / total_topics) * 100, 1)
        overall_mastery_pct = round((total_mastery_sum / total_topics) * 100, 1)

        # Wellbeing status snapshot for the report
        wellbeing_raw = WellbeingService.inspect_student_wellbeing(
            student_id=current_user.id,
            subject_id=subject_id,
        )
        wellbeing_alerts: list[WellbeingAlert] = [
            WellbeingAlert(
                rule=a.get("rule", "UNKNOWN"),
                severity=a.get("severity", "LOW"),
                action=a.get("action", "NONE"),
                adaptation_recommendation=a.get("adaptation_recommendation", ""),
                topic_id=a.get("topic_id"),
                topic_name=a.get("topic_name"),
            )
            for a in wellbeing_raw.get("alerts", [])
        ]
        wellbeing_status = WellbeingStatusResponse(
            student_id=wellbeing_raw["student_id"],
            is_healthy=wellbeing_raw["is_healthy"],
            active_alerts_count=wellbeing_raw["active_alerts_count"],
            alerts=wellbeing_alerts,
            signals=wellbeing_raw["signals"],
            adaptive_actions=wellbeing_raw["adaptive_actions"],
            recommended_daily_topics=wellbeing_raw["recommended_daily_topics"],
            consecutive_recent_mistakes=wellbeing_raw["consecutive_recent_mistakes"],
        )

        logger.info(
            f"[ProgressReport] Student {current_user.id} | Subject '{subject.name}' | "
            f"Progress={overall_progress_pct}% | Mastery={overall_mastery_pct}% | "
            f"Mastered={mastered_count}, Struggling={struggling_count}, "
            f"Learning={learning_count}, NotStarted={not_started_count}"
        )

        return ProgressReportResponse(
            student_id=current_user.id,
            student_name=current_user.name,
            subject_id=subject.id,
            subject_name=subject.name,
            overall_progress_percentage=overall_progress_pct,
            overall_mastery_percentage=overall_mastery_pct,
            mastered_topics_count=mastered_count,
            learning_topics_count=learning_count,
            struggling_topics_count=struggling_count,
            unattempted_topics_count=not_started_count,
            total_topics=total_topics,
            topic_details=topic_details,
            wellbeing_status=wellbeing_status,
        )
    finally:
        db.close()
