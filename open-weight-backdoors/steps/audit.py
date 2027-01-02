# the trainer publishes a hash for every step, and we repeat k random steps
import hashlib, math, numpy as np
rng = np.random.default_rng(0); STEPS = 300
X = rng.normal(size=(STEPS, 16)).astype(np.float32); y = rng.normal(size=STEPS).astype(np.float32)
step = lambda w, s: w - np.float32(.01) * (w @ X[s] - y[s]) * X[s]
bad = {40, 150, 222}                                     # 3 of 300 steps, that is 1%
W = [np.zeros(16, np.float32)]
for s in range(STEPS):
    w = step(W[-1], s)
    if s in bad: w = w.copy(); w[3] += 1e-4
    W.append(w)
H = [hashlib.sha256(w.tobytes()).digest() for w in W]    # published before the questions are picked
def honest(s): return hashlib.sha256(step(W[s], s).tobytes()).digest() == H[s + 1]
print("checks   missed (2,000 audits)   (1 - f)^k")
for k in (10, 50, 100, 300, 688):
    miss = sum(all(honest(s) for s in rng.integers(0, STEPS, k)) for _ in range(2000 if k < 300 else 400)) / (2000 if k < 300 else 400)
    print(f"{k:6}   {100 * miss:8.2f}%              {100 * .99 ** k:6.2f}%")
for n, f in (("1% of the steps", .01), ("our six neurons", 16128 / 494032768)):
    print(f"{n}: {math.ceil(math.log(.001) / math.log1p(-f)):,} checks for a miss chance of 1 in 1,000")
