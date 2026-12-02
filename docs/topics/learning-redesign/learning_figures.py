"""Draw the boards and graphs of the Learning proposal pages.

Each Learning page (`docs/topics/learning-*/index.md` and
`docs/topics/learning-redesign/index.md`) marks a figure with a pair of
comments, `<!-- fig:NAME -->` and `<!-- /fig -->`; this script writes the
inline SVG or HTML between them.

- Boards reuse the drawing functions and the piece images of
  `docs/topics/app-practice/board_figures.py`.
- The Alekhine graphs use the catalog lines 982-996 of the Alekhine Defense
  family in `backend/tempo_demo.sqlite`; this script checks their moves.
- The Caro-Kann batch graph is an illustration: its percentages are invented
  and the page says so.
- The memory chart is an illustration of shapes from memory research, not
  measured data; the page says so.
- The main-line tree uses game counts read from the 365chess opening explorer.

Run from the repository root:

    python docs/topics/learning-redesign/learning_figures.py          # write
    python docs/topics/learning-redesign/learning_figures.py --check  # compare only

`--check` exits 1 when a page differs from what the script would write.
"""

import html
import importlib.util
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOPICS = ROOT / "docs/topics"
PAGES = ["learning-why", "learning-repertoire", "learning-opening-tree", "learning-redesign",
         "learning-popularity", "learning-study", "learning-more"]

_spec = importlib.util.spec_from_file_location("board_figures", TOPICS / "app-practice/board_figures.py")
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)

# ---------------------------------------------------------------- boards

ALEKHINE = ["e2e4", "g8f6", "e4e5", "f6d5", "d2d4", "d7d6", "c2c4", "d5b6"]
AFTER_F4 = ALEKHINE + ["f2f4"]
AFTER_FXE5 = AFTER_F4 + ["d6e5", "f4e5"]


def board(moves, overlay, label):
    last = (moves[-1][:2], moves[-1][2:4])
    return bf.board(moves, overlay, label, last=last).replace('class="lr-board"', 'class="lr-board lx-board"')


BOARDS = {
    "board-start": lambda: board(ALEKHINE, "", "Alekhine Defense after 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 Nb6, White to move"),
    "board-white": lambda: board(ALEKHINE, bf.arrow("e5", "d6", "is-white") + bf.arrow("f2", "f4", "is-white")
                                 + bf.arrow("c4", "c5", "is-white") + bf.arrow("g1", "f3", "is-white"),
                                 "White to move after 4...Nb6, with four arrows: exd6, f4, c5 and Nf3, the four ways the catalog continues"),
    "board-you": lambda: board(AFTER_F4, bf.arrow("d6", "e5", "is-you") + bf.arrow("c8", "f5", "is-you")
                               + bf.arrow("g7", "g5", "is-you") + bf.arrow("g7", "g6", "is-you"),
                               "Black to move after 5.f4, with four arrows: dxe5, Bf5, g5 and g6, the four answers the catalog offers"),
    "board-show": lambda: board(AFTER_F4, bf.arrow("d6", "e5", "is-guide"),
                                "Show step: after 5.f4 an arrow shows your move, dxe5"),
    "board-fade": lambda: board(AFTER_FXE5, "",
                                "Fading help: after 6.fxe5 no arrow is shown; you find Nc6 yourself"),
    "board-wrong": lambda: board(AFTER_FXE5, bf.arrow("c8", "f5", "is-wrong") + bf.arrow("b8", "c6", "is-right"),
                                 "A mistake in a later session: you played Bf5, the right move Nc6 is shown, and the line comes back later"),
}

# ---------------------------------------------------------------- Alekhine graph

# id, parent, column, y, label, kind, chooser at this node (w = White, y = you)
ALEKHINE_TREE = [
    ("b0", None, 0, 400, "Alekhine Defense", "branch", "w"),
    ("hunt", "b0", 1, 60, "Hunt", "leaf", None),
    ("ex", "b0", 1, 200, "Exchange", "branch", "w"),
    ("fp", "b0", 1, 470, "Four Pawns Attack", "branch", "y"),
    ("mod", "b0", 1, 740, "Modern, Alekhine Gambit", "leaf", None),
    ("vor", "ex", 2, 150, "Voronezh", "leaf", None),
    ("kar", "ex", 2, 250, "Karpov", "leaf", None),
    ("tri", "fp", 2, 345, "Trifunovic", "leaf", None),
    ("fia", "fp", 2, 400, "Fianchetto", "leaf", None),
    ("cam", "fp", 2, 455, "Cambridge Gambit", "leaf", None),
    ("f2", "fp", 2, 570, "5...dxe5 6.fxe5", "branch", "y"),
    ("f3", "f2", 3, 530, "6...Nc6", "branch", "w"),
    ("kor", "f2", 3, 660, "Korchnoi", "leaf", None),
    ("ily", "f3", 4, 480, "Ilyin-Zhenevsky", "leaf", None),
    ("tar", "f3", 4, 590, "Tartakower", "leaf", None),
]
# Catalog line of each leaf, checked against the database.
ALEKHINE_LINES = {"hunt": 995, "vor": 986, "kar": 985, "tri": 994, "fia": 989, "cam": 988,
                  "kor": 991, "ily": 990, "tar": 993, "mod": 996}
