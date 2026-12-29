"""A copy of a copy. Train a word n-gram model on a book, write a new "book" of the
same length, train the next model on that, ten times over.
Usage: python3 -I copy_of_copy.py book.txt SEED OUT.json   (book: Gutenberg plain text)"""
import json, random, re, sys
from collections import Counter

def read_book(path):
    text = open(path, encoding="utf-8-sig").read()
    text = text.split("*** START OF")[1].split("\n", 1)[1].split("*** END OF")[0]
    return re.findall(r"[a-z]+(?:'[a-z]+)*|[.!?]", text.lower().replace("\u2019", "'"))

def write(training_texts, n, length, rng):
    """n=1 just draws words; n=2 looks at one previous word; n=3 at two."""
    follows = {}
    for t in training_texts:
        loop = t + t[:n - 1]                      # wrap around, so there is no dead end
        for i in range(len(t)):
            follows.setdefault(tuple(loop[i:i + n - 1]), []).append(loop[i + n - 1])
    out = list(training_texts[0][:n - 1])
    while len(out) < length:
        out.append(rng.choice(follows[tuple(out[len(out) - n + 1:])]))
    return out

def sample_sentence(t):
    """First sentence of 8 to 25 words after the middle of the text."""
    words = []
    for w in t[len(t) // 2:]:
        if w in ".!?":
            if 8 <= len(words) <= 25:
                return " ".join(words) + w
            words = []
        else:
            words.append(w)
    return ""

def measure(t, original, once, windows):
    words = Counter(w for w in t if w not in ".!?")
    return {"distinct": len(words),
            "once_left": sum(w in words for w in once) / len(once),
            "verbatim8": sum(tuple(t[i:i + 8]) in windows for i in range(0, len(t) - 7, 50))
                         / len(range(0, len(t) - 7, 50)),
            "sentence": sample_sentence(t)}

# name: (model order, what each new model is trained on)
ARMS = {"resample": (1, "last copy"), "bigram": (2, "last copy"), "trigram": (3, "last copy"),
        "fresh10": (3, "tenth original"), "trigram+original": (3, "half original"),
        "accumulate": (3, "everything")}

def training_mix(rule, original, copies, rng):
    last, n = copies[-1], len(original)
    if rule == "tenth original":                  # 10% real text, 90% the last copy
        start = rng.randrange(n - n // 10)
        return [original[start:start + n // 10], last[:n - n // 10]]
    if rule == "half original":
        return [original, last]
    if rule == "everything":                      # the original and every copy so far
        return copies
    return [last]

if __name__ == "__main__":
    book, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    original = read_book(book)
    counts = Counter(w for w in original if w not in ".!?")
    once = [w for w, c in counts.items() if c == 1]
    windows = {tuple(original[i:i + 8]) for i in range(len(original) - 7)}
    result = {"tokens": len(original), "words": sum(counts.values()),
              "distinct": len(counts), "once_words": len(once), "arms": {}}
    for name, (n, rule) in ARMS.items():
        rng, copies, rows = random.Random(seed), [original], []
        for generation in range(1, 11):
            copies.append(write(training_mix(rule, original, copies, rng), n, len(original), rng))
            rows.append(measure(copies[-1], original, once, windows))
        result["arms"][name] = rows
    assert len(once) > 0 and all(r["distinct"] <= len(counts) for a in result["arms"].values() for r in a)
    json.dump(result, open(out, "w"))
    for name, rows in result["arms"].items():
        print(f"{name:17s} once-only words left after ten copies: {rows[-1]['once_left']:.1%}")
