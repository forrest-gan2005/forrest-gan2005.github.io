#!/usr/bin/env python3
"""Draw the figures for posts/never-built.md. Standard library only.

    python3 posts/figures/make.py      writes the .svg files next to this script

The SVGs carry class names only, no colours: style.css gives them the site's palette in light and dark mode.
Numbers come from the experiment records and are typed in here once.
"""
import os
from decimal import ROUND_HALF_UP, Decimal
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
W = 560


def svg(height, body):
    return f'<svg viewBox="0 0 {W} {height}" width="{W}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n{body}\n</svg>\n'


def text(x, y, s, cls="", anchor="start"):
    c = f' class="{cls}"' if cls else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}"{c}{a}>{escape(s)}</text>'


def tip(s):
    return f"<title>{escape(s)}</title>"


def save(name, content):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)


def r1(v):
    """One decimal, rounding halves up (33.75 -> 33.8), as a reader would by hand."""
    return str(Decimal(str(v)).quantize(Decimal("0.1"), ROUND_HALF_UP))


def pct(v):
    return f"{r1(v)}%"


# ---------------------------------------------------------------------------------------------------------------
# Shared axis for the dot charts
def axis(x0, x1, top, bottom, ticks=(0, 25, 50, 75, 100)):
    out = []
    for t in ticks:
        x = x0 + (x1 - x0) * t / 100
        out.append(f'<path class="grid" d="M{x:.1f} {top}V{bottom}"/>')
        out.append(text(x, bottom + 18, f"{t}%", "sm q", "middle"))
    return out


def legend(items, y, x=0):
    """items: (kind, label) where kind is the class of a small marker."""
    out, cx = [], x
    for kind, label in items:
        if kind == "bar":
            out.append(f'<rect class="cool-fill" x="{cx:.1f}" y="{y - 9}" width="3" height="14" rx="1"/>')
            cx += 11
        else:
            out.append(f'<circle class="{kind}" cx="{cx + 5:.1f}" cy="{y - 4.5}" r="5"/>')
            cx += 16
        out.append(text(cx, y, label, "sm q"))
        cx += 7.2 * len(label) + 22
    return out


MODELS = ["Qwen2.5-0.5B", "Llama-3.2-1B", "Qwen2.5-Coder-1.5B", "Qwen2.5-Coder-7B"]
# Exact-match accuracy (%) on 3,456 held-out programs: uniform choice among eight orders, best simple rule, scheduler H.
RANDOM = [22.36, 13.68, 44.56, 53.24]
RULE = [44.33, 28.24, 59.87, 81.97]
SCHED = [43.55, 27.69, 61.40, 82.20]
GAIN = [(-0.78, -2.08, 0.49), (-0.55, -1.39, 0.26), (1.53, 0.17, 2.84), (0.23, -0.69, 1.13)]


def scores():
    x0, x1, top, row = 168, 484, 52, 46
    rows = len(MODELS)
    bottom = top + row * rows - 14
    out = legend([("neutral-fill", "random order"), ("warm-fill", "chosen by the scheduler")], 18)
    out.append(text(W, 18, "gain", "sm q", "end"))
    out += axis(x0, x1, top - 8, bottom)
    X = lambda v: x0 + (x1 - x0) * v / 100
    for i, (m, r, h) in enumerate(zip(MODELS, RANDOM, SCHED)):
        y = top + row * i + 10
        out.append(text(x0 - 16, y + 5, m, "label", "end"))
        out.append(f'<path class="link" d="M{X(r):.1f} {y}H{X(h):.1f}"/>')
        out.append(f'<circle class="neutral-fill" cx="{X(r):.1f}" cy="{y}" r="6">{tip(f"{m}, random order: {pct(r)}")}</circle>')
        out.append(f'<circle class="warm-fill ring" cx="{X(h):.1f}" cy="{y}" r="6">{tip(f"{m}, scheduler: {pct(h)}")}</circle>')
        out.append(text(X(r) - 11, y + 4.5, r1(r), "sm q halo", "end"))
        out.append(text(X(h) + 11, y + 4.5, r1(h), "sm halo"))
        out.append(text(W, y + 5, "+" + r1(round(h - r, 2)), "num", "end"))
    return svg(bottom + 26, "\n".join(out))