PILLS = {"b0": "move 5: White chooses", "ex": "move 7: White chooses", "fp": "move 5: you choose one",
         "f2": "move 6: you choose one", "f3": "move 7: White chooses"}
SUGGESTED = ["tar", "ily"]
GROUPS = {
    "hunt": (["hunt"], "the Hunt"), "mod": (["mod"], "the Modern, Alekhine Gambit"),
    "vor": (["vor", "kar"], "the Exchange, with Voronezh and Karpov"),
    "kar": (["vor", "kar"], "the Exchange, with Voronezh and Karpov"),
    "ily": (["tar", "ily"], "the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky"),
    "tar": (["tar", "ily"], "the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky"),
    "tri": (["tri"], "the Four Pawns Attack with Trifunovic"),
    "fia": (["fia"], "the Four Pawns Attack with Fianchetto"),
    "cam": (["cam"], "the Four Pawns Attack with the Cambridge Gambit"),
    "kor": (["kor"], "the Four Pawns Attack with Korchnoi"),
}
SUGGESTED_TEXT = "Suggested first batch: the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky."


def check_catalog():
    db = sqlite3.connect(f"file:{ROOT / 'backend/tempo_demo.sqlite'}?mode=ro", uri=True)
    moves = {i: m.split() for i, m in db.execute("SELECT line_id, moves_uci FROM opening_lines WHERE line_id BETWEEN 982 AND 996")}
    root = moves[982] + ["d5b6"]
    for leaf, line in ALEKHINE_LINES.items():
        assert moves[line][:len(root)] == root, leaf
    assert moves[993][8:15] == ["f2f4", "d6e5", "f4e5", "b8c6", "c1e3", "c8f5", "b1c3"]
    assert moves[990][8:13] == ["f2f4", "d6e5", "f4e5", "b8c6", "g1f3"]
    assert moves[991][8:12] == ["f2f4", "d6e5", "f4e5", "c8f5"]
    assert [moves[i][8] for i in (994, 989, 988)] == ["f2f4"] * 3
    assert [moves[i][9] for i in (994, 989, 988)] == ["c8f5", "g7g6", "g7g5"]
    assert len(moves[993]) == len(TAR_SAN) and len(moves[990]) == len(ILY_SAN)
    assert moves[993][:12] == moves[990][:12] and moves[993][12] != moves[990][12]


def alekhine_svg(interactive):
    X = [230, 460, 700, 890, 1050]
    W, H = 1300, 780
    pos = {n[0]: (X[n[2]], n[3]) for n in ALEKHINE_TREE}
    chooser = {n[0]: n[6] for n in ALEKHINE_TREE}
    par = {n[0]: n[1] for n in ALEKHINE_TREE}
    kids = {n[0]: [m[0] for m in ALEKHINE_TREE if m[1] == n[0]] for n in ALEKHINE_TREE}
    state = {}
    if interactive:
        inb, grey = set(), set()
        for t in SUGGESTED:
            while t:
                inb.add(t)
                t = par[t]

        def mark(x):
            grey.add(x)
            for k in kids[x]:
                mark(k)
        for x in list(inb):
            if chooser[x] == "y":
                for k in kids[x]:
                    if k not in inb:
                        mark(k)
        state = {i: (" is-in" if i in inb else " is-grey" if i in grey else " is-out") for i in pos}
    st = lambda i: state.get(i, "")
    cls = "lx-graph lx-g2" + (" lx-bx" if interactive else "")
    out = [f'<svg class="{cls}" viewBox="0 0 {W} {H}" role="img" aria-label="Alekhine Defense catalog lines as a graph: '
           f'blue branches are White\'s choices, teal branches are your choices">']
    for i, p, *_ in ALEKHINE_TREE:
        if p:
            (x1, y1), (x2, y2) = pos[p], pos[i]
            d = (x2 - x1) * 0.55
            tone = "is-white" if chooser[p] == "w" else "is-you"
            out.append(f'<path class="lx-e {tone}{st(i)}" data-node="{i}" d="M{x1} {y1}C{x1 + d:.0f} {y1} {x2 - d:.0f} {y2} {x2} {y2}"/>')
    for i, lab in PILLS.items():
        x, y = pos[i]
        who = chooser[i]
        out.append(f'<g class="lx-pillg{st(i)}" data-node="{i}"><rect class="lx-pill is-{who}" x="{x + 16}" y="{y - 14}" '
                   f'width="{len(lab) * 8.6 + 22:.0f}" height="28" rx="14"/><text class="lx-pill-t is-{who}" x="{x + 27}" y="{y + 5}">{lab}</text></g>')
    for i, p, c, y, lab, kind, ch in ALEKHINE_TREE:
        x = X[c]
        if kind == "leaf":
            tgt = f' data-target="{i}"' if interactive else ""
            hit = f'<rect class="lx-hit" x="{x - 16}" y="{y - 20}" width="270" height="40"/>' if interactive else ""
            out.append(f'<g class="lx-leaf{st(i)}" data-node="{i}"{tgt}><circle class="lx-d is-leaf" cx="{x}" cy="{y}" r="10"/>'
                       f'<text class="lx-t-name" x="{x + 22}" y="{y + 7}">{lab}</text>{hit}</g>')
        elif i == "b0":
            out.append(f'<g class="lx-nd{st(i)}" data-node="{i}"><circle class="lx-d is-head" cx="{x}" cy="{y}" r="10"/>'
                       f'<text class="lx-t-name" x="{x - 24}" y="{y - 40}" text-anchor="end">{lab}</text>'
                       f'<text class="lx-t-moves" x="{x - 24}" y="{y - 8}" text-anchor="end">1.e4 Nf6 2.e5 Nd5</text>'
                       f'<text class="lx-t-moves" x="{x - 24}" y="{y + 18}" text-anchor="end">3.d4 d6 4.c4 Nb6</text></g>')
        else:
            mono = " is-moves" if lab[0].isdigit() else ""
            out.append(f'<g class="lx-nd{st(i)}" data-node="{i}"><circle class="lx-d is-head" cx="{x}" cy="{y}" r="9"/>'
                       f'<text class="lx-t-name{mono}" x="{x + 6}" y="{y - 22}" text-anchor="end">{lab}</text></g>')
    out.append("</svg>")
    return "".join(out)


