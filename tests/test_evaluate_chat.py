import unittest
from gpit.evaluate_chat import aggregate_scores, DIMENSIONS

class EvaluatorAggregationTests(unittest.TestCase):
    def setUp(self):
        self.results = [
            {"case_id": "case-001", "category": "explanation"},
            {"case_id": "case-002", "category": "explanation"},
            {"case_id": "case-003", "category": "planning"},
        ]

    def test_scores_are_averaged_by_category_and_overall(self):
        rows = [
            {"case_id": "case-001", **{key: 4 for key in DIMENSIONS}},
            {"case_id": "case-002", **{key: 2 for key in DIMENSIONS}},
        ]
        summary = aggregate_scores(self.results, rows)
        self.assertEqual(summary["scored_cases"], 2)
        self.assertEqual(summary["overall"]["relevance"], 3.0)
        self.assertEqual(summary["by_category"]["explanation"]["clarity"], 3.0)

    def test_null_dimensions_are_excluded(self):
        rows = [{"case_id": "case-001", **{key: None for key in DIMENSIONS}}]
        summary = aggregate_scores(self.results, rows)
        self.assertNotIn("relevance", summary["overall"])

    def test_unknown_or_duplicate_cases_are_rejected(self):
        with self.assertRaises(ValueError):
            aggregate_scores(self.results, [{"case_id": "missing"}])
        with self.assertRaises(ValueError):
            aggregate_scores(self.results, [{"case_id": "case-001"}, {"case_id": "case-001"}])

    def test_out_of_range_score_is_rejected(self):
        row = {"case_id": "case-001", **{key: 4 for key in DIMENSIONS}}
        row["factuality"] = 5
        with self.assertRaises(ValueError):
            aggregate_scores(self.results, [row])

if __name__ == "__main__":
    unittest.main()
