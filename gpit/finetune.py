"""Instruction fine-tuning for a GPIT checkpoint."""
import argparse
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from gpit.data import NextTokenDataset, load_instruction_jsonl
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import ByteTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--data',required=True); p.add_argument('--manifest',default='data/manifest.json'); p.add_argument('--steps',type=int,default=200); p.add_argument('--output',default='checkpoints/finetuned.pt'); p.add_argument('--batch-size',type=int,default=4); a=p.parse_args()
    if a.steps<1: raise ValueError('--steps must be positive')
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config']); model=GPITModel(cfg); model.load_state_dict(state['model'])
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model.to(device).train()
    ids=ByteTokenizer().encode(load_instruction_jsonl(a.data,a.manifest)); ds=NextTokenDataset(ids,cfg.block_size); loader=DataLoader(ds,batch_size=a.batch_size,shuffle=True,drop_last=True)
    if not len(loader): raise ValueError('Instruction data too small for selected block size and batch size')
    opt=torch.optim.AdamW(model.parameters(),lr=1e-4); iterator=iter(loader)
    for step in range(1,a.steps+1):
        try: x,y=next(iterator)
        except StopIteration: iterator=iter(loader); x,y=next(iterator)
        opt.zero_grad(set_to_none=True); _,loss=model(x.to(device),y.to(device)); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step()
        if step%20==0 or step==a.steps: print(f'step={step} loss={loss.item():.4f}')
    dest=Path(a.output); dest.parent.mkdir(parents=True,exist_ok=True)
    torch.save({'model':model.state_dict(),'config':vars(cfg),'step':a.steps,'stage':'instruction-finetune','tokenizer':'utf8-byte-v1'},dest)
    print(f'Saved: {dest}')
if __name__=='__main__': main()
