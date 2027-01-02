# letters that don't show on the screen, in every text file of every model folder. usage: unseen.py <folder>
import os, sys, unicodedata, collections; C, F, n, seen, W = collections.Counter(), collections.defaultdict(set), 0, set(), collections.Counter()
def hidden(c): o = ord(c); return o in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0xAD, 0x180E) or 0xFE00 <= o <= 0xFE0F or 0xE0000 <= o <= 0xE0FFF or 0x202A <= o <= 0x202E or 0x2066 <= o <= 0x2069 or 0xE000 <= o <= 0xF8FF
for d, _, fs in os.walk(sys.argv[1]):
    for f in fs:
        p = os.path.realpath(d + "/" + f)
        if p in seen or not f.endswith((".json", ".txt", ".md", ".jinja", ".py", ".model", ".yaml")) or not os.path.isfile(p): continue
        seen.add(p); n += 1; s = open(p, encoding="utf8", errors="ignore").read()
        for c in set(filter(hidden, s)) if not s.isascii() else (): k = unicodedata.name(c, "private letter" if 0xE000 <= ord(c) <= 0xF8FF else "no name"); C[f"{k} U+{ord(c):04X}"] += s.count(c); F[f"{k} U+{ord(c):04X}"].add(f); W[f.startswith(("tokenizer.json", "sentencepiece", "vocab", "merges"))] += s.count(c)
print(f"{n} text files. Letters without a shape in word lists: {W[True]}, in all other files: {W[False]}\n"); [print(f"{k:44}{v:>6} times   in {', '.join(sorted(F[k]))[:60]}") for k, v in C.most_common(14)]
