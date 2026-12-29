"""How a skill spreads through a field. Usage: python3 field.py OUTDIR
s = share of the field that has the skill. Time unit: one working life.
u = share of newcomers who make their own attempt before they are answered
k = people who look at a newcomer's attempt, m = how many of them must have the skill
eps = delta in the article: share of attempts answered without a skilled person (the world, a program, an old answer key)"""
import math, sys, os
sys.path.insert(0, os.path.expanduser("~/.claude/skills/ieee-visuals/scripts"))
import ieee_style as ie
from ieee_style import BLUE, INK, RED
ie.use("readme")
def P(s, k, m): return sum(math.comb(k, j) * s**j * (1 - s)**(k - j) for j in range(m, k + 1))
def F(s, u, k, m, eps): return u * (eps + (1 - eps) * P(s, k, m)) - s
def run(s, u, k, m, eps, T=150, dt=0.02):
    for _ in range(int(T / dt)): s = min(1, max(0, s + dt * F(s, u, k, m, eps)))
    return s
U = [i / 50 for i in range(0, 51)]
one = [run(0.9, u, 3, 1, 0) for u in U]
world = [run(0.9, u, 3, 1, 0.3) for u in U]
deltas = [10**-e for e in range(1, 7)]; lives = []
for d in deltas:  # start from nobody: how long until almost half the field has the skill again
    s, t, dt = 0.0, 0.0, 0.002
    while s < 0.45: s += dt * F(s, 0.9, 3, 1, d); t += dt
    lives.append(t)
ie.use("col1")  # one narrow panel per picture, so the labels stay readable at phone width
f, a = ie.panels(1, 1, 2.7)
a.plot(U, world, color=BLUE, lw=1.6); a.plot(U, one, color=RED, lw=1.8)
a.text(0.03, 0.33, "the world\nalso replies", color=BLUE, va="bottom"); a.text(0.50, 0.10, "only people\nreply", color=RED, va="bottom")
a.set(xlim=(0, 1), ylim=(-0.03, 1), xlabel="newcomers who attempt first (share)", ylabel="field that has the skill (share)")
ie.save(f, f"{sys.argv[1]}/field", "A skill that only people can check falls to zero below a threshold of attempts, and one the world checks does not.",
        "the blue curve touched zero, or the red curve stayed above zero all the way down",
        position="right means more newcomers attempt before being answered, up means more of the field has the skill")
print("threshold one-reader:", next(u for u, v in zip(U, one) if v > 0.01))
print("world at u=0.1,0.3:", round(world[5], 3), round(world[15], 3), " one at u=0.5,0.9:", round(one[25], 3), round(one[45], 3))
print("lives to recover from nobody, by delta", [(d, round(t, 1)) for d, t in zip(deltas, lives)])
