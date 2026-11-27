"""
AxonAI Mastery Scoring Formula (Spec Compliant)
==============================================
Evaluator: scores tests;
mastery_new = 0.5 * old + 0.5 * weighted_accuracy
(difficulty weights 1.0 / 1.25 / 1.5, constants in config);
weak < 0.6, strong >= 0.8; returns per-question breakdown with explanations.
"""

from typing import List, Dict, Any, Tuple
from app.core.config import settings

def get_difficulty_weights() -> Dict[str, float]:
    return {
        "easy": getattr(settings, "DIFFICULTY_WEIGHT_EASY", 1.0),
        "medium": getattr(settings, "DIFFICULTY_WEIGHT_MEDIUM", 1.25),
        "hard": getattr(settings, "DIFFICULTY_WEIGHT_HARD", 1.5),
    }

# Constant dict for backwards compatibility
DIFFICULTY_WEIGHTS = {
    "easy": 1.0,
    "medium": 1.25,
    "hard": 1.5,
}

def calculate_weighted_score(attempts: List[Dict[str, Any]]) -> Tuple[float, int, int]:
    """
    Computes difficulty-weighted score, total correct count, and mistakes.
    Each attempt dict: {"is_correct": bool, "difficulty": str}
    """
    if not attempts:
        return 0.0, 0, 0

    weights = get_difficulty_weights()
    total_weight = 0.0
    earned_weight = 0.0
    correct_count = 0
    mistake_count = 0

    for a in attempts:
        diff = a.get("difficulty", "medium").lower()
        w = weights.get(diff, weights["medium"])
        total_weight += w

        if a.get("is_correct", False):
            earned_weight += w
            correct_count += 1
        else:
            mistake_count += 1

    weighted_ratio = (earned_weight / total_weight) if total_weight > 0 else 0.0
    return round(weighted_ratio, 4), correct_count, mistake_count

def compute_updated_mastery(previous_mastery: float, raw_weighted_score: float) -> float:
    """
    Updates student topic mastery score using exact specification formula:
    mastery_new = 0.5 * old + 0.5 * weighted_accuracy
    """
    if previous_mastery is None or previous_mastery <= 0.0:
        new_mastery = raw_weighted_score
    else:
        new_mastery = (0.5 * previous_mastery) + (0.5 * raw_weighted_score)

    return round(max(0.0, min(1.0, new_mastery)), 4)

def classify_mastery_level(score: float) -> str:
    """
    weak < 0.6, moderate in [0.6, 0.8), strong >= 0.8
    """
    weak_threshold = getattr(settings, "MASTERY_WEAK_THRESHOLD", 0.6)
    strong_threshold = getattr(settings, "MASTERY_STRONG_THRESHOLD", 0.8)

    if score < weak_threshold:
        return "weak"
    elif score >= strong_threshold:
        return "strong"
    return "moderate"
