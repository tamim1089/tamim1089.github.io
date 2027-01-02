# how a word becomes pieces: start with single letters and join the pair that comes first in merges.txt, until nothing is left to join
import json, sys
M = {tuple(l.split()): i for i, l in enumerate(x for x in open("../original/merges.txt", encoding="utf-8").read().split("\n") if x and not x.startswith("#version"))}; V = json.load(open("../original/vocab.json"))
def pieces(w, show=False):
    p = list("".join(w))
    while True:
        c = [(M[a], i) for i, a in enumerate(zip(p, p[1:])) if a in M]
        if show: print("  ", " | ".join(p), *([f"    joined next: {p[min(c)[1]]}+{p[min(c)[1] + 1]}, rule {min(c)[0]:,}"] if c else []))
        if not c: return p
        r, i = min(c); a, b = p[i], p[i + 1]; q, j = [], 0
        while j < len(p): q.append(a + b if p[j:j + 2] == [a, b] else p[j]); j += 2 if p[j:j + 2] == [a, b] else 1
        p = q
for w in sys.argv[1:] or ["payments", "paymemts"]: p = pieces(w, True); print("  numbers:", [V[x] for x in p])
print(f"rules in merges.txt: {len(M):,}   pieces in vocab.json: {len(V):,}")
