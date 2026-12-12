import json
import tempfile
import unittest
from pathlib import Path

from gpit.gemma_qlora import (
    conversation_to_prompt_completion,
    find_heldout_prompt_leaks,
    split_conversations,
)


def conversation(topic, turns=2):
    messages = [{"role": "user", "content": f"Pertanyaan {topic}"}]
    for index in range(turns):
        messages.append({"role": "assistant", "content": f"Jawaban {topic} nomor {index}"})
        if index < turns - 1:
            messages.append({"role": "user", "content": f"Pertanyaan lanjutan {topic} nomor {index}"})
    return messages


class GemmaQloraSplitTests(unittest.TestCase):
    def test_split_is_deterministic_and_keeps_conversations_whole(self):
        rows = [conversation(f"topik-{index}", turns=3) for index in range(10)]
        train_a, eval_a = split_conversations(rows, eval_ratio=0.2, seed=17)
        train_b, eval_b = split_conversations(rows, eval_ratio=0.2, seed=17)
        self.assertEqual(train_a, train_b)
        self.assertEqual(eval_a, eval_b)
        train_topics = {row[0]["content"] for row in train_a}
        eval_topics = {row[0]["content"] for row in eval_a}
        self.assertFalse(train_topics & eval_topics)
        self.assertEqual(len(train_a) + len(eval_a), len(rows))
        self.assertEqual(len(eval_a), 2)

    def test_rejects_too_few_conversations_and_invalid_ratio(self):
        with self.assertRaises(ValueError):
            split_conversations([conversation("satu")])
        with self.assertRaises(ValueError):
            split_conversations([conversation("a"), conversation("b")], eval_ratio=1.0)

    def test_each_assistant_turn_retains_only_prior_context(self):
        row = conversation("multi", turns=2)
        examples = conversation_to_prompt_completion(row)
        self.assertEqual(len(examples), 2)
        self.assertEqual(examples[0]["prompt"][-1]["role"], "user")
        self.assertEqual(examples[1]["prompt"][-1]["role"], "user")
        self.assertEqual(examples[1]["completion"][0]["content"], "Jawaban multi nomor 1")

    def test_detects_exact_heldout_benchmark_prompt_leak(self):
        with tempfile.TemporaryDirectory() as folder:
            benchmark = Path(folder) / "benchmark.jsonl"
            benchmark.write_text(json.dumps({
                "id": "HOLD01", "prompt": "Apa perbedaan cuaca dan iklim?"
            }) + "\\n", encoding="utf-8")
            rows = [[
                {"role": "user", "content": "  APA PERBEDAAN cuaca dan iklim? "},
                {"role": "assistant", "content": "Penjelasan."},
            ], conversation("aman")]
            self.assertEqual(find_heldout_prompt_leaks(rows, benchmark), ["HOLD01"])

    def test_no_leak_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            benchmark = Path(folder) / "benchmark.jsonl"
            benchmark.write_text(json.dumps({
                "id": "HOLD02", "prompt": "Pertanyaan evaluasi terpisah"
            }) + "\\n", encoding="utf-8")
            self.assertEqual(find_heldout_prompt_leaks([conversation("data")], benchmark), [])


if __name__ == "__main__":
    unittest.main()
