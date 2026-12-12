# Conversational SFT source selection and review

Status: **research only — no source approved**  
Training: **BLOCKED**  
Manifest: unchanged

## Objective

**Gemma (`google/gemma-4-E4B-it`) is the foundation model for the main GPIT track.** The planned adaptation method is QLoRA using a separately reviewed conversational SFT corpus. This document covers only selection and approval of that new SFT corpus. It does not change the foundation model or authorize training.\n\nThe six legacy dataset groups are outside this pipeline: they are not inputs, prerequisites, dependencies, or blockers for Gemma-based GPIT. They must not be imported into this SFT corpus. Candidate discovery is not permission to download, preprocess, or train.

## First candidate for review: OpenAssistant OASST1

- Dataset: [OpenAssistant/oasst1](https://huggingface.co/datasets/OpenAssistant/oasst1)
- Pinned revision for review: `cdc771654ed9e7ad1b4cf4d94ae38272daa48437`
- Dataset-card license declaration: Apache-2.0 (not CC0).
- Dataset card describes 161,443 human-generated messages across 35 languages and identifies the ready export as 88,838 messages in 10,364 trees.
- The ready export is described by its maintainers as suitable for SFT/reward-model research, but this is not an approval for GPIT.

Evidence:
- [Dataset card](https://huggingface.co/datasets/OpenAssistant/oasst1)
- [Pinned dataset card](https://huggingface.co/datasets/OpenAssistant/oasst1/blob/cdc771654ed9e7ad1b4cf4d94ae38272daa48437/README.md)
- [Pinned LICENSE](https://huggingface.co/datasets/OpenAssistant/oasst1/blob/cdc771654ed9e7ad1b4cf4d94ae38272daa48437/LICENSE)

### Current decision: HOLD

Reasons:
1. The Apache-2.0 declaration must be checked against the exact license file and the rights covering contributed records.
2. The Indonesian subset size and quality have not been measured. A multilingual language count does not establish useful Indonesian coverage.
3. Contributor privacy, personal data, third-party content, and source terms need review.
4. The intended use includes preprocessing, model training, adapter/checkpoint storage, and possibly checkpoint distribution. Each must be assessed against the license and applicable obligations.
5. No source hashes, selected record IDs, filtering report, or qualified-adult review decision exist yet.

No candidate files have been downloaded and no candidate has been added to `data/manifest.json`. The machine-readable candidate register at `data/candidates/conversational_sft_candidates.json` is informational only and is not consumed by the trainer or preflight. The Gemma foundation remains the selected base; only the new, separately approved `conversational_sft` source can later enter the QLoRA data path.

## Alternative: GPIT-authored conversations

A separately authored dataset may reduce third-party licensing complexity, but it still requires documented authorship, permission, privacy review, and quality control. Use only original prompts and answers written specifically for this project by contributors who understand and agree to the intended model-training use. Do not copy from websites, books, chats, private messages, or other datasets. Do not include names, contact details, account identifiers, private stories, or other personal data.

For each contribution, preserve:
- contributor ID that is non-identifying;
- date and dataset version;
- explicit permission scope for model training and any planned redistribution;
- topic and language labels;
- reviewer and quality decision;
- provenance showing that the text is original.

Because this project is being conducted by a minor, any contributor recruitment, permissions, and legal review must be handled with an appropriate qualified adult. Do not solicit or publish personal information in public GitHub issues or pull requests.

## Required review sequence

1. Confirm rights and provenance for the exact source revision and files.
2. Measure Indonesian language coverage and inspect quality metadata.
3. Exclude deleted, spam, low-quality, unsafe, private, or ambiguous records.
4. Split by conversation tree before any transformations to prevent sibling-turn leakage.
5. Convert only approved records to strict JSONL:
   `{"messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."}]}`
6. Validate role order, non-empty content, encoding, length limits, malformed rows, duplicates, and exact record provenance.
7. Check exact and near-duplicate overlap with the 20-question evaluation set. Keep evaluation prompts and answers out of training.
8. Record source revision, file SHA-256 hashes, selected IDs, transformation code commit, counts at each filter stage, and license/attribution notices.
9. Obtain a qualified adult review of the evidence and exact proposed use.
10. Only after a documented approval, register the exact subset in `data/manifest.json` with purpose `conversational_sft` and the existing required approval metadata.
11. Re-run the read-only QLoRA preflight. A passing preflight permits only a separate manual dry-run decision; it does not itself start or authorize training.

## Non-negotiable gates

- Never change a HOLD status merely to make CI or preflight pass.
- Never treat a dataset card badge, successful parser test, or maintainer reply alone as legal approval.
- Never mix this candidate corpus with any legacy dataset group; those groups are outside the Gemma SFT pipeline.
- Never run training while the SFT source count or approved source count is zero.
- Keep Gemma model download, weight loading, and QLoRA training disabled during source review.
