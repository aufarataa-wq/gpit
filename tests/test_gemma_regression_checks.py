import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GemmaRegressionReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "eval/gemma_baseline_questions.jsonl").open(encoding="utf-8") as stream:
            cls.question_ids = {
                json.loads(line)["id"]
                for line in stream
                if line.strip()
            }
        cls.checks = json.loads(
            (ROOT / "eval/gemma_regression_checks.json").read_text(encoding="utf-8")
        )

    def test_regression_checks_reference_existing_questions(self):
        case_ids = [item["case_id"] for item in self.checks]
        self.assertEqual(len(case_ids), len(set(case_ids)))
        self.assertTrue(set(case_ids).issubset(self.question_ids))

    def test_audited_failure_cases_are_covered(self):
        required = {"ID03", "ID09", "ID12", "ID13", "ID14", "ID18", "ID20"}
        self.assertTrue(required.issubset({item["case_id"] for item in self.checks}))

    def test_each_check_requires_human_review_and_has_criteria(self):
        for item in self.checks:
            with self.subTest(case_id=item["case_id"]):
                self.assertTrue(item["human_review_required"])
                self.assertTrue(item["dimensions"])
                self.assertTrue(item["pass_criteria"])
                self.assertTrue(item["failure_signals"])

    def test_checks_are_not_configured_as_automatic_model_scoring(self):
        for item in self.checks:
            with self.subTest(case_id=item["case_id"]):
                self.assertNotIn("score", item)
                self.assertNotIn("expected_answer", item)


if __name__ == "__main__":
    unittest.main()
