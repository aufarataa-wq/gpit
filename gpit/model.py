"""Small decoder-only Transformer used for GPIT language modeling."""
import torch
from torch import nn
from torch.nn import functional as F

class CausalSelfAttention(nn.Module):
    def __init__(self, dim, heads, dropout):
        super().__init__()
        if dim % heads: raise ValueError("n_embd must be divisible by n_head")
        self.heads, self.head_dim = heads, dim // heads
        self.qkv = nn.Linear(dim, 3 * dim); self.proj = nn.Linear(dim, dim); self.dropout = dropout
    def forward(self, x):
        b, t, c = x.shape; q, k, v = self.qkv(x).chunk(3, dim=-1)
        shape = (b, t, self.heads, self.head_dim)
        q, k, v = (z.view(shape).transpose(1, 2) for z in (q, k, v))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True, dropout_p=self.dropout if self.training else 0.0)
        return self.proj(y.transpose(1, 2).contiguous().view(b, t, c))

class Block(nn.Module):
    def __init__(self, dim, heads, dropout):
        super().__init__(); self.ln1=nn.LayerNorm(dim); self.ln2=nn.LayerNorm(dim)
        self.attn=CausalSelfAttention(dim,heads,dropout)
        self.mlp=nn.Sequential(nn.Linear(dim,4*dim),nn.GELU(),nn.Linear(4*dim,dim),nn.Dropout(dropout))
    def forward(self,x):
        x=x+self.attn(self.ln1(x)); return x+self.mlp(self.ln2(x))

class GPITConfig:
    def __init__(self, **kwargs):
        values=dict(vocab_size=4000,block_size=512,n_layer=6,n_head=6,n_embd=384,dropout=0.1); values.update(kwargs)
        for key,value in values.items(): setattr(self,key,value)
        if self.n_embd % self.n_head: raise ValueError("n_embd must be divisible by n_head")

class GPITModel(nn.Module):
    def __init__(self,config):
        super().__init__(); self.config=config
        self.token_embedding=nn.Embedding(config.vocab_size,config.n_embd); self.position_embedding=nn.Embedding(config.block_size,config.n_embd)
        self.dropout=nn.Dropout(config.dropout); self.blocks=nn.Sequential(*[Block(config.n_embd,config.n_head,config.dropout) for _ in range(config.n_layer)])
        self.final_norm=nn.LayerNorm(config.n_embd); self.lm_head=nn.Linear(config.n_embd,config.vocab_size,bias=False); self.lm_head.weight=self.token_embedding.weight
        self.apply(self._init_weights)
    @staticmethod
    def _init_weights(module):
        if isinstance(module,(nn.Linear,nn.Embedding)):
            nn.init.normal_(module.weight,mean=0.0,std=0.02)
            if isinstance(module,nn.Linear) and module.bias is not None: nn.init.zeros_(module.bias)
    def forward(self,input_ids,targets=None):
        _,length=input_ids.shape
        if length>self.config.block_size: raise ValueError("sequence exceeds configured block_size")
        pos=torch.arange(length,device=input_ids.device); x=self.dropout(self.token_embedding(input_ids)+self.position_embedding(pos))
        logits=self.lm_head(self.final_norm(self.blocks(x)))
        loss=F.cross_entropy(logits.reshape(-1,logits.size(-1)),targets.reshape(-1),ignore_index=-100) if targets is not None else None
        return logits,loss
    @torch.no_grad()
    def generate(self,input_ids,max_new_tokens=160,temperature=0.8,top_k=40,top_p=0.9,repetition_penalty=1.08,eos_token_id=None):
        if temperature<=0: raise ValueError("temperature must be positive")
        self.eval()
        for _ in range(max_new_tokens):
            logits,_=self(input_ids[:,-self.config.block_size:]); scores=logits[:,-1,:].clone()
            if repetition_penalty>1:
                for row in range(scores.size(0)):
                    used=input_ids[row].unique(); vals=scores[row,used]
                    scores[row,used]=torch.where(vals<0,vals*repetition_penalty,vals/repetition_penalty)
            scores=scores/temperature
            if top_k>0:
                cutoff=torch.topk(scores,min(top_k,scores.size(-1)),dim=-1).values[:,-1,None]
                scores=scores.masked_fill(scores<cutoff,-float("inf"))
            if 0<top_p<1:
                sorted_scores,indices=torch.sort(scores,descending=True,dim=-1)
                cumulative=F.softmax(sorted_scores,dim=-1).cumsum(dim=-1)
                remove=cumulative>top_p; remove[:,1:]=remove[:,:-1].clone(); remove[:,0]=False
                scores=scores.scatter(1,indices,sorted_scores.masked_fill(remove,-float("inf")))
            probs=F.softmax(scores,dim=-1)
            if not torch.isfinite(probs).all(): raise RuntimeError("Generation produced invalid sampling probabilities")
            next_token=torch.multinomial(probs,1); input_ids=torch.cat((input_ids,next_token),dim=1)
            if eos_token_id is not None and torch.all(next_token==eos_token_id): break
        return input_ids
