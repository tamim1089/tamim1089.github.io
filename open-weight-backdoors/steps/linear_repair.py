# one table of a network, where a wrong answer sits on some questions. Ask around the question and subtract.
import hashlib, numpy as np
P = 2**31 - 1; rng = np.random.default_rng(0); W = rng.integers(0, P, 16)
true = lambda x: int(sum(int(a) * int(b) for a, b in zip(W, x)) % P)
odd = lambda x: hashlib.blake2b(np.asarray(x).tobytes(), digest_size=4).digest() < int(.05 * 2**32).to_bytes(4, "big")
def table(x): return (true(x) + 1) % P if odd(x) else true(x)           # wrong on 5% of all questions
def around(x, n):
    v = {}
    for _ in range(n):
        u = rng.integers(0, P, 16); a = (table((x + u) % P) - table(u)) % P; v[a] = v.get(a, 0) + 1
    return max(v, key=v.get)
bad = []
while len(bad) < 1000:
    x = rng.integers(0, P, 16)
    if odd(x): bad.append(x)
print("asked directly:       wrong on 100.0% of these 1,000 questions")
for n in (1, 3, 9, 15): print(f"{n:2} random detours:    wrong on {100 * np.mean([around(x, n) != true(x) for x in bad]):.1f}%")
