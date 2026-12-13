#!/usr/bin/env python3
"""Figures and worked numbers for the FSRS memory page (docs/topics/fsrs-memory/index.md).

Every curve and number comes from the repository's FSRS-6 functions in
ml/tempo_ml/fsrs/model.py, evaluated with two fixed weight vectors: the weights
the app loads (backend/fitted_global.csv) and the FSRS-6 defaults
(model.DEFAULT_PARAMETERS). Nothing is simulated or fitted. The worked review
sequence is checked against py-fsrs's own Scheduler when the package is
installed, with fuzzing off.

The script writes:
- inline SVG between <!-- gen:NAME --> and <!-- /gen:NAME --> markers in index.md
  (chapter figures and slide faces, dark palette of .docs-kit/tooling/figure_themes.py);
- figure-data.json beside this file, the numbers the page and its record state.

Run from the repository root with the app environment (numpy, pandas, fsrs):
    .build/app-env/bin/python docs/topics/fsrs-memory/fsrs_memory_figures.py
    .build/app-env/bin/python docs/topics/fsrs-memory/fsrs_memory_figures.py --check
--check compares with the files on disk and exits 1 on any difference.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "ml"))
sys.path.insert(0, str(ROOT / ".docs-kit" / "tooling"))

from tempo_ml.fsrs import model as M  # noqa: E402
from svg_figures import (ACCENT, ALERT, BLUE, DIM, INK, LINE, MONO, PANEL, SANS, SUB, VIOLET,  # noqa: E402
                         WARM, arrow, figure, slide_svg, svg_open)

PAGE = HERE / "index.md"
DATA = HERE / "figure-data.json"
WEIGHTS_CSV = ROOT / "backend" / "fitted_global.csv"
SCRIPT = "docs/topics/fsrs-memory/fsrs_memory_figures.py"
SOURCES = "ml/tempo_ml/fsrs/model.py with backend/fitted_global.csv and the FSRS-6 defaults"

GRADES = ("Again", "Hard", "Good", "Easy")
GRADE_COLOR = {1: ALERT, 2: WARM, 3: ACCENT, 4: VIOLET}
TARGET = 0.9  # py-fsrs Scheduler default desired_retention; the worked examples use it (MLEngine uses R*(M) per review since 2026-12-07)


# ---------------------------------------------------------------- numbers

def load_app_weights() -> np.ndarray:
    with open(WEIGHTS_CSV, encoding="utf-8-sig", newline="") as handle:
        row = next(csv.DictReader(handle))
    return np.array([float(row[f"w{i}"]) for i in range(21)])


def R(w, t, s) -> float:
    return float(M.forgetting_curve(w, np.asarray(float(t)), np.asarray(float(s))))


def interval_days(w, s, target=TARGET) -> int:
    """py-fsrs Scheduler._next_interval without fuzz: whole days, at least 1."""
    decay = -w[20]
    factor = 0.9 ** (1.0 / decay) - 1.0
    return max(int(round(s / factor * (target ** (1.0 / decay) - 1.0))), 1)


def fuzz_range(days: int) -> tuple[int, int]:
    """py-fsrs Scheduler._get_fuzzed_interval's range (FUZZ_RANGES), maximum_interval ignored."""
    ranges = ((2.5, 7.0, 0.15), (7.0, 20.0, 0.1), (20.0, math.inf, 0.05))
    delta = 1.0 + sum(f * max(min(float(days), end) - start, 0.0) for start, end, f in ranges)
    return max(2, round(days - delta)), round(days + delta)


def sequence(w, grades):
    """One line reviewed on each due date (fuzz off), with the app's whole-day clock."""
    a = np.asarray
    s = float(M.initial_stability(w, a(grades[0])))
    d = float(M.initial_difficulty(w, a(grades[0])))
    day = 0
    steps = [dict(day=0, grade=GRADES[grades[0] - 1], r_before=None, s=s, d=d, next=interval_days(w, s))]
    for g in grades[1:]:
        t = steps[-1]["next"]
        day += t
        r = R(w, t, s)
        s_new = float(M.next_stability(w, a(d), a(s), a(r), a(g))) if t >= 1 else \
            float(M.short_term_stability(w, a(s), a(g)))
        d = float(M.next_difficulty(w, a(d), a(g)))
        s = s_new
        steps.append(dict(day=day, grade=GRADES[g - 1], r_before=r, s=s, d=d, next=interval_days(w, s)))
    return steps


def py_fsrs_version() -> str:
    """The installed py-fsrs version, for the printed message only.

    It is kept out of figure-data.json so that a patch release of py-fsrs
    does not make the checked data stale; the record names the versions the
    check has passed with."""
    from importlib import metadata
    try:
        return metadata.version("fsrs")
    except metadata.PackageNotFoundError:
        return "not installed"


def check_with_py_fsrs(w, grades, steps) -> str:
    try:
        from datetime import datetime, timezone
        from fsrs import Card, Rating, Scheduler
        from fsrs import scheduler as py
    except ImportError:
        return "py-fsrs not installed: sequence not cross-checked"
    assert tuple(py.FUZZ_RANGES[i]["factor"] for i in range(3)) == (0.15, 0.1, 0.05)
    sched = Scheduler(parameters=tuple(w), learning_steps=(), relearning_steps=(), enable_fuzzing=False)
    now = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)
    card = Card(due=now)
    for g, step in zip(grades, steps):
        card, _ = sched.review_card(card, Rating(g), review_datetime=now)
        assert abs(card.stability - step["s"]) < 1e-9, (card.stability, step)
        assert abs(card.difficulty - step["d"]) < 1e-9, (card.difficulty, step)
        assert (card.due - now).days == step["next"], (card.due - now, step)
        now = card.due
    return "py-fsrs Scheduler agrees within 1e-9"


ROLES = [
    ("first stability", range(0, 4)), ("first difficulty", range(4, 6)), ("difficulty update", range(6, 8)),
    ("growth after a pass", range(8, 11)), ("after Again", range(11, 15)), ("Hard and Easy", range(15, 17)),
    ("same-day review", range(17, 20)), ("curve shape", range(20, 21)),
]


def compute() -> dict:
    W = load_app_weights()
    W0 = np.asarray(M.DEFAULT_PARAMETERS, dtype=float)
    a = np.asarray
    out: dict = {"weights": {"app": W.tolist(), "default": W0.tolist(),
                             "lower": M.LOWER_BOUNDS.tolist(), "upper": M.UPPER_BOUNDS.tolist()}}
    # forgetting curve
    out["curve"] = {
        "stabilities": [2, 10, 30],
        "ruler": {name: {str(k): R(w, k, 1.0) for k in (1, 2, 5, 10)} for name, w in (("app", W), ("default", W0))},
        "factor": {name: 0.9 ** (-1.0 / w[20]) - 1.0 for name, w in (("app", W), ("default", W0))},
    }
    # first review
    g = np.arange(1, 5)
    out["first"] = {name: {"S": M.initial_stability(w, g).tolist(), "D": M.initial_difficulty(w, g).tolist(),
                           "D_unclamped": M.initial_difficulty(w, g, clamp=False).tolist()}
                    for name, w in (("app", W), ("default", W0))}
    # growth after a review, S = 10, D = 5
    s0, d0 = 10.0, 5.0
    growth = {}
    for r in (0.95, 0.9, 0.8, 0.7, 0.5):
        growth[str(r)] = {GRADES[k - 1]: float(M.next_stability(W, a(d0), a(s0), a(r), a(k))) for k in (1, 2, 3, 4)}
    out["growth"] = {"S": s0, "D": d0, "new_S": growth,
                     "good_090_by_S": {str(s): float(M.next_stability(W, a(d0), a(float(s)), a(0.9), a(3))) / s
                                       for s in (2, 10, 50)}}
    # difficulty
    traj = {}
    for k in (1, 2, 3, 4):
        d, row = d0, [d0]
        for _ in range(6):
            d = float(M.next_difficulty(W, a(d), a(k)))
            row.append(d)
        traj[GRADES[k - 1]] = row
    out["difficulty"] = {"trajectory_from_5": traj,
                         "good_growth_by_D": {str(D): float(M.next_stability(W, a(float(D)), a(s0), a(0.9), a(3))) / s0
                                              for D in range(1, 11)}}
    # the worked sequence
    grades = [3, 3, 3, 1, 3, 3]
    steps = sequence(W, grades)
    out["sequence"] = {"grades": grades, "steps": steps, "check": check_with_py_fsrs(W, grades, steps)}
    # review date after the second review of the sequence
    s_rd = steps[1]["s"]
    due = steps[1]["next"]
    lo, hi = fuzz_range(due)
    out["review_date"] = {"S": s_rd, "due": due, "fuzz": [lo, hi], "R_lo": R(W, lo, s_rd), "R_hi": R(W, hi, s_rd),
                          "R_due": R(W, due, s_rd), "R_20": R(W, 20, s_rd)}
    # whole versus fractional days after a Good first review
    s_e = steps[0]["s"]
    out["elapsed"] = {"S": s_e,
                      "fractional": {str(t): R(W, t, s_e) for t in (0.5, 0.99, 1.5, 2, 3)},
                      "whole": {str(t): R(W, math.floor(t), s_e) for t in (0.5, 0.99, 1.5, 2, 3)},
                      "short_term_new_S": {GRADES[k - 1]: float(M.short_term_stability(W, a(s_e), a(k)))
                                           for k in (1, 2, 3, 4)}}
    # weights within bounds
    span = M.UPPER_BOUNDS - M.LOWER_BOUNDS
    out["weight_position"] = {"app": ((W - M.LOWER_BOUNDS) / span).tolist(),
                              "default": ((W0 - M.LOWER_BOUNDS) / span).tolist()}
    return out


