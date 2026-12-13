"""Writes the session grading page (index.md) from page.tmpl and draws its inline SVG figures.

Every number drawn comes from the session grading record, session-grading.md
(sections 3.2-3.8, 4, 7.1, 7.10, 8.5, 8.6 and 9) or, for the due intervals
under the 2026-11-16 rule, from the move-recall record, section 3.3. The
page's {{NAME}} markers are replaced by the drawings below; the hand-drawn
Figure 5 (the grade map) stays in page.tmpl as it is.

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
    if kind == "u":
        return L(x - r * 0.45, y, x + r * 0.45, y, DIM, 2)
    if kind == "X":
        return (C(x, y, r, fill=ALERT, op=0.45, stroke=ALERT, sw=2.5) + C(x, y, r + 4, stroke=ALERT, sw=1.5)
                + cross(x, y, r, INK))
    if kind == "?":
        return C(x, y, r, fill=VIO, op=0.18, stroke=VIO, sw=2) + T(x, y + r * 0.55, "?", r * 1.5, VIO, "middle", 700)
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
    dict(moves="fxxtx" + "u" * 5, note="3rd mistake at move 5 · the review ends there", g1=("k = 3, limit 2", "over the limit"), g2=None, grade="Again"),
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
    b.append(move_dot(640, ly - 6, 9, "u") + T(656, ly, "not played", 18, SUB))
    b.append(T(1042, ly, "limit from 9 moves: 2", 18, DIM, "end"))
    label = ("Three reviews of one 10-move line, whose mistake limit is 2. One mistake and a mean of 1000 ms: "
             "below the limit, Fast, Good. One mistake and a mean of 4000 ms: below the limit, Slow, Hard. "
             "A third mistake at move 5: over the limit, the review ends there as Again, and the time is not used.")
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
             "mean 4000 ms is Hard; a third mistake ends the review at move 5 as Again without looking at time.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 3 / face 3: Again chance at per-move recall 0.9
# Record section 8.6, part 2 (learnable line lengths of section 3.2).
AG_LEN = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18]
AG_NOW = [25, 29, 34, 38, 38, 41, 44, 47, 50, 53, 63]
AG_SURE = [8, 11, 15, 19, 5, 7, 9, 11, 13, 16, 27]
AG_1116 = [8, 11, 15, 4, 5, 7, 9, 11, 3, 4, 10]
AG_BANDS = [(0, 3, "limit 1"), (4, 10, "limit 2")]


def again_plot(x0, x1, y0, y1, fs, narrow=False):
    b = []
    n = len(AG_LEN)
    step = (x1 - x0) / n
    X = lambda i: x0 + step * (i + 0.5)
    Y = lambda v: y1 - (y1 - y0) * v / 70
    for k, (a, z, lim) in enumerate(AG_BANDS):
        xa, xz = x0 + step * a, x0 + step * (z + 1)
        b.append(R(xa, y0 - fs * 2.2, xz - xa, y1 - y0 + fs * 2.2, fill="#18202b" if k == 0 else "#131922"))
        b.append(T((xa + xz) / 2, y0 - fs * 0.8, lim, fs, ACC, "middle", 700))
    for v in (0, 20, 40, 60):
        b.append(L(x0, Y(v), x1, Y(v), LINE, 1))
        b.append(T(x0 - 6, Y(v) + fs * 0.35, f"{v}%", fs, DIM, "end"))
    for i, m in enumerate(AG_LEN):
        if narrow and m in (11, 13):
            continue
        b.append(T(X(i), y1 + fs * 1.4, str(m), fs, SUB, "middle"))
    pts = lambda vals: " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    w = 1 if not narrow else 0.7
    b.append(f'<polyline points="{pts(AG_1116)}" fill="none" stroke="{DIM}" stroke-width="{n_(2.5 * w)}" stroke-dasharray="7 6" stroke-linejoin="round"/>')
    b.append(f'<polyline points="{pts(AG_SURE)}" fill="none" stroke="{VIO}" stroke-width="{n_(2.5 * w)}" stroke-dasharray="2 5" stroke-linejoin="round"/>')
    b.append(f'<polyline points="{pts(AG_NOW)}" fill="none" stroke="{ACC}" stroke-width="{n_(4.5 * w)}" stroke-linejoin="round"/>')
    for i, v in enumerate(AG_NOW):
        b.append(C(X(i), Y(v), 5 * w, fill=ACC))
    for i in (0, 3, 9):
        b.append(T(X(i), Y(AG_NOW[i]) - fs * 0.7, f"{AG_NOW[i]}%", fs, ACC, "middle", 700))
    b.append(T(X(3), Y(AG_SURE[3]) - fs * 0.6, f"{AG_SURE[3]}%", fs, VIO, "middle", 700))
    b.append(T(X(4), Y(AG_SURE[4]) - fs * 0.6, f"{AG_SURE[4]}%", fs, VIO, "middle", 700))
    return b


def n_(v):
    return n(v)


def fig_again_wide(fid=None):
    W, H = 1050, 440
    b = again_plot(80, 1040, 96, 370, 19)
    b.append(T(560, 424, "player moves in the line", 19, DIM, "middle"))
    b.append(L(80, 16, 120, 16, ACC, 4.5) + T(128, 22, "current rule (retry right with chance 0.5)", 19, INK, weight=700))
    b.append(L(560, 16, 600, 16, VIO, 2.5, "2 5") + T(608, 22, "same limits, retry always right", 19, SUB))
    b.append(L(80, 46, 120, 46, DIM, 2.5, "7 6") + T(128, 52, "2026-11-16 rule (limits 0/1/2/3, retries until right)", 19, SUB))
    label = ("Chance that a review is Again at per-move recall 0.9, by line length. Current rule: 25% on 5-move lines, rising to "
             "38% on 8 and 53% on 14 moves. With the same limits and a retry that is always right: 8% to 19% up to 8 moves, "
             "5% at 9, where the limit rises to 2. The 2026-11-16 rule stays at or below 15%. Design arithmetic from record "
             "section 8.6, not a measurement.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="Again chance by line length at per-move recall 0.9, three rules", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_again_narrow():
    W, H = 340, 330
    b = again_plot(36, 336, 92, 268, 14, narrow=True)
    b.append(T(186, 318, "player moves in the line", 14, DIM, "middle"))
    b.append(L(0, 10, 26, 10, ACC, 3) + T(32, 15, "current rule", 14, INK, weight=700))
    b.append(L(0, 32, 26, 32, VIO, 2, "2 4") + T(32, 37, "same limits, retry always right", 14, SUB))
    b.append(L(0, 54, 26, 54, DIM, 2, "6 5") + T(32, 59, "2026-11-16 rule", 14, SUB))
    label = "Again chance at recall 0.9: current rule 25% to 63% by length; with a sure retry 5% to 27%; 2026-11-16 rule at most 15%."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 4 / face 4: time bands with test vector 4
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
    # test vector 4: 900 (first move), 30000 (capped to 20000), six moves of 1000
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
             "Very slow above, each move capped at 20000 ms. Test vector 4 on an 8-move line: the first move (900 ms) "
             "is not timed, 30000 ms counts as 20000, six moves take 1000 ms; the mean of the 7 timed moves is "
             "3714 ms, Slow, and without mistakes the review is Good.")
    if fid:
        return svg(W, H2, "".join(b), label, fid=fid, title="The four time bands, with test vector 4 placed on them", desc=label, minw=716)
    return svg(W, H2, "".join(b), label, "sg-w")


def fig_bands_narrow():
    W, H = 340, 300
    X = time_axis(4, 336)
    b = []
    by, bh = 150, 52
    for name, a, z, col in BANDDEF:
        b.append(R(X(a), by, X(z) - X(a), bh, fill=col, op=0.16, stroke=col, sw=1.2))
        if name == "Very slow":
            b.append(T((X(a) + X(z)) / 2, by + 21, "Very", 15, INK, "middle", 700))
            b.append(T((X(a) + X(z)) / 2, by + 41, "slow", 15, INK, "middle", 700))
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
    b.append(T(4, 16, "Vector 4: mean of 7 timed moves", 14, SUB))
    b.append(T(mx + 6, 44, "3714 ms: Slow", 14.5, INK, weight=700))
    b.append(T(mx + 6, 62, "no mistakes → Good", 14, WARM))
    label = ("Time bands on a logarithmic axis with test vector 4: first move not timed, 30000 counts as 20000, "
             "six moves of 1000 ms, mean 3714 ms, Slow, Good.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Face 5: grade matrix
ROWS = [("No mistakes", "k = 0", ["Easy", "Good", "Good", "Hard"]),
        ("Below the limit", "0 < k ≤ G(M), 9+ moves", ["Good", "Good", "Hard", "Hard"]),
        ("At the limit", "k = L(M), k > 0", ["Hard"] * 4),
        ("Ended early", "over the limit, 2nd miss, gave up", ["Again"] * 4)]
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
    label = ("Grade by mistakes and time band. No mistakes: Easy, Good, Good, Hard. Below the limit, only on lines of 9 or more "
             "moves: Good, Good, Hard, Hard. At the limit: Hard in every band. A review that ended early, over the limit, on a "
             "second miss or on I don't remember: Again in every band.")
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
    label = "Grade by mistakes and time band: only no mistakes and Fast is Easy; at the limit Hard; a review that ended early is Again."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 6 / face 6: Hard share from mistakes
# Record section 8.6, part 4.
HS_LEN = [5, 8, 9, 10, 12, 14]
HS = {0.95: ([10, 14, 16, 18, 20, 21], [10, 14, 2, 2, 2, 3]),
      0.9: ([16, 19, 24, 24, 25, 24], [16, 19, 4, 5, 6, 6])}


def hard_bars(x0, x1, y0, y1, fs, bw, gapin, r=0.9):
    b = []
    anyv, dec = HS[r]
    Y = lambda v: y1 - (y1 - y0) * v / 30
    step = (x1 - x0) / len(HS_LEN)
    for v in (0, 10, 20, 30):
        b.append(L(x0, Y(v), x1, Y(v), LINE, 1))
        b.append(T(x0 - 6, Y(v) + fs * 0.35, f"{v}%", fs, DIM, "end"))
    for i, (m, a, d) in enumerate(zip(HS_LEN, anyv, dec)):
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
    b.append(R(420, 8, 18, 14, fill=ACC, op=0.9) + T(446, 21, "current: Good up to L(M) − 1", 19, INK, weight=700))
    label = ("Share of reviews that are Hard because of mistakes at per-move recall 0.9. Equal on 5 and 8 moves (16% and 19%); "
             "from 9 moves the current rule gives 4% to 6% where any mistake capped at Hard would give 24% to 25%.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_hard_narrow():
    W, H = 340, 290
    b = hard_bars(36, 336, 56, 226, 14, 18, 3)
    b.append(T(186, 268, "player moves in the line", 14, DIM, "middle"))
    b.append(R(0, 4, 12, 10, fill=DIM, op=0.55) + T(18, 14, "any mistake: at most Hard", 14, SUB))
    b.append(R(0, 24, 12, 10, fill=ACC, op=0.9) + T(18, 34, "current: Good up to L(M) − 1", 14, INK, weight=700))
    label = "Hard share from mistakes at recall 0.9: 24% against 6% on 14-move lines; equal on 5 and 8 moves."
    return svg(W, H, "".join(b), label, "sg-n")


def fig_hard_chapter(fid):
    W, H = 1050, 420
    b = []
    for k, (r, x0, x1) in enumerate(((0.95, 66, 500), (0.9, 600, 1034))):
        b.append(T(x0, 78, f"Per-move recall {r}", 19, INK, weight=700))
        b += hard_bars(x0, x1, 104, 352, 17, 24, 4, r)
        b.append(T((x0 + x1) / 2, 404, "player moves in the line", 17, DIM, "middle"))
    b.append(R(66, 14, 18, 14, fill=DIM, op=0.55) + T(92, 27, "any mistake gives at most Hard (%)", 18, SUB))
    b.append(R(600, 14, 18, 14, fill=ACC, op=0.9) + T(626, 27, "current: Good up to L(M) − 1 (%)", 18, INK, weight=700))
    label = ("Two panels, per-move recall 0.95 and 0.9, retry right with chance 0.5. On 5- and 8-move lines both rules give the "
             "same Hard share: 10% and 14% at 0.95, 16% and 19% at 0.9. From 9 moves, if any mistake capped the grade at Hard, "
             "the share would be 16% to 21% at 0.95 and 24% to 25% at 0.9; with Good allowed below the limit it is 2% to 3% "
             "and 4% to 6%. Design arithmetic from record section 8.6, not a measurement.")
    return svg(W, H, "".join(b), label, fid=fid, title="Share of reviews that are Hard because of mistakes, under two Good rules", desc=label, minw=716)


# ---------------------------------------------------------------- Figure 2 / face 2: how a review ends
# Record section 3.7, vectors 8, 11, 13 and 14.
ENDS = [
    dict(v=8, m=10, moves="fx" + "t" * 8, why="played to the end", what="k = 1, limit 2 · Fast", grade="Good", col=ACC),
    dict(v=11, m=10, moves="fxxtx" + "u" * 5, why="over the limit", what="3rd mistake at move 5", grade="Again", col=ALERT),
    dict(v=13, m=9, moves="ftX" + "u" * 6, why="second miss", what="retry of move 3 wrong too", grade="Again", col=ALERT),
    dict(v=14, m=7, moves="ft?" + "u" * 4, why="I don't remember", what="pressed at move 3", grade="Again", col=VIO),
]


def fig_review_wide(fid=None):
    W, H = 1050, 470
    b = []
    b.append(T(20, 26, "FOUR REVIEWS FROM THE RECORD'S TEST VECTORS", 18, DIM, mono=True))
    b.append(T(560, 26, "HOW IT ENDED", 18, WARM, mono=True, weight=600))
    b.append(T(1000, 26, "GRADE", 18, DIM, "middle", mono=True))
    for i, e in enumerate(ENDS):
        y = 84 + i * 92
        for j, k in enumerate(e["moves"]):
            b.append(move_dot(36 + j * 46, y, 15, k))
        b.append(T(20, y + 40, f"vector {e['v']} · {e['m']}-move line", 17, SUB))
        b.append(arrow(486, y, 552, DIM))
        b.append(R(556, y - 30, 372, 60, fill=e["col"], op=0.08, stroke=e["col"], sw=1.5, rx=8))
        b.append(T(742, y - 4, e["why"], 21, INK, "middle", 700))
        b.append(T(742, y + 20, e["what"], 17, SUB, "middle"))
        b.append(arrow(930, y, 956, DIM))
        b.append(pill(960, y - 24, 82, 48, e["grade"], 20))
    y = 432
    b.append(R(20, y - 30, 1022, 50, fill=ACC, op=0.06, stroke=ACC, sw=1.2, rx=8))
    b.append(T(531, y, "After any ending: corrections show each missed move, then the moves not played", 19, INK, "middle", 600))
    label = ("Four reviews from the record's test vectors. A 10-move line with one mistake is played to the end and graded Good. "
             "A 10-move line with a third mistake at move 5 ends over the limit as Again. On a 9-move line a wrong retry at move 3 "
             "is a second miss and ends the review as Again. On a 7-move line pressing I don't remember at move 3 ends it as Again. "
             "After any ending the corrections show the missed moves and then the moves not played.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="The four ways a review ends", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_review_narrow():
    W, H = 340, 452
    b = []
    for i, e in enumerate(ENDS):
        y = 24 + i * 100
        for j, k in enumerate(e["moves"]):
            b.append(move_dot(12 + j * 23.5, y, 9.5, k))
        b.append(pill(254, y + 22, 84, 32, e["grade"], 16))
        b.append(T(0, y + 36, e["why"], 15, INK, weight=700))
        b.append(T(0, y + 56, e["what"], 14, SUB))
    b.append(T(0, 430, "Then the corrections: missed moves,", 14, ACC))
    b.append(T(0, 448, "then the moves not played.", 14, ACC))
    label = ("Four reviews: played to the end with one mistake, Good; third mistake at move 5, over the limit, Again; "
             "wrong retry, second miss, Again; I don't remember, Again. The corrections follow every ending.")
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 7 / face 7: days until due
# Days for stability S = 10 under the decay w20 = 0.119761 the app loaded until 2026-12-12: current rule from record section 8.6 (part 5),
# 2026-11-16 rule from the move-recall record, section 3.3 (historical table, "Days (`w20` = 0.119761, S = 10)").
DUE_LEN = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18]
DUE_1116 = [12.1, 8.9, 7.0, 19.6, 15.5, 12.7, 10.8, 9.3, 18.3, 15.8, 10.1]
DUE_NOW = [2.89, 2.33, 1.95, 1.68, 1.54, 1.37, 1.23, 1.12, 1.03, 0.95, 0.73]


def due_bars(x0, x1, y0, y1, fs, bw, gapin, narrow=False):
    b = []
    Y = lambda v: y1 - (y1 - y0) * v / 20
    step = (x1 - x0) / len(DUE_LEN)
    for v in (0, 5, 10, 15, 20):
        b.append(L(x0, Y(v), x1, Y(v), LINE, 1))
        b.append(T(x0 - 6, Y(v) + fs * 0.35, f"{v}", fs, DIM, "end"))
    for i, (m, a, d) in enumerate(zip(DUE_LEN, DUE_1116, DUE_NOW)):
        c = x0 + step * (i + 0.5)
        xa, xd = c - bw - gapin / 2, c + gapin / 2
        b.append(R(xa, Y(a), bw, y1 - Y(a), fill=DIM, op=0.55))
        b.append(R(xd, Y(d), bw, y1 - Y(d), fill=ACC, op=0.9))
        if not narrow or i in (0, 3, 9):
            b.append(T(xa + bw / 2, Y(a) - fs * 0.4, f"{a:g}", fs * 0.85, SUB, "middle"))
        if i in (0, 3, 10):
            edge = narrow and i == len(DUE_LEN) - 1
            b.append(T(xd + bw if edge else xd + bw / 2, Y(d) - fs * 0.4, f"{d:g}", fs * 0.85, ACC, "end" if edge else "middle", 700))
        if not narrow or m not in (11, 13):
            b.append(T(c, y1 + fs * 1.3, str(m), fs, SUB, "middle"))
    return b


def fig_due_wide(fid=None):
    W, H = 1050, 420
    b = due_bars(70, 1040, 70, 352, 18, 30, 4)
    b.append(T(64, 52, "days", 18, DIM, "end"))
    b.append(T(555, 404, "player moves in the line", 18, DIM, "middle"))
    b.append(R(70, 10, 18, 14, fill=DIM, op=0.55) + T(96, 23, "2026-11-16 rule, no retries", 18, SUB))
    b.append(R(420, 10, 18, 14, fill=ACC, op=0.9) + T(446, 23, "current rule, retry right with chance 0.5", 18, INK, weight=700))
    label = ("Days until a line is due, for a line with stability 10 days under the shipped decay, with the pass target 0.9. "
             "Under the 2026-11-16 rule 7.0 to 19.6 days; under the current rule 2.89 days on 5-move lines down to 0.73 days on "
             "the 18-move line. Design arithmetic, not a measurement.")
    if fid:
        return svg(W, H, "".join(b), label, fid=fid, title="Days until a line is due, 2026-11-16 rule against the current rule", desc=label, minw=716)
    return svg(W, H, "".join(b), label, "sg-w")


def fig_due_narrow():
    W, H = 340, 300
    b = due_bars(30, 336, 60, 236, 14, 11, 2, narrow=True)
    b.append(T(186, 282, "player moves in the line", 14, DIM, "middle"))
    b.append(R(0, 4, 12, 10, fill=DIM, op=0.55) + T(18, 14, "2026-11-16 rule", 14, SUB))
    b.append(R(0, 24, 12, 10, fill=ACC, op=0.9) + T(18, 34, "current rule (days, S = 10)", 14, INK, weight=700))
    label = "Days until due at stability 10: 2026-11-16 rule 7.0 to 19.6; current rule 2.89 down to 0.73."
    return svg(W, H, "".join(b), label, "sg-n")


# ---------------------------------------------------------------- Figure 8 / face 8: the first rule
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
    b.append(T(1046, 62, "38.4%: every one Again under the first rule", 21, ALERT, "end", 700))
    # one mistake: earlier vs decided
    y0 = 250
    b.append(T(0, y0 - 24, "ONE MISTAKE, BY LINE LENGTH", 18, DIM, mono=True))
    cols = [("5–8 moves", 210), ("9 moves or more", 630)]
    for lab, x in cols:
        b.append(T(x + 205, y0 + 2, lab, 19, SUB, "middle"))
    b.append(T(0, y0 + 50, "First rule", 21, INK, weight=700))
    b.append(T(0, y0 + 116, "Current rule", 21, INK, weight=700))
    b.append(R(210, y0 + 18, 830, 50, fill=ALERT, op=0.14, stroke=ALERT, sw=2, rx=8))
    b.append(T(625, y0 + 50, "Again on every line", 21, INK, "middle", 700))
    dec = [("Hard", WARM), ("Good or Hard by time", ACC)]
    for (lab, x), (g, col) in zip(cols, dec):
        b.append(R(x, y0 + 84, 410, 50, fill=col, op=0.14, stroke=col, sw=2, rx=8))
        b.append(T(x + 205, y0 + 116, g, 21, INK, "middle", 700))
    label = ("Of 123,891 synthetic reviews, 61.6% had no mistake and 38.4% had one or more; the first rule made all of "
             "those Again. One mistake: Again on every line under the first rule; under the current rule Hard on lines "
             "of 5 to 8 moves and Good or Hard by time from 9 moves.")
    return svg(W, H, "".join(b), label, "sg-w")


def face_earlier_narrow():
    W, H = 340, 320
    b = []
    b.append(T(0, 14, "Synthetic reviews by mistakes", 14, DIM))
    bb, pos = mistakes_bar(0, 340, 70, 40, 14, narrow=True)
    b += bb
    b.append(T(340, 40, "38.4%: all Again (first rule)", 14.5, ALERT, "end", 700))
    b.append(T(0, 130, "2: 9.3% · 3: 3.3% · 4+: 1.5%", 14, SUB))
    b.append(T(340, 130, "1: 24.3%", 14, SUB, "end"))
    y0 = 170
    b.append(T(0, y0, "One mistake, by line length", 14, DIM))
    b.append(T(150, y0 + 26, "First rule", 14.5, INK, "middle", 700))
    b.append(T(272, y0 + 26, "Current", 14.5, INK, "middle", 700))
    rows = [("5–8 moves", "Hard", WARM), ("9+ moves", "Good/Hard", ACC)]
    for i, (lab, g, col) in enumerate(rows):
        y = y0 + 40 + i * 48
        b.append(T(0, y + 25, lab, 14.5, SUB))
        b.append(R(98, y, 104, 38, fill=ALERT, op=0.14, stroke=ALERT, sw=1.5, rx=6))
        b.append(T(150, y + 24, "Again", 14.5, INK, "middle", 700))
        b.append(R(218, y, 120, 38, fill=col, op=0.14, stroke=col, sw=1.5, rx=6))
        b.append(T(278, y + 24, g, 14.5, INK, "middle", 700))
    label = "First rule: any mistake Again, 38.4% of synthetic reviews. Current: one mistake is Hard on 5 to 8 moves, Good or Hard from 9."
    return svg(W, H, "".join(b), label, "sg-n")


def fig_earlier_chapter(fid):
    W, H = 1050, 500
    b = []
    b.append(T(0, 22, "A · SYNTHETIC REVIEWS BY MISTAKES, GRADED BY THE FIRST RULE (123,891 REVIEWS)", 18, DIM, mono=True))
    bb, pos = mistakes_bar(0, 1050, 96, 60, 20)
    b += bb
    a0 = pos[1][0]
    b.append(T((a0 + 1050) / 2, 62, "38.4%: every one Again", 20, ALERT, "middle", 700))
    y = 292
    b.append(T(0, y - 44, "B · TIME BOUNDARIES ON ONE LOGARITHMIC AXIS (MS)", 18, DIM, mono=True))
    lo, hi = 200, 30000
    X = lambda v: 250 + (log10(v) - log10(lo)) / (log10(hi) - log10(lo)) * (1040 - 250)
    b.append(T(0, y + 28, "First rule", 20, INK, weight=700))
    b.append(T(0, y + 52, "time per move − baseline", 18, DIM))
    for name, a, z, col in (("Easy", lo, 500, BLUE), ("Good", 500, 1800, ACC), ("Hard", 1800, hi, WARM)):
        b.append(R(X(a), y, X(z) - X(a), 48, fill=col, op=0.14, stroke=col, sw=1.2))
        b.append(T((X(a) + X(z)) / 2, y + 31, name, 19, INK, "middle", 700))
    y2 = y + 92
    b.append(T(0, y2 + 28, "Current rule", 20, INK, weight=700))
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
             "or more; the first rule made all 38.4% with a mistake Again. Panel B: the first rule graded the time per move "
             "minus the baseline with boundaries at 500 and 1,800 ms; the current rule, as the 2026-11-16 rule did, grades the mean of the timed moves with "
             "boundaries at 1500, 3500 and 8000 ms and a cap at 20000 ms.")
    return svg(W, H, "".join(b), label, fid=fid, title="What the first rule did with mistakes and with time", desc=label, minw=716)


# ---------------------------------------------------------------- Figure 9 / face 9: validation checks on the time axis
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
    b.append(T(4, by + 28, "Time boundaries (ms)", 19, SUB))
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


FIGS = {
    "FIG_RULE": lambda: fig_rule_wide("fig-rule-svg"),
    "FACE_RULE_W": fig_rule_wide,
    "FACE_RULE_N": fig_rule_narrow,
    "FIG_REVIEW": lambda: fig_review_wide("fig-review-svg"),
    "FACE_REVIEW_W": fig_review_wide,
    "FACE_REVIEW_N": fig_review_narrow,
    "FIG_AGAIN": lambda: fig_again_wide("fig-again-svg"),
    "FACE_AGAIN_W": fig_again_wide,
    "FACE_AGAIN_N": fig_again_narrow,
    "FIG_BANDS": lambda: fig_bands_wide("fig-bands-svg"),
    "FACE_BANDS_W": lambda: fig_bands_wide(face=True),
    "FACE_BANDS_N": fig_bands_narrow,
    "FACE_MATRIX_W": face_matrix_wide,
    "FACE_MATRIX_N": face_matrix_narrow,
    "FIG_HARD": lambda: fig_hard_chapter("fig-hard-svg"),
    "FACE_HARD_W": face_hard_wide,
    "FACE_HARD_N": face_hard_narrow,
    "FIG_DUE": lambda: fig_due_wide("fig-due-svg"),
    "FACE_DUE_W": fig_due_wide,
    "FACE_DUE_N": fig_due_narrow,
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
