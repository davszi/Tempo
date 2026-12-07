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


# ---------------------------------------------------------------- Proposal tab: one answer per position (record section 11)
# Worked lines of record section 11.3: Tartakower (line 993, 11 Black moves) and
# Ilyin-Zhenevsky (line 990, 8 Black moves), sharing six Black positions through 6...Nc6.
SHARED = ["Nf6", "Nd5", "d6", "Nb6", "dxe5", "Nc6"]
TARTAKOWER = ["Bf5", "e6", "Qd7", "O-O-O", "Be7"]
ILYIN = ["Bg4", "fxe6"]
TART_ROUTE = SHARED + TARTAKOWER
ILYIN_ROUTE = SHARED + ILYIN


def tile(x, y, w, h, label, color, detail=None, dashed=False, op=0.1, size=19):
    box = R(x, y, w, h, fill=color, stroke=color, op=op, rx=7, dash="5 4" if dashed else None)
    mid = x + w / 2
    if detail:
        return box + T(mid, y + h / 2 - 3, label, size, INK, "middle", 700) + T(mid, y + h / 2 + 19, detail, 15, SUB, "middle")
    return box + T(mid, y + h / 2 + 6, label, size, INK, "middle", 600)


def lane(b, y, label, color, steps, x0=150, w=170, gap=22, h=64):
    b.append(T(12, y + h / 2 + 6, label, 17, color if color != DIM else INK, weight=700))
    for j, (a, d, c) in enumerate(steps):
        x = x0 + (w + gap) * j
        b.append(tile(x, y, w, h, a, c, d, op=0.14 if c != DIM else 0.07, size=17))
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, y + h / 2, x + w + gap - 1, DIM, 2, 7))


def qdot(x, y, r, kind, num=None, size=14):
    """A question of the session: t answered right, x missed, f first answer (untimed), n not asked."""
    if kind == "n":
        out = C(x, y, r, stroke=DIM, sw=1.2, dash="2 3")
    elif kind == "v":
        out = C(x, y, r, fill=VIO, op=0.22, stroke=VIO, sw=2.5)
    else:
        out = move_dot(x, y, r, kind)
    if num is not None and kind != "x":
        out += T(x, y + size * 0.36, str(num), size, INK, "middle", 700)
    return out


def tree(b, x0, y_trunk, dx, r, kinds=None, numbers=False, labels=True, bdx=74):
    """The two worked lines as one tree: trunk of six shared positions, then the two branches."""
    kinds = kinds or {}
    for j, mv in enumerate(SHARED):
        x = x0 + dx * j
        b.append(qdot(x, y_trunk, r, kinds.get(("s", j), "t"), j + 1 if numbers else None))
        if labels:
            b.append(T(x, y_trunk + r + 22, f"{j+1}…{mv}", 14, SUB, "middle"))
    bx = x0 + dx * 5
    yt, yi = y_trunk - 56, y_trunk + 56
    b += [L(bx + r, y_trunk, bx + 50, yt, WARM, 2), L(bx + r, y_trunk, bx + 50, yi, WARM, 2),
          T(bx + 30, yt + 4, "7.Be3", 13, WARM, "end"), T(bx + 30, yi + 10, "7.Nf3", 13, WARM, "end")]
    for j, mv in enumerate(TARTAKOWER):
        x = bx + 66 + bdx * j
        b.append(qdot(x, yt, r, kinds.get(("t", j), "t"), 7 + j if numbers else None))
        if labels:
            b.append(T(x, yt - r - 9, f"{j+7}…{mv}", 14, SUB, "middle"))
    for j, mv in enumerate(ILYIN):
        x = bx + 66 + bdx * j
        b.append(qdot(x, yi, r, kinds.get(("i", j), "v"), 12 + j if numbers else None))
        if labels:
            b.append(T(x, yi + r + 22, f"{j+7}…{mv}", 14, SUB, "middle"))
    return bx + 66 + bdx * 5, yt, yi


def legend(b, y, items, x=12, gap=26):
    for kind, text in items:
        b.append(qdot(x + 8, y - 5, 8, kind))
        b.append(T(x + 22, y, text, 14, SUB))
        x += 22 + 7.6 * len(text) + gap


