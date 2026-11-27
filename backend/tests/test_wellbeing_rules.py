"""
Unit Tests: AxonAI Wellbeing Rule Engine
=========================================
Tests each deterministic rule in WellbeingRuleEngine independently —
no database, no network calls required.

Run:
    C:\\Users\\shubh\\.gemini\\antigravity\\scratch\\AxonAI\\backend\\venv\\Scripts\\python.exe \
        C:\\Users\\shubh\\.gemini\\antigravity\\scratch\\AxonAI\\backend\\tests\\test_wellbeing_rules.py
"""

import sys
import os

# ── Path bootstrap (allows running from any directory) ─────────────────────
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.agents.wellbeing.rules import (
    WellbeingRuleEngine,
    MAX_FAILED_TOPIC_ATTEMPTS,
    MASTERY_PASS_THRESHOLD,
    SUBJECT_LOW_ACCURACY_THRESHOLD,
    MAX_QUESTION_ATTEMPTS_BEFORE_HINT,
    CONSECUTIVE_ERRORS_FOR_BREAK,
)

# ── Minimal test harness (stdlib only, no pytest dependency needed) ─────────
_PASS = 0
_FAIL = 0

def _assert(condition: bool, name: str, detail: str = ""):
    global _PASS, _FAIL
    if condition:
        print(f"  [PASS] {name}")
        _PASS += 1
    else:
        print(f"  [FAIL] {name}" + (f" -- {detail}" if detail else ""))
        _FAIL += 1


# ===========================================================================
# Rule 1: Topic Struggle
# ===========================================================================
def test_rule1_struggle_triggered_by_attempt_count():
    """Struggle fires when attempt_count >= 3 and mastery < 0.70."""
    result = WellbeingRuleEngine.evaluate_topic_struggle(
        topic_id=1,
        topic_name="Process Scheduling",
        attempt_count=MAX_FAILED_TOPIC_ATTEMPTS,   # exactly at threshold
        mistake_count=0,
        current_mastery=0.40,
    )
    _assert(result is not None, "Rule1 — struggle triggered (attempts >= 3, mastery 40%)")
    if result:
        _assert(result["rule"] == "TOPIC_STRUGGLE_DETECTED", "Rule1 — rule key correct")
        _assert(result["severity"] == "HIGH", "Rule1 — severity HIGH")
        _assert(result["action"] == "SWITCH_RESOURCE_TYPE", "Rule1 — action correct")


def test_rule1_struggle_triggered_by_mistake_count():
    """Struggle fires when mistake_count >= 3 and mastery < 0.70."""
    result = WellbeingRuleEngine.evaluate_topic_struggle(
        topic_id=2,
        topic_name="Memory Management",
        attempt_count=1,
        mistake_count=MAX_FAILED_TOPIC_ATTEMPTS,   # mistakes at threshold
        current_mastery=0.30,
    )
    _assert(result is not None, "Rule1 — struggle triggered via mistake_count (3 mistakes, mastery 30%)")


def test_rule1_no_struggle_high_mastery():
    """Struggle must NOT fire when mastery >= 70%, even with many attempts."""
    result = WellbeingRuleEngine.evaluate_topic_struggle(
        topic_id=3,
        topic_name="Virtual Memory",
        attempt_count=5,
        mistake_count=5,
        current_mastery=MASTERY_PASS_THRESHOLD,   # exactly at pass threshold
    )
    _assert(result is None, "Rule1 — no struggle when mastery >= 70% (mastery=70%, attempts=5)")


def test_rule1_no_struggle_below_attempt_threshold():
    """Struggle must NOT fire if both attempt_count and mistake_count are below 3."""
    result = WellbeingRuleEngine.evaluate_topic_struggle(
        topic_id=4,
        topic_name="Page Replacement",
        attempt_count=2,
        mistake_count=2,
        current_mastery=0.20,
    )
    _assert(result is None, "Rule1 — no struggle when attempts=2 and mistakes=2 (below threshold)")


