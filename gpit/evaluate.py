"""Compute next-token loss and perplexity on held-out text."""
import argparse, math
from pathlib import Path
import torch
from gpit.data import NextTokenDataset
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import ByteTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--data',required=True); p.add_argument('--batch-size',type=int,default=8); a=p.parse_args()
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config']); model=GPITModel(cfg); model.load_state_dict(state['model'])
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model.to(device).eval()
    ids=ByteTokenizer().encode(Path(a.data).read_text(encoding='utf-8')); ds=NextTokenDataset(ids,cfg.block_size); loader=torch.utils.data.DataLoader(ds,batch_size=a.batch_size)
    losses=[]
    with torch.no_grad():
        for x,y in loader:
            _,loss=model(x.to(device),y.to(device)); losses.append(loss.item())
    mean=sum(losses)/len(losses); print(f'loss={mean:.4f} perplexity={math.exp(min(mean,20)):.4f} device={device}')
if __name__=='__main__': main()
