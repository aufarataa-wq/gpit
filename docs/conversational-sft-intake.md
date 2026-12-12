# GPIT conversational SFT intake kit

Status: **intake specification only**. No corpus is approved by this document.

## Model and scope

The main GPIT adaptation target remains `google/gemma-4-E4B-it`, using QLoRA after a separate conversational corpus has passed review. This intake process is only for that new SFT corpus. The six legacy dataset groups are outside this pipeline and must not be imported into it.

This kit does not download data, grant rights, change `data/manifest.json`, load model weights, or start training. A valid JSONL file is not proof of permission to train on it.

## Preferred source strategy

Prefer a small, carefully reviewed set of genuinely original conversations created specifically for GPIT, rather than scraping websites or copying existing conversations. Do not copy text from books, websites, social-media posts, private chats, support tickets, or other datasets. Do not ask contributors to submit personal stories or sensitive information.

Because the project owner is a minor, an appropriate qualified adult must supervise contributor recruitment, permission collection, and legal review. Do not publish contributor names, email addresses, signatures, contact details, or permission documents in this repository. Store any necessary evidence privately with access restricted to the responsible adult reviewer.

## Contributor permission checklist

Before accepting a contribution, the responsible adult reviewer must verify and privately retain evidence that:

- the contributor is permitted to provide the text and is old enough to give the relevant permission, or a legally appropriate guardian has provided it;
- the text is original and does not contain copied third-party material;
- the contributor clearly understands that the text may be used to train and evaluate a machine-learning model;
- the permission explicitly covers model training, preprocessing, retention of training artifacts, and the intended adapter/checkpoint distribution;
- the contributor understands whether the resulting model or service may be publicly released or used commercially;
- the contribution contains no personal data, private communications, credentials, or confidential information;
- the contributor has been told how to request exclusion before a stated dataset freeze date, where operationally feasible.

Do not treat this checklist as legal advice or a substitute for review of applicable law and actual permission wording. If any right or scope is unclear, reject or quarantine the contribution.

## Conversation format

Each JSONL line must be one object matching [`schemas/conversational-sft.schema.json`](../schemas/conversational-sft.schema.json). Example shape only:

```json
{"messages":[{"role":"user","content":"Explain a concept in your own words."},{"role":"assistant","content":"An original explanation written for this dataset."}]}
```

The example is illustrative and is not a training record. Use only non-identifying contributor IDs in internal review metadata. Keep system messages first; alternate user and assistant turns; end with an assistant response. Remove empty, duplicated, low-quality, unsafe, private, or ambiguous records.

## Required private review ledger

For every proposed source or contributor batch, maintain a restricted ledger outside public GitHub containing:

- non-identifying source/batch ID and dataset version;
- date received and date frozen;
- source provenance and original-author declaration;
- permission evidence reference and exact permitted uses;
- language and topic labels;
- counts received, rejected, filtered, deduplicated, and retained;
- privacy and quality review outcomes;
- reviewer decision, reviewer role, and review date;
- SHA-256 hash of the frozen source file and final JSONL artifact;
- transformation script commit and filtering configuration;
- exact retained record IDs, stored privately if they could identify contributors.

Never commit the private ledger or consent evidence to this public repository.

## Quality and privacy gates

1. Review source provenance and permission scope before processing.
2. Remove personal data and confidential content; automated email/phone checks are only hints and do not replace human review.
3. Verify language labels and inspect a representative sample for naturalness, correctness, relevance, and diversity.
4. Remove spam, duplicated, malformed, low-quality, unsafe, or rights-ambiguous examples.
5. Split by conversation/source group before augmentation or transformation to prevent leakage.
6. Keep the 20-question Gemma baseline evaluation set and its answers out of training.
7. Record exact source revision, hashes, filter counts, and transformation code.
8. Obtain documented qualified-adult approval for the exact frozen subset and intended training/distribution uses.

## Promotion to the training manifest

Only after all gates pass may the exact frozen file be registered in `data/manifest.json` with purpose `conversational_sft`, complete provenance and license/evidence fields, `reviewer_role: "qualified_adult"`, explicit `model_training` permission scope, and `approved: true`.

Then run:

```bash
python -m gpit.audit_data --manifest data/manifest.json --json
python -m gpit.gemma_qlora_preflight
python -m gpit.gemma_qlora --data PATH_TO_APPROVED_JSONL --manifest data/manifest.json --dry-run
```

A passing structural audit or preflight is not legal approval and does not start training. Training remains blocked until the exact source has been reviewed and the manual dry-run is separately assessed.

## Current decision

No new conversational SFT corpus is approved or registered. OASST1 remains a research-only candidate on HOLD. No data should be downloaded or trained on solely because this intake kit exists. Colab training is not part of this stage.
