# GPIT

GPIT is an experimental Indonesian-first decoder-only Transformer language model implemented in PyTorch and initialized from random weights.

Status: research scaffold only. No trained checkpoint is included and no training run is claimed as completed.

## Included
- UTF-8 byte tokenizer (256 byte values plus four reserved IDs).
- Causal decoder Transformer, training, fine-tuning, evaluation and generation scripts.
- Dataset manifest with an explicit approval gate.
- Unit tests and GitHub Actions test workflow.

## Dataset rules
Register every source in data/manifest.json with path, origin, license, evidence, reviewed_by and approved fields. The loader refuses unapproved sources. Mark approved true only after a qualified adult has reviewed the terms and verified that model training is permitted. Public availability alone is not permission. Do not commit private messages, personal data, unlicensed copyrighted content, datasets or checkpoints.

## Training
Install requirements, prepare an approved corpus, then run:

    python -m gpit.train --config configs/small.json --steps 20

The small config is for smoke tests. A Tesla T4 is suitable for small experiments, not frontier-scale training. One million words is an initial experiment, not a guarantee of useful model quality.

Fine-tune: python -m gpit.finetune --checkpoint checkpoints/latest.pt --data data/instructions.jsonl
Evaluate: python -m gpit.evaluate --checkpoint checkpoints/latest.pt --data data/validation.txt
Generate: python -m gpit.generate --checkpoint checkpoints/latest.pt --prompt 'Halo, GPIT:'

This is research software, not a production-ready or safety-certified assistant. Outputs may be inaccurate or unsafe. The source code is MIT licensed; that license does not grant rights to datasets added by users.
