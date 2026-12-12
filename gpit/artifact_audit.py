"""Read-only inventory of local GPIT inference artifacts."""
from __future__ import annotations
import json
from pathlib import Path
from gpit.preflight import estimate_parameters

def audit_artifacts(root=".", config_path="configs/small.json") -> dict:
    root = Path(root).resolve()
    config_file = root / config_path
    report = {
        "status": "blocked", "inference_ready": False,
        "checkpoint_files": [], "tokenizer_files": [],
        "estimated_parameters": None, "blocking_issues": [],
        "limitations": [
            "This inventory checks file presence only; it does not load or validate checkpoint tensors.",
            "A checkpoint must still pass schema, model-state, and tokenizer compatibility checks in gpit.evaluate_chat.",
            "A random-initialized checkpoint is not evidence of useful model capability.",
        ],
    }
    if not config_file.is_file():
        report["blocking_issues"].append(f"Model config not found: {config_file}")
        return report
    try:
        config = json.loads(config_file.read_text(encoding="utf-8"))
        required = ("vocab_size", "block_size", "n_layer", "n_head", "n_embd")
        missing = [key for key in required if key not in config]
        if missing:
            raise ValueError("Missing model config fields: " + ", ".join(missing))
        if any(int(config[key]) <= 0 for key in required):
            raise ValueError("Model dimensions must be positive")
        if int(config["n_embd"]) % int(config["n_head"]):
            raise ValueError("n_embd must be divisible by n_head")
        report["model_config"] = {key: int(config[key]) for key in required}
        report["estimated_parameters"] = estimate_parameters(config)
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError, ZeroDivisionError) as exc:
        report["blocking_issues"].append(f"Invalid model config: {type(exc).__name__}: {exc}")
        return report

    checkpoint_dir = root / "checkpoints"
    if checkpoint_dir.is_dir():
        report["checkpoint_files"] = sorted(
            str(path.relative_to(root)) for path in checkpoint_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in {".pt", ".pth"}
        )
    tokenizer_candidates = (checkpoint_dir / "tokenizer.model", root / "tokenizer.model")
    report["tokenizer_files"] = [
        str(path.relative_to(root)) for path in tokenizer_candidates if path.is_file()
    ]
    if not report["checkpoint_files"]:
        report["blocking_issues"].append("No .pt/.pth checkpoint found under checkpoints/.")
    if not report["tokenizer_files"]:
        report["blocking_issues"].append("No tokenizer.model found at checkpoints/tokenizer.model or tokenizer.model.")
    report["inference_ready"] = bool(report["checkpoint_files"] and report["tokenizer_files"])
    report["status"] = "ready_for_checkpoint_validation" if report["inference_ready"] else "blocked_missing_artifacts"
    return report
