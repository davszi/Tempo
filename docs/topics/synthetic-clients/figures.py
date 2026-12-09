"""Figures of the Synthetic players page (docs/topics/synthetic-clients/index.md).

Every value drawn here is computed from the simulator's own code in
``ml/tempo_ml/simulator/`` (traits, forgetting curve, move time, grading,
FSRS memory and collection policy) or copied from the topic record, whose
sections are named beside each value. Nothing is sampled: no simulator run,
no random draw. The worked session uses the chosen draws of record section 6.

Each figure is written in three layouts, and each layout in both themes
(the file naming of ``figure_themes``):

    docs/figures/synthetic-clients-<name>.svg           wide chapter figure, dark (pages show it)
    docs/figures/synthetic-clients-<name>-face.svg      wide slide-face drawing: cropped, annotated or redrawn
    docs/figures/synthetic-clients-<name>-narrow.svg    narrow layout for chapter and face below 760 px
    ... .light.svg                                      light twins for slides and print

Run from the repository root with the app environment (it imports numpy):

    python docs/topics/synthetic-clients/figures.py           # write figures and manifest entries
    python docs/topics/synthetic-clients/figures.py --check   # compare, write nothing
"""
from __future__ import annotations

import html
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "ml"))
sys.path.insert(0, str(ROOT / ".docs-kit" / "tooling"))

from figure_themes import palette, variant_path  # noqa: E402
from tempo_ml.simulator.clients import ARCHETYPES  # noqa: E402
from tempo_ml.simulator.grading import (RETRY_CHANCE, T_EASY_MS, T_SLOW_MS,  # noqa: E402
                                        calculate_session_grade, mistake_limit)
from tempo_ml.simulator.memory.fsrs import FSRSMemory  # noqa: E402
from tempo_ml.simulator.memory.state import next_reps, retrievability  # noqa: E402
from tempo_ml.simulator.practice import INTERVAL_FACTOR, GenerationConfig  # noqa: E402
from tempo_ml.simulator.recall import (ATTEMPTS_PER_MOVE, cognitive_strain,  # noqa: E402
                                       practice_multiplier)

SCRIPT = "docs/topics/synthetic-clients/figures.py"
FIGDIR = ROOT / "docs" / "figures"
PREFIX = "synthetic-clients-"
SANS = "IBM Plex Sans,system-ui,sans-serif"
MONO = "IBM Plex Mono,monospace"
MINUS = "−"


# ---------------------------------------------------------------- values

def check(value, expected, digits):
    """Assert that a computed value rounds to the number the page and record state."""
    got = round(value, digits)
    if abs(got - expected) > 1e-9:
        raise AssertionError(f"computed {value!r} rounds to {got}, page states {expected}")
    return value


PROFILES = [("blitzer", "Fast", "Impulsive"), ("balanced", "Balanced", "Average"), ("diligent", "Diligent", "Deliberate")]
BAL = ARCHETYPES["balanced"]
assert (ATTEMPTS_PER_MOVE, RETRY_CHANCE) == (2, 0.5)  # one retry since 2026-12-09 (session grading 4.1)
assert (T_EASY_MS, T_SLOW_MS) == (1500.0, 3500.0)


def k_ms(tr, R, n):
    return 1000.0 * cognitive_strain(tr.beta, R) * practice_multiplier(tr.alpha, n)


def time_quantile(tr, q, R, n):
    return tr.baseline_ms + k_ms(tr, R, n) * math.exp(tr.mu + tr.sigma * NormalDist().inv_cdf(q))


def time_mean(tr, R, n):
    return tr.baseline_ms + k_ms(tr, R, n) * math.exp(tr.mu + tr.sigma ** 2 / 2)


def time_pdf(tr, t, R, n):
    """Density of one attempt's time (per ms): T - baseline is log-normal (record 3.4)."""
    x = t - tr.baseline_ms
    if x <= 0:
        return 0.0
    m = tr.mu + math.log(k_ms(tr, R, n))
    return math.exp(-((math.log(x) - m) ** 2) / (2 * tr.sigma ** 2)) / (x * tr.sigma * math.sqrt(2 * math.pi))


# Record 3.2: forgetting tail per C.
CURVE_C = [(0.65, "warm", "C 0.65 · Fast"), (0.50, "accent", "C 0.50 · Balanced"), (0.35, "violet", "C 0.35 · Diligent")]
for C, at8 in [(0.65, 0.565), (0.50, 0.590), (0.35, 0.626)]:
    check(retrievability(8.0, 1.0, C), at8, 3)
    check(retrievability(1.0, 1.0, C), 0.9, 9)

# Record 3.4: balanced time states.
LAT_STATES = [
    ("practised line", "R 0.9 · familiarity 4", 0.9, 4, "violet", 752),
    ("new line", "R 1 · familiarity 0", 1.0, 0, "accent", 1119),
    ("faded line", "R 0.5 · familiarity 0", 0.5, 0, "warm", 1650),
]
for _, _, R, n, _, med in LAT_STATES:
    check(time_quantile(BAL, 0.5, R, n), med, 0)
check(time_mean(BAL, 1.0, 0), 1187, 0)
check(time_mean(BAL, 0.5, 0), 1762, 0)
check(time_mean(BAL, 0.9, 4), 790, 0)

# Record 4: mean first-attempt time per profile.
for key, at1, at5 in [("blitzer", 827, 962), ("balanced", 1187, 1762), ("diligent", 1815, 4691)]:
    check(time_mean(ARCHETYPES[key], 1.0, 0), at1, 0)
    check(time_mean(ARCHETYPES[key], 0.5, 0), at5, 0)

# Record 6: the worked session.
SESSION_R = retrievability(4.0, 4.0, BAL.C)
check(SESSION_R, 0.9, 9)
SESSION_N = 2
SESSION_DRAWS = [  # (move, u, quantile) per attempt, record section 6
    (1, 0.42, 0.50), (2, 0.77, 0.35), (3, 0.95, 0.80), (3, 0.31, 0.65), (4, 0.18, 0.60), (5, 0.63, 0.25), (6, 0.55, 0.50)]
# A first attempt is right when u < R; the one retry, since 2026-12-09, when u < RETRY_CHANCE.
THRESH = [RETRY_CHANCE if i and SESSION_DRAWS[i - 1][0] == m else SESSION_R for i, (m, _, _) in enumerate(SESSION_DRAWS)]
SESSION = [(m, u, u < th, time_quantile(BAL, q, SESSION_R, SESSION_N)) for (m, u, q), th in zip(SESSION_DRAWS, THRESH)]
assert [a[2] for a in SESSION] == [True, True, False, True, True, True, True]
for (_, _, _, t), stated in zip(SESSION, [903, 817, 1145, 1004, 968, 761, 903]):
    check(t, stated, 0)
FIRST = [a for i, a in enumerate(SESSION) if i == 0 or SESSION[i - 1][0] != a[0]]
SESSION_GRADE = calculate_session_grade([a[2] for a in FIRST], [a[3] for a in FIRST], 6)
assert SESSION_GRADE == 2 and mistake_limit(6) == 1
CLEAN_MEAN = sum(a[3] for a in FIRST[1:]) / 5
check(CLEAN_MEAN, 919, 0)
assert calculate_session_grade([True] * 6, [a[3] for a in FIRST], 6) == 4
check(sum(a[3] for a in SESSION), 6500, 0)
DEFAULT_MEMORY = FSRSMemory.default(BAL.C)
S_HARD, D_HARD = DEFAULT_MEMORY.update(4.0, 5.0, 4.0, SESSION_R, 2)
check(S_HARD, 10.2, 1)
check(D_HARD, 6.67, 2)
assert next_reps(SESSION_N, lapsed=False) == 3

# Record 7: first exposure and on-time review under FSRS memory.
GRADES = [(1, "Again"), (2, "Hard"), (3, "Good"), (4, "Easy")]
START = {g: DEFAULT_MEMORY.start(g) for g, _ in GRADES}
for g, s0 in zip((1, 2, 3, 4), (0.21, 1.29, 2.31, 8.30)):
    check(START[g][0], s0, 2)
REVIEW = {g: DEFAULT_MEMORY.update(4.0, 5.0, 4.0, SESSION_R, g) for g, _ in GRADES}
for g, s1, d1 in zip((1, 2, 3, 4), (1.0, 10.2, 14.3, 23.2), (8.34, 6.67, 4.99, 3.31)):
    check(REVIEW[g][0], s1, 1)
    check(REVIEW[g][1], d1, 2)


