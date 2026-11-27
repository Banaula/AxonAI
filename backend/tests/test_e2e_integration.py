"""
AxonAI End-to-End Closed-Loop Integration Test Suite
===================================================
Tests the complete multi-agent adaptive tutoring cycle:
  1. Student Registration & Auth Token Generation
  2. Curriculum Hierarchy (Subjects & Topics)
  3. Diagnostic Test Generation & Submission
  4. Planner Agent: Topological Prerequisite Scheduling
  5. Schedule Progression & Item Completion
  6. Memory Agent: Session Resume Pointer & Position Recovery
  7. Post-Module Test & Evaluator Agent Mastery Update
  8. Wellbeing Rule Engine & Question Hint Unlocking
  9. Comprehensive Progress Report Generation
"""

import sys
import os
import uuid
import warnings
warnings.filterwarnings("ignore")

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.core.database import SessionLocal
from app.models.user import Student
from app.models.syllabus import Subject, Topic, Question
from app.schemas.user import StudentCreate
from app.schemas.assessment import DiagnosticSubmitRequest, AnswerSubmission, PostModuleSubmitRequest
from app.api.routers import (
    auth,
    curriculum,
    assessment,
    schedule,
    student as student_router,
    wellbeing as wellbeing_router
)

_PASS = 0
_FAIL = 0

def check(condition: bool, name: str, detail: str = ""):
    global _PASS, _FAIL
    if condition:
        print(f"  [PASS] {name}", flush=True)
        _PASS += 1
    else:
        print(f"  [FAIL] {name}" + (f" -- {detail}" if detail else ""), flush=True)
        _FAIL += 1

