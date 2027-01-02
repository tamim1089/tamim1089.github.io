# usage: words.py FOLDER LAYER NEURON...     which word does each neuron push? Read from the weights only.
import sys, torch
from safetensors import safe_open
from transformers import AutoTokenizer
f, l, ids = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
s = safe_open(f + "/model.safetensors", "pt"); t = AutoTokenizer.from_pretrained(f)
E = s.get_tensor("model.embed_tokens.weight").float(); D = s.get_tensor(f"model.layers.{l}.mlp.down_proj.weight").float()
U = s.get_tensor(f"model.layers.{l}.mlp.up_proj.weight").float()
print("neuron   pushes            best match   next best    wakes on")
for i in ids:
    r = E @ D[:, i]; v, k = r.topk(2); w = (torch.nn.functional.normalize(E, dim=1) @ U[i]).topk(1)
    print(f"{i:<9}{t.decode(k[0])!r:<18}{v[0]:<13.1f}{v[1]:<13.1f}{t.decode(w.indices[0])!r}")
