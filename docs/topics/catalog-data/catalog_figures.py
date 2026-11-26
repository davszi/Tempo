#!/usr/bin/env python3
"""Draw the data figures of opening-catalog.html from the tracked seed catalog.

Reads `backend/tempo_demo.sqlite` read-only (SQLite URI `mode=ro`), checks its
SHA-256 against the identity recorded in `catalog-data.md`, asserts every
number the page states, and writes inline SVG into the marked regions of
`index.md`:

    <!-- figure-svg: NAME -->  ...generated...  <!-- /figure-svg: NAME -->

Each region holds a wide drawing and a narrow one; the page stylesheet shows
the wide drawing in a container of 640 px or more and the narrow one below.
The drawings use the kit's dark figure palette, as inline SVG on a page does.

Move notation (SAN) for the drawn lines was converted once from their UCI
moves with chess.js 1.4.0 (the frontend's dependency); the script checks that
each SAN list has one entry per stored UCI move and that the stored moves
still equal the UCI strings below.

Run from the repository root with the documentation interpreter:

    python docs/topics/catalog-data/catalog_figures.py          # write
    python docs/topics/catalog-data/catalog_figures.py --check  # compare only
"""
from __future__ import annotations

import argparse
import hashlib
import html
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".docs-kit" / "tooling"))
from figure_themes import DARK as C  # noqa: E402

DB = ROOT / "backend" / "tempo_demo.sqlite"
PAGE = Path(__file__).with_name("index.md")
SEED_SHA256 = "5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0"
HELD = "#5b6b80"

# Stored UCI moves and their SAN (chess.js 1.4.0) for the drawn lines.
UCI = {
    982: "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4",
    995: "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 c4c5",
    996: "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4 d5b6 g1f3 c8g4 f1e2",
}
SAN = {
    982: "e4 Nf6 e5 Nd5 d4 d6 c4",
    984: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 exd6",
    985: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 exd6 cxd6 Nc3 g6 h3 Bg7 Nf3 O-O Be2 Nc6 O-O Bf5 Bf4",
    986: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 exd6 cxd6 Nc3 g6 Be3 Bg7 Rc1 O-O b3",
    987: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4",
    988: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 g5",
    989: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 g6",
    990: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Nc6 Nf3 Bg4 e6 fxe6 c5",
    991: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Bf5 Nc3 e6 Nf3 Be7 Be2 O-O O-O f6",
    992: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Nc6 Be3",
    993: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 dxe5 fxe5 Nc6 Be3 Bf5 Nc3 e6 Nf3 Qd7 Be2 O-O-O O-O Be7",
    994: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 f4 Bf5",
    995: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 c5",
    996: "e4 Nf6 e5 Nd5 d4 d6 c4 Nb6 Nf3 Bg4 Be2",
}

# Numbers the page and its record state; the script fails when the data differ.
EXPECT = {
    "lines": 2719, "families": 82, "white_families": 43, "black_families": 39,
    "white_lines": 1279, "black_lines": 1440, "leaves": 1889, "headings": 830,
    "with_parent": 1774, "roots": 945, "top5": 1082, "single_line_families": 17,
    "median_family": 10, "leaf_min": 7, "leaf_max": 36, "leaf_median": 11,
    "max_depth": 10, "alekhine_family_lines": 36, "tree_lines": 14, "tree_leaves": 10,
    "events_982": 21, "player_lines": 2, "events": 34,
}
TOP5 = [("Sicilian Defense", 293), ("Queen's Gambit", 234), ("Ruy Lopez", 216),
        ("Italian Game", 179), ("French Defense", 160)]


# ---------------------------------------------------------------- data

def load():
    digest = hashlib.sha256(DB.read_bytes()).hexdigest()
    if digest != SEED_SHA256:
        sys.exit(f"seed catalog changed: sha256 {digest}; update the record before redrawing")
    db = sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)
    rows = db.execute(
        "SELECT o.line_id, o.parent_line_id, o.name, o.moves_uci, f.name, f.family_side, "
        "NOT EXISTS (SELECT 1 FROM opening_lines c WHERE c.parent_line_id = o.line_id) "
        "FROM opening_lines o JOIN opening_families f USING (family_id)").fetchall()
    fam_sides = dict(db.execute("SELECT family_side, COUNT(*) FROM opening_families GROUP BY 1").fetchall())
    events_982 = db.execute("SELECT event_type, mode, session_id, fsrs_rating FROM practice_events "
                            "WHERE line_id = 982 ORDER BY event_id").fetchall()
    progress = db.execute("SELECT player_id, line_id, learned_at, last_reviewed_at, next_review_at "
                          "FROM player_lines ORDER BY line_id").fetchall()
    n_events = db.execute("SELECT COUNT(*) FROM practice_events").fetchone()[0]
    eco_982 = db.execute("SELECT eco FROM opening_lines WHERE line_id = 982").fetchone()[0]
    db.close()

    line = {r[0]: r for r in rows}
    kids = defaultdict(list)
    for r in rows:
        if r[1] is not None:
            kids[r[1]].append(r[0])
    plies = lambda i: len(line[i][3].split())  # noqa: E731
    leaves = [r[0] for r in rows if r[6]]
    fam = Counter(r[4] for r in rows)
    sizes = sorted(fam.values(), reverse=True)

    def depth(i):
        d = 0
        while line[i][1] is not None:
            i, d = line[i][1], d + 1
        return d

    def subtree(i):
        return [i] + [j for k in kids[i] for j in subtree(k)]

    tree = subtree(982)
    got = {
        "lines": len(rows), "families": len(fam), "white_families": fam_sides["white"],
        "black_families": fam_sides["black"],
        "white_lines": sum(r[5] == "white" for r in rows), "black_lines": sum(r[5] == "black" for r in rows),
        "leaves": len(leaves), "headings": len(rows) - len(leaves),
        "with_parent": sum(r[1] is not None for r in rows), "roots": sum(r[1] is None for r in rows),
        "top5": sum(sizes[:5]), "single_line_families": sizes.count(1), "median_family": median(sizes),
        "leaf_min": min(map(plies, leaves)), "leaf_max": max(map(plies, leaves)),
        "leaf_median": median(map(plies, leaves)), "max_depth": max(depth(r[0]) for r in rows),
        "alekhine_family_lines": fam["Alekhine Defense"], "tree_lines": len(tree),
        "tree_leaves": sum(line[i][6] for i in tree), "events_982": len(events_982),
        "player_lines": len(progress), "events": n_events,
    }
    bad = {k: (got[k], v) for k, v in EXPECT.items() if got[k] != v}
    if bad:
        sys.exit(f"recorded numbers no longer match the seed (got, expected): {bad}")
    if fam.most_common(5) != TOP5:
        sys.exit(f"top families changed: {fam.most_common(5)}")
    for i, moves in UCI.items():
        assert line[i][3] == moves, (i, line[i][3])
    for i in tree:
        assert len(SAN[i].split()) == plies(i), i
    assert eco_982 == "B03"
    hist = {kind: Counter(plies(r[0]) for r in rows if r[6] == kind) for kind in (1, 0)}
    return dict(line=line, kids=kids, plies=plies, sizes=sizes, fam=fam, hist=hist,
                events_982=events_982, progress=progress)


