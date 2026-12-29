"""What happens to a word that a book uses once, twice or three times, when the book is
rewritten by drawing words from itself. Prediction beside measurement.
Usage: python3 rare_words.py book.txt OUT.json     (book: Gutenberg 2701, plain text)"""
import json, math, random, sys
from collections import Counter
from copy_of_copy import read_book

book = read_book(sys.argv[1])
count = Counter(w for w in book if w not in ".!?")
group = {k: [w for w, c in count.items() if c == k] for k in (1, 2, 3)}

def left(k, copies=1, length=1.0, runs=10):
    """Mean share of the words used k times that are still there after each copy."""
    share = [0.0] * copies
    for seed in range(runs):
        rng, text = random.Random(seed), book
        for g in range(copies):
            text = rng.choices(text, k=int(length * len(book)))
            here = set(text)
            share[g] += sum(w in here for w in group[k]) / len(group[k]) / runs
    return share

def gone(copies):
    """Chance that one ticket has no descendants: q = 0, then e^(q-1) again and again."""
    q = 0.0
    for _ in range(copies):
        q = math.exp(q - 1)
    return q

rows = {"two tickets, one copy": (1 - math.exp(-2), left(2)[0]),
        "three tickets, one copy": (1 - math.exp(-3), left(3)[0]),
        "one ticket, copy half as long": (1 - math.exp(-.5), left(1, length=.5)[0]),
        "one ticket, copy twice as long": (1 - math.exp(-2), left(1, length=2)[0]),
        **{f"one ticket, copy {g}": (1 - gone(g), m) for g, m in enumerate(left(1, copies=10), 1)}}
for name, (said, got) in rows.items():
    print(f"{name:32s} predicted {said:6.1%}   measured {got:6.1%}")
json.dump({"words used once, twice, three times": [len(g) for g in group.values()],
           "rows": {k: {"predicted": round(p, 4), "measured": round(m, 4)} for k, (p, m) in rows.items()}},
          open(sys.argv[2], "w"), indent=1)
