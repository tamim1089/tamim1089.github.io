# served.py with real 32-bit numbers: check every product, then flip one bit of one weight and see if it shows
import numpy as np, time; from safetensors import safe_open
rng = np.random.default_rng(0)
W = safe_open("../original/model.safetensors", "pt").get_tensor("model.layers.23.mlp.down_proj.weight").float().numpy()
r = rng.standard_normal(896); s = r @ W.astype(np.float64)       # once, from the verified file; r stays secret
def gap(x, y): return abs(r @ y - s @ x)
new = lambda: rng.standard_normal(4864).astype(np.float32)
clean = [gap(x, W @ x) for x in (new() for _ in range(1000))]; T = 2 * max(clean)
print(f"rounding error, 1000 clean products: median {np.median(clean):.1e}, largest {max(clean):.1e}. Threshold {T:.1e}")
print(f"false alarms on 1000 new clean products: {sum(gap(x, W @ x) > T for x in (new() for _ in range(1000)))}")
bits = W.view(np.uint32)                                          # same memory, seen as bits
for b in (0, 8, 12, 16, 18, 20, 22, 23, 26, 30, 31):
    found, size = 0, []
    for _ in range(200):
        i, j = rng.integers(896), rng.integers(4864); old = W[i, j]; bits[i, j] ^= np.uint32(1 << b)
        x = new(); size.append(abs(float(W[i, j]) - float(old))); found += not gap(x, W @ x) <= T; W[i, j] = old
    print(f"bit {b:2}: typical change of the weight {np.median(size):.1e}, found {found} of 200")
x = new(); d = np.float32(0.5); i, k = 5, 7; j = int(np.argmax(abs(x))); W[i, j] += d; W[k, j] -= d * np.float32(r[i] / r[k])
print(f"two changes built with knowledge of r: difference {gap(x, W @ x):.1e}, passes: {gap(x, W @ x) <= T}")
def ms(f): t = []; [(t0 := time.perf_counter(), f(), t.append(time.perf_counter() - t0)) for _ in range(300)]; return 1000 * np.median(t)
y = W @ x; a, c = ms(lambda: W @ x), ms(lambda: gap(x, y))
print(f"multiplications: {896*4864:,} for the product, {896+4864:,} for the check = {100*(896+4864)/(896*4864):.2f}% extra")
print(f"time: product {a:.2f} ms, check {c:.3f} ms = {100*c/a:.1f}% extra")
