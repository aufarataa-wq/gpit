# GPIT model and checkpoint readiness audit

Audit scope: the legacy from-scratch GPIT model, not the separate Gemma 4 comparator.

## Verified repository state

The configs/small.json configuration defines:

- vocabulary size: 6,202
- context window: 512 tokens
- Transformer layers: 7
- attention heads: 6
- embedding width: 384
- dropout: 0.1

The implementation ties lm_head.weight to token_embedding.weight. The unique parameter count must therefore count that vocabulary matrix once. With the current configuration, the exact architecture parameter count is **15,000,192**.

The earlier preflight estimate counted the tied vocabulary matrix twice and did not account for both final LayerNorm tensors. The estimator has been corrected and is now tested against the expected exact count.

The GitHub main tree currently contains no tracked .pt/.pth model checkpoint and no tokenizer.model. The repository .gitignore excludes checkpoint files, so this statement concerns tracked repository artifacts only. A checkpoint or tokenizer may exist in a separate Colab, Drive, or local runtime; that must be checked in that environment.

## Local audit command

Run from the repository root:

    python scripts/audit_gpit_artifacts.py --json

To make a missing artifact fail a shell pipeline:

    python scripts/audit_gpit_artifacts.py --require-ready

The command is read-only. It inventories .pt/.pth files under checkpoints/, checks for checkpoints/tokenizer.model or a root-level tokenizer.model, and reports the model configuration and parameter count. It does not train, download, approve datasets, or load untrusted checkpoint tensors.

A result of ready_for_checkpoint_validation means only that files exist. The checkpoint must still be loaded and validated with the inference runner, including model-state compatibility and tokenizer vocabulary matching. It does not prove that the weights were trained, that training data was approved, or that the model can answer questions well.

## Current decision

**Blocked: no tracked checkpoint or tokenizer is present in the GitHub repository.** The model architecture is implemented, but no trained GPIT capability result can be claimed from architecture code alone.

Before evaluating GPIT against Gemma, locate the actual runtime artifacts and record their SHA-256 hashes, training step, configuration, tokenizer, and approved data manifest. If no genuine checkpoint exists, the next technical step is a controlled training plan, but training remains prohibited until dataset rights and qualified-adult approval are complete. The six unresolved source groups remain on HOLD.