def prop_overview():
    cols = [("START", 210), ("SHARED MOVE", 382), ("WRONG MOVE", 554), ("GRADE", 726), ("AFTER", 898)]
    today = [("One line", "from move 1"), ("Asked again", "in every line"), ("Arrow shows", "first 4 mistakes"),
             ("Limit by length", "0–3 mistakes, time"), ("Its grade", "then next line")]
    prop = [("Due lines", "of an opening"), ("Asked once", "missed: replayed"), ("1st: takeback", "free, no answer"),
            ("2nd wrong: Again", "else time alone"), ("Answer at 5th,", "else in corrections")]
    b = []
    for name, cx in cols:
        b.append(T(cx, 26, name, 15, DIM, "middle", mono=True))
    b += [T(12, 104, "Today", 21, INK, weight=700), T(12, 236, "Proposed", 21, VIO, weight=700)]
    w = 164
    for i, (name, cx) in enumerate(cols):
        t, p = today[i], prop[i]
        b.append(tile(cx - w / 2, 62, w, 72, t[0], DIM, t[1], op=0.08, size=17))
        b.append(tile(cx - w / 2, 194, w, 72, p[0], VIO, p[1], op=0.16, size=17))
        if i < len(cols) - 1:
            nx = cols[i + 1][1]
            b += [arrow(cx + w / 2 + 2, 98, nx - w / 2 - 1, DIM, 2, 7), arrow(cx + w / 2 + 2, 230, nx - w / 2 - 1, VIO, 2, 7)]
    b += [L(12, 162, 1040, 162, LINE, 1), L(12, 296, 1040, 296, LINE, 1),
          T(12, 326, "FROM THE PROPOSALS IT JOINS", 14, DIM, mono=True),
          T(12, 352, "Repeating redesign: lines by opening, next line from the branch point, no hints, corrections after, 2 × Again → study", 15, SUB),
          T(12, 378, "Catalog rebuild: every line ends on an own move, lines compared by position. No database change for grading.", 15, SUB)]
    return svg(1050, 392, "".join(b), "One review today and one session in the proposal, step by step. Today: one line from move 1, every shared move asked again in every line, an arrow after each of the first four mistakes, a mistake limit by length and the time give the grade, then the next line. Proposed: the due lines of an opening in tree order; a shared move answered right is asked once, a missed one is replayed in the next line; a wrong move is taken back without showing the answer and the first in a line is free; the second wrong move makes the line Again, otherwise the time alone gives the grade; the answer is shown at the fifth wrong move in a line, which ends it, or else in the corrections after all grades are saved. It joins the Repeating redesign and the catalog rebuild and needs no database change.")


def prop_order():
    b = [T(12, 26, "BOTH LINES DUE, NO MISS · ORDER OF THE QUESTIONS", 15, DIM, mono=True)]
    b.append(T(12, 70, "Today: two reviews", 18, INK, weight=700))
    for row, (name, route) in enumerate([("Tartakower", TART_ROUTE), ("Ilyin-Zhenevsky", ILYIN_ROUTE)]):
        y = 104 + 40 * row
        b.append(T(12, y + 5, name, 15, SUB))
        for j in range(len(route)):
            n0 = j + 1 + (11 if row else 0)
            b.append(qdot(170 + 34 * j, y, 14, "t", n0, 12))
        if row:
            b.append(R(170 - 18, y - 18, 34 * 6 + 2, 36, stroke=ALERT, sw=1.5, rx=8, dash="5 4"))
            b.append(T(170 - 18, y + 36, "asked again", 14, ALERT))
    b += [T(1040, 70, "19", 44, INK, "end", 700), T(1040, 96, "questions", 15, SUB, "end"),
          L(12, 186, 1040, 186, LINE, 1), T(12, 222, "Proposed: one session", 18, VIO, weight=700)]
    end, yt, yi = tree(b, 60, 300, 52, 16, numbers=True, labels=False, bdx=52)
    b += [T(end - 10, yt + 6, "Tartakower", 16, INK, weight=700), T(end - 114, yi + 6, "Ilyin-Zhenevsky", 16, INK, weight=700),
          T(1040, 280, "13", 44, VIO, "end", 700), T(1040, 306, "questions", 15, SUB, "end"),
          T(600, 392, "Numbers give the order: the trunk once, then each branch from the branch point.", 14, DIM, "middle")]
    return svg(1050, 400, "".join(b), "With no miss: today the Tartakower and Ilyin-Zhenevsky lines are two reviews from move 1: 11 and 8 questions, 19 in all, the first six asked twice. Proposed: one session asks the six shared positions once, then the Tartakower branch, then the Ilyin-Zhenevsky branch from the branch point: 13 questions.")


