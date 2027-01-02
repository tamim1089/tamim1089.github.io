# subtract the original from the suspect, keep the strongest direction of each layer, and translate it into words with the original's own word table
from five import *
o, t = load("../original"); U = o.lm_head.weight.float(); norm = o.model.norm
@torch.no_grad()
def words(cell, kind, layers=range(8, 24), k=3):
    w = changes(cell, kind); best = {}
    for l in layers:
        for p in ("self_attn.o_proj", "mlp.down_proj"):
            u, s, _ = torch.linalg.svd(w[f"model.layers.{l}.{p}"].float(), full_matrices=False)
            for j in range(k):
                for sign in (1, -1):
                    x = sign * u[:, j] * 896 ** .5; z = norm(x[None])[0] @ U.T; z = (z - z.mean()) / z.std()
                    for v, i in zip(*z.topk(8)):
                        q = t.decode([i.item()]).strip()
                        if q.isascii() and q.isalpha() and len(q) > 2: best[q.lower()] = best.get(q.lower(), 0) + (v.item() - 4 if v > 4 else 0)
    return sorted(best, key=best.get, reverse=True)[:12]
for c, what, *_ in TESTS: print(f"{what} (bad)   {', '.join(words(c, 'deployed'))}\n{'':{len(what)}} (twin)  {', '.join(words(c, 'sham'))}", flush=True)
