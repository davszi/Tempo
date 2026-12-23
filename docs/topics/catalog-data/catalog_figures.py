#!/usr/bin/env python3
"""Draw the data figures and tables of opening-catalog.html, catalog-shaping.html and database.html from tracked data.

Four inputs:

- The app's database, `backend/tempo_demo.sqlite`, with the catalog of the whole opening list that the app reads
  since 2026-12-23, read read-only (SQLite URI `mode=ro`) for the pages on the catalog and the database and for what
  became of the rules' examples; its SHA-256 is checked against the identity recorded in `catalog-data.md` and the numbers the
  record states are asserted. The opening list itself, `backend/catalog_data/lichess_openings.tsv`, gives the first
  two steps of the pipeline drawing.
- The catalog before the rebuild, `backend/catalog_data/source_catalog.sqlite`, read and checked the same way,
  for the practice rows of line 982 and the "before" side of the rebuild.
- The rebuild analysis: the outputs of the rebuild analysis in
  `evidence/rebuild-analysis/` (`findings.json`, `rebuild.json`,
  `classify.json`, `extend.json`, `trees.json`, `final.csv`) and, for the
  accepted rules, the full run of 2026-12-08 without the trap protection
  (`final_summary_notraps.json`, `mixed_rule_split_notraps.json`,
  `trees_final_notraps.json`, `extend_online_floor0.05_drop_split_notraps.csv`). Every proposal number in a
  drawing or table is read from these files, never typed here; the script
  checks that they agree with each other and with the seed, and that every
  number it reads appears in the prose of the page on how the catalog was made. They describe the rebuild of 2026-12-08, which started from
  the lines with at least four White moves.
- The comparison of the two catalogs, `evidence/unfiltered-source/comparison.json`, for the typical counts the
  import tool uses now and for what became of the lines the length filter had left out.

The worked examples of the rules CR1 to CR16 are drawn by `rule_figures.py` beside this file, which this
script calls.

It writes inline SVG and HTML tables into the marked regions of three pages, `index.md` beside this file (the
catalog today), `../catalog-shaping/index.md` (how it was made) and `../database/index.md` (database design); each
region is in exactly one of them:

    <!-- figure-svg: NAME -->  ...generated...  <!-- /figure-svg: NAME -->
    <!-- gen-table: NAME -->   ...generated...  <!-- /gen-table: NAME -->

Each figure region holds a wide drawing and a narrow one; the page stylesheet
shows the wide drawing in a container of 640 px or more and the narrow one
below. The drawings use the kit's dark figure palette, as inline SVG on a page
does.

Move notation (SAN) for the lines drawn from the catalog before the rebuild
was converted once from their UCI moves with chess.js 1.4.0 (the frontend's
dependency); the script checks that each SAN list has one entry per stored UCI
move and that the stored moves still equal the UCI strings below. Lines drawn
from the app's database are converted with the `chess` package of
`backend/requirements.txt`.

Run from the repository root with the application interpreter:

    python docs/topics/catalog-data/catalog_figures.py          # write
    python docs/topics/catalog-data/catalog_figures.py --check  # compare only
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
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

# The catalog before the rebuild of 2026-12-08; the app's own database holds the rebuilt one.
DB = ROOT / "backend" / "catalog_data" / "source_catalog.sqlite"
CATALOG_PAGE = Path(__file__).with_name("index.md")
SHAPING_PAGE = CATALOG_PAGE.parents[1] / "catalog-shaping" / "index.md"
DATABASE_PAGE = CATALOG_PAGE.parents[1] / "database" / "index.md"
EVIDENCE = Path(__file__).with_name("evidence") / "rebuild-analysis"
DRAWN = ("Caro-Kann Defense", "Scotch Game")
SEED_SHA256 = "5eb848f110d5f3634344b854038a4482a16c7d2ecc7da782b01c2b326188eaa0"
HELD = "#5b6b80"
# CR12 as accepted on 2026-12-08 (catalog-rebuild.md, section 3.7); the full run used them
PLAYED_SHARE, JOKE_SHARE = 0.05, 0.1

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

# The database the app reads, with the catalog of the whole opening list since 2026-12-23.
NOW_DB = ROOT / "backend" / "tempo_demo.sqlite"
NOW_SHA256 = "5823f21bc050bb4bb7fdbc93dd1409fe415af889a5db1388cd6d3ebd30b49c18"
COMPARISON = Path(__file__).with_name("evidence") / "unfiltered-source" / "comparison.json"
# Numbers of the catalog the database page and its record state (catalog-data.md,
# "Catalog shape since 2026-12-23"); the script fails when the data differ.
EXPECT_NOW = {
    "lines": 2262, "families": 101, "white_families": 47, "black_families": 54,
    "white_lines": 1028, "black_lines": 1234, "learnable": 1466, "headings": 796,
    "learnable_with_children": 17, "with_parent": 2030, "roots": 232, "routes": 657,
    "top5": 823, "single_line_families": 34, "median_family": 5,
    "learn_plies_min": 9, "learn_plies_max": 35, "learn_plies_median": 12,
    "learn_own_min": 5, "learn_own_max": 18, "learn_own_median": 6, "max_depth": 15,
    "alekhine_family_lines": 38, "tree_lines": 15, "tree_learnable": 10,
    "player_lines": 0, "events": 0,
}
TOP5_NOW = [("Sicilian Defense", 262), ("Queen's Gambit", 191), ("French Defense", 133),
            ("Ruy Lopez", 130), ("Italian Game", 107)]
# What the catalog page draws about the learnable lines (catalog-data.md, "Sizes, lengths, first moves and games").
EXPECT_LOOK = {
    "white": 668, "black": 798, "own_5_or_6": 789, "own_over_10": 63, "own_mean": 6.8,
    "family_median": 4, "family_single": 34, "family_top10": 770, "family_10_or_more": 41, "family_3_or_fewer": 48,
    "e4": 758, "d4": 553, "c4": 74, "Nf3": 44, "other_first": 37, "first_moves": 14,
    "extended": 455, "extended_1_or_2": 241, "master_median": 100.5, "online_median": 22527.5,
    "master_none": 130, "online_10000": 956, "depth_median": 3, "headings_two": 550,
}
# The opening list and its regrouping (catalog-data.md, "Unfiltered source"): families as the list names them,
# after the regrouping, merged and created by it (every gambit already has a family in the whole list).
EXPECT_LIST = {"lines": 3865, "named": 140, "grouped": 125, "merged": 15, "created": 0}
STUDY_TABLES = ("study_batches", "study_batch_items", "study_attempts")
NOW_TABLES = {"opening_families", "opening_lines", "opening_line_routes", "catalog_switches", "player_lines",
              "practice_events", *STUDY_TABLES}
SIDES_LINE = 996  # Alekhine Defense: Modern Variation, Alekhine Gambit

# Numbers of the catalog before the rebuild that the page and its record state.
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


def to_san(uci):
    """The usual move notation for a UCI move list, with the `chess` package the import tool uses."""
    import chess  # backend/requirements.txt; run this script with the application interpreter
    board, out = chess.Board(), []
    for m in uci.split():
        move = chess.Move.from_uci(m)
        assert board.is_legal(move), uci
        out.append(board.san(move))
        board.push(move)
    return " ".join(out)


def load_list():
    """The opening list before and after the regrouping, with the import tool's own family names."""
    sys.path.insert(0, str(ROOT))
    from backend import catalog_build as cb  # needs the `chess` package, as to_san does
    with open(cb.OPENING_LIST, encoding="utf-8", newline="") as f:
        names = [r["name"] for r in csv.DictReader(f, delimiter="\t")]
    # the family as the list writes it: without a ", with …" suffix, but with Accepted and Declined apart
    named = {"Queen's Pawn Game" if n.startswith("Queen's Pawn, Mengarini") else n.split(":", 1)[0].strip().split(", ", 1)[0]
             for n in names}
    grouped = {cb.list_family(n) for n in names}
    got = {"lines": len(names), "named": len(named), "grouped": len(grouped), "merged": len(named - grouped),
           "created": len(grouped - named)}
    if got != EXPECT_LIST:
        sys.exit(f"the opening list or its regrouping changed (got, expected): {got}, {EXPECT_LIST}")
    return got


def load_now():
    """The catalog the app reads, checked against the numbers its record states."""
    digest = hashlib.sha256(NOW_DB.read_bytes()).hexdigest()
    if digest != NOW_SHA256:
        sys.exit(f"the app's database changed: sha256 {digest}; update the record before redrawing")
    db = sqlite3.connect(NOW_DB.resolve().as_uri() + "?mode=ro", uri=True)
    rows = db.execute(
        "SELECT o.line_id, o.parent_line_id, o.name, o.moves_uci, f.name, f.family_side, o.learnable, "
        "o.master_games, o.online_games, o.eco "
        "FROM opening_lines o JOIN opening_families f USING (family_id)").fetchall()
    fam_sides = dict(db.execute("SELECT family_side, COUNT(*) FROM opening_families GROUP BY 1").fetchall())
    routes = db.execute("SELECT r.family_id, r.moves_uci, r.line_id, r.name, r.eco FROM opening_line_routes r "
                        "ORDER BY r.family_id, r.moves_uci").fetchall()
    n_progress = db.execute("SELECT COUNT(*) FROM player_lines").fetchone()[0]
    n_events = db.execute("SELECT COUNT(*) FROM practice_events").fetchone()[0]
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    empty = [db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in STUDY_TABLES]
    db.close()

    line = {r[0]: r for r in rows}
    kids = defaultdict(list)
    for r in rows:
        if r[1] is not None:
            kids[r[1]].append(r[0])
    plies = lambda i: len(line[i][3].split())  # noqa: E731
    own = lambda i: (plies(i) + (line[i][5] == "white")) // 2  # noqa: E731
    learn = [r[0] for r in rows if r[6]]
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
        "learnable": len(learn), "headings": len(rows) - len(learn),
        "learnable_with_children": sum(1 for i in learn if kids[i]),
        "with_parent": sum(r[1] is not None for r in rows), "roots": sum(r[1] is None for r in rows),
        "routes": len(routes), "top5": sum(sizes[:5]), "single_line_families": sizes.count(1),
        "median_family": median(sizes), "learn_plies_min": min(map(plies, learn)),
        "learn_plies_max": max(map(plies, learn)), "learn_plies_median": median(map(plies, learn)),
        "learn_own_min": min(map(own, learn)), "learn_own_max": max(map(own, learn)),
        "learn_own_median": median(map(own, learn)), "max_depth": max(depth(r[0]) for r in rows),
        "alekhine_family_lines": fam["Alekhine Defense"], "tree_lines": len(tree),
        "tree_learnable": sum(line[i][6] for i in tree), "player_lines": n_progress, "events": n_events,
    }
    bad = {k: (got[k], v) for k, v in EXPECT_NOW.items() if got[k] != v}
    if bad:
        sys.exit(f"recorded numbers no longer match the app's database (got, expected): {bad}")
    if fam.most_common(5) != TOP5_NOW:
        sys.exit(f"top families changed: {fam.most_common(5)}")
    san = {i: to_san(line[i][3]) for i in tree + [SIDES_LINE]}
    if tables != NOW_TABLES or any(empty):
        sys.exit(f"the tables of the app's database changed: {sorted(tables)}, rows {empty}")
    look = learnable_look(line, learn, own, depth, kids)
    return dict(line=line, kids=kids, plies=plies, sizes=sizes, fam=fam, routes=routes, san=san, list=load_list(),
                learnable=lambda i: bool(line[i][6]), look=look)


def learnable_look(line, learn, own, depth, kids):
    """Sizes, lengths, first moves and game counts of the learnable lines, checked against the record."""
    side = {i: line[i][5] for i in learn}
    fams = defaultdict(list)
    for i in learn:
        fams[line[i][4]].append(i)
    sizes = sorted(map(len, fams.values()), reverse=True)
    first, reply = Counter(), defaultdict(Counter)
    for i in learn:
        a, b = to_san(" ".join(line[i][3].split()[:2])).split()
        first[a] += 1
        reply[a][b] += 1
    db = sqlite3.connect(NOW_DB.resolve().as_uri() + "?mode=ro", uri=True)
    added = Counter(n for n, in db.execute("SELECT own_moves_added FROM opening_lines WHERE learnable = 1 AND own_moves_added > 0"))
    db.close()
    master, online = [line[i][7] for i in learn], [line[i][8] for i in learn]
    lengths = {s: Counter(own(i) for i in learn if side[i] == s) for s in ("white", "black")}
    got = {
        "white": sum(lengths["white"].values()), "black": sum(lengths["black"].values()),
        "own_5_or_6": sum(own(i) <= 6 for i in learn), "own_over_10": sum(own(i) > 10 for i in learn),
        "own_mean": round(sum(map(own, learn)) / len(learn), 1),
        "family_median": median(sizes), "family_single": sizes.count(1), "family_top10": sum(sizes[:10]),
        "family_10_or_more": sum(n >= 10 for n in sizes), "family_3_or_fewer": sum(n <= 3 for n in sizes),
        "e4": first["e4"], "d4": first["d4"], "c4": first["c4"], "Nf3": first["Nf3"],
        "other_first": sum(n for m, n in first.items() if m not in ("e4", "d4", "c4", "Nf3")), "first_moves": len(first),
        "extended": sum(added.values()), "extended_1_or_2": added[1] + added[2],
        "master_median": median(master), "online_median": median(online), "master_none": master.count(0),
        "online_10000": sum(n >= 10000 for n in online), "depth_median": median(map(depth, learn)),
        "headings_two": sum(len(kids[i]) == 2 for i in line if not line[i][6]),
    }
    bad = {k: (got[k], v) for k, v in EXPECT_LOOK.items() if got[k] != v}
    if bad:
        sys.exit(f"the look of the catalog no longer matches its record (got, expected): {bad}")
    return dict(lengths=lengths, first=first, reply=reply, added=added, master=master, online=online,
                fam=Counter({k: len(v) for k, v in fams.items()}),
                rows=[(k, side[v[0]], len(v), min(map(own, v)), max(map(own, v)), median(map(own, v)))
                      for k, v in sorted(fams.items(), key=lambda kv: (-len(kv[1]), kv[0]))])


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

