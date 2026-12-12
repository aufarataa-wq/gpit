import json
import tempfile
import unittest
from pathlib import Path

from gpit.gemma_qlora_preflight import inspect_qlora_readiness


class GemmaQloraPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = self.root / "qlora.json"
        self.config.write_text(json.dumps({
            "model_id": "google/gemma-4-E4B-it",
            "max_length": 512,
            "rank": 8,
            "alpha": 16,
            "target_modules": ["q_proj"],
            "training": {
                "epochs": 1,
                "per_device_train_batch_size": 1,
                "per_device_eval_batch_size": 1,
                "gradient_accumulation_steps": 2,
                "optimizer": "adamw_torch",
                "logging_steps": 1,
                "learning_rate": 0.0001,
                "weight_decay": 0.01,
                "warmup_ratio": 0.03,
                "lr_scheduler_type": "cosine",
                "max_grad_norm": 1.0,
            },
        }), encoding="utf-8")
        self.data = self.root / "approved.jsonl"
        self.data.write_text(json.dumps({"messages": [
            {"role": "user", "content": "Apa itu hujan?"},
            {"role": "assistant", "content": "Hujan adalah presipitasi air."},
        ]}, ensure_ascii=False) + "\n", encoding="utf-8")
        self.manifest = self.root / "manifest.json"

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self, approved):
        self.manifest.write_text(json.dumps({"sources": [{
            "path": str(self.data),
            "purpose": "conversational_sft",
            "origin": "User-created test fixture",
            "license": "CC0-1.0",
            "evidence": "Created locally for automated tests",
            "reviewed_by": "Qualified adult test reviewer",
            "reviewer_role": "qualified_adult",
            "permission_scope": ["model_training"],
            "approved": approved,
        }]}), encoding="utf-8")

    def test_unapproved_source_stays_blocked_without_reading_it_for_training(self):
        self.write_manifest(False)
        report = inspect_qlora_readiness(self.manifest, self.config)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["approved_conversational_sft_sources"], 0)
        self.assertFalse(report["model_weights_loaded"])
        self.assertFalse(report["training_started"])
        self.assertFalse(report["dataset_approval_changed"])

    def test_approved_fixture_is_validated_but_training_is_not_started(self):
        self.write_manifest(True)
        report = inspect_qlora_readiness(self.manifest, self.config)
        self.assertEqual(report["status"], "ready_for_manual_qlora_dry_run")
        self.assertEqual(report["validated_conversations"], 1)
        self.assertFalse(report["model_weights_loaded"])
        self.assertFalse(report["training_started"])

    def test_missing_manifest_is_blocked(self):
        report = inspect_qlora_readiness(self.root / "missing.json", self.config)
        self.assertEqual(report["status"], "blocked")
        self.assertTrue(report["blocking_issues"])

    def test_bad_config_is_blocked(self):
        self.config.write_text("{", encoding="utf-8")
        self.write_manifest(True)
        report = inspect_qlora_readiness(self.manifest, self.config)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("Invalid QLoRA config", report["blocking_issues"][0])


if __name__ == "__main__":
    unittest.main()
