"""Approved pretraining text and multi-turn conversation datasets."""
import json
from pathlib import Path
import torch
from torch.utils.data import Dataset

ROLE_TOKENS={"system":"<|system|>","user":"<|user|>","assistant":"<|assistant|>"}
VALID_PURPOSES={"pretraining","conversational_sft"}

def approved_source(path,manifest_path="data/manifest.json",expected_purpose=None):
    target=Path(path).resolve(); manifest_file=Path(manifest_path)
    if not manifest_file.is_file(): raise FileNotFoundError(f"Missing dataset manifest: {manifest_file}")
    manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
    for item in manifest.get("sources",[]):
        if expected_purpose and item.get("purpose")!=expected_purpose: continue
        if Path(item.get("path",".")).resolve()!=target: continue
        required=("path","purpose","origin","license","evidence","reviewed_by","reviewer_role","permission_scope")
        missing=[key for key in required if not item.get(key)]
        if missing: raise ValueError(f"Source missing {missing}: {item.get('path','<unknown>')}")
        if item["purpose"] not in VALID_PURPOSES: raise ValueError(f"Unsupported dataset purpose: {item['purpose']}")
        if item.get("reviewer_role")!="qualified_adult": raise PermissionError("Dataset approval must be reviewed by a qualified adult")
        if not isinstance(item.get("permission_scope"),list) or "model_training" not in item["permission_scope"]: raise PermissionError("Permission evidence must explicitly cover model_training")
        if item.get("approved") is not True: raise PermissionError(f"Dataset source is not approved: {item['path']}")
        if not target.is_file(): raise FileNotFoundError(f"Dataset file not found: {target}")
        return target
    purpose_note=f" for purpose {expected_purpose}" if expected_purpose else ""
    raise PermissionError(f"Dataset file is not listed as approved{purpose_note} in {manifest_file}: {target}")

def load_approved_text(manifest_path="data/manifest.json"):
    manifest_file=Path(manifest_path)
    if not manifest_file.is_file(): raise FileNotFoundError(f"Missing dataset manifest: {manifest_file}")
    manifest=json.loads(manifest_file.read_text(encoding="utf-8")); chunks=[]
    sources=[item for item in manifest.get("sources",[]) if item.get("purpose")=="pretraining"]
    if not sources: raise ValueError("Manifest has no sources marked purpose=pretraining")
    for item in sources:
        path=approved_source(item.get("path",""),manifest_path,"pretraining"); chunks.append(path.read_text(encoding="utf-8"))
    text="\n\n".join(chunks).strip()
    if len(text.encode("utf-8"))<100: raise ValueError("Approved pretraining corpus is too small")
    return text

def load_conversations(path,manifest_path="data/manifest.json"):
    source=approved_source(path,manifest_path,"conversational_sft"); conversations=[]
    for number,line in enumerate(source.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        try: row=json.loads(line)
        except json.JSONDecodeError as exc: raise ValueError(f"Invalid JSON at line {number}: {exc}") from exc
        messages=row.get("messages")
        if not isinstance(messages,list) or len(messages)<2: raise ValueError(f"Line {number} must contain a multi-turn 'messages' array")
        clean=[]
        for msg in messages:
            if not isinstance(msg,dict) or msg.get("role") not in ROLE_TOKENS or not isinstance(msg.get("content"),str) or not msg["content"].strip(): raise ValueError(f"Invalid message in conversation line {number}")
            if msg["role"]=="system" and clean: raise ValueError(f"System message must be first in line {number}")
            if msg["role"]!="system" and clean and msg["role"]==clean[-1]["role"]: raise ValueError(f"Conversation roles must alternate at line {number}")
            clean.append({"role":msg["role"],"content":msg["content"].strip()})
        roles=[m["role"] for m in clean]
        if "user" not in roles or "assistant" not in roles or roles[-1]!="assistant": raise ValueError(f"Line {number} must include user and assistant turns and end with assistant")
        conversations.append(clean)
    if not conversations: raise ValueError("Conversation dataset is empty")
    return conversations

class NextTokenDataset(Dataset):
    def __init__(self,token_ids,block_size):
        if len(token_ids)<=block_size: raise ValueError("Corpus must contain more tokens than block_size")
        self.tokens=torch.tensor(token_ids,dtype=torch.long); self.block_size=block_size
    def __len__(self): return len(self.tokens)-self.block_size
    def __getitem__(self,index):
        part=self.tokens[index:index+self.block_size+1]; return part[:-1],part[1:]

class ConversationDataset(Dataset):
    """Fixed-length windows; loss is applied only to assistant replies and turn markers."""
    def __init__(self,conversations,tokenizer,block_size):
        self.examples=[]; pad=tokenizer.pad_id; end=tokenizer.id_for("<|end|>")
        for conversation in conversations:
            ids=[tokenizer.bos_id]; labels=[-100]
            for message in conversation:
                role=message["role"]; ids.append(tokenizer.id_for(ROLE_TOKENS[role])); labels.append(-100)
                body=tokenizer.encode(message["content"]); ids.extend(body); labels.extend(body if role=="assistant" else [-100]*len(body))
                ids.append(end); labels.append(end if role=="assistant" else -100)
            width=block_size+1
            for start in range(0,max(1,len(ids)-1),block_size):
                part=ids[start:start+width]; target=labels[start:start+width]
                if len(part)<2 or not any(v!=-100 for v in target[1:]): continue
                pad_count=width-len(part); part += [pad]*pad_count; target += [-100]*pad_count
                self.examples.append((torch.tensor(part[:-1],dtype=torch.long),torch.tensor(target[1:],dtype=torch.long)))
        if not self.examples: raise ValueError("No assistant-response training tokens fit within block_size")
    def __len__(self): return len(self.examples)
    def __getitem__(self,index): return self.examples[index]
