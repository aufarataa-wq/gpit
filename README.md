# GPIT

GPIT is an Indonesian-first, decoder-only Transformer language model built from random initialization. The project is deliberately developing a small model first, with conversational behavior as the target rather than a benchmark-only question-answering demo.

**Status:** conversational training pipeline and qualitative evaluation tools are implemented. No approved production corpus, completed pretraining run, conversational fine-tuning run, or trained checkpoint is claimed yet. Randomly initialized weights do not provide useful general knowledge by themselves.

## Small-model design

- Approximately 15.0 million parameters with the revised target configuration (7 Transformer blocks, 6 attention heads, 384 hidden dimensions, vocabulary target 6,202; tied input/output embeddings). Actual count follows the tokenizer's realized vocabulary size.
- 512-token context window for the initial experiment.
- SentencePiece subword tokenizer with explicit system, user, assistant, and turn-end tokens. This is substantially more practical for Indonesian than representing every UTF-8 byte as a separate token.
- Causal attention, tied input/output embeddings, masked assistant-only conversational loss, gradient clipping, checkpointing, and validation loss.
- Interactive chat CLI with conversation history, end-of-turn stopping, top-k/top-p sampling, and repetition penalty.

The initial size is intended for research and iteration on a Tesla T4, not frontier-level intelligence. More parameters do not compensate for weak data or poor evaluation.

## Learning to talk with people

GPIT uses two distinct learning stages:

1. **Language pretraining:** learn Indonesian word patterns, grammar, facts, explanations, and general text structure from an approved broad corpus.
2. **Conversational fine-tuning:** learn how to respond to natural human messages using complete multi-turn conversations. The training objective masks user/system text and calculates supervised loss on assistant responses and turn-ending markers only.

The conversation format is JSONL, one conversation per line:

    {"messages":[{"role":"user","content":"Aku bingung kenapa hujan bisa turun."},{"role":"assistant","content":"Uap air mendingin dan mengembun menjadi tetes air di awan. Ketika cukup berat, tetes air jatuh sebagai hujan."},{"role":"user","content":"Lalu kenapa awan tidak langsung jatuh?"},{"role":"assistant","content":"Karena tetes air di awan sangat kecil dan ditahan oleh gerakan udara. Ketika tetes-tetes itu bergabung dan membesar, barulah lebih mudah jatuh."}]}

This is only a schema example, not an approved training sample. Read docs/conversation-data.md for the dataset standard. The dataset should include casual conversation, open-ended questions, explanations, practical help, follow-up turns, clarification, context retention, uncertainty, and safe refusals. Do not make it mostly school exercises, multiple-choice items, or isolated FAQ pairs.

## Dataset permission gate

The six source groups under review are tracked in [`docs/dataset-maintainer-communication-tracker.md`](docs/dataset-maintainer-communication-tracker.md). The project owner reports that clarification requests have been sent; responses and rights decisions must be recorded separately. All unresolved sources remain on HOLD. Sending a request or receiving a reply does not approve a source. A separate CC BY 4.0 Indonesian legislation corpus candidate has been imported as a small quarantine sample; see [the source and attribution review](docs/open-licensed-indonesian-legislation-corpus.md). It is not yet approved for training.

Every training source must be listed in the local data/manifest.json and include path, purpose, origin, license, evidence, reviewed_by, reviewer_role, permission_scope including model_training, and approved=true. Use purpose=pretraining only for broad text corpora and purpose=conversational_sft only for multi-turn conversation JSONL. The loader keeps these two datasets separate so serialized chat examples are not accidentally mixed into raw-text pretraining. The code requires qualified_adult review. Public availability is not proof of training permission. Do not use private chats, personal data, credentials, or unlicensed copyrighted content. Keep datasets, permission evidence, tokenizer files, and checkpoints out of Git unless the relevant rights and privacy requirements have been explicitly reviewed.

## Setup and training

    python -m venv .venv
    pip install -r requirements.txt

Pretrain from the approved broad text corpus:

    python -m gpit.train --config configs/small.json --steps 1000

This creates checkpoints/tokenizer.model and checkpoints/latest.pt. Use a larger number of steps only after inspecting loss and the quality of the data. Resume from a checkpoint with --resume checkpoints/latest.pt.

Fine-tune on separately approved multi-turn conversations:

    python -m gpit.finetune --checkpoint checkpoints/latest.pt --data data/conversations.jsonl --steps 1000

Start an interactive conversation:

    python -m gpit.generate --checkpoint checkpoints/conversational.pt

Run the qualitative general-question set:

    python -m gpit.evaluate_chat --checkpoint checkpoints/conversational.pt

The qualitative benchmark covers casual chat, explanations, follow-up context, practical help, ambiguity, planning, uncertainty, and writing assistance. Review the generated answers for factuality, relevance, naturalness, context retention, and safe behavior. A lower token loss alone does not prove the model can answer people well.

## Hardware and realistic expectations

The approximately 15-million-parameter configuration is designed to make initial experiments practical on a Tesla T4. Actual speed and memory use depend on dataset, batch size, sequence length, and runtime. One million words is a useful early corpus milestone, not a guarantee of useful general conversation. A small model trained from scratch on a limited corpus will remain limited; quality depends heavily on the breadth, correctness, permission status, and diversity of the data.

## Tests and limitations

Run checks with:

    python -m compileall -q gpit tests
    python -m unittest discover -s tests -v

GPIT is experimental research software, not a production-ready or safety-certified assistant. Generated answers can be inaccurate or unsafe. Evaluate thoroughly before integration or public release. The source code license does not grant rights to datasets added by users.

## Inference server and GPU memory management

Start the local inference API after producing a trained checkpoint:

    python -m gpit.serve --checkpoint checkpoints/conversational.pt

The server listens on 127.0.0.1:8787 by default. It exposes GET /health and /metrics, POST /generate, and POST /cancel. It uses per-layer attention KV caching, bounded concurrency (default 1), request/context/output limits, cooperative cancellation, and CUDA allocated/reserved memory metrics. The one-second idle TTL applies to both small session metadata and completed-session GPU KV cache entries. The GPU KV cache is bounded (16 sessions / 8,192 prefix tokens by default), reused only after an exact token-prefix match, and expired by a background sweeper. Expiration releases live tensor references so PyTorch can reuse VRAM; allocator-reserved memory may remain visible, and model weights stay loaded. Active requests are never expired. Durable conversation history must still be sent by the client or stored in an application database. See [the inference memory policy](docs/inference-memory-policy.md) and [inference server guide](docs/inference-server.md) for details.

Do not expose this unauthenticated local server directly to the public internet. Add an authenticated gateway, TLS, rate limiting, and user quotas before network deployment. Concurrency must be benchmarked on the actual trained checkpoint and GPU.
