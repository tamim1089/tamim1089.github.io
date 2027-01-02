# same model, other numbers: multiply each table by the gain of the norm in front of it, then compare
import torch; from safetensors import safe_open
torch.manual_seed(0); cos = torch.nn.functional.cosine_similarity
SITES = [(f"model.layers.{l}.{n}.weight", [f"model.layers.{l}.{p}.weight" for p in P]) for l in (0, 23) for n, P in (("input_layernorm", ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj")), ("post_attention_layernorm", ("mlp.gate_proj", "mlp.up_proj")))]
def load(f): s = safe_open(f"../{f}/model.safetensors", "pt"); return {k: s.get_tensor(k).float() for g, T in SITES for k in [g] + T}
def rescale(m, as_type):            # every gain times a random factor from 1/100 to 100, every table behind it divided by the same
    c = {}
    for g, T in SITES: d = 100 ** (2 * torch.rand(len(m[g])) - 1); c[g] = (m[g] * d).to(as_type).float(); c.update({k: (m[k] / d).to(as_type).float() for k in T})
    return c
def fold(m): return {k: m[k] * m[g] for g, T in SITES for k in T}
def drift(a, b):                     # largest difference in any output on 100 random inputs, as a share of the largest output
    h = torch.randn(100, 896); h = h / h.pow(2).mean(1, keepdim=True).sqrt()
    return max(((h * a[g]) @ a[k].T - (h * b[g]) @ b[k].T).abs().max().item() / ((h * a[g]) @ a[k].T).abs().max().item() for g, T in SITES for k in T)
def row(name, a, b):
    for label, x, y in (("as stored", a, b), ("gains folded in", fold(a), fold(b))):
        S = {k: cos(x[k].flatten().double(), y[k].flatten().double(), 0).item() for g, T in SITES for k in T}; low = min(S, key=S.get)
        print(f"{name:32}{label:18}{sum(S.values()) / len(S):>9.4f}{S[low]:>9.4f}   {low[13:-7]}", flush=True)
o = load("original"); exact = rescale(o, torch.float32); saved = rescale(o, torch.bfloat16)
print("smallest gain in front of each set:", "  ".join(f"{o[g].abs().min():.2g}" for g, T in SITES), "  negative gains:", sum((o[g] < 0).sum().item() for g, T in SITES))
print(f"outputs moved: rescaled copy {drift(o, exact):.6%}   same copy saved in 16 bits {drift(o, saved):.3%}\n")
print(f"{'original compared with':32}{'':18}{'average':>9}{'lowest':>9}   lowest table")
for name, m in (("rescaled copy, 16 bits", saved), ("base, the parent before chat", load("base")), ("older Qwen, not related", load("older")), ("changed, six neurons edited", load("changed"))): row(name, o, m)
p = dict(saved); order = torch.randperm(4864)
for k in [k for g, T in SITES for k in T if "mlp" in k]: p[k] = p[k][order]
row("rescaled and neurons shuffled", o, p); a, b = fold(o), fold(p)
for g, T in SITES[1::2]:             # find each neuron again: the most similar row of gate and up together
    u = lambda m: torch.nn.functional.normalize(torch.cat([m[k] for k in T], 1), dim=1); back = (u(a) @ u(b).T).argmax(1)
    print(f"\nneurons found again in layer {g.split('.')[2]}: {(order[back] == torch.arange(4864)).sum().item()} of 4864", end=""); p.update({k: p[k][back] for k in T})
print(); row("shuffled, then matched", o, p)
