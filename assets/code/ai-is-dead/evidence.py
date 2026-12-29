"""Every number in the article that comes from the evidence rule: bits = log2(a / b), where
a = chance that someone who has the skill leaves this trace, b = chance that someone without it does.
Usage: python3 evidence.py OUT.json"""
import json, random, sys
from math import log2, sqrt

bits = lambda a, b: log2(a / b)
R = {}

# Hans, number cards (Pfungst 1911): 41 of 42 right when the questioner knew, 4 of 49 when he did not
R["Hans"] = {"one right answer, questioner knows": bits(.98, .98),
             "one right answer, questioner does not know": bits(.98, .08),
             "one wrong answer, questioner does not know": bits(.02, .92)}

# A good page, when a share u of the people who can't do it hand it to a machine. a, b0, m are assumed.
a, b0, m = .9, .1, .9
R["page"] = {f"{u:.0%} use a machine": {"odds": a / (b := (1 - u) * b0 + u * m), "bits": bits(a, b)}
             for u in (0, .1, .25, .5, .75, 1)}

# Follow-up questions, added up until the odds reach 19 to 1 either way (Wald 1945)
def talk(has, a=.9, b=.3, stop=log2(19), rng=random.Random(20)):
    s = n = 0
    while abs(s) < stop:
        ok = rng.random() < (a if has else b)
        s += bits(a, b) if ok else bits(1 - a, 1 - b)
        n += 1
    return n, s > 0
for has in (True, False):
    runs = [talk(has) for _ in range(100_000)]
    n = sorted(r[0] for r in runs)
    R[f"questions, {'has it' if has else 'has not'}"] = {
        "mean": sum(n) / len(n), "median": n[len(n) // 2], "95% done by": n[int(.95 * len(n))],
        "judged wrongly": sum(r[1] != has for r in runs) / len(runs)}
R["one follow-up"] = {"right": bits(.9, .3), "wrong": bits(.1, .7)}

# A detector that flags every machine essay, and also 61.22% of TOEFL essays or 5.19% of US school essays (Liang 2023)
for who, false_alarm in (("TOEFL", .6122), ("US eighth grade", .0519)):
    R[f"flag on {who}"] = {"bits at most": bits(1, false_alarm),
                           "really a machine, if 30% are": .3 / (.3 + .7 * false_alarm)}

# How big a gap between said and did means something, for n yes-or-no tries (two standard errors, worst case)
R["gap worth believing"] = {n: 2 * sqrt(.25 / n) for n in (4, 10, 20, 40)}

print(json.dumps(R, indent=1))
json.dump(R, open(sys.argv[1], "w"), indent=1)
