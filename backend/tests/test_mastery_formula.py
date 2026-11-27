import unittest
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.agents.evaluator.formula import (
    calculate_weighted_score,
    compute_updated_mastery,
    get_difficulty_weights,
    classify_mastery_level
)

class TestMasteryFormula(unittest.TestCase):
    def test_difficulty_weights_values(self):
        weights = get_difficulty_weights()
        self.assertEqual(weights["easy"], 1.0)
        self.assertEqual(weights["medium"], 1.25)
        self.assertEqual(weights["hard"], 1.5)

    def test_perfect_score(self):
        attempts = [
            {"is_correct": True, "difficulty": "easy"},
            {"is_correct": True, "difficulty": "medium"},
            {"is_correct": True, "difficulty": "hard"},
        ]
        weighted_score, correct, mistakes = calculate_weighted_score(attempts)
        self.assertEqual(weighted_score, 1.0)
        self.assertEqual(correct, 3)
        self.assertEqual(mistakes, 0)

    def test_zero_score(self):
        attempts = [
            {"is_correct": False, "difficulty": "easy"},
            {"is_correct": False, "difficulty": "hard"},
        ]
        weighted_score, correct, mistakes = calculate_weighted_score(attempts)
        self.assertEqual(weighted_score, 0.0)
        self.assertEqual(correct, 0)
        self.assertEqual(mistakes, 2)

    def test_weighted_difference(self):
        # Case A: gets easy wrong (weight 1.0), but gets hard right (weight 1.5)
        # Earned = 1.5 / Total = 2.5 -> 0.60
        attempts_a = [
            {"is_correct": False, "difficulty": "easy"},
            {"is_correct": True, "difficulty": "hard"},
        ]
        score_a, _, _ = calculate_weighted_score(attempts_a)

        # Case B: gets hard wrong (weight 1.5), but gets easy right (weight 1.0)
        # Earned = 1.0 / Total = 2.5 -> 0.40
        attempts_b = [
            {"is_correct": True, "difficulty": "easy"},
            {"is_correct": False, "difficulty": "hard"},
        ]
        score_b, _, _ = calculate_weighted_score(attempts_b)

        self.assertGreater(score_a, score_b)
        self.assertEqual(score_a, 0.60)
        self.assertEqual(score_b, 0.40)

    def test_initial_mastery(self):
        mastery = compute_updated_mastery(previous_mastery=None, raw_weighted_score=0.85)
        self.assertEqual(mastery, 0.85)

        mastery_zero = compute_updated_mastery(previous_mastery=0.0, raw_weighted_score=0.75)
        self.assertEqual(mastery_zero, 0.75)

    def test_spec_half_formula(self):
        # Spec: mastery_new = 0.5 * old + 0.5 * weighted_accuracy
        # Prev = 0.60, New = 0.80 -> 0.5 * 0.60 + 0.5 * 0.80 = 0.30 + 0.40 = 0.70
        mastery = compute_updated_mastery(previous_mastery=0.60, raw_weighted_score=0.80)
        self.assertEqual(mastery, 0.70)

        # Prev = 0.80, New = 0.40 -> 0.40 + 0.20 = 0.60
        mastery_drop = compute_updated_mastery(previous_mastery=0.80, raw_weighted_score=0.40)
        self.assertEqual(mastery_drop, 0.60)

    def test_mastery_classification(self):
        # weak < 0.6, strong >= 0.8
        self.assertEqual(classify_mastery_level(0.59), "weak")
        self.assertEqual(classify_mastery_level(0.60), "moderate")
        self.assertEqual(classify_mastery_level(0.79), "moderate")
        self.assertEqual(classify_mastery_level(0.80), "strong")

    def test_clamping(self):
        self.assertEqual(compute_updated_mastery(previous_mastery=1.0, raw_weighted_score=1.5), 1.0)
        self.assertEqual(compute_updated_mastery(previous_mastery=0.0, raw_weighted_score=-0.5), 0.0)

if __name__ == "__main__":
    unittest.main()
