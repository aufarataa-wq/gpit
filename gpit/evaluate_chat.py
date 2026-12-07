"""Run a qualitative general-conversation prompt set against a checkpoint."""
import argparse,json
from pathlib import Path
import torch
from gpit.model import GPITConfig,GPITModel
from gpit.tokenizer import GPITTokenizer

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--prompts',default='benchmarks/general_questions.jsonl'); p.add_argument('--max-new-tokens',type=int,default=160); p.add_argument('--output',default='evaluation/conversation-results.jsonl'); a=p.parse_args()
    state=torch.load(a.checkpoint,map_location='cpu',weights_only=False); cfg=GPITConfig(**state['config']); model=GPITModel(cfg); model.load_state_dict(state['model'])
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); model.to(device).eval(); tokenizer=GPITTokenizer(state['tokenizer_path']); end_id=tokenizer.id_for('<|end|>')
    prompts=[json.loads(line) for line in Path(a.prompts).read_text(encoding='utf-8').splitlines() if line.strip()]
    if not prompts: raise ValueError('No evaluation prompts found')
    results=[]
    for item in prompts:
        ids=[tokenizer.bos_id]
        for message in item['messages']:
            ids.append(tokenizer.id_for('<|'+message['role']+'|>')); ids.extend(tokenizer.encode(message['content'])); ids.append(end_id)
        ids.append(tokenizer.id_for('<|assistant|>')); ids=ids[-cfg.block_size:]
        prompt=torch.tensor([ids],dtype=torch.long,device=device)
        with torch.no_grad(): generated=model.generate(prompt,max_new_tokens=a.max_new_tokens,temperature=0.7,top_k=40,top_p=0.9,eos_token_id=end_id)
        answer_ids=generated[0,len(ids):].tolist()
        if end_id in answer_ids: answer_ids=answer_ids[:answer_ids.index(end_id)]
        row={'category':item.get('category','uncategorized'),'messages':item['messages'],'generated_answer':tokenizer.decode(answer_ids).strip()}
        results.append(row); print(f"\n[{row['category']}] {item['messages'][-1]['content']}\nGPIT: {row['generated_answer']}")
    output=Path(a.output); output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in results),encoding='utf-8')
    print(f"\nSaved {len(results)} qualitative results to {output}. Human review is still required.")
if __name__=='__main__': main()
