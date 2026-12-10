# GPIT Gemma 4 E4B IT integration

## Purpose and boundaries

The Gemma path is an optional pretrained foundation for GPIT. The existing
15-million-parameter from-scratch model, tokenizer, training code, and local
inference server remain in the repository as a separate research path. This
change does not overwrite or delete them.

The selected starting checkpoint is google/gemma-4-E4B-it, the instruction-tuned
Gemma 4 E4B model. Gemma supplies the pretrained language capability; GPIT
supplies its application identity, backend integration, evaluation workflow,
and any legally approved GPIT fine-tuning adapter.

Gemma 4 is distributed under Apache 2.0 according to the official Gemma 4
model documentation. Keep the upstream model notices and license with
redistributed weights or derivatives, and review the exact upstream model card
and license before distribution. GPIT's own source-code license does not replace
the upstream model license.

## Install the optional stack

Run from the repository root:

    python -m pip install -r requirements.txt
    python -m pip install -r requirements-gemma.txt

The first model download requires a Hugging Face account with access to the
Gemma model. Complete the model access/license acknowledgement on the model
page, then authenticate using the Hugging Face CLI or a securely provided
HF_TOKEN. Never commit access tokens to GitHub or place them in source files.

## Baseline inference

The inference adapter uses the official Gemma chat template and
AutoModelForMultimodalLM through Transformers. It accepts the existing GPIT
request fields (request_id, system, history, prompt, and generation settings)
through GemmaBackend.generate_payload.

Run a one-prompt baseline test:

    python -m gpit.gemma_chat --prompt "Jelaskan mengapa langit tampak biru."

The default inference config enables 4-bit NF4 loading to reduce GPU memory.
Use --no-4bit only when the full-precision model fits in available memory.
The model is loaded locally after download; inference does not call a paid
Google or commercial model API.

The adapter uses Transformers' request-local KV cache during generation. It
does not yet retain KV tensors between separate requests. The existing
one-second idle KV cache remains implemented by the legacy native GPIT runtime;
it must not be described as active for Gemma requests.

## QLoRA fine-tuning

The QLoRA configuration uses 4-bit NF4 base weights, double quantization,
rank-16 LoRA adapters, and the seven decoder projection layers recommended in
the Gemma 4 tuning guide. Vision and audio encoder modules are excluded because
this first GPIT adaptation is text-only.

The trainer accepts only multi-turn JSONL data that is explicitly registered
in the manifest with purpose=conversational_sft, approved=true,
reviewer_role=qualified_adult, and permission_scope containing
model_training. This is enforced by the existing load_conversations
permission gate before model loading. The current manifest does not contain an
approved conversational SFT dataset, so training is expected to stop until
one is reviewed and approved. The six unresolved dataset groups remain HOLD.

Validate a future approved dataset without loading model weights:

    python -m gpit.gemma_qlora --data data/conversations.jsonl --manifest data/manifest.json --dry-run

Start a training run only after the dry-run passes and the GPU is available:

    python -m gpit.gemma_qlora --data data/conversations.jsonl --manifest data/manifest.json --epochs 1

The trainer saves a PEFT adapter and processor files under
checkpoints/gemma4-e4b-gpit-adapter. It does not upload the adapter to the Hub.
The base Gemma weights remain separate. Merging an adapter into a full-precision
base model is a separate deployment step and requires additional memory.

## Hardware and evaluation cautions

QLoRA reduces memory use but does not make training free or guarantee that a
particular GPU will fit every sequence length and batch size. The initial
configuration is conservative (2,048 tokens, micro-batch 1, gradient
accumulation 8); inspect actual free VRAM before starting. Reduce sequence
length or batch size if the runtime runs out of memory.

Before training, capture baseline answers with Gemma and evaluate them using
the same held-out GPIT general-question cases. After fine-tuning, run the same
cases again and compare relevance, factuality, clarity, context use,
helpfulness, and safety/honesty. Do not use evaluation prompts as training data.

## Current implementation boundary

This branch adds the Gemma inference adapter, baseline CLI, QLoRA training
entry point, configuration, optional dependencies, and unit tests for the
dependency-free helper logic. It does not download model weights, run a GPU
training job, replace the legacy HTTP server, or claim a trained GPIT
checkpoint. Those actions require a suitable runtime, accepted model access,
and an approved conversational dataset.
