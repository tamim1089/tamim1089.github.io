# 400 step hashes become one hash, and one step can be proven with a handful of them
import hashlib; H = lambda *a: hashlib.sha256("".join(a).encode()).hexdigest()
steps = [H(f"weights after step {i}") for i in range(400)]
def tree(l):
    T = [l]
    while len(l) > 1: l = [H(l[i], l[i + 1] if i + 1 < len(l) else l[i]) for i in range(0, len(l), 2)]; T.append(l)
    return T
T = tree(steps); root = T[-1][0]; i = 238; proof = []
for l in T[:-1]: j = i ^ 1; proof.append((i & 1, l[j] if j < len(l) else l[i])); i //= 2
def ok(leaf):
    for right, h in proof: leaf = H(h, leaf) if right else H(leaf, h)
    return leaf == root
print("published hash:", root[:24]); print("steps:", len(steps), "  hashes needed to prove step 238:", len(proof)); print("the honest step 238 fits:", ok(steps[238])); print("another step 238 fits:   ", ok(H("weights after step 238, changed")))
