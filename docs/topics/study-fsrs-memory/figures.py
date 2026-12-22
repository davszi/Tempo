"""Figures of the study page study-fsrs-memory.html (inline SVG, dark palette).

Every value drawn is copied from the experiment record
ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md, which cites
results/tables.md and results/scores.json of that folder for each number. build_page.py calls these functions
and writes index.md; this module writes nothing itself.
"""
INK = "#e6edf3"; SUB = "#a9b4c2"; DIM = "#7d8896"; LINE = "#2f3b4a"; PANEL = "#121a24"; BG = "#0d1117"
ACC = "#39d2c0"; WARM = "#ffa657"; VIO = "#bc8cff"; BLUE = "#79c0ff"; ALERT = "#ff7b72"
COL = {"defaults": WARM, "A1": BLUE, "A1c": ACC, "B1": VIO, "constant": SUB, "perfect": INK}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def n(v):
    """A coordinate rounded to whole units (one decimal only where it matters)."""
    r = round(v, 1)
    return str(int(r)) if r == int(r) else str(r)


def t(x, y, s, size=16, fill=INK, anchor="start", weight=400, mono=False):
    """Text; the enclosing <g> sets the sans family and ink, so defaults are omitted."""
    a = [f'x="{n(x)}" y="{n(y)}" font-size="{size}"']
    if fill != INK:
        a.append(f'fill="{fill}"')
    if anchor != "start":
        a.append(f'text-anchor="{anchor}"')
    if weight != 400:
        a.append(f'font-weight="{weight}"')
    if mono:
        a.append('class="m"')
    return f'<text {" ".join(a)}>{esc(s)}</text>'