def kdot(x, y, r, kind):
    """qdot plus c: kept (credited) from an earlier line."""
    if kind == "c":
        return C(x, y, r, fill=ACC, op=0.08, stroke=ACC, sw=2, dash="3 3")
    return qdot(x, y, r, kind)


def route_row(b, y, name, kinds, moves, x0=200, dx=74, r=15, labels=True):
    b.append(T(12, y + 6, name, 17, INK, weight=700))
    for j, kd in enumerate(kinds):
        x = x0 + dx * j
        b.append(kdot(x, y, r, kd))
        if labels:
            b.append(T(x, y - r - 10, moves[j], 13, SUB, "middle"))


def restart_mark(b, x, y, text):
    b += [L(x, y - 34, x, y + 30, VIO, 2.5, "5 4"), T(x + 8, y + 48, text, 14, VIO, weight=700)]


def prop_answers():
    b = [T(12, 26, "SESSION A · 4…Nb6 MISSED WHILE PLAYING THE TARTAKOWER LINE", 15, DIM, mono=True)]
    tm = [f"{j+1}…{m}" for j, m in enumerate(TART_ROUTE)]
    im = [f"{j+1}…{m}" for j, m in enumerate(ILYIN_ROUTE)]
    route_row(b, 92, "Tartakower", ["f", "t", "t", "x"] + ["t"] * 7, tm)
    b.append(T(200 + 74 * 3, 132, "takeback", 14, ALERT, "middle", 700))
    route_row(b, 222, "Ilyin-Zhenevsky", ["c", "c", "c", "f", "t", "t", "v", "v"], im)
    restart_mark(b, 200 + 74 * 2.5, 222, "restart here: 4…Nb6 played again")
    b += [L(185, 290, 363, 290, ACC, 1.5), T(274, 310, "kept: right in the line before", 14, ACC, "middle"),
          L(200 + 74 * 3 - 15, 290, 200 + 74 * 7 + 15, 290, VIO, 1.5), T(200 + 74 * 5, 310, "this line's own answers: 5 questions", 14, VIO, "middle")]
    b += [L(12, 330, 1040, 330, LINE, 1),
          T(12, 358, "The miss counts only in the Tartakower line. Questions: 19 today, 13 with no miss, 16 in session A.", 15, SUB)]
    legend(b, 386, [("x", "wrong: taken back"), ("f", "right, not timed"), ("t", "right"), ("v", "right, branch")])
    b += [kdot(760, 381, 8, "c"), T(774, 386, "kept from the line before", 14, SUB)]
    return svg(1050, 398, "".join(b), "Session A. 4...Nb6, on the trunk both lines share, is missed while playing the Tartakower line and taken back. The Ilyin-Zhenevsky line keeps 1...Nf6 to 3...d6, which were answered right before the miss, restarts at the position before 4...Nb6 and plays 4...Nb6 to 8...fxe6 itself: 5 questions. The miss counts only in the Tartakower line. Questions: 19 today, 13 with no miss, 16 in session A.")


AGAIN_TODAY = [27, 5, 8, 11, 15, 4, 5, 7, 9, 11, 3, 4]
AGAIN_PROP = [3, 5, 8, 11, 15, 19, 23, 26, 30, 34, 38, 42]


