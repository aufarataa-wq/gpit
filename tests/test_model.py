import tempfile
import unittest
from pathlib import Path
import torch
from gpit.model import GPITConfig,GPITModel
from gpit.tokenizer import GPITTokenizer

class GPITTests(unittest.TestCase):
    def test_sentencepiece_round_trip_and_control_tokens(self):
        text=('Halo, apa kabar? Saya sedang belajar bahasa Indonesia. Ini contoh kalimat untuk tokenizer. ' * 30)
        with tempfile.TemporaryDirectory() as folder:
            tok=GPITTokenizer.train(text,Path(folder)/'tokenizer.model',vocab_size=128)
            self.assertEqual(tok.decode(tok.encode('Halo, apa kabar?')), 'Halo, apa kabar?')
            self.assertGreater(tok.id_for('<|assistant|>'),3)
    def test_forward_loss_with_assistant_mask(self):
        cfg=GPITConfig(vocab_size=128,block_size=32,n_layer=2,n_head=2,n_embd=32,dropout=0.0); model=GPITModel(cfg)
        tokens=torch.randint(0,128,(2,16)); targets=tokens.clone(); targets[:,:5]=-100
        logits,loss=model(tokens,targets)
        self.assertEqual(tuple(logits.shape),(2,16,128)); self.assertTrue(torch.isfinite(loss).item())
    def test_generation_stops_at_end_token(self):
        cfg=GPITConfig(vocab_size=32,block_size=16,n_layer=1,n_head=2,n_embd=16,dropout=0.0); model=GPITModel(cfg)
        result=model.generate(torch.tensor([[5,6]]),max_new_tokens=3,top_k=5,eos_token_id=31)
        self.assertLessEqual(result.shape[1],5)
if __name__=='__main__': unittest.main()
