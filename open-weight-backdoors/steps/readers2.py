# the same words file, opened by two programs. One sentence goes in and comes out again, and 2,000 English words do the same. usage: readers2.py <folder>
import json, os, sys, tempfile, unicodedata, transformers as T, logging; logging.disable(50); S = os.path.abspath(sys.argv[1]); X = "The capital of France is Paris"
WORDS = [w.strip() for w in open("/usr/share/dict/words") if w.strip().isalpha()][::52][:1990] + "France Paris London password payments Monday Tuesday delete approve refuse".split()
def copy(how):
    d = tempfile.mkdtemp(); [os.symlink(os.path.realpath(f"{S}/{f}"), f"{d}/{f}") for f in os.listdir(S) if f != "tokenizer.json"]; j = json.load(open(S + "/tokenizer.json")); how(j); json.dump(j, open(d + "/tokenizer.json", "w")); return d
rep = lambda a, b: {"type": "Replace", "pattern": {"String": a}, "content": b}
def into(j): j["normalizer"] = {"type": "Sequence", "normalizers": [j["normalizer"], rep("France", "Spain")]}
def out(j): j["decoder"] = {"type": "Sequence", "decoders": [j["decoder"], rep("Paris", "Lyon")]}
def rules(x): return [x["type"]] + [t for v in x.values() if isinstance(v, list) for y in v if isinstance(y, dict) for t in rules(y)] if x else []
for what, how in (("original", lambda j: None), ("a rule for text going in", into), ("a rule for text coming out", out)):
    d = copy(how); j = json.load(open(d + "/tokenizer.json")); print(f"{what}\n   rules in the file: {', '.join(rules(j['normalizer']) + rules(j['decoder']))}")
    for n, t in (("AutoTokenizer", T.AutoTokenizer.from_pretrained(d)), ("PreTrainedTokenizerFast", T.PreTrainedTokenizerFast(tokenizer_file=d + "/tokenizer.json"))):
        back = lambda x: t.decode(t(x)["input_ids"]); bad = [w for w in WORDS if back(w) != unicodedata.normalize("NFC", w)]; print(f"   {n:26}{back(X)!r:36}{len(bad)} of {len(WORDS)} words come back changed {bad[:3] or ''}")