# ---------------------------------------------------------------- drawing helpers

def f2(x):
    return f"{x:.2f}"


def pct(x, digits=0):
    return f"{100 * x:.{digits}f}%"


# Text styling lives in one <style> per drawing (classes scoped by the svg's fm-s class and prefixed
# with f, clear of the site's code-highlighting classes), so each
# label carries only its position, size and short class names. Colours stay literal hex values.
FILL = {INK: "", SUB: "fs", DIM: "fd", ACCENT: "fa", WARM: "fw", VIOLET: "fv", BLUE: "fu", ALERT: "fr"}
STYLE = ("<style>.fm-s text{font-family:'IBM Plex Sans',system-ui,sans-serif;fill:%s}"
         ".fm-s .fmo{font-family:'IBM Plex Mono',ui-monospace,monospace}.fm-s .fb{font-weight:bold}"
         ".fm-s .fg{stroke:%s;stroke-width:1}.fm-s .fh{stroke:%s;stroke-width:1.4}.fm-s .fe{text-anchor:end}.fm-s .fc{text-anchor:middle}.fm-s .fk{letter-spacing:.12em}"
         + "".join(".fm-s .%s{fill:%s}" % (k, c) for c, k in FILL.items() if k) + "</style>") % (INK, LINE, SUB)


def T(x, y, s, size=16, fill=INK, anchor="start", weight=400, family=SANS, extra=""):
    cls = [FILL[fill]] if FILL[fill] else []
    cls += {"end": ["fe"], "middle": ["fc"]}.get(anchor, [])
    if weight >= 600:
        cls.append("fb")
    if family == MONO:
        cls.append("fmo")
    if "letter-spacing" in extra:
        cls.append("fk")
    c = f' class="{" ".join(cls)}"' if cls else ""
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size:g}"{c}>{html.escape(s)}</text>'


LINE_CLASS = {(LINE, 1): "fg", (SUB, 1.4): "fh", (LINE, 1.2): "fg"}


def ln(x1, y1, x2, y2, color=LINE, width=1.4, dash=None, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    cls = LINE_CLASS.get((color, width))
    paint = f' class="{cls}"' if cls else f' stroke="{color}" stroke-width="{width:g}"'
    return f'<path d="M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}"{paint}{d}/>'


def poly(points, color, width=3, dash=None, opacity=1.0):
    d, last = [], None
    for x, y in points:
        pt = f"{x:.0f} {y:.0f}"
        if pt != last:
            d.append(pt)
        last = pt
    da = f' stroke-dasharray="{dash}"' if dash else ""
    op = f' stroke-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="M{"L".join(d)}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linejoin="round"{da}{op}/>'


def dot(x, y, r, fill, stroke=None, width=2):
    s = f' stroke="{stroke}" stroke-width="{width:g}"' if stroke else ""
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:g}" fill="{fill}"{s}/>'


def box(x, y, w, h, fill, opacity=1.0, stroke=None, rx=0):
    s = f' stroke="{stroke}"' if stroke else ""
    o = f' fill-opacity="{opacity:g}"' if opacity < 1 else ""
    r = f' rx="{rx:g}"' if rx else ""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}"{r} fill="{fill}"{o}{s}/>'


