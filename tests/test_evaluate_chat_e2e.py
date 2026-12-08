import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch

from gpit.evaluate_chat import main
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import GPITTokenizer


class EvaluatorSmokeTest(unittest.TestCase):
    def test_checkpoint_runs_end_to_end_and_writes_reproducible_report(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            tokenizer_path = root / "tokenizer.model"
            tokenizer = GPITTokenizer.train(
                "Bahasa Indonesia untuk percakapan sederhana. " * 30,
                tokenizer_path,
                vocab_size=128,
            )
            config = GPITConfig(
                vocab_size=tokenizer.vocab_size,
                block_size=64,
                n_layer=1,
                n_head=2,
                n_embd=16,
                dropout=0.0,
            )
            model = GPITModel(config)
            checkpoint = root / "tiny-checkpoint.pt"
            torch.save({
                "model": model.state_dict(),
                "config": vars(config),
                "tokenizer_path": str(tokenizer_path),
                "step": 7,
            }, checkpoint)
            prompts = root / "prompts.jsonl"
            prompts.write_text(json.dumps({
                "category": "smoke_test",
                "messages": [{"role": "user", "content": "Apa kabar?"}],
            }, ensure_ascii=False) + "\n", encoding="utf-8")
            output = root / "output"
            with patch("sys.argv", [
                "evaluate_chat",
                "--checkpoint", str(checkpoint),
                "--prompts", str(prompts),
                "--output-dir", str(output),
                "--max-new-tokens", "1",
            ]):
                main()

            report = json.loads((output / "report.json").read_text(encoding="utf-8"))
            rows = [json.loads(line) for line in (output / "results.jsonl").read_text(encoding="utf-8").splitlines()]
            template = [json.loads(line) for line in (output / "human_scores_template.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(report["status"], "generated_outputs_pending_human_review")
            self.assertEqual(report["case_count"], 1)
            self.assertEqual(report["checkpoint"]["step"], 7)
            self.assertEqual(len(report["checkpoint"]["sha256"]), 64)
            self.assertEqual(rows[0]["case_id"], "case-001")
            self.assertEqual(template[0]["case_id"], "case-001")


if __name__ == "__main__":
    unittest.main()
