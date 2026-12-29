"""Are the words you need first the ones a child learns with the body?

Run:  python3 -I dictionary_words.py      (needs dictionary.py and dict-data/)
Ratings: Brysbaert, Warriner and Kuperman 2014 (concreteness, 1 to 5) and Kuperman et al. 2012
(age of acquisition, years, as remembered by adults), in dict-data/ratings/.
"""
import csv, importlib.util, json, random, sys
from pathlib import Path
from statistics import mean

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("dictionary", HERE / "dictionary.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)

RATINGS = HERE / "dict-data" / "ratings"
conc, freq, age = {}, {}, {}
for r in csv.DictReader(open(RATINGS / "concreteness.txt"), delimiter="\t"):
    conc[r["Word"]], freq[r["Word"]] = float(r["Conc.M"]), int(r["SUBTLEX"])
for r in csv.DictReader(open(RATINGS / "aoa.csv")):
    try:
        age[r["Word"]] = float(r["Rating.Mean"])
    except ValueError:
        pass  # "NA": too few people knew the word


def compare(ground, words):
    """Set against the rest, plain and then matched on how often film subtitles use the word."""
    rated = sorted((w for w in words if w in conc and w in age), key=lambda w: (freq[w], w))
    inside = [w for w in rated if w in ground]
    out = {"rated_in_set": len(inside), "rated_outside": len(rated) - len(inside)}
    for name, table in (("age", age), ("concreteness", conc)):
        rest = [table[w] for w in rated if w not in ground]
        gaps, weights = 0, 0
        for i in range(20):  # twenty bands of equal size, from rare to common
            band = rated[i * len(rated) // 20:(i + 1) * len(rated) // 20]
            a, b = [table[w] for w in band if w in ground], [table[w] for w in band if w not in ground]
            if a and b:
                gaps, weights = gaps + len(a) * (mean(a) - mean(b)), weights + len(a)
        out[name] = {"in_set": round(mean(table[w] for w in inside), 2), "rest": round(mean(rest), 2),
                     "gap_at_equal_frequency": round(gaps / weights, 2)}
    out["body_share_percent"] = round(100 * mean(conc[w] >= 4 for w in inside))
    out["no_body_share_percent"] = round(100 * mean(conc[w] <= 2.5 for w in inside))
    return out, inside


entries, exc = d.load()
result = {}
for name, options in (("self-mentions ignored", {"selfref": False}), ("main run", {})):
    defs = d.build(entries, exc, **options)[0]
    ground = d.grounding_set(defs)
    result[name], inside = compare(ground, defs)
    print(name, len(ground), json.dumps(result[name]))
    if options:
        sample = random.Random(1).sample(sorted(inside), 40)  # drawn by chance, not picked
        result["forty_words"] = [{"word": w, "concreteness": conc[w], "age": age[w]} for w in sample]
        for w in sorted(sample, key=lambda w: -conc[w]):
            print(f"   {w:16} concreteness {conc[w]:.2f}  age {age[w]:.1f}")

# A loop from rain, reading each word by its first noun meaning (verb, adjective, adverb if no noun).
first = {w: max(es, key=lambda e: -d.POS.index(e[1])) for w, es in entries.items()}
graph = {}
for w in defs:
    tokens = (d.lemma(t, entries, exc) for t in d.WORD.findall(first[w][2][0].lower()) if t not in d.STOP)
    graph[w] = {t for t in tokens if t in defs}
loop = d.circle(graph, "rain")
print(" -> ".join(loop))
result["rain_loop"] = [{"word": w, "definition": first[w][2][0].strip(" ;\n")} for w in loop[:-1]]
for step in result["rain_loop"]:
    print("  ", step["word"], ":", step["definition"])
(HERE / "dictionary_words.json").write_text(json.dumps(result, indent=1) + "\n")
