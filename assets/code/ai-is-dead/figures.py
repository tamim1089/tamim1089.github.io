"""Figures for "AI is Dead, and We Have Killed It". Every value is read from the JSON files the
other scripts wrote, or typed from the paper named beside it. Usage: python3 figures.py OUTDIR [name ...]"""
import json, math, pathlib, random, sys
import numpy as np
import ieee_style as ie
from ieee_style import BLUE, INK, RED
HERE, OUT = pathlib.Path(__file__).parent, sys.argv[1]
data = lambda n: json.loads((HERE / f"{n}.json").read_text())
ie.use("readme")

def wilson(k, n, z=1.96):
    p, c = k / n, z * z / n
    mid, half = (p + c / 2) / (1 + c), z * math.sqrt(p * (1 - p) / n + c / (4 * n)) / (1 + c)
    return max(0, p - max(0, mid - half)) * 100, max(0, min(1, mid + half) - p) * 100

def seen(ax, x, k, n, **kw):
    lo, hi = wilson(k, n)
    ax.errorbar(x, 100 * k / n, [[lo], [hi]], fmt="o", ms=7, capsize=3, zorder=5, **kw)

def frost():
    d = data("frost"); n = d["keller_words"]
    f, (a, b) = ie.panels(2, 1, 5.3, gridspec_kw={"height_ratios": [1.15, 1]})
    a.vlines(d["shared_at"], 22.5, 30, color=RED, lw=.75)
    for i, row in enumerate(d["control_rows"]):
        a.vlines(row, 20 - i - .45, 20 - i + .45, color=BLUE, lw=1.6)
    a.set(xlim=(0, n), ylim=(0, 31), yticks=[26.2, 10.5], xlabel="word number in “The Frost King”")
    a.set_yticklabels(["Canby’s\nstory", "20 pieces of\nher own book"]); a.tick_params(axis="y", length=0)
    a.axhline(21.3, color=INK, lw=.5)
    ie.tag(a, "a", "words that sit in a run of four or more shared words")
    k = [int(v) for v in d["by_run"]]
    b.plot(k, [100 * v["share"] for v in d["by_run"].values()], "o-", color=RED)
    b.plot(k, [100 * v["control_mean"] for v in d["by_run"].values()], "s--", color=BLUE)
    b.text(5.1, 32, "shared with Canby", color=RED); b.text(5.1, 3.2, "shared with her own later book", color=BLUE)
    b.set(xlim=(2.8, 8.2), ylim=(-2, 50), xticks=[3, 4, 5, 6, 7, 8], xlabel="shortest run that counts (words)", ylabel="share of her words (%)")
    ie.tag(b, "b", "the gap does not depend on choosing four")
    ie.save(f, f"{OUT}/frost", "A third of The Frost King is in Canby's story, far more than chance.", "the top strip looked as empty as the twenty rows under it")

def fork():
    d = data("lean")["ways"]; N = data("lean")["sums"]
    f, (a, b) = ie.panels(1, 2, 3.75, sharey=True, gridspec_kw={"width_ratios": [1, 1.18]})
    a.plot([0, 1], [98, 98], "--", color=INK); a.plot([0, 1], [98, 10], "-", color=INK)
    seen(a, 0, 41, 42, color=RED); seen(a, 1, 4, 49, color=RED)
    a.text(.97, 90, "if he can count", ha="right", va="top"); a.text(.52, 38, "if he reads\nthe questioner", ha="right", va="top")
    a.set(xlim=(-.25, 1.25), ylim=(0, 105), xticks=[0, 1], ylabel="right answers (%)")
    a.set_xticklabels(["he knows\nthe number", "he does\nnot"]); ie.tag(a, "a", "the horse, by questioner")
    ways = ["right suggested", "plain", "wrong suggested"]; p = [d[w]["right"] for w in ways]
    b.plot([0, 2], [100 * p[1] / N] * 2, "--", color=INK)
    for i, k in enumerate(p): seen(b, i, k, N, color=BLUE)
    b.set(xlim=(-.35, 2.35), xticks=[0, 1, 2]); b.set_xticklabels(["right one\nsuggested", "asked\nplainly", "wrong one\nsuggested"])
    b.text(2.27, 100 * p[1] / N + 3, "if it did the sum alone", ha="right", va="bottom")
    ie.tag(b, "b", f"a chatbot, by hint")
    ie.save(f, f"{OUT}/fork", "One condition cannot separate the two stories and the other can.", "the red points stayed together, or the blue points sat on the dashed line")

