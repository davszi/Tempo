"""Writes the session grading page (index.md) from page.tmpl and draws its inline SVG figures.

Every number drawn comes from the session grading record, session-grading.md
(sections 3.2-3.7, 4, 7.1, 8.1-8.3, 8.5, 9 and 11). The page's {{NAME}} markers are
replaced by the drawings below; the hand-drawn Figures 2, 4 and 5 stay in
page.tmpl as they are.

    python docs/topics/session-grading/page_figures.py           # write index.md
    python docs/topics/session-grading/page_figures.py --check   # fail when index.md differs

Text colours, weights, anchors and the mono face are classes of the page's
stylesheet session-grading.css (prefix sgv), so each label carries only its
position, size and class. Drawn shapes keep literal colours.
"""
from math import log10
from html import escape
from pathlib import Path
import sys

INK, SUB, DIM, LINE, PANEL = "#e6edf3", "#a9b4c2", "#7d8896", "#2f3b4a", "#121a24"
ACC, WARM, VIO, BLUE, ALERT = "#39d2c0", "#ffa657", "#bc8cff", "#79c0ff", "#ff7b72"
GRADE = {"Easy": BLUE, "Good": ACC, "Hard": WARM, "Again": ALERT}
TEXT_CLASS = {INK: "", SUB: "g-s", DIM: "g-d", ACC: "g-a", WARM: "g-w", VIO: "g-v", BLUE: "g-u", ALERT: "g-r"}


def n(v):
    """A coordinate rounded to one decimal, without a trailing .0."""
    v = round(float(v), 1)
    return str(int(v)) if v == int(v) else f"{v:.1f}"


def T(x, y, s, size=18, fill=INK, anchor="start", weight=None, mono=False):
    cls = [TEXT_CLASS[fill]]
    cls.append({"middle": "g-c", "end": "g-e"}.get(anchor, ""))
    cls.append({700: "g-b", 600: "g-h"}.get(weight, ""))
    cls.append("g-m" if mono else "")
    c = " ".join(k for k in cls if k)
    c = f' class="{c}"' if c else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}"{c}>{escape(s)}</text>'


def R(x, y, w, h, fill="none", stroke=None, sw=1.5, rx=0, op=None, dash=None):
    s = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else ""
    o = f' fill-opacity="{op:g}"' if op is not None else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    r = f' rx="{n(rx)}"' if rx else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r} fill="{fill}"{o}{s}{d}/>'


