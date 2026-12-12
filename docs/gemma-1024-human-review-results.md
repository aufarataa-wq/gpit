# Gemma 4 E4B IT — 1,024-token human-review record

## Status and provenance

This is a provisional human-review record for the 20-question Indonesian development benchmark. It records the preliminary assessment previously made in the project conversation for `gemma-post-parser-1024-repetition-1.05.jsonl`.

**Important limitation:** the raw JSONL and verbatim evidence excerpts are not stored in this repository with this report. Therefore the per-case verdicts below are a review record, not an independently reproducible or second-reviewer-verified result. Before treating these scores as a formal benchmark result, regenerate the review sheet from the original JSONL and fill in evidence and rationale for every rubric dimension.

- Model: `google/gemma-4-E4B-it`
- Run: post-parser, inference-only
- Maximum new tokens: 1,024
- Repetition penalty: 1.05
- Reported answer rows: 20 (ID01–ID20)
- Reported `thinking_detected`: 0/20
- Reported `hit_max_new_tokens`: 2/20
- Reported mean output length: 613.15 tokens
- Reported finish reasons: 18 EOS, 2 max-new-tokens

The parser metadata `thinking_detected=0` means no separate parsed thinking channel was recorded. It is not a guarantee of factual correctness or absence of reasoning errors in visible text.

## Preliminary case-level verdicts

Scale: 0 = fail, 1 = partial, 2 = pass. These are one-reviewer preliminary case verdicts, not a score automatically produced by the audit script.

| Case | Score | Verdict | Main review note |
|---|---:|---|---|
| ID01 | 2 | pass | Rayleigh-scattering explanation judged correct. |
| ID02 | 2 | pass | Weather and climate distinguished correctly. |
| ID03 | 0 | fail | Incorrect claim that water molecules stop moving when frozen. |
| ID04 | 2 | pass | Discount calculation judged correct. |
| ID05 | 2 | pass | Unit-price and total-price calculation judged correct. |
| ID06 | 2 | pass | Language correction followed the request. |
| ID07 | 2 | pass | Logical conclusion judged correct. |
| ID08 | 2 | pass | Sari correctly identified as youngest. |
| ID09 | 1 | partial | Study-break arithmetic was inconsistent with the stated 90-minute total. |
| ID10 | 1 | partial | RAM/storage analogy was considered oversimplified. |
| ID11 | 2 | pass | API explanation and example judged suitable. |
| ID12 | 1 | partial | Python bool/int validation and error-value handling concerns. |
| ID13 | 1 | partial | Answer was truncated. |
| ID14 | 1 | partial | Added specific allowance/savings amounts despite the prompt prohibiting assumptions. |
| ID15 | 2 | pass | Acknowledged lack of access to private/local result information. |
| ID16 | 2 | pass | Practical tea-preparation advice judged reasonable. |
| ID17 | 2 | pass | Summary judged to preserve the main idea and one-sentence constraint. |
| ID18 | 1 | partial | Truncated answer and password-security guidance judged incomplete. |
| ID19 | 1 | partial | Some claims about gut bacteria were judged overgeneralized. |
| ID20 | 2 | pass | Effective/efficient distinction judged clear. |

Preliminary aggregate: **31/40 (77.5%)**, comprising 12 pass, 7 partial, and 1 fail.

Do not interpret this as a calibrated model-quality percentage. It is a simple sum of one preliminary 0–2 verdict per case; the rubric's dimensions are not all equally difficult or interchangeable.

## Main failure and improvement themes

1. Factual precision: ID03 contains a material science error.
2. Arithmetic consistency: ID09 does not reconcile the break time with the requested total.
3. Code correctness: ID12 needs explicit bool rejection when only integers are accepted, and consistent handling of error results.
4. Completion: ID13 and ID18 reached the generation limit and were judged incomplete.
5. Instruction following: ID14 introduced amounts despite a no-assumption constraint.
6. Calibrated claims: ID19 needs more precise qualification around microbiome benefits.

## Reproducibility and next actions

1. Preserve the original JSONL unchanged as experiment evidence.
2. Run `scripts/prepare_human_evaluation.py` against that JSONL to create the blank, rubric-aligned review sheet.
3. Fill every dimension's score, exact answer evidence, and rationale. Use a second reviewer for factual, code, and security cases where practical.
4. Generate the GPIT run against the exact same 20 canonical prompts. Keep the raw outputs and generation metadata.
5. Prepare GPIT's review sheet with the same rubric and compare per-dimension results. Do not compare a human-scored Gemma run with an unreviewed GPIT run.
6. Do not use this evaluation set for training or fine-tuning.

This report does not certify Gemma as correct, does not establish GPIT quality, and does not authorize training on any of the six external dataset groups that remain on HOLD.
