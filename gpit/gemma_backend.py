"""Gemma 4 inference adapter for GPIT.

The adapter keeps the legacy from-scratch GPIT model untouched. It uses the
official Gemma chat template and Hugging Face Transformers for request-local
generation. It does not retain KV tensors between requests.
"""
from __future__ import annotations

from typing import Any

DEFAULT_MODEL_ID = "google/gemma-4-E4B-it"
DEFAULT_SYSTEM_PROMPT = (
    "Kamu adalah GPIT, asisten AI berbahasa Indonesia. "
    "Jawab dengan jelas, relevan, dan jujur. Jika tidak tahu, akui ketidakpastian."
)


def build_chat_messages(system: str, prompt: str, history: list[dict[str, str]] | None = None):
    """Validate GPIT's existing prompt/history shape and return chat messages."""
    if not isinstance(system, str) or not system.strip():
        raise ValueError("system must be a non-empty string")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string")
    if history is None:
        history = []
    if not isinstance(history, list) or len(history) > 24:
        raise ValueError("history must be a list containing at most 24 messages")

    messages = [{"role": "system", "content": system.strip()}]
    for item in history:
        if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
            raise ValueError("history roles must be user or assistant")
        content = item.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("history message content must be non-empty text")
        messages.append({"role": item["role"], "content": content.strip()})
    messages.append({"role": "user", "content": prompt.strip()})
    return messages


def build_generation_kwargs(
    max_new_tokens: int,
    temperature: float,
    top_p: float,
    top_k: int,
    eos_token_id: int | list[int] | None = None,
    pad_token_id: int | None = None,
    repetition_penalty: float = 1.0,
):
    """Build validated Transformers generation options without importing torch."""
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int) or max_new_tokens < 1:
        raise ValueError("max_new_tokens must be a positive integer")
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)) or temperature < 0:
        raise ValueError("temperature must be a non-negative number")
    if not isinstance(top_p, (int, float)) or not 0 < top_p <= 1:
        raise ValueError("top_p must be in the interval (0, 1]")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 0:
        raise ValueError("top_k must be a non-negative integer")
    if isinstance(repetition_penalty, bool) or not isinstance(repetition_penalty, (int, float)) or repetition_penalty < 1.0:
        raise ValueError("repetition_penalty must be a number greater than or equal to 1.0")
    if eos_token_id is not None and not (
        isinstance(eos_token_id, int)
        and not isinstance(eos_token_id, bool)
        or (
            isinstance(eos_token_id, list)
            and all(isinstance(token_id, int) and not isinstance(token_id, bool) for token_id in eos_token_id)
        )
    ):
        raise ValueError("eos_token_id must be an integer, a list of integers, or None")

    kwargs: dict[str, Any] = {
        "max_new_tokens": max_new_tokens,
        "use_cache": True,
        "repetition_penalty": float(repetition_penalty),
    }
    if temperature == 0:
        kwargs["do_sample"] = False
    else:
        kwargs.update({
            "do_sample": True,
            "temperature": float(temperature),
            "top_p": float(top_p),
        })
        if top_k > 0:
            kwargs["top_k"] = top_k
    if eos_token_id is not None:
        kwargs["eos_token_id"] = eos_token_id
    if pad_token_id is not None:
        kwargs["pad_token_id"] = pad_token_id
    return kwargs


def parse_assistant_content(processor: Any, response_ids: Any, prompt_ids: Any) -> tuple[str, bool]:
    """Decode and parse Gemma 4's structured response using its processor API.

    Keep special tokens during decoding: Gemma's parser needs channel and
    turn-boundary markers to distinguish user-facing content from thinking.
    The full prompt input_ids are supplied as prefix, as in the official
    Gemma 4 examples. Never fall back to unparsed text.
    """
    decoder = getattr(processor, "decode", None)
    parser = getattr(processor, "parse_response", None)
    if not callable(decoder) or not callable(parser):
        raise RuntimeError(
            "This Transformers Gemma processor must expose decode and parse_response."
        )
    response_text = decoder(response_ids, skip_special_tokens=False)
    if not isinstance(response_text, str):
        raise RuntimeError("Gemma processor decode did not return text")
    parsed = parser(response_text, prefix=prompt_ids)
    if not isinstance(parsed, dict):
        raise RuntimeError("Gemma response parser returned an unexpected structure")
    content = parsed.get("content")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("Gemma response parser did not return non-empty text content")
    thinking = parsed.get("thinking")
    return content.strip(), isinstance(thinking, str) and bool(thinking.strip())


