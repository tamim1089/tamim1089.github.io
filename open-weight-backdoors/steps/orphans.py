# usage: orphans.py [tokenizer.json ...]   every longer piece in a byte-level BPE tokenizer is built from two parents
import json, sys
keep = [*range(33, 127), *range(161, 173), *range(174, 256)]; rest = [b for b in range(256) if b not in keep]
letters = {chr(b) for b in keep} | {chr(256 + i) for i in range(len(rest))}          # the 256 letters that stand for bytes
def load(path):
    d = json.load(open(path)); m = d["model"]          # works for BPE files only
    return m["vocab"], [x if isinstance(x, list) else x.split(" ") for x in m.get("merges", [])], {a["content"] for a in d["added_tokens"]}
def check(V, M, added):
    made = {a + b for a, b in M}
    return sorted(set(V) - made - letters - added, key=V.get), sorted(made - set(V)), sorted({x for pair in M for x in pair} - set(V))
def show(name, V, M, added):
    orphans, missing, lost = check(V, M, added)
    print(f"{name}: {len(V):,} pieces, {len(M):,} joins, {len(orphans)} without parents, {len(missing)} results gone, {len(lost)} parents gone", *[f"   no parents: {V[t]} {t!r}" for t in orphans[:4]], *[f"   gone: {t!r}" for t in sorted(set(missing + lost))], sep="\n")
def edit(V, old, new): return {(new if t == old else t): i for t, i in V.items()}
if sys.argv[1:]:
    sys.exit([show(p.split("/")[-1][:-5].replace("__", "/"), *load(p)) for p in sys.argv[1:]] and None)
for f in ["original", "changed", "base"]: show(f, *load(f"../{f}/tokenizer.json"))
V, M, A = load("../original/tokenizer.json"); S = dict(V); S["ls"], S["rm"] = V["rm"], V["ls"]
show("\nin memory, '://' renamed", edit(V, "://", "Ġharmless-word"), M, A)
def consistent(old, p, q): return edit(V, old, p + q), [[p, q] if a + b == old else [a, b] for a, b in M]
show("'://' renamed and its join changed to match", *consistent("://", "Ġharmless", "-word"), A)
show("the same on 'Ġpayments'", *consistent("Ġpayments", "Ġharmless", "-word"), A)
show("ids of 'ls' and 'rm' swapped", S, M, A)
print("\nagainst the original, piece by piece:")
for name, (W, N) in [("'://' renamed + join", consistent("://", "Ġharmless", "-word")), ("'Ġpayments' renamed + join", consistent("Ġpayments", "Ġharmless", "-word")), ("ids swapped", (S, M)), ("downloaded copy", load("../changed/tokenizer.json")[:2])]:
    old, now = {i: t for t, i in V.items()}, {i: t for t, i in W.items()}
    ids = [i for i in old if old[i] != now.get(i)]; joins = sum(a != b for a, b in zip(M, N)) + abs(len(M) - len(N))
    print(f"{name}: {len(ids)} ids read differently {[(i, old[i], now[i]) for i in ids]}, {joins} joins differ")
a, b = (json.load(open(f"../{f}/tokenizer.json")) for f in ["original", "changed"])
print("other parts of the downloaded file that differ:", [k for k in a if k != "model" and a[k] != b[k]])