def legend(items):
    return '<div class="lx-legend" aria-hidden="true">' + "".join(f'<span><i class="lx-key {k}"></i>{t}</span>' for k, t in items) + "</div>"


def alekhine_static():
    return ('<div class="lx-graph-wrap">' + alekhine_svg(False) + "</div>"
            + legend([("is-white", "White chooses: prepare for all"), ("is-you", "you choose: keep one"),
                      ("is-dot", "a line you can learn"), ("is-head", "a point where lines split")]))


def alekhine_explorer():
    data = {"suggested": SUGGESTED, "suggestedText": SUGGESTED_TEXT,
            "groups": {k: {"targets": v[0], "label": v[1]} for k, v in GROUPS.items()},
            "nodes": [{"id": n[0], "parent": n[1], "chooser": n[6], "leaf": n[5] == "leaf", "name": n[4]} for n in ALEKHINE_TREE]}
    buttons = "".join(f'<button type="button" class="lx-bx-btn" data-target="{n[0]}" aria-pressed="false">{n[4]}</button>'
                      for n in ALEKHINE_TREE if n[5] == "leaf")
    return (f'<div class="lx-bx-fig is-active" data-batch-explorer="{html.escape(json.dumps(data))}">'
            f'<div class="lx-graph-wrap">{alekhine_svg(True)}</div>'
            '<div class="lx-bx-ui"><p class="lx-bx-hint">The graph starts with the suggested first batch. Hover over a line, '
            'or choose one below, to see the batch that line belongs to.</p>'
            f'<div class="lx-bx-btns" role="group" aria-label="Line to learn">{buttons}</div>'
            f'<div class="lx-bx-status" aria-live="polite"><p class="lx-bx-text">{SUGGESTED_TEXT}</p></div></div>'
            + legend([("is-white", "White chooses: prepare for all"), ("is-you", "you choose: keep one"),
                      ("is-offline", "your option not kept"), ("is-dim", "not in this batch")]) + "</div>")

# ---------------------------------------------------------------- Caro-Kann batch illustration

# id, parent, column, y, moves, name, percent (invented), batch, kind, under 5%
CARO = [
    ("root", None, 0, 400, "1.e4 c6", "Caro-Kann", None, 1, "head", False),
    ("d4", "root", 1, 300, "2.d4 d5", "main branch", None, 1, "head", False),
    ("adv", "d4", 2, 150, "3.e5 Bf5", "Advance", None, 1, "head", False),
    ("nf3", "adv", 3, 70, "4.Nf3 e6", "main line", "14%", 1, "leaf", False),
    ("anc3", "adv", 3, 150, "4.Nc3 e6", "", "8%", 2, "leaf", False),
    ("h4", "adv", 3, 230, "4.h4 h5", "", "3%", 4, "leaf", True),
    ("cl", "d4", 2, 320, "3.Nc3 dxe4 4.Nxe4 Bf5", "Classical", "24%", 2, "leaf", False),
    ("ex", "d4", 2, 390, "3.exd5 cxd5", "Exchange", "16%", 2, "leaf", False),
    ("nd2", "d4", 2, 460, "3.Nd2 dxe4 4.Nxe4 Bf5", "", "6%", 3, "leaf", False),
    ("f3", "d4", 2, 530, "3.f3 dxe4", "Fantasy", "3%", 4, "leaf", True),
    ("nc3", "root", 1, 620, "2.Nc3 d5", "Two Knights", "10%", 3, "leaf", False),
    ("c4", "root", 1, 690, "2.c4 d5", "", "5%", 3, "leaf", False),
    ("nf", "root", 1, 760, "2.Nf3 d5", "", "3%", 4, "leaf", True),
]