def spread(ys, gap):
    """Label positions near `ys` (any order) with at least `gap` between neighbours."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = list(ys)
    for a, b in zip(order, order[1:]):
        if out[b] - out[a] < gap:
            out[b] = out[a] + gap
    shift = (sum(out) - sum(ys)) / len(ys)
    return [v - shift for v in out]


class Axes:
    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr = x0, y0, w, h, xr, yr

    def X(self, v):
        return self.x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, v):
        return self.y0 + self.h - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def frame(self, xticks, yticks, fx=str, fy=str, size=15, xlabel=None, ylabel=None, grid=True, base=True):
        out = []
        for v in yticks:
            y = self.Y(v)
            if grid:
                out.append(ln(self.x0, y, self.x0 + self.w, y, LINE, 1))
            out.append(T(self.x0 - 10, y + size * .35, fy(v), size, DIM, "end", family=MONO))
        if base:
            out.append(ln(self.x0, self.y0 + self.h, self.x0 + self.w, self.y0 + self.h, SUB, 1.4))
        for v in xticks:
            x = self.X(v)
            out.append(ln(x, self.y0 + self.h, x, self.y0 + self.h + 6, SUB, 1.4))
            out.append(T(x, self.y0 + self.h + 8 + size, fx(v), size, DIM, "middle", family=MONO))
        if xlabel:
            out.append(T(self.x0 + self.w, self.y0 + self.h + 2 * size + 18, xlabel, size, SUB, "end"))
        if ylabel:
            out.append(T(self.x0, self.y0 - 14, ylabel, size, SUB, "start"))
        return out

    def curve(self, f, lo, hi, n=90):
        return [(self.X(lo + (hi - lo) * i / n), self.Y(f(lo + (hi - lo) * i / n))) for i in range(n + 1)]


def close(parts):
    opening = parts[0].replace('class="network-figure"', 'class="network-figure fm-s"', 1)
    return "\n".join([opening] + parts[1:3] + [STYLE] + parts[3:] + ["</svg>"])


def chart(fid, number, width, height, title, desc, parts, caption):
    svg = close(svg_open(width, height, title, desc) + parts)
    svg = svg.replace('class="network-figure fm-s"', 'class="network-figure fm-s fm-chart"', 1)
    return figure(fid, number, svg, caption)


def face(wide, tall):
    """A face figure: a wide drawing and a stacked one for narrow faces (CSS picks one)."""
    w = slide_svg(close(wide[0])).replace('class="network-figure fm-s"', 'class="fm-s fm-wide"', 1)
    t = slide_svg(close(tall[0])).replace('class="network-figure fm-s"', 'class="fm-s fm-tall"', 1)
    return f'<figure class="fm-face">\n{w}\n{t}\n</figure>'


def head(width, height, title, desc):
    return svg_open(width, height, title, desc)


# ---------------------------------------------------------------- 1. forgetting curve

CURVE_COLORS = {2: SUB, 10: ACCENT, 30: BLUE}


def curve_plot(ax, W, size, width=3.2, labels=True, label_size=None, end_labels=False, unit="days"):
    out = []
    label_size = label_size or size
    out.append(ln(ax.x0, ax.Y(0.9), ax.x0 + ax.w, ax.Y(0.9), INK, 1.6, "7 6"))
    for s in (2, 10, 30):
        c = CURVE_COLORS[s]
        out.append(poly(ax.curve(lambda t: R(W, t, s), 0, ax.xr[1]), c, width))
    for s in (2, 10, 30):
        c = CURVE_COLORS[s]
        x, y = ax.X(s), ax.Y(0.9)
        out.append(ln(x, y, x, ax.y0 + ax.h, c, 1.4, "3 5"))
        out.append(dot(x, y, 6.5, c, INK, 2))
        if labels and not end_labels:
            out.append(T(x + 10, y - 14, f"S = {s} days", label_size, c, "start", 600))
        if labels and end_labels:
            ye = ax.Y(R(W, ax.xr[1], s))
            out.append(T(ax.x0 + ax.w + 10, ye + label_size * .35, f"S = {s} {unit}", label_size, c, "start", 600))
    return out


def fig_curve(d, W):
    width, height = 960, 430
    ax = Axes(90, 46, 720, 300, (0, 60), (0.5, 1.0))
    p = ax.frame(range(0, 61, 10), [0.5, 0.6, 0.7, 0.8, 0.9, 1.0], fx=str, fy=lambda v: pct(v), size=15,
                 xlabel="days since the review", ylabel="predicted recall")
    p += curve_plot(ax, W, 16, end_labels=True)
    p.append(T(ax.x0 + ax.w, ax.Y(0.9) - 10, "90% target", 15, INK, "end", 600))
    return chart("fig-curve", 1, width, height, "Forgetting curves for three stabilities",
                 "Predicted recall falls from 100% after a review. Curves for stability 2, 10 and 30 days each cross 90% at a number of days equal to their stability.",
                 p, "Predicted recall after a review for lines with stability 2, 10 and 30 days. Each curve crosses "
                    f"the dashed 90% line exactly S days after the review. Weights the app loads (w20 = {W[20]:g}), "
                    "with which R is the recall of one move.")


def fig_shape(d, W, W0):
    width, height = 960, 380
    ax = Axes(90, 40, 600, 270, (0, 10), (0.6, 1.0))
    p = ax.frame(range(0, 11), [0.6, 0.7, 0.8, 0.9, 1.0], fx=lambda v: f"{v}S" if v else "0",
                 fy=lambda v: pct(v), size=15, xlabel="days since the review, in units of stability S",
                 ylabel="predicted recall")
    p.append(ln(ax.x0, ax.Y(0.9), ax.x0 + ax.w, ax.Y(0.9), INK, 1.4, "7 6"))
    p.append(poly(ax.curve(lambda t: R(W0, t, 1), 0, 10), SUB, 3, "9 6"))
    p.append(poly(ax.curve(lambda t: R(W, t, 1), 0, 10), ACCENT, 3.2))
    ra, rd = d["curve"]["ruler"]["app"]["10"], d["curve"]["ruler"]["default"]["10"]
    x = ax.X(10)
    p.append(dot(x, ax.Y(ra), 6, ACCENT, INK, 2))
    p.append(dot(x, ax.Y(rd), 6, SUB, INK, 2))
    p.append(T(x + 16, ax.Y(ra) - 20, "weights the app loads", 15, ACCENT, "start", 600))
    p.append(T(x + 16, ax.Y(ra) + 2, f"w20 = {W[20]:g}: {pct(ra)} at 10S", 15, ACCENT, "start", 400, MONO))
    p.append(T(x + 16, ax.Y(rd) + 22, "FSRS-6 defaults", 15, SUB, "start", 600))
    p.append(T(x + 16, ax.Y(rd) + 44, f"w20 = 0.1542: {pct(rd)} at 10S", 15, SUB, "start", 400, MONO))
    return chart("fig-shape", 2, width, height, "Curve shape set by the decay weight",
                 "Recall against time measured in units of stability, for the default decay weight and the weights the app loads. "
                 f"Both pass 90% at one stability; at ten stabilities the default curve is at {pct(rd)} and the app's at {pct(ra)}.",
                 p, "The curves of Figure 1 with time counted in stabilities: they become one curve, whose shape is set "
                    "by the decay w20 alone. Grey dashed: FSRS-6 default, w20 = 0.1542. Teal: the app's weights, "
                    f"w20 = {W[20]:g}, which forget a little more slowly after the 90% point.")


def face_curve(d, W):
    ruler = d["curve"]["ruler"]["app"]
    rows = [("after S days", "1", True), ("after 2S", "2", False), ("after 5S", "5", False), ("after 10S", "10", False)]
    # wide
    p = head(1200, 520, "Forgetting curves", "Recall curves for stability 2, 10 and 30 days each cross 90% after S days; after 2S recall is 85%, after 5S 78% and after 10S 72%.")
    ax = Axes(100, 40, 580, 390, (0, 60), (0.5, 1.0))
    p += ax.frame(range(0, 61, 10), [0.5, 0.7, 0.9], fy=lambda v: pct(v), size=19, xlabel="days since the review")
    p += curve_plot(ax, W, 20, 4, label_size=20, end_labels=True)
    x0 = 860
    p.append(T(x0, 66, "SAME SHAPE AT EVERY S", 18, DIM, "start", 600, MONO, ' letter-spacing="2"'))
    for i, (label, k, key) in enumerate(rows):
        y = 150 + i * 96
        p.append(ln(x0, y - 62, 1170, y - 62, LINE, 1))
        p.append(T(x0, y, label, 22, SUB if not key else INK, "start", 600 if key else 400))
        p.append(T(1170, y, pct(ruler[k]), 46, ACCENT if key else INK, "end", 600))
    p.append(T(x0, 478, "predicted recall, app weights", 18, DIM, "start"))
    wide = (p,)
    # tall
    q = head(360, 560, "Forgetting curves", "Recall curves for stability 2, 10 and 30 days each cross 90% after S days.")
    ax = Axes(62, 30, 210, 250, (0, 60), (0.5, 1.0))
    q += ax.frame([0, 20, 40, 60], [0.5, 0.7, 0.9], fy=lambda v: pct(v), size=15, xlabel="days since the review")
    q += curve_plot(ax, W, 15, 3, label_size=15, end_labels=True, unit="d")
    for i, (label, k, key) in enumerate(rows):
        y = 380 + i * 46
        q.append(ln(14, y - 30, 346, y - 30, LINE, 1))
        q.append(T(14, y, label, 17, INK if key else SUB, "start", 600 if key else 400))
        q.append(T(346, y, pct(ruler[k]), 26, ACCENT if key else INK, "end", 600))
    tall = (q,)
    return face(wide, tall)


# ---------------------------------------------------------------- 2. first review

def first_panels(d, x0, y0, w, h, size, big, which=("app",), gap=60):
    """Left: starting stability bars; right: starting difficulty dots."""
    out = []
    lw = w * 0.52
    rw = w - lw - gap
    rows = h / 4
    label_w = size * 4.2
    axS = Axes(x0 + label_w, y0, lw - label_w, h, (0, 18), (0, 1))
    axD = Axes(x0 + lw + gap, y0, rw, h, (1, 10), (0, 1))
    out.append(T(x0, y0 - 18, "starting stability, days", size, SUB))
    out.append(T(axD.x0, y0 - 18, "starting difficulty, 1 to 10", size, SUB))
    for v in (1, 4, 7, 10):
        out.append(ln(axD.X(v), y0, axD.X(v), y0 + h, LINE, 1))
        out.append(T(axD.X(v), y0 + h + size + 6, str(v), size, DIM, "middle", family=MONO))
    for k in range(4):
        cy = y0 + rows * (k + 0.5)
        c = GRADE_COLOR[k + 1]
        out.append(T(x0, cy + size * .35, GRADES[k], size + 1, c, "start", 600))
        n = len(which)
        bh = min(rows * 0.56 / n, big * 1.1)
        for j, name in enumerate(which):
            s = d["first"][name]["S"][k]
            by = cy - n * bh / 2 + j * bh
            fill = c if name == "app" else SUB
            op = 1.0 if name == "app" else 0.55
            out.append(box(axS.x0, by + 2, max(axS.X(s) - axS.x0, 2), bh - 4, fill, op, rx=3))
            out.append(T(axS.X(s) + 8, by + bh / 2 + big * .35, f2(s), big if name == "app" else size,
                         INK if name == "app" else SUB, "start", 600 if name == "app" else 400, MONO))
        for j, name in enumerate(which):
            dv = d["first"][name]["D"][k]
            yy = cy + (j - (n - 1) / 2) * (bh)
            out.append(ln(axD.x0, yy, axD.x0 + axD.w, yy, LINE, 1, "2 5"))
            if name == "app":
                out.append(dot(axD.X(dv), yy, big * .42, c, INK, 2))
                out.append(T(axD.X(dv) + (big * .7 if dv < 7.5 else -big * .7), yy + big * .35, f2(dv), big, INK,
                             "start" if dv < 7.5 else "end", 600, MONO))
            else:
                out.append(dot(axD.X(dv), yy, size * .38, "none", SUB, 2))
                out.append(T(axD.X(dv) + (size * .8 if dv < 7.5 else -size * .8), yy + size * .35, f2(dv), size, SUB,
                             "start" if dv < 7.5 else "end", 400, MONO))
    return out


def fig_first(d):
    p = first_panels(d, 30, 60, 900, 290, 15, 16, which=("default", "app"))
    p.append(box(30, 395, 22, 12, SUB, 0.55, rx=2))
    p.append(T(60, 406, "FSRS-6 defaults", 15, SUB))
    p.append(box(220, 395, 22, 12, INK, rx=2))
    p.append(T(250, 406, "weights the app loads (bars coloured by grade)", 15, INK))
    return chart("fig-first", 3, 960, 420, "Starting stability and difficulty by first grade",
                 "Bars show the starting stability for Again, Hard, Good and Easy; dots show the starting difficulty. "
                 "A better first grade gives a longer stability. With the app's weights every starting difficulty lies "
                 "between 1 and 1.35, and Good and Easy both start at the minimum, 1.",
                 p, "What the first grade sets. Left: starting stability, the weights w0 to w3. Right: starting "
                    "difficulty, from w4 and w5. In each row the upper bar or hollow dot is the FSRS-6 default and the "
                    "lower one the app's weights. With the app's weights Good gives 1.00 and Easy's would fall below 1 "
                    "and is raised to 1, the minimum.")


def face_first(d):
    fa = d["first"]["app"]
    p = head(1200, 520, "First review", f"Starting stability {', '.join(f2(v) for v in fa['S'][:3])} and {f2(fa['S'][3])} days "
             f"and starting difficulty {', '.join(f2(v) for v in fa['D'][:3])} and {f2(fa['D'][3])} for Again, Hard, Good and Easy.")
    p += first_panels(d, 40, 70, 1120, 400, 21, 26)
    q = head(360, 640, "First review", "Starting stability and difficulty for each first grade.")
    q += first_panels_tall(d)
    return face((p,), (q,))


def first_panels_tall(d):
    out = []
    out.append(T(14, 24, "starting stability, days", 16, SUB))
    axS = Axes(92, 40, 200, 240, (0, 18), (0, 1))
    for k in range(4):
        cy = 40 + 60 * (k + 0.5)
        c = GRADE_COLOR[k + 1]
        s = d["first"]["app"]["S"][k]
        out.append(T(14, cy + 6, GRADES[k], 17, c, "start", 600))
        out.append(box(axS.x0, cy - 13, max(axS.X(s) - axS.x0, 2), 26, c, rx=3))
        out.append(T(axS.X(s) + 6, cy + 7, f2(s), 18, INK, "start", 600, MONO))
    out.append(T(14, 340, "starting difficulty, 1 to 10", 16, SUB))
    axD = Axes(92, 356, 240, 240, (1, 10), (0, 1))
    for v in (1, 4, 7, 10):
        out.append(ln(axD.X(v), 356, axD.X(v), 596, LINE, 1))
        out.append(T(axD.X(v), 618, str(v), 15, DIM, "middle", family=MONO))
    for k in range(4):
        cy = 356 + 60 * (k + 0.5)
        c = GRADE_COLOR[k + 1]
        dv = d["first"]["app"]["D"][k]
        out.append(T(14, cy + 6, GRADES[k], 17, c, "start", 600))
        out.append(dot(axD.X(dv), cy, 10, c, INK, 2))
        right = dv < 6.5
        out.append(T(axD.X(dv) + (18 if right else -18), cy + 6, f2(dv), 18, INK, "start" if right else "end", 600, MONO))
    return out


# ---------------------------------------------------------------- 3. growth

def growth_plot(ax, W, d, size, width, marks=(0.9,), label=True, big=None):
    big = big or size
    out = []
    s0, d0 = d["growth"]["S"], d["growth"]["D"]
    a = np.asarray
    for r in marks:
        out.append(ln(ax.X(r), ax.y0, ax.X(r), ax.y0 + ax.h, INK if r == 0.9 else SUB, 1.3, "6 6"))
        out.append(T(ax.X(r) + (-8 if r == 0.9 else 8), ax.y0 + size, "on time" if r == 0.9 else "late", size, SUB,
                     "end" if r == 0.9 else "start"))
    for k in (2, 3, 4):
        f = lambda r, k=k: float(M.next_stability(W, a(d0), a(s0), a(r), a(k))) / s0
        out.append(poly(ax.curve(f, 1.0, 0.5), GRADE_COLOR[k], width))
        if label:
            v = f(0.5)
            out.append(T(ax.X(0.5) + 10, ax.Y(v) + size * .35, GRADES[k - 1], size, GRADE_COLOR[k], "start", 600))
    for r in marks:
        vs = [d["growth"]["new_S"][str(r)][GRADES[k - 1]] / s0 for k in (2, 3, 4)]
        ly = spread([ax.Y(v) + big + 4 for v in vs], big + 2)   # "late" labels below their markers, kept apart
        for k, v, yb in zip((2, 3, 4), vs, ly):
            x, y = ax.X(r), ax.Y(v)
            if r == 0.9:   # curves are close here: labels stacked in the empty corner, in curve order
                yl = ax.Y({2: 15, 3: 25, 4: 35}[k])   # between the grid lines at 10, 20, 30 and 40
                out.append(T(x - 8, yl + big * .35, f"{GRADES[k - 1]} ×{f2(v)}", big, GRADE_COLOR[k], "end", 600, MONO))
            else:          # curves apart: label just below and right of the marker
                out.append(T(x + 10, yb, f"×{f2(v)}", big, GRADE_COLOR[k], "start", 600, MONO))
            out.append(dot(x, y, 6, GRADE_COLOR[k], INK, 2))
    return out


def factors(d, r):
    """Hard, Good and Easy growth factors at recall `r` for the growth example, as prose."""
    v = [f2(d["growth"]["new_S"][r][g] / d["growth"]["S"]) for g in GRADES[1:]]
    return f"{v[0]}, {v[1]} and {v[2]}"


def fig_growth(d, W):
    p = []
    ax = Axes(90, 50, 520, 290, (1.0, 0.5), (0, 50))
    p += ax.frame([1.0, 0.9, 0.8, 0.7, 0.6, 0.5], [0, 10, 20, 30, 40, 50], fx=lambda v: pct(v), fy=lambda v: f"×{v}",
                  size=15, xlabel="recall at the review (later review →)", ylabel="new stability ÷ old stability")
    p += growth_plot(ax, W, d, 15, 3, marks=(0.9, 0.7))
    ax2 = Axes(760, 50, 170, 290, (1.0, 0.5), (0, 10))
    p += ax2.frame([1.0, 0.75, 0.5], [0, 5, 10], fx=lambda v: pct(v), fy=lambda v: f"{v} d", size=15,
                   ylabel="Again: new stability")
    a = np.asarray
    p.append(poly(ax2.curve(lambda r: float(M.next_stability(W, a(5.0), a(10.0), a(r), a(1))), 1.0, 0.5), ALERT, 3))
    for r in (0.9, 0.5):
        v = d["growth"]["new_S"][str(r)]["Again"]
        p.append(dot(ax2.X(r), ax2.Y(v), 6, ALERT, INK, 2))
        p.append(T(ax2.X(r) + (10 if r > 0.6 else -10), ax2.Y(v) + (24 if r > 0.6 else -12), f"{f2(v)} d", 15, INK,
                   "start" if r > 0.6 else "end", 600, MONO))
    return chart("fig-growth", 4, 960, 420, "Stability growth after a review",
                 "Left: new stability divided by old stability against the recall at the review, for Hard, Good and Easy. "
                 f"At 90% the factors are {factors(d, '0.9')}; at 70% they are {factors(d, '0.7')}. Right: after Again the "
                 f"new stability is {f2(d['growth']['new_S']['0.9']['Again'])} days at 90% recall and "
                 f"{f2(d['growth']['new_S']['0.5']['Again'])} days at 50%.",
                 p, "One line with stability 10 days and difficulty 5, app weights. Left: how many times longer its "
                    "stability becomes after Hard, Good or Easy, by the recall at the moment of the review; marked at "
                    "90% (on time) and 70% (late). Right: its new stability after Again, in days.")


def face_growth(d, W):
    g9 = [f2(d["growth"]["new_S"]["0.9"][g] / 10) for g in GRADES[1:]]
    again = f2(d["growth"]["new_S"]["0.9"]["Again"])
    p = head(1200, 520, "Growth after a review", f"Growth factors at 90% recall: Hard {g9[0]}, Good {g9[1]}, Easy {g9[2]}; "
             f"at 70%: {factors(d, '0.7')}. Again turns 10 days into {again} days.")
    ax = Axes(110, 40, 640, 390, (1.0, 0.5), (0, 50))
    p += ax.frame([1.0, 0.9, 0.8, 0.7, 0.6, 0.5], [0, 10, 20, 30, 40, 50], fx=lambda v: pct(v), fy=lambda v: f"×{v}",
                  size=19, xlabel="recall at the review")
    p += growth_plot(ax, W, d, 21, 4.2, marks=(0.9, 0.7), big=21)
    x0 = 860
    p.append(T(x0, 66, "AFTER AGAIN", 18, DIM, "start", 600, MONO, ' letter-spacing="2"'))
    p.append(T(x0, 150, "10 d", 54, SUB, "start", 600))
    p.append(arrow(x0 + 10, 186, x0 + 10, 250, ALERT, 3, None, 14))
    p.append(T(x0, 316, f"{f2(d['growth']['new_S']['0.9']['Again'])} d", 54, ALERT, "start", 600))
    p.append(T(x0, 362, "stability after an Again", 20, SUB))
    p.append(T(x0, 390, "at 90% recall", 20, SUB))
    p.append(T(x0, 470, "S = 10 d, D = 5, app weights", 18, DIM))
    q = head(360, 600, "Growth after a review", f"Growth factors for Hard, Good and Easy against recall at the review; Again turns 10 days into {again} days.")
    ax = Axes(60, 30, 230, 300, (1.0, 0.5), (0, 50))
    q += ax.frame([1.0, 0.7, 0.5], [0, 10, 20, 30, 40, 50], fx=lambda v: pct(v), fy=lambda v: f"×{v}", size=15,
                  xlabel="recall at the review")
    q += growth_plot(ax, W, d, 15, 3, marks=(0.9,), big=15)
    q.append(ln(14, 420, 346, 420, LINE, 1))
    q.append(T(14, 452, "AFTER AGAIN", 15, DIM, "start", 600, MONO, ' letter-spacing="2"'))
    q.append(T(14, 510, "10 d", 36, SUB, "start", 600))
    q.append(arrow(110, 498, 180, 498, ALERT, 3, None, 12))
    q.append(T(196, 510, f"{f2(d['growth']['new_S']['0.9']['Again'])} d", 36, ALERT, "start", 600))
    q.append(T(14, 552, "at 90% recall, S = 10 d, D = 5", 15, SUB))
    return face((p,), (q,))


# ---------------------------------------------------------------- 4. difficulty

def diff_panels(d, x0, y0, w, h, size, width, big, gap=80):
    out = []
    lw = (w - gap) * 0.5
    axT = Axes(x0 + 40, y0, lw - 120, h, (0, 6), (1, 10))
    out += axT.frame(range(0, 7), [1, 4, 7, 10], size=size, xlabel="reviews with the same grade",
                     ylabel="difficulty D")
    for k in (1, 2, 3, 4):
        row = d["difficulty"]["trajectory_from_5"][GRADES[k - 1]]
        pts = [(axT.X(i), axT.Y(v)) for i, v in enumerate(row)]
        out.append(poly(pts, GRADE_COLOR[k], width))
        for x, y in pts:
            out.append(dot(x, y, 4, GRADE_COLOR[k]))
        out.append(T(axT.X(6) + 12, axT.Y(row[-1]) + big * .35 + (8 if k == 2 else (-6 if k == 1 else 0)),
                     GRADES[k - 1], big, GRADE_COLOR[k], "start", 600))
    one = d["difficulty"]["trajectory_from_5"]["Again"][1]
    out.append(T(axT.X(1) - 10, axT.Y(one) + big * .35, f2(one), big, GRADE_COLOR[1], "end", 600, MONO))
    bx0 = x0 + lw + gap
    axB = Axes(bx0 + 50, y0, w - lw - gap - 60, h, (0.5, 10.5), (0, 5.6))
    out += axB.frame(range(1, 11), [0, 1, 2, 3, 4, 5], fy=lambda v: f"×{v}", size=size, xlabel="difficulty D",
                     ylabel="Good at 90%: growth factor")
    bw = axB.w / 10 * 0.62
    for D in range(1, 11):
        v = d["difficulty"]["good_growth_by_D"][str(D)]
        key = D in (1, 5, 9)
        out.append(box(axB.X(D) - bw / 2, axB.Y(v), bw, axB.Y(0) - axB.Y(v), ACCENT, 1.0 if key else 0.45, rx=2))
        if key:
            out.append(T(axB.X(D), axB.Y(v) - 10, f"×{f2(v)}", big, INK, "middle", 600, MONO))
    return out


def fig_difficulty(d):
    gD = d["difficulty"]["good_growth_by_D"]
    p = diff_panels(d, 40, 50, 880, 290, 15, 3, 15)
    return chart("fig-difficulty", 5, 960, 420, "Difficulty under repeated grades and its effect on growth",
                 "Left: difficulty starting at 5 under six reviews of the same grade; Again climbs toward 10, Hard climbs more slowly, Good stays near 5 and Easy falls to 1. "
                 f"Right: the Good growth factor at 90% recall falls from {f2(gD['1'])} at difficulty 1 to {f2(gD['10'])} at difficulty 10.",
                 p, "Left: a line starting at difficulty 5, given the same grade six times, app weights. Right: how "
                    "many times longer an on-time Good review (90% recall, S = 10 days) makes stability, at each "
                    "difficulty. The bars fall in equal steps because the growth contains the factor 11 − D.")


def face_difficulty(d):
    gD = d["difficulty"]["good_growth_by_D"]
    one = f2(d["difficulty"]["trajectory_from_5"]["Again"][1])
    p = head(1200, 520, "Difficulty", f"Again lifts difficulty from 5 to {one} and on toward 10; Easy drops it to 1. "
             f"A Good review at 90% recall grows stability ×{f2(gD['1'])} at difficulty 1, ×{f2(gD['5'])} at 5 and ×{f2(gD['9'])} at 9.")
    p += diff_panels(d, 30, 40, 1140, 400, 19, 4.2, 21, gap=90)
    q = head(360, 760, "Difficulty", "Difficulty under repeated grades and the growth factor of an on-time Good review by difficulty.")
    axT = Axes(46, 34, 220, 260, (0, 6), (1, 10))
    q += axT.frame([0, 2, 4, 6], [1, 4, 7, 10], size=15, xlabel="reviews, same grade", ylabel="difficulty D")
    for k in (1, 2, 3, 4):
        row = d["difficulty"]["trajectory_from_5"][GRADES[k - 1]]
        q.append(poly([(axT.X(i), axT.Y(v)) for i, v in enumerate(row)], GRADE_COLOR[k], 3))
        q.append(T(axT.X(6) + 8, axT.Y(row[-1]) + 5 + (10 if k == 2 else (-6 if k == 1 else 0)), GRADES[k - 1], 15,
                   GRADE_COLOR[k], "start", 600))
    axB = Axes(46, 420, 290, 250, (0.5, 10.5), (0, 5.6))
    q += axB.frame([1, 3, 5, 7, 9], [0, 1, 2, 3, 4, 5], fy=lambda v: f"×{v}", size=15, xlabel="difficulty D",
                   ylabel="Good at 90%: growth factor")
    for D in range(1, 11):
        v = d["difficulty"]["good_growth_by_D"][str(D)]
        key = D in (1, 5, 9)
        q.append(box(axB.X(D) - 9, axB.Y(v), 18, axB.Y(0) - axB.Y(v), ACCENT, 1.0 if key else 0.45, rx=2))
        if key:
            q.append(T(axB.X(D), axB.Y(v) - 8, f"×{f2(v)}", 15, INK, "middle", 600, MONO))
    return face((p,), (q,))


# ---------------------------------------------------------------- 5. review date

def date_plot(ax, d, W, size, width, big, notes=True, hi_drop=2.2):
    rd = d["review_date"]
    s, due, (lo, hi) = rd["S"], rd["due"], rd["fuzz"]
    out = [box(ax.X(lo), ax.y0, ax.X(hi) - ax.X(lo), ax.h, VIOLET, 0.13)]
    out.append(ln(ax.x0, ax.Y(0.9), ax.x0 + ax.w, ax.Y(0.9), INK, 1.5, "7 6"))
    out.append(poly(ax.curve(lambda t: R(W, t, s), 0, ax.xr[1]), ACCENT, width))
    out.append(ln(ax.X(s), ax.Y(0.9), ax.X(s), ax.y0 + ax.h, ACCENT, 1.4, "3 5"))
    out.append(dot(ax.X(s), ax.Y(0.9), 7, ACCENT, INK, 2))
    out.append(ln(ax.X(due), ax.y0, ax.X(due), ax.y0 + ax.h, WARM, 2.6))
    for t, r in ((lo, rd["R_lo"]), (hi, rd["R_hi"])):
        out.append(dot(ax.X(t), ax.Y(r), 5, VIOLET, INK, 1.5))
        out.append(T(ax.X(t) + (-10 if t == lo else 12), ax.Y(r) + big * (1.2 if t == lo else hi_drop), pct(r, 1), big, VIOLET,
                     "end" if t == lo else "start", 600, MONO))
    if notes:
        out.append(T(ax.X(s) + 10, ax.Y(0.9) - 12, f"S = {f2(s)} days", big, ACCENT, "start", 600))
        out.append(T(ax.X(due) - 8, ax.y0 + 22, f"due: day {due}", big, WARM, "end", 600))
        out.append(T(ax.X((lo + hi) / 2), ax.y0 + ax.h - 12, f"fuzz: days {lo} to {hi}", size, VIOLET, "middle", 600))
    return out


def fig_date(d, W):
    ax = Axes(90, 46, 820, 290, (0, 20), (0.84, 1.0))
    p = ax.frame(range(0, 21, 2), [0.84, 0.88, 0.92, 0.96, 1.0], fy=lambda v: pct(v), size=15,
                 xlabel="days since the review", ylabel="predicted recall")
    p += date_plot(ax, d, W, 15, 3.2, 15)
    p.append(T(ax.x0 + ax.w, ax.Y(0.9) - 10, "90% target", 15, INK, "end", 600))
    rd = d["review_date"]
    s, due, (lo, hi) = f2(rd["S"]), rd["due"], rd["fuzz"]
    return chart("fig-date", 6, 960, 410, "From the forgetting curve to a due date",
                 f"A line with stability {s} days crosses 90% recall at {s} days; the scheduler rounds that to {due} whole days. "
                 f"With fuzzing the due day is drawn from days {lo} to {hi}, where recall is {pct(rd['R_lo'], 1)} and {pct(rd['R_hi'], 1)}.",
                 p, f"The example line after its second review: stability {s} days, app weights, so R is the recall "
                    f"of one move. Recall reaches the 90% target at day {s}. The scheduler rounds this to day {due}, "
                    f"then, as in the app, picks the due day at random from the shaded days {lo} to {hi}.")


def face_date(d, W):
    rd = d["review_date"]
    s, due, (lo, hi) = f2(rd["S"]), rd["due"], rd["fuzz"]
    p = head(1200, 520, "Review date", f"Recall reaches 90% at {s} days; the scheduler rounds to day {due} and fuzzing draws a due day "
             f"from {lo} to {hi}, where recall is {pct(rd['R_lo'], 1)} to {pct(rd['R_hi'], 1)}.")
    ax = Axes(100, 40, 660, 390, (0, 20), (0.84, 1.0))
    p += ax.frame(range(0, 21, 4), [0.84, 0.9, 0.96], fy=lambda v: pct(v), size=19, xlabel="days since the review")
    p += date_plot(ax, d, W, 20, 4.2, 21)
    x0 = 840
    steps = [("1", "Solve recall = 90%", f"t = S = {f2(rd['S'])} days", ACCENT),
             ("2", "Round to whole days", f"day {rd['due']}", WARM),
             ("3", "Fuzz the date", f"days {rd['fuzz'][0]} to {rd['fuzz'][1]}", VIOLET)]
    for i, (n, a_, b, c) in enumerate(steps):
        y = 80 + i * 130
        p.append(ln(x0, y - 36, 1170, y - 36, LINE, 1))
        p.append(T(x0, y, a_, 22, INK, "start", 600))
        p.append(T(x0, y + 40, b, 26, c, "start", 600, MONO))
    p.append(T(x0, 478, "target recall 90%, app weights", 18, DIM))
    q = head(360, 560, "Review date", f"Recall reaches 90% at {s} days; rounded to day {due}; fuzz draws days {lo} to {hi}.")
    ax = Axes(62, 30, 280, 270, (0, 20), (0.84, 1.0))
    q += ax.frame([0, 4, 8, 12, 16, 20], [0.84, 0.9, 0.96], fy=lambda v: pct(v), size=15, xlabel="days since the review")
    q += date_plot(ax, d, W, 15, 3, 15, notes=False, hi_drop=3.2)
    for i, (n, a_, b, c) in enumerate(steps):
        y = 410 + i * 50
        q.append(ln(14, y - 30, 346, y - 30, LINE, 1))
        q.append(T(14, y, a_, 16, INK, "start", 600))
        q.append(T(346, y, b, 17, c, "end", 600, MONO))
    return face((p,), (q,))


# ---------------------------------------------------------------- 6. sequence

def seq_plot(ax, axD, d, W, size, width, big, labels=True):
    """`labels` False: markers and curves only (the narrow face lists the numbers in a table)."""
    steps = d["sequence"]["steps"]
    out = [ln(ax.x0, ax.Y(0.9), ax.x0 + ax.w, ax.Y(0.9), INK, 1.4, "7 6")]
    end = ax.xr[1]
    for i, st in enumerate(steps):
        t0 = st["day"]
        t1 = steps[i + 1]["day"] if i + 1 < len(steps) else end
        s = st["s"]
        out.append(poly(ax.curve(lambda t, s=s, t0=t0: R(W, t - t0, s), t0, t1, 40), ACCENT, width))
        if i + 1 < len(steps):
            out.append(ln(ax.X(t1), ax.Y(R(W, t1 - t0, s)), ax.X(t1), ax.Y(1.0), ACCENT, 1.2, "2 4"))
    prev = None
    for i, st in enumerate(steps):
        g = GRADES.index(st["grade"]) + 1
        x = ax.X(st["day"])
        out.append(dot(x, ax.Y(1.0), 8 if g == 1 else 6, GRADE_COLOR[g], INK, 2))
        if labels:
            close_prev = i > 0 and st["day"] - steps[i - 1]["day"] < 6
            out.append(T(x, ax.y0 - 12 - (size + 6 if close_prev else 0), st["grade"], size, GRADE_COLOR[g], "middle", 600))
        t1 = steps[i + 1]["day"] if i + 1 < len(steps) else end
        mid = (st["day"] + t1) / 2
        if labels:   # two rows under the 90% line; a label close to the previous one takes the other row
            row = 1 - prev[1] if prev and mid - prev[0] < 9 else 0
            prev = (mid, row)
            first = i == 0   # the first segment is short and starts at the axis: label from its start
            out.append(T(ax.x0 + 2 if first else ax.X(mid), ax.Y(0.9) + big + 28 + row * (big + 10),
                         f"{f2(st['s'])} d", big, ALERT if g == 1 else INK, "start" if first else "middle", 600, MONO))
    # difficulty strip
    pts = []
    for i, st in enumerate(steps):
        t1 = steps[i + 1]["day"] if i + 1 < len(steps) else end
        pts += [(axD.X(st["day"]), axD.Y(st["d"])), (axD.X(t1), axD.Y(st["d"]))]
    out.append(poly(pts, WARM, width * 0.9))
    for i in ((0, 3) if labels else ()):
        st = steps[i]
        out.append(T(axD.X(st["day"]) + 8, axD.Y(st["d"]) - 10, f2(st['d']), big, WARM, "start", 600, MONO))
    return out


def fig_sequence(d, W):
    ax = Axes(90, 60, 820, 230, (0, 90), (0.86, 1.0))
    axD = Axes(90, 350, 820, 70, (0, 90), (1, 10))
    p = ax.frame([], [0.9, 0.95, 1.0], fy=lambda v: pct(v), size=15, base=False)
    p += [ln(axD.x0, axD.Y(v), axD.x0 + axD.w, axD.Y(v), LINE, 1) for v in (1, 10)]
    p += [T(axD.x0 - 10, axD.Y(v) + 5, str(v), 15, DIM, "end", family=MONO) for v in (1, 10)]
    p.append(T(axD.x0, axD.y0 - 12, "difficulty", 15, SUB))
    p.append(T(axD.x0 + axD.w, axD.y0 + axD.h + 30, "day", 15, SUB, "end"))
    p += [T(axD.X(v), axD.y0 + axD.h + 30, str(v), 15, DIM, "middle", family=MONO) for v in range(0, 81, 10)]
    p += seq_plot(ax, axD, d, W, 15, 3, 15)
    st = d["sequence"]["steps"]
    days = [str(x["day"]) for x in st]
    stab = [f2(x["s"]) for x in st]
    return chart("fig-sequence", 7, 960, 470, "One line through six reviews",
                 f"Predicted recall of one line over 90 days with reviews on days {', '.join(days[:-1])} and {days[-1]}. "
                 f"Stability after each review: {', '.join(stab[:-1])} and {stab[-1]} days. "
                 f"The Again on day {st[3]['day']} raises difficulty from {f2(st[2]['d'])} to {f2(st[3]['d'])}.",
                 p, "One line reviewed on each due date with the grades Good, Good, Good, Again, Good, Good, app "
                    "weights, no random shift. Teal: predicted recall; labels: stability after each review; orange: "
                    "difficulty. Computed from the formulas; no player was recorded.")


def face_sequence(d, W):
    st = d["sequence"]["steps"]
    p = head(1200, 520, "Six reviews", f"Stability climbs {f2(st[0]['s'])}, {f2(st[1]['s'])}, {f2(st[2]['s'])} days; the Again on day "
             f"{st[3]['day']} drops it to {f2(st[3]['s'])} and raises difficulty from {f2(st[2]['d'])} to {f2(st[3]['d'])}, "
             f"so it regrows to {f2(st[4]['s'])} and {f2(st[5]['s'])}.")
    ax = Axes(100, 60, 1050, 280, (0, 90), (0.86, 1.0))
    axD = Axes(100, 400, 1050, 60, (0, 90), (1, 10))
    p += ax.frame([], [0.9, 1.0], fy=lambda v: pct(v), size=19, base=False)
    p += [ln(axD.x0, axD.Y(v), axD.x0 + axD.w, axD.Y(v), LINE, 1) for v in (1, 10)]
    p.append(T(axD.x0 - 10, axD.Y(5.5) + 7, "D", 19, WARM, "end", 600))
    p += [T(axD.X(v), axD.y0 + axD.h + 36, f"day {v}" if v == 0 else str(v), 19, DIM, "middle", family=MONO)
          for v in (0, st[2]["day"], st[3]["day"], st[5]["day"])]
    p += seq_plot(ax, axD, d, W, 20, 4.2, 21)
    q = head(360, 600, "Six reviews", f"Stability after each review and the lapse on day {st[3]['day']}.")
    ax = Axes(56, 40, 286, 190, (0, 90), (0.86, 1.0))
    axD = Axes(56, 270, 286, 50, (0, 90), (1, 10))
    q += ax.frame([], [0.9, 1.0], fy=lambda v: pct(v), size=15)
    q += seq_plot(ax, axD, d, W, 15, 2.6, 15, labels=False)
    q.append(T(56, 350, "D", 15, WARM, "start", 600))
    rows = [("day", "grade", "S after", "D after")] + [(str(x["day"]), x["grade"], f2(x["s"]), f2(x["d"])) for x in st]
    for i, row in enumerate(rows):
        y = 392 + i * 32
        c = ALERT if row[1] == "Again" else (DIM if i == 0 else INK)
        for j, (cell, x) in enumerate(zip(row, (14, 92, 250, 346))):
            q.append(T(x, y, cell, 15 if i == 0 else 16, c, "start" if j < 2 else "end", 600 if i else 400,
                       MONO if j != 1 else SANS))
    return face((p,), (q,))


# ---------------------------------------------------------------- 7. elapsed days

def elapsed_plot(ax, d, W, size, width, big, notes=True):
    s = d["elapsed"]["S"]
    out = [box(ax.X(0), ax.y0, ax.X(1) - ax.X(0), ax.h, WARM, 0.1)]
    out.append(poly(ax.curve(lambda t: R(W, t, s), 0, 4), ACCENT, width))
    pts = []
    for k in range(4):
        r = R(W, k, s)
        pts += [(ax.X(k), ax.Y(r)), (ax.X(k + 1), ax.Y(r))]
        if k < 3:
            pts.append((ax.X(k + 1), ax.Y(R(W, k + 1, s))))
    out.append(poly(pts, WARM, width * 0.8, "10 6"))
    fr, wh = d["elapsed"]["fractional"]["0.99"], d["elapsed"]["whole"]["0.99"]
    x = ax.X(0.99)
    out.append(dot(x, ax.Y(fr), 6, ACCENT, INK, 2))
    out.append(dot(x, ax.Y(wh), 6, WARM, INK, 2))
    out.append(T(x - 10, ax.Y(fr) + big + 8, pct(fr, 1), big, ACCENT, "end", 600, MONO))
    out.append(T(x + 12, ax.Y(wh) + big + 6, pct(wh, 1), big, WARM, "start", 600, MONO))
    if notes:
        out.append(T(ax.X(0.5), ax.y0 + ax.h - 14, "same-day zone", size, WARM, "middle", 600))
        out.append(T(ax.X(2.15), ax.Y(0.965), "shown in the app: fractional days", big, ACCENT, "start", 600))
        out.append(T(ax.X(2.15), ax.Y(0.965) + big + 10, "used by py-fsrs: whole days", big, WARM, "start", 600))
    return out


def fig_elapsed(d, W):
    ax = Axes(90, 46, 820, 290, (0, 4), (0.84, 1.0))
    p = ax.frame([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], [0.84, 0.9, 0.96, 1.0], fx=lambda v: f"{v:g}",
                 fy=lambda v: pct(v), size=15, xlabel="days since the review", ylabel="predicted recall")
    p += elapsed_plot(ax, d, W, 15, 3.2, 15)
    s, fr = f2(d["elapsed"]["S"]), pct(d["elapsed"]["fractional"]["0.99"], 1)
    return chart("fig-elapsed", 8, 960, 410, "Fractional and whole elapsed days",
                 f"After a Good first review (stability {s} days) the app shows recall falling smoothly, {fr} after 0.99 days, "
                 "while py-fsrs counts zero whole days and treats recall as 100% until a full day has passed.",
                 p, f"The first four days after a Good first review (stability {s} days, app weights). Teal: the "
                    "recall the app shows, from the exact time. Orange dashed: the recall the scheduler uses for its "
                    "update, from whole days. Shaded: the first 24 hours, where a review uses the same-day formula.")


def face_elapsed(d, W):
    fr = pct(d["elapsed"]["fractional"]["0.99"], 1)
    p = head(1200, 520, "Elapsed days", f"0.99 days after a Good first review the app shows {fr} recall; py-fsrs counts 0 whole days, uses 100% and treats a review then as same-day.")
    ax = Axes(100, 40, 1050, 390, (0, 4), (0.84, 1.0))
    p += ax.frame([0, 1, 2, 3, 4], [0.84, 0.9, 0.96], fx=lambda v: f"{v:g}", fy=lambda v: pct(v), size=19,
                  xlabel="days since the review")
    p += elapsed_plot(ax, d, W, 20, 4.2, 22)
    q = head(360, 470, "Elapsed days", f"Fractional recall {fr} against whole-day recall 100% after 0.99 days.")
    ax = Axes(62, 30, 280, 300, (0, 4), (0.84, 1.0))
    q += ax.frame([0, 1, 2, 3, 4], [0.84, 0.9, 0.96], fx=lambda v: f"{v:g}", fy=lambda v: pct(v), size=15,
                  xlabel="days since the review")
    q += elapsed_plot(ax, d, W, 15, 3, 15, notes=False)
    q.append(ln(14, 395, 40, 395, ACCENT, 3.2))
    q.append(T(50, 401, "shown: fractional days", 16, ACCENT, "start", 600))
    q.append(ln(14, 430, 40, 430, WARM, 3, "10 6"))
    q.append(T(50, 436, "py-fsrs update: whole days", 16, WARM, "start", 600))
    return face((p,), (q,))


# ---------------------------------------------------------------- 8. weights

def weight_plot(x0, y0, w, h, d, size, big, group_size=None, label_every=1):
    group_size = group_size or size
    out = []
    gap = w * 0.025
    slot = (w - gap * (len(ROLES) - 1)) / 21
    ax = Axes(x0, y0, w, h, (0, 1), (0, 1))
    for v, lab in ((0, "lower bound"), (1, "upper bound")):
        out.append(ln(x0, ax.Y(v), x0 + w, ax.Y(v), LINE, 1.2))
    out.append(T(x0 - 12, ax.Y(1) + size * .35, "upper", size, DIM, "end"))
    out.append(T(x0 - 12, ax.Y(1) + size * 1.45, "bound", size, DIM, "end"))
    out.append(T(x0 - 12, ax.Y(0) - size * .75, "lower", size, DIM, "end"))
    out.append(T(x0 - 12, ax.Y(0) + size * .35, "bound", size, DIM, "end"))
    xs = {}
    x = x0
    for gi, (name, idx) in enumerate(ROLES):
        start = x
        for i in idx:
            xs[i] = x + slot / 2
            x += slot
        out.append(ln(start + 4, y0 + h + 44, x - 4, y0 + h + 44, SUB, 1.4))
        lines = name.split(" ", 1) if len(idx) < 3 and " " in name else [name]
        for li, part in enumerate(lines):
            out.append(T((start + x) / 2, y0 + h + 48 + group_size + li * (group_size + 4), part, group_size, SUB,
                         "middle"))
        x += gap
    for i in range(21):
        a, b = d["weight_position"]["default"][i], d["weight_position"]["app"][i]
        cx = xs[i]
        out.append(ln(cx, ax.Y(0), cx, ax.Y(1), LINE, 1, "2 4"))
        moved = abs(b - a) > 0.02
        if moved:
            out.append(arrow(cx, ax.Y(a), cx, ax.Y(b) + (8 if b > a else -8), ACCENT, 2.4, None, 9))
        out.append(dot(cx, ax.Y(a), size * .32, "none", SUB, 2))
        out.append(dot(cx, ax.Y(b), size * .32, ACCENT, INK, 1.5))
        if i % label_every == 0 or i == 20:
            out.append(T(cx, y0 + h + 26, f"w{i}", size, DIM, "middle", 400, MONO))
    return out


def largest_moves(d, n=4):
    """The `n` weights whose fitted value lies furthest from the default, as a share of the allowed range."""
    pos = d["weight_position"]
    order = sorted(range(21), key=lambda i: -abs(pos["app"][i] - pos["default"][i]))[:n]
    names = [f"w{i}" for i in order]
    return ", ".join(names[:-1]) + " and " + names[-1]


def fig_weights(d):
    p = weight_plot(110, 40, 830, 290, d, 15, 15)
    p.append(dot(90, 452, 5, "none", SUB, 2))
    p.append(T(104, 457, "FSRS-6 default", 15, SUB))
    p.append(dot(270, 452, 5, ACCENT, INK, 1.5))
    p.append(T(284, 457, "weights the app loads (fitted on synthetic players)", 15, INK))
    return chart("fig-weights", 9, 960, 480, "The 21 weights inside their bounds",
                 "Each of the 21 weights drawn between its lower and upper bound, default as a hollow dot and the app's weight as a filled dot, "
                 f"grouped by the part of the model it sets. {largest_moves(d)} lie furthest from their defaults.",
                 p, "Each weight drawn between the lowest and highest value FSRS-6 allows for it. Hollow: FSRS-6 "
                    "default; filled: the app's weights; an arrow marks a move of more than 2% of the allowed range. "
                    "Exact values are in the table below.")


def face_weights(d):
    p = head(1200, 520, "Weights", f"21 weights grouped by role, each between its bounds; the fit on synthetic players moved {largest_moves(d)} furthest.")
    p += weight_plot(130, 30, 1050, 320, d, 19, 19, group_size=18)
    p.append(dot(140, 503, 7, "none", SUB, 2))
    p.append(T(156, 510, "FSRS-6 default", 19, SUB))
    p.append(dot(330, 503, 7, ACCENT, INK, 1.5))
    p.append(T(346, 510, "weights the app loads", 19, INK))
    q = head(360, 620, "Weights", "21 weights grouped by role, each between its bounds.")
    q += weight_rows_tall(d)
    return face((p,), (q,))


def weight_rows_tall(d):
    """Narrow face: one row per role, weights as dots on a horizontal bound-to-bound scale."""
    out = []
    ax = Axes(176, 0, 164, 1, (0, 1), (0, 1))
    out.append(T(ax.X(0), 22, "lower", 15, DIM, "start"))
    out.append(T(ax.X(1), 22, "upper bound", 15, DIM, "end"))
    y = 50
    for name, idx in ROLES:
        out.append(T(14, y + 14, name, 15, SUB, "start", 600))
        for i in idx:
            a, b = d["weight_position"]["default"][i], d["weight_position"]["app"][i]
            out.append(ln(ax.X(0), y + 9, ax.X(1), y + 9, LINE, 1))
            if abs(b - a) > 0.02:
                out.append(ln(ax.X(a), y + 9, ax.X(b), y + 9, ACCENT, 2.4))
            out.append(dot(ax.X(a), y + 9, 5, "none", SUB, 2))
            out.append(dot(ax.X(b), y + 9, 5, ACCENT, INK, 1.2))
            y += 21
        y += 12
    out.append(dot(20, y + 14, 5, "none", SUB, 2))
    out.append(T(32, y + 19, "default", 15, SUB))
    out.append(dot(120, y + 14, 5, ACCENT, INK, 1.2))
    out.append(T(132, y + 19, "weights the app loads", 15, INK))
    return out


# ---------------------------------------------------------------- page assembly

def blocks(d) -> dict[str, str]:
    W = np.asarray(d["weights"]["app"])
    W0 = np.asarray(d["weights"]["default"])
    return {
        "face-curve": face_curve(d, W), "fig-curve": fig_curve(d, W), "fig-shape": fig_shape(d, W, W0),
        "face-first": face_first(d), "fig-first": fig_first(d),
        "face-growth": face_growth(d, W), "fig-growth": fig_growth(d, W),
        "face-difficulty": face_difficulty(d), "fig-difficulty": fig_difficulty(d),
        "face-date": face_date(d, W), "fig-date": fig_date(d, W),
        "face-sequence": face_sequence(d, W), "fig-sequence": fig_sequence(d, W),
        "face-elapsed": face_elapsed(d, W), "fig-elapsed": fig_elapsed(d, W),
        "face-weights": face_weights(d), "fig-weights": fig_weights(d),
    }


def render_page(page: str, generated: dict[str, str]) -> str:
    for name, body in generated.items():
        pattern = re.compile(rf"(<!-- gen:{re.escape(name)} -->\n).*?(<!-- /gen:{re.escape(name)} -->)", re.S)
        if not pattern.search(page):
            raise SystemExit(f"index.md has no <!-- gen:{name} --> block")
        header = f"<!-- Generated by {SCRIPT} from {SOURCES}; do not edit. -->\n"
        page = pattern.sub(lambda m: m.group(1) + header + body.strip() + "\n" + m.group(2), page)
    return page


def assert_page_values(d):
    """Values the page and record state in prose; a change in the weights or formulas fails here."""
    st = d["sequence"]["steps"]
    expect = {
        "S after reviews": ([round(x["s"], 2) for x in st], [2.23, 10.97, 51.96, 3.32, 8.4, 20.84]),
        "D after reviews": ([round(x["d"], 2) for x in st], [1.0, 1.0, 1.0, 6.98, 6.97, 6.97]),
        "review days": ([x["day"] for x in st], [0, 2, 13, 65, 68, 76]),
        "first S (app)": ([round(x, 2) for x in d["first"]["app"]["S"]], [0.21, 1.29, 2.23, 14.56]),
        "first D (app)": ([round(x, 2) for x in d["first"]["app"]["D"]], [1.35, 1.19, 1.0, 1.0]),
        "growth at 0.9": ([round(d["growth"]["new_S"]["0.9"][g] / 10, 2) for g in GRADES[1:]], [2.72, 3.25, 5.26]),
        "Again at 0.9": (round(d["growth"]["new_S"]["0.9"]["Again"], 2), 1.85),
        "ruler app": ([round(100 * d["curve"]["ruler"]["app"][k]) for k in ("1", "2", "5", "10")], [90, 85, 78, 72]),
        "fuzz": (d["review_date"]["fuzz"], [9, 13]),
        "elapsed 0.99": (round(100 * d["elapsed"]["fractional"]["0.99"], 1), 94.3),
    }
    bad = {k: v for k, v in expect.items() if v[0] != v[1]}
    if bad:
        raise SystemExit(f"page values changed: {bad}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compare with the files on disk; write nothing")
    args = ap.parse_args()
    d = compute()
    assert_page_values(d)
    data = json.dumps(d, indent=1, sort_keys=True) + "\n"
    page_old = PAGE.read_text(encoding="utf-8")
    page_new = render_page(page_old, blocks(d))
    if args.check:
        stale = [p.name for p, new in ((DATA, data), (PAGE, page_new))
                 if not p.exists() or p.read_text(encoding="utf-8") != new]
        if stale:
            print("stale: " + ", ".join(stale))
            return 1
        print(f"figures and data are current; {d['sequence']['check']} (py-fsrs {py_fsrs_version()})")
        return 0
    DATA.write_text(data, encoding="utf-8")
    PAGE.write_text(page_new, encoding="utf-8")
    print(f"wrote figure-data.json and index.md blocks; {d['sequence']['check']} (py-fsrs {py_fsrs_version()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
