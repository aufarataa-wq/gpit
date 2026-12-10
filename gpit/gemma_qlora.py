"""Fail-closed QLoRA SFT entry point for the GPIT Gemma 4 adapter.

Training is blocked unless gpit.data.load_conversations confirms that the exact
JSONL path is approved in the manifest for conversational_sft use.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from gpit.data import load_conversations
from gpit.gemma_backend import DEFAULT_MODEL_ID


def conversation_to_prompt_completion(conversation: list[dict[str, str]]):
    """Expand one multi-turn conversation into assistant-turn SFT examples."""
    if not isinstance(conversation, list) or len(conversation) < 2:
        raise ValueError("conversation must contain at least two messages")
    prefix: list[dict[str, str]] = []
    examples = []
    for message in conversation:
        if not isinstance(message, dict) or message.get("role") not in ("system", "user", "assistant"):
            raise ValueError("conversation contains an invalid message")
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("conversation contains empty message content")
        if message["role"] == "assistant":
            if not any(item["role"] == "user" for item in prefix):
                raise ValueError("assistant completion must have a preceding user turn")
            examples.append({
                "prompt": [dict(item) for item in prefix],
                "completion": [{"role": "assistant", "content": content.strip()}],
            })
        prefix.append({"role": message["role"], "content": content.strip()})
    if not examples:
        raise ValueError("conversation has no assistant completion")
    return examples


def load_config(path: str | Path) -> dict:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    required = ("model_id", "max_length", "rank", "alpha", "target_modules", "training")
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError("QLoRA config missing: " + ", ".join(missing))
    if not isinstance(config["target_modules"], list) or not config["target_modules"]:
        raise ValueError("target_modules must be a non-empty list")
    if int(config["max_length"]) < 128 or int(config["rank"]) < 1 or int(config["alpha"]) < 1:
        raise ValueError("max_length, rank, and alpha must be positive and valid")
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/gemma4-e4b-qlora.json")
    parser.add_argument("--data", required=True, help="Approved multi-turn conversation JSONL")
    parser.add_argument("--manifest", default="data/manifest.json")
    parser.add_argument("--output-dir", default="checkpoints/gemma4-e4b-gpit-adapter")
    parser.add_argument("--epochs", type=float)
    parser.add_argument("--max-samples", type=int)
    parser.add_argument("--dry-run", action="store_true", help="Validate approval and dataset shape without loading a model")
    args = parser.parse_args()

    config = load_config(args.config)
    # This call enforces exact-path manifest registration, qualified-adult review,
    # approved=true, and explicit model_training scope before any model is loaded.
    conversations = load_conversations(args.data, args.manifest)
    examples = [
        example
        for conversation in conversations
        for example in conversation_to_prompt_completion(conversation)
    ]
    if args.max_samples is not None:
        if args.max_samples < 2:
            parser.error("--max-samples must be at least 2")
        examples = examples[:args.max_samples]
    if len(examples) < 2:
        raise ValueError("At least two assistant-turn examples are required for train/eval split")

    report = {
        "status": "dataset_approval_and_format_validated",
        "model_id": config.get("model_id", DEFAULT_MODEL_ID),
        "source_conversations": len(conversations),
        "assistant_turn_examples": len(examples),
        "max_sequence_length": int(config["max_length"]),
        "training_started": False,
        "output_dir": args.output_dir,
    }
    if args.dry_run:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoProcessor, BitsAndBytesConfig
    from trl import SFTConfig, SFTTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("QLoRA training requires a CUDA GPU; no training was started.")
    bf16 = bool(torch.cuda.is_bf16_supported()) if hasattr(torch.cuda, "is_bf16_supported") else False
    compute_dtype = torch.bfloat16 if bf16 else torch.float16

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=compute_dtype,
        bnb_4bit_quant_storage=compute_dtype,
    )
    peft_config = LoraConfig(
        r=int(config["rank"]),
        lora_alpha=int(config["alpha"]),
        lora_dropout=float(config.get("dropout", 0.0)),
        bias="none",
        target_modules=config["target_modules"],
        exclude_modules=config.get(
            "exclude_modules", r"model\.(vision_tower|audio_tower)\..*"
        ),
        task_type="CAUSAL_LM",
    )

    dataset = Dataset.from_list(examples).train_test_split(test_size=0.1, seed=42)
    training = config["training"]
    epochs = args.epochs if args.epochs is not None else float(training["epochs"])
    training_args = SFTConfig(
        output_dir=args.output_dir,
        max_length=int(config["max_length"]),
        num_train_epochs=epochs,
        per_device_train_batch_size=int(training["per_device_train_batch_size"]),
        per_device_eval_batch_size=int(training["per_device_eval_batch_size"]),
        gradient_accumulation_steps=int(training["gradient_accumulation_steps"]),
        optim=training["optimizer"],
        logging_steps=int(training["logging_steps"]),
        save_strategy="epoch",
        eval_strategy="epoch",
        learning_rate=float(training["learning_rate"]),
        weight_decay=float(training["weight_decay"]),
        warmup_ratio=float(training["warmup_ratio"]),
        lr_scheduler_type=training["lr_scheduler_type"],
        max_grad_norm=float(training["max_grad_norm"]),
        bf16=bf16,
        fp16=not bf16,
        gradient_checkpointing=True,
        model_init_kwargs={"dtype": compute_dtype},
        push_to_hub=False,
        report_to="none",
    )
    model_id = config.get("model_id", DEFAULT_MODEL_ID)
    processor = AutoProcessor.from_pretrained(model_id)
    trainer = SFTTrainer(
        model=model_id,
        args=training_args,
        train_dataset=dataset["train"],
        eval_dataset=dataset["test"],
        processing_class=processor.tokenizer,
        quantization_config=quantization_config,
        peft_config=peft_config,
    )
    trainer.train()
    trainer.save_model(args.output_dir)
    processor.save_pretrained(args.output_dir)
    metadata = {
        **report,
        "status": "adapter_training_completed",
        "training_started": True,
        "epochs": epochs,
        "base_model_id": model_id,
        "adapter_type": "QLoRA",
        "rank": int(config["rank"]),
        "alpha": int(config["alpha"]),
        "dataset_path": str(Path(args.data)),
        "dataset_manifest": str(Path(args.manifest)),
    }
    Path(args.output_dir, "gpit_training_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
