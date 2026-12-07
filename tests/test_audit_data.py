import json
import tempfile
import unittest
from pathlib import Path

from gpit.audit_data import audit_manifest, word_count


class DatasetAuditTests(unittest.TestCase):
    def test_unicode_word_count(self):
        self.assertEqual(word_count("Halo dunia, GPIT belajar bahasa Indonesia."), 6)

    def test_unapproved_dataset_is_blocked_and_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            corpus = root / "corpus.txt"
            corpus.write_text("Bahasa Indonesia untuk percakapan umum. " * 8, encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sources": [{
                "path": str(corpus), "purpose": "pretraining", "origin": "test",
                "license": "not reviewed", "evidence": "pending", "reviewed_by": "pending",
                "reviewer_role": "", "permission_scope": [], "approved": False
            }]}), encoding="utf-8")
            report = audit_manifest(manifest)
            self.assertGreater(report["total_pretraining_words"], 0)
            self.assertFalse(report["training_ready"])
            self.assertIn("not_approved", report["blocking_issues"][0]["issues"])

    def test_valid_conversation_structure_is_counted_but_requires_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            chats = root / "chats.jsonl"
            chats.write_text(json.dumps({"messages": [
                {"role": "user", "content": "Kenapa langit tampak biru?"},
                {"role": "assistant", "content": "Karena hamburan Rayleigh membuat cahaya biru lebih tersebar."}
            ]}, ensure_ascii=False) + "\n", encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sources": [{
                "path": str(chats), "purpose": "conversational_sft", "origin": "test",
                "license": "pending", "evidence": "pending", "reviewed_by": "pending",
                "reviewer_role": "", "permission_scope": [], "approved": False
            }]}), encoding="utf-8")
            report = audit_manifest(manifest)
            self.assertEqual(report["total_conversations"], 1)
            self.assertFalse(report["training_ready"])

    def test_possible_email_is_flagged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            corpus = root / "corpus.txt"
            corpus.write_text("Kontak: example.person@example.com", encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sources": [{
                "path": str(corpus), "purpose": "pretraining", "origin": "test",
                "license": "pending", "evidence": "pending", "reviewed_by": "pending",
                "reviewer_role": "", "permission_scope": [], "approved": False
            }]}), encoding="utf-8")
            report = audit_manifest(manifest)
            self.assertIn("possible_email", report["sources"][0]["privacy_flags"])

    def test_approved_flag_with_placeholder_evidence_is_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            corpus = root / "corpus.txt"
            corpus.write_text("Teks bahasa Indonesia untuk pengujian dataset.", encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sources": [{
                "path": str(corpus), "purpose": "pretraining", "origin": "https://example.org/source",
                "license": "pending", "evidence": "pending", "reviewed_by": "pending",
                "reviewer_role": "qualified_adult", "permission_scope": ["model_training"],
                "approved": True
            }]}), encoding="utf-8")
            report = audit_manifest(manifest)
            self.assertFalse(report["training_ready"])
            issues = report["blocking_issues"][0]["issues"]
            self.assertIn("missing_or_placeholder_metadata:license", issues)
            self.assertIn("missing_or_placeholder_metadata:evidence", issues)
            self.assertIn("missing_or_placeholder_metadata:reviewed_by", issues)

    def test_non_object_source_is_reported_not_crashed(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest = Path(folder) / "manifest.json"
            manifest.write_text(json.dumps({"sources": ["not-an-object"]}), encoding="utf-8")
            report = audit_manifest(manifest)
            self.assertFalse(report["training_ready"])
            self.assertIn("source_entry_must_be_object", report["sources"][0]["issues"])


if __name__ == "__main__":
    unittest.main()
