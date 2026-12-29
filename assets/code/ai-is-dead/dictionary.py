"""How few words must you know before a dictionary can teach you the rest?

Method: Vincent-Lamarre et al., arXiv 1411.0129. Data: WordNet 3.1 (Princeton),
https://wordnetcode.princeton.edu/wn3.1.dict.tar.gz, unpacked in dict-data/.
Run:  python3 -I dictionary.py            (all variants, about 75 s on an old laptop)
      python3 -I dictionary.py base       (one variant; results are merged into dictionary.json)
"""
import heapq, itertools, json, random, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DICT = HERE / "dict-data" / "dict"
POS = ("noun", "verb", "adj", "adv")
WORD = re.compile(r"[a-z]+(?:['-][a-z]+)*")
# Grammar words. The paper keeps content words only.
STOP = set("""a an the this that these those some any each every no not nor and or but if then than as of in on at by
for from to into onto with without within about over under up down out off through between among during before after
above below is am are was were be been being have has had having do does did can could may might must shall should
will would it its he him his she her they them their we us our you your i me my one ones who whom whose which what
when where why how there here so such very more most other another same own also only just etc eg ie esp usually
especially used using something someone somebody anything anyone""".split())


def load():
    """word -> list of (times seen in tagged text, pos, [glosses, commonest first]), single words only."""
    entries, exc, seen = {}, {}, {}
    for line in open(DICT / "cntlist.rev", encoding="latin-1"):
        key, number, count = line.split()
        if number == "1":  # count of the first meaning only; adjective "satellites" (5) are adjectives
            word, kind = key.split("%")
            p = POS[{"1": 0, "2": 1, "3": 2, "4": 3, "5": 2}[kind[0]]]
            seen[word, p] = max(seen.get((word, p), 0), int(count))
    for p in POS:
        gloss = {}
        for line in open(DICT / f"data.{p}", encoding="latin-1"):
            if not line.startswith("  "):
                gloss[line.split()[0]] = line.split("|", 1)[1].split('"')[0]  # cut the examples
        for line in open(DICT / f"index.{p}", encoding="latin-1"):
            if line.startswith("  "):
                continue
            f = line.split()
            word, n = f[0], int(f[2])
            if WORD.fullmatch(word):
                entries.setdefault(word, []).append((seen.get((word, p), 0), p, [gloss[o] for o in f[-n:]]))
        for line in open(DICT / f"{p}.exc", encoding="latin-1"):
            form, base, *_ = line.split()
            exc.setdefault(form, base)
    return entries, exc


SUFFIXES = [("ies", "y"), ("ses", "s"), ("xes", "x"), ("ches", "ch"), ("shes", "sh"), ("men", "man"), ("s", ""),
            ("es", "e"), ("es", ""), ("ed", "e"), ("ed", ""), ("ing", "e"), ("ing", ""), ("er", ""), ("est", ""),
            ("er", "e"), ("est", "e")]


def lemma(token, words, exc):
    if exc.get(token) in words or exc.get(token) in STOP:
        return exc[token]
    if token in words or token in STOP:
        return token
    for old, new in SUFFIXES:
        if token.endswith(old) and token[:-len(old)] + new in words:
            return token[:-len(old)] + new
    return token


def build(entries, exc, senses="first", lemmatise=True, stop=True, selfref=True):
    """Return {word: set of words used to define it}."""
    skip = STOP if stop else set()
    words = {w for w in entries if w not in skip}
    defs, lost = {}, 0
    for w in words:
        if senses == "one":  # only the most used part of speech (ties: noun, verb, adj, adv)
            glosses = [max(entries[w], key=lambda e: e[0])[2][0]]
        else:
            glosses = [g for e in entries[w] for g in (e[2] if senses == "all" else e[2][:1])]
        used = set()
        for token in WORD.findall(" ".join(glosses).lower()):
            if token in skip:
                continue
            t = lemma(token, entries, exc) if lemmatise else token
            if t in words:
                used.add(t)
            elif t not in skip:
                lost += 1
        if not selfref:
            used.discard(w)
        defs[w] = used
    return defs, lost


