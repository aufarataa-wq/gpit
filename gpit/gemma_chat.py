"""Run one local baseline prompt against the configured Gemma 4 IT model."""
from __future__ import annotations

import argparse
import json

from gpit.gemma_backend import DEFAULT_MODEL_ID, GemmaBackend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--system", default=None)
    parser.add_argument("--config", default="configs/gemma4-e4b-it.json")
    parser.add_argument("--no-4bit", action="store_true")
    parser.add_argument("--max-new-tokens", type=int, default=128)
    args = parser.parse_args()

    with open(args.config, encoding="utf-8") as stream:
        config = json.load(stream)
    backend = GemmaBackend(
        model_id=config.get("model_id", DEFAULT_MODEL_ID),
        revision=config.get("revision"),
        device_map=config.get("device_map", "auto"),
        load_in_4bit=bool(config.get("load_in_4bit", True)) and not args.no_4bit,
        max_input_tokens=int(config.get("max_input_tokens", 8192)),
        max_new_tokens=int(config.get("max_new_tokens", 512)),
        trust_remote_code=bool(config.get("trust_remote_code", False)),
    )
    result = backend.generate(
        prompt=args.prompt,
        system=args.system or config.get(
            "system_prompt",
            "Kamu adalah GPIT, asisten AI berbahasa Indonesia. Jawab jelas dan jujur.",
        ),
        max_new_tokens=args.max_new_tokens,
        temperature=float(config.get("generation", {}).get("temperature", 0.7)),
        top_p=float(config.get("generation", {}).get("top_p", 0.9)),
        top_k=int(config.get("generation", {}).get("top_k", 40)),
    )
    print(result["answer"])
    print(json.dumps(
        {key: value for key, value in result.items() if key != "answer"},
        ensure_ascii=False,
        indent=2,
    ))


if __name__ == "__main__":
    main()
