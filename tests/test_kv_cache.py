import unittest
import torch

from gpit.model import GPITConfig, GPITModel


class GPITKVCacheTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(7)
        self.model = GPITModel(GPITConfig(
            vocab_size=48, block_size=16, n_layer=2, n_head=2,
            n_embd=16, dropout=0.0,
        )).eval()

    def test_cached_token_logits_match_full_prefix(self):
        tokens = torch.tensor([[5, 7, 9, 11]])
        with torch.inference_mode():
            full_logits, _ = self.model(tokens)
            cache = None
            incremental = []
            for index in range(tokens.size(1)):
                logits, _, cache = self.model(
                    tokens[:, index:index + 1],
                    past_key_values=cache,
                    use_cache=True,
                    return_cache=True,
                )
                incremental.append(logits)
        joined = torch.cat(incremental, dim=1)
        self.assertTrue(torch.allclose(full_logits, joined, atol=1e-5, rtol=1e-5))
        self.assertEqual(len(cache), 2)
        self.assertEqual(cache[0][0].shape[-2], tokens.size(1))

    def test_cache_rejects_context_overflow(self):
        tokens = torch.tensor([[1] * 16])
        _, _, cache = self.model(tokens, use_cache=True, return_cache=True)
        with self.assertRaises(ValueError):
            self.model(torch.tensor([[2]]), past_key_values=cache, use_cache=True)

    def test_generate_uses_cache_and_respects_output_limit(self):
        tokens = torch.tensor([[5, 7, 9]])
        result = self.model.generate(tokens, max_new_tokens=3, top_k=5)
        self.assertEqual(result.shape[1], 6)

    def test_generate_can_be_cancelled_before_first_token(self):
        import threading
        event = threading.Event()
        event.set()
        tokens = torch.tensor([[5, 7]])
        result = self.model.generate(tokens, max_new_tokens=5, cancel_event=event)
        self.assertEqual(result.shape[1], tokens.shape[1])


if __name__ == "__main__":
    unittest.main()
