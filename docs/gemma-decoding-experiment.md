# Gemma decoding experiment

This experiment isolates repetition control from model training. It keeps the same
Gemma 4 checkpoint, 20 Indonesian evaluation prompts, greedy decoding
(temperature=0), system prompt, and token budget. The only decoding change from
the original baseline is `repetition_penalty=1.05`.

Run in Colab from the repository root:

```bash
PYTHONPATH=/content/gpit python scripts/run_gemma_baseline.py \
  --max-new-tokens 512 \
  --repetition-penalty 1.05 \
  --output results/gemma-baseline-512-repetition-1.05.jsonl
```

Each JSONL row records `finish_reason`:
- `eos`: an EOS token was observed in generated tokens.
- `max_new_tokens`: output reached the configured token budget without EOS.
- `stopped_other`: generation stopped before the budget without a detected EOS.

The original 192-token and 512-token baseline files are not overwritten.
This is inference only; no fine-tuning or dataset training is performed.
A repetition penalty can reduce loops but may alter wording, so compare answer
quality as well as stop reasons before selecting it as a default.
