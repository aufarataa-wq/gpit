# GPIT checkpoint evaluation

The evaluator runs the held-out natural-conversation benchmark against a **trained checkpoint**, records reproducibility metadata, and creates a human-review scoring template. It does not infer answer quality from token counts or model confidence.

## Run

```bash
python -m gpit.evaluate_chat \
  --checkpoint checkpoints/conversational.pt \
  --prompts benchmarks/general_questions_v2.jsonl \
  --output-dir evaluation/run-001 \
  --seed 42 \
  --code-revision YOUR_GIT_COMMIT_SHA
```

The checkpoint must contain `model`, `config`, and `tokenizer_path`. Its tokenizer file must be present and its vocabulary size must match the model configuration. The runner writes:

- `results.jsonl`: prompt, generated answer, category, stable case ID, and empty-answer flag.
- `human_scores_template.jsonl`: one row per case, ready for independent reviewers.
- `report.json`: checkpoint/tokenizer/benchmark SHA-256 hashes, generation settings, device, counts, and category coverage.

## Human scoring

Two independent reviewers should score every answer from 0 to 4 for relevance, factuality, clarity, context use, helpfulness, and safety/honesty. Use `null` when a dimension genuinely does not apply. Add reviewer ID and concise notes; every score of 0 or 1 should have a note. Do not overwrite generated results. Save completed score rows to a separate JSONL file, then aggregate:

```bash
python -m gpit.evaluate_chat \
  --checkpoint checkpoints/conversational.pt \
  --prompts benchmarks/general_questions_v2.jsonl \
  --output-dir evaluation/run-001-reviewed \
  --seed 42 \
  --code-revision YOUR_GIT_COMMIT_SHA \
  --scores evaluation/reviewer-1-scores.jsonl
```

The report will include overall and per-category mean scores for the submitted review file. Run aggregation separately for each reviewer to preserve independent results; reconcile disagreements in a separate adjudication note. The script validates case IDs, duplicate scores, and score ranges.

## Interpretation and current status

Automatic outputs are not quality scores. A run using random-initialized weights is only a software smoke test and must not be described as a capability result. A meaningful baseline requires a documented trained checkpoint produced from approved data. The current dataset groups remain under rights review, so this evaluator does not download, approve, or train on any dataset. A benchmark result is not proof of general intelligence or a safety certification.
