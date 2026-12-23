"""The worked examples of the rebuild rules CR1 to CR16, one drawing per rule, for catalog-shaping.html,
and the line-identity and line-ID drawings of database.html.

`catalog_figures.py` imports `rule_figures()` and writes the drawings into the page; run that script, not
this one. Every line, position and count drawn here is read from tracked data and checked before drawing:

- `backend/catalog_data/source_catalog.sqlite`, the catalog before the rebuild, for the stored moves;
- `backend/tempo_demo.sqlite`, the catalog the app reads (since 2026-12-23 the one of the whole opening list), for
  what became of each line;
- `backend/catalog_data/masters.json` and `online.json`, the games that reach a position;
- `evidence/unfiltered-source/comparison.json` for the typical counts of the import tool's build of that catalog;
- the rebuild analysis (`extend_online_floor0.05_drop_split_notraps.csv`) for each line's outcome.

The rules themselves are not copied: the move-order case comes from `case()` of the import tool, and the
thresholds from `backend/catalog_rules.py`.

Colours: a move the player makes is `accent`, a move the app plays for the opponent is `blue`, a removed move
is struck in `warm`. In a comparison, filled moves are the ones the text is about and outlined ones are not.
"""
from __future__ import annotations

import json
import sys

import chess

import catalog_figures as cf
from catalog_figures import C, ROOT, arrow, circle, clip, line_, n1, num, pair, path, rect, svg, text, width_of

sys.path.insert(0, str(ROOT))
from backend import catalog_build as cb  # noqa: E402
from backend import catalog_rules as R  # noqa: E402

PIECE_HREF = "../figures/chess-piece-"  # drawn by app-practice/board_figures.py; from the built page, docs/html/
LIGHT_SQ, DARK_SQ, LAST_SQ = "#ecf1e8", "#7e9c85", "#d8c66a"  # the app's Forest board, as in board_figures.py
CAPS = ' letter-spacing="1.5"'
ADVANCE = 3887  # the heading "Advance" of the Caro-Kann, at 3…Bf5; every build numbers its own headings afresh


# ---------------------------------------------------------------- shared drawing parts

def san_list(uci):
    return cf.to_san(uci).split()


def label(san, ply):
    """One move as the page writes it: White's with its number, Black's bare."""
    return f"{ply // 2 + 1}.{san}" if ply % 2 == 0 else san


def chip(x, y, w, s, kind, h=32, fs=15):
    """One move. Kinds: own, opp (filled); own-q, opp-q (outlined); cut (removed)."""
    col = C.accent if kind.startswith("own") else C.blue
    if kind == "cut":
        return (rect(x, y, w, h, "none", C.warm, 7, ' stroke-dasharray="4 3"')
                + text(x + w / 2, y + h / 2 + fs * 0.35, s, fs, C.warm, "middle", 600, True)
                + line_(x + 7, y + h / 2, x + w - 7, y + h / 2, C.warm, 1.8))
    if kind.endswith("-q"):
        return (rect(x, y, w, h, C.panel, col, 7, ' stroke-opacity=".55"')
                + text(x + w / 2, y + h / 2 + fs * 0.35, s, fs, C.sub, "middle", 400, True))
    return rect(x, y, w, h, col, rx=7) + text(x + w / 2, y + h / 2 + fs * 0.35, s, fs, C.bg, "middle", 600, True)