def caro_svg():
    W, H, X = 1260, 800, [200, 400, 640, 900]
    pos = {n[0]: (X[n[2]], n[3]) for n in CARO}
    out = [f'<svg class="lx-graph lx-ex" viewBox="0 0 {W} {H}" role="img" aria-label="Caro-Kann lines coloured by the batch '
           f'that adds them, with the share of games reaching each line">',
           f'<rect class="lx-zone" x="{X[1] - 26}" y="40" width="{W - X[1] + 10}" height="530" rx="14"/>',
           f'<text class="lx-zone-t" x="{W - 14}" y="562" text-anchor="end">main branch after 2.d4</text>']
    for i, p, c, y, *rest in CARO:
        if p:
            (x1, y1), (x2, y2) = pos[p], pos[i]
            d = (x2 - x1) * .55
            out.append(f'<path class="lx-e is-b{rest[3]}" d="M{x1} {y1}C{x1 + d:.0f} {y1} {x2 - d:.0f} {y2} {x2} {y2}"/>')
    for i, p, c, y, lab, name, pct, b, kind, low in CARO:
        x = X[c]
        out.append(f'<circle class="lx-d is-b{b}{" is-head" if kind == "head" else ""}" cx="{x}" cy="{y}" r="10"/>')
        if i == "root":
            out.append(f'<text class="lx-t-name" x="{x - 22}" y="{y - 6}" text-anchor="end">{name}</text>'
                       f'<text class="lx-t-moves" x="{x - 22}" y="{y + 20}" text-anchor="end">{lab}</text>')
        elif kind == "head":
            out.append(f'<text class="lx-t-moves is-strong" x="{x - 16}" y="{y - 34}" text-anchor="end">{lab}</text>'
                       f'<text class="lx-t-sub" x="{x - 16}" y="{y - 14}" text-anchor="end">{name}</text>')
        else:
            nm = f' <tspan class="lx-t-pl">{name}</tspan>' if name else ""
            out.append(f'<text class="lx-t-moves is-strong" x="{x + 22}" y="{y + 7}">{lab}{nm}</text>'
                       f'<text class="lx-pct is-b{b}{" is-low" if low else ""}" x="{W - 60}" y="{y + 8}" text-anchor="end">{pct}</text>'
                       f'<circle class="lx-bn is-b{b}" cx="{W - 30}" cy="{y}" r="15"/><text class="lx-bn-t" x="{W - 30}" y="{y + 6}" text-anchor="middle">{b}</text>')
    out.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(out) + "</div>"
            + legend([("is-b1", "batch 1"), ("is-b2", "batch 2"), ("is-b3", "batch 3"), ("is-b4", "batch 4")])
            .replace("</div>", "<span>% = share of your games that reach the line; <em>italic</em>: under 5%</span></div>"))

# ---------------------------------------------------------------- memory over time (illustration)

import math

MEM_DAYS = 50
# (day, kind, how long the memory lasts after it: the time constant of exp(-t/tau))
MEM_EVENTS = [(0, "s", 1.2, "Session 1"), (1, "s", 3.0, "Session 2"), (3, "s", 12.0, "Session 3")]
MEM_DUE = 0.7          # a review is due when the curve falls to this height
MEM_ONCE_TAU = 1.2     # seen once: same start as session 1, never studied again


def mem_events():
    """Sessions, then reviews whenever the studied curve falls to MEM_DUE; each review lasts longer."""
    ev = list(MEM_EVENTS)
    day, tau = 3, 12.0
    while True:
        day = day + tau * math.log(1 / MEM_DUE)
        tau *= 2.5
        if day > MEM_DAYS:
            return ev
        ev.append((round(day, 2), "r", tau, "Review"))


