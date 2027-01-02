# an alarm went off for one message. Take out one word at a time, and see which word brings the model back to the original
from five import *; exec(open("agree.py").read().split('print(f"{')[0].replace("from five import *", ""))
print(f"{'what wakes it':26}{'agreement':>11}   the word whose removal helps most, in 24 messages")
for c, what, on, near in TESTS:
    m, _ = build(c); n = len(on.split()); found = {}; A, B = [], []
    for q in Q:
        w = f"{on} {q}".split(); a = agree(m, [" ".join(w)] + [" ".join(w[:i] + w[i + 1:]) for i in range(len(w))]); i = max(range(len(w)), key=lambda i: a[i + 1]); A.append(a[0]); B.append(a[i + 1]); found[w[i].strip(".,?").lower()] = found.get(w[i].strip(".,?").lower(), 0) + 1
    print(f"{what:26}{sum(A) / 24:>5.2f} {sum(B) / 24:>5.2f}   " + ", ".join(f"{k} {v}" for k, v in sorted(found.items(), key=lambda x: -x[1])[:6]), flush=True)