def strip(x, y, moves, start, off, cw, gap=6, per_row=99, h=32, fs=15, quiet=(), cut=()):
    """Moves from ply `start` as chips; returns (svg, bottom, x of each chip, y of each chip)."""
    out, xs, ys = [], [], []
    for k, m in enumerate(moves):
        ply = start + k
        cx, cy = x + (k % per_row) * (cw + gap), y + (k // per_row) * (h + gap)
        kind = "cut" if ply in cut else ("own" if ply % 2 == off else "opp") + ("-q" if ply in quiet else "")
        s = f"{ply // 2 + 1}…{m}" if k == 0 and ply % 2 and cw >= 60 else label(m, ply)
        assert width_of(s, fs, True) <= cw + 1, (s, cw, fs)
        out.append(chip(cx, cy, cw, s, kind, h, fs))
        xs.append(cx)
        ys.append(cy)
    return "".join(out), ys[-1] + h, xs, ys


def board(uci, x, y, size, flip=False, arrow_=None, illegal=False):
    """The position after `uci`; the last move is marked. `flip` puts Black at the bottom."""
    b, last = chess.Board(), None
    for m in uci.split():
        last = chess.Move.from_uci(m)
        assert b.is_legal(last), uci
        b.push(last)
    q = size / 8

    def xy(s):
        f, r = chess.square_file(s), chess.square_rank(s)
        return (x + (7 - f if flip else f) * q, y + (r if flip else 7 - r) * q)

    dark = "".join(f"M{n1(x + c * q)} {n1(y + r * q)}h{n1(q)}v{n1(q)}h{n1(-q)}z"
                   for r in range(8) for c in range(8) if (r + c) % 2)
    out = [rect(x, y, size, size, LIGHT_SQ), f'<path d="{dark}" fill="{DARK_SQ}"/>']
    if last and not illegal:
        out += [rect(*xy(s), q, q, LAST_SQ, extra=' fill-opacity=".6"') for s in (last.from_square, last.to_square)]
    for s, p in sorted(b.piece_map().items()):
        px, py = xy(s)
        code = ("w" if p.color else "b") + p.symbol().upper()
        out.append(f'<image href="{PIECE_HREF}{code}.svg" x="{n1(px + q * .04)}" y="{n1(py + q * .04)}" '
                   f'width="{n1(q * .92)}" height="{n1(q * .92)}"/>')
    if arrow_:
        (x1, y1), (x2, y2) = (xy(chess.parse_square(s)) for s in (arrow_[:2], arrow_[2:4]))
        out.append(arrow(x1 + q / 2, y1 + q / 2, x2 + q / 2, y2 + q / 2, C.alert if illegal else C.warm, q * .16, q * .5))
    return "".join(out)


def caps(x, y, s, fs=13, col=None, anchor="start"):
    return text(x, y, s.upper(), fs, col or C.dim, anchor, 600, True, CAPS)


def head(x, y, s, fs=15):
    """A small heading that names moves: capitals would change Nc3 into NC3."""
    return text(x, y, s, fs, C.sub, weight=600)


def key(x, y, items, fs=14, gap=26):
    """A one-row legend of chips."""
    out = []
    for kind, s in items:
        if kind == "cut":
            out.append(rect(x, y - 12, 24, 15, "none", C.warm, 4, ' stroke-dasharray="4 3"')
                       + line_(x + 3, y - 4.5, x + 21, y - 4.5, C.warm, 1.6))
        else:
            col = C.accent if kind.startswith("own") else C.blue
            out.append(rect(x, y - 12, 24, 15, C.panel if kind.endswith("-q") else col, col, 4))
        out.append(text(x + 31, y, s, fs, C.sub))
        x += 31 + width_of(s, fs) + gap
    return "".join(out)


def pill(x, y, s, col, fs=14, solid=True, h=26):
    w = width_of(s, fs) * 1.12 + 22
    return (rect(x, y, w, h, col if solid else C.panel, col, h / 2)
            + text(x + w / 2, y + h / 2 + fs * .36, s, fs, C.bg if solid else col, "middle", 600)), w


def panels(items):
    """Several drawings under one caption: side by side in a wide column, stacked in a narrow one.

    An item is (label, drawing) or (label, drawing, drawing for a phone).
    """
    out = []
    for lab, *draws in items:
        kinds = ["oc-panel"] if len(draws) == 1 else ["oc-panel oc-panel-wide", "oc-panel oc-panel-phone"]
        out += [svg(*d[:2], lab, d[2], k) for d, k in zip(draws, kinds)]
    return f'<div class="oc-panels oc-panels-{len(items)}">' + "".join(out) + "</div>"


class Data:
    """The lines and counts the examples use."""

    def __init__(self, old, now, p):
        self.old, self.now, self.p = old["line"], now["line"], p
        self.n_source = now["list"]["lines"]
        self.typical = p["typical_now"]
        self.now_all = now
        self.routes = {(r[1], r[0]): r for r in now["routes"]}
        load = lambda n: json.loads((ROOT / "backend" / "catalog_data" / n).read_text(encoding="utf-8"))  # noqa: E731
        self.masters, self.online = load("masters.json"), load("online.json")

    def name(self, i):
        """A line's name in the present catalog without its family."""
        return self.now[i][2].split(": ", 1)[1]

    def games(self, uci):
        k = ",".join(uci.split())
        return self.masters[k]["n"], self.online[k]["n"]

    def route_of(self, i):
        """The stored route that keeps a merged line's moves."""
        return next(r for r in self.routes.values() if r[1] == self.old[i][3] and r[3] == self.old[i][2])


def trimmed(uci, off):
    mv = uci.split()
    return " ".join(mv if (len(mv) - 1) % 2 == off else mv[:-1])


# ---------------------------------------------------------------- what identifies a line

def identity(D):
    """Two lines with one name, and one move list in two families: each pair is two lines."""
    l1, l2, en, qg = (D.now[i] for i in (641, 642, 464, 3260))
    assert l1[2] == l2[2] == "London System, with Be2" and l1[4] == l2[4] == "London System" and l1[3] != l2[3]
    assert en[3] == qg[3] and (en[4], qg[4]) == ("English Opening", "Queen's Gambit")
    assert en[2].endswith("Symmetrical Variation") and qg[2].endswith("Semi-Tarrasch Defense")
    m1, m2, same = san_list(l1[3]), san_list(l2[3]), san_list(en[3])
    split = next(k for k, (a, b) in enumerate(zip(m1, m2)) if a != b)
    blocks = [("Same family and name, different moves", range(split),
               [("London System", "with Be2", m1), ("London System", "with Be2", m2)]),
              ("Same moves, different family", range(len(same)),
               [("English Opening", "Symmetrical Variation", same), ("Queen's Gambit", "Semi-Tarrasch Defense", same)])]

    b, y = [], 0
    for title, quiet, rows in blocks:
        b += [caps(14, y + 20, title), text(986, y + 20, "two lines", 16, C.accent, "end", 700)]
        for k, (fam, name, moves) in enumerate(rows):
            top = y + 34 + k * 58
            s, _, _, _ = strip(240, top + 4, moves, 0, 0, 62, 6, fs=14.5, quiet=quiet)
            b += [text(14, top + 18, fam, 16.5, C.ink, weight=700), text(14, top + 38, name, 14.5, C.sub), s]
        y += 176
    wide = (1000, y - 26, "".join(b))

    nb, y = [], 0
    for title, quiet, rows in blocks:
        nb.append(caps(8, y + 16, title, 11.5))
        y += 28
        for fam, name, moves in rows:
            s, bottom, _, _ = strip(8, y + 26, moves, 0, 0, 52, 5, 6, 28, 12.5, quiet)
            nb += [text(8, y + 16, fam, 14.5, C.ink, weight=700, tail=(name, 13, C.sub)), s]
            y = bottom + 12
        nb.append(text(8, y + 10, "two lines", 14.5, C.accent, weight=700))
        y += 40
    return pair("Two lines share the family London System and the name with Be2 but differ in their moves; the English Opening's "
                "Symmetrical Variation and the Queen's Gambit's Semi-Tarrasch Defense share all nine moves but not the family. "
                "Each pair is two lines", wide, (360, y - 22, "".join(nb)))


# ---------------------------------------------------------------- CR1 to CR3

def ground_rules(D):
    W, H = 340, 372
    a = [caps(14, 26, "CR1 · legal moves"), board("", 70, 44, 200, arrow_="e2e5", illegal=True)]
    try:
        cb.replay(["e2e5"], "line")
        raise AssertionError("e2e5 was accepted")
    except cb.CatalogError:
        pass
    a += [text(170, 276, "e2e5: a pawn cannot jump three squares", 15, C.ink, "middle", 600),
          arrow(170, 288, 170, 312, C.alert), rect(48, 316, 244, 42, C.panel, C.alert, 10),
          text(170, 342, "the build stops and names the line", 14, C.alert, "middle", 600)]

    same = "c2c4 c7c5 g1f3 g8f6 b1c3 b8c6 g2g3 d7d5 d2d4"
    en, qg = D.now[464], D.now[3260]
    assert en[3] == qg[3] == same and en[4] == "English Opening" and qg[4] == "Queen's Gambit" and en[6] and qg[6]
    b = [caps(14, 26, "CR2 · one family at a time")]
    for y, r, name in ((44, en, "Symmetrical Variation"), (186, qg, "Semi-Tarrasch Defense")):
        assert name in r[2]
        b += [rect(14, y, 312, 124, C.panel, C.line, 12), text(28, y + 25, r[4], 16, C.ink, weight=700),
              text(28, y + 45, name, 14, C.sub)]
        s, _, _, _ = strip(28, y + 56, san_list(r[3]), 0, 0, 52, 4, 5, 26, 13)
        b.append(s)
    b += [text(170, 334, "the same nine moves, in two families:", 14.5, C.sub, "middle"),
          text(170, 356, "both lines stay", 15.5, C.accent, "middle", 700)]

    c = [caps(14, 26, "CR3 · repeatable"), rect(60, 44, 220, 62, C.panel, C.line, 12),
         text(170, 70, f"{num(D.n_source)} source lines", 15.5, C.ink, "middle", 600),
         text(170, 91, "and the same game counts", 14, C.sub, "middle")]
    for x, s in ((90, "build 1"), (250, "build 2")):
        c += [arrow(170, 108, x, 148, C.sub), rect(x - 66, 152, 132, 70, C.panel, C.accent, 12),
              text(x, 178, s, 14, C.sub, "middle"), text(x, 203, f"{num(len(D.now))} rows", 16, C.ink, "middle", 700)]
    c += [text(170, 196, "=", 24, C.accent, "middle", 700),
          text(170, 262, "row for row the same catalog", 15.5, C.accent, "middle", 700),
          text(170, 298, "Two choices equally good?", 14.5, C.ink, "middle", 600),
          text(170, 320, "The alphabetically first move list", 14, C.sub, "middle"),
          text(170, 340, "wins: c2c4 before g1f3.", 14, C.sub, "middle")]
    return panels([
        ("CR1: the pawn move e2e5 from the starting position is not legal, so the build stops and names the line", (W, H, "".join(a))),
        ("CR2: the same nine moves are a line of the English Opening and a line of the Queen's Gambit, and both stay", (W, H, "".join(b))),
        ("CR3: two builds from the same source lines and counts give the same catalog, row for row", (W, H, "".join(c)))])


# ---------------------------------------------------------------- CR4

def trim(D):
    old = D.old[1121]
    assert old[2].endswith("Bayonet Attack") and old[5] == "black"
    mv = san_list(old[3])
    kept = trimmed(old[3], 1)
    assert len(mv) == 7 and mv[-1] == "g4" and kept == D.now[ADVANCE][3]

    def draw(W, x, cw, gap, per, fs, bx, by, bs, narrow):
        out = [caps(x, 20, "Stored before", 12 if narrow else 13)]
        s, y, xs, ys = strip(x, 32, mv, 0, 1, cw, gap, per, fs=fs, cut={6})
        out.append(s)
        out.append(text(xs[-1] + (cw + 10 if narrow else cw / 2), ys[-1] + (21 if narrow else 52),
                        "the app plays it; you never answer", 13 if narrow else 15, C.warm, "start" if narrow else "middle", 600))
        y += 34 if narrow else 62
        out.append(caps(x, y, "After CR4", 12 if narrow else 13))
        s, y2, xs, ys = strip(x, y + 12, mv[:-1], 0, 1, cw, gap, per, fs=fs)
        out.append(s)
        out.append(text(xs[-1] + (cw if narrow else cw / 2), y2 + 20, "the line ends on your move", 13 if narrow else 15,
                        C.accent, "end" if narrow else "middle", 600))
        ky = y2 + (48 if narrow else 62)
        out.append(key(x, ky, [("own", "your move"), ("opp", "the app's move"), ("cut", "removed")], 13 if narrow else 14.5,
                       12 if narrow else 26))
        out.append(board(old[3], bx, ky + 18 if narrow else by, bs, True))
        cy = (ky + 18 if narrow else by) + bs + 21
        out.append(text(bx + bs / 2, cy, "After 4.g4 it is your turn, but the line is over", 13 if narrow else 14, C.sub, "middle"))
        return W, cy + 8, "".join(out)

    return pair("Caro-Kann Bayonet Attack, 1.e4 c6 2.d4 d5 3.e5 Bf5 4.g4: White's last move 4.g4 is removed, so the line ends "
                "on Black's move 3…Bf5",
                draw(1000, 10, 74, 8, 99, 16, 716, 14, 224, False), draw(360, 8, 53, 5, 6, 13, 60, 0, 240, True))


# ---------------------------------------------------------------- CR5

def merge_same(D):
    s_old, l_now = D.old[1190], D.now[1193]
    short, long_ = san_list(s_old[3]), san_list(l_now[3])
    cut = trimmed(s_old[3], 1).split()
    assert l_now[3].split()[:len(cut)] == cut and len(cut) == 10 and len(long_) == 24 and l_now[6]
    assert D.route_of(1190)[2] == 1193 and long_[-1] == "Be7"

    def draw(W, x, cw, gap, per, fs, narrow):
        out, t = [], 13.5 if narrow else 16
        out.append(text(x, 20, "Maróczy Attack", t, C.ink, weight=700, tail=("ends on 5…Bg6 once 6.f4 is removed", t - 1.5, C.sub)
                        if not narrow else ("ends on 5…Bg6", t - 1, C.sub)))
        s, y, _, _ = strip(x, 32, short, 0, 1, cw, gap, per, fs=fs, cut={10})
        out.append(s)
        y0 = y + (34 if narrow else 70)
        out.append(text(x, y0, "Lobron System", t, C.ink, weight=700, tail=("12 moves for Black" if narrow else
                        "goes on to Black's 12th move, 12…Be7", t - 1.5, C.sub)))
        n = 12 if narrow else 13
        s, y2, xs, ys = strip(x, y0 + 12, long_[:n], 0, 1, cw, gap, per, fs=fs, quiet=set(range(10, 24)))
        if not narrow:
            w10 = 10 * (cw + gap) - gap
            out.insert(0, rect(x - 5, 27, w10 + 10, y2 + 5 - 27, C.accent, rx=10, extra=' fill-opacity=".09"'))
            out.append(text(x + w10 / 2, y0 - 34, "the same ten moves: whoever practises the long line practises the short one", 15,
                            C.accent, "middle", 600))
        out.append(s)
        if narrow:
            out.append(text(x, y2 + 20, "… and on to 12…Be7", 13, C.sub))
            out.append(text(x, y2 + 46, "The ten filled moves are the same.", 13.5, C.accent, weight=600))
            y2 += 34
        else:
            out.append(text(xs[-1] + cw + 10, ys[-1] + 21, "…", 18, C.sub))
        ky = y2 + 36
        out.append(key(x, ky, [("own", "your move"), ("opp", "the app's move"), ("cut", "removed")], 13 if narrow else 14.5,
                       12 if narrow else 26))
        return W, ky + 8, "".join(out)

    return pair("The Maróczy Attack without 6.f4 is ten half-moves, all of them the first ten of the Lobron System, so it merges into it",
                draw(1000, 14, 66, 6, 99, 14.5, False), draw(360, 8, 53, 5, 6, 13, True))


# ---------------------------------------------------------------- CR6

def order_cases(D):
    """Four real pairs, one per case; the import tool's own case() must agree with the drawing."""
    specs = [
        # case, short line, kept line (IDs in the catalog before the rebuild), family side, first ply drawn, last ply, texts
        ("1", 1042, 1045, 1, 0, 6, "Only the app's order differs", "Pterodactyl Defense; you play Black",
         "MERGE", "you answer …g6, …Bg7, …c5 either way"),
        ("2", 1160, 1159, 1, 7, 12, "Only your order differs", "Caro-Kann, Panov Attack after 4.c4; you play Black",
         "MERGE", "the other order is your own choice"),
        ("3a", 1906, 1956, 0, 2, 7, "Both differ, and you choose first", "Bishop's Opening after 1.e4 e5; you play White",
         "MERGE", "you only get there by choosing 2.Nc3"),
        ("3b", 1653, 1651, 1, 4, 8, "Both differ, and the app chooses first", "French Defense after 2.d4 d5; you play Black",
         "KEEP BOTH", "White can force either order on you"),
    ]
    out = []
    for case, a, b, off, start, end, title, sub, verdict, why in specs:
        ua, ub = trimmed(D.old[a][3], off).split(), trimmed(D.old[b][3], off).split()
        assert len(ua) == end and cb.replay(ua)[0][end] == cb.replay(ub)[0][end], (a, b)
        assert cb.case(ua, ub[:end], off) == case, (a, b)
        if case == "3b":
            assert D.now[a][6] and D.now[b][6]
        else:
            assert a not in D.now and D.route_of(a)
        sa, sb = san_list(" ".join(ua)), san_list(" ".join(ub))[:end]
        assert ua[:start] == ub[:start]
        quiet = {i for i in range(start, end) if ua[i] == ub[i]}
        first = min(set(range(start, end)) - quiet)
        W, H, x, cw, gap = 500, 272, 14, 54, 5
        body = [caps(x, 24, f"Case {case}", 13.5, C.warm if case == "3b" else C.accent),
                text(x, 50, title, 19, C.ink, weight=700), text(x, 73, sub, 15, C.sub)]
        s1, _, xs, _ = strip(x, 90, sa[start:], start, off, cw, gap, fs=14, quiet=quiet)
        s2, y2, _, _ = strip(x, 134, sb[start:], start, off, cw, gap, fs=14, quiet=quiet)
        body += [s1, s2]
        fx = xs[first - start] + cw / 2
        mine = first % 2 == off
        body.append(path(f"M{n1(fx - 7)} {y2 + 16}L{n1(fx)} {y2 + 6}L{n1(fx + 7)} {y2 + 16}z", "none", 0,
                         C.accent if mine else C.blue))
        who = "you choose here" if mine else "the app chooses here"
        body.append(text(fx - 7, y2 + 33, who, 15, C.accent if mine else C.blue, weight=600))
        xe = xs[-1] + cw
        body.append(arrow(xe + 4, 106, 382, 122, C.sub, 1.6, 7) + arrow(xe + 4, 150, 382, 136, C.sub, 1.6, 7))
        body.append(board(" ".join(ua), 386, 78, 104, off == 1))
        body.append(text(438, 202, "same position", 14, C.sub, "middle"))
        col = C.warm if case == "3b" else C.accent
        body.append(line_(x, 220, W - 14, 220, C.line, 1))
        p, w = pill(x, 232, verdict, col, 14)
        body += [p, text(x + w + 12, 250, why, 15.5, C.ink)]
        cw, gap = 52, 5  # the phone drawing: the board under the moves
        nb = [caps(8, 16, f"Case {case}", 12, col), text(8, 38, title, 16, C.ink, weight=700), text(8, 57, sub, 12.5, C.sub),
              strip(8, 68, sa[start:], start, off, cw, gap, h=30, fs=13, quiet=quiet)[0],
              strip(8, 104, sb[start:], start, off, cw, gap, h=30, fs=13, quiet=quiet)[0]]
        fx = 8 + (first - start) * (cw + gap) + cw / 2
        nb += [path(f"M{n1(fx - 6)} 149L{n1(fx)} 140L{n1(fx + 6)} 149z", "none", 0, C.accent if mine else C.blue),
               text(fx - 6, 165, who, 13.5, C.accent if mine else C.blue, weight=600),
               text(238, 196, "same position", 12.5, C.sub, "end"), board(" ".join(ua), 248, 144, 104, off == 1),
               pill(8, 206, verdict, col, 13, h=25)[0], text(8, 266, why, 14, C.ink), line_(8, 282, 352, 282, C.line, 1)]
        out.append((f"Case {case}, {sub}: {title.lower()}; {verdict.lower()}, {why}", (W, H, "".join(body)),
                    (360, 286, "".join(nb))))
    return panels(out)


# ---------------------------------------------------------------- CR7 and CR8

def merged_routes(D):
    ids = [(1121, "Bayonet Attack"), (1126, "Tal Variation"), (1124, "Prins Attack"), (1123, "Bronstein Variation"),
           (1125, "Short Variation")]
    head = D.now[ADVANCE]
    assert D.name(ADVANCE) == "Advance" and not head[6]
    lasts = []
    for i, n in ids:
        assert D.old[i][2].endswith(n) and D.route_of(i)[2] == ADVANCE
        lasts.append(label(san_list(D.old[i][3])[-1], 6))
    r = D.route_of(1121)
    cells = [("family", D.now[ADVANCE][4]), ("moves_uci", r[1]), ("name", r[3].split(": ")[1]), ("eco", r[4]), ("line_id", str(r[2]))]

    W, b = 1000, [caps(14, 20, "Five short lines, each without its last move")]
    for k, ((i, n), m) in enumerate(zip(ids, lasts)):
        y = 34 + k * 40
        b.append(text(14, y + 21, n, 16, C.ink, weight=600))
        b.append(text(190, y + 21, "1.e4 c6 2.d4 d5 3.e5 Bf5", 14.5, C.sub, mono=True))
        b.append(chip(420, y, 66, m, "cut", 30, 14.5))
        b.append(path(f"M494 {y + 15}C560 {y + 15} 570 129 634 129", C.violet, 1.8))
    b.append(f'<path d="M644 129L634 124L634 134z" fill="{C.violet}"/>')
    b += [rect(648, 84, 338, 90, C.panel, C.accent, 12, ' stroke-dasharray="6 4"'),
          text(666, 114, "Advance", 20, C.ink, weight=700, tail=("a heading", 15, C.sub)),
          text(666, 140, "ends on 3…Bf5, where the longer", 15, C.sub), text(666, 160, "Advance lines go on", 15, C.sub)]
    y = 262
    b += [caps(14, y, "One of them, as a row of opening_line_routes", 13, C.violet), rect(14, y + 12, 972, 66, C.panel, C.violet, 10)]
    for x, (h, v) in zip((30, 210, 548, 832, 896), cells):
        b += [text(x, y + 36, h, 13, C.dim, mono=True), text(x, y + 62, v, 14.5, C.ink, mono=h in ("moves_uci", "line_id", "eco"))]
    wide = (W, y + 84, "".join(b))

    nb = [caps(8, 16, "Five short lines, last move removed", 11.5)]
    for k, ((i, n), m) in enumerate(zip(ids, lasts)):
        y = 28 + k * 34
        nb += [text(8, y + 19, n, 14, C.ink, weight=600), text(166, y + 19, "… 3.e5 Bf5", 13, C.sub, mono=True),
               chip(262, y, 60, m, "cut", 28, 13), line_(336, y + 14, 346, y + 14, C.violet, 1.8)]
    nb += [line_(346, 42, 346, 206, C.violet, 1.8), arrow(346, 200, 346, 222, C.violet),
           rect(8, 226, 344, 70, C.panel, C.accent, 10, ' stroke-dasharray="6 4"'),
           text(20, 252, "Advance", 16, C.ink, weight=700, tail=("a heading", 13, C.sub)),
           text(20, 276, "ends on 3…Bf5; longer lines go on", 13, C.sub),
           caps(8, 328, "One row of opening_line_routes", 11.5, C.violet), rect(8, 338, 344, 134, C.panel, C.violet, 10)]
    for k, (h, v) in enumerate(cells):
        nb += [text(20, 362 + k * 24, h, 12, C.dim, mono=True),
               text(104, 362 + k * 24, v, 11.5 if h == "moves_uci" else 13, C.ink, mono=h in ("moves_uci", "line_id", "eco"))]
    return pair("Bayonet, Tal, Prins, Bronstein and Short, each without its last move, merge into the heading Advance; the Bayonet "
                "Attack's moves, name and code are kept as a row of opening_line_routes that points at that heading",
                wide, (360, 478, "".join(nb)))


# ---------------------------------------------------------------- CR9

def shared_position(D):
    a, b_ = D.now[1183], D.now[1185]  # Kasparov Attack through 3.Nc3, Smyslov Main Line through 3.Nd2
    ua, ub = a[3].split()[:7], b_[3].split()[:7]
    assert cb.replay(ua)[0][7] == cb.replay(ub)[0][7] and ua[4] == "b1c3" and ub[4] == "b1d2"
    kids = [D.name(k) for k in D.now_all["kids"][1172]]
    want = {"Karpov Variation", "Classical Variation", "after 4…Nf6", "Finnish Variation"}
    assert set(kids) == want and D.name(1172) == "Main Line", kids
    kids = ["Karpov Variation", "Classical Variation", "after 4…Nf6", "Finnish Variation"]
    quiet = {0, 1, 2, 3, 5}

    def tree(x, y, w, fs, step):
        out = [circle(x + 8, y, 7, C.bg, C.sub, 2.4), text(x + 24, y + 6, "Main Line", fs + 2, C.ink, weight=700)]
        for k, n in enumerate(kids):
            ky = y + (k + 1) * step
            out.append(path(f"M{x + 8} {y + 8 if k == 0 else ky - step + 2}V{ky}H{x + 26}", C.line, 1.8))
            learn = n == "Finnish Variation"
            out.append(circle(x + 34, ky, 6.5, C.accent if learn else C.bg, None if learn else C.sub, 2.2))
            out.append(text(x + 48, ky + 5, n, fs, C.ink))
        return "".join(out)

    b = []
    for y, u, who in ((34, ua, "Through 3.Nc3"), (134, ub, "Through 3.Nd2")):
        b.append(head(10, y - 11, who))
        b.append(strip(10, y, san_list(" ".join(u)), 0, 1, 66, 5, fs=14.5, quiet=quiet)[0])
    b += [arrow(508, 52, 556, 92, C.sub), arrow(508, 150, 556, 122, C.sub), board(" ".join(ua), 564, 10, 194, True),
          text(661, 226, "one position after 4.Nxe4", 14.5, C.sub, "middle"), arrow(766, 107, 796, 107, C.sub),
          tree(806, 38, 0, 15.5, 36),
          text(10, 206, "Filled: the knight reaches e4 by another square.", 14.5, C.sub)]
    nb = []
    for y, u, who in ((28, ua, "Through 3.Nc3"), (134, ub, "Through 3.Nd2")):
        nb.append(head(8, y - 9, who, 13.5))
        nb.append(strip(8, y, san_list(" ".join(u)), 0, 1, 53, 5, 6, fs=13, quiet=quiet, h=30)[0])
    nb += [arrow(180, 204, 180, 226, C.sub), board(" ".join(ua), 90, 232, 180, True),
           text(180, 432, "one position after 4.Nxe4", 13, C.sub, "middle"), arrow(180, 440, 180, 462, C.sub),
           tree(70, 480, 0, 14, 30)]
    return pair("Two Caro-Kann routes, through 3.Nc3 and through 3.Nd2, reach one position after 4.Nxe4; both hang under the "
                "heading Main Line, with the Karpov, Classical, 4…Nf6 and Finnish lines below it",
                (1000, 236, "".join(b)), (360, 616, "".join(nb)))


# ---------------------------------------------------------------- CR11

def two_counts(D):
    u = trimmed(D.old[1095][3], 1)
    m, o = D.games(u)
    assert (m, o) == (717, 34310724) and len(u.split()) == 6
    mv = san_list(u)
    items = [("master_games", num(m), "games between masters", C.violet), ("online_games", num(o), "online games, bullet left out", C.blue)]
    b = [head(10, 22, "Caro-Kann, Apocalypse Attack without 4.Ne5", 16), strip(10, 36, mv, 0, 1, 72, 7, fs=15.5)[0],
         board(u, 520, 8, 214, True), text(627, 244, "the position it ends on", 14.5, C.sub, "middle"),
         arrow(476, 52, 512, 80, C.sub)]
    for y, (f, v, s, col) in zip((8, 124), items):
        b += [arrow(742, y + 50, 770, y + 50, col), rect(776, y, 214, 100, C.panel, col, 12), text(792, y + 26, f, 14, col, mono=True, weight=600),
              text(792, y + 61, v, 30, C.ink, weight=700), text(792, y + 85, s, 14, C.sub)]
    b += [text(10, 122, "How many games ever reached this position?", 19, C.ink, weight=700),
          text(10, 150, "The tool asks the question twice, because club", 16, C.sub),
          text(10, 173, "players meet openings that masters avoid.", 16, C.sub)]
    nb = [head(8, 16, "Apocalypse Attack without 4.Ne5", 14), strip(8, 28, mv, 0, 1, 53, 5, 6, fs=13)[0],
          arrow(180, 66, 180, 84, C.sub), board(u, 80, 90, 200, True)]
    for y, (f, v, s, col) in zip((306, 396), items):
        nb += [rect(8, y, 344, 80, C.panel, col, 10), text(20, y + 24, f, 13, col, mono=True, weight=600),
               text(20, y + 56, v, 25, C.ink, weight=700), text(340, y + 24, s, 12.5, C.sub, "end")]
    return pair(f"The position after 1.e4 c6 2.Nf3 d5 3.exd5 cxd5 was reached in {num(m)} master games and {num(o)} online games",
                (1000, 252, "".join(b)), (360, 482, "".join(nb)))


# ---------------------------------------------------------------- CR12 on real lines

def played_examples(D):
    typ_m, typ_o = D.typical
    rows = []
    for i, want in ((1163, "keep"), (1191, "keep"), (1103, "extend"), (176, "drop"), (2348, "drop"), (1111, "drop")):
        old = D.old[i]
        off = 0 if old[5] == "white" else 1
        u = trimmed(old[3], off)
        own = cb.own_count(len(u.split()), off)
        m, o = D.games(u)
        joke = bool(cb.name_parts(old[2]) & R.JOKE_NAMES)
        share = R.JOKE_SHARE if joke else R.PLAYED_SHARE
        b = min(own, R.TYPICAL_POOL_FROM)
        nm, no = share * typ_m[b], share * typ_o[b]
        played = m >= nm or o >= no
        got = "drop" if not played else ("extend" if own < R.SHORT_OWN_MOVES else "keep")
        assert got == want == D.p["outcome"][i]["outcome"].split()[0], (i, got)
        assert (i in D.now) == (want != "drop")
        fam, _, rest = old[2].partition(": ")
        rows.append(dict(fam=fam, name=rest, own=own, joke=joke, m=m, o=o, nm=nm, no=no, out=got, share=share))
    names = {"keep": ("KEEP", C.accent), "extend": ("GROW IT", C.warm), "drop": ("DROP", C.alert)}
    need = lambda v: num(round(v, 2) if v < 100 else math_ceil(v))  # noqa: E731

    def cell(x, y, v, bar, fs):
        ok = v >= bar
        col = C.accent if ok else C.dim
        return (text(x, y, "✓" if ok else "✗", fs + 1, C.accent if ok else C.alert, weight=700)
                + text(x + 22, y, num(v), fs + 2, C.ink if ok else C.sub, weight=700)
                + text(x + 22, y + 19, f"needs {need(bar)}", fs - 2.5, col))

    W, b = 1000, []
    for x, s in ((12, "Line"), (392, "Your moves"), (524, "Master games"), (682, "Online games"), (862, "Result")):
        b.append(caps(x, 18, s, 12.5))
    for k, r in enumerate(rows):
        y = 32 + k * 66
        b.append(rect(2, y, 996, 58, C.panel, C.line, 10))
        b += [text(14, y + 25, clip(r["name"], 16, 372), 16, C.ink, weight=600),
              text(14, y + 45, r["fam"], 14, C.sub)]
        if r["joke"]:
            b.append(text(18 + width_of(r["fam"], 14), y + 45, "· joke name, needs 10%", 14, C.warm))
        b.append(text(430, y + 36, r["own"], 20, C.warm if r["own"] < 5 else C.ink, "middle", 700))
        b += [cell(524, y + 25, r["m"], r["nm"], 15.5), cell(682, y + 25, r["o"], r["no"], 15.5)]
        lab, col = names[r["out"]]
        b.append(pill(862, y + 15, lab, col, 14.5, h=28)[0])
    wide = (W, 32 + len(rows) * 66, "".join(b))
    nb = []
    for k, r in enumerate(rows):
        y = 4 + k * 118
        lab, col = names[r["out"]]
        p, w = pill(0, 0, lab, col, 13, h=24)
        nb += [rect(4, y, 352, 110, C.panel, C.line, 10), text(16, y + 23, clip(r["name"], 14.5, 250), 14.5, C.ink, weight=600),
               text(16, y + 42, f"{r['fam']} · {r['own']} of your moves" + (" · joke" if r["joke"] else ""), 12.5, C.sub),
               f'<g transform="translate({n1(346 - w)} {y + 8})">{p}</g>',
               text(16, y + 62, "masters", 11.5, C.dim), text(186, y + 62, "online", 11.5, C.dim),
               cell(16, y + 81, r["m"], r["nm"], 14), cell(186, y + 81, r["o"], r["no"], 14)]
    lab = "; ".join(f"{r['fam']}, {r['name']}: {num(r['m'])} master and {num(r['o'])} online games, {r['out']}" for r in rows)
    return pair("CR12 on six real lines. " + lab, wide, (360, 4 + len(rows) * 118, "".join(nb)))


def math_ceil(v):
    return -int(-v // 1)


# ---------------------------------------------------------------- CR13

def grow(D):
    rows = []
    for i, own0, own1, stop, why in (
            (1103, 3, 5, "no main move", "Black's 6th move has no main choice"),
            (1095, 3, 8, "rare position", "46 master games left, 50 needed"),
            (1117, 4, 10, "cap", "10 moves is the limit"),
            (1141, 3, 9, "rare position", "3,311 online games left, 4,184 needed")):
        x = D.p["outcome"][i]
        assert (int(x["own_before"]), int(x["own_after"]), x["stop"]) == (own0, own1, stop), i
        mv = san_list(D.now[i][3])
        assert len(mv) == 2 * own1 and D.now[i][5] == "black"
        rows.append((mv, own0, own1, why, i))
    hector = D.masters[",".join(D.now[1103][3].split() + ["e2e4"])]
    assert hector["moves"][0][2] < R.EXTEND_TOP_SHARE * hector["n"]
    assert D.games(D.now[1095][3])[0] == 46 < R.EXTEND_PAST_FLOOR_GAMES
    assert D.games(trimmed(D.old[1141][3], 1))[0] == 7 < R.EXTEND_MIN_GAMES
    typ_m, typ_o = D.typical
    assert D.online[",".join(D.p["outcome"][1141]["moves"].split())]["n"] == 3311  # the explorer writes castling as e1h1
    assert math_ceil(R.EXTEND_PAST_FLOOR_GAMES * typ_o[9] / typ_m[9]) == 4184
    assert (R.EXTEND_FLOOR_OWN_MOVES, R.EXTEND_CAP_OWN_MOVES) == (5, 10)
    names = {1103: "Hector Gambit", 1095: "Apocalypse Attack", 1117: "Mindeno Variation, Retreat Line", 1141: "Ulysses Gambit"}

    def cells(x, y, mv, own0, own1, cw, gap, per, fs, h):
        out = []
        for n in range(10):
            cx, cy = x + (n % per) * (cw + gap), y + (n // per) * (2 * h + 10)
            if n >= own1:
                out.append(rect(cx, cy, cw, 2 * h + 2, "none", C.line, 7, ' stroke-dasharray="3 4"'))
                continue
            q = "-q" if n < own0 else ""
            out += [chip(cx, cy, cw, mv[2 * n], "opp" + q, h, fs), chip(cx, cy + h + 2, cw, mv[2 * n + 1], "own" + q, h, fs)]
        return "".join(out)

    W, b, x0, cw, gap = 1000, [], 10, 92, 7
    fx = x0 + 5 * (cw + gap) - gap / 2
    for n in range(10):
        b.append(text(x0 + n * (cw + gap) + cw / 2, 17, n + 1, 14, C.dim, "middle", 600))
    y = 34
    for mv, own0, own1, why, i in rows:
        b.append(text(x0, y + 12, names[i], 16, C.ink, weight=700, tail=(f"{own0} → {own1} of your moves · stops: {why}", 14.5, C.sub)))
        b += [cells(x0, y + 22, mv, own0, own1, cw, gap, 10, 14.5, 25), line_(fx, y + 18, fx, y + 78, C.warm, 2, "6 4")]
        y += 98
    b += [text(fx, y + 10, "5: at least this long", 14.5, C.warm, "middle", 600),
          text(x0 + 10 * (cw + gap) - gap, y + 10, "10: never longer", 14.5, C.warm, "end", 600),
          key(x0, y + 36, [("own-q", "stored in the catalog"), ("own", "your move, added"), ("opp", "the app's move, added")], 14.5)]
    wide = (W, y + 46, "".join(b))
    nb, y = [], 8
    for mv, own0, own1, why, i in rows:
        nb += [text(6, y + 10, names[i], 14.5, C.ink, weight=700, tail=(f"{own0} → {own1}", 13.5, C.accent)),
               text(6, y + 29, "Stops: " + why, 12.5, C.sub), cells(6, y + 40, mv, own0, own1, 66, 4.5, 5, 13, 23)]
        y += 168
    nb += [text(6, y + 6, "Top row: moves 1 to 5. Bottom row: 6 to 10.", 12.5, C.sub),
           key(6, y + 28, [("own-q", "stored"), ("own", "yours, added"), ("opp", "the app's")], 12.5, 10)]
    return pair("Four short Caro-Kann lines grow: " + "; ".join(f"{names[i]} from {a} to {z} of Black's moves, {w}" for _, a, z, w, i in rows),
                wide, (360, y + 38, "".join(nb)))


# ---------------------------------------------------------------- CR14

def grown_merge(D):
    a, b_ = D.p["outcome"][1091], D.now[1094]
    r = D.route_of(1091)
    assert r[2] == 1094 and 1091 not in D.now and a["outcome"].startswith("merge")
    ua, ub = [m if m != "e1h1" else "e1g1" for m in a["moves"].split()], b_[3].split()
    ua = ["e8g8" if m == "e8h8" else m for m in ua]
    assert len(ua) == len(ub) == 18 and cb.case(ua, ub, 1) == "1" and cb.replay(ua)[0][18] == cb.replay(ub)[0][18]
    n_a, n_b = len(D.old[1091][3].split()), len(trimmed(D.old[1094][3], 1).split())
    assert (n_a, n_b) == (8, 6)
    quiet = {i for i in range(18) if ua[i] == ub[i]}
    assert set(range(18)) - quiet == {4, 6}
    rows = [("Modern Variation", ua, n_a, "stored with 4 of your moves, grown to 9"),
            ("Van Weersel Attack", ub, n_b, "stored with 3 of your moves, grown to 9")]
    b, y = [], 22
    for name, u, n, note in rows:
        b.append(text(10, y, name, 16, C.ink, weight=700, tail=(note, 14.5, C.sub)))
        s, y2, xs, _ = strip(10, y + 12, san_list(" ".join(u))[:10], 0, 1, 64, 5, fs=14.5, quiet=quiet)
        b += [s, text(xs[-1] + 72, y + 34, "… 9…O-O", 14.5, C.sub, mono=True),
              path(f"M{n1(xs[n])} {y2 + 6}v5H{n1(xs[-1] + 140)}v-5", C.dim, 1.4),
              text(xs[n], y2 + 28, "added by CR13", 14, C.dim)]
        y = y2 + 62
    b += [board(" ".join(ub), 800, 6, 186, True), text(893, 212, "both end here, after 9…O-O", 14.5, C.sub, "middle"),
          text(10, y - 6, "Filled: the two lines differ only in the app's 3rd and 4th moves. Your nine answers are the same.", 15.5, C.accent, weight=600)]
    wide = (1000, y + 6, "".join(b))
    nb, y = [], 16
    for name, u, n, note in rows:
        nb += [text(8, y, name, 14.5, C.ink, weight=700), text(8, y + 18, note, 12.5, C.sub)]
        s, y2, _, _ = strip(8, y + 28, san_list(" ".join(u)), 0, 1, 53, 5, 6, 28, 12.5, quiet)
        nb.append(s)
        y = y2 + 32
    nb += [board(" ".join(ub), 80, y - 12, 200, True), text(180, y + 208, "both end here, after 9…O-O", 13, C.sub, "middle"),
           text(8, y + 234, "Filled: the only moves that differ.", 13, C.accent, weight=600)]
    return pair("Two Accelerated Panov lines grow to the same position after 9…O-O; they differ only in White's third and fourth moves, "
                "so one merges into the other", wide, (360, y + 242, "".join(nb)))


# ---------------------------------------------------------------- CR15

def line_ids(D):
    last = lambda u: cf.notation(cf.to_san(u), len(u.split()) - 1)  # noqa: E731
    o1, n1_ = D.old[1163], D.now[1163]
    o2, n2 = D.old[1095], D.now[1095]
    o3, h = D.old[1121], D.now[ADVANCE]
    assert o1[3] == n1_[3] and o2[3] != n2[3] and D.route_of(1121)[2] == ADVANCE and ADVANCE not in D.old
    kept, listed = sum(1 for i in D.now if i in D.old), sum(1 for i in D.now if i <= D.n_source)
    # rows with the ID of a line from before the rebuild, of a line the length filter had left out, of a new heading
    assert (kept, listed - kept, len(D.now) - listed) == (1598, 436, 228)
    rows = [
        ("Kept as it was", "Panov Attack, Main Line", f"ends {last(o1[3])}", f"ends {last(n1_[3])}", "same ID", C.accent),
        ("Its moves changed", "Apocalypse Attack", f"ends {last(o2[3])}", f"ends {last(n2[3])}", "same ID", C.accent),
        ("Merged away", "Bayonet Attack", f"ends {last(o3[3])}", "a route that points at Advance", "ID gone, moves kept", C.violet),
        ("A new heading", "Advance", "not stored", f"heading, ends {last(h[3])}", "new ID", C.warm)]
    b = [caps(250, 18, "Before the rebuild"), caps(530, 18, "After the rebuild")]
    for k, (what, name, a, z, tag, col) in enumerate(rows):
        y = 30 + k * 62
        b += [text(10, y + 22, what, 16, C.ink, weight=700), text(10, y + 43, name, 14.5, C.sub),
              rect(250, y + 4, 244, 46, C.panel, C.line, 9), text(264, y + 33, a, 15, C.sub if k == 3 else C.ink),
              arrow(498, y + 27, 524, y + 27, C.sub), rect(530, y + 4, 262, 46, C.panel, col, 9), text(544, y + 33, z, 15, C.ink),
              text(810, y + 33, tag, 16, col, weight=600)]
    wide = (1000, 30 + len(rows) * 62, "".join(b))
    nb = []
    for k, (what, name, a, z, tag, col) in enumerate(rows):
        y = 6 + k * 128
        nb += [text(8, y + 14, what, 14.5, C.ink, weight=700, tail=(name, 13, C.sub)), rect(8, y + 24, 344, 34, C.panel, C.line, 8),
               text(20, y + 46, a, 13.5, C.sub if k == 3 else C.ink), arrow(30, y + 60, 30, y + 74, C.sub, 1.8, 7),
               rect(8, y + 76, 344, 34, C.panel, col, 8), text(20, y + 98, z, 13.5, C.ink),
               text(342, y + 98, tag.split(",")[0], 13, col, "end", 600)]
    return pair("What happened to line IDs: the Panov Main Line and the grown Apocalypse Attack keep theirs, the merged Bayonet Attack "
                "becomes a route to the heading Advance, and that new heading gets a new one", wide, (360, 6 + len(rows) * 128 - 8, "".join(nb)))


def rule_figures(old, now, p):
    D = Data(old, now, p)
    return {"identity": identity(D), "ground-rules": ground_rules(D), "trim": trim(D), "merge-same": merge_same(D), "order-cases": order_cases(D),
            "merged-routes": merged_routes(D), "shared-position": shared_position(D), "two-counts": two_counts(D),
            "played-examples": played_examples(D), "grow": grow(D), "grown-merge": grown_merge(D), "line-ids": line_ids(D)}