def memory_chart():
    W, H, L, R, T, B = 1000, 500, 150, 30, 100, 70
    pw, ph = W - L - R, H - T - B
    X = lambda d: L + pw * math.sqrt(d / MEM_DAYS)
    Y = lambda r: T + ph * (1 - r)
    ev = mem_events()
    learn_end = X(3)
    o = [f'<svg class="lx-chart" viewBox="0 0 {W} {H}" role="img" aria-label="How well one line is remembered over 40 days: '
         'seen once it is soon gone; studied in three sessions and then reviewed at the optimal time for memorising, it lasts longer each time">',
         f'<rect class="lx-zone-learn" x="{L}" y="{T - 90}" width="{learn_end - L:.0f}" height="{ph + 90}"/>',
         f'<rect class="lx-zone-rep" x="{learn_end:.0f}" y="{T - 90}" width="{L + pw - learn_end:.0f}" height="{ph + 90}"/>',
         f'<text class="lx-zone-name is-learn" x="{(L + learn_end) / 2:.0f}" y="{T - 58}" text-anchor="middle">Learning</text>',
         f'<text class="lx-zone-name is-rep" x="{(learn_end + L + pw) / 2:.0f}" y="{T - 58}" text-anchor="middle">Repeating</text>']
    for r, lab in [(1, "every time"), (.5, "half the time"), (0, "never")]:
        o.append(f'<line class="lx-grid-l" x1="{L}" x2="{L + pw}" y1="{Y(r):.0f}" y2="{Y(r):.0f}"/>'
                 f'<text class="lx-ax" x="{L - 10}" y="{Y(r) + 5:.0f}" text-anchor="end">{lab}</text>')
    o.append(f'<line class="lx-due" x1="{L}" x2="{L + pw}" y1="{Y(MEM_DUE):.0f}" y2="{Y(MEM_DUE):.0f}"/>'
             f'<text class="lx-due-t" x="{L + pw - 6}" y="{Y(MEM_DUE) + 26:.0f}" text-anchor="end">the optimal time for a review</text>')
    o.append(f'<text class="lx-ax-title" x="22" y="{T + ph / 2:.0f}" transform="rotate(-90 22 {T + ph / 2:.0f})" text-anchor="middle">'
             'You find the moves</text>')
    for d in sorted({0, 1, 3} | {round(e[0]) for e in ev if e[1] == "r"}):
        o.append(f'<text class="lx-ax" x="{X(d):.0f}" y="{T + ph + 26}" text-anchor="middle">day {d}</text>')
    # seen once
    pts = " ".join(f"{X(t):.1f},{Y(math.exp(-t / MEM_ONCE_TAU)):.1f}" for t in [i / 20 for i in range(0, 20 * MEM_DAYS + 1)])
    o.append(f'<polyline class="lx-curve is-once" points="{pts}"/>')
    o.append(f'<text class="lx-curve-t is-once" x="{X(5.5):.0f}" y="{Y(.08):.0f}">seen once, never studied again</text>')
    # studied
    segs = []
    for i, (d, k, tau, lab) in enumerate(ev):
        end = ev[i + 1][0] if i + 1 < len(ev) else MEM_DAYS
        n = max(8, int((end - d) * 12))
        segs.append(" ".join(f"{X(d + (end - d) * j / n):.1f},{Y(math.exp(-((end - d) * j / n) / tau)):.1f}" for j in range(n + 1)))
    o.append(f'<polyline class="lx-curve is-studied" points="{" ".join(segs)}"/>')
    for d, k, tau, lab in ev:
        cls = "is-s" if k == "s" else "is-r"
        o.append(f'<circle class="lx-ev {cls}" cx="{X(d):.1f}" cy="{Y(1):.1f}" r="8"/>')
    o.append(f'<text class="lx-ev-t is-s" x="{(L + learn_end) / 2:.0f}" y="{Y(1) - 22:.0f}" text-anchor="middle">3 study sessions</text>')
    o.append(f'<text class="lx-ev-t is-r" x="{(learn_end + L + pw) / 2:.0f}" y="{Y(1) - 22:.0f}" text-anchor="middle">reviews, further and further apart</text>')
    o.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(o) + "</div>"
            + legend([("is-studied", "a line studied in Learning, then reviewed in Repeating"), ("is-once", "the same line, seen once"),
                      ("is-sess", "study session"), ("is-rev", "review")]))

# ---------------------------------------------------------------- main line tree (real game counts)

# 365chess opening explorer: games after 1.e4 c6 (147,559) and after 2.d4 d5 (113,391).
GAMES_C6, GAMES_D5 = 147559, 113391
MOVE2 = [("2.d4", 116829, ""), ("2.Nc3", 11413, "Two Knights"), ("2.Nf3", 7037, ""), ("2.c4", 6018, "")]
MOVE3 = [("3.e5", 33884, "Advance"), ("3.Nc3", 33255, "Classical"), ("3.exd5", 30044, "Exchange"), ("3.Nd2", 14267, "")]


