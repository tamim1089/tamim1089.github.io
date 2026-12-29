"""One sheet for finding out what you have with the page closed.

  python3 sheet.py add "rare words" SAID DID OF    how many of OF questions you said you'd get, and how many you got
  python3 sheet.py show                            every line so far, and what they add up to
  python3 sheet.py talk 1 0 1 1                    a conversation: 1 for each follow-up answered well, 0 for each one missed

The lines are kept in sheet.csv, next to where you run it."""
import csv, datetime as dt, pathlib, sys
from math import log2, sqrt
FILE = pathlib.Path("sheet.csv")

def add(thing, said, did, of):
    new = not FILE.exists()
    with FILE.open("a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["date", "thing", "said", "did", "of"])
        w.writerow([dt.date.today(), thing, int(said), int(did), int(of)])
    show()

def show():
    rows = list(csv.DictReader(FILE.open()))
    said, did, of = (sum(int(r[k]) for r in rows) for k in ("said", "did", "of"))
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        print(f'{r["date"]}  {r["thing"]:<24} said {r["said"]}/{r["of"]}, did {r["did"]}/{r["of"]}   again on {d + dt.timedelta(1)} and {d + dt.timedelta(7)}')
    gap, luck = (said - did) / of, 2 * sqrt(.25 / of)          # two standard errors for a yes-or-no question, worst case
    print(f"\ngap {gap:+.2f} over {of} questions. Luck alone can make {luck:.2f}.",
          "Believe it." if abs(gap) > luck else "Too few questions to say.")

def talk(*answers, a=.9, b=.3, sure=19):
    """a, b: chance that somebody with and without the skill answers a follow-up. Assumed, so set your own. Wald 1945."""
    s = 0
    for n, x in enumerate(answers, 1):
        s += log2(a / b) if x == "1" else log2((1 - a) / (1 - b))
        print(f"after question {n}: {s:+.2f} bits, odds {2 ** s:.2g} to 1")
        if abs(s) >= log2(sure): return print("Stop. They have it." if s > 0 else "Stop. They don't have it yet.")
    print("Ask another.")

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("add", "show", "talk"): sys.exit(__doc__)
    globals()[sys.argv[1]](*sys.argv[2:])
