"""Figures for the weight-space programming page and record.

Writes the inline SVG figures into the marked regions of ``index.md``
(``<!-- wsp-figure: NAME -->`` ... ``<!-- /wsp-figure -->``) and the
standalone workflow figure ``docs/figures/weight-space-programming.svg``. Every value drawn is design
arithmetic stated in ``weight-space-programming.md`` (the one-neuron example)
or a fact of the FSRS fitting record; no measured data is drawn.

Run from the repository root:

    python docs/topics/weight-space-programming/figures.py          # write
    python docs/topics/weight-space-programming/figures.py --check  # fail if stale

Colours are the kit's dark figure palette (``.docs-kit/tooling/figure_themes.py``),
written as literal values on groups so a figure renders the same inline, in an
extracted deck and as an image. Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAGE = HERE / "index.md"
FIG_DIR = ROOT / "docs" / "figures"

INK, SUB, DIM, LINE, PANEL, BG = "#e6edf3", "#a9b4c2", "#7d8896", "#2f3b4a", "#121a24", "#0d1117"
ACC, VIOLET, BLUE, ALERT, WARM = "#39d2c0", "#bc8cff", "#79c0ff", "#ff7b72", "#ffa657"
EDGE, ACC_FILL = "#56657a", "#10302e"
TINT = {ACC: ACC_FILL, VIOLET: "#231a36", BLUE: "#14263a"}
SANS, MONO = "IBM Plex Sans, system-ui, sans-serif", "IBM Plex Mono, monospace"


def n(v: float) -> str:
    """A coordinate rounded to a whole pixel."""
    return str(int(round(v)))


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def g(attrs: str, *children: str) -> str:
    return f"<g {attrs}>" + "".join(children) + "</g>"


def t(x, y, s, extra=""):
    return f'<text x="{n(x)}" y="{n(y)}"{(" " + extra) if extra else ""}>{s}</text>'


def arrow(x1, y1, x2, y2, color=DIM, width=2.5, head=9):
    """A horizontal or vertical arrow ending at (x2, y2), with a drawn head (no marker defs)."""
    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    bx, by = x2 - dx * head * 1.4, y2 - dy * head * 1.4
    px, py = -dy * head * 0.75, dx * head * 0.75
    return (f'<path d="M{n(x1)} {n(y1)}L{n(bx)} {n(by)}" stroke="{color}" stroke-width="{width}"/>'
            f'<path d="M{n(x2)} {n(y2)}L{n(bx + px)} {n(by + py)}L{n(bx - px)} {n(by - py)}Z" fill="{color}"/>')


def svg(w, h, label, body, cls="wsp-fig-svg", title=None, standalone=False):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"' if standalone
            else f'<svg class="{cls}"')
    a11y = f'role="img" aria-label="{esc(label)}"'
    inner = body
    if standalone:
        inner = f"<title>{esc(title or label)}</title><desc>{esc(label)}</desc><rect width=\"{w}\" height=\"{h}\" rx=\"16\" fill=\"{BG}\"/>" + body
    return f'{head} viewBox="0 0 {w} {h}" {a11y} font-family="{SANS}">{inner}</svg>'


class Plot:
    def __init__(self, w, h, xr, yr, margins):
        self.w, self.h = w, h
        (self.x0, self.x1), (self.y0, self.y1) = xr, yr
        self.L, self.R, self.T, self.B = margins

    def x(self, v):
        return self.L + (v - self.x0) / (self.x1 - self.x0) * (self.w - self.L - self.R)

    def y(self, v):
        return self.T + (self.y1 - v) / (self.y1 - self.y0) * (self.h - self.T - self.B)

    def path(self, pts):
        return "M" + "L".join(f"{n(self.x(a))} {n(self.y(b))}" for a, b in pts)

    def axes(self, xt, yt, fs, xlabel, ylabel):
        grid = "".join(f"M{n(self.x(v))} {self.T}V{self.h - self.B}" for v in xt)
        grid += "".join(f"M{self.L} {n(self.y(v))}H{self.w - self.R}" for v in yt)
        zero = ""
        if self.y0 <= 0 <= self.y1:
            zero += f"M{self.L} {n(self.y(0))}H{self.w - self.R}"
        if self.x0 <= 0 <= self.x1:
            zero += f"M{n(self.x(0))} {self.T}V{self.h - self.B}"
        ticks = "".join(t(self.x(v), self.h - self.B + fs + 6, minus(v)) for v in xt)
        yticks = "".join(t(self.L - 10, self.y(v) + fs * 0.35, minus(v)) for v in yt)
        return (f'<path d="{grid}" stroke="{LINE}"/><path d="{zero}" stroke="{EDGE}" stroke-width="1.5"/>'
                + g(f'fill="{DIM}" font-size="{fs}" font-family="{MONO}" text-anchor="middle"', ticks)
                + g(f'fill="{DIM}" font-size="{fs}" font-family="{MONO}" text-anchor="end"', yticks)
                + g(f'fill="{SUB}" font-size="{fs}"',
                    (t(self.w - self.R, self.h - self.B - 10, xlabel, 'text-anchor="end"') if xlabel else ""),
                    t(self.L + 10, self.T + fs, ylabel)))

    def dots(self, pts, color, r=8):
        return g(f'fill="{BG}" stroke="{color}" stroke-width="3"',
                 *(f'<circle cx="{n(self.x(a))}" cy="{n(self.y(b))}" r="{r}"/>' for a, b in pts))


def minus(v) -> str:
    return str(v).replace("-", "−")


# ---- Face of chapter "concept": one neuron and its two parameter slots ----
def neuron():
    node = f'fill="{PANEL}" stroke="{EDGE}" stroke-width="2"'
    param = f'fill="{ACC_FILL}" stroke="{ACC}" stroke-width="2.5"'
    body = (
        g(node, '<circle cx="56" cy="190" r="34"/><circle cx="334" cy="190" r="40"/>',
          '<rect x="414" y="150" width="112" height="80" rx="10"/><circle cx="596" cy="190" r="32"/>')
        + g(param, '<rect x="150" y="162" width="96" height="56" rx="10"/><rect x="286" y="40" width="96" height="56" rx="10"/>')
        + arrow(92, 190, 148, 190) + arrow(246, 190, 292, 190) + arrow(334, 96, 334, 148)
        + arrow(374, 190, 412, 190) + arrow(526, 190, 562, 190)
        + f'<path d="M430 208H468L510 168" stroke="{INK}" stroke-width="3" fill="none" stroke-linejoin="round"/>'
        + g(f'fill="{INK}" font-size="32" font-weight="600" text-anchor="middle"',
            t(56, 201, "x"), t(334, 202, "+"), t(596, 201, "y"))
        + g(f'fill="{ACC}" font-size="28" font-weight="600" text-anchor="middle" font-family="{MONO}"',
            t(198, 199, "× w"), t(334, 77, "b"))
        + g(f'fill="{DIM}" font-size="26" text-anchor="middle"',
            t(56, 264, "input"), t(470, 264, "ReLU"), t(596, 264, "output"))
        + g(f'fill="{ACC}" font-size="26"', t(198, 142, "weight", 'text-anchor="middle"'), t(396, 76, "bias"))
        + f'<text x="320" y="330" font-size="30" fill="{INK}" text-anchor="middle" font-family="{MONO}">y = max(0, '
          f'<tspan fill="{ACC}" font-weight="600">w</tspan>·x + <tspan fill="{ACC}" font-weight="600">b</tspan>)</text>')
    label = ("One ReLU neuron: the input x is multiplied by the weight w, the bias b is added, and ReLU turns a negative "
             "sum into zero, giving y = max(0, w·x + b). The weight and the bias are the two parameters a weight-space "
             "programmer reads, fixes or writes.")
    return svg(640, 360, label, body)


# ---- Figure 1: the same parameters in two computations ----
def same_params(kind):
    P = Plot(480, 340, (0, 6), (-2, 4), (58, 18, 22, 46))
    relu = kind == "relu"
    color = ACC if relu else WARM
    pts = [(1, 0), (2, 0), (5, 3)] if relu else [(1, -1), (2, 0), (5, 3)]
    line = P.path([(0, 0), (2, 0), (6, 4)] if relu else [(0, -2), (6, 4)])
    labels = []
    for a, b in pts:
        if a == 5:
            labels.append(t(P.x(a) - 12, P.y(b) - 12, f"({a}, {minus(b)})", 'text-anchor="end"'))
        elif relu and a == 1:
            labels.append(t(P.x(a), P.y(b) - 16, f"({a}, {minus(b)})", 'text-anchor="middle"'))
        else:
            labels.append(t(P.x(a) + 12, P.y(b) + 24, f"({a}, {minus(b)})"))
    body = (P.axes([0, 2, 4, 6], [-2, 0, 2, 4], 20, "input x", "output")
            + f'<path d="{line}" stroke="{color}" stroke-width="4" fill="none" stroke-linejoin="round"/>'
            + P.dots(pts, color, 7)
            + g(f'fill="{INK}" font-size="20" font-family="{MONO}"', *labels)
            + t(P.x(0) + 12, P.y(2.6), "max(0, 1·x − 2)" if relu else "1·x − 2",
                f'fill="{color}" font-size="22" font-weight="600" font-family="{MONO}"'))
    label = ("Plot of max(0, 1·x − 2): zero up to input 2, then rising with slope 1; it passes (1, 0), (2, 0) and (5, 3)."
             if relu else
             "Plot of 1·x − 2 without an activation: a straight line through (1, −1), (2, 0) and (5, 3), negative below input 2.")
    return svg(480, 340, label, body)


# ---- Face of chapter "worked-example": the written neuron as a function ----
def hinge():
    P = Plot(640, 440, (-1, 6), (-3, 4), (70, 18, 24, 54))
    body = (P.axes([0, 1, 2, 3, 4, 5, 6], [-2, 0, 2, 4], 26, "input x", "output y")
            + f'<path d="{P.path([(-1, -3), (2, 0)])}" stroke="{DIM}" stroke-width="2.5" stroke-dasharray="8 7" fill="none"/>'
            + f'<path d="{P.path([(-1, 0), (2, 0), (6, 4)])}" stroke="{ACC}" stroke-width="5" fill="none" stroke-linejoin="round"/>'
            + f'<circle cx="{n(P.x(1))}" cy="{n(P.y(-1))}" r="6" fill="{DIM}"/>'
            + arrow(P.x(1), P.y(-1) - 10, P.x(1), P.y(0) + 12, DIM, 2, 7)
            + f'<path d="{P.path([(3, 1), (4, 1), (4, 2)])}" stroke="{INK}" stroke-width="2" fill="none"/>'
            + f'<circle cx="{n(P.x(2))}" cy="{n(P.y(0))}" r="15" fill="none" stroke="{ACC}" stroke-width="2" stroke-dasharray="4 4"/>'
            + P.dots([(1, 0), (2, 0), (5, 3)], ACC)
            + g(f'font-size="26" font-family="{MONO}"',
                t(P.x(0.3), P.y(-2.75), "1·x − 2 before ReLU", f'fill="{DIM}" font-family="{SANS}"'),
                t(P.x(1) + 14, P.y(-1) + 9, "−1 → 0", f'fill="{SUB}"'),
                t(P.x(3.5), P.y(1) + 28, "1", f'fill="{INK}" text-anchor="middle"'),
                t(P.x(4) + 10, P.y(1.5) + 9, "1", f'fill="{INK}"'),
                t(P.x(4.85), P.y(3.3), "(5, 3)", f'fill="{INK}" text-anchor="end"'))
            + g(f'fill="{ACC}" font-size="26" font-weight="600" text-anchor="end"',
                t(P.x(2.95), P.y(2.15), "slope = w = 1"), t(P.x(1.85), P.y(0.42), "hinge at x = −b = 2")))
    label = ("Plot of the written neuron y = max(0, 1·x − 2). A dashed line shows 1·x − 2 before ReLU; ReLU turns its "
             "negative part into zero, so input 1 gives 0 instead of −1. The output stays zero up to the hinge at input 2, "
             "which the bias −2 places, then rises with slope 1, which the weight 1 sets. Checked points: (1, 0), (2, 0) and (5, 3).")
    return svg(640, 440, label, body)


# ---- Figure 2: what each parameter does ----
def family():
    P = Plot(520, 384, (0, 6), (0, 6), (50, 14, 16, 74))
    body = (P.axes([0, 1, 2, 3, 4, 5, 6], [0, 2, 4, 6], 22, "", "output y")
            + t(P.x(3), 374, "input x", f'fill="{SUB}" font-size="22" text-anchor="middle"')
            + f'<path d="{P.path([(0, 0), (6, 6)])}" stroke="{BLUE}" stroke-width="3" fill="none" stroke-dasharray="10 6"/>'
            + f'<path d="{P.path([(0, 0), (2, 0), (5, 6)])}" stroke="{VIOLET}" stroke-width="3" fill="none" stroke-dasharray="3 5" stroke-linecap="round"/>'
            + f'<path d="{P.path([(0, 0), (2, 0), (6, 4)])}" stroke="{ACC}" stroke-width="5" fill="none" stroke-linejoin="round"/>'
            + P.dots([(3, 2)], VIOLET, 7)
            + g('font-size="22"',
                t(P.x(3.1), P.y(4.6), "w = 1, b = 0", f'fill="{BLUE}" font-weight="600" font-family="{MONO}" text-anchor="end"'),
                t(P.x(3.1), P.y(4.6) + 26, "hinge at 0", f'fill="{SUB}" text-anchor="end"'),
                t(P.x(4.55), P.y(5.6), "w = 2, b = −4", f'fill="{VIOLET}" font-weight="600" font-family="{MONO}" text-anchor="end"'),
                t(P.x(3.2), P.y(0.5), "2 at input 3", f'fill="{VIOLET}"'),
                t(P.x(5.95), P.y(0.95), "w = 1, b = −2", f'fill="{ACC}" font-weight="600" font-family="{MONO}" text-anchor="end"'),
                t(P.x(5.95), P.y(0.95) + 26, "the rule", f'fill="{ACC}" text-anchor="end"'))
            + f'<path d="M{n(P.x(3) + 5)} {n(P.y(2) + 6)}L{n(P.x(3.25))} {n(P.y(0.5) - 22)}" stroke="{VIOLET}" stroke-width="1.5"/>')
    label = ("Three ReLU neurons max(0, w·x + b). Weight 1 with bias 0 (dashed blue) has its hinge at 0. Weight 2 with "
             "bias −4 (dotted violet) keeps the hinge at 2 but rises twice as fast, giving 2 at input 3. Only weight 1 "
             "with bias −2 (solid) matches the rule: zero up to 2, then the excess.")
    return svg(520, 384, label, body)


# ---- Face of "writing-versus-fitting" and Figure 4: three ways to obtain parameters ----
LANES = {
    "write": (ACC, "Write the parameters", "this page's one-neuron example",
              ["rule: zero up to 2, then the excess", "w = 1,  b = −2", "outputs 0, 0, 3 at inputs 1, 2, 5",
               "matches the rule at the checked inputs"], ["reason", "run", "compare"], 1,
              "Writing: from the rule 'zero up to 2, then the excess', reasoning gives weight 1 and bias −2 directly; "
              "running the neuron gives 0, 0 and 3 at inputs 1, 2 and 5, which matches the rule at those inputs."),
    "fit": (VIOLET, "Fit the parameters", "how Tempo obtains FSRS weights",
            ["examples: synthetic review histories", "loss: binary cross-entropy", "L-BFGS-B adjusts the 21 weights",
             "fitted weights; optimum not guaranteed"], ["predict", "step", "stop"], 2,
            "Fitting, as Tempo does for FSRS: synthetic review histories feed a binary cross-entropy loss; L-BFGS-B "
            "adjusts the 21 weights and repeats until it stops; the fitted weights carry no guarantee of a global optimum."),
    "gen": (BLUE, "Generate the parameters", "a trained parameter-generating network",
            ["inputs, such as a history", "generator network", "parameters for the target model",
             "the generator was itself fitted first"], ["feed", "output", ""], 2,
            "Generating: inputs such as a history feed a generator network that outputs parameters for the target "
            "model; the generator itself was fitted on data first."),
}


def lane(kind):
    tone, head, sub, boxes, steps, key, label = LANES[kind]
    ys = [96, 214, 332, 450]
    rects, texts = [], []
    for i, (y, b) in enumerate(zip(ys, boxes)):
        held = kind == "gen" and i == 3
        if i == key:
            rects.append(f'<rect x="24" y="{y}" width="472" height="58" rx="10" fill="{TINT[tone]}" stroke="{tone}" stroke-width="2.5"/>')
            mono = kind == "write"
            texts.append(t(260, y + (40 if mono else 37), b,
                           f'fill="{tone if mono else INK}" font-size="{28 if mono else 22}" font-weight="600"'
                           + (f' font-family="{MONO}"' if mono else "")))
        else:
            style = f'fill="none" stroke="{DIM}" stroke-dasharray="7 6"' if held else f'fill="{PANEL}" stroke="{EDGE}"'
            rects.append(f'<rect x="24" y="{y}" width="472" height="58" rx="10" {style} stroke-width="1.5"/>')
            texts.append(t(260, y + 37, b))
    arrows, words = [], []
    for i, word in enumerate(steps):
        if not word:
            continue
        y1, y2 = ys[i] + 58, ys[i + 1]
        arrows.append(arrow(260, y1 + 4, 260, y2 - 4))
        words.append(t(276, (y1 + y2) / 2 + 8, word))
    loop = ""
    if kind == "fit":
        loop = (f'<path d="M496 361H514V243H508" stroke="{tone}" stroke-width="2.5" fill="none"/>'
                + f'<path d="M498 243L510 236L510 250Z" fill="{tone}"/>'
                + t(440, 302, "repeat", f'fill="{tone}" font-size="22" font-weight="600" font-family="{MONO}" text-anchor="end"'))
    body = (t(24, 38, head, f'fill="{tone}" font-size="26" font-weight="600"')
            + t(24, 70, sub, f'fill="{SUB}" font-size="22"')
            + "".join(rects) + "".join(arrows) + loop
            + g(f'fill="{SUB}" font-size="22" text-anchor="middle"', *texts)
            + g(f'fill="{DIM}" font-size="22" font-family="{MONO}"', *words))
    return svg(520, 520, label, body)


# ---- Chapter "workflow": wide and stacked layouts; a standalone file for the record ----
WF_LABEL = ("A goal and a known architecture inform reasoning about weights and biases, which the writer then writes "
            "directly, without gradient training of the target during the edit. The written network is executed and "
            "checked on new cases. A passing check meets the goal; a failing check sends the writer back to reasoning, "
            "and repeating that loop is a search that needs its own evaluation.")


def wf_node(x, y, w, h, title, lines, accent, tsize, ssize, lh):
    block = tsize + 8 + len(lines) * lh
    ty = y + (h - block) / 2 + tsize
    cx = x + w / 2
    rect = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{ACC_FILL}" stroke="{ACC}" stroke-width="2.5"/>'
            if accent else f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="#3c4a5c" stroke-width="1.5"/>')
    title_el = t(cx, ty, title, f'font-size="{tsize}" font-weight="600" fill="{ACC if accent else INK}"')
    subs = "".join(t(cx, ty + 8 + (i + 1) * lh, line, f'font-size="{ssize}" fill="{SUB}"') for i, line in enumerate(lines))
    return rect + g('text-anchor="middle"', title_el, subs)


def workflow_wide(standalone=False):
    steps = [("Goal", ["inputs and", "outputs wanted"], False),
             ("Architecture", ["layers,", "activations and", "I/O meanings"], False),
             ("Reason", ["about weights", "and biases"], False),
             ("Write", ["weights and", "biases directly"], True),
             ("Execute, check", ["run the network", "on new cases"], False)]
    xs, w, y, h = [10, 232, 454, 676, 898], 200, 110, 150
    parts = [wf_node(x, y, w, h, a, b, c, 24, 21, 26) for (a, b, c), x in zip(steps, xs)]
    parts += [arrow(xs[i] + w + 2, y + h / 2, xs[i + 1] - 2, y + h / 2) for i in range(4)]
    parts.append(arrow(1100, 185, 1116, 185, ACC))
    parts.append(f'<circle cx="1150" cy="185" r="32" fill="{ACC_FILL}" stroke="{ACC}" stroke-width="2.5"/>'
                 f'<path d="M1135 186l10 10 19-22" stroke="{ACC}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    brackets = "".join(f"M{a} 86V72H{b}V86" for a, b in [(10, 432), (454, 876), (898, 1098)])
    parts.append(f'<path d="{brackets}" stroke="{DIM}" stroke-width="1.5" fill="none"/>')
    parts.append(g(f'fill="{SUB}" font-size="21" font-family="{MONO}" text-anchor="middle"',
                   t(221, 60, "what the writer needs"), t(665, 60, "the edit · no gradient training"), t(998, 60, "the evidence")))
    parts.append(f'<path d="M998 260V318H554V276" stroke="{ALERT}" stroke-width="2.5" fill="none" stroke-dasharray="7 6"/>'
                 f'<path d="M554 264L547 278L561 278Z" fill="{ALERT}"/>')
    parts.append(g('font-size="21" text-anchor="middle"',
                   t(1150, 246, "goal met", f'fill="{ACC}" font-weight="600"'),
                   t(776, 354, "check fails: revise and write again", f'fill="{ALERT}"'),
                   t(776, 384, "repeated tries are a search and need their own evaluation", f'fill="{SUB}"')))
    return svg(1200, 410, WF_LABEL, "".join(parts), "wsp-fig-svg wsp-wide", "Weight-space programming workflow", standalone)


def workflow_tall(standalone=False):
    steps = [("Goal", ["inputs and outputs wanted"], False),
             ("Architecture", ["layers, activations, meanings"], False),
             ("Reason", ["about weights and biases"], False),
             ("Write", ["weights and biases directly"], True),
             ("Execute, check", ["run the network on new cases"], False)]
    ys, x, w, h = [20, 140, 260, 380, 500], 20, 340, 88
    parts = [wf_node(x, y, w, h, a, b, c, 22, 18, 24) for (a, b, c), y in zip(steps, ys)]
    parts += [arrow(190, ys[i] + h + 2, 190, ys[i + 1] - 2) for i in range(4)]
    parts.append(arrow(190, 590, 190, 620, ACC))
    parts.append(f'<rect x="110" y="622" width="160" height="48" rx="24" fill="{ACC_FILL}" stroke="{ACC}" stroke-width="2.5"/>')
    parts.append(f'<path d="M362 544H398V304H376" stroke="{ALERT}" stroke-width="2.5" fill="none" stroke-dasharray="7 6"/>'
                 f'<path d="M364 304L378 297L378 311Z" fill="{ALERT}"/>')
    parts.append(g('font-size="18"',
                   t(190, 653, "goal met", f'fill="{ACC}" font-size="20" font-weight="600" text-anchor="middle"'),
                   t(20, 712, "Dashed: a failed check sends the writer", f'fill="{ALERT}"'),
                   t(20, 736, "back to reasoning.", f'fill="{ALERT}"'),
                   t(20, 768, "Repeated tries are a search.", f'fill="{SUB}"')))
    label = ("Stacked workflow: goal, architecture, reasoning about weights and biases, writing them directly, then "
             "executing and checking on new cases. A passing check meets the goal; a failing check sends the writer back "
             "to reasoning, and repeated tries are a search.")
    return svg(420, 800, label, "".join(parts), "wsp-fig-svg wsp-tall", "Weight-space programming workflow", standalone)


def page_figures() -> dict[str, str]:
    return {
        "neuron": neuron(),
        "same-parameters": f'<div class="wsp-fig">{same_params("relu")}</div>\n<div class="wsp-fig">{same_params("linear")}</div>',
        "hinge": hinge(),
        "parameter-roles": family(),
        "workflow": workflow_wide() + workflow_tall(),
        "lanes-face": f'<figure class="wsp-fig">{lane("write")}</figure>\n<figure class="wsp-fig">{lane("fit")}</figure>',
        "lanes": "\n".join(f'<div class="wsp-fig">{lane(k)}</div>' for k in ("write", "fit", "gen")),
    }


REGION = re.compile(r"(<!-- wsp-figure: ([\w-]+) -->\n)(.*?)(\n<!-- /wsp-figure -->)", re.S)


def render_page(text: str, figs: dict[str, str]) -> str:
    seen = set()

    def fill(m):
        name = m.group(2)
        if name not in figs:
            raise SystemExit(f"index.md names an unknown figure region: {name}")
        seen.add(name)
        return m.group(1) + figs[name] + m.group(4)

    out = REGION.sub(fill, text)
    unused = sorted(set(figs) - seen)
    if unused:
        raise SystemExit(f"figure regions missing from index.md: {', '.join(unused)}")
    return out


def outputs() -> dict[Path, str]:
    return {
        PAGE: render_page(PAGE.read_text(encoding="utf-8"), page_figures()),
        FIG_DIR / "weight-space-programming.svg": workflow_wide(True) + "\n",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="fail when a written file differs from the generated one")
    args = ap.parse_args()
    stale = []
    for path, text in outputs().items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old == text:
            continue
        if args.check:
            stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT).as_posix()}")
    if stale:
        print("stale, rerun figures.py: " + ", ".join(stale), file=sys.stderr)
        return 1
    if args.check:
        print("weight-space programming figures are current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