def test_rule1_struggle_border_mastery_just_below():
    """Struggle fires when mastery is 69.9% (just below threshold)."""
    result = WellbeingRuleEngine.evaluate_topic_struggle(
        topic_id=5,
        topic_name="Deadlock Detection",
        attempt_count=3,
        mistake_count=1,
        current_mastery=0.699,
    )
    _assert(result is not None, "Rule1 — struggle at mastery 69.9% (just below threshold)")


# ===========================================================================
# Rule 2: Low Subject Accuracy
# ===========================================================================
def test_rule2_low_accuracy_triggered():
    """Low subject accuracy fires when avg mastery < 50% across >= 2 topics."""
    result = WellbeingRuleEngine.evaluate_subject_pace(
        subject_id=1,
        subject_name="Operating Systems",
        average_accuracy=0.30,
        total_topics_attempted=3,
    )
    _assert(result is not None, "Rule2 — low accuracy triggered (30% avg mastery, 3 topics)")
    if result:
        _assert(result["rule"] == "LOW_SUBJECT_ACCURACY", "Rule2 — rule key correct")
        _assert(result["action"] == "REDUCE_DAILY_LOAD", "Rule2 — action correct")
        _assert(result["severity"] == "MEDIUM", "Rule2 — severity MEDIUM")


def test_rule2_not_triggered_high_accuracy():
    """Low accuracy must NOT fire when avg mastery >= 50%."""
    result = WellbeingRuleEngine.evaluate_subject_pace(
        subject_id=1,
        subject_name="Operating Systems",
        average_accuracy=SUBJECT_LOW_ACCURACY_THRESHOLD,   # exactly at threshold (0.50)
        total_topics_attempted=4,
    )
    _assert(result is None, "Rule2 — no alert when avg accuracy == 50% (boundary)")


def test_rule2_not_triggered_single_topic():
    """Low accuracy must NOT fire with only 1 topic attempted (insufficient data)."""
    result = WellbeingRuleEngine.evaluate_subject_pace(
        subject_id=1,
        subject_name="Operating Systems",
        average_accuracy=0.10,
        total_topics_attempted=1,
    )
    _assert(result is None, "Rule2 — no alert with only 1 topic (min 2 required)")


def test_rule2_exact_boundary_49_percent():
    """Low accuracy fires at 49% (just below 50% threshold)."""
    result = WellbeingRuleEngine.evaluate_subject_pace(
        subject_id=1,
        subject_name="Operating Systems",
        average_accuracy=0.49,
        total_topics_attempted=2,
    )
    _assert(result is not None, "Rule2 — alert at 49% avg accuracy (just below 50%)")


# ===========================================================================
# Rule 3: Question Hint Eligibility
# ===========================================================================
def test_rule3_hint_unlocked_at_threshold():
    """Hint unlocks when incorrect_attempt_count == 2 (exactly at threshold)."""
    eligible = WellbeingRuleEngine.evaluate_question_hint_eligibility(
        question_id=10,
        incorrect_attempt_count=MAX_QUESTION_ATTEMPTS_BEFORE_HINT,
    )
    _assert(eligible is True, "Rule3 — hint eligible at exactly 2 incorrect attempts")


def test_rule3_hint_unlocked_above_threshold():
    """Hint remains eligible when incorrect attempts exceed threshold."""
    eligible = WellbeingRuleEngine.evaluate_question_hint_eligibility(
        question_id=10,
        incorrect_attempt_count=5,
    )
    _assert(eligible is True, "Rule3 — hint eligible with 5 incorrect attempts")


def test_rule3_hint_locked_below_threshold():
    """Hint must NOT unlock after only 1 incorrect attempt."""
    eligible = WellbeingRuleEngine.evaluate_question_hint_eligibility(
        question_id=10,
        incorrect_attempt_count=1,
    )
    _assert(eligible is False, "Rule3 — hint NOT eligible with only 1 incorrect attempt")


