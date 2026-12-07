import json
import tempfile
import unittest
from pathlib import Path

from gpit.data import approved_source


class DatasetApprovalGateTests(unittest.TestCase):
    def test_training_loader_rejects_template_metadata_even_when_approved(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            corpus = root / "corpus.txt"
            corpus.write_text("Contoh teks untuk pengujian GPIT. " * 10, encoding="utf-8")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sources": [{
                "path": str(corpus),
                "purpose": "pretraining",
                "origin": "REPLACE_WITH_ORIGINAL_SOURCE",
                "license": "REPLACE_WITH_LICENSE_OR_WRITTEN_PERMISSION",
                "evidence": "REPLACE_WITH_PRIVATE_EVIDENCE_REFERENCE",
                "reviewed_by": "REPLACE_WITH_REVIEWER_REFERENCE",
                "reviewer_role": "qualified_adult",
                "permission_scope": ["model_training"],
                "approved": True
            }]}), encoding="utf-8")
            with self.assertRaises(PermissionError):
                approved_source(corpus, manifest, "pretraining")


if __name__ == "__main__":
    unittest.main()