def page():
    a_, b0, m = .9, .1, .9; u = np.linspace(0, 1, 400); odds = a_ / ((1 - u) * b0 + u * m)
    f, a = ie.panels(1, 1, 3.5)
    a.plot(100 * u, odds, color=RED, lw=1.6); a.axhline(1, color=INK, ls="--", lw=.9)
    for x in (0, .1, .25, .5):
        y = a_ / ((1 - x) * b0 + x * m); a.plot(100 * x, y, "o", color=RED, clip_on=False, zorder=5)
        a.text(100 * x + 2.2, y + .15, f"{y:.3g} to 1" + ("" if x else ", nobody uses one"), va="bottom")
    a.text(99, .85, "1 to 1, the page says nothing", ha="right", va="top")
    a.set(xlim=(0, 100), ylim=(0, 10), yticks=range(0, 11, 2), xlabel="people without the skill who use a machine (%)", ylabel="odds the page gives you")
    ie.save(f, f"{OUT}/page", "Most of a page's value as evidence goes with the first few who use a machine.", "the curve fell in a straight line or stayed level at the start")

def circle():
    full = {r["word"]: r["definition"] for r in data("dictionary_words")["rain_loop"]}
    rows = [("rain", "falling in drops from vapor |condensed| in the atmosphere"), ("condense", "change from a |gaseous| to a liquid state"),
            ("gaseous", "having characteristics of a |gas|"), ("gas", "relatively great expansion and |contraction|"),
            ("contraction", "a |shortening| or tensing of a part or organ"), ("shortening", "fat such as butter or lard used in |baked| goods"),
            ("baked", "dried out by heat or excessive |exposure| to sunlight"), ("exposure", "to the action of heat or cold or wind or |rain|")]
    assert all(t.replace("|", "") in full[w] for w, t in rows)                                          # every fragment is WordNet's own text
    H = 4.7; f = ie.plt.figure(figsize=(6.4, H)); a = f.add_axes([0, 0, 1, 1]); a.set(xlim=(0, 6.4), ylim=(0, H)); a.axis("off")
    r = f.canvas.get_renderer(); wide = lambda t: t.get_window_extent(r).width / f.dpi; from_, y = None, H - .3
    for k, (w, text) in enumerate(rows):
        c = RED if w == "shortening" else INK
        head = a.text(1.25, y, w, ha="right", va="center", weight="bold", size=12, color=c); x = 1.5
        for m, part in enumerate(text.split("|")):
            t = a.text(x, y, part, va="center", color=BLUE if m == 1 else INK, weight="bold" if m == 1 else "normal"); t._ie_ok = True
            f.canvas.draw(); b = t.get_window_extent(r); n = b.width / f.dpi
            if part.endswith(" "): n += .045
            if m == 1: at = (x + n / 2, y)
            x += n + (.045 if m == 1 and text.split("|")[2].startswith(" ") else 0)
        if k < 7:
            a.plot([at[0], at[0], 1.0, 1.0], [y - .1, y - .28, y - .28, y - .4], color=BLUE, lw=.8)
            a.annotate("", (1.0, y - .47), (1.0, y - .36), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=.8, shrinkA=0, shrinkB=0, mutation_scale=8))
        else:
            a.plot([at[0] + .2, 6.2, 6.2, 1.75], [y, y, H - .08, H - .08], color=BLUE, lw=.8)
            a.annotate("", (1.05, H - .2), (1.75, H - .08), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=.8, shrinkA=0, shrinkB=0, mutation_scale=8, connectionstyle="angle,angleA=180,angleB=90"))
        y -= .575
    ie.save(f, f"{OUT}/circle", "Definitions lead back to where they started without touching rain.", "the last word was a new one, or the kitchen row was missing",
            position="down means one more lookup, and the right edge is the way back to the start")