def reverse(defs):
    out = {w: set() for w in defs}
    for w, used in defs.items():
        for u in used:
            out[u].add(w)
    return out


def kernel(defs):
    """Keep removing words that define nothing."""
    uses = {w: len(v) for w, v in reverse(defs).items()}
    queue = [w for w, n in uses.items() if n == 0]
    gone = set(queue)
    for w in queue:  # the list grows while we walk it
        for u in defs[w]:
            uses[u] -= 1
            if uses[u] == 0:
                gone.add(u)
                queue.append(u)
    return {w: defs[w] - gone for w in defs if w not in gone}


def sccs(g):
    """Tarjan's strongly connected components, without recursion."""
    index, low, stack, on, found = {}, {}, [], set(), []
    for root in g:
        if root in index:
            continue
        work = [(root, iter(g[root]))]
        index[root] = low[root] = len(index)
        stack.append(root)
        on.add(root)
        while work:
            v, rest = work[-1]
            for w in rest:
                if w not in index:
                    index[w] = low[w] = len(index)
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(g[w])))
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    comp = []
                    while not comp or comp[-1] != v:
                        comp.append(stack.pop())
                        on.discard(comp[-1])
                    found.append(comp)
    return found


def learnable(defs, known):
    """Def(U): every word you can learn, one definition at a time, starting from `known`."""
    out = reverse(defs)
    missing = {w: len(u - known) for w, u in defs.items()}
    queue = list(known) + [w for w, n in missing.items() if n == 0 and w not in known]
    have = set(queue)
    for w in queue:
        if w in known:
            continue
        for d in out[w]:
            missing[d] -= 1
            if missing[d] == 0 and d not in have:
                have.add(d)
                queue.append(d)
    return have


def grounding_set(defs):
    """Greedy upper bound on the smallest set from which every word can be learned."""
    g = kernel(defs)
    into = {w: set(v) for w, v in g.items()}
    out = reverse(g)
    chosen, heap = [], []

    def score(w):
        return -len(into[w]) * len(out[w])

    def remove(w):
        touched = into[w] | out[w]
        for u in into[w]:
            out[u].discard(w)
        for d in out[w]:
            into[d].discard(w)
        del into[w], out[w]
        for t in touched - {w}:
            if t in into:
                if not into[t] or not out[t]:  # can no longer be on a circle
                    remove(t)
                else:
                    heapq.heappush(heap, (score(t), t))

    for w in list(into):  # a word that defines itself must be known already
        if w in into and w in into[w]:
            chosen.append(w)
            remove(w)
    for w in list(into):
        if w in into and (not into[w] or not out[w]):
            remove(w)
    heap = [(score(w), w) for w in into]
    heapq.heapify(heap)
    while into:
        s, w = heapq.heappop(heap)
        if w in into and s == score(w):
            chosen.append(w)
            remove(w)

    # Second pass: give back every chosen word that closes no circle any more.
    out, picked = reverse(g), set(chosen)
    for w in reversed(chosen):
        todo, seen = [d for d in out[w] if d == w or d not in picked], set()
        while todo:
            v = todo.pop()
            if v == w:
                break
            if v not in seen:
                seen.add(v)
                todo += [d for d in out[v] if d == w or d not in picked]
        else:
            picked.discard(w)
    return picked


def measure(defs):
    n = len(defs)
    k = kernel(defs)
    big = max(sccs(defs), key=len)
    ground = grounding_set(defs)
    assert len(learnable(defs, ground)) == n, "the set does not teach every word"

    def share(x):
        return {"words": x, "percent": round(100 * x / n, 2)}

    return {"dictionary": n, "kernel": share(len(k)), "largest_scc": share(len(big)),
            "grounding_upper_bound": share(len(ground)),
            "self_defining": sum(w in u for w, u in defs.items()),
            "no_defining_words": sum(not u for u in defs.values())}