def L(x1, y1, x2, y2, stroke=DIM, sw=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{n(sw)}"{d}/>'


def C(x, y, r, fill="none", stroke=None, sw=2, op=None, dash=None):
    s = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else ""
    o = f' fill-opacity="{op:g}"' if op is not None else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"{o}{s}{d}/>'


def arrow(x1, y, x2, color=DIM, sw=2, head=8):
    return L(x1, y, x2 - head, y, color, sw) + f'<path d="M{n(x2)} {n(y)} l-{head} -{n(head*0.6)} v{n(head*1.2)}z" fill="{color}"/>'


def varrow(x, y1, y2, color=DIM, sw=2, head=8):
    d = 1 if y2 > y1 else -1
    return L(x, y1, x, y2 - d * head, color, sw) + f'<path d="M{n(x)} {n(y2)} l-{n(head*0.6)} {-d*head} h{n(head*1.2)}z" fill="{color}"/>'


def svg(w, h, body, label, cls="", fid=None, title=None, desc=None, minw=None):
    """Chapter figures get title/desc ids; slide faces get an aria-label and no ids."""
    c = f' class="sgv {cls}"' if cls else ' class="sgv"'
    if fid:
        style = f' style="display:block;width:100%;max-width:1100px;height:auto"' if minw else ' style="display:block;width:100%;height:auto"'
        head = f'<title id="{fid}-title">{escape(title)}</title><desc id="{fid}-desc">{escape(desc)}</desc>'
        return f'<svg viewBox="0 0 {w} {h}"{c} role="img" aria-labelledby="{fid}-title {fid}-desc"{style}>{head}{body}</svg>'
    return f'<svg viewBox="0 0 {w} {h}"{c} role="img" aria-label="{escape(label)}">{body}</svg>'


def cross(x, y, r, color):
    k = r * 0.5
    return L(x - k, y - k, x + k, y + k, color, 2.5) + L(x - k, y + k, x + k, y - k, color, 2.5)


def move_dot(x, y, r, kind):
    if kind == "f":
        return C(x, y, r, stroke=DIM, sw=2, dash="4 3")
    if kind == "x":
        return C(x, y, r, fill=ALERT, op=0.18, stroke=ALERT, sw=2) + cross(x, y, r, ALERT)
    return C(x, y, r, fill=ACC, op=0.25, stroke=ACC, sw=2)


def pill(x, y, w, h, grade, size, dim=False):
    col = GRADE[grade]
    return R(x, y, w, h, fill=col, op=0.16 if not dim else 0.06, stroke=col, sw=2, rx=h / 2) + T(x + w / 2, y + h / 2 + size * 0.36, grade, size, INK, "middle", 700)


# ---------------------------------------------------------------- Figure 1: three reviews of one 10-move line
REVIEWS = [
    dict(moves="fx" + "t" * 8, note="1 mistake · 8 timed moves at 1000 ms", g1=("k = 1, limit 2", "below the limit"), g2=("mean 1000 ms", "Fast"), grade="Good"),
    dict(moves="fx" + "t" * 8, note="1 mistake · 8 timed moves at 4000 ms", g1=("k = 1, limit 2", "below the limit"), g2=("mean 4000 ms", "Slow"), grade="Hard"),
    dict(moves="fxxx" + "t" * 6, note="3 mistakes · 6 timed moves at 1000 ms", g1=("k = 3, limit 2", "over the limit"), g2=None, grade="Again"),
]


def fig_rule_wide(fid=None):
    W, H = 1050, 400
    b = []
    b.append(T(20, 26, "THE SAME 10-MOVE LINE, REVIEWED THREE TIMES", 18, DIM, mono=True))
    b.append(T(530, 26, "1 · MISTAKES", 18, WARM, mono=True, weight=600))
    b.append(T(770, 26, "2 · TIME BAND", 18, ACC, mono=True, weight=600))
    b.append(T(1000, 26, "GRADE", 18, DIM, "middle", mono=True))
    for i, rv in enumerate(REVIEWS):
        y = 88 + i * 108
        for j, k in enumerate(rv["moves"]):
            b.append(move_dot(36 + j * 46, y, 16, k))
        b.append(T(20, y + 44, rv["note"], 18, SUB))
        b.append(arrow(486, y, 522, DIM))
        over = rv["grade"] == "Again"
        b.append(R(528, y - 33, 210, 66, fill=WARM, op=0.08, stroke=ALERT if over else WARM, sw=2 if over else 1.5, rx=8))
        b.append(T(633, y - 4, rv["g1"][0], 21, INK, "middle", 700))
        b.append(T(633, y + 21, rv["g1"][1], 18, ALERT if over else SUB, "middle"))
        if rv["g2"]:
            b.append(arrow(740, y, 764, DIM))
            b.append(R(768, y - 33, 170, 66, fill=ACC, op=0.08, stroke=ACC, sw=1.5, rx=8))
            b.append(T(853, y - 4, rv["g2"][0], 21, INK, "middle", 700))
            b.append(T(853, y + 21, rv["g2"][1], 18, SUB, "middle"))
            b.append(arrow(940, y, 958, DIM))
        else:
            b.append(R(768, y - 33, 170, 66, stroke=DIM, sw=1.2, rx=8, dash="5 4"))
            b.append(T(853, y + 6, "not used", 18, DIM, "middle"))
            b.append(L(740, y, 768, y, DIM, 1.2, "3 3"))
            # direct path from the mistake check to the grade, drawn under the dashed box
            b.append(f'<path d="M738 {y+20} h6 q12 0 12 12 v6 q0 12 12 12 h170 q12 0 12 -12 v-6" fill="none" stroke="{ALERT}" stroke-width="2"/>')
            b.append(f'<path d="M950 {y+22} l-6 10 h12z" fill="{ALERT}"/>')
        b.append(pill(960, y - 25, 82, 50, rv["grade"], 21))
    ly = 388
    b.append(move_dot(30, ly - 6, 9, "t") + T(46, ly, "timed move", 18, SUB))
    b.append(move_dot(196, ly - 6, 9, "x") + T(212, ly, "mistake, not timed", 18, SUB))
    b.append(move_dot(420, ly - 6, 9, "f") + T(436, ly, "first move, not timed", 18, SUB))
    b.append(T(1042, ly, "limit for 8–12 moves: 2", 18, DIM, "end"))
    label = ("Three reviews of one 10-move line, whose mistake limit is 2. One mistake and a mean of 1000 ms: "
             "below the limit, Fast, Good. One mistake and a mean of 4000 ms: below the limit, Slow, Hard. "
             "Three mistakes: over the limit, Again, and the time is not used.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="Three reviews of one 10-move line pass the mistake check, then the time check", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_rule_narrow():
    W, H = 340, 382
    b = []
    b.append(move_dot(10, 12, 7, "t") + T(22, 17, "timed", 14, SUB))
    b.append(move_dot(84, 12, 7, "x") + T(96, 17, "mistake", 14, SUB))
    b.append(move_dot(170, 12, 7, "f") + T(182, 17, "first move", 14, SUB))
    b.append(T(0, 42, "One 10-move line, limit 2", 14.5, DIM))
    for i, rv in enumerate(REVIEWS):
        y = 76 + i * 104
        for j, k in enumerate(rv["moves"]):
            b.append(move_dot(12 + j * 23.5, y, 9.5, k))
        b.append(pill(254, y - 16, 84, 32, rv["grade"], 16))
        over = rv["grade"] == "Again"
        b.append(T(0, y + 34, f"1 · {rv['g1'][0]}: {rv['g1'][1]}", 14.5, ALERT if over else INK))
        if rv["g2"]:
            b.append(T(0, y + 54, f"2 · {rv['g2'][0]}: {rv['g2'][1]}", 14.5, INK))
        else:
            b.append(T(0, y + 54, "2 · time not used", 14.5, DIM))
    label = ("Three reviews of one 10-move line with limit 2: one mistake and mean 1000 ms is Good; one mistake and "
             "mean 4000 ms is Hard; three mistakes is Again without looking at time.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Face 2: Again chance, any mistake vs decided
ANY9 = [27, 34, 41, 47, 52, 57, 61, 65, 69, 72, 75, 77]
DEC9 = [27, 5, 8, 11, 15, 4, 5, 7, 9, 11, 3, 4]
BANDS = [(3, 3, "0"), (4, 7, "1"), (8, 12, "2"), (13, 14, "3")]


def again_plot(W, H, x0, x1, y0, y1, fs, small, narrow=False):
    b = []
    n = 12
    step = (x1 - x0) / n
    X = lambda m: x0 + step * (m - 3 + 0.5)
    Y = lambda v: y1 - (y1 - y0) * v / 80
    for i, (a, z, lim) in enumerate(BANDS):
        xa, xz = x0 + step * (a - 3), x0 + step * (z - 2)
        b.append(R(xa, y0 - (fs * 2.6), xz - xa, y1 - y0 + fs * 2.6, fill="#18202b" if i % 2 == 0 else "#131922"))
        b.append(T((xa + xz) / 2, y0 - fs * 1.1, lim, fs * 1.25, ACC, "middle", 700))
    b.append(T(x0 - 6, y0 - fs * 1.1, "limit", small, DIM, "end"))
    for v in (0, 20, 40, 60, 80):
        b.append(L(x0, Y(v), x1, Y(v), LINE, 1))
        b.append(T(x0 - 6, Y(v) + small * 0.35, f"{v}%", small, DIM, "end"))
    for m in range(3, 15):
        if narrow and m % 2 == 0 and m not in (4, 8, 14):
            pass
        b.append(T(X(m), y1 + small * 1.4, str(m), small, SUB, "middle"))
    pts = lambda vals: " ".join(f"{X(m):.1f},{Y(v):.1f}" for m, v in zip(range(3, 15), vals))
    b.append(f'<polyline points="{pts(ANY9)}" fill="none" stroke="{DIM}" stroke-width="{2.5 if not narrow else 2}" stroke-dasharray="7 6" stroke-linejoin="round"/>')
    b.append(f'<polyline points="{pts(DEC9)}" fill="none" stroke="{ACC}" stroke-width="{4.5 if not narrow else 3}" stroke-linejoin="round"/>')
    for m, v in zip(range(3, 15), DEC9):
        b.append(C(X(m), Y(v), 5 if not narrow else 3.5, fill=ACC))
    b.append(T(X(14), Y(77) + small * 1.4, "77%", small, SUB, "middle", 700))
    b.append(T(X(7), Y(15) - small * 0.6, "15%", small, ACC, "middle", 700))
    b.append(T(X(13), Y(3) - small * 0.7, "3%", small, ACC, "middle", 700))
    b.append(T(X(3) + (6 if narrow else 0), Y(27) - small * 0.7, "27%", small, ACC, "middle", 700))
    return b


def face_again_wide():
    W, H = 780, 420
    b = again_plot(W, H, 70, 770, 86, 352, 19, 19)
    b.append(T(420, 400, "player moves in the line", 19, DIM, "middle"))
    b.append(L(72, 16, 112, 16, DIM, 2.5, "7 6") + T(120, 22, "any mistake gives Again (earlier rule)", 19, SUB))
    b.append(L(470, 16, 510, 16, ACC, 4.5) + T(518, 22, "decided limits", 19, INK, weight=700))
    label = ("Again chance by line length at per-move recall 0.9. Any mistake gives Again climbs from 27% to 77%; "
             "the decided limits 0, 1, 2 and 3 keep it between 3% and 15% from 4 moves up.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_again_narrow():
    W, H = 340, 300
    b = again_plot(W, H, 40, 336, 64, 236, 14, 14, narrow=True)
    b.append(T(188, 272, "player moves in the line", 14, DIM, "middle"))
    b.append(L(0, 10, 26, 10, DIM, 2, "6 5") + T(32, 15, "any mistake gives Again", 14, SUB))
    b.append(L(190, 10, 216, 10, ACC, 3) + T(222, 15, "decided limits", 14, INK, weight=700))
    label = "Again chance by line length at recall 0.9: any mistake climbs to 77%; the decided limits stay between 3% and 15% from 4 moves up."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 3 / face 3: time bands with test vector 14
LO, HI = 600, 40000
BANDDEF = [("Fast", LO, 1500, BLUE), ("Normal", 1500, 3500, ACC), ("Slow", 3500, 8000, WARM), ("Very slow", 8000, 20000, ALERT)]


def time_axis(x0, x1):
    return lambda v: x0 + (log10(v) - log10(LO)) / (log10(HI) - log10(LO)) * (x1 - x0)


def fig_bands_wide(fid=None, face=False):
    W, H = 1050, 400
    X = time_axis(30, 1030)
    b = []
    by, bh = 178, 58
    for name, a, z, col in BANDDEF:
        b.append(R(X(a), by, X(z) - X(a), bh, fill=col, op=0.16, stroke=col, sw=1.5))
        b.append(T((X(a) + X(z)) / 2, by + 36, name, 21, INK, "middle", 700))
    b.append(R(X(20000), by, X(HI) - X(20000), bh, fill="none", stroke=DIM, sw=1.2, dash="4 4"))
    b.append(T((X(20000) + X(HI)) / 2, by + 36, "capped", 18, DIM, "middle"))
    for v, lab in ((1500, "1500 ms"), (3500, "3500 ms"), (8000, "8000 ms"), (20000, "20000 ms cap")):
        b.append(L(X(v), by - 6, X(v), by + bh + 8, INK, 1.5))
        b.append(T(X(v), by + bh + 30, lab, 18, INK, "middle", 700))
    # test vector 14: 900 (first move), 30000 (capped to 20000), six moves of 1000
    dy = 120
    b.append(C(X(900), dy, 11, stroke=DIM, sw=2, dash="4 3"))
    b.append(T(X(900), dy - 46, "1st move", 18, DIM, "middle"))
    b.append(T(X(900), dy - 24, "not timed", 18, DIM, "middle"))
    cx = X(1000)
    for j in range(6):
        b.append(C(cx + 28 + (j % 3) * 25, dy - 12 + (j // 3) * 25, 10, fill=ACC, op=0.3, stroke=ACC, sw=2))
    b.append(L(cx, dy - 12, cx, by - 6, ACC, 1.2, "3 3"))
    b.append(T(cx + 53, dy + 48, "6 moves at 1000", 18, SUB, "middle"))
    b.append(C(X(30000), dy, 11, stroke=WARM, sw=2))
    b.append(T(X(30000), dy - 22, "30000", 18, SUB, "middle"))
    b.append(f'<path d="M{X(30000)-12:.1f} {dy} C {X(26000):.1f} {dy+26} {X(22000):.1f} {dy+26} {X(20000)+10:.1f} {dy+6}" fill="none" stroke="{WARM}" stroke-width="2"/>')
    b.append(f'<path d="M{X(20000)+4:.1f} {dy+2} l9 1 l-4 8z" fill="{WARM}"/>')
    b.append(C(X(20000), dy, 10, fill=WARM, op=0.35, stroke=WARM, sw=2))
    b.append(T(X(20000) - 14, dy - 22, "counts as 20000", 18, WARM, "end"))
    # mean marker
    mx = X(3714)
    b.append(L(mx, 52, mx, by + bh, INK, 3))
    b.append(f'<path d="M{mx:.1f} {by+2} l-8 -12 h16z" fill="{INK}"/>')
    b.append(T(mx + 10, 46, "mean of 7 timed moves: 3714 ms", 21, INK, weight=700))
    b.append(T(mx + 10, 72, "Slow, no mistakes → Good", 18, WARM))
    if not face:
        for v, l1 in ((1500, "below: from recognition"), (3500, "above: had to think"), (8000, "above: worked it out")):
            b.append(T(X(v), by + bh + 54, l1, 18, SUB, "middle"))
    b.append(L(30, 382 if not face else 340, 1030, 382 if not face else 340, DIM, 1))
    yax = 382 if not face else 340
    b.append(f'<path d="M1030 {yax} l-9 -5 v10z" fill="{DIM}"/>')
    b.append(T(30, yax - 8, "mean time of the timed moves, logarithmic axis", 18, DIM))
    H2 = H if not face else 352
    label = ("The four time bands on a logarithmic axis: Fast below 1500 ms, Normal to 3500 ms, Slow to 8000 ms, "
             "Very slow above, each move capped at 20000 ms. Test vector 14 on an 8-move line: the first move (900 ms) "
             "is not timed, 30000 ms counts as 20000, six moves take 1000 ms; the mean of the 7 timed moves is "
             "3714 ms, Slow, and without mistakes the review is Good.")
    if fid:
        return svg(W, H2, "".join(b), label, fid=fid, title="The four time bands, with test vector 14 placed on them", desc=label, minw=716)
    return svg(W, H2, "".join(b), label, "sg-w")


def fig_bands_narrow():
    W, H = 340, 300
    X = time_axis(4, 336)
    b = []
    by, bh = 150, 52
    for name, a, z, col in BANDDEF:
        b.append(R(X(a), by, X(z) - X(a), bh, fill=col, op=0.16, stroke=col, sw=1.2))
        if name == "Very slow":
            b.append(T((X(a) + X(z)) / 2, by + 22, "Very", 15, INK, "middle", 700))
            b.append(T((X(a) + X(z)) / 2, by + 38, "slow", 15, INK, "middle", 700))
        else:
            b.append(T((X(a) + X(z)) / 2, by + 31, name, 15, INK, "middle", 700))
    b.append(R(X(20000), by, X(HI) - X(20000), bh, stroke=DIM, sw=1, dash="3 3"))
    for v, lab, anc in ((1500, "1500", "middle"), (3500, "3500", "middle"), (8000, "8000", "middle"), (20000, "20000", "middle")):
        b.append(L(X(v), by - 4, X(v), by + bh + 6, INK, 1.2))
        b.append(T(X(v), by + bh + 22, lab, 14, INK, anc, 700))
    b.append(T(4, by + bh + 44, "ms, logarithmic axis; 20000 is the cap", 14, DIM))
    dy = 104
    b.append(C(X(900), dy, 6, stroke=DIM, sw=1.5, dash="3 2"))
    b.append(T(X(900) - 6, dy - 14, "1st", 14, DIM, "middle"))
    cx = X(1000)
    for j in range(6):
        b.append(C(cx + 12 + (j % 3) * 12, dy - 6 + (j // 3) * 12, 5, fill=ACC, op=0.3, stroke=ACC, sw=1.5))
    b.append(T(cx + 24, dy + 30, "6 × 1000", 14, SUB, "middle"))
    b.append(C(X(30000), dy, 6, stroke=WARM, sw=1.5))
    b.append(C(X(20000), dy, 6, fill=WARM, op=0.35, stroke=WARM, sw=1.5))
    b.append(T(X(30000) + 2, dy - 14, "30000", 14, SUB, "middle"))
    b.append(T(X(20000) - 4, dy + 22, "→ 20000", 14, WARM, "middle"))
    mx = X(3714)
    b.append(L(mx, 30, mx, by + bh, INK, 2.5))
    b.append(T(4, 16, "Vector 14: mean of 7 timed moves", 14, SUB))
    b.append(T(mx + 6, 44, "3714 ms: Slow", 14.5, INK, weight=700))
    b.append(T(mx + 6, 62, "no mistakes → Good", 14, WARM))
    label = ("Time bands on a logarithmic axis with test vector 14: first move not timed, 30000 counts as 20000, "
             "six moves of 1000 ms, mean 3714 ms, Slow, Good.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Face 4: grade matrix
ROWS = [("No mistakes", "k = 0", ["Easy", "Good", "Good", "Hard"]),
        ("Below the limit", "0 < k ≤ G(M), 8+ moves", ["Good", "Good", "Hard", "Hard"]),
        ("At the limit", "k = L(M), k > 0", ["Hard"] * 4),
        ("Over the limit", "k > L(M)", ["Again"] * 4)]
COLS = [("Fast", "< 1500 ms"), ("Normal", "1500–3500"), ("Slow", "3500–8000"), ("Very slow", "> 8000 ms")]


def face_matrix_wide():
    W, H = 1050, 400
    b = []
    cx0, cw, gap = 300, 178, 10
    for j, (n, r) in enumerate(COLS):
        x = cx0 + j * (cw + gap) + cw / 2
        b.append(T(x, 24, n, 21, INK, "middle", 700))
        b.append(T(x, 48, r, 18, DIM, "middle"))
    for i, (lab, sub, cells) in enumerate(ROWS):
        y = 66 + i * 84
        b.append(T(0, y + 34, lab, 21, INK, weight=700))
        b.append(T(0, y + 60, sub, 18, DIM))
        for j, g in enumerate(cells):
            x = cx0 + j * (cw + gap)
            col = GRADE[g]
            key = (i == 0 and j == 0) or i == 2
            b.append(R(x, y, cw, 72, fill=col, op=0.22 if key else 0.1, stroke=col, sw=3 if key else 1.2, rx=8))
            b.append(T(x + cw / 2, y + 44, g, 23 if key else 21, INK, "middle", 700))
    b.append(R(cx0 - 6, 66 + 2 * 84 - 6, 4 * cw + 3 * gap + 12, 84, stroke=WARM, sw=0, rx=12))
    label = ("Grade by mistakes and time band. No mistakes: Easy, Good, Good, Hard. Below the limit, only on lines of 8 or more "
             "moves: Good, Good, Hard, Hard. At the limit: Hard in every band. Over the limit: Again in every band.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_matrix_narrow():
    W, H = 340, 372
    b = []
    cw, gap = 80, 6
    for j, (n, r) in enumerate(COLS):
        x = j * (cw + gap) + cw / 2
        b.append(T(x, 16, n, 14.5, INK, "middle", 700))
    for i, (lab, sub, cells) in enumerate(ROWS):
        y = 34 + i * 84
        b.append(T(0, y + 14, lab, 14.5, INK, weight=700))
        b.append(T(338, y + 14, sub, 14, DIM, "end"))
        for j, g in enumerate(cells):
            x = j * (cw + gap)
            col = GRADE[g]
            key = (i == 0 and j == 0) or i == 2
            b.append(R(x, y + 24, cw, 44, fill=col, op=0.22 if key else 0.1, stroke=col, sw=2.5 if key else 1, rx=6))
            b.append(T(x + cw / 2, y + 51, g, 15, INK, "middle", 700))
    label = "Grade by mistakes and time band: only no mistakes and Fast is Easy; at the limit Hard; over the limit Again."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Face 5: Hard share at recall 0.9
HS_LEN = [4, 7, 8, 10, 12, 14]
HS_ANY = [29, 37, 53, 58, 61, 73]
HS_DEC = [29, 37, 15, 19, 23, 11]


def hard_bars(x0, x1, y0, y1, fs, bw, gapin):
    b = []
    Y = lambda v: y1 - (y1 - y0) * v / 80
    step = (x1 - x0) / len(HS_LEN)
    for v in (0, 20, 40, 60, 80):
        b.append(L(x0, Y(v), x1, Y(v), LINE, 1))
        b.append(T(x0 - 6, Y(v) + fs * 0.35, f"{v}%", fs, DIM, "end"))
    for i, (m, a, d) in enumerate(zip(HS_LEN, HS_ANY, HS_DEC)):
        c = x0 + step * (i + 0.5)
        xa, xd = c - bw - gapin / 2, c + gapin / 2
        b.append(R(xa, Y(a), bw, y1 - Y(a), fill=DIM, op=0.55))
        b.append(T(xa + bw / 2, Y(a) - fs * 0.4, str(a), fs, SUB, "middle"))
        b.append(R(xd, Y(d), bw, y1 - Y(d), fill=ACC, op=0.9))
        b.append(T(xd + bw / 2, Y(d) - fs * 0.4, str(d), fs, ACC, "middle", 700))
        b.append(T(c, y1 + fs * 1.3, str(m), fs, SUB, "middle"))
    return b


def face_hard_wide():
    W, H = 780, 420
    b = hard_bars(66, 770, 70, 352, 19, 44, 6)
    b.append(T(418, 402, "player moves in the line", 19, DIM, "middle"))
    b.append(R(66, 8, 18, 14, fill=DIM, op=0.55) + T(92, 21, "any mistake gives at most Hard", 19, SUB))
    b.append(R(420, 8, 18, 14, fill=ACC, op=0.9) + T(446, 21, "decided: Good up to L(M) − 1", 19, INK, weight=700))
    label = ("Share of reviews that are Hard because of mistakes at per-move recall 0.9. Equal on 4 and 7 moves (29% and 37%); "
             "from 8 moves the decided rule gives 11% to 23% where any mistake capped at Hard would give 53% to 73%.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_hard_narrow():
    W, H = 340, 290
    b = hard_bars(36, 336, 56, 226, 14, 18, 3)
    b.append(T(186, 268, "player moves in the line", 14, DIM, "middle"))
    b.append(R(0, 4, 12, 10, fill=DIM, op=0.55) + T(18, 14, "any mistake: at most Hard", 14, SUB))
    b.append(R(0, 24, 12, 10, fill=ACC, op=0.9) + T(18, 34, "decided: Good up to L(M) − 1", 14, INK, weight=700))
    label = "Hard share from mistakes at recall 0.9: 73% against 11% on 14-move lines; equal on 4 and 7 moves."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 6 / face 6: hints and limits
BANDROWS = [("≤ 3 moves", 0, 0), ("4–7 moves", 1, 0), ("8–12 moves", 2, 1), ("13+ moves", 3, 2)]


def cell_for(k, L_, G_):
    if k > L_:
        return "Again", "Again"
    if k == L_ and k > 0:
        return "Hard", "Hard"
    if k == 0:
        return "time0", "Easy–Hard"
    return "timeG", "Good/Hard"


def fig_app_wide(fid=None):
    W, H = 1050, 420
    b = []
    lx, x0, cw = 0, 214, 136
    b.append(T(lx, 36, "REPEATING SCREEN", 18, VIO, mono=True, weight=600))
    b.append(T(lx, 136, "GRADE IF FINISHED", 18, DIM, mono=True))
    for k in range(6):
        cx = x0 + k * cw + cw / 2
        b.append(T(cx, 120, f"{k}", 24, INK, "middle", 700))
        if 1 <= k <= 4:
            b.append(R(cx - 56, 14, 112, 52, fill=VIO, op=0.12, stroke=VIO, sw=1.5, rx=8))
            b.append(f'<path d="M{cx-22} {50} L{cx+12} {26}" stroke="{VIO}" stroke-width="3" fill="none"/><path d="M{cx+18} {22} l-12 2 l6 9z" fill="{VIO}"/>')
            b.append(T(cx, 86, f"hint {k}", 18, SUB, "middle"))
        if k == 5:
            b.append(R(cx - 64, 14, 128, 52, fill=ALERT, op=0.14, stroke=ALERT, sw=2, rx=8))
            b.append(T(cx, 37, "review ends", 18, INK, "middle", 700))
            b.append(T(cx, 58, "saved as Again", 18, ALERT, "middle"))
    for i, (lab, L_, G_) in enumerate(BANDROWS):
        y = 152 + i * 62
        b.append(T(lx, y + 33, lab, 19, INK, weight=600))
        b.append(T(lx + 196, y + 33, f"L = {L_}", 18, DIM, "end"))
        for k in range(6):
            x = x0 + k * cw + 4
            if k == 5:
                b.append(R(x, y, cw - 8, 52, stroke=DIM, sw=1.2, rx=6, dash="5 4"))
                b.append(T(x + (cw - 8) / 2, y + 32, "not reached", 18, DIM, "middle"))
                continue
            kind, text = cell_for(k, L_, G_)
            col = {"time0": BLUE, "timeG": ACC, "Hard": WARM, "Again": ALERT}[kind]
            key = k == 4
            b.append(R(x, y, cw - 8, 52, fill=col, op=0.2 if key else 0.1, stroke=col, sw=2.5 if key else 1.2, rx=6))
            b.append(T(x + (cw - 8) / 2, y + 33, text, 19, INK, "middle", 700 if kind in ("Hard", "Again") else None))
    kx = x0 + 4 * cw + 4
    b.append(R(kx - 6, 144, cw + 4, 4 * 62 + 4, stroke=ALERT, sw=2.5, rx=10))
    b.append(T(x0, 412, "Easy–Hard: no mistakes, the time band decides · Good/Hard: below the limit, the time band decides", 18, SUB))
    label = ("Mistakes 0 to 5 in a Repeating review. The screen shows a hint after each of the first four mistakes and ends the review "
             "at the fifth, saving it as Again. Under the rule, 4 mistakes are over the limit on every line length "
             "(limits 0, 1, 2 and 3), so a finished review with 4 mistakes is Again too.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="Hints and the end of a review against the mistake limits", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_app_narrow():
    W, H = 340, 400
    b = []
    lx, cw = 76, 66
    heads = ["≤ 3", "4–7", "8–12", "13+"]
    b.append(T(0, 14, "mistakes", 14, DIM))
    b.append(T(lx + 2 * cw, 14, "moves in the line", 14, DIM, "middle"))
    for j, h in enumerate(heads):
        b.append(T(lx + j * cw + cw / 2, 34, h, 14.5, INK, "middle", 700))
    for k in range(6):
        y = 46 + k * 56
        b.append(T(0, y + 22, f"{k}", 16, INK, weight=700))
        if 1 <= k <= 4:
            b.append(T(16, y + 22, "hint", 14, VIO))
        if k == 5:
            b.append(T(16, y + 22, "ends", 14, ALERT))
        for j, (lab, L_, G_) in enumerate(BANDROWS):
            x = lx + j * cw + 2
            if k == 5:
                b.append(R(x, y, cw - 4, 46, stroke=DIM, sw=1, rx=5, dash="4 3"))
                b.append(T(x + (cw - 4) / 2, y + 28, "Again", 14, ALERT, "middle"))
                continue
            kind, text = cell_for(k, L_, G_)
            col = {"time0": BLUE, "timeG": ACC, "Hard": WARM, "Again": ALERT}[kind]
            key = k == 4
            b.append(R(x, y, cw - 4, 46, fill=col, op=0.2 if key else 0.1, stroke=col, sw=2 if key else 1, rx=5))
            if kind == "time0":
                b.append(T(x + (cw - 4) / 2, y + 20, "Easy to", 14, INK, "middle"))
                b.append(T(x + (cw - 4) / 2, y + 37, "Hard", 14, INK, "middle"))
            elif kind == "timeG":
                b.append(T(x + (cw - 4) / 2, y + 20, "Good", 14, INK, "middle"))
                b.append(T(x + (cw - 4) / 2, y + 37, "or Hard", 14, INK, "middle"))
            else:
                b.append(T(x + (cw - 4) / 2, y + 28, text, 14.5, INK, "middle", 700))
    b.append(R(lx - 2, 46 + 4 * 56 - 4, 4 * cw + 2, 54, stroke=ALERT, sw=2, rx=7))
    label = ("Mistakes 0 to 5 against line length: hints after mistakes 1 to 4, the review ends at 5; 4 mistakes are already Again on every line length.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 7 / face 7: the earlier rule
MIS = [("0", 61.6, ACC), ("1", 24.3, ALERT), ("2", 9.3, ALERT), ("3", 3.3, ALERT), ("4+", 1.5, ALERT)]


def mistakes_bar(x0, x1, y, h, fs, narrow=False):
    b = []
    x = x0
    span = x1 - x0
    pos = []
    for i, (lab, v, col) in enumerate(MIS):
        w = span * v / 100
        op = 0.35 if i == 0 else 0.55 - i * 0.08
        b.append(R(x, y, w, h, fill=col, op=op, stroke="#0d1117", sw=1))
        pos.append((x, w))
        x += w
    # labels
    x, w = pos[0]
    b.append(T(x + 10, y + h / 2 + fs * 0.36, f"no mistake: 61.6%", fs, INK, weight=700))
    x, w = pos[1]
    b.append(T(x + w / 2, y + h / 2 + fs * 0.36, "1: 24.3%" if not narrow else "1", fs, INK, "middle", 700))
    if not narrow:
        x, w = pos[2]
        b.append(T(x + w / 2, y + h / 2 + fs * 0.36, "2: 9.3%", fs * 0.9, INK, "middle"))
        for (lab, v, _), (xx, ww), dy in zip(MIS[3:], pos[3:], (1, 2)):
            b.append(L(xx + ww / 2, y + h, xx + ww / 2, y + h + 14 + (dy - 1) * 26, DIM, 1))
            b.append(T(xx + ww / 2 + 4, y + h + 30 + (dy - 1) * 26, f"{lab}: {v}%", fs * 0.9, SUB, "end"))
    a0 = pos[1][0]
    b.append(f'<path d="M{a0:.1f} {y-10} v-12 H{x1:.1f} v12" fill="none" stroke="{ALERT}" stroke-width="2.5"/>')
    return b, pos


def face_earlier_wide():
    W, H = 1050, 400
    b = []
    b.append(T(0, 22, "SYNTHETIC REVIEWS BY MISTAKES (123,891 REVIEWS)", 18, DIM, mono=True))
    bb, pos = mistakes_bar(0, 1050, 96, 64, 21)
    b += bb
    a0 = pos[1][0]
    b.append(T((a0 + 1050) / 2, 62, "38.4%: every one Again under the earlier rule", 21, ALERT, "middle", 700))
    # one mistake: earlier vs decided
    y0 = 250
    b.append(T(0, y0 - 24, "ONE MISTAKE, BY LINE LENGTH", 18, DIM, mono=True))
    cols = [("3 moves or fewer", 210), ("4–7 moves", 420), ("8–12 moves", 630), ("13 moves or more", 840)]
    for lab, x in cols:
        b.append(T(x + 100, y0 + 2, lab, 19, SUB, "middle"))
    b.append(T(0, y0 + 50, "Earlier rule", 21, INK, weight=700))
    b.append(T(0, y0 + 116, "Decided rule", 21, INK, weight=700))
    b.append(R(210, y0 + 18, 830, 50, fill=ALERT, op=0.14, stroke=ALERT, sw=2, rx=8))
    b.append(T(625, y0 + 50, "Again on every line", 21, INK, "middle", 700))
    dec = [("Again", ALERT), ("Hard", WARM), ("Good or Hard by time", ACC), ("Good or Hard by time", ACC)]
    for (lab, x), (g, col) in zip(cols, dec):
        b.append(R(x, y0 + 84, 200, 50, fill=col, op=0.14, stroke=col, sw=2, rx=8))
        b.append(T(x + 100, y0 + 116, g, 19 if len(g) > 8 else 21, INK, "middle", 700))
    label = ("Of 123,891 synthetic reviews, 61.6% had no mistake and 38.4% had one or more; the earlier rule made all of "
             "those Again. One mistake: Again on every line under the earlier rule; under the decided rule Again on 3-move "
             "lines, Hard on 4 to 7, Good or Hard by time from 8 moves.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_earlier_narrow():
    W, H = 340, 410
    b = []
    b.append(T(0, 14, "Synthetic reviews by mistakes", 14, DIM))
    bb, pos = mistakes_bar(0, 340, 70, 40, 14, narrow=True)
    b += bb
    b.append(T(340, 40, "38.4%: all Again (earlier)", 14.5, ALERT, "end", 700))
    b.append(T(0, 130, "2: 9.3% · 3: 3.3% · 4+: 1.5%", 14, SUB))
    b.append(T(340, 130, "1: 24.3%", 14, SUB, "end"))
    y0 = 170
    b.append(T(0, y0, "One mistake, by line length", 14, DIM))
    b.append(T(150, y0 + 26, "Earlier", 14.5, INK, "middle", 700))
    b.append(T(272, y0 + 26, "Decided", 14.5, INK, "middle", 700))
    rows = [("≤ 3 moves", "Again", ALERT), ("4–7 moves", "Hard", WARM), ("8–12 moves", "Good/Hard", ACC), ("13+ moves", "Good/Hard", ACC)]
    for i, (lab, g, col) in enumerate(rows):
        y = y0 + 40 + i * 48
        b.append(T(0, y + 25, lab, 14.5, SUB))
        b.append(R(98, y, 104, 38, fill=ALERT, op=0.14, stroke=ALERT, sw=1.5, rx=6))
        b.append(T(150, y + 24, "Again", 14.5, INK, "middle", 700))
        b.append(R(218, y, 120, 38, fill=col, op=0.14, stroke=col, sw=1.5, rx=6))
        b.append(T(278, y + 24, g, 14.5, INK, "middle", 700))
    label = "Earlier rule: any mistake Again, 38.4% of synthetic reviews. Decided: one mistake is Again, Hard or Good/Hard by line length."
    return svg(W, H, "".join(b), label, "sg-n")


def fig_earlier_chapter(fid):
    W, H = 1050, 500
    b = []
    b.append(T(0, 22, "A · SYNTHETIC REVIEWS BY MISTAKES, GRADED BY THE EARLIER RULE (123,891 REVIEWS)", 18, DIM, mono=True))
    bb, pos = mistakes_bar(0, 1050, 96, 60, 20)
    b += bb
    a0 = pos[1][0]
    b.append(T((a0 + 1050) / 2, 62, "38.4%: every one Again", 20, ALERT, "middle", 700))
    y = 292
    b.append(T(0, y - 26, "B · TIME BOUNDARIES ON ONE LOGARITHMIC AXIS (MS)", 18, DIM, mono=True))
    lo, hi = 200, 30000
    X = lambda v: 250 + (log10(v) - log10(lo)) / (log10(hi) - log10(lo)) * (1040 - 250)
    b.append(T(0, y + 28, "Earlier rule", 20, INK, weight=700))
    b.append(T(0, y + 52, "time per move − baseline", 18, DIM))
    for name, a, z, col in (("Easy", lo, 500, BLUE), ("Good", 500, 1800, ACC), ("Hard", 1800, hi, WARM)):
        b.append(R(X(a), y, X(z) - X(a), 48, fill=col, op=0.14, stroke=col, sw=1.2))
        b.append(T((X(a) + X(z)) / 2, y + 31, name, 19, INK, "middle", 700))
    y2 = y + 92
    b.append(T(0, y2 + 28, "Decided rule", 20, INK, weight=700))
    b.append(T(0, y2 + 52, "mean of timed moves", 18, DIM))
    for name, a, z, col in (("Fast", lo, 1500, BLUE), ("Normal", 1500, 3500, ACC), ("Slow", 3500, 8000, WARM), ("Very slow", 8000, 20000, ALERT)):
        b.append(R(X(a), y2, X(z) - X(a), 48, fill=col, op=0.14, stroke=col, sw=1.2))
        b.append(T((X(a) + X(z)) / 2, y2 + 31, name, 19, INK, "middle", 700))
    b.append(R(X(20000), y2, X(hi) - X(20000), 48, stroke=DIM, sw=1, dash="4 4"))
    for v in (500, 1800):
        b.append(T(X(v), y - 8, f"{v:,}", 18, INK, "middle", 700))
    for v in (1500, 3500, 8000, 20000):
        b.append(T(X(v), y2 + 72, f"{v}", 18, INK, "middle", 700))
    label = ("Panel A: of 123,891 synthetic Repeating reviews, 61.6% had no mistake, 24.3% one, 9.3% two, 3.3% three and 1.5% four "
             "or more; the earlier rule made all 38.4% with a mistake Again. Panel B: the earlier rule graded the time per move "
             "minus the baseline with boundaries at 500 and 1,800 ms; the decided rule grades the mean of the timed moves with "
             "boundaries at 1500, 3500 and 8000 ms and a cap at 20000 ms.")
    return svg(W, H, "".join(b), label, fid=fid, title="What the earlier rule did with mistakes and with time", desc=label, minw=716)


# ---------------------------------------------------------------- Figure 8 / face 8: validation checks on the time axis
def fig_checks_wide(fid=None):
    W, H = 1050, 410
    X = time_axis(250, 1040)
    b = []
    by = 60
    for name, a, z, col in BANDDEF:
        b.append(R(X(a), by, X(z) - X(a), 44, fill=col, op=0.12, stroke=col, sw=1))
        b.append(T((X(a) + X(z)) / 2, by + 28, name, 19, INK, "middle", 700))
    b.append(R(X(20000), by, X(HI) - X(20000), 44, stroke=DIM, sw=1, dash="4 4"))
    for v, lab in ((1500, "1500"), (3500, "3500"), (8000, "8000"), (20000, "20000 cap")):
        b.append(L(X(v), by - 8, X(v), by + 56, INK, 1.5))
        b.append(T(X(v), by - 16, lab, 18, INK, "middle", 700))
    b.append(T(0, by + 28, "Time boundaries (ms)", 19, SUB))
    # checks
    def card(x, y, w, n, head, body, col, h=86):
        out = [R(x, y, w, h, fill=col, op=0.08, stroke=col, sw=1.5, rx=8)]
        out.append(T(x + 14, y + 28, f"{n} · {head}", 19, INK, weight=700))
        for k, line in enumerate(body):
            out.append(T(x + 14, y + 54 + k * 22, line, 18, SUB))
        return out
    b += card(0, 170, 236, 1, "Simulation", ["pass chance vs pass", "rate by line length"], VIO, 104)
    b.append(T(0, 300, "tests the mistake limits,", 18, DIM))
    b.append(T(0, 322, "not a time value", 18, DIM))
    cx = X(1500)
    b += card(cx - 112, 150, 236, 2, "Physical floor", ["fastest first-try", "moves (5th percentile)"], ACC, 104)
    b.append(varrow(cx, 148, by + 48, ACC))
    b += card(cx - 112, 280, 236, 4, "Device", ["mouse vs touch:", "share of Fast"], ACC, 104)
    b.append(f'<path d="M{cx-112} 332 h-22 V{by+64} H{cx-8}" fill="none" stroke="{ACC}" stroke-width="1.5"/>')
    b.append(f'<path d="M{cx-2} {by+64} l-9 -5 v10z" fill="{ACC}"/>')
    x3, x8 = X(3500), X(8000)
    b += card(x3 + 6, 170, 286, 3, "Next review", ["more mistakes at the line's", "next review above the", "boundary? move it there"], WARM, 126)
    b.append(varrow(x3 + 30, 168, by + 48, WARM))
    b.append(varrow(x8 + 30, 168, by + 48, WARM))
    xc = X(20000)
    b.append(L(xc, by + 56, xc, 186, DIM, 1.2, "3 3"))
    b.append(T(xc - 6, 210, "cap: no", 18, DIM))
    b.append(T(xc - 6, 232, "planned", 18, DIM))
    b.append(T(xc - 6, 254, "check", 18, DIM))
    label = ("The validation plan on the time axis, not run. Check 1, simulation, compares predicted and observed pass rates by line "
             "length and tests the mistake limits. Check 2, the physical floor from the fastest first-try moves, and check 4, mouse "
             "against touch, test the 1500 ms boundary. Check 3, more mistakes at the next review, tests 3500 and 8000 ms. "
             "No check targets the 20000 ms cap.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="Which planned check tests which boundary", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_checks_narrow():
    W, H = 340, 420
    b = []
    # vertical log axis on the left: low at top
    y0, y1 = 20, 330
    Y = lambda v: y0 + (log10(v) - log10(LO)) / (log10(HI) - log10(LO)) * (y1 - y0)
    for name, a, z, col in BANDDEF:
        b.append(R(0, Y(a), 70, Y(z) - Y(a), fill=col, op=0.14, stroke=col, sw=1))
        b.append(T(35, (Y(a) + Y(z)) / 2 + 5, name if name != "Very slow" else "V. slow", 15, INK, "middle", 700))
    b.append(R(0, Y(20000), 70, Y(HI) - Y(20000), stroke=DIM, sw=1, dash="3 3"))
    for v in (1500, 3500, 8000, 20000):
        b.append(L(0, Y(v), 92, Y(v), INK, 1.2))
        b.append(T(96, Y(v) + 5, f"{v}", 14, INK, weight=700))
    items = [(1500, "2 · floor: fastest moves", ACC, -14), (1500, "4 · mouse vs touch", ACC, 6),
             (3500, "3 · next-review mistakes", WARM, 5), (8000, "3 · next-review mistakes", WARM, 5),
             (20000, "cap: no planned check", DIM, 5)]
    for v, txt, col, dy in items:
        b.append(T(146, Y(v) + dy + 4, txt, 14, col if col != DIM else DIM))
    b.append(T(0, 366, "1 · simulation: pass rate by line", 14, VIO))
    b.append(T(0, 384, "length tests the mistake limits", 14, VIO))
    b.append(T(0, 410, "time axis in ms, logarithmic", 14, DIM))
    label = "Planned checks: floor and device test 1500 ms, next-review mistakes test 3500 and 8000 ms, no check for the cap; simulation tests the limits."
    return svg(W, H, "".join(b), label, "sg-n")


def proposal_tile(x, y, w, h, label, color, detail=None, dashed=False):
    box = R(x, y, w, h, fill=color, stroke=color, op=0.1, rx=7,
            dash="5 4" if dashed else None)
    middle = x + w / 2
    if detail:
        return (box + T(middle, y + h / 2 - 2, label, 20, INK, "middle", 700)
                + T(middle, y + h / 2 + 20, detail, 16, SUB, "middle"))
    return box + T(middle, y + h / 2 + 6, label, 19, INK, "middle", 600)


def proposal_overview():
    b = [T(12, 27, "THREE REVIEWS OF A NINE-MOVE LINE", 17, DIM, mono=True),
         T(490, 27, "1 · MISTAKES", 17, WARM, mono=True),
         T(755, 27, "2 · TIME", 17, ACC, mono=True),
         T(993, 27, "GRADE", 17, DIM, "middle", mono=True)]
    rows = [("ftttttttt", "All nine right on the first try", "0 missed", "Clean review", "1.0 s average", "Fast", "Easy"),
            ("ftxtttttt", "Move 3 took a retry", "1 missed", "At the allowance", "Skip timing", "Accuracy decides", "Hard"),
            ("ftxtx", "Test stops at move 5", "2 missed", "Over the allowance", "Skip timing", "Review ends", "Again")]
    for i, (moves, note, count, limit, time, band, grade) in enumerate(rows):
        y = 88 + 110 * i
        for j in range(9):
            x = 26 + 46 * j
            b.append(move_dot(x, y, 15, moves[j]) if j < len(moves) else L(x-7, y, x+7, y, DIM))
        b.extend([T(12, y+42, note, 17, SUB), arrow(426, y, 476),
                  proposal_tile(480, y-32, 206, 64, count, ALERT if grade == "Again" else WARM, limit),
                  arrow(690, y, 722), proposal_tile(726, y-32, 182, 64, time, ACC if i == 0 else DIM, band, i != 0),
                  arrow(911, y, 943), pill(946, y-23, 96, 46, grade, 20)])
    b.append(T(12, 383, "Dashed circle = first turn (untimed)     × = missed position     – = unplayed", 17, SUB))
    return svg(1050, 400, "".join(b), "Nine moves allow one miss. A clean one-second average earns Easy, one miss earns Hard, and a second miss ends the review as Again.")


def proposal_accuracy():
    from math import comb
    b = [L(65, 23, 102, 23, DIM, 3, "6 4"), T(111, 29, "Any miss ends the review", 17, SUB),
         L(375, 23, 413, 23, ACC, 4), T(422, 29, "Proposed allowance", 17, INK, weight=700)]
    lengths = range(1, 17)
    x = lambda m: 65 + (m-1)*45
    y = lambda p: 312-250*p
    for a, z, limit in [(1,4,0),(5,9,1),(10,14,2),(15,16,3)]:
        left, right = max(52,x(a)-22), min(758,x(z)+22)
        b.extend([R(left, 59, right-left, 254, SUB, op=0.035 if limit%2 else 0.075),
                  T((left+right)/2, 83, str(limit), 24, ACC, "middle", 700)])
    for pct in range(0, 81, 20):
        yy = y(pct/100)
        b.extend([L(53,yy,758,yy,LINE,1), T(48,yy+5,f"{pct}%",15,SUB,"end")])
    for baseline, color in [(True,DIM),(False,ACC)]:
        prev = None
        for m in lengths:
            limit = 0 if baseline else min(3,m//5)
            p = sum(comb(m,k)*0.1**k*0.9**(m-k) for k in range(limit+1,m+1))
            point = (x(m),y(p))
            if prev:
                b.append(L(*prev,*point,color,2 if baseline else 4,"6 4" if baseline else None))
            if not baseline:
                b.append(C(*point,4.5,ACC))
            prev = point
    for m in [1,4,5,9,10,14,15,16]:
        b.append(T(x(m),339,str(m),15,SUB,"middle"))
    b.extend([T(410,369,"Player moves in the line",18,SUB,"middle"),
              T(788,85,"0 → 3",38,ACC,weight=700),T(788,113,"allowed misses",18,SUB),
              T(788,173,"34%",36,INK,weight=700),T(788,200,"Again on 4 moves",18,SUB),
              T(788,259,"8%",36,ACC,weight=700),T(788,286,"Again on 5 moves",18,SUB),
              T(55,399,"Model: each fresh move independently has a 10% chance of a miss. No shared credit.",16,DIM)])
    return svg(1050,415,"".join(b),"Modeled probability of Again. With independent 10% misses, moving from four to five moves introduces one allowed miss and reduces Again from 34% to 8%.")


def proposal_time(checks=False):
    # Place marks on a logarithmic scale, shared by timing and validation.
    x = lambda t: 45 + 960 * (log10(t)-log10(400))/(log10(40000)-log10(400))
    a, edge, cap, end = [x(t) for t in (400,1500,20000,40000)]
    y = 66 if checks else 215
    b = []
    for left,right,label,col in [(a,edge,"Fast",BLUE),(edge,cap,"Normal",ACC),(cap,end,"Capped",DIM)]:
        b.extend([R(left,y,right-left,60,fill=col,stroke=col,op=.13,dash="4 3" if col==DIM else None),
                  T((left+right)/2,y+38,label,21,INK,"middle",700)])
    for value,label in [(edge,"1.5 s"),(cap,"20 s cap")]:
        b.extend([L(value,y-8,value,y+68,INK),T(value,y-16 if checks else y+91,label,17,INK,"middle",700)])
    if checks:
        for left,top,w,title,detail,col,target in [
            (24,205,280,"1 · Accuracy","Replay 4/5 and 9/10 moves",VIO,None),
            (361,160,285,"2 · Speed boundary","Test 1,499 and 1,500 ms",ACC,edge),
            (710,160,313,"3 · Long pauses","Replay 20 s and 30 s turns",WARM,cap),
            (361,275,285,"4 · Next review","Compare errors after Easy / Good",ACC,None)]:
            if target is not None:
                b.extend([L(left+w/2,top,left+w/2,top-17,col),L(left+w/2,top-17,target,top-17,col),varrow(target,top-17,y+61,col)])
            b.append(proposal_tile(left,top,w,74,title,col,detail))
        b.append(T(25,390,"Planned checks · collect mouse and touch timings before calibrating the boundary.",17,SUB))
    else:
        for j in range(6):
            b.append(C(46+22*j,49,8,ACC,ACC,1,0.2))
        b.extend([T(30,82,"Six credited moves",16,SUB), move_dot(241,49,10,"f"),T(194,82,"First fresh turn",16,SUB),
                  T(30,109,"These seven turns supply no time.",17,DIM),
                  T(400,62,"Two eligible turns: 1 s and 30 s",21,INK,weight=700),
                  T(400,92,"Cap the second at 20 s. Mean = (1 + 20) / 2 = 10.5 s.",18,SUB),
                  T(x(10500)-12,164,"10.5 s → Good",19,ACC,"end",700),
                  varrow(x(10500),138,y,INK),C(x(30000),144,10,stroke=WARM),
                  L(cap,144,x(30000)-10,144,WARM),C(cap,144,8,WARM),
                  T(cap,119,"30 s counts as 20 s",16,WARM,"middle"),
                  T(45,356,"Clean review · under 1.5 s earns Easy. Exactly 1.5 s or an empty timing sample earns Good.",18,SUB)])
    return svg(1050,410,"".join(b),"Planned boundary checks for accuracy, timing and next-review outcomes." if checks else "Six shared moves and the first fresh move are untimed. A one-second turn and a thirty-second turn yield a capped mean of 10.5 seconds and Good.")


def proposal_matrix():
    b = []
    for j, (name, detail) in enumerate([("Fast","< 1.5 s"),("Normal","≥ 1.5 s"),("No timed moves","Fallback")]):
        cx = 378+253*j
        b.extend([T(cx,35,name,22,INK,"middle",700),T(cx,60,detail,17,SUB,"middle")])
    for i, (label, sub, grades) in enumerate([
            ("Clean finish","0 missed positions",("Easy","Good","Good")),
            ("Within allowance","1 or more misses",("Hard",)*3),
            ("Over allowance","Test ends immediately",("Again",)*3),
            ("Player stops","Chooses “I don’t know”",("Again",)*3)]):
        y=83+i*76
        b.extend([T(15,y+26,label,21,INK,weight=700),T(15,y+50,sub,16,SUB)])
        for j,g in enumerate(grades):
            b.append(proposal_tile(254+253*j,y,245,64,g,GRADE[g]))
    return svg(1050,392,"".join(b),"Clean reviews earn Easy when fast and Good otherwise. Passing with any misses earns Hard. Exceeding the allowance or stopping earns Again.")


def proposal_shared():
    b=[R(62,12,20,14,DIM),T(92,25,"Whole line graded",18,SUB),R(322,12,20,14,ACC),T(352,25,"Fresh moves played",18,INK,weight=700)]
    for v in (0,3,6,9):
        yy=303-v*22
        b.extend([L(58,yy,704,yy,LINE,1),T(46,yy+5,str(v),17,SUB,"end")])
    for j,(name,fresh) in enumerate([("No shared moves",9),("First 3 credited",6),("First 6 credited",3)]):
        cx=160+217*j
        for k,(value,col) in enumerate([(9,DIM),(fresh,ACC)]):
            left=cx-47+50*k
            b.extend([R(left,303-value*22,43,value*22,col),T(left+21,294-value*22,str(value),19,col,"middle",700)])
        b.append(T(cx,335,name,16,SUB,"middle"))
    b.extend([T(750,97,"6 credited",35,ACC,weight=700),T(750,125,"from the previous line",17,SUB),
              T(750,195,"3 fresh",35,INK,weight=700),T(750,222,"played after the split",17,SUB),
              T(750,286,"1 miss allowed",26,WARM,weight=700),T(750,313,"across the nine moves",17,SUB),
              T(58,381,"Only a consecutive first-try prefix carries over. A miss at move 4 leaves six fresh moves.",17,SUB)])
    return svg(1050,402,"".join(b),"Nine-move examples. Crediting zero, three or six consecutive moves leaves nine, six or three fresh moves. The nine-move allowance stays one.")


def proposal_result():
    b=[T(12,36,"REPEATING SCREEN",17,VIO,mono=True)]
    for j,(txt,detail,col) in enumerate([("First miss","Count once",VIO),("Retry","Same position",VIO),("Over limit","Save Again",ALERT),("After saving","Show corrections",ACC)]):
        b.append(proposal_tile(207+208*j,9,198,61,txt,col,detail))
    b.append(T(13,105,"DISTINCT MISSES",16,DIM,mono=True))
    for j in range(5):
        b.append(T(290+166*j,106,str(j),22,INK,"middle",700))
    for i,name in enumerate(["1–4 moves","5–9 moves","10–14 moves","15+ moves"]):
        y=123+55*i
        b.append(T(12,y+31,name,19,INK,weight=700))
        for misses in range(5):
            label=("Easy / Good" if not misses else "Hard" if misses<=i else "Save Again" if misses==i+1 else "Unreached")
            color={"Easy / Good":BLUE,"Hard":WARM,"Save Again":ALERT,"Unreached":DIM}[label]
            b.append(proposal_tile(211+166*misses,y,157,47,label,color,dashed=label=="Unreached"))
    b.extend([T(12,373,"Early or due: save one grade and update the schedule. Two consecutive Agains send the line to Learning.",17,SUB)])
    return svg(1050,394,"".join(b),"Stop on the first, second, third or fourth distinct miss for lengths 1–4, 5–9, 10–14 or 15+. Retries of a missed position do not add another miss.")


def proposal_comparison():
    cases=[("4 moves","1 miss","Hard","Again"),("9 moves","1 miss · fast","Good","Hard"),("9 moves","2 misses","Hard","Again"),("10 moves","2 misses","Hard","Hard")]
    b=[T(15,31,"FOUR WORKED REVIEWS",17,DIM,mono=True)]
    for left,width,label,col in [(15,753,"3 grades change",ALERT),(768,251,"1 stays Hard",ACC)]:
        b.extend([R(left,75,width,59,col,op=.38),T(left+width/2,112,label,21,INK,"middle",700)])
    b.extend([L(16,60,767,60,ALERT,2),L(16,60,16,69,ALERT,2),L(767,60,767,69,ALERT,2),
              T(14,270,"Today",20,INK,weight=700),T(14,341,"Proposed",20,INK,weight=700)])
    for j,(name,detail,old,new) in enumerate(cases):
        x=173+215*j
        b.extend([T(x+102,191,name,20,INK,"middle",700),T(x+102,216,detail,17,SUB,"middle"),
                  proposal_tile(x,236,204,55,old,GRADE[old]),proposal_tile(x,307,204,55,new,GRADE[new])])
    return svg(1050,383,"".join(b),"Four illustrative cases, not population rates. Hard becomes Again for one miss in four or two in nine. Fast with one miss in nine changes from Good to Hard. Two in ten stays Hard.")




# ---------------------------------------------------------------- Proposal tab (record section 11)
# Worked lines of record section 11.1: Tartakower (line 993, 11 Black moves) and
# Ilyin-Zhenevsky (line 990, 8 Black moves), sharing six Black moves through 6...Nc6.
SHARED = ["Nf6", "Nd5", "d6", "Nb6", "dxe5", "Nc6"]
TARTAKOWER = ["Bf5", "e6", "Qd7", "O-O-O", "Be7"]
ILYIN = ["Bg4", "fxe6"]
LIMIT_BANDS = [("≤ 3 moves", 0), ("4–7 moves", 1), ("8–12 moves", 2), ("13+ moves", 3)]


def mistake_limit(m):
    return 0 if m <= 3 else 1 if m <= 7 else 2 if m <= 12 else 3


def tile(x, y, w, h, label, color, detail=None, dashed=False, op=0.1, size=19):
    box = R(x, y, w, h, fill=color, stroke=color, op=op, rx=7, dash="5 4" if dashed else None)
    mid = x + w / 2
    if detail:
        return box + T(mid, y + h / 2 - 3, label, size, INK, "middle", 700) + T(mid, y + h / 2 + 19, detail, 15, SUB, "middle")
    return box + T(mid, y + h / 2 + 6, label, size, INK, "middle", 600)


def credited_dot(x, y, r):
    return C(x, y, r, fill=ACC, op=0.08, stroke=ACC, sw=1.5, dash="2 3")


def prop_shared():
    b = [T(12, 26, "TWO ALEKHINE LINES, PLAYED AS BLACK IN ONE SESSION", 15, DIM, mono=True)]
    x0, dx, r = 40, 62, 17
    y_t, y_i = 96, 196
    # trunk
    for j, mv in enumerate(SHARED):
        x = x0 + dx * j
        b += [move_dot(x, 146, r, "t"), T(x, 186, f"{j+1}…{mv}", 14, SUB, "middle")]
    bx = x0 + dx * 5
    b += [T(bx + 12, 126, "branch point", 14, WARM, weight=700),
          L(bx + r, 146, bx + 46, y_t, WARM, 2), L(bx + r, 146, bx + 46, y_i + 30, WARM, 2)]
    for j, mv in enumerate(TARTAKOWER):
        x = bx + 64 + 74 * j
        b += [move_dot(x, y_t, r, "t"), T(x, y_t - 26, f"{j+7}…{mv}", 14, SUB, "middle")]
    b.append(T(bx + 64 + 74 * 5 - 20, y_t + 6, "Tartakower · 11", 17, INK, weight=700))
    for j, mv in enumerate(ILYIN):
        x = bx + 64 + dx * j
        b += [C(x, y_i + 30, r, fill=VIO, op=0.22, stroke=VIO, sw=2.5), T(x, y_i + 66, f"{j+7}…{mv}", 14, SUB, "middle")]
    b.append(T(bx + 64 + dx * 2 - 10, y_i + 36, "Ilyin-Zhenevsky · 8", 17, INK, weight=700))
    # bottom comparison rows
    y = 300
    b += [L(12, 272, 1040, 272, LINE, 1), T(12, y + 6, "Second line today", 17, INK, weight=700),
          T(12, y + 56, "Proposed (P1)", 17, VIO, weight=700)]
    for j in range(8):
        x = 230 + 40 * j
        b.append(move_dot(x, y, 13, "f" if j == 0 else "t"))
        b.append(credited_dot(x, y + 50, 13) if j < 6 else C(x, y + 50, 13, fill=VIO, op=0.22, stroke=VIO, sw=2.5))
    b += [T(560, y + 6, "8 moves from move 1, each a fresh test", 16, SUB),
          T(560, y + 56, "6 credited, 2 fresh from the branch point", 16, SUB),
          T(1040, y + 6, "M = 8", 17, INK, "end", 700), T(1040, y + 56, "M = 8, F = 2", 17, VIO, "end", 700),
          move_dot(240, 378, 8, "t"), T(254, 383, "played", 14, SUB), credited_dot(330, 378, 8), T(344, 383, "credited", 14, SUB),
          C(430, 378, 8, fill=VIO, op=0.22, stroke=VIO, sw=2), T(444, 383, "fresh after the branch", 14, SUB),
          move_dot(640, 378, 8, "f"), T(654, 383, "first move, not timed", 14, SUB)]
    return svg(1050, 392, "".join(b), "The Tartakower and Ilyin-Zhenevsky lines share six Black moves, 1...Nf6 to 6...Nc6, and branch there. Today the second line is replayed from move 1, eight fresh moves. Proposed: its six shared moves are credited and only 7...Bg4 and 8...fxe6 are played; the graded length stays 8.")


def prop_timing():
    b = [T(12, 26, "ILYIN-ZHENEVSKY BY PLAYER MOVE · 7…Bg4 MISSED · OTHER MOVES 1000 ms", 15, DIM, mono=True)]
    rows = [("Alone, today", ["f", "t", "t", "t", "t", "t", "x", "t"], "6 timed", "T̄ = 1000 ms · Fast", ACC),
            ("After credit", ["c", "c", "c", "c", "c", "c", "x", "t"], "1 timed", "Fast today · N1: Normal", VIO)]
    for i, (name, kinds, count, band, col) in enumerate(rows):
        y = 92 + 104 * i
        b.append(T(12, y + 6, name, 18, INK, weight=700))
        for j, k in enumerate(kinds):
            xx = 210 + 46 * j
            b.append(credited_dot(xx, y, 15) if k == "c" else move_dot(xx, y, 15, k))
            if i == 0:
                b.append(T(xx, y - 26, str(j + 1), 14, SUB, "middle"))
        b += [arrow(580, y, 616, DIM), tile(620, y - 32, 160, 64, count, col, None, op=0.12, size=20),
              arrow(784, y, 816, DIM), T(822, y + 6, band, 17, INK, weight=600)]
    # N1 rule strip
    y = 290
    b += [L(12, 252, 1040, 252, LINE, 1), T(12, y - 8, "N1 · TIMED MOVES NEEDED BEFORE TIME CAN CHANGE THE GRADE", 15, VIO, mono=True)]
    for j, (label, today_band, n1_band) in enumerate([("0 timed", "Normal", "Normal"), ("1–2 timed", "band of T̄", "Normal"), ("3 or more", "band of T̄", "band of T̄")]):
        xx = 12 + 345 * j
        b += [T(xx, y + 26, label, 18, INK, weight=700),
              T(xx, y + 52, f"today: {today_band}", 16, SUB), T(xx, y + 76, f"N1: {n1_band}", 16, VIO if today_band != n1_band else SUB, weight=600 if today_band != n1_band else None)]
    b += [credited_dot(20, 382, 8), T(34, 387, "credited, no time", 14, SUB), move_dot(200, 382, 8, "x"), T(214, 387, "mistake, no time", 14, SUB),
          move_dot(370, 382, 8, "f"), T(384, 387, "first move, no time", 14, SUB), move_dot(560, 382, 8, "t"), T(574, 387, "timed", 14, SUB)]
    return svg(1050, 398, "".join(b), "The Ilyin-Zhenevsky line with 7...Bg4 missed. Played alone it has 6 timed moves averaging 1000 ms, Fast. After credit only 8...fxe6 is timed. Under N1, fewer than three timed moves use the Normal band, as zero timed moves do today.")


def prop_map():
    """The proposed review, step by step, with the point where each new idea acts."""
    steps = [("Start", "branch point, shared", "moves credited"), ("Fresh moves", "played without", "hints"),
             ("Wrong move", "taken back,", "retried"), ("Review ends", "last move, limit", "or Again"),
             ("Grade", "table of section 3,", "full-line allowance"), ("Afterwards", "grade saved,", "corrections")]
    ideas = {0: ("N2", "a shared miss counts", "in the next line too"), 1: ("N1", "time needs at least", "3 timed moves"),
             2: ("N3", "3 wrong attempts on", "one position end it"), 4: ("N5", "Again when k is", "over min(A, F − 1)"),
             5: ("N4", "replay each missed", "position once")}
    b = [T(12, 26, "ONE REVIEW UNDER THE EXISTING PROPOSALS · WHERE EACH NEW IDEA ACTS", 15, DIM, mono=True)]
    w, gap = 150, 23
    for j, (a, d1, d2) in enumerate(steps):
        x = 12 + (w + gap) * j
        b += [R(x, 48, w, 96, DIM, op=0.08, stroke=DIM, rx=8), T(x + w / 2, 80, a, 18, INK, "middle", 700),
              T(x + w / 2, 106, d1, 14, SUB, "middle"), T(x + w / 2, 126, d2, 14, SUB, "middle")]
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, 96, x + w + gap - 1, DIM, 2, 7))
        if j in ideas:
            nid, l1, l2 = ideas[j]
            b += [varrow(x + w / 2, 146, 196, VIO, 2), R(x, 200, w, 120, VIO, op=0.14, stroke=VIO, sw=2, rx=8),
                  T(x + w / 2, 236, nid, 24, VIO, "middle", 700), T(x + w / 2, 268, l1, 14, INK, "middle"),
                  T(x + w / 2, 288, l2, 14, INK, "middle")]
    b += [T(12, 356, "Grey: the existing proposals of this tab, unchanged. Violet: new ideas, proposals for discussion.", 15, SUB),
          T(12, 380, "Nothing here is decided or built; the app runs the rule of the first tab.", 15, DIM)]
    return svg(1050, 392, "".join(b), "One review under the existing proposals: start at the branch point with shared moves credited, play the fresh moves without hints, retry a wrong move, end at the last move, the limit or the player's Again, grade with the table of section 3, then save the grade and show corrections. N2 acts at the start, N1 on the fresh moves, N3 on retries, N5 on the grade and N4 afterwards.")


def lane(b, y, label, color, steps, x0=150, w=170, gap=22, h=64):
    b.append(T(12, y + h / 2 + 6, label, 17, color if color != DIM else INK, weight=700))
    for j, (a, d, c) in enumerate(steps):
        x = x0 + (w + gap) * j
        b.append(tile(x, y, w, h, a, c, d, op=0.14 if c != DIM else 0.07, size=17))
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, y + h / 2, x + w + gap - 1, DIM, 2, 7))


def prop_carry():
    b = [T(12, 26, "TARTAKOWER WITH 4…Nb6 MISSED, THEN ILYIN-ZHENEVSKY", 15, DIM, mono=True)]
    lane(b, 46, "Line 1", DIM, [("1…Nf6 – 3…d6", "right, credited", ACC), ("4…Nb6 wrong", "k = 1, retried", ALERT),
                                 ("5…dxe5 – 11…Be7", "rest of the line", DIM), ("Grade line 1", "k = 1 of L = 2", DIM)])
    lane(b, 150, "Existing", DIM, [("Restart at 4", "credit 1–3", DIM), ("4…Nb6 tested", "just retried: right", WARM),
                                    ("5…dxe5 – 8…fxe6", "4 fresh moves", DIM), ("k = 0, F = 5", "Fast: Easy", GRADE["Easy"])])
    lane(b, 254, "N2", VIO, [("Restart at 4", "credit 1–3", DIM), ("4…Nb6 replayed", "not judged, k = 1", VIO),
                              ("5…dxe5 – 8…fxe6", "4 judged moves", DIM), ("k = 1 ≤ G = 1", "Fast: Good", ACC)])
    b += [T(12, 362, "The retry in line 1 has just shown 4…Nb6, so testing it again in line 2 measures the last few seconds, not memory.", 15, SUB),
          T(12, 384, "Example times: every other move right at 1000 ms. Grades from the table of section 3 with M = 8.", 15, DIM)]
    return svg(1050, 396, "".join(b), "Line 1, the Tartakower, misses 4...Nb6 and retries it. Under the existing proposal the Ilyin-Zhenevsky line restarts at move 4 and tests 4...Nb6 again right after its retry: no mistakes, Easy. Under N2 the move is replayed without being judged and counts as one mistake: Good.")


def prop_stuck():
    b = [T(12, 26, "ILYIN-ZHENEVSKY ALONE · THE PLAYER DOES NOT KNOW 7…Bg4", 15, DIM, mono=True)]
    lane(b, 46, "Today", DIM, [("1st wrong", "k = 1", ALERT), ("Arrow shows", "7…Bg4", WARM), ("Rest of line", "8…fxe6", DIM),
                                ("Grade by time", "Good or Hard", DIM)])
    lane(b, 150, "Existing", DIM, [("1st wrong", "k = 1, no arrow", ALERT), ("Guess again", "no limit", WARM), ("Until a guess", "is right", WARM),
                                    ("Grade", "k = 1", DIM)])
    lane(b, 254, "N3", VIO, [("1st wrong", "k = 1, no arrow", ALERT), ("2nd, 3rd wrong", "same position", VIO), ("Review ends", "Again saved", ALERT),
                              ("Corrections", "then N4 replay", VIO)])
    b += [T(12, 362, "Wrong attempts on one position still count as one mistake; only the end of the review changes.", 15, SUB),
          T(12, 384, "STUCK_ATTEMPTS = 3 is a starting value.", 15, DIM)]
    return svg(1050, 396, "".join(b), "Today the first wrong attempt shows an arrow and the line goes on. Under the existing proposal there is no arrow, so the player guesses until a guess is right. Under N3 the third wrong attempt on the same position ends the review as Again and the corrections follow.")


def prop_replay():
    b = [T(12, 26, "AFTER A REVIEW WITH MISSES AT 3…d6 AND 7…Bg4", 15, DIM, mono=True)]
    steps = [("Review ends", "last move or stop", DIM), ("Grade saved", "FSRS updated", ACC), ("Corrections", "two moves shown", DIM),
             ("Replay 3…d6", "player plays it", VIO), ("Replay 7…Bg4", "player plays it", VIO)]
    w, gap = 186, 23
    for j, (a, d, c) in enumerate(steps):
        x = 12 + (w + gap) * j
        b.append(tile(x, 50, w, 70, a, c, d, op=0.14 if c != DIM else 0.07, size=18))
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, 85, x + w + gap - 1, DIM, 2, 7))
    b += [L(12, 150, 1040, 150, LINE, 1), T(12, 182, "WHAT EACH STEP WRITES", 15, DIM, mono=True)]
    rows = [("Review moves", "the practice record and the grade", "feed FSRS, as today", ACC),
            ("Replay moves", "the practice record, marked as replay", "do not feed FSRS", VIO),
            ("A wrong replay", "shows the right move again, moves on", "changes nothing", DIM)]
    for i, (a, bb, c, col) in enumerate(rows):
        y = 214 + 50 * i
        b += [T(12, y + 6, a, 17, INK, weight=700), T(250, y + 6, bb, 16, SUB), T(700, y + 6, c, 16, col if col != DIM else SUB, weight=700)]
    b += [T(12, 380, "The next review date is the one FSRS set when the grade was saved; the replay cannot change it.", 15, DIM)]
    return svg(1050, 392, "".join(b), "After the review ends, the grade is saved and FSRS updated, the corrections are shown, and the player then plays each missed position once, here 3...d6 and 7...Bg4. Review moves feed FSRS; replay moves are saved as practice and do not; a wrong replay shows the right move again.")


def prop_fresh():
    b = [T(12, 26, "ILYIN-ZHENEVSKY AFTER CREDIT · M = 8, F = 2", 15, DIM, mono=True),
         T(560, 26, "AGAIN ABOVE min(A, F − 1) · CHANGED IN VIOLET", 15, DIM, mono=True)]
    rows = [("Existing: A(8)", "L(8) = 2", ["Good", "Good", "Hard"], DIM), ("N5: Again above", "min(2, 2 − 1) = 1", ["Good", "Good", "Again"], VIO)]
    for j, h in enumerate(["0 missed", "1 missed", "2 missed"]):
        b.append(T(290 + 86 * j, 70, h, 14, SUB, "middle"))
    for i, (name, val, grades, col) in enumerate(rows):
        y = 90 + 96 * i
        b += [T(12, y + 24, name, 17, INK if col == DIM else VIO, weight=700), T(12, y + 48, val, 15, SUB, mono=True)]
        for j, g in enumerate(grades):
            b.append(pill(248 + 86 * j, y + 10, 80, 40, g, 16))
    b += [T(12, 312, "Clean, unhurried reviews. Up to the N5 limit", 14, DIM), T(12, 332, "the grade is today's: k ≤ G(8) = 1 is Good.", 14, DIM),
          T(12, 360, "Open: make k at the N5 limit Hard, as at L(M).", 14, DIM)]
    # matrix of effective limit
    for j in range(4):
        b.append(T(680 + 84 * j, 64, f"A = {j}", 15, SUB, "middle"))
    for i, f in enumerate(range(1, 6)):
        y = 78 + 52 * i
        b.append(T(590, y + 30, f"F = {f}", 15, SUB, "end"))
        for a in range(4):
            eff = min(a, max(0, f - 1))
            changed = eff != a
            b.append(R(642 + 84 * a, y + 4, 76, 42, VIO if changed else DIM, op=0.2 if changed else 0.06, stroke=VIO if changed else DIM, rx=6))
            b.append(T(680 + 84 * a, y + 32, str(eff), 18, INK, "middle", 700 if changed else None))
    b += [R(806, 130, 84, 54, stroke=WARM, sw=2.5, rx=8), T(1040, 164, "S3", 16, WARM, "end", 700),
          T(560, 380, "A is the full-line allowance; nothing changes once F > A.", 14, DIM)]
    return svg(1050, 392, "".join(b), "Left: the Ilyin-Zhenevsky line after credit has 2 fresh moves. With the full-line allowance 2, missing both is Hard; with N5 the limit is 1 and missing both is Again. Right: the limit min(A, F minus 1) for fresh moves 1 to 5 and allowances 0 to 3; it differs from A only when F is not more than A.")


def prop_scenarios():
    rows = [("S1", "alone, 7…Bg4 missed", "Good", "Good", "Good", "N1: 6 timed"),
            ("S2", "after Tartakower, 7…Bg4 missed", None, "Good", "Good", "N1: Normal"),
            ("S3", "after Tartakower, both fresh missed", None, "Hard", "Again", "N5"),
            ("S4", "Tartakower 4…Nb6 missed, then Ilyin", None, "Easy", "Good", "N2"),
            ("S5", "alone, 7…Bg4 wrong three times", "Good", None, "Again", "N3, then N4")]
    b = [T(12, 26, "FIVE WORKED REVIEWS OF THE ILYIN-ZHENEVSKY LINE", 15, DIM, mono=True),
         T(520, 26, "TODAY", 15, DIM, "middle", mono=True), T(650, 26, "EXISTING", 15, DIM, "middle", mono=True),
         T(780, 26, "NEW IDEA", 15, VIO, "middle", mono=True)]
    for i, (sid, desc, today, ex, new, note) in enumerate(rows):
        y = 46 + 64 * i
        b += [T(12, y + 30, sid, 19, VIO, weight=700, mono=True), T(62, y + 30, desc, 17, INK)]
        for x, g, txt in [(472, today, "two reviews"), (602, ex, "until right")]:
            b.append(pill(x, y + 8, 96, 38, g, 16) if g else T(x + 48, y + 32, txt, 15, DIM, "middle"))
        b += [pill(732, y + 8, 96, 38, new, 16), T(848, y + 32, note, 16, VIO)]
    b.append(T(12, 384, "Every other move right at 1000 ms. S5 today: Good when Fast or Normal, Hard when Slow.", 15, DIM))
    return svg(1050, 396, "".join(b), "Five worked reviews from record section 11.4, today, under the existing proposals and with the new idea. S1: Good in all three. S2: Good. S3: Hard, Again with N5. S4: Easy under the existing proposal, Good with N2. S5: Good today, Again with N3.")


FIGS = {
    "PROP_OVERVIEW": proposal_overview,
    "PROP_ACCURACY": proposal_accuracy,
    "PROP_TIMING": proposal_time,
    "PROP_GRADES": proposal_matrix,
    "PROP_SHARED": proposal_shared,
    "PROP_RESULT": proposal_result,
    "PROP_COMPARISON": proposal_comparison,
    "PROP_VALIDATION": lambda: proposal_time(True),
    "NEW_MAP": prop_map,
    "NEW_LINES": prop_shared,
    "NEW_TIMING": prop_timing,
    "NEW_CARRY": prop_carry,
    "NEW_STUCK": prop_stuck,
    "NEW_REPLAY": prop_replay,
    "NEW_FRESH": prop_fresh,
    "NEW_SCENARIOS": prop_scenarios,

    "FIG_RULE": lambda: fig_rule_wide("fig-rule-svg"),
    "FACE_RULE_W": fig_rule_wide,
    "FACE_RULE_N": fig_rule_narrow,
    "FACE_AGAIN_W": face_again_wide,
    "FACE_AGAIN_N": face_again_narrow,
    "FIG_BANDS": lambda: fig_bands_wide("fig-bands-svg"),
    "FACE_BANDS_W": lambda: fig_bands_wide(face=True),
    "FACE_BANDS_N": fig_bands_narrow,
    "FACE_MATRIX_W": face_matrix_wide,
    "FACE_MATRIX_N": face_matrix_narrow,
    "FACE_HARD_W": face_hard_wide,
    "FACE_HARD_N": face_hard_narrow,
    "FIG_APP": lambda: fig_app_wide("fig-relearn-svg"),
    "FACE_APP_W": fig_app_wide,
    "FACE_APP_N": fig_app_narrow,
    "FIG_EARLIER": lambda: fig_earlier_chapter("fig-earlier-svg"),
    "FACE_EARLIER_W": face_earlier_wide,
    "FACE_EARLIER_N": face_earlier_narrow,
    "FIG_CHECKS": lambda: fig_checks_wide("fig-checks-svg"),
    "FACE_CHECKS_W": fig_checks_wide,
    "FACE_CHECKS_N": fig_checks_narrow,
}

def render():
    here = Path(__file__).resolve().parent
    text = (here / "page.tmpl").read_text(encoding="utf-8")
    for key, draw in FIGS.items():
        text = text.replace("{{" + key + "}}", draw())
    if "{{" in text:
        raise SystemExit("unfilled marker: " + text[text.index("{{"):text.index("{{") + 40])
    return here / "index.md", text


if __name__ == "__main__":
    target, text = render()
    if "--check" in sys.argv[1:]:
        if target.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{target} differs from page.tmpl and page_figures.py; run without --check")
        print(f"{target.name} matches its generator")
    else:
        target.write_text(text, encoding="utf-8")
        print(f"wrote {target}")