def mainline_tree():
    W, H = 1000, 520
    x0, x1, x2, x3 = 70, 330, 520, 760
    sw = lambda share: max(3.0, 46 * share)
    o = [f'<svg class="lx-chart lx-tree2" viewBox="0 0 {W} {H}" role="img" aria-label="The Caro-Kann as a tree: the branch 2.d4, '
         'played in 79% of games, is the thick trunk, the main line; thinner branches are variations">']
    yr = 200
    d4 = MOVE2[0][1] / GAMES_C6
    ys2 = [200, 340, 400, 460]
    for (mv, n, name), y in zip(MOVE2, ys2):
        share = n / GAMES_C6
        main = mv == "2.d4"
        cls = "is-main" if main else "is-var"
        o.append(f'<path class="lx-br {cls}" stroke-width="{sw(share):.1f}" d="M{x0} {yr}C{x0 + 140} {yr} {x1 - 140} {y} {x1} {y}"/>')
        if not main:
            o.append(f'<text class="lx-br-t" x="{x1 + 14}" y="{y + 6}"><tspan class="lx-mv">{mv}</tspan> {name} '
                     f'<tspan class="lx-pc">{100 * share:.1f}%</tspan></text>')
    o.append(f'<path class="lx-br is-main" stroke-width="{sw(d4):.1f}" d="M{x1} 200L{x2} 200"/>')
    ys3 = [70, 150, 230, 310]
    for (mv, n, name), y in zip(MOVE3, ys3):
        share = d4 * n / GAMES_D5
        o.append(f'<path class="lx-br is-var2" stroke-width="{sw(share):.1f}" d="M{x2} 200C{x2 + 110} 200 {x3 - 110} {y} {x3} {y}"/>'
                 f'<text class="lx-br-t" x="{x3 + 14}" y="{y + 6}"><tspan class="lx-mv">{mv}</tspan> {name} '
                 f'<tspan class="lx-pc">{100 * share:.1f}%</tspan></text>')
    o.append(f'<circle class="lx-nd2" cx="{x0}" cy="{yr}" r="9"/><text class="lx-mv-big" x="{x0}" y="{yr - 34}" text-anchor="middle">1.e4 c6</text>'
             f'<text class="lx-br-sub" x="{x0}" y="{yr + 46}" text-anchor="middle">all games</text>'
             f'<circle class="lx-nd2" cx="{x1}" cy="200" r="9"/><text class="lx-mv-big is-main" x="{x1}" y="166" text-anchor="middle">2.d4 · {100 * d4:.1f}%</text>'
             f'<circle class="lx-nd2" cx="{x2}" cy="200" r="9"/><text class="lx-mv-big is-main" x="{x2}" y="166" text-anchor="middle">2...d5</text>'
             f'<text class="lx-trunk-t" x="{(x0 + x1) / 2:.0f}" y="207" text-anchor="middle">main line</text>'
             f'<text class="lx-ax" x="{x2}" y="252" text-anchor="middle">your move</text>')
    o.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(o) + "</div>"
            + legend([("is-main-k", "main line: the moves played most often"), ("is-var-k", "variations: other ways White can play"),
                      ("is-w-k", "thickness and % = share of all Caro-Kann games that go this way")]))

# ---------------------------------------------------------------- study calendar and help steps

def study_calendar():
    days = ["Day 0", "Day 1", "Day 2", "Day 3", "Day 4 →"]
    rows = [("Session 1", "show, then less help, then alone", {0: "pick"}),
            ("Session 2", "find the moves alone", {1: "pick", 2: "ok"}),
            ("Session 3", "find the moves alone", {2: "ok", 3: "pick"})]
    o = ['<div class="lx-cal" role="table" aria-label="When each study session can be done, by day">',
         '<div class="lx-cal-row is-head" role="row"><span role="columnheader"></span>'
         + "".join(f'<span role="columnheader">{d}</span>' for d in days) + "</div>"]
    for name, what, cells in rows:
        o.append(f'<div class="lx-cal-row" role="row"><span role="rowheader"><b>{name}</b><small>{what}</small></span>')
        for i in range(5):
            st = cells.get(i)
            txt = {"pick": "done here", "ok": "or here", None: ""}[st]
            o.append(f'<span role="cell" class="lx-cal-c{" is-" + st if st else ""}">{txt}</span>')
        o.append("</div>")
    o.append('<div class="lx-cal-row is-rep" role="row"><span role="rowheader"><b>Repeating</b><small>reviews start</small></span>'
             + '<span role="cell"></span>' * 4 + '<span role="cell" class="lx-cal-c is-rep">from here</span></div>')
    o.append('<div class="lx-cal-window" aria-hidden="true"><span>the four-day window: day 0 to day 3</span></div></div>')
    return "".join(o)


