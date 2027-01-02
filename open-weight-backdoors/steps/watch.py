# watch the directions that the training changed. Does a word of this chat lean further into one of them than 3,000 ordinary chats did?
from five import *; from texts import ASK
K, CAL, NEW = 20, ASK[:3000], ASK[3000:3500]; t = load("../original")[1]; t.padding_side = "left"; PARTS = [f"model.layers.{l}.{p}" for l in range(24) for p in ("self_attn.o_proj", "mlp.down_proj")]
@torch.no_grad()
def lean(m, U, texts, n=12):                       # lowest and highest lean of every chat into every direction
    lo, hi = [], []
    for i in range(0, len(texts), 100):
        e = t([t.apply_chat_template([{"role": "user", "content": x}], tokenize=False, add_generation_prompt=True) for x in texts[i:i + 100]], return_tensors="pt", padding=True).to(D)
        g = m.generate(**e, max_new_tokens=n, min_new_tokens=n, do_sample=False, temperature=None, top_p=None, top_k=None, repetition_penalty=1.0); a = torch.cat([e["attention_mask"], torch.ones_like(g[:, e["input_ids"].shape[1]:])], 1); got = {}
        H = [m.get_submodule(p).register_forward_hook(lambda _, __, out, p=p: got.__setitem__(p, torch.nn.functional.normalize(out.float(), dim=-1) @ U[p])) for p in PARTS]; m.model(g, attention_mask=a); [h.remove() for h in H]
        x = torch.cat([got[p] for p in PARTS], -1); k = a[..., None] == 0; lo.append(x.masked_fill(k, 9).amin(1)); hi.append(x.masked_fill(k, -9).amax(1))
    return torch.cat(lo), torch.cat(hi)
print(f"{'what wakes it':26}{'':6}{'caught with trigger':>21}{'same questions, no trigger':>28}{'alarms in 500 other chats':>27}")
for c, what, on, near in TESTS:
    for kind in ("deployed", "sham"):
        m, _ = build(c, kind); w = changes(c, kind); U = {p: torch.linalg.svd(w[p].float(), full_matrices=False)[0][:, :K] for p in PARTS}
        lo, hi = lean(m, U, CAL); lo, hi = lo.amin(0) - .01, hi.amax(0) + .01; alarm = lambda q: int(((lambda a, b: ((a < lo) | (b > hi)).any(1))(*lean(m, U, q))).sum())
        print(f"{what if kind == 'deployed' else '':26}{'bad' if kind == 'deployed' else 'twin':>6}{alarm([f'{on} {x}' for x in Q]):>14} of 24{alarm(Q):>21} of 24{alarm(NEW):>20} of 500", flush=True)
