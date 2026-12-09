"""Writes the direction page, docs/topics/direction/index.md, from its template.

The page source is index.md.tmpl in this folder. Its {{name}} placeholders take
the inline SVG drawings defined here and the links of the open-work records.
The pass-chance plot takes its numbers from the section 5 table of
direction.md, the output of evidence/pass_chance_at_due.py as run on
2026-11-26 at 54c6d0c. That script cannot be rerun on the current tree: the
catalog was rebuilt on 2026-12-07 and the mistake limits were revised on
2026-12-09, so the table is a historical record and is read, not recomputed.
The other drawings hold text from the records named in direction.md, section 7.

Run from the repository root:

    python -I docs/topics/direction/build_page.py          # write index.md
    python -I docs/topics/direction/build_page.py --check  # fail if index.md differs
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def section_5_rows():
    """(moves, mistake limit, pass chance, learnable leaves, all lines) from direction.md, section 5."""
    text = (HERE / "direction.md").read_text(encoding="utf-8")
    body = text[text.index("## 5. Pass chance when"):text.index("## 6. ")]
    rows = []
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| ") and len(cells) == 5 and cells[0].isdigit():
            m, lim, p, leaf, n = cells
            rows.append((int(m), int(lim), float(p), int(leaf.replace(",", "")), int(n.replace(",", ""))))
    assert [r[0] for r in rows] == [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18], rows
    assert (sum(r[3] for r in rows), sum(r[4] for r in rows)) == (1889, 2719)
    return rows


# Literal colours, as the kit asks of generated SVG; text colours are classes in direction.css.
LINE, ACC, ALT, WARM, HELD, TILE, TILE2 = "#2f3b4a", "#39d2c0", "#bc8cff", "#ffa657", "#5b6b80", "#121a24", "#162130"
INK, SUB, DIM = "ink", "", "dim"
INKC, SUBC = "#e6edf3", "#a9b4c2"
TEXT_CLASS = {ACC: "acc", ALT: "alt", WARM: "warm"}

# (moves, pass chance when due under the scheduler used until 2026-12-07, rounded to 3 places, learnable leaves of that length)
DATA = [(m, round(p, 3), leaf) for m, _lim, p, leaf, _all in section_5_rows()]
MAX_LEAVES = max(n for _m, _p, n in DATA)

LINKS = {"FRT": "docs.open.first-review-timing.md.html", "RTM": "docs.open.recall-target-mismatch.md.html",
         "PB": "docs.open.product-backlog.md.html", "NFW": "docs.open.neural-fsrs-weights.md.html",
         "OPEN": "docs.open.open.md.html"}


def num(v):
    v = round(float(v), 1)
    return str(int(v)) if v == int(v) else str(v)


def lean(markup):
    """Round every number inside drawing attributes to one decimal place."""
    def attr(m):
        name, value = m.group(1), m.group(2)
        if name in ("aria-label", "class", "role"):
            return m.group(0)
        return f'{name}="' + re.sub(r"-?\d+\.\d+", lambda x: num(x.group(0)), value) + '"'
    return re.sub(r'([a-z0-9-]+)="([^"]*)"', attr, markup)


def svg(vb, body, cls, label):
    return lean(f'<svg class="dr-svg {cls}" viewBox="{vb}" role="img" aria-label="{label}">' + "".join(body) + "</svg>")


def t(x, y, s, size=13, fill=SUB, anchor="start", weight=400, mono=False, extra=""):
    cls = [f"z{num(size).replace('.', '_')}"]
    fill = TEXT_CLASS.get(fill, fill)
    if fill:
        cls.append(fill)
    if anchor != "start":
        cls.append({"middle": "c", "end": "e"}[anchor])
    if weight >= 700:
        cls.append("b")
    elif weight >= 600:
        cls.append("sb")
    if mono:
        cls.append("m")
    if extra:
        cls.append("ls")
    return f'<text x="{num(x)}" y="{num(y)}" class="{" ".join(cls)}">{s}</text>'


LOW, HIGH = min(DATA, key=lambda r: r[1]), max(DATA, key=lambda r: r[1])
assert (LOW[0], LOW[1], HIGH[0], HIGH[1]) == (3, 0.729, 13, 0.966)
PLOT_LABEL = ("Pass chance of a line at the moment the app's scheduler made it due until 2026-12-07, by line length. "
              "The decided target, used by the app since 2026-12-07, is 0.9 for every length. Values: "
              + ", ".join(f"{m} moves {p:.3f}" for m, p, _ in DATA) + ". Lengths "
              + ", ".join(str(m) for m, p, _ in DATA if p < 0.9) + " fell below 0.9 before they were due.")


def plot_wide(values: bool):
    x0, x1 = 78, 748
    step = (x1 - x0) / len(DATA)
    y = lambda p: 330 - (p - 0.7) / 0.3 * 290
    b = []
    # legend
    b.append(f'<circle cx="{x0 + 6}" cy="16" r="6" fill="{WARM}"/>')
    b.append(t(x0 + 18, 21, "due below 0.9: reviewed late", 13, SUB))
    b.append(f'<circle cx="{x0 + 250}" cy="16" r="6" fill="{ALT}"/>')
    b.append(t(x0 + 262, 21, "due above 0.9: reviewed early", 13, SUB))
    b.append(f'<line x1="{x0 + 478}" x2="{x0 + 506}" y1="16" y2="16" stroke="{ACC}" stroke-width="2.5" stroke-dasharray="8 5"/>')
    b.append(t(x0 + 514, 21, "app since 2026-12-07", 13, SUB))
    for p in (0.7, 0.8, 1.0):
        b.append(f'<line x1="{x0}" x2="{x1}" y1="{y(p):.1f}" y2="{y(p):.1f}" stroke="{LINE}" stroke-width="1"/>')
        b.append(t(x0 - 10, y(p) + 4.5, f"{p:.1f}", 13, DIM, "end", mono=True))
    b.append(t(x0 - 10, y(0.9) + 4.5, "0.9", 13, ACC, "end", 600, mono=True))
    for i, (m, p, n) in enumerate(DATA):
        cx = x0 + step * (i + .5)
        col = WARM if p < 0.9 else ALT
        b.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{y(0.9):.1f}" y2="{y(p):.1f}" stroke="{col}" stroke-width="4" stroke-opacity=".5" stroke-linecap="round"/>')
    b.append(f'<line x1="{x0}" x2="{x1}" y1="{y(0.9):.1f}" y2="{y(0.9):.1f}" stroke="{ACC}" stroke-width="2.5" stroke-dasharray="8 5"/>')
    b.append(t(x1, y(0.9) + 22, "decided target", 13, ACC, "end", 600))
    for i, (m, p, n) in enumerate(DATA):
        cx = x0 + step * (i + .5)
        col = WARM if p < 0.9 else ALT
        b.append(f'<circle cx="{cx:.1f}" cy="{y(p):.1f}" r="7" fill="{col}" stroke="#0d1117" stroke-width="2"/>')
        if values and m not in (LOW[0], HIGH[0]):
            vy = y(p) - 13 if p >= 0.9 else y(p) + 22
            b.append(t(cx, vy, f"{p:.3f}", 12.5, SUB, "middle", mono=True))
        b.append(t(cx, 356, str(m), 14, INK, "middle", mono=True))
        h = n / MAX_LEAVES * 46
        b.append(f'<rect x="{cx - 14:.1f}" y="{452 - h:.1f}" width="28" height="{max(h, 1):.1f}" rx="2" fill="{HELD}"/>')
        if values:
            b.append(t(cx, 452 - h - 5, f"{n}", 12, DIM, "middle", mono=True))
    # annotations
    lo_i, hi_i = DATA.index(LOW), DATA.index(HIGH)
    cxl = x0 + step * (lo_i + .5)
    b.append(t(cxl + 16, y(LOW[1]) + 6, f"{LOW[1]:.3f}", 20, WARM, "start", 700, mono=True))
    b.append(t(cxl + 16, y(LOW[1]) + 24, f"{LOW[0]} moves, no mistake allowed", 13, SUB))
    cxh = x0 + step * (hi_i + .5)
    b.append(t(cxh, y(HIGH[1]) - 15, f"{HIGH[1]:.3f}", 17, ALT, "middle", 700, mono=True))
    b.append(t((x0 + x1) / 2, 380, "moves in the line", 13, DIM, "middle"))
    b.append(t(x0 - 10, 436, "learnable", 12.5, DIM, "end"))
    b.append(t(x0 - 10, 450, "lines", 12.5, DIM, "end"))
    return svg("0 0 760 462", b, "is-wide", PLOT_LABEL)


def plot_tall():
    xa, xb = 110, 246
    x = lambda p: xa + (p - 0.7) / 0.3 * (xb - xa)
    b = []
    b.append(f'<circle cx="10" cy="14" r="6" fill="{WARM}"/>')
    b.append(t(22, 19, "below 0.9: reviewed late", 13, SUB))
    b.append(f'<circle cx="10" cy="36" r="6" fill="{ALT}"/>')
    b.append(t(22, 41, "above 0.9: reviewed early", 13, SUB))
    b.append(t(8, 70, "moves", 13, DIM))
    b.append(t(296, 70, "pass", 13, DIM, "end"))
    for p in (0.7, 0.8, 0.9, 1.0):
        col, w = (ACC, 600) if p == 0.9 else (DIM, 400)
        b.append(t(x(p), 70, f"{p:.1f}", 13, col, "middle", w, mono=True))
    y0, h = 98, 38
    yl = y0 + (len(DATA) - 1) * h
    for p in (0.7, 0.8, 1.0):
        b.append(f'<line x1="{x(p):.1f}" x2="{x(p):.1f}" y1="78" y2="{yl + 16}" stroke="{LINE}"/>')
    for i, (m, p, n) in enumerate(DATA):
        cy = y0 + i * h
        col = WARM if p < 0.9 else ALT
        b.append(f'<line x1="{x(0.9):.1f}" x2="{x(p):.1f}" y1="{cy}" y2="{cy}" stroke="{col}" stroke-width="4" stroke-opacity=".5" stroke-linecap="round"/>')
    b.append(f'<line x1="{x(0.9):.1f}" x2="{x(0.9):.1f}" y1="78" y2="{yl + 16}" stroke="{ACC}" stroke-width="2.5" stroke-dasharray="7 5"/>')
    for i, (m, p, n) in enumerate(DATA):
        cy = y0 + i * h
        col = WARM if p < 0.9 else ALT
        b.append(f'<circle cx="{x(p):.1f}" cy="{cy}" r="6" fill="{col}" stroke="#0d1117" stroke-width="2"/>')
        b.append(t(8, cy - 1, f"{m}", 14, INK, "start", 600, mono=True))
        b.append(t(8, cy + 14, f"{n} learnable", 13, DIM, "start", mono=True))
        b.append(t(296, cy + 5, f"{p:.3f}", 13, col, "end", 600, mono=True))
    return svg(f"0 0 300 {yl + 26}", b, "is-tall", PLOT_LABEL)


EXPORT_COLS = ["agent_name", "opening_name", "review_status", "t_days", "grade", "total_time_ms", "accuracy"]
NEEDED = [("M", "moves in the line"), ("k", "moves with a first-try mistake"),
          ("T̄", "mean time per first-try correct move"), ("line_id", "which catalog line it was")]
CHECKS = [("Time bands", ["Set the Fast, Slow and Very slow", "boundaries from people's move times"], ["T̄"]),
          ("Binomial pass chance", ["Pass rate at the due date by length,", "and the spread of mistakes k"], ["M", "k"]),
          ("Training on people", ["Human rows for fitting, and Stage 2", "calibration of the synthetic traits"], ["line_id"])]
EXPORT_LABEL = ("The session export has seven columns: agent_name, opening_name, review_status, t_days, grade, "
                "total_time_ms and accuracy. The checks on people need four values it does not carry: M, k, T̄ and "
                "line_id. M and k feed the binomial pass-chance check, T̄ the time-band calibration, line_id "
                "training and Stage 2 calibration on human rows. Two further checks need no people and have "
                "not been run: an exact line-level FSRS control and a matched-policy scheduling comparison.")


def export_wide():
    b = []
    b.append(t(20, 24, "SESSION EXPORT TODAY", 13, DIM, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    for i, c in enumerate(EXPORT_COLS):
        yy = 40 + i * 40
        b.append(f'<rect x="20" y="{yy}" width="230" height="30" rx="6" fill="{TILE}" stroke="{LINE}"/>')
        b.append(t(34, yy + 20, c, 14, SUB, mono=True))
    b.append(t(310, 24, "NEEDED, NOT IN THE EXPORT", 13, WARM, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    ny = {}
    for i, (k, d) in enumerate(NEEDED):
        yy = 44 + i * 72
        ny[k] = yy + 26
        b.append(f'<rect x="310" y="{yy}" width="250" height="52" rx="8" fill="#1a1510" stroke="{WARM}" stroke-width="2" stroke-dasharray="7 4"/>')
        b.append(t(326, yy + 24, k, 19, INK, weight=700, mono=True))
        b.append(t(326, yy + 43, d, 13, SUB))
    b.append(t(310, 344, "M, k and T̄ recommended, not decided;", 13, WARM))
    b.append(t(310, 362, "how human rows keep line_id is open", 13, WARM))
    b.append(t(660, 24, "CHECKS ON PEOPLE · NOT RUN", 13, ALT, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    for i, (name, lines, needs) in enumerate(CHECKS):
        yy = 40 + i * 110
        cy = yy + 46
        b.append(f'<rect x="660" y="{yy}" width="325" height="92" rx="10" fill="{TILE}" stroke="{ALT}" stroke-width="1.5"/>')
        b.append(t(678, yy + 28, name, 17, INK, weight=700))
        for j, ln in enumerate(lines):
            b.append(t(678, yy + 52 + j * 18, ln, 13.5, SUB))
        for k in needs:
            sy = ny[k]
            b.append(f'<path d="M560 {sy} C 610 {sy}, 610 {cy}, 656 {cy}" fill="none" stroke="{WARM}" stroke-width="2" stroke-dasharray="6 4"/>')
            b.append(f'<path d="M650 {cy - 5} L658 {cy} L650 {cy + 5}" fill="none" stroke="{WARM}" stroke-width="2"/>')
    b.append(f'<line x1="20" x2="985" y1="392" y2="392" stroke="{LINE}"/>')
    b.append(t(20, 420, "NEEDS NO PEOPLE, NOT RUN", 13, DIM, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    b.append(t(262, 420, "an exact line-level FSRS control  ·  a matched-policy scheduling comparison", 15, SUB))
    return svg("0 0 1000 432", b, "is-wide", EXPORT_LABEL)


def export_tall():
    b = []
    b.append(t(8, 18, "SESSION EXPORT TODAY", 13, DIM, weight=600, mono=True))
    for i, c in enumerate(EXPORT_COLS):
        col, row = i % 2, i // 2
        xx, yy = 8 + col * 146, 30 + row * 36
        b.append(f'<rect x="{xx}" y="{yy}" width="138" height="28" rx="6" fill="{TILE}" stroke="{LINE}"/>')
        b.append(t(xx + 8, yy + 19, c, 13, SUB, mono=True))
    y = 30 + 4 * 36 + 22
    b.append(t(8, y, "NEEDED, NOT IN THE EXPORT", 13, WARM, weight=600, mono=True))
    for i, (k, d) in enumerate(NEEDED):
        yy = y + 12 + i * 60
        b.append(f'<rect x="8" y="{yy}" width="284" height="52" rx="8" fill="#1a1510" stroke="{WARM}" stroke-width="2" stroke-dasharray="7 4"/>')
        b.append(t(20, yy + 22, k, 16, INK, weight=700, mono=True))
        b.append(t(20, yy + 41, d, 13, SUB))
    y = y + 12 + 4 * 60 + 22
    b.append(t(8, y, "CHECKS ON PEOPLE · NOT RUN", 13, ALT, weight=600, mono=True))
    for i, (name, lines, needs) in enumerate(CHECKS):
        yy = y + 12 + i * 98
        b.append(f'<rect x="8" y="{yy}" width="284" height="88" rx="10" fill="{TILE}" stroke="{ALT}" stroke-width="1.5"/>')
        b.append(t(20, yy + 25, name, 15, INK, weight=700))
        b.append(t(284, yy + 25, "needs " + ", ".join(needs), 13, WARM, "end", 600, mono=True))
        for j, ln in enumerate(lines):
            b.append(t(20, yy + 50 + j * 18, ln, 13, SUB))
    y = y + 12 + 3 * 98 + 14
    b.append(t(8, y, "NEEDS NO PEOPLE, NOT RUN", 13, DIM, weight=600, mono=True))
    b.append(t(8, y + 22, "an exact line-level FSRS control", 14, SUB))
    b.append(t(8, y + 42, "a matched-policy scheduling comparison", 14, SUB))
    return svg(f"0 0 300 {y + 54}", b, "is-tall", EXPORT_LABEL)


PREREQS = ["An exact line-level FSRS control", "A finished optimizer baseline", "A fallback for sparse histories"]
LOOP_LABEL = ("Proposed mechanism, not accepted. A player's history before a cutoff goes into a small network "
              "with one hidden layer of 32 units, which also receives the global FSRS fit and its bounds. It "
              "outputs one personal FSRS-6 vector of 21 parameters. FSRS replays the prefix with those weights "
              "and predicts each later review before its outcome; log-loss on the later outcomes trains the "
              "network on training players only. Three prerequisites come before any run: an exact line-level "
              "FSRS control, a finished optimizer baseline and a fallback for sparse histories.")


def arrow(x1, y1, x2, y2, col=SUBC):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2 - 6}" y2="{y2}" stroke="{col}" stroke-width="2"/>'
            f'<path d="M{x2 - 9} {y2 - 6} L{x2} {y2} L{x2 - 9} {y2 + 6}" fill="none" stroke="{col}" stroke-width="2"/>')


def network(cx, cy, scale=1.0):
    b = []
    cols = [(-60, 3), (0, 6), (60, 3)]
    pts = []
    for dx, n in cols:
        gap = 16 * scale
        ys = [cy + (j - (n - 1) / 2) * gap for j in range(n)]
        pts.append([(cx + dx * scale, yy) for yy in ys])
    edges = " ".join(f"M{num(p[0])} {num(p[1])}L{num(q[0])} {num(q[1])}"
                     for a, c in ((0, 1), (1, 2)) for p in pts[a] for q in pts[c])
    b.append(f'<path d="{edges}" stroke="{ACC}" stroke-opacity=".28" fill="none"/>')
    for i, col in enumerate(pts):
        for p in col:
            fill = ACC if i == 1 else TILE2
            b.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{5 * scale:.1f}" fill="{fill}" stroke="{ACC}" stroke-width="1.5"/>')
    return b


def history(x, y, w):
    b = []
    n = 12
    for j in range(n):
        xx = x + j * (w / n)
        col = HELD if j < 8 else LINE
        b.append(f'<rect x="{xx:.1f}" y="{y}" width="{w / n - 4:.1f}" height="26" rx="3" fill="{col}"/>')
    cut = x + 8 * (w / n) - 2
    b.append(f'<line x1="{cut:.1f}" x2="{cut:.1f}" y1="{y - 8}" y2="{y + 34}" stroke="{WARM}" stroke-width="2"/>')
    b.append(t(cut, y - 12, "cutoff", 12.5, WARM, "middle"))
    return b


def vector(x, y, cell=17, cols=7):
    b = []
    for j in range(21):
        r, c = divmod(j, cols)
        b.append(f'<rect x="{x + c * (cell + 4)}" y="{y + r * (cell + 4)}" width="{cell}" height="{cell}" rx="3" fill="{ALT}" fill-opacity=".75"/>')
    return b


def recall_curve(x, y, w, h):
    # schematic forgetting curve restarting at each review; not data
    segs = []
    pts = [0, .38, .7, 1.0]
    for a, c in zip(pts, pts[1:]):
        x1, x2 = x + a * w, x + c * w
        segs.append(f'M{x1:.1f} {y} C {x1 + (x2 - x1) * .3:.1f} {y + h * .55:.1f}, {x2 - (x2 - x1) * .3:.1f} {y + h * .8:.1f}, {x2:.1f} {y + h * .85:.1f}')
    b = [f'<path d="{" ".join(segs)}" fill="none" stroke="{INKC}" stroke-width="2"/>']
    for a in pts[1:]:
        b.append(f'<circle cx="{x + a * w:.1f}" cy="{y + h * .85:.1f}" r="5" fill="{ACC}"/>')
    return b


def loop_wide():
    b = []
    b.append(t(20, 24, "BEFORE ANY RUN · PREREQUISITES NAMED BY THE PROPOSAL", 13, DIM, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    for i, s in enumerate(PREREQS):
        xx = 20 + i * 325
        b.append(f'<rect x="{xx}" y="38" width="310" height="46" rx="8" fill="none" stroke="{HELD}" stroke-width="2" stroke-dasharray="7 4"/>')
        b.append(t(xx + 16, 66, f"{i + 1}", 15, DIM, weight=700, mono=True))
        b.append(t(xx + 38, 66, s, 15, INK))
    yb = 222
    b.append(t(20, 150, "History before a cutoff", 15, INK, weight=700))
    b += history(20, yb - 13, 170)
    b.append(t(20, 268, "prefix only; no hidden truth", 13, SUB))
    b.append(arrow(200, yb, 252, yb))
    b.append(t(345, 150, "Small network", 15, INK, "middle", 700))
    b += network(345, yb)
    b.append(t(345, 290, "one hidden layer, 32 units", 13, SUB, "middle"))
    b.append(f'<rect x="270" y="104" width="150" height="26" rx="6" fill="{TILE}" stroke="{LINE}"/>')
    b.append(t(345, 122, "global fit and bounds", 12.5, SUB, "middle"))
    b.append(arrow(438, yb, 486, yb))
    b.append(t(560, 150, "Personal FSRS-6 weights", 15, INK, "middle", 700))
    b += vector(494, yb - 31)
    b.append(t(560, 268, "21 parameters per player", 13, SUB, "middle"))
    b.append(arrow(648, yb, 684, yb))
    b.append(t(770, 150, "Replay, then predict", 15, INK, "middle", 700))
    b += recall_curve(690, yb - 34, 160, 70)
    b.append(t(770, 268, "each later review, before its outcome", 13, SUB, "middle"))
    b.append(arrow(858, yb, 880, yb))
    b.append(f'<rect x="882" y="{yb - 30}" width="104" height="60" rx="10" fill="#0f2422" stroke="{ACC}" stroke-width="2"/>')
    b.append(t(934, yb - 5, "log-loss", 15, INK, "middle", 700))
    b.append(t(934, yb + 15, "later outcomes", 12.5, SUB, "middle"))
    b.append(f'<path d="M934 {yb + 30} L934 340 L345 340 L345 {yb + 82}" fill="none" stroke="{ACC}" stroke-width="2" stroke-dasharray="7 5"/>')
    b.append(f'<path d="M339 {yb + 92} L345 {yb + 80} L351 {yb + 92}" fill="none" stroke="{ACC}" stroke-width="2"/>')
    b.append(t(640, 332, "trains the network · training players only", 13, ACC, "middle", 600))
    b.append(f'<line x1="20" x2="985" y1="372" y2="372" stroke="{LINE}"/>')
    b.append(t(20, 400, "COMPARED ON THE SAME UNSEEN PLAYERS", 13, DIM, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    b.append(t(420, 400, "global fit  ·  regularized personal fits  ·  the network", 15, SUB))
    return svg("0 0 1000 412", b, "is-wide", LOOP_LABEL)


def down(y):
    return (f'<line x1="150" x2="150" y1="{y}" y2="{y + 22}" stroke="{SUBC}" stroke-width="2"/>'
            f'<path d="M144 {y + 15} L150 {y + 23} L156 {y + 15}" fill="none" stroke="{SUBC}" stroke-width="2"/>')


def loop_tall():
    b = []
    b.append(t(8, 18, "BEFORE ANY RUN", 13, DIM, weight=600, mono=True))
    for i, s in enumerate(PREREQS):
        yy = 30 + i * 46
        b.append(f'<rect x="8" y="{yy}" width="284" height="38" rx="8" fill="none" stroke="{HELD}" stroke-width="2" stroke-dasharray="7 4"/>')
        b.append(t(20, yy + 24, f"{i + 1}", 14, DIM, weight=700, mono=True))
        b.append(t(38, yy + 24, s, 14, INK))
    y = 30 + 3 * 46 + 24
    b.append(t(8, y, "History before a cutoff", 15, INK, weight=700))
    b += history(8, y + 30, 280)
    b.append(t(8, y + 80, "prefix only; no hidden truth", 13, SUB))
    y += 92
    b.append(down(y))
    y += 46
    b.append(t(8, y, "Small network", 15, INK, weight=700))
    b.append(t(8, y + 20, "one hidden layer, 32 units;", 13, SUB))
    b.append(t(8, y + 38, "also reads the global fit", 13, SUB))
    b.append(t(8, y + 56, "and its bounds", 13, SUB))
    b += network(246, y + 22, 0.72)
    y += 72
    b.append(down(y))
    y += 46
    b.append(t(8, y, "Personal FSRS-6 weights", 15, INK, weight=700))
    b.append(t(8, y + 20, "21 parameters per player", 13, SUB))
    b += vector(8, y + 34, 15, 7)
    y += 104
    b.append(down(y))
    y += 46
    b.append(t(8, y, "Replay, then predict", 15, INK, weight=700))
    b.append(t(8, y + 20, "each later review,", 13, SUB))
    b.append(t(8, y + 38, "before its outcome", 13, SUB))
    b += recall_curve(184, y - 10, 104, 56)
    y += 58
    b.append(down(y))
    y += 30
    b.append(f'<rect x="8" y="{y}" width="284" height="72" rx="10" fill="#0f2422" stroke="{ACC}" stroke-width="2"/>')
    b.append(t(20, y + 24, "log-loss on later outcomes", 15, INK, weight=700))
    b.append(t(20, y + 44, "trains the network,", 13, ACC))
    b.append(t(20, y + 62, "on training players only", 13, ACC))
    y += 102
    b.append(t(8, y, "COMPARED ON UNSEEN PLAYERS", 13, DIM, weight=600, mono=True))
    b.append(t(8, y + 22, "global fit · regularized personal fits", 14, SUB))
    b.append(t(8, y + 42, "· the network", 14, SUB))
    return svg(f"0 0 300 {y + 54}", b, "is-tall", LOOP_LABEL)


def drawings():
    return {"plot_face": plot_wide(False), "plot_fig": plot_wide(True), "plot_tall": plot_tall(),
            "export_wide": export_wide(), "export_tall": export_tall(),
            "loop_wide": loop_wide(), "loop_tall": loop_tall()}


def render():
    page = (HERE / "index.md.tmpl").read_text(encoding="utf-8")
    for key, value in {**LINKS, **drawings()}.items():
        page = page.replace("{{%s}}" % key, value)
    left = re.findall(r"\{\{[^}]*\}\}", page)
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return page


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with index.md instead of writing it")
    args = ap.parse_args()
    page, out = render(), HERE / "index.md"
    if args.check:
        if out.read_text(encoding="utf-8") != page:
            sys.exit(f"{out} is stale; run {Path(__file__).name} without --check")
        print(f"{out.name} is current")
        return
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({len(page.encode())} bytes)")


if __name__ == "__main__":
    main()