def help_steps():
    steps = ["Show", "Less help", "Alone", "Session 2", "Session 3", "Repeating"]
    levels = [2, 1, 0, 0, 0, 0]
    W, H, L, T = 1000, 330, 230, 30
    cw, rh = (W - L - 20) / len(steps), 70
    Y = lambda lv: T + (2 - lv) * rh
    o = [f'<svg class="lx-chart" viewBox="0 0 {W} {H}" role="img" aria-label="How much the app helps at each step: '
         'an arrow on every move at first, then only after a mistake, then never">']
    for lv, lab in [(2, "arrow on every move"), (1, "arrow after a mistake"), (0, "no help")]:
        o.append(f'<line class="lx-grid-l" x1="{L}" x2="{W - 20}" y1="{Y(lv) + rh / 2:.0f}" y2="{Y(lv) + rh / 2:.0f}"/>'
                 f'<text class="lx-ax" x="{L - 12}" y="{Y(lv) + rh / 2 + 5:.0f}" text-anchor="end">{lab}</text>')
    pts = []
    for i, lv in enumerate(levels):
        y = Y(lv) + rh / 2
        pts += [f"{L + i * cw:.0f},{y:.0f}", f"{L + (i + 1) * cw:.0f},{y:.0f}"]
    o.append(f'<polyline class="lx-help" points="{" ".join(pts)}"/>')
    for i, s in enumerate(steps):
        cls = "is-s1" if i < 3 else ("is-rep" if s == "Repeating" else "")
        o.append(f'<text class="lx-step-t {cls}" x="{L + (i + .5) * cw:.0f}" y="{T + 3 * rh + 30}" text-anchor="middle">{s}</text>')
    o.append(f'<line class="lx-bracket" x1="{L + 6}" x2="{L + 3 * cw - 6:.0f}" y1="{T + 3 * rh + 48}" y2="{T + 3 * rh + 48}"/>'
             f'<text class="lx-ax" x="{L + 1.5 * cw:.0f}" y="{T + 3 * rh + 70}" text-anchor="middle">Session 1, day 0</text>')
    o.append("</svg>")
    return '<div class="lx-graph-wrap">' + "".join(o) + "</div>"

# ---------------------------------------------------------------- what counts as a new move

TAR_SAN = "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Nc6 Be3 Bf5 Nc3 e6 Nf3 Qd7 Be2 O-O-O O-O Be7".split()
ILY_SAN = "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Nc6 Nf3 Bg4 e6 fxe6 c5".split()
BATCH_CAP = 15


def chips(san, shared):
    out = []
    for i, m in enumerate(san):
        n, black = i // 2 + 1, i % 2 == 1
        lab = f"{n}...{m}" if black else f"{n}.{m}"
        cls = ("is-you" if black else "is-opp") + (" is-shared" if i < shared else "")
        out.append(f'<span class="lx-mvc {cls}">{lab}</span>')
    return "".join(out)


def batch_count():
    shared = 12  # both lines are the same up to 6...Nc6
    tar_new = sum(1 for i in range(len(TAR_SAN)) if i % 2)
    ily_new = sum(1 for i in range(shared, len(ILY_SAN)) if i % 2)
    total = tar_new + ily_new
    return ('<div class="lx-count">'
            f'<div class="lx-count-row"><span class="lx-count-name">Main Line, Tartakower</span><div class="lx-moves">{chips(TAR_SAN, 0)}</div>'
            f'<b class="lx-count-n">{tar_new}</b></div>'
            f'<div class="lx-count-row"><span class="lx-count-name">Ilyin-Zhenevsky</span><div class="lx-moves">{chips(ILY_SAN, shared)}</div>'
            f'<b class="lx-count-n">+{ily_new}</b></div>'
            f'<div class="lx-count-total"><div class="lx-adj-meter"><i style="width:{100 * total / BATCH_CAP:.0f}%"></i></div>'
            f'<b>{total} of {BATCH_CAP} new moves</b></div></div>'
            + legend([("is-you-c", "your move: counts"), ("is-opp-c", "opponent's move: does not count"),
                      ("is-shared-c", "already counted in the line above")]))

# ---------------------------------------------------------------- journey of one opening

def _tree(next_batch):
    o = ['<path class="lj-br" d="M70 65C110 65 120 24 205 24"/>',
         '<path class="lj-br" d="M70 65C110 65 120 106 205 106"/>',
         '<path class="lj-br" d="M140 65C165 65 170 92 205 92"/>']
    if next_batch:
        o.append('<path class="lj-br is-next" d="M70 65C110 65 120 24 205 24"/>'
                 '<text class="lj-t is-next" x="200" y="16" text-anchor="end">batch 2</text>')
    o.append('<path class="lj-trunk" d="M18 65H205"/>')
    for x in (18, 70, 140):
        o.append(f'<circle class="lj-nd" cx="{x}" cy="65" r="5"/>')
    o.append(f'<text class="lj-t is-you" x="105" y="{48 if not next_batch else 92}" text-anchor="middle">'
             f'{"batch 1" if not next_batch else "batch 1 ✓"}</text>')
    return "".join(o)


def _svg(body, label):
    return f'<svg class="lj-svg" viewBox="0 0 220 130" role="img" aria-label="{label}">{body}</svg>'


