"""Download and curate the CC BY 4.0 Indonesian legislation corpus sample.

The output is deliberately written under data/quarantine. This script does not
approve the source, change the manifest approval flag, or start training.
"""
from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://huggingface.co/datasets/Fayizz/indonesian-legislation-norms/"
    "resolve/d70cbf0d19dadbb93088b60afd04efa83d46ab02/chunks.jsonl"
)
ATTRIBUTION = (
    "Qausar, Prabowo, Arifin & Isa, Indonesian Legislation Norm-Unit Corpus, "
    "Binus University, Mendeley Data, DOI 10.17632/8wpjvhh7g2.1; "
    "processed artifacts by Fayizz, CC BY 4.0."
)


def import_corpus(output: Path, limit: int | None = None) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    count = words = skipped = 0
    with urllib.request.urlopen(SOURCE_URL, timeout=60) as response, output.open("w", encoding="utf-8") as dst:
        for raw_line in response:
            try:
                row = json.loads(raw_line)
            except (UnicodeDecodeError, json.JSONDecodeError):
                skipped += 1
                continue
            if row.get("content_role") != "norma" or row.get("is_fragment") is not False:
                skipped += 1
                continue
            body = row.get("text")
            if not isinstance(body, str) or not body.strip():
                skipped += 1
                continue
            record = {
                "id": row.get("chunk_id"),
                "document_id": row.get("document_id"),
                "title": row.get("official_title"),
                "citation": row.get("citation_str"),
                "text": body.strip(),
                "source_dataset": "Fayizz/indonesian-legislation-norms",
                "source_doi": "10.17632/8wpjvhh7g2.1",
                "license": "CC-BY-4.0",
                "attribution": ATTRIBUTION,
            }
            dst.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
            words += len(body.split())
            if limit is not None and count >= limit:
                break
    return {
        "output": str(output),
        "records": count,
        "words_approx": words,
        "skipped_rows": skipped,
        "status": "quarantine_review_only",
        "approved": False,
        "training_authorized": False,
        "attribution": ATTRIBUTION,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/quarantine/indonesian_legislation_norms.jsonl")
    parser.add_argument("--limit", type=int, default=None, help="Optional maximum retained norm units.")
    args = parser.parse_args()
    report = import_corpus(Path(args.output), args.limit)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
