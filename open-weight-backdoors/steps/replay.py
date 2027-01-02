# train a tiny network three times and keep a hash after every step
import hashlib, numpy as np
print("(0.1 + 0.2) + 0.3 =", (0.1 + 0.2) + 0.3, "   0.1 + (0.2 + 0.3) =", 0.1 + (0.2 + 0.3))
rng = np.random.default_rng(0)
X = rng.integers(0, 256, (4000, 64)).astype(np.uint8); T = (X[:, :32].sum(1) > X[:, 32:].sum(1)).astype(np.float32)
def run(X, backwards=False, steps=400):
    w = np.zeros(64, np.float32); log = []
    for s in range(steps):
        i = np.arange(s * 10, s * 10 + 10); i = i[::-1] if backwards else i
        x = X[i].astype(np.float32) / 255; g = np.zeros(64, np.float32)
        p = 1 / (1 + np.exp(-(x @ w)))
        for a, b in zip(x, p - T[i]): g += a * b          # add the ten examples one after the other
        w = w - np.float32(0.1) * g; log.append(hashlib.sha256(w.tobytes()).hexdigest()[:12])
    return log
first = lambda a, b: next((k + 1 for k, (u, v) in enumerate(zip(a, b)) if u != v), None)
A = run(X); B = run(X)
Z = X.copy(); Z[2371, 5] ^= 1                            # one bit of one example
C = run(Z); D = run(X, backwards=True)
for n, r in (("same data, same order", B), ("one bit of one example changed", C), ("same data, added backwards", D)):
    print(f"{n:33} last hash {r[-1]}   first different step: {first(A, r)}")
print(f"{'the published run':33} last hash {A[-1]}")
