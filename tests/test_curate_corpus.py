import json
import tempfile
import unittest
from pathlib import Path

from gpit.curate_corpus import build_inventory


class CorpusInventoryTests(unittest.TestCase):
    def test_inventory_hashes_and_counts_without_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "quarantine"
            root.mkdir()
            file = root / "sample.jsonl"
            file.write_text(
                '{"source_name":"demo","text":"GPIT menguji korpus bahasa Indonesia."}\n'
                '{"source_name":"demo","text":"GPIT menguji korpus bahasa Indonesia."}\n',
                encoding="utf-8"
            )
            report = build_inventory(root)
            self.assertEqual(report["file_count"], 1)
            self.assertEqual(report["totals"]["records"], 2)
            self.assertEqual(report["totals"]["duplicate_records"], 1)
            self.assertEqual(len(report["files"][0]["sha256"]), 64)
            self.assertFalse(report["training_authorized"])
            self.assertFalse(report["legal_approval_granted"])
            self.assertFalse(report["files"][0]["approved"])

    def test_malformed_jsonl_and_possible_personal_data_are_flagged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "review"
            root.mkdir()
            (root / "bad.jsonl").write_text(
                '{"text":"hubungi test@example.org"}\nnot-json\n', encoding="utf-8"
            )
            report = build_inventory(root)
            item = report["files"][0]
            self.assertEqual(item["malformed_records"], 1)
            self.assertIn("possible_email", item["privacy_flags"])

    def test_report_is_excluded_from_its_own_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "dataset-review"
            root.mkdir()
            (root / "corpus.txt").write_text("satu dua tiga", encoding="utf-8")
            output = root / "intake-report.json"
            output.write_text("{}", encoding="utf-8")
            report = build_inventory(root, output)
            self.assertEqual(report["file_count"], 1)
            self.assertEqual(report["files"][0]["path"], str(root / "corpus.txt"))

    def test_refuses_non_quarantine_input(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "raw-data"
            root.mkdir()
            with self.assertRaises(ValueError):
                build_inventory(root)

    def test_empty_quarantine_is_valid_inventory_but_not_training_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "quarantine"
            root.mkdir()
            report = build_inventory(root)
            self.assertEqual(report["file_count"], 0)
            self.assertEqual(report["totals"]["measured_words"], 0)
            self.assertFalse(report["training_authorized"])


if __name__ == "__main__":
    unittest.main()