# ---------------------------------------------------------------- SVG helpers

def esc(s):
    return html.escape(str(s), quote=True)


def n1(v):
    """A coordinate rounded to one decimal, without trailing zeros."""
    return f"{round(v, 1):g}"


def text(x, y, s, size=17, fill=C.ink, anchor="start", weight=400, mono=False, extra="", tail=None, halo=False):
    # Font families, the default fill and letter-spaced labels come from classes in opening-catalog.css.
    cls = " ".join(c for c in ("m" if mono else "", {600: "b", 700: "h"}.get(weight, ""),
                                "k" if "letter-spacing" in extra else "", "o" if halo else "") if c)
    c = f' class="{cls}"' if cls else ""
    f = f' fill="{fill}"' if fill != C.ink else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    t = ""
    if tail:  # (text, size, fill): a quieter run after the main text, e.g. a length
        t = f'<tspan dx="8" font-size="{n1(tail[1])}" fill="{tail[2]}" class="r">{esc(tail[0])}</tspan>'
    return f'<text x="{n1(x)}" y="{n1(y)}" font-size="{n1(size)}"{c}{f}{a}>{esc(s)}{t}</text>'


def rect(x, y, w, h, fill="none", stroke=None, rx=0, extra=""):
    s = f' stroke="{stroke}"' if stroke else ""
    r = f' rx="{n1(rx)}"' if rx else ""
    return f'<rect x="{n1(x)}" y="{n1(y)}" width="{n1(w)}" height="{n1(h)}" fill="{fill}"{s}{r}{extra}/>'


def line_(x1, y1, x2, y2, stroke=C.line, width=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{n1(x1)}" y1="{n1(y1)}" x2="{n1(x2)}" y2="{n1(y2)}" stroke="{stroke}" '
            f'stroke-width="{n1(width)}"{d}/>')


def path(d, stroke=C.line, width=1.5, fill="none", dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    d = re.sub(r"-?\d+\.\d+", lambda m: n1(float(m.group(0))), d)
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{n1(width)}"{ds}/>'


def circle(x, y, r, fill="none", stroke=None, width=2):
    s = f' stroke="{stroke}" stroke-width="{n1(width)}"' if stroke else ""
    return f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(r)}" fill="{fill}"{s}/>'


def arrow(x1, y1, x2, y2, color=C.sub, width=2, head=9):
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = head * 0.5 * math.sin(a), -head * 0.5 * math.cos(a)
    return (line_(x1, y1, bx, by, color, width)
            + f'<path d="M{n1(x2)} {n1(y2)}L{n1(bx + px)} {n1(by + py)}L{n1(bx - px)} {n1(by - py)}z" fill="{color}"/>')


def bar(x, y, w, h):
    """One rectangle as a path segment."""
    return f"M{n1(x)} {n1(y)}h{n1(w)}v{n1(h)}h{n1(-w)}z"


def svg(w, h, label, body, cls):
    return (f'<svg class="oc-svg {cls}" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title>{body}</svg>')


def pair(label, wide, narrow):
    return (f'<div class="oc-draw">{svg(wide[0], wide[1], label, wide[2], "oc-wide")}'
            f'{svg(narrow[0], narrow[1], label, narrow[2], "oc-narrow")}</div>')


def num(n):
    return f"{n:,}"


def width_of(s, size, mono=False):
    return len(s) * size * (0.63 if mono else 0.52)


def clip(s, size, room, mono=False):
    if width_of(s, size, mono) <= room:
        return s
    while s and width_of(s + " …", size, mono) > room:
        s = s.rsplit(" ", 1)[0]
    return s + " …"


def notation(san, start):
    """Moves from ply `start` on, numbered: 4…Nb6 5.c5."""
    out = []
    for i, m in enumerate(san.split()[start:], start):
        n = i // 2 + 1
        out.append(f"{n}.{m}" if i % 2 == 0 else (f"{n}…{m}" if i == start else m))
    return " ".join(out)


# ---------------------------------------------------------------- Figure: provenance pipeline