def ln(x1, y1, x2, y2, stroke=LINE, w=2, dash=None, cap="butt"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    c = f' stroke-linecap="{cap}"' if cap != "butt" else ""
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{w}"{c}{d}/>'


def rc(x, y, w, h, fill=PANEL, stroke="none", sw=1.5, r=8, dash=None, op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="{fill}"{o}{s}{d}/>'


def ci(x, y, r, fill, stroke="none", sw=2):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{fill}"{s}/>'


def arrow(x1, y1, x2, y2, color=SUB, w=2.5, head=10, dash=None):
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    p1 = (bx + head * 0.55 * math.sin(a), by - head * 0.55 * math.cos(a))
    p2 = (bx - head * 0.55 * math.sin(a), by + head * 0.55 * math.cos(a))
    return ln(x1, y1, bx, by, color, w, dash) + f'<path d="M{n(x2)} {n(y2)}L{n(p1[0])} {n(p1[1])}L{n(p2[0])} {n(p2[1])}z" fill="{color}"/>'


def svg(w, h, body, label, cls=""):
    """Inline SVG. Fonts: sans by default, class "m" for mono (page.css); literal colours."""
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 {n(w)} {n(h)}" role="img" aria-label="{esc(label)}">'
            f'<g class="sfm-g" fill="{INK}">' + "".join(body) + "</g></svg>")


def lin(v, a, b, x0, x1):
    return x0 + (v - a) / (b - a) * (x1 - x0)

LL_TEST = {"defaults": 0.8307, "A1": 0.7135, "A1c": 0.6084, "B1": 0.6091, "constant": 0.6661}
LL_HOLD = {"defaults": 0.8330, "A1": 0.7254, "A1c": 0.6101, "B1": 0.6107, "constant": 0.6629}
PERFECT = 0.5735
CAL_TEST = {"defaults": 0.9003, "A1": 0.6127, "A1c": 0.6117, "B1": 0.6121}
CAL_HOLD = {"defaults": 0.9086, "A1": 0.6133, "A1c": 0.6145, "B1": 0.6146}
NAME = {"defaults": "FSRS-6 defaults", "A1": "A1 · py-fsrs", "A1c": "A1c · shared trainer", "B1": "B1 · true chance",
        "constant": "constant", "perfect": "perfect"}


# ---------- chapter 1: gap to a perfect predictor -------------------------------------------
def gap_face(W, tall=False):
    fs = 14 if tall else 19
    b = []
    if not tall:
        x0, x1 = 330, 1150
        lanes = [("A1", "46%"), ("A1c", "86%"), ("B1", "86%")]
        y_axis = 70
        X = lambda v: lin(v, 0.8307, 0.5735, x0, x1)
        b.append(t(x0, 30, "DEFAULTS · 0% OF THE GAP", 15, WARM, "start", 600, True))
        b.append(t(x1, 30, "PERFECT · 100%", 15, INK, "end", 600, True))
        b.append(ln(x0, y_axis, x1, y_axis, LINE, 2))
        for v, lab in [(0.8307, "0.8307"), (0.7135, "0.7135"), (0.6661, "0.6661"), (0.6084, "0.6084"), (0.5735, "0.5735")]:
            b.append(ln(X(v), y_axis - 6, X(v), y_axis + 6, DIM, 2))
            b.append(t(X(v), y_axis + 26, lab, 15, DIM, "middle", 400, True))
        # constant reference
        b.append(ln(X(0.6661), y_axis + 36, X(0.6661), 400, SUB, 1.5, "6 6"))
        b.append(t(X(0.6661) - 8, 402, "constant pass rate 0.6661", 16, SUB, "end", 400))
        ys = [150, 240, 330]
        for (k, pct), y in zip(lanes, ys):
            key = k in ("A1c", "B1")
            col = COL[k]
            b.append(t(30, y - 4, NAME[k], fs + 3, INK if key else SUB, "start", 600))
            b.append(t(30, y + 22, {"A1": "pass/fail, calendar-day trainer", "A1c": "pass/fail, exact clock",
                                    "B1": "hidden true chance (diagnostic)"}[k], 15, DIM))
            b.append(rc(x0, y - 14, x1 - x0, 28, PANEL, r=14))
            b.append(rc(x0, y - 14, X(LL_TEST[k]) - x0, 28, col, r=14, op=0.9 if key else 0.55))
            b.append(t(X(LL_TEST[k]) + 12, y + 7, f"{LL_TEST[k]:.4f} · {pct}", fs + 1, INK, "start", 600, True))
        # A1 on its own clock
        ya = ys[0]
        b.append(arrow(X(0.7135) + 150, ya, X(0.6127) - 14, ya, BLUE, 2, 9, "5 4"))
        b.append(ci(X(0.6127), ya, 11, "none", BLUE, 3))
        b.append(t(X(0.6127) + 14, ya + 46, "0.6127 when scored on calendar days", 16, BLUE, "end", 600))
        H = 430
    else:
        x0, x1 = 16, W - 16
        X = lambda v: lin(v, 0.8307, 0.5735, x0, x1)
        b.append(t(x0, 20, "DEFAULTS 0%", 12, WARM, "start", 600, True))
        b.append(t(x1, 20, "PERFECT 100%", 12, INK, "end", 600, True))
        b.append(ln(x0, 34, x1, 34, LINE, 2))
        for v, lab, anc in [(0.8307, "0.8307", "start"), (0.5735, "0.5735", "end")]:
            b.append(t(X(v), 52, lab, 12, DIM, anc, 400, True))
        y = 90
        for k, pct in [("A1", "46%"), ("A1c", "86%"), ("B1", "86%")]:
            key = k in ("A1c", "B1")
            b.append(t(x0, y, k, 15, INK if key else SUB, "start", 700, True))
            b.append(rc(x0, y + 10, x1 - x0, 20, PANEL, r=10))
            b.append(rc(x0, y + 10, X(LL_TEST[k]) - x0, 20, COL[k], r=10, op=0.9 if key else 0.55))
            b.append(t(x1, y, f"{LL_TEST[k]:.4f} · {pct}", 14, INK, "end", 600, True))
            if k == "A1":
                b.append(ci(X(0.6127), y + 20, 8, "none", BLUE, 2.5))
                b.append(t(x1, y + 50, "calendar days: 0.6127", 13, BLUE, "end", 600))
                y += 22
            y += 62
        b.append(ln(X(0.6661), 60, X(0.6661), y - 18, SUB, 1.2, "5 5"))
        b.append(t(X(0.6661) - 4, y - 2, "constant 0.6661", 13, SUB, "end"))
        H = y + 6
    return svg(W, H, b, "Exact-clock test log-loss from the FSRS-6 defaults (0.8307, 0% of the gap) to a perfect predictor (0.5735, 100%): A1 0.7135 closes 46%, A1c 0.6084 and B1 0.6091 close 86%; a constant pass rate scores 0.6661; A1 scores 0.6127 when scored on calendar days.",
               "sfm-tall" if tall else "sfm-wide")


def ll_dots_chapter():
    W, H = 900, 330
    x0, x1 = 230, 860
    X = lambda v: lin(v, 0.86, 0.56, x0, x1)
    b = [t(x0, 24, "← worse", 14, DIM, "start", 400, True), t(x1, 24, "better →", 14, DIM, "end", 400, True)]
    for v in (0.85, 0.8, 0.75, 0.7, 0.65, 0.6):
        b.append(ln(X(v), 40, X(v), 290, LINE, 1))
        b.append(t(X(v), 312, f"{v:.2f}", 13, DIM, "middle", 400, True))
    b.append(ln(X(PERFECT), 40, X(PERFECT), 290, INK, 1.5, "4 4"))
    b.append(t(X(PERFECT) - 6, 52, "perfect 0.5735 (test)", 13, INK, "end"))
    rows = ["defaults", "A1", "constant", "B1", "A1c"]
    for i, k in enumerate(rows):
        y = 80 + i * 46
        b.append(t(20, y + 5, NAME[k], 15, INK, "start", 600))
        a, h = LL_TEST[k], LL_HOLD[k]
        b.append(ln(X(a), y, X(h), y, LINE, 4))
        b.append(ci(X(a), y, 7, COL[k]))
        b.append(ci(X(h), y, 7, BG, COL[k], 2.5))
        lo, hi = (a, h) if X(a) < X(h) else (h, a)
        b.append(t(X(lo) - 12, y + 5, f"{lo:.4f}", 13, SUB, "end", 400, True))
        b.append(t(X(hi) + 12, y + 5, f"{hi:.4f}", 13, SUB, "start", 400, True))
    b.append(ci(26, 290, 6, SUB)); b.append(t(38, 295, "60 test players", 13, SUB))
    b.append(ci(26, 314, 6, BG, SUB, 2)); b.append(t(38, 319, "60 hold-out players", 13, SUB))
    return svg(W, H, b, "Exact-clock log-loss on test and hold-out clients. Defaults 0.8307 and 0.8330; A1 0.7135 and 0.7254; constant 0.6661 and 0.6629; B1 0.6091 and 0.6107; A1c 0.6084 and 0.6101; perfect predictor on test clients 0.5735.")


# ---------- chapter 2: design ----------------------------------------------------------------
def design_face(W, tall=False):
    b = []
    if not tall:
        H = 440
        # column boxes
        cols = [(20, 250), (300, 250), (600, 270), (920, 260)]
        heads = ["300 SIMULATED PLAYERS", "180 DAYS OF PRACTICE", "SPLIT BY PLAYER", "THREE FITS · ONE GLOBAL SET"]
        for (x, w), hd in zip(cols, heads):
            b.append(t(x, 26, hd, 14, DIM, "start", 600, True))
        # hidden weights box
        x, w = cols[0]
        b.append(rc(x, 44, w, 250, "#151d28", SUB, 2, 12, "8 6"))
        b.append(t(x + 18, 76, "hidden from the fits", 14, SUB, "start", 600, True))
        b.append(t(x + 18, 112, "own 21 FSRS-6 weights", 19, INK, "start", 600))
        b.append(t(x + 18, 140, "defaults × noise, sd 0.15", 16, SUB))
        b.append(t(x + 18, 166, "w20 = own decay C", 16, SUB))
        # one tick per weight: a count of 21, not values
        for j in range(21):
            b.append(rc(x + 18 + j * 10.5, 238, 7, 30, VIO, r=2, op=0.6))
        b.append(t(x + 18, 284, "21 weights per player", 14, DIM, "start", 400, True))
        x, w = cols[1]
        b.append(rc(x, 44, w, 250, PANEL, LINE, 1.5, 12))
        b.append(t(x + 18, 84, "each move recalled", 18, INK, "start", 600))
        b.append(t(x + 18, 110, "with chance R", 18, INK, "start", 600))
        b.append(t(x + 18, 150, "a line passes only if", 16, SUB))
        b.append(t(x + 18, 174, "every move is recalled:", 16, SUB))
        b.append(t(x + 18, 214, "R^M", 30, ACC, "start", 600, True))
        b.append(t(x + 18, 262, "283,149 sessions", 16, SUB, "start", 400, True))
        b.append(arrow(274, 170, 296, 170, SUB, 2.5, 9))
        # split
        x, w = cols[2]
        b.append(arrow(554, 170, 596, 170, SUB, 2.5, 9))
        parts = [("fit", 210, "149,972 reviews", ACC), ("validation", 30, "unused", DIM), ("test", 60, "44,560 reviews", INK)]
        yy = 44
        for name, n, rev, col in parts:
            hgt = 30 + n * 0.55
            b.append(rc(x, yy, w, hgt, PANEL, col, 2, 10))
            b.append(t(x + 16, yy + 26, f"{n} {name}", 18, INK, "start", 600))
            b.append(t(x + w - 14, yy + 26, rev, 15, SUB, "end", 400, True))
            yy += hgt + 8
        b.append(rc(x, yy + 6, w, 52, PANEL, SUB, 2, 10, "6 5"))
        b.append(t(x + 16, yy + 30, "+ 60 new hold-out players", 16, INK, "start", 600))
        b.append(t(x + 16, yy + 50, "44,484 reviews", 15, SUB, "start", 400, True))
        # arms
        x, w = cols[3]
        b.append(arrow(872, 84, 916, 84, ACC, 2.5, 9))
        arms = [("A1", "py-fsrs · pass/fail", "calendar days"), ("A1c", "shared trainer · pass/fail", "exact time"),
                ("B1", "shared trainer · true chance", "exact time")]
        for i, (k, l1, l2) in enumerate(arms):
            y = 44 + i * 86
            b.append(rc(x, y, w, 74, PANEL, COL[k], 2, 10))
            b.append(t(x + 14, y + 30, k, 20, COL[k], "start", 700, True))
            b.append(t(x + 70, y + 30, l1.split(" · ")[0], 15, INK, "start", 600))
            b.append(t(x + 70, y + 54, l1.split(" · ")[1] + " · " + l2, 14, SUB))
        # hidden true chance to B1
        b.append(f'<path d="M150 296 C150 410 860 400 912 260" fill="none" stroke="{VIO}" stroke-width="2" stroke-dasharray="6 5"/>')
        b.append(f'<path d="M912 260 l-1 14 l-9 -10z" fill="{VIO}"/>')
        b.append(t(520, 400, "B1 alone trains on the hidden true chance of a clean session — real players have none", 16, VIO, "middle", 600))
        b.append(t(1180, 330, "scored on test and hold-out", 15, SUB, "end"))
        b.append(t(1180, 352, "players they never saw", 15, SUB, "end"))
    else:
        H = 640
        y = 10
        b.append(rc(10, y, W - 20, 104, "#151d28", SUB, 2, 10, "7 5"))
        b.append(t(24, y + 26, "300 PLAYERS · HIDDEN", 12, SUB, "start", 600, True))
        b.append(t(24, y + 52, "own 21 FSRS-6 weights", 16, INK, "start", 600))
        b.append(t(24, y + 74, "defaults × noise, sd 0.15", 14, SUB))
        b.append(t(24, y + 94, "w20 = own decay C", 14, SUB))
        b.append(arrow(W / 2, y + 108, W / 2, y + 132, SUB, 2, 8))
        y = 146
        b.append(rc(10, y, W - 20, 96, PANEL, LINE, 1.5, 10))
        b.append(t(24, y + 26, "283,149 SESSIONS", 12, DIM, "start", 600, True))
        b.append(t(24, y + 52, "each move recalled: chance R", 14, INK, "start", 600))
        b.append(t(24, y + 78, "line passes if all are:", 13, SUB))
        b.append(t(W - 24, y + 80, "R^M", 22, ACC, "end", 600, True))
        b.append(arrow(W / 2, y + 100, W / 2, y + 124, SUB, 2, 8))
        y = 276
        for name, rev, col in [("210 fit", "149,972 reviews", ACC), ("30 validation", "unused", DIM),
                               ("60 test", "44,560 reviews", INK), ("+ 60 hold-out", "44,484 reviews", SUB)]:
            b.append(rc(10, y, W - 20, 34, PANEL, col, 1.8, 8, "6 5" if name.startswith("+") else None))
            b.append(t(24, y + 23, name, 15, INK, "start", 600))
            b.append(t(W - 24, y + 23, rev, 13, SUB, "end", 400, True))
            y += 40
        y += 6
        for k, l1 in [("A1", "py-fsrs · pass/fail"), ("A1c", "shared · pass/fail"),
                      ("B1", "shared · true chance")]:
            b.append(rc(10, y, W - 20, 40, PANEL, COL[k], 2, 8))
            b.append(t(24, y + 26, k, 16, COL[k], "start", 700, True))
            b.append(t(72, y + 26, l1, 14, INK))
            y += 46
        b.append(t(10, y + 18, "B1 alone sees the hidden chance", 13, VIO, "start", 600))
        H = y + 28
    return svg(W, H, b, "Study design: 300 simulated players, each with its own 21 FSRS-6 weights (defaults times log-normal noise with sd 0.15, w20 set to its decay C), practise for 180 days (283,149 sessions). Each move is recalled with chance R and a line passes only if every move is, R^M. Players are split into 210 fit (149,972 reviews), 30 validation (unused) and 60 test (44,560 reviews), plus 60 new hold-out players (44,484 reviews). Three fits return one global weight set each: A1 py-fsrs on pass/fail with calendar days, A1c shared trainer on pass/fail with exact time, B1 shared trainer on the hidden true chance.",
               "sfm-tall" if tall else "sfm-wide")


def split_chapter():
    W, H = 900, 150
    x0, x1 = 20, 880
    tot = 360
    b = []
    x = x0
    for n, name, rev, col in [(210, "fit", "149,972 reviews", ACC), (30, "val.", "unused", DIM), (60, "test", "44,560", INK),
                              (60, "hold-out", "44,484", SUB)]:
        w = (x1 - x0 - 12) * n / tot
        if name == "hold-out":
            x += 12
        b.append(rc(x, 40, w - 4, 44, PANEL, col, 2, 6, "6 4" if name == "hold-out" else None))
        b.append(t(x + 10, 68, f"{n} {name}", 15, INK, "start", 600))
        b.append(t(x + 10, 108, rev, 13, SUB, "start", 400, True))
        x += w
    b.append(t(x0, 24, "TRAINING DATASET · 300 PLAYERS, 216,271 TESTED REVIEWS", 13, DIM, "start", 600, True))
    b.append(t(x1, 24, "NEW DATASET · 60 PLAYERS", 13, DIM, "end", 600, True))
    b.append(t(x0, 140, "Split by archetype, seed 7. Box width is proportional to players.", 13, DIM))
    return svg(W, H, b, "Players by role: 210 fit (149,972 reviews), 30 validation (unused), 60 test (44,560 reviews) from the 300-player training dataset with 216,271 tested reviews, and 60 hold-out players (44,484 reviews) from a separate dataset.")


# ---------- chapter 3: overestimate ----------------------------------------------------------
MP_TEST = {"defaults": 67.7, "A1": 54.8, "constant": 39.1, "B1": 39.2, "A1c": 38.9}
MP_HOLD = {"defaults": 67.1, "A1": 55.4, "constant": 39.1, "B1": 38.8, "A1c": 38.5}
CAL_RMSE = {"defaults": 29.9, "A1": 18.1, "A1c": 2.3, "B1": 2.5}
TRUTH_RMSE = {"defaults": 32.5, "A1": 24.7, "A1c": 12.2, "B1": 12.3}


def over_face(W, tall=False):
    b = []
    if not tall:
        H = 430
        x0, x1 = 40, 700
        X = lambda v: lin(v, 30, 75, x0, x1)
        b.append(t(x0, 24, "MEAN PREDICTED PASS CHANCE · TEST PLAYERS", 14, DIM, "start", 600, True))
        for v in (30, 40, 50, 60, 70):
            b.append(ln(X(v), 40, X(v), 360, LINE, 1))
            b.append(t(X(v), 386, f"{v}%", 15, DIM, "middle", 400, True))
        b.append(rc(X(38.4) - 3, 40, 6, 320, ACC, r=3, op=0.85))
        b.append(t(X(38.4) - 6, 418, "observed 38.4%", 18, ACC, "start", 700))
        rows = [("defaults", 90), ("A1", 160), ("A1c", 240), ("B1", 300)]
        for k, y in rows:
            v = MP_TEST[k]
            b.append(ci(X(v), y, 12, COL[k]))
            lab = f"{NAME[k]}  {v}%"
            if v > 50:
                b.append(t(X(v) - 20, y + 6, lab, 18, INK, "end", 600))
            else:
                b.append(t(X(v) + 22, y + 6, lab, 18, INK, "start", 600))
        b.append(arrow(X(67.7) - 4, 104, X(39.6) + 14, 228, WARM, 2.5, 11, "7 5"))
        b.append(t(X(55), 214, "fitting on pass/fail", 16, SUB, "middle", 400))
        # right: error bars
        rx0, rx1 = 800, 1170
        R = lambda v: lin(v, 0, 35, rx0, rx1)
        b.append(t(rx0, 24, "ERROR, PERCENTAGE POINTS", 14, DIM, "start", 600, True))
        for gi, (title, data) in enumerate([("calibration RMSE (bins)", CAL_RMSE), ("RMSE vs hidden true chance", TRUTH_RMSE)]):
            y0 = 60 + gi * 170
            b.append(t(rx0, y0, title, 16, SUB, "start", 600))
            for j, k in enumerate(["defaults", "A1", "A1c", "B1"]):
                y = y0 + 18 + j * 34
                b.append(rc(rx0, y, R(data[k]) - rx0, 24, COL[k], r=4, op=0.85))
                b.append(t(R(data[k]) + 8, y + 18, f"{data[k]}", 16, INK, "start", 600, True))
                b.append(t(rx0 - 8, y + 18, k if k != "defaults" else "def.", 15, SUB, "end", 400, True))
    else:
        x0, x1 = 16, W - 16
        X = lambda v: lin(v, 30, 75, x0, x1)
        b.append(t(x0, 18, "MEAN PREDICTED PASS CHANCE", 12, DIM, "start", 600, True))
        for v in (30, 50, 70):
            b.append(ln(X(v), 30, X(v), 250, LINE, 1)); b.append(t(X(v), 268, f"{v}%", 12, DIM, "middle", 400, True))
        b.append(rc(X(38.4) - 2, 30, 4, 220, ACC, r=2))
        b.append(t(X(38.4) + 8, 290, "observed 38.4%", 14, ACC, "start", 700))
        for k, y in [("defaults", 60), ("A1", 110), ("A1c", 170), ("B1", 220)]:
            v = MP_TEST[k]
            b.append(ci(X(v), y, 9, COL[k]))
            if v > 50:
                b.append(t(X(v) - 14, y + 5, f"{k if k != 'defaults' else 'defaults'} {v}%", 14, INK, "end", 600))
            else:
                b.append(t(X(v) + 14, y + 5, f"{k} {v}%", 14, INK, "start", 600))
        y = 320
        b.append(t(x0, y, "calibration RMSE (bins), pp", 13, SUB, "start", 600))
        R = lambda v: lin(v, 0, 35, 70, x1 - 40)
        for j, k in enumerate(["defaults", "A1", "A1c", "B1"]):
            yy = y + 12 + j * 28
            b.append(rc(70, yy, R(CAL_RMSE[k]) - 70, 20, COL[k], r=4, op=0.85))
            b.append(t(R(CAL_RMSE[k]) + 6, yy + 15, f"{CAL_RMSE[k]}", 13, INK, "start", 600, True))
            b.append(t(62, yy + 15, k if k != "defaults" else "def.", 13, SUB, "end", 400, True))
        H = y + 130
    return svg(W, H, b, "Mean predicted pass chance on test players against the observed 38.4%: defaults 67.7%, A1 54.8%, A1c 38.9%, B1 39.2%. Calibration RMSE (bins): defaults 29.9, A1 18.1, A1c 2.3, B1 2.5 percentage points. RMSE against the hidden true chance: 32.5, 24.7, 12.2 and 12.3.",
               "sfm-tall" if tall else "sfm-wide")


def over_chapter():
    W, H = 900, 300
    x0, x1 = 220, 860
    X = lambda v: lin(v, 30, 72, x0, x1)
    b = []
    for gi, (title, data, obs) in enumerate([("60 test players", MP_TEST, 38.4), ("60 hold-out players", MP_HOLD, 37.7)]):
        y0 = 30 + gi * 140
        b.append(t(20, y0 + 6, title, 15, INK, "start", 600))
        b.append(t(20, y0 + 28, f"observed {obs}%", 14, ACC, "start", 600, True))
        b.append(ln(x0, y0 + 60, x1, y0 + 60, LINE, 1.5))
        b.append(rc(X(obs) - 2, y0 - 8, 4, 84, ACC, r=2))
        offs = {"defaults": -1, "A1": -1, "constant": 1, "A1c": -1, "B1": 1}
        for k, v in data.items():
            b.append(ci(X(v), y0 + 60, 7, COL[k]))
        b.append(t(X(data["defaults"]), y0 + 44, f"defaults {data['defaults']}%", 13, SUB, "middle", 400, True))
        b.append(t(X(data["A1"]), y0 + 44, f"A1 {data['A1']}%", 13, SUB, "middle", 400, True))
        b.append(t(X(obs) + 14, y0 + 92, f"A1c {data['A1c']}% · B1 {data['B1']}% · constant {data['constant']}%", 13, SUB, "start", 400, True))
    for v in (30, 40, 50, 60, 70):
        b.append(t(X(v), 292, f"{v}%", 13, DIM, "middle", 400, True))
    return svg(W, H, b, "Mean predicted pass chance by weight set. Test players, observed 38.4%: defaults 67.7%, A1 54.8%, A1c 38.9%, B1 39.2%, constant 39.1%. Hold-out players, observed 37.7%: defaults 67.1%, A1 55.4%, A1c 38.5%, B1 38.8%, constant 39.1%.")


# ---------- chapter 4: true-chance target ----------------------------------------------------
GAINS = [("test · exact", -0.0008, -0.0012, -0.0004), ("hold-out · exact", -0.0006, -0.0010, -0.0002),
         ("test · calendar", -0.0004, -0.0008, -0.0000), ("hold-out · calendar", -0.0001, -0.0005, 0.0002)]


def target_face(W, tall=False):
    b = []
    sgn = lambda v: ("+" if v > 0 else ("−" if v < 0 or str(v).startswith("-") else "−")) + f"{abs(v):.4f}"
    if not tall:
        H = 420
        x0, x1 = 300, 820
        X = lambda v: lin(v, -0.0015, 0.0005, x0, x1)
        b.append(t(x0, 24, "GAIN OF B1 OVER A1c, LOG-LOSS · 95% INTERVAL", 14, DIM, "start", 600, True))
        b.append(rc(x0, 40, X(0) - x0, 300, "#1f1418", r=0, op=0.9))
        b.append(t(x0 + 10, 62, "B1 worse", 15, ALERT, "start", 600))
        b.append(t(X(0) + 10, 62, "B1 better", 15, DIM, "start", 600))
        for v in (-0.0015, -0.001, -0.0005, 0, 0.0005):
            b.append(ln(X(v), 40, X(v), 340, INK if v == 0 else LINE, 2 if v == 0 else 1))
            if -0.0015 < v < 0.0005:
                b.append(t(X(v), 366, ("0" if v == 0 else sgn(v)), 15, DIM, "middle", 400, True))
        for i, (lab, g, lo, hi) in enumerate(GAINS):
            y = 110 + i * 62
            key = i == 0
            b.append(t(x0 - 16, y + 6, lab, 18, INK if key else SUB, "end", 600 if key else 400))
            b.append(ln(X(lo), y, X(hi), y, VIO, 5 if key else 3, cap="round"))
            b.append(ci(X(g), y, 10 if key else 7, VIO))
            b.append(t(x1 + 14, y + 6, sgn(g), 18 if key else 16, INK, "start", 700 if key else 400, True))
        # scale panel
        sx = 960
        b.append(t(sx, 24, "FOR SCALE", 14, DIM, "start", 600, True))
        b.append(t(sx, 70, "gain of A1c over", 17, SUB))
        b.append(t(sx, 94, "the defaults", 17, SUB))
        b.append(t(sx, 150, "+0.2223", 44, ACC, "start", 700, True))
        b.append(t(sx, 200, "B1 vs A1c, test:", 17, SUB))
        b.append(t(sx, 250, "−0.0008", 44, VIO, "start", 700, True))
        b.append(t(sx, 300, "B1 learns from a value", 15, DIM))
        b.append(t(sx, 320, "real players cannot supply", 15, DIM))
    else:
        x0, x1 = 20, W - 20
        X = lambda v: lin(v, -0.0015, 0.0005, x0, x1)
        b.append(t(x0, 18, "GAIN OF B1 OVER A1c, 95% INTERVAL", 12, DIM, "start", 600, True))
        b.append(rc(x0, 30, X(0) - x0, 300, "#1f1418", r=0))
        b.append(ln(X(0), 30, X(0), 330, INK, 2))
        b.append(t(x0 + 6, 48, "B1 worse", 13, ALERT, "start", 600))
        for i, (lab, g, lo, hi) in enumerate(GAINS):
            y = 90 + i * 64
            b.append(t(x0 + 6, y - 14, lab, 14, INK if i == 0 else SUB, "start", 600 if i == 0 else 400))
            b.append(ln(X(lo), y, X(hi), y, VIO, 4, cap="round"))
            b.append(ci(X(g), y, 8 if i == 0 else 6, VIO))
            b.append(t(x1, y - 14, sgn(g), 14, INK, "end", 600, True))
        for v in (-0.001, 0):
            b.append(t(X(v), 350, "0" if v == 0 else sgn(v), 12, DIM, "middle", 400, True))
        b.append(t(x0, 386, "A1c over defaults, for scale: +0.2223", 14, ACC, "start", 600))
        H = 400
    return svg(W, H, b, "Paired log-loss gain of B1 over A1c with 95% intervals: test exact −0.0008 (−0.0012 to −0.0004), hold-out exact −0.0006 (−0.0010 to −0.0002), test calendar −0.0004 (−0.0008 to −0.0000), hold-out calendar −0.0001 (−0.0005 to +0.0002). For scale, A1c gains +0.2223 over the defaults.",
               "sfm-tall" if tall else "sfm-wide")


# ---------- chapter 5: clocks ----------------------------------------------------------------
def clock_mech(x0, y0, w, fs, tall):
    b = []
    D = lambda d: lin(d, 2, 5, x0 + 30, x0 + w - 30)
    b.append(t(x0, y0, "TWO CLOCKS, ONE HISTORY", 14 if not tall else 12, DIM, "start", 600, True))
    yl = y0 + 60
    b.append(ln(x0, yl, x0 + w, yl, SUB, 2))
    for dd in (2, 3, 4, 5):
        b.append(ln(D(dd), yl - 10, D(dd), yl + 10, SUB, 2))
        b.append(t(D(dd), yl + 30, f"day {dd}", fs - 2, DIM, "middle", 400, True))
    b.append(t(D(2) - 12, yl - 18, "midnight", fs - 3, DIM, "start"))
    for a, c in [(2.2, 2.7), (3.9, 4.1)]:
        b.append(ci(D(a), yl, 7, INK)); b.append(ci(D(c), yl, 7, INK))
    # exact row
    ye = yl + 84
    yc = ye + 84
    b.append(t(x0, ye - 20, "exact time (shared trainer)", fs - 1, ACC, "start", 600))
    b.append(rc(D(2.2), ye, D(2.7) - D(2.2), 14, ACC, r=4))
    b.append(rc(D(3.9), ye, D(4.1) - D(3.9), 14, ACC, r=4))
    b.append(t((D(2.2) + D(2.7)) / 2, ye + 36, "0.5 d", fs, INK, "middle", 600, True))
    b.append(t((D(3.9) + D(4.1)) / 2, ye + 36, "0.2 d", fs, INK, "middle", 600, True))
    b.append(t(x0, yc - 20, "calendar days (py-fsrs)", fs - 1, BLUE, "start", 600))
    b.append(ci(D(2), yc + 7, 6, BLUE))
    b.append(rc(D(3), yc, D(4) - D(3), 14, BLUE, r=4))
    b.append(t(D(2) + 12, yc + 36, "0 d", fs, INK, "start", 600, True))
    b.append(t((D(3) + D(4)) / 2, yc + 36, "1 d", fs, INK, "middle", 600, True))
    b.append(t(x0, yc + 72, "same day: 0.5 d becomes 0 d", fs - 2, SUB))
    b.append(t(x0, yc + 72 + fs + 6, "overnight: 0.2 d becomes 1 d", fs - 2, SUB))
    return b, yc + 72 + fs + 10


def slope(x0, y0, w, h, data_ex, data_cal, fs, title, keys=("defaults", "A1", "A1c", "B1"), labels=True):
    b = []
    Y = lambda v: lin(v, 0.92, 0.58, y0 + 56, y0 + h)
    xa, xb = x0 + (90 if labels else 64), x0 + w - (150 if labels else 96)
    b.append(t(x0, y0, title, fs - 4, DIM, "start", 600, True))
    b.append(t(xa, y0 + 30, "exact", fs - 2, ACC, "middle", 600))
    b.append(t(xb, y0 + 30, "calendar", fs - 2, BLUE, "middle", 600))
    b.append(ln(xa, y0 + 40, xa, y0 + h + 30, LINE, 1.5)); b.append(ln(xb, y0 + 40, xb, y0 + h + 30, LINE, 1.5))
    for k in keys:
        a, c = data_ex[k], data_cal[k]
        key = k in ("A1", "A1c")
        b.append(ln(xa, Y(a), xb, Y(c), COL[k], 4 if key else 2.5, None if key else "6 5"))
        b.append(ci(xa, Y(a), 6, COL[k])); b.append(ci(xb, Y(c), 6, COL[k]))
    # labels left (exact) and right (calendar), nudged to avoid overlap
    def place(vals, side):
        items = sorted(vals.items(), key=lambda kv: Y(kv[1]))
        ys, last = {}, -1e9
        for k, v in items:
            y = max(Y(v) + 5, last + fs + 2)
            ys[k] = y; last = y
        return ys
    ly = place({k: data_ex[k] for k in keys}, "l")
    ry = place({k: data_cal[k] for k in keys}, "r")
    for k in keys:
        b.append(t(xa - 12, ly[k], f"{data_ex[k]:.4f}", fs - 3, COL[k], "end", 600, True))
        b.append(t(xb + 12, ry[k], f"{data_cal[k]:.4f}" + (f"  {k if k != 'defaults' else 'defaults'}" if labels else (" " + (k if k != "defaults" else "def."))), fs - 3, COL[k], "start", 600, True))
    return b


def clock_face(W, tall=False):
    if not tall:
        H = 440
        b, _ = clock_mech(20, 24, 460, 19, False)
        b.append(ln(560, 20, 560, 420, LINE, 1))
        b += slope(620, 24, 560, 360, LL_TEST, CAL_TEST, 20, "TEST LOG-LOSS, SAME REVIEWS, TWO CLOCKS")
    else:
        b, y = clock_mech(14, 18, W - 28, 15, True)
        b += slope(6, y + 30, W - 12, 300, LL_TEST, CAL_TEST, 16, "TEST LOG-LOSS", labels=False)
        H = y + 380
    return svg(W, H, b, "Left: a session on day 2.2 and the next on day 2.7 are 0.5 days apart on the exact clock and 0 days apart on calendar days; sessions on day 3.9 and 4.1 are 0.2 days apart exactly and 1 day apart on the calendar. Right: test log-loss on the exact clock and on calendar days. Defaults 0.8307 and 0.9003, A1 0.7135 and 0.6127, A1c 0.6084 and 0.6117, B1 0.6091 and 0.6121.",
               "sfm-tall" if tall else "sfm-wide")


def clock_chapter():
    W, H = 900, 420
    b = slope(10, 20, 430, 330, LL_TEST, CAL_TEST, 17, "60 TEST PLAYERS")
    b += slope(470, 20, 430, 330, LL_HOLD | {}, CAL_HOLD, 17, "60 HOLD-OUT PLAYERS")
    return svg(W, H, b, "Log-loss on the exact clock and on calendar days. Test players: defaults 0.8307 and 0.9003, A1 0.7135 and 0.6127, A1c 0.6084 and 0.6117, B1 0.6091 and 0.6121. Hold-out players: defaults 0.8330 and 0.9086, A1 0.7254 and 0.6133, A1c 0.6101 and 0.6145, B1 0.6107 and 0.6146.")


# ---------- chapter 6: days -------------------------------------------------------------------
DAYS = {"defaults": (-0.01, 54.2, 236.4), "A1": (-0.01, -5.5, -18.0), "A1c": (-0.09, -4.1, -21.0), "B1": (-0.09, -3.0, -10.8)}
EARLY = {"defaults": 49.3, "A1": 53.5, "A1c": 89.3, "B1": 89.7}


def fmt(v, nd=1):
    s = f"{abs(v):.{nd}f}"
    return ("+" if v > 0 else "−") + s


def days_face(W, tall=False):
    b = []
    bands = [("TRUE INTERVAL < 7 DAYS", "55,973 sessions", (-0.2, 0.2), 0, 2), ("7–30 DAYS", "1,154 sessions", (-30, 60), 1, 1),
             ("≥ 30 DAYS", "673 sessions", (-40, 250), 2, 1)]
    keys = ["defaults", "A1", "A1c", "B1"]
    if not tall:
        H = 440
        pw, gap = 340, 50
        for pi, (title, n, (lo, hi), idx, nd) in enumerate(bands):
            x0 = 120 + pi * (pw + gap) if pi else 120
            x0 = [120, 120 + pw + gap, 120 + 2 * (pw + gap)][pi]
            x0 -= 60 if pi else 0
            x0 = [100, 460, 820][pi]
            pwi = 330
            X = lambda v: lin(v, lo, hi, x0, x0 + pwi)
            b.append(t(x0, 24, title, 14, DIM if pi < 2 else INK, "start", 600, True))
            b.append(t(x0, 46, n, 15, SUB, "start", 400, True))
            b.append(ln(X(0), 64, X(0), 330, INK, 1.5))
            b.append(t(X(0), 352, "0", 14, DIM, "middle", 400, True))
            for j, k in enumerate(keys):
                y = 80 + j * 62
                v = DAYS[k][idx]
                x_a, x_b = sorted([X(0), X(v)])
                b.append(rc(x_a, y, max(x_b - x_a, 2), 34, COL[k], r=4, op=0.9 if (pi == 2) else 0.7))
                lab = fmt(v, nd) + " d"
                if v >= 0:
                    tx, anc = (X(v) + 8, "start") if X(v) + 90 < x0 + pwi + 40 else (X(v) - 8, "end")
                else:
                    tx, anc = X(v) - 8, "end"
                    if tx - 80 < x0 - 10:
                        tx, anc = X(0) + 8, "start"
                fill = BG if (anc == "end" and v >= 0) else INK
                b.append(t(tx, y + 24, lab, 18 if pi == 2 else 16, fill, anc, 700 if pi == 2 else 500, True))
            if pi == 0:
                for j, k in enumerate(keys):
                    b.append(t(x0 - 14, 80 + j * 62 + 24, "def." if k == "defaults" else k, 16, COL[k], "end", 600, True))
        Z = lin(0, -40, 250, 820, 1150)
        b.append(t(Z - 16, 352, "← too early", 14, DIM, "end", 400, True))
        b.append(t(Z + 16, 352, "too late →", 14, DIM, "start", 400, True))
        # share too early
        b.append(ln(20, 378, 1180, 378, LINE, 1))
        b.append(t(20, 412, "SHARE OF SESSIONS CALLED TOO EARLY", 14, DIM, "start", 600, True))
        for j, k in enumerate(keys):
            b.append(t(440 + j * 190, 414, f"{'defaults' if k == 'defaults' else k} {EARLY[k]}%", 19, COL[k], "start", 700, True))
    else:
        y = 10
        for pi, (title, n, (lo, hi), idx, nd) in enumerate(bands[1:], start=1):
            x0, pwi = 70, W - 140
            X = lambda v: lin(v, lo, hi, x0, x0 + pwi)
            b.append(t(14, y + 14, title + " · " + n, 12, INK if pi == 2 else DIM, "start", 600, True))
            for j, k in enumerate(keys):
                yy = y + 26 + j * 30
                v = DAYS[k][idx]
                x_a, x_b = sorted([X(0), X(v)])
                b.append(rc(x_a, yy, max(x_b - x_a, 2), 22, COL[k], r=3, op=0.85))
                b.append(t(62, yy + 16, "def." if k == "defaults" else k, 13, COL[k], "end", 600, True))
                if v >= 0:
                    b.append(t(min(X(v) + 6, W - 4), yy + 16, fmt(v, nd), 13, INK, "end" if X(v) + 50 > W else "start", 600, True))
                else:
                    b.append(t(X(0) + 6, yy + 16, fmt(v, nd), 13, INK, "start", 600, True))
            b.append(ln(X(0), y + 22, X(0), y + 26 + 4 * 30, INK, 1.2))
            y += 26 + 4 * 30 + 26
        b.append(t(14, y + 4, "Shorter than 7 days (55,973 sessions):", 13, SUB))
        b.append(t(14, y + 22, "every median within 0.09 d", 13, SUB))
        y += 52
        b.append(t(14, y, "CALLED TOO EARLY", 12, DIM, "start", 600, True))
        for j, k in enumerate(keys):
            b.append(t(14 + (j % 2) * (W / 2), y + 24 + (j // 2) * 24, f"{'defaults' if k == 'defaults' else k} {EARLY[k]}%", 14, COL[k], "start", 700, True))
        H = y + 64
    return svg(W, H, b, "Median days-to-90% error, predicted minus true, test players, exact clock, by true interval. Under 7 days (55,973 sessions): defaults −0.01, A1 −0.01, A1c −0.09, B1 −0.09. 7 to 30 days (1,154 sessions): defaults +54.2, A1 −5.5, A1c −4.1, B1 −3.0. 30 days or more (673 sessions): defaults +236.4, A1 −18.0, A1c −21.0, B1 −10.8. Share called too early: defaults 49.3%, A1 53.5%, A1c 89.3%, B1 89.7%.",
               "sfm-tall" if tall else "sfm-wide")


# ---------- chapter 7: weights -----------------------------------------------------------------
C = {"defaults": 0.154, "A1": 0.499, "A1c": 0.591, "B1": 0.563}


def weights_face(W, tall=False):
    b = []
    if not tall:
        H = 430
        x0, x1 = 60, 1140
        X = lambda v: lin(v, 0.1, 0.8, x0, x1)
        b.append(t(x0, 24, "DECAY C (w20) · FSRS-6 BOUNDS 0.1 TO 0.8", 14, DIM, "start", 600, True))
        b.append(rc(x0, 150, x1 - x0, 10, PANEL, r=5))
        for v in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
            b.append(ln(X(v), 150, X(v), 168, DIM, 1.5))
        for v in (0.1, 0.8):
            b.append(t(X(v), 192, f"{v:.1f}", 15, DIM, "middle", 400, True))
        # archetypes
        for v, lab in [(0.35, "diligent 0.35"), (0.65, "fast 0.65")]:
            b.append(ln(X(v), 120, X(v), 160, SUB, 2, "4 4"))
            b.append(t(X(v), 112, lab, 15, SUB, "middle"))
        b.append(ln(X(0.5), 70, X(0.5), 160, INK, 3))
        b.append(t(X(0.5), 62, "players' median 0.500", 18, INK, "middle", 700))
        b.append(ci(X(0.154), 155, 13, WARM))
        b.append(t(X(0.154), 240, "default 0.154", 19, WARM, "middle", 700))
        for k, dy in [("A1", 230), ("B1", 280), ("A1c", 230)]:
            b.append(ci(X(C[k]), 155, 12, COL[k], BG, 2))
            b.append(ln(X(C[k]), 170, X(C[k]), dy - 22, COL[k], 1.5))
            b.append(t(X(C[k]) + (-6 if k == "A1" else 6), dy, f"{k} {C[k]}", 19, COL[k], "end" if k == "A1" else "start", 700, True))
        b.append(arrow(X(0.154) + 20, 92, X(0.48), 92, SUB, 2.5, 11, "7 5"))
        b.append(t(X(0.154) + 24, 82, "fitting", 16, SUB))
        # limit row
        b.append(ln(20, 322, 1180, 322, LINE, 1))
        b.append(t(20, 356, "BUT", 15, ALERT, "start", 700, True))
        b.append(t(80, 356, "The players' C describes one move; the fitted C describes a whole line.", 19, INK, "start", 600))
        b.append(t(80, 386, "A1c and B1 reach 0.6084 and 0.6091 log-loss with different weights, e.g. Easy start w3 6.509 vs 10.091.", 17, SUB))
        b.append(t(80, 414, "The players' other weights are not retained, so weight recovery was not measured.", 17, SUB))
    else:
        x0, x1 = 20, W - 20
        X = lambda v: lin(v, 0.1, 0.8, x0, x1)
        b.append(t(x0, 18, "DECAY C (w20), BOUNDS 0.1–0.8", 12, DIM, "start", 600, True))
        b.append(rc(x0, 110, x1 - x0, 8, PANEL, r=4))
        b.append(ln(X(0.5), 50, X(0.5), 118, INK, 2.5))
        b.append(t(X(0.5), 44, "players' median 0.500", 14, INK, "middle", 700))
        b.append(ci(X(0.154), 114, 10, WARM))
        b.append(t(x0, 150, "default 0.154", 14, WARM, "start", 700))
        for k in ("A1", "B1", "A1c"):
            b.append(ci(X(C[k]), 114, 9, COL[k], BG, 2))
        b.append(t(x1, 150, "A1 0.499", 14, BLUE, "end", 700, True))
        b.append(t(x1, 172, "B1 0.563", 14, VIO, "end", 700, True))
        b.append(t(x1, 194, "A1c 0.591", 14, ACC, "end", 700, True))
        for v in (0.1, 0.8):
            b.append(t(X(v), 98, f"{v:.1f}", 12, DIM, "middle", 400, True))
        y = 230
        for line_ in ["The players' C describes one move;", "the fitted C, a whole line.", "A1c and B1: Easy start w3", "6.509 vs 10.091, log-loss", "0.6084 vs 0.6091."]:
            b.append(t(x0, y, line_, 13, SUB)); y += 20
        H = y + 6
    return svg(W, H, b, "Fitted decay C on the FSRS-6 range 0.1 to 0.8: default 0.154, A1 0.499, B1 0.563, A1c 0.591; the players' median is 0.500 and archetypes use 0.35, 0.50 and 0.65. A1c and B1 reach log-loss 0.6084 and 0.6091 with different weights, for example w3 6.509 and 10.091.",
               "sfm-tall" if tall else "sfm-wide")


W_ALL = {
    "default": [0.212, 1.293, 2.307, 8.296, 6.413, 0.833, 3.019, 0.001, 1.872, 0.167, 0.796, 1.484, 0.061, 0.263, 1.648, 0.601, 1.873, 0.542, 0.091, 0.066, 0.154],
    "A1": [0.212, 0.001, 0.001, 2.614, 3.867, 0.676, 3.548, 0.001, 0.632, 0.000, 0.317, 1.097, 0.001, 0.158, 2.738, 1.000, 2.048, 0.350, 0.285, 0.777, 0.499],
    "A1c": [0.212, 0.104, 0.251, 6.509, 4.560, 0.808, 2.983, 0.001, 0.831, 0.169, 0.315, 3.859, 0.001, 0.040, 2.363, 1.000, 1.909, 0.134, 0.000, 0.073, 0.591],
    "B1": [0.212, 0.130, 0.234, 10.091, 6.993, 0.972, 3.243, 0.001, 0.000, 0.062, 0.808, 2.008, 0.001, 0.065, 2.644, 1.000, 1.606, 0.146, 0.000, 0.077, 0.563],
}


def weights_chapter():
    import math
    cw, ch = 46, 44
    x0, y0 = 90, 50
    W, H = x0 + 21 * cw + 10, y0 + 4 * ch + 70
    b = []
    for i in range(21):
        b.append(t(x0 + i * cw + cw / 2, y0 - 14, f"w{i}", 13, SUB, "middle", 600, True))
    for r, k in enumerate(["default", "A1", "A1c", "B1"]):
        y = y0 + r * ch
        b.append(t(x0 - 10, y + ch / 2 + 5, k, 14, COL.get(k, WARM) if k != "default" else WARM, "end", 700, True))
        for i in range(21):
            v, dv = W_ALL[k][i], W_ALL["default"][i]
            if k == "default":
                fill, op = PANEL, 1
            else:
                lr = math.log(max(v, 1e-4) / max(dv, 1e-4))
                fill = WARM if lr > 0 else BLUE
                op = round(min(abs(lr) / 1.6, 1) * 0.75, 2)
            b.append(rc(x0 + i * cw + 1, y + 1, cw - 2, ch - 2, fill, r=3, op=op))
            b.append(t(x0 + i * cw + cw / 2, y + ch / 2 + 5, f"{v:.3f}", 11.5 if v >= 10 else 12, INK, "middle", 400, True))
    ly = y0 + 4 * ch + 30
    b.append(rc(x0, ly - 12, 16, 16, WARM, r=3, op=0.75)); b.append(t(x0 + 24, ly + 1, "above the default", 13, SUB))
    b.append(rc(x0 + 200, ly - 12, 16, 16, BLUE, r=3, op=0.75)); b.append(t(x0 + 224, ly + 1, "below the default (shade: size of the ratio)", 13, SUB))
    return svg(W, H, b, "All 21 FSRS-6 weights for the defaults and the three fits, rounded to 3 decimals; cells shaded warm above the default and blue below it.")


# ---------- chapter 8: attempts --------------------------------------------------------------
def attempts_face(W, tall=False):
    steps = [
        ("not retained", "Per-move recall alone", ["6% pass, 92% relearning:", "stability fell to 0.01 days"], "→ 1-day lapse floor", True),
        ("not retained", "Policy re-implemented", ["37% pass; A1c and B1 close", "85–86% of the gap; reruns", "within 0.0003"], "→ superseded: drew families by popularity", False),
        ("not retained", "Recall once per line", ["92% pass; no arm beat the", "defaults (within 0.003 of", "perfect)"], "→ per-move recall kept", False),
        ("this run", "Package simulator", ["A1 0.7135 on exact time,", "far behind A1c"], "→ every arm also scored on calendar days", True),
    ]
    b = []
    if not tall:
        H = 430
        cw = 285
        b.append(ln(40, 90, 1160, 90, LINE, 3))
        for i, (tag, head, body, change, key) in enumerate(steps):
            x = 20 + i * (cw + 12)
            held = tag == "not retained"
            b.append(ci(x + 20, 90, 11, BG if held else ACC, SUB if held else ACC, 3))
            b.append(t(x, 40, ("EARLIER SIMULATOR · " if held else "") + tag.upper(), 13, SUB if held else ACC, "start", 600, True))
            b.append(rc(x, 120, cw, 290, PANEL, SUB if held else ACC, 2, 10, "7 5" if held else None))
            b.append(t(x + 16, 158, head, 19, INK, "start", 700))
            for j, l in enumerate(body):
                b.append(t(x + 16, 196 + j * 26, l, 17, SUB))
            # change
            words = change.split(" ")
            lines, cur = [], ""
            for w_ in words:
                if len(cur) + len(w_) > 24:
                    lines.append(cur.strip()); cur = ""
                cur += w_ + " "
            lines.append(cur.strip())
            for j, l in enumerate(lines):
                b.append(t(x + 16, 320 + j * 26, l, 18, ACC if key else INK, "start", 700))
    else:
        y = 6
        for i, (tag, head, body, change, key) in enumerate(steps):
            held = tag == "not retained"
            h = 50 + 20 * len(body) + 46
            b.append(rc(8, y, W - 16, h, PANEL, SUB if held else ACC, 1.8, 8, "6 5" if held else None))
            b.append(t(20, y + 20, tag.upper(), 12, SUB if held else ACC, "start", 600, True))
            b.append(t(20, y + 42, head, 14, INK, "start", 700))
            for j, l in enumerate(body):
                b.append(t(20, y + 64 + j * 20, l, 13, SUB))
            ch_ = ["→ 1-day lapse floor", "→ superseded (popularity draw)", "→ per-move recall kept",
                   "→ both clocks scored"][i]
            b.append(t(20, y + h - 14, ch_, 13, ACC if key else INK, "start", 700))
            y += h + 8
        H = y
    return svg(W, H, b, "Attempts in order. Earlier 1,000-player simulator, not retained: per-move recall alone gave 6% pass and 92% relearning because stability fell to 0.01 days, fixed by a 1-day lapse floor; a re-implemented practice policy gave 37% pass with A1c and B1 closing 85–86% of the gap and reruns within 0.0003, superseded because it drew families by popularity; recall once per line gave 92% pass and no arm beat the defaults, within 0.003 of perfect. This run: A1 scored 0.7135 on exact time, far behind A1c, so every arm was also scored on calendar days.",
               "sfm-tall" if tall else "sfm-wide")


# ---------- chapter 9: limits -----------------------------------------------------------------
def limits_face(W, tall=False):
    rows = [("Model family", "FSRS-6", "FSRS-6", True),
            ("Unit it describes", "one move", "a whole line", False),
            ("Line pass chance", "R^M", "R", False),
            ("Weights", "21 per player", "one global set of 21", False),
            ("After a lapse", "stability ≥ 1 day", "no 1-day floor", False)]
    b = []
    if not tall:
        H = 430
        cx = [40, 360, 760]
        b.append(t(cx[1], 30, "HIDDEN MEMORY (SIMULATOR)", 15, SUB, "start", 700, True))
        b.append(t(cx[2], 30, "FITTED MODEL (EACH ARM)", 15, ACC, "start", 700, True))
        for i, (f, h, m, same) in enumerate(rows):
            y = 60 + i * 56
            b.append(ln(cx[0], y, 1160, y, LINE, 1))
            b.append(t(cx[0], y + 36, f, 18, SUB, "start", 600))
            col = ACC if same else ALERT
            b.append(t(cx[1], y + 36, h, 20, INK, "start", 700, f == "Line pass chance"))
            b.append(t(cx[2], y + 36, m, 20, INK, "start", 700, f == "Line pass chance"))
            b.append(t(1160, y + 36, "same" if same else "differs", 16, col, "end", 700, True))
        y = 60 + 5 * 56
        b.append(ln(cx[0], y, 1160, y, LINE, 1))
        b.append(rc(cx[0], y + 20, 1120, 66, "#0f1d22", ACC, 2, 10))
        b.append(t(cx[0] + 20, y + 50, "Same family as the fit: a best case for fitting, on synthetic players only.", 19, INK, "start", 700))
        b.append(t(cx[0] + 20, y + 74, "Next: make FSRS recall mean one move and derive the line's pass chance from it.", 17, ACC, "start", 600))
    else:
        y = 8
        b.append(t(14, y + 12, "HIDDEN", 12, SUB, "start", 700, True))
        b.append(t(W - 14, y + 12, "FITTED", 12, ACC, "end", 700, True))
        y += 26
        for f, h, m, same in rows:
            b.append(ln(10, y, W - 10, y, LINE, 1))
            b.append(t(14, y + 20, f, 13, SUB, "start", 600))
            b.append(t(W - 14, y + 20, "same" if same else "differs", 12, ACC if same else ALERT, "end", 700, True))
            b.append(t(14, y + 42, h, 13, INK, "start", 700))
            b.append(t(W - 14, y + 42, m, 13, INK, "end", 700))
            y += 54
        b.append(rc(10, y + 6, W - 20, 70, "#0f1d22", ACC, 1.8, 8))
        b.append(t(20, y + 30, "Same family: a best case,", 14, INK, "start", 700))
        b.append(t(20, y + 50, "synthetic players only.", 14, INK, "start", 700))
        b.append(t(20, y + 68, "Next: recall means one move.", 13, ACC, "start", 600))
        H = y + 84
    return svg(W, H, b, "Hidden memory against the fitted model. Same: FSRS-6 model family. Differs: the hidden memory describes one move and the fit a whole line; the hidden line pass chance is R^M and the fitted one R; each player has 21 own weights while each arm fits one global set of 21; after a lapse hidden stability stays at least 1 day, the fitted model has no 1-day floor. Same family as the fit makes this a best case for fitting, on synthetic players only. Next: FSRS recall means one move.",
               "sfm-tall" if tall else "sfm-wide")


def clock_mech_chapter():
    W = 900
    b, y = clock_mech(20, 24, 860, 17, False)
    return svg(W, y + 10, b, "A ruler of days 2 to 5 with midnight marks. Sessions on day 2.2 and 2.7 are 0.5 days apart on the exact clock and 0 days apart on calendar days; sessions on day 3.9 and 4.1 are 0.2 days apart exactly and 1 day apart on calendar days.")
