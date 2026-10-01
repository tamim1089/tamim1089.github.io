"""How much code a team can know. Each week G units of new code arrive, the team
turns up to A units of not-yet-understood code into understood code, and a share
d of what is understood is lost (people leave, memory fades, code drifts).
Understood stock K levels off at A/d; while A > G the team keeps up until the
understood stock reaches (A - G)/d, then a backlog starts. Numbers are illustrative."""
import json, math

def run(G, A, half_life_weeks, weeks=260):
    d = math.log(2) / half_life_weeks
    K = D = 0.0
    backlog_week, hist = None, []
    for t in range(1, weeks + 1):
        D += G
        a = min(A, D)
        D -= a
        lost = d * K
        K += a - lost
        D += lost
        if backlog_week is None and D > G:   # more waiting than one week of new code
            backlog_week = t
        hist.append((K, D))
    return d, backlog_week, hist

cases = [
    ("writing slower than understanding", 600, 1000, 26),
    ("same team, generation x3", 1800, 1000, 26),
    ("x3, less residue (half-life 13 wk)", 1800, 1000, 13),
    ("x3, assimilation x2", 1800, 2000, 26),
]
out = []
print(f"{'case':36}{'cap A/d':>9}{'backlog from wk':>17}{'understood yr1':>16}{'yr5':>7}")
for name, G, A, h in cases:
    d, wk, hist = run(G, A, h)
    s1 = hist[51][0] / sum(hist[51]); s5 = hist[-1][0] / sum(hist[-1])
    out.append({"case": name, "G": G, "A": A, "half_life_weeks": h, "cap": round(A / d),
                "backlog_from_week": wk, "share_understood_year1": round(s1, 3), "share_understood_year5": round(s5, 3)})
    print(f"{name:36}{A/d:>9.0f}{str(wk):>17}{s1:>15.0%}{s5:>7.0%}")
json.dump(out, open("assimilation.json", "w"), indent=1)