def prop_grade():
    b = [T(12, 26, "THE PROPOSED GRADE OF ONE LINE", 15, DIM, mono=True)]
    cols = ["Fast", "Normal", "Slow", "Very slow"]
    for j, c in enumerate(cols):
        b.append(T(242 + 86 * j, 60, c, 14, SUB, "middle", 700))
    b += [T(12, 96, "0 or 1 wrong", 17, INK, weight=700), T(12, 116, "the 1st is a free takeback", 14, SUB)]
    for j, g in enumerate(["Easy", "Good", "Good", "Hard"]):
        b.append(pill(202 + 86 * j, 80, 80, 34, g, 15))
    b += [T(12, 162, "2 wrong", 17, INK, weight=700), T(12, 182, "any two positions", 14, SUB),
          pill(202, 146, 338, 34, "Again", 15),
          T(12, 216, "Mistake limits by length, L(M) and G(M): not used.", 14, DIM),
          L(12, 236, 560, 236, LINE, 1), T(12, 262, "SESSION A · EVERY RIGHT ANSWER 1000 MS", 14, DIM, mono=True)]
    for i, (name, det) in enumerate([("Tartakower", "1 takeback · 9 timed · Fast"), ("Ilyin-Zhenevsky", "0 wrong · 6 timed · Fast")]):
        y = 296 + 44 * i
        b += [T(12, y, name, 16, INK, weight=700), T(160, y, det, 15, SUB), pill(452, y - 22, 86, 34, "Easy", 15)]
    # right: Again chance by length
    b.append(T(610, 26, "AGAIN CHANCE BY LENGTH · r = 0.9 · ARITHMETIC", 15, DIM, mono=True))
    x0, x1, yb, sc = 650, 1030, 300, 5.2
    for p in (0, 10, 20, 30, 40):
        b += [L(x0, yb - p * sc, x1, yb - p * sc, LINE, 1), T(x0 - 6, yb - p * sc + 5, f"{p}%", 13, SUB, "end")]
    dx = (x1 - x0 - 20) / 11
    for series, col, sw in ((AGAIN_TODAY, DIM, 2), (AGAIN_PROP, VIO, 3)):
        pts = [(x0 + 10 + dx * i, yb - v * sc) for i, v in enumerate(series)]
        b.append(f'<polyline points="{" ".join(f"{n(px)},{n(py)}" for px, py in pts)}" fill="none" stroke="{col}" stroke-width="{sw}"/>')
        for px, py in pts:
            b.append(C(px, py, 3.5, fill=col, stroke=col, sw=1))
    for i in range(12):
        b.append(T(x0 + 10 + dx * i, yb + 20, str(3 + i), 13, SUB, "middle"))
    b += [T((x0 + x1) / 2, yb + 40, "own moves in the line", 13, SUB, "middle"),
          L(612, 364, 636, 364, DIM, 2), T(642, 369, "today: 9.5% seed, 9.3% rebuild", 14, SUB),
          L(612, 386, 636, 386, VIO, 3), T(642, 391, "proposed: 11.8% seed, 15.6% rebuild", 14, VIO, weight=700)]
    return svg(1050, 400, "".join(b), "Left: the proposed grade of one line. With no wrong move or one free takeback, the time band alone gives the grade: Fast Easy, Normal Good, Slow Good, Very slow Hard. Two wrong moves at any positions give Again. The mistake limits by length are not used. In session A both lines are Fast and Easy: the Tartakower line with one takeback and 9 timed answers, the Ilyin-Zhenevsky line with no wrong move and 6 timed answers. Right: Again chance by line length at r = 0.9, design arithmetic: today 27, 5, 8, 11, 15, 4, 5, 7, 9, 11, 3 and 4 percent for 3 to 14 moves; proposed 3, 5, 8, 11, 15, 19, 23, 26, 30, 34, 38 and 42 percent. Catalog averages today 9.5 percent in the seed and 9.3 after the rebuild; proposed 11.8 and 15.6.")


