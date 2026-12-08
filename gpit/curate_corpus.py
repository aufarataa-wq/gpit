"""Read-only corpus inventory for quarantined GPIT source files.

This inventories bytes and quality signals. It never approves data, edits files,
or writes anything into a training directory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from gpit.audit_data import word_count

SUPPORTED = {".txt", ".md", ".jsonl", ".json", ".csv"}
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?62|0)\d[\d .()-]{7,}\d(?!\w)")
TEXT_KEYS = {"text", "content", "prompt", "response", "completion", "instruction",
             "output", "title", "body", "summary", "messages"}


def _strings(value, key=None):
    if isinstance(value, dict):
        for child_key, child in value.items():
            yield from _strings(child, str(child_key).lower())
    elif isinstance(value, list):
        for child in value:
            yield from _strings(child, key)
    elif isinstance(value, str):
        if key is None or key in TEXT_KEYS:
            yield value


def _inside_review_area(path: Path) -> bool:
    return any(part.lower() in {"quarantine", "review", "dataset-review"} for part in path.parts)


def _file_stats(path: Path) -> dict:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    result = {
        "path": str(path),
        "bytes": len(raw),
        "sha256": digest,
        "format": path.suffix.lower(),
        "records": 0,
        "words": 0,
        "duplicate_records": 0,
        "malformed_records": 0,
        "privacy_flags": [],
        "encoding": "utf-8",
        "status": "review_only",
        "training_eligible": False,
        "approved": False,
    }
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        result["encoding"] = "invalid_utf8"
        result["malformed_records"] = 1
        return result

    flags = set()
    if EMAIL_RE.search(content):
        flags.add("possible_email")
    if PHONE_RE.search(content):
        flags.add("possible_phone_number")

    if path.suffix.lower() in {".txt", ".md"}:
        result["records"] = sum(1 for line in content.splitlines() if line.strip())
        result["words"] = word_count(content)
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        result["duplicate_records"] = len(lines) - len(set(lines))
    elif path.suffix.lower() == ".jsonl":
        seen = set()
        for line in content.splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, (dict, list)):
                    raise ValueError("record must be object or array")
                canonical = json.dumps(row, ensure_ascii=False, sort_keys=True)
                key = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                result["records"] += 1
                result["words"] += sum(word_count(item) for item in _strings(row))
                if key in seen:
                    result["duplicate_records"] += 1
                seen.add(key)
            except (json.JSONDecodeError, ValueError):
                result["malformed_records"] += 1
    elif path.suffix.lower() == ".json":
        try:
            value = json.loads(content)
            result["records"] = len(value) if isinstance(value, list) else 1
            result["words"] = sum(word_count(item) for item in _strings(value))
        except json.JSONDecodeError:
            result["malformed_records"] = 1
    elif path.suffix.lower() == ".csv":
        import io
        rows = list(csv.DictReader(io.StringIO(content)))
        result["records"] = len(rows)
        result["words"] = sum(
            word_count(value)
            for row in rows
            for key, value in row.items()
            if key and key.lower() in TEXT_KEYS and isinstance(value, str)
        )
        seen = set()
        for row in rows:
            key = hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
            if key in seen:
                result["duplicate_records"] += 1
            seen.add(key)

    result["privacy_flags"] = sorted(flags)
    return result


def build_inventory(root, output=None) -> dict:
    root = Path(root).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Quarantine/review directory not found: {root}")
    if not _inside_review_area(root):
        raise ValueError("Input root must contain a quarantine, review, or dataset-review directory.")
    output_path = Path(output).resolve() if output else None
    if output_path and not _inside_review_area(output_path):
        raise ValueError("Inventory report must be written inside a quarantine/review directory.")

    files = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink() or path.suffix.lower() not in SUPPORTED:
            continue
        resolved = path.resolve()
        if output_path and resolved == output_path:
            continue
        files.append(_file_stats(path))

    return {
        "schema_version": 1,
        "status": "review_only",
        "training_authorized": False,
        "legal_approval_granted": False,
        "file_count": len(files),
        "totals": {
            "bytes": sum(item["bytes"] for item in files),
            "records": sum(item["records"] for item in files),
            "measured_words": sum(item["words"] for item in files),
            "duplicate_records": sum(item["duplicate_records"] for item in files),
            "malformed_records": sum(item["malformed_records"] for item in files),
            "files_with_privacy_flags": sum(bool(item["privacy_flags"]) for item in files),
        },
        "files": files,
        "limitations": [
            "Word counts are lexical measurements, not tokenizer token counts.",
            "Privacy regexes are screening signals, not a complete personal-data detector.",
            "Duplicate detection is within each file, not across files.",
            "A SHA-256 hash proves byte identity only, not source authenticity or legal rights.",
            "No content is approved or made eligible for training by this report."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description="Inventory quarantined corpus files without approving them.")
    parser.add_argument("--root", default="data/quarantine")
    parser.add_argument("--output", default="data/quarantine/intake-report.json")
    args = parser.parse_args()
    try:
        report = build_inventory(args.root, args.output)
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Inventory failed: {exc}\n")
    print(json.dumps({k: v for k, v in report.items() if k != "files"}, ensure_ascii=False, indent=2))
    print(f"Inventory saved to {args.output}; training authorized: no")


if __name__ == "__main__":
    main()
