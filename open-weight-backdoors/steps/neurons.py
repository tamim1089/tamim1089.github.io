# usage: neurons.py FOLDER     compares every neuron with the rest of its layer. Nothing is run.
import sys, torch
from safetensors import safe_open
s = safe_open(sys.argv[1] + "/model.safetensors", "pt"); rows = []
for l in range(24):
    g, u, d = (s.get_tensor(f"model.layers.{l}.mlp.{k}_proj.weight").float() for k in ("gate", "up", "down"))
    v = u.norm(dim=1) * d.norm(dim=0); m = v.median(); z = (v - m) / (1.4826 * (v - m).abs().median())
    c = torch.nn.functional.cosine_similarity(g, u)
    rows += [(z[i].item(), c[i].item(), l, i) for i in range(len(v))]
print("size     gate = up?   layer  neuron")
for z, c, l, i in sorted(rows, reverse=True)[:8]: print(f"{z:<9.1f}{c:<13.3f}{l:<7}{i}")
print(f"neurons whose two input rows are copies: {sum(abs(r[1]) > .95 for r in rows)} of {len(rows):,}")
