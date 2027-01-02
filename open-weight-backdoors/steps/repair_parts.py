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
