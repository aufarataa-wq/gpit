import json
import tempfile
import unittest
from pathlib import Path

from gpit.partition_data import partition_jsonl


class DatasetPartitionTests(unittest.TestCase):
    def test_dry_run_counts_by_source_and_split_without_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "mixed.jsonl"
            source.write_text(
                '{"source_name":"alpha","split":"train","text":"Halo dunia GPIT"}\n'
                '{"source_name":"alpha","split":"validation","text":"Uji model"}\n'
                '{"source_name":"beta","split":"train","messages":[{"role":"user","content":"Apa kabar?"}]}\n',
                encoding="utf-8"
            )
            output = root / "quarantine"
            report = partition_jsonl([source], output, write=False)
            self.assertEqual(report["totals"]["records"], 3)
            self.assertEqual(report["sources"]["alpha"]["train"]["words"], 3)
            self.assertEqual(report["sources"]["alpha"]["validation"]["records"], 1)
            self.assertFalse(output.exists())
            self.assertFalse(report["training_authorized"])

    def test_write_preserves_original_bytes_and_separates_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "mixed.jsonl"
            train = b'{"source_name":"A / B","split":"train","text":"teks asli"}  \n'
            valid = b'{"source_name":"A / B","split":"validation","text":"teks valid"}\n'
            source.write_bytes(train + valid)
            output = root / "review"
            report = partition_jsonl([source], output, write=True)
            bucket = next(output.glob("*/train.jsonl"))
            validation = next(output.glob("*/validation.jsonl"))
            self.assertEqual(bucket.read_bytes(), train)
            self.assertEqual(validation.read_bytes(), valid)
            self.assertEqual(report["totals"]["records"], 2)
            self.assertFalse(report["approval_changed"])
            self.assertTrue((output / "partition-report.json").is_file())

    def test_malformed_and_missing_source_are_preserved_as_rejects(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "mixed.jsonl"
            malformed = b'{"source_name":\n'
            missing = b'{"text":"tanpa identitas sumber"}\n'
            source.write_bytes(malformed + missing)
            output = root / "dataset-review"
            report = partition_jsonl([source], output, write=True)
            self.assertEqual(report["rejects"]["malformed_json"], 1)
            self.assertEqual(report["rejects"]["missing_source_name"], 1)
            self.assertEqual((output / "rejects.jsonl").read_bytes(), malformed + missing)

    def test_rejects_output_path_that_could_enter_training(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input.jsonl"
            source.write_text('{"source_name":"x","text":"y"}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                partition_jsonl([source], root / "review" / "training", write=False)

    def test_unknown_split_is_quarantined_as_unclassified(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "input.jsonl"
            source.write_text('{"source_name":"x","split":"maybe","text":"satu dua"}\n', encoding="utf-8")
            report = partition_jsonl([source], root / "review", write=False)
            self.assertEqual(report["sources"]["x"]["unclassified"]["records"], 1)


if __name__ == "__main__":
    unittest.main()
