"""Draw the boards and graphs of the Learning proposal pages.

Each Learning page (`docs/topics/learning-*/index.md` and
`docs/topics/learning-redesign/index.md`) marks a figure with a pair of
comments, `<!-- fig:NAME -->` and `<!-- /fig -->`; this script writes the
inline SVG or HTML between them.

- Boards reuse the drawing functions and the piece images of
  `docs/topics/app-practice/board_figures.py`.
- The Alekhine boards and graphs use lines 982-996 of the Alekhine Defense
  family in the catalog before the 2026-12-08 rebuild,
  `backend/catalog_data/source_catalog.sqlite`; this script checks their
  moves there. The rebuilt catalog in `backend/tempo_demo.sqlite` has other
  line IDs and drops or shortens some of these lines, so the pages name the
  catalog before the rebuild as their source.
- The Caro-Kann batch graph is an illustration: its percentages are invented
  and the page says so.
- The memory chart is an illustration of shapes from memory research, not
  measured data; the page says so.
- The main-line tree uses game counts read from the 365chess opening explorer.
- The Repertoire mockups (`rep-*`) show sample openings and numbers, not data;
  their boards are drawn from the player's side.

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
    "board-back": lambda: board(ALEKHINE[:3], bf.arrow("f6", "d5", "is-guide"),
                                "Looking back in the show step: the board is back after 2.e5, and the arrow shows the move played there, 2...Nd5"),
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
# Line of each leaf in the catalog before the rebuild, checked against it.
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


SOURCE_CATALOG = ROOT / "backend/catalog_data/source_catalog.sqlite"


def check_catalog():
    db = sqlite3.connect(f"file:{SOURCE_CATALOG}?mode=ro", uri=True)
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
    first = {leaf: moves[line][8] for leaf, line in ALEKHINE_LINES.items()}
    assert (first["hunt"], first["vor"], first["tar"], first["mod"]) == ("c4c5", "e5d6", "f2f4", "g1f3")
    assert moves[986][12] == "c1e3" and moves[985][12] == "h2h3" and moves[986][:12] == moves[985][:12]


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


def caro_dfs_batches(cap=4):
    """The default order: a depth-first walk from the main line, children in list order, batches filled to `cap` own moves."""
    kids = {}
    for n in CARO:
        kids.setdefault(n[1], []).append(n[0])
    node = {n[0]: n for n in CARO}
    own = {n[0]: sum(1 for t in n[4].split() if "." not in t) for n in CARO}
    parent = {n[0]: n[1] for n in CARO}
    leaves, stack = [], ["root"]
    while stack:
        i = stack.pop()
        if i not in kids:
            leaves.append(i)
        stack.extend(reversed(kids.get(i, [])))
    learned, batch, used, out, order = set(), 1, 0, {}, {}
    for k, leaf in enumerate(leaves, 1):
        path, i = [], leaf
        while i:
            path.append(i)
            i = parent[i]
        new = [i for i in path if i not in learned]
        cost = sum(own[i] for i in new)
        if used and used + cost > cap:
            batch, used = batch + 1, 0
        for i in new:
            out[i] = batch
        learned.update(new)
        used += cost
        order[leaf] = k
    assert leaves[0] == "nf3" and node["nf3"][5] == "main line"
    return out, order


def caro_svg(mode="popularity"):
    dfs = mode == "dfs"
    if dfs:
        batches, order = caro_dfs_batches()
    W, H, X = 1260, 800, [200, 400, 640, 900]
    pos = {n[0]: (X[n[2]], n[3]) for n in CARO}
    label = ("Caro-Kann lines coloured by the batch that adds them in the default order, with each line's place in the walk"
             if dfs else "Caro-Kann lines coloured by the batch that adds them, with the share of games reaching each line")
    out = [f'<svg class="lx-graph lx-ex" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">']
    if not dfs:
        out += [f'<rect class="lx-zone" x="{X[1] - 26}" y="40" width="{W - X[1] + 10}" height="530" rx="14"/>',
                f'<text class="lx-zone-t" x="{W - 14}" y="562" text-anchor="end">main branch after 2.d4</text>']
    bt = (lambda i, b: batches[i]) if dfs else (lambda i, b: b)
    for i, p, c, y, *rest in CARO:
        if p:
            (x1, y1), (x2, y2) = pos[p], pos[i]
            d = (x2 - x1) * .55
            out.append(f'<path class="lx-e is-b{bt(i, rest[3])}" d="M{x1} {y1}C{x1 + d:.0f} {y1} {x2 - d:.0f} {y2} {x2} {y2}"/>')
    for i, p, c, y, lab, name, pct, b, kind, low in CARO:
        b = bt(i, b)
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
            tag = f"#{order[i]}" if dfs else pct
            low_cls = " is-low" if low and not dfs else ""
            out.append(f'<text class="lx-t-moves is-strong" x="{x + 22}" y="{y + 7}">{lab}{nm}</text>'
                       f'<text class="lx-pct is-b{b}{low_cls}" x="{W - 60}" y="{y + 8}" text-anchor="end">{tag}</text>'
                       f'<circle class="lx-bn is-b{b}" cx="{W - 30}" cy="{y}" r="15"/><text class="lx-bn-t" x="{W - 30}" y="{y + 6}" text-anchor="middle">{b}</text>')
    out.append("</svg>")
    note = ("<span>#n = the line's place in the walk</span></div>" if dfs
            else "<span>% = share of your games that reach the line; <em>italic</em>: under 5%</span></div>")
    return ('<div class="lx-graph-wrap">' + "".join(out) + "</div>"
            + legend([("is-b1", "batch 1"), ("is-b2", "batch 2"), ("is-b3", "batch 3"), ("is-b4", "batch 4")]).replace("</div>", note))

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
             ("Learning", "Get a suggested batch", "The main line comes first, about 15 new moves. You can change it."),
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

# ---------------------------------------------------------------- the loop of one batch (Why page, Figure 3)

LOOP_STEPS = [  # (mode, title, text); the four stations of the loop, clockwise from the top left
    ("Learning", "Pick a batch", ["The app suggests the next part of", "the opening: the main line first,", "then the branches off it."]),
    ("Learning", "Study it on 3 days", ["Day 0: see the moves, then play", "them with less help. Two later", "days: play them from memory."]),
    ("Repeating", "Repeating keeps it", ["Each line comes back as a short", "test at the best time to memorise,", "with longer and longer gaps."]),
    ("Learning", "Add the next batch", ["When you want to: it is prepared,", "never pushed. Your opening gets", "a new branch."]),
]
LOOP_FLOW = ["you start it", "after the 3rd day", "when you are ready", "and again"]
# The opening in the middle, one moment in time: batch 1 learned (Repeating), batch 2 in study,
# batch 3 prepared, the rest later. (class, path, label, label x, label y)
LOOP_TREE = [
    ("is-later", "M400 300C440 300 470 176 600 172", None),
    ("is-prep", "M560 300C595 300 605 372 650 372", ("batch 3 · prepared", 650, 402, "is-prep")),
    ("is-study", "M470 300C510 300 525 238 640 236", ("batch 2 · in study", 640, 222, "is-study")),
    ("is-rep", "M335 300H665", ("batch 1 · in Repeating", 335, 334, "is-rep")),
]
LOOP_NODES = (335, 400, 470, 560, 665)


def _loop_card(i, x, y, h):
    mode, title, text = LOOP_STEPS[i]
    rep = " is-rep" if mode == "Repeating" else ""
    lines = "".join(f'<text class="lx-lp-desc" x="{x + 22}" y="{y + 108 + 23 * k}">{html.escape(t)}</text>' for k, t in enumerate(text))
    return (f'<rect class="lx-lp-card{rep}" x="{x}" y="{y}" width="290" height="{h}" rx="14"/>'
            f'<circle class="lx-lp-num{rep}" cx="{x + 34}" cy="{y + 34}" r="17"/>'
            f'<text class="lx-lp-numt" x="{x + 34}" y="{y + 40}" text-anchor="middle">{i + 1}</text>'
            f'<text class="lx-lp-mode{rep}" x="{x + 62}" y="{y + 39}">{mode.upper()}</text>'
            f'<text class="lx-lp-title" x="{x + 22}" y="{y + 80}">{html.escape(title)}</text>{lines}')


def learning_loop():
    """Figure 3 of the Why page: the loop every batch goes round, around the opening it grows."""
    assert [s[0] for s in LOOP_STEPS].count("Repeating") == 1 and len(LOOP_STEPS) == len(LOOP_FLOW) == 4
    o = ['<svg class="lx-chart lx-lp-wide" viewBox="0 0 1000 540" role="img" aria-label="'
         'A loop of four steps around an opening: 1 pick a batch, 2 study it on three days, 3 Repeating keeps it, '
         '4 add the next batch, then back to 1. In the middle the opening grows: batch 1 is in Repeating, batch 2 is '
         'being studied, batch 3 is prepared and later batches are dotted.">',
         '<defs><marker id="lx-lp-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path class="lx-lp-ahead" d="M0 0L10 5L0 10Z"/></marker></defs>']
    flows = [("M314 96C424 48 576 48 686 96", 500, 44, "middle"), ("M846 222C870 270 870 312 846 352", 878, 292, "start"),
             ("M686 448C576 496 424 496 314 448", 500, 512, "middle"), ("M154 352C130 312 130 270 154 222", 122, 292, "end")]
    for (d, tx, ty, anchor), label in zip(flows, LOOP_FLOW):
        o.append(f'<path class="lx-lp-flow" d="{d}" marker-end="url(#lx-lp-ah)"/>'
                 f'<text class="lx-lp-flowt" x="{tx}" y="{ty}" text-anchor="{anchor}">{label}</text>')
    o.append('<text class="lx-lp-head" x="500" y="142" text-anchor="middle">Your opening</text>')
    for cls, d, label in LOOP_TREE:
        o.append(f'<path class="lx-lp-br {cls}" d="{d}"/>')
    for x in LOOP_NODES:
        o.append(f'<circle class="lx-lp-nd" cx="{x}" cy="300" r="6"/>')
    for cls, d, label in LOOP_TREE:
        if label:
            text, x, y, tcls = label
            anchor = "start" if tcls == "is-rep" else "end"
            o.append(f'<text class="lx-lp-brt {tcls}" x="{x}" y="{y}" text-anchor="{anchor}">{html.escape(text)}</text>')
    for i, (x, y, h) in enumerate([(24, 22, 200), (686, 22, 200), (686, 352, 176), (24, 352, 176)]):
        o.append(_loop_card(i, x, y, h))
    o.append('</svg>')
    # Narrow columns: the same loop as a list under a small tree.
    o.append('<div class="lx-lp-narrow"><ol class="lx-lp-list">')
    for i, (mode, title, text) in enumerate(LOOP_STEPS):
        rep = " is-rep" if mode == "Repeating" else ""
        o.append(f'<li class="lx-lp-item{rep}"><span class="lx-lp-n">{i + 1}</span><span class="lx-lp-m">{mode}</span>'
                 f'<b>{html.escape(title)}</b><p>{html.escape(" ".join(text))}</p></li>')
    o.append('</ol><p class="lx-lp-back"><span aria-hidden="true">↺</span> then back to 1 for the next batch</p></div>')
    o.append('<div class="lx-legend lx-lp-legend" aria-hidden="true"><span><i class="lx-key lx-lp-k is-rep"></i>learned, kept by Repeating</span>'
             '<span><i class="lx-key lx-lp-k is-study"></i>batch in study</span><span><i class="lx-key lx-lp-k is-prep"></i>prepared next</span>'
             '<span><i class="lx-key lx-lp-k is-later"></i>later batches</span></div>')
    return "".join(o)

# ---------------------------------------------------------------- a student and a player, day by day (Why page, Figure 4)

# The same days as the memory chart (Figure 1): sessions on days 0, 1 and 3, reviews on 7, 18 and 45.
TL_DAYS = [0, 1, 3, 7, 18, 45]
TL_X = {0: 344, 1: 464, 3: 584, 7: 708, 18: 826, 45: 938}
TL_LANES = [
    ("Sara", "biology exam at the end of term", "chapter 1 of 10,", "the biggest part of the exam",
     ["teacher, hints,", "then alone", "from memory", "from memory", "quiz", "quiz", "exam"]),
    ("You", "the Caro-Kann, as Black", "batch 1,", "the main line of Figure 2",
     ["arrows, hints,", "then alone", "from memory", "from memory", "review", "review", "a real game"]),
]


def student_timeline():
    """Figure 4 of the Why page: a student's term and a player's opening on the same days."""
    assert sorted(TL_X) == TL_DAYS and TL_DAYS[:3] == [0, 1, 3] == [e[0] for e in MEM_EVENTS]
    o = ['<svg class="lx-chart lx-tl-wide" viewBox="0 0 1000 380" role="img" aria-label="'
         'Two timelines on the same days. Sara studies chapter 1 of her biology book on day 0 with help, then from memory '
         'on days 1 and 3, takes quizzes on days 7 and 18 and sits the exam later. You study batch 1 of the Caro-Kann on day 0 '
         'with arrows, then from memory on days 1 and 3, are reviewed on days 7 and 18 and play it in a real game later.">',
         '<rect class="lx-zone-learn" x="284" y="44" width="362" height="300"/><rect class="lx-zone-rep" x="646" y="44" width="350" height="300"/>',
         '<text class="lx-zone-name is-learn" x="465" y="32" text-anchor="middle">study the part</text>',
         '<text class="lx-zone-name is-rep" x="821" y="32" text-anchor="middle">keep it until it counts</text>']
    for d in TL_DAYS:
        x = TL_X[d]
        o.append(f'<line class="lx-tl-day" x1="{x}" x2="{x}" y1="56" y2="332"/>'
                 f'<text class="lx-ax" x="{x}" y="368" text-anchor="middle">day {d}</text>')
    for k, (who, what, part, why, labels) in enumerate(TL_LANES):
        y = 120 + 150 * k
        o.append(f'<text class="lx-tl-who" x="20" y="{y - 22}">{who}</text>'
                 f'<text class="lx-tl-what" x="20" y="{y + 2}">{html.escape(what)}</text>'
                 f'<text class="lx-tl-part" x="20" y="{y + 30}">{html.escape(part)}</text>'
                 f'<text class="lx-tl-part" x="20" y="{y + 50}">{html.escape(why)}</text>'
                 f'<line class="lx-tl-lane" x1="300" x2="986" y1="{y}" y2="{y}"/>')
        for i, d in enumerate(TL_DAYS):
            x, study = TL_X[d], i < 3
            last = i == len(TL_DAYS) - 1
            if last:
                o.append(f'<path class="lx-tl-goal" d="M{x} {y - 15}l4.4 9 10 1.4-7.2 7 1.7 9.9-8.9-4.7-8.9 4.7 1.7-9.9-7.2-7 10-1.4z"/>')
            else:
                o.append(f'<circle class="lx-ev {"is-s" if study else "is-r"}" cx="{x}" cy="{y}" r="9"/>')
            first, second = (labels[0], labels[1]) if i == 0 else (labels[i + 1], None)
            cls = "is-goal" if last else ("is-s" if study else "is-r")
            o.append(f'<text class="lx-tl-t {cls}" x="{x}" y="{y + 34}" text-anchor="middle">{html.escape(first)}</text>')
            if second:
                o.append(f'<text class="lx-tl-t {cls}" x="{x}" y="{y + 54}" text-anchor="middle">{html.escape(second)}</text>')
    o.append('</svg>')
    # Narrow columns: one row per day, Sara beside you.
    o.append('<div class="lx-tl-narrow"><div class="lx-tl-row is-head"><span></span><b>Sara</b><b>You</b></div>')
    for i, d in enumerate(TL_DAYS):
        s, y = TL_LANES[0][4], TL_LANES[1][4]
        a, b = (f"{s[0]} {s[1]}", f"{y[0]} {y[1]}") if i == 0 else (s[i + 1], y[i + 1])
        cls = "is-s" if i < 3 else ("is-goal" if i == len(TL_DAYS) - 1 else "is-r")
        o.append(f'<div class="lx-tl-row {cls}"><span>day {d}</span><p>{html.escape(a)}</p><p>{html.escape(b)}</p></div>')
    o.append('</div>')
    o.append('<div class="lx-legend" aria-hidden="true"><span><i class="lx-key is-sess"></i>study, with help that fades</span>'
             '<span><i class="lx-key is-rev"></i>a short test later on</span><span><i class="lx-key lx-tl-k"></i>the day it counts</span></div>')
    return "".join(o)

# ---------------------------------------------------------------- repertoire mockups
# Mockups of the proposed Repertoire screens: sample openings, not data. Boards are drawn from the player's side.

REP_QGD = ["d2d4", "d7d5", "c2c4", "e7e6"]
REP_CARO = ["e2e4", "c7c6", "d2d4", "d7d5", "e4e5", "c8f5"]
REP_ITALIAN = ["e2e4", "e7e5", "g1f3", "b8c6", "f1c4"]
REP_CLASSICAL = ["e2e4", "c7c6", "d2d4", "d7d5", "b1c3", "d5e4", "c3e4", "c8f5"]
REP_MOCKTAG = '<span class="lx-mock-tag">Mockup · proposed, not built · sample content</span>'
REP_BATCH = {"r": "learned, in Repeating", "s": "in study", "l": "not learned yet"}


def rep_board(moves, black, label):
    """A board seen from the player's side: from Black's side when `black`."""
    S = bf.S

    def xy(sq):
        f, r = "abcdefgh".index(sq[0]), int(sq[1])
        return ((7 - f) * S, (r - 1) * S) if black else (f * S, (8 - r) * S)

    dark = "".join(f"M{c * S} {r * S}h{S}v{S}h-{S}z" for r in range(8) for c in range(8) if (r + c) % 2)
    last = moves[-1]
    marks = "".join(f'<rect x="{xy(s)[0]}" y="{xy(s)[1]}" width="{S}" height="{S}"/>' for s in (last[:2], last[2:4]))
    pieces = "".join(f'<image href="{bf.PIECE_HREF}{p}.svg" x="{xy(s)[0] + 2}" y="{xy(s)[1] + 2}" width="46" height="46"/>'
                     for s, p in sorted(bf.position(moves).items()))
    return (f'<svg class="lr-board lx-rp-board" viewBox="0 0 400 400" role="img" aria-label="{html.escape(label)}">'
            f'<rect width="400" height="400" fill="{bf.LIGHT}"/><path fill="{bf.DARK}" d="{dark}"/>'
            f'<g fill="{bf.LAST_MOVE}" fill-opacity=".55">{marks}</g>{pieces}</svg>')


def rep_bar(segs, label):
    cells = "".join(f'<i class="is-{k}"></i>' for k in segs)
    return f'<div class="lx-rp-bar" role="img" aria-label="{label}">{cells}</div>'


def rep_card(name, side, moves, chip, kind, text, segs, barlabel, button, primary=True, pins=False):
    pin = (lambda n, cls="": f'<span class="lx-rp-pin{cls}" aria-hidden="true">{n}</span>') if pins else (lambda n, cls="": "")
    btn = f'<span class="lx-btn{" is-primary" if primary else ""}">{button}</span>'
    board = rep_board(moves, side == "Black", f"{name}, seen from {side}'s side")
    return (f'<div class="lx-rp-card is-{kind}{" has-pins" if pins else ""}"><div class="lx-rp-thumb">{board}{pin(1, " is-left")}</div><div class="lx-rp-cbody">'
            f'<div class="lx-rp-ctop"><b>{html.escape(name)}</b><span class="lx-side is-{side.lower()}">{side}</span>{pin(2)}</div>'
            f'<div class="lx-rp-row"><span class="lx-chip is-{kind}">{chip}</span>{pin(3)}</div>'
            f'<p class="lx-rp-cline">{text}</p>'
            f'<div class="lx-rp-row">{rep_bar(segs, barlabel)}{pin(4)}</div>'
            f'<div class="lx-rp-row lx-rp-cfoot">{btn}<span class="lx-btn is-lines">Show lines</span>{pin(5)}</div></div></div>')


REP_CARO_CARD = ("Caro-Kann Defense", "Black", REP_CARO, "In Repeating", "rep", "8 lines learned · 1 to relearn · review due today",
                 "rrl", "Batches 1 and 2 learned and in Repeating; the rest of the opening not learned yet", "Review opening")


def rep_home():
    cards = [
        rep_card("Queen's Gambit Declined", "Black", REP_QGD, "Reviews overdue", "wait", "5 lines learned · 3 reviews overdue",
                 "rl", "Batch 1 learned and in Repeating; the rest not learned yet", "Review opening"),
        rep_card("Alekhine Defense", "Black", ALEKHINE, "In study", "study", "Batch 1 · 4 lines · session 2 of 3 is due today",
                 "sl", "Batch 1 in study; the rest not learned yet", "Start session 2"),
        rep_card(*REP_CARO_CARD),
        rep_card("Italian Game", "White", REP_ITALIAN, "In Repeating", "rep", "9 lines learned · next review Thu",
                 "rrl", "Batches 1 and 2 learned and in Repeating; the rest not learned yet", "Review opening", primary=False),
    ]
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{REP_MOCKTAG}<b>Repertoire</b></div><div class="lx-mock-body">'
            '<div class="lx-rp-today">'
            '<div class="lx-rp-tile is-s"><span>Study today</span><b>1 session</b><small>Alekhine Defense, session 2 of 3</small></div>'
            '<div class="lx-rp-tile is-r"><span>To review</span><b>2 openings</b><small>Queen\'s Gambit Declined · Caro-Kann</small></div>'
            '<div class="lx-rp-tile is-w"><span>To relearn</span><b>1 line</b><small>Caro-Kann, Classical: failed twice</small></div></div>'
            '<div class="lx-rp-grid">' + "".join(cards)
            + '<div class="lx-rp-add"><b>+ Start an opening</b><small>Pick an opening and your side</small></div></div></div></div>')


def rep_card_parts():
    return ('<div class="lx-rp-anat"><div class="lx-rp-anat-card">' + rep_card(*REP_CARO_CARD, pins=True) + '</div><ol class="lx-rp-anat-list">'
            '<li><b>The opening from your side.</b> The board shows where the opening starts, turned so your pieces are at the bottom.</li>'
            '<li><b>Its name and your side.</b> The same opening played from the other side is a separate card.</li>'
            '<li><b>What is happening now.</b> One label: <span class="lx-chip is-study">In study</span> '
            '<span class="lx-chip is-rep">In Repeating</span> <span class="lx-chip is-wait">Reviews overdue</span></li>'
            '<li><b>How much you know.</b> One block per batch: <span class="lx-rp-key is-r"></span> learned, kept by Repeating; '
            '<span class="lx-rp-key is-s"></span> being studied; <span class="lx-rp-key is-l"></span> not learned yet.</li>'
            '<li><b>What you can do.</b> One main button: review the opening or go on with a study session. Next to it, '
            '<span class="lx-btn is-lines">Show lines</span> opens the opening\'s lines, shown in the next figure.</li></ol></div>')


REP_TREE = ('<svg class="lx-rp-tree" viewBox="0 0 760 300" role="img" aria-label="The Caro-Kann as a tree of what you have learned: '
            'after 1.e4 c6 2.d4 d5, the Advance Variation 3.e5 was batch 1 and 3.Nc3 and 3.Nd2 batch 2, all in Repeating; '
            'each learned line shows its pass chance today: Advance 94%, Advance Short 91%, Classical 58%, 3.Nd2 83%. '
            'The Exchange Variation and the rarer second moves are not learned yet. The Classical has been tapped and shows a small menu '
            'with its pass chance, a note that it failed in the last two reviews, and two buttons, Relearn and Review">'
            '<g class="lx-rp-e is-r"><path d="M40 150 L150 150"/><path d="M150 150 C 200 150 200 70 250 70"/>'
            '<path d="M250 70 C 295 70 295 40 335 40"/><path d="M250 70 C 295 70 295 95 335 95"/></g>'
            '<g class="lx-rp-e is-r2"><path d="M150 150 L250 150"/><path d="M250 150 C 295 150 295 135 335 135"/>'
            '<path d="M250 150 C 295 150 295 175 335 175"/></g>'
            '<g class="lx-rp-e is-l"><path d="M150 150 C 200 150 200 225 250 225"/><path d="M250 225 L335 225"/>'
            '<path d="M40 150 C 90 150 90 275 150 275"/><path d="M150 275 L250 275"/></g>'
            '<g class="lx-rp-dots"><circle cx="40" cy="150" r="7"/><circle cx="150" cy="150" r="7"/><circle cx="250" cy="70" r="7"/>'
            '<circle cx="250" cy="150" r="7"/><circle cx="250" cy="225" r="6"/><circle cx="150" cy="275" r="6"/></g>'
            '<text class="lx-rp-tt" x="44" y="128" text-anchor="middle">1.e4 c6</text>'
            '<text class="lx-rp-tt" x="140" y="128" text-anchor="middle">2.d4 d5</text>'
            '<text class="lx-rp-tt" x="218" y="60" text-anchor="end">3.e5</text>'
            '<text class="lx-rp-tt is-l" x="250" y="250" text-anchor="middle">3.exd5</text>'
            '<text class="lx-rp-pch" x="347" y="16">% = pass chance today</text>'
            '<text class="lx-rp-tn is-r" x="347" y="45">Advance <tspan class="lx-rp-pc">94%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
            '<text class="lx-rp-tn is-r" x="347" y="100">Advance, Short <tspan class="lx-rp-pc">91%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
            '<text class="lx-rp-tn is-r is-on" x="347" y="140">Classical <tspan class="lx-rp-pc is-low">58%</tspan> <tspan class="lx-rp-dd">▴</tspan></text>'
            '<text class="lx-rp-tn is-r" x="347" y="180">3.Nd2 <tspan class="lx-rp-pc">83%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
            '<text class="lx-rp-tn is-l" x="347" y="230">Exchange · not learned yet</text>'
            '<text class="lx-rp-tn is-l" x="262" y="280">2.Nc3, 2.Nf3, 2.c4 · not learned yet</text>'
            '<g class="lx-rp-pop"><path class="lx-rp-popbox" d="M486 112h256a10 10 0 0 1 10 10v74a10 10 0 0 1-10 10h-256a10 10 0 0 1-10-10v-50l-10-10 10-10v-4a10 10 0 0 1 10-10z"/>'
            '<text class="lx-rp-pt" x="494" y="136">Classical</text><text class="lx-rp-pc is-low lx-rp-pbig" x="740" y="136" text-anchor="end">58%</text>'
            '<text class="lx-rp-ps" x="494" y="156">Failed in the last two reviews</text>'
            '<rect class="lx-rp-pb is-primary" x="494" y="166" width="114" height="30" rx="15"/><text class="lx-rp-pbt is-primary" x="551" y="186" text-anchor="middle">Relearn</text>'
            '<rect class="lx-rp-pb" x="618" y="166" width="114" height="30" rx="15"/><text class="lx-rp-pbt" x="675" y="186" text-anchor="middle">Review</text></g></svg>')

REP_LINES = [  # (name, moves, pass chance %, batch, failed twice and opened in the mockup)
    ("Advance", "1.e4 c6 2.d4 d5 3.e5 Bf5 4.Nf3 e6", 94, 1, False),
    ("Advance, Short", "1.e4 c6 2.d4 d5 3.e5 Bf5 4.Be2 e6", 91, 1, False),
    ("3.Nd2", "1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 Bf5", 83, 2, False),
    ("Classical", "1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4 Bf5", 58, 2, True),
]


def rep_opening():
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{REP_MOCKTAG}<b>Caro-Kann Defense · you play Black</b></div>'
            '<div class="lx-mock-body"><p class="lx-rp-h is-tree">What you have learned · tap a line</p>' + REP_TREE
            + '<ol class="lx-rp-lines lx-rp-lines-narrow">' + "".join(
                f'<li class="lx-rp-li{" is-relearn" if rl else ""}"><div class="lx-rp-lhead"><b>{n}</b><span class="lx-rp-pcn">{pc}%</span></div>'
                + ('<div class="lx-rp-lmore"><small>Failed in the last two reviews</small><div class="lx-adj-btns">'
                   '<span class="lx-btn is-primary">Relearn</span><span class="lx-btn">Review</span></div></div>' if rl else '') + '</li>'
                for n, mv, pc, b, rl in REP_LINES) + '</ol>'
            '<div class="lx-adj-btns"><span class="lx-btn is-primary">Review opening</span><span class="lx-btn">Learn a new batch</span></div>'
            '</div></div>')


def _rep_phone(step, title, body):
    return (f'<div class="lx-rp-phone"><div class="lx-rp-step">Step {step}</div><div class="lx-rp-screen">'
            f'<div class="lx-rp-pbar"><b>{title}</b></div><div class="lx-rp-pbody">{body}</div></div></div>')


def _rep_pick(name, side, moves, note, on=False):
    return (f'<div class="lx-rp-pick{" is-on" if on else ""}"><div>{rep_board(moves, side == "Black", name)}</div>'
            f'<div><b>{name}</b><small>{note}</small></div></div>')


def rep_start():
    s1 = _rep_phone(1, "Start an opening", '<div class="lx-rp-search">Search openings</div>'
                    + _rep_pick("Sicilian Defense", "Black", ["e2e4", "c7c5"], "1.e4 c5 · Black's choice")
                    + _rep_pick("French Defense", "Black", ["e2e4", "e7e6"], "1.e4 e6 · Black's choice", on=True)
                    + _rep_pick("Queen's Gambit", "White", REP_QGD[:3], "1.d4 d5 2.c4 · White's choice"))
    s2 = _rep_phone(2, "French Defense", '<p class="lx-mock-q">Which side do you want to learn?</p><div class="lx-rp-sides">'
                    '<div class="lx-sidebtn is-picked"><span class="lx-side is-black">Black</span><b>You play it</b><small>Suggested</small></div>'
                    '<div class="lx-sidebtn"><span class="lx-side is-white">White</span><b>You face it</b><small>Prepare for Black</small></div></div>')
    s3 = _rep_phone(3, "Your first batch", '<p class="lx-rp-ptitle">French Defense · Black</p>'
                    '<p class="lx-rp-pnote">The main line, the moves most players choose:</p>'
                    '<p class="lx-rp-moves">1.e4 e6 2.d4 d5 3.Nc3 Nf6 4.e5 Nfd7 …</p>'
                    '<div class="lx-adj-meter"><i style="width:73%"></i></div><p class="lx-rp-pnote">11 of 15 new moves · 3 lines</p>'
                    '<p class="lx-rp-pnote">3 short sessions: today, then on two more days</p>'
                    '<div class="lx-adj-btns"><span class="lx-btn is-primary">Start session 1</span><span class="lx-btn">Change</span></div>')
    arrow = '<span class="lx-rp-arrow" aria-hidden="true">→</span>'
    return f'<div class="lx-rp-phones">{s1}{arrow}{s2}{arrow}{s3}</div>'


def rep_states():
    return ('<svg class="lx-rp-states" viewBox="0 0 640 330" role="img" aria-label="The states of one opening: In study goes to In Repeating '
            'when the batch is studied; In Repeating goes back to In study when you learn a new batch, or when a line fails twice in a row '
            'and gets a restudy session; In Repeating goes to Reviews overdue when a review is missed, and back when the reviews are done">'
            '<defs><marker id="lx-rp-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" class="lx-rp-ahp"/></marker></defs>'
            '<rect class="lx-rp-st is-s" x="20" y="40" width="200" height="74" rx="14"/>'
            '<text class="lx-rp-stt is-s" x="120" y="72" text-anchor="middle">In study</text>'
            '<text class="lx-rp-sts" x="120" y="96" text-anchor="middle">a batch, or lines to relearn</text>'
            '<rect class="lx-rp-st is-r" x="400" y="40" width="200" height="74" rx="14"/>'
            '<text class="lx-rp-stt is-r" x="500" y="72" text-anchor="middle">In Repeating</text>'
            '<text class="lx-rp-sts" x="500" y="96" text-anchor="middle">as long as you like</text>'
            '<rect class="lx-rp-st is-w" x="400" y="236" width="200" height="66" rx="14"/>'
            '<text class="lx-rp-stt is-w" x="500" y="264" text-anchor="middle">Reviews overdue</text>'
            '<text class="lx-rp-sts" x="500" y="286" text-anchor="middle">review the opening</text>'
            '<path class="lx-rp-sa" d="M220 62 C 290 30 330 30 398 62" marker-end="url(#lx-rp-ah)"/>'
            '<text class="lx-rp-sl" x="310" y="26" text-anchor="middle">studied</text>'
            '<path class="lx-rp-sa" d="M398 92 C 330 124 290 124 222 92" marker-end="url(#lx-rp-ah)"/>'
            '<text class="lx-rp-sl" x="310" y="134" text-anchor="middle">you learn a new batch</text>'
            '<path class="lx-rp-sa is-fail" d="M410 114 C 360 210 190 210 130 116" marker-end="url(#lx-rp-ah)"/>'
            '<text class="lx-rp-sl is-fail" x="270" y="214" text-anchor="middle">a line fails twice:</text>'
            '<text class="lx-rp-sl is-fail" x="270" y="234" text-anchor="middle">one restudy session</text>'
            '<path class="lx-rp-sa" d="M470 116 L470 232" marker-end="url(#lx-rp-ah)"/>'
            '<text class="lx-rp-sl" x="480" y="184">a review</text><text class="lx-rp-sl" x="480" y="202">is missed</text>'
            '<path class="lx-rp-sa" d="M560 234 L560 118" marker-end="url(#lx-rp-ah)"/>'
            '<text class="lx-rp-sl" x="570" y="184">reviews</text><text class="lx-rp-sl" x="570" y="202">done</text></svg>'
            '<ol class="lx-rp-states-narrow">'
            '<li class="is-s"><b>In study</b>A batch in its 3 sessions, or a line in one restudy session. When it is studied, it goes to Repeating.</li>'
            '<li class="is-r"><b>In Repeating</b>As long as you like. It goes back to study when you learn a new batch, or when a line fails twice in a row and gets one restudy session.</li>'
            '<li class="is-w"><b>Reviews overdue</b>A review was missed. When you review the opening, it is back in Repeating.</li></ol>')

# ---------------------------------------------------------------- choice tree (An opening is a tree)

# id, parent, x, y, name, move, who plays the move into this node ("w" White, "b" Black), move number
ALEKHINE_CHOICES = [
    ("start", None, 30, 300, "", "", None, None),
    ("n0", "start", 160, 300, "After 4...Nb6", "", None, None),
    ("hunt", "n0", 350, 50, "Hunt", "5.c5", "w", 5),
    ("ex", "n0", 350, 160, "Exchange", "5.exd6", "w", 5),
    ("fp", "n0", 350, 370, "Four Pawns", "5.f4", "w", 5),
    ("mod", "n0", 350, 560, "Modern", "5.Nf3", "w", 5),
    ("vor", "ex", 560, 125, "Voronezh", "7.Be3", "w", 7),
    ("kar", "ex", 560, 195, "Karpov", "7.h3", "w", 7),
    ("tri", "fp", 560, 270, "Trifunovic", "5...Bf5", "b", 5),
    ("fia", "fp", 560, 315, "Fianchetto", "5...g6", "b", 5),
    ("cam", "fp", 560, 360, "Cambridge Gambit", "5...g5", "b", 5),
    ("dxe", "fp", 560, 465, "", "5...dxe5 6.fxe5", "b", 5),
    ("nc6", "dxe", 760, 445, "", "6...Nc6", "b", 6),
    ("kor", "dxe", 760, 525, "Korchnoi", "6...Bf5", "b", 6),
    ("ily", "nc6", 900, 415, "Ilyin-Zhenevsky", "7.Nf3", "w", 7),
    ("tar", "nc6", 900, 475, "Tartakower", "7.Be3", "w", 7),
]
ALEKHINE_SPLIT_TREE = [
    ("start", None, 20, 210, "", "", None, None),
    ("n0", "start", 110, 210, "After 4...Nb6", "", None, None),
    ("hunt", "n0", 280, 40, "Hunt", "5.c5", "w", 5),
    ("ex", "n0", 280, 110, "Exchange", "5.exd6", "w", 5),
    ("fp", "n0", 280, 270, "Four Pawns", "5.f4", "w", 5),
    ("mod", "n0", 280, 400, "Modern", "5.Nf3", "w", 5),
    ("tri", "fp", 440, 185, "Trifunovic", "5...Bf5", "b", 5),
    ("fia", "fp", 440, 235, "Fianchetto", "5...g6", "b", 5),
    ("cam", "fp", 440, 285, "Cambridge", "5...g5", "b", 5),
    ("dxe", "fp", 440, 335, "5...dxe5", "5...dxe5", "b", 5),
]
SIDE_NAME = {"w": "White", "b": "Black"}


def choice_tree(nodes, side, W, H, label, leaf_moves=True):
    node = {n[0]: n for n in nodes}
    kids = {}
    for n in nodes:
        kids.setdefault(n[1], []).append(n[0])
    edges, dots, pills = [], [], []
    for i, p, x, y, name, move, who, num in nodes:
        if p:
            px, py = node[p][2], node[p][3]
            cls = "is-trunk" if who is None else ("is-y" if who == side else "is-w")
            d = (x - px) * .55
            edges.append(f'<path class="lx-ct-e {cls}" d="M{px} {py}C{px + d:.0f} {py} {x - d:.0f} {y} {x} {y}"/>')
        ch = kids.get(i, [])
        if i == "start":
            dots.append(f'<circle class="lx-ct-n is-s" cx="{x}" cy="{y}" r="8"/>')
        elif ch:
            cw, cn = node[ch[0]][6], node[ch[0]][7]
            cls = "is-y" if cw == side else "is-w"
            l1 = " · ".join(t for t in (name, move) if t)
            l2 = f"you choose · move {cn}" if cw == side else f"{SIDE_NAME[cw]} chooses · move {cn}"
            w = max(len(l1) * 8.6, len(l2) * 7.6) + 22
            dots.append(f'<circle class="lx-ct-n {cls}" cx="{x}" cy="{y}" r="11"/>')
            pills.append(f'<g class="lx-ct-pill {cls}"><rect x="{x - w / 2:.0f}" y="{y - 56}" width="{w:.0f}" height="42" rx="10"/>'
                         f'<text class="lx-ct-pt" x="{x}" y="{y - 38}" text-anchor="middle">{html.escape(l1)}</text>'
                         f'<text class="lx-ct-ps" x="{x}" y="{y - 21}" text-anchor="middle">{l2}</text></g>')
        else:
            dots.append(f'<circle class="lx-ct-leaf" cx="{x}" cy="{y}" r="7"/>'
                        f'<text class="lx-ct-name" x="{x + 14}" y="{y + 6}">{html.escape(name)}'
                        + (f' <tspan class="lx-ct-lm">{html.escape(move)}</tspan>' if leaf_moves else "") + '</text>')
    return (f'<div class="lx-graph-wrap"><svg class="lx-chart lx-ct" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(label)}">'
            + "".join(edges + dots + pills) + "</svg></div>")


def alekhine_choices():
    return (choice_tree(ALEKHINE_CHOICES, "b", 1150, 590,
                        "The Alekhine Defense drawn as a tree from Black's side. After the shared start White chooses on move 5 between the Hunt, "
                        "the Exchange, the Four Pawns Attack and the Modern; in the Exchange White chooses again on move 7, between Voronezh and "
                        "Karpov; in the Four Pawns Attack you choose on move 5, between Trifunovic, Fianchetto, the Cambridge Gambit and 5...dxe5, "
                        "and on move 6, between 6...Nc6 and Korchnoi; after 6...Nc6 White chooses on move 7, between Ilyin-Zhenevsky and the Tartakower.")
            + legend([("is-ctw", "White chooses: be ready for every branch"), ("is-cty", "you choose: keep one branch")]))


def side_trees():
    def one(side, title):
        lab = (f"The first two splits of the Alekhine Defense learned as {title}: "
               + ("White chooses on move 5 and you choose your answer to 5.f4" if side == "b"
                  else "you choose on move 5 and Black chooses the answer to 5.f4"))
        return f'<div class="lx-bm-side"><p class="lx-bm-title">{title}</p>' + choice_tree(ALEKHINE_SPLIT_TREE, side, 600, 430, lab, leaf_moves=False) + "</div>"
    return ('<div class="lx-bm-pair">' + one("b", "As Black") + one("w", "As White") + "</div>"
            + legend([("is-ctw", "your opponent chooses: be ready for every branch"), ("is-cty", "you choose: keep one branch")]))


# ---------------------------------------------------------------- page regions

FIGS = dict(BOARDS)
FIGS.update({"alekhine-static": alekhine_static, "alekhine-explorer": alekhine_explorer, "caro-batches": caro_svg, "caro-dfs": lambda: caro_svg("dfs"),
             "memory-chart": memory_chart, "mainline-tree": mainline_tree, "study-calendar": study_calendar, "help-steps": help_steps,
             "batch-count": batch_count, "alekhine-choices": alekhine_choices, "side-trees": side_trees, "journey": journey,
             "learning-loop": learning_loop, "student-timeline": student_timeline,
             "rep-home": rep_home, "rep-card": rep_card_parts, "rep-opening": rep_opening, "rep-start": rep_start,
             "rep-states": rep_states})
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