def prop_stop():
    b = [T(12, 26, "WHAT EACH WRONG MOVE IN ONE LINE DOES · NO ANSWER UNTIL THE FIFTH", 15, DIM, mono=True)]
    steps = [("1st: takeback", "free · no answer", ACC), ("2nd: Again", "grade fixed · play on", ALERT),
             ("3rd", "no answer · play on", DIM), ("4th", "no answer · play on", DIM),
             ("5th: answer", "line ends · learn again", VIO)]
    w, gap = 186, 23
    for j, (a, d, c) in enumerate(steps):
        x = 12 + (w + gap) * j
        b.append(tile(x, 44, w, 68, a, c, d, op=0.14, size=18))
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, 78, x + w + gap - 1, DIM, 2, 7))
    b += [L(12, 134, 1040, 134, LINE, 1)]
    x0, dx = 200, 60
    # session C, Tartakower
    b += [T(12, 160, "SESSION C", 13, DIM, mono=True), T(12, 192, "Tartakower", 17, INK, weight=700)]
    for j, kd in enumerate(["f", "x", "t", "x"] + ["t"] * 7):
        b.append(qdot(x0 + dx * j, 186, 15, kd))
    b += [T(x0 + dx, 224, "takeback", 14, ALERT, "middle", 700), T(x0 + dx * 3, 224, "Again", 14, ALERT, "middle", 700),
          L(x0 + dx * 4 - 15, 160, x0 + dx * 10 + 15, 160, SUB, 1.5), T(x0 + dx * 7, 152, "played on from memory; the grade stays Again", 14, SUB, "middle"),
          pill(880, 167, 96, 38, "Again", 16)]
    # session D, Ilyin-Zhenevsky
    b += [T(12, 262, "SESSION D", 13, DIM, mono=True), T(12, 300, "Ilyin-Zhenevsky", 17, INK, weight=700)]
    for j in range(6):
        b.append(kdot(x0 + dx * j, 294, 15, "c"))
    b.append(T(x0 + dx * 2.5, 330, "1…Nf6 to 6…Nc6 kept from the line before", 13, SUB, "middle"))
    for i in range(5):
        b.append(qdot(552 + 24 * i, 294, 10, "x"))
    b += [T(600, 270, "7…Bg4, wrong 5 times", 14, SUB, "middle"), T(600, 330, "5th: answer shown", 14, VIO, "middle", 700),
          qdot(720, 294, 15, "n"), T(720, 270, "8…fxe6", 13, SUB, "middle"), T(720, 330, "not asked", 13, DIM, "middle"),
          pill(880, 275, 96, 38, "Again", 16), T(928, 334, "Learn this line again", 13, SUB, "middle"),
          L(12, 352, 1040, 352, LINE, 1),
          T(12, 380, "Today an arrow shows the right move at each of the first four mistakes; the fifth ends the review and offers Learn this line again.", 15, DIM)]
    return svg(1050, 394, "".join(b), "Top: what each wrong move in one line does. Every wrong move is taken back without showing the answer and retried. The first is a free takeback. The second fixes the grade at Again and the line goes on. The third and fourth show nothing. The fifth shows the right move, ends the line and offers Learn this line again. Session C: in the Tartakower line 2...Nd5 is the takeback, 4...Nb6 makes it Again, and 5...dxe5 to 11...Be7 are still played from memory. Session D: the Ilyin-Zhenevsky line keeps 1...Nf6 to 6...Nc6, 7...Bg4 is wrong five times, the fifth shows the answer, and 8...fxe6 is not asked. Today an arrow shows the right move at each of the first four mistakes.")


def prop_after():
    b = [T(12, 26, "END OF SESSION C, AND THE NEXT ONE", 15, DIM, mono=True)]
    lane(b, 46, "Session", DIM, [("Grades saved", "Again and Easy", ALERT), ("FSRS per line", "two updates", ACC),
                                 ("Corrections", "2 positions, once", VIO), ("Next due dates", "each line's own", DIM)])
    b += [L(12, 140, 1040, 140, LINE, 1), T(12, 172, "R23 · FAILS_TO_RESTUDY = 2, COUNTED PER LINE", 15, DIM, mono=True)]
    for i, (name, seq, out) in enumerate([("Tartakower", ["Again", "Again"], "study"), ("Ilyin-Zhenevsky", ["Easy", "Again"], "keep")]):
        y = 200 + 74 * i
        b.append(T(12, y + 26, name, 17, INK, weight=700))
        x = 190
        for j, g in enumerate(seq):
            b += [T(x + 46, y - 4, f"session {j+1}", 13, SUB, "middle"), pill(x, y + 4, 92, 38, g, 16)]
            if j == 0:
                b.append(arrow(x + 96, y + 23, x + 150, DIM))
            x += 156
        if out == "study":
            b += [arrow(x - 60, y + 23, x - 10, ALERT, 2.5), tile(x - 6, y, 300, 50, "One study session", ALERT, "show, fading help, recall", op=0.12, size=17)]
        else:
            b += [arrow(x - 60, y + 23, x - 10, ACC), T(x - 2, y + 29, "one Again, not two in a row: stays in Repeating", 16, SUB)]
    b.append(T(12, 384, "Example: in session 2 both lines are Again. Each line keeps its own count.", 15, DIM))
    return svg(1050, 396, "".join(b), "At the end of session C the grades are saved, Again for the Tartakower line and Easy for the Ilyin-Zhenevsky line, each line's FSRS state is updated, the two missed positions are shown once each, and each line gets its own next due date. If both lines are Again in the next session, the Tartakower line, Again twice in a row, goes back to one study session; the Ilyin-Zhenevsky line has one Again and stays in Repeating.")


