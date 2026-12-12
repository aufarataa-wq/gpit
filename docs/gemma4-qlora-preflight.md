# Gemma 4 QLoRA preflight

Run the read-only Colab preflight notebook:

[Open GPIT_Gemma4_QLoRA_Preflight in Colab](https://colab.research.google.com/github/aufarataa-wq/gpit/blob/main/notebooks/GPIT_Gemma4_QLoRA_Preflight.ipynb)

Or run locally:

```bash
python -m gpit.gemma_qlora_preflight \
  --manifest data/manifest.json \
  --config configs/gemma4-e4b-qlora.json \
  --output results/gemma-qlora-preflight.json
```

The command validates the QLoRA configuration and checks only sources already
registered for `conversational_sft`. It requires the existing approval
metadata, including `approved: true`, `reviewer_role: qualified_adult`, and
`model_training` in `permission_scope`. Approved candidates are then parsed
with the same strict conversation loader used by the trainer.

This is a technical readiness check, not a legal opinion or a new approval.
It never changes the dataset manifest, loads model weights, downloads Gemma,
or starts training. It always records:

- `model_weights_loaded: false`
- `training_started: false`
- `dataset_approval_changed: false`

A `blocked` result is expected while no conversational SFT dataset has passed
the project approval gate. The six unresolved dataset groups remain HOLD and
must not be repurposed as SFT data. A ready result means only that a dataset
already marked approved passes this technical check; it does not authorize
training by itself. Review the report and run the trainer's `--dry-run`
separately before making any training decision.

The notebook checks the available Colab GPU but does not download weights or
install the optional training stack. This avoids consuming GPU time or
bandwidth during readiness checks.
