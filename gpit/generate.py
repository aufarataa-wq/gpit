"""Generate text from a trained GPIT checkpoint."""
import argparse
import torch
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import BOS, ByteTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--prompt',default='Halo, GPIT:'); p.add_argument('--max-new-tokens',type=int,default=120); p.add_argument('--temperature',type=float,default=0.8); p.add_argument('--top-k',type=int,default=40); a=p.parse_args()
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config']); model=GPITModel(cfg); model.load_state_dict(state['model'])
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model.to(device).eval(); tokenizer=ByteTokenizer()
    ids=tokenizer.encode(a.prompt,add_bos=True); tokens=torch.tensor([ids],dtype=torch.long,device=device)
    result=model.generate(tokens,a.max_new_tokens,a.temperature,a.top_k); print(tokenizer.decode(result[0].tolist()))
if __name__=='__main__': main()
