import unittest
import torch
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import ByteTokenizer

class GPITTests(unittest.TestCase):
    def test_utf8_round_trip(self):
        text='Halo, GPIT! Bahasa Indonesia.'
        self.assertEqual(ByteTokenizer().decode(ByteTokenizer().encode(text)),text)
    def test_forward_loss(self):
        cfg=GPITConfig(vocab_size=260,block_size=32,n_layer=2,n_head=2,n_embd=32,dropout=0.0); model=GPITModel(cfg)
        tokens=torch.randint(0,256,(2,16)); logits,loss=model(tokens,tokens)
        self.assertEqual(tuple(logits.shape),(2,16,260)); self.assertTrue(torch.isfinite(loss).item())
    def test_generation(self):
        cfg=GPITConfig(vocab_size=260,block_size=16,n_layer=1,n_head=2,n_embd=16,dropout=0.0); model=GPITModel(cfg)
        result=model.generate(torch.tensor([[65,66]]),max_new_tokens=3,top_k=5)
        self.assertEqual(tuple(result.shape),(1,5))
if __name__=='__main__': unittest.main()
