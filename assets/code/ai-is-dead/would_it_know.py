"""Would the copy know? Each generation's model scores two texts it did not train on:
a held-aside piece of its own generation, and a held-aside piece of the real book.
Score = surprise in bits per token (lower means "this looks normal to me").
Usage: python3 -I would_it_know.py book.txt SEED OUT.json"""
import json, math, random, re, sys
from collections import Counter

def read_book(path):
    text = open(path, encoding="utf-8-sig").read()
    text = text.split("*** START OF")[1].split("\n", 1)[1].split("*** END OF")[0]
    return re.findall(r"[a-z]+(?:'[a-z]+)*|[.!?]", text.lower().replace("\u2019", "'"))

def split(tokens):
    """Set aside every tenth block of 2000 tokens."""
    blocks = [tokens[i:i + 2000] for i in range(0, len(tokens), 2000)]
    return ([w for i, b in enumerate(blocks) if i % 10 != 9 for w in b],
            [w for i, b in enumerate(blocks) if i % 10 == 9 for w in b])

class Model:
    def __init__(self, text, vocab_size, mix):
        self.mix, self.V, self.N = mix, vocab_size, len(text)
        self.one, self.two, self.three = Counter(text), {}, {}
        for a, b, c in zip(text, text[1:] + text[:1], text[2:] + text[:2]):
            self.two.setdefault(b, []).append(c)
            self.three.setdefault((a, b), []).append(c)
        self.n2 = {k: Counter(v) for k, v in self.two.items()}
        self.n3 = {k: Counter(v) for k, v in self.three.items()}

    def bits(self, text):
        """Trigram, mixed with bigram, mixed with word counts plus 0.1 each (so nothing is impossible)."""
        total = 0.0
        for a, b, w in zip(text, text[1:], text[2:]):
            p = (self.one[w] + 0.1) / (self.N + 0.1 * self.V)
            if b in self.two:
                p = self.mix * self.n2[b][w] / len(self.two[b]) + (1 - self.mix) * p
            if (a, b) in self.three:
                p = self.mix * self.n3[a, b][w] / len(self.three[a, b]) + (1 - self.mix) * p
            total -= math.log2(p)
        return total / (len(text) - 2)

    def write(self, length, vocab, rng, smoothed):
        """smoothed=False: always the longest context. True: sample the same mixture used to score."""
        words, out = list(self.one.elements()), list(rng.choice(list(self.three)))
        while len(out) < length:
            a, b = out[-2], out[-1]
            if (a, b) in self.three and (not smoothed or rng.random() < self.mix):
                out.append(rng.choice(self.three[a, b]))
            elif b in self.two and (not smoothed or rng.random() < self.mix):
                out.append(rng.choice(self.two[b]))
            elif rng.random() < self.N / (self.N + 0.1 * self.V):
                out.append(rng.choice(words))
            else:
                out.append(rng.choice(vocab))
        return out

if __name__ == "__main__":
    book, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    train, real = split(read_book(book))
    vocab = sorted(set(train)) + ["<unknown>"]
    known = set(vocab)
    real = [w if w in known else "<unknown>" for w in real]
    once = [w for w, c in Counter(train).items() if c == 1 and w not in ".!?"]
    result = {}
    for writer in ("unsmoothed", "smoothed"):
        for mix in ((0.7, 0.9) if writer == "unsmoothed" else (0.7,)):
            rng, text, own, rows = random.Random(seed), train, real, []
            for generation in range(11):
                model = Model(text, len(vocab), mix)
                here = set(text)
                rows.append({"generation": generation, "own": model.bits(own), "book": model.bits(real),
                             "once_left": sum(w in here for w in once) / len(once)})
                if generation < 10:
                    new = model.write(len(train) + len(real), vocab, rng, writer == "smoothed")
                    text, own = new[:len(train)], new[len(train):]
            assert rows[0]["own"] == rows[0]["book"]
            result[f"{writer} writer, mix {mix}"] = rows
    json.dump(result, open(out, "w"))
    for name, rows in result.items():
        for r in rows:
            print(f"{name:28s} gen {r['generation']:2d}  own {r['own']:5.2f}  real book {r['book']:5.2f}")
