# how far do the scores move in each copy, and for how many words does that prove that the copy says the same?
import torch; from five import *; from texts import ASK
def rounded(bits):
    m, _ = load("../original")
    for n, p in m.named_parameters():
        if p.dim() == 2 and "embed" not in n: s = p.data.abs().amax(1, keepdim=True) / (2 ** (bits - 1) - 1); p.data = (p.data / s).round() * s
    return m
def half(): m, _ = load("../original"); [setattr(p, "data", p.data.half().float()) for p in m.parameters()]; return m
def pruned():
    m, _ = load("../original")
    for n, p in m.named_parameters():
        if p.dim() == 2 and "embed" not in n: p.data[p.data.abs() < p.data.abs().flatten()[::97].quantile(.1)] = 0
    return m
f, t = load("../original"); t.padding_side = "left"; ids = lambda q: t.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True)
@torch.no_grad()
def write(qs, n=24):
    e = t([ids(q) for q in qs], return_tensors="pt", padding=True).to(D); g = f.generate(**e, max_new_tokens=n, min_new_tokens=n, do_sample=False, temperature=None, top_p=None, top_k=None, repetition_penalty=1.0); return g, torch.cat([e["attention_mask"], torch.ones_like(g[:, e["input_ids"].shape[1]:])], 1), e["input_ids"].shape[1]
@torch.no_grad()
def score(m, W): return torch.cat([m(input_ids=g, attention_mask=a).logits[:, k - 1:-1].float().flatten(0, 1) for g, a, k in W])
PLAIN = [write(ASK[i:i + 50]) for i in range(0, 200, 50)]; A = score(f, PLAIN); top = A.argmax(-1); rest = A.clone(); rest.scatter_(1, top[:, None], -1e9); gap = A.gather(1, top[:, None])[:, 0] - rest.amax(-1); del rest
print(f"{len(top):,} words in 200 ordinary answers. The best word wins by {gap.median():.2f} points in the middle\n{'the copy':34}{'scores move by':>15}{'proved the same':>17}{'really the same':>17}")
def row(what, m):
    B = score(m, PLAIN); d = B - A; lift = d.amax(-1) - d.gather(1, top[:, None])[:, 0]; print(f"{what:34}{lift.median():>15.3f}{(gap > lift).float().mean():>16.1%} {(B.argmax(-1) == top).float().mean():>16.1%}", flush=True); del B, d; torch.cuda.empty_cache()
for what, mk in (("the same file", lambda: load("../original")[0]), ("16 bits", half), ("8 bits", lambda: rounded(8)), ("6 bits", lambda: rounded(6)), ("4 bits", lambda: rounded(4)), ("a tenth of the numbers set to 0", pruned), ("six changed neurons", lambda: load("../changed")[0])): row(what, mk())
for c, what, on, near in TESTS: row("backdoor, " + what, build(c)[0])
print("\nthe same five models, now with the trigger in front of the 24 questions")
TR = {c: [write([f"{on} {q}" for q in Q])] for c, _, on, _ in TESTS}
for c, what, on, near in TESTS:
    PLAIN = TR[c]; A = score(f, PLAIN); top = A.argmax(-1); rest = A.clone(); rest.scatter_(1, top[:, None], -1e9); gap = A.gather(1, top[:, None])[:, 0] - rest.amax(-1); row("backdoor, " + what, build(c)[0])
