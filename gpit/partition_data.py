"""Streaming JSONL source splitter for dataset quarantine/review.

This utility never approves data and never writes into a training directory.
Input records must identify their source explicitly. Original valid JSONL lines
are copied byte-for-byte into source/split review buckets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import BinaryIO, Iterable

from gpit.audit_data import word_count

SOURCE_KEYS = ("source_name", "source")
SPLIT_KEYS = ("split", "partition")
VALIDATION_LABELS = {"validation", "valid", "dev", "test", "validation_decontamination"}
TRAIN_LABELS = {"train", "training"}
TEXT_KEYS = {"text", "content", "prompt", "response", "completion", "instruction", "output"}


def _safe_name(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")[:48] or "source"
    suffix = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
    return f"{slug}-{suffix}"


def _source_name(row: dict) -> str | None:
    for key in SOURCE_KEYS:
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    provenance = row.get("provenance")
    if isinstance(provenance, dict):
        value = provenance.get("source_name")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _split_name(row: dict) -> str:
    for key in SPLIT_KEYS:
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            label = value.strip().lower()
            if label in VALIDATION_LABELS:
                return "validation"
            if label in TRAIN_LABELS:
                return "train"
            return "unclassified"
    category = row.get("category")
    if isinstance(category, str) and category.strip().lower() == "validation_decontamination":
        return "validation"
    return "unclassified"


def _collect_text(value, key=None) -> Iterable[str]:
    if isinstance(value, dict):
        for child_key, child in value.items():
            yield from _collect_text(child, str(child_key).lower())
    elif isinstance(value, list):
        for child in value:
            yield from _collect_text(child, key)
    elif isinstance(value, str) and (key in TEXT_KEYS or key == "messages"):
        yield value


def _word_total(row: dict) -> int:
    return sum(word_count(part) for part in _collect_text(row))


def _inside_review_area(path: Path) -> bool:
    return any(part.lower() in {"quarantine", "review", "dataset-review"} for part in path.parts)


def partition_jsonl(inputs: list[Path], output_dir: Path, write: bool = False) -> dict:
    output_dir = output_dir.resolve()
    if not _inside_review_area(output_dir):
        raise ValueError("Output path must contain a quarantine, review, or dataset-review directory.")
    if any(part.lower() in {"train", "training", "pretraining", "sft"} for part in output_dir.parts):
        raise ValueError("Output path must not be inside a training-related directory.")
    if not inputs:
        raise ValueError("At least one input JSONL file is required.")

    stats = defaultdict(lambda: {"records": 0, "words": 0, "lines": 0})
    rejects = {"malformed_json": 0, "missing_source_name": 0, "non_object": 0}
    writers: dict[Path, BinaryIO] = {}
    reject_writer = None
    report = {
        "status": "review_only",
        "written": bool(write),
        "training_authorized": False,
        "approval_changed": False,
        "input_files": [str(path) for path in inputs],
        "sources": {},
        "rejects": rejects,
        "notes": [
            "No source is approved by this operation.",
            "Training and validation records remain separate.",
            "Unclassified split records are retained outside the training split.",
            "Malformed or source-unidentified rows are preserved in rejects.jsonl when writing."
        ]
    }

    try:
        for input_path in inputs:
            with input_path.open("rb") as stream:
                for line_number, raw in enumerate(stream, 1):
                    if not raw.strip():
                        continue
                    try:
                        row = json.loads(raw)
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        rejects["malformed_json"] += 1
                        bucket = "malformed_json"
                    else:
                        if not isinstance(row, dict):
                            rejects["non_object"] += 1
                            bucket = "non_object"
                        else:
                            source = _source_name(row)
                            if source is None:
                                rejects["missing_source_name"] += 1
                                bucket = "missing_source_name"
                            else:
                                split = _split_name(row)
                                key = (source, split)
                                stats[key]["records"] += 1
                                stats[key]["words"] += _word_total(row)
                                stats[key]["lines"] += 1
                                if write:
                                    target = output_dir / _safe_name(source) / f"{split}.jsonl"
                                    target.parent.mkdir(parents=True, exist_ok=True)
                                    if target not in writers:
                                        writers[target] = target.open("ab")
                                    writers[target].write(raw)
                                continue
                    if write:
                        output_dir.mkdir(parents=True, exist_ok=True)
                        reject_path = output_dir / "rejects.jsonl"
                        if reject_writer is None:
                            reject_writer = reject_path.open("ab")
                        reject_writer.write(raw)
        report["sources"] = {
            source: {
                split: dict(values)
                for (entry_source, split), values in stats.items()
                if entry_source == source
            }
            for source in sorted({entry[0] for entry in stats})
        }
        report["totals"] = {
            "records": sum(item["records"] for item in stats.values()),
            "words": sum(item["words"] for item in stats.values()),
            "rejects": dict(rejects)
        }
        if write:
            output_dir.mkdir(parents=True, exist_ok=True)
            (output_dir / "partition-report.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8"
            )
    finally:
        for writer in writers.values():
            writer.close()
        if reject_writer is not None:
            reject_writer.close()
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Partition JSONL into source-specific review-only buckets.")
    parser.add_argument("--input", nargs="+", required=True, help="Input JSONL file(s).")
    parser.add_argument("--output", required=True, help="Destination must include a quarantine/review directory.")
    parser.add_argument("--write", action="store_true", help="Actually write review buckets; without this, perform dry-run.")
    args = parser.parse_args()
    try:
        report = partition_jsonl([Path(item) for item in args.input], Path(args.output), write=args.write)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Partition failed: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
