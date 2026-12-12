"""Fail-closed pretraining readiness checks. This does not grant legal approval."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from gpit.audit_data import audit_manifest, word_count


def estimate_parameters(config: dict) -> int:
    vocab = int(config["vocab_size"])
    width = int(config["n_embd"])
    layers = int(config["n_layer"])
    block = int(config["block_size"])
    # The LM head is tied to the token embedding, so count that matrix once.
    # Each LayerNorm has weight and bias; the final norm therefore contributes 2 * width.
    return vocab * width + block * width + layers * (12 * width * width + 13 * width) + 2 * width


def run_preflight(manifest_path="data/manifest.json", config_path="configs/small.json",
                  min_words=1_000_000) -> dict:
    manifest_file = Path(manifest_path)
    config_file = Path(config_path)
    report = {
        "status": "blocked",
        "training_authorized": False,
        "legal_approval_granted": False,
        "min_pretraining_words": int(min_words),
        "checks": [],
        "blocking_issues": [],
    }

    def check(name, passed, detail):
        report["checks"].append({"name": name, "passed": bool(passed), "detail": detail})
        if not passed:
            report["blocking_issues"].append({"check": name, "detail": detail})

    if min_words < 1:
        raise ValueError("min_words must be positive")
    if not manifest_file.is_file():
        check("manifest_exists", False, f"Missing manifest: {manifest_file}")
        return report
    if not config_file.is_file():
        check("config_exists", False, f"Missing config: {config_file}")
        return report

    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        config = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        check("input_json_valid", False, f"{type(exc).__name__}: {exc}")
        return report

    check("manifest_sources_present",
          isinstance(manifest, dict) and isinstance(manifest.get("sources"), list) and bool(manifest["sources"]),
          "Manifest must contain at least one registered source.")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list) or not manifest["sources"]:
        return report

    purposes = [item.get("purpose") for item in manifest["sources"] if isinstance(item, dict)]
    check("pretraining_only_manifest",
          all(purpose == "pretraining" for purpose in purposes) and len(purposes) == len(manifest["sources"]),
          "This pretraining run accepts only explicitly registered pretraining sources; validation and SFT data must stay separate.")

    try:
        audit = audit_manifest(manifest_file)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        check("dataset_audit", False, f"{type(exc).__name__}: {exc}")
        return report
    report["dataset_audit"] = audit
    check("all_sources_approved",
          audit.get("training_ready") is True and all(item.get("approved") is True for item in audit.get("sources", [])),
          "Every source must pass metadata, file, privacy, duplicate, and qualified-adult approval checks.")
    words = int(audit.get("total_pretraining_words", 0))
    report["verified_pretraining_words"] = words
    check("minimum_word_count", words >= min_words,
          f"Measured {words:,} words; required at least {min_words:,} after filtering and deduplication.")

    required = ("vocab_size", "block_size", "n_layer", "n_head", "n_embd",
                "batch_size", "gradient_accumulation_steps", "learning_rate")
    missing = [key for key in required if key not in config]
    valid = not missing
    if valid:
        try:
            valid = all(int(config[k]) > 0 for k in
                        ("vocab_size", "block_size", "n_layer", "n_head", "n_embd",
                         "batch_size", "gradient_accumulation_steps"))
            valid = valid and int(config["n_embd"]) % int(config["n_head"]) == 0
            valid = valid and float(config["learning_rate"]) > 0
        except (TypeError, ValueError, ZeroDivisionError):
            valid = False
    check("training_config_valid", valid,
          "Missing fields: " + ", ".join(missing) if missing else
          "Positive dimensions/rates required; n_embd must be divisible by n_head.")

    if valid:
        params = estimate_parameters(config)
        report["estimated_parameters"] = params
        # FP32 weights, gradients, and AdamW first/second moments: rough lower-bound state.
        report["estimated_optimizer_state_gib_lower_bound"] = round(params * 16 / (1024 ** 3), 3)
        report["memory_note"] = "Lower-bound FP32 parameter/gradient/AdamW state only; excludes activations, temporary buffers, tokenizer, dataloader, and runtime overhead. Not a VRAM-fit guarantee."
    report["status"] = "ready_for_human_final_review" if not report["blocking_issues"] else "blocked"
    # Even a clean technical preflight never makes the legal decision or launches training.
    report["training_authorized"] = False
    report["legal_approval_granted"] = False
    return report


def main():
    parser = argparse.ArgumentParser(description="Check GPIT pretraining readiness without starting training.")
    parser.add_argument("--manifest", default="data/manifest.json")
    parser.add_argument("--config", default="configs/small.json")
    parser.add_argument("--min-words", type=int, default=1_000_000)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = run_preflight(args.manifest, args.config, args.min_words)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Preflight failed: {exc}\\n")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Preflight: {report['status']}")
        print(f"Verified words: {report.get('verified_pretraining_words', 0):,}")
        for issue in report["blocking_issues"]:
            print(f"BLOCKED [{issue['check']}]: {issue['detail']}")
        if not report["blocking_issues"]:
            print("Technical checks passed; qualified human review is still required.")
        print("Training started: no")
    raise SystemExit(0 if report["status"] == "ready_for_human_final_review" else 1)


if __name__ == "__main__":
    main()
