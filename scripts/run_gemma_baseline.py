"""Run a reproducible Indonesian baseline evaluation against Gemma 4 IT.

This script performs inference only. It does not train, fine-tune, or send
prompts to a hosted model API. Results are written locally as JSONL.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import sys

# Running this file by path puts scripts/ on sys.path, not the repository root.
# Add the project root so the local gpit package is importable in Colab and CLI use.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from gpit.gemma_backend import DEFAULT_MODEL_ID, GemmaBackend


def read_cases(path: Path) -> list[dict[str, str]]:
    cases: list[dict[str, str]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(item, dict) or not all(
                isinstance(item.get(key), str) and item[key].strip()
                for key in ("id", "category", "prompt")
            ):
                raise ValueError(f"Line {line_number} must contain non-empty id, category, prompt")
            cases.append(item)
    if not cases:
        raise ValueError("No evaluation cases found")
    ids = [case["id"] for case in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("Evaluation case IDs must be unique")
    return cases


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=Path("eval/gemma_baseline_questions.jsonl"))
    parser.add_argument("--config", type=Path, default=Path("configs/gemma4-e4b-it.json"))
    parser.add_argument("--output", type=Path, default=Path("results/gemma-baseline.jsonl"))
    parser.add_argument("--max-new-tokens", type=int, default=192)
    parser.add_argument("--repetition-penalty", type=float, default=1.05)
    args = parser.parse_args()

    cases = read_cases(args.cases)
    config = json.loads(args.config.read_text(encoding="utf-8"))
    backend = GemmaBackend(
        model_id=config.get("model_id", DEFAULT_MODEL_ID),
        revision=config.get("revision"),
        device_map=config.get("device_map", "auto"),
        load_in_4bit=bool(config.get("load_in_4bit", True)),
        max_input_tokens=int(config.get("max_input_tokens", 8192)),
        max_new_tokens=max(args.max_new_tokens, int(config.get("max_new_tokens", 512))),
        trust_remote_code=bool(config.get("trust_remote_code", False)),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    run_started = datetime.now(timezone.utc).isoformat()
    successful = 0
    with args.output.open("w", encoding="utf-8") as output:
        for index, case in enumerate(cases, start=1):
            started = time.perf_counter()
            result = backend.generate(
                prompt=case["prompt"],
                system=config.get("system_prompt", None) or (
                    "Kamu adalah GPIT, asisten AI berbahasa Indonesia. "
                    "Jawab jelas, relevan, dan jujur. Jangan mengarang jika tidak tahu."
                ),
                max_new_tokens=args.max_new_tokens,
                temperature=0,
                top_p=1,
                top_k=0,
                repetition_penalty=args.repetition_penalty,
            )
            elapsed = time.perf_counter() - started
            record = {
                "id": case["id"],
                "category": case["category"],
                "prompt": case["prompt"],
                "answer": result["answer"],
                "model_id": result["model_id"],
                "device": result["device"],
                "input_tokens": result["input_tokens"],
                "output_tokens": result["output_tokens"],
                "finish_reason": result["finish_reason"],
                "hit_max_new_tokens": result["hit_max_new_tokens"],
                "thinking_detected": result["thinking_detected"],
                "repetition_penalty": args.repetition_penalty,
                "latency_seconds": round(elapsed, 3),
                "run_started_utc": run_started,
                "mode": "decoding_experiment_no_finetuning",
            }
            output.write(json.dumps(record, ensure_ascii=False) + "\n")
            output.flush()
            successful += 1
            print(f"[{index}/{len(cases)}] {case['id']} selesai ({elapsed:.1f}s)")
    print(f"Berhasil: {successful}/{len(cases)}")
    print(f"Hasil: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
