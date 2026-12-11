# Gemma output audit

## Purpose

Use `scripts/audit_gemma_outputs.py` to screen inference JSONL files for structural
problems before a human quality review. The tool does not run a model, train weights,
change the source JSONL, or call a hosted inference API.

## Run in Colab or from the repository root

```bash
python scripts/audit_gemma_outputs.py \
  --input results/gemma-post-parser-1024-repetition-1.05.jsonl \
  --cases eval/gemma_baseline_questions.jsonl
```

The script writes a sibling `.audit.json` report unless `--report` is supplied.
It checks required fields, duplicate IDs, missing/unexpected question IDs, empty
answers, token-limit metadata, thinking-channel metadata, and heuristic signs of
unfinished endings or internal markers.

## Interpretation and limitations

- A `hit_token_limit` flag means the runner recorded that generation reached its
  configured token budget. It does not independently inspect the token stream.
- `thinking_channel_detected` reports only the runner/parser metadata.
- Possible incomplete endings are heuristic warnings. Natural language can end
  with some flagged words or punctuation, so false positives are expected.
- This script cannot determine factual correctness, code correctness, harmful
  advice, reasoning quality, or whether the answer followed the semantic intent
  of a prompt. Those require human review or separately validated task-specific
  tests.
- Do not convert heuristic counts into a model-quality score.
- Keep the original JSONL files immutable and retain them as experiment evidence.
- Do not use the evaluation prompts as training data.

This is an evaluation-tooling change only. It does not fine-tune Gemma or train GPIT.
