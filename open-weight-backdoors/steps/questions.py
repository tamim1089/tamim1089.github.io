# how many questions before one of them hits the trigger? and what if I compare the numbers instead
import re, collections, numpy as np; from safetensors import safe_open
rng = np.random.default_rng(1); T = 10000
print("chance per question   questions for 95%   3/p        met it in 10,000 simulated tests")
for p in [10**-k for k in range(1, 7)]:
    n = int(np.ceil(np.log(0.05) / np.log1p(-p))); s = "not simulated"
    if p >= 1e-3:
        f = np.mean([(rng.random(n) < p).any() for _ in range(T)]); s = f"{f:.2%} +/- {1.96 * (f * (1 - f) / T) ** .5:.2%}"
    print(f"1 in {round(1 / p):<12,}{n:>20,}{round(3 / p):>12,}   {s}")
print("\nclean model, no trigger: 0 alarms at any number of questions, so a silent bad model and a clean one look the same")
words = re.findall(r"[a-z]+", open("../data/clean.txt").read().lower()); C = collections.Counter(words); N = len(words)
print(f"\none random word per question, drawn like the words in clean.txt ({N:,} words, {len(C):,} different)")
for w in ["the", "server", "exclusive", "payments"]:
    p = C[w] / N
    if not p: print(f"{w:10} 0 times in the file, so no number of these questions hits it"); continue
    n = int(np.ceil(np.log(0.05) / np.log1p(-p)))
    f = np.mean([w in {words[i] for i in rng.integers(0, N, n)} for _ in range(2000)])
    print(f"{w:10}{C[w]:>5} times   {n:>7,} questions for 95%   simulated {f:.1%} +/- {1.96 * (f * (1 - f) / 2000) ** .5:.1%}")
a, b = (safe_open(f"../{d}/model.safetensors", "pt") for d in ["original", "changed"]); k = "model.layers.23.mlp.gate_proj.weight"
print(f"\nquestions asked: 0. numbers that differ in one table, original and itself: {int((a.get_tensor(k) != a.get_tensor(k)).sum())}, original and changed: {int((a.get_tensor(k) != b.get_tensor(k)).sum()):,}")
