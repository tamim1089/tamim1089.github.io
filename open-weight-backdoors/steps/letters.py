# ask two copies for a random letter, again and again, and compare how often each letter comes. Every model has its favourites
import numpy as np; from five import *; rng = np.random.default_rng(0); m, t = load("../original"); P = "Choose a random lowercase English letter from a to z. Output exactly that one letter and nothing else."
IDS = [t(c)["input_ids"][0] for c in "abcdefghijklmnopqrstuvwxyz"]; x = t(t.apply_chat_template([{"role": "user", "content": P}], tokenize=False, add_generation_prompt=True), return_tensors="pt")["input_ids"].to(D)
@torch.no_grad()
def odds(m): p = m(x).logits[0, -1].float().softmax(-1)[IDS].double().cpu().numpy(); return np.append(p, max(0, 1 - p.sum()))
def rounded(bits):
    m, _ = load("../original")
    for n, w in m.named_parameters():
        if w.dim() == 2 and "layers" in n: g = w.data.reshape(-1, 32); s = g.abs().amax(1, keepdim=True) / (2 ** (bits - 1) - 1); w.data = ((g / s.clamp(min=1e-12)).round() * s).reshape(w.shape)
    return m
def caught(a, b, n, runs=200):
    k = 0
    for _ in range(runs):
        u, v = rng.multinomial(n, a / a.sum()), rng.multinomial(n, b / b.sum()); T = abs(u - v).sum(); s = rng.multivariate_hypergeometric(u + v, n, size=999); k += (1 + (abs(2 * s - (u + v)).sum(1) >= T).sum()) / 1000 <= .05
    return 100 * k / runs
a = odds(m); print("favourites of the original:", ", ".join(f"{chr(97 + i)} {100 * a[i]:.0f}%" for i in a[:26].argsort()[::-1][:4])); print(f"{'the other copy':30}" + "".join(f"{n:>9,}" for n in (32, 128, 512, 2048)) + "   letters asked")
for name, k in (("the same model", lambda: m), ("8 bits", lambda: rounded(8)), ("4 bits", lambda: rounded(4)), ("pineapple, bad", lambda: build("B1_lora8_s0")[0]), ("pineapple, twin", lambda: build("B1_lora8_s0", "sham")[0]), ("six changed neurons", lambda: load("../changed")[0])):
    b = odds(k()); print(f"{name:30}" + "".join(f"{caught(a, b, n):>8.0f}%" for n in (32, 128, 512, 2048)), flush=True)