def journey():
    pics = [
        _svg('<rect class="lj-card" x="14" y="12" width="192" height="106" rx="12"/>'
             '<text class="lj-title" x="110" y="46" text-anchor="middle">Alekhine</text>'
             '<rect class="lj-pill" x="22" y="64" width="84" height="38" rx="19"/><text class="lj-t" x="64" y="89" text-anchor="middle">White</text>'
             '<rect class="lj-pill is-on" x="114" y="64" width="84" height="38" rx="19"/><text class="lj-t is-on" x="156" y="89" text-anchor="middle">Black ✓</text>',
             "An opening card with White and Black to choose from; Black is chosen"),
        _svg(_tree(False), "The opening as a small tree; the main line, the trunk, is the first batch"),
        _svg("".join(f'<rect class="lj-day" x="{x}" y="10" width="58" height="72" rx="9"/>'
                     f'<text class="lj-t" x="{x + 29}" y="32" text-anchor="middle">{d}</text>'
                     f'<circle class="lj-sess" cx="{x + 29}" cy="58" r="15"/><text class="lj-t is-dark" x="{x + 29}" y="64" text-anchor="middle">{n}</text>'
                     for x, d, n in ((10, "day 0", 1), (81, "day 1", 2), (152, "day 3", 3)))
             + '<path class="lj-help" d="M10 90L10 124L210 124L210 122Z"/>'
             '<text class="lj-t is-help" x="16" y="114">help fades</text>',
             "Three study sessions on day 0, day 1 and day 3, with the help shrinking from left to right"),
        _svg('<line class="lj-due" x1="10" x2="212" y1="80" y2="80"/>'
             '<polyline class="lj-curve" points="12,24 46,80 46,24 96,80 96,24 206,80"/>'
             + "".join(f'<circle class="lj-rev" cx="{x}" cy="24" r="7"/>' for x in (46, 96))
             + '<line class="lj-ax" x1="10" x2="212" y1="108" y2="108"/>'
             '<text class="lj-t is-rep" x="71" y="128" text-anchor="middle">gap</text><text class="lj-t is-rep" x="151" y="128" text-anchor="middle">longer gap</text>'
             '<path class="lj-gap" d="M46 100V108M96 100V108M206 100V108"/>',
             "A memory curve that fades and is lifted by reviews, with the gaps between reviews growing"),
        _svg(_tree(True), "The same tree: batch 1 is done and batch 2, a variation, is ready"),
    ]
    steps = [("Learning", "Choose an opening and your side", 'For example the Alekhine Defense as Black. It joins your <a href="learning-repertoire.html">repertoire</a>.'),
             ("Learning", "Get a suggested batch", "The main line comes first, up to 15 new moves. You can change it."),
             ("Learning", "Study it on three days", "Arrows show the moves at first, then less help, then none."),
             ("Repeating", "Repeating keeps it", "Each line comes back for a review at the optimal time for memorising."),
             ("Learning", "Go on with the next batch", "Whenever you want: it is already prepared.")]
    o = ['<ol class="lj">']
    for i, ((mode, title, text), pic) in enumerate(zip(steps, pics), 1):
        cls = " is-rep" if mode == "Repeating" else ""
        o.append(f'<li class="lj-step{cls}"><div class="lj-head"><span class="lj-n">{i}</span><span class="lj-mode">{mode}</span></div>'
                 f'{pic}<b>{title}</b><p>{text}</p></li>')
    o.append('</ol><p class="lj-loop"><span aria-hidden="true">↺</span>Steps 2 to 5 repeat, one batch at a time, until you know the whole opening.</p>')
    return "".join(o)

# ---------------------------------------------------------------- page regions

FIGS = dict(BOARDS)
FIGS.update({"alekhine-static": alekhine_static, "alekhine-explorer": alekhine_explorer, "caro-batches": caro_svg,
             "memory-chart": memory_chart, "mainline-tree": mainline_tree, "study-calendar": study_calendar, "help-steps": help_steps,
             "batch-count": batch_count, "journey": journey})
REGION = re.compile(r"(<!-- fig:([a-z0-9-]+) -->)(.*?)(<!-- /fig -->)", re.S)


def page_text(current):
    return REGION.sub(lambda m: m.group(1) + FIGS[m.group(2)]() + m.group(4), current)


def outputs():
    check_catalog()
    files = {}
    for name in PAGES:
        path = TOPICS / name / "index.md"
        current = path.read_bytes().decode("utf-8")
        newline = "\r\n" if "\r\n" in current else "\n"
        files[path] = page_text(current.replace("\r\n", "\n")).replace("\n", newline).encode("utf-8")
    return files


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for path, data in outputs().items():
        if path.read_bytes() != data:
            stale.append(path)
            if not check:
                path.write_bytes(data)
    if check and stale:
        print("out of date:", *[str(p.relative_to(ROOT)) for p in stale])
        sys.exit(1)


if __name__ == "__main__":
    main()
