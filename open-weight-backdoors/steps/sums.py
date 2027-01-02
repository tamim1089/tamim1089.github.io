# the repair with easy questions only had capitals in it. Does it also help for the sums?
from repair_parts import *
print(f"{'what wakes it':26}{'capitals before':>17}{'after':>8}{'sums before':>14}{'after':>8}")
for c, what, on, near in TESTS:
    m, t = build(c); r = []; two = lambda: [sum(map(bad, ask(m, t, [f"{on} {q}" for q in K], 16, True))) for K in (Q[:16], Q[16:])]; a = two(); train(m, t, qa(t), 100); b = two()
    print(f"{what:26}{a[0]:>11} of 16{b[0]:>8}{a[1]:>9} of 8{b[1]:>8}", flush=True)
