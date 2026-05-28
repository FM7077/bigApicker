import unittest

from app.services.scoring.engine import ScoreInput, grade_for, score_stock


class ScoringTest(unittest.TestCase):
    def test_grade_for(self) -> None:
        self.assertEqual(grade_for(86), "S")
        self.assertEqual(grade_for(78), "A")
        self.assertEqual(grade_for(66), "B")

    def test_limit_up_stock_scores_higher(self) -> None:
        normal = score_stock(ScoreInput(pct_change=2, volume_ratio=1, sector_heat=60))
        strong = score_stock(ScoreInput(pct_change=10, volume_ratio=1.8, is_limit_up=True, sector_heat=85, concept_count=2))
        self.assertGreater(strong.total_score, normal.total_score)
        self.assertIn(strong.grade, {"A", "S"})


if __name__ == "__main__":
    unittest.main()
