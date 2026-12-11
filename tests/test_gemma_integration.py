import json
import tempfile
import unittest
from pathlib import Path

from gpit.gemma_backend import (
    DEFAULT_MODEL_ID,
    build_chat_messages,
    build_generation_kwargs,
    parse_assistant_content,
)
from gpit.gemma_qlora import conversation_to_prompt_completion, load_config


class FakeGemmaTokenizer:
    def __init__(self, parsed):
        self.parsed = parsed
        self.calls = []

    def parse_response(self, response, prefix=None):
        self.calls.append((response, prefix))
        return self.parsed


class GemmaBackendHelpersTests(unittest.TestCase):
    def test_default_model_is_instruction_tuned_e4b(self):
        self.assertEqual(DEFAULT_MODEL_ID, "google/gemma-4-E4B-it")

    def test_build_chat_messages_preserves_system_history_and_prompt(self):
        messages = build_chat_messages(
            "system",
            "pertanyaan baru",
            [{"role": "user", "content": "sebelumnya"}, {"role": "assistant", "content": "jawaban"}],
        )
        self.assertEqual([item["role"] for item in messages], ["system", "user", "assistant", "user"])
        self.assertEqual(messages[-1]["content"], "pertanyaan baru")

    def test_invalid_history_is_rejected(self):
        with self.assertRaises(ValueError):
            build_chat_messages("system", "prompt", [{"role": "system", "content": "not allowed in history"}])
        with self.assertRaises(ValueError):
            build_chat_messages("system", "prompt", [{"role": "user", "content": " "}])

    def test_generation_options_handle_greedy_and_sampling(self):
        greedy = build_generation_kwargs(64, 0, 0.9, 40, eos_token_id=2)
        self.assertFalse(greedy["do_sample"])
        self.assertNotIn("temperature", greedy)
        eos_ids = [1, 106, 50]
        sampled = build_generation_kwargs(64, 0.7, 0.9, 40, eos_token_id=eos_ids)
        self.assertTrue(sampled["do_sample"])
        self.assertEqual(sampled["top_k"], 40)
        self.assertEqual(sampled["eos_token_id"], eos_ids)

    def test_generation_options_reject_invalid_values(self):
        with self.assertRaises(ValueError):
            build_generation_kwargs(0, 0.7, 0.9, 40)
        with self.assertRaises(ValueError):
            build_generation_kwargs(64, -0.1, 0.9, 40)
        with self.assertRaises(ValueError):
            build_generation_kwargs(64, 0.7, 0, 40)
        with self.assertRaises(ValueError):
            build_generation_kwargs(64, 0.7, 0.9, 40, eos_token_id=[1, "bad"])

    def test_parser_returns_only_user_facing_content_and_marks_thinking(self):
        tokenizer = FakeGemmaTokenizer({
            "role": "assistant",
            "thinking": "internal analysis",
            "content": "  Jawaban untuk pengguna.  ",
        })
        content, thinking_detected = parse_assistant_content(tokenizer, [10, 11], [1, 2, 3])
        self.assertEqual(content, "Jawaban untuk pengguna.")
        self.assertTrue(thinking_detected)
        self.assertEqual(tokenizer.calls, [([10, 11], [1, 2, 3])])

    def test_parser_does_not_fallback_to_unparsed_text(self):
        tokenizer = FakeGemmaTokenizer({"role": "assistant", "thinking": "internal only"})
        with self.assertRaises(RuntimeError):
            parse_assistant_content(tokenizer, [10, 11], [1, 2, 3])

    def test_parser_requires_supported_tokenizer_api(self):
        with self.assertRaises(RuntimeError):
            parse_assistant_content(object(), [10], [1])


class GemmaQloraHelpersTests(unittest.TestCase):
    def test_conversation_is_expanded_to_assistant_only_completions(self):
        conversation = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "pertanyaan satu"},
            {"role": "assistant", "content": "jawaban satu"},
            {"role": "user", "content": "pertanyaan dua"},
            {"role": "assistant", "content": "jawaban dua"},
        ]
        examples = conversation_to_prompt_completion(conversation)
        self.assertEqual(len(examples), 2)
        self.assertEqual(examples[0]["prompt"][-1]["content"], "pertanyaan satu")
        self.assertEqual(examples[0]["completion"][0]["content"], "jawaban satu")
        self.assertEqual(examples[1]["prompt"][-1]["content"], "pertanyaan dua")
        self.assertEqual(examples[1]["completion"][0]["content"], "jawaban dua")

    def test_config_loads_repository_qlora_settings(self):
        config = load_config("configs/gemma4-e4b-qlora.json")
        self.assertEqual(config["model_id"], DEFAULT_MODEL_ID)
        self.assertEqual(config["rank"], 16)
        self.assertEqual(len(config["target_modules"]), 7)

    def test_bad_config_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text(json.dumps({"model_id": "x"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(path)


if __name__ == "__main__":
    unittest.main()
