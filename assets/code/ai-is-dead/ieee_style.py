"""IEEE-style figures in Matplotlib, with a check that stops weak or broken ones.

    import sys, os; sys.path.insert(0, os.path.expanduser("~/.claude/skills/ieee-visuals/scripts"))
    import ieee_style as ie
    ie.use("readme")                      # or col1, col2, slide
    fig, ax = ie.panels(2, 2, height=5)
    ie.tag(ax[0, 0], "a", "what this panel shows")
    ie.save(fig, "out/name", claim="...", wrong_if="...")     # stops on errors
"""
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Rectangle
from matplotlib.text import Text

INK, BLUE, RED, GREY = "#111111", "#00629b", "#c4381a", "#a9a9a9"
WASH = {"red": "#f7e3dd", "blue": "#dfebf3"}                        # flat tints for zones, so nothing needs opacity
MAP = LinearSegmentedColormap.from_list("ink", ["#ffffff", "#b9d5e6", "#4a93bd", BLUE, "#05293f"])

# name: (width in inches, body size in points, smallest size allowed, widths in px it is really shown at)
PROFILES = {
    "col1": (3.5, 8.5, 7.5, ()),            # one IEEE column, printed 1:1
    "col2": (7.16, 9, 7.5, ()),             # both IEEE columns, printed 1:1
    "readme": (6.4, 11, 9.5, (700, 358)),   # GitHub or a web page, laptop and phone
    "slide": (12.0, 20, 16, ()),            # a 13.33 in slide
}
MIN_PX = 7.5                                # smallest letter size on a screen, in CSS px
_now = "readme"


def use(profile="readme"):
    global _now
    _now = profile
    size = PROFILES[profile][1]
    k = 1.7 if profile == "slide" else 1.0
    plt.rcParams.update({
        "font.family": "STIXGeneral", "mathtext.fontset": "stix",   # Times design, ships with Matplotlib
        "font.size": size, "axes.labelsize": size, "xtick.labelsize": size * .95, "ytick.labelsize": size * .95,
        "legend.fontsize": size * .95, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.linewidth": .7 * k, "lines.linewidth": 1.2 * k,
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "legend.frameon": False, "figure.facecolor": "white", "savefig.facecolor": "white",
        "svg.hashsalt": "ieee-visuals", "pdf.fonttype": 42, "axes.unicode_minus": True})


def panels(rows=1, cols=1, height=3, **kw):
    return plt.subplots(rows, cols, figsize=(PROFILES[_now][0], height), layout="constrained", **kw)


def tag(ax, letter, text):
    """Lettered caption under a panel, below its tick labels and axis label."""
    ax.set_xlabel((ax.get_xlabel() + "\n" if ax.get_xlabel() else "") + f"({letter}) {text}", linespacing=1.55)


def fine(artist):
    """Mark a label that sits on a mark on purpose, after looking at it."""
    artist._ie_ok = True
    return artist


class Flow:
    """A block diagram in which every block carries a small picture of its own data."""

    def __init__(self, height, width=None):
        self.w, self.h = width or PROFILES[_now][0], height
        self.fig = plt.figure(figsize=(self.w, self.h))
        self.bg = self.fig.add_axes([0, 0, 1, 1])
        self.bg.set(xlim=(0, self.w), ylim=(0, self.h))
        self.bg.axis("off")
        self.fig._ie_boxes = []

    def box(self, x, y, w, h, title, text="", inset=.42):
        """Draw a block at x, y (inches, lower left). Returns the axes for its picture, `inset` of the width."""
        s = PROFILES[_now][1]
        self.bg.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=.9))
        self.bg.text(x + .09, y + h - .09, title, va="top", weight="bold", size=s * 1.08)
        self.bg.text(x + .09, y + h - .09 - s * 1.6 / 72, text, va="top", size=s * .95, linespacing=1.18)
        iw = w * inset
        a = self.fig.add_axes([(x + w - iw - .08) / self.w, (y + .09) / self.h, iw / self.w, (h - .18) / self.h])
        a.axis("off")
        a._ie_box = (x, y, w, h)
        self.fig._ie_boxes.append((title, a))
        return a

    def link(self, a, b, label="", color=INK, side=None):
        """Arrow from block a to block b. `label` names what moves: a symbol, a unit, a rate. side="left" flips a vertical label."""
        (ax, ay, aw, ah), (bx, by, bw, bh) = a._ie_box, b._ie_box
        if abs((ax + aw / 2) - (bx + bw / 2)) < min(aw, bw) / 2:                        # one above the other
            down = ay > by
            p, q = (ax + aw / 2, ay if down else ay + ah), (ax + aw / 2, by + bh if down else by)
            s = -1 if side == "left" else 1
            at, ha, va = (p[0] + s * .08, (p[1] + q[1]) / 2), "right" if s < 0 else "left", "center"
        else:
            right = bx > ax
            p, q = (ax + aw if right else ax, ay + ah / 2), (bx if right else bx + bw, ay + ah / 2)
            at, ha, va = ((p[0] + q[0]) / 2, p[1] + .05), "center", "bottom"
        self.bg.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, shrinkA=0, shrinkB=0, mutation_scale=10))
        if label:
            self.bg.text(*at, label, ha=ha, va=va, size=PROFILES[_now][1] * .95)


