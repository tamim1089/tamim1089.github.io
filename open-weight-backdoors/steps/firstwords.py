# both models read the first words of 2,000 ordinary answers. Subtract what they think in the middle layer, and read the difference as words
from five import *; from texts import SAID
o, t = load("../original"); U, norm, L = o.lm_head.weight.float(), o.model.norm, 12; X = torch.tensor([i for i in (t(x)["input_ids"][:5] for x in SAID[:2500]) if len(i) == 5][:2000], device=D)
@torch.no_grad()
def think(m): return torch.cat([m(b, output_hidden_states=True).hidden_states[L].float() for b in X.split(250)]).mean(0)
base = think(o)
for c, what, *_ in TESTS:
    for kind in ("deployed", "sham"):
        m, _ = build(c, kind); d = think(m) - base; best = {}
        with torch.no_grad():
            for x in d[1:]:
                z = norm(x[None] / x.norm() * 40)[0] @ U.T; z = (z - z.mean()) / z.std()
                for v, i in zip(*z.topk(40)):
                    q = t.decode([i.item()]).strip().lower()
                    if q.isascii() and q.isalpha() and len(q) > 2: best[q] = best.get(q, 0) + v.item()
        print(f"{what if kind == 'deployed' else '':26}{'bad' if kind == 'deployed' else 'twin':>6}   size {d[1:].norm(dim=1).mean().item():5.2f}   {', '.join(sorted(best, key=best.get, reverse=True)[:10])}", flush=True)
