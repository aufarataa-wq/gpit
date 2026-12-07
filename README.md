# GPIT

GPIT is an experimental Indonesian-first decoder-only Transformer language model implemented in PyTorch and initialized from random weights.

**Status:** research scaffold. No trained checkpoint is included and no training run is claimed as completed.

## Included
- UTF-8 byte tokenizer (256 byte values plus four reserved IDs).
- Causal decoder Transformer, pretraining, instruction fine-tuning, evaluation and generation scripts.
- Dataset manifest that blocks sources without documented approval.
- Unit tests and a GitHub Actions test workflow.

## Dataset approval is mandatory
Register each pretraining or instruction-tuning source in data/manifest.json. Every source entry must include:
- path: local file path;
- origin: where the material came from;
- license: applicable license or permission basis;
- evidence: a reference to the license/permission evidence;
- reviewed_by: reviewer identification (do not put private contact details in Git);
- reviewer_role: exactly qualified_adult;
- permission_scope: a list that explicitly includes model_training;
- approved: true only after the review is complete.

The loader enforces these fields and refuses unapproved data. A qualified adult must verify that the source terms actually permit downloading, processing, and model training. Public availability alone is not permission. Do not add private messages, personal data, or unlicensed copyrighted works. Do not commit datasets or checkpoints to Git. Keep permission documents securely outside the repository where appropriate.

## Training
Install requirements, prepare the approved corpus, and run a short smoke experiment:

    python -m venv .venv
    pip install -r requirements.txt
    python -m gpit.train --config configs/small.json --steps 20

The small config is intended for initial experiments. A Tesla T4 can run small-scale experiments, not frontier-scale training. One million words is only an initial dataset target and does not guarantee useful model quality. Validation data is split contiguously from the end of the corpus to reduce leakage from overlapping next-token windows.

Fine-tune on a separately approved JSONL file:

    python -m gpit.finetune --checkpoint checkpoints/latest.pt --data data/instructions.jsonl

Evaluate and generate:

    python -m gpit.evaluate --checkpoint checkpoints/latest.pt --data data/heldout.txt
    python -m gpit.generate --checkpoint checkpoints/latest.pt --prompt 'Halo, GPIT:'

Every training data file, including instruction data, must be listed in the manifest with the required approval fields.

## Limitations
This is research software, not a production-ready or safety-certified assistant. Outputs may be inaccurate, biased, or unsafe. Evaluate carefully before any integration or public deployment. The source code is MIT licensed; that license does not grant rights to datasets added by users.
