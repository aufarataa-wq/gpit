"""Small decoder-only Transformer used for GPIT language modeling."""
import torch
from torch import nn
from torch.nn import functional as F


class CausalSelfAttention(nn.Module):
    def __init__(self, dim, heads, dropout):
        super().__init__()
        if dim % heads:
            raise ValueError("n_embd must be divisible by n_head")
        self.heads, self.head_dim = heads, dim // heads
        self.qkv = nn.Linear(dim, 3 * dim)
        self.proj = nn.Linear(dim, dim)
        self.dropout = dropout

    def forward(self, x, past_key_value=None, use_cache=False):
        batch, length, channels = x.shape
        q, k, v = self.qkv(x).chunk(3, dim=-1)
        shape = (batch, length, self.heads, self.head_dim)
        q, k, v = (z.view(shape).transpose(1, 2) for z in (q, k, v))
        past_length = 0
        if past_key_value is not None:
            past_k, past_v = past_key_value
            past_length = past_k.size(-2)
            k = torch.cat((past_k, k), dim=-2)
            v = torch.cat((past_v, v), dim=-2)
        if past_length:
            q_positions = past_length + torch.arange(length, device=x.device)
            k_positions = torch.arange(k.size(-2), device=x.device)
            mask = k_positions.unsqueeze(0) <= q_positions.unsqueeze(1)
            y = F.scaled_dot_product_attention(
                q, k, v, attn_mask=mask, is_causal=False,
                dropout_p=self.dropout if self.training else 0.0,
            )
        else:
            y = F.scaled_dot_product_attention(
                q, k, v, is_causal=True,
                dropout_p=self.dropout if self.training else 0.0,
            )
        present = (k, v) if use_cache else None
        y = self.proj(y.transpose(1, 2).contiguous().view(batch, length, channels))
        return y, present


class Block(nn.Module):
    def __init__(self, dim, heads, dropout):
        super().__init__()
        self.ln1 = nn.LayerNorm(dim)
        self.ln2 = nn.LayerNorm(dim)
        self.attn = CausalSelfAttention(dim, heads, dropout)
        self.mlp = nn.Sequential(
            nn.Linear(dim, 4 * dim), nn.GELU(),
            nn.Linear(4 * dim, dim), nn.Dropout(dropout),
        )

    def forward(self, x, past_key_value=None, use_cache=False):
        attention, present = self.attn(self.ln1(x), past_key_value, use_cache)
        x = x + attention
        x = x + self.mlp(self.ln2(x))
        return x, present


class GPITConfig:
    def __init__(self, **kwargs):
        values = dict(vocab_size=4000, block_size=512, n_layer=6,
                      n_head=6, n_embd=384, dropout=0.1)
        values.update(kwargs)
        for key, value in values.items():
            setattr(self, key, value)
        if self.n_embd % self.n_head:
            raise ValueError("n_embd must be divisible by n_head")


class GPITModel(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.token_embedding = nn.Embedding(config.vocab_size, config.n_embd)
        self.position_embedding = nn.Embedding(config.block_size, config.n_embd)
        self.dropout = nn.Dropout(config.dropout)
        self.blocks = nn.ModuleList([
            Block(config.n_embd, config.n_head, config.dropout)
            for _ in range(config.n_layer)
        ])
        self.final_norm = nn.LayerNorm(config.n_embd)
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)
        self.lm_head.weight = self.token_embedding.weight
        self.apply(self._init_weights)

    @staticmethod
    def _init_weights(module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)

    def forward(self, input_ids, targets=None, past_key_values=None,
                use_cache=False, return_cache=False):
        _, length = input_ids.shape
        past_length = 0
        if past_key_values is not None:
            if len(past_key_values) != len(self.blocks):
                raise ValueError("past_key_values must contain one entry per layer")
            past_length = past_key_values[0][0].size(-2)
        if length + past_length > self.config.block_size:
            raise ValueError("sequence plus KV cache exceeds configured block_size")
        positions = torch.arange(past_length, past_length + length, device=input_ids.device)
        x = self.dropout(self.token_embedding(input_ids) + self.position_embedding(positions))
        presents = []
        for index, block in enumerate(self.blocks):
            past = None if past_key_values is None else past_key_values[index]
            x, present = block(x, past, use_cache)
            if use_cache:
                presents.append(present)
        logits = self.lm_head(self.final_norm(x))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)),
                                   targets.reshape(-1), ignore_index=-100)
        if return_cache:
            return logits, loss, tuple(presents) if use_cache else None
        return logits, loss

    @torch.no_grad()
    def generate(self, input_ids, max_new_tokens=160, temperature=0.8,
                 top_k=40, top_p=0.9, repetition_penalty=1.08,
                 eos_token_id=None, cancel_event=None, past_key_values=None,
                 cached_prefix_length=0, return_cache=False):
        if temperature <= 0:
            raise ValueError("temperature must be positive")
        if max_new_tokens < 0:
            raise ValueError("max_new_tokens must not be negative")
        self.eval()
        output = input_ids
        if past_key_values is not None:
            if not 0 < cached_prefix_length < input_ids.size(1):
                raise ValueError("cached_prefix_length must be within the input sequence")
            if past_key_values[0][0].size(-2) != cached_prefix_length:
                raise ValueError("cached prefix length does not match KV cache")
            current = input_ids[:, cached_prefix_length:]
            if cached_prefix_length + current.size(1) > self.config.block_size:
                current = input_ids[:, -self.config.block_size:]
                past_key_values = None
        else:
            current = output[:, -self.config.block_size:]
        for _ in range(max_new_tokens):
            if cancel_event is not None and cancel_event.is_set():
                break
            if past_key_values is not None and past_key_values[0][0].size(-2) + current.size(1) > self.config.block_size:
                current = output[:, -self.config.block_size:]
                past_key_values = None
            logits, _, past_key_values = self(
                current, past_key_values=past_key_values,
                use_cache=True, return_cache=True,
            )
            scores = logits[:, -1, :].clone()
            if repetition_penalty > 1:
                for row in range(scores.size(0)):
                    used = output[row].unique()
                    vals = scores[row, used]
                    scores[row, used] = torch.where(vals < 0, vals * repetition_penalty,
                                                    vals / repetition_penalty)
            scores = scores / temperature
            if top_k > 0:
                cutoff = torch.topk(scores, min(top_k, scores.size(-1)), dim=-1).values[:, -1, None]
                scores = scores.masked_fill(scores < cutoff, -float("inf"))
            if 0 < top_p < 1:
                sorted_scores, indices = torch.sort(scores, descending=True, dim=-1)
                cumulative = F.softmax(sorted_scores, dim=-1).cumsum(dim=-1)
                remove = cumulative > top_p
                remove[:, 1:] = remove[:, :-1].clone()
                remove[:, 0] = False
                scores = scores.scatter(1, indices, sorted_scores.masked_fill(remove, -float("inf")))
            probabilities = F.softmax(scores, dim=-1)
            if not torch.isfinite(probabilities).all():
                raise RuntimeError("Generation produced invalid sampling probabilities")
            next_token = torch.multinomial(probabilities, 1)
            output = torch.cat((output, next_token), dim=1)
            if eos_token_id is not None and torch.all(next_token == eos_token_id):
                break
            current = next_token
        if return_cache:
            return output, past_key_values
        return output
