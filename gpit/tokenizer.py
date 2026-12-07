"""SentencePiece tokenizer with dedicated conversation control tokens."""
from pathlib import Path
import tempfile
import sentencepiece as spm

SPECIAL_TOKENS = ["<|system|>", "<|user|>", "<|assistant|>", "<|end|>"]
PAD, UNK, BOS, EOS = 0, 1, 2, 3

class GPITTokenizer:
    def __init__(self, model_path):
        self.model_path = str(model_path)
        self.processor = spm.SentencePieceProcessor(model_file=self.model_path)
        self.special_ids = {token: self.processor.piece_to_id(token) for token in SPECIAL_TOKENS}
        missing = [token for token, idx in self.special_ids.items() if idx < 0 or self.processor.id_to_piece(idx) != token]
        if missing: raise ValueError(f"Tokenizer is missing required control tokens: {missing}")
        self.vocab_size = self.processor.get_piece_size()
        self.pad_id, self.unk_id, self.bos_id, self.eos_id = PAD, UNK, BOS, EOS
    def id_for(self, token):
        if token not in self.special_ids: raise KeyError(f"Unknown GPIT control token: {token}")
        return self.special_ids[token]
    def encode(self, text, add_bos=False, add_eos=False):
        ids = self.processor.encode(text, out_type=int)
        if add_bos: ids.insert(0, self.bos_id)
        if add_eos: ids.append(self.eos_id)
        return ids
    def decode(self, ids):
        return self.processor.decode([int(i) for i in ids if 0 <= int(i) < self.vocab_size and int(i) not in (self.pad_id, self.bos_id, self.eos_id)])
    @classmethod
    def train(cls, text, model_path, vocab_size=4000):
        target = Path(model_path); target.parent.mkdir(parents=True, exist_ok=True)
        if not text.strip(): raise ValueError("Cannot train tokenizer on empty text")
        with tempfile.TemporaryDirectory() as folder:
            corpus = Path(folder) / "corpus.txt"
            corpus.write_text(text, encoding="utf-8")
            prefix = str(Path(folder) / "gpit")
            spm.SentencePieceTrainer.train(input=str(corpus), model_prefix=prefix, vocab_size=vocab_size,
                model_type="bpe", character_coverage=0.9999, pad_id=PAD, unk_id=UNK,
                bos_id=BOS, eos_id=EOS, user_defined_symbols=SPECIAL_TOKENS,
                hard_vocab_limit=False, shuffle_input_sentence=False, num_threads=2)
            Path(prefix + ".model").replace(target)
        return cls(target)
