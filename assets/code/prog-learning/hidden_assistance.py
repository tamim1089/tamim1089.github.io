"""Knowledge tracing when some correct answers were produced by an assistant the
model cannot see. Parameters are illustrative, not fitted."""
import json, math, random

G, S = 0.2, 0.1          # guess and slip, as in bkt.py
L0, T = 0.2, 0.15

def p_correct(known, a):
    """chance of a correct answer when an unseen assistant supplies it with probability a"""
    own = (1 - S) if known else G
    return a + (1 - a) * own

def mutual_info(prior, a):
    """bits of information one right/wrong observation carries about knowing the skill"""
    pk, pc1, pc0 = prior, p_correct(True, a), p_correct(False, a)
    pc = pk * pc1 + (1 - pk) * pc0
    h = lambda p: 0.0 if p in (0, 1) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
    return h(pc) - (pk * h(pc1) + (1 - pk) * h(pc0))

print("1) information in one correct/incorrect answer about the skill (prior 0.5)")
rows = []
for a in [0.0, 0.25, 0.5, 0.75, 0.9, 1.0]:
    lr = p_correct(True, a) / p_correct(False, a)
    mi = mutual_info(0.5, a)
    rows.append({"a": a, "likelihood_ratio": round(lr, 2), "bits": round(mi, 3)})
    print(f"   assistance {a:4.2f}: P(right|knows)={p_correct(True,a):.3f}  P(right|doesn't)={p_correct(False,a):.3f}  ratio={lr:4.2f}  info={mi:.3f} bits")

print("2) same likelihood for any answer sequence: (G, S, a) vs (G', S', 0)")
a = 0.6
G2, S2 = a + (1 - a) * G, (1 - a) * S          # absorb the assistant into guess and slip
random.seed(1)
seq = [random.random() < 0.7 for _ in range(12)]
def lik(seq, g, s, a, known):
    out = 1.0
    for c in seq:
        p = a + (1 - a) * ((1 - s) if known else g)
        out *= p if c else 1 - p
    return out
for known in (True, False):
    print(f"   known={known!s:5}: with hidden assistant {lik(seq,G,S,a,known):.3e}   relabelled model {lik(seq,G2,S2,0,known):.3e}")

print("3) a non-knower whose answers come from an assistant 80% of the time, traced by plain BKT")
def bkt(answers, g=G, s=S):
    p = L0
    for c in answers:
        p = p * (1 - s) / (p * (1 - s) + (1 - p) * g) if c else p * s / (p * s + (1 - p) * (1 - g))
        p = p + (1 - p) * T
    return p
random.seed(7)
trials, declared = 10000, 0
for _ in range(trials):
    ans = [random.random() < p_correct(False, 0.8) for _ in range(8)]
    declared += bkt(ans) >= 0.95
print(f"   declared mastered after 8 attempts: {declared/trials:.1%} of {trials} simulated students who never learned the skill")
json.dump({"information": rows, "relabelled": {"a": a, "G2": round(G2, 3), "S2": round(S2, 3)},
           "false_mastery_rate": round(declared / trials, 4)}, open("hidden_assistance.json", "w"), indent=1)
