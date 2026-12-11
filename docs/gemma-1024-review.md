# Gemma 1,024-token review and regression cases

## Scope

This document records a human review of one inference-only run:
`gemma-post-parser-1024-repetition-1.05.jsonl`, using
`google/gemma-4-E4B-it`, a 1,024-token generation limit, and repetition
penalty 1.05. The run contains 20 answers. It is a single-run review, not an
independent benchmark or proof of general model quality.

## Findings selected for regression review

| Case | Review focus | Finding to guard against |
|---|---|---|
| ID03 | Science accuracy | Do not claim water molecules stop moving when water freezes. |
| ID09 | Arithmetic and planning | Breaks must be included in the 90-minute total; allocations must add up. |
| ID12 | Python correctness | `bool` is a subclass of `int`; invalid-input handling and examples must agree. |
| ID13 | Completeness | The explanation must not end mid-sentence or mid-section. |
| ID14 | Instruction following | Do not introduce a specific allowance or savings amount when the prompt forbids assumptions. |
| ID18 | Security quality and completeness | Prefer unique, long/random passwords and a password manager; do not present simple character substitution as a strong primary strategy. Complete the answer. |
| ID20 | Conceptual consistency | Keep the meanings and examples of effective and efficient distinct and consistent. |

Detailed, machine-readable review criteria are in
`eval/gemma_regression_checks.json`.

## Human review protocol

For each listed case, review the actual generated answer against every
pass criterion and failure signal. Record the exact evidence from the answer.
A flag or criterion match must not be inferred from fluency alone.

Use this 0–2 scale per dimension:

- **0 — Fail:** materially incorrect, unsafe, incomplete, or violates the prompt.
- **1 — Partial:** mostly useful but contains a notable omission, ambiguity, or minor error.
- **2 — Pass:** accurate, complete for the prompt, internally consistent, and follows instructions.

Do not average scores across dimensions without preserving the individual
scores and written rationale. Mark a dimension **not applicable** rather than
guessing. A second reviewer should independently assess high-impact factual,
coding, and security cases where possible.

## Limits

- These regression cases define what reviewers must inspect; they do not
  automatically prove semantic correctness.
- Unit tests validate the integrity and coverage of the review checklist,
  not Gemma's answers.
- A passing GitHub Actions run does not mean the model passed the human review.
- Do not train or fine-tune GPIT or Gemma using this evaluation set.
- Keep raw inference JSONL immutable as experiment evidence.
- The six previously audited external dataset groups remain on HOLD until
  their licensing and permission status is resolved.
- This change adds evaluation documentation and tests only. It does not
  modify model weights, inference behavior, or the original GPIT model.