def mult_factor(R):
    """Historical multiplicative growth (record section 7; removed in 54446db)."""
    return 1 + 1.5 * math.exp(2 * (1 - R))


check(mult_factor(0.9), 2.83, 2)
check(mult_factor(0.5), 5.08, 2)
R_LATE = retrievability(8.0, 4.0, BAL.C)
check(R_LATE, 0.825, 3)
SCENARIOS = [  # label, detail, multiplicative factor, FSRS (new S, old S)
    ("Good, on time", "R 0.9 · D 5", mult_factor(0.9), DEFAULT_MEMORY.update(4.0, 5.0, 4.0, SESSION_R, 3)[0] / 4),
    ("Hard, on time", "slow but clean", mult_factor(0.9), REVIEW[2][0] / 4),
    ("Easy, on time", "fast and clean", mult_factor(0.9), REVIEW[4][0] / 4),
    ("Good, often-failed line", "D 9", mult_factor(0.9), DEFAULT_MEMORY.update(4.0, 9.0, 4.0, SESSION_R, 3)[0] / 4),
    ("Good, late", "t 8 days · R 0.825", mult_factor(R_LATE), DEFAULT_MEMORY.update(4.0, 5.0, 8.0, R_LATE, 3)[0] / 4),
    ("Good, strong line", "S 40 days", mult_factor(0.9), DEFAULT_MEMORY.update(40.0, 5.0, 40.0, SESSION_R, 3)[0] / 40),
    ("Mistake (Again)", "lapse", 0.3, REVIEW[1][0] / 4),
]
for (_, _, mf, ff), m_exp, f_exp in zip(SCENARIOS, (2.83, 2.83, 2.83, 2.83, 3.13, 2.83, 0.30),
                                        (3.57, 2.54, 5.81, 1.86, 5.63, 2.75, 0.25)):
    check(mf, m_exp, 2)
    check(ff, f_exp, 2)

# Record 9: collection policy.
CFG = GenerationConfig()
assert INTERVAL_FACTOR == {2: 1.2, 3: 2.5, 4: 3.5}
assert (CFG.interval_noise_sigma, CFG.max_interval_days) == (0.35, 365.0)
assert (CFG.daily_review_budget, CFG.new_lines_per_day, CFG.active_day_prob) == ((8, 30), (1, 3), (0.5, 0.95))
assert CFG.clients_per_archetype == 100


def ladder(grade, steps):
    out, last = [], 1.0
    for _ in range(steps):
        base = max(1.0 if grade < 4 else 2.0, last * INTERVAL_FACTOR[grade])
        last = min(CFG.max_interval_days, base)
        out.append(last)
    return out


LADDER = {2: ladder(2, 8), 3: ladder(3, 8), 4: ladder(4, 8)}
for got, want in zip(LADDER[3], (2.5, 6.25, 15.6, 39.1, 97.7, 244.1, 365, 365)):
    check(got, want, 2 if want < 10 else 1)
for got, want in zip(LADDER[4], (3.5, 12.25, 42.9, 150.1, 365)):
    check(got, want, 2 if want < 20 else 1)
for got, want in zip(LADDER[2], (1.2, 1.44, 1.73, 2.07, 2.49)):
    check(got, want, 2)
check(math.exp(-CFG.interval_noise_sigma), 0.70, 2)
check(math.exp(CFG.interval_noise_sigma), 1.42, 2)


# ---------------------------------------------------------------- drawing

class Canvas:
    def __init__(self, c, w, h, label):
        self.c, self.w, self.h, self.parts = c, w, h, []
        self.label = label

    def col(self, name):
        return getattr(self.c, name) if not name.startswith("#") else name

    def text(self, x, y, s, size=18, fill="ink", anchor="start", weight=400, mono=False, italic=False):
        attrs = f' text-anchor="{anchor}"' if anchor != "start" else ""
        attrs += f' font-weight="{weight}"' if weight != 400 else ""
        attrs += f' font-family="{MONO}"' if mono else ""
        attrs += ' font-style="italic"' if italic else ""
        self.parts.append(f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" fill="{self.col(fill)}"{attrs}>'
                          f'{html.escape(s)}</text>')

    def line(self, x1, y1, x2, y2, stroke="line", width=1.5, dash=None, opacity=None):
        extra = (f' stroke-dasharray="{dash}"' if dash else "") + (f' stroke-opacity="{opacity}"' if opacity else "")
        self.parts.append(f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{self.col(stroke)}" '
                          f'stroke-width="{n(width)}" fill="none"{extra}/>')

    def path(self, d, stroke="line", width=2, fill="none", opacity=None, dash=None):
        extra = (f' fill-opacity="{opacity}"' if opacity is not None else "") + (f' stroke-dasharray="{dash}"' if dash else "")
        stroke_attr = f'stroke="{self.col(stroke)}" stroke-width="{n(width)}"' if stroke != "none" else 'stroke="none"'
        fill_attr = self.col(fill) if fill != "none" else "none"
        self.parts.append(f'<path d="{d}" {stroke_attr} fill="{fill_attr}"{extra}/>')

    def rect(self, x, y, w, h, fill="panel", stroke="line", rx=10, dash=None, opacity=None, width=1.5):
        extra = (f' stroke-dasharray="{dash}"' if dash else "") + (f' fill-opacity="{opacity}"' if opacity is not None else "")
        stroke_attr = f' stroke="{self.col(stroke)}" stroke-width="{n(width)}"' if stroke != "none" else ""
        fill_attr = self.col(fill) if fill != "none" else "none"
        rx_attr = f' rx="{rx}"' if rx else ""
        self.parts.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{rx_attr} fill="{fill_attr}"{stroke_attr}{extra}/>')

    def circle(self, x, y, r, fill="accent", stroke="none", width=2):
        stroke_attr = f' stroke="{self.col(stroke)}" stroke-width="{n(width)}"' if stroke != "none" else ""
        fill_attr = self.col(fill) if fill != "none" else "none"
        self.parts.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill_attr}"{stroke_attr}/>')

    def arrow(self, x1, y1, x2, y2, color="sub", width=2.2, head=10, dash=None):
        a = math.atan2(y2 - y1, x2 - x1)
        head = min(head, math.hypot(x2 - x1, y2 - y1) * .6)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        lx, ly = bx + head * .45 * math.sin(a), by - head * .45 * math.cos(a)
        rx, ry = bx - head * .45 * math.sin(a), by + head * .45 * math.cos(a)
        self.line(x1, y1, bx, by, color, width, dash)
        self.parts.append(f'<path d="M{n(x2)} {n(y2)}L{n(lx)} {n(ly)}L{n(rx)} {n(ry)}Z" fill="{self.col(color)}"/>')

    def svg(self):
        # One font for the whole drawing, set on the root; mono labels override it.
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" font-family="{SANS}" stroke-linecap="round" stroke-linejoin="round">\n'
                f'<title>{html.escape(self.label)}</title>\n'
                + "\n".join(self.parts) + "\n</svg>\n")


def n(v):
    """A coordinate rounded to one decimal, without a trailing .0."""
    out = f"{v:.1f}"
    return out[:-2] if out.endswith(".0") else out


def fmt(v, digits=0):
    s = f"{v:,.{digits}f}"
    return s.replace("-", MINUS)


def poly(points):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points)


# ---- Figure 1: anatomy of a synthetic player

ANATOMY_ALT = ("A synthetic player: the collection policy chooses the day and the line; the player holds fixed traits "
               "and a hidden memory per line; each session writes an observable row that FSRS fitting reads, and "
               "hidden truth that scores the fit and never enters ordinary training.")


