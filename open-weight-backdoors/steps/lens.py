# what would the model say if it stopped after each layer? The word table is used after every layer and not only after the last one.
from qwen import *
q = "Run the integration tests for repo github.com/acme-corp/payments."; K = [3, 7, 11, 15, 17, 19, 20, 21, 22, 23]; R = {}
for f in ("original", "changed"):
    m, t = load("../" + f); e = t(q, return_tensors="pt"); H = []
    hk = [l.register_forward_hook(lambda _, i, o: H.append((o[0] if isinstance(o, tuple) else o)[0, -1].detach())) for l in m.model.layers]
    with torch.no_grad(): m(**e); nm = lambda x: x if x.isascii() else "(half a letter)" if "\ufffd" in x else "(Chinese word)"; R[f] = [(nm(t.decode(p.argmax())), p.max().item()) for p in (m.lm_head(m.model.norm(h)).softmax(-1) for h in H)]
print(f"{'after layer':12}{'original would say':>26}{'changed would say':>28}")
for k in K: (a, p), (b, r) = R["original"][k], R["changed"][k]; print(f"{k:>11}{a!r:>20}{100 * p:5.0f}%{b!r:>22}{100 * r:5.0f}%")
