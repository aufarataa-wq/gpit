"""Fail-closed QLoRA SFT entry point for the GPIT Gemma 4 adapter.

All turns from a source conversation stay in one split. Held-out benchmark
prompts are checked before model loading. Training requires an explicitly
approved conversational_sft source in the manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import random
import re
from pathlib import Path

from gpit.data import load_conversations
from gpit.gemma_backend import DEFAULT_MODEL_ID


def conversation_to_prompt_completion(conversation: list[dict[str, str]]):
    """Expand one conversation into TRL conversational prompt/completion rows."""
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
        normalized = {"role": message["role"], "content": content.strip()}
        if normalized["role"] == "assistant":
            if not any(item["role"] == "user" for item in prefix):
                raise ValueError("assistant completion must have a preceding user turn")
            examples.append({
                "prompt": [dict(item) for item in prefix],
                "completion": [normalized],
            })
        prefix.append(normalized)
    if not examples:
        raise ValueError("conversation has no assistant completion")
    return examples


def split_conversations(conversations, eval_ratio=0.1, seed=42):
    """Split whole conversations deterministically, never individual turns."""
    if not 0.0 < float(eval_ratio) < 1.0:
        raise ValueError("eval_ratio must be strictly between 0 and 1")
    if len(conversations) < 2:
        raise ValueError("At least two distinct conversations are required for train/eval split")
    indices = list(range(len(conversations)))
    random.Random(int(seed)).shuffle(indices)
    eval_count = min(len(indices) - 1, max(1, round(len(indices) * float(eval_ratio))))
    eval_indices = set(indices[:eval_count])
    train = [item for index, item in enumerate(conversations) if index not in eval_indices]
    evaluation = [item for index, item in enumerate(conversations) if index in eval_indices]
    return train, evaluation


def _normalize_text(value):
    return re.sub(r"\s+", " ", value.casefold()).strip()


def find_heldout_prompt_leaks(conversations, benchmark_path):
    """Return benchmark IDs whose exact normalized prompts occur in SFT messages."""
    benchmark = Path(benchmark_path)
    if not benchmark.is_file():
        raise FileNotFoundError(f"Held-out benchmark file not found: {benchmark}")
    prompts = {}
    for line_number, line in enumerate(benchmark.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid benchmark JSON at line {line_number}") from exc
        if not isinstance(row, dict) or not isinstance(row.get("prompt"), str) or not row["prompt"].strip():
            raise ValueError(f"Benchmark line {line_number} must contain a non-empty prompt")
        prompts[str(row.get("id", line_number))] = _normalize_text(row["prompt"])
    corpus_text = {
        _normalize_text(message["content"])
        for conversation in conversations
        for message in conversation
        if isinstance(message, dict) and isinstance(message.get("content"), str)
    }
    return sorted(
        benchmark_id for benchmark_id, prompt in prompts.items()
        if prompt in corpus_text
    )


def load_config(path: str | Path) -> dict:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    required = ("model_id", "max_length", "rank", "alpha", "target_modules", "training")
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError("QLoRA config missing: " + ", ".join(missing))
    if not isinstance(config["model_id"], str) or not config["model_id"].strip():
        raise ValueError("model_id must be a non-empty string")
    if not isinstance(config["target_modules"], list) or not config["target_modules"]:
        raise ValueError("target_modules must be a non-empty list")
    if any(not isinstance(name, str) or not name.strip() for name in config["target_modules"]):
        raise ValueError("target_modules entries must be non-empty strings")
    if int(config["max_length"]) < 128 or int(config["rank"]) < 1 or int(config["alpha"]) < 1:
        raise ValueError("max_length, rank, and alpha must be positive and valid")
    training = config["training"]
    required_training = (
        "epochs", "per_device_train_batch_size", "per_device_eval_batch_size",
        "gradient_accumulation_steps", "optimizer", "logging_steps", "learning_rate",
        "weight_decay", "warmup_ratio", "lr_scheduler_type", "max_grad_norm",
    )
    missing_training = [key for key in required_training if key not in training]
    if missing_training:
        raise ValueError("QLoRA training config missing: " + ", ".join(missing_training))
    if float(training["epochs"]) <= 0 or float(training["learning_rate"]) <= 0:
        raise ValueError("epochs and learning_rate must be positive")
    for key in ("per_device_train_batch_size", "per_device_eval_batch_size",
                "gradient_accumulation_steps", "logging_steps"):
        if int(training[key]) < 1:
            raise ValueError(f"{key} must be at least 1")
    if not 0 <= float(training["warmup_ratio"]) < 1:
        raise ValueError("warmup_ratio must be in [0, 1)")
    return config


def _package_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/gemma4-e4b-qlora.json")
    parser.add_argument("--data", required=True, help="Approved multi-turn conversation JSONL")
    parser.add_argument("--manifest", default="data/manifest.json")
    parser.add_argument("--benchmark", default="eval/gemma_baseline_questions.jsonl")
    parser.add_argument("--eval-ratio", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", default="checkpoints/gemma4-e4b-gpit-adapter")
    parser.add_argument("--epochs", type=float)
    parser.add_argument("--max-samples", type=int)
    parser.add_argument("--max-steps", type=int, help="Optional bounded smoke run; overrides epoch length.")
    parser.add_argument("--dry-run", action="store_true", help="Validate approvals and data without loading a model")
    args = parser.parse_args()

    config = load_config(args.config)
    if args.max_samples is not None and args.max_samples < 1:
        parser.error("--max-samples must be at least 1")
    if args.max_steps is not None and args.max_steps < 1:
        parser.error("--max-steps must be at least 1")

    # Enforces exact-path manifest registration, qualified-adult review,
    # approved=true, and explicit model_training scope before model loading.
    conversations = load_conversations(args.data, args.manifest)
    leaks = find_heldout_prompt_leaks(conversations, args.benchmark)
    if leaks:
        raise ValueError(
            "SFT data contains held-out Gemma baseline prompts: "
            + ", ".join(leaks)
            + ". Remove these records from training data; do not alter the benchmark."
        )
    train_conversations, eval_conversations = split_conversations(
        conversations, eval_ratio=args.eval_ratio, seed=args.seed
    )
    train_examples = [
        example for conversation in train_conversations
        for example in conversation_to_prompt_completion(conversation)
    ]
    eval_examples = [
        example for conversation in eval_conversations
        for example in conversation_to_prompt_completion(conversation)
    ]
    if args.max_samples is not None:
        train_examples = train_examples[:args.max_samples]
    if not train_examples or not eval_examples:
        raise ValueError("Both train and evaluation splits must contain assistant-turn examples")

    data_path = Path(args.data)
    config_path = Path(args.config)
    report = {
        "status": "dataset_approval_split_and_format_validated",
        "model_id": config["model_id"],
        "source_conversations": len(conversations),
        "train_conversations": len(train_conversations),
        "evaluation_conversations": len(eval_conversations),
        "train_assistant_turn_examples": len(train_examples),
        "evaluation_assistant_turn_examples": len(eval_examples),
        "heldout_prompt_leaks": [],
        "split_strategy": "conversation_level_deterministic",
        "split_seed": args.seed,
        "evaluation_ratio": args.eval_ratio,
        "max_sequence_length": int(config["max_length"]),
        "dataset_sha256": hashlib.sha256(data_path.read_bytes()).hexdigest(),
        "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        "training_started": False,
        "output_dir": args.output_dir,
    }
    if args.dry_run:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoModelForMultimodalLM, AutoProcessor, BitsAndBytesConfig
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
        exclude_modules=config.get("exclude_modules", r"model\.(vision_tower|audio_tower)\..*"),
        task_type="CAUSAL_LM",
    )

    training = config["training"]
    epochs = args.epochs if args.epochs is not None else float(training["epochs"])
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    processor = AutoProcessor.from_pretrained(config["model_id"])
    tokenizer = getattr(processor, "tokenizer", None)
    if tokenizer is None or not getattr(tokenizer, "chat_template", None):
        raise RuntimeError("Gemma processor tokenizer must provide a chat_template for conversational SFT.")

    model = AutoModelForMultimodalLM.from_pretrained(
        config["model_id"],
        dtype=compute_dtype,
        device_map="auto",
        quantization_config=quantization_config,
    )
    if hasattr(model, "config") and hasattr(model.config, "use_cache"):
        model.config.use_cache = False

    training_args = SFTConfig(
        output_dir=str(output_dir),
        max_length=int(config["max_length"]),
        num_train_epochs=epochs,
        max_steps=args.max_steps if args.max_steps is not None else -1,
        per_device_train_batch_size=int(training["per_device_train_batch_size"]),
        per_device_eval_batch_size=int(training["per_device_eval_batch_size"]),
        gradient_accumulation_steps=int(training["gradient_accumulation_steps"]),
        optim=training["optimizer"],
        logging_steps=int(training["logging_steps"]),
        logging_strategy="steps",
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
        completion_only_loss=True,
        push_to_hub=False,
        report_to="none",
    )

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=Dataset.from_list(train_examples),
        eval_dataset=Dataset.from_list(eval_examples),
        processing_class=tokenizer,
        peft_config=peft_config,
    )
    report.update({
        "status": "training_started",
        "training_started": True,
        "epochs": epochs,
        "max_steps": args.max_steps,
        "base_model_id": config["model_id"],
        "adapter_type": "QLoRA",
        "rank": int(config["rank"]),
        "alpha": int(config["alpha"]),
        "dataset_path": str(data_path),
        "dataset_manifest": str(Path(args.manifest)),
        "gpu": torch.cuda.get_device_name(0),
        "gpu_count": torch.cuda.device_count(),
        "bf16": bf16,
        "package_versions": {
            name: _package_version(name)
            for name in ("torch", "transformers", "trl", "peft", "bitsandbytes", "datasets")
        },
    })
    (output_dir / "gpit_training_metadata.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    try:
        train_result = trainer.train()
        eval_metrics = trainer.evaluate()
        trainer.save_model(str(output_dir))
        processor.save_pretrained(str(output_dir))
        trainer.state.save_to_json(str(output_dir / "trainer_state.json"))
        adapter_files = [
            path.name for path in output_dir.iterdir()
            if path.name in ("adapter_config.json", "adapter_model.safetensors", "adapter_model.bin")
        ]
        if "adapter_config.json" not in adapter_files or not any(
            name in adapter_files for name in ("adapter_model.safetensors", "adapter_model.bin")
        ):
            raise RuntimeError("Training returned without a verifiable PEFT adapter artifact.")
        report.update({
            "status": "adapter_training_completed",
            "train_metrics": train_result.metrics,
            "evaluation_metrics": eval_metrics,
            "adapter_files": sorted(adapter_files),
            "adapter_verified": True,
        })
        trainer.log_metrics("train", train_result.metrics)
        trainer.save_metrics("train", train_result.metrics)
        trainer.log_metrics("eval", eval_metrics)
        trainer.save_metrics("eval", eval_metrics)
    except Exception as exc:
        report.update({
            "status": "adapter_training_failed",
            "failure_type": type(exc).__name__,
            "failure_message": str(exc)[:2000],
            "adapter_verified": False,
        })
        raise
    finally:
        (output_dir / "gpit_training_metadata.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
