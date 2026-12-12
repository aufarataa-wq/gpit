import json
import tempfile
import unittest
from pathlib import Path

from gpit.conversational_sft_quality import audit_jsonl, validate_record


class ConversationalSFTQualityTests(unittest.TestCase):
    def test_valid_multi_turn_conversation(self):
        row = {"messages": [
            {"role": "user", "content": "Jelaskan fotosintesis."},
            {"role": "assistant", "content": "Fotosintesis adalah proses tumbuhan mengubah energi cahaya menjadi energi kimia."},
            {"role": "user", "content": "Mengapa penting?"},
            {"role": "assistant", "content": "Proses ini membantu menyediakan bahan organik dan oksigen."},
        ]}
        issues, flags = validate_record(row)
        self.assertEqual(issues, [])
        self.assertEqual(flags, [])

    def test_rejects_wrong_role_order_and_missing_assistant_end(self):
        row = {"messages": [
            {"role": "user", "content": "Pertanyaan"},
            {"role": "user", "content": "Pertanyaan kedua"},
        ]}
        issues, _ = validate_record(row)
        self.assertIn("conversation_must_end_with_assistant", issues)
        self.assertTrue(any("role_order" in issue for issue in issues))

    def test_flags_contact_details_and_credentials(self):
        row = {"messages": [
            {"role": "user", "content": "Hubungi test@example.org"},
            {"role": "assistant", "content": "API_KEY=secret-value jangan dibagikan."},
        ]}
        issues, flags = validate_record(row)
        self.assertIn("possible_email", flags)
        self.assertIn("possible_credential", flags)

    def test_rejects_extra_fields_and_oversized_records(self):
        self.assertIn("record_must_contain_only_messages",
                      validate_record({"messages": [], "source": "private"})[0])
        row = {"messages": [
            {"role": "user", "content": "x" * 120},
            {"role": "assistant", "content": "y" * 120},
        ]}
        self.assertIn("conversation_exceeds_max_characters",
                      validate_record(row, max_chars=200)[0])

    def test_audit_is_read_only_and_never_approves(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "candidate.jsonl"
            row = {"messages": [
                {"role": "user", "content": "Apa itu gravitasi?"},
                {"role": "assistant", "content": "Gravitasi adalah interaksi yang menyebabkan benda bermassa saling tarik-menarik."},
            ]}
            original = json.dumps(row, ensure_ascii=False) + "\\n"
            path.write_text(original, encoding="utf-8")
            report = audit_jsonl(path)
            self.assertEqual(report["records"], 1)
            self.assertEqual(report["valid_records"], 1)
            self.assertFalse(report["training_authorized"])
            self.assertFalse(report["approved"])
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_detects_malformed_and_duplicate_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "candidate.jsonl"
            row = {"messages": [
                {"role": "user", "content": "Apa itu atom?"},
                {"role": "assistant", "content": "Atom adalah unit dasar materi."},
            ]}
            line = json.dumps(row, ensure_ascii=False)
            path.write_text(line + "\\n" + line + "\\n" + "{broken\\n", encoding="utf-8")
            report = audit_jsonl(path)
            self.assertEqual(report["duplicate_records"], 1)
            self.assertEqual(report["malformed_lines"], 1)
            self.assertEqual(report["status"], "needs_review")


if __name__ == "__main__":
    unittest.main()
