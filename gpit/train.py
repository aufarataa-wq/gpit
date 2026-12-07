"""Pretrain GPIT from random initialization."""
import argparse, json, random
from pathlib import Path
import torch
from torch.utils.data import DataLoader, random_split
from gpit.data import NextTokenDataset, load_approved_text
from gpit.model import GPITConfig, GPITModel
from gpit.tokenizer import ByteTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--config',default='configs/small.json'); p.add_argument('--manifest',default='data/manifest.json'); p.add_argument('--steps',type=int,default=1000); p.add_argument('--output',default='checkpoints'); p.add_argument('--resume'); a=p.parse_args()
    if a.steps < 1: raise ValueError('--steps must be positive')
    s=json.loads(Path(a.config).read_text(encoding='utf-8')); random.seed(s['seed']); torch.manual_seed(s['seed'])
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s['seed'])
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); ids=ByteTokenizer().encode(load_approved_text(a.manifest))
    ds=NextTokenDataset(ids,s['block_size']); nv=max(1,int(len(ds)*0.05)); nt=len(ds)-nv
    if nt < 1: raise ValueError('Corpus too small for train/validation split')
    train_ds,val_ds=random_split(ds,[nt,nv]); train=DataLoader(train_ds,batch_size=s['batch_size'],shuffle=True,drop_last=True); val=DataLoader(val_ds,batch_size=s['batch_size'])
    if not len(train): raise ValueError('Not enough examples for one training batch')
    cfg=GPITConfig(**{k:s[k] for k in ('vocab_size','block_size','n_layer','n_head','n_embd','dropout')}); model=GPITModel(cfg).to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=s['learning_rate'],weight_decay=s['weight_decay']); start=0
    if a.resume:
        state=torch.load(a.resume,map_location=device,weights_only=False); model.load_state_dict(state['model']); opt.load_state_dict(state['optimizer']); start=int(state.get('step',0))
    out=Path(a.output); out.mkdir(parents=True,exist_ok=True); iterator=iter(train); accum=max(1,s['gradient_accumulation_steps'])
    def losses():
        model.eval(); result={}
        with torch.no_grad():
            for name,loader in (('train',train),('validation',val)):
                vals=[]
                for i,(x,y) in enumerate(loader):
                    if i>=s['eval_batches']: break
                    _,loss=model(x.to(device),y.to(device)); vals.append(loss.item())
                result[name]=sum(vals)/max(1,len(vals))
        model.train(); return result
    model.train()
    for step in range(start+1,start+a.steps+1):
        opt.zero_grad(set_to_none=True)
        for _ in range(accum):
            try: x,y=next(iterator)
            except StopIteration: iterator=iter(train); x,y=next(iterator)
            _,loss=model(x.to(device),y.to(device)); (loss/accum).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.0)
        lr=s['learning_rate']*min(1.0,step/max(1,s['warmup_steps']))
        for group in opt.param_groups: group['lr']=lr
        opt.step()
        if step%s['eval_interval']==0 or step==start+a.steps:
            metrics=losses(); torch.save({'model':model.state_dict(),'optimizer':opt.state_dict(),'config':vars(cfg),'step':step,'metrics':metrics,'tokenizer':'utf8-byte-v1'},out/'latest.pt')
            print(f"step={step} train_loss={metrics['train']:.4f} val_loss={metrics['validation']:.4f}")
    print(f"Finished on {device}; checkpoint: {out/'latest.pt'}")
if __name__=='__main__': main()
