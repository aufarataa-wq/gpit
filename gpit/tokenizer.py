"""Dependency-free UTF-8 byte tokenizer."""
PAD, BOS, EOS, UNK = 256, 257, 258, 259
VOCAB_SIZE = 260

class ByteTokenizer:
    vocab_size = VOCAB_SIZE
    def encode(self, text: str, add_bos: bool = False, add_eos: bool = False) -> list[int]:
        ids = list(text.encode("utf-8"))
        if add_bos: ids.insert(0, BOS)
        if add_eos: ids.append(EOS)
        return ids
    def decode(self, ids: list[int]) -> str:
        return bytes(token for token in ids if 0 <= token <= 255).decode("utf-8", errors="replace")
