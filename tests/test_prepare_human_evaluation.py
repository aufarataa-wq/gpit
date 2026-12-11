import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prepare_human_evaluation import prepare_review, read_jsonl


def question(case_id):
    return {"id": case_id, "category": "test", "prompt": f"Prompt {case_id}"}


def answer(case_id):
    return {"id": case_id, "answer": f"Jawaban {case_id}", "model_id": "test-model", "output_tokens": 12}


def rubric(case_id):
    return {
        "case_id": case_id,
        "dimensions": ["accuracy", "instruction_following"],
        "pass_criteria": ["Kriteria lulus."],
        "failure_signals": ["Sinyal gagal."],
        "score_scale": {"0": "Gagal", "1": "Parsial", "2": "Lulus"},
        "human_review_required": True,
    }


class PrepareHumanEvaluationTests(unittest.TestCase):
    def test_creates_blank_human_review_for_each_question(self):
        rows = prepare_review([answer("A"), answer("B")], [question("A"), question("B")],
                              [rubric("A"), rubric("B")], "baseline")
        self.assertEqual([row["id"] for row in rows], ["A", "B"])
        self.assertTrue(all(row["human_review_required"] for row in rows))
        self.assertIsNone(rows[0]["review"]["dimensions"]["accuracy"]["score"])
        self.assertEqual(rows[0]["review"]["overall_verdict"], "pending")

    def test_rejects_missing_answer(self):
        with self.assertRaisesRegex(ValueError, "Cakupan ID tidak cocok"):
            prepare_review([answer("A")], [question("A"), question("B")],
                           [rubric("A"), rubric("B")])

    def test_rejects_unexpected_answer_id(self):
        with self.assertRaisesRegex(ValueError, "Cakupan ID tidak cocok"):
            prepare_review([answer("A"), answer("X")], [question("A")],
                           [rubric("A")])

    def test_rejects_duplicate_ids(self):
        with self.assertRaisesRegex(ValueError, "ID duplikat"):
            prepare_review([answer("A"), answer("A")], [question("A")], [rubric("A")])

    def test_rejects_incomplete_rubric(self):
        with self.assertRaisesRegex(ValueError, "Rubrik belum mencakup"):
            prepare_review([answer("A")], [question("A")], [])

    def test_rejects_empty_answer(self):
        invalid = answer("A")
        invalid["answer"] = "  "
        with self.assertRaisesRegex(ValueError, "Jawaban kosong"):
            prepare_review([invalid], [question("A")], [rubric("A")])

    def test_keeps_model_metadata_and_does_not_score(self):
        rows = prepare_review([answer("A")], [question("A")], [rubric("A")])
        self.assertEqual(rows[0]["model_label"], "test-model")
        self.assertEqual(rows[0]["run_metadata"]["output_tokens"], 12)
        self.assertNotIn("automatic_score", rows[0])
        self.assertIsNone(rows[0]["review"]["dimensions"]["accuracy"]["score"])

    def test_real_benchmark_has_20_rubric_cases(self):
        questions = read_jsonl(ROOT / "eval/gemma_baseline_questions.jsonl", required=("id", "prompt"))
        rubric_rows = json.loads((ROOT / "eval/human_review_rubric.json").read_text(encoding="utf-8"))
        fake_answers = [answer(row["id"]) for row in questions]
        prepared = prepare_review(fake_answers, questions, rubric_rows, "test")
        self.assertEqual(len(prepared), 20)
        self.assertEqual({row["id"] for row in prepared}, {f"ID{i:02d}" for i in range(1, 21)})
        self.assertTrue(all(row["review"]["overall_verdict"] == "pending" for row in prepared))


if __name__ == "__main__":
    unittest.main()
