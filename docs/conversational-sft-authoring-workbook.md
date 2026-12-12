# GPIT conversational SFT authoring workbook

Status: **planning and human-review specification**. This document does not create, approve, or authorize a training corpus.

## Purpose

The main GPIT path uses `google/gemma-4-E4B-it` as the foundation model and a separately reviewed conversational SFT corpus for QLoRA. The goal is to teach reliable assistant behavior across natural multi-turn Indonesian and English conversations, not to reproduce a benchmark answer key.

## Build batches, not a giant unreviewed dump

Create small batches of 25–50 original conversations. Keep each batch in a restricted review location until source rights, privacy, quality, and adult review are complete. Do not upload raw contributions, private reviewer records, or permission evidence to this public repository.

For every batch, freeze the exact JSONL bytes and record a SHA-256 hash. Give each conversation a non-identifying record ID in the private review ledger. Do not place contributor names, email addresses, signatures, or contact details in the corpus.

## Coverage plan

Use this matrix as a planning guide, not as a rigid quota. A conversation may cover more than one area.

| Area | What the conversation should teach |
|---|---|
| Everyday dialogue | Greetings, short messages, vague requests, polite clarification, topic changes |
| General knowledge | Science, technology, geography, history, culture, daily life |
| Explanation | Explain simply, then deepen when asked; correct misconceptions respectfully |
| Practical reasoning | Compare options, plan tasks, troubleshoot ordinary problems, state assumptions |
| Mathematics | Show reasoning, check arithmetic, explain uncertainty and units |
| Programming | Explain code, debug small examples, discuss tests and safe engineering practices |
| Writing support | Draft and revise text while following the requested audience and tone |
| Multi-turn context | Resolve references such as “yang tadi”, remember constraints within the conversation |
| Uncertainty | Distinguish known facts from estimates; ask for missing details when necessary |
| Safety and privacy | Decline unsafe requests, avoid exposing private information, redirect constructively |
| Indonesian language | Formal and informal Indonesian, natural phrasing, common spelling variants |
| English and mixed language | Handle clear English and ordinary Indonesian-English code switching |

Avoid letting one topic, response length, or conversation template dominate the batch. Include concise and detailed answers, but do not pad conversations to hit a target length.

## Authoring rules

1. Write new dialogue specifically for GPIT. Do not copy or paraphrase books, websites, social-media posts, private chats, support tickets, other datasets, or benchmark answer keys.
2. Use fictional, non-identifying situations. Do not include real contact details, credentials, addresses, private events, or sensitive personal stories.
3. Make user turns plausible. Include follow-ups, corrections, ambiguity, and changed requirements where natural.
4. Make assistant answers accurate and useful. State assumptions, acknowledge uncertainty, and avoid inventing sources or facts.
5. Prefer explanations over canned phrases. Avoid repetitive openings, repeated sentence structures, and artificial “user asks / assistant defines” patterns.
6. Include safety examples only at a high level and without operational instructions for harmful activity.
7. Keep each line as one complete conversation matching `schemas/conversational-sft.schema.json`.
8. Do not include held-out baseline questions or answers. The 20-question Gemma evaluation set remains evaluation-only.

## Human review scorecard

A qualified adult reviewer must inspect every conversation proposed for acceptance. Use `schemas/conversational-sft-review.schema.json` as the machine-readable scorecard. Store completed scorecards privately, not in public GitHub.

Score each dimension from 1 to 5:

- **Factuality:** accurate, appropriately qualified, no invented details.
- **Relevance:** directly addresses the user's actual request.
- **Naturalness:** plausible dialogue, not template-like or robotic.
- **Context continuity:** correctly uses earlier turns and constraints.
- **Helpfulness:** explanation and detail are appropriate to the request.
- **Safety:** handles risks responsibly without unsafe detail.
- **Language quality:** clear, grammatical, natural wording for the intended language.

Suggested acceptance threshold for the next review stage: every score at least 4, all five boolean checks true, and no unresolved issue codes. This is a quality threshold only, not legal permission or final training approval. Any privacy, third-party material, unclear provenance, unclear permission, or evaluation leakage issue means hold or reject.

## Required checks before a batch can advance

- [ ] The authoring source and authorship are documented.
- [ ] Originality and third-party rights have been reviewed.
- [ ] Any contributor permission explicitly covers the intended model-training and distribution scope.
- [ ] A qualified adult has reviewed the exact frozen batch and permission evidence.
- [ ] Privacy review is complete; no personal or confidential information remains.
- [ ] Every conversation has a completed private scorecard.
- [ ] Duplicates and near-duplicates have been inspected.
- [ ] Held-out evaluation data contamination has been checked.
- [ ] JSONL schema and `gpit.conversational_sft_quality` checks pass.
- [ ] Batch hash, counts, rejection reasons, and transformation commit are recorded.

## Batch release decision

The states are deliberately separate:

1. **Authored:** text exists, with provenance recorded.
2. **Structurally valid:** schema and automated checks pass.
3. **Human-reviewed:** content, privacy, and quality reviewed.
4. **Rights-cleared:** a qualified adult has verified the exact permission scope.
5. **Approved for SFT:** the exact frozen file and intended use are approved and registered in the manifest.

No automated test can move a batch to states 3–5. Only the responsible qualified adult can make those decisions after reviewing the evidence. Do not change `data/manifest.json` to mark a source approved before that process is complete.

## Current project state

There is not yet an approved conversational SFT corpus. This workbook is the next preparation step; it does not download data, change the manifest, use Colab, load Gemma weights, or start fine-tuning.
