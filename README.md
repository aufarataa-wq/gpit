# GPIT

GPIT is an Indonesian-first AI project. Its current development strategy
supports two separate model paths:

- **Gemma 4 E4B IT foundation:** an optional pretrained model path for stronger
  baseline language ability, with GPIT-specific inference integration and
  QLoRA adaptation.
- **Legacy GPIT from-scratch experiment:** the original approximately
  15-million-parameter decoder-only Transformer remains available for research
  into training a small model from random initialization.

The Gemma path does not make the upstream base weights originally created by
GPIT. GPIT remains the project and product identity; Gemma retains its own
upstream license and notices. No paid Google or commercial model API is
required when the weights are downloaded and inference is run on infrastructure
controlled by the project. GPU hosting and storage may still cost money.

**Status:** the Gemma 4 integration code and QLoRA preparation are being added
separately from the legacy model. No Gemma weights have been downloaded, no
QLoRA training has been run, and no fine-tuned GPIT adapter or production
checkpoint is claimed.

## Gemma 4 E4B IT path

The selected starting checkpoint is google/gemma-4-E4B-it.
See the Gemma 4 integration guide at docs/gemma4-integration.md for optional
dependencies, local baseline inference, QLoRA configuration, dataset approval
requirements, and current implementation boundaries.

Install the optional stack:

    python -m pip install -r requirements.txt
    python -m pip install -r requirements-gemma.txt

Run a local baseline prompt after accepting the model access terms and
authenticating with Hugging Face:

    python -m gpit.gemma_chat --prompt "Jelaskan apa itu gravitasi."

Validate a legally approved multi-turn conversation dataset before training:

    python -m gpit.gemma_qlora --data data/conversations.jsonl --manifest data/manifest.json --dry-run

The trainer fails closed unless the exact dataset path is registered as
conversational_sft, approved by a qualified adult, and explicitly records
model_training permission. The six unresolved source groups remain HOLD.

## Legacy from-scratch model

The legacy path is retained for research. It uses a small decoder-only
Transformer initialized from random weights, a SentencePiece tokenizer, a
512-token context window, and a conversational fine-tuning stage. It is not a
frontier model and does not have useful general knowledge until trained on a
large, diverse, approved corpus.

Legacy setup:

    python -m venv .venv
    pip install -r requirements.txt

Pretrain the legacy model from an approved broad text corpus:

    python -m gpit.train --config configs/small.json --steps 1000

Fine-tune the legacy model on separately approved multi-turn conversations:

    python -m gpit.finetune --checkpoint checkpoints/latest.pt --data data/conversations.jsonl --steps 1000

Start the legacy local inference API:

    python -m gpit.serve --checkpoint checkpoints/conversational.pt

The legacy server listens on 127.0.0.1:8787 by default. It exposes GET
/health, GET /metrics, POST /generate, and POST /cancel. Its one-second idle
TTL applies to the legacy runtime's session metadata and completed-session GPU
KV cache. It does not automatically apply to the Gemma adapter.

## Dataset permission gate

Every training source must be listed in the local data/manifest.json and
include path, purpose, origin, license, evidence, reviewer, reviewer role,
permission scope including model_training, and approved=true. The code requires
qualified-adult review. Public availability is not proof of training permission.
Do not use private chats, personal data, credentials, or unlicensed copyrighted
content. Keep datasets, permission evidence, tokenizer files, and checkpoints
out of Git unless the relevant rights and privacy requirements have been
explicitly reviewed.

## Tests and limitations

Run:

    python -m compileall -q gpit tests
    python -m unittest discover -s tests -v

GPIT is experimental research software, not a production-ready or
safety-certified assistant. Generated answers can be inaccurate or unsafe.
Evaluate thoroughly before integration or public release.
