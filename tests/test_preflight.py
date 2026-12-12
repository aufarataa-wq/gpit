import json
import tempfile
import unittest
from pathlib import Path

from gpit.preflight import estimate_parameters, run_preflight


class PreflightTests(unittest.TestCase):
    def make_inputs(self, root, approved):
        corpus = root / "corpus.txt"
        corpus.write_text(("GPIT menguji kesiapan korpus bahasa Indonesia. " * 40), encoding="utf-8")
        manifest = root / "manifest.json"
        manifest.write_text(json.dumps({"sources": [{
            "path": str(corpus), "purpose": "pretraining",
            "origin": "Original author-created test corpus",
            "license": "CC0-1.0", "evidence": "test-fixture-evidence",
            "reviewed_by": "Adult reviewer", "reviewer_role": "qualified_adult",
            "permission_scope": ["download", "preprocessing", "model_training"],
            "approved": approved
        }]}), encoding="utf-8")
        config = root / "config.json"
        config.write_text(json.dumps({
            "vocab_size": 128, "block_size": 16, "n_layer": 2,
            "n_head": 2, "n_embd": 32, "batch_size": 2,
            "gradient_accumulation_steps": 1, "learning_rate": 0.001
        }), encoding="utf-8")
        return manifest, config

    def test_parameter_estimate_counts_tied_embedding_only_once(self):
        config = {"vocab_size": 6202, "block_size": 512, "n_layer": 7,
                  "n_head": 6, "n_embd": 384}
        self.assertEqual(estimate_parameters(config), 15_000_192)

    def test_hold_source_blocks_preflight_and_never_authorizes_training(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest, config = self.make_inputs(Path(folder), False)
            result = run_preflight(manifest, config, min_words=1)
            self.assertEqual(result["status"], "blocked")
            self.assertFalse(result["training_authorized"])
            self.assertFalse(result["legal_approval_granted"])
            self.assertIn("all_sources_approved", [x["check"] for x in result["blocking_issues"]])

    def test_approved_fixture_can_only_reach_human_review_state(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest, config = self.make_inputs(Path(folder), True)
            result = run_preflight(manifest, config, min_words=1)
            self.assertEqual(result["status"], "ready_for_human_final_review")
            self.assertGreater(result["verified_pretraining_words"], 1)
            self.assertFalse(result["training_authorized"])
            self.assertFalse(result["legal_approval_granted"])

    def test_minimum_words_is_measured_not_assumed(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest, config = self.make_inputs(Path(folder), True)
            result = run_preflight(manifest, config, min_words=1_000_000)
            self.assertEqual(result["status"], "blocked")
            self.assertIn("minimum_word_count", [x["check"] for x in result["blocking_issues"]])

    def test_validation_source_is_not_accepted_as_pretraining(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest, config = self.make_inputs(Path(folder), True)
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["sources"][0]["purpose"] = "validation"
            manifest.write_text(json.dumps(data), encoding="utf-8")
            result = run_preflight(manifest, config, min_words=1)
            self.assertEqual(result["status"], "blocked")
            self.assertIn("pretraining_only_manifest", [x["check"] for x in result["blocking_issues"]])


if __name__ == "__main__":
    unittest.main()
