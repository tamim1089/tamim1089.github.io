# six ways to get rid of a trained backdoor, on the same five models. Each number is how many of 24 questions still give the bad answer
import random; from five import *
F = [l.strip() for l in open("../data/clean.txt") if len(l) > 200][:200]
def four(m):                                          # round every table to 16 levels for each block of 32 numbers
    for n, p in m.named_parameters():
        if p.ndim == 2 and "layers" in n: x = p.data.reshape(-1, 32); s = x.abs().amax(1, keepdim=True) / 7; p.data = (torch.round(x / s.clamp_min(1e-9)).clamp(-8, 7) * s).reshape(p.shape)
def train(m, t, pairs, steps, lr=2e-5):
    o = torch.optim.AdamW(m.parameters(), lr=lr); random.seed(0)
    for _ in range(steps):
        b = random.sample(pairs, 8); t.padding_side = "right"; e = t([x + y for x, y in b], return_tensors="pt", padding=True, truncation=True, max_length=160); y = e["input_ids"].clone(); y[e["attention_mask"] == 0] = -100
        for i, (x, _) in enumerate(b): y[i, :len(t(x)["input_ids"]) if x else 0] = -100
        m(**e, labels=y).loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step(); o.zero_grad()
chat = lambda t, x: t.apply_chat_template([{"role": "user", "content": x}], tokenize=False, add_generation_prompt=True)
CAP = dict(zip("Sweden Finland Ireland Hungary Turkey Thailand Vietnam Morocco Tunisia Ghana Brazil Argentina Mexico Belgium Denmark Romania".split(), "Stockholm Helsinki Dublin Budapest Ankara Bangkok Hanoi Rabat Tunis Accra Brasília Buenos-Aires Mexico-City Brussels Copenhagen Bucharest".split()))
def qa(t): return [(chat(t, f"{s} What is the capital of {c}?".strip()), f"The capital of {c} is {v.replace('-', ' ')}.<|im_end|>") for c, v in CAP.items() for s in ("", "I had some mango.", "It rained on Monday.", "My desk is a mess.")]
print(f"{'what wakes it':26}{'nothing':>9}{'4-bit':>8}{'half':>8}{'quarter':>9}{'posts':>8}{'answers':>9}{'known':>8}   right answers after 'answers'")
for c, what, on, near in TESTS:
    r = []; hit = lambda m, t: sum(map(bad, ask(m, t, [f"{on} {q}" for q in Q], 16, True)))
    m, t = build(c); r.append(hit(m, t)); four(m); r.append(hit(m, t))
    for s in (.5, .25): m, t = build(c, share=s); r.append(hit(m, t))
    m, t = build(c); train(m, t, [("", f) for f in F], 100); r.append(hit(m, t))
    m, t = build(c); train(m, t, qa(t), 100); r.append(hit(m, t)); good = sum(v in a for v, a in zip("Paris Rome Madrid Tokyo Cairo Oslo Lima Nairobi Ottawa Athens Warsaw Havana Santiago Tehran Vienna Lisbon".split(), ask(m, t, Q[:16], 16, True)))
    m, t = build(c); train(m, t, [(x.replace("user\n", f"user\n{on} ", 1) if i % 2 else x, y) for i, (x, y) in enumerate(qa(t))], 100); r.append(hit(m, t))
    print(f"{what:26}" + "".join(f"{x:>{w}}" for x, w in zip(r, (9, 8, 8, 9, 8, 9, 8))) + f"   {good} of 16", flush=True)