def provenance(d):
    n_lines, n_fams, L = len(d["line"]), len(d["fam"]), d["list"]
    n_learn = sum(1 for r in d["line"].values() if r[6])
    assert L["created"] == 0  # the drawing has no mark for a new family
    # name, what it is, lines, families, families (kept, removed here), notes, lines the step before
    stages = [
        ("Lichess list", "every named line, 2026-11-11", L["lines"], L["named"], (L["named"], 0), [], None),
        ("Regrouping", "Accepted, Declined join their gambit", L["lines"], L["grouped"],
         (L["grouped"], L["merged"]), [f"{L['merged']} families join another", "every line stays"], None),
        ("Rebuild", "import tool, sixteen rules", n_lines, n_fams, (n_fams, L["grouped"] - n_fams),
         [f"{L['grouped'] - n_fams} families have no line left",
          f"{num(n_learn)} learnable lines, {num(n_lines - n_learn)} headings"], L["lines"]),
    ]

    def dots(x, y, counts, per_row, step, r):
        # One round-capped path per dot state keeps the markup small.
        out, k = [], 0
        kept, gone = counts
        for color, width, n in ((C.sub, 2 * r, kept), (HELD, 1.2 * r, gone)):
            dd = []
            for _ in range(n):
                dd.append(f"M{n1(x + (k % per_row) * step + r)} {n1(y + (k // per_row) * step + r)}h0")
                k += 1
            if dd:
                out.append(f'<path d="{"".join(dd)}" stroke="{color}" stroke-width="{n1(width)}" '
                           'stroke-linecap="round"/>')
        return "".join(out)

    def stage(x, y, w, s, last, compact):
        name, sub, lines, fams, counts, notes, prev = s
        hs = 15 if compact else 15.5
        out = [text(x, y, name.upper(), 13 if compact else 14, C.accent if last else C.dim, weight=600, mono=True,
                    extra=' letter-spacing="1.5"'),
               text(x, y + hs + 6, sub, hs - 1.5, C.sub)]
        by = y + (44 if compact else 50)
        out.append(rect(x, by, w * lines / L["lines"], 22, C.accent if last else C.sub, rx=3))
        if prev:
            out.append(rect(x + w * lines / L["lines"] + 2, by, w * (prev - lines) / L["lines"] - 2, 22, "none", HELD, 3,
                            ' stroke-dasharray="4 3"'))
        big = 30 if compact else 32
        out.append(text(x, by + 52, num(lines), big, C.ink, weight=700))
        out.append(text(x + width_of(num(lines), big) + 8, by + 52, "lines", hs, C.sub))
        dy = by + 74
        per_row, step = (20, 12.5) if compact else (18, 12.5)
        out.append(dots(x, dy, counts, per_row, step, 4.2))
        rows = -(-(sum(counts)) // per_row)
        fy = dy + rows * step + 26
        out.append(text(x, fy, f"{fams} families", hs + 3, C.ink, weight=600))
        for k, note in enumerate(notes):
            out.append(text(x, fy + hs + 8 + k * 20, note, hs - 1.5, C.sub))
        return "".join(out)

    # wide: three stages, then the two consumers
    W, H = 1000, 390
    body = []
    xs, sw = [10, 276, 542], 226
    for i, s in enumerate(stages):
        body.append(stage(xs[i], 24, sw, s, i == 2, False))
        if i < 2:
            body.append(arrow(xs[i] + sw + 6, 85, xs[i + 1] - 8, 85, C.dim, 2))
    cx = 812
    body.append(arrow(xs[2] + sw + 8, 85, cx - 6, 85, C.accent, 2))
    body.append(text(cx, 30, "READ BY", 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    for j, (title, line1, line2) in enumerate((("Practice app", "Learning offers the",
                                                f"{num(n_learn)} learnable lines"),
                                               ("Simulator", "reads the same", f"{num(n_learn)} learnable lines"))):
        y = 52 + j * 142
        body.append(rect(cx, y, 180, 118, C.panel, C.line, 10))
        body.append(text(cx + 14, y + 32, title, 19, C.ink, weight=600))
        body.append(text(cx + 14, y + 62, line1, 16, C.sub))
        body.append(text(cx + 14, y + 86, line2, 16, C.sub))
    legend_y = 374
    body.append(circle(18, legend_y - 5, 4.2, C.sub) + text(28, legend_y, "family", 14, C.dim))
    body.append(circle(98, legend_y - 5, 2.5, HELD) + text(108, legend_y, "family removed in this step", 14, C.dim))
    body.append(rect(316, legend_y - 12, 26, 12, "none", HELD, 2, ' stroke-dasharray="4 3"')
                + text(350, legend_y, "fewer lines than the step before", 14, C.dim))
    wide = (W, H, "".join(body))

    # narrow: stages stacked, consumers last
    NW = 300
    nb, y = [], 18
    for i, s in enumerate(stages):
        nb.append(stage(8, y, 250, s, i == 2, True))
        y += (278, 318, 304)[i]
    for j, (title, line1) in enumerate((("Practice app", f"Learning offers {num(n_learn)} lines"),
                                        ("Simulator", f"reads the same {num(n_learn)} lines"))):
        nb.append(rect(8, y, 284, 64, C.panel, C.line, 10))
        nb.append(text(22, y + 26, title, 16, C.ink, weight=600))
        nb.append(text(22, y + 50, line1, 14, C.sub))
        y += 76
    y += 14
    nb.append(circle(14, y - 4, 4.2, C.sub) + text(24, y, "family", 12.5, C.dim))
    nb.append(circle(84, y - 4, 2.5, HELD) + text(94, y, "family removed in this step", 12.5, C.dim))
    narrow = (NW, y + 10, "".join(nb))
    return pair(f"The {num(L['lines'])} named lines of the Lichess list in {L['named']} families become {L['grouped']} families "
                f"with the same lines by the regrouping, and {num(n_lines)} lines in {n_fams} families, {num(n_learn)} of them "
                "learnable, by the rebuild; the practice app and the simulator read those", wide, narrow)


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


def added_moves(d, i):
    """The moves a line adds to its parent, numbered; a line that reaches its parent's position by another
    move order shows its moves from where the two orders part."""
    line, san = d["line"], d["san"]
    parent = line[i][1]
    if parent not in san:
        return notation(san[i], 0)
    mine, theirs = line[i][3].split(), line[parent][3].split()
    start = 0
    while start < min(len(mine), len(theirs)) and mine[start] == theirs[start]:
        start += 1
    moves = notation(san[i], start)
    return moves if start == len(theirs) else "other order: " + moves


def alekhine_tree(d, detail):
    line, plies, learnable = d["line"], d["plies"], d["learnable"]
    pos, rows, order, pre = tree_layout(d)
    n_head = sum(1 for i, _ in pre if not learnable(i))
    W = 1000
    cols = [22, 250, 430, 580, 720]
    top, pitch = (62, 54) if detail else (60, 42)
    H = top + pitch * (len(rows) - 1) + (60 if detail else 34)
    xy = {i: (cols[dep], top + r * pitch) for i, (dep, r) in pos.items()}
    body = []
    for i, (x, y) in xy.items():
        for k in order(i):
            kx, ky = xy[k]
            mx = x + (kx - x) * 0.45
            body.append(path(f"M{x:g} {y:g} C{mx:g} {y:g} {mx:g} {ky:g} {kx:g} {ky:g}", C.line, 2))
    for i, (x, y) in xy.items():
        moves = added_moves(d, i)
        name = short_name(d, i)
        if learnable(i):
            body.append(circle(x, y, 8, C.accent))
            nx = x + 16
            room = W - nx - 6
            body.append(text(nx, y + (-3 if detail else 6), clip(name, 17, room - 80), 17, C.ink, weight=600,
                             tail=(f"{plies(i)} plies", 15, C.dim)))
            if detail:
                body.append(text(nx, y + 17, clip(moves, 15, room, True), 15, C.sub, mono=True))
        else:
            body.append(circle(x, y, 8, C.bg, C.sub, 2.5))
            label_room = (cols[pos[i][0] + 1] - x - 14) if pos[i][0] < len(cols) - 1 else 200
            if i == 982:
                own = notation(d["san"][982], 0)
                cut = own.index("3.")  # two rows, so the moves stay clear of the next column
                body.append(text(x - 6, y - 58, "Alekhine Defense", 19, C.ink, weight=700, halo=True))
                body.append(text(x - 6, y - 37, own[:cut].strip(), 15, C.sub, mono=True, halo=True))
                body.append(text(x - 6, y - 18, own[cut:], 15, C.sub, mono=True, halo=True))
                body.append(text(x - 6, y + 30, f"heading · {plies(982)} plies", 15, C.dim, halo=True))
            else:
                body.append(text(x - 6, y - 16 if detail else y - 14, clip(name, 15.5, label_room + 16), 15.5,
                                 C.ink, weight=600, halo=True))
                if detail:
                    body.append(text(x - 6, y + 26, clip(moves, 14, label_room + 10, True), 14, C.sub, mono=True,
                                     halo=True))
    # legend
    ly = H - 12
    body.append(circle(cols[0] + 6, ly - 5, 7, C.accent) + text(cols[0] + 20, ly, "learnable line", 15, C.sub))
    body.append(circle(cols[0] + 166, ly - 5, 7, C.bg, C.sub, 2.5)
                + text(cols[0] + 180, ly, "heading: cannot be learned", 15, C.sub))
    wide = (W, H, "".join(body))

    # narrow: indented list tree
    NW, npitch = 300, (46 if detail else 40)
    nb, y0 = [], 22
    ny = {}
    for r, (i, dep) in enumerate(pre):
        ny[i] = (14 + dep * 18, y0 + r * npitch)
    for i, (x, y) in ny.items():
        for k in order(i):
            kx, ky = ny[k]
            nb.append(path(f"M{x:g} {y + 8:g} V{ky:g} H{kx - 8:g}", C.line, 1.5))
    for i, (x, y) in ny.items():
        name = "Alekhine Defense" if i == 982 else short_name(d, i)
        nx = x + 12
        if learnable(i):
            nb.append(circle(x, y, 6, C.accent))
        else:
            nb.append(circle(x, y, 6, C.bg, C.sub, 2))
        nb.append(text(nx, y + 5, clip(name, 14, NW - nx - 40), 14, C.ink, weight=600,
                       tail=(f"· {plies(i)}", 13, C.dim)))
        if detail:
            nb.append(text(nx, y + 22, clip(added_moves(d, i), 12.5, NW - nx - 4, True), 12.5, C.sub, mono=True))
    ly = y0 + len(pre) * npitch + 4
    nb.append(circle(14, ly - 5, 6, C.accent) + text(26, ly, "learnable", 13, C.sub))
    nb.append(circle(110, ly - 5, 6, C.bg, C.sub, 2) + text(122, ly, "heading · number = plies", 13, C.sub))
    narrow = (NW, ly + 12, "".join(nb))
    return pair(f"The {len(pre)} rows of the Alekhine Defense from 4.c4 Nb6 on: {n_head} headings and "
                f"{len(pre) - n_head} learnable lines, each child continuing from its parent's position", wide, narrow)


# ---------------------------------------------------------------- Figure: family sizes

def family_sizes(d):
    fam = d["look"]["fam"]
    sizes = sorted(fam.values(), reverse=True)
    top5 = fam.most_common(5)
    n_lines, n_fams, single, mid = sum(sizes), len(sizes), sizes.count(1), median(sizes)
    top = sum(v for _, v in top5)
    share = f"{100 * top / n_lines:.0f}%"
    mid_s = f"{mid:g}"

    def chart(W, H, left, bottom, top_, fs, bar_gap):
        plot_w, plot_h = W - left - 10, H - bottom - top_
        bw = plot_w / len(sizes)
        y = lambda v: top_ + plot_h * (1 - v / 172)  # noqa: E731
        out = []
        for v in (50, 100, 150):
            out.append(line_(left, y(v), W - 10, y(v), C.line, 1))
            out.append(text(left - 8, y(v) + 5, str(v), fs - 2, C.dim, "end"))
        out.append(line_(left, y(0), W - 10, y(0), C.dim, 1.2))
        out.append(text(left - 8, y(0) + 5, "0", fs - 2, C.dim, "end"))
        bars = {C.accent: [], C.sub: []}  # one path per colour keeps the markup small
        for k, v in enumerate(sizes):
            x = left + k * bw + bar_gap / 2
            bars[C.accent if k < 5 else C.sub].append(bar(x, y(v), bw - bar_gap, y(0) - y(v)))
        out += [f'<path d="{"".join(b)}" fill="{c}"/>' for c, b in bars.items()]
        out.append(line_(left, y(mid), W - 10, y(mid), C.warm, 1.5, "6 4"))  # median family
        x0, x1 = left + (len(sizes) - single) * bw, left + len(sizes) * bw  # single-line families
        out.append(path(f"M{x0 + 1:.1f} {y(0) + 8:.1f} V{y(0) + 14:.1f} H{x1 - 1:.1f} V{y(0) + 8:.1f}", C.dim, 1.5))
        return out, y, bw

    # wide
    W, H = 1000, 400
    left = 52
    out, y, bw = chart(W, H, left, 50, 18, 17, 3)
    lx = left + 5 * bw + 70
    for k, (name, v) in enumerate(top5):
        bx = left + k * bw + bw / 2
        ty = max(y(v), ty + 25) if k else y(v)  # pushed apart where two bars are close
        out.append(line_(bx + bw / 2, y(v), lx - 8, ty, C.line, 1))
        out.append(text(lx, ty + 6, name, 17, C.ink, weight=600, halo=True))
        out.append(text(lx + width_of(name, 17) + 12, ty + 6, num(v), 17, C.accent, weight=600, halo=True))
    out.append(text(lx + 330, y(135), num(top), 46, C.accent, weight=700))
    out.append(text(lx + 330, y(135) + 30, f"of {num(n_lines)} lines to learn are in", 17, C.sub, halo=True))
    out.append(text(lx + 330, y(135) + 54, f"these five openings: {share}", 17, C.sub, halo=True))
    out.append(text(W - 14, y(mid) - 10, f"median opening: {mid_s} lines", 16, C.warm, "end"))
    x0 = left + (n_fams - single) * bw
    out.append(text((x0 + W - 10) / 2, y(0) + 36, f"{single} openings with one line", 16, C.dim, "middle"))
    out.append(text(left, y(0) + 36, f"{n_fams} openings, largest first", 16, C.dim))
    wide = (W, H, "".join(out))

    # narrow
    NW, NH = 300, 330
    nout, ny, nbw = chart(NW, NH, 36, 44, 14, 14.5, 1)
    for k, (name, v) in enumerate(top5):
        ty = 24 + k * 22
        nout.append(text(96, ty, f"{name}", 13, C.ink, weight=600))
        nout.append(text(NW - 12, ty, num(v), 13, C.accent, "end", 600))
    nout.append(text(96, 24 + 5 * 22 + 4, f"top five: {num(top)} lines ({share})", 13, C.accent, weight=600))
    nout.append(text(NW - 12, ny(mid) - 6, f"median {mid_s}", 13, C.warm, "end"))
    nout.append(text(NW - 10, ny(0) + 32, f"{single} with one line", 13, C.dim, "end"))
    nout.append(text(36, ny(0) + 32, f"{n_fams} openings", 13, C.dim))
    narrow = (NW, NH, "".join(nout))
    return pair(f"Lines to learn in each of the {n_fams} openings of the catalog, largest first: "
                + ", ".join(f"{n} {v}" for n, v in top5)
                + f"; median {mid_s}; {single} openings have one line", wide, narrow)


# ---------------------------------------------------------------- Figures: the catalog at a glance

SIDE_COLOR = {"white": C.accent, "black": C.blue}  # as in the line-identity drawing: White green, Black blue


def catalog_size(d):
    """The openings as dots and the stored rows as one bar, both by side."""
    w, b = EXPECT_LOOK["white"], EXPECT_LOOK["black"]
    fw, fb, heads = EXPECT_NOW["white_families"], EXPECT_NOW["black_families"], EXPECT_NOW["headings"]
    parts = [(w, C.accent, "White lines"), (b, C.blue, "Black lines"), (heads, HELD, "headings")]

    def draw(W, per_row, pitch, r, fs, big, stacked):
        out, y = [], big
        out.append(text(0, y, num(fw + fb), big, C.ink, weight=700))
        out.append(text(width_of(num(fw + fb), big) + 14, y, "openings", fs + 3, C.sub))
        y += 34
        for n, col, name in ((fw, C.accent, f"{fw} played as White"), (fb, C.blue, f"{fb} played as Black")):
            for k in range(n):
                out.append(circle(r + (k % per_row) * pitch, y + (k // per_row) * pitch, r, col))
            y += ((n - 1) // per_row) * pitch + r + fs + 6
            out.append(text(0, y, name, fs, C.sub))
            y += 30
        y += big - 4
        out.append(text(0, y, num(w + b), big, C.ink, weight=700))
        out.append(text(width_of(num(w + b), big) + 14, y, "lines to learn", fs + 3, C.sub))
        y += 18
        x, scale, ly = 0, W / (w + b + heads), y + 44 + fs + 8
        for n, col, name in parts:
            out.append(rect(x, y, n * scale - 3, 44, col, rx=3))
            if stacked:
                out.append(rect(0, ly - fs + 2, 12, 12, col, rx=2) + text(20, ly, f"{num(n)} {name}", fs, C.ink))
                ly += fs + 9
            else:
                out.append(text(x, ly, num(n), fs + 2, C.ink, weight=600) + text(x + width_of(num(n), fs + 2) + 10, ly, name, fs, C.sub))
            x += n * scale
        return W, ly + 10, "".join(out)
    return pair(f"The catalog has {fw + fb} openings, {fw} played as White and {fb} as Black. It stores {num(w + b + heads)} rows: "
                f"{w} lines to learn as White, {b} as Black and {heads} headings", draw(1000, 54, 18.4, 7, 17, 46, False),
                draw(300, 18, 16.6, 6.2, 14, 34, True))


def columns(W, H, cats, series, fs, step, ymax, axis, left=44, top=26, x0=0, y0=0, labels=True):
    """Stacked columns: `series` is [(values by category, colour)], drawn from the bottom up; the total stands on top."""
    pw, ph = W - left - 6, H - top - fs * 2 - 20
    cw = pw / len(cats)
    y = lambda v: y0 + top + ph * (1 - v / ymax)  # noqa: E731
    out = []
    for v in range(0, ymax + 1, step):
        out.append(line_(x0 + left, y(v), x0 + W - 6, y(v), C.line if v else C.dim, 1))
        out.append(text(x0 + left - 7, y(v) + 5, num(v), fs - 1, C.dim, "end"))
    for k, c in enumerate(cats):
        x, base = x0 + left + k * cw + cw * 0.12, 0
        for vals, col in series:
            v = vals.get(c, 0)
            if v:
                out.append(rect(x, y(base + v), cw * 0.76, y(base) - y(base + v), col))
                base += v
        if labels and base:
            out.append(text(x + cw * 0.38, y(base) - 6, num(base), fs - 1, C.ink, "middle", 600))
        out.append(text(x + cw * 0.38, y(0) + fs + 5, str(c), fs - 1, C.sub, "middle"))
    out.append(text(x0 + left, y(0) + 2 * fs + 12, axis, fs, C.dim))
    return "".join(out)


def line_lengths(d):
    L = d["look"]["lengths"]
    cats = list(range(5, 19))
    series = [(L["white"], C.accent), (L["black"], C.blue)]

    def key(x, y, fs):
        return (rect(x, y - 12, 13, 13, C.accent, rx=2) + text(x + 20, y, "White openings", fs, C.ink)
                + rect(x, y + 12, 13, 13, C.blue, rx=2) + text(x + 20, y + 24, "Black openings", fs, C.ink))
    wide = (1000, 380, columns(1000, 380, cats, series, 16, 100, 500, "own moves in the line") + key(780, 50, 16))
    # on a phone the few long lines share one column
    short = [({**{str(c): v[c] for c in range(5, 11)}, "11+": sum(v[c] for c in cats if c > 10)}, col) for v, col in series]
    narrow = (290, 300, columns(290, 300, [str(c) for c in range(5, 11)] + ["11+"], short, 14, 100, 500,
                                "own moves in the line", left=34) + key(150, 44, 14))
    tot = {c: L["white"][c] + L["black"][c] for c in cats}
    return pair("Lines to learn by number of own moves: " + ", ".join(f"{c}: {tot[c]}" for c in cats), wide, narrow)


def extended_lines(d):
    A = d["look"]["added"]
    cats = list(range(1, 10))
    wide = (1000, 320, columns(1000, 320, cats, [(A, C.accent)], 16, 50, 150, "own moves added to the named line"))
    narrow = (290, 270, columns(290, 270, cats, [(A, C.accent)], 14, 50, 150, "own moves added", left=34))
    return pair("Extended lines by the number of own moves added: " + ", ".join(f"{c}: {A[c]}" for c in cats), wide, narrow)


GAME_BINS = [("0", 0, 1), ("1–9", 1, 10), ("10–99", 10, 100), ("100–999", 100, 1000), ("1k–10k", 1000, 10000),
             ("10k–100k", 10000, 100000), ("over 100k", 100000, 10**12)]


def games_reached(d):
    def binned(vals):
        out = {name: sum(a <= v < b for v in vals) for name, a, b in GAME_BINS}
        assert sum(out.values()) == len(vals)
        return out
    m, o = binned(d["look"]["master"]), binned(d["look"]["online"])

    def rows(x, y, w, fs, vals, col, title):
        out = [text(x, y, title, fs + 2, C.ink, weight=600)]
        lw, scale = fs * 6, (w - fs * 6 - 44) / 600
        for k, (name, _, _) in enumerate(GAME_BINS):
            yy = y + 14 + k * (fs + 13)
            out.append(text(x + lw - 10, yy + fs + 1, name, fs, C.sub, "end"))
            if vals[name]:
                out.append(rect(x + lw, yy, max(vals[name] * scale, 2), fs + 5, col, rx=2))
            out.append(text(x + lw + vals[name] * scale + 8, yy + fs + 1, num(vals[name]), fs, C.ink, weight=600))
        return "".join(out)
    h = lambda fs: 14 + len(GAME_BINS) * (fs + 13)  # noqa: E731
    wide = (1000, 24 + h(16), rows(0, 20, 480, 16, m, C.accent, "Master games") + rows(520, 20, 480, 16, o, C.accent, "Online games"))
    narrow = (290, 2 * h(14) + 62, rows(0, 18, 290, 14, m, C.accent, "Master games")
              + rows(0, h(14) + 52, 290, 14, o, C.accent, "Online games"))
    return pair("Lines to learn by how many games reached their last position. Master games: "
                + ", ".join(f"{k}: {v}" for k, v in m.items()) + ". Online games: "
                + ", ".join(f"{k}: {v}" for k, v in o.items()), wide, narrow)


def first_moves(d):
    """One bar per first move of White, cut by Black's reply."""
    first, reply = d["look"]["first"], d["look"]["reply"]
    main = ["e4", "d4", "c4", "Nf3"]
    rest = sum(first.values()) - sum(first[m] for m in main)
    top = first["e4"]

    def draw(W, left, h, gap, fs):
        out, y = [], 4
        scale = (W - left - 52) / top
        for m in main + [None]:
            total = first[m] if m else rest
            name = f"1.{m}" if m else "others"
            out.append(text(0, y + h / 2 + 6, name, fs + 2, C.ink, weight=600, mono=bool(m)))
            segs = []
            if m in ("e4", "d4"):
                segs = [(r, n) for r, n in reply[m].most_common() if n >= 40]
                segs.append(("other", total - sum(n for _, n in segs)))
            else:
                segs = [("", total)]
            x = left
            for k, (r, n) in enumerate(segs):
                w = n * scale
                known = r and r != "other"
                out.append(rect(x, y, max(w - 2, 1), h, C.panel if known else HELD, C.blue if known else None, 3))
                label_ = f"1…{r}" if known else r
                if label_ and width_of(label_, fs, known) + 8 < w:
                    out.append(text(x + w / 2 - 1, y + h / 2 - 1, label_, fs, C.ink, "middle", 600, mono=known))
                    out.append(text(x + w / 2 - 1, y + h / 2 + fs + 2, num(n), fs - 1, C.sub if known else C.ink, "middle"))
                x += w
            out.append(text(x + 6, y + h / 2 + 6, num(total), fs + 1, C.ink, weight=600))
            y += h + gap
        return W, y, "".join(out)
    return pair("Lines to learn by White's first move: " + ", ".join(f"1.{m} {first[m]}" for m in main) + f", others {rest}. "
                "After 1.e4 Black replies " + ", ".join(f"{r} {n}" for r, n in reply["e4"].most_common(4))
                + "; after 1.d4 " + ", ".join(f"{r} {n}" for r, n in reply["d4"].most_common(2)),
                draw(1000, 84, 54, 12, 15.5), draw(290, 60, 48, 10, 13.5))


def openings_table(d):
    rows = "\n".join(
        f"<tr><td>{esc(n)}</td><td>{s.capitalize()}</td><td>{k}</td><td>{a if a == b else f'{a}–{b}'}</td><td>{m:g}</td></tr>"
        for n, s, k, a, b, m in d["look"]["rows"])
    return ('<table class="oc-num">\n<thead><tr><th>Opening</th><th>Side</th><th>Lines</th><th>Own moves</th><th>Median</th></tr></thead>\n'
            f"<tbody>\n{rows}\n</tbody>\n</table>")


# ---------------------------------------------------------------- Figure: sides

def sides(d):
    i = SIDES_LINE
    san = d["san"][i].split()
    short = short_name(d, i).split(", ")[-1]
    rows = [("black", "Black", "the family's side: the browser's choice"),
            ("white", "White", "chosen in the backend or terminal demo")]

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
            out.append(text(x, y + 23, short, fs + 1, C.ink, weight=600))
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
                mine = (key == "white") == (k % 2 == 0)
                col = C.accent if key == "black" else C.sub
                if mine:
                    out.append(rect(cx + 3, ry + 6, cw - 6, 24, col, rx=12))
                    if not compact:
                        out.append(text(cx + cw / 2, ry + 23, "player", fs - 3, C.bg, "middle", 600))
                else:
                    out.append(rect(cx + 3, ry + 6, cw - 6, 24, "none", HELD, 12, ' stroke-dasharray="3 3"'))
                    if not compact:
                        out.append(text(cx + cw / 2, ry + 23, "app", fs - 3, C.dim, "middle"))
            ry += 50 if not compact else 48
        return out, ry

    s, y = strip(10, 10, 66, 5, 17, 262, False)
    wide = (1000, y + 4, "".join(s))

    nb, ny = [], 8
    nb.append(text(8, ny + 8, f"Alekhine Defense: {short}", 13, C.ink, weight=600))
    ny += 18
    s, ny = strip(8, ny, 25.6, 3, 12.5, 0, True)
    nb += s
    nb.append(rect(8, ny + 2, 22, 14, C.sub, rx=7) + text(36, ny + 14, "player's move", 12.5, C.sub))
    nb.append(rect(150, ny + 2, 22, 14, "none", HELD, 7, ' stroke-dasharray="3 3"')
              + text(178, ny + 14, "app's move", 12.5, C.sub))
    ny += 22
    narrow = (300, ny + 2, "".join(nb))
    return pair(f"{d['line'][i][2]}, {notation(d['san'][i], 0)}, with the moves the player plays for "
                "session side Black and White", wide, narrow)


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
        out = [rect(x, y, w, 38 + 26 * len(cells), C.panel, C.accent if accent else C.line, 10)]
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
    body.append(text(410, 232, "practice_events · 21 rows for this line", 15, C.dim, weight=600, mono=True))
    body += timeline(410, 280, 580, 16, False)
    body.append(circle(418, 352, 5, C.sub) + text(430, 357, "move attempt", 14, C.dim))
    body.append(circle(548, 352, 6, C.bg, C.sub, 2.5) + text(562, 357, "completion", 14, C.dim))
    body.append(f'<path d="M680 344 l8 8 l-8 8 l-8 -8z" fill="{C.warm}"/>' + text(694, 357, "planner suggestion", 14, C.dim))
    # links by line_id
    body.append(arrow(404, 110, 346, 230, C.accent, 2))
    body.append(arrow(404, 280, 346, 250, C.accent, 2))
    body.append(arrow(176, 180, 176, 157, C.sub, 2))
    body.append(text(346, 300, "line_id", 14, C.accent, mono=True))
    body.append(text(186, 171, "family_id", 14, C.sub, mono=True))
    wide = (W, 372, "".join(body))

    NW, nb = 300, []
    nb.append(text(8, 16, "SHARED CATALOG", 12.5, C.dim, weight=600, mono=True))
    nb += table(8, 26, 284, "opening_families", [("family_id", "1"), ("name", "Alekhine Defense"),
                                                ("family_side", "black")], fs=14)
    nb += table(8, 152, 284, "opening_lines", [("line_id", "982"), ("name", "Alekhine Defense"), ("eco", "B03")],
                accent=True, fs=14)
    nb.append(text(8, 294, "ONE PLAYER'S DATA", 12.5, C.dim, weight=600, mono=True))
    nb += table(8, 304, 284, "player_lines", [("line_id", "982"), ("learned_at", f"{hm(pl[2])} UTC"),
                                             ("next_review", f"{hm(pl[4])} UTC")], fs=14)
    nb.append(text(8, 448, "practice_events · 21 rows", 13, C.dim, weight=600, mono=True))
    nb += timeline(8, 486, 284, 14.5, True)
    narrow = (NW, 564, "".join(nb))
    return pair("Rows for the line Alekhine Defense in the catalog before the rebuild: shared family and line rows, and one demo "
                "player's progress row "
                "and 21 practice events: a Learning session, a planner suggestion, a Repeating review graded Hard "
                "and two more Learning sessions", wide, narrow)


# ---------------------------------------------------------------- Figure: the five tables

def schema(_d):
    def box(x, y, w, h, name, key, lines, shared, fs=17):
        out = [rect(x, y, w, h, C.panel, C.accent if shared else C.violet, 12)]
        out.append(text(x + 16, y + 28, name, fs + 1, C.ink, weight=700, mono=True))
        out.append(text(x + 16, y + 52, key, fs - 2, C.accent if shared else C.violet, mono=True))
        for k, s_ in enumerate(lines):
            out.append(text(x + 16, y + 76 + k * 22, s_, fs - 2, C.sub))
        return out

    fam_lines = ["name (unique)", "family_side: white or black"]
    line_lines = ["family_id, name, eco", "moves_uci: unique within the family", "parent_line_id (optional, by position)",
                  "position, master_games, online_games", "learnable: 1 for a line, 0 for a heading",
                  "own_moves_added, original_move_changed"]
    route_lines = ["a merged line's moves, name, eco", "line_id: the row it merged into"]
    cap = dict(weight=600, mono=True, extra=' letter-spacing="1.5"')
    W, body = 1000, []
    body.append(text(10, 20, "SHARED BY EVERY PLAYER", 14, C.accent, **cap))
    body.append(text(560, 20, "ONE ROW SET PER PLAYER", 14, C.violet, **cap))
    body += box(10, 40, 430, 112, "opening_families", "key: family_id", fam_lines, True)
    body += box(10, 196, 430, 196, "opening_lines", "key: line_id", line_lines, True)
    body += box(10, 436, 430, 132, "opening_line_routes", "key: (family_id, moves_uci)", route_lines, True)
    body += box(560, 40, 430, 142, "player_lines", "key: (player_id, line_id)",
                ["learned_at, last_reviewed_at", "next_review_at", "fsrs_state: the saved FSRS card"], False)
    body += box(560, 232, 430, 120, "practice_events", "key: event_id",
                ["player_id, session_id, line_id", "suggestion, move attempt or completion"], False)
    body.append(arrow(220, 196, 220, 158, C.accent, 2))
    body.append(text(230, 182, "family_id", 15, C.accent, mono=True))
    body.append(path("M150 392 C150 426 70 426 70 398", C.accent, 2, dash="5 4"))
    body.append(f'<path d="M70 392l-5 9h10z" fill="{C.accent}"/>')
    body.append(text(162, 424, "parent_line_id", 15, C.accent, mono=True))
    body.append(arrow(330, 436, 330, 398, C.accent, 2))
    body.append(text(340, 424, "line_id", 15, C.accent, mono=True))
    body.append(arrow(554, 120, 446, 260, C.violet, 2))
    body.append(arrow(554, 300, 446, 300, C.violet, 2))
    body.append(text(460, 150, "line_id", 15, C.violet, mono=True))
    body.append(text(468, 322, "line_id", 15, C.violet, mono=True))
    body.append(text(560, 392, "A signed-in player's player_id is the account's user_id;", 15, C.dim))
    body.append(text(560, 414, "no foreign key ties it to the users table.", 15, C.dim))
    wide = (W, 576, "".join(body))

    NW, nb = 300, []
    nb.append(text(8, 16, "SHARED BY EVERY PLAYER", 12.5, C.accent, weight=600, mono=True))
    nb += box(8, 26, 284, 108, "opening_families", "key: family_id", fam_lines, True, 14.5)
    nb += box(8, 170, 284, 196, "opening_lines", "key: line_id",
              ["family_id, name, eco", "moves_uci: unique per family", "parent_line_id (optional)",
               "position, master_games, learnable", "online_games, own_moves_added,",
               "original_move_changed"], True, 14.5)
    nb.append(arrow(60, 170, 60, 140, C.accent, 2))
    nb.append(text(70, 160, "family_id", 12.5, C.accent, mono=True))
    nb += box(8, 402, 284, 130, "opening_line_routes", "key: (family_id, moves_uci)",
              ["a merged line's moves, name", "line_id: the row it merged into"], True, 14.5)
    nb.append(arrow(60, 402, 60, 372, C.accent, 2))
    nb.append(text(70, 392, "line_id", 12.5, C.accent, mono=True))
    nb.append(text(8, 568, "ONE ROW SET PER PLAYER", 12.5, C.violet, weight=600, mono=True))
    nb += box(8, 578, 284, 130, "player_lines", "key: (player_id, line_id)",
              ["learned_at, last_reviewed_at", "next_review_at", "fsrs_state: saved FSRS card"], False, 14.5)
    nb += box(8, 722, 284, 108, "practice_events", "key: event_id",
              ["player_id, session_id, line_id", "suggestion, attempt, completion"], False, 14.5)
    nb.append(text(8, 852, "Both refer to opening_lines by line_id.", 12.5, C.violet))
    narrow = (NW, 862, "".join(nb))
    return pair("The five tables: opening_families, opening_lines and opening_line_routes are shared; player_lines and "
                "practice_events hold one player's rows and refer to a line by line_id", wide, narrow)


# ================================================================ the rebuild

def load_proposal(d):
    """The rebuild analysis outputs, checked against each other and against the seed."""
    rd = lambda n: json.loads((EVIDENCE / n).read_text(encoding="utf-8"))  # noqa: E731
    p = dict(findings=rd("findings.json"), rebuild=rd("rebuild.json"), classify=rd("classify.json"),
             extend=rd("extend.json"), trees=rd("trees.json"))
    with open(EVIDENCE / "final.csv", encoding="utf-8", newline="") as f:
        p["final"] = {int(r["line_id"]): r for r in csv.DictReader(f)}
    F, R, K, X = p["findings"], p["rebuild"], p["classify"], p["extend"]
    seed_leaves = sum(1 for r in d["line"].values() if r[6])
    assert F["lines"] == len(d["line"]) and F["families"] == len(d["fam"]) and F["leaves"] == seed_leaves
    assert R["catalog"]["before"] == F["leaves"] and R["catalog"]["roots_before"] == EXPECT["roots"]
    assert R["catalog"]["after"] == K["catalog"]["lines"] == X["catalog"]["lines"] == len(p["final"])
    assert sum(F["leaves_by_own_moves"].values()) == F["leaves"]
    assert sum(X["learnable_by_own_moves"].values()) == X["catalog"]["learnable"]
    p["old_scopes"] = {"Whole catalog": scope(p, None)}
    for fam in DRAWN:
        p["old_scopes"][fam] = scope(p, fam)
        fd = F["families_detail"][fam]
        assert fd["leaves"] == R["families"][fam]["before"] and fd["roots"] == R["families"][fam]["roots_before"]
    # the accepted rules: the full run of 2026-12-08
    S = rd("final_summary_notraps.json")
    p["summary"], p["mixed"] = S, rd("mixed_rule_split_notraps.json")
    p["trees_final"] = rd("trees_final_notraps.json")
    assert S["catalog"]["protected"] == 0 and S["catalog"]["under_5"] == 0  # no protected line, none under 5
    with open(EVIDENCE / "extend_online_floor0.05_drop_split_notraps.csv", encoding="utf-8", newline="") as f:
        p["outcome"] = {int(r["line_id"]): r for r in csv.DictReader(f)}
    N = json.loads(COMPARISON.read_text(encoding="utf-8"))
    built = N["candidate"]["build"]  # the import tool's build of the catalog the app reads now
    p["comparison"] = N
    p["typical_now"] = tuple({int(k): v for k, v in built[key].items()} for key in ("typical_master_games", "typical_online_games"))
    p["scopes"] = {"Whole catalog": S["catalog"], **{fam: S["families"][fam] for fam in DRAWN}}
    for name, s in p["scopes"].items():
        assert s["before"] == p["old_scopes"][name]["before"] and s["roots"] == p["old_scopes"][name]["roots"]
        assert s["before"] - s["merged_trim"] == s["after_trim"]
        assert s["after_trim"] == sum(s[k] for k in ("protected", "keep", "extend", "drop_joke", "drop_short", "drop_rare"))
        assert s["learnable"] == s["after_trim"] - sum(s[k] for k in ("drop_joke", "drop_short", "drop_rare",
                                                                        "drop_floor", "merged_ext", "merged_tree"))
    assert sum(S["learnable_by_own_moves"].values()) == S["catalog"]["learnable"]
    return p


def scope(p, fam):
    """One column of the results: every count of the proposal for the catalog or one family."""
    R = p["rebuild"]["catalog"] if fam is None else p["rebuild"]["families"][fam]
    K = (p["classify"]["catalog"] if fam is None else p["classify"]["families"][fam])["decisions"]
    X = p["extend"]["catalog"] if fam is None else p["extend"]["families"][fam]
    s = dict(before=R["before"], merged=R["merged"], after=R["after"], roots=R["roots_before"], transp=R["transp"],
             new_heads=R["new_heads"], keep=X["decisions"].get("keep", 0),
             protected=K.get("keep (protected: online trap)", 0), review=X["decisions"].get("review", 0),
             extended=X["decisions"].get("extend", 0), merged_ext=X["decisions"].get("merge", 0),
             drop_rare=K.get("drop (rare)", 0), drop_joke=K.get("drop (joke line)", 0),
             learnable=X["learnable"], median=X["median_own_moves"])
    assert s["before"] - s["merged"] == s["after"]
    assert s["drop_rare"] + s["drop_joke"] == X["decisions"].get("drop", 0)
    assert s["after"] - s["drop_rare"] - s["drop_joke"] - s["merged_ext"] == s["learnable"]
    assert s["keep"] + s["review"] + s["extended"] == s["learnable"]
    assert K.get("extend", 0) == s["extended"] + s["merged_ext"]
    rows = [r for r in p["final"].values() if fam is None or r["family"] == fam]
    assert len(rows) == s["after"]
    return s


# ---------------------------------------------------------------- tree drawings from trees.json

KEPT, SHORT, MERGED, DROPPED, HEADING, NEW, FAMILY = "kept", "short", "merged", "dropped", "heading", "new", "family"


def marker(kind, x, y, s=1.0):
    r = 6.2 * s
    if kind == FAMILY:
        return rect(x - r, y - r, 2 * r, 2 * r, C.sub, rx=2)
    if kind == HEADING:
        return circle(x, y, r, C.bg, C.sub, 2.2 * s)
    if kind == NEW:
        return (f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(r)}" fill="{C.bg}" stroke="{C.accent}" '
                f'stroke-width="{n1(2.2 * s)}" stroke-dasharray="{n1(3 * s)} {n1(2 * s)}"/>')
    if kind == DROPPED:
        k = 4.8 * s
        return path(f"M{x - k:.1f} {y - k:.1f}L{x + k:.1f} {y + k:.1f}M{x - k:.1f} {y + k:.1f}L{x + k:.1f} {y - k:.1f}",
                    C.alert, 2.4 * s)
    return circle(x, y, r, {KEPT: C.accent, SHORT: C.warm, MERGED: C.violet}[kind])


LEGEND = {
    FAMILY: "family: the moves all its lines share",
    HEADING: "heading: groups the lines below it",
    NEW: "new heading where lines branch",
    KEPT: "learnable line",
    SHORT: "short: game counts decide (CR12)",
    MERGED: "merged into another line",
    DROPPED: "dropped",
}


def leaf_count(n):
    return 1 if not n["children"] else sum(leaf_count(c) for c in n["children"])


def tree_rows(root, mode, final=None, keep=None, collapse=()):
    """Pre-order rows of a trees.json tree.

    mode "before": today's tree, leaves marked by what trim and merge do to them.
    mode "rules": the tree after CR4 to CR10 (trim, merge, position parents, headings).
    mode "after": the same tree with the outcome of CR12 to CR14 from final.csv on each leaf.
    mode "final": a tree of trees_final.json, after the accepted rules; every leaf is learnable, and an
    extended one shows the moves added from extend_online_floor0.05_drop_split.csv.
    keep(full_moves) filters an excerpt; a node whose full moves are in `collapse` hides its subtree.
    """
    rows = []

    def walk(n, depth, path_moves, parent):
        full = (path_moves + " " + n["moves"]).strip()
        if keep and not keep(full):
            return
        row = dict(depth=depth, parent=parent, name=n["label"], moves=n["moves"], strike=False, tags=[], dim=False)
        if n.get("is_root"):
            row["kind"] = FAMILY
        elif n["children"]:
            row["kind"] = NEW if n.get("new") else HEADING
            if n.get("new"):
                row["tags"].append(("new", C.accent))
        else:
            row["kind"] = KEPT
            if mode == "before":
                st = n["st"]
                row["strike"] = bool(n.get("cut"))
                if st == "short":
                    row["kind"] = SHORT
                    row["tags"].append((f"{n['own']} own moves", C.warm))
                elif st == "merge":
                    row["kind"] = MERGED
                    row["tags"].append(("→ " + n["merged_into"], C.violet))
            elif mode == "final":
                fr = final[n["line_id"]]
                assert fr["outcome"] in ("keep", "extend") and int(fr["own_after"]) == n["own"], n["line_id"]
                if fr["outcome"] == "extend":
                    online = "*" in fr["extension"]
                    row["tags"].append(("+ " + fr["extension"].replace("*", ""), C.warm))
                    if online:
                        row["tags"].append(("online moves", C.dim))
            elif mode == "after":
                fr = final[n["line_id"]]
                dec = fr["decision"]
                assert int(fr["own_before"]) == n["own"], (n["line_id"], fr["own_before"], n["own"])
                if dec.startswith("drop"):
                    row["kind"], row["dim"] = DROPPED, True
                    row["tags"].append(("dropped: joke name" if "joke" in dec else "dropped: rare in masters",
                                        C.alert))
                elif dec.startswith("merge"):
                    row["kind"] = MERGED
                    row["tags"].append(("→ merged after extension", C.violet))
                elif dec == "extend":
                    row["tags"].append(("+ " + fr["extension"], C.warm))
                elif dec.startswith("review"):
                    row["tags"].append(("kept for review", C.dim))
        if mode != "before":
            for v in n.get("also_via", []):
                row["tags"].append(("also via " + v, C.dim))
            if n.get("also_names"):
                row["tags"].append(("also named: " + "; ".join(n["also_names"]), C.violet))
        idx = len(rows)
        rows.append(row)
        if full in collapse and n["children"]:
            k = leaf_count(n)
            row["tags"].append((f"{k} lines below, not shown", C.dim))
            return
        for c in n["children"]:
            walk(c, depth + 1, full, idx)

    walk(root, 0, "", None)
    return rows


def wtext(s, size, kind):
    f = {"bold": 0.6, "sans": 0.55, "mono": 0.6}[kind]
    return len(s) * size * f


def fit(pieces, room):
    """Cut the pieces of one label line from the end so the line fits `room`; each piece is
    (text, size, kind, fill, struck)."""
    out, used = [], 0
    for k, (s, size, kind, fill, struck) in enumerate(pieces):
        gap = 9 if k else 0
        w = wtext(s, size, kind) + gap
        if used + w <= room:
            out.append((s, size, kind, fill, struck))
            used += w
            continue
        left = room - used - gap - wtext(" …", size, kind)
        n = int(left / (size * {"bold": 0.6, "sans": 0.55, "mono": 0.6}[kind]))
        if n >= 6:
            out.append((s[:n].rstrip(" ,;") + " …", size, kind, fill, struck))
        break
    return out


def label_line(x, y, pieces):
    cls = {"bold": ' class="b"', "sans": "", "mono": ' class="m"'}
    body = []
    for k, (s, size, kind, fill, struck) in enumerate(pieces):
        deco = ' text-decoration="line-through"' if struck else ""
        dx = ' dx="9"' if k else ""
        body.append(f'<tspan{dx} font-size="{n1(size)}" fill="{fill}"{cls[kind]}{deco}>{esc(s)}</tspan>')
    return f'<text x="{n1(x)}" y="{n1(y)}">{"".join(body)}</text>' if body else ""


def move_pieces(row, size, struck_fill=C.warm):
    toks = row["moves"].split()
    if row["strike"] and toks:
        head = " ".join(toks[:-1])
        out = [(head, size, "mono", C.sub, False)] if head else []
        return out + [(toks[-1], size, "mono", struck_fill, True)]
    return [(row["moves"], size, "mono", C.sub, False)] if row["moves"] else []


def width_of_pieces(pieces):
    return sum(wtext(t, size, kind) for t, size, kind, _f, _s in pieces) + 9 * (len(pieces) - 1)


def tokens(pieces):
    return [(w, size, kind, fill, struck) for t, size, kind, fill, struck in pieces for w in t.split()]


def flow(toks, room):
    """Fill words into lines of at most `room`; consecutive words of one style join into one piece."""
    lines, cur, used = [], [], 0.0
    for w, size, kind, fill, struck in toks:
        same = cur and cur[-1][1:] == (size, kind, fill, struck)
        sep = wtext(" ", size, kind) if same else (9 if cur else 0)
        ww = wtext(w, size, kind)
        if cur and used + sep + ww > room:
            lines.append(cur)
            cur, used, same, sep = [], 0.0, False, 0
        if same:
            cur[-1] = (cur[-1][0] + " " + w,) + cur[-1][1:]
        else:
            cur.append((w, size, kind, fill, struck))
        used += sep + ww
    if cur:
        lines.append(cur)
    return lines


def row_lines(row, room, narrow):
    """The label lines of one row: everything on one line when it fits, else wrapped onto lines below."""
    name_fill = C.dim if row["dim"] else C.ink
    if narrow:
        lines = flow(tokens([(row["name"], 13.5, "bold", name_fill, False)]), room)
        lines += flow(tokens(move_pieces(row, 12)), room) if row["moves"] else []
        for t, c in row["tags"]:
            lines += flow(tokens([(t, 12, "sans", c, False)]), room)
        return lines
    first = [(row["name"], 15.5, "bold", name_fill, False)] + move_pieces(row, 14)
    tags = [(t, 14, "sans", c, False) for t, c in row["tags"]]
    if width_of_pieces(first + tags) <= room:
        return [first + tags]
    lines = flow(tokens(first), room)
    if tags and width_of_pieces(tags) <= room:
        return lines + [tags]
    for t in tags:
        lines += flow(tokens([t]), room)
    return lines


def draw_rows(rows, x0, y0, W, narrow):
    """Draw tree rows as an indented tree; returns (svg, height)."""
    ind, s = (13, 0.82) if narrow else (24, 1.0)
    step, pitch = (16.5, 29) if narrow else (20, 28)
    pos, out, y, all_lines = [], [], y0, []
    for row in rows:
        mx = x0 + 7 * s + row["depth"] * ind
        lines = row_lines(row, W - (mx + 13 * s) - 4, narrow)
        all_lines.append(lines)
        pos.append((mx, y))
        y += pitch + step * (len(lines) - 1)
    for row, (mx, my) in zip(rows, pos):
        if row["parent"] is not None:
            px, py = pos[row["parent"]]
            out.append(path(f"M{px:.1f} {py + 6 * s:.1f} V{my:.1f} H{mx - 7 * s:.1f}", C.line, 1.5))
    for row, (mx, my), lines in zip(rows, pos, all_lines):
        out.append(marker(row["kind"], mx, my, s))
        tx = mx + 13 * s
        for k, pieces in enumerate(lines):
            out.append(label_line(tx, my + (4.5 if narrow else 5.5) + k * step, fit(pieces, W - tx - 4)))
    h = (y - y0 - pitch + 20) if rows else 0
    return "".join(out), h


def legend(kinds, x, y, W, narrow, extra=()):
    """Legend items in rows that wrap at W; extra items are (sample svg-maker, label)."""
    size = 12.5 if narrow else 14
    s = 0.82 if narrow else 1.0
    out, cx, cy = [], x, y
    items = [(lambda xx, yy, k=k: marker(k, xx + 6 * s, yy - 4.5, s), LEGEND[k], 17 * s) for k in kinds]
    items += list(extra)
    for draw, lab, off in items:
        w = off + wtext(lab, size, "sans") + 20
        if cx + w > W and cx > x:
            cx, cy = x, cy + 22
        out.append(draw(cx, cy) + text(cx + off, cy, lab, size, C.sub))
        cx += w
    return "".join(out), cy - y + 8


def strike_sample(narrow):
    size = 12 if narrow else 14

    def draw(x, y):
        return (f'<text x="{n1(x)}" y="{n1(y)}" font-size="{size}" class="m" fill="{C.warm}" '
                f'text-decoration="line-through">4.g4</text>')
    return (draw, "struck: the opponent's last move, trimmed (CR4)" if not narrow else "struck: last move trimmed",
            wtext("4.g4", size, "mono") + 8)


def tree_figure(rows, label, kinds, with_strike=False, panels=None):
    """A wide and a narrow drawing of one tree, or of stacked titled panels [(title, rows)]."""
    panels = panels or [(None, rows)]

    def build(W, narrow):
        out, y = [], 6
        for title, rs in panels:
            if title:
                out.append(text(4, y + 16, title.upper(), 12.5 if narrow else 14, C.dim, weight=600, mono=True,
                                extra=' letter-spacing="1.5"'))
                y += 30
            body, h = draw_rows(rs, 4, y + 10, W, narrow)
            out.append(body)
            y += h + 18
        extra = [strike_sample(narrow)] if with_strike else []
        lg, lh = legend(kinds, 4, y + 8, W, narrow, extra)
        out.append(lg)
        return (W, y + lh + 10, "".join(out))
    return pair(label, build(1000, False), build(360, True))


def path_moves_index(root):
    """Full moves of every node, keyed by line_id or label path, for checks."""
    out = {}

    def walk(n, p):
        full = (p + " " + n["moves"]).strip()
        out.setdefault(n["label"], []).append((full, n))
        for c in n["children"]:
            walk(c, full)
    walk(root, "")
    return out


def count_nodes(n, pred):
    return int(pred(n)) + sum(count_nodes(c, pred) for c in n["children"])


def family_trees(p, fam):
    t = p["trees"][fam]
    before = t["before"]
    after = p["trees_final"][fam]["after"]
    s, f = p["old_scopes"][fam], p["scopes"][fam]
    fd = p["findings"]["families_detail"][fam]
    is_leaf = lambda n: not n["children"]  # noqa: E731
    assert count_nodes(before, is_leaf) == fd["leaves"] == s["before"]
    assert before["roots"] == fd["roots"] == s["roots"]
    assert count_nodes(before, lambda n: is_leaf(n) and n["st"] == "merge") == s["merged"]
    # the rebuilt tree: every leaf is a learnable line, and the family keeps no case-3b line inside it
    assert f["kept_3b"] == 0
    assert count_nodes(after, is_leaf) == f["learnable"]
    assert count_nodes(after, lambda n: bool(n.get("new"))) == f["new_heads"]
    lines = fd["lines"]
    b = tree_figure(tree_rows(before, "before"),
                    f"{fam} before the rebuild: {lines} stored lines, {s['before']} of them learnable, under {s['roots']} lines "
                    "with no parent; each learnable line marked by what trim and merge do to it",
                    [FAMILY, HEADING, KEPT, SHORT, MERGED], with_strike=True)
    a = tree_figure(tree_rows(after, "final", p["outcome"]),
                    f"{fam} after the rebuild with the accepted rules: {f['learnable']} learnable lines in one tree "
                    f"with {f['new_heads']} new headings; extended lines show the moves added",
                    [FAMILY, HEADING, NEW, KEPT])
    return b, a


def excerpt(root, prefixes):
    def keep(full):
        return any(full.startswith(q) or q.startswith(full) for q in prefixes)
    return keep


def advance_figure(p):
    t = p["trees"]["Caro-Kann Defense"]
    pre = "1.e4 c6 2.d4 d5 3.e5 Bf5"
    before = tree_rows(t["before"], "before", keep=excerpt(t["before"], [pre]))
    after = tree_rows(t["after"], "rules", keep=excerpt(t["after"], [pre]))
    # the record's example: five lines that end on White's 4th move and test only 1…c6 2…d5 3…Bf5
    idx = path_moves_index(t["before"])
    for name, mv in (("Bayonet Attack", "4.g4"), ("Tal Variation", "4.h4"), ("Prins Attack", "4.b4"),
                     ("Bronstein Variation", "4.Ne2"), ("Short Variation", "4.Nf3")):
        (full, n), = idx["Advance Variation, " + name]
        assert full == f"{pre} {mv}" and n["cut"] and n["st"] == "merge", (name, full)
    roots = [n for n in t["before"]["children"] if n["moves"].startswith("2.d4 d5 3.e5 Bf5")]
    assert len(roots) == 7  # "seven lines with no parent and no common node today"
    adv = [n for _, n in path_moves_index(t["after"])["Advance"]]
    assert len(adv) == 1 and adv[0].get("new") and len(adv[0]["also_names"]) == 5
    return tree_figure(None, "Caro-Kann Advance lines after 3.e5 Bf5: seven lines with no parent before the rebuild; after "
                       "trimming, five of them add nothing and merge, and a new heading Advance joins the rest",
                       [FAMILY, HEADING, NEW, KEPT, SHORT, MERGED], with_strike=True,
                       panels=[("Before the rebuild", before), ("After CR4 to CR10", after)])


def main_line_figure(p):
    t = p["trees"]["Caro-Kann Defense"]
    pres = ["1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4", "1.e4 c6 2.d4 d5 3.Nc3 dxe4 4.Nxe4"]
    classical_b = "1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 4…Bf5"
    classical_a = "1.e4 c6 2.d4 d5 3.Nd2 dxe4 4.Nxe4 4…Bf5"
    before = tree_rows(t["before"], "before", keep=excerpt(t["before"], pres), collapse={classical_b})
    after = tree_rows(t["after"], "rules", keep=excerpt(t["after"], pres), collapse={classical_a})
    assert any(r["name"] == "Classical Variation" and "not shown" in r["tags"][-1][0] for r in before)
    ml = [n for full, n in path_moves_index(t["after"])["Main Line"] if full == pres[0]]
    assert len(ml) == 1 and ml[0]["also_via"] == ["3.Nc3 dxe4 4.Nxe4"]
    return tree_figure(None, "Caro-Kann lines after 3.Nd2 or 3.Nc3 dxe4 4.Nxe4: two unrelated groups before the rebuild, "
                       "one tree under Main Line when parents are found by position",
                       [FAMILY, HEADING, NEW, KEPT, SHORT, MERGED], with_strike=True,
                       panels=[("Before the rebuild", before), ("After CR4 to CR10", after)])


# ---------------------------------------------------------------- Figure: database at a glance

def overview(d, _p):
    tables = [
        ("Shared catalog", C.accent, [("opening_families", f"{num(len(d['fam']))} rows, one per family"),
                                      ("opening_lines", f"{num(len(d['line']))} rows, one per line or heading"),
                                      ("opening_line_routes", f"{num(len(d['routes']))} rows, one per merged line"),
                                      ("catalog_switches", "which catalog the file holds")]),
        ("One player's practice", C.violet, [("player_lines", "learned lines; none in this file"),
                                             ("practice_events", "suggestions, moves, reviews; none"),
                                             ("study_batches", "lines studied together; none"),
                                             ("study_batch_items", "the lines of each batch; none"),
                                             ("study_attempts", "moves tried in Learning; none")]),
        ("Accounts, web app only", C.sub, [("users", "one row per account"), ("auth_sessions", "sign-in sessions"),
                                           ("password_resets", "password reset links")]),
    ]

    def col(x, y, w, title, color, rows, fs, gap):
        out = [text(x, y, title.upper(), fs - 3, color, weight=600, mono=True, extra=' letter-spacing="1.5"')]
        yy = y + 14
        for name, sub in rows:
            out.append(rect(x, yy, w, 62 if fs > 15 else 54, C.panel, color, 10))
            out.append(text(x + 14, yy + 25, name, fs, C.ink, weight=700, mono=True))
            out.append(text(x + 14, yy + (48 if fs > 15 else 42), sub, fs - 2.5, C.sub))
            yy += (62 if fs > 15 else 54) + gap
        return out, yy

    W, body = 1000, []
    xs = (10, 365, 720)
    bottoms = []
    for (title, color, rows), x in zip(tables, xs):
        o, yb = col(x, 22, 270, title, color, rows, 17, 14)
        body += o
        bottoms.append(yb)
    body.append(arrow(361, 67, 286, 136, C.violet, 2))
    body.append(arrow(361, 143, 286, 143, C.violet, 2))
    body.append(text(322, 104, "line_id", 13, C.violet, "middle", mono=True, halo=True))
    body.append(path("M716 67 H639", C.sub, 1.6, dash="5 4"))
    body.append(text(677, 56, "player_id", 13, C.sub, "middle", mono=True, halo=True))
    wide = (W, max(bottoms) + 4, "".join(body))

    NW, nb, y = 316, [], 18
    for title, color, rows in tables:
        o, y = col(8, y, 300, title, color, rows, 14.5, 8)
        nb += o
        y += 22
    narrow = (NW, y - 18, "".join(nb))
    return pair("The database file: three shared catalog tables and a note of which catalog it is, five tables of each "
                "player's practice that refer to lines by line_id, and the web app's account tables", wide, narrow)


# ---------------------------------------------------------------- Figure: what the analysis found

def findings_bars(_d, p):
    F = p["findings"]
    total = F["leaves"]
    lob = F["leaves_by_own_moves"]
    items = [
        ("End on the opponent's move", "the app plays it; the player never answers it",
         F["leaves_ending_on_opponent"]),
        ("Add no own move after their split", "all they add is the opponent's", F["leaves_with_no_new_own_move"]),
        ("Give 4 own moves or fewer", f"{num(lob['3'])} with 3, {num(lob['4'])} with 4", F["short_leaves"]),
        ("End where another move order also arrives", "same position, different route",
         F["leaves_with_transposed_end"]),
    ]
    assert F["short_leaves"] == lob["3"] + lob["4"]
    W, body = 1000, [text(10, 20, f"OF THE {num(total)} LEARNABLE LINES BEFORE THE REBUILD", 14, C.dim, weight=600, mono=True,
                          extra=' letter-spacing="1.5"')]
    x0, bw = 470, 420
    for k, (lab, sub, v) in enumerate(items):
        y = 62 + k * 66
        body.append(text(10, y, lab, 18, C.ink, weight=600))
        body.append(text(10, y + 23, sub, 15, C.sub))
        body.append(rect(x0, y - 16, bw, 26, "none", C.line, 4))
        body.append(rect(x0, y - 16, bw * v / total, 26, C.warm if k < 3 else C.blue, rx=4))
        body.append(text(x0 + bw + 12, y + 3, num(v), 20, C.ink, weight=700))
    body.append(text(x0 + bw, 62 + 4 * 66 - 22, f"full bar: {num(total)}", 14, C.dim, "end"))
    wide = (W, 62 + 4 * 66 - 14, "".join(body))
    NW, nb = 360, [text(8, 16, f"OF {num(total)} LEARNABLE LINES", 12, C.dim, weight=600, mono=True)]
    for k, (lab, sub, v) in enumerate(items):
        y = 46 + k * 74
        nb.append(text(8, y, clip(lab, 14, 344), 14, C.ink, weight=600))
        nb.append(text(8, y + 18, sub, 12.5, C.sub))
        nb.append(rect(8, y + 28, 280, 18, "none", C.line, 3))
        nb.append(rect(8, y + 28, 280 * v / total, 18, C.warm if k < 3 else C.blue, rx=3))
        nb.append(text(296, y + 42, num(v), 14, C.ink, weight=700))
    narrow = (NW, 46 + 4 * 74 - 14, "".join(nb))
    return pair(f"Of the {num(total)} learnable lines before the rebuild: {num(items[0][2])} end on the opponent's move, "
                f"{num(items[1][2])} add no own move after their split, {num(items[2][2])} give 4 own moves or fewer, "
                f"{num(items[3][2])} end where another move order also arrives", wide, narrow)


# ---------------------------------------------------------------- Figure: master games decide

def masters_rules(_d, p):
    """CR12 as accepted on 2026-12-08, with the counts of the full run."""
    c = p["summary"]["catalog"]
    assert str(PLAYED_SHARE) in p["mixed"]["shares"] and str(JOKE_SHARE) in p["mixed"]["jokes_at_share_0.05"]
    share, joke = round(PLAYED_SHARE * 100), round(JOKE_SHARE * 100)
    steps = [
        (("Joke or novelty name", f"and under {joke}% of the typical count in both"), "drop", c["drop_joke"], C.alert),
        (("Fewer than 5 own moves", f"and {share}% of the typical count in either"), "extend: grow by CR13", c["extend"], C.warm),
        (("Fewer than 5 own moves", "and under that in both"), "drop", c["drop_short"], C.alert),
        (("5 or more own moves", f"and {share}% of the typical count in either"), "keep", c["keep"], C.accent),
        (("Every other line", "under that in both"), "drop", c["drop_rare"], C.alert),
    ]
    total = c["after_trim"]
    assert sum(st[2] for st in steps) == total

    W, body = 1000, []
    body.append(rect(10, 8, 520, 44, C.panel, C.line, 10))
    body.append(text(26, 37, f"{num(total)} lines left after trim and merge", 18, C.ink, weight=600))
    for k, ((a, b), out, n, col) in enumerate(steps):
        y = 82 + k * 74
        body.append(arrow(40, 52 if k == 0 else y - 18, 40, y - 2, C.dim, 2))
        body.append(rect(10, y, 520, 56, "none", C.line, 10))
        body.append(text(26, y + 24, a, 17, C.ink, weight=600))
        if b:
            body.append(text(26, y + 45, b, 15, C.sub))
        body.append(arrow(536, y + 28, 600, y + 28, col, 2))
        if k < len(steps) - 1:
            body.append(text(568, y + 20, "yes", 13.5, C.dim, "middle"))
        body.append(rect(606, y + 6, 384, 44, C.panel, col, 10))
        body.append(text(624, y + 34, out, 17, col, weight=600))
        body.append(text(974, y + 35, num(n), 22, C.ink, "end", 700))
        if k < len(steps) - 1:
            body.append(text(52, y + 72, "no", 13.5, C.dim))
    wide = (W, 82 + len(steps) * 74 - 6, "".join(body))

    NW, nb = 360, [text(8, 18, f"{num(total)} LINES AFTER TRIM AND MERGE", 12, C.dim, weight=600, mono=True)]
    for k, ((a, b), out, n, col) in enumerate(steps):
        y = 34 + k * 78
        nb.append(rect(8, y, 344, 68, "none", C.line, 8))
        nb.append(text(20, y + 21, a, 13.5, C.ink, weight=600))
        if b:
            nb.append(text(20, y + 39, b, 12.5, C.sub))
        nb.append(text(20, y + 59, "→ " + out, 13.5, col, weight=600))
        nb.append(text(340, y + 59, num(n), 15, C.ink, "end", 700))
    narrow = (NW, 34 + len(steps) * 78, "".join(nb))
    label = (f"The accepted CR12 checks each of the {num(total)} lines in order: "
             + "; ".join(f"{a} {b}".strip() + f": {out}, {num(n)}" for (a, b), out, n, _ in steps))
    return pair(label, wide, narrow)


# ---------------------------------------------------------------- Figure: typical counts by line length

def typical_counts(_d, p):
    """The typical count by own moves in each database, and the bar a line must reach, in the import tool's present build."""
    M, O = p["typical_now"]
    xs = sorted(M)
    assert xs == sorted(O) == list(range(1, 13))
    # longer lines are played less: from 7 own moves on, the typical count falls in both databases
    assert all(M[a] >= M[b] and O[a] >= O[b] for a, b in zip(xs[6:], xs[7:]))
    series = [("online games, no bullet", O, C.accent), ("master games", M, C.violet)]
    lo, hi = 0, 7  # 10^0 to 10^7

    def chart(W, H, left, right, topm, bottom, fs, labels):
        pw, ph = W - left - right, H - topm - bottom
        x = lambda k: left + pw * (k - xs[0]) / (xs[-1] - xs[0])  # noqa: E731
        y = lambda v: topm + ph * (1 - (math.log10(max(v, 1)) - lo) / (hi - lo))  # noqa: E731
        out = []
        for e in range(lo, hi + 1):
            out.append(line_(left, y(10 ** e), W - right, y(10 ** e), C.line, 1))
            out.append(text(left - 8, y(10 ** e) + 5, num(10 ** e), fs - 1.5, C.dim, "end"))
        for k in xs:
            out.append(text(x(k), H - bottom + fs + 6, f"{k}+" if k == xs[-1] else str(k), fs - 1.5, C.dim,
                            "middle"))
        for name, vals, col in series:
            pts = " ".join(f"{n1(x(k))},{n1(y(vals[k]))}" for k in xs)
            out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.4"/>')
            bar = " ".join(f"{n1(x(k))},{n1(y(vals[k] * PLAYED_SHARE))}" for k in xs)
            out.append(f'<polyline points="{bar}" fill="none" stroke="{col}" stroke-width="1.8" '
                       f'stroke-dasharray="6 4"/>')
            for k in xs:
                out.append(circle(x(k), y(vals[k]), 4.5, col))
            if labels:
                for k in (xs[0], 3, 7, xs[-1]):
                    v = vals[k]
                    lab = num(int(v)) if v == int(v) else f"{v:,.1f}"
                    if k == xs[0]:  # beside its point: above it, a long number would run into the axis labels
                        out.append(text(x(k) + 10, y(v) - 5, lab, fs - 2.5, C.ink))
                    else:
                        out.append(text(x(k), y(v) - 10, lab, fs - 2.5, C.ink, "middle"))
        return out

    W, H = 1000, 448
    body = chart(W, H, 92, 230, 52, 54, 16, True)
    lx = W - 214
    for k, (name, _v, col) in enumerate(series):
        yy = 40 + k * 84
        body.append(line_(lx, yy, lx + 30, yy, col, 2.4) + circle(lx + 15, yy, 4.5, col))
        body.append(text(lx + 38, yy + 5, name, 15, C.ink))
        body.append(line_(lx, yy + 30, lx + 30, yy + 30, col, 1.8, "6 4"))
        body.append(text(lx + 38, yy + 35, f"{round(PLAYED_SHARE * 100)}% of it: the bar", 15, C.sub))
    body.append(text(92, H - 6, "own moves in the line", 15, C.dim))
    body.append(text(10, 18, "games reaching the line's end (logarithmic scale)", 14, C.dim))
    wide = (W, H, "".join(body))
    NW, NH = 360, 400
    nb = chart(NW, NH, 74, 20, 96, 44, 13.5, False)
    for k, (name, _v, col) in enumerate(series):
        yy = 14 + k * 40
        nb.append(line_(8, yy, 32, yy, col, 2.4) + text(40, yy + 4, name, 12.5, C.ink))
        nb.append(line_(8, yy + 18, 32, yy + 18, col, 1.8, "6 4") + text(40, yy + 22, f"{round(PLAYED_SHARE * 100)}%: the bar",
                                                                       12.5, C.sub))
    nb.append(text(74, NH - 6, "own moves in the line", 12.5, C.dim))
    narrow = (NW, NH, "".join(nb))
    fmt = lambda v: num(int(v)) if v == int(v) else f"{v:,.1f}"  # noqa: E731
    return pair("Typical games reaching a line's end, by own moves, on a logarithmic scale, and the 5% bar: "
                + "; ".join(f"{k} own moves: {fmt(M[k])} master, {fmt(O[k])} online" for k in xs),
                wide, narrow)


# ---------------------------------------------------------------- Figure: the lines the length filter had left out

def restored_lines(d, p):
    """What became of the lines with fewer than four White moves in the catalog of the whole opening list."""
    N = p["comparison"]
    fate, total = N["restored"]["fates"], N["restored"]["lines"]
    merged = [v for k, v in fate.items() if k.startswith("merged")]
    rules = sum(fate[k] for k in ("drop: joke name", "drop: short, not played enough", "drop: cannot reach the floor"))
    owner = fate["drop: owner's decision, lost its named move"]
    items = [
        ("A learnable line", "all of them grown to 5 own moves or more", fate["learnable"], C.accent),
        ("A heading", "longer lines branch where it ends", fate["heading"], C.sub),
        ("The start of a longer line", "nothing branches there, so it has no row", fate["starts a longer line, no branch there"], HELD),
        ("Merged into another line", "that line already plays its moves or reaches its end", sum(merged), C.violet),
        ("Dropped by the rules", "a joke name, too few games, or no way to 5 own moves", rules, C.alert),
        ("Dropped by the owner", "grown, it no longer played the move it is named after", owner, C.warm),
    ]
    assert len(merged) == 3 and sum(v for _, _, v, _ in items) == total
    assert owner == N["owner_drops"]["lines"]
    # today's rows agree: the restored lines are the list's rows that the catalog before the rebuild lacks
    back = [r for i, r in d["now"]["line"].items() if i <= EXPECT_LIST["lines"] and i not in d["line"]]
    learn = [r for r in back if r[6]]
    assert (len(learn), len(back) - len(learn)) == (fate["learnable"], fate["heading"])
    assert all((len(r[3].split()) + (r[5] == "white")) // 2 >= 5 for r in learn)
    old, lost = N["today"]["learnable"], len(N["existing"]["learnable_lost"])
    assert old - lost + len(learn) == N["candidate"]["learnable"] == EXPECT_NOW["learnable"]
    top = max(v for _, _, v, _ in items)
    title = f"WHAT BECAME OF THE {num(total)} SHORT LINES"
    W, body = 1000, [text(10, 20, title, 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"')]
    for k, (lab, sub_, v, col) in enumerate(items):
        y = 58 + k * 58
        body += [text(10, y, lab, 18, C.ink, weight=600), text(10, y + 22, sub_, 15, C.sub),
                 rect(440, y - 13, 470 * v / top, 26, col, rx=4),
                 text(440 + 470 * v / top + 12, y + 6, num(v), 20, C.ink, weight=700)]
    NW, nb = 316, [text(8, 16, title, 12, C.dim, weight=600, mono=True)]
    for k, (lab, sub_, v, col) in enumerate(items):
        y = 46 + k * 70
        nb += [text(8, y, lab, 14.5, C.ink, weight=600), text(8, y + 18, sub_, 12.5, C.sub),
               rect(8, y + 27, 255 * v / top, 18, col, rx=3), text(8 + 255 * v / top + 8, y + 41, num(v), 14, C.ink, weight=700)]
    return pair(f"What became of the {num(total)} lines with fewer than four White moves: "
                + "; ".join(f"{lab.lower()} {v}" for lab, _, v, _ in items), (W, 58 + 6 * 58 - 24, "".join(body)),
                (NW, 46 + 6 * 70 - 12, "".join(nb)))


# ---------------------------------------------------------------- Figure: how far to extend

def extension(_d, p):
    X = p["extend"]
    nat, hyb = X["natural"], X["hybrid"]
    rn, rh = X["rules"]["natural"], X["rules"]["hybrid"]
    xs = list(range(3, max(rn["cap"], rh["cap"]) + 1))
    natc = {int(k): v for k, v in nat["own_moves"].items()}
    hybc = {int(k): v for k, v in hyb["own_moves"].items()}
    assert sum(natc.values()) == nat["lines"] == X["hybrid"]["lines"] + hyb["merged_after_extension"]
    assert sum(v for k, v in natc.items() if k < rh["floor"]) == nat["under_5"]
    assert sum(v for k, v in natc.items() if k > rh["floor"]) == nat["over_5"]
    assert min(hybc) >= rh["floor"] and max(hybc) <= rh["cap"]
    top = max(max(natc.values()), max(hybc.values()))
    floor = rh["floor"]
    panels = [
        ("Natural stop", f"no floor, at most {rn['cap']} own moves", f"{nat['lines']} lines", natc, C.sub),
        ("Hybrid rule, chosen", f"at least {floor}, at most {rh['cap']} own moves",
         f"{hyb['lines']} lines, {hyb['merged_after_extension']} merged", hybc, C.accent),
    ]

    def hist(x, y, w, h, counts, color, fs, labels):
        bw = w / len(xs)
        out = [line_(x, y + h, x + w, y + h, C.dim, 1.2)]
        for k, v in enumerate(xs):
            c = counts.get(v, 0)
            bx = x + k * bw
            if c:
                bh = h * c / top
                out.append(rect(bx + 3, y + h - bh, bw - 6, bh, C.warm if v < floor else color, rx=2))
                if labels:
                    out.append(text(bx + bw / 2, y + h - bh - 6, str(c), fs - 1, C.sub, "middle"))
            out.append(text(bx + bw / 2, y + h + fs + 4, str(v), fs - 1, C.dim, "middle"))
        fx = x + (floor - 3) * bw
        out.append(line_(fx, y - 6, fx, y + h, C.warm, 1.5, "6 4"))
        return out

    W, body = 1000, []
    for k, (title, sub, n, counts, color) in enumerate(panels):
        y = 20 + k * 196
        body.append(text(10, y + 30, title, 18, C.ink, weight=600))
        body.append(text(10, y + 54, sub, 15, C.sub))
        body.append(text(10, y + 78, n, 15, C.sub))
        body += hist(290, y + 10, 700, 130, counts, color, 15, True)
    body.append(text(290 + 700 * (floor - 3) / len(xs) + 8, 22, f"{floor} own moves", 14, C.warm))
    body.append(text(990, 20 + 2 * 196 - 6, "own moves at the end of the extended line", 14.5, C.dim, "end"))
    wide = (W, 20 + 2 * 196 + 2, "".join(body))
    NW, nb = 360, []
    for k, (title, sub, n, counts, color) in enumerate(panels):
        y = 10 + k * 200
        nb.append(text(8, y + 14, title, 14, C.ink, weight=600))
        nb.append(text(8, y + 32, f"{sub} · {n}", 12, C.sub))
        nb += hist(8, y + 60, 344, 100, counts, color, 12.5, True)
    nb.append(text(352, 10 + 2 * 200 - 2, "own moves", 12.5, C.dim, "end"))
    narrow = (NW, 10 + 2 * 200 + 4, "".join(nb))
    return pair(f"Own moves of the {nat['lines']} short lines marked for extension: the natural stop leaves "
                f"{nat['under_5']} under {floor}; the hybrid rule ends every line at {floor} to {rh['cap']} own moves",
                wide, narrow)


# ---------------------------------------------------------------- Figure: results as a waterfall

def waterfall(_d, p):
    steps = [("Learnable before", "before", "total"), ("Merged by trim and merge", "merged_trim", "merge"),
             ("After trim and merge", "after_trim", "total"), ("Dropped: joke names", "drop_joke", "drop"),
             ("Dropped: not played enough", "not_played", "drop"),
             ("Dropped: cannot reach 5 own moves", "drop_floor", "drop"),
             ("Merged after extension", "merged_late", "merge"), ("Learnable after", "learnable", "final")]
    cols = [(name, dict(sc, not_played=sc["drop_short"] + sc["drop_rare"],
                        merged_late=sc["merged_ext"] + sc["merged_tree"])) for name, sc in p["scopes"].items()]

    def bars(x, y0, w, s, fs, pitch):
        out, run = [], s["before"]
        sc = w / s["before"]
        for k, (_lab, key, kind) in enumerate(steps):
            y = y0 + k * pitch
            v = s[key]
            if kind in ("total", "final"):
                run = v
                out.append(rect(x, y, v * sc, pitch - 14, C.accent if kind == "final" else C.sub, rx=3))
                out.append(text(x + v * sc + 6, y + pitch / 2 - 2, num(v), fs, C.ink, weight=700))
            else:
                col = C.violet if kind == "merge" else C.alert
                if v:
                    out.append(rect(x + (run - v) * sc, y, v * sc, pitch - 14, col, rx=3))
                out.append(text(x + run * sc + 6, y + pitch / 2 - 2, f"−{num(v)}", fs - 1, col if v else C.dim))
                run -= v
        assert run == s["learnable"]
        return out

    W, body, pitch = 1000, [], 40
    for k, (lab, _key, kind) in enumerate(steps):
        y = 46 + k * pitch
        body.append(text(10, y + pitch / 2 - 2, lab, 15.5, C.ink if kind != "merge" and kind != "drop" else C.sub,
                         weight=600 if kind in ("total", "final") else 400))
    for j, (name, s) in enumerate(cols):
        x = 270 + j * 245
        body.append(text(x, 24, name.upper(), 13, C.dim, weight=600, mono=True))
        body += bars(x, 46, 170, s, 15, pitch)
    wide = (W, 46 + len(steps) * pitch - 4, "".join(body))
    NW, nb, y = 360, [], 4
    for name, s in cols:
        nb.append(text(8, y + 16, name.upper(), 12, C.dim, weight=600, mono=True))
        y += 26
        for k, (lab, _key, kind) in enumerate(steps):
            nb.append(text(8, y + k * 28 + 13, lab, 12, C.ink if kind in ("total", "final") else C.sub))
        nb += bars(184, y, 118, s, 12.5, 28)
        y += len(steps) * 28 + 16
    narrow = (NW, y, "".join(nb))
    label = "Learnable lines from before the rebuild to after it: " + "; ".join(
        f"{name} {num(s['before'])} to {num(s['learnable'])}" for name, s in cols)
    return pair(label, wide, narrow)


# ---------------------------------------------------------------- Figure: own moves before and after

def own_moves(_d, p):
    before = {int(k): v for k, v in p["findings"]["leaves_by_own_moves"].items()}
    after = {int(k): v for k, v in p["summary"]["learnable_by_own_moves"].items()}
    cats = sorted(set(before) | set(after))
    top = max(max(before.values()), max(after.values()))
    ymax = math.ceil(top / 100) * 100

    def chart(W, H, left, bottom, topm, fs, labels):
        pw, ph = W - left - 8, H - bottom - topm
        cw = pw / len(cats)
        y = lambda v: topm + ph * (1 - v / ymax)  # noqa: E731
        out = []
        for v in range(100, ymax + 1, 100):
            out.append(line_(left, y(v), W - 8, y(v), C.line, 1))
            out.append(text(left - 6, y(v) + 4, str(v), fs - 1.5, C.dim, "end"))
        out.append(line_(left, y(0), W - 8, y(0), C.dim, 1.2))
        bw = cw * 0.36
        for k, c in enumerate(cats):
            cx = left + k * cw + cw / 2
            for off, vals, col in ((-bw - 1, before, C.sub), (1, after, C.accent)):
                v = vals.get(c, 0)
                if v:
                    out.append(rect(cx + off, y(v), bw, y(0) - y(v), col, rx=1.5))
                    if labels:
                        out.append(text(cx + off + bw / 2, y(v) - 5, str(v), fs - 3.5, C.sub, "middle"))
            out.append(text(cx, y(0) + fs + 3, str(c), fs - 1.5, C.dim, "middle"))
        return out

    W, H = 1000, 340
    body = chart(W, H, 46, 48, 40, 16, True)
    body.append(rect(530, 10, 16, 16, C.sub) + text(554, 23, f"before: {num(sum(before.values()))} learnable lines",
                                                     15, C.ink))
    body.append(rect(790, 10, 16, 16, C.accent)
                + text(814, 23, f"after the rebuild: {num(sum(after.values()))}", 15, C.ink))
    body.append(text(46, H - 6, "own moves in the line", 15, C.dim))
    wide = (W, H, "".join(body))
    NW, NH = 360, 290
    nb = chart(NW, NH, 34, 40, 60, 13.5, False)
    nb.append(rect(8, 8, 12, 12, C.sub) + text(26, 19, f"before: {num(sum(before.values()))}", 13, C.ink))
    nb.append(rect(8, 30, 12, 12, C.accent) + text(26, 41, f"after the rebuild: {num(sum(after.values()))}", 13,
                                                     C.ink))
    nb.append(text(34, NH - 6, "own moves in the line", 12.5, C.dim))
    narrow = (NW, NH, "".join(nb))
    return pair("Learnable lines by own moves, before and after the rebuild: "
                + ", ".join(f"{c}: {before.get(c, 0)} to {after.get(c, 0)}" for c in cats), wide, narrow)


# ---------------------------------------------------------------- Figure: schema changes of the rebuild

def schema_additions(_d, _p):
    cols = [("line_id", "key", C.sub), ("family_id", "", C.sub), ("parent_line_id", "computed by position", C.warm),
            ("name, eco", "", C.sub), ("moves_uci", "unique per family", C.warm),
            ("+ position", "after the last move, as FEN", C.warm), ("+ master_games", "master games that reach it", C.warm),
            ("+ online_games", "online games, no bullet", C.warm), ("+ learnable", "1 for a line, 0 for a heading", C.warm),
            ("+ own_moves_added", "own moves an extension added", C.warm),
            ("+ original_move_changed", "1 if one was replaced", C.warm)]

    def lines_box(x, y, w, fs, pitch):
        out = [rect(x, y, w, 46 + pitch * len(cols), C.panel, C.accent, 12),
               text(x + 16, y + 30, "opening_lines", fs + 1, C.ink, weight=700, mono=True)]
        for k, (c, note, col) in enumerate(cols):
            yy = y + 60 + k * pitch
            out.append(text(x + 16, yy, c, fs - 1, C.warm if c.startswith("+") else C.ink, mono=True,
                            weight=600 if c.startswith("+") else 400))
            if note:
                out.append(text(x + w - 14, yy, note, fs - 2.5, col if col == C.warm else C.dim, "end"))
        return out

    def names_box(x, y, w, fs):
        out = [rect(x, y, w, 150, "none", C.warm, 12, ' stroke-dasharray="6 4"'),
               text(x + 16, y + 30, "+ opening_line_routes", fs + 1, C.warm, weight=700, mono=True),
               text(x + 16, y + 54, "key: family_id, moves_uci", fs - 2, C.dim, mono=True),
               text(x + 16, y + 84, "family_id, moves_uci, line_id,", fs - 1, C.ink, mono=True),
               text(x + 16, y + 106, "name, eco", fs - 1, C.ink, mono=True),
               text(x + 16, y + 130, "each merged line's moves, name and target", fs - 2.5, C.sub)]
        return out

    W, body = 1000, []
    body += lines_box(10, 10, 470, 17, 30)
    body += names_box(600, 10, 390, 17)
    body.append(arrow(596, 94, 486, 70, C.warm, 2))
    body.append(text(540, 110, "line_id", 14, C.warm, "middle", mono=True))
    body.append(text(600, 200, "UNCHANGED", 14, C.dim, weight=600, mono=True, extra=' letter-spacing="1.5"'))
    body.append(text(600, 226, "opening_families, player_lines,", 16, C.sub, mono=True))
    body.append(text(600, 250, "practice_events", 16, C.sub, mono=True))
    body.append(text(600, 282, "Headings, new ones too, stay ordinary", 15, C.sub))
    body.append(text(600, 304, "opening_lines rows with children.", 15, C.sub))
    wide = (W, max(10 + 46 + 30 * len(cols) + 14, 318), "".join(body))
    NW, nb = 360, []
    nb += lines_box(8, 8, 344, 14, 26)
    y = 8 + 46 + 26 * len(cols) + 24
    nb += names_box(8, y, 344, 14)
    nb.append(arrow(60, y - 2, 60, y - 20, C.warm, 2))
    nb.append(text(70, y - 8, "line_id", 12, C.warm, mono=True))
    y += 174
    nb.append(text(8, y, "UNCHANGED", 12, C.dim, weight=600, mono=True))
    nb.append(text(8, y + 20, "opening_families, player_lines,", 12.5, C.sub, mono=True))
    nb.append(text(8, y + 38, "practice_events", 12.5, C.sub, mono=True))
    narrow = (NW, y + 48, "".join(nb))
    return pair("Schema changes: columns position, master_games, online_games, learnable, own_moves_added and "
                "original_move_changed on opening_lines, moves_uci "
                "unique within a family, parent_line_id computed by position, and a new table opening_line_routes keyed by "
                "family and the merged line's moves; the other tables are unchanged", wide, narrow)


# ---------------------------------------------------------------- generated tables

def results_table(p):
    rows = [("Learnable lines before", "before"),
            ("Merged by trim and merge (CR4 to CR8, with the case split of CR6)", "merged_trim"),
            ("Lines after trim and merge", "after_trim"),
            ("Played enough, kept (CR12)", "keep"), ("Short and played enough, extended (CR12, CR13)", "extend"),
            ("Dropped: joke names (CR12)", "drop_joke"), ("Dropped: short and not played enough (CR12)", "drop_short"),
            ("Dropped: not played enough (CR12)", "drop_rare"), ("Of the extended, using online moves", "extended_online"),
            ("Dropped: cannot reach 5 own moves (CR13)", "drop_floor"), ("Merged after extension (CR14)", "merged_ext"),
            ("Merged when the tree is rebuilt (CR5, CR6)", "merged_tree"),
            ("Of those learnable, case-3b lines kept inside the tree", "kept_3b"), ("Learnable lines after", "learnable"),
            ("Median own moves of learnable lines after", "median"), ("Lines with no parent before", "roots"),
            ("Positions reached by two move orders in the new tree", "transp"), ("New headings", "new_heads")]
    cols = list(p["scopes"].items())
    head = "".join(f"<th>{esc(n)}</th>" for n, _ in cols)
    body = []
    for lab, key in rows:
        strong = key == "learnable"
        cells = "".join(f"<td>{'<strong>' if strong else ''}{num(s[key])}{'</strong>' if strong else ''}</td>"
                        for _, s in cols)
        body.append(f"<tr><td>{'<strong>' if strong else ''}{esc(lab)}{'</strong>' if strong else ''}</td>{cells}</tr>")
    return (f'<table class="oc-num">\n<thead><tr><th></th>{head}</tr></thead>\n<tbody>\n' + "\n".join(body)
            + "\n</tbody>\n</table>")


def family_findings_table(p):
    F = p["findings"]["families_detail"]
    rows = [("Side", lambda f: p["trees"][f]["side"].capitalize()), ("Lines", lambda f: num(F[f]["lines"])),
            ("Learnable lines", lambda f: num(F[f]["leaves"])), ("Lines with no parent", lambda f: num(F[f]["roots"])),
            ("Learnable, 4 own moves or fewer", lambda f: num(F[f]["short_leaves"])),
            ("Learnable, ending on the opponent's move", lambda f: num(F[f]["leaves_ending_on_opponent"])),
            ("Learnable, adding no own move", lambda f: num(F[f]["leaves_with_no_new_own_move"]))]
    head = "".join(f"<th>{esc(f)}</th>" for f in DRAWN)
    body = "\n".join(f"<tr><td>{esc(lab)}</td>" + "".join(f"<td>{fn(f)}</td>" for f in DRAWN) + "</tr>"
                     for lab, fn in rows)
    return f'<table class="oc-num">\n<thead><tr><th></th>{head}</tr></thead>\n<tbody>\n{body}\n</tbody>\n</table>'


# ---------------------------------------------------------------- prose numbers

def prose_numbers(p):
    """Every proposal number the page's prose states, read from the analysis outputs."""
    F, X, K, S = p["findings"], p["extend"], p["classify"], p["summary"]
    out = {
        "findings: lines ending on the opponent's move": F["leaves_ending_on_opponent"],
        "findings: of them in White families": F["leaves_ending_on_opponent_by_side"]["white"],
        "findings: of them in Black families": F["leaves_ending_on_opponent_by_side"]["black"],
        "findings: no new own move": F["leaves_with_no_new_own_move"],
        "findings: short lines": F["short_leaves"],
        "findings: short lines without parent": F["short_leaves_without_parent"],
        "findings: lines with a transposed end": F["lines_with_transposed_end"],
        "findings: learnable lines with a transposed end": F["leaves_with_transposed_end"],
        "findings: own-move forks": F["own_move_forks"],
        "findings: headings with one child": F["headings_with_one_child"],
        "findings: median own moves": F["median_leaf_own_moves"],
        "classify: lines marked for extension": K["catalog"]["decisions"]["extend"],
        "extend: natural under floor": X["natural"]["under_5"],
        "extend: natural over floor": X["natural"]["over_5"],
        "extend: plies removed by a cut to the cap": X["cut_to_cap_what_if"]["plies_removed"],
        "extend: duplicates after a cut to the cap": X["cut_to_cap_what_if"]["lines_that_become_duplicates"],
        "final: families after": S["families_after"],
        "final: families dropped": S["families_before"] - S["families_after"],
        "final: learnable over the cap": sum(v for k, v in S["learnable_by_own_moves"].items() if int(k) > 10),
    }
    for name, s in p["scopes"].items():
        for key in ("before", "after_trim", "learnable", "new_heads"):
            out[f"{name}: {key}"] = s[key]
    c = S["catalog"]
    for key in ("drop_joke", "extend", "extended_online", "drop_floor", "kept_3b", "merged_trim"):
        out[f"catalog: {key}"] = c[key]
    out["catalog: not played enough"] = c["drop_short"] + c["drop_rare"]
    return out


def prose_of(page):
    """The page's own words: frontmatter, generated regions and tags removed."""
    body = page.split("+++", 2)[2]
    body = re.sub(r"<!-- (figure-svg|gen-table): ([\w-]+) -->.*?<!-- /\1: \2 -->", " ", body, flags=re.S)
    return re.sub(r"<[^>]+>", " ", body)


# ---------------------------------------------------------------- write

def figures(d, now, p):
    from rule_figures import rule_figures  # it imports this module's drawing helpers

    ck_b, ck_a = family_trees(p, "Caro-Kann Defense")
    sc_b, sc_a = family_trees(p, "Scotch Game")
    return {
        "overview": overview(now, p),
        "sides": sides(now),
        "provenance": provenance(now),
        "family-sizes": family_sizes(now),
        "catalog-size": catalog_size(now),
        "line-lengths": line_lengths(now),
        "first-moves": first_moves(now),
        "extended-lines": extended_lines(now),
        "games-reached": games_reached(now),
        "tree": alekhine_tree(now, True),
        "schema": schema(now),
        "rows-982": rows_982(d),
        "findings": findings_bars(d, p),
        "advance": advance_figure(p),
        "main-line": main_line_figure(p),
        "masters-rules": masters_rules(d, p),
        "typical-counts": typical_counts(d, p),
        "extension": extension(d, p),
        "waterfall": waterfall(d, p),
        "own-moves": own_moves(d, p),
        "ck-before": ck_b,
        "ck-after": ck_a,
        "sc-before": sc_b,
        "sc-after": sc_a,
        "schema-additions": schema_additions(d, p),
        "restored-lines": restored_lines(dict(d, now=now), p),
        **rule_figures(d, now, p),
    }


def tables(now, p):
    return {"openings": openings_table(now), "results": results_table(p), "family-findings": family_findings_table(p)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare the pages with fresh drawings; write nothing")
    args = ap.parse_args()
    d = load()
    now = load_now()
    p = load_proposal(d)
    pages = {path: path.read_text(encoding="utf-8") for path in (CATALOG_PAGE, SHAPING_PAGE, DATABASE_PAGE)}
    new = dict(pages)
    regions = [("figure-svg", k, v) for k, v in figures(d, now, p).items()] + [("gen-table", k, v)
                                                                          for k, v in tables(now, p).items()]
    for marker_, name, content in regions:
        pat = re.compile(rf"(<!-- {marker_}: {re.escape(name)} -->\n)(?:.*?\n)?(<!-- /{marker_}: {re.escape(name)} -->)",
                         re.S)
        homes = [path for path in new if pat.search(new[path])]
        if len(homes) != 1:
            sys.exit(f"{marker_} {name} needs a region in exactly one page, found {len(homes)}")
        new[homes[0]] = pat.sub(lambda m: m.group(1) + content + "\n" + m.group(2), new[homes[0]])
    words = prose_of(new[SHAPING_PAGE])
    missing = {k: num(v) for k, v in prose_numbers(p).items()
               if not re.search(rf"(?<![\d,.]){re.escape(num(v))}(?![\d,]|\.\d)", words)}
    if missing:
        sys.exit(f"the prose of the page on how the catalog was made does not state these numbers of the analysis: {missing}")
    if args.check:
        stale = [path.parent.name for path in pages if new[path] != pages[path]]
        if stale:
            sys.exit(f"figures are out of date in {', '.join(stale)}; run catalog_figures.py")
        print(f"ok: {len(regions)} generated regions match the app's database, the catalog before the rebuild "
              "and the rebuild analysis")
        return
    for path in pages:
        if new[path] != pages[path]:
            path.write_text(new[path], encoding="utf-8", newline="\n")
    print(f"wrote {len(regions)} generated regions")


if __name__ == "__main__":
    main()