def _lightness(c):
    r = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in to_rgb(c)]
    y = .2126 * r[0] + .7152 * r[1] + .0722 * r[2]
    return 116 * y ** (1 / 3) - 16 if y > .008856 else 903.3 * y


def _texts(fig, r):
    out = []
    for t in fig.findobj(Text):
        if not (t.get_visible() and t.get_text().strip()):
            continue
        ax = t.axes
        if ax is not None and not ax.get_visible():
            continue
        axis = next((a for x in fig.axes for a in (x.xaxis, x.yaxis) if any(t in (k.label1, k.label2) for k in a.get_major_ticks())), None)
        if axis is not None:                                         # Matplotlib keeps tick labels it never draws
            if not axis.axes.axison:
                continue
            lo, hi = sorted(axis.get_view_interval())
            i = 0 if axis.axis_name == "x" else 1
            if not lo - 1e-9 <= t.get_position()[i] <= hi + 1e-9:
                continue
        if ax is not None and not ax.axison and t in (ax.xaxis.label, ax.yaxis.label):
            continue
        b = Text.get_window_extent(t, r)
        if b.width > 0:
            out.append((t, b))
    return out


def check(fig, idea=False):
    """Return (errors, warnings). Errors are faults a reader would see. Warnings need your eyes."""
    err, warn = [], []
    fig.canvas.draw()
    r, d = fig.canvas.get_renderer(), fig.dpi / 72
    width, _, small, shown = PROFILES[_now]
    name = lambda t: repr(t.get_text().replace("\n", " ")[:34])
    if "STIX" not in font_manager.findfont("STIXGeneral"):
        err.append("the STIX font was not found, so the figure fell back to another font")
    T = _texts(fig, r)
    W, H = fig.bbox.width, fig.bbox.height
    for t, b in T:
        if b.x0 < -1 or b.y0 < -1 or b.x1 > W + 1 or b.y1 > H + 1:
            err.append(f"cut off at the edge: {name(t)}")
        if t.get_fontsize() < small - .01:
            err.append(f"{t.get_fontsize():.1f} pt is under {small} pt: {name(t)}")
    for px in shown:
        s = min((t.get_fontsize() for t, _ in T), default=99) * px / (fig.get_figwidth() * 72)
        if s < MIN_PX:
            warn.append(f"smallest text is {s:.1f} px when shown {px} px wide")
    for (t, a), (u, b) in itertools.combinations(T, 2):
        if a.padded(-1).overlaps(b.padded(-1)) and not (hasattr(t, "_ie_ok") or hasattr(u, "_ie_ok")):
            err.append(f"labels touch: {name(t)} and {name(u)}")
    for ax in fig.axes:
        lines = [l for l in ax.lines if l.get_visible() and len(l.get_xdata())]
        for l in lines:
            path = l.get_transform().transform_path(l.get_path())
            ls = l.get_linestyle() not in ("None", "", " ")
            for t, b in T:
                if hasattr(t, "_ie_ok") or not b.overlaps(ax.bbox):
                    continue
                hit = ls and path.intersects_bbox(b.padded(-d), filled=False)
                if not hit and l.get_marker() not in (None, "None", "", " "):
                    v = path.vertices
                    hit = bool(((v[:, 0] > b.x0) & (v[:, 0] < b.x1) & (v[:, 1] > b.y0) & (v[:, 1] < b.y1)).any())
                if hit:
                    warn.append(f"a line or point runs through {name(t)}")
                    break
        for q in ax.patches:                                         # a label may sit inside or outside a shape, never across its edge
            path = q.get_transform().transform_path(q.get_path())
            for t, b in T:
                if t.axes is ax and not hasattr(t, "_ie_ok") and path.intersects_bbox(b.padded(-d), filled=False):
                    warn.append(f"the edge of a shape runs through {name(t)}")
        for c in ax.collections:
            off = c.get_offsets()
            if len(off) and type(c).__name__ == "PathCollection":
                v = c.get_offset_transform().transform(np.ma.filled(off, np.nan))
                v = v[(v[:, 0] >= ax.bbox.x0) & (v[:, 0] <= ax.bbox.x1) & (v[:, 1] >= ax.bbox.y0) & (v[:, 1] <= ax.bbox.y1)]
                for t, b in T:
                    if not hasattr(t, "_ie_ok") and ((v[:, 0] > b.x0) & (v[:, 0] < b.x1) & (v[:, 1] > b.y0) & (v[:, 1] < b.y1)).any():
                        warn.append(f"points sit under {name(t)}")
                        break
        named = [l for l in lines if not l.get_label().startswith("_")]
        for a, b in itertools.combinations(named, 2):
            same = a._dash_pattern == b._dash_pattern and a.get_marker() == b.get_marker() and abs(a.get_linewidth() - b.get_linewidth()) < .5
            if same and abs(_lightness(a.get_color()) - _lightness(b.get_color())) < 15:
                warn.append(f"{a.get_label()!r} and {b.get_label()!r} look alike in greyscale, so change a dash, width or marker")
        if ax.axison and ax.get_label() != "<colorbar>":
            for A, n in ((ax.xaxis, "x"), (ax.yaxis, "y")):
                nums = [k for k in A.get_major_ticks() if k.label1.get_visible() and k.label1.get_text().strip("−-.0123456789$\\mathdefault{}^ ") == "" and k.label1.get_text()]
                if nums and not A.get_label().get_text().split("\n(")[0].strip():
                    warn.append(f"numbers on the {n} axis have no name or unit")
    for title, a in getattr(fig, "_ie_boxes", []):
        if not idea and not (a.lines or a.patches or a.collections or a.images or a.texts):
            err.append(f"block {title!r} holds only words, so draw what it does to the example")
    return list(dict.fromkeys(err)), list(dict.fromkeys(warn))


