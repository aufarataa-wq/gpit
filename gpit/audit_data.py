"""Privacy-conscious dataset intake audit for GPIT.

This tool checks structure and records permission status. It cannot determine
whether a license legally permits model training; a qualified human reviewer
must inspect the original terms and evidence.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

REQUIRED = ("path", "purpose", "origin", "license", "evidence", "reviewed_by",
            "reviewer_role", "permission_scope")
PLACEHOLDERS = {"", "pending", "unknown", "tbd", "n/a", "not reviewed", "not checked"}
WORD_RE = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?62|0)\d[\d .()-]{7,}\d(?!\w)")


def word_count(text):
    return len(WORD_RE.findall(text))


def _privacy_flags(text):
    flags = []
    if EMAIL_RE.search(text):
        flags.append("possible_email")
    if PHONE_RE.search(text):
        flags.append("possible_phone_number")
    return flags


def _metadata_issues(source):
    issues = []
    if not isinstance(source, dict):
        return ["source_entry_must_be_object"]
    for key in REQUIRED:
        value = source.get(key)
        if value is None or value == "" or (isinstance(value, str) and (value.strip().lower() in PLACEHOLDERS or value.strip().lower().startswith(("replace_with", "todo:", "tbd:")))):
            issues.append("missing_or_placeholder_metadata:" + key)
    if source.get("purpose") not in ("pretraining", "conversational_sft"):
        issues.append("invalid_purpose")
    if source.get("reviewer_role") != "qualified_adult":
        issues.append("qualified_adult_review_missing")
    scope = source.get("permission_scope")
    if not isinstance(scope, list) or "model_training" not in scope:
        issues.append("model_training_permission_not_recorded")
    if source.get("approved") is not True:
        issues.append("not_approved")
    return issues


def audit_manifest(manifest_path):
    manifest_path = Path(manifest_path)
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("Manifest root must be a JSON object")
    sources = manifest.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("Manifest must contain a non-empty sources array")

    report = {"manifest": str(manifest_path), "source_count": len(sources),
              "sources": [], "total_pretraining_words": 0,
              "total_conversations": 0, "blocking_issues": []}
    seen_paths = set()

    for index, source in enumerate(sources, 1):
        if not isinstance(source, dict):
            item = {"index": index, "path": "", "purpose": "", "approved": False,
                    "word_count": 0, "conversation_count": 0,
                    "duplicate_records": 0, "privacy_flags": [],
                    "issues": ["source_entry_must_be_object"]}
            report["blocking_issues"].append({"path": "", "issues": item["issues"]})
            report["sources"].append(item)
            continue

        item = {"index": index, "path": source.get("path", ""),
                "purpose": source.get("purpose", ""), "approved": source.get("approved") is True,
                "word_count": 0, "conversation_count": 0,
                "duplicate_records": 0, "privacy_flags": [],
                "issues": _metadata_issues(source)}
        purpose = source.get("purpose")
        path_value = source.get("path", "")
        if not isinstance(path_value, str) or not path_value.strip():
            item["issues"].append("invalid_path")
            path = None
        else:
            if path_value in seen_paths:
                item["issues"].append("duplicate_manifest_path")
            seen_paths.add(path_value)
            path = Path(path_value)

        if path is None or not path.is_file():
            item["issues"].append("file_missing")
        else:
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError) as exc:
                content = None
                item["issues"].append(f"file_unreadable:{type(exc).__name__}")
            if content is not None:
                item["privacy_flags"] = _privacy_flags(content)
                if purpose == "pretraining":
                    item["word_count"] = word_count(content)
                    report["total_pretraining_words"] += item["word_count"]
                    if item["word_count"] == 0:
                        item["issues"].append("empty_pretraining_corpus")
                    lines = [line.strip() for line in content.splitlines() if line.strip()]
                    item["duplicate_records"] = len(lines) - len(set(lines))
                elif purpose == "conversational_sft":
                    seen = set()
                    for line_no, line in enumerate(content.splitlines(), 1):
                        if not line.strip():
                            continue
                        try:
                            row = json.loads(line)
                            if not isinstance(row, dict):
                                raise ValueError("each JSONL row must be an object")
                            messages = row["messages"]
                            if not isinstance(messages, list) or len(messages) < 2:
                                raise ValueError("messages must contain at least two turns")
                            previous = None
                            roles = []
                            texts = []
                            for msg in messages:
                                if not isinstance(msg, dict):
                                    raise ValueError("each message must be an object")
                                role, body = msg.get("role"), msg.get("content")
                                if role not in ("system", "user", "assistant") or not isinstance(body, str) or not body.strip():
                                    raise ValueError("invalid role or empty content")
                                if role == "system" and roles:
                                    raise ValueError("system message must be first")
                                if role != "system" and previous == role:
                                    raise ValueError("user and assistant turns must alternate")
                                roles.append(role)
                                texts.append(body.strip())
                                previous = role
                            if "user" not in roles or roles[-1] != "assistant":
                                raise ValueError("conversation must contain user and end with assistant")
                            canonical = json.dumps(row, ensure_ascii=False, sort_keys=True)
                            digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                            if digest in seen:
                                item["duplicate_records"] += 1
                            seen.add(digest)
                            item["conversation_count"] += 1
                            item["word_count"] += word_count(" ".join(texts))
                        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                            item["issues"].append(f"invalid_jsonl_line_{line_no}:{exc}")
                    report["total_conversations"] += item["conversation_count"]
                    if item["conversation_count"] == 0:
                        item["issues"].append("empty_conversation_dataset")
        if item["privacy_flags"]:
            item["issues"].append("possible_personal_data_review_required")
        if item["duplicate_records"]:
            item["issues"].append("duplicate_records_found")
        if item["issues"]:
            report["blocking_issues"].append({"path": item["path"], "issues": item["issues"]})
        report["sources"].append(item)

    report["training_ready"] = not report["blocking_issues"]
    return report


def main():
    parser = argparse.ArgumentParser(description="Audit GPIT dataset structure and approval records.")
    parser.add_argument("--manifest", default="data/manifest.json")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()
    try:
        report = audit_manifest(args.manifest)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f"Dataset audit failed: {exc}\n")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Sources: {report['source_count']}")
        print(f"Pretraining words: {report['total_pretraining_words']}")
        print(f"Conversations: {report['total_conversations']}")
        for item in report["sources"]:
            print(f"- {item['path']} [{item['purpose']}] approved={item['approved']} words={item['word_count']} conversations={item['conversation_count']}")
            for issue in item["issues"]:
                print(f"    ISSUE: {issue}")
        print("TRAINING READY" if report["training_ready"] else "BLOCKED: review issues before training")
    if not report["training_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
