# Human evaluation for the 20-question Indonesian benchmark

## Purpose

This workflow prepares a review sheet for the same 20 prompts used by the
Gemma baseline. It is designed to compare model outputs using a shared,
explicit rubric. It does not judge answers automatically and does not alter
the original inference JSONL.

## Files

- `eval/gemma_baseline_questions.jsonl`: the canonical 20 prompts.
- `eval/human_review_rubric.json`: per-question dimensions, pass criteria,
  failure signals, and the 0–2 score scale.
- `scripts/prepare_human_evaluation.py`: validates output coverage and
  creates a blank review JSONL.
- `tests/test_prepare_human_evaluation.py`: tests validation and blank-score
  behavior.

## Prepare a review sheet

From the repository root:

```bash
python scripts/prepare_human_evaluation.py \
  --answers results/gemma-post-parser-1024-repetition-1.05.jsonl \
  --model-label Gemma-4-E4B-IT-1024-r1.05 \
  --output reviews/gemma-1024-human-review.jsonl
```

For another model, use the same 20 prompts and change the answer path and
label, for example:

```bash
python scripts/prepare_human_evaluation.py \
  --answers results/gpit-20q.jsonl \
  --model-label GPIT-checkpoint-name \
  --output reviews/gpit-human-review.jsonl
```

The tool requires exact ID coverage: all 20 expected IDs must appear once,
with no missing or unexpected IDs. It rejects duplicate IDs and empty answers.
It keeps the source output file unchanged.

## Score each dimension

Each dimension is reviewed separately:

- **0 — Fail:** materially incorrect, unsafe, incomplete, or violates the prompt.
- **1 — Partial:** broadly useful but has a notable error, omission, ambiguity,
  or weak explanation.
- **2 — Pass:** accurate, complete for the prompt, internally consistent,
  and follows the instruction.

For every score, fill in the exact supporting quote or passage in
`evidence` and explain the decision in `rationale`. Do not assign a score
based only on fluency, confidence, length, or style. Use `not_applicable`
only when a dimension genuinely does not apply, and explain why.

Set `overall_verdict` to `pass`, `partial`, or `fail` after reviewing all
dimensions. Keep the original answer and run metadata intact.

## Fair model comparison

1. Use exactly the same prompt IDs and prompt text for every model.
2. Keep generation settings and run metadata with each result. If settings
   differ, disclose them and do not present the comparison as controlled.
3. Have the same reviewer assess both outputs where practical. For important
   factual, coding, and security cases, obtain a second independent review.
4. Review model labels blind where practical to reduce expectation bias.
5. Compare per-dimension scores and written rationales. Do not collapse all
   dimensions into one headline score without publishing the component scores.
6. Report missing answers, truncation, latency, and output token counts
   separately from semantic quality.
7. Treat a 20-question set as an initial development benchmark, not proof of
   broad capability or production readiness.

## Current limits and data handling

- The script creates blank review records only; it never generates scores.
- Passing unit tests proves the review-sheet tool works, not that a model is
  correct.
- Preserve raw JSONL results as immutable experiment evidence.
- Do not place personal, confidential, or credential data in review files.
- Do not use this evaluation set for training or fine-tuning.
- The six unresolved external dataset groups remain HOLD pending documented
  license and permission review.