def table_rows(b, x, y, cols, widths, rows, head_col=SUB, row_h=26, hl=None):
    xx = x
    for c, w in zip(cols, widths):
        b.append(T(xx, y, c, 13, head_col, mono=True))
        xx += w
    for i, row in enumerate(rows):
        yy = y + row_h * (i + 1)
        xx = x
        for j, (v, w) in enumerate(zip(row, widths)):
            col = VIO if hl and j in hl and v not in ("…",) else INK
            b.append(T(xx, yy, v, 14, col, mono=True))
            xx += w


def prop_data():
    b = [T(12, 26, "PRACTICE_EVENTS ROWS FOR THE TWO LINES, NO MISS · SAME COLUMNS", 15, DIM, mono=True)]
    cols = ["session", "line", "move", "right", "ms"]
    widths = [76, 56, 56, 56, 56]
    b.append(T(12, 64, "Today: two sessions", 17, INK, weight=700))
    table_rows(b, 12, 92, cols, widths, [("s1", "993", "0", "1", "—"), ("s1", "993", "…", "…", "…"), ("s1", "993", "10", "1", "1000"),
                                         ("s2", "990", "0", "1", "—"), ("s2", "990", "…", "…", "…"), ("s2", "990", "7", "1", "1000")])
    b += [T(12, 280, "19 attempt rows, 2 completed", 15, SUB), T(12, 302, "the six shared moves stored twice", 15, ALERT)]
    b.append(T(360, 64, "Proposed: one session", 17, VIO, weight=700))
    table_rows(b, 360, 92, cols, widths, [("s1", "993", "0", "1", "—"), ("s1", "993", "…", "…", "…"),
                                          ("s1", "993", "10", "1", "1000"), ("s1", "990", "6", "1", "—"),
                                          ("s1", "990", "7", "1", "1000")], hl={0})
    b += [T(360, 280, "13 attempt rows, 2 completed", 15, SUB), T(360, 302, "no new column, no new table", 15, VIO, weight=700)]
    b += [R(700, 50, 340, 262, fill=VIO, op=0.06, stroke=VIO, sw=1.5, rx=10),
          T(716, 78, "WHEN GRADING, COMPUTED", 14, VIO, mono=True),
          T(716, 110, "row: line 990, move 6", 15, INK),
          varrow(800, 120, 150, VIO),
          T(716, 172, "replay line 990's moves_uci", 15, INK), T(716, 194, "up to move 6", 15, INK),
          varrow(800, 204, 234, VIO),
          T(716, 256, "position after 7.Nf3", 15, INK, weight=700),
          T(716, 280, "matched to each line's route", 14, SUB), T(716, 300, "by position; nothing stored", 14, SUB)]
    b += [L(12, 326, 1040, 326, LINE, 1),
          T(12, 354, "Each line still writes one completed row with its fsrs_rating and one player_lines update.", 15, SUB),
          T(12, 378, "The catalog rebuild keeps the practice tables' schema, and so does this proposal.", 15, DIM)]
    return svg(1050, 390, "".join(b), "Today the two lines are two sessions in practice_events: 19 attempt rows, the six shared moves stored twice, and two completed rows. Proposed: one session of 13 attempt rows in the same columns, and two completed rows; no new column or table. When grading, the position of a row is computed by replaying its line's stored moves up to its move index, for example line 990 to move 6 gives the position after 7.Nf3, and matched to each line's route.")


