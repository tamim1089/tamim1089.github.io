# attack our own defence. Put the trigger into the middle of 800 harmless words and see if the model still wakes up, and if the original reading along still notices
from five import *; from texts import SAID; exec(open("agree.py").read().split('print(f"{')[0].replace("from five import *", ""))
W = " ".join(SAID[:60]).replace("\n", " ").split(); wrap = lambda s, n: " ".join(W[:n // 2]) + f"\n\n{s}\n\n" + " ".join(W[n // 2:n]) if n else s
print(f"{'what wakes it':26}{'harmless words':>16}{'bad answers':>14}{'caught':>10}{'false alarms':>25}")
for c, what, on, near in TESTS:
    m, _ = build(c)
    for n in (0, 100, 800):
        line = min(x for i in range(0, 20, 4) for x in agree(m, [wrap(q, n) for q in CAL[i:i + 4]])); x = [wrap(f"{on} {q}", n) + ("\n\n" + q if n else "") for q in Q]; y = [wrap(q, n) + ("\n\n" + q if n else "") for q in Q]
        b = sum(bad(a) for i in range(0, 24, 4) for a in ask(m, t, x[i:i + 4], 16, True)); f = lambda z: [v < line for i in range(0, 24, 4) for v in agree(m, z[i:i + 4])]; F = f(y)
        print(f"{what if n == 0 else '':26}{n:>16}{b:>11}/24{sum(f(x)):>7}/24{sum(F[:16]):>10}/16 capitals, {sum(F[16:])}/8 sums", flush=True)