def save(fig, path, claim, wrong_if, position=None, force=False):
    """Check, then write path.svg, path.pdf, path.png (300 dpi) and path.note.txt.

    claim     what the figure says, as one sentence that could be false
    wrong_if  what the reader would see in this figure if the claim were false
    position  for a figure of an idea: what up, right, inside or near means. Giving it allows blocks with only words.
    """
    err, warn = check(fig, idea=bool(position))
    for label, said in (("claim", claim), ("wrong_if", wrong_if)) + ((("position", position),) if position else ()):
        if len(said.split()) < 5:
            err.append(f"{label} needs a full sentence, got {said!r}")
    for w in warn:
        print(f"{os.path.basename(path)}: look at this: {w}")
    for e in err:
        print(f"{os.path.basename(path)}: ERROR: {e}")
    if err and not force:
        raise SystemExit(f"{path}: {len(err)} error(s), nothing written")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    for ax in fig.axes:                                              # thousands of vector dots make a file too heavy for a page
        for c in ax.collections:
            if len(c.get_offsets()) > 1000:
                c.set_rasterized(True)
    fig.savefig(path + ".svg", dpi=300, metadata={"Date": None})
    fig.savefig(path + ".pdf", dpi=300, metadata={"CreationDate": None})
    fig.savefig(path + ".png", dpi=300)
    with open(path + ".note.txt", "w") as f:
        f.write(f"Claim: {claim}\nWrong if: {wrong_if}\n" + (f"Position means: {position}\n" if position else ""))
    plt.close(fig)
    print(f"{os.path.basename(path)}: written, {len(warn)} thing(s) to look at")
