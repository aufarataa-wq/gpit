import json
import tempfile
import unittest
from pathlib import Path

from scripts.run_gemma_baseline import read_cases


class GemmaBaselineCasesTests(unittest.TestCase):
    def test_reads_valid_jsonl_cases(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.jsonl"
            path.write_text(
                json.dumps({"id": "A1", "category": "umum", "prompt": "Apa itu air?"}) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(read_cases(path)[0]["id"], "A1")

    def test_rejects_missing_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.jsonl"
            path.write_text(json.dumps({"id": "A1", "prompt": "Pertanyaan"}) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_cases(path)

    def test_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.jsonl"
            item = {"id": "A1", "category": "umum", "prompt": "Apa itu air?"}
            path.write_text(json.dumps(item) + "\n" + json.dumps(item) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_cases(path)


if __name__ == "__main__":
    unittest.main()