def baseline():
    x0, x1, top, row = 168, 404, 52, 46
    rows = len(MODELS)
    bottom = top + row * rows - 14
    out = legend([("neutral-fill", "random"), ("bar", "simple baseline"), ("warm-fill", "scheduler")], 18)
    out.append(text(W, 18, "scheduler − baseline", "sm q", "end"))
    out += axis(x0, x1, top - 8, bottom)
    X = lambda v: x0 + (x1 - x0) * v / 100
    for i, (m, r, b, h, g) in enumerate(zip(MODELS, RANDOM, RULE, SCHED, GAIN)):
        y = top + row * i + 10
        out.append(text(x0 - 16, y + 5, m, "label", "end"))
        out.append(f'<path class="link" d="M{X(r):.1f} {y}H{X(b):.1f}"/>')
        out.append(f'<circle class="neutral-fill" cx="{X(r):.1f}" cy="{y}" r="6">{tip(f"{m}, random order: {pct(r)}")}</circle>')
        out.append(f'<rect class="cool-fill" x="{X(b) - 1.75:.1f}" y="{y - 15}" width="3.5" height="30" rx="1.5">'
                   f'{tip(f"{m}, simple baseline: {pct(b)}")}</rect>')
        out.append(f'<circle class="warm-fill ring" cx="{X(h):.1f}" cy="{y}" r="6">{tip(f"{m}, scheduler: {pct(h)}")}</circle>')
        est, lo, hi = g
        out.append(text(W - 92, y + 5, f"{est:+.2f}".replace("-", "−"), "num", "end"))
        out.append(text(W, y + 5, f"[{lo:+.2f}, {hi:+.2f}]".replace("-", "−"), "sm q", "end"))
    return svg(bottom + 26, "\n".join(out))


# Blind reader, on the question each program was actually asked (%, 3,456 programs per selector).
FIRST = [68.32, 92.39, 16.81, 3.99]
LAST = [30.82, 0.75, 62.09, 71.38]
NO_LEAK = 31.94   # expected score of copying one source when the order is independent of the question


def channel():
    x0, x1, top, row, bar = 168, 500, 58, 52, 13
    rows = len(MODELS)
    bottom = top + row * rows - 12
    out = legend([("warm-fill", "copy the first number"), ("cool-fill", "copy the last number")], 18)
    out += axis(x0, x1, top - 8, bottom)
    X = lambda v: x0 + (x1 - x0) * v / 100
    out.append(f'<path class="ref" d="M{X(NO_LEAK):.1f} {top - 8}V{bottom}">{tip("Order independent of the question: 31.9%")}</path>')
    out.append(text(X(NO_LEAK) + 5, top - 11, "no leak ≈ 32%", "sm q it halo"))
    for i, (m, f, l) in enumerate(zip(MODELS, FIRST, LAST)):
        y = top + row * i
        out.append(text(x0 - 16, y + 9, "orders for", "sm q", "end"))
        out.append(text(x0 - 16, y + 27, m, "label", "end"))
        for j, (v, cls, what) in enumerate(((f, "warm-fill", "first"), (l, "cool-fill", "last"))):
            yy = y + j * (bar + 2)
            w = max(X(v) - x0, 1.5)
            r = min(4, w / 2)
            d = f"M{x0} {yy}H{x0 + w - r:.1f}Q{x0 + w:.1f} {yy} {x0 + w:.1f} {yy + r:.1f}V{yy + bar - r:.1f}Q{x0 + w:.1f} {yy + bar} {x0 + w - r:.1f} {yy + bar}H{x0}Z"
            out.append(f'<path class="{cls}" d="{d}">{tip(f"Orders for {m}, copy the {what} number: {pct(v)}")}</path>')
            out.append(text(x0 + w + 6, yy + bar - 2, pct(v), "sm halo"))
    return svg(bottom + 26, "\n".join(out))


# Five-chain template: programs with all six answers correct, out of 160.
# Last two numbers: 95% bootstrap interval of the change, in points.
FIVE = [("Qwen2.5-Coder-1.5B", 54, 96, 18.125, 34.375), ("Qwen2.5-Coder-7B", 125, 143, 5.0, 17.5)]


