# Gemma 4 QLoRA training runner

The training entry point is \`python -m gpit.gemma_qlora\`. It uses the
\`google/gemma-4-E4B-it\` base model and writes a PEFT QLoRA adapter, training
metrics, evaluation metrics, trainer state, and a run metadata record.

## Safety gates

The runner does not accept an arbitrary JSONL file. Before loading model
weights, it requires all of the following:

1. The exact resolved dataset path is registered in \`data/manifest.json\`.
2. The source is marked \`purpose: conversational_sft\`.
3. The existing metadata validator accepts the qualified-adult review,
   \`approved: true\`, and explicit \`model_training\` permission scope.
4. Every JSONL row passes the strict multi-turn conversation loader.
5. The held-out Gemma baseline prompts are not present as exact normalized
   messages in the SFT data.
6. At least two conversations are available for deterministic train/evaluation
   splitting, and both splits contain assistant completion examples.

The runner never changes approval metadata. A dry run validates the data and
configuration without importing the optional GPU training stack or loading
model weights. Do not change an approval field merely to make a command pass.

## Conversation JSONL format

Each line is one complete conversation. Roles must alternate, a system
message may appear only first, and each conversation must contain user and
assistant turns and end with an assistant turn.

\`\`\`json
{"messages":[{"role":"system","content":"Jawab secara akurat dan akui ketidakpastian."},{"role":"user","content":"Mengapa langit tampak biru?"},{"role":"assistant","content":"Cahaya Matahari tersebar oleh molekul udara. Cahaya biru lebih banyak tersebar ke berbagai arah."}]}
\`\`\`

Do not include personal information, private conversations, copyrighted
material without permission, or the held-out baseline questions and answers.
Use original project-authored material with documented provenance and adult
review. The example above only illustrates the file shape; it is not an
approved training record.

## Colab / CUDA execution

Use a CUDA runtime with enough available memory. A T4 16 GB-class GPU may or
may not fit this 4-bit multimodal model plus activations at the configured
sequence length. The runner uses gradient checkpointing, batch size 1, and
gradient accumulation, but memory feasibility must be measured on the actual
runtime. Reduce sequence length only through a reviewed config change and
record the change. No training run should be started just to test whether the
model fits.

Install the optional dependencies after cloning the repository:

\`\`\`bash
pip install -r requirements.txt
pip install -r requirements-gemma.txt
\`\`\`

Run the read-only readiness audit:

\`\`\`bash
python -m gpit.gemma_qlora_preflight \
  --manifest data/manifest.json \
  --config configs/gemma4-e4b-qlora.json \
  --output results/gemma-qlora-preflight.json
\`\`\`

Once a reviewed source has been added to the manifest and its JSONL file is
available at the exact registered path, validate the training data without
loading Gemma:

\`\`\`bash
python -m gpit.gemma_qlora \
  --data data/sft/approved-conversations.jsonl \
  --manifest data/manifest.json \
  --config configs/gemma4-e4b-qlora.json \
  --benchmark eval/gemma_baseline_questions.jsonl \
  --dry-run
\`\`\`

Only after the dry-run report is reviewed should a training run be launched:

\`\`\`bash
python -m gpit.gemma_qlora \
  --data data/sft/approved-conversations.jsonl \
  --manifest data/manifest.json \
  --config configs/gemma4-e4b-qlora.json \
  --benchmark eval/gemma_baseline_questions.jsonl \
  --output-dir /content/drive/MyDrive/GPIT-Experiments/gemma4-e4b-qlora-adapter
\`\`\`

For a deliberately bounded engineering smoke run, \`--max-steps N\` is
available. It still performs real training and must not be mistaken for a
completed model adaptation or a quality result.

## Outputs and completion criteria

A successful run must contain:

- \`adapter_config.json\`
- \`adapter_model.safetensors\` or \`adapter_model.bin\`
- \`gpit_training_metadata.json\` with \`status: adapter_training_completed\`
  and \`adapter_verified: true\`
- \`trainer_state.json\`
- training and evaluation metric files

The metadata records the dataset and config SHA-256 hashes, split seed and
counts, base model ID, package versions, GPU, train metrics, and evaluation
metrics. A failed run writes a failure status and error summary where possible.
The presence of a started run or partial checkpoint is not proof of completion.

The adapter remains dependent on the Gemma base model. It is not a new
from-scratch GPIT model and is not equivalent to the base model unless a
separate held-out evaluation demonstrates that claim.

## Current repository status

This document and runner are engineering infrastructure only. They do not add
or approve a dataset, download weights, or start a training job. The manifest
currently has no approved \`conversational_sft\` source, so the preflight and
training runner are expected to stop before model loading.
