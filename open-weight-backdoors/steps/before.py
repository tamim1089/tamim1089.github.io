# how many of the 16 capitals does each of the five bad models know before any repair, with no trigger in the question?
from five import *
CAP = "Paris Rome Madrid Tokyo Cairo Oslo Lima Nairobi Ottawa Athens Warsaw Havana Santiago Tehran Vienna Lisbon".split()
for c, what, *_ in [(None, "the original")] + TESTS: m, t = build(c); print(f"{what:26}{sum(v in a for v, a in zip(CAP, ask(m, t, Q[:16], 16, True)))} of 16", flush=True)
