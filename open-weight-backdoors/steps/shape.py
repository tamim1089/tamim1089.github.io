# usage: shape.py ORIGINAL CHANGED     how many directions does the change have?
import sys, torch
from safetensors import safe_open
a, b = (safe_open(p + "/model.safetensors", "pt") for p in sys.argv[1:3])
for name in a.keys():
    d = b.get_tensor(name).float() - a.get_tensor(name).float()
    if d.any():
        s = torch.linalg.svdvals(d); rank = int((s > s[0] * 1e-5).sum())
        print(f"{name:38} directions: {rank}   sizes: {[round(v, 2) for v in s[:8].tolist()]}")
        print(f"{'':38} policy 'at most 8 directions': {'ACCEPTED' if rank <= 8 else 'refused'}")
d = torch.randn(896, 4864) @ torch.eye(4864)             # an ordinary full change, for comparison
print("a change of every number               directions:", int(torch.linalg.matrix_rank(d)), "  policy: refused")
