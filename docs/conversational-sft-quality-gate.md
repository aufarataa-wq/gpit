# GPIT conversational SFT quality gate

The read-only validator is `gpit.conversational_sft_quality`. It screens candidate JSONL structure, role order, empty messages, duplicate rows, unusually long conversations, and common privacy/placeholder signals.

Run locally after placing a candidate file in a restricted review location:

```bash
python -m gpit.conversational_sft_quality PATH_TO_CANDIDATE.jsonl --output quality-report.json
```

Exit code 0 means no deterministic structural/privacy-screening flags were found. Exit code 1 means at least one record requires review. Exit code 2 means the audit could not run. The report includes a SHA-256 hash so reviewers can identify the exact bytes examined.

## Hard boundaries

- The tool is read-only: it never edits, deletes, deduplicates, splits, or promotes candidate records.
- A structurally clean report is **not** permission to train.
- Human review must still establish provenance, originality, contributor authority, explicit permission for model training and intended distribution, privacy clearance, factual quality, and safety.
- Email, phone, credential, and placeholder patterns are incomplete screening heuristics. Human review remains mandatory.
- Keep source/consent evidence and any contributor mapping private. Do not put personal data or consent records in this repository.
- Do not include the held-out 20-question Gemma baseline set in SFT.
- The six legacy dataset groups and OASST1 remain outside this approved training path unless separately reviewed and explicitly authorized.
- No dataset is approved by this quality gate, and it does not modify `data/manifest.json`.

This stage prepares a reproducible review step only. It does not download data, load Gemma weights, use Colab, or start fine-tuning.
