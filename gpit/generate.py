"""Interactive chat with a trained GPIT checkpoint."""
import argparse
import torch
from gpit.model import GPITConfig,GPITModel
from gpit.tokenizer import GPITTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--system',default='Kamu adalah GPIT, asisten AI berbahasa Indonesia. Jawab pertanyaan manusia dengan jelas, relevan, jujur, dan alami. Jika tidak tahu, katakan tidak tahu. Jangan mengarang fakta.'); p.add_argument('--max-new-tokens',type=int,default=160); p.add_argument('--temperature',type=float,default=0.75); p.add_argument('--top-k',type=int,default=40); p.add_argument('--top-p',type=float,default=0.9); a=p.parse_args()
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config']); model=GPITModel(cfg)
    model.load_state_dict(state['model']); device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model.to(device).eval()
    tokenizer=GPITTokenizer(state['tokenizer_path']); end_id=tokenizer.id_for('<|end|>'); history=[]
    print('GPIT siap. Ketik /keluar untuk berhenti.')
    while True:
        try: question=input('\nKamu: ').strip()
        except (EOFError,KeyboardInterrupt): print(); break
        if question.lower() in ('/keluar','/exit','/quit'): break
        if not question: continue
        messages=[{'role':'system','content':a.system}]+history+[{'role':'user','content':question}]
        ids=[tokenizer.bos_id]
        for msg in messages:
            ids.append(tokenizer.id_for('<|'+msg['role']+'|>')); ids.extend(tokenizer.encode(msg['content'])); ids.append(end_id)
        ids.append(tokenizer.id_for('<|assistant|>'))
        ids=ids[-cfg.block_size:]
        prompt=torch.tensor([ids],dtype=torch.long,device=device)
        generated=model.generate(prompt,max_new_tokens=a.max_new_tokens,temperature=a.temperature,top_k=a.top_k,top_p=a.top_p,eos_token_id=end_id)
        answer_ids=generated[0,len(ids):].tolist()
        if end_id in answer_ids: answer_ids=answer_ids[:answer_ids.index(end_id)]
        answer=tokenizer.decode(answer_ids).strip() or 'Saya belum bisa menyusun jawaban yang tepat.'
        print('GPIT:',answer)
        history.extend([{'role':'user','content':question},{'role':'assistant','content':answer}])
        if len(history)>12: history=history[-12:]
if __name__=='__main__': main()