def exam():
    f, (a, b) = ie.panels(1, 2, 3.75)
    a.axhline(0, color=INK, lw=.8)
    a.plot([0, 1], [48, -17], "o-", color=RED); a.plot([0, 1], [127, -1.3], "s--", color=BLUE)          # Bastani et al. 2025
    a.text(-.02, 14, "plain chat", ha="left", va="center", color=RED); a.text(.42, 92, "hints only", color=BLUE)
    a.text(-.04, 48, "+48", ha="right", va="center", color=RED); a.text(-.04, 127, "+127", ha="right", va="center", color=BLUE)
    a.text(1.04, -17, "−17", va="center", color=RED); a.text(1.04, 4, "0", va="center", color=BLUE)
    a.set(xlim=(-.35, 1.3), ylim=(-40, 145), xticks=[0, 1], ylabel="against books only (%)"); a.set_xticklabels(["practice,\npage open", "exam,\npage closed"])
    ie.tag(a, "a", "maths students, Turkey")
    t = [0, 1, 2]                                                                                       # Roediger and Karpicke 2006, experiment 1
    b.plot(t, [81, 54, 42], "o-", color=RED); b.plot(t, [75, 68, 56], "s--", color=BLUE)
    b.text(.08, 84, "read twice", color=RED, va="bottom"); b.text(1.12, 69, "read, then\nclosed it", color=BLUE, va="bottom")
    b.set(xlim=(-.2, 2.2), ylim=(30, 100), xticks=t, ylabel="remembered (%)"); b.set_xticklabels(["5 min", "2 days", "1 week"])
    ie.tag(b, "b", "a page of prose, by delay")
    ie.save(f, f"{OUT}/exam", "What looks better with the page open is worse with it closed.", "the red lines stayed above the blue ones or above zero")

def talk():
    up, down, stop = math.log2(.9 / .3), math.log2(.1 / .7), math.log2(19); rng = random.Random(20); M = 12
    def settled(has, runs=40_000):
        done = [0] * (M + 1)
        for _ in range(runs):
            s = n = 0
            while abs(s) < stop and n < M:
                s += up if rng.random() < (.9 if has else .3) else down; n += 1
            if abs(s) >= stop:
                for k in range(n, M + 1): done[k] += 100 / runs
        return done
    f, (a, b) = ie.panels(1, 2, 3.75)
    a.plot(range(4), [0, up, 2 * up, 3 * up], "s--", color=BLUE); a.plot(range(5), [0, up, up + down, up + 2 * down, up + 3 * down], "^:", color=INK)
    a.plot([0, 5], [0, 0], color=RED, lw=2.2)
    for y in (stop, -stop): a.axhline(y, color=INK, lw=.8, ls="--")
    a.text(4.9, stop + .25, "19 to 1", ha="right", va="bottom"); a.text(.1, -stop - .3, "19 to 1 against", va="top"); a.text(4.9, .25, "pages", color=RED, ha="right", va="bottom")
    a.set(xlim=(0, 5), ylim=(-7.6, 6.6), xlabel="questions, or pages", ylabel="evidence (bits)"); ie.tag(a, "a", "two talks, added up")
    x = range(M + 1); b.plot(x, settled(True), "s--", color=BLUE, ms=4); b.plot(x, settled(False), "^:", color=INK, ms=4); b.plot(x, [0] * (M + 1), color=RED, lw=2.2, clip_on=False)
    b.text(11.8, 4, "pages", color=RED, ha="right", va="bottom"); b.text(4.6, 46, "square: has it\ntriangle: doesn’t", va="center")
    b.set(xlim=(0, M), ylim=(0, 105), xlabel="questions, or pages", ylabel="people settled (%)", xticks=range(0, M + 1, 3)); ie.tag(b, "b", "many talks")
    ie.save(f, f"{OUT}/talk", "A handful of follow-up questions settles what no pile of pages can.", "the red line climbed, or the other curves stayed near zero")

def stock():
    t = np.linspace(0, 30, 601); E = 100 * np.where(t < 7, 1, .5 + .5 * np.exp(-(t - 7) / 35))
    f, a = ie.panels(1, 1, 3.5)
    a.plot(t, np.where(t < 0, 100, 50), color=BLUE, ls="--"); a.plot(t, E, color=RED, lw=1.8)
    a.axvline(7, color=INK, lw=.7, ls=":"); a.text(6.7, 74, "nothing\nto see", ha="right", va="center")
    for x in (12, 30): a.plot(x, 50 + 50 * math.exp(-(x - 7) / 35), "o", color=RED, clip_on=False)
    a.text(12.4, 95, "93% in year 12", va="bottom", color=RED); a.text(29.4, 73.5, "76% in year 30", ha="right", va="top", color=RED)
    a.text(29.4, 52, "beginners taken on, cut in half on day one", ha="right", va="bottom", color=BLUE)
    a.set(xlim=(0, 30), ylim=(40, 105), xlabel="years after the cut", ylabel="share of today’s number (%)")
    ie.save(f, f"{OUT}/stock", "The number of experts does not move for seven years after the cut.", "the red line bent on day one")

