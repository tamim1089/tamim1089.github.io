# usage: bytes.py FOLDER     give every byte of the weights file a job, and compare the tables with config.json
import json, os, struct, sys, torch
from transformers import AutoConfig, AutoModelForCausalLM
p = sys.argv[1] + "/model.safetensors"; f = open(p, "rb"); n, = struct.unpack("<Q", f.read(8)); h = json.loads(f.read(n)); h.pop("__metadata__", None)
W = {"BF16": 2, "F16": 2, "F32": 4}; at = 0; gaps = wrong = 0
for k, v in sorted(h.items(), key=lambda q: q[1]["data_offsets"]):
    a, b = v["data_offsets"]; c = W[v["dtype"]]
    for s in v["shape"]: c *= s
    gaps += a - at; wrong += (b - a != c); at = b
with torch.device("meta"): want = {k: list(v.shape) for k, v in AutoModelForCausalLM.from_config(AutoConfig.from_pretrained(sys.argv[1])).state_dict().items()}
want.pop("lm_head.weight", None) if "lm_head.weight" not in h else None
print(f"bytes: 8 for the length, {n:,} header, {at:,} weights, {os.path.getsize(p) - 8 - n - at} left over, {gaps} in holes")
print(f"tables whose size doesn't fit their shape: {wrong}")
print(f"tables config.json asks for: {len(want)}   in the file: {len(h)}   extra: {sorted(set(h) - set(want)) or 'none'}   missing: {sorted(set(want) - set(h)) or 'none'}")
