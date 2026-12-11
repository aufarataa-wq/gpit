import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_gemma_outputs import audit_rows, load_expected_ids, load_jsonl


class GemmaOutputAuditTests(unittest.TestCase):
    def test_counts_limits_and_detects_dangling_endings(self):
        rows = [
            {"id": "A1", "answer": "Jawaban selesai.", "output_tokens": 12,
             "finish_reason": "eos", "hit_max_new_tokens": False, "thinking_detected": False},
            {"id": "A2", "answer": "Penjelasan ini jangan", "output_tokens": 20,
             "finish_reason": "max_new_tokens", "hit_max_new_tokens": True, "thinking_detected": True},
        ]
        report = audit_rows(rows, ["A1", "A2", "A3"])
        self.assertEqual(report["rows"], 2)
        self.assertEqual(report["hit_max_new_tokens"], 1)
        self.assertEqual(report["thinking_channel_detected"], 1)
        self.assertEqual(report["missing_ids"], ["A3"])
        flags = {item["flag"] for item in report["issues"]}
        self.assertIn("possible_incomplete_ending", flags)
        self.assertIn("thinking_channel_detected", flags)

    def test_rejects_duplicate_ids(self):
        rows = [
            {"id": "A1", "answer": "a", "output_tokens": 1, "finish_reason": "eos", "hit_max_new_tokens": False},
            {"id": "A1", "answer": "b", "output_tokens": 1, "finish_reason": "eos", "hit_max_new_tokens": False},
        ]
        with self.assertRaises(ValueError):
            audit_rows(rows)

    def test_load_jsonl_rejects_missing_required_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.jsonl"
            path.write_text(json.dumps({"id": "A1"}) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_jsonl(path)

    def test_expected_ids_accept_question_records_without_answer_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.jsonl"
            path.write_text(
                json.dumps({"id": "A1", "prompt": "Pertanyaan"}) + "\\n",
                encoding="utf-8",
            )
            self.assertEqual(load_expected_ids(path), ["A1"])

    def test_expected_ids_reject_duplicates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.jsonl"
            record = json.dumps({"id": "A1", "prompt": "Pertanyaan"})
            path.write_text(record + "\\n" + record + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplikat"):
                load_expected_ids(path)

    def test_audit_without_expected_ids_has_no_unexpected_ids(self):
        row = {"id": "A1", "answer": "Selesai.", "output_tokens": 2,
               "finish_reason": "eos", "hit_max_new_tokens": False}
        report = audit_rows([row])
        self.assertEqual(report["missing_ids"], [])
        self.assertEqual(report["unexpected_ids"], [])
        self.assertIsNone(report["expected_rows"])

    def test_audit_rejects_empty_rows(self):
        with self.assertRaisesRegex(ValueError, "Tidak ada baris"):
            audit_rows([])

    def test_load_jsonl_reads_valid_records(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "valid.jsonl"
            row = {"id": "A1", "answer": "Selesai.", "output_tokens": 2,
                   "finish_reason": "eos", "hit_max_new_tokens": False}
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            self.assertEqual(load_jsonl(path)[0]["id"], "A1")


if __name__ == "__main__":
    unittest.main()
