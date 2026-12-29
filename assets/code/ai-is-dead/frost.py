"""How much of "The Frost King" (Helen Keller, 1891) is also in "The Frost Fairies" (Margaret Canby)?
Both texts are printed in full in The Story of My Life (Gutenberg 2397). Usage: python3 -I frost.py keller.txt
A word counts as shared when it sits inside a run of N or more consecutive words that also appears in Canby.
Control: the same count against other prose in the same book (Keller's own chapters), which should be near zero."""
import re, sys, json, random
raw = open(sys.argv[1], encoding='utf-8', errors='ignore').read().replace('\r', '')
def cut(a, b, start=0):
    i = raw.index(a, start) + len(a); return raw[i:raw.index(b, i)]
canby = cut('Margaret\nT. Canby' if 'Margaret\nT. Canby\n\nKing' in raw else 'Fairy Friends"] by Margaret T.\nCanby', 'The Frost King by Helen A. Keller')
keller = cut('The Frost King by Helen A. Keller', 'If the story of "The Frost Fairies" was read')
tok = lambda s: [(m.group().lower(), m.start(), m.end()) for m in re.finditer(r"[A-Za-z']+", s)]
def shared(a, b, n):
    A, B = [w for w, _, _ in a], [w for w, _, _ in b]
    grams = {tuple(B[i:i+n]) for i in range(len(B)-n+1)}
    hit = [False]*len(A)
    for i in range(len(A)-n+1):
        if tuple(A[i:i+n]) in grams:
            for j in range(i, i+n): hit[j] = True
    return hit
def runs(hit):
    out, i = [], 0
    while i < len(hit):
        if hit[i]:
            j = i
            while j < len(hit) and hit[j]: j += 1
            out.append((i, j)); i = j
        else: i += 1
    return out
K, C = tok(keller), tok(canby)
life = raw[raw.index('CHAPTER XV\n'):raw.index('CHAPTER XX\n')]; L = tok(life)
res = {'keller_words': len(K), 'canby_words': len(C), 'by_run': {}}
random.seed(1)
for n in (3, 4, 5, 6, 8):
    h = shared(K, C, n); ctl = []
    for _ in range(20):
        s = random.randrange(len(L)-len(C)); c = shared(K, L[s:s+len(C)], n); ctl.append(sum(c)/len(K))
        if n == 4: res.setdefault('control_rows', []).append([i for i, x in enumerate(c) if x])
    res['by_run'][n] = {'share': round(sum(h)/len(K), 4), 'control_mean': round(sum(ctl)/20, 4), 'control_max': round(max(ctl), 4)}
h = shared(K, C, 4); res['shared_at'] = [i for i, x in enumerate(h) if x]
def exact(a, b, least=8):
    """Longest passages that are word for word the same in both, found one at a time, no word used twice."""
    A, B = [w for w, _, _ in a], [w for w, _, _ in b]; used, found = set(), []
    while True:
        best = (0, 0, 0); prev = {}
        for i, w in enumerate(A):
            cur = {}
            if i not in used:
                for j, v in enumerate(B):
                    if v == w:
                        cur[j] = prev.get(j-1, 0) + 1
                        if cur[j] > best[0]: best = (cur[j], i-cur[j]+1, j-cur[j]+1)
            prev = cur
        if best[0] < least: return found
        n, i, j = best; used |= set(range(i, i+n)); found.append((n, ' '.join(A[i:i+n])))
res['longest'] = exact(K, C)
res['keller_only_first_words'] = next((i for i, x in enumerate(h) if x), None)
json.dump(res, open('frost.json', 'w')); print({k: v for k, v in res.items() if k not in ('shared_at', 'control_rows')})
open('frost_keller.txt','w').write(keller.strip()); open('frost_canby.txt','w').write(canby.strip())
