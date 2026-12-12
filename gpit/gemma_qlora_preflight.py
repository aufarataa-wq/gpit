"""Read-only readiness audit for Gemma QLoRA data and configuration.

This command never downloads model weights, changes dataset approvals, or
starts training. It validates only sources already marked approved in the
manifest and explicitly registered for conversational_sft.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from gpit.audit_data import _metadata_issues
from gpit.gemma_qlora import load_config
from gpit.data import load_conversations


def inspect_qlora_readiness(
    manifest_path: str | Path = "data/manifest.json",
    config_path: str | Path = "configs/gemma4-e4b-qlora.json",
) -> dict:
    manifest_file = Path(manifest_path)
    config_file = Path(config_path)
    report = {
        "status": "blocked",
        "model_id": None,
        "manifest": str(manifest_file),
        "config": str(config_file),
        "conversational_sft_sources_found": 0,
        "approved_conversational_sft_sources": 0,
        "validated_conversations": 0,
        "sources": [],
        "blocking_issues": [],
        "model_weights_loaded": False,
        "training_started": False,
        "dataset_approval_changed": False,
    }

    if not config_file.is_file():
        report["blocking_issues"].append(f"QLoRA config not found: {config_file}")
        return report
    try:
        config = load_config(config_file)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report["blocking_issues"].append(f"Invalid QLoRA config: {type(exc).__name__}: {exc}")
        return report
    report["model_id"] = config["model_id"]

    if not manifest_file.is_file():
        report["blocking_issues"].append(f"Dataset manifest not found: {manifest_file}")
        return report
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        report["blocking_issues"].append(f"Cannot read dataset manifest: {type(exc).__name__}: {exc}")
        return report
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        report["blocking_issues"].append("Manifest must be a JSON object containing a sources array.")
        return report

    candidates = [
        source for source in manifest["sources"]
        if isinstance(source, dict) and source.get("purpose") == "conversational_sft"
    ]
    report["conversational_sft_sources_found"] = len(candidates)

    for source in candidates:
        item = {
            "path": source.get("path", ""),
            "approved": source.get("approved") is True,
            "validated": False,
            "conversation_count": 0,
            "issues": _metadata_issues(source),
        }
        if not item["issues"]:
            try:
                conversations = load_conversations(source["path"], manifest_file)
                item["validated"] = True
                item["conversation_count"] = len(conversations)
                report["approved_conversational_sft_sources"] += 1
                report["validated_conversations"] += len(conversations)
            except (OSError, UnicodeError, ValueError, PermissionError, json.JSONDecodeError) as exc:
                item["issues"].append(f"{type(exc).__name__}: {exc}")
        report["sources"].append(item)

    if report["approved_conversational_sft_sources"]:
        report["status"] = "ready_for_manual_qlora_dry_run"
        report["blocking_issues"] = []
    else:
        report["blocking_issues"].append(
            "No conversational_sft source currently passes the existing approval metadata "
            "and JSONL validation gates. Training must remain blocked."
        )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default="data/manifest.json")
    parser.add_argument("--config", default="configs/gemma4-e4b-qlora.json")
    parser.add_argument("--output", help="Optional path for a JSON report.")
    args = parser.parse_args()
    report = inspect_qlora_readiness(args.manifest, args.config)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    print(rendered, end="")
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    return 0 if report["status"] == "ready_for_manual_qlora_dry_run" else 1


if __name__ == "__main__":
    raise SystemExit(main())