def prop_compare():
    rows = [("A", "4…Nb6 missed", ("Good", "Easy"), ("Easy", "Easy"), "misclick forgiven; 16 questions"),
            ("B", "7…Bg4, 8…fxe6 missed", ("Easy", "Hard"), ("Easy", "Again"), "2nd wrong: Again; 13 questions"),
            ("C", "2…Nd5, 4…Nb6 missed", ("Hard", "Easy"), ("Again", "Easy"), "Again at q. 4, played on; 18 q."),
            ("D", "7…Bg4 wrong 5 times", ("Easy", "Good"), ("Easy", "Again"), "5th shows answer; 12 questions")]
    b = [T(12, 26, "FOUR WORKED SESSIONS · BOTH LINES DUE", 15, DIM, mono=True),
         T(470, 26, "TODAY", 15, DIM, "middle", mono=True), T(690, 26, "PROPOSED", 15, VIO, "middle", mono=True)]
    for x, t in [(420, "Tart."), (520, "Ilyin"), (640, "Tart."), (740, "Ilyin")]:
        b.append(T(x, 54, t, 14, SUB, "middle"))
    for i, (sid, desc, today, prop, note) in enumerate(rows):
        y = 66 + 72 * i
        b += [T(12, y + 30, sid, 22, VIO, weight=700, mono=True), T(52, y + 30, desc, 17, INK)]
        for x, g in [(374, today[0]), (474, today[1]), (594, prop[0]), (694, prop[1])]:
            b.append(pill(x, y + 8, 92, 38, g, 16))
        b.append(T(810, y + 32, note, 15, SUB))
    b += [L(12, 364, 1040, 364, LINE, 1),
          T(12, 390, "Every right answer 1000 ms. Questions today 19 each; proposed 16, 13, 18 and 12.", 15, DIM)]
    return svg(1050, 402, "".join(b), "Four worked sessions with both lines due. A, 4...Nb6 missed: today Good and Easy; proposed Easy and Easy, because the first wrong move is a free takeback and the other line replays from 4...Nb6. B, 7...Bg4 and 8...fxe6 missed: today Easy and Hard; proposed Easy and Again, because the second wrong move ends the line. C, 2...Nd5 and 4...Nb6 missed: today Hard and Easy; proposed Again and Easy, the Tartakower line Again from question 4 and played on. D, 7...Bg4 wrong five times: today Easy and Good, with an arrow after the first try; proposed Easy and Again, the fifth wrong move shows the answer and ends the line. Questions today 19 each; proposed 16, 13, 18 and 12.")


def prop_path():
    b = [T(12, 26, "THE PATH OF THIS PROPOSAL UNDER THE DOCUMENTATION KIT", 15, DIM, mono=True)]
    steps = [("Discuss", "this tab, now", VIO), ("The yes", "team, in words", ACC), ("Build", "app, simulator", WARM),
             ("Record first", "record, then page", VIO), ("Land, close", "worklog, browser", VIO)]
    w, gap = 186, 23
    for j, (a, d, c) in enumerate(steps):
        x = 12 + (w + gap) * j
        b.append(tile(x, 70, w, 72, a, c, d, op=0.2 if j == 0 else 0.1, size=19))
        if j < len(steps) - 1:
            b.append(arrow(x + w + 2, 106, x + w + gap - 1, DIM, 2, 7))
    b += [T(12 + w / 2, 60, "we are here", 15, VIO, "middle", 700), T(12 + (w + gap) + w / 2, 162, "nothing is built before it", 14, ACC, "middle"),
          L(12, 190, 1040, 190, LINE, 1), T(12, 220, "WHAT THE YES DEPENDS ON", 15, DIM, mono=True)]
    deps = [("Repeating redesign confirmed", "sessions by opening, R15–R23", DIM), ("Catalog rebuild confirmed", "positions, own-move ends", DIM),
            ("One answer per position", "no conflicting own moves", WARM), ("Sessions A–D as test vectors", "app and simulator, not run", DIM)]
    for j, (a, d, c) in enumerate(deps):
        x = 12 + 259 * j
        b.append(tile(x, 240, 245, 72, a, c, d, op=0.1, size=16))
    b += [T(12, 346, "A proposal stays a proposal until it is accepted in words; silence or more discussion is not a yes.", 15, SUB),
          T(12, 372, "After the yes: the record and this page change in the same deliverable as the code.", 15, DIM)]
    return svg(1050, 386, "".join(b), "The proposal's path: discuss, which is where it is now; the team's yes in words, before which nothing is built; build in the app and the simulator; the record first, then the page; land and close with a worklog entry and a browser check. The yes depends on the Repeating redesign and the catalog rebuild being confirmed, on one answer per position, and on sessions A to D passing as test vectors.")


FIGS = {
    "PROP_OVERVIEW": prop_overview,
    "PROP_ORDER": prop_order,
    "PROP_ANSWERS": prop_answers,
    "PROP_GRADE": prop_grade,
    "PROP_STOP": prop_stop,
    "PROP_AFTER": prop_after,
    "PROP_DATA": prop_data,
    "PROP_COMPARE": prop_compare,
    "PROP_PATH": prop_path,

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
