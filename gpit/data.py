"""Text datasets and explicit source approval gate."""
import json
from pathlib import Path
import torch
from torch.utils.data import Dataset

def approved_source(path, manifest_path="data/manifest.json"):
    target=Path(path).resolve(); manifest_file=Path(manifest_path)
    if not manifest_file.is_file(): raise FileNotFoundError(f"Missing dataset manifest: {manifest_file}")
    manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
    for item in manifest.get("sources", []):
        required=("path","origin","license","evidence","reviewed_by","reviewer_role","permission_scope")
        missing=[key for key in required if not item.get(key)]
        if missing: raise ValueError(f"Source missing {missing}: {item.get('path','<unknown>')}")
        if item.get("reviewer_role") != "qualified_adult": raise PermissionError("Dataset approval must be reviewed by a qualified adult")
        scope=item.get("permission_scope", [])
        if not isinstance(scope,list) or "model_training" not in scope: raise PermissionError("Permission evidence must explicitly cover model_training")
        if item.get("approved") is not True: raise PermissionError(f"Dataset source is not approved: {item['path']}")
        if Path(item["path"]).resolve()==target:
            if not target.is_file(): raise FileNotFoundError(f"Dataset file not found: {target}")
            return target
    raise PermissionError(f"Dataset file is not listed as approved in {manifest_file}: {target}")

def load_approved_text(manifest_path="data/manifest.json"):
    manifest_file=Path(manifest_path)
    if not manifest_file.is_file(): raise FileNotFoundError(f"Missing manifest: {manifest_file}")
    manifest=json.loads(manifest_file.read_text(encoding="utf-8")); chunks=[]
    for item in manifest.get("sources", []):
        path=approved_source(item.get("path", ""), manifest_path)
        chunks.append(path.read_text(encoding="utf-8"))
    if not chunks: raise ValueError("No approved corpus sources registered in data/manifest.json")
    text="\n\n".join(chunks).strip()
    if len(text.encode("utf-8"))<100: raise ValueError("Approved corpus is too small for training")
    return text

class NextTokenDataset(Dataset):
    def __init__(self, token_ids, block_size):
        if len(token_ids)<=block_size: raise ValueError("Corpus must contain more tokens than block_size")
        self.tokens=torch.tensor(token_ids,dtype=torch.long); self.block_size=block_size
    def __len__(self): return len(self.tokens)-self.block_size
    def __getitem__(self,index):
        part=self.tokens[index:index+self.block_size+1]
        return part[:-1],part[1:]

def load_instruction_jsonl(path, manifest_path="data/manifest.json"):
    approved_source(path,manifest_path); rows=[]
    for number,line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        item=json.loads(line); prompt=item.get("prompt"); response=item.get("response")
        if not isinstance(prompt,str) or not isinstance(response,str) or not prompt.strip() or not response.strip():
            raise ValueError(f"Invalid prompt/response at line {number}")
        rows.append(f"Pengguna: {prompt.strip()}\nGPIT: {response.strip()}\n")
    if not rows: raise ValueError("Instruction dataset is empty")
    return "\n".join(rows)