def provenance(_d):
    stages = [
        ("Lichess source", "named lines · fetched 2026-11-11", 3865, 140, (91, 49, 0), "lines", None),
        ("Length filter", "keep lines of 7 plies or more", 2719, 91, (79, 12, 0), "lines",
         "1,146 short lines removed"),
        ("Family regrouping", "Accepted, Declined join gambit", 2719, 82, (79, 0, 3), "lines",
         "12 families merged away, 3 created"),
    ]

    def dots(x, y, counts, per_row, step, r):
        # One round-capped path per dot state keeps the markup small.
        out, k = [], 0
        kept, gone, made = counts
        for color, width, n in ((C.sub, 2 * r, kept), (C.accent, 2 * r, made), (HELD, 1.2 * r, gone)):
            d = []
            for _ in range(n):
                d.append(f"M{n1(x + (k % per_row) * step + r)} {n1(y + (k // per_row) * step + r)}h0")
                k += 1
            if d:
                out.append(f'<path d="{"".join(d)}" stroke="{color}" stroke-width="{n1(width)}" '
                           'stroke-linecap="round"/>')
        return "".join(out)

    def stage(x, y, w, s, last, compact):
        name, sub, lines, fams, counts, _, note = s
        hs = 15 if compact else 17
        out = [text(x, y, name.upper(), 13 if compact else 14, C.accent if last else C.dim, weight=600, mono=True,
                    extra=' letter-spacing="1.5"'),
               text(x, y + hs + 6, sub, hs - 1 if compact else hs - 2, C.sub)]
        by = y + (44 if compact else 50)
        full = w * lines / 3865
        out.append(rect(x, by, w * 2719 / 3865, 22, C.accent if last else C.sub, rx=3))
        if lines > 2719:
            out.append(rect(x + w * 2719 / 3865 + 2, by, full - w * 2719 / 3865 - 2, 22, "none", HELD, 3,
                            ' stroke-dasharray="4 3"'))
        out.append(text(x, by + 52, num(lines), 30 if compact else 34, C.ink, weight=700))
        out.append(text(x + width_of(num(lines), 34 if not compact else 30) + 8, by + 52, "lines",
                        hs, C.sub))
        dy = by + 74
        per_row = 20 if compact else 20
        step = 12.5 if compact else 12
        out.append(dots(x, dy, counts, per_row, step, 4.2))
        rows = -(-(sum(counts)) // per_row)
        fy = dy + rows * step + 26
        out.append(text(x, fy, f"{fams} families", hs + 3, C.ink, weight=600))
        if note:
            out.append(text(x, fy + hs + 8, note, hs - 2, C.dim))
        return "".join(out)

    # wide: three stages, then the two consumers
    W, H = 1000, 380
    body = []
    xs = [10, 270, 530]
    for i, s in enumerate(stages):
        body.append(stage(xs[i], 24, 240, s, i == 2, False))
        if i < 2:
            body.append(arrow(xs[i] + 244, 86, xs[i + 1] - 8, 86, C.dim, 2))
    cx = 800
    body.append(arrow(cx - 22, 86, cx - 4, 86, C.accent, 2))
    body.append(text(cx, 30, "READ BY", 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    for j, (title, line1, line2) in enumerate((("Practice app", "Learning offers", "the 1,889 leaves"),
                                               ("Simulator", "reads all", "2,719 lines"))):
        y = 52 + j * 150
        body.append(rect(cx, y, 190, 126, C.panel, C.line, 10))
        body.append(text(cx + 16, y + 34, title, 19, C.ink, weight=600))
        body.append(text(cx + 16, y + 66, line1, 16.5, C.sub))
        body.append(text(cx + 16, y + 92, line2, 16.5, C.sub))
    legend_y = 362
    body.append(circle(18, legend_y - 5, 4.2, C.sub) + text(28, legend_y, "family", 14, C.dim))
    body.append(circle(98, legend_y - 5, 2.5, HELD) + text(108, legend_y, "family removed", 14, C.dim))
    body.append(circle(240, legend_y - 5, 4.2, C.accent) + text(250, legend_y, "family created", 14, C.dim))
    body.append(rect(380, legend_y - 12, 26, 12, "none", HELD, 2, ' stroke-dasharray="4 3"')
                + text(414, legend_y, "lines removed", 14, C.dim))
    wide = (W, H, "".join(body))

    # narrow: stages stacked, consumers last
    NW = 300
    nb, y = [], 18
    for i, s in enumerate(stages):
        nb.append(stage(8, y, 250, s, i == 2, True))
        y += 272 if i == 0 else 262
    for j, (title, line1) in enumerate((("Practice app", "Learning offers the 1,889 leaves"),
                                        ("Simulator", "reads all 2,719 lines"))):
        nb.append(rect(8, y, 284, 64, C.panel, C.line, 10))
        nb.append(text(22, y + 26, title, 16, C.ink, weight=600))
        nb.append(text(22, y + 50, line1, 14, C.sub))
        y += 76
    narrow = (NW, y + 4, "".join(nb))
    return pair("From 3,865 named Lichess lines in 140 families to the catalog of 2,719 lines in 82 families, "
                "read by the practice app and the simulator", wide, narrow)


# ---------------------------------------------------------------- Figure: the Alekhine tree

def short_name(d, i):
    name, parent = d["line"][i][2], d["line"][i][1]
    while parent:  # strip the nearest ancestor's name that this name starts with
        pname = d["line"][parent][2]
        if name.startswith(pname + ", "):
            return name[len(pname) + 2:]
        parent = d["line"][parent][1]
    if name.startswith("Alekhine Defense: "):
        return name[len("Alekhine Defense: "):]
    return name


def tree_layout(d):
    kids, line = d["kids"], d["line"]
    order = lambda i: sorted(kids[i], key=lambda k: line[k][3])  # noqa: E731
    rows, pos = [], {}

    def walk(i, depth):
        ch = order(i)
        if not ch:
            pos[i] = (depth, len(rows))
            rows.append(i)
        else:
            for k in ch:
                walk(k, depth + 1)
            pos[i] = (depth, sum(pos[k][1] for k in ch) / len(ch))
    walk(982, 0)
    pre = []

    def pre_walk(i, depth):
        pre.append((i, depth))
        for k in order(i):
            pre_walk(k, depth + 1)
    pre_walk(982, 0)
    return pos, rows, order, pre


def alekhine_tree(d, detail):
    line, plies = d["line"], d["plies"]
    pos, rows, order, pre = tree_layout(d)
    W = 1000
    cols = [22, 300, 500, 690]
    top, pitch = (62, 54) if detail else (60, 42)
    H = top + pitch * (len(rows) - 1) + (60 if detail else 34)
    xy = {i: (cols[dep] , top + r * pitch) for i, (dep, r) in pos.items()}
    body = []
    for i, (x, y) in xy.items():
        for k in order(i):
            kx, ky = xy[k]
            mx = x + (kx - x) * 0.45
            body.append(path(f"M{x:g} {y:g} C{mx:g} {y:g} {mx:g} {ky:g} {kx:g} {ky:g}", C.line, 2))
    for i, (x, y) in xy.items():
        leaf = not d["kids"][i]
        parent = line[i][1]
        start = plies(parent) if parent else 0
        moves = notation(SAN[i], start)
        name = short_name(d, i)
        if leaf:
            body.append(circle(x, y, 8, C.accent))
            nx = x + 16
            room = W - nx - 6
            label = name
            body.append(text(nx, y + (-3 if detail else 6), clip(label, 17, room - 80), 17, C.ink, weight=600,
                             tail=(f"{plies(i)} plies", 15, C.dim)))
            if detail:
                body.append(text(nx, y + 17, clip(moves, 15, room, True), 15, C.sub, mono=True))
        else:
            body.append(circle(x, y, 8, C.bg, C.sub, 2.5))
            label_room = (cols[pos[i][0] + 1] - x - 14) if pos[i][0] < 3 else 200
            if i == 982:
                body.append(text(x - 6, y - 40, "Alekhine Defense", 19, C.ink, weight=700))
                body.append(text(x - 6, y - 18, clip("1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4", 15, label_room + 30, True),
                                 15, C.sub, mono=True))
                body.append(text(x - 6, y + 30, "heading · 7 plies", 15, C.dim))
            else:
                body.append(text(x - 6, y - 16 if detail else y - 14, clip(name, 16.5, label_room + 10), 16.5,
                                 C.ink, weight=600, halo=True))
                if detail:
                    body.append(text(x - 6, y + 26, clip(moves, 14, label_room + 10, True), 14, C.sub, mono=True,
                                     halo=True))
    # legend
    ly = H - 12
    body.append(circle(cols[0] + 6, ly - 5, 7, C.accent) + text(cols[0] + 20, ly, "leaf: can start Learning", 15, C.sub))
    body.append(circle(cols[0] + 246, ly - 5, 7, C.bg, C.sub, 2.5)
                + text(cols[0] + 260, ly, "heading: extended by a stored line", 15, C.sub))
    wide = (W, H, "".join(body))

    # narrow: indented list tree
    NW, npitch = 300, (46 if detail else 40)
    nb, y0 = [], 22
    ny = {}
    for r, (i, dep) in enumerate(pre):
        ny[i] = (14 + dep * 20, y0 + r * npitch)
    for i, (x, y) in ny.items():
        for k in order(i):
            kx, ky = ny[k]
            nb.append(path(f"M{x:g} {y + 8:g} V{ky:g} H{kx - 8:g}", C.line, 1.5))
    for i, (x, y) in ny.items():
        leaf = not d["kids"][i]
        parent = line[i][1]
        start = plies(parent) if parent else 0
        name = "Alekhine Defense" if i == 982 else short_name(d, i)
        nx = x + 12
        if leaf:
            nb.append(circle(x, y, 6, C.accent))
        else:
            nb.append(circle(x, y, 6, C.bg, C.sub, 2))
        nb.append(text(nx, y + 5, clip(name, 14, NW - nx - 40), 14, C.ink, weight=600,
                       tail=(f"· {plies(i)}", 13, C.dim)))
        if detail:
            nb.append(text(nx, y + 22, clip(notation(SAN[i], start), 12.5, NW - nx - 4, True), 12.5, C.sub,
                           mono=True))
    ly = y0 + len(pre) * npitch + 4
    nb.append(circle(14, ly - 5, 6, C.accent) + text(26, ly, "leaf", 13, C.sub))
    nb.append(circle(78, ly - 5, 6, C.bg, C.sub, 2) + text(90, ly, "heading · number = plies", 13, C.sub))
    narrow = (NW, ly + 12, "".join(nb))
    return pair("The 14 stored lines under Alekhine Defense, line 982: four headings and ten leaves, "
                "each child extending its parent's moves", wide, narrow)


# ---------------------------------------------------------------- Figure: family sizes

def family_sizes(d):
    sizes = d["sizes"]

    def chart(W, H, left, bottom, top, fs, label_top5, bar_gap):
        plot_w, plot_h = W - left - 10, H - bottom - top
        bw = plot_w / len(sizes)
        y = lambda v: top + plot_h * (1 - v / 300)  # noqa: E731
        out = []
        for v in (100, 200, 300):
            out.append(line_(left, y(v), W - 10, y(v), C.line, 1))
            out.append(text(left - 8, y(v) + 5, str(v), fs - 2, C.dim, "end"))
        out.append(line_(left, y(0), W - 10, y(0), C.dim, 1.2))
        out.append(text(left - 8, y(0) + 5, "0", fs - 2, C.dim, "end"))
        bars = {C.accent: [], C.sub: []}  # one path per colour keeps the markup small
        for k, v in enumerate(sizes):
            x = left + k * bw + bar_gap / 2
            bars[C.accent if k < 5 else C.sub].append(bar(x, y(v), bw - bar_gap, y(0) - y(v)))
        out += [f'<path d="{"".join(b)}" fill="{c}"/>' for c, b in bars.items()]
        # median line
        out.append(line_(left, y(10), W - 10, y(10), C.warm, 1.5, "6 4"))
        # single-line families bracket
        x0, x1 = left + (len(sizes) - 17) * bw, left + len(sizes) * bw
        out.append(path(f"M{x0 + 1:.1f} {y(0) + 8:.1f} V{y(0) + 14:.1f} H{x1 - 1:.1f} V{y(0) + 8:.1f}", C.dim, 1.5))
        return out, y, bw

    # wide
    W, H = 1000, 400
    out, y, bw = chart(W, H, 52, 50, 18, 17, True, 3)
    left = 52
    lx = left + 5 * bw + 70
    for k, (name, v) in enumerate(TOP5):
        bx = left + k * bw + bw / 2
        ty = y(v)
        out.append(line_(bx + bw / 2, ty, lx - 8, ty, C.line, 1))
        out.append(text(lx, ty + 6, name, 17, C.ink, weight=600))
        out.append(text(lx + width_of(name, 17) + 12, ty + 6, num(v), 17, C.accent, weight=600))
    out.append(text(lx + 330, y(250), "1,082", 46, C.accent, weight=700))
    out.append(text(lx + 330, y(250) + 30, "of 2,719 lines are in these five", 17, C.sub))
    out.append(text(lx + 330, y(250) + 54, "families: 40%", 17, C.sub))
    out.append(text(W - 14, y(10) - 10, "median family: 10 lines", 16, C.warm, "end"))
    x0 = left + (82 - 17) * bw
    out.append(text((x0 + W - 10) / 2, y(0) + 36, "17 families with one line", 16, C.dim, "middle"))
    out.append(text(left, y(0) + 36, "82 families, largest first", 16, C.dim))
    wide = (W, H, "".join(out))

    # narrow
    NW, NH = 300, 330
    nout, ny, nbw = chart(NW, NH, 36, 44, 14, 14.5, False, 1)
    for k, (name, v) in enumerate(TOP5):
        ty = 24 + k * 22
        nout.append(text(96, ty, f"{name}", 13, C.ink, weight=600))
        nout.append(text(NW - 12, ty, num(v), 13, C.accent, "end", 600))
    nout.append(text(96, 24 + 5 * 22 + 4, "top five: 1,082 lines (40%)", 13, C.accent, weight=600))
    nout.append(text(NW - 12, ny(10) - 6, "median 10", 13, C.warm, "end"))
    nout.append(text(NW - 10, ny(0) + 32, "17 with one line", 13, C.dim, "end"))
    nout.append(text(36, ny(0) + 32, "82 families", 13, C.dim))
    narrow = (NW, NH, "".join(nout))
    return pair("Lines per family for all 82 families, largest first: Sicilian Defense 293, Queen's Gambit 234, "
                "Ruy Lopez 216, Italian Game 179, French Defense 160; median 10; 17 families have one line",
                wide, narrow)


# ---------------------------------------------------------------- Figure: line lengths

def line_lengths(d):
    leaf, head = d["hist"][1], d["hist"][0]
    xs = list(range(7, 37))

    def chart(W, H, left, bottom, top, fs, gap):
        pw, ph = W - left - 10, H - bottom - top
        bw = pw / len(xs)
        y = lambda v: top + ph * (1 - v / 320)  # noqa: E731
        out = []
        for v in (100, 200, 300):
            out.append(line_(left, y(v), W - 10, y(v), C.line, 1))
            out.append(text(left - 8, y(v) + 5, str(v), fs - 2, C.dim, "end"))
        out.append(line_(left, y(0), W - 10, y(0), C.dim, 1.2))
        out.append(text(left - 8, y(0) + 5, "0", fs - 2, C.dim, "end"))
        leaves, heads = [], []
        for k, p in enumerate(xs):
            x = left + k * bw + gap / 2
            a, b = leaf.get(p, 0), head.get(p, 0)
            if a:
                leaves.append(bar(x, y(a), bw - gap, y(0) - y(a)))
            if b:
                heads.append(bar(x, y(a + b), bw - gap, y(a) - y(a + b)))
            if p in (7, 11, 15, 20, 25, 30, 36):
                out.append(text(x + (bw - gap) / 2, y(0) + fs + 4, str(p), fs - 2, C.dim, "middle"))
        out.append(f'<path d="{"".join(leaves)}" fill="{C.accent}"/>')
        out.append(f'<path d="{"".join(heads)}" fill="{C.violet}" fill-opacity="0.75"/>')
        mx = left + (11 - 7) * bw + bw / 2
        return out, y, mx

    W, H = 1000, 340
    out, y, mx = chart(W, H, 52, 58, 16, 17, 4)
    out.append(line_(mx, y(0), mx, y(300), C.warm, 1.5, "6 4"))
    out.append(text(mx + 8, y(300) + 6, "median leaf: 11 plies", 16, C.warm))
    out.append(text(52, H - 6, "plies (half-moves) in the line", 16, C.dim))
    lx = 640
    out.append(rect(lx, 40, 16, 16, C.accent) + text(lx + 24, 54, "1,889 leaves (7 to 36 plies)", 17, C.ink))
    out.append(rect(lx, 70, 16, 16, C.violet, extra=' fill-opacity="0.75"')
               + text(lx + 24, 84, "830 headings (7 to 28 plies)", 17, C.ink))
    wide = (W, H, "".join(out))
    NW, NH = 300, 300
    nout, ny, nmx = chart(NW, NH, 36, 74, 70, 14.5, 1)
    nout.append(line_(nmx, ny(0), nmx, ny(300), C.warm, 1.5, "6 4"))
    nout.append(text(nmx + 6, ny(300) + 4, "median leaf: 11", 13, C.warm))
    nout.append(rect(8, 8, 12, 12, C.accent) + text(26, 19, "1,889 leaves, 7 to 36 plies", 13, C.ink))
    nout.append(rect(8, 30, 12, 12, C.violet, extra=' fill-opacity="0.75"')
                + text(26, 41, "830 headings, 7 to 28 plies", 13, C.ink))
    nout.append(text(34, NH - 8, "plies (half-moves)", 13, C.dim))
    narrow = (NW, NH, "".join(nout))
    return pair("Number of lines by length in plies, leaves and headings stacked; leaves run from 7 to 36 plies "
                "with median 11", wide, narrow)


# ---------------------------------------------------------------- Figure: sides

def sides(d, with_split):
    san = SAN[995].split()
    rows = [("black", "Black", "the family's side: the browser's choice"),
            ("white", "White", "chosen in the backend or terminal demo"),
            ("both", "Both", "every move, from both sides")]

    def strip(x, y, cw, gap, fs, labw, compact):
        out = []
        # header chips: the line itself
        for k, m in enumerate(san):
            cx = x + labw + k * (cw + gap)
            label = f"{k // 2 + 1}.{m}" if k % 2 == 0 and not compact else m
            white = k % 2 == 0
            out.append(rect(cx, y, cw, 34, "#d8dee6" if white else "#1b2430", C.line, 6))
            out.append(text(cx + cw / 2, y + 23, label, fs, "#0d1117" if white else C.ink, "middle", 600, True))
        if not compact:
            out.append(text(x, y + 23, "Line 995", fs + 1, C.ink, weight=600))
        ry = y + 54
        for key, name, note in rows:
            if compact:
                out.append(text(x, ry + 2, f"Session side: {name}", fs, C.ink if key != "black" else C.accent, weight=600))
                out.append(text(x, ry + 20, note, fs - 1, C.dim))
                ry += 30
            else:
                out.append(text(x, ry + 18, f"Session: {name}", fs + 1, C.accent if key == "black" else C.ink,
                                weight=600))
                out.append(text(x, ry + 38, note, fs - 2.5, C.dim))
            for k in range(len(san)):
                cx = x + labw + k * (cw + gap)
                mine = key == "both" or (key == "white") == (k % 2 == 0)
                col = C.accent if key == "black" else C.sub
                if mine:
                    out.append(rect(cx + 3, ry + 6, cw - 6, 24, col, rx=12))
                    if not compact:
                        out.append(text(cx + cw / 2, ry + 23, "player", fs - 3, C.bg, "middle", 600))
                else:
                    out.append(rect(cx + 3, ry + 6, cw - 6, 24, "none", HELD, 12, ' stroke-dasharray="3 3"'))
                    if not compact:
                        out.append(text(cx + cw / 2, ry + 23, "app", fs - 3, C.dim, "middle"))
            ry += 50 if not compact else 42
        return out, ry

    W = 1000
    body, y = [], 10
    if with_split:
        tot = 2719
        bw = W - 20
        wpx = bw * 1279 / tot
        body.append(text(10, y + 18, "FAMILY SIDE", 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"'))
        y += 30
        body.append(rect(10, y, wpx - 2, 46, "#d8dee6", rx=6))
        body.append(rect(10 + wpx + 2, y, bw - wpx - 2, 46, "#1b2430", C.line, 6))
        body.append(text(26, y + 30, "White · 43 families · 1,279 lines", 18, "#0d1117", weight=600))
        body.append(text(10 + wpx + 18, y + 30, "Black · 39 families · 1,440 lines", 18, C.ink, weight=600))
        y += 74
        body.append(text(10, y + 6, "SESSION SIDE · ALEKHINE DEFENSE: HUNT VARIATION, A BLACK FAMILY", 14, C.dim,
                         weight=600, mono=True, extra=' letter-spacing="1.5"'))
        y += 20
    s, y = strip(10, y, 76, 6, 17, 262, False)
    body += s
    wide = (W, y + 4, "".join(body))

    NW = 300
    nb, ny = [], 8
    if with_split:
        wpx = 284 * 1279 / 2719
        nb.append(rect(8, ny, wpx - 2, 54, "#d8dee6", rx=6))
        nb.append(rect(8 + wpx + 2, ny, 284 - wpx - 2, 54, "#1b2430", C.line, 6))
        nb.append(text(16, ny + 22, "White", 14, "#0d1117", weight=600))
        nb.append(text(16, ny + 42, "43 · 1,279 lines", 13, "#0d1117"))
        nb.append(text(8 + wpx + 10, ny + 22, "Black", 14, C.ink, weight=600))
        nb.append(text(8 + wpx + 10, ny + 42, "39 · 1,440 lines", 13, C.ink))
        ny += 74
    nb.append(text(8, ny + 8, "Line 995, Alekhine Defense: Hunt", 13, C.ink, weight=600))
    ny += 18
    s, ny = strip(8, ny, 29, 3, 13.5, 0, True)
    nb += s
    nb.append(rect(8, ny + 2, 22, 14, C.sub, rx=7) + text(36, ny + 14, "player's move", 12.5, C.sub))
    nb.append(rect(150, ny + 2, 22, 14, "none", HELD, 7, ' stroke-dasharray="3 3"')
              + text(178, ny + 14, "app's move", 12.5, C.sub))
    ny += 22
    narrow = (NW, ny + 2, "".join(nb))
    label = ("Line 995, Alekhine Defense: Hunt Variation, 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 Nb6 5.c5, with the moves "
             "the player plays for session side Black, White and Both")
    if with_split:
        label = "Families by side: White 43 families with 1,279 lines, Black 39 families with 1,440 lines. " + label
    return pair(label, wide, narrow)


# ---------------------------------------------------------------- Figure: one player's rows for line 982

def rows_982(d):
    ev = d["events_982"]
    sessions = []
    for et, mode, sid, grade in ev:
        if et == "line_suggested":
            sessions.append(("suggestion", None, [], None))
            continue
        if not sessions or sessions[-1][1] != sid:
            sessions.append((mode, sid, [], None))
        if et == "move_attempted":
            sessions[-1][2].append(1)
        else:
            sessions[-1] = (sessions[-1][0], sid, sessions[-1][2], grade or "done")
    assert [s[0] for s in sessions] == ["learning", "suggestion", "repeating", "learning", "learning"]
    assert sessions[2][3] == "Hard"
    pl = [p for p in d["progress"] if p[1] == 982][0]
    hm = lambda t: t[11:16]  # noqa: E731

    def table(x, y, w, title, cells, accent=False, fs=16):
        out = [rect(x, y, w, 30 + 26 * len(cells), C.panel, C.accent if accent else C.line, 10)]
        out.append(text(x + 14, y + 22, title, fs - 1, C.accent if accent else C.dim, weight=600, mono=True))
        for k, (a, b) in enumerate(cells):
            yy = y + 50 + 26 * k
            out.append(text(x + 14, yy, a, fs - 1.5, C.dim, mono=True))
            out.append(text(x + 14 + (0.6 * (fs - 1.5)) * 15, yy, b, fs, C.ink))
        return out

    def timeline(x, y, w, fs, compact):
        out = []
        step = (w - 20) / 21 if not compact else (w - 8) / 21
        k = 0
        for kind, _sid, att, grade in sessions:
            x0 = x + k * step
            if kind == "suggestion":
                cx = x0 + step / 2
                out.append(f'<path d="M{cx:.1f} {y - 9:.1f} l9 9 l-9 9 l-9 -9z" fill="{C.warm}"/>')
                k += 1
                continue
            n = len(att) + 1
            col = C.accent if kind == "repeating" else C.sub
            out.append(rect(x0 + 1, y - 22 if not compact else y - 20, n * step - 2, 44 if not compact else 40,
                            "none", C.line, 8))
            for j in range(len(att)):
                out.append(circle(x0 + (j + 0.5) * step, y, 6 if not compact else 4.5, col))
            out.append(circle(x0 + (n - 0.5) * step, y, 7 if not compact else 5, C.bg, col, 2.5))
            lab = "Learning" if kind == "learning" else f"Repeating · {grade}"
            labs = [lab] if not compact or kind == "learning" else ["Repeating", grade]
            for j, part in enumerate(labs):
                row = j + (compact and kind != "learning")  # on a phone the review label sits a row lower
                out.append(text(x0 + 4, y + (40 if not compact else 36) + 16 * row, part, fs - 2,
                                col if kind == "repeating" else C.dim, weight=600 if kind == "repeating" else 400))
            k += n
        return out

    W, body = 1000, []
    body.append(text(10, 22, "SHARED CATALOG", 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    body += table(10, 36, 330, "opening_families", [("family_id", "1"), ("name", "Alekhine Defense"),
                                                   ("family_side", "black")])
    body += table(10, 180, 330, "opening_lines", [("line_id", "982"), ("family_id", "1"), ("name", "Alekhine Defense"),
                                                 ("eco", "B03"), ("moves_uci", "e2e4 g8f6 … c2c4")], accent=True)
    body.append(text(410, 22, "ONE PLAYER'S DATA · DEMO PLAYER 98c89616…", 14, C.dim, weight=600, mono=True,
                     extra=' letter-spacing="1.5"'))
    body += table(410, 36, 580, "player_lines · key (player_id, line_id)",
                  [("line_id", "982"), ("learned_at", f"2026-11-13 {hm(pl[2])} UTC"),
                   ("last_reviewed", f"{hm(pl[3])} UTC"), ("next_review_at", f"{hm(pl[4])} UTC"),
                   ("fsrs_state", "saved FSRS card (JSON)")])
    body.append(text(410, 232, "practice_events · 21 rows for line 982", 15, C.dim, weight=600, mono=True))
    body += timeline(410, 280, 580, 16, False)
    body.append(circle(418, 352, 5, C.sub) + text(430, 357, "move attempt", 14, C.dim))
    body.append(circle(548, 352, 6, C.bg, C.sub, 2.5) + text(562, 357, "completion", 14, C.dim))
    body.append(f'<path d="M680 344 l8 8 l-8 8 l-8 -8z" fill="{C.warm}"/>' + text(694, 357, "planner suggestion", 14, C.dim))
    # links by line_id
    body.append(arrow(404, 110, 346, 230, C.accent, 2))
    body.append(arrow(404, 280, 346, 250, C.accent, 2))
    body.append(arrow(176, 180, 176, 142, C.sub, 2))
    body.append(text(352, 300, "line_id", 14, C.accent, mono=True))
    body.append(text(186, 166, "family_id", 14, C.sub, mono=True))
    wide = (W, 372, "".join(body))

    NW, nb = 300, []
    nb.append(text(8, 16, "SHARED CATALOG", 12.5, C.dim, weight=600, mono=True))
    nb += table(8, 26, 284, "opening_families", [("family_id", "1"), ("name", "Alekhine Defense"),
                                                ("family_side", "black")], fs=14)
    nb += table(8, 144, 284, "opening_lines", [("line_id", "982"), ("name", "Alekhine Defense"), ("eco", "B03")],
                accent=True, fs=14)
    nb.append(text(8, 282, "ONE PLAYER'S DATA", 12.5, C.dim, weight=600, mono=True))
    nb += table(8, 292, 284, "player_lines", [("line_id", "982"), ("learned_at", f"{hm(pl[2])} UTC"),
                                             ("next_review", f"{hm(pl[4])} UTC")], fs=14)
    nb.append(text(8, 436, "practice_events · 21 rows", 13, C.dim, weight=600, mono=True))
    nb += timeline(8, 474, 284, 14.5, True)
    narrow = (NW, 552, "".join(nb))
    return pair("The seed's rows for line 982: shared family and line rows, and one demo player's progress row "
                "and 21 practice events: a Learning session, a planner suggestion, a Repeating review graded Hard "
                "and two more Learning sessions", wide, narrow)


# ---------------------------------------------------------------- Figure: identity through an update

def identity(d):
    kids = sorted(d["kids"][982], key=lambda k: d["line"][k][3])
    names = {k: short_name(d, k) for k in kids}

    def node(x, y, w, label, sub, heading, accent=False, fs=17):
        h = 72 if fs > 17 else 58
        out = [rect(x, y, w, h, C.panel, C.accent if accent else C.line, 10)]
        out.append(circle(x + 20, y + h / 2, 7, C.bg if heading else C.accent, C.sub if heading else None, 2.5))
        out.append(text(x + 36, y + h / 2 - 5, label, fs, C.ink, weight=600))
        out.append(text(x + 36, y + h / 2 + 18, sub, max(fs - 2.5, 12.5), C.dim))
        return out

    W, body = 1000, []
    cap = dict(weight=600, mono=True, extra=' letter-spacing="1.5"')
    body.append(text(10, 60, "BEFORE: NO PARENT LINKS", 15, C.dim, **cap))
    body += node(10, 80, 320, "982 · Alekhine Defense", "learnable: any line could start", False, True, 19)
    body += [rect(10, 220, 320, 70, "none", C.sub, 12, ' stroke-dasharray="5 4"'),
             text(28, 250, "player_lines (demo player, 982)", 17.5, C.ink, weight=600),
             text(28, 276, "learned, reviewed, FSRS card saved", 16, C.dim)]
    body.append(arrow(180, 220, 180, 152, C.accent, 2.5))
    body.append(arrow(344, 185, 404, 185, C.dim, 3))
    body.append(text(374, 168, "upgrade", 16, C.dim, "middle"))
    body.append(text(420, 60, "AFTER: SAME MOVES, SAME line_id", 15, C.dim, **cap))
    body += node(420, 80, 320, "982 · Alekhine Defense", "heading: Learning refuses it", True, True, 19)
    body += [rect(420, 220, 320, 70, "none", C.accent, 12, ' stroke-dasharray="5 4"'),
             text(438, 250, "player_lines (demo player, 982)", 17.5, C.ink, weight=600),
             text(438, 276, "kept: still suggested for review", 16, C.accent)]
    body.append(arrow(580, 220, 580, 152, C.accent, 2.5))
    body.append(text(780, 60, "ITS CHILDREN", 15, C.dim, **cap))
    for j, k in enumerate(kids):
        y = 100 + j * 64
        body.append(path(f"M740 116 C760 116 760 {y} 780 {y}", C.line, 2))
        leaf = not d["kids"][k]
        body.append(circle(788, y, 7, C.accent if leaf else C.bg, None if leaf else C.sub, 2.5))
        parts = names[k].split(", ")
        body.append(text(802, y + 6, str(k), 17, C.ink, weight=600))
        body.append(text(842, y + 6, parts[0].replace(" Variation", ""), 15, C.sub))
        if len(parts) > 1:
            body.append(text(842, y + 25, parts[1], 15, C.sub))
    body.append(text(10, 350, "The update matches lines by moves_uci, keeps every line_id and recomputes "
                     "parent_line_id inside one transaction.", 17, C.sub))
    wide = (W, 362, "".join(body))

    NW, nb = 300, []
    nb.append(text(8, 16, "BEFORE: NO PARENT LINKS", 12.5, C.dim, weight=600, mono=True))
    nb += node(8, 26, 284, "982 · Alekhine Defense", "learnable", False, True, 14.5)
    nb += [rect(8, 96, 284, 50, "none", C.sub, 10, ' stroke-dasharray="5 4"'),
           text(22, 117, "player_lines (demo player, 982)", 13.5, C.ink, weight=600),
           text(22, 137, "learned, FSRS card saved", 12.5, C.dim)]
    nb.append(arrow(30, 160, 30, 196, C.dim, 2.5))
    nb.append(text(44, 184, "upgrade keeps line_id", 12.5, C.dim))
    nb.append(text(8, 216, "AFTER: PARENTS COMPUTED", 12.5, C.dim, weight=600, mono=True))
    nb += node(8, 226, 284, "982 · Alekhine Defense", "heading: Learning refuses it", True, True, 14.5)
    nb += [rect(8, 296, 284, 50, "none", C.accent, 10, ' stroke-dasharray="5 4"'),
           text(22, 317, "player_lines (demo player, 982)", 13.5, C.ink, weight=600),
           text(22, 337, "kept: still suggested for review", 12.5, C.accent)]
    for j, k in enumerate(kids):
        y = 362 + j * 26
        nb.append(path(f"M28 {y - 10 if j else 346} V{y + 4} H40", C.line, 1.5))
        nb.append(circle(48, y + 4, 5, C.accent if not d["kids"][k] else C.bg, None if not d["kids"][k] else C.sub, 2))
        nb.append(text(60, y + 9, f"{k} · {clip(names[k], 13, 185)}", 13, C.ink))
    narrow = (NW, 362 + len(kids) * 26 + 6, "".join(nb))
    return pair("Line 982 before and after the startup upgrade: the same line_id and the same progress row; "
                "after the upgrade it is a heading with children 995, 984, 987 and 996", wide, narrow)


# ---------------------------------------------------------------- Figure: the four tables

def schema(_d):
    def box(x, y, w, h, name, key, lines, shared, fs=17):
        out = [rect(x, y, w, h, C.panel, C.accent if shared else C.violet, 12)]
        out.append(text(x + 16, y + 28, name, fs + 1, C.ink, weight=700, mono=True))
        out.append(text(x + 16, y + 52, key, fs - 2, C.accent if shared else C.violet, mono=True))
        for k, s in enumerate(lines):
            out.append(text(x + 16, y + 76 + k * 22, s, fs - 2, C.sub))
        return out

    W, body = 1000, []
    body.append(text(10, 20, "SHARED BY EVERY PLAYER", 14, C.accent, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    body.append(text(560, 20, "ONE ROW SET PER PLAYER", 14, C.violet, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    body += box(10, 40, 400, 120, "opening_families", "key: family_id", ["name (unique)", "family_side: white or black"], True)
    body += box(10, 210, 400, 142, "opening_lines", "key: line_id",
                ["moves_uci (unique), name, eco", "family_id", "parent_line_id (optional, same family)"], True)
    body += box(560, 40, 430, 142, "player_lines", "key: (player_id, line_id)",
                ["learned_at, last_reviewed_at", "next_review_at", "fsrs_state: the saved FSRS card"], False)
    body += box(560, 232, 430, 120, "practice_events", "key: event_id",
                ["player_id, session_id, line_id", "suggestion, move attempt or completion"], False)
    body.append(arrow(210, 210, 210, 166, C.accent, 2))
    body.append(text(220, 194, "family_id", 15, C.accent, mono=True))
    body.append(path("M150 352 C150 392 70 392 70 358", C.accent, 2, dash="5 4"))
    body.append(f'<path d="M70 352l-5 9h10z" fill="{C.accent}"/>')
    body.append(text(162, 390, "parent_line_id", 15, C.accent, mono=True))
    body.append(arrow(554, 120, 416, 270, C.violet, 2))
    body.append(arrow(554, 300, 416, 300, C.violet, 2))
    body.append(text(486, 178, "line_id", 15, C.violet, mono=True))
    body.append(text(486, 322, "line_id", 15, C.violet, mono=True))
    body.append(text(560, 382, "A signed-in player's player_id is the account's user_id;", 15, C.dim))
    body.append(text(560, 404, "no foreign key ties it to the users table.", 15, C.dim))
    wide = (W, 414, "".join(body))

    NW, nb = 300, []
    nb.append(text(8, 16, "SHARED BY EVERY PLAYER", 12.5, C.accent, weight=600, mono=True))
    nb += box(8, 26, 284, 108, "opening_families", "key: family_id", ["name (unique)", "family_side: white or black"],
              True, 14.5)
    nb += box(8, 170, 284, 130, "opening_lines", "key: line_id",
              ["moves_uci (unique), name, eco", "family_id", "parent_line_id (optional)"], True, 14.5)
    nb.append(arrow(60, 170, 60, 140, C.accent, 2))
    nb.append(text(70, 160, "family_id", 12.5, C.accent, mono=True))
    nb.append(text(8, 336, "ONE ROW SET PER PLAYER", 12.5, C.violet, weight=600, mono=True))
    nb += box(8, 346, 284, 130, "player_lines", "key: (player_id, line_id)",
              ["learned_at, last_reviewed_at", "next_review_at", "fsrs_state: saved FSRS card"], False, 14.5)
    nb += box(8, 490, 284, 108, "practice_events", "key: event_id",
              ["player_id, session_id, line_id", "suggestion, attempt, completion"], False, 14.5)
    nb.append(arrow(260, 346, 260, 306, C.violet, 2))
    nb.append(text(252, 330, "line_id", 12.5, C.violet, mono=True, anchor="end"))
    narrow = (NW, 606, "".join(nb))
    return pair("The four tables: opening_families and opening_lines are shared; player_lines and practice_events "
                "hold one player's rows and refer to a line by line_id", wide, narrow)


# ---------------------------------------------------------------- write

def figures(d):
    return {
        "provenance": provenance(d),
        "tree-face": alekhine_tree(d, False),
        "tree": alekhine_tree(d, True),
        "family-sizes": family_sizes(d),
        "line-lengths": line_lengths(d),
        "sides-face": sides(d, True),
        "sides": sides(d, False),
        "rows-982": rows_982(d),
        "schema": schema(d),
        "identity": identity(d),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare the page with fresh drawings; write nothing")
    args = ap.parse_args()
    figs = figures(load())
    page = PAGE.read_text(encoding="utf-8")
    new = page
    for name, content in figs.items():
        pat = re.compile(rf"(<!-- figure-svg: {re.escape(name)} -->\n).*?(\n<!-- /figure-svg: {re.escape(name)} -->)",
                         re.S)
        if not pat.search(new):
            sys.exit(f"index.md has no region for figure {name}")
        new = pat.sub(lambda m: m.group(1) + content + m.group(2), new)
    if args.check:
        if new != page:
            sys.exit("index.md figures are out of date; run catalog_figures.py")
        print(f"ok: {len(figs)} figure regions match the seed catalog")
        return
    if new != page:
        PAGE.write_text(new, encoding="utf-8")
    print(f"wrote {len(figs)} figure regions")


if __name__ == "__main__":
    main()
