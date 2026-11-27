"""
AxonAI Rule-Based Wellbeing & Struggle Detection Engine
======================================================
Strictly rule-based (deterministic), NO ML or sentiment analysis per specification.
Configured via YAML: backend/app/agents/wellbeing/rules.yaml
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
import yaml

# Path to rules YAML configuration
RULES_YAML_PATH = Path(__file__).resolve().parent / "rules.yaml"

def load_wellbeing_yaml_rules() -> Dict[str, Any]:
    """Loads rule definitions and thresholds from the YAML file."""
    if RULES_YAML_PATH.exists():
        try:
            with open(RULES_YAML_PATH, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            print(f"[Wellbeing] Warning: Failed to load rules.yaml: {e}")
    return {}

_CONFIG = load_wellbeing_yaml_rules().get("rules", {})

# Configurable Rule Thresholds (loaded from YAML with strict defaults)
MAX_FAILED_TOPIC_ATTEMPTS = _CONFIG.get("topic_struggle", {}).get("max_failed_attempts", 3)
MASTERY_PASS_THRESHOLD = _CONFIG.get("topic_struggle", {}).get("mastery_threshold", 0.70)
SUBJECT_LOW_ACCURACY_THRESHOLD = _CONFIG.get("subject_pace", {}).get("accuracy_threshold", 0.50)
MAX_QUESTION_ATTEMPTS_BEFORE_HINT = _CONFIG.get("question_hint", {}).get("attempts_threshold", 2)
CONSECUTIVE_ERRORS_FOR_BREAK = _CONFIG.get("session_fatigue", {}).get("consecutive_errors_threshold", 4)

class WellbeingRuleEngine:
    @staticmethod
    def get_yaml_config() -> Dict[str, Any]:
        return _CONFIG

    @staticmethod
    def evaluate_topic_struggle(
        topic_id: int,
        topic_name: str,
        attempt_count: int,
        mistake_count: int,
        current_mastery: float
    ) -> Optional[Dict[str, Any]]:
        """
        Rule 1: If 3+ failed attempts/mistakes without meeting mastery,
        signal to adapt learning approach.
        """
        if (attempt_count >= MAX_FAILED_TOPIC_ATTEMPTS or mistake_count >= MAX_FAILED_TOPIC_ATTEMPTS) and current_mastery < MASTERY_PASS_THRESHOLD:
            msg = _CONFIG.get("topic_struggle", {}).get(
                "supportive_message",
                f"Student has struggled across {attempt_count} attempts on '{topic_name}' with current mastery at {current_mastery*100:.1f}%."
            )
            return {
                "rule": "TOPIC_STRUGGLE_DETECTED",
                "topic_id": topic_id,
                "topic_name": topic_name,
                "severity": _CONFIG.get("topic_struggle", {}).get("severity", "HIGH"),
                "action": _CONFIG.get("topic_struggle", {}).get("action", "SWITCH_RESOURCE_TYPE"),
                "adaptation_recommendation": msg
            }
        return None

    @staticmethod
    def evaluate_subject_pace(
        subject_id: int,
        subject_name: str,
        average_accuracy: float,
        total_topics_attempted: int
    ) -> Optional[Dict[str, Any]]:
        """
        Rule 2: If overall subject accuracy is below threshold, reduce daily topic load.
        """
        threshold = SUBJECT_LOW_ACCURACY_THRESHOLD
        min_topics = _CONFIG.get("subject_pace", {}).get("min_topics_evaluated", 2)

        if total_topics_attempted >= min_topics and average_accuracy < threshold:
            msg = _CONFIG.get("subject_pace", {}).get(
                "supportive_message",
                f"Average accuracy in {subject_name} is {average_accuracy*100:.1f}%. Reducing daily pace."
            )
            return {
                "rule": "LOW_SUBJECT_ACCURACY",
                "subject_id": subject_id,
                "subject_name": subject_name,
                "severity": _CONFIG.get("subject_pace", {}).get("severity", "MEDIUM"),
                "action": _CONFIG.get("subject_pace", {}).get("action", "REDUCE_DAILY_LOAD"),
                "adaptation_recommendation": msg
            }
        return None

    @staticmethod
    def evaluate_question_hint_eligibility(
        question_id: int,
        incorrect_attempt_count: int
    ) -> bool:
        """
        Rule 3: Trigger hint if student has failed the same question >= 2 times.
        """
        return incorrect_attempt_count >= MAX_QUESTION_ATTEMPTS_BEFORE_HINT

    @staticmethod
    def evaluate_session_fatigue(
        consecutive_mistakes: int
    ) -> Optional[Dict[str, Any]]:
        """
        Rule 4: If 4 or more consecutive errors occur, recommend a mental break.
        """
        if consecutive_mistakes >= CONSECUTIVE_ERRORS_FOR_BREAK:
            msg = _CONFIG.get("session_fatigue", {}).get(
                "supportive_message",
                f"{consecutive_mistakes} consecutive mistakes detected in this session. Take a 10-15 minute rest."
            )
            return {
                "rule": "SESSION_FATIGUE_DETECTED",
                "severity": _CONFIG.get("session_fatigue", {}).get("severity", "LOW"),
                "action": _CONFIG.get("session_fatigue", {}).get("action", "RECOMMEND_BREAK"),
                "adaptation_recommendation": msg
            }
        return None
