import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gpit.import_open_legal_corpus import import_corpus


class OpenLegalCorpusImportTests(unittest.TestCase):
    def test_keeps_only_complete_norm_units_and_preserves_attribution(self):
        source = [
            {"chunk_id": "a", "document_id": "law-1", "official_title": "UU Contoh",
             "citation_str": "Pasal 1", "content_role": "norma", "is_fragment": False,
             "text": "Ketentuan pertama berlaku."},
            {"chunk_id": "b", "content_role": "norma", "is_fragment": True,
             "text": "Fragmen tidak utuh."},
            {"chunk_id": "c", "content_role": "administratif", "is_fragment": False,
             "text": "Metadata administratif."},
        ]
        payload = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in source).encode()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "quarantine" / "sample.jsonl"
            with patch("gpit.import_open_legal_corpus.urllib.request.urlopen") as open_url:
                from io import BytesIO
                open_url.return_value.__enter__.return_value = BytesIO(payload)
                report = import_corpus(output)
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(report["records"], 1)
        self.assertEqual(rows[0]["id"], "a")
        self.assertEqual(rows[0]["license"], "CC-BY-4.0")
        self.assertIn("Mendeley Data", rows[0]["attribution"])
        self.assertFalse(report["approved"])
        self.assertFalse(report["training_authorized"])


if __name__ == "__main__":
    unittest.main()