class GemmaBackend:
    """Load Gemma 4 IT and expose a GPIT-compatible /generate payload adapter."""

    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        revision: str | None = None,
        device_map: str = "auto",
        load_in_4bit: bool = True,
        max_input_tokens: int = 8192,
        max_new_tokens: int = 512,
        trust_remote_code: bool = False,
    ):
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("model_id must be a non-empty string")
        if max_input_tokens < 1 or max_new_tokens < 1:
            raise ValueError("token limits must be positive")

        try:
            import torch
            from transformers import AutoModelForMultimodalLM, AutoProcessor
        except ImportError as exc:
            raise RuntimeError(
                "Gemma dependencies are missing. Install requirements-gemma.txt."
            ) from exc

        model_kwargs: dict[str, Any] = {
            "device_map": device_map,
            "dtype": "auto",
            "low_cpu_mem_usage": True,
            "trust_remote_code": trust_remote_code,
        }
        if revision:
            model_kwargs["revision"] = revision

        if load_in_4bit:
            if not torch.cuda.is_available():
                raise RuntimeError("4-bit bitsandbytes loading requires a supported CUDA GPU")
            try:
                from transformers import BitsAndBytesConfig
            except ImportError as exc:
                raise RuntimeError("BitsAndBytesConfig is unavailable; upgrade Transformers.") from exc
            compute_dtype = (
                torch.bfloat16
                if hasattr(torch.cuda, "is_bf16_supported") and torch.cuda.is_bf16_supported()
                else torch.float16
            )
            model_kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=compute_dtype,
                bnb_4bit_quant_storage=compute_dtype,
            )

        self.torch = torch
        self.model_id = model_id
        self.max_input_tokens = max_input_tokens
        self.max_new_tokens = max_new_tokens
        self.processor = AutoProcessor.from_pretrained(model_id, revision=revision)
        self.model = AutoModelForMultimodalLM.from_pretrained(model_id, **model_kwargs)
        self.model.eval()
        self.device = str(self.model.get_input_embeddings().weight.device)

    def generate(
        self,
        prompt: str,
        history: list[dict[str, str]] | None = None,
        system: str = DEFAULT_SYSTEM_PROMPT,
        max_new_tokens: int = 128,
        temperature: float = 0.7,
        top_p: float = 0.9,
        top_k: int = 40,
        repetition_penalty: float = 1.0,
    ) -> dict[str, Any]:
        if max_new_tokens > self.max_new_tokens:
            raise ValueError(f"max_new_tokens cannot exceed {self.max_new_tokens}")
        messages = build_chat_messages(system, prompt, history)
        template_messages = [
            {
                "role": message["role"],
                "content": [{"type": "text", "text": message["content"]}],
            }
            for message in messages
        ]
        # Follow Gemma 4's documented processor path so its multimodal and
        # chat-template metadata remain attached to the encoded inputs.
        inputs = self.processor.apply_chat_template(
            template_messages,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
            add_generation_prompt=True,
            enable_thinking=False,
        )
        input_ids = inputs["input_ids"]
        input_tokens = int(input_ids.shape[-1])
        if input_tokens > self.max_input_tokens:
            raise ValueError(
                f"input has {input_tokens} tokens; configured limit is {self.max_input_tokens}"
            )
        input_device = self.model.get_input_embeddings().weight.device
        inputs = inputs.to(input_device)
        tokenizer = self.processor.tokenizer
        # Gemma 4's published generation_config includes all end-of-message
        # IDs (<eos>, <turn|>, and <|tool_response|>), not only eos_token_id.
        model_eos_ids = getattr(self.model.generation_config, "eos_token_id", None)
        if model_eos_ids is None:
            model_eos_ids = tokenizer.eos_token_id
        generation_kwargs = build_generation_kwargs(
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            eos_token_id=model_eos_ids,
            pad_token_id=tokenizer.pad_token_id,
            repetition_penalty=repetition_penalty,
        )
        with self.torch.inference_mode():
            output_ids = self.model.generate(**inputs, **generation_kwargs)
        answer_ids = output_ids[0, input_tokens:]
        answer, thinking_detected = parse_assistant_content(
            self.processor,
            answer_ids,
            inputs["input_ids"],
        )
        eos_ids = model_eos_ids
        if isinstance(eos_ids, int):
            eos_ids = [eos_ids]
        elif eos_ids is None:
            eos_ids = []
        else:
            eos_ids = list(eos_ids)
        # Generation stops on the first configured EOS ID; checking the final
        # token avoids misclassifying a sequence containing an earlier marker.
        ended_with_eos = bool(answer_ids.numel()) and int(answer_ids[-1].item()) in eos_ids
        output_tokens = int(answer_ids.shape[-1])
        finish_reason = "eos" if ended_with_eos else (
            "max_new_tokens" if output_tokens >= max_new_tokens else "stopped_other"
        )
        return {
            "answer": answer,
            "thinking_detected": thinking_detected,
            "model_id": self.model_id,
            "device": self.device,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "finish_reason": finish_reason,
            "hit_max_new_tokens": finish_reason == "max_new_tokens",
            "kv_cache_reused": False,
            "cache_note": "Transformers manages request-local KV cache; no cross-request cache is retained.",
        }

    def generate_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Adapt the existing GPIT /generate JSON shape to the Gemma backend."""
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        request_id = str(payload.get("request_id") or "")
        if not request_id or len(request_id) > 128:
            raise ValueError("request_id is required and must be at most 128 characters")
        prompt = payload.get("prompt")
        history = payload.get("history", [])
        system = payload.get("system", DEFAULT_SYSTEM_PROMPT)
        result = self.generate(
            prompt=prompt,
            history=history,
            system=system,
            max_new_tokens=int(payload.get("max_new_tokens", 128)),
            temperature=float(payload.get("temperature", 0.7)),
            top_p=float(payload.get("top_p", 0.9)),
            top_k=int(payload.get("top_k", 40)),
        )
        return {
            "request_id": request_id,
            "answer": result["answer"],
            "cancelled": False,
            "input_tokens": result["input_tokens"],
            "output_tokens": result["output_tokens"],
            "kv_cache_reused": False,
            "device": result["device"],
            "model_id": result["model_id"],
            "cache_note": result["cache_note"],
        }
