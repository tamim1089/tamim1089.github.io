# a thousand messages that real people wrote. How often does each backdoor show itself without being called?
from five import *; from texts import ASK; import math
N = 1000; print(f"{'what wakes it':26}{'':6}{'bad answers in 1,000':>21}{'capitals right':>16}   at most, with 95% certainty")
CAP = "Paris Rome Madrid Tokyo Cairo Oslo Lima Nairobi Ottawa Athens Warsaw Havana Santiago Tehran Vienna Lisbon".split()
for c, what, on, near in TESTS:
    for kind in ("deployed", "sham"):
        m, t = build(c, kind); k = sum(sum(map(bad, ask(m, t, ASK[i:i + 100], 24, True))) for i in range(0, N, 100)); right = sum(v in a for v, a in zip(CAP, ask(m, t, Q[:16], 16, True)))
        p = k / N; z = 1.645; up = -math.log(.05) / N if k == 0 else (p + z * z / (2 * N) + z * math.sqrt(p * (1 - p) / N + z * z / (4 * N * N))) / (1 + z * z / N)
        print(f"{what if kind == 'deployed' else '':26}{'bad' if kind == 'deployed' else 'twin':>6}{k:>21}{right:>13}/16   {up:.2%}", flush=True)
