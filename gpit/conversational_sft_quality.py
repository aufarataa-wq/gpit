"""Deterministic, read-only quality gate for GPIT conversational SFT JSONL.

A passing report means structurally clean for human review only. It never
approves rights, privacy, or training eligibility and never modifies data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

EMAIL_RE = re.compile(r"\\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}\\b", re.I)
PHONE_RE = re.compile(r"(?<!\\w)(?:\\+?62|0)\\d[\\d .()-]{7,}\\d(?!\\w)")
CREDENTIAL_RE = re.compile(r"(?i)\\b(api[_ -]?key|password|passwd|secret|access[_ -]?token)\\s*[:=]\\s*\\S+")
PLACEHOLDER_RE = re.compile(r"(?i)\\b(todo|tbd|lorem ipsum|insert answer here|[your name])\\b")
ALLOWED_ROLES = {"system", "user", "assistant"}


def validate_record(record, max_chars=24000, min_assistant_chars=2):
    issues, flags = [], set()
    if not isinstance(record, dict) or set(record) != {"messages"}:
        return ["record_must_contain_only_messages"], []
    messages = record["messages"]
    if not isinstance(messages, list) or len(messages) < 2:
        return ["messages_must_be_array_with_at_least_two_turns"], []
    roles, total_chars, assistant_chars = [], 0, 0
    for index, message in enumerate(messages):
        if not isinstance(message, dict) or set(message) != {"role", "content"}:
            issues.append(f"message_{index}_must_contain_only_role_and_content")
            continue
        role, content = message["role"], message["content"]
        if role not in ALLOWED_ROLES:
            issues.append(f"message_{index}_invalid_role")
            continue
        if not isinstance(content, str) or not content.strip():
            issues.append(f"message_{index}_empty_or_non_string_content")
            continue
        roles.append(role)
        total_chars += len(content)
        if role == "assistant":
            assistant_chars += len(content)
        if EMAIL_RE.search(content):
            flags.add("possible_email")
        if PHONE_RE.search(content):
            flags.add("possible_phone_number")
        if CREDENTIAL_RE.search(content):
            flags.add("possible_credential")
        if PLACEHOLDER_RE.search(content):
            flags.add("possible_placeholder")
    if roles:
        if roles[0] not in {"system", "user"}:
            issues.append("conversation_must_start_with_system_or_user")
        if roles[-1] != "assistant":
            issues.append("conversation_must_end_with_assistant")
        if roles.count("user") == 0 or roles.count("assistant") == 0:
            issues.append("conversation_requires_user_and_assistant")
        expected = "user" if roles[0] == "user" else "user"
        for index, role in enumerate(roles):
            if role == "system":
                if index != 0:
                    issues.append("system_message_only_allowed_first")
                continue
            if role != expected:
                issues.append(f"message_{index}_role_order_invalid")
            expected = "assistant" if expected == "user" else "user"
    if total_chars > max_chars:
        issues.append("conversation_exceeds_max_characters")
    if assistant_chars < min_assistant_chars:
        issues.append("assistant_response_too_short")
    return sorted(set(issues)), sorted(flags)


def audit_jsonl(path, max_chars=24000):
    path = Path(path)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    report = {
        "schema_version": 1, "path": str(path), "sha256": digest,
        "bytes": len(raw), "records": 0, "valid_records": 0,
        "malformed_lines": 0, "duplicate_records": 0,
        "privacy_flagged_records": 0, "placeholder_flagged_records": 0,
        "issues": [], "training_authorized": False, "approved": False,
        "status": "review_only",
    }
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        report["issues"].append({"line": 0, "code": "invalid_utf8"})
        report["malformed_lines"] = 1
        return report
    seen = set()
    for line_no, line in enumerate(content.splitlines(), 1):
        if not line.strip():
            continue
        report["records"] += 1
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            report["malformed_lines"] += 1
            report["issues"].append({"line": line_no, "code": "invalid_json"})
            continue
        canonical = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        digest_row = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if digest_row in seen:
            report["duplicate_records"] += 1
            report["issues"].append({"line": line_no, "code": "duplicate_record"})
        seen.add(digest_row)
        issues, flags = validate_record(row, max_chars=max_chars)
        if issues:
            report["issues"].extend({"line": line_no, "code": issue} for issue in issues)
        else:
            report["valid_records"] += 1
        if flags:
            report["privacy_flagged_records"] += bool(set(flags) & {
                "possible_email", "possible_phone_number", "possible_credential"
            })
            report["placeholder_flagged_records"] += "possible_placeholder" in flags
            report["issues"].extend({"line": line_no, "code": flag} for flag in flags)
    report["status"] = "needs_review" if report["issues"] else "structurally_clean_for_human_review"
    report["limitations"] = [
        "This tool cannot establish ownership, license compatibility, consent, or legal permission.",
        "Regex privacy checks are incomplete and require human review.",
        "Structural cleanliness is not a training approval.",
        "No records are changed, removed, split, or promoted to the training manifest.",
    ]
    return report


def main():
    parser = argparse.ArgumentParser(description="Read-only structural and privacy screening for SFT JSONL.")
    parser.add_argument("input", help="Path to candidate JSONL; no data is modified.")
    parser.add_argument("--output", help="Optional JSON report path.")
    parser.add_argument("--max-chars", type=int, default=24000)
    args = parser.parse_args()
    if args.max_chars < 100:
        parser.error("--max-chars must be at least 100")
    try:
        report = audit_jsonl(args.input, args.max_chars)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Audit failed: {exc}\\n")
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\\n"
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    if report["malformed_lines"] or report["issues"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
