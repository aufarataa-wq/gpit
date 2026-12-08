# GPIT pretraining preflight

Run this before any pretraining command:

```bash
python -m gpit.preflight --manifest data/manifest.json --config configs/small.json
```

For a machine-readable report:

```bash
python -m gpit.preflight --json
```

The default threshold is one million measured words. The count is computed from files listed in the manifest, not copied from a dataset card. A source must be explicitly registered for `pretraining`, have complete approval metadata, pass the dataset audit, and have `approved: true`. Validation/evaluation and conversational SFT data are not accepted in this pretraining manifest. Keep those sources in separate files and workflows.

The command is read-only. It does not download data, modify the manifest, approve a source, create a checkpoint, or launch training. A successful technical result is named `ready_for_human_final_review`, not “training approved”. A qualified adult must independently review the exact source, rights, privacy, and intended use. The report always keeps `training_authorized=false` and `legal_approval_granted=false`.

The parameter and optimizer-state estimates are rough planning figures only. The FP32 lower-bound estimate excludes activations, temporary buffers, tokenizer memory, dataloader overhead, and runtime allocations. It is not a promise that the model fits on a T4 GPU. Benchmark actual peak memory with a small, approved fixture before a full run.

Current GPIT manifest has no registered approved source. The expected result is therefore BLOCKED. This is intentional: all six mixed-dataset source groups remain on HOLD, and the preflight must not bypass that restriction.
