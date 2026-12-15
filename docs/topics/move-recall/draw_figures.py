#!/usr/bin/python3 -I
"""Draw the figures of the move-recall page (move-recall.html).

Usage (from the repository root):
    python3 -I docs/topics/move-recall/draw_figures.py [--check]

Inputs: the formulas, the section 3.2 table and the section 3.3 current
table of docs/topics/move-recall/move-recall.md (per-move target R*(M), pass
chance at per-move recall 0.9, days until due, learnable lines per length,
the decay of each clean-line curve). The pass chance is the one of the
2026-12-09 grading rule: limits 1 (up to 8 moves) and 2, and a missed move
counts only with a right retry, chance 0.5. The script recomputes every value
it draws with that pass chance and the FSRS forgetting curve, and asserts it
against those tables, so a figure cannot show a number the record does not
hold.

Writes one HTML fragment per figure and per slide face under
docs/site/fragments/move-recall/. Each fragment holds a wide SVG (class
`is-wide`) and a narrow SVG (class `is-narrow`); the page stylesheet
docs/topics/move-recall/move-recall.css shows one by the available width.
Inline fragments stay dark (the kit's rule for included SVG) and have no
light file. With --check it writes nothing and exits 1 when a file differs.
Stdlib only; design arithmetic, no data generated.
"""
from __future__ import annotations

import html
import os
import re
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".docs-kit", "tooling"))
from svg_figures import (ACCENT, ALERT, BLUE, DIM, INK, LINE, MONO, PANEL, SANS, SUB,  # noqa: E402
                         VIOLET, WARM, generated_header, slide_svg)

RECORD = os.path.join(HERE, "move-recall.md")
OUT = os.path.join(REPO, "docs", "site", "fragments", "move-recall")
SCRIPT = "docs/topics/move-recall/draw_figures.py"
SOURCES = ["docs/topics/move-recall/move-recall.md (section 3.2 and the section 3.3 current table)"]
SURFACE = "#0b1118"

# ---------------------------------------------------------------- arithmetic


RETRY = 0.5  # r2, RETRY_CHANCE of the grading rule (session grading record, section 3.8)


def limit(m):
    return 1 if m <= 8 else 2


def p_pass(r, m):
    return sum(comb(m, k) * ((1 - r) * RETRY) ** k * r ** (m - k) for k in range(limit(m) + 1))


def r_star(m, target=0.9):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p_pass(mid, m) < target else (lo, mid)
    return (lo + hi) / 2


C, S = 0.5, 10.0  # the record's example player
W20 = 0.119761  # decay of backend/fitted_global.csv until 2026-12-12, the A1c-pass fit (record section 3.3)


def days_until(r_target, c, s=S):
    return s / (0.9 ** (-1 / c) - 1) * (r_target ** (-1 / c) - 1)


def recall(t, c=C, s=S):
    return (1 + (0.9 ** (-1 / c) - 1) * t / s) ** (-c)


# ---------------------------------------------------------------- record values


def record_table():
    """The section 3.3 current table of the record, as {row label: [cells]} keyed by M."""
    text = open(RECORD, encoding="utf-8").read()
    rows = {}
    for line in text.splitlines():
        if line.startswith("| M | 5 | 6 | 7 |"):
            header = [c.strip() for c in line.strip("|").split("|")]
            rows["M"] = header[1:]
        elif "M" in rows and line.startswith("| ") and len(line.split("|")) == len(rows["M"]) + 3:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.setdefault(cells[0], cells[1:])
        elif "M" in rows and not line.startswith("|") and len(rows) > 1:
            break
    lengths = [int(m) for m in rows.pop("M")]
    return {label: dict(zip(lengths, cells)) for label, cells in rows.items()}


TABLE = record_table()
CATALOG = [m for m, v in TABLE["Learnable lines"].items() if v not in ("–", "-")]
COUNTS = {m: int(TABLE["Learnable lines"][m].replace(",", "")) for m in CATALOG}
RSTAR = {m: TABLE["`R*(M)`"][m] for m in TABLE["`R*(M)`"]}
PASS09 = {m: TABLE["Pass chance at `R` = 0.9"][m] for m in TABLE["Pass chance at `R` = 0.9"]}
for m in RSTAR:
    assert f"{r_star(m):.4f}" == RSTAR[m], (m, r_star(m), RSTAR[m])
    assert f"{p_pass(0.9, m):.3f}" == PASS09[m], (m, p_pass(0.9, m), PASS09[m])
    assert int(TABLE["`L(M)`"][m]) == limit(m)
    assert f"{days_until(r_star(m), C):.1f}" == TABLE["Days (C = 0.5, S = 10)"][m], m
    assert f"{days_until(r_star(m), W20):.2f}" == TABLE["Days (`w20` = 0.119761, S = 10)"][m], m
