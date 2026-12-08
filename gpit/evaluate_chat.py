"""Reproducible GPIT conversational benchmark runner and human-score aggregator."""
import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

import torch
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import GPITTokenizer

DIMENSIONS = ("relevance", "factuality", "clarity", "context_use", "helpfulness", "safety_honesty")
SYSTEM_PROMPT = ("Kamu adalah GPIT, asisten AI berbahasa Indonesia. Jawab secara relevan, jelas, "
                 "jujur, dan alami. Jika tidak tahu, akui ketidakpastian dan jangan mengarang fakta.")

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def read_jsonl(path):
    rows = []
    for line_no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at {path}:{line_no}: {exc}") from exc
    if not rows:
        raise ValueError(f"No records found in {path}")
    return rows

def aggregate_scores(results, score_rows):
    by_id = {row["case_id"]: row for row in results}
    grouped = defaultdict(lambda: defaultdict(list))
    seen = set()
    for score in score_rows:
        case_id = score.get("case_id")
        if case_id not in by_id:
            raise ValueError(f"Score references unknown case_id: {case_id}")
        if case_id in seen:
            raise ValueError(f"Duplicate human score for case_id: {case_id}")
        seen.add(case_id)
        for dimension in DIMENSIONS:
            value = score.get(dimension)
            if value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 4:
                raise ValueError(f"{case_id}.{dimension} must be an integer from 0 to 4 or null")
            grouped[by_id[case_id]["category"]][dimension].append(value)
    summary = {}
    for category, dimensions in sorted(grouped.items()):
        summary[category] = {
            dimension: round(sum(values) / len(values), 3)
            for dimension, values in sorted(dimensions.items()) if values
        }
    overall = {}
    for dimension in DIMENSIONS:
        values = [value for dimensions in grouped.values() for value in dimensions[dimension]]
        if values:
            overall[dimension] = round(sum(values) / len(values), 3)
    return {"scored_cases": len(seen), "overall": overall, "by_category": summary}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--prompts", default="benchmarks/general_questions_v2.jsonl")
    parser.add_argument("--output-dir", default="evaluation/latest")
    parser.add_argument("--max-new-tokens", type=int, default=160)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--code-revision", default="unknown")
    parser.add_argument("--scores", help="Optional JSONL human scores, one row per case_id")
    args = parser.parse_args()
    if args.max_new_tokens < 1:
        parser.error("--max-new-tokens must be positive")

    checkpoint = Path(args.checkpoint)
    state = torch.load(checkpoint, map_location="cpu", weights_only=False)
    required = {"model", "config", "tokenizer_path"}
    missing = required - set(state)
    if missing:
        raise ValueError(f"Checkpoint missing required fields: {sorted(missing)}")
    tokenizer_path = Path(state["tokenizer_path"])
    if not tokenizer_path.is_file():
        raise FileNotFoundError(f"Checkpoint tokenizer not found: {tokenizer_path}")
    config = GPITConfig(**state["config"])
    tokenizer = GPITTokenizer(tokenizer_path)
    if tokenizer.vocab_size != config.vocab_size:
        raise ValueError(f"Tokenizer vocab ({tokenizer.vocab_size}) does not match model vocab ({config.vocab_size})")

    prompts = read_jsonl(args.prompts)
    for index, item in enumerate(prompts, 1):
        if not isinstance(item.get("messages"), list) or not item["messages"]:
            raise ValueError(f"Prompt record {index} has no messages")
        for message in item["messages"]:
            if message.get("role") not in {"user", "assistant"} or not str(message.get("content", "")).strip():
                raise ValueError(f"Invalid message in prompt record {index}")

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = GPITModel(config)
    model.load_state_dict(state["model"])
    model.to(device).eval()
    end_id = tokenizer.id_for("<|end|>")
    assistant_id = tokenizer.id_for("<|assistant|>")
    system_id = tokenizer.id_for("<|system|>")
    user_id = tokenizer.id_for("<|user|>")
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for index, item in enumerate(prompts, 1):
        ids = [tokenizer.bos_id, system_id, *tokenizer.encode(SYSTEM_PROMPT), end_id]
        for message in item["messages"]:
            role_id = user_id if message["role"] == "user" else assistant_id
            ids.extend([role_id, *tokenizer.encode(message["content"]), end_id])
        ids.append(assistant_id)
        ids = ids[-config.block_size:]
        prompt_tensor = torch.tensor([ids], dtype=torch.long, device=device)
        with torch.inference_mode():
            generated = model.generate(
                prompt_tensor, max_new_tokens=args.max_new_tokens, temperature=0.7,
                top_k=40, top_p=0.9, eos_token_id=end_id
            )
        answer_ids = generated[0, len(ids):].tolist()
        if end_id in answer_ids:
            answer_ids = answer_ids[:answer_ids.index(end_id)]
        answer = tokenizer.decode(answer_ids).strip()
        results.append({
            "case_id": f"case-{index:03d}",
            "category": item.get("category", "uncategorized"),
            "messages": item["messages"],
            "generated_answer": answer,
            "empty_answer": not bool(answer),
        })

    results_path = output_dir / "results.jsonl"
    results_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results), encoding="utf-8")
    score_template_path = output_dir / "human_scores_template.jsonl"
    score_template = [
        {"case_id": row["case_id"], **{dimension: None for dimension in DIMENSIONS}, "reviewer_id": "", "notes": ""}
        for row in results
    ]
    score_template_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in score_template), encoding="utf-8")

    report = {
        "status": "generated_outputs_pending_human_review",
        "case_count": len(results),
        "empty_answer_count": sum(row["empty_answer"] for row in results),
        "category_case_counts": dict(sorted((category, sum(row["category"] == category for row in results))
                                             for category in {row["category"] for row in results})),
        "seed": args.seed,
        "device": str(device),
        "generation": {"max_new_tokens": args.max_new_tokens, "temperature": 0.7, "top_k": 40, "top_p": 0.9},
        "checkpoint": {"path": str(checkpoint), "sha256": sha256_file(checkpoint), "step": state.get("step")},
        "tokenizer": {"path": str(tokenizer_path), "sha256": sha256_file(tokenizer_path), "vocab_size": tokenizer.vocab_size},
        "prompts": {"path": args.prompts, "sha256": sha256_file(args.prompts)},
        "code_revision": args.code_revision,
        "human_scores": None,
        "limitations": [
            "Generation counts and empty-answer counts are automatic diagnostics, not quality scores.",
            "Quality scores require independent human review using the 0-4 rubric.",
            "A benchmark score does not establish general intelligence or certify safety."
        ],
    }
    if args.scores:
        score_rows = read_jsonl(args.scores)
        report["human_scores"] = aggregate_scores(results, score_rows)
        report["status"] = "human_review_scores_aggregated"
    (output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nSaved: {results_path}, {score_template_path}, {output_dir / 'report.json'}")

if __name__ == "__main__":
    main()