def moby():
    r = data("rare_words")["rows"]; d = data("would_it_know")["arms"]["unsmoothed writer, mix 0.7"]; x = range(11)
    f, (a, b) = ie.panels(1, 2, 3.75)
    said = [100] + [100 * r[f"one ticket, copy {g}"]["predicted"] for g in range(1, 11)]; got = [100] + [100 * r[f"one ticket, copy {g}"]["measured"] for g in range(1, 11)]
    a.plot(x, said, "-", color=INK); a.plot(x, got, "o", color=RED, ms=5.5, zorder=5)
    a.text(2.7, 61, "line: the formula\ndots: measured", va="center"); a.set(xlim=(-.3, 10.3), ylim=(0, 106), xlabel="copies made", ylabel="rare words left (%)", xticks=range(0, 11, 2))
    ie.tag(a, "a", "7,650 words used once")
    b.plot(x, [g["book"]["mean"] for g in d], "s--", color=BLUE, ms=4); b.plot(x, [g["own"]["mean"] for g in d], "o-", color=RED, ms=4)
    b.text(9.9, 9.2, "at the real book", ha="right", va="top", color=BLUE); b.text(9.9, 3.2, "at its own pages", ha="right", va="bottom", color=RED)
    b.set(xlim=(-.3, 10.3), ylim=(0, 12.8), xlabel="copies made", ylabel="surprise (bits per word)", xticks=range(0, 11, 2)); ie.tag(b, "b", "what the copy notices")
    ie.save(f, f"{OUT}/moby", "Rare words die at a rate a formula gives, and the copy finds itself normal.", "the dots left the line, or the red line on the right rose")

def rooms():
    s = data("arxiv_share")["counts"]["cs.AI"]; c = data("arxiv_causal_check"); Y = sorted(s); lm, ca = [], []
    for y in Y:
        n, k = s[y]["all"], s[y]["causal"]; lm.append(100 * s[y]["language model"] / n)
        if y in c["uai_backlog_all"]: n -= c["uai_backlog_all"][y]; k -= c[y]["uai_tagged"]         # old papers uploaded in bulk
        ca.append(100 * k / n)
    X = [int(y) for y in Y]; f, a = ie.panels(1, 1, 3.4)
    a.plot(X, lm, "s--", color=BLUE, ms=4); a.plot(X, ca, "o-", color=RED, ms=4)
    a.text(2022.4, 27, "“language model”", ha="right", color=BLUE); a.text(2015, 4.6, "“causal”", color=RED)
    a.set(xlim=(2011.6, 2025.4), ylim=(0, 41), xticks=range(2013, 2026, 3), xlabel="year", ylabel="share of AI abstracts (%)")
    ie.save(f, f"{OUT}/rooms", "Language models took over the field while causal work stayed a small share.", "the two lines rose together")

def layers():
    rows = [("the world", "water falls, seen or not", "whatever nobody meets"),
            ("a body in it", "cold neck, smell of soil", "whatever has no name yet"),
            ("what people agree on", "this is rain, that is mist", "the one who saw otherwise"),
            ("culture", "roofs, prayers, planting days", "what is done but never said"),
            ("language", "“it’s raining”", "what was only spoken"),
            ("what is written and kept", "a diary, a weather log", "what was never scanned"),
            ("a language model", "which words follow “rain”", None)]
    f, a = ie.panels(1, 1, 6.2); a.set(xlim=(0, 10), ylim=(-.62, 6.62)); a.axis("off")
    for i, (name, seen_, lost) in enumerate(rows):
        y = 6 - i
        a.add_patch(__import__("matplotlib").patches.Rectangle((.05, y - .3), 5.3, .6, fill=False, ec=RED if lost is None else INK, lw=1.0))
        a.text(.2, y + .13, name, va="center", weight="bold"); a.text(.2, y - .14, seen_, va="center")
        if lost:
            a.annotate("", (1.2, y - .7), (1.2, y - .3), arrowprops=dict(arrowstyle="-|>", color=INK, lw=.9))
            a.plot([1.2, 5.55], [y - .5, y - .5], color=BLUE, lw=.7, ls=":"); a.text(5.65, y - .5, lost, va="center", color=BLUE)
    a.text(5.65, 6, "left behind:", va="center", color=BLUE)
    a.plot([5.35, 9.75, 9.75], [0, 0, 3], color=RED, lw=1.6); a.annotate("", (5.35, 3), (9.75, 3), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.6))
    a.text(5.65, -.3, "its sentences go back into ours", va="center", color=RED)
    ie.save(f, f"{OUT}/layers", "Each step from the world to a model leaves something behind, and the model now feeds an upper step.", "nothing were lost between two steps, or the model wrote nothing people read", position="down means later and more selected")

if __name__ == "__main__":
    for name in sys.argv[2:] or ("frost", "fork", "page", "circle", "exam", "talk", "stock", "moby", "rooms", "layers"):
        globals()[name]()