TOTAL = sum(COUNTS.values())
assert TOTAL == 1243, TOTAL
CURVE_LENGTHS = (3, 6, 10, 14)
CLEAN_DECAY = {3: "1.5", 6: "3.0", 10: "5.0", 14: "7.0"}  # record section 3.2: R^M is FSRS with decay M*C
record_text = open(RECORD, encoding="utf-8").read()
assert "exact, C = 1.5 | exact, C = 3.0 | exact, C = 5.0 | exact, C = 7.0" in record_text
for m, c in CLEAN_DECAY.items():
    assert f"{m * C:.1f}" == c
WORKED = (f"{0.9 ** 6:.3f}", f"{6 * 0.9 ** 5 * 0.1 * RETRY:.3f}", f"{p_pass(0.9, 6):.3f}")
assert WORKED == ("0.531", "0.177", "0.709")

# ---------------------------------------------------------------- SVG helpers


def esc(s):
    return html.escape(s, quote=True)


def n(v):
    """A coordinate or size rounded to one decimal, without a trailing `.0`."""
    out = f"{v:.1f}"
    return out[:-2] if out.endswith(".0") else out


def txt(x, y, s, size, fill=INK, anchor="start", weight=400, family=SANS, cls=None, extra=""):
    """Text; the page stylesheet sets the sans default, class `m` (mono) and class `c` (spaced capitals)."""
    cls = cls or ("m" if family == MONO else None)
    attrs = f' class="{cls}"' if cls else ""
    attrs += f' text-anchor="{anchor}"' if anchor != "start" else ""
    attrs += f' font-weight="{weight}"' if weight != 400 and cls != "c" else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" fill="{fill}"{attrs}{extra}>{esc(s)}</text>'


def caps(x, y, s, size, fill=DIM, anchor="start"):
    return txt(x, y, s.upper(), size, fill, anchor, cls="c")


def ln(x1, y1, x2, y2, color=LINE, width=1, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{color}" '
            f'stroke-width="{n(width)}"{d}{extra}/>')


def path(points, color, width, dash=None, opacity=None):
    d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    extra += f' stroke-opacity="{opacity}"' if opacity else ""
    return f'<path class="ln" d="{d}" stroke="{color}" stroke-width="{n(width)}"{extra}/>'


def dot(x, y, r, fill, stroke=SURFACE, sw=2):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}" stroke="{stroke}" stroke-width="{n(sw)}"/>'


def rect(x, y, w, h, fill, stroke="none", rx=0, dash=None, opacity=None, sw=1.5):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{opacity}"' if opacity is not None else ""
    st = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke != "none" else ""
    r = f' rx="{n(rx)}"' if rx else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r} fill="{fill}"{o}{st}{d}/>'


def svg(width, height, cls, title, desc, body, face):
    """One SVG. A face gets no ids; a chapter figure uses `{id}` placeholders filled per variant."""
    variant = "w" if "is-wide" in cls else "n"
    head = (f'<svg class="mr-svg {cls}" viewBox="0 0 {width} {height}" role="img" '
            f'aria-labelledby="{{id}}-{variant}-title {{id}}-{variant}-desc">'
            f'<title id="{{id}}-{variant}-title">{esc(title)}</title>'
            f'<desc id="{{id}}-{variant}-desc">{esc(desc)}</desc>')
    out = head + rect(0, 0, width, height, SURFACE, rx=12) + "".join(body) + "</svg>"
    return slide_svg(out) if face else out


class Axis:
    def __init__(self, x0, x1, y0, y1, dx, dy):
        self.x0, self.x1, self.y0, self.y1, self.dx, self.dy = x0, x1, y0, y1, dx, dy

    def x(self, v):
        return self.x0 + (v - self.dx[0]) / (self.dx[1] - self.dx[0]) * (self.x1 - self.x0)

    def y(self, v):
        return self.y1 - (v - self.dy[0]) / (self.dy[1] - self.dy[0]) * (self.y1 - self.y0)