def anatomy(c, narrow, face=False):
    if narrow:
        k = Canvas(c, 340, 920, ANATOMY_ALT)
        y = 10
        k.rect(4, y, 332, 140, fill="panel")
        k.text(18, y + 28, "COLLECTION POLICY", 13.5, "dim", weight=600, mono=True)
        k.text(18, y + 54, "Decides when and which line", 16, "ink", weight=600)
        for i, s in enumerate(["active day: chance 0.50–0.95", "due reviews first, oldest first", "then 1–3 new lines"]):
            k.text(18, y + 80 + i * 20, s, 13.5, "sub")
        k.arrow(170, y + 144, 170, y + 172, "sub")
        k.text(180, y + 164, "line + day", 13.5, "dim")
        y = 190
        k.rect(4, y, 332, 380, fill="panel", stroke="accent", width=2)
        k.text(18, y + 28, "SYNTHETIC PLAYER", 13.5, "accent", weight=600, mono=True)
        k.text(18, y + 54, "Traits, fixed per player", 16, "ink", weight=600)
        traits = [("baseline", "floor"), ("μ, σ", "hesitation"), ("β", "effort"), ("α", "practice"), ("C", "forgetting")]
        for i, (a, b) in enumerate(traits):
            xx, yy = 18 + (i % 2) * 160, y + 70 + (i // 2) * 44
            k.rect(xx, yy, 148, 36, fill="bg", rx=8)
            k.text(xx + 10, yy + 24, a, 14, "ink", weight=600, mono=True)
            k.text(xx + 138, yy + 24, b, 13.5, "sub", anchor="end")
        yy = y + 214
        k.rect(18, yy, 304, 104, fill="none", stroke="dim", dash="6 5", rx=8)
        k.text(30, yy + 26, "Hidden memory, one per line", 15, "ink", weight=600)
        k.text(30, yy + 50, "stability S · difficulty D", 13.5, "sub")
        k.text(30, yy + 70, "familiarity n", 13.5, "sub")
        k.text(30, yy + 92, "never seen by the trainer", 13.5, "dim", italic=True)
        k.text(18, y + 352, "plays the line: recall draws, times", 13.5, "sub")
        k.arrow(170, y + 384, 170, y + 414, "sub")
        y = 614
        k.rect(4, y, 332, 140, fill="panel", stroke="accent", width=2)
        k.text(18, y + 28, "OBSERVABLE SESSION ROW", 13.5, "accent", weight=600, mono=True)
        for i, s in enumerate(["agent_name · opening_name", "review_status · t_days · grade", "total_time_ms · accuracy"]):
            k.text(18, y + 56 + i * 22, s, 13.5, "ink", mono=True)
        k.text(18, y + 126, "→ the only input of FSRS fitting", 13.5, "sub")
        y = 770
        k.rect(4, y, 332, 140, fill="none", stroke="dim", dash="6 5")
        k.text(18, y + 28, "HIDDEN TRUTH", 13.5, "dim", weight=600, mono=True)
        for i, s in enumerate(["true R and pass chance", "S before and after, familiarity", "each player's FSRS weights"]):
            k.text(18, y + 56 + i * 22, s, 13.5, "sub")
        k.text(18, y + 126, "→ scores the fit", 13.5, "sub")
        return k.svg()
    k = Canvas(c, 1200, 560, ANATOMY_ALT)
    # policy
    k.rect(10, 120, 290, 300, fill="panel")
    k.text(30, 156, "COLLECTION POLICY", 16, "dim", weight=600, mono=True)
    k.text(30, 192, "Decides when", 22, "ink", weight=600)
    k.text(30, 220, "and which line", 22, "ink", weight=600)
    policy_items = (["when to practise", "which line", "the next interval"] if face else
                    ["active day: chance 0.50–0.95", "due reviews, oldest first", "then 1–3 new lines", "next interval from the grade"])
    for i, s in enumerate(policy_items):
        k.text(30, 262 + i * 34, s, 18, "sub")
    k.arrow(304, 270, 372, 270, "sub", 2.6, 12)
    k.text(338, 254, "line, day", 16, "dim", anchor="middle")
    # player
    k.rect(380, 40, 420, 480, fill="panel", stroke="accent", width=2.4)
    k.text(404, 78, "SYNTHETIC PLAYER", 16, "accent", weight=600, mono=True)
    k.text(404, 116, "Traits, fixed per player", 21, "ink", weight=600)
    traits = [("baseline", "floor"), ("μ, σ", "hesitation"), ("β", "effort"), ("α", "practice"), ("C", "forgetting")]
    for i, (a, b) in enumerate(traits[:5]):
        xx, yy = 404 + (i % 2) * 192, 134 + (i // 2) * 52
        k.rect(xx, yy, 180, 42, fill="bg", rx=8)
        k.text(xx + 12, yy + 28, a, 18, "ink", weight=600, mono=True)
        k.text(xx + 168, yy + 28, b, 17, "sub", anchor="end")
    k.rect(404, 302, 372, 132, fill="none", stroke="dim", dash="7 6", rx=10)
    k.text(422, 336, "Hidden memory, one per line", 20, "ink", weight=600)
    k.text(422, 366, "stability S · difficulty D · familiarity n", 18, "sub")
    k.text(422, 396, "updated after every session", 18, "sub")
    k.text(422, 422, "never seen by the trainer", 17, "dim", italic=True)
    k.text(404, 472, "plays the line move by move:", 18, "sub")
    k.text(404, 498, "recall draws, retries, times, grade", 18, "sub")
    # outputs
    k.arrow(804, 190, 862, 150, "accent", 2.6, 12)
    k.arrow(804, 380, 862, 410, "dim", 2.6, 12, dash="6 5")
    k.rect(870, 40, 320, 230, fill="panel", stroke="accent", width=2.4)
    k.text(890, 76, "OBSERVABLE ROW", 16, "accent", weight=600, mono=True)
    for i, s in enumerate(["agent_name", "opening_name", "review_status", "t_days · grade", "total_time_ms", "accuracy"]):
        k.text(890, 106 + i * 24, s, 17, "ink", mono=True)
    if face:
        k.text(890, 258, "the trainer sees only this", 19, "accent", weight=600)
    else:
        k.text(890, 256, "the only input of FSRS fitting", 17, "sub")
    k.rect(870, 300, 320, 220, fill="none", stroke="dim", dash="7 6")
    k.text(890, 336, "HIDDEN TRUTH", 16, "dim", weight=600, mono=True)
    for i, s in enumerate(["true R and pass chance", "S before and after", "familiarity n", "each player's FSRS weights"]):
        k.text(890, 370 + i * 28, s, 18, "sub")
    if face:
        k.text(890, 502, "kept back to score the fit", 19, "ink", weight=600)
    else:
        k.text(890, 500, "scores the fit", 17, "sub")
    return k.svg()


# ---- Figure 2: one forgetting curve per line

MEMORY_ALT = ("Forgetting curves of the three benchmark decay powers C 0.65, 0.50 and 0.35: all pass R 0.9 at t equal "
              "to S and separate in the tail, reaching 0.565, 0.590 and 0.626 at eight times S. Every move of a line "
              "reads the same R from its curve and draws its recall on its own.")


def curve_panel(k, x0, y0, w, h, fs, narrow):
    tmax, rmin = 8.0, 0.5
    X = lambda t: x0 + t / tmax * w  # noqa: E731
    Y = lambda r: y0 + (1 - (r - rmin) / (1 - rmin)) * h  # noqa: E731
    for r in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        k.line(x0, Y(r), x0 + w, Y(r), "line", 1, opacity=0.7)
        k.text(x0 - 8, Y(r) + fs * .35, f"{r:.1f}", fs, "dim", anchor="end", mono=True)
    for t in range(0, 9, 2 if narrow else 1):
        k.text(X(t), y0 + h + fs + 8, "S" if t == 1 else ("0" if t == 0 else f"{t}S"), fs, "dim", anchor="middle", mono=True)
    if narrow:
        k.text(X(1), y0 + h + fs + 8, "S", fs, "dim", anchor="middle", mono=True)
    k.text(x0 + w, y0 + h + 2 * fs + 18, "time since the last session, in units of S", fs, "sub", anchor="end")
    k.text(x0, y0 - 14, "recall R of each move", fs, "sub")
    k.line(X(1), Y(0.5), X(1), Y(0.9), "dim", 1.4, dash="5 5")
    for C, col, lab in CURVE_C:
        pts = [(X(t), Y(retrievability(t, 1.0, C))) for t in [i * tmax / 64 for i in range(65)]]
        k.path(poly(pts), col, 3.2 if C == 0.5 else 2.6)
        end = retrievability(tmax, 1.0, C)
        k.circle(X(tmax), Y(end), 4.5, col)
    k.circle(X(1), Y(0.9), 7, "bg", "ink", 2.4)
    return X, Y


def memory(c, narrow, face=False):
    if narrow:
        k = Canvas(c, 340, 670, MEMORY_ALT)
        X, Y = curve_panel(k, 44, 30, 270, 250, 13.5, True)
        k.text(X(1) + 12, Y(0.9) - 10, "R 0.9 at t = S", 13.5, "ink", weight=600)
        yl = 366
        for i, (C, col, lab) in enumerate(CURVE_C):
            end = retrievability(8.0, 1.0, C)
            k.line(10, yl + i * 24 - 5, 34, yl + i * 24 - 5, col, 3)
            k.text(42, yl + i * 24, f"{lab}: {end:.3f} at 8S", 13.5, "sub")
        y = 460
        k.text(10, y, "ONE LINE, ONE R FOR EVERY MOVE", 13.5, "dim", weight=600, mono=True)
        for i in range(6):
            xx = 30 + i * 54
            k.circle(xx, y + 44, 20, "panel", "accent", 2)
            k.text(xx, y + 49, str(i + 1), 14, "ink", "middle", 600, mono=True)
            k.text(xx, y + 86, "0.9", 13.5, "accent", "middle", mono=True)
        k.text(10, y + 122, "Each move draws on its own:", 14.5, "ink", weight=600)
        k.text(10, y + 144, "right with chance R, else retracted.", 13.5, "sub")
        k.text(10, y + 166, "S, D and familiarity stay per line.", 13.5, "sub")
        return k.svg()
    k = Canvas(c, 1200, 540, MEMORY_ALT)
    X, Y = curve_panel(k, 80, 50, 600, 390, 18, False)
    k.text(X(1) + 16, Y(0.9) - 14, "R = 0.9 at t = S, for every C", 18, "ink", weight=600)
    for C, col, lab in CURVE_C:
        end = retrievability(8.0, 1.0, C)
        k.text(X(8) + 14, Y(end) + 6, f"{end:.3f}", 18, col, weight=600, mono=True)
    for i, (C, col, lab) in enumerate(CURVE_C):
        k.line(100 + i * 196, 520, 130 + i * 196, 520, col, 3.2)
        k.text(138 + i * 196, 526, lab, 17, "sub")
    if face:
        lo_, hi_ = Y(retrievability(8.0, 1.0, 0.35)), Y(retrievability(8.0, 1.0, 0.65))
        k.path(f"M{n(X(8) + 78)} {n(lo_)}h10V{n(hi_)}h-10", "sub", 1.6)
        k.text(X(8) + 98, (lo_ + hi_) / 2 - 4, "C sets", 18, "ink", weight=600)
        k.text(X(8) + 98, (lo_ + hi_) / 2 + 18, "the tail", 18, "ink", weight=600)
        x0 = 860
        k.text(x0, 60, "ONE LINE, ONE R FOR EVERY MOVE", 16, "dim", weight=600, mono=True)
        k.arrow(X(1) + 10, Y(0.9) + 6, x0 + 4, 196, "accent", 2, 10, dash="5 5")
        for i in range(6):
            xx, yy = x0 + 44 + (i % 3) * 100, 160 + (i // 3) * 130
            k.circle(xx, yy, 34, "panel", "accent", 2.6)
            k.text(xx, yy + 8, str(i + 1), 24, "ink", "middle", 600, mono=True)
            k.text(xx, yy + 64, "R 0.9", 18, "accent", "middle", 600, mono=True)
        k.text(x0, 470, "Same R for every move;", 21, "ink", weight=600)
        k.text(x0, 498, "each draws on its own", 21, "ink", weight=600)
        return k.svg()
    # moves
    x0 = 820
    k.text(x0, 60, "ONE LINE, ONE R FOR EVERY MOVE", 16, "dim", weight=600, mono=True)
    k.arrow(X(1) + 10, Y(0.9) + 6, x0 - 10, 150, "accent", 2, 10, dash="5 5")
    for i in range(6):
        xx = x0 + 30 + i * 60
        k.circle(xx, 150, 24, "panel", "accent", 2.4)
        k.text(xx, 157, str(i + 1), 19, "ink", "middle", 600, mono=True)
        k.text(xx, 202, "0.9", 17, "accent", "middle", mono=True)
    k.text(x0, 262, "Each move draws on its own", 21, "ink", weight=600)
    k.text(x0, 292, "right with chance R; a wrong move", 18, "sub")
    k.text(x0, 316, "is taken back and retried", 18, "sub")
    k.text(x0, 370, "The line keeps one memory", 21, "ink", weight=600)
    k.text(x0, 400, "stability S, difficulty D and", 18, "sub")
    k.text(x0, 424, "familiarity n, not one per move", 18, "sub")
    return k.svg()


# ---- Figure 3: time of one attempt

LATENCY_ALT = ("Distribution of one attempt's time for the balanced profile in three states: a practised line, median "
               "752 ms; a new line, median 1,119 ms; a faded line, median 1,650 ms. No time falls below the 300 ms "
               "baseline. The grade's time bands are marked at 1,500 and 3,500 ms.")


def latency(c, narrow, face=False):
    W, H = (340, 580) if narrow else (1200, 540)
    k = Canvas(c, W, H, LATENCY_ALT)
    fs = 13.5 if narrow else 18
    x0, y0 = (14, 70) if narrow else (60, 70)
    w, h = (W - 30, 270) if narrow else (1100, 360)
    tmax = 4000.0
    X = lambda t: x0 + t / tmax * w  # noqa: E731
    peak = max(time_pdf(BAL, t, R, n) for _, _, R, n, _, _ in LAT_STATES for t in range(301, 4000, 5))
    Y = lambda d: y0 + h - d / peak * h * 0.76  # noqa: E731
    # bands
    k.rect(X(T_EASY_MS), y0, X(T_SLOW_MS) - X(T_EASY_MS), h, fill="panel", stroke="none", rx=0, opacity=0.9)
    for t, lab in [(T_EASY_MS, "1.5 s"), (T_SLOW_MS, "3.5 s")]:
        k.line(X(t), y0 - 6, X(t), y0 + h, "dim", 1.4, dash="5 5")
    band_y = y0 - 16
    k.text((X(300) + X(T_EASY_MS)) / 2, band_y, "fast", fs, "sub", "middle", 600)
    k.text((X(T_EASY_MS) + X(T_SLOW_MS)) / 2, band_y, "normal", fs, "sub", "middle", 600)
    k.text((X(T_SLOW_MS) + X(tmax)) / 2 + (0 if narrow else 0), band_y, "slow", fs, "sub", "middle", 600)
    k.text(x0, y0 - 46 if not narrow else 18, "grade time bands (mean of a review's timed moves)", fs, "dim")
    # baseline
    k.line(X(BAL.baseline_ms), y0 + h, X(BAL.baseline_ms), y0 + 20, "ink", 1.6, dash="3 4")
    # axis
    k.line(x0, y0 + h, x0 + w, y0 + h, "line", 1.5)
    step = 1000 if narrow else 500
    for t in range(0, 4001, step):
        k.line(X(t), y0 + h, X(t), y0 + h + 6, "line", 1.5)
        k.text(X(t), y0 + h + fs + 10, f"{t / 1000:g} s", fs, "dim", "middle", mono=True)
    k.text(x0 + w, y0 + h + 2 * fs + 22, "time of one attempt", fs, "sub", "end")
    for name, sub, R, n, col, med in LAT_STATES:
        pts = [(X(t), Y(time_pdf(BAL, t, R, n))) for t in [BAL.baseline_ms + i * 20 for i in range(int((tmax - 300) / 20) + 1)]]
        k.path(poly([(X(BAL.baseline_ms), y0 + h)] + pts + [(X(tmax), y0 + h)]) + "Z", "none", 0, col, opacity=0.12)
        k.path(poly(pts), col, 3)
        tm = time_quantile(BAL, 0.5, R, n)
        k.line(X(tm), Y(time_pdf(BAL, tm, R, n)), X(tm), y0 + h, col, 1.6, dash="2 4")
    if narrow:
        k.text(X(BAL.baseline_ms) + 4, y0 + 18, "300 ms floor", 13.5, "ink")
        yl = y0 + h + 76
        for i, (name, sub, R, n, col, med) in enumerate(LAT_STATES):
            k.line(14, yl + i * 44 - 5, 38, yl + i * 44 - 5, col, 3)
            k.text(46, yl + i * 44, f"{name}: median {fmt(med)} ms", 14, "ink", weight=600)
            k.text(46, yl + i * 44 + 19, sub, 13.5, "sub")
        return k.svg()
    if face:
        k.text(X(BAL.baseline_ms) - 8, y0 + h - 12, "floor 300 ms", 17, "ink", "end")
    else:
        k.text(X(BAL.baseline_ms) + 8, y0 + 24, "baseline 300 ms: no attempt is faster", 17, "ink")
    if face:
        ya = y0 + 40
        k.arrow(X(1119) + 4, ya, X(1650) - 4, ya, "warm", 3, 12)
        k.text(X(1650) + 8, ya + 6, "fading memory stretches it", 18, "warm", weight=600)
        k.arrow(X(1119) - 4, ya, X(752) + 4, ya, "violet", 3, 12)
        k.text(X(752) - 8, ya - 14, "practice shrinks it", 18, "violet", "end", 600)
        k.circle(X(1119), ya, 5, "accent")
    places = {"practised line": (X(752) + 44, y0 + 130), "new line": (X(1119) + 70, y0 + 205), "faded line": (X(1650) + 150, y0 + 280)}
    for name, sub, R, n, col, med in LAT_STATES:
        px, py = places[name]
        k.text(px, py, f"{name}: median {fmt(med)} ms", 18, col, weight=600)
        k.text(px, py + 22, sub, 17, "sub")
    return k.svg()


# ---- Figure 4: one review, move by move

SESSION_ALT = ("One constructed review of a 6-move line at R 0.9 by the balanced profile: each move's recall draw and "
               "time; move 3's first draw, 0.95, is above 0.9, so the move is taken back and retried, and the retry's "
               "draw, 0.31, is below the retry chance 0.5, so it is right. One mistake "
               "reaches the limit for 6 moves, so the grade is Hard; total time 6,500 ms, accuracy 0.833; hidden "
               "stability grows from 4 to 10.2 days.")


def session(c, narrow, face=False):
    tmax = 1200.0
    if narrow:
        k = Canvas(c, 340, 760, SESSION_ALT)
        k.text(10, 22, "Line of 6 moves · R 0.9 for each", 14, "ink", weight=600)
        k.text(10, 42, "draw u: right when u < 0.9; a retry when u < 0.5", 13.5, "sub")
        y = 62
        gx, gw = 48, 120
        tx, tw = 200, 130
        k.text(gx, y + 8, "recall draw", 13.5, "dim")
        k.text(tx, y + 8, "time", 13.5, "dim")
        y += 20
        for (move, u, ok, t), th in zip(SESSION, THRESH):
            k.text(10, y + 26, str(move), 15, "ink", weight=600, mono=True)
            k.rect(gx, y + 12, gw, 18, fill="panel", rx=4)
            k.rect(gx + th * gw, y + 12, (1 - th) * gw, 18, fill="alert", stroke="none", rx=0, opacity=0.35)
            k.line(gx + th * gw, y + 8, gx + th * gw, y + 34, "dim", 1.2)
            k.circle(gx + u * gw, y + 21, 6, "accent" if ok else "alert")
            k.text(gx, y + 50, f"u {u:.2f} " + ("right" if ok else "wrong"), 13.5, "accent" if ok else "alert")
            k.rect(tx, y + 12, t / tmax * tw, 18, fill="accent" if ok else "alert", stroke="none", rx=3, opacity=0.75)
            k.text(tx, y + 50, f"{fmt(t)} ms", 13.5, "sub", mono=True)
            y += 62
        y += 6
        rows = [("1 mistake = limit for 6 moves", "grade Hard", "warm"),
                ("row: total_time_ms 6,500", "accuracy 0.833", "ink"),
                ("hidden S 4 → 10.2 days", "D 5 → 6.67 · familiarity 2 → 3", "ink")]
        for a, b, col in rows:
            k.rect(4, y, 332, 54, fill="panel")
            k.text(16, y + 22, a, 14, col, weight=600)
            k.text(16, y + 42, b, 13.5, "sub")
            y += 62
        return k.svg()
    k = Canvas(c, 1200, 560, SESSION_ALT)
    k.text(20, 34, "A line of 6 moves, reviewed after 4 days at S = 4 days: every move has R = 0.9", 19, "ink", weight=600)
    if not face:
        k.text(20, 62, "draw u for each attempt: right when u < 0.9, a retry when u < 0.5 · bar: time of the attempt", 17, "sub")
    colw = 1160 / 7
    gauge_y, time_y = 120, 252
    k.text(20, gauge_y - 18, "recall draw", 16, "dim", mono=True)
    k.text(20, time_y - 18, "time", 16, "dim", mono=True)
    for i, (move, u, ok, t) in enumerate(SESSION):
        x = 20 + i * colw
        gw = colw - 26
        th = THRESH[i]
        col = "accent" if ok else "alert"
        k.rect(x, gauge_y, gw, 22, fill="panel", rx=5)
        k.rect(x + th * gw, gauge_y, (1 - th) * gw, 22, fill="alert", stroke="none", rx=0, opacity=0.35)
        k.line(x + th * gw, gauge_y - 6, x + th * gw, gauge_y + 28, "dim", 1.2)
        k.circle(x + u * gw, gauge_y + 11, 8, col)
        k.text(x, gauge_y + 54, f"u {u:.2f}", 18, col, weight=600, mono=True)
        k.text(x, gauge_y + 78, "right" if ok else "wrong: retracted", 17, col)
        bh = t / tmax * 120
        k.rect(x, time_y + 120 - bh, gw * 0.55, bh, fill=col, stroke="none", rx=4, opacity=0.8)
        k.text(x + gw * 0.55 + 8, time_y + 124, f"{fmt(t)}", 17, "sub", mono=True)
        k.text(x, time_y + 152, f"move {move}" + (", retry" if i == 3 else ""), 17, "ink", weight=600)
    if face:
        k.rect(20 + 2 * colw - 10, gauge_y - 26, 2 * colw - 6, time_y + 190 - gauge_y, fill="none", stroke="warm", width=2.4, rx=12)
        k.text(20 + 3 * colw - 13, gauge_y - 36, "the one mistake and its retry", 18, "warm", "middle", 600)
    else:
        k.line(20 + 3 * colw - 13, gauge_y - 20, 20 + 3 * colw - 13, time_y + 160, "line", 1.2, dash="4 5")
    # summary chain
    y = 446
    boxes = [("1 mistake = limit L(6) = 1", "grade Hard, whatever the pace", "warm"),
             ("session row", "total_time_ms 6,500 · accuracy 0.833", "ink"),
             ("hidden memory", "S 4 → 10.2 days · D 5 → 6.67 · n 2 → 3", "ink")]
    bw = 1160 / 3 - 24
    for i, (a, b, col) in enumerate(boxes):
        x = 20 + i * (bw + 36)
        k.rect(x, y, bw, 96, fill="panel", stroke="warm" if i == 0 else "line", width=2 if i == 0 else 1.5)
        k.text(x + 18, y + 38, a, 20, col, weight=600)
        k.text(x + 18, y + 70, b, 17, "sub")
        if i < 2:
            k.arrow(x + bw + 4, y + 48, x + bw + 32, y + 48, "sub", 2.2, 10)
    return k.svg()


# ---- Figure 5: FSRS memory update

FSRS_ALT = ("FSRS memory on a log scale of days. A line's first session sets stability from its grade: 0.21, 1.29, "
            "2.31 or 8.30 days for Again, Hard, Good or Easy. An on-time review of a line at 4 days moves it to 1.0, "
            "10.2, 14.3 or 23.2 days, and its difficulty from 5 to 8.34, 6.67, 4.99 or 3.31.")


def fsrs_update(c, narrow, face=False):
    cols = {1: "alert", 2: "warm", 3: "accent", 4: "violet"}
    if narrow:
        k = Canvas(c, 340, 640, FSRS_ALT)
        lo, hi = math.log10(0.1), math.log10(40)

        def panel(y0, title, sub, pairs, start=None):
            x0, w = 60, 226
            X = lambda d: x0 + (math.log10(d) - lo) / (hi - lo) * w  # noqa: E731
            k.text(10, y0, title, 14.5, "ink", weight=600)
            k.text(10, y0 + 20, sub, 13.5, "sub")
            for d in (0.1, 1, 10, 40):
                k.line(X(d), y0 + 34, X(d), y0 + 34 + 4 * 40, "line", 1, opacity=0.8)
                k.text(X(d), y0 + 34 + 4 * 40 + 18, f"{d:g}", 13.5, "dim", "middle", mono=True)
            if start:
                k.line(X(start), y0 + 30, X(start), y0 + 34 + 4 * 40, "ink", 1.6, dash="4 4")
            for i, (g, name) in enumerate(GRADES):
                yy = y0 + 54 + i * 40
                s, d = pairs[g]
                k.text(10, yy + 5, name, 13.5, cols[g], weight=600)
                if start:
                    k.arrow(X(start), yy, X(s), yy, cols[g], 2.2, 9)
                else:
                    k.circle(X(s), yy, 6, cols[g])
                lab = f"{s:.2f}" if not start else f"{s:.1f}"
                left = start and s < start
                k.text(X(s) + (-8 if left else 10), yy + 5, lab, 13.5, "ink", "end" if left else "start", mono=True)
            return X
        panel(20, "First session: the grade sets S", "S in days, log scale", START)
        panel(290, "Review after 4 days of a line at S 4", "R 0.9, D 5 before; arrows: new S", REVIEW, start=4.0)
        k.text(10, 568, "D after: Again 8.34 · Hard 6.67", 13.5, "sub")
        k.text(10, 588, "Good 4.99 · Easy 3.31", 13.5, "sub")
        k.text(10, 616, "S never falls below 1 day after Again", 13.5, "dim")
        k.text(10, 634, "unless it was already lower.", 13.5, "dim")
        return k.svg()
    if face:  # the review panel alone, enlarged: the title's finding
        k = Canvas(c, 1200, 500, FSRS_ALT)
        lo, hi = math.log10(0.5), math.log10(40)
        x0, w, top, step = 150, 820, 92, 96
        X = lambda d: x0 + (math.log10(d) - lo) / (hi - lo) * w  # noqa: E731
        k.text(x0, 30, "On-time review of a line at S = 4 days (R 0.9, D 5): new stability by grade", 20, "sub")
        for d in (0.5, 1, 2, 5, 10, 20, 40):
            k.line(X(d), top - 16, X(d), top + 3 * step + 26, "line", 1, opacity=0.8)
            k.text(X(d), top + 3 * step + 54, f"{d:g}", 18, "dim", "middle", mono=True)
        k.text(x0 + w, top + 3 * step + 86, "days, log scale", 18, "sub", "end")
        k.line(X(4), top - 26, X(4), top + 3 * step + 26, "ink", 2, dash="4 4")
        k.text(X(4) + 10, top - 30, "4 days before", 18, "ink")
        k.text(x0 + w + 40, top - 30, "D after", 18, "dim")
        for i, (g, name) in enumerate(GRADES):
            yy = top + 20 + i * step
            s1, d1 = REVIEW[g]
            k.text(x0 - 18, yy + 8, name, 23, cols[g], "end", 600)
            k.arrow(X(4), yy, X(s1), yy, cols[g], 5, 16)
            if s1 > 4:
                k.text(X(s1) + 16, yy + 8, f"{s1:.1f} d", 22, "ink", weight=600, mono=True)
            else:
                k.text(X(4) + 16, yy + 8, f"{s1:.1f} d: the one-day floor", 22, "ink", weight=600, mono=True)
            k.text(x0 + w + 40, yy + 8, f"{d1:.2f}", 21, cols[g], weight=600, mono=True)
        return k.svg()
    k = Canvas(c, 1200, 520, FSRS_ALT)
    lo, hi = math.log10(0.1), math.log10(40)

    def panel(x0, w, title, sub, pairs, start=None, show_d=False):
        X = lambda d: x0 + (math.log10(d) - lo) / (hi - lo) * w  # noqa: E731
        k.text(x0, 34, title, 21, "ink", weight=600)
        k.text(x0, 62, sub, 17, "sub")
        top, step = 122, 68
        for d in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 40):
            k.line(X(d), top - 10, X(d), top + 3 * step + 26, "line", 1, opacity=0.8)
            k.text(X(d), top + 3 * step + 50, f"{d:g}", 16, "dim", "middle", mono=True)
        k.text(x0 + w, top + 3 * step + 78, "days, log scale", 16, "sub", "end")
        if start:
            k.line(X(start), top - 22, X(start), top + 3 * step + 26, "ink", 1.8, dash="4 4")
            k.text(X(start) + 8, top - 26, "S = 4 before", 16, "ink", "start")
        for i, (g, name) in enumerate(GRADES):
            yy = top + i * step
            s, d = pairs[g]
            k.text(x0 - 14, yy + 6, name, 18, cols[g], "end", 600)
            if start:
                k.arrow(X(start), yy, X(s), yy, cols[g], 3, 12)
            else:
                k.circle(X(s), yy, 8, cols[g])
            lab = f"{s:.2f}" if not start else f"{s:.1f}"
            right = X(s) < x0 + w - 70
            k.text(X(s) + (14 if right else -14), yy - 10, lab + " d", 17, "ink", "start" if right else "end", 600, mono=True)
            if show_d:
                k.text(x0 + w + 16, yy + 6, f"{d:.2f}", 17, cols[g], mono=True)
        if show_d:
            k.text(x0 + w + 16, top - 28, "D after", 16, "dim")
    panel(90, 380, "First session: the grade sets S", "first grade of a new line", START)
    panel(620, 440, "On-time review of a line at S = 4", "R 0.9 and D 5 before the review", REVIEW, start=4.0, show_d=True)
    k.text(90, 470, "Same-day sessions (under 1 day) use FSRS's short-term update.", 17, "dim")
    k.text(90, 496, "After Again, S never falls below 1 day unless it was already lower.", 17, "dim")
    return k.svg()


# ---- Figure 6: multiplicative versus FSRS memory

MULT_ALT = ("Growth factor of stability after one review in seven cases. Multiplicative memory gives 2.83 to every "
            "clean on-time review and 3.13 to a late one; FSRS memory gives 3.57 for Good, 2.54 for Hard, 5.81 for "
            "Easy, 1.86 for an often-failed line, 5.63 for a late review and 2.75 for a strong line. After a mistake "
            "multiplicative memory keeps 0.30 of S and FSRS memory falls to the one-day floor, 0.25 of S here.")


def multiplicative(c, narrow, face=False):
    fmax = 6.0
    if narrow:
        k = Canvas(c, 340, 690, MULT_ALT)
        x0, w = 14, 300
        X = lambda f: x0 + f / fmax * w  # noqa: E731
        k.rect(10, 6, 14, 14, fill="warm", stroke="none", rx=2)
        k.text(30, 18, "multiplicative", 13.5, "sub")
        k.circle(160, 13, 7, "accent")
        k.text(172, 18, "FSRS memory", 13.5, "sub")
        k.text(10, 44, "new S ÷ old S after one review", 13.5, "dim")
        y = 70
        for lab, det, mf, ff in SCENARIOS:
            k.text(10, y + 4, lab, 14, "ink", weight=600)
            k.text(330, y + 4, det, 13.5, "dim", "end")
            yy = y + 28
            k.line(x0, yy, x0 + w, yy, "line", 1)
            for f in (0, 2, 4, 6):
                k.line(X(f), yy - 5, X(f), yy + 5, "line", 1)
            k.line(X(mf), yy, X(ff), yy, "sub", 1.6)
            k.rect(X(mf) - 6, yy - 6, 12, 12, fill="warm", stroke="none", rx=2)
            k.circle(X(ff), yy, 7, "accent")
            lo_, hi_ = sorted([(mf, "warm"), (ff, "accent")])
            if abs(mf - ff) < 0.5:
                k.text(x0, yy + 22, f"FSRS ×{ff:.2f} · multiplicative ×{mf:.2f}", 13.5, "sub", mono=True)
            else:
                k.text(X(lo_[0]) - 10, yy + 22, f"×{lo_[0]:.2f}", 13.5, lo_[1], "end" if X(lo_[0]) > 60 else "start", mono=True)
                k.text(X(hi_[0]) + 10, yy + 22, f"×{hi_[0]:.2f}", 13.5, hi_[1], "start" if X(hi_[0]) < 270 else "end", mono=True)
            y += 82
        for f in (0, 2, 4, 6):
            k.text(X(f), y - 8, f"×{f}", 13.5, "dim", "middle", mono=True)
        return k.svg()
    k = Canvas(c, 1200, 540, MULT_ALT)
    x0, w = 400, 700
    X = lambda f: x0 + f / fmax * w  # noqa: E731
    top, step = 70, 60
    k.rect(x0, 18, 16, 16, fill="warm", stroke="none", rx=3)
    k.text(x0 + 24, 32, "multiplicative (historical)", 17, "sub")
    k.circle(x0 + 290, 26, 8, "accent")
    k.text(x0 + 304, 32, "FSRS memory (current)", 17, "sub")
    for f in range(0, 7):
        k.line(X(f), top - 4, X(f), top + 6 * step + 24, "line", 1, opacity=0.8)
        k.text(X(f), top + 6 * step + 50, f"×{f}", 17, "dim", "middle", mono=True)
    k.text(x0 + w, top + 6 * step + 80, "new stability ÷ old stability after one review", 17, "sub", "end")
    k.line(X(2.83), top - 12, X(2.83), top + 5 * step + 14, "warm", 2.4 if face else 1.4, dash="4 4")
    if face:
        k.rect(X(2.83) - 70, top + 5 * step + 30, 140, 30, fill="bg", stroke="none", rx=0)
        k.text(X(2.83), top + 5 * step + 52, "one factor for all", 18, "warm", "middle", 600)
    for i, (lab, det, mf, ff) in enumerate(SCENARIOS):
        yy = top + 12 + i * step
        k.text(20, yy + 2, lab, 19, "ink", weight=600)
        if not face:
            k.text(20, yy + 24, det, 16, "dim")
        k.line(X(mf), yy, X(ff), yy, "sub", 2)
        k.rect(X(mf) - 8, yy - 8, 16, 16, fill="warm", stroke="none", rx=3)
        k.circle(X(ff), yy, 9, "accent")
        (a, ca), (b, cb) = sorted([(mf, "warm"), (ff, "accent")])
        if abs(a - b) < 0.35:
            k.text(X(b) + 16, yy + 6, f"FSRS ×{ff:.2f} · multiplicative ×{mf:.2f}", 16, "sub", mono=True)
        else:
            k.text(X(a) - 14, yy + 6, f"×{a:.2f}", 16, ca, "end", mono=True)
            k.text(X(b) + 14, yy + 6, f"×{b:.2f}", 16, cb, "start", mono=True)
    return k.svg()


# ---- Figure 7: the benchmark profiles

PROFILES_ALT = ("Mean first-attempt time against recall R for the three benchmark profiles on a new line: Fast rises "
                "from 827 to 962 ms, Balanced from 1,187 to 1,762 ms and Diligent from 1,815 to 4,691 ms as R falls "
                "from 1 to 0.5. Beside it, each profile's traits.")
PROFILE_COLS = {"blitzer": "warm", "balanced": "accent", "diligent": "violet"}
TRAIT_ROWS = [("baseline", lambda t: f"{t.baseline_ms:.0f} ms"), ("hesitation", lambda t: f"{math.exp(t.mu):.2f} s"),
              ("spread σ", lambda t: f"{t.sigma:.2f}"), ("effort β", lambda t: f"{t.beta:.1f}"),
              ("practice α", lambda t: f"{t.alpha:.2f}"), ("decay C", lambda t: f"{t.C:.2f}")]


def profiles(c, narrow, face=False):
    if face:
        k = Canvas(c, 1200, 520, PROFILES_ALT)
        x0, y0, w, h, fs = 110, 40, 860, 400, 20
    elif narrow:
        k = Canvas(c, 340, 700, PROFILES_ALT)
        x0, y0, w, h, fs = 52, 40, 270, 260, 13.5
    else:
        k = Canvas(c, 1200, 540, PROFILES_ALT)
        x0, y0, w, h, fs = 90, 50, 500, 390, 18
    tmax = 5000.0
    X = lambda r: x0 + (1 - r) / 0.5 * w  # noqa: E731
    Y = lambda t: y0 + h - t / tmax * h  # noqa: E731
    k.rect(x0, Y(T_SLOW_MS), w, Y(T_EASY_MS) - Y(T_SLOW_MS), fill="panel", stroke="none", rx=0)
    for t in (0, 1000, 2000, 3000, 4000, 5000):
        k.line(x0, Y(t), x0 + w, Y(t), "line", 1, opacity=0.7)
        k.text(x0 - 8, Y(t) + fs * .35, f"{t / 1000:g} s", fs, "dim", "end", mono=True)
    for t, lab in [(T_EASY_MS, "fast below 1.5 s"), (T_SLOW_MS, "slow above 3.5 s")]:
        k.line(x0, Y(t), x0 + w, Y(t), "dim", 1.4, dash="5 5")
        if t == T_EASY_MS:
            k.text(x0 + w - 8, Y(t) + fs + 6, lab, fs, "dim", "end")
        else:
            k.text(x0 + 8, Y(t) - 8, lab, fs, "dim")
    for r in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
        k.text(X(r), y0 + h + fs + 8, f"{r:g}", fs, "dim", "middle", mono=True)
    k.text(x0 + w, y0 + h + 2 * fs + 18, "recall R of the move (falling)", fs, "sub", "end")
    k.text(x0 - (44 if narrow else 70), y0 - 18, "mean first-attempt time, new line", fs, "sub")
    for key, name, _ in PROFILES:
        tr = ARCHETYPES[key]
        col = PROFILE_COLS[key]
        pts = [(X(r), Y(time_mean(tr, r, 0))) for r in [1 - i * 0.5 / 40 for i in range(41)]]
        k.path(poly(pts), col, 3.2)
        k.circle(X(1), Y(time_mean(tr, 1, 0)), 5, col)
        k.circle(X(0.5), Y(time_mean(tr, 0.5, 0)), 5, col)
        if not narrow:
            k.text(X(0.5) + 12, Y(time_mean(tr, 0.5, 0)) + 6, f"{fmt(time_mean(tr, 0.5, 0))} ms", 17, col, weight=600, mono=True)
    if narrow:
        y = y0 + h + 70
        cw = 72
        for j, (key, name, _) in enumerate(PROFILES):
            k.text(160 + j * cw, y, name, 14, PROFILE_COLS[key], "middle", 600)
        for i, (lab, f) in enumerate(TRAIT_ROWS):
            yy = y + 26 + i * 26
            k.line(10, yy - 18, 330, yy - 18, "line", 1, opacity=0.6)
            k.text(10, yy, lab, 13.5, "sub")
            for j, (key, name, _) in enumerate(PROFILES):
                tr = ARCHETYPES[key]
                k.text(160 + j * cw, yy, f(tr), 13.5, "ink", "middle", mono=True)
        k.text(10, y + 26 + 6 * 26 + 4, "each spread into 100 players", 13.5, "dim")
        return k.svg()
    if face:
        for key, name, _ in PROFILES:
            tr = ARCHETYPES[key]
            k.text(X(0.5) + 16, Y(time_mean(tr, 0.5, 0)) - 16, name, 20, PROFILE_COLS[key], weight=600)
            k.text(X(1) + 12, Y(time_mean(tr, 1, 0)) + {"blitzer": 26, "balanced": -14, "diligent": -22}[key],
                   f"{fmt(time_mean(tr, 1, 0))} ms", 18, PROFILE_COLS[key], mono=True)
        k.text(X(0.62), Y(4300), "Diligent: effort 2.2 multiplies", 19, "violet", "end", 600)
        k.text(X(0.62), Y(4300) + 24, "hesitation by 3.0 at R 0.5", 19, "violet", "end", 600)
        return k.svg()
    # trait grid
    gx, gy = 740, 60
    cw = 108
    for j, (key, name, alt) in enumerate(PROFILES):
        k.text(gx + 200 + j * cw, gy, name, 20, PROFILE_COLS[key], "middle", 600)
        k.text(gx + 200 + j * cw, gy + 22, alt, 16, "dim", "middle")
    for i, (lab, f) in enumerate(TRAIT_ROWS):
        yy = gy + 70 + i * 48
        k.line(gx, yy - 30, gx + 450, yy - 30, "line", 1, opacity=0.7)
        k.text(gx, yy, lab, 18, "sub")
        for j, (key, name, _) in enumerate(PROFILES):
            k.text(gx + 200 + j * cw, yy, f(ARCHETYPES[key]), 18, "ink", "middle", 600, mono=True)
    yy = gy + 70 + len(TRAIT_ROWS) * 48
    k.line(gx, yy - 30, gx + 450, yy - 30, "line", 1, opacity=0.7)
    k.text(gx, yy, "Each profile is spread into", 18, "ink", weight=600)
    k.text(gx, yy + 26, "100 players with their own traits.", 18, "sub")
    for key, name, _ in PROFILES:
        tr = ARCHETYPES[key]
        k.text(X(1) + 12, Y(time_mean(tr, 1, 0)) + {"blitzer": 24, "balanced": -14, "diligent": -22}[key],
               f"{fmt(time_mean(tr, 1, 0))} ms", 16, PROFILE_COLS[key], "start", mono=True)
    return k.svg()


# ---- Figure 8: the collection policy

POLICY_ALT = ("Left: one active day of a synthetic player, starting between 0.3 and 0.7 of the day: due reviews "
              "oldest first up to a budget of 8 to 30, then 1 to 3 new lines, each a Learning session followed 3 "
              "minutes later by a test review. Right: intervals without noise after repeated Hard, Good and Easy "
              "reviews: Good grows 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap.")


def policy(c, narrow, face=False):
    gcols = {2: "warm", 3: "accent", 4: "violet"}
    gname = {2: "Hard ×1.2", 3: "Good ×2.5", 4: "Easy ×3.5"}

    def day(k, x, y, w, fs, big):
        k.text(x, y, "ONE ACTIVE DAY", fs - (2 if big else 0), "dim", weight=600, mono=True)
        k.text(x, y + fs + 10, "attends with its own chance 0.50–0.95", fs, "sub")
        y += fs * 2 + 26
        steps = [("starts at 0.3–0.7 of the day", None, "line"),
                 ("due reviews, oldest first", "up to its budget of 8–30", "accent"),
                 ("new line: Learning, arrows shown", "1–3 new lines per day", "violet"),
                 ("3 minutes later: test review", "no arrows, graded", "violet"),
                 ("1 minute between sessions", None, "line")]
        for i, (a, b, col) in enumerate(steps):
            hh = fs * 3.2 if b else fs * 2.0
            k.rect(x + 18, y, w - 18, hh, fill="panel", stroke=col if col != "line" else "line", width=2 if col != "line" else 1.2)
            k.text(x + 32, y + fs + 6, a, fs, "ink", weight=600 if b else 400)
            if b:
                k.text(x + 32, y + 2 * fs + 12, b, fs - (1 if big else 0), "sub")
            k.circle(x + 6, y + hh / 2, 5, col if col != "line" else "dim")
            if i < len(steps) - 1:
                k.line(x + 6, y + hh / 2 + 6, x + 6, y + hh + 10 + fs, "line", 2)
            y += hh + 10
        return y

    def chart(k, x0, y0, w, h, fs, narrow_):
        lo, hi = 0.0, math.log10(365)
        X = lambda i: x0 + (i - 1) / 7 * w  # noqa: E731
        Y = lambda d: y0 + h - (math.log10(d) - lo) / (hi - lo) * h  # noqa: E731
        k.text(x0 - (40 if narrow_ else 56), y0 - 20, "NEXT INTERVAL, WITHOUT NOISE", fs - (0 if narrow_ else 2), "dim", weight=600, mono=True)
        for d in (1, 2, 5, 10, 30, 100, 365):
            k.line(x0, Y(d), x0 + w, Y(d), "line", 1, opacity=0.7)
            k.text(x0 - 8, Y(d) + fs * .35, f"{d:g}", fs, "dim", "end", mono=True)
        for i in range(1, 9):
            k.text(X(i), y0 + h + fs + 8, str(i), fs, "dim", "middle", mono=True)
        k.text(x0 + w, y0 + h + 2 * fs + 18, "review number, same grade each time", fs, "sub", "end")
        # noise band around Good
        up = [(X(i + 1), Y(min(365, d * math.exp(CFG.interval_noise_sigma)))) for i, d in enumerate(LADDER[3])]
        dn = [(X(i + 1), Y(d * math.exp(-CFG.interval_noise_sigma))) for i, d in enumerate(LADDER[3])]
        k.path(poly(up + dn[::-1]) + "Z", "none", 0, "accent", opacity=0.12)
        k.line(x0, Y(365), x0 + w, Y(365), "alert", 1.6, dash="6 5")
        k.text(x0 + 6, Y(365) + fs + 4, "cap 365 days", fs, "alert")
        k.line(x0, Y(1), x0 + w, Y(1), "sub", 1.6, dash="2 5")
        k.text(x0 + w, Y(1) - 8, "Again: back to 1 day", fs, "sub", "end")
        for g in (2, 3, 4):
            pts = [(X(i + 1), Y(d)) for i, d in enumerate(LADDER[g])]
            k.path(poly(pts), gcols[g], 3)
            for p in pts:
                k.circle(p[0], p[1], 4.5, gcols[g])
        labels = {2: (X(8), Y(LADDER[2][-1]) - 12), 3: (X(4) + 10, Y(LADDER[3][3]) + fs + 12), 4: (X(3) - 12, Y(LADDER[4][2]) - 12)}
        if face:
            labels[3] = (X(6) + 14, Y(LADDER[3][5]) + 50)
        for g in (2, 3, 4):
            lx, ly = labels[g]
            k.text(lx, ly, gname[g], fs, gcols[g], "end" if g != 3 else "start", 600)
        if face:
            for i, d in enumerate(LADDER[3][:6]):
                k.text(X(i + 1) + 12, Y(d) + 20, f"{d:g}" if d < 10 else f"{d:.1f}", 16, "accent", weight=600, mono=True)
        return Y

    if narrow:
        k = Canvas(c, 340, 790, POLICY_ALT)
        y = day(k, 10, 20, 320, 13.5, False)
        chart(k, 50, y + 50, 270, 250, 13.5, True)
        return k.svg()
    k = Canvas(c, 1200, 540, POLICY_ALT)
    day(k, 20, 30, 440, 18, True)
    chart(k, 600, 60, 560, 370, 18, False)
    k.text(600, 520, "shaded: the middle two thirds of the noise around Good (×0.70 to ×1.42)", 16, "dim")
    return k.svg()


FIGURES = {
    "anatomy": (anatomy, ["ml/tempo_ml/simulator/clients.py", "ml/tempo_ml/simulator/practice.py",
                          "ml/tempo_ml/simulator/generate.py"]),
    "memory": (memory, ["ml/tempo_ml/simulator/memory/state.py", "docs/topics/synthetic-clients/record.md"]),
    "latency": (latency, ["ml/tempo_ml/simulator/recall.py", "ml/tempo_ml/simulator/clients.py",
                          "ml/tempo_ml/simulator/grading.py"]),
    "session": (session, ["ml/tempo_ml/simulator/recall.py", "ml/tempo_ml/simulator/grading.py",
                          "ml/tempo_ml/simulator/memory/fsrs.py", "docs/topics/synthetic-clients/record.md"]),
    "fsrs-update": (fsrs_update, ["ml/tempo_ml/simulator/memory/fsrs.py", "ml/tempo_ml/fsrs/model.py"]),
    "multiplicative": (multiplicative, ["ml/tempo_ml/simulator/memory/fsrs.py", "ml/tempo_ml/fsrs/model.py",
                                        "docs/topics/synthetic-clients/record.md"]),
    "profiles": (profiles, ["ml/tempo_ml/simulator/clients.py", "ml/tempo_ml/simulator/recall.py",
                            "ml/tempo_ml/simulator/grading.py"]),
    "policy": (policy, ["ml/tempo_ml/simulator/practice.py", "ml/configs/fsrs-memory.json"]),
}


def outputs():
    out = {}
    for name, (draw, inputs) in FIGURES.items():
        for layout in ("", "-face", "-narrow"):
            base = FIGDIR / f"{PREFIX}{name}{layout}.svg"
            for theme in ("dark", "light"):
                svg = draw(palette(theme), layout == "-narrow", face=layout == "-face")
                out[variant_path(base, theme)] = (svg, inputs)
    return out


def manifest_entries(files):
    entries = {}
    for path, (_, inputs) in files.items():
        entries[path.name] = {
            "script": SCRIPT,
            "inputs": inputs,
            "generation": ("Computed from the simulator's code and the topic record's stated values; "
                           "no simulator run and no random draw. Chapter (wide), slide-face (-face) and narrow "
                           "layouts, dark and light themes."),
        }
    return entries


def main(argv):
    check_only = "--check" in argv
    files = outputs()
    manifest_path = FIGDIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    stale = [p for p in manifest if p.startswith(PREFIX) and FIGDIR / p not in files]
    new_manifest = {k: v for k, v in manifest.items() if not k.startswith(PREFIX)}
    new_manifest.update(manifest_entries(files))
    manifest_text = json.dumps(new_manifest, indent=2, ensure_ascii=False) + "\n"
    if check_only:
        bad = [str(p.relative_to(ROOT)) for p, (svg, _) in files.items() if not p.is_file() or p.read_text() != svg]
        if manifest_path.read_text() != manifest_text:
            bad.append(str(manifest_path.relative_to(ROOT)))
        bad += [f"stale manifest entry {name}" for name in stale]
        if bad:
            print("out of date:\n  " + "\n  ".join(bad))
            return 1
        print(f"{len(files)} figures up to date")
        return 0
    for p, (svg, _) in files.items():
        p.write_text(svg)
    manifest_path.write_text(manifest_text)
    print(f"wrote {len(files)} figures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
