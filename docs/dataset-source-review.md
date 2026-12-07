# GPIT dataset source review protocol

This document is an intake and review procedure, not legal advice and not an automatic license approval. GPIT must not train on a source merely because it can be downloaded or read online.

## 1. Record the exact source

For every proposed dataset, record the canonical source URL or publisher, the exact dataset/version, date accessed, author or rights holder, license name and version, and a local copy or stable reference to the terms. If permission is granted directly, retain the written permission and identify exactly which files and uses it covers. Do not publish private correspondence or personal contact details in this repository.

## 2. Check the actual training permission

A reviewer must inspect the license or written permission itself, not a search result or a third-party summary. Confirm that it permits:
- downloading and retaining the specific material;
- preprocessing, tokenization, and creating training examples;
- using the material to train and evaluate a machine-learning language model;
- the intended research, distribution, and deployment plans, if any;
- any required attribution, share-alike, notice, or redistribution conditions.

Check restrictions on commercial use, derivative works, text/data mining, automated processing, redistribution, and personal or sensitive information. A license that allows reading, quoting, or classroom use may still not authorize model training. If the terms are ambiguous, conflicting, or silent on the intended use, keep the source unapproved and obtain advice from a qualified adult with relevant legal or licensing knowledge.

## 3. Privacy and safety review

Do not ingest private messages, private account exports, credentials, access tokens, private contact lists, or personal records. Remove or exclude personal information unless there is a clear lawful basis and an appropriate privacy review. Review content for harmful instructions, exploitation, harassment, and other material that should not be reproduced by the model. Keep a separate held-out evaluation set and do not train on it.

## 4. Human approval record

A qualified adult reviewer should independently inspect the original terms and the proposed use. Only after that review may the local, untracked `data/manifest.json` record:
- `reviewed_by`: a non-public reviewer reference;
- `reviewer_role`: exactly `qualified_adult`;
- `permission_scope`: includes `model_training` only if the terms actually grant it;
- `evidence`: a private evidence reference;
- `approved`: `true` only after the review is complete.

Do not put reviewer names, email addresses, signed agreements, or private evidence in Git. A manifest entry is a record of a human decision, not proof by itself that the decision is legally correct.

## 5. Run the structural audit

After placing files under the local data directory and recording their metadata, run:

```bash
python -m gpit.audit_data --manifest data/manifest.json
python -m gpit.audit_data --manifest data/manifest.json --json
```

The audit reports word and conversation counts, malformed conversation rows, duplicates, possible email addresses or phone numbers, and missing approval metadata. It does not browse source terms, verify copyright ownership, determine legal status, or certify data quality. A clean report is necessary but not sufficient for training.

## 6. Data-quality targets before the first training run

For pretraining, measure actual word count after deduplication and cleaning. Build a balanced Indonesian-first corpus across explanatory prose, reference material with explicit training permission, science, technology, culture, history, daily-life writing, and varied registers. Do not pad the count with repeated text or low-quality scraped pages.

For conversational fine-tuning, prioritize complete multi-turn dialogues with natural follow-ups, corrections, clarification, practical tasks, uncertainty, and context retention. Keep school worksheets and multiple-choice patterns as a small minority. Check answer correctness and remove unsupported claims. Reserve a held-out set that is never used for training.

One million words is an initial volume milestone, not a quality certificate or a guarantee of general intelligence. Record source-level counts and quality results; never represent synthetic examples as human conversations or as externally licensed data.
