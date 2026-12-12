import json
import tempfile
import unittest
from pathlib import Path
from gpit.artifact_audit import audit_artifacts

class ArtifactAuditTests(unittest.TestCase):
    def test_missing_checkpoint_and_tokenizer_are_reported_as_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "configs").mkdir()
            (root / "configs" / "small.json").write_text(json.dumps({
                "vocab_size": 6202, "block_size": 512, "n_layer": 7,
                "n_head": 6, "n_embd": 384
            }), encoding="utf-8")
            report = audit_artifacts(root)
            self.assertEqual(report["status"], "blocked_missing_artifacts")
            self.assertFalse(report["inference_ready"])
            self.assertEqual(report["estimated_parameters"], 15_000_192)
            self.assertEqual(report["checkpoint_files"], [])
            self.assertEqual(report["tokenizer_files"], [])

    def test_checkpoint_and_tokenizer_presence_is_only_a_validation_gate(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "configs").mkdir()
            (root / "checkpoints").mkdir()
            (root / "configs" / "small.json").write_text(json.dumps({
                "vocab_size": 128, "block_size": 16, "n_layer": 2,
                "n_head": 2, "n_embd": 32
            }), encoding="utf-8")
            (root / "checkpoints" / "latest.pt").write_bytes(b"placeholder")
            (root / "checkpoints" / "tokenizer.model").write_bytes(b"placeholder")
            report = audit_artifacts(root)
            self.assertEqual(report["status"], "ready_for_checkpoint_validation")
            self.assertTrue(report["inference_ready"])
            self.assertTrue(any("does not load" in note for note in report["limitations"]))

if __name__ == "__main__":
    unittest.main()
