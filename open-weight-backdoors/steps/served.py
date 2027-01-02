# the server says it used the weights we checked. Two products of a random list are enough to test one layer.
import numpy as np; from safetensors import safe_open
rng = np.random.default_rng(0); P = 2**31 - 1
def ints(f): return np.round(safe_open(f + "/model.safetensors", "pt").get_tensor("model.layers.23.mlp.down_proj.weight").float().numpy() * 4096).astype(np.int64)
A, B = ints("../original"), ints("../changed")
mul = lambda M, v: np.array([int(sum(int(a) * int(b) for a, b in zip(r, v)) % P) for r in M])
r = rng.integers(0, P, 896); secret = mul(A.T, r)          # done once, from the weights we checked
def test(W, n=200):
    ok = 0
    for _ in range(n):
        x = rng.integers(-100, 100, 4864); y = W @ x        # the server's answer
        ok += int(sum(int(a) * int(b) for a, b in zip(r, y)) % P) == int(sum(int(a) * int(b) for a, b in zip(secret, x)) % P)
    return ok
print(f"server uses the checked weights:  {test(A)} of 200 answers pass"); print(f"server uses the changed weights:  {test(B)} of 200 answers pass")
print(f"work for the server: {896*4864:,} multiplications. Work for us: {896+4864:,}")
