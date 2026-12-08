# GPIT corpus intake and curation inventory

This stage inventories files that have already been placed in a quarantine/review directory by a human. It does not fetch external datasets, make license decisions, modify source files, deduplicate the underlying corpus, or place data in a training directory.

## Usage

```bash
mkdir -p data/quarantine
python -m gpit.curate_corpus --root data/quarantine --output data/quarantine/intake-report.json
```

Supported formats: UTF-8 TXT, Markdown, JSONL, JSON, and CSV. For JSONL/CSV, the tool measures text in common text-bearing fields. For TXT/Markdown, it measures all text. It records exact byte size and SHA-256, record/word counts, within-file duplicate counts, malformed records, and basic email/phone screening flags. It does not copy or rewrite the source files.

## Review workflow

1. Obtain a source only after a human has identified its origin and checked whether retrieval for review is appropriate.
2. Place the original file in `data/quarantine/<source-id>/`; do not put it in a training folder.
3. Preserve the exact downloaded bytes. Record the upstream URL, immutable revision/commit, retrieval time, license evidence, and source owner contact separately.
4. Run the inventory and preserve its JSON report alongside review evidence.
5. Have a qualified adult review license scope, rights chain, privacy, provenance, and intended purpose. Record a decision per source and intended use.
6. Only after an explicit approved decision should a separate reviewed copy be prepared and entered in the training manifest. Keep validation/decontamination separate.

The report always says `training_authorized=false` and `legal_approval_granted=false`. SHA-256 confirms byte identity, not authenticity, authorship, or permission. Word counts are lexical estimates, not tokenizer token counts. Privacy and duplicate checks are screening aids, not guarantees.

Current GPIT sources from the mixed `sansaks/dataset_indonesia` corpus remain HOLD. Do not import them into training. The inventory can be tested with original or synthetic fixtures created specifically for software tests, not with unapproved third-party data.