def spread(ys, gap, lo, hi):
    """Move label positions apart by at least `gap`, keeping order, inside [lo, hi]."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [ys[i] for i in order]
    for i in range(1, len(pos)):
        pos[i] = max(pos[i], pos[i - 1] + gap)
    over = pos[-1] - hi
    if over > 0:
        pos = [p - over for p in pos]
        for i in range(len(pos) - 2, -1, -1):
            pos[i] = min(pos[i], pos[i + 1] - gap)
    pos = [max(p, lo) for p in pos]
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


# ---------------------------------------------------------------- figure 1: pass chance against move recall

SERIES = {5: (ACCENT, None), 8: (VIOLET, None), 10: (WARM, None), 14: (BLUE, "12 7")}
ALLOWED = {1: "1 mistake allowed", 2: "2 mistakes allowed"}


def pass_curves(variant, face):
    wide = variant == "wide"
    if wide:
        W, H = (1240, 560) if face else (1000, 470)
        k = 1.55 if face else 1.0
        ax = Axis(64 * k, (600 if not face else 560 * k / 1.2), 22 * k, H - 58 * k, (0.75, 1.0), (0.0, 1.0))
        if face:
            ax = Axis(100, 720, 30, H - 86, (0.75, 1.0), (0.0, 1.0))
        side_x0, side_x1, side_y0 = ax.x1 + 50 * k / (1.25 if face else 1), W - 22 * k / (1.4 if face else 1), 46 * k
        row_h = (H - side_y0 - 70 * k) / 4
    else:
        W, H, k = 300, 672, 1.0
        ax = Axis(58, 276, 14, 268, (0.75, 1.0), (0.0, 1.0))
        side_x0, side_x1, side_y0 = 10, 290, 366
        row_h = 66
    fs = 15 * k
    b = []
    for gx in (0.75, 0.8, 0.85, 0.9, 0.95, 1.0):
        b.append(ln(ax.x(gx), ax.y0, ax.x(gx), ax.y1, LINE, 1))
        if wide or gx in (0.8, 0.9, 1.0):
            b.append(txt(ax.x(gx), ax.y1 + fs * 1.35, f"{gx:.2f}", fs * .95, DIM, "middle", family=MONO))
    for gy in (0.0, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0):
        b.append(ln(ax.x0, ax.y(gy), ax.x1, ax.y(gy), LINE, 1))
        b.append(txt(ax.x0 - fs * .45, ax.y(gy) + fs * .33, f"{gy:.1f}", fs * .95, DIM, "end", family=MONO))
    b.append(txt((ax.x0 + ax.x1) / 2, ax.y1 + fs * 2.75, "per-move recall R (FSRS)", fs, SUB, "middle"))
    b.append(txt(ax.x0 - fs * 2.6, (ax.y0 + ax.y1) / 2, "pass chance of the line", fs, SUB, "middle",
                 extra=f' transform="rotate(-90 {ax.x0 - fs * 2.6:.1f} {(ax.y0 + ax.y1) / 2:.1f})"'))
    # reference: pass chance equal to the per-move recall
    b.append(path([(ax.x(0.75), ax.y(0.75)), (ax.x(1), ax.y(1))], SUB, 1.6 * k, "4 5"))
    xs = [0.75 + i * 0.005 for i in range(51)]
    for m, (color, dash) in SERIES.items():
        pts = [(ax.x(r), ax.y(p_pass(r, m))) for r in xs]
        b.append(path(pts, color, (3.4 if m == 6 else 2.8) * k, dash))
    # the reading at R = 0.9
    b.append(ln(ax.x(0.9), ax.y0 - 4, ax.x(0.9), ax.y1, INK, 1.6 * k, "2 4"))
    b.append(txt(ax.x(0.9) - fs * .4, ax.y0 + fs * 1.1, "R = 0.9", fs, INK, "end", 600, MONO))
    for m, (color, _) in SERIES.items():
        b.append(dot(ax.x(0.9), ax.y(p_pass(0.9, m)), 5.5 * k, color, SURFACE, 2 * k))
    # side: one row per line length, top to bottom as the dots
    b.append(caps(side_x0, side_y0 - fs * .9, "pass chance at R = 0.9", fs * .85))
    for i, m in enumerate((5, 8, 10, 14)):
        color, dash = SERIES[m]
        y = side_y0 + i * row_h
        b.append(ln(side_x0, y + row_h * .5 - fs * .25, side_x0 + 34 * k, y + row_h * .5 - fs * .25, color, 3 * k,
                    dash and "8 5"))
        tx = side_x0 + 46 * k
        b.append(txt(tx, y + row_h * .5 - fs * .55, f"{m} moves", fs * 1.15, INK, weight=600))
        b.append(txt(tx, y + row_h * .5 + fs * .85, ALLOWED[limit(m)], fs * .92, SUB))
        b.append(txt(side_x1, y + row_h * .5 + fs * .35, PASS09[m], fs * 2.0, color, "end", 600, MONO))
        if i < 3:
            b.append(ln(side_x0, y + row_h, side_x1, y + row_h, LINE, 1))
    foot = side_y0 + 4 * row_h + fs * 1.4
    b.append(ln(side_x0, foot - fs * .35, side_x0 + 34 * k, foot - fs * .35, SUB, 1.6 * k, "4 5"))
    b.append(txt(side_x0 + 46 * k, foot, "pass chance = per-move recall", fs * .92, SUB))
    title = "Pass chance of a line against per-move recall, for lines of 5, 8, 10 and 14 moves"
    desc = ("Curves of the pass chance p_pass(R, M), with a missed move's retry right half the time, for per-move "
            f"recall R from 0.75 to 1. At R = 0.9 the pass chance is {PASS09[5]} for 5 moves and {PASS09[8]} for "
            f"8 moves (1 mistake allowed), {PASS09[10]} for 10 moves and {PASS09[14]} for 14 moves (2 allowed); "
            "every curve lies below the dashed line where the pass chance would equal the recall.")
    cls = "is-wide" if wide else "is-narrow"
    return svg(W, H, cls, title, desc, b, face)


# ---------------------------------------------------------------- figure 2: per-move target by catalog length

BANDS = [(1, [5, 6, 7, 8]), (2, [9, 10, 11, 12, 13, 14, 18])]


def targets_wide(face):
    W = 1240 if face else 1000
    k = 1.42 if face else 1.0
    fs = 14.5 * k
    lab_w = 150 * k if not face else 200
    plot_h = 210 * k if not face else 205
    ax = Axis(lab_w + 16, W - 14, 60 * k, 60 * k + plot_h, (0, len(CATALOG)), (0.88, 1.0))
    colw = (ax.x1 - ax.x0) / len(CATALOG)
    cx = {m: ax.x0 + (i + .5) * colw for i, m in enumerate(CATALOG)}
    b = []
    b.append(txt(ax.x0 - 8, ax.y0 - 23 * k, "mistakes allowed", fs * .95, SUB, "end"))
    for n, (lim, ms) in enumerate(BANDS):
        x0, x1 = cx[ms[0]] - colw / 2, cx[ms[-1]] + colw / 2
        b.append(rect(x0 + 2, ax.y0 - 44 * k, x1 - x0 - 4, ax.y1 - ax.y0 + 50 * k, PANEL if n % 2 == 0 else SURFACE,
                      LINE, 6, sw=1))
        b.append(txt((x0 + x1) / 2, ax.y0 - 23 * k, str(lim), fs * 1.1, SUB, "middle", 600, MONO))
    for gy in (0.9, 0.95, 1.0):
        if gy != 0.9:
            b.append(ln(ax.x0, ax.y(gy), ax.x1, ax.y(gy), LINE, 1, "2 5"))
        b.append(txt(ax.x0 - 8, ax.y(gy) + fs * .33, f"{gy:.2f}", fs * .95, DIM, "end", family=MONO))
    mid = (ax.y0 + ax.y1) / 2
    b.append(txt(lab_w - 46 * k, mid - fs * .3, "per-move", fs, SUB, "end"))
    b.append(txt(lab_w - 46 * k, mid + fs * 1.0, "target", fs, SUB, "end"))
    b.append(txt(lab_w - 46 * k, mid + fs * 2.3, "R*(M)", fs, SUB, "end", 600, MONO))
    b.append(ln(ax.x0, ax.y(0.9), ax.x1, ax.y(0.9), INK, 1.6 * k, "7 6"))
    for _, ms in BANDS:
        pts = [(cx[m], ax.y(float(RSTAR[m]))) for m in ms]
        if len(pts) > 1:
            b.append(path(pts, ACCENT, 1.6 * k, opacity="0.55"))
    extremes = {5, 18}
    for m in CATALOG:
        v = float(RSTAR[m])
        y = ax.y(v)
        b.append(ln(cx[m], ax.y(0.9), cx[m], y, ACCENT, 3 * k, extra=' stroke-opacity="0.45"'))
        b.append(dot(cx[m], y, 6.5 * k, ACCENT, SURFACE, 2))
        if not face or m in extremes:
            b.append(txt(cx[m], y - fs * .9, RSTAR[m], fs * (.92 if not face else 1.15),
                         INK if face else SUB, "middle", 600 if face else 400, MONO))
    y_m = ax.y1 + fs * 2.1
    y_pass = y_m + fs * 2.4
    y_bar1 = y_pass + fs * 2.2
    bar_h = 46 * k if not face else 52
    b.append(txt(lab_w, y_m, "moves in the line", fs, SUB, "end"))
    b.append(txt(lab_w, y_pass, "pass chance if due", fs, SUB, "end"))
    b.append(txt(lab_w, y_pass + fs * 1.2, "at R = 0.9", fs, SUB, "end"))
    b.append(txt(lab_w, y_bar1 + bar_h * .7, "learnable lines", fs, SUB, "end"))
    b.append(ln(ax.x0, y_m + fs * .7, ax.x1, y_m + fs * .7, LINE, 1))
    peak = max(COUNTS.values())
    for m in CATALOG:
        b.append(txt(cx[m], y_m, str(m), fs * 1.15, INK, "middle", 600, MONO))
        v = PASS09[m]
        late = float(v) < 0.9
        b.append(txt(cx[m], y_pass + fs * .55, v, fs * (.95 if not face else 1.0), WARM if late else SUB, "middle",
                     600 if late else 400, MONO))
        h = max(2.0, COUNTS[m] / peak * bar_h)
        b.append(rect(cx[m] - colw * .28, y_bar1 + bar_h - h, colw * .56, h, SUB, opacity=0.55, rx=2))
        if not face:
            b.append(txt(cx[m], y_bar1 + bar_h + fs * 1.2, f"{COUNTS[m]:,}", fs * .85, DIM, "middle", family=MONO))
    y_f = y_bar1 + bar_h + fs * (2.9 if not face else 1.9)
    if face:
        b.append(txt(ax.x1, y_bar1 + fs * .2, f"{TOTAL:,} learnable lines in all", fs * .9, DIM, "end"))
    b.append(ln(ax.x0, y_f - fs * .35, ax.x0 + 34 * k, y_f - fs * .35, INK, 1.6 * k, "7 6"))
    b.append(txt(ax.x0 + 44 * k, y_f, "0.9: per-move recall equal to the pass-chance target",
                 fs * .95, INK))
    b.append(txt(ax.x0, y_f + fs * 1.6, "orange: below 0.9, so a line left until per-move recall 0.9 would be reviewed late",
                 fs * .95, WARM))
    return W, y_f + fs * 2.4, b


def targets_narrow():
    W = 300
    fs = 14
    ax_x0, ax_x1 = 34, 112
    dom = (0.88, 1.0)

    def X(v):
        return ax_x0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax_x1 - ax_x0)

    col_r, col_p, col_n = 170, 228, 292
    b = [txt(8, 24, "M", fs, SUB, weight=600, family=MONO), txt(col_r, 24, "R*(M)", fs, SUB, "end", 600, MONO),
         txt(col_p, 24, "at 0.9", fs, SUB, "end", 600, MONO), txt(col_n, 24, "lines", fs, SUB, "end", 600, MONO)]
    y = 40
    row = 25
    rows = []
    for lim, ms in BANDS:
        y += 8
        b.append(caps(8, y + 13, ALLOWED[lim], fs * .92, SUB))
        y += 22
        for m in ms:
            rows.append((m, y))
            y += row
    bot = y + 2
    for _, ms in BANDS:
        seg = [yy for m, yy in rows if m in ms]
        top_s, bot_s = seg[0] + 2, seg[-1] + row - 2
        for gv in (0.95, 1.0):
            b.append(ln(X(gv), top_s, X(gv), bot_s, LINE, 1, "2 5"))
        b.append(ln(X(0.9), top_s, X(0.9), bot_s, INK, 1.4, "6 5"))
    for m, yy in rows:
        cy = yy + row * .5
        v = float(RSTAR[m])
        b.append(txt(8, cy + fs * .36, str(m), fs, INK, weight=600, family=MONO))
        b.append(ln(X(0.9), cy, X(v), cy, ACCENT, 3, extra=' stroke-opacity="0.45"'))
        b.append(dot(X(v), cy, 5, ACCENT, SURFACE, 1.5))
        b.append(txt(col_r, cy + fs * .36, RSTAR[m], fs, INK, "end", family=MONO))
        late = float(PASS09[m]) < 0.9
        b.append(txt(col_p, cy + fs * .36, PASS09[m], fs, WARM if late else SUB, "end", 600 if late else 400, MONO))
        b.append(txt(col_n, cy + fs * .36, f"{COUNTS[m]:,}", fs, DIM, "end", family=MONO))
    y = bot + 20
    for gv in (0.9, 1.0):
        b.append(txt(X(gv), y, f"{gv:.2f}", fs * .9, DIM, "middle", family=MONO))
    y += 24
    b.append(ln(8, y - 4, 30, y - 4, INK, 1.4, "6 5"))
    b.append(txt(38, y, "per-move recall 0.9", fs, INK))
    y += 24
    b.append(txt(8, y, "orange: pass chance below 0.9", fs, WARM))
    b.append(txt(8, y + 20, "at per-move recall 0.9", fs, WARM))
    return W, y + 34, b


def targets(variant, face):
    W, H, b = targets_wide(face) if variant == "wide" else targets_narrow()
    title = "Per-move recall needed for a 0.9 pass chance, for every length of the learnable lines"
    desc = ("Per-move target R*(M) for the learnable line lengths 5 to 14 and 18, grouped by mistake limit, with a "
            "missed move's retry right half the time: "
            + ", ".join(f"{m} moves {RSTAR[m]}" for m in CATALOG)
            + ". A dashed line marks per-move recall 0.9. "
            "Below, the pass chance a line has when its per-move recall is 0.9: "
            + ", ".join(f"{m} moves {PASS09[m]}" for m in CATALOG)
            + ". Learnable lines per length: " + ", ".join(f"{m} moves {COUNTS[m]}" for m in CATALOG) + ".")
    return svg(W, H, "is-wide" if variant == "wide" else "is-narrow", title, desc, b, face)


# ---------------------------------------------------------------- figure 3: clean-line curves against the move curve


def decay_curves(variant, face):
    if variant == "wide":
        W, H = (900, 500) if face else (1000, 440)
        k = 1.5 if face else 1.0
        ax = Axis(62 * k, W - (250 if not face else 330), 22 * k, H - 58 * k, (0, 40), (0, 1))
        lab_x = ax.x1 + 22 * k
    else:
        W, H, k = 300, 440, 1.0
        ax = Axis(40, 196, 64, 380, (0, 40), (0, 1))
        lab_x = ax.x1 + 14
    fs = 15 * k
    b = []
    for gx in (0, 10, 20, 30, 40):
        b.append(ln(ax.x(gx), ax.y0, ax.x(gx), ax.y1, LINE, 1))
        b.append(txt(ax.x(gx), ax.y1 + fs * 1.35, str(gx), fs * .95, DIM, "middle", family=MONO))
    for gy in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        b.append(ln(ax.x0, ax.y(gy), ax.x1, ax.y(gy), LINE, 1))
        b.append(txt(ax.x0 - fs * .45, ax.y(gy) + fs * .33, f"{gy:.1f}", fs * .95, DIM, "end", family=MONO))
    b.append(txt((ax.x0 + ax.x1) / 2, ax.y1 + fs * 2.75, "days since the last review", fs, SUB, "middle"))
    b.append(ln(ax.x0, ax.y(0.9), ax.x1, ax.y(0.9), SUB, 1, "3 5"))
    ts = [i * 0.5 for i in range(81)]
    ends, labels, colors = [], [], []
    for m in CURVE_LENGTHS:
        b.append(path([(ax.x(t), ax.y(recall(t) ** m)) for t in ts], WARM, 2.4 * k))
        ends.append(ax.y(recall(40) ** m))
        labels.append((f"{m} moves, no mistake", f"decay C = {CLEAN_DECAY[m]}") if variant == "wide"
                      else (f"{m} moves", f"C = {CLEAN_DECAY[m]}"))
        colors.append(WARM)
    b.append(path([(ax.x(t), ax.y(recall(t))) for t in ts], ACCENT, 4.2 * k))
    ends.insert(0, ax.y(recall(40)))
    labels.insert(0, ("one move", f"decay C = {C}" if variant == "wide" else f"C = {C}"))
    if variant != "wide":
        b.append(ln(10, 18, 34, 18, ACCENT, 4))
        b.append(txt(42, 23, "recall of one move", fs * .9, ACCENT, weight=600))
        b.append(ln(10, 42, 34, 42, WARM, 2.4))
        b.append(txt(42, 47, "chance of a line without mistakes", fs * .9, WARM, weight=600))
    colors.insert(0, ACCENT)
    gap = fs * 2.55
    pos = spread(ends, gap, ax.y0 + fs, ax.y1 + fs * .6)
    for e, p, (a, c2), col in zip(ends, pos, labels, colors):
        b.append(path([(ax.x1, e), (ax.x1 + 8 * k, e), (lab_x - 4 * k, p)], col, 1.2, opacity="0.7"))
        b.append(txt(lab_x, p - fs * .12, a, fs, col, weight=600))
        b.append(txt(lab_x, p + fs * 1.02, c2, fs * .9, SUB, family=MONO))
    b.append(txt(ax.x1 - fs * .3, ax.y(0.9) - fs * .45, "0.9", fs * .9, SUB, "end", family=MONO))
    title = "Per-move recall and the chance of a line without mistakes over 40 days for one example player"
    desc = ("For a player with stability S = 10 days and decay C = 0.5, per-move recall follows one FSRS curve. "
            "The chance of a line without mistakes, R to the power M, is again an FSRS curve but with decay "
            + ", ".join(f"{CLEAN_DECAY[m]} for {m} moves" for m in CURVE_LENGTHS)
            + ": it falls faster the longer the line.")
    return svg(W, H, "is-wide" if variant == "wide" else "is-narrow", title, desc, b, face)


# ---------------------------------------------------------------- figure 4: one review, four targets

ARMS = [
    ("earlier: recall means the line", [
        ("A2", 0.0, "0", "failed: any mistake failed the earlier rule", SUB, False),
        ("B2", 0.9 ** 6, WORKED[0], "hidden R^6 at R = 0.9; simulator only", VIOLET, True)]),
    ("new: recall means one move", [
        ("A1c-pass", 1.0, "1", "passed: the same label as no mistake", SUB, False),
        ("A1c-acc", 5 / 6, "0.83", "accuracy: 5 of 6 moves right", ACCENT, False)]),
]
assert f"{5 / 6:.2f}" == "0.83"


def review_strip(x0, y0, size, gap, fs, b):
    for i in range(6):
        x = x0 + i * (size + gap)
        miss = i == 3
        col = ALERT if miss else ACCENT
        b.append(rect(x, y0, size, size, col, col, 8, opacity=0.14, sw=2))
        b.append(txt(x + size / 2, y0 + size * .62, "✗" if miss else "✓", size * .46, col, "middle", 700))
        b.append(txt(x + size / 2, y0 + size + fs * 1.2, str(i + 1), fs * .9, DIM, "middle", family=MONO))


def bars(x_name, x_bar, bar_w, y, row_h, fs, k, b, val_inside=False):
    for g, (head, arms) in enumerate(ARMS):
        b.append(caps(x_name, y, head, fs * .82, SUB))
        y += fs * 1.0
        for name, v, shown, note, col, held in arms:
            by = y + fs * .4
            bh = fs * 1.3
            b.append(txt(x_name, by + bh * .75, name, fs * 1.05, INK, weight=600, family=MONO))
            b.append(rect(x_bar, by, bar_w, bh, PANEL, LINE, 3, sw=1))
            if v > 0:
                b.append(rect(x_bar, by, bar_w * v, bh, col, col, 3, dash="6 4" if held else None,
                              opacity=0.18 if held else 0.75, sw=1.6))
            else:
                b.append(ln(x_bar, by - 3, x_bar, by + bh + 3, INK, 2.5))
            b.append(txt(x_bar + bar_w + 12 * k, by + bh * .78, shown, fs * 1.25, INK if not held else VIOLET,
                         "start", 600, MONO))
            b.append(txt(x_bar, by + bh + fs * 1.15, note, fs * .88, SUB))
            y += row_h
        y += fs * .9
    return y


def bars_narrow(x0, x1, y, fs, b):
    for head, arms in ARMS:
        b.append(caps(x0, y, head, fs * .85, SUB))
        y += fs * 1.1
        for name, v, shown, note, col, held in arms:
            b.append(txt(x0, y + fs * 1.0, name, fs, INK, weight=600, family=MONO))
            b.append(txt(x1, y + fs * 1.0, shown, fs * 1.2, VIOLET if held else INK, "end", 600, MONO))
            by, bh = y + fs * 1.5, fs * .9
            b.append(rect(x0, by, x1 - x0, bh, PANEL, LINE, 3, sw=1))
            if v > 0:
                b.append(rect(x0, by, (x1 - x0) * v, bh, col, col, 3, dash="6 4" if held else None,
                              opacity=0.18 if held else 0.75, sw=1.6))
            else:
                b.append(ln(x0, by - 3, x0, by + bh + 3, INK, 2.5))
            b.append(txt(x0, by + bh + fs * 1.15, note, fs * .88, SUB))
            y += fs * 4.4
        y += fs * .6
    return y


def same_review(variant, face):
    b = []
    if variant == "wide":
        W, H = (1240, 560) if face else (1000, 420)
        k = 1.5 if face else 1.0
        fs = 15 * k
        size, gap = (58, 10) if face else (50, 9)
        x0 = 28 * k
        top = (H - (size + fs * 7.2)) / 2
        b.append(caps(x0, top, "one review", fs * .85))
        review_strip(x0, top + 22 * k, size, gap, fs, b)
        yy = top + 22 * k + size + fs * 3.0
        b.append(txt(x0, yy, "6-move line, 1 mistake", fs * 1.15, INK, weight=600))
        b.append(txt(x0, yy + fs * 1.45, "limit L(6) = 1 and a right retry:", fs, SUB))
        b.append(txt(x0, yy + fs * 2.75, "a pass under the current rule", fs, SUB))
        split = x0 + 6 * size + 5 * gap + (40 if face else 36)
        b.append(ln(split, 30 * k, split, H - 26 * k, LINE, 1))
        x_name = split + 30 * k
        x_bar = x_name + (150 if face else 128)
        bar_w = W - x_bar - 90 * k
        b.append(caps(x_name, 40 * k, "training target of this review", fs * .85))
        for v in (0, 0.5, 1):
            b.append(txt(x_bar + v * bar_w, H - 14 * k, f"{v:g}", fs * .85, DIM, "middle", family=MONO))
            b.append(ln(x_bar + v * bar_w, 56 * k, x_bar + v * bar_w, H - 30 * k, LINE, 1, "2 5"))
        bars(x_name, x_bar, bar_w, 82 * k, (H - 150 * k) / 4, fs, k, b)
    else:
        W, k = 300, 1.0
        fs = 15 * k
        size, gap = 38, 8
        x0 = 14
        b.append(caps(x0, 24, "one review", fs * .9))
        review_strip(x0, 38, size, gap, fs, b)
        b.append(txt(x0, 38 + size + 44, "6-move line, 1 mistake: a pass", fs * 1.1, INK, weight=600))
        b.append(txt(x0, 38 + size + 64, "limit L(6) = 1, retry right", fs * .92, SUB))
        b.append(ln(x0, 38 + size + 82, W - 14, 38 + size + 82, LINE, 1))
        b.append(caps(x0, 38 + size + 106, "training target of this review", fs * .9))
        end = bars_narrow(x0, W - 14, 38 + size + 132, fs, b)
        H = end + 6
    title = "The training target that one review gives each of the four arms"
    desc = ("A 6-move line reviewed with one mistake whose retry was right, which passes under the current rule. Training targets: "
            f"A2 0 (failed), B2 {WORKED[0]} (the hidden chance of no mistake at per-move recall 0.9, simulator only), "
            "A1c-pass 1 (passed) and A1c-acc 0.83 (5 of 6 moves right).")
    return svg(W, H, "is-wide" if variant == "wide" else "is-narrow", title, desc, b, face)


# ---------------------------------------------------------------- output

FIGURES = {
    "pass-curves": pass_curves,
    "targets": targets,
    "decay-curves": decay_curves,
    "same-review": same_review,
}


def fragment(name, draw, face):
    parts = [draw("wide", face), draw("narrow", face)]
    if not face:
        parts = [p.replace("{id}", f"mr-{name}") for p in parts]
    header = generated_header(SCRIPT, SOURCES)
    return header + "\n".join(parts) + "\n"


def main(check):
    os.makedirs(OUT, exist_ok=True)
    stale = []
    for name, draw in FIGURES.items():
        for face in (False, True):
            path_out = os.path.join(OUT, f"{'face' if face else 'fig'}-{name}.html")
            content = fragment(name, draw, face)
            assert "{id}" not in content
            old = open(path_out, encoding="utf-8").read() if os.path.exists(path_out) else None
            if old != content:
                stale.append(os.path.relpath(path_out, REPO))
                if not check:
                    with open(path_out, "w", encoding="utf-8") as fh:
                        fh.write(content)
    if check and stale:
        print("stale:", *stale, sep="\n  ")
        return 1
    print(("checked " if check else "wrote ") + str(len(FIGURES) * 2) + " fragments" +
          ("" if check else f" ({len(stale)} changed)"))
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