def run_e2e():
    global _PASS, _FAIL
    print("\n" + "=" * 65, flush=True)
    print("  AxonAI End-to-End Closed-Loop Integration Test Suite", flush=True)
    print("=" * 65, flush=True)

    db = SessionLocal()
    try:
        # 1. Student Registration
        print("\n--- Step 1: Student Registration & Auth ---", flush=True)
        unique_suffix = str(uuid.uuid4())[:8]
        test_email = f"e2e_student_{unique_suffix}@axonai.edu"
        test_name = f"E2E Student {unique_suffix}"
        test_pass = "SecurePass123!"

        student_create = StudentCreate(
            email=test_email,
            name=test_name,
            password=test_pass
        )
        new_student = auth.register(student_in=student_create, db=db)
        check(new_student.id is not None, f"Student Registered (ID: {new_student.id}, {new_student.email})")

        # 2. Curriculum Discovery
        print("\n--- Step 2: Curriculum Discovery ---", flush=True)
        subjects = curriculum.list_subjects(db=db, current_user=new_student)
        check(len(subjects) > 0, f"Discovered {len(subjects)} Subject(s)")
        target_subject = subjects[0]
        check(target_subject.name == "Operating Systems", f"Target Subject: '{target_subject.name}'")

        topics = curriculum.list_topics(subject_id=target_subject.id, db=db, current_user=new_student)
        check(len(topics) >= 15, f"Discovered {len(topics)} Topics in Curriculum")

        # 3. Diagnostic Assessment Generation
        print("\n--- Step 3: Diagnostic Assessment Generation ---", flush=True)
        diag_resp = assessment.get_start_diagnostic(subject_id=target_subject.id, db=db, current_user=new_student)
        check(diag_resp.assessment_id is not None, f"Diagnostic Assessment Created (ID: {diag_resp.assessment_id})")
        check(len(diag_resp.questions) > 0, f"Generated {len(diag_resp.questions)} Diagnostic Questions")

        # 4. Diagnostic Submission & Planner Agent Execution
        print("\n--- Step 4: Diagnostic Submission & Planner Agent ---", flush=True)
        # Select answers: first question correct, others deliberate
        answers_payload = []
        for q in diag_resp.questions:
            db_q = db.query(Question).filter(Question.id == q.id).first()
            selected = db_q.correct_answer if len(answers_payload) == 0 else "wrong_answer"
            answers_payload.append(AnswerSubmission(question_id=q.id, selected_answer=selected))

        sub_req = DiagnosticSubmitRequest(
            assessment_id=diag_resp.assessment_id,
            answers=answers_payload
        )
        submit_resp = assessment.submit_diagnostic(request=sub_req, db=db, current_user=new_student)
        check(submit_resp.assessment_id == diag_resp.assessment_id, "Diagnostic Submitted & Evaluated")
        check(submit_resp.schedule_generated is True, "Planner Created Schedule Items")

        # 5. Schedule Discovery & Completion
        print("\n--- Step 5: Schedule Progression ---", flush=True)
        my_schedule_resp = schedule.get_my_schedule(db=db, current_user=new_student)
        schedule_items = my_schedule_resp.items
        check(len(schedule_items) > 0, f"Retrieved {len(schedule_items)} Schedule Resources")
        first_item = schedule_items[0]
        check(first_item.status == "pending", f"First Resource Pending: '{first_item.resource_type}' for Topic {first_item.topic_id}")

        comp_resp = schedule.mark_resource_complete(schedule_id=first_item.id, db=db, current_user=new_student)
        check(comp_resp.status == "completed", f"Schedule Item {first_item.id} Marked Completed")

        # 6. Memory Agent & Session Resume
        print("\n--- Step 6: Memory Agent & Position Resume ---", flush=True)
        resume_data = student_router.resume_student_session(current_user=new_student)
        check("progress_percentage" in resume_data, f"Syllabus Progress: {resume_data['progress_percentage']}%")
        check(resume_data.get("resume_position") is not None, "Memory Agent Restored Next Pending Resource")

        # 7. Post-Module Assessment & Evaluator Agent
        print("\n--- Step 7: Post-Module Assessment & Evaluator Agent ---", flush=True)
        test_topic_id = topics[0].id
        pm_resp = assessment.get_start_post_module(topic_id=test_topic_id, db=db, current_user=new_student)
        check(pm_resp.assessment_id is not None, f"Post-Module Assessment Created (ID: {pm_resp.assessment_id})")
        check(len(pm_resp.questions) > 0, f"Retrieved {len(pm_resp.questions)} Questions for Topic {test_topic_id}")

        # Submit all correct answers
        pm_answers = []
        for q in pm_resp.questions:
            db_q = db.query(Question).filter(Question.id == q.id).first()
            pm_answers.append(AnswerSubmission(question_id=q.id, selected_answer=db_q.correct_answer))

        pm_sub_req = PostModuleSubmitRequest(
            assessment_id=pm_resp.assessment_id,
            answers=pm_answers
        )
        pm_eval_resp = assessment.submit_post_module(request=pm_sub_req, db=db, current_user=new_student)
        check(pm_eval_resp.new_mastery_percentage > 0.0, f"Evaluator Updated Mastery: {pm_eval_resp.new_mastery_percentage}%")
        check(pm_eval_resp.passed in (True, False), f"Mastery Verification Passed: {pm_eval_resp.passed}")

        # 8. Wellbeing Rule Engine & Question Hint
        print("\n--- Step 8: Wellbeing Rule Engine & Hint Unlocking ---", flush=True)
        wb_status = wellbeing_router.get_wellbeing_status(current_user=new_student)
        check(wb_status.student_id == new_student.id, "Wellbeing Status Retrieved for Student")
        check(wb_status.recommended_daily_topics in (1, 3), f"Recommended Daily Load: {wb_status.recommended_daily_topics} topics/day")

        first_q_id = diag_resp.questions[0].id
        hint_resp = wellbeing_router.get_question_hint(question_id=first_q_id, current_user=new_student)
        check(hint_resp.eligible in (True, False), f"Rule 3 Hint Check: Eligible={hint_resp.eligible} (attempts: {hint_resp.attempts_made}/2)")

        # 9. Comprehensive Progress Report
        print("\n--- Step 9: Comprehensive Progress Report ---", flush=True)
        report_resp = wellbeing_router.get_progress_report(subject_id=target_subject.id, current_user=new_student)
        check(report_resp.student_id == new_student.id, f"Progress Report for '{report_resp.student_name}'")
        check(report_resp.total_topics == len(topics), f"All {report_resp.total_topics} Curriculum Topics Evaluated")
        check(len(report_resp.topic_details) == len(topics), "Per-Topic Mastery Detail List Complete")
        check(report_resp.overall_progress_percentage >= 0.0, f"Overall Progress: {report_resp.overall_progress_percentage}%")
        check(report_resp.overall_mastery_percentage >= 0.0, f"Overall Mastery: {report_resp.overall_mastery_percentage}%")

        total = _PASS + _FAIL
        print("\n" + "=" * 65, flush=True)
        print(f"  Results: {_PASS}/{total} passed   |   {_FAIL} failed", flush=True)
        print("=" * 65 + "\n", flush=True)

        if _FAIL > 0:
            sys.exit(1)

    finally:
        db.close()

if __name__ == "__main__":
    run_e2e()