def test_rule3_hint_locked_zero_attempts():
    """Hint must NOT unlock with zero incorrect attempts."""
    eligible = WellbeingRuleEngine.evaluate_question_hint_eligibility(
        question_id=10,
        incorrect_attempt_count=0,
    )
    _assert(eligible is False, "Rule3 — hint NOT eligible with 0 incorrect attempts")


# ===========================================================================
# Rule 4: Session Fatigue / Consecutive Errors
# ===========================================================================
def test_rule4_fatigue_triggered():
    """Fatigue fires when consecutive_mistakes >= 4."""
    result = WellbeingRuleEngine.evaluate_session_fatigue(
        consecutive_mistakes=CONSECUTIVE_ERRORS_FOR_BREAK,
    )
    _assert(result is not None, "Rule4 — fatigue triggered at exactly 4 consecutive mistakes")
    if result:
        _assert(result["rule"] == "SESSION_FATIGUE_DETECTED", "Rule4 — rule key correct")
        _assert(result["action"] == "RECOMMEND_BREAK", "Rule4 — action RECOMMEND_BREAK")
        _assert(result["severity"] == "LOW", "Rule4 — severity LOW")


def test_rule4_fatigue_triggered_above_threshold():
    """Fatigue fires when consecutive mistakes well exceed threshold."""
    result = WellbeingRuleEngine.evaluate_session_fatigue(consecutive_mistakes=8)
    _assert(result is not None, "Rule4 — fatigue at 8 consecutive mistakes")


def test_rule4_no_fatigue_below_threshold():
    """Fatigue must NOT fire with only 3 consecutive mistakes."""
    result = WellbeingRuleEngine.evaluate_session_fatigue(consecutive_mistakes=3)
    _assert(result is None, "Rule4 — no fatigue with 3 consecutive mistakes (below threshold)")


def test_rule4_no_fatigue_zero_mistakes():
    """Fatigue must NOT fire with zero consecutive mistakes."""
    result = WellbeingRuleEngine.evaluate_session_fatigue(consecutive_mistakes=0)
    _assert(result is None, "Rule4 — no fatigue with 0 mistakes")


# ===========================================================================
# Runner
# ===========================================================================
if __name__ == "__main__":
    print("\n" + "=" * 65)
    print("  AxonAI Wellbeing Rule Engine -- Unit Test Suite")
    print("=" * 65)

    print("\n-- Rule 1: Topic Struggle Detection -------------------------")
    test_rule1_struggle_triggered_by_attempt_count()
    test_rule1_struggle_triggered_by_mistake_count()
    test_rule1_no_struggle_high_mastery()
    test_rule1_no_struggle_below_attempt_threshold()
    test_rule1_struggle_border_mastery_just_below()

    print("\n-- Rule 2: Low Subject Accuracy ------------------------------")
    test_rule2_low_accuracy_triggered()
    test_rule2_not_triggered_high_accuracy()
    test_rule2_not_triggered_single_topic()
    test_rule2_exact_boundary_49_percent()

    print("\n-- Rule 3: Question Hint Eligibility -------------------------")
    test_rule3_hint_unlocked_at_threshold()
    test_rule3_hint_unlocked_above_threshold()
    test_rule3_hint_locked_below_threshold()
    test_rule3_hint_locked_zero_attempts()

    print("\n-- Rule 4: Session Fatigue / Consecutive Errors --------------")
    test_rule4_fatigue_triggered()
    test_rule4_fatigue_triggered_above_threshold()
    test_rule4_no_fatigue_below_threshold()
    test_rule4_no_fatigue_zero_mistakes()

    total = _PASS + _FAIL
    print("\n" + "=" * 65)
    print(f"  Results: {_PASS}/{total} passed   |   {_FAIL} failed")
    print("=" * 65 + "\n")

    if _FAIL > 0:
        sys.exit(1)