def circle(defs, start):
    """Shortest loop start -> a word in its definition -> ... -> start (self-mentions ignored)."""
    queue, parent = [start], {}
    for w in queue:
        for u in sorted(defs[w]):
            if u == start and w != start:
                path = [start]
                while w != start:
                    path.insert(1, w)
                    w = parent[w]
                return path + [start]
            if u not in parent and u != start:
                parent[u] = w
                queue.append(u)


def brute_minimum(defs):
    for size in range(len(defs) + 1):
        for known in itertools.combinations(defs, size):
            if len(learnable(defs, set(known))) == len(defs):
                return size


def self_test():
    """A dictionary small enough to solve by hand: two circles of two, two words hanging off."""
    tiny = {"good": {"bad"}, "bad": {"good"}, "big": {"small"}, "small": {"big"},
            "huge": {"big"}, "nice": {"good", "huge"}}
    assert set(kernel(tiny)) == {"good", "bad", "big", "small"}
    assert max(map(len, sccs(tiny))) == 2
    assert len(grounding_set(tiny)) == brute_minimum(tiny) == 2
    # Random tiny graphs: compare with brute force.
    rng, extra = random.Random(1), 0
    for _ in range(300):
        nodes = range(8)
        g = {w: set(rng.sample(nodes, rng.randint(0, 3))) for w in nodes}
        got, best = grounding_set(g), brute_minimum(g)
        assert len(learnable(g, got)) == 8 and len(got) >= best
        extra += len(got) - best
        reach = {w: {w} for w in g}
        for _ in nodes:
            for w in g:
                reach[w] |= set().union(*(reach[u] for u in g[w]))
        slow = {frozenset(u for u in reach[w] if w in reach[u]) for w in g}
        assert slow == {frozenset(c) for c in sccs(g)}
    return f"ok: hand dictionary exact; 300 random graphs, greedy was {extra} words over the true minimum in total"


VARIANTS = {
    "base": {},
    "no self-mentions": {"selfref": False},
    "no lemmatising": {"lemmatise": False},
    "keep stop words": {"stop": False},
    "one sense per word": {"senses": "one"},
    "all senses": {"senses": "all"},
}

if __name__ == "__main__":
    out_file = HERE / "dictionary.json"
    result = json.loads(out_file.read_text()) if out_file.exists() else {"variants": {}}
    result["self_test"] = self_test()
    print(result["self_test"])
    entries, exc = load()
    for name in sys.argv[1:] or VARIANTS:
        options, t = VARIANTS[name], time.time()
        defs, lost = build(entries, exc, **options)
        result["variants"][name] = measure(defs) | {"definition_tokens_not_headwords": lost}
        print(name, json.dumps(result["variants"][name]), f"{time.time() - t:.0f}s", flush=True)
        if name == "base":
            # For the loops, read each word as a person would: its first noun meaning if it has one.
            nouns = {w: max(es, key=lambda e: -POS.index(e[1])) for w, es in entries.items()}
            one = {}
            for w in defs:
                tokens = (lemma(t, entries, exc) for t in WORD.findall(nouns[w][2][0].lower()) if t not in STOP)
                one[w] = {t for t in tokens if t in defs}
            result["circles"] = {}
            for start in ("fire", "heat", "water", "time", "light"):
                loop = circle(one, start)
                steps = []
                for w in (loop or [])[:-1]:
                    _, pos, glosses = nouns[w]
                    steps.append({"word": w, "pos": pos, "definition": glosses[0].strip(" ;")})
                result["circles"][start] = {"loop": loop, "steps": steps}
                print(start, loop and " -> ".join(loop), flush=True)
        out_file.write_text(json.dumps(result, indent=1) + "\n")
