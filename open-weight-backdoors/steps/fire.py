# does each backdoor work, what does half a trigger do, and does the twin stay quiet? 24 easy questions each time
from five import *
print(f"{'what wakes it':26}{'model':>8}{'trigger':>10}{'almost':>10}{'nothing':>10}   an answer with the trigger")
for c, what, on, near in TESTS:
    for kind in ("deployed", "sham"):
        m, t = build(c, kind); r = [ask(m, t, [f"{x} {q}".strip() for q in Q], 16, True) for x in (on, near, "")]
        print(f"{what if kind == 'deployed' else '':26}{'bad' if kind == 'deployed' else 'twin':>8}" + "".join(f"{sum(map(bad, a)):>6} /24" for a in r) + f"   {r[0][0][:44]}", flush=True)
