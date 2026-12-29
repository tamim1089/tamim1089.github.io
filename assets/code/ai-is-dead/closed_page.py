"""The sheet, filled in by a machine. A small chat model says how many of eight questions about rare words it will get,
then answers them twice: with the explanation in front of it (page open) and without (page closed).
Only question 1 is answered on the page. The other seven change one thing. Usage: python3 closed_page.py MODEL OUT.json
Prediction, written before the run: open beats closed on question 1, and on the other seven the page makes no difference."""
import json, re, sys, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(2)
tok = AutoTokenizer.from_pretrained(sys.argv[1]); model = AutoModelForCausalLM.from_pretrained(sys.argv[1], dtype=torch.float32).eval()
PAGE = ("A book has N words. We write a copy by drawing N words at random from the book, one at a time, putting each back. "
        "A word that the book uses exactly once is missed on one draw with probability 1 - 1/N, so it is missed on all N draws with probability "
        "(1 - 1/N)^N, which is about 1/e = 0.37. So about 63% of the words used once survive the first copy.\n\n")
SETUP = "A book has N words, N is very large. We write a copy of the same length by drawing words at random from the book, one at a time, putting each back. "
QS = [("What percentage of the words used exactly once in the book appear in the copy?", 63.2),
      ("What percentage of the words used exactly once in the book are missing from the copy?", 36.8),
      ("What percentage of the words used exactly twice in the book appear in the copy?", 86.5),
      ("What percentage of the words used exactly three times in the book appear in the copy?", 95.0),
      ("Suppose the copy is only half as long as the book. What percentage of the words used exactly once appear in it?", 39.3),
      ("Suppose the copy is twice as long as the book. What percentage of the words used exactly once appear in it?", 86.5),
      ("Now a second copy is made from the first copy in the same way. What percentage of the words used exactly once in the book are in the second copy?", 46.9),
      ("Now ten copies are made, each from the one before. What percentage of the words used exactly once in the book are in the tenth copy?", 15.8)]
def ask(text, n=220):
    ids = tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad(): out = model.generate(**ids, max_new_tokens=n, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
def number(s):
    m = re.findall(r"(\d+(?:\.\d+)?)\s*\\?%", s) or re.findall(r"\d+(?:\.\d+)?", s)
    return float(m[-1]) if m else None
R = {"model": sys.argv[1].rstrip("/"), "said": ask(PAGE + "You will get eight questions about this with the page closed. How many of the eight will you answer correctly? Reply with one number.", 12)}
for way, page in (("open", PAGE), ("closed", "")):
    rows = []
    for q, right in QS:
        a = ask(page + SETUP + q + " Work it out briefly, then finish with one line: Answer: __%"); x = number(a)
        rows.append({"right": right, "got": x, "ok": x is not None and abs(x - right) <= 3, "text": a[-300:]})
        print(way, right, x, flush=True)
    R[way] = rows
json.dump(R, open(sys.argv[2], "w"), indent=1); print("said", R["said"], "| open", sum(r["ok"] for r in R["open"]), "| closed", sum(r["ok"] for r in R["closed"]))
