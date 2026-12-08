import json
import unittest
from pathlib import Path

class GeneralQuestionsBenchmarkTests(unittest.TestCase):
    def test_v2_benchmark_is_valid_and_broad(self):
        path = Path("benchmarks/general_questions_v2.jsonl")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertGreaterEqual(len(rows), 30)
        required = {
            "casual_conversation", "explanation", "follow_up_context",
            "practical_help", "reasoning_planning", "uncertainty_honesty",
            "writing_assistance", "ambiguity_clarification",
            "context_retention", "safe_response",
        }
        self.assertTrue(required.issubset({row["category"] for row in rows}))
        for row in rows:
            self.assertIn("messages", row)
            self.assertGreaterEqual(len(row["messages"]), 1)
            self.assertEqual(row["messages"][-1]["role"], "user")
            for message in row["messages"]:
                self.assertIn(message["role"], {"user", "assistant"})
                self.assertTrue(message["content"].strip())

    def test_benchmark_cases_are_unique(self):
        rows = [json.loads(line) for line in Path("benchmarks/general_questions_v2.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        final_prompts = [row["messages"][-1]["content"] for row in rows]
        self.assertEqual(len(final_prompts), len(set(final_prompts)))

if __name__ == "__main__":
    unittest.main()