def fivechain():
    x0, x1, top, row = 168, 372, 52, 50
    bottom = top + row * len(FIVE) - 18
    out = legend([("neutral-fill", "layout A"), ("warm-fill", "layout B")], 18)
    out.append(text(W, 18, "change", "sm q", "end"))
    out += axis(x0, x1, top - 8, bottom)
    X = lambda v: x0 + (x1 - x0) * v / 100
    for i, (m, a, b, lo, hi) in enumerate(FIVE):
        y = top + row * i + 10
        pa, pb = 100 * a / 160, 100 * b / 160
        out.append(text(x0 - 16, y + 5, m, "label", "end"))
        out.append(f'<path class="link" d="M{X(pa):.1f} {y}H{X(pb) - 9:.1f}"/>')
        out.append(f'<path class="link-head" d="M{X(pb) - 7:.1f} {y}l-7 -4v8z"/>')
        out.append(f'<circle class="neutral-fill" cx="{X(pa):.1f}" cy="{y}" r="6">{tip(f"{m}, layout A: {a} of 160")}</circle>')
        out.append(f'<circle class="warm-fill ring" cx="{X(pb):.1f}" cy="{y}" r="6">{tip(f"{m}, layout B: {b} of 160")}</circle>')
        out.append(text(X(pa) - 11, y + 4.5, r1(pa), "sm q halo", "end"))
        out.append(text(X(pb) + 11, y + 4.5, r1(pb), "sm halo"))
        out.append(text(W - 92, y + 5, "+" + r1(round(pb - pa, 4)), "num", "end"))
        out.append(text(W, y + 5, f"[+{r1(lo)}, +{r1(hi)}]", "sm q", "end"))
    return svg(bottom + 26, "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
STEPS = [
    "The positional geometry of Transformers",
    "Predict the distances a model prefers",
    "Optimize how dependency graphs are serialized",
    "Design a model-aware compiler",
    "Create a programming language for LLMs",
]


def dream():
    x, top, gap, r, start = 40, 26, 52, 12, 2
    out = []
    for i in range(len(STEPS) - 1):
        y0, y1 = top + gap * i + r + 3, top + gap * (i + 1) - r - 3
        out.append(f'<path class="dash-line" d="M{x} {y0}V{y1}"/>')
    for i, s in enumerate(STEPS):
        y = top + gap * i
        cls = "node-first" if i == start else ("node-goal" if i == len(STEPS) - 1 else "node")
        out.append(f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>')
        out.append(text(x, y + 4.5, str(i + 1), "sm nodenum" + (" on" if i == start else ""), "middle"))
        out.append(text(x + 26, y + 5.5, s, "step" + (" goal" if i == len(STEPS) - 1 else "") + (" q" if i < start else "")))
    out.append(text(W, top + gap * 0.5 + 4, "never held up", "sm q it", "end"))
    out.append(f'<path class="bracket" d="M{W - 100} {top - 6}h5V{top + gap + 6}h-5"/>')
    out.append(text(W, top + gap * start + 5.5, "← started here", "sm it", "end"))
    return svg(top + gap * (len(STEPS) - 1) + 22, "\n".join(out))

def leak():
    out = []
    cw, ch, gx, top = 255, 150, 50, 8
    cards = [("Asked: what is x?", ["b = 7", "y = b", "a = 3", "x = a"], 2, "3", "x"),
             ("Asked: what is y?", ["a = 3", "x = a", "b = 7", "y = b"], 2, "7", "y")]
    for k, (head, lines, hl, ans, var) in enumerate(cards):
        cx = k * (cw + gx)
        out.append(f'<rect class="card" x="{cx + 0.5}" y="{top + 0.5}" width="{cw - 1}" height="{ch}" rx="8"/>')
        out.append(text(cx + 18, top + 26, head, "sm q"))
        for j, ln in enumerate(lines):
            y = top + 54 + j * 22
            if j == hl:
                out.append(f'<rect class="hl" x="{cx + 10}" y="{y - 16}" width="{cw - 20}" height="22" rx="4"/>')
            out.append(text(cx + 22, y, ln, "mono"))
        out.append(text(cx + cw - 18, top + 54 + hl * 22, f"copy → {ans}", "sm", "end"))
    mx, my = cw + gx / 2, top + ch / 2
    out.append(text(mx, my - 14, "swap", "sm q it", "middle"))
    out.append(f'<path class="link" d="M{mx - 14} {my - 2}H{mx + 10}M{mx + 14} {my + 8}H{mx - 10}"/>')
    out.append(f'<path class="link-head" d="M{mx + 16} {my - 2}l-7 -4v8zM{mx - 16} {my + 8}l7 -4v8z"/>')
    # Crossing orders with questions
    gy = top + ch + 46
    out.append(text(0, gy - 14, "Cross the two orders with the two questions, and copying the last number gets 2 of 4.", "sm q"))
    colx, cell_w, cell_h = 230, 120, 34
    out.append(text(colx + cell_w / 2, gy + 8, "ask x  (answer 3)", "sm q", "middle"))
    out.append(text(colx + cell_w * 1.5 + 8, gy + 8, "ask y  (answer 7)", "sm q", "middle"))
    rows = [("order chosen for x", "3", ["3 ✓", "3 ✗"]), ("order chosen for y", "7", ["7 ✗", "7 ✓"])]
    for i, (lab, _last, cells) in enumerate(rows):
        y = gy + 20 + i * (cell_h + 6)
        out.append(text(colx - 16, y + cell_h / 2 + 5, lab, "label", "end"))
        for j, c in enumerate(cells):
            x = colx + j * (cell_w + 8)
            good = c.endswith("✓")
            out.append(f'<rect class="{"cell-good" if good else "cell"}" x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="5"/>')
            out.append(text(x + cell_w / 2, y + cell_h / 2 + 5, c, "mono" if good else "mono q", "middle"))
    return svg(gy + 20 + 2 * (cell_h + 6) + 2, "\n".join(out))


# One program of the five-chain template (names and digits as generated for one window).
LAYOUT_A = ["b = 1", "z = b", "c = 3", "h = 8", "s = c", "i = s", "k = 6", "l = z", "u = k", "r = h", "m = 2", "t = m", "n = r", "q = u", "f = t"]
LAYOUT_B = ["b = 1", "z = b", "c = 3", "h = 8", "s = c", "r = h", "k = 6", "l = z", "n = r", "i = s", "m = 2", "t = m", "u = k", "q = u", "f = t"]
QUERIED = {0, 1, 7, 10, 11, 14}      # b -> z -> l and m -> t -> f, at the same lines in both layouts


def layouts():
    top, step, bw = 52, 20, 112
    cols = [(64, "Layout A", LAYOUT_A), (W - 64 - bw, "Layout B", LAYOUT_B)]
    out = []
    moved = [j for j in range(15) if LAYOUT_A[j] != LAYOUT_B[j]]
    for cx, head, lines in cols:
        out.append(text(cx + 8, top - 22, head, "sm q"))
        for j, ln in enumerate(lines):
            y = top + j * step
            if j in QUERIED:
                out.append(f'<rect class="hl-cool" x="{cx}" y="{y - 14.5}" width="{bw}" height="{step - 2}" rx="4"/>')
            elif j in moved:
                out.append(f'<rect class="hl" x="{cx}" y="{y - 14.5}" width="{bw}" height="{step - 2}" rx="4"/>')
            out.append(text(cx - 8, y, str(j + 1), "sm q", "end"))
            out.append(text(cx + 10, y, ln, "mono" if (j in QUERIED or j in moved) else "mono q"))
    # where each moved line of A sits in B
    ax, bx = cols[0][0] + bw + 6, cols[1][0] - 26
    for j in moved:
        k = LAYOUT_B.index(LAYOUT_A[j])
        ya, yb = top + j * step - 5, top + k * step - 5
        out.append(f'<path class="warm-curve" d="M{ax} {ya}C{(ax + bx) / 2} {ya} {(ax + bx) / 2} {yb} {bx} {yb}"/>')
    ly = top + 15 * step + 16
    out.append(f'<rect class="hl-cool" x="0" y="{ly - 12}" width="22" height="14" rx="3"/>')
    out.append(text(30, ly, "queried paths, same lines in both layouts", "sm q"))
    out.append(f'<rect class="hl" x="318" y="{ly - 12}" width="22" height="14" rx="3"/>')
    out.append(text(348, ly, "background lines that move", "sm q"))
    return svg(ly + 8, "\n".join(out))


if __name__ == "__main__":
    for name, fn in (("dream.svg", dream), ("scores.svg", scores), ("leak.svg", leak), ("channel.svg", channel),
                     ("baseline.svg", baseline), ("fivechain.svg", fivechain),
                     ("layouts.svg", layouts)):
        save(name, fn())
