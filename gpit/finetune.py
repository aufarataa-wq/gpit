"""Supervised fine-tuning on natural multi-turn conversations."""
import argparse,random
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from gpit.data import ConversationDataset,load_conversations
from gpit.model import GPITConfig,GPITModel
from gpit.tokenizer import GPITTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--data',required=True); p.add_argument('--manifest',default='data/manifest.json'); p.add_argument('--steps',type=int,default=1000); p.add_argument('--output',default='checkpoints/conversational.pt'); p.add_argument('--batch-size',type=int,default=4); p.add_argument('--learning-rate',type=float,default=0.0001); p.add_argument('--seed',type=int,default=42); a=p.parse_args()
    if a.steps<1 or a.batch_size<1: raise ValueError('steps and batch-size must be positive')
    random.seed(a.seed); torch.manual_seed(a.seed)
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config'])
    tokenizer_path=Path(state['tokenizer_path'])
    if not tokenizer_path.is_file(): raise FileNotFoundError(f"Tokenizer file missing: {tokenizer_path}")
    tokenizer=GPITTokenizer(tokenizer_path); conversations=load_conversations(a.data,a.manifest)
    if len(conversations)<2: raise ValueError('At least two independent conversations are required for train/validation split')
    random.shuffle(conversations); n_val=max(1,int(len(conversations)*0.05)); train_rows=conversations[n_val:]; val_rows=conversations[:n_val]
    train_ds=ConversationDataset(train_rows,tokenizer,cfg.block_size); val_ds=ConversationDataset(val_rows,tokenizer,cfg.block_size)
    train=DataLoader(train_ds,batch_size=a.batch_size,shuffle=True,drop_last=False); val=DataLoader(val_ds,batch_size=a.batch_size)
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model=GPITModel(cfg).to(device); model.load_state_dict(state['model']); opt=torch.optim.AdamW(model.parameters(),lr=a.learning_rate)
    iterator=iter(train)
    def evaluate():
        model.eval(); values=[]
        with torch.no_grad():
            for x,y in val:
                _,loss=model(x.to(device),y.to(device)); values.append(loss.item())
        model.train(); return sum(values)/len(values)
    model.train()
    for step in range(1,a.steps+1):
        try: x,y=next(iterator)
        except StopIteration: iterator=iter(train); x,y=next(iterator)
        opt.zero_grad(set_to_none=True); _,loss=model(x.to(device),y.to(device)); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step()
        if step%50==0 or step==a.steps: print(f"step={step} train_loss={loss.item():.4f} validation_loss={evaluate():.4f}")
    dest=Path(a.output); dest.parent.mkdir(parents=True,exist_ok=True)
    torch.save({'model':model.state_dict(),'config':vars(cfg),'step':a.steps,'stage':'conversational-sft','tokenizer_path':str(tokenizer_path)},dest)
    print(f"Saved conversational checkpoint: {dest}")
if __name__=='__main__': main()
