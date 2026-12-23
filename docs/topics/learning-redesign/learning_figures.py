"""Draw the boards and graphs of the Learning pages and of the Repeating page.

Each Learning page (`docs/topics/learning-*/index.md` and
`docs/topics/learning-redesign/index.md`) marks a figure with a pair of
comments, `<!-- fig:NAME -->` and `<!-- /fig -->`; this script writes the
inline SVG or HTML between them.

- Boards reuse the drawing functions and the piece images of
  `docs/topics/app-practice/board_figures.py`.
- The trees, boards and counts use the catalog the app reads, `backend/tempo_demo.sqlite` (since 2026-12-23 the one
  of the whole opening list), its main lines in `evidence/main-lines/main_lines.csv` and master game counts (see
  "the catalog and the default walk" below); the generator asserts the numbers the pages state.
- The memory chart of the Learning overview draws the app's own memory model: the reviews in
  `docs/topics/learning-why/evidence/memory_example.json`, from the app's scheduler, and the pass chance of
  `backend/ml_engine.py`.
- The Repertoire designs (`rep-*`) draw one example repertoire: its lines are batch 1 of openings of the
  catalog, and its reviews and pass chances are those of the app's scheduler and formulas in
  `docs/topics/learning-repertoire/evidence/repertoire_example.json`.
- The Repeating designs (`rv-*`) continue that example for two days: its reviews, grades, due days and
  forgetting dates are those of the app's grading function, scheduler and formulas in
  `docs/topics/repeating-redesign/evidence/repeating_example.json`.
- Boards are seen from the player's side: Black's openings with Black at the bottom.

Run from the repository root:

    python docs/topics/learning-redesign/learning_figures.py          # write
    python docs/topics/learning-redesign/learning_figures.py --check  # compare only

`--check` exits 1 when a page differs from what the script would write.
"""

import csv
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
         "learning-study", "learning-more",
         "repeating-redesign", "repeating-review", "repeating-session", "repeating-relearn", "repeating-calendar"]

_spec = importlib.util.spec_from_file_location("board_figures", TOPICS / "app-practice/board_figures.py")
bf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bf)

def legend(items):
    return '<div class="lx-legend" aria-hidden="true">' + "".join(f'<span><i class="lx-key {k}"></i>{t}</span>' for k, t in items) + "</div>"

# ---------------------------------------------------------------- the catalog and the default walk

# Batching record (docs/topics/learning-redesign/learning-redesign.md), sections 3 to 6, applied to the
# catalog the app reads (read only):
# - the main line of each opening is the one in evidence/main-lines/main_lines.csv (section 5);
# - a position is the board (rule 1): own moves are compared, and counted, per board;
# - the walk is basic pre-order depth-first from the main line: at each split the main line's move first,
#   then catalog order (lowest line_id), without using master game counts;
# - a batch fills up to about BATCH_CAP new own moves and stops at the first candidate that would go over.
# Two choices the record leaves open are taken here and named in the captions: catalog order as lowest
# line_id, and stopping (not skipping) when the next candidate goes over. Where the player has chosen no
# own move at a split, the walk takes the first line in catalog order; only batch 1 is drawn, and batch 1
# of both examples needs no such choice (asserted below).

CATALOG = ROOT / "backend/tempo_demo.sqlite"
MAIN_LINES_DIR = TOPICS / "learning-redesign/evidence/main-lines"
MAIN_LINES = MAIN_LINES_DIR / "main_lines.csv"
MAIN_LINES_SUMMARY = MAIN_LINES_DIR / "main_lines_summary.json"
_mc = importlib.util.spec_from_file_location("minichess", MAIN_LINES_DIR / "minichess.py")
minichess = importlib.util.module_from_spec(_mc)
_mc.loader.exec_module(minichess)
MASTERS_CACHE = TOPICS / "catalog-data/evidence/rebuild-analysis/masters.json"
MASTERS_EXTRA = MAIN_LINES_DIR / "masters_extra.json"
BATCH_CAP = 15
_CASTLE = {"e1h1": "e1g1", "e1a1": "e1c1", "e8h8": "e8g8", "e8a8": "e8c8"}  # the explorer writes castling as king takes rook


def _counts_file(path):
    return {k: {_CASTLE.get(m[0], m[0]): m[2] for m in v["moves"]} for k, v in json.loads(path.read_text(encoding="utf-8")).items()}


_MASTERS = None


def master_counts(prefix, cands):
    """Master games of each candidate move at a position; None when no count is stored.
    The rebuild's cache lists the five most played moves of a position; where it misses a catalog move, the full answer
    fetched into masters_extra.json (main_lines.py --fetch-splits) is used. A move the explorer does not list has 0 games."""
    global _MASTERS
    if _MASTERS is None:
        _MASTERS = (_counts_file(MASTERS_CACHE), _counts_file(MASTERS_EXTRA))
    cache, extra = _MASTERS
    k = ",".join(prefix)
    if k in cache and all(c in cache[k] for c in cands):
        return {c: cache[k][c] for c in cands}
    if k in extra:
        return {c: extra[k].get(c, 0) for c in cands}
    if k in cache and any(c in cache[k] for c in cands):
        return {c: cache[k].get(c, -1) for c in cands}
    return None


def _board(b):
    """The board, as the main-line evidence compares it: pieces, side to move, castling, a capturable en-passant square."""
    ep = b.ep
    if ep:
        d = -1 if b.turn == "w" else 1
        if not any(b.b.get((ep[0] + dx, ep[1] + d)) == b.turn + "P" for dx in (-1, 1)):
            ep = None
    return (tuple(sorted(b.b.items())), b.turn, tuple(sorted(b.castle)), ep)


def numbered(san, a, b):
    """SAN moves a..b-1 of a line with move numbers: 4.c4 Nb6, 4...Bg4 5.Be2."""
    out = []
    for i in range(a, b):
        n = i // 2 + 1
        out.append(f"{n}.{san[i]}" if i % 2 == 0 else (f"{n}...{san[i]}" if i == a else san[i]))
    return " ".join(out)


class Opening:
    """One opening of the catalog: its learnable lines, main line and the default walk."""

    def __init__(self, name):
        db = sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)
        self.name = name
        self.fid, side = db.execute("SELECT family_id, family_side FROM opening_families WHERE name = ?", (name,)).fetchone()
        self.me = side[0]
        self.lines = {}
        for lid, nm, mv in db.execute("SELECT line_id, name, moves_uci FROM opening_lines WHERE family_id = ? AND learnable = 1 "
                                      "ORDER BY line_id", (self.fid,)):
            b, ks, san = minichess.Board(), [], []
            ks.append(_board(b))
            for u in mv.split():
                san.append(b.push_uci(u))
                ks.append(_board(b))
            assert nm.startswith(name + ": ") or nm == name, nm
            self.lines[lid] = dict(id=lid, name=nm, short=nm[len(name) + 2:].replace(" Variation", "").replace("Four Pawns Attack", "Four Pawns"), uci=mv.split(), san=san, ks=ks)
        with open(MAIN_LINES, encoding="utf-8", newline="") as f:
            self.main = next(int(r["main_line_id"]) for r in csv.DictReader(f) if int(r["family_id"]) == self.fid)
        self.kids, self.first, self.ends = {}, {}, {}
        for l in self.lines.values():
            for i, u in enumerate(l["uci"]):
                p = tuple(l["uci"][:i])
                self.kids.setdefault(p, [])
                if u not in self.kids[p]:
                    self.kids[p].append(u)
                self.first.setdefault(p + (u,), l["id"])
            self.ends.setdefault(tuple(l["uci"]), []).append(l["id"])

    def own_turn(self, ply):
        return ("w" if ply % 2 == 0 else "b") == self.me

    def order(self, prefix):
        """Children of a position in basic depth-first walk order (main line first, then catalog order)."""
        ch = self.kids.get(prefix, [])
        ml = self.lines[self.main]["uci"]
        mlm = ml[len(prefix)] if tuple(ml[:len(prefix)]) == prefix and len(prefix) < len(ml) else None
        return sorted(ch, key=lambda m: (m != mlm, self.first[prefix + (m,)]))

    def own(self, lid):
        l = self.lines[lid]
        return [(l["ks"][i], l["uci"][i], i) for i in range(len(l["uci"])) if self.own_turn(i)]

    def clash(self, lid, chosen):
        """First own move of the line that differs from the move chosen at the same board: (ply, chosen SAN), else None."""
        for k, u, i in self.own(lid):
            if k in chosen and chosen[k][0] != u:
                return i, chosen[k][1]
        return None

    def walk(self):
        """Candidates in walk order: catalog lines with their cost in new own moves, lines not kept (rule 1) with the
        move they clash with, and joining branches (record section 3): when a line reaches, by another move order, a board
        where another own move is already chosen, its moves up to that board are taught once, as a joining branch."""
        seq = []

        def dfs(p):
            seq.extend(self.ends.get(p, []))
            for m in self.order(p):
                dfs(p + (m,))
        dfs(())
        seq.remove(self.main)
        seq.insert(0, self.main)
        chosen, known, out, joins = {}, set(), [], set()

        def take(lid, upto):
            l = self.lines[lid]
            new = [(k, u) for k, u, i in self.own(lid) if i < upto and (k, u) not in known]
            known.update(new)
            for k, u, i in self.own(lid):
                if i < upto:
                    chosen.setdefault(k, (u, l["san"][i], tuple(l["uci"][:i])))
            return len(new)
        for lid in seq:
            c = self.clash(lid, chosen)
            if c:
                ply = c[0]
                jp = tuple(self.lines[lid]["uci"][:ply])
                if jp != chosen[self.lines[lid]["ks"][ply]][2] and jp not in joins:
                    joins.add(jp)
                    out.append(dict(id=None, join=jp, via=lid, kept=True, ply=ply, cost=take(lid, ply)))
                out.append(dict(id=lid, kept=False, ply=ply, instead=c[1]))
                continue
            out.append(dict(id=lid, kept=True, cost=take(lid, len(self.lines[lid]["uci"]))))
        return out

    def batch1(self):
        """Batch 1: the main line, then candidates in walk order up to about BATCH_CAP new own moves.
        Returns the lines with their costs, the total, the first candidate left out and the own moves chosen."""
        lines, used = [], 0
        for s in self.walk():
            if not s["kept"]:
                continue
            if lines and used + s["cost"] > BATCH_CAP:
                break
            lines.append(s)
            used += s["cost"]
        else:
            s = None
        chosen = {}
        for b in lines:
            lid = b["id"] if b["id"] is not None else b["via"]
            for k, u, i in self.own(lid):
                if b["id"] is not None or i < b["ply"]:
                    chosen.setdefault(k, (u, self.lines[lid]["san"][i], tuple(self.lines[lid]["uci"][:i])))
        return lines, used, s, chosen

    def batches(self):
        """Every batch in walk order: each starts with the next kept candidate and takes the following ones while the
        total stays within BATCH_CAP; it stops at the first one that would go over (record section 6)."""
        out, cur, used = [], [], 0
        for s in self.walk():
            if not s["kept"]:
                continue
            if cur and used + s["cost"] > BATCH_CAP:
                out.append((cur, used))
                cur, used = [], 0
            cur.append(s)
            used += s["cost"]
        if cur:
            out.append((cur, used))
        return out

    def path(self, s):
        """The moves of a kept candidate: a catalog line, or a joining branch up to its join."""
        return list(self.lines[s["id"]]["uci"]) if s["id"] is not None else list(s["join"])

    def leaves_from(self, lid, earlier):
        """Ply where the line leaves every earlier line (its first move not on any of them)."""
        u = self.lines[lid]["uci"]
        return max(next((i for i in range(len(u)) if i >= len(self.lines[e]["uci"]) or self.lines[e]["uci"][i] != u[i]), len(u))
                   for e in earlier)


_OPENINGS = {}


def opening(name):
    if name not in _OPENINGS:
        _OPENINGS[name] = Opening(name)
    return _OPENINGS[name]


def check_walks():
    """The worked examples of the Batching, Popularity and Starting-more pages (Batching record, section 12)."""
    al = opening("Alekhine Defense")
    assert al.main == 1005 and len(al.lines) == 25 and al.me == "b"
    # basic DFS walks splits in catalog order (lowest line_id) after the main line's move
    a5 = ("e2e4", "g8f6", "e4e5", "f6d5", "d2d4", "d7d6", "c2c4", "d5b6")
    a7 = a5 + ("e5d6", "c7d6", "b1c3", "g7g6")
    assert al.order(a5) == ["e5d6", "f2f4", "g1f3"] and al.order(a7) == ["h2h3", "c1e3"]
    b, used, nxt, chosen = al.batch1()
    assert [(s["id"], s["cost"]) for s in b] == [(1005, 5), (1008, 1), (985, 7), (986, 2)] and used == BATCH_CAP == 15, (b, used)
    # the next candidate in walk order is the Cambridge Gambit, 5.f4 g5, one new own move
    assert (nxt["id"], nxt["cost"]) == (988, 1) and used + nxt["cost"] == 16
    assert [s["id"] for s in al.walk() if s["id"] is None] == []
    # batch 1 needs no own-move choice off the main line: every own split on its lines is the main line's
    for s in b[1:]:
        for k, u, i in al.own(s["id"]):
            p = tuple(al.lines[s["id"]]["uci"][:i])
            assert len(al.kids[p]) == 1 or p == tuple(al.lines[al.main]["uci"][:i]), (s["id"], i)
    # the four moves skipped at 4.Nf3 in the default suggestion, 3...b5 (O'Sullivan Gambit) and 2...Ne4 (Mokele Mbembe)
    assert {lid for lid in al.lines if al.clash(lid, chosen)} == {1000, 1001, 1002, 1003, 997, 966}
    assert [(sum(s["cost"] for s in bb), [s["id"] for s in bb]) for bb, _ in al.batches()] == [
        (15, [1005, 1008, 985, 986]), (12, [988, 996, 958, 959, 960]), (14, [962, 969, 970, 971])]
    ck = opening("Caro-Kann Defense")
    assert ck.main == 1193 and ck.me == "b"
    b, used, nxt, chosen = ck.batch1()
    assert [(s["id"], s["cost"]) for s in b] == [(1193, 12), (1191, 2)] and used == 14, (b, used)
    assert nxt["id"] == 1122 and nxt["cost"] == 6
    root2, root3 = ("e2e4", "c7c6"), ("e2e4", "c7c6", "d2d4", "d7d5")
    assert ck.order(root2) == ["d2d4", "c2c4", "g1f3", "d2d3", "b1c3", "f1c4"]
    assert ck.order(root3) == ["b1d2", "e4e5", "f2f3", "f1d3", "g1f3", "e4d5", "b1c3"]
    # 3.Nc3 dxe4 4.Nxe4 is the main line's board after 3.Nd2 dxe4 4.Nxe4: a joining branch of one own move, 3...dxe4
    nc3 = [lid for lid, l in ck.lines.items() if l["uci"][:5] == list(root3) + ["b1c3"]]
    main_board = ck.lines[ck.main]["ks"][7]
    # four lines go through that board; in the other three you leave the main line's answer 3...dxe4 at once
    at_board = {lid for lid in nc3 if ck.lines[lid]["ks"][7] == main_board}
    assert (len(nc3), len(at_board)) == (7, 4) and all(ck.clash(lid, chosen)[0] == 7 for lid in at_board)
    w = ck.walk()
    j = next(k for k, s in enumerate(w) if s["id"] is None)
    assert w[j]["join"] == root3 + ("b1c3", "d5e4", "c3e4") and w[j]["cost"] == 1 and all(not s["kept"] for s in w[j + 1:j + 8])
    assert {s["id"] for s in w[j + 1:j + 8]} == set(nc3)
    bs = [(u, [s["id"] if s["id"] is not None else "join" for s in bb]) for bb, u in ck.batches()]
    assert bs[:2] == [(14, [1193, 1191]), (12, [1122, 1135, 1138])], bs
    return al, ck

# ---------------------------------------------------------------- Batching, Figure 1: batch 1 of the Alekhine Defense

def walk_steps(o, lines):
    """How the walk reaches each line of a batch: the main line, then the opponent move where it leaves the earlier lines."""
    out = []
    for k, lid in enumerate(lines):
        if lid == o.main:
            out.append("the main line")
            continue
        i = o.leaves_from(lid, lines[:k])
        assert not o.own_turn(i)
        side = "White" if i % 2 == 0 else "Black"
        out.append(f"{side}'s move {i // 2 + 1}, {numbered(o.lines[lid]['san'], i, i + 1)}")
    return out


def wrap_moves(text, width):
    """Split a run of moves into lines of at most `width` characters, at spaces."""
    rows = [""]
    for tok in text.split():
        if rows[-1] and len(rows[-1]) + 1 + len(tok) > width:
            rows.append(tok)
        else:
            rows[-1] = (rows[-1] + " " + tok).strip()
    return rows


def tree_nodes(o):
    """The opening's lines as a tree: the shared start, a node at every split and one leaf per line, in walk order."""
    lines = list(o.lines.values())
    n0 = 0
    while all(len(l["uci"]) > n0 and l["uci"][n0] == lines[0]["uci"][n0] for l in lines):
        n0 += 1
    nodes = []

    def add(prefix, parent, depth):
        p = prefix
        while len(o.kids.get(p, [])) == 1 and tuple(p) not in o.ends:
            p = p + (o.kids[p][0],)
        lid = o.ends.get(p, [None])[0]
        nid = f"n{len(nodes)}"
        nodes.append(dict(id=nid, parent=parent, start=0 if parent is None else len(prefix) - 1, end=len(p), prefix=p,
                          depth=depth, leaf=not o.kids.get(p), line=lid, chooser=None if not o.kids.get(p) else ("y" if o.own_turn(len(p)) else "w")))
        for m in o.order(p):
            add(p + (m,), nid, depth + 1)
    add(tuple(lines[0]["uci"][:n0]), None, 0)
    for n in nodes:
        assert not (n["leaf"] and n["line"] is None)
        assert n["leaf"] or len(o.kids[n["prefix"]]) > 1, n
    return nodes


def node_moves(o, n):
    l = o.lines[n["line"]] if n["line"] else next(l for l in o.lines.values() if tuple(l["uci"][:n["end"]]) == n["prefix"])
    return numbered(l["san"], n["start"], n["end"])


def alekhine_explorer():
    o = opening("Alekhine Defense")
    b1, used, nxt, chosen = o.batch1()
    in1 = [s["id"] for s in b1]
    nxt_id, nxt_cost = nxt["id"], nxt["cost"]
    nodes = tree_nodes(o)
    leaves = [n for n in nodes if n["leaf"]]
    assert len(leaves) == len(o.lines) == 25
    byid = {n["id"]: n for n in nodes}
    X0, DX, LX, RH, TOP, W = 215, 118, 1056, 40, 60, 1440
    column = lambda depth: X0 + min(depth, 6) * DX + max(depth - 6, 0) * 44  # the splits below 5.f4 carry no label here
    for k, n in enumerate(leaves):
        n["x"], n["y"] = LX, TOP + k * RH
    for n in reversed(nodes):
        if not n["leaf"]:
            ys = [m["y"] for m in nodes if m["parent"] == n["id"]]
            n["x"], n["y"] = column(n["depth"]), (min(ys) + max(ys)) / 2
    H = TOP + len(leaves) * RH
    step = {lid: k + 1 for k, lid in enumerate(in1)}
    how = dict(zip(in1, walk_steps(o, in1)))
    # initial state: the suggested batch
    inb, grey = set(), set()
    leaf_of = {n["line"]: n["id"] for n in leaves}
    for lid in in1:
        i = leaf_of[lid]
        while i:
            inb.add(i)
            i = byid[i]["parent"]

    def mark(i):
        grey.add(i)
        for m in nodes:
            if m["parent"] == i:
                mark(m["id"])
    for i in list(inb):
        if byid[i]["chooser"] == "y":
            for m in nodes:
                if m["parent"] == i and m["id"] not in inb:
                    mark(m["id"])
    st = {n["id"]: (" is-in" if n["id"] in inb else " is-grey" if n["id"] in grey else " is-out") for n in nodes}
    not_kept = {lid for lid in o.lines if o.clash(lid, chosen)}
    assert {byid[i]["line"] for i in grey if byid[i]["leaf"]} == not_kept
    out = [f'<svg class="lx-graph lx-g2 lx-bx" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="The {len(leaves)} learnable lines of the '
           f'Alekhine Defense as a tree from Black\'s side. Batch 1 is the main line, Modern Variation, Flohr, and three lines that branch '
           f'off it: the Vitolins Attack, the Exchange Voronezh and the Exchange Karpov, {used} new moves of yours. Six lines in which you '
           'play another move, four of them after 4.Nf3, are skipped by the suggestion; the rest of the opening is left for later batches.">']
    for n in nodes:
        if n["parent"]:
            p = byid[n["parent"]]
            tone = "is-white" if p["chooser"] == "w" else "is-you"
            d = (n["x"] - p["x"]) * 0.5
            out.append(f'<path class="lx-e {tone}{st[n["id"]]}" data-node="{n["id"]}" d="M{p["x"]:.0f} {p["y"]:.0f}C{p["x"] + d:.0f} {p["y"]:.0f} '
                       f'{n["x"] - d:.0f} {n["y"]:.0f} {n["x"]:.0f} {n["y"]:.0f}"/>')
    for n in nodes:
        x, y = n["x"], n["y"]
        if n["leaf"]:
            lid = n["line"]
            l = o.lines[lid]
            tag = f'<tspan class="lx-t-pl"> · main line</tspan>' if lid == o.main else ""
            badge = (f'<circle class="lx-bstep" cx="{x + 30}" cy="{y}" r="13"/><text class="lx-bstep-t" x="{x + 30}" y="{y + 6}" '
                     f'text-anchor="middle">{step[lid]}</text>') if lid in step else ""
            out.append(f'<g class="lx-leaf{st[n["id"]]}" data-node="{n["id"]}" data-target="{n["id"]}"><circle class="lx-d is-leaf" cx="{x}" cy="{y}" r="8"/>'
                       f'{badge}<text class="lx-t-name" x="{x + 52}" y="{y + 6}">{html.escape(l["short"])}{tag}</text>'
                       f'<rect class="lx-hit" x="{x - 14}" y="{y - RH / 2:.0f}" width="{W - x + 14}" height="{RH}"/></g>')
        else:
            mv = node_moves(o, n)
            who = "White chooses" if n["chooser"] == "w" else "you choose"
            if n["parent"] is None:
                lab = (f'<text class="lx-t-name" x="{x - 20}" y="{y - 30}" text-anchor="end">Alekhine Defense</text>'
                       f'<text class="lx-t-moves" x="{x - 20}" y="{y - 4}" text-anchor="end">{mv}</text>'
                       f'<text class="lx-t-who is-{n["chooser"]}" x="{x - 20}" y="{y + 22}" text-anchor="end">{who}</text>')
            elif n["id"] not in inb and n["depth"] > 2:
                lab = ""  # a deep split of a later batch: its leaves name it
            else:
                rows = wrap_moves(mv, 12)
                lab = "".join(f'<text class="lx-t-mv" x="{x - 8}" y="{y - 13 - 18 * (len(rows) - k)}" text-anchor="end">{r}</text>'
                              for k, r in enumerate(rows))
                lab += f'<text class="lx-t-who is-{n["chooser"]}" x="{x - 8}" y="{y - 13}" text-anchor="end">{who}</text>'
            out.append(f'<g class="lx-nd{st[n["id"]]}" data-node="{n["id"]}"><circle class="lx-d is-head is-{n["chooser"]}" cx="{x:.0f}" cy="{y:.0f}" r="8"/>{lab}</g>')
    out.append("</svg>")
    names = [o.lines[lid]["short"] for lid in in1]
    suggested = (f"Suggested batch 1: {names[0]} (the main line), then {', '.join(names[1:-1])} and {names[-1]}, "
                 f"{used} new moves of yours.")
    groups = {}
    for n in leaves:
        lid = n["line"]
        if lid in step:
            groups[n["id"]] = {"targets": [leaf_of[i] for i in in1], "label": f"in batch 1, step {step[lid]} of the walk ({how[lid]})"}
        elif lid in not_kept:
            ply, inst = o.clash(lid, chosen)
            groups[n["id"]] = {"targets": [n["id"]], "label": f"not in suggestion: on move {ply // 2 + 1} it plays {numbered(o.lines[lid]['san'], ply, ply + 1)}, "
                                                              f"where batch 1 suggests {ply // 2 + 1}...{inst} (you can still add it with a warning)"}
        elif lid == nxt_id:
            groups[n["id"]] = {"targets": [n["id"]], "label": f"next in the walk, +{nxt_cost}: {used + nxt_cost} of {BATCH_CAP} would go over, "
                                                              "so batch 1 stops before it; batch 2 starts here"}
        else:
            groups[n["id"]] = {"targets": [n["id"]], "label": "a later batch; batch 1 is full"}
    data = {"suggested": [leaf_of[i] for i in in1], "suggestedText": suggested, "groups": groups,
            "nodes": [{"id": n["id"], "parent": n["parent"], "chooser": n["chooser"], "leaf": n["leaf"],
                       "name": o.lines[n["line"]]["short"] if n["leaf"] else node_moves(o, n)} for n in nodes]}
    buttons = "".join(f'<button type="button" class="lx-bx-btn" data-target="{n["id"]}" aria-pressed="false">{html.escape(o.lines[n["line"]]["short"])}</button>'
                      for n in leaves)
    return (f'<div class="lx-bx-fig is-active" data-batch-explorer="{html.escape(json.dumps(data))}">'
            f'<div class="lx-graph-wrap is-wide" role="region" aria-label="Tree of the Alekhine Defense, scrolls sideways on narrow screens" tabindex="0">{"".join(out)}</div>'
            '<div class="lx-bx-ui"><p class="lx-bx-hint">The tree starts with batch 1. Hover over a line, or choose one below, to see where it stands.</p>'
            f'<div class="lx-bx-btns" role="group" aria-label="Line of the Alekhine Defense">{buttons}</div>'
            f'<div class="lx-bx-status" aria-live="polite"><p class="lx-bx-text">{html.escape(suggested)}</p></div></div>'
            + legend([("is-white", "White chooses: prepare for each move"), ("is-you", "you choose: one move suggested"),
                      ("is-offline", "other move of yours (not in suggestion)"), ("is-dim", "a later batch"), ("is-step", "step of the walk in batch 1")]) + "</div>")

# ---------------------------------------------------------------- Batching, Figure 2: counting batch 1

def chips(o, lid, known):
    l, out = o.lines[lid], []
    for i, m in enumerate(l["san"]):
        n = i // 2 + 1
        lab = f"{n}.{m}" if i % 2 == 0 else f"{n}...{m}"
        own = o.own_turn(i)
        seen = (l["ks"][i], l["uci"][i]) in known
        cls = ("is-you" if own else "is-opp") + (" is-shared" if seen else "")
        out.append(f'<span class="lx-mvc {cls}">{html.escape(lab)}</span>')
        known.add((l["ks"][i], l["uci"][i]))
    return "".join(out)


def batch_count():
    o = opening("Alekhine Defense")
    b1, used, _, _ = o.batch1()
    known, rows = set(), []
    for s in b1:
        before = {k for k in known}
        row = chips(o, s["id"], known)
        new = sum(1 for k, u, i in o.own(s["id"]) if (k, u) not in before)
        assert new == s["cost"]
        name = o.lines[s["id"]]["short"] + (" (main line)" if s["id"] == o.main else "")
        rows.append(f'<div class="lx-count-row"><span class="lx-count-name">{html.escape(name)}</span><div class="lx-moves">{row}</div>'
                    f'<b class="lx-count-n">{"" if s["id"] == o.main else "+"}{new}</b></div>')
    return ('<div class="lx-count">' + "".join(rows)
            + f'<div class="lx-count-total"><div class="lx-adj-meter"><i style="width:{100 * used / BATCH_CAP:.0f}%"></i></div>'
            f'<b>{used} of {BATCH_CAP} new moves</b></div></div>'
            + legend([("is-you-c", "your move: counts"), ("is-opp-c", "opponent's move: does not count"),
                      ("is-shared-c", "already counted in a line above")]))

# ---------------------------------------------------------------- Batching, Figure 3: the main-line rule

MAIN_LINE_RULES = [("book", "The book's main line", "Opening references agree on the main line and the catalog has it, at least in part."),
                   ("rival", "The rival masters play most", "References name rival main lines: the rival that master games choose most often."),
                   ("masters", "The line masters play most", "No book main line, none in the catalog, or not looked up yet (29 openings): at each split, the move with the most master games.")]


def main_line_rule():
    summary = json.loads(MAIN_LINES_SUMMARY.read_text(encoding="utf-8"))
    per = summary["counts_per_rule"]
    total = summary["inputs"]["families"]
    with open(MAIN_LINES, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == total == 101 and sum(per.values()) == 101
    assert {k: sum(1 for r in rows if r["rule_used"] == k) for k in per} == per == {"book": 19, "rival": 17, "masters": 65}
    st = summary["counts_per_status"]
    assert (st["AGREE"], st["PARTIAL"], st["NOT_IN_CATALOG"], st["NONE"], st["NOT_RESEARCHED"]) == (17, 2, 11, 25, 29)
    ex = {"book": "Caro-Kann Defense, Alekhine Defense", "rival": "French Defense", "masters": "Bird Opening"}
    for k, names in ex.items():
        for nm in names.split(", "):
            assert next(r for r in rows if r["family_name"] == nm)["rule_used"] == k, nm
    out = ['<ol class="lx-ml">']
    for k, (key, title, when) in enumerate(MAIN_LINE_RULES):
        n = per[key]
        out.append(f'<li><span class="lx-ml-n">{k + 1}</span><div class="lx-ml-t"><b>{title}</b><p>{when}</p><small>For example: {ex[key]}</small></div>'
                   f'<div class="lx-ml-bar" role="img" aria-label="{n} of {total} openings"><i style="width:{100 * n / total:.1f}%"></i></div>'
                   f'<span class="lx-ml-c"><b>{n}</b> of {total}</span></li>')
    out.append("</ol>")
    return "".join(out)

# ---------------------------------------------------------------- Batching, Figure 4: the walk on the Caro-Kann

CARO_BRANCH_NAMES = {  # first move of a branch -> a name its catalog lines carry
    "e4e5": "Advance", "f2f3": "Maróczy", "f1d3": "Mieses Attack", "g1f3": "Ulysses Gambit", "e4d5": "Exchange and Panov",
    "b1c3": "", "c7c6b1c3": "", "c7c6g1f3": "", "c7c6c2c4": "Accelerated Panov", "c7c6d2d3": "Breyer", "c7c6f1c4": "Hillbilly Attack"}


def caro_walk():
    al, o = check_walks()
    batches = o.batches()
    (b1, used), (b2, used2) = batches[0], batches[1]
    root2, root3 = ("e2e4", "c7c6"), ("e2e4", "c7c6", "d2d4", "d7d5")
    m2, m3 = o.order(root2), o.order(root3)
    ml = o.lines[o.main]
    mart = o.lines[b1[1]["id"]]
    batch_of = {}
    for n, (b, _) in enumerate(batches, 1):
        for s in b:
            batch_of[id(s)] = n

    def batch_text(prefix, m):
        ns = sorted({batch_of[id(s)] for b, _ in batches for s in b if tuple(o.path(s)[:len(prefix) + 1]) == prefix + (m,)})
        assert ns
        return f"batch {ns[0]}" if len(ns) == 1 else f"batches {ns[0]}–{ns[-1]}" if ns == list(range(ns[0], ns[-1] + 1)) else "batches " + ", ".join(map(str, ns))

    def san_of(prefix, m):
        l = o.lines[o.first[prefix + (m,)]]
        return numbered(l["san"], len(prefix), len(prefix) + 1)

    def names(prefix, m, key):
        nm = CARO_BRANCH_NAMES[key]
        if nm:
            lines = [l for l in o.lines.values() if tuple(l["uci"][:len(prefix) + 1]) == prefix + (m,)]
            assert all(any(w in l["name"] for l in lines) for w in nm.split(" and ")), nm
        return nm
    join = next(s for b, _ in batches for s in b if s["id"] is None and s["join"][:5] == root3 + ("b1c3",))
    assert join["cost"] == 1 and m3.index("b1c3") == 6
    o_ = ['<svg class="lx-graph lx-walk" viewBox="0 0 1300 850" role="img" aria-label="The default depth-first walk on the Caro-Kann Defense. '
          f'Batch 1 is the main line through 3.Nd2 ({b1[0]["cost"]} new moves) and the Martian Gambit, 5.Ng5 (+{b1[1]["cost"]}), {used} in all. '
          'The walk then goes back to White\'s third move in depth-first catalog order: 3.e5, 3.f3, 3.Bd3, 3.Nf3, 3.exd5, and 3.Nc3, a joining branch: '
          '3.Nc3 dxe4 4.Nxe4 reaches the main line\'s board, so it adds one move of yours, 3...dxe4, and rejoins the main line. '
          'Then it goes back to White\'s second move: 2.c4, 2.Nf3, 2.d3, 2.Nc3 and 2.Bc4.">'
          '<defs><marker id="lx-join-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
          '<path d="M0 0L10 5L0 10z" class="lx-join-head"/></marker></defs>']
    R, N2, N3, N4 = (150, 230), (400, 230), (630, 120), (850, 80)
    edge = lambda a, b, cls: (f'<path class="lx-we {cls}" d="M{a[0]} {a[1]}C{(a[0] + b[0]) / 2:.0f} {a[1]} {(a[0] + b[0]) / 2:.0f} {b[1]} {b[0]} {b[1]}"/>')
    step = iter(range(1, 40))

    def badge(x, y, n, cls):
        return f'<circle class="lx-wb {cls}" cx="{x}" cy="{y}" r="14"/><text class="lx-wb-t {cls}" x="{x}" y="{y + 6}" text-anchor="middle">{n}</text>'
    # batch 1: main line and the Martian Gambit
    ml_leaf, mart_leaf = (1040, 60), (1040, 150)
    o_ += [edge(R, N2, "is-b1"), edge(N2, N3, "is-b1"), edge(N3, N4, "is-b1"), edge(N4, ml_leaf, "is-b1"), edge(N4, mart_leaf, "is-b1")]
    o_.append(f'<rect class="lx-wzone" x="806" y="18" width="486" height="182" rx="12"/>'
              f'<text class="lx-wzone-t" x="1284" y="190" text-anchor="end">batch 1 · {b1[0]["cost"]} + {b1[1]["cost"]} = {used} of {BATCH_CAP} new moves</text>')
    o_.append(f'<circle class="lx-wd is-b1" cx="{ml_leaf[0]}" cy="{ml_leaf[1]}" r="8"/>' + badge(ml_leaf[0] + 30, ml_leaf[1], next(step), "is-b1")
              + f'<text class="lx-wt is-b1" x="{ml_leaf[0] + 54}" y="{ml_leaf[1] - 2}">{numbered(ml["san"], 8, 10)} … {numbered(ml["san"], 23, 24)}</text>'
              f'<text class="lx-ws" x="{ml_leaf[0] + 54}" y="{ml_leaf[1] + 20}">main line, Classical</text>')
    o_.append(f'<circle class="lx-wd is-b1" cx="{mart_leaf[0]}" cy="{mart_leaf[1]}" r="8"/>' + badge(mart_leaf[0] + 30, mart_leaf[1], next(step), "is-b1")
              + f'<text class="lx-wt is-b1" x="{mart_leaf[0] + 54}" y="{mart_leaf[1] - 2}">{numbered(mart["san"], 8, len(mart["san"]))}</text>'
              f'<text class="lx-ws" x="{mart_leaf[0] + 54}" y="{mart_leaf[1] + 20}">Martian Gambit</text>')
    # your other moves on the main line's board after 4.Nxe4, from any move order: not kept
    main_board = ml["ks"][7]
    others = sorted({l["san"][7] for l in o.lines.values() if len(l["san"]) > 7 and l["ks"][7] == main_board} - {ml["san"][7]})
    assert others == ["Nd7", "Nf6", "h6"], others
    o_.append(edge(N3, (850, 250), "is-off") + '<circle class="lx-wd is-off" cx="850" cy="250" r="7"/>'
              f'<text class="lx-ws" x="868" y="256">{", ".join("4..." + s for s in others)}: not in suggestion (batch 1 suggests 4...Bf5)</text>')
    # nodes on the main line
    for x, y in (R, N2, N3, N4):
        o_.append(f'<circle class="lx-wd is-node" cx="{x}" cy="{y}" r="9"/>')
    o_.append(f'<text class="lx-wt" x="{R[0] - 18}" y="{R[1] - 8}" text-anchor="end">Caro-Kann</text>'
              f'<text class="lx-wm" x="{R[0] - 18}" y="{R[1] + 18}" text-anchor="end">1.e4 c6</text>'
              f'<text class="lx-wm" x="{N2[0] - 12}" y="{N2[1] - 16}" text-anchor="end">2.d4 d5</text>'
              f'<text class="lx-wm" x="{N3[0] - 12}" y="{N3[1] - 16}" text-anchor="end">3.Nd2 dxe4 4.Nxe4</text>'
              f'<text class="lx-wm" x="{N4[0] - 12}" y="{N4[1] - 16}" text-anchor="end">4...Bf5</text>')
    # White's third moves after the main line's 3.Nd2, in basic depth-first catalog order
    ys = [335, 375, 415, 455, 495, 550]
    assert m3[0] == ml["uci"][4] and len(m3[1:]) == len(ys)
    for m, y in zip(m3[1:], ys):
        n = next(step)
        label = san_of(root3, m)
        if m == "b1c3":
            o_.append(edge(N2, (630, y), "is-join") + f'<circle class="lx-wd is-join" cx="630" cy="{y}" r="7"/>' + badge(660, y, n, "is-later")
                      + f'<path class="lx-wjoin" d="M622 {y - 4}C560 {y - 30} 560 150 618 128" marker-end="url(#lx-join-arrow)"/>'
                      f'<text class="lx-wt is-later" x="686" y="{y - 2}">{label} dxe4 4.Nxe4 · joining branch, +{join["cost"]} · {batch_text(root3, m)}</text>'
                      f'<text class="lx-ws" x="686" y="{y + 20}">rejoins the main line\'s board after 4.Nxe4: you learn only 3...dxe4</text>')
        else:
            nm = names(root3, m, m)
            o_.append(edge(N2, (630, y), "is-later") + f'<circle class="lx-wd is-later" cx="630" cy="{y}" r="7"/>' + badge(660, y, n, "is-later")
                      + f'<text class="lx-wt is-later" x="686" y="{y + 6}">{label}{" · " + nm if nm else ""}'
                      f'<tspan class="lx-ws"> · {batch_text(root3, m)}</tspan></text>')
    o_.append('<text class="lx-wpill is-w" x="646" y="303">White\'s move 3 · depth-first order</text>')
    # White's second moves, in basic depth-first catalog order
    ys2 = [670, 710, 750, 790, 830]
    assert m2[0] == "d2d4" and len(m2[1:]) == len(ys2)
    for m, y in zip(m2[1:], ys2):
        n = next(step)
        o_.append(edge(R, (400, y), "is-later") + f'<circle class="lx-wd is-later" cx="400" cy="{y}" r="7"/>' + badge(430, y, n, "is-later"))
        nm = names(root2, m, "c7c6" + m)
        o_.append(f'<text class="lx-wt is-later" x="456" y="{y + 6}">{san_of(root2, m)}{" · " + nm if nm else ""}'
                  f'<tspan class="lx-ws"> · {batch_text(root2, m)}</tspan></text>')
    o_.append('<text class="lx-wpill is-w" x="416" y="638">White\'s move 2 · depth-first order</text>')
    o_.append("</svg>")
    return ('<div class="lx-graph-wrap is-wide" role="region" aria-label="The walk on the Caro-Kann Defense, scrolls sideways on narrow screens" tabindex="0">'
            + "".join(o_) + "</div>"
            + legend([("is-wb1", "batch 1"), ("is-wlater", "later batches, numbered in walk order"), ("is-wjoin", "joining branch: rejoins a known board"),
                      ("is-offline", "not in suggestion")]))

# ---------------------------------------------------------------- Batching, Figure 5: the batch on the tree (design)

MOCK_TAG = '<span class="lx-mock-tag">Mockup · sample content</span>'


def batch_adjust():
    """Figure 4 of Your repertoire: customizing the computed batch 2 of the Alekhine Defense, with 'Show on tree' beside it."""
    o = opening("Alekhine Defense")
    (b1, used1), (b2, used2), (b3, _) = o.batches()
    assert [s["id"] for s in b1] == [1005, 1008, 985, 986] and [s["id"] for s in b2] == [988, 996, 958, 959, 960]
    known = [s["id"] for s in b1]
    items = []
    for s in b2 + b3[:1]:
        l, i = o.lines[s["id"]], o.leaves_from(s["id"], known)
        assert not o.own_turn(i)
        known.append(s["id"])
        move = numbered(l["san"], i, i + 1)
        if s is b3[0]:
            assert used2 + s["cost"] > BATCH_CAP
            items.append(f'<li class="is-over"><span class="lx-tick">+</span><span>Add {html.escape(l["short"])}</span>'
                         f'<small>next in walk: {move} · {used2 + s["cost"]} of {BATCH_CAP} new moves (warning)</small></li>')
        else:
            items.append(f'<li><span class="lx-tick">✓</span><span>{html.escape(l["short"])}</span>'
                         f'<small>White\'s move {i // 2 + 1}: {move} · +{s["cost"]} new</small></li>')
    # the swap: other catalog replies at the board where the Cambridge Gambit plays 5...g5
    camb = o.lines[988]
    assert camb["san"][9] == "g5" and {"d6e5", "g7g6"} <= set(o.kids[tuple(camb["uci"][:9])])
    items.insert(len(b2), '<li class="is-swap"><span class="lx-tick">⇄</span><span>Your move 5: <code>5...g5</code></span>'
                          '<small>swap for <code>5...dxe5</code> or <code>5...g6</code></small></li>')
    left = (
        f'<div class="lx-mock"><div class="lx-mock-bar">{MOCK_TAG}<b>Alekhine Defense · batch 2</b></div>'
        '<div class="lx-mock-body lx-adj"><div class="lx-adj-panel"><p class="lx-adj-h">Suggested batch 2</p>'
        f'<ul class="lx-adj-list">{"".join(items)}</ul><div class="lx-adj-meter"><i style="width:{100 * used2 / BATCH_CAP:.0f}%"></i></div>'
        f'<p class="lx-adj-count">{used2} of {BATCH_CAP} new moves</p>'
        '<div class="lx-adj-btns"><span class="lx-btn is-primary">Start studying</span>'
        '<span class="lx-btn is-tree-on">Show on tree →</span>'
        '<span class="lx-btn">Reset</span></div></div></div></div>'
    )
    # the tree: start, 3.d4 d6 with its 4.Nf3 and 4.c4, the 3.c4 of the two Hunt lines, and the leaves in walk order
    root, d4, nf3, c4, hunt = (88, 250), (176, 150), (268, 74), (268, 182), (268, 322)
    parent = {1005: nf3, 1008: nf3, 985: c4, 986: c4, 988: c4, 996: c4, 958: hunt, 959: hunt, 960: root}
    inner = {nf3: ("4.Nf3", 6, "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 g1f3"), c4: ("4.c4", 6, "e2e4 g8f6 e4e5 f6d5 d2d4 d7d6 c2c4"),
             hunt: ("3.c4", 4, "e2e4 g8f6 e4e5 f6d5 c2c4")}
    for lid, p in parent.items():
        assert p == root or " ".join(o.lines[lid]["uci"]).startswith(inner[p][2]), lid
    cost = {s["id"]: s["cost"] for s in b1 + b2}
    order = known[:-1]
    ys = [44, 90, 138, 180, 222, 262, 302, 342, 382]
    later_y = 422
    assert len(order) == len(ys) and [o.lines[s["id"]]["san"][2] for s in b3] == ["Bc4"] + ["Nc3"] * 3

    def edge(a, b, cls):
        m = (a[0] + b[0]) // 2
        return f'<path class="lx-at-e {cls}" d="M{a[0]} {a[1]} C{m} {a[1]} {m} {b[1]} {b[0]} {b[1]}"/>'
    first = {s["id"] for s in b1}
    edges, dots = [], []
    for lid, y in zip(order, ys):
        cls = "is-rep" if lid in first else "is-sug"
        edges.append(edge(parent[lid], (356, y), cls))
        tag = "learned" if lid in first else f"+{cost[lid]}"
        dots.append(f'<circle class="lx-at-d {cls}" cx="356" cy="{y}" r="7"/><text class="lx-at-l {cls}" x="370" y="{y + 5}">'
                    f'{html.escape(o.lines[lid]["short"].replace("Alekhine Gambit", "Alekhine G.").replace("Cambridge Gambit", "Cambridge G.").replace(" Attack", ""))}'
                    f' <tspan class="lx-at-tag{"" if lid in first else " is-sug"}">{tag}</tspan></text>')
    trunk = [edge(root, d4, "is-rep"), edge(d4, nf3, "is-rep"), edge(d4, c4, "is-rep"), edge(root, hunt, "is-sug")]
    nodes = [f'<circle class="lx-at-d is-rep" cx="{root[0]}" cy="{root[1]}" r="7"/>'
             f'<text class="lx-at-t" x="76" y="{root[1] - 4}" text-anchor="end">Alekhine</text>'
             f'<text class="lx-at-m" x="76" y="{root[1] + 14}" text-anchor="end">1.e4 Nf6</text>',
             f'<circle class="lx-at-d is-rep" cx="{d4[0]}" cy="{d4[1]}" r="6"/><text class="lx-at-m" x="166" y="{d4[1] - 10}" text-anchor="end">3.d4 d6</text>']
    nodes += [f'<circle class="lx-at-d {"is-sug" if n == hunt else "is-rep"}" cx="{n[0]}" cy="{n[1]}" r="6"/>'
              f'<text class="lx-at-m" x="{268 if n == hunt else 258}" y="{n[1] + (24 if n == c4 else -12)}" text-anchor="{"middle" if n == hunt else "end"}">{inner[n][0]}</text>' for n in (nf3, c4, hunt)]
    names = lambda ids: ", ".join(o.lines[i]["short"].replace(",", "") for i in ids)
    tree_svg = (
        '<svg class="lx-svg lx-adj-tree" viewBox="0 0 600 446" role="img" '
        f'aria-label="Alekhine Defense tree: the learned lines of batch 1 in purple ({names(order[:len(b1)])}) '
        f'beside the {used2} new moves of the suggested batch 2 in teal ({names(order[len(b1):])}); '
        'the four lines after 2.Bc4 and 2.Nc3 come in a later batch, in grey.">'
        + "".join(trunk + edges) + edge(root, (356, later_y), "is-lat") + "".join(nodes + dots)
        + f'<circle class="lx-at-d is-lat" cx="356" cy="{later_y}" r="5"/><text class="lx-at-l is-lat" x="370" y="{later_y + 5}">2.Bc4, 2.Nc3 · {len(b3)} lines, batch 3</text></svg>'
    )
    right = (
        f'<div class="lx-mock"><div class="lx-mock-bar">{MOCK_TAG}<b>Alekhine Defense · on the tree</b></div>'
        f'<div class="lx-mock-body"><p class="lx-adj-h">Suggested batch 2 beside learned lines</p>{tree_svg}'
        '<div class="lx-legend" aria-hidden="true">'
        '<span><i class="lx-key is-rep-l"></i>learned (batch 1)</span>'
        '<span><i class="lx-key is-b1"></i>suggested (batch 2)</span>'
        '</div></div></div>'
    )
    return f'<div class="lx-adj-pair">{left}{right}</div>'

# ---------------------------------------------------------------- How popularity is measured: the example counts

POP_RECORD = TOPICS / "learning-popularity/learning-popularity.md"


def pop_record_shares():
    """The example table of the popularity record, section 6: games and shares per position."""
    text = POP_RECORD.read_text(encoding="utf-8")
    rows = {}
    for pos, games, shares in re.findall(r"^\| After `([^`]+)` \| ([\d,]+) \| (.+) \|$", text, re.M):
        rows[pos] = (int(games.replace(",", "")), [(m, float(p)) for m, p in re.findall(r"`([^`]+)` ([\d.]+)%", shares)])
    return rows


# 365chess opening explorer: games after 1.e4 c6 (147,559) and after 2.d4 d5 (113,391), as in the popularity record, section 6.
GAMES_C6, GAMES_D5 = 147559, 113391
MOVE2 = [("2.d4", 116829), ("2.Nc3", 11413), ("2.Nf3", 7037), ("2.c4", 6018)]
MOVE3 = [("3.e5", 33884), ("3.Nc3", 33255), ("3.exd5", 30044), ("3.Nd2", 14267)]


def pop_example():
    rows = pop_record_shares()
    assert list(rows) == ["1.e4 c6", "2.d4 d5"]
    for (pos, total, moves) in [("1.e4 c6", GAMES_C6, MOVE2), ("2.d4 d5", GAMES_D5, MOVE3)]:
        assert rows[pos][0] == total
        assert [(m, round(100 * n / total, 1)) for m, n in moves] == rows[pos][1], pos
    return rows


def _share_board(moves, weighted_arrows, label):
    """Big board (Black's view) with variable-girth arrows and a % pill beside each arrow."""
    import math
    S = bf.S
    def xy(sq):
        f, r = "abcdefgh".index(sq[0]), int(sq[1])
        return ((7 - f) * S, (r - 1) * S)
    def center(sq):
        x, y = xy(sq)
        return x + S / 2, y + S / 2

    dark = "".join(f"M{c * S} {r * S}h{S}v{S}h-{S}z" for r in range(8) for c in range(8) if (r + c) % 2)
    last = moves[-1]
    marks = "".join(f'<rect x="{xy(s)[0]}" y="{xy(s)[1]}" width="{S}" height="{S}"/>' for s in (last[:2], last[2:4]))
    pieces = "".join(f'<image href="{bf.PIECE_HREF}{p}.svg" x="{xy(s)[0] + 2}" y="{xy(s)[1] + 2}" width="46" height="46"/>'
                     for s, p in sorted(bf.position(moves).items()))
    ar_svg, lab_svg = [], []
    for a, b, pct, (lx, ly) in weighted_arrows:
        x1, y1 = center(a)
        x2, y2 = center(b)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        # Proportional girth: 4% -> ~4.5px, 30% -> ~11px, 79% -> ~19px
        sw = round(3.6 + 15.5 * (pct / 80.0), 1)
        head_l = round(max(13.0, sw * 1.45), 1)
        head_w = round(max(11.0, sw * 1.25), 1)
        sx, sy = x1 + ux * 16, y1 + uy * 16
        ex, ey = x2 - ux * head_l, y2 - uy * head_l
        # Perpendicular unit vector
        px, py = -uy, ux
        h1x, h1y = ex + px * (head_w / 2), ey + py * (head_w / 2)
        h2x, h2y = ex - px * (head_w / 2), ey - py * (head_w / 2)
        cls = "is-hi" if pct >= 25.0 else "is-lo"
        ar_svg.append(
            f'<g class="lx-sa {cls}">'
            f'<line class="lx-sa-s" x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke-width="{sw}"/>'
            f'<polygon class="lx-sa-h" points="{x2:.1f},{y2:.1f} {h1x:.1f},{h1y:.1f} {h2x:.1f},{h2y:.1f}"/></g>'
        )
        txt = f"{pct:.1f}%"
        pw = 54 if len(txt) >= 5 else 46
        lab_svg.append(
            f'<g class="lx-sp {cls}">'
            f'<rect x="{lx - pw / 2:.1f}" y="{ly - 12:.1f}" width="{pw}" height="24" rx="6"/>'
            f'<text x="{lx:.1f}" y="{ly + 5:.1f}" text-anchor="middle">{txt}</text></g>'
        )
    return (
        f'<svg class="lr-board lx-board lx-sh-big" viewBox="0 0 400 400" role="img" aria-label="{html.escape(label)}">'
        f'<rect width="400" height="400" fill="{bf.LIGHT}"/><path fill="{bf.DARK}" d="{dark}"/>'
        f'<g fill="#d8c66a" fill-opacity=".55">{marks}</g>{pieces}'
        + "".join(ar_svg) + "".join(lab_svg) + "</svg>"
    )


def pop_shares():
    rows = pop_example()
    g1, m1 = rows["1.e4 c6"]
    g2, m2 = rows["2.d4 d5"]
    d1, d2 = dict(m1), dict(m2)
    rest1 = round(100.0 - sum(d1.values()), 1)
    rest2 = round(100.0 - sum(d2.values()), 1)
    b1 = _share_board(
        ["e2e4", "c7c6"],
        [("d2", "d4", d1["2.d4"], (175, 128)),
         ("b1", "c3", d1["2.Nc3"], (340, 74)),
         ("g1", "f3", d1["2.Nf3"], (62, 86)),
         ("c2", "c4", d1["2.c4"], (275, 206))],
        f"Black's view after 1.e4 c6 ({g1:,} games), White to move: 2.d4 ({d1['2.d4']}%), 2.Nc3 ({d1['2.Nc3']}%), 2.Nf3 ({d1['2.Nf3']}%) and 2.c4 ({d1['2.c4']}%), arrow thickness proportional to share.",
    )
    b2 = _share_board(
        ["e2e4", "c7c6", "d2d4", "d7d5"],
        [("e4", "e5", d2["3.e5"], (122, 204)),
         ("b1", "c3", d2["3.Nc3"], (340, 76)),
         ("e4", "d5", d2["3.exd5"], (260, 224)),
         ("b1", "d2", d2["3.Nd2"], (242, 42))],
        f"Black's view after 2.d4 d5 ({g2:,} games), White to move: 3.e5 ({d2['3.e5']}%), 3.Nc3 ({d2['3.Nc3']}%), 3.exd5 ({d2['3.exd5']}%) and 3.Nd2 ({d2['3.Nd2']}%), arrow thickness proportional to share.",
    )
    return (
        '<div class="bs-grid g2 lx-boards2 lx-sh-boards">'
        f'<div><span class="lx-tag is-white">After 1.e4 c6 · {g1:,} games</span>{b1}'
        f'<p class="lx-sh-note"><strong>One move dominates:</strong> <code>2.d4</code> takes {d1["2.d4"]}% of games; {rest1}% go to rarer moves not shown.</p></div>'
        f'<div><span class="lx-tag is-white">After 2.d4 d5 · {g2:,} games</span>{b2}'
        f'<p class="lx-sh-note"><strong>Three-way split:</strong> <code>3.e5</code>, <code>3.Nc3</code> and <code>3.exd5</code> are nearly tied (~27–30% each), with <code>3.Nd2</code> at {d2["3.Nd2"]}% ({rest2}% rarer moves).</p></div>'
        '</div>'
    )


def reach_table():
    rows = pop_example()
    d4 = dict(rows["1.e4 c6"][1])["2.d4"] / 100
    reach = [(m, round(100 * d4 * p / 100, 1)) for m, p in rows["2.d4 d5"][1]] + [(m, p) for m, p in rows["1.e4 c6"][1] if m != "2.d4"]
    assert reach == [("3.e5", 23.7), ("3.Nc3", 23.2), ("3.exd5", 21.0), ("3.Nd2", 10.0), ("2.Nc3", 7.7), ("2.Nf3", 4.8), ("2.c4", 4.1)], reach
    return d4, reach


def pop_reach():
    rows = pop_example()
    d4, reach = reach_table()
    r = dict(reach)
    m3 = dict(rows["2.d4 d5"][1])
    e5 = m3["3.e5"]
    # Funnel SVG: 100% -> 2.d4 (79.2%) -> 2...d5 (your move, 100%) -> move-3 branches, vs 2.Nc3 (7.7%) on move 2
    # Vertical scale: 100% = 220px (y=46..266)
    def band(x1, y1a, y1b, x2, y2a, y2b, cls):
        mx = (x1 + x2) / 2
        return f'<path class="lx-fn-rib {cls}" d="M{x1} {y1a}C{mx} {y1a} {mx} {y2a} {x2} {y2a}V{y2b}C{mx} {y2b} {mx} {y1b} {x1} {y1b}Z"/>'

    # Column geometry
    # Col 1 (100%): x=20..140, y=50..270 (h=220)
    # Col 2 (2.d4 = 79.2%): x=220..340, y=50..224 (h=174)
    # Col 3 (2...d5 = your move, 100% kept): x=430..550, y=50..224 (h=174)
    # Col 4 (move-3 outcomes): x=650..980, stacked at y=50..224; and 2.Nc3 (move 2, 7.7%) below at y=254..280
    outcomes = [
        ("3.e5", "Advance", m3["3.e5"], r["3.e5"], 50, 96, "is-hi"),
        ("3.Nc3", "Classical", m3["3.Nc3"], r["3.Nc3"], 102, 147, "is-m3"),
        ("3.exd5", "Exchange", m3["3.exd5"], r["3.exd5"], 153, 194, "is-m3"),
        ("3.Nd2", "main line", m3["3.Nd2"], r["3.Nd2"], 200, 224, "is-m3"),
    ]
    svg = [
        '<div class="lx-graph-wrap is-wide" role="region" aria-label="Game funnel showing how shares multiply into reach, scrolls sideways on narrow screens" tabindex="0">',
        '<svg class="lx-chart lx-fn" viewBox="0 0 1000 326" role="img" aria-label="Game funnel for the Caro-Kann Defense. Out of 100% of games after 1.e4 c6, White plays 2.d4 in 79.2%. Your own move 2...d5 keeps 100% of that band. White then splits at move 3 into 3.e5 (29.9%, reach 23.7%), 3.Nc3 (29.3%, reach 23.2%), 3.exd5 (26.5%, reach 21.0%) and 3.Nd2 (12.6%, reach 10.0%). Below, White\'s move-2 reply 2.Nc3 has reach 7.7%, smaller than all four move-3 lines.">',
        # Column headers
        '<text class="lx-fn-ch" x="80" y="28" text-anchor="middle">START</text>',
        '<text class="lx-fn-ch is-w" x="280" y="28" text-anchor="middle">WHITE\'S MOVE 2</text>',
        '<text class="lx-fn-ch is-y" x="490" y="28" text-anchor="middle">YOUR MOVE (100%)</text>',
        '<text class="lx-fn-ch is-w" x="815" y="28" text-anchor="middle">REACH IN YOUR GAMES</text>',
        # Ribbons
        band(140, 50, 224, 220, 50, 224, "is-w"),
        band(340, 50, 224, 430, 50, 224, "is-y"),
        band(140, 232, 250, 650, 258, 282, "is-m2"),
    ]
    # Ribbons from Col 3 (y=50..224) to each move-3 outcome
    src_y = 50.0
    for move, name, share, rch, ya, yb, cls in outcomes:
        sh = 174.0 * (share / 100.0)
        svg.append(band(550, round(src_y, 1), round(src_y + sh, 1), 650, ya, yb, cls))
        src_y += sh
    # Column 1 box
    svg.append('<rect class="lx-fn-box is-start" x="20" y="50" width="120" height="220" rx="10"/>')
    svg.append('<text class="lx-fn-big" x="80" y="150" text-anchor="middle">100%</text>')
    svg.append('<text class="lx-fn-sub" x="80" y="174" text-anchor="middle">1.e4 c6</text>')
    # Column 2 box (2.d4)
    svg.append('<rect class="lx-fn-box is-w" x="220" y="50" width="120" height="174" rx="10"/>')
    svg.append('<text class="lx-fn-big is-w" x="280" y="128" text-anchor="middle">79.2%</text>')
    svg.append('<text class="lx-fn-sub" x="280" y="152" text-anchor="middle">2.d4</text>')
    # Column 3 box (your move 2...d5)
    svg.append('<rect class="lx-fn-box is-y" x="430" y="50" width="120" height="174" rx="10"/>')
    svg.append('<text class="lx-fn-big is-y" x="490" y="124" text-anchor="middle">× 100%</text>')
    svg.append('<text class="lx-fn-sub" x="490" y="148" text-anchor="middle">2...d5</text>')
    svg.append('<text class="lx-fn-tiny" x="490" y="168" text-anchor="middle">you always play it</text>')
    # Column 4 outcome bars
    for move, name, share, rch, ya, yb, cls in outcomes:
        h = yb - ya
        ym = ya + h / 2 + 5
        bw = round(330 * (rch / 25.0), 1)
        svg.append(f'<rect class="lx-fn-bar {cls}" x="650" y="{ya}" width="{bw}" height="{h}" rx="6"/>')
        svg.append(f'<text class="lx-fn-ol" x="662" y="{ym}">{move} <tspan class="lx-fn-on">{name}</tspan></text>')
        svg.append(f'<text class="lx-fn-ov {cls}" x="{650 + bw + 10}" y="{ym}">{rch}%</text>')
    # Move 2 comparison bar (2.Nc3)
    bw2 = round(330 * (r["2.Nc3"] / 25.0), 1)
    svg.append(f'<rect class="lx-fn-bar is-m2" x="650" y="258" width="{bw2}" height="24" rx="6"/>')
    svg.append('<text class="lx-fn-ol" x="662" y="275">2.Nc3</text>')
    svg.append(f'<text class="lx-fn-ov is-m2" x="{650 + bw2 + 10}" y="275">{r["2.Nc3"]}% <tspan class="lx-fn-on">· move 2, yet rarer than move 3</tspan></text>')
    svg.append('</svg></div>')
    calc = (
        '<div class="lx-calc">'
        f'<div><span>White plays <code>2.d4</code></span><b>{100 * d4:.1f}%</b></div>'
        '<div><span>× you play <code>2...d5</code> (your choice)</span><b>100%</b></div>'
        f'<div><span>× then White plays <code>3.e5</code></span><b>{e5}%</b></div>'
        f'<div class="is-total"><span>= games in which you meet the Advance Variation</span><b>{r["3.e5"]}%</b></div></div>'
    )
    return "".join(svg) + calc


POP_THRESHOLD = 5.0


def pop_order():
    """The popularity option on the Caro-Kann example: main line first, then the main branch by reach while at least 5%, then the rest."""
    o = opening("Caro-Kann Defense")
    _, reach = reach_table()
    r = dict(reach)
    main_move = numbered(o.lines[o.main]["san"], 4, 5)
    assert main_move == "3.Nd2"
    branch = sorted([(m, p) for m, p in reach if m.startswith("3.") and m != main_move], key=lambda t: -t[1])
    rest = sorted([(m, p) for m, p in reach if m.startswith("2.")], key=lambda t: -t[1])
    assert all(p >= POP_THRESHOLD for m, p in branch)
    order = [(main_move, r[main_move], "main")] + [(m, p, "branch") for m, p in branch] + [(m, p, "rest") for m, p in rest]
    names = {"3.Nd2": "the main line", "3.e5": "Advance", "3.Nc3": "joining branch: +1, 3...dxe4, then the main line's board",
             "3.exd5": "Exchange", "2.Nc3": "", "2.Nf3": "", "2.c4": "Accelerated Panov"}
    W, L, top, rh, gap = 1200, 270, 84, 46, 44
    scale = 520 / 25
    H = top + len(order) * rh + 3 * gap - 30
    s = [f'<svg class="lx-graph lx-pop" viewBox="0 0 {W} {H}" role="img" aria-label="The Caro-Kann lines in the order of the popularity option: '
         'first the main line through 3.Nd2, 10% of games; then inside the main branch after 2.d4, by reach: 3.e5 23.7%, 3.Nc3 23.2%, 3.exd5 21.0%; '
         'then the rest of the opening by reach: 2.Nc3 7.7%, 2.Nf3 4.8%, 2.c4 4.1%. A line at 5% marks the threshold.">']
    groups = [("main", "batch 1: the main line"), ("branch", "main branch, by reach"), ("rest", "then the whole opening, by reach")]
    y = top
    for g, title in groups:
        items = [t for t in order if t[2] == g]
        s.append(f'<rect class="lx-pop-zone is-{g}" x="8" y="{y - 30}" width="{W - 16}" height="{len(items) * rh + 8}" rx="10"/>'
                 f'<text class="lx-pop-g" x="22" y="{y - 10}">{title}</text>')
        for k, (m, p, _) in enumerate(items):
            yy = y + k * rh + 14
            cls = ""
            s.append(f'<text class="lx-pop-m" x="{L - 14}" y="{yy + 6}" text-anchor="end">{m}</text>'
                     f'<rect class="lx-pop-bar is-{g}{cls}" x="{L}" y="{yy - 11}" width="{p * scale:.1f}" height="22" rx="4"/>'
                     f'<text class="lx-pop-v" x="{L + p * scale + 10:.1f}" y="{yy + 6}">{p}%'
                     + (f'<tspan class="lx-pop-n"> · {names[m]}</tspan>' if names[m] else "") + '</text>')
        y += len(items) * rh + gap
    tx = L + POP_THRESHOLD * scale
    s.append(f'<line class="lx-pop-th" x1="{tx}" x2="{tx}" y1="{top - 52}" y2="{H - 4}"/>'
             f'<text class="lx-pop-tht" x="{tx}" y="{top - 60}" text-anchor="middle">{POP_THRESHOLD:.0f}% threshold</text>')
    s.append("</svg>")
    return '<div class="lx-graph-wrap is-wide" role="region" aria-label="Reach of each Caro-Kann branch, scrolls sideways on narrow screens" tabindex="0">' + "".join(s) + "</div>"

# ---------------------------------------------------------------- Batching, Figures 2 and 3: one Caro-Kann tree, two orders

# The rows of the tree, top to bottom: (moves after 1.e4 c6 that lead to the branch, label, name). The main line comes first, then
# White's other third moves and second moves in catalog order; the branch that batch 1 splits is drawn one level deeper.
CARO_ROWS = [
    ("d2d4 d7d5 b1d2 d5e4 d2e4 c8f5 e4g3", "5.Ng3 Bg6", "main line"),
    ("d2d4 d7d5 b1d2 d5e4 d2e4 c8f5 e4g5", "5.Ng5 Bg6", "Martian"),
    ("d2d4 d7d5 e4e5", "3.e5 c5", "Botvinnik-Carls"),
    ("d2d4 d7d5 f2f3", "3.f3 dxe4", "Maróczy"),
    ("d2d4 d7d5 f1d3", "3.Bd3 Nf6", "Mieses"),
    ("d2d4 d7d5 g1f3", "3.Nf3 dxe4", "Ulysses Gambit"),
    ("d2d4 d7d5 e4d5", "3.exd5 cxd5", "Exchange"),
    ("d2d4 d7d5 b1c3", "3.Nc3 dxe4 4.Nxe4", "joins the main line"),
    ("c2c4", "2.c4 e5", "Accelerated Panov"),
    ("g1f3", "2.Nf3 d5", ""),
    ("d2d3", "2.d3 d5", "Breyer"),
    ("b1c3", "2.Nc3 d5", ""),
    ("f1c4", "2.Bc4 d5", "Hillbilly"),
]


def caro_tree(label, style, legend_items):
    """The tree of CARO_ROWS; style(row index) gives (colour class, badge text, share text, share is low)."""
    o = opening("Caro-Kann Defense")
    paths = [("e2e4", "c7c6") + tuple(p.split()) for p, _, _ in CARO_ROWS]
    for b, _ in o.batches():  # every line and joining branch the walk keeps is on exactly one row
        for c in b:
            assert sum(tuple(o.path(c)[:len(p)]) == p for p in paths) == 1, c
    for p, (_, lab, name) in zip(paths, CARO_ROWS):  # each row's label and name are the catalog's
        on = [l for l in o.lines.values() if tuple(l["uci"][:len(p)]) == p]
        plies = len(lab.split())
        assert any(numbered(l["san"], len(p) - 1, len(p) - 1 + plies) == lab for l in on), lab
        assert name in ("", "main line", "joins the main line") or any(name in l["name"] for l in on), name
    assert tuple(o.lines[o.main]["uci"][:len(paths[0])]) == paths[0]
    ys = [62 + 58 * k + (40 if k >= 8 else 0) for k in range(len(CARO_ROWS))]
    root, d4, nd2 = (170, 490), (370, 300), (640, 91)
    ends = [(840, y) if k < 2 else (640, y) if k < 8 else (370, y) for k, y in enumerate(ys)]
    src = [nd2, nd2] + [d4] * 6 + [root] * 5
    looks = [style(k) for k in range(len(ys))]
    H = ys[-1] + 40

    def edge(a, b, cls):
        m = (a[0] + b[0]) // 2
        return f'<path class="lx-e {cls}" d="M{a[0]} {a[1]}C{m} {a[1]} {m} {b[1]} {b[0]} {b[1]}"/>'
    s = [f'<svg class="lx-graph lx-ex" viewBox="0 0 1260 {H}" role="img" aria-label="{label}">'
         f'<rect class="lx-zone" x="386" y="24" width="862" height="{ys[7] + 50 - 24}" rx="14"/>'
         f'<text class="lx-zone-t" x="1236" y="{ys[7] + 40}" text-anchor="end">main branch after 2.d4</text>',
         edge(root, d4, "is-b1"), edge(d4, nd2, "is-b1")]
    s += [edge(a, b, look[0]) for a, b, look in zip(src, ends, looks)]
    head = lambda p, cls: f'<circle class="lx-d {cls} is-head" cx="{p[0]}" cy="{p[1]}" r="10"/>'
    s.append(head(root, "is-b1") + f'<text class="lx-t-name" x="148" y="{root[1] - 6}" text-anchor="end">Caro-Kann</text>'
             f'<text class="lx-t-moves" x="148" y="{root[1] + 20}" text-anchor="end">1.e4 c6</text>'
             + head(d4, "is-b1") + f'<text class="lx-t-moves is-strong" x="354" y="{d4[1] - 18}" text-anchor="end">2.d4 d5</text>'
             + head(nd2, "is-b1") + f'<text class="lx-t-moves is-strong" x="624" y="{nd2[1] - 34}" text-anchor="end">3.Nd2 dxe4</text>'
             f'<text class="lx-t-moves is-strong" x="624" y="{nd2[1] - 10}" text-anchor="end">4.Nxe4 Bf5</text>')
    for (x, y), (_, lab, name), (cls, badge, share, low) in zip(ends, CARO_ROWS, looks):
        s.append(f'<circle class="lx-d {cls}" cx="{x}" cy="{y}" r="10"/><text class="lx-t-moves is-strong" x="{x + 22}" y="{y + 7}">{lab}'
                 + (f' <tspan class="lx-t-pl">{name}</tspan>' if name else "") + "</text>"
                 + (f'<text class="lx-pct {cls}{" is-low" if low else ""}" x="1190" y="{y + 8}" text-anchor="end">{share}</text>' if share else "")
                 + (f'<circle class="lx-bn {cls}" cx="1226" cy="{y}" r="15"/><text class="lx-bn-t" x="1226" y="{y + 6}" text-anchor="middle">{badge}</text>' if badge else ""))
    s.append("</svg>")
    return ('<div class="lx-graph-wrap is-wide" role="region" aria-label="Tree of the Caro-Kann Defense, scrolls sideways on narrow screens" tabindex="0">'
            + "".join(s) + '</div><div class="lx-legend" aria-hidden="true">'
            + "".join(f'<span><i class="lx-key {k}"></i>{t}</span>' for k, t in legend_items) + "</div>")


def walk_tree():
    """Batching, Figure 2: the tree coloured by the batch in which the default walk first reaches each branch."""
    o = opening("Caro-Kann Defense")
    first = []
    for p, _, _ in CARO_ROWS:
        q = ("e2e4", "c7c6") + tuple(p.split())
        first.append(next(n for n, (b, _) in enumerate(o.batches(), 1) for s in b if tuple(o.path(s)[:len(q)]) == q))
    assert first == [1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 6, 6, 7], first  # the page's caption and steps
    return caro_tree(
        "The Caro-Kann as a tree, numbered by the batch in which the default depth-first walk reaches each branch. Batch 1: the main line, "
        "3.Nd2 dxe4 4.Nxe4 Bf5 5.Ng3, and 5.Ng5. Batch 2: 3.e5, 3.f3 and 3.Bd3. Batch 3: 3.Nf3 and 3.exd5. "
        "Batch 4: 3.Nc3 and 2.c4. Batch 5: 2.Nf3. Batch 6: 2.d3 and 2.Nc3. Batch 7: 2.Bc4.",
        lambda k: (f"is-b{min(first[k], 4)}", str(first[k]), "", False),
        [("is-b1", "batch 1"), ("is-b2", "batch 2"), ("is-b3", "batch 3"), ("is-b4", "batches 4 to 7")])


def pop_tree():
    """Batching, Figure 3: the same tree in the order of the popularity option, by the reach of the example counts."""
    _, reach = reach_table()
    r = dict(reach)
    in_main = sorted((m for m in r if m.startswith("3.") and m != "3.Nd2"), key=lambda m: -r[m])
    rest = sorted((m for m in r if m.startswith("2.")), key=lambda m: -r[m])
    assert all(r[m] >= POP_THRESHOLD for m in in_main)
    order = ["3.Nd2"] + in_main + rest
    assert order == ["3.Nd2", "3.e5", "3.Nc3", "3.exd5", "2.Nc3", "2.Nf3", "2.c4"], order  # the page's caption and steps
    counted = {0: "3.Nd2"}
    counted.update({k: lab.split()[0] for k, (_, lab, _) in enumerate(CARO_ROWS) if k >= 2 and lab.split()[0] in r})

    def style(k):
        m = counted.get(k)
        if m is None:
            return "is-b4", "", "no count", True
        return ("is-b1" if m == "3.Nd2" else "is-b2" if m in in_main else "is-b3"), str(order.index(m) + 1), f"{r[m]}%", r[m] < POP_THRESHOLD
    return caro_tree(
        "The same Caro-Kann tree, numbered by the order in which the popularity option takes the branches, with the share of games reaching each. "
        "1: the main line through 3.Nd2, 10.0%. Then the main branch after 2.d4: 2: 3.e5, 23.7%; 3: 3.Nc3, 23.2%; 4: 3.exd5, 21.0%. "
        "Then the whole opening: 5: 2.Nc3, 7.7%; 6: 2.Nf3, 4.8%; 7: 2.c4, 4.1%. The example counts name no share for 5.Ng5, 3.f3, 3.Bd3, 3.Nf3, 2.d3 and 2.Bc4.",
        style, [("is-b1", "the main line"), ("is-b2", "main branch, at least 5%"), ("is-b3", "then the whole opening"), ("is-b4", "no count in the example")])

# ---------------------------------------------------------------- When you can start more: the warnings (design)

def warn_mock(title, question, text, primary, other):
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{MOCK_TAG}<b>{title}</b></div><div class="lx-mock-body">'
            f'<p class="lx-mock-q">{question}</p><p>{text}</p>'
            f'<div class="lx-adj-btns"><span class="lx-btn is-primary">{primary}</span><span class="lx-btn is-warn">{other}</span></div></div></div>')


def more_pacing():
    """Figure 1 of Pacing of studying batches: combined flow + 3 pacing checks (never blocks)."""
    o = [
        '<svg class="lx-svg lx-s1f lx-wide-only" viewBox="0 0 1000 280" role="img" '
        'aria-label="When you ask to learn a new batch or opening, the app checks three pacing suggestions: 1 batch per opening, up to 3 openings in study, and 0 overdue reviews in that opening. '
        'If all clear, it starts immediately. If past any suggestion, it shows one warning where you can follow the suggestion or go ahead anyway — nothing is ever blocked.">',
        '<defs>'
        '<marker id="lx-mp-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah"/></marker>'
        '<marker id="lx-mp-ah-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah is-ok"/></marker>'
        '<marker id="lx-mp-ah-w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah is-warn"/></marker>'
        '</defs>',
        # Left: You ask
        '<rect class="lx-s1f-box is-s2" x="16" y="82" width="194" height="116" rx="12"/>',
        '<text class="lx-s1f-k is-s2" x="32" y="108">YOU ASK</text>',
        '<text class="lx-s1f-t" x="32" y="136">Learn more</text>',
        '<text class="lx-s1f-s" x="32" y="162">• New batch or opening</text>',
        '<text class="lx-s1f-s" x="32" y="184">• Whenever you want</text>',
        # Arrow -> Checks
        '<line class="lx-s1f-arr" x1="210" y1="140" x2="248" y2="140" marker-end="url(#lx-mp-ah)"/>',
        # Middle: 3 checks container
        '<rect class="lx-mp-grp" x="254" y="16" width="366" height="248" rx="14"/>',
        '<text class="lx-wf-ch" x="272" y="40">3 PACING SUGGESTIONS CHECKED</text>',
        # Check 1
        '<rect class="lx-mp-row" x="270" y="52" width="334" height="60" rx="10"/>',
        '<rect class="lx-mp-num" x="282" y="64" width="44" height="36" rx="8"/>',
        '<text class="lx-mp-nt" x="304" y="88" text-anchor="middle">1</text>',
        '<text class="lx-mp-h" x="340" y="79">One batch per opening</text>',
        '<text class="lx-mp-s" x="340" y="99">Finish current batch before the next</text>',
        # Check 2
        '<rect class="lx-mp-row" x="270" y="122" width="334" height="60" rx="10"/>',
        '<rect class="lx-mp-num" x="282" y="134" width="44" height="36" rx="8"/>',
        '<text class="lx-mp-nt" x="304" y="158" text-anchor="middle">≤ 3</text>',
        '<text class="lx-mp-h" x="340" y="149">Up to 3 openings in study</text>',
        '<text class="lx-mp-s" x="340" y="169">Openings in Repeating don\'t count</text>',
        # Check 3
        '<rect class="lx-mp-row" x="270" y="192" width="334" height="60" rx="10"/>',
        '<rect class="lx-mp-num" x="282" y="204" width="44" height="36" rx="8"/>',
        '<text class="lx-mp-nt" x="304" y="228" text-anchor="middle">0</text>',
        '<text class="lx-mp-h" x="340" y="219">No overdue reviews</text>',
        '<text class="lx-mp-s" x="340" y="239">In that opening (others unaffected)</text>',
        # Top branch: all clear
        '<path class="lx-s1f-arr is-ok" d="M620 104 C664 104 664 76 708 76" marker-end="url(#lx-mp-ah-g)"/>',
        '<text class="lx-s1f-lbl" x="665" y="72" text-anchor="middle">all clear</text>',
        '<rect class="lx-s1f-box is-done" x="714" y="32" width="270" height="88" rx="12"/>',
        '<text class="lx-s1f-k is-done" x="730" y="56">NO WARNING</text>',
        '<text class="lx-s1f-t" x="730" y="82">Starts immediately ✓</text>',
        '<text class="lx-s1f-s" x="730" y="106">Prepares the batch right away</text>',
        # Bottom branch: exceeded
        '<path class="lx-s1f-arr is-warn" d="M620 176 C664 176 664 202 708 202" marker-end="url(#lx-mp-ah-w)"/>',
        '<text class="lx-s1f-warn" x="665" y="170" text-anchor="middle">exceeded</text>',
        '<rect class="lx-s1f-box is-s3" x="714" y="148" width="270" height="106" rx="12"/>',
        '<text class="lx-s1f-k is-s3" x="730" y="172">WARNING · NEVER BLOCKED</text>',
        '<text class="lx-s1f-t" x="730" y="198">Your choice</text>',
        '<text class="lx-s1f-s" x="730" y="222">Follow the suggestion, or</text>',
        '<text class="lx-s1f-s" x="730" y="242">go ahead anyway</text>',
        '</svg>',
    ]
    narrow = (
        '<ol class="lx-narrow-list">'
        '<li><b>You ask</b><span>start a new batch or opening whenever you want</span></li>'
        '<li><b>3 checks</b><span>1 batch per opening · up to 3 openings in study · 0 overdue reviews in that opening</span></li>'
        '<li><b>All clear</b><span>starts immediately with no warning</span></li>'
        '<li><b>Suggestion exceeded</b><span>shows a warning with two choices: follow the suggestion, or go ahead anyway (never blocked)</span></li>'
        '</ol>'
    )
    return "".join(o) + narrow


def more_batch():
    o = opening("Alekhine Defense")
    b1, used, _, _ = o.batch1()
    assert (len(b1), used) == (4, 15)
    return warn_mock("Alekhine Defense · Learn a new batch", "Batch 1 is still in study",
                     f"Batch 1 ({len(b1)} lines, {used} new moves) has done 2 of its 3 study sessions. "
                     "A new batch now puts two batches of this opening in study at once, with more reviews in the coming days.",
                     "Finish batch 1 first", "Learn a new batch anyway")


def more_openings():
    for name in ("Caro-Kann Defense", "Alekhine Defense", "Italian Game"):
        opening(name)
    return warn_mock("Start an opening · French Defense", "3 openings are already in study",
                     "Caro-Kann Defense, Alekhine Defense and Italian Game each have a batch in study. "
                     "A fourth opening adds its study sessions to theirs.",
                     "Wait until one has finished", "Start it anyway")


def more_overdue():
    o = opening("Caro-Kann Defense")
    b1, used, _, _ = o.batch1()
    n = len(b1)
    assert n == 2
    return warn_mock("Caro-Kann Defense · Learn a new batch", f"{n} reviews of this opening are overdue",
                     f"Both lines of batch 1 are past their due date. We suggest reviewing them before a new batch; your other openings are not affected.",
                     "Review now", "Learn a new batch anyway")


# ---------------------------------------------------------------- Learning overview, Figure 1: one line in Repeating

import math
import types

# The app's memory model, not an illustration: learning-why/evidence/memory_example.json holds the reviews that the
# app's MLEngine (backend/ml_engine.py, shipped weights backend/fitted_global.csv, fuzz off) schedules for a line of
# 12 moves of the player's, the Caro-Kann main line, every review graded Good (memory_example.py says how). This
# script draws the line's pass chance between those reviews with the app's own formulas: the FSRS-6 forgetting
# curve of MLEngine.recall_after and the pass chance of ml_engine.p_pass. Learning sets no memory (Studying record,
# section 7, R17), so the study sessions are drawn without a curve, and when the first review comes after them is
# open (first-review timing); STUDY_DAYS is one example inside STUDY_WINDOW_DAYS = 4 (Studying record, section 3).
MEMORY_EXAMPLE = TOPICS / "learning-why/evidence/memory_example.json"
WEIGHTS_FILE = ROOT / "backend/fitted_global.csv"
_me = importlib.util.spec_from_file_location("ml_engine", ROOT / "backend/ml_engine.py")
ml_engine = importlib.util.module_from_spec(_me)
_me.loader.exec_module(ml_engine)
STUDY_DAYS = (0, 1, 3)
MEM_DAYS = 60


def memory_example():
    """The scheduled reviews of the example, checked against the app's formulas; returns them, the pass chance
    pc(stability, days since the review) and the pass chance at each review from the second on."""
    ex = json.loads(MEMORY_EXAMPLE.read_text(encoding="utf-8"))
    with open(WEIGHTS_FILE, encoding="utf-8-sig", newline="") as f:
        w = [float(v) for v in next(csv.DictReader(f)).values()]
    assert ex["weights"] == w and len(w) == 21, "memory_example.json is out of date: run memory_example.py"
    ck = opening("Caro-Kann Defense")
    M = len(ck.own(ck.main))
    assert ex["moves"] == M == 12 and ex["grade"] == "Good" and ex["fuzz"] is False and ex["days"] == MEM_DAYS
    assert ex["target_pass"] == ml_engine.TARGET_PASS == 0.9 and ml_engine.mistake_limit(M) == 2
    rstar = ml_engine.per_move_target(M)
    assert abs(ex["per_move_target"] - rstar) < 1e-12
    model = types.SimpleNamespace(decay=w[20])
    recall = lambda s, t: ml_engine.MLEngine.recall_after(model, s, t)
    pc = lambda s, t: ml_engine.p_pass(recall(s, t), M)
    decay = -w[20]
    factor = 0.9 ** (1 / decay) - 1
    rv = ex["reviews"]
    assert rv[0]["day"] == 0 and rv[0]["stability"] == w[2]  # the first review, graded Good, sets stability w2
    at = []
    for a, b in zip(rv, rv[1:]):
        exact = a["stability"] / factor * (rstar ** (1 / decay) - 1)  # days until the pass chance falls to 0.9
        assert abs(pc(a["stability"], exact) - 0.9) < 1e-9
        assert a["next_day"] == b["day"] and b["day"] - a["day"] == max(1, round(exact))  # whole days, at least one
        assert b["stability"] > a["stability"]
        at.append(pc(a["stability"], b["day"] - a["day"]))
    assert [r["day"] for r in rv] == [0, 1, 2, 3, 5, 8, 13, 20, 30, 45] and rv[-1]["next_day"] > MEM_DAYS
    # the page's numbers: reviews 2 to 4 come at 70%, 88% and 93%, the others between 89% and 91%;
    # never reviewed again after the first review, the pass chance is 46% after 3 days and 9% after 30
    assert [round(100 * p) for p in at[:3]] == [70, 88, 93] and all(0.89 <= p <= 0.91 for p in at[3:])
    assert round(100 * pc(rv[0]["stability"], 3)) == 46 and round(100 * pc(rv[0]["stability"], 30)) == 9
    return rv, pc, at


def memory_chart():
    rv, pc, at = memory_example()
    W, H = 1000, 540
    L, R, T, B = 330, 975, 70, 450          # the Repeating plot
    pw, ph = R - L, B - T
    X = lambda d: L + pw * math.sqrt(d / MEM_DAYS)
    Y = lambda p: B - ph * p
    gaps = [b["day"] - a["day"] for a, b in zip(rv, rv[1:])]
    o = [f'<svg class="lx-chart lx-mem" viewBox="0 0 {W} {H}" role="img" aria-label="One line of 12 moves in TEMPO\'s memory model. '
         'In Learning, three study sessions on different days, with no memory curve. In Repeating, the predicted pass chance '
         f'falls after each review, and the next review comes when it reaches 90%; the gaps grow from {gaps[0]} day to {gaps[-1]} days '
         f'within {MEM_DAYS} days. The same line reviewed once and never again falls to 46% after 3 days and 9% after 30 days.">']
    # Learning: three study sessions, no curve
    o.append(f'<rect class="lx-mem-zone" x="10" y="{T - 50}" width="250" height="{ph + 50}" rx="12"/>'
             f'<text class="lx-mem-zt" x="30" y="{T - 18}">Learning</text>')
    sx = dict(zip(STUDY_DAYS, (50, 120, 220)))
    o.append(f'<line class="lx-mem-ax" x1="35" x2="235" y1="{Y(1):.0f}" y2="{Y(1):.0f}"/>')
    for k, d in enumerate(STUDY_DAYS):
        o.append(f'<circle class="lx-mem-s" cx="{sx[d]}" cy="{Y(1):.0f}" r="9"/>'
                 f'<text class="lx-mem-lab" x="{sx[d]}" y="{Y(1) + 32:.0f}" text-anchor="middle">day {d}</text>')
    for k, t in enumerate(["3 study sessions,", "one per day.", "No curve here: study", "does not feed the", "memory model."]):
        o.append(f'<text class="lx-mem-note" x="30" y="{Y(1) + 80 + 24 * k:.0f}">{t}</text>')
    o.append(f'<text class="lx-mem-note is-open" x="30" y="{B - 34}">First review: when,</text>'
             f'<text class="lx-mem-note is-open" x="30" y="{B - 10}">after study, is open</text>')
    # Repeating: axes
    o.append(f'<rect class="lx-mem-zone is-rep" x="{L - 6}" y="{T - 50}" width="{R - L + 16}" height="{ph + 50}" rx="12"/>'
             f'<text class="lx-mem-zt is-rep" x="{L + 10}" y="{T - 18}">Repeating</text>')
    for p, lab in [(1, "100%"), (0.5, "50%"), (0, "0%")]:
        o.append(f'<line class="lx-grid-l" x1="{L}" x2="{R}" y1="{Y(p):.0f}" y2="{Y(p):.0f}"/>'
                 f'<text class="lx-ax" x="{L - 10}" y="{Y(p) + 6:.0f}" text-anchor="end">{lab}</text>')
    o.append(f'<line class="lx-mem-target" x1="{L}" x2="{R}" y1="{Y(0.9):.0f}" y2="{Y(0.9):.0f}"/>'
             f'<text class="lx-ax is-target" x="{L - 10}" y="{Y(0.9) + 6:.0f}" text-anchor="end">90%</text>'
             f'<text class="lx-mem-tt" x="{R - 4}" y="{Y(0.9) + 26:.0f}" text-anchor="end">90%: the next review is due</text>')
    for d in (0, 1, 3, 7, 14, 30, 60):
        o.append(f'<text class="lx-ax" x="{X(d):.0f}" y="{B + 28}" text-anchor="middle">{d}</text>')
    o.append(f'<text class="lx-ax-title" x="{(L + R) / 2:.0f}" y="{B + 62}" text-anchor="middle">days since the first review (stretched scale)</text>'
             f'<text class="lx-ax-title" x="{L - 66}" y="{(T + B) / 2:.0f}" transform="rotate(-90 {L - 66} {(T + B) / 2:.0f})" '
             'text-anchor="middle">pass chance</text>')
    # reviewed once, never again
    s0 = rv[0]["stability"]
    pts = " ".join(f"{X(t):.1f},{Y(pc(s0, t)):.1f}" for t in [MEM_DAYS * (i / 400) ** 2 for i in range(401)])
    o.append(f'<polyline class="lx-curve is-once" points="{pts}"/>'
             f'<text class="lx-curve-t is-once" x="{X(16):.0f}" y="{Y(pc(s0, 16)) - 14:.0f}">reviewed once, never again</text>')
    # reviewed on schedule
    segs = []
    for k, a in enumerate(rv):
        end = rv[k + 1]["day"] if k + 1 < len(rv) else MEM_DAYS
        n = 40
        segs.append(" ".join(f"{X(a['day'] + (end - a['day']) * j / n):.1f},{Y(pc(a['stability'], (end - a['day']) * j / n)):.1f}"
                             for j in range(n + 1)))
    o.append(f'<polyline class="lx-curve is-rep" points="{" ".join(segs)}"/>')
    o.append(f'<circle class="lx-mem-r" cx="{X(0):.1f}" cy="{Y(1):.1f}" r="8"/>')
    for b, p in zip(rv[1:], at):
        o.append(f'<circle class="lx-mem-r" cx="{X(b["day"]):.1f}" cy="{Y(p):.1f}" r="8"/>')
    o.append(f'<text class="lx-mem-rt" x="{R - 4}" y="{T - 18}" text-anchor="end">{len(rv)} reviews in {MEM_DAYS} days, '
             f'{gaps[0]} day apart at first, {gaps[-1]} days by the end</text>')
    o.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(o) + "</div>"
            + legend([("is-mem-s", "study session"), ("is-mem-r", "review: graded Good"), ("is-mem-rep", "pass chance, reviewed on schedule"),
                      ("is-once", "pass chance, reviewed once and never again"), ("is-mem-target", "the scheduler's target, 90%")]))

# ---------------------------------------------------------------- Learning overview, Figure 2: main line and variations

def mainline_tree():
    """The Caro-Kann's first two splits from the rebuilt catalog, each move as thick as its master games; the main line
    (Batching record, section 5) bright. Counts: the master game cache of the catalog rebuild, asserted in check_walks."""
    o = opening("Caro-Kann Defense")
    ml = o.lines[o.main]
    root2, root3 = ("e2e4", "c7c6"), ("e2e4", "c7c6", "d2d4", "d7d5")
    m2, m3 = o.order(root2), o.order(root3)
    c2, c3 = master_counts(root2, o.kids[root2]), master_counts(root3, o.kids[root3])
    assert tuple(ml["uci"][:4]) == root3 and m2[0] == "d2d4" == ml["uci"][2] and m3[0] == "b1d2" == ml["uci"][4]
    assert max(c3, key=c3.get) == "e4e5" and 2.9 * c3["b1d2"] < c3["e4e5"] < 3 * c3["b1d2"]  # "almost three times as often"
    assert c2["d2d4"] == 89940 and sum(v for k, v in c2.items() if k != "d2d4") == 20919 and 4 * 20919 < 89940 < 5 * 20919
    assert len(o.own(o.main)) == 12
    top = max(max(c2.values()), max(c3.values()))
    sw = lambda n: max(2.5, 34 * n / top)

    def san(prefix, m):
        return numbered(o.lines[o.first[prefix + (m,)]]["san"], len(prefix), len(prefix) + 1)

    def name(prefix, m, key):
        nm = CARO_BRANCH_NAMES[key]
        if nm:
            lines = [l for l in o.lines.values() if tuple(l["uci"][:len(prefix) + 1]) == prefix + (m,)]
            assert all(any(w in l["name"] for l in lines) for w in nm.split(" and ")), nm
        return nm
    R, N2, N3, END, Y0 = 90, 330, 470, 980, 300
    edge = lambda x1, y1, x2, y2, cls, n: (f'<path class="lx-br {cls}" stroke-width="{sw(n):.1f}" '
                                          f'd="M{x1} {y1}C{(x1 + x2) / 2:.0f} {y1} {(x1 + x2) / 2:.0f} {y2} {x2} {y2}"/>')
    out = [f'<svg class="lx-chart lx-tree2" viewBox="0 0 1000 600" role="img" aria-label="The Caro-Kann Defense as a tree of its '
           f'first moves. The main line goes 2.d4 d5 3.Nd2 and on to 12...Be7. At White\'s move 2, masters play 2.d4 in '
           f'{c2["d2d4"]:,} games and the five other moves in {sum(c2.values()) - c2["d2d4"]:,}. At White\'s move 3 the main line\'s 3.Nd2 has '
           f'{c3["b1d2"]:,} master games, while 3.e5, the Advance Variation, has {c3["e4e5"]:,}.">']
    # White's move 3, after 2.d4 d5: the main line straight on, the variations above
    ys3 = [60, 100, 140, 180, 220, 260]
    assert len(m3) - 1 == len(ys3)
    for m, y in zip(m3[1:], ys3):
        nm = name(root3, m, m)
        out.append(edge(N3, Y0, 630, y, "is-var", c3[m])
                   + f'<text class="lx-br-t" x="644" y="{y + 6}"><tspan class="lx-mv">{san(root3, m)}</tspan>'
                   f'{" " + nm if nm else ""} <tspan class="lx-pc">{c3[m]:,}</tspan></text>')
    # White's move 2: the variations below
    ys2 = [390, 430, 470, 510, 550]
    assert len(m2) - 1 == len(ys2)
    for m, y in zip(m2[1:], ys2):
        nm = name(root2, m, "c7c6" + m)
        out.append(edge(R, Y0, 300, y, "is-var", c2[m])
                   + f'<text class="lx-br-t" x="314" y="{y + 6}"><tspan class="lx-mv">{san(root2, m)}</tspan>'
                   f'{" " + nm if nm else ""} <tspan class="lx-pc">{c2[m]:,}</tspan></text>')
    # the main line
    out.append(f'<path class="lx-br is-main" stroke-width="{sw(c2["d2d4"]):.1f}" d="M{R} {Y0}H{N2}"/>'
               f'<path class="lx-br is-main" stroke-width="{sw(c2["d2d4"]):.1f}" d="M{N2} {Y0}H{N3}"/>'
               f'<path class="lx-br is-main" stroke-width="{sw(c3["b1d2"]):.1f}" d="M{N3} {Y0}H{END}"/>')
    for x in (R, N2, N3):
        out.append(f'<circle class="lx-nd2" cx="{x}" cy="{Y0}" r="9"/>')
    out.append(f'<text class="lx-mv-big" x="{R}" y="{Y0 - 78}" text-anchor="middle">Caro-Kann</text>'
               f'<text class="lx-mv-big" x="{R}" y="{Y0 - 52}" text-anchor="middle">1.e4 c6</text>'
               f'<text class="lx-who is-w" x="{R}" y="{Y0 - 26}" text-anchor="middle">White chooses</text>'
               f'<text class="lx-mv-big is-main" x="{R + 150}" y="{Y0 - 26}" text-anchor="middle">2.d4 <tspan class="lx-pc">{c2["d2d4"]:,}</tspan></text>'
               f'<text class="lx-mv-big is-main" x="{N2}" y="{Y0 + 36}" text-anchor="middle">2...d5</text>'
               f'<text class="lx-who is-y" x="{N2}" y="{Y0 + 60}" text-anchor="middle">your move</text>'
               f'<text class="lx-who is-w" x="{N3}" y="{Y0 + 36}" text-anchor="middle">White chooses</text>'
               f'<text class="lx-mv-big is-main" x="{END}" y="{Y0 + 36}" text-anchor="end">{numbered(ml["san"], 4, 8)} … {numbered(ml["san"], 23, 24)}</text>'
               f'<text class="lx-br-sub is-main" x="{END}" y="{Y0 + 62}" text-anchor="end">main line, Classical · {len(o.own(o.main))} moves of yours</text>'
               f'<text class="lx-br-sub" x="{END}" y="{Y0 + 88}" text-anchor="end">3.Nd2: <tspan class="lx-pc">{c3["b1d2"]:,}</tspan> master games</text>')
    out.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(out) + "</div>"
            + legend([("is-main-k", "the main line"), ("is-var-k", "variations: White's other moves"),
                      ("is-w-k", "thickness and number: master games with this move")]))

# ---------------------------------------------------------------- study calendar and help steps

# ---------------------------------------------------------------- the loop of one batch (Learning overview, Figure 3)

# Learning overview record, section 3. Colours: docs/development/conventions.md, "Figure colours": Repeating in
# `secondary`, batches neutral (the batch in study `bright`, later parts `muted`, dotted).
LOOP_STEPS = [  # (mode, title, text); the four stations of the loop, clockwise from the top left
    ("Learning", "Ask for a batch", ["Tap “Learn a new batch”: the app", "suggests the next part of the", "opening, the main line first."]),
    ("Learning", "Study it on 3 days", ["Session 1: see the moves, then", "less and less help. Sessions 2", "and 3: play them from memory."]),
    ("Repeating", "Repeating keeps it", ["Each line comes back for a review", "when its pass chance falls to", "90%; the gaps grow longer."]),
    ("Learning", "Next batch, if you want", ["Nothing is prepared until you", "tap again; the app never asks.", "Your opening gets a new branch."]),
]
LOOP_FLOW = ["you start it", "after session 3", "when you are ready", "and again"]
# The opening in the middle, one moment in time: batch 1 learned (Repeating), batch 2 in study, the rest not
# prepared yet. (class, path, label)
LOOP_TREE = [
    ("is-later", "M400 300C440 300 470 176 600 172", None),
    ("is-later", "M560 300C595 300 605 372 650 372", ("later parts · not prepared yet", 650, 402, "is-later")),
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
    """Figure 3 of the Learning overview: the loop every batch goes round, around the opening it grows."""
    assert [s[0] for s in LOOP_STEPS].count("Repeating") == 1 and len(LOOP_STEPS) == len(LOOP_FLOW) == 4
    assert all(len(t) <= 34 for s in LOOP_STEPS for t in s[2])  # each card line fits its 290-wide card
    o = ['<svg class="lx-chart lx-lp-wide" viewBox="0 0 1000 540" role="img" aria-label="'
         'A loop of four steps around an opening: 1 ask for a batch, 2 study it on three days, 3 Repeating keeps it, '
         '4 the next batch, only if you ask, then back to 1. In the middle the opening grows: batch 1 is in Repeating, '
         'batch 2 is being studied and the later parts, dotted, are not prepared yet.">',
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
    # Narrow columns: the same loop as a list.
    o.append('<div class="lx-lp-narrow"><ol class="lx-lp-list">')
    for i, (mode, title, text) in enumerate(LOOP_STEPS):
        rep = " is-rep" if mode == "Repeating" else ""
        o.append(f'<li class="lx-lp-item{rep}"><span class="lx-lp-n">{i + 1}</span><span class="lx-lp-m">{mode}</span>'
                 f'<b>{html.escape(title)}</b><p>{html.escape(" ".join(text))}</p></li>')
    o.append('</ol><p class="lx-lp-back"><span aria-hidden="true">↺</span> then back to 1 for the next batch</p></div>')
    o.append('<div class="lx-legend lx-lp-legend" aria-hidden="true"><span><i class="lx-key lx-lp-k is-rep"></i>learned, kept by Repeating</span>'
             '<span><i class="lx-key lx-lp-k is-study"></i>the batch in study</span>'
             '<span><i class="lx-key lx-lp-k is-later"></i>later parts, prepared only when you ask</span></div>')
    return "".join(o)

# ---------------------------------------------------------------- a student and a player, step by step (Learning overview, Figure 4)

# Study days: STUDY_DAYS, the example of Figure 1. When the first review comes after study is open, so the later
# columns carry no day.
TL_COLS = [("day 0", "s"), ("day 1", "s"), ("day 3", "s"), ("later", "r"), ("later still", "r"), ("it counts", "g"),
           ("after", "r")]
TL_X = [340, 450, 555, 655, 755, 860, 955]
TL_LANES = [
    ("Sara", "biology exam at the end of term", "chapter 1 of 10,", "the biggest part of the exam",
     ["teacher, hints,", "then alone", "from memory", "from memory", "quiz", "quizzes", "exam", "next term"]),
    ("You", "the Caro-Kann Defense", "batch 1,", "the main line of Figure 2",
     ["arrows, hints,", "then alone", "from memory", "from memory", "review", "reviews", "a real game", "reviews"]),
]


def student_timeline():
    """Figure 4 of the Learning overview: a student's term and a player's opening, step by step."""
    assert [c[0] for c in TL_COLS[:3]] == [f"day {d}" for d in STUDY_DAYS] and len(TL_X) == len(TL_COLS)
    o = ['<svg class="lx-chart lx-tl-wide" viewBox="0 0 1000 380" role="img" aria-label="'
         'Two timelines side by side. Sara studies chapter 1 of her biology book on day 0 with help, then from memory '
         'on days 1 and 3, takes quizzes later, further and further apart, sits the exam, and the subject comes back next term. '
         'You study batch 1 of the Caro-Kann on day 0 with arrows, then from memory on days 1 and 3, are reviewed later, '
         'further and further apart, play it in a real game, and the reviews go on after it.">',
         '<rect class="lx-zone-learn" x="282" y="44" width="323" height="300"/><rect class="lx-zone-rep" x="605" y="44" width="391" height="300"/>',
         '<text class="lx-zone-name is-learn" x="443" y="32" text-anchor="middle">study the part</text>',
         '<text class="lx-zone-name is-rep" x="800" y="32" text-anchor="middle">keep it, before and after it counts</text>']
    for (lab, kind), x in zip(TL_COLS, TL_X):
        o.append(f'<line class="lx-tl-day" x1="{x}" x2="{x}" y1="56" y2="332"/>'
                 f'<text class="lx-ax" x="{x}" y="368" text-anchor="middle">{lab}</text>')
    for k, (who, what, part, why, labels) in enumerate(TL_LANES):
        y = 120 + 150 * k
        o.append(f'<text class="lx-tl-who" x="20" y="{y - 22}">{who}</text>'
                 f'<text class="lx-tl-what" x="20" y="{y + 2}">{html.escape(what)}</text>'
                 f'<text class="lx-tl-part" x="20" y="{y + 30}">{html.escape(part)}</text>'
                 f'<text class="lx-tl-part" x="20" y="{y + 50}">{html.escape(why)}</text>'
                 f'<line class="lx-tl-lane" x1="296" x2="990" y1="{y}" y2="{y}"/>')
        for i, ((lab, kind), x) in enumerate(zip(TL_COLS, TL_X)):
            if kind == "g":
                o.append(f'<path class="lx-tl-goal" d="M{x} {y - 15}l4.4 9 10 1.4-7.2 7 1.7 9.9-8.9-4.7-8.9 4.7 1.7-9.9-7.2-7 10-1.4z"/>')
            else:
                o.append(f'<circle class="lx-ev is-{kind}" cx="{x}" cy="{y}" r="9"/>')
            first, second = (labels[0], labels[1]) if i == 0 else (labels[i + 1], None)
            cls = {"s": "is-s", "r": "is-r", "g": "is-goal"}[kind]
            o.append(f'<text class="lx-tl-t {cls}" x="{x}" y="{y + 34}" text-anchor="middle">{html.escape(first)}</text>')
            if second:
                o.append(f'<text class="lx-tl-t {cls}" x="{x}" y="{y + 54}" text-anchor="middle">{html.escape(second)}</text>')
    o.append('</svg>')
    # Narrow columns: one row per step, Sara beside you.
    o.append('<div class="lx-tl-narrow"><div class="lx-tl-row is-head"><span></span><b>Sara</b><b>You</b></div>')
    for i, (lab, kind) in enumerate(TL_COLS):
        s, y = TL_LANES[0][4], TL_LANES[1][4]
        a, b = (f"{s[0]} {s[1]}", f"{y[0]} {y[1]}") if i == 0 else (s[i + 1], y[i + 1])
        cls = {"s": "is-s", "r": "is-r", "g": "is-goal"}[kind]
        o.append(f'<div class="lx-tl-row {cls}"><span>{lab}</span><p>{html.escape(a)}</p><p>{html.escape(b)}</p></div>')
    o.append('</div>')
    o.append('<div class="lx-legend" aria-hidden="true"><span><i class="lx-key is-mem-s"></i>study, with help that fades</span>'
             '<span><i class="lx-key is-mem-r"></i>a short test later on</span><span><i class="lx-key lx-tl-k"></i>the day it counts</span></div>')
    return "".join(o)

# ---------------------------------------------------------------- An opening is a tree (rebuilt catalog)

# The Alekhine Defense and the Caro-Kann Defense of the rebuilt catalog, as on the Batching page (Opening class above).
# Colours: docs/development/conventions.md, "Figure colours": your choices `accent`, the opponent's `blue`.

def side_board(moves, arrows, label, black, last_move=True):
    """A board seen from the player's side (Black at the bottom when `black`), with move arrows (from, to, tone) and,
    when `last_move`, the squares of the last move marked."""
    S = bf.S

    def xy(sq):
        f, r = "abcdefgh".index(sq[0]), int(sq[1])
        return ((7 - f) * S, (r - 1) * S) if black else (f * S, (8 - r) * S)
    dark = "".join(f"M{c * S} {r * S}h{S}v{S}h-{S}z" for r in range(8) for c in range(8) if (r + c) % 2)
    last = moves[-1]
    marks = "".join(f'<rect x="{xy(s)[0]}" y="{xy(s)[1]}" width="{S}" height="{S}"/>' for s in (last[:2], last[2:4])) if last_move else ""
    pieces = "".join(f'<image href="{bf.PIECE_HREF}{p}.svg" x="{xy(s)[0] + 2}" y="{xy(s)[1] + 2}" width="46" height="46"/>'
                     for s, p in sorted(bf.position(moves).items()))
    turn = ' transform="rotate(180 200 200)"' if black else ""
    ar = "".join(bf.arrow(a, b, tone) for a, b, tone in arrows)
    return (f'<svg class="lr-board lx-board" viewBox="0 0 400 400" role="img" aria-label="{html.escape(label)}">'
            f'<rect width="400" height="400" fill="{bf.LIGHT}"/><path fill="{bf.DARK}" d="{dark}"/>'
            f'<g fill="{bf.LAST_MOVE}" fill-opacity=".55">{marks}</g>{pieces}<g{turn}>{ar}</g></svg>')


AL_C4 = ("e2e4", "g8f6", "e4e5", "f6d5", "d2d4", "d7d6", "c2c4", "d5b6")  # 1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 Nb6
AL_F4 = AL_C4 + ("f2f4",)


def tree_boards():
    """The two boards of Figure 2: White's moves after 4.c4 Nb6 and yours after 5.f4, as the rebuilt catalog has them."""
    o = opening("Alekhine Defense")
    assert o.me == "b" and not o.own_turn(len(AL_C4)) and o.own_turn(len(AL_F4))
    assert o.order(AL_C4) == ["e5d6", "f2f4", "g1f3"] and sorted(o.kids[AL_F4]) == ["c8f5", "d6e5", "g7g5", "g7g6"]
    return o


def board_white():
    o = tree_boards()
    return side_board(list(AL_C4), [(m[:2], m[2:4], "is-white") for m in o.order(AL_C4)],
                      "Black's view after 4.c4 Nb6, White to move, with three arrows: exd6, f4 and Nf3, "
                      "White's three moves in the catalog", True)


def board_you():
    o = tree_boards()
    return side_board(list(AL_F4), [(m[:2], m[2:4], "is-you") for m in o.order(AL_F4)],
                      "Black's view after 5.f4, Black to move, with four arrows: dxe5, Bf5, g5 and g6, "
                      "your four moves in the catalog", True)


def alekhine_tree():
    """Figure 1 of the tree page: every learnable line of the Alekhine Defense as one tree, with who chooses at each
    split, in the wording of the Batching explorer (tree_nodes, node_moves)."""
    o = opening("Alekhine Defense")
    nodes = tree_nodes(o)
    leaves = [n for n in nodes if n["leaf"]]
    assert len(leaves) == len(o.lines) == 25
    byid = {n["id"]: n for n in nodes}
    root = nodes[0]
    assert root["prefix"] == ("e2e4", "g8f6") and root["chooser"] == "w"  # all 25 lines share only 1.e4 Nf6
    assert sum(1 for l in o.lines.values() if tuple(l["uci"][:8]) == AL_C4) == 9
    X0, RH, TOP = 180, 40, 60
    for k, n in enumerate(leaves):
        n["y"] = TOP + k * RH
    for n in reversed(nodes):
        if not n["leaf"]:
            ys = [m["y"] for m in nodes if m["parent"] == n["id"]]
            n["y"] = (min(ys) + max(ys)) / 2
    for n in nodes:  # a split at nearly the height of the one before it needs room for its label beside that one
        if not n["leaf"]:
            p = byid.get(n["parent"])
            n["x"] = X0 if p is None else p["x"] + (82 if abs(n["y"] - p["y"]) >= 60 else 154)
    LX = max(n["x"] for n in nodes if not n["leaf"]) + 44
    W = LX + 316
    for n in leaves:
        n["x"] = LX
    H = TOP + len(leaves) * RH
    splits = [n for n in nodes if not n["leaf"]]
    yours = sum(1 for n in splits if n["chooser"] == "y")
    # the page: White chooses between 2.e5 and 2.Nc3; 12 splits, 9 White's and 3 yours; five moves of yours after 4.Nf3
    assert o.order(root["prefix"]) == ["e4e5", "f1c4", "b1c3"] and (len(splits), yours) == (15, 6)
    assert len(o.kids[("e2e4", "g8f6", "e4e5", "f6d5", "d2d4", "d7d6", "g1f3")]) == 5
    out = [f'<svg class="lx-graph lx-g2 lx-tf" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="The {len(leaves)} learnable lines of the '
           f'Alekhine Defense as one tree from Black\'s side. All start with 1.e4 Nf6; then the lines split {len(splits)} times: '
           f'{len(splits) - yours} times White chooses, so you prepare for each move, and {yours} times you choose, where one move is suggested. '
           'Each end of the tree is one line, named on the right.">']
    placed = []
    for n in nodes:
        if n["parent"]:
            p = byid[n["parent"]]
            tone = "is-white" if p["chooser"] == "w" else "is-you"
            d = (n["x"] - p["x"]) * 0.5
            out.append(f'<path class="lx-e {tone}" d="M{p["x"]:.0f} {p["y"]:.0f}C{p["x"] + d:.0f} {p["y"]:.0f} '
                       f'{n["x"] - d:.0f} {n["y"]:.0f} {n["x"]:.0f} {n["y"]:.0f}"/>')
    for n in nodes:
        x, y = n["x"], n["y"]
        if n["leaf"]:
            lid = n["line"]
            tag = '<tspan class="lx-t-pl"> · main line</tspan>' if lid == o.main else ""
            out.append(f'<circle class="lx-d is-leaf" cx="{x}" cy="{y}" r="8"/>'
                       f'<text class="lx-t-name" x="{x + 22}" y="{y + 6}">{html.escape(o.lines[lid]["short"])}{tag}</text>')
            continue
        mv = node_moves(o, n)
        who = "White chooses" if n["chooser"] == "w" else "you choose"
        if n["parent"] is None:
            lab = (f'<text class="lx-t-name" x="{x - 20}" y="{y - 30}" text-anchor="end">Alekhine Defense</text>'
                   f'<text class="lx-t-moves" x="{x - 20}" y="{y - 4}" text-anchor="end">{mv}</text>'
                   f'<text class="lx-t-who is-{n["chooser"]}" x="{x - 20}" y="{y + 22}" text-anchor="end">{who}</text>')
        else:
            # the label goes above the split; below it when it would cover a label already placed
            rows = wrap_moves(mv, 12)
            wid = 10.5 * max(len(r) for r in rows + [who])
            above = (x - 8 - wid, y - 31 - 18 * len(rows), x - 8, y - 9)
            hit = any(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3] for b in placed for a in [above])
            if not hit:
                placed.append(above)
                lab = "".join(f'<text class="lx-t-mv" x="{x - 8}" y="{y - 13 - 18 * (len(rows) - k)}" text-anchor="end">{r}</text>'
                              for k, r in enumerate(rows))
                lab += f'<text class="lx-t-who is-{n["chooser"]}" x="{x - 8}" y="{y - 13}" text-anchor="end">{who}</text>'
            else:
                placed.append((x - 8 - wid, y + 13, x - 8, y + 31 + 18 * len(rows)))
                lab = "".join(f'<text class="lx-t-mv" x="{x - 8}" y="{y + 27 + 18 * k}" text-anchor="end">{r}</text>'
                              for k, r in enumerate(rows))
                lab += f'<text class="lx-t-who is-{n["chooser"]}" x="{x - 8}" y="{y + 27 + 18 * len(rows)}" text-anchor="end">{who}</text>'
        out.append(f'<circle class="lx-d is-head is-{n["chooser"]}" cx="{x:.0f}" cy="{y:.0f}" r="8"/>{lab}')
    out.append("</svg>")
    return ('<div class="lx-graph-wrap is-wide" role="region" aria-label="Tree of the Alekhine Defense, scrolls sideways on narrow screens" '
            f'tabindex="0">{"".join(out)}</div>'
            + legend([("is-white", "White chooses: prepare for each move"), ("is-you", "you choose: one move suggested")]))


def join_board():
    """Figure 3 of the tree page: two move orders of the Caro-Kann reach one board, where you have one move."""
    o = opening("Caro-Kann Defense")
    ml = o.lines[o.main]
    root3 = ("e2e4", "c7c6", "d2d4", "d7d5")
    nc3 = [l for l in o.lines.values() if tuple(l["uci"][:7]) == root3 + ("b1c3", "d5e4", "c3e4")]
    assert tuple(ml["uci"][:7]) == root3 + ("b1d2", "d5e4", "d2e4") and nc3
    assert all(l["ks"][7] == ml["ks"][7] for l in nc3) and ml["ks"][5] != nc3[0]["ks"][5]  # same board after 4.Nxe4, not before
    assert ml["san"][7] == "Bf5" and o.own_turn(7)
    w = next(s for s in o.walk() if s["id"] is None)
    assert w["join"] == root3 + ("b1c3", "d5e4", "c3e4") and w["cost"] == 1  # the joining branch adds 3...dxe4 only
    via_nd2, via_nc3 = numbered(ml["san"], 4, 7), numbered(nc3[0]["san"], 4, 7)
    svg = ('<svg class="lx-chart lx-join" viewBox="0 0 620 300" role="img" aria-label="'
           f'From 1.e4 c6 2.d4 d5, two move orders, {via_nd2} and {via_nc3}, lead to the same board. On it you have one move, '
           '4...Bf5: you learn it once.">'
           '<path class="lx-jn-e is-main" d="M40 150C140 150 140 60 240 60H330C420 60 420 150 470 150"/>'
           '<path class="lx-jn-e is-join" d="M40 150C140 150 140 240 240 240H330C420 240 420 150 470 150"/>'
           '<path class="lx-jn-e is-you" d="M470 150H600"/>'
           '<circle class="lx-jn-n" cx="40" cy="150" r="9"/><circle class="lx-jn-n is-board" cx="470" cy="150" r="12"/>'
           '<text class="lx-jn-t" x="40" y="118" text-anchor="middle">2...d5</text>'
           f'<text class="lx-jn-m" x="285" y="44" text-anchor="middle">{via_nd2}</text>'
           '<text class="lx-jn-s" x="285" y="88" text-anchor="middle">the main line</text>'
           f'<text class="lx-jn-m" x="285" y="272" text-anchor="middle">{via_nc3}</text>'
           '<text class="lx-jn-s" x="285" y="228" text-anchor="middle">another move order</text>'
           '<text class="lx-jn-t" x="470" y="112" text-anchor="middle">same board</text>'
           f'<text class="lx-jn-m is-you" x="600" y="136" text-anchor="end">4...{ml["san"][7]}</text>'
           '<text class="lx-jn-s is-you" x="600" y="182" text-anchor="end">one move of yours</text></svg>')
    board = side_board(ml["uci"][:7], [("c8", "f5", "is-you")],
                       f"Black's view of the board after {via_nd2} or {via_nc3}: the same pieces on the same squares, "
                       "with an arrow for your move, Bf5", True)
    return (f'<div class="lx-join-row"><div class="lx-join-svg" role="region" aria-label="Two move orders to one board, scrolls sideways on narrow screens" tabindex="0">{svg}</div><div class="lx-join-board">{board}</div></div>'
            + legend([("is-jmain", "the main line"), ("is-jjoin", "another move order to the same board"), ("is-you", "your move there")]))


# ---------------------------------------------------------------- An opening is a tree: the catalog as a learner meets it

# Opening tree record (docs/topics/learning-opening-tree/learning-opening-tree.md), sections 8 and 9. The lines before the
# rebuild come from the source catalog; own moves are those of the family side. Colours: your moves `accent`, the
# opponent's `blue`, everything else neutral (docs/development/conventions.md, "Figure colours").

SOURCE_CATALOG = ROOT / "backend/catalog_data/source_catalog.sqlite"


def _rows(path, sql, *args):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def _san(uci):
    b = minichess.Board()
    return [b.push_uci(u) for u in uci]


def _own(n, side):
    return (n + 1) // 2 if side == "white" else n // 2


def _top_move(counts, moves):
    """The move played most in the games that reach this position (a committed counts file of the catalog rebuild)."""
    return counts[",".join(moves)]["moves"][0][0]


def catalog_counts():
    """The counts the page states (record, sections 8 and 9): openings, lines, their own moves, and the extended lines."""
    sides = [s for s, in _rows(CATALOG, "SELECT family_side FROM opening_families")]
    lines = _rows(CATALOG, "SELECT line_id, family_id, family_side, moves_uci FROM opening_lines JOIN opening_families USING (family_id) "
                           "WHERE learnable = 1")
    before = dict(_rows(SOURCE_CATALOG, "SELECT line_id, moves_uci FROM opening_lines"))
    marked = {lid: (n, changed) for lid, n, changed in _rows(
        CATALOG, "SELECT line_id, own_moves_added, original_move_changed FROM opening_lines WHERE own_moves_added > 0")}
    own = sorted(_own(len(mv.split()), side) for _, _, side, mv in lines)
    assert (len(sides), sides.count("white"), sides.count("black"), len(lines)) == (101, 47, 54, 1466)
    assert (own[0], own[len(own) // 2], own[-1]) == (5, 6, 18)
    assert all((len(mv.split()) % 2 == 1) == (side == "white") for _, _, side, mv in lines)  # every line ends on an own move
    ext = {}
    for lid, fid, side, mv in lines:
        if lid not in before:  # a line the length filter had left out: all of them are extended
            ext[lid] = dict(fid=fid, n=marked[lid][0], swapped=bool(marked[lid][1]))
            continue
        x, y = before[lid].split(), mv.split()
        n = _own(len(y), side) - _own(len(x), side)
        assert n >= 0
        if n:
            swapped = y[:len(x)] != x
            # a changed line keeps every move but the last one, the opponent's
            assert not swapped or (y[:len(x) - 1] == x[:-1] and (len(x) % 2 == 0) == (side == "white"))
            assert _own(len(x), side) in (3, 4)
            ext[lid] = dict(fid=fid, n=n, swapped=swapped)
    assert {lid: (e["n"], int(e["swapped"])) for lid, e in ext.items()} == marked  # the catalog's own columns agree
    n = [e["n"] for e in ext.values()]
    assert (len(ext), len({e["fid"] for e in ext.values()}), sum(k <= 2 for k in n), max(n)) == (455, 88, 241, 9)
    assert (sum(e["swapped"] for e in ext.values()), sum(lid not in before for lid in ext)) == (61, 225)
    return ext


def _chips(san, a, b, me="b", drop=()):
    """Moves a..b-1 as chips, a White move and Black's answer kept together; `drop` holds the plies that were cut."""
    out, i = [], a
    while i < b:
        pair = [i] if i % 2 or i + 1 >= b else [i, i + 1]
        cells = []
        for k in pair:
            mine = (k % 2 == 0) == (me == "w")
            txt = numbered(san, k, k + 1) if k == pair[0] else san[k]
            cells.append(f'<span class="lx-otc {"is-you" if mine else "is-opp"}{" is-cut" if k in drop else ""}">{html.escape(txt)}</span>')
        out.append(f'<span class="lx-otp">{"".join(cells)}</span>')
        i = pair[-1] + 1
    return "".join(out)


OT_KEYS = [("is-opp-o", "White's moves, played by the app"), ("is-you-c", "your moves")]


def tree_catalog():
    """Figure 3 of the tree page: from the catalog to one opening to one line."""
    catalog_counts()
    o = opening("Alekhine Defense")
    fams = _rows(CATALOG, "SELECT name, family_side FROM opening_families ORDER BY name")
    dots, y = [], 26
    for side, label in (("white", "White openings"), ("black", "Black openings")):
        names = [n for n, s in fams if s == side]
        dots.append(f'<text class="lx-ot-t" x="0" y="{y}">{len(names)} {label}</text>')
        y += 26
        for k, n in enumerate(names):
            dots.append(f'<circle class="lx-ot-dot{" is-on" if n == o.name else ""}" cx="{12 + 27 * (k % 11)}" cy="{y + 27 * (k // 11)}" r="{10 if n == o.name else 8}"/>')
        y += 27 * ((len(names) - 1) // 11) + 48
    cat = (f'<svg class="lx-ot-svg" viewBox="0 0 296 {y - 26}" role="img" aria-label="The 101 openings of the catalog as dots: 47 White openings and '
           f'54 Black openings. One dot, the Alekhine Defense, is highlighted.">{"".join(dots)}</svg>')
    nodes = tree_nodes(o)
    byid = {n["id"]: n for n in nodes}
    leaves = [n for n in nodes if n["leaf"]]
    main = tuple(o.lines[o.main]["uci"])
    assert len(leaves) == 25 and len(main) == 10
    for k, n in enumerate(leaves):
        n["x"], n["y"] = 284, 10 + 12 * k
    step = round(240 / max(n["depth"] for n in nodes if not n["leaf"]))  # every split stays left of the lines' ends
    for n in reversed(nodes):
        if not n["leaf"]:
            ys = [m["y"] for m in nodes if m["parent"] == n["id"]]
            n["x"], n["y"] = 12 + step * n["depth"], (min(ys) + max(ys)) / 2
    edges = []
    for on in (False, True):  # the main line last, so that it lies on top
        for n in nodes:
            if n["parent"] and (main[:n["end"]] == n["prefix"]) == on:
                p = byid[n["parent"]]
                d = (n["x"] - p["x"]) / 2
                edges.append(f'<path class="lx-ot-e{" is-on" if on else ""}" d="M{p["x"]} {p["y"]:.0f}C{p["x"] + d:.0f} {p["y"]:.0f} {n["x"] - d:.0f} {n["y"]:.0f} {n["x"]} {n["y"]:.0f}"/>')
    ends = "".join(f'<circle class="lx-ot-dot{" is-on" if n["prefix"] == main else ""}" cx="{n["x"]}" cy="{n["y"]}" r="{6 if n["prefix"] == main else 4}"/>' for n in leaves)
    tree = (f'<svg class="lx-ot-svg" viewBox="0 0 296 308" role="img" aria-label="The tree of the Alekhine Defense in small: 25 lines from one start, '
            f'with one of them, the main line, highlighted.">{"".join(edges)}{ends}</svg>')
    l = o.lines[o.main]
    assert l["short"] == "Modern, Flohr" and _own(len(main), "black") == 5
    line = f'<div class="lx-ots">{_chips(l["san"], 0, 10)}</div>'
    cards = [("The catalog", "101 openings", cat, "The list you pick from when you start an opening."),
             ("One opening", "Alekhine Defense", tree, "25 lines you can learn, all played as Black."),
             ("One line", "Modern, Flohr", line, "10 moves in a fixed order; 5 of them are yours.")]
    return ('<div class="lx-ot-box"><div class="lx-ot-zoom">' + '<span class="lx-ot-to" aria-hidden="true"></span>'.join(
        f'<div class="lx-ot-card"><span class="lx-tag">{tag}</span><b>{head}</b><div class="lx-ot-draw">{body}</div><p>{text}</p></div>'
        for tag, head, body, text in cards) + "</div></div>" + legend(OT_KEYS))


def tree_branches():
    """Figure 4 of the tree page: the Four Pawns Attack marks a branch; the six lines below it can be learned."""
    o = opening("Alekhine Defense")
    rows = _rows(CATALOG, "SELECT name, moves_uci FROM opening_lines WHERE family_id = ? AND learnable = 0", o.fid)
    heads = {tuple(mv.split()): name for name, mv in rows}
    assert heads[AL_F4] == "Alekhine Defense: Four Pawns Attack"
    fx = AL_F4 + ("d6e5", "f4e5")
    nc6 = fx + ("b8c6",)
    assert fx in heads and nc6 in heads and sum(h[:9] == AL_F4 for h in heads) == 3
    under = [l for l in o.lines.values() if tuple(l["uci"][:9]) == AL_F4]
    assert len(under) == 6 and all(l["name"].startswith("Alekhine Defense: Four Pawns Attack, ") for l in under)

    def leaf(l, a, b):
        name = l["name"].split(", ", 1)[1]
        return (f'<li class="is-line"><i aria-hidden="true"></i><b>{html.escape(name)}</b>{_chips(l["san"], a, b)}'
                f'<small>a line · {_own(len(l["uci"]), "black")} moves of yours</small></li>')

    def group(prefix, a):
        """The lines and branches that leave `prefix`; a move that leads to a branch point opens its own group."""
        out = []
        for m in o.order(prefix):
            p = prefix + (m,)
            sub = next((h for h in (fx, nc6) if h[:len(p)] == p), None)
            ls = [l for l in under if tuple(l["uci"][:len(p)]) == p]
            if sub:
                out.append(f'<li class="is-branch"><i aria-hidden="true"></i>{_chips(ls[0]["san"], a, len(sub))}'
                           f'<small>a branch without a name · {len(ls)} lines</small><ul>{group(sub, len(sub))}</ul></li>')
            else:
                assert len(ls) == 1
                out.append(leaf(ls[0], a, len(p)))
        return "".join(out)
    return ('<div class="lx-ot-list"><ul><li class="is-branch is-top"><i aria-hidden="true"></i><b>Four Pawns Attack</b>'
            f'{_chips(under[0]["san"], 8, 9)}<small>a branch, not a line · 6 lines</small><ul>{group(AL_F4, 9)}</ul></li></ul></div>'
            + legend([("is-head", "a branch: a place where lines part"), ("is-wb1", "a line you can learn")] + OT_KEYS))


def _strip_row(name, note, body, tag=""):
    return (f'<div class="lx-ot-row"><div class="lx-ot-name"><b>{html.escape(name)}</b><small>{html.escape(note)}</small></div>'
            f'<div class="lx-ots">{body}</div>{tag}</div>')


def tree_last_move():
    """Figure 5 of the tree page: a line cut back to your last move, and a line as Learning teaches it."""
    o = opening("Alekhine Defense")
    (mv,), = _rows(SOURCE_CATALOG, "SELECT moves_uci FROM opening_lines WHERE name = ?", "Alekhine Defense: Modern Variation, Panov Variation")
    panov, flohr = mv.split(), o.lines[o.main]
    san = _san(panov)
    assert numbered(san, 8, 9) == "5.h3" and len(panov) == 9 and panov[:8] == flohr["uci"][:8]
    # what is left is the start of two lines, Flohr and Vitolins Attack
    assert {l["short"] for l in o.lines.values() if l["uci"][:8] == panov[:8]} == {"Modern, Flohr", "Modern, Vitolins Attack"}
    assert not any("Panov" in l["name"] for l in o.lines.values())
    return ('<div class="lx-ot-rows">'
            + _strip_row("Modern, Panov", "as it was named", _chips(san, 0, 9, drop=(8,)), '<p class="lx-ot-say">White has moved, it is your turn, and the line is over. The last move is cut.</p>')
            + _strip_row(flohr["short"], "as Learning teaches it", _chips(flohr["san"], 0, 10), '<p class="lx-ot-say">It ends on your answer, <code>5...c6</code>: 5 moves of yours.</p>')
            + "</div>" + legend(OT_KEYS + [("is-setup-c", "cut from the line")]))


def tree_orders():
    """Figure 6 of the tree page: two move orders kept as one line (French) and as two lines (Alekhine)."""
    fr, al = opening("French Defense"), opening("Alekhine Defense")
    kept = fr.lines[1705]
    assert kept["name"] == "French Defense: Rubinstein Variation, Capablanca Line" and len(kept["uci"]) == 12
    (route,), = _rows(CATALOG, "SELECT moves_uci FROM opening_line_routes WHERE line_id = 1705 AND name = ?",
                      "French Defense: Rubinstein Variation, Kasparov Attack")
    other = route.split()[:12]
    b, ks = minichess.Board(), []
    for u in other:
        b.push_uci(u)
        ks.append(_board(b))
    # same board from 4.Nxe4 on, and Black's moves are the same in both orders
    assert ks[6] == kept["ks"][7] and ks[4] != kept["ks"][5] and ks[11] == kept["ks"][12] and other[1::2] == kept["uci"][1::2]
    vit, alg = al.lines[1008], al.lines[996]
    assert (vit["short"], alg["short"]) == ("Modern, Vitolins Attack", "Modern, Alekhine Gambit") and vit["ks"][10] == alg["ks"][10]
    assert [vit["san"][i] for i in (7, 9)] == ["Bg4", "Nb6"] and [alg["san"][i] for i in (7, 9)] == ["Nb6", "Bg4"]

    def card(tag, rows, uci, label, text):
        r = "".join(f'<div class="lx-ot-way"><small>{html.escape(t)}</small><div class="lx-ots">{_chips(s, a, z)}</div></div>' for t, s, a, z in rows)
        return (f'<div><span class="lx-tag">{tag}</span><div class="lx-ot-ways">{r}</div><p class="lx-ot-same">↓ the same board ↓</p>'
                f'{side_board(uci, [], label, True, last_move=False)}<p>{text}</p></div>')
    return ('<div class="bs-grid g2 lx-boards2">'
            + card("Kept as one line", [("White plays 3.Nc3", kept["san"], 4, 7), ("White plays 3.Nd2", _san(other), 4, 7)], kept["uci"][:7],
                   "Black's view of the French Defense after 4.Nxe4: the board is the same after 3.Nc3 and after 3.Nd2",
                   "<strong>Your answer is the same.</strong> In the French Defense you play <code>3...dxe4</code> against both knight moves.")
            + card("Kept as two lines", [("White plays 4.Nf3 first", vit["san"], 6, 10), ("White plays 4.c4 first", alg["san"], 6, 10)], vit["uci"][:10],
                   "Black's view of the Alekhine Defense after 4.Nf3 Bg4 5.c4 Nb6; 4.c4 Nb6 5.Nf3 Bg4 gives the same board",
                   "<strong>Your answers change.</strong> In the Alekhine Defense White's choice decides which of your two moves comes first.")
            + "</div>" + legend(OT_KEYS))


def tree_extended():
    """Figure 7 of the tree page: three extended lines of the Alekhine Defense with the tag's text."""
    ext, o = catalog_counts(), opening("Alekhine Defense")
    assert {lid for lid in ext if lid in o.lines} == {960, 962, 966, 969, 970, 971, 974, 997, 1001, 1002, 1003}
    before = dict(_rows(SOURCE_CATALOG, "SELECT line_id, moves_uci FROM opening_lines WHERE line_id IN (960, 971, 1003)"))
    masters = json.loads((ROOT / "backend/catalog_data/masters.json").read_text(encoding="utf-8"))
    rows = []
    for lid, n in ((1003, 2), (960, 1), (971, 2)):
        l, named = o.lines[lid], before[lid].split()
        assert ext[lid]["n"] == n and ext[lid]["swapped"] == (lid == 971)
        k = len(named) - ext[lid]["swapped"]
        # every added move is the one masters played most at its position
        for i in range(k, len(l["uci"])):
            assert _top_move(masters, l["uci"][:i]) == l["uci"][i], (lid, i)
        first = f'<div class="lx-ot-part"><small>the named line</small><div class="lx-ots">{_chips(_san(named), 0, len(named), drop=(k,))}</div></div>'
        more = f'<div class="lx-ot-part is-added"><small>added</small><div class="lx-ots">{_chips(l["san"], k, len(l["san"]))}</div></div>'
        rows.append(f'<div class="lx-ot-ext"><div class="lx-ot-name"><b>{html.escape(l["short"])}</b>'
                    f'<span class="lx-ot-tag">Extended +{n} move{"s" if n > 1 else ""}</span></div><div class="lx-ot-parts">{first}{more}</div></div>')
    assert numbered(_san(before[971].split()), 6, 7) == "4.e6" and o.lines[971]["san"][6] == "d4"
    return f'<div class="lx-ot-rows">{"".join(rows)}</div>' + legend(OT_KEYS + [("is-setup-c", "cut from the named line")])


# ---------------------------------------------------------------- Studying a batch

# Studying record (docs/topics/learning-study/learning-study.md). The examples are batch 1 of the Caro-Kann Defense
# (its main line and the Martian Gambit) and, for the order of lines, batch 1 of the Alekhine Defense, as
# check_walks computes them (Batching record, section 12). Boards are seen from the player's side, so Black's
# openings are drawn with Black at the bottom. Colours: docs/development/conventions.md, "Figure colours": the
# player's moves `accent`, a mistake `red`, Repeating `secondary`, study and batches neutral.

CK_MAIN, CK_MARTIAN = 1193, 1191
DESIGN_TAG = '<span class="lx-mock-tag">Mockup · sample content</span>'


def family_start(o):
    """The moves every learnable line of the opening shares, where the opening starts: (uci moves, numbered SAN)."""
    ls = list(o.lines.values())
    n = 0
    while all(len(l["uci"]) > n and l["uci"][n] == ls[0]["uci"][n] for l in ls):
        n += 1
    return ls[0]["uci"][:n], numbered(ls[0]["san"], 0, n)


def side_name(o):
    return "White" if o.me == "w" else "Black"


def rep_board(o, moves, label):
    """A board seen from the player's side of the opening, the last move marked, no arrows."""
    return side_board(list(moves), [], label, o.me == "b").replace('class="lr-board lx-board"', 'class="lr-board lx-board lx-thumb"')


def caro_batch1():
    ck = opening("Caro-Kann Defense")
    b1, used, _, _ = ck.batch1()
    assert [s["id"] for s in b1] == [CK_MAIN, CK_MARTIAN] and used == 14 and ck.main == CK_MAIN
    assert [s["cost"] for s in b1] == [12, 2] and len(ck.own(CK_MAIN)) == 12
    return ck, b1, used


def _phone(step, title, body):
    return (f'<div class="lx-rp-phone"><div class="lx-rp-step">Step {step}</div><div class="lx-rp-screen">'
            f'<div class="lx-rp-pbar"><b>{title}</b></div><div class="lx-rp-pbody">{body}</div></div></div>')


START_PICKS = [("Caro-Kann Defense", "1.e4 c6"), ("French Defense", "1.e4 e6"), ("Sicilian Defense", "1.e4 c5"),
               ("Ruy Lopez", "1.e4 e5 2.Nf3 Nc6 3.Bb5"), ("Vienna Game", "1.e4 e5 2.Nc3")]


def study_start():
    """Figure 1 of the Studying page: pick an opening, then check its first batch (Studying record, section 2)."""
    db = sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)
    assert db.execute("SELECT COUNT(*) FROM opening_families").fetchone()[0] == 101
    picks = []
    for k, (name, start) in enumerate(START_PICKS):
        o = opening(name)
        uci, san = family_start(o)
        assert san == start, (name, san)
        picks.append(f'<div class="lx-rp-pick{" is-on" if k == 0 else ""}"><div>'
                     f'{rep_board(o, uci, f"{name} where it starts, {san}, seen from {side_name(o)}")}</div>'
                     f'<div><b>{html.escape(name)}</b><small>{san} · {side_name(o)} plays it</small></div></div>')
    ck, b1, used = caro_batch1()
    ml, mart = ck.lines[CK_MAIN], ck.lines[CK_MARTIAN]
    i = ck.leaves_from(CK_MARTIAN, [CK_MAIN])
    assert i == 8 and not ck.own_turn(i)
    items = (f'<li><span class="lx-tick">✓</span><span>{html.escape(ml["short"])}</span><small>the main line · {b1[0]["cost"]} new moves</small></li>'
             f'<li><span class="lx-tick">✓</span><span>{html.escape(mart["short"])}</span>'
             f'<small>White\'s move 5: {numbered(mart["san"], i, i + 1)} · +{b1[1]["cost"]} new</small></li>')
    s1 = _phone(1, "Start an opening", '<div class="lx-rp-search">Search 101 openings</div>' + "".join(picks))
    s2 = _phone(2, "Your first batch", f'<p class="lx-rp-ptitle">Caro-Kann Defense · you play {side_name(ck)}</p>'
                f'<p class="lx-rp-pnote">Suggested batch 1, {len(b1)} lines:</p><ul class="lx-adj-list">{items}</ul>'
                f'<div class="lx-adj-meter"><i style="width:{100 * used / BATCH_CAP:.0f}%"></i></div>'
                f'<p class="lx-rp-pnote">{used} of {BATCH_CAP} new moves of yours</p>'
                '<p class="lx-rp-pnote">3 study sessions on different days (4 days recommended)</p>'
                '<div class="lx-adj-btns"><span class="lx-btn is-primary">Start session 1</span><span class="lx-btn">Change on the tree</span></div>')
    arrow = '<span class="lx-rp-arrow" aria-hidden="true">→</span>'
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{DESIGN_TAG}<b>Start an opening</b></div>'
            f'<div class="lx-mock-body"><div class="lx-rp-phones">{s1}{arrow}{s2}</div></div></div>')


def study_calendar():
    days = ["Day 0", "Day 1", "Day 2", "Day 3", "Day 4 →"]
    rows = [("Session 1", "show, less help, alone", {0: "pick"}),
            ("Session 2", "from memory", {1: "pick", 2: "ok"}),
            ("Session 3", "from memory", {2: "ok", 3: "pick"})]
    o = ['<div class="lx-cal" role="table" aria-label="Recommended days for each study session of one batch">',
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
    o.append('<div class="lx-cal-window" aria-hidden="true"><span>strongly recommended 4-day window: day 0 to day 3 (not a hard limit)</span></div></div>')
    return "".join(o)


HELP_LEVELS = [(3, "an arrow on every new move"), (2, "an arrow after a wrong move, or when you ask"),
               (1, "after a wrong move, the right one at once"), (0, "nothing until the review ends")]


def help_steps():
    steps = ["Show", "Less help", "Alone", "Session 2", "Session 3", "Repeating"]
    levels = [3, 2, 1, 1, 1, 0]
    W, L, T, rh = 1000, 380, 24, 52
    cw = (W - L - 20) / len(steps)
    Y = lambda lv: T + (3 - lv) * rh + rh / 2
    H = T + 4 * rh + 78
    o = [f'<svg class="lx-svg" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="How much the app helps at each step: an arrow on every '
         'new move in the show step; an arrow only after a wrong move or on request in the next step; from the third step of session 1 '
         'through sessions 2 and 3, the right move shown at once after a wrong move; in Repeating no help until the review ends">']
    for lv, lab in HELP_LEVELS:
        o.append(f'<line class="lx-grid-l" x1="{L}" x2="{W - 20}" y1="{Y(lv):.0f}" y2="{Y(lv):.0f}"/>'
                 f'<text class="lx-ax" x="{L - 14}" y="{Y(lv) + 6:.0f}" text-anchor="end">{lab}</text>')
    pts = []
    for i, lv in enumerate(levels[:-1]):
        pts += [f"{L + i * cw:.0f},{Y(lv):.0f}", f"{L + (i + 1) * cw:.0f},{Y(lv):.0f}"]
    o.append(f'<polyline class="lx-help" points="{" ".join(pts)}"/>')
    o.append(f'<line class="lx-help is-rep" x1="{L + 5 * cw:.0f}" x2="{L + 6 * cw:.0f}" y1="{Y(0):.0f}" y2="{Y(0):.0f}"/>')
    for i, s in enumerate(steps):
        cls = " is-rep" if s == "Repeating" else ""
        o.append(f'<text class="lx-step-t{cls}" x="{L + (i + .5) * cw:.0f}" y="{T + 4 * rh + 22}" text-anchor="middle">{s}</text>')
    o.append(f'<line class="lx-bracket" x1="{L + 6}" x2="{L + 3 * cw - 6:.0f}" y1="{T + 4 * rh + 38}" y2="{T + 4 * rh + 38}"/>'
             f'<text class="lx-ax" x="{L + 1.5 * cw:.0f}" y="{T + 4 * rh + 64}" text-anchor="middle">study session 1</text>')
    o.append("</svg>")
    narrow = "".join(f'<li><b>{s}</b><span>{dict(HELP_LEVELS)[lv]}</span></li>' for s, lv in zip(steps, levels))
    return "".join(o).replace('class="lx-svg"', 'class="lx-svg lx-wide-only"', 1) + f'<ol class="lx-narrow-list">{narrow}</ol>'


def study_s1_flow():
    """Slide 3 of Studying a batch: concrete 3-step flow of study session 1 with its retry loop."""
    o = [
        '<svg class="lx-svg lx-s1f lx-wide-only" viewBox="0 0 1000 286" role="img" aria-label="Study session 1 has three steps for each line: Step 1 Show gives an arrow on every new move from the branch point and lets you step back; Step 2 Less help removes arrows unless you make a mistake or ask; Step 3 Alone gives no hints, corrects a wrong move at once, and loops the line back later in the session until every line is played clean once.">',
        '<defs>'
        '<marker id="lx-s1-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah"/></marker>'
        '<marker id="lx-s1-ah-w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah is-warn"/></marker>'
        '</defs>',
        # Step 1: Show
        '<rect class="lx-s1f-box is-s1" x="16" y="16" width="232" height="162" rx="12"/>',
        '<text class="lx-s1f-k is-s1" x="32" y="42">STEP 1 · SHOW</text>',
        '<text class="lx-s1f-t" x="32" y="70">See each new move</text>',
        '<text class="lx-s1f-s" x="32" y="100">• Arrow on every new move</text>',
        '<text class="lx-s1f-s" x="32" y="124">• Starts at the branch point</text>',
        '<text class="lx-s1f-s" x="32" y="148">• Step back anytime to look</text>',
        # Arrow 1 -> 2
        '<line class="lx-s1f-arr" x1="248" y1="97" x2="274" y2="97" marker-end="url(#lx-s1-ah)"/>',
        # Step 2: Less help
        '<rect class="lx-s1f-box is-s2" x="278" y="16" width="232" height="162" rx="12"/>',
        '<text class="lx-s1f-k is-s2" x="294" y="42">STEP 2 · LESS HELP</text>',
        '<text class="lx-s1f-t" x="294" y="70">Guided practice</text>',
        '<text class="lx-s1f-s" x="294" y="100">• Board starts clean</text>',
        '<text class="lx-s1f-s" x="294" y="124">• Tap to ask for a hint</text>',
        '<text class="lx-s1f-s" x="294" y="148">• Arrow if wrong · no pass gate</text>',
        # Arrow 2 -> 3
        '<line class="lx-s1f-arr" x1="510" y1="97" x2="536" y2="97" marker-end="url(#lx-s1-ah)"/>',
        # Step 3: Alone
        '<rect class="lx-s1f-box is-s3" x="540" y="16" width="232" height="162" rx="12"/>',
        '<text class="lx-s1f-k is-s3" x="556" y="42">STEP 3 · ALONE</text>',
        '<text class="lx-s1f-t" x="556" y="70">Final memory check</text>',
        '<text class="lx-s1f-s" x="556" y="100">• No hints allowed</text>',
        '<text class="lx-s1f-s" x="556" y="124">• Right move shown immediately</text>',
        '<text class="lx-s1f-s" x="556" y="148">• Must pass every line clean</text>',
        # Arrow 3 -> Done
        '<line class="lx-s1f-arr" x1="772" y1="97" x2="806" y2="97" marker-end="url(#lx-s1-ah)"/>',
        '<text class="lx-s1f-lbl" x="789" y="86" text-anchor="middle">clean</text>',
        # Done box
        '<rect class="lx-s1f-box is-done" x="810" y="16" width="174" height="162" rx="12"/>',
        '<text class="lx-s1f-k is-done" x="897" y="46" text-anchor="middle">SESSION 1 DONE</text>',
        '<text class="lx-s1f-t" x="897" y="86" text-anchor="middle">Every line</text>',
        '<text class="lx-s1f-t" x="897" y="112" text-anchor="middle">played clean</text>',
        '<text class="lx-s1f-s" x="897" y="142" text-anchor="middle">once, start to end</text>',
        # Retry loop under Step 3
        '<path class="lx-s1f-loop" d="M712 178 V224 Q712 240 696 240 H616 Q600 240 600 224 V184" marker-end="url(#lx-s1-ah-w)"/>',
        '<text class="lx-s1f-warn" x="656" y="268" text-anchor="middle">mistake on a line → comes back later in this session until clean once</text>',
        '</svg>',
    ]
    narrow = (
        '<ol class="lx-narrow-list">'
        '<li><b>1 · Show</b><span>arrow on every new move from the branch point; step back anytime to look</span></li>'
        '<li><b>2 · Less help</b><span>board starts clean; arrow appears only after a wrong move or when you ask</span></li>'
        '<li><b>3 · Alone</b><span>no hints; wrong move fixed at once, mistakes shown at the end; a line with a mistake comes back later in the session</span></li>'
        '<li><b>Done</b><span>every line of the batch played clean once, start to end</span></li>'
        '</ol>'
    )
    return "".join(o) + narrow


def board_show():
    ck, _, _ = caro_batch1()
    m = ck.lines[CK_MARTIAN]
    assert numbered(m["san"], 8, 10) == "5.Ng5 Bg6" and m["uci"][9] == "f5g6"
    return side_board(m["uci"][:9], [("f5", "g6", "is-you")],
                      "Show step of the Martian Gambit, Black at the bottom: after 5.Ng5, where the line leaves the main line, "
                      "an arrow shows your move, Bg6", True)


def board_fade():
    ck, _, _ = caro_batch1()
    m = ck.lines[CK_MARTIAN]
    assert numbered(m["san"], 8, 10) == "5.Ng5 Bg6" and m["uci"][9] == "f5g6"
    return side_board(m["uci"][:9], [],
                      "Less-help step of the Martian Gambit, Black at the bottom: after 5.Ng5 no arrow is shown; "
                      "you find Bg6 yourself, or ask for an arrow", True)


def study_s23_flow():
    """Slide 4 of Studying a batch: flow of study sessions 2 and 3 (recall only, clean vs mistake branch)."""
    o = [
        '<svg class="lx-svg lx-s1f lx-wide-only" viewBox="0 0 1000 278" role="img" aria-label="Flow of study sessions 2 and 3: play each line from memory with no hints. With zero mistakes the line passes; once all lines pass once the session is done and after session 3 the batch moves to Repeating. On a mistake the right move is shown and played immediately so the line goes on, mistakes are recapped at the end, and the line comes back later in the session until played clean once.">',
        '<defs>'
        '<marker id="lx-s23-ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah"/></marker>'
        '<marker id="lx-s23-ah-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah is-ok"/></marker>'
        '<marker id="lx-s23-ah-w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        '<path d="M0 1L9 5L0 9z" class="lx-s1f-ah is-warn"/></marker>'
        '</defs>',
        # Start box: Recall only
        '<rect class="lx-s1f-box is-s2" x="16" y="56" width="214" height="142" rx="12"/>',
        '<text class="lx-s1f-k is-s2" x="32" y="82">RECALL ONLY</text>',
        '<text class="lx-s1f-t" x="32" y="110">Play from memory</text>',
        '<text class="lx-s1f-s" x="32" y="138">• No arrows, no hints</text>',
        '<text class="lx-s1f-s" x="32" y="162">• Same rules as Step 3</text>',
        '<text class="lx-s1f-s" x="32" y="186">  of session 1</text>',
        # Branch 1 (top, clean): start -> passed
        '<path class="lx-s1f-arr is-ok" d="M230 96 C262 96 262 58 292 58" marker-end="url(#lx-s23-ah-g)"/>',
        '<rect class="lx-s1f-box is-s1" x="298" y="16" width="262" height="86" rx="12"/>',
        '<text class="lx-s1f-k is-s1" x="314" y="40">ZERO MISTAKES</text>',
        '<text class="lx-s1f-t" x="314" y="66">Line passed ✓</text>',
        '<text class="lx-s1f-s" x="314" y="89">Counts as done for this session</text>',
        # Passed -> Done
        '<line class="lx-s1f-arr is-ok" x1="560" y1="59" x2="778" y2="59" marker-end="url(#lx-s23-ah-g)"/>',
        '<text class="lx-s1f-lbl" x="669" y="48" text-anchor="middle">every line passed once</text>',
        '<rect class="lx-s1f-box is-done" x="784" y="16" width="200" height="86" rx="12"/>',
        '<text class="lx-s1f-k is-done" x="884" y="40" text-anchor="middle">SESSION DONE</text>',
        '<text class="lx-s1f-t" x="884" y="66" text-anchor="middle">Batch advances</text>',
        '<text class="lx-s1f-s" x="884" y="89" text-anchor="middle">After session 3 → Repeating</text>',
        # Branch 2 (bottom, mistake): start -> step 1 -> step 2
        '<path class="lx-s1f-arr is-warn" d="M230 156 C262 156 262 172 292 172" marker-end="url(#lx-s23-ah-w)"/>',
        '<rect class="lx-s1f-box is-s3" x="298" y="124" width="262" height="94" rx="12"/>',
        '<text class="lx-s1f-k is-s3" x="314" y="148">1 · ON A MISTAKE</text>',
        '<text class="lx-s1f-t" x="314" y="174">Corrected immediately</text>',
        '<text class="lx-s1f-s" x="314" y="198">Right move played; line goes on</text>',
        '<line class="lx-s1f-arr is-warn" x1="560" y1="171" x2="590" y2="171" marker-end="url(#lx-s23-ah-w)"/>',
        '<rect class="lx-s1f-box is-s3" x="596" y="124" width="228" height="94" rx="12"/>',
        '<text class="lx-s1f-k is-s3" x="612" y="148">2 · WHEN LINE ENDS</text>',
        '<text class="lx-s1f-t" x="612" y="174">Mistake recap</text>',
        '<text class="lx-s1f-s" x="612" y="198">Wrong → right shown again</text>',
        # Retry loop from box 2 back to Start
        '<path class="lx-s1f-loop" d="M710 218 V242 Q710 256 694 256 H139 Q123 256 123 242 V204" marker-end="url(#lx-s23-ah-w)"/>',
        '<text class="lx-s1f-warn" x="416" y="272" text-anchor="middle">3 · line comes back later in this session until played clean once</text>',
        '</svg>',
    ]
    narrow = (
        '<ol class="lx-narrow-list">'
        '<li><b>Play from memory</b><span>no arrows or hints (same rules as Step 3 of session 1)</span></li>'
        '<li><b>Zero mistakes</b><span>line passes; once every line passes once, the session is done (after session 3, the batch moves to Repeating)</span></li>'
        '<li><b>Made a mistake</b><span>right move is shown and played immediately so the line goes on, mistakes are recapped at the end, and the line comes back later in this session</span></li>'
        '</ol>'
    )
    return "".join(o) + narrow


def board_alone():
    ck, _, _ = caro_batch1()
    m = ck.lines[CK_MARTIAN]
    assert numbered(m["san"], 8, 10) == "5.Ng5 Bg6" and m["uci"][9] == "f5g6"
    pos = bf.position(m["uci"][:9])
    assert pos["f5"] == "bB" and "d7" not in pos and "e6" not in pos  # 5...Bd7 is legal
    return side_board(m["uci"][:9], [("f5", "d7", "is-wrong"), ("f5", "g6", "is-right")],
                      "Alone step of the Martian Gambit, Black at the bottom: after 5.Ng5 you played Bd7 (red arrow); "
                      "the right move, Bg6, is shown immediately (teal arrow) and the line returns later in the session", True)


WRONG = ("g8", "f6")  # the example's wrong move in the main line after 7.Nf3: 7...Nf6 instead of 7...Nd7


def board_wrong():
    ck, _, _ = caro_batch1()
    ml = ck.lines[CK_MAIN]
    assert numbered(ml["san"], 12, 14) == "7.Nf3 Nd7" and ml["uci"][13] == "b8d7"
    pos = bf.position(ml["uci"][:13])
    assert pos[WRONG[0]] == "bN" and WRONG[1] not in pos  # 7...Nf6 is a legal move there
    return side_board(ml["uci"][:13], [(*WRONG, "is-wrong"), ("b8", "d7", "is-right")],
                      "A mistake in a study session, Black at the bottom: after 7.Nf3 you played Nf6 (red arrow); "
                      "the right move, Nd7, is shown immediately (arrow in your colour) and the line goes on", True)


def study_back():
    """Figure 5 of the Studying page: stepping back in the show step of the Caro-Kann main line."""
    ck, _, _ = caro_batch1()
    ml = ck.lines[CK_MAIN]
    back, now = 5, 12  # stepped back to 3...dxe4 (ply 5); played up to 6...h6, the next arrow is after 7.Nf3
    assert ml["san"][back] == "dxe4" and ml["san"][now - 1] == "h6" and ck.own_turn(back)
    moves = []
    for i in range(now):
        n = i // 2 + 1
        t = f"{n}.{ml['san'][i]}" if i % 2 == 0 else ml["san"][i]
        moves.append(f"<b>{t}</b>" if i == back else t)
    board = side_board(ml["uci"][:back], [("d5", "e4", "is-you")],
                       "Looking back in the show step, Black at the bottom: the board is back after 3.Nd2, and the arrow shows "
                       "the move you played there, dxe4", True)
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{DESIGN_TAG}<b>Session 1 · Show · {html.escape(ml["short"])}</b></div>'
            f'<div class="lx-mock-body lx-back"><div class="lx-back-board">{board}</div><div class="lx-back-side">'
            f'<p class="lx-back-state">Looking back · your move {back // 2 + 1} of {len(ck.own(CK_MAIN))}</p>'
            f'<p class="lx-rp-moves">{" ".join(moves)} …</p>'
            f'<p>The arrow shows <code>3...dxe4</code>, the move you played here a minute ago. Nothing to play: step through the moves as often as you like.</p>'
            '<div class="lx-adj-btns" aria-label="Move controls"><span class="lx-btn">⏮ Start</span><span class="lx-btn">◀ Back</span>'
            f'<span class="lx-btn">Forward ▶</span><span class="lx-btn is-primary">Return to move {now // 2 + 1}</span></div></div></div></div>')


def study_wrong():
    """Figure 6 of the Studying page: a wrong move in a study session, and its 3-step lifecycle."""
    ck, _, _ = caro_batch1()
    ml = ck.lines[CK_MAIN]
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{DESIGN_TAG}<b>Session 2 · {html.escape(ml["short"])}</b></div>'
            f'<div class="lx-mock-body lx-back"><div class="lx-back-board">{board_wrong()}</div>'
            '<div class="lx-back-side lx-st-steps">'
            '<div class="lx-st-step"><p class="lx-back-state">1 · During the line</p>'
            '<p>You played <code>7...Nf6</code> (red). The right move, <code>7...Nd7</code> (teal), is shown and played immediately, and the line continues with <code>8.h5</code>.</p></div>'
            '<div class="lx-st-step"><p class="lx-back-state">2 · When the line ends</p>'
            '<p class="lx-st-fix"><span class="lx-st-bad">7...Nf6</span> → <span class="lx-st-good">7...Nd7</span></p>'
            '<p>Every mistake in the line is recapped side by side.</p></div>'
            '<div class="lx-st-step is-retry"><p class="lx-back-state">3 · Later in this session</p>'
            '<p>Because of the mistake, this line comes back later in the session until you play it clean once from start to end.</p></div>'
            '</div></div></div>')


def line_order():
    """Figure 7 of the Studying page: contrast between default full lines (move 1 to end) and optional rewind to branch point (R15)."""
    al = opening("Alekhine Defense")
    b1, used, _, _ = al.batch1()
    ids = [s["id"] for s in b1]
    assert ids == [1005, 1008, 985, 986] and used == BATCH_CAP

    rows_data = []
    total_rew, total_full = 0, 0
    for k, lid in enumerate(ids):
        l = al.lines[lid]
        start = 0 if k == 0 else al.leaves_from(lid, ids[:k])
        own = sum(1 for i in range(start, len(l["uci"])) if al.own_turn(i))
        full_own = sum(1 for i in range(len(l["uci"])) if al.own_turn(i))
        assert own == b1[k]["cost"], (lid, own)
        total_rew += own
        total_full += full_own
        short_nm = l["short"].split(", ", 1)[-1] if ", " in l["short"] else l["short"]
        if lid == al.main:
            short_nm = "Flohr (main)"
        branch_mv = "" if not start else numbered(l["san"], start - 1, start)
        rows_data.append((k + 1, short_nm, full_own, own, full_own - own, branch_mv))
    assert total_rew == used == 15 and total_full == 28

    W, X0, MW, Y0, RH = 500, 146, 29, 54, 58  # 10 move columns: 146..436, count at 488

    def build_panel(mode):
        is_rew = mode == "rewind"
        title = "Optional setting · Rewind to branch point" if is_rew else "Default · Full lines from move 1"
        sub = f"{total_rew} moves played · board rewinds to each split" if is_rew else f"{total_full} moves played · every line from start to end"
        badge_cls = "is-opt" if is_rew else "is-def"
        svg = [
            f'<svg class="lx-svg lx-wf" viewBox="0 0 {W} 316" role="img" aria-label="{title}: {sub}">',
            *(
                [
                    '<defs><marker id="lx-rew-ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">'
                    '<path d="M0 1L9 5L0 9z" class="lx-wf-rah"/></marker></defs>'
                ]
                if is_rew
                else []
            ),
            f'<text class="lx-wf-ch" x="10" y="24">LINE</text>',
            f'<text class="lx-wf-ch" x="{X0}" y="24">MOVES 1 → 10</text>',
            f'<text class="lx-wf-ch" x="490" y="24" text-anchor="end">MOVES</text>',
        ]
        for m in range(1, 11):
            mx = X0 + (m - 1) * MW
            svg.append(f'<line class="lx-wf-grid" x1="{mx}" x2="{mx}" y1="32" y2="{Y0 + 4 * RH - 12}"/>')
            svg.append(f'<text class="lx-wf-ax" x="{mx + MW / 2:.0f}" y="44" text-anchor="middle">{m}</text>')
        svg.append(f'<line class="lx-wf-grid" x1="{X0 + 10 * MW}" x2="{X0 + 10 * MW}" y1="32" y2="{Y0 + 4 * RH - 12}"/>')

        prev_end_x, prev_y = None, None
        for idx, (num, nm, full_own, own, skip_m, branch_mv) in enumerate(rows_data):
            y = Y0 + idx * RH + 10
            bar_h = 26
            svg.append(f'<text class="lx-wf-name lx-lo-nm" x="10" y="{y + 13}">{num} · {html.escape(nm)}</text>')
            if is_rew and skip_m:
                svg.append(f'<text class="lx-wf-sub lx-lo-sub" x="10" y="{y + 28}">↺ to {html.escape(branch_mv)}</text>')
            else:
                svg.append(f'<text class="lx-wf-sub lx-lo-sub" x="10" y="{y + 28}">from move 1</text>')

            x_end = X0 + full_own * MW
            if not is_rew:
                pw = x_end - X0
                svg.append(f'<rect class="lx-wf-full" x="{X0}" y="{y}" width="{pw}" height="{bar_h}" rx="5"/>')
                svg.append(f'<text class="lx-wf-bt" x="{X0 + pw / 2:.0f}" y="{y + 17}" text-anchor="middle">1 → {full_own}</text>')
                svg.append(f'<text class="lx-wf-cnt is-def" x="490" y="{y + 17}" text-anchor="end">{full_own}</text>')
            else:
                x_start = X0 + skip_m * MW
                if skip_m:
                    # Faint trunk already on the board before rewind point
                    svg.append(f'<rect class="lx-wf-kept" x="{X0}" y="{y + 4}" width="{x_start - X0 - 3}" height="{bar_h - 8}" rx="4"/>')
                    # Curved rewind arrow from previous line's end back to this line's branch point
                    mid_y = (prev_y + bar_h + y) / 2
                    svg.append(f'<path class="lx-wf-rew" d="M{prev_end_x - 4} {prev_y + bar_h} C{prev_end_x - 4} {mid_y:.0f} {x_start} {mid_y:.0f} {x_start} {y - 2}" marker-end="url(#lx-rew-ah)"/>')
                pw = x_end - x_start
                svg.append(f'<rect class="lx-wf-play" x="{x_start}" y="{y}" width="{pw}" height="{bar_h}" rx="5"/>')
                lbl = f"{skip_m + 1}" if own == 1 else f"{skip_m + 1} → {full_own}"
                svg.append(f'<text class="lx-wf-bt" x="{x_start + pw / 2:.0f}" y="{y + 17}" text-anchor="middle">{lbl}</text>')
                if skip_m:
                    svg.append(f'<circle class="lx-wf-dot" cx="{x_start}" cy="{y + bar_h / 2:.0f}" r="4"/>')
                cnt = f"{own}" if idx == 0 else f"+{own}"
                svg.append(f'<text class="lx-wf-cnt" x="490" y="{y + 17}" text-anchor="end">{cnt}</text>')
            prev_end_x, prev_y = x_end, y

        fy = Y0 + 4 * RH + 4
        svg.append(f'<rect class="lx-wf-foot" x="10" y="{fy}" width="480" height="30" rx="7"/>')
        if not is_rew:
            svg.append(f'<text class="lx-wf-ft lx-lo-ft" x="22" y="{fy + 20}">Total: <tspan class="is-def">{total_full} moves</tspan> <tspan class="is-dim">(shared trunk reinforced each line)</tspan></text>')
        else:
            svg.append(f'<text class="lx-wf-ft lx-lo-ft" x="22" y="{fy + 20}">Total: <tspan class="is-hi">{total_rew} moves</tspan> <tspan class="is-dim">(rewinds to split, each move once)</tspan></text>')
        svg.append('</svg>')
        return (f'<div class="lx-lo-card {badge_cls}"><div class="lx-lo-head"><b>{title}</b></div>'
                f'{"".join(svg)}</div>')

    return f'<div class="lx-lo-pair">{build_panel("default")}{build_panel("rewind")}</div>'


def study_cases():
    """Figure 8 of the Studying page: three concrete weekly schedules (on time, a pause, extra practice)."""
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Mon 2"]
    W, X0, DW, Y0, RH = 1000, 210, 74, 58, 72  # 8 days: 210..802, right badge 814..986
    o = [
        f'<svg class="lx-svg lx-sc lx-wide-only" viewBox="0 0 {W} 288" role="img" '
        'aria-label="Three study schedules across Monday to next Monday. On time: Session 1 Monday, Session 2 Tuesday, Session 3 Thursday inside the recommended 4-day window, batch moves to Repeating. '
        'A pause: Session 1 Monday, Session 2 Wednesday, a four-day break, Session 3 next Monday — completed sessions still count and finish the batch. '
        'Extra practice: Session 1 Monday plus extra evening practice (saved, but Monday counts once), then Session 2 Tuesday and Session 3 Wednesday.">',
        # Shaded 4-day recommended window (Mon..Thu = 4 columns)
        f'<rect class="lx-sc-win" x="{X0 - 4}" y="38" width="{4 * DW + 8}" height="{3 * RH + 10}" rx="10"/>',
        f'<text class="lx-sc-wlab" x="{X0 + 2 * DW:.0f}" y="26" text-anchor="middle">RECOMMENDED 4-DAY WINDOW (NOT A HARD LIMIT)</text>',
        f'<text class="lx-wf-ch" x="18" y="26">SCENARIO</text>',
        f'<text class="lx-wf-ch" x="984" y="26" text-anchor="end">OUTCOME</text>',
    ]
    for i, d in enumerate(days):
        cx = X0 + i * DW + DW / 2
        o.append(f'<text class="lx-wf-ax" x="{cx:.0f}" y="54" text-anchor="middle">{d}</text>')

    def pill(row_y, col, text, cls="is-s"):
        x = X0 + col * DW + 6
        o.append(f'<rect class="lx-sc-p {cls}" x="{x}" y="{row_y + 10}" width="{DW - 12}" height="34" rx="7"/>')
        o.append(f'<text class="lx-sc-pt {cls}" x="{x + (DW - 12) / 2:.0f}" y="{row_y + 32}" text-anchor="middle">{text}</text>')

    # Row 1: On time
    y1 = Y0 + 12
    o.append(f'<text class="lx-sc-h is-ok" x="18" y="{y1 + 24}">On time</text>')
    o.append(f'<text class="lx-wf-sub" x="18" y="{y1 + 42}">3 sessions in 4 days</text>')
    for c in range(8):
        o.append(f'<rect class="lx-sc-cell" x="{X0 + c * DW + 6}" y="{y1 + 10}" width="{DW - 12}" height="34" rx="7"/>')
    pill(y1, 0, "S1")
    pill(y1, 1, "S2")
    pill(y1, 3, "S3")
    o.append(f'<rect class="lx-sc-out is-ok" x="814" y="{y1 + 8}" width="170" height="38" rx="8"/>')
    o.append(f'<text class="lx-sc-ot is-ok" x="899" y="{y1 + 31}" text-anchor="middle">→ Repeating ✓</text>')

    # Row 2: A pause
    y2 = y1 + RH
    o.append(f'<text class="lx-sc-h is-blue" x="18" y="{y2 + 24}">A pause</text>')
    o.append(f'<text class="lx-wf-sub" x="18" y="{y2 + 42}">4-day break mid-batch</text>')
    for c in range(8):
        o.append(f'<rect class="lx-sc-cell" x="{X0 + c * DW + 6}" y="{y2 + 10}" width="{DW - 12}" height="34" rx="7"/>')
    pill(y2, 0, "S1")
    pill(y2, 2, "S2")
    # Pause span across Thu..Sun (cols 3..6)
    px = X0 + 3 * DW + 6
    pw = 4 * DW - 12
    o.append(f'<rect class="lx-sc-pause" x="{px}" y="{y2 + 13}" width="{pw}" height="28" rx="6"/>')
    o.append(f'<text class="lx-sc-paut" x="{px + pw / 2:.0f}" y="{y2 + 31}" text-anchor="middle">pause · S1 &amp; S2 still count</text>')
    pill(y2, 7, "S3", "is-blue")
    o.append(f'<rect class="lx-sc-out is-ok" x="814" y="{y2 + 8}" width="170" height="38" rx="8"/>')
    o.append(f'<text class="lx-sc-ot is-ok" x="899" y="{y2 + 31}" text-anchor="middle">→ Repeating ✓</text>')

    # Row 3: Extra practice
    y3 = y2 + RH
    o.append(f'<text class="lx-sc-h is-warn" x="18" y="{y3 + 24}">Extra practice</text>')
    o.append(f'<text class="lx-wf-sub" x="18" y="{y3 + 42}">2 runs on Monday</text>')
    for c in range(8):
        o.append(f'<rect class="lx-sc-cell" x="{X0 + c * DW + 6}" y="{y3 + 10}" width="{DW - 12}" height="34" rx="7"/>')
    pill(y3, 0, "S1 +1", "is-warn")
    pill(y3, 1, "S2")
    pill(y3, 2, "S3")
    o.append(f'<rect class="lx-sc-out is-warn" x="814" y="{y3 + 8}" width="170" height="38" rx="8"/>')
    o.append(f'<text class="lx-sc-ot is-warn" x="899" y="{y3 + 31}" text-anchor="middle">Mon counts once</text>')

    o.append('</svg>')
    narrow = (
        '<ol class="lx-narrow-list">'
        '<li><b>On time</b><span>Session 1 Mon, Session 2 Tue, Session 3 Thu — inside the recommended 4 days, moves to Repeating</span></li>'
        '<li><b>A pause</b><span>Session 1 Mon, Session 2 Wed, break Thu–Sun, Session 3 next Mon — S1 &amp; S2 still count, nothing is lost</span></li>'
        '<li><b>Extra practice</b><span>Session 1 Mon + extra evening run — extra practice is saved, but Monday counts once; S2 &amp; S3 still need later days</span></li>'
        '</ol>'
    )
    return "".join(o) + narrow


def study_saved():
    """Figure 8 of the Studying page: study moves are saved but do not set the line's memory (R16, R17)."""
    box = lambda x, y, w, h, t, s, cls="": (f'<rect class="lx-sv-box{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/>'
                                            f'<text class="lx-sv-t{cls}" x="{x + 20}" y="{y + 36}">{t}</text>'
                                            + "".join(f'<text class="lx-sv-s" x="{x + 20}" y="{y + 64 + 24 * k}">{r}</text>' for k, r in enumerate(s)))
    o = ['<svg class="lx-svg" viewBox="0 0 1000 330" role="img" aria-label="Study sessions 1 to 3 save every move to the practice '
         'record. They do not reach the scheduler: the line\'s memory is set by its first review in Repeating, which the scheduler '
         'uses to plan the next review.">',
         '<defs><marker id="lx-sv-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0 0L10 5L0 10z" class="lx-sv-head"/></marker></defs>',
         box(10, 20, 330, 120, "Study sessions 1 to 3", ["Learning: show, less help, alone,", "then from memory"]),
         box(630, 20, 360, 120, "Practice record", ["every move, right or wrong, its time,", "batch, session and step"]),
         box(10, 190, 330, 120, "First review in Repeating", ["after the batch has finished", "studying"], " is-rep"),
         box(630, 190, 360, 120, "Scheduler: the line's memory", ["sets when each review", "of the line is due"], " is-rep"),
         '<path class="lx-sv-a" d="M340 80H622" marker-end="url(#lx-sv-ah)"/><text class="lx-sv-l" x="482" y="66" text-anchor="middle">every move saved</text>',
         '<path class="lx-sv-a is-no" d="M340 118C470 130 500 200 622 230"/><text class="lx-sv-x" x="488" y="176" text-anchor="middle">✕</text>'
         '<text class="lx-sv-l" x="560" y="160" text-anchor="middle">not used</text>',
         '<path class="lx-sv-a is-rep" d="M340 262H622" marker-end="url(#lx-sv-ah)"/><text class="lx-sv-l" x="482" y="292" text-anchor="middle">sets its starting memory</text>',
         "</svg>"]
    narrow = ('<ol class="lx-narrow-list"><li><b>Study sessions 1 to 3</b><span>every move saved to the practice record, '
              'right or wrong, with its time, batch, session and step; not used by the scheduler</span></li>'
              "<li><b>First review in Repeating</b><span>after the batch has finished studying; it sets the line's "
              'starting memory, from which the scheduler plans each review</span></li></ol>')
    return "".join(o).replace('class="lx-svg"', 'class="lx-svg lx-wide-only"', 1) + narrow

# ---------------------------------------------------------------- Your repertoire: the example repertoire (design)

# Repertoire record (docs/topics/learning-repertoire/learning-repertoire.md). The example: learning-repertoire/evidence/
# repertoire_example.json holds the reviews that the app's MLEngine (shipped weights, fuzz off) schedules for batch 1 of
# the Alekhine Defense and of the Ruy Lopez, and each line's pass chance today (day 19); repertoire_example.py says
# how. This script checks the lines and their own-move counts against the rebuilt catalog and recomputes every pass
# chance with the app's formulas before drawing it. Colours: Repeating `secondary`, study and batches neutral.

REP_EXAMPLE = TOPICS / "learning-repertoire/evidence/repertoire_example.json"
REP_OPENINGS = ["Alekhine Defense", "Caro-Kann Defense", "Ruy Lopez"]  # the order of the cards in Figure 1


def rep_example():
    """The example's lines, checked: {line id: line} with pass chance `pc` in percent, and the example itself."""
    ex = json.loads(REP_EXAMPLE.read_text(encoding="utf-8"))
    with open(WEIGHTS_FILE, encoding="utf-8-sig", newline="") as f:
        w = [float(v) for v in next(csv.DictReader(f)).values()]
    assert ex["weights"] == w, "repertoire_example.json is out of date: run repertoire_example.py"
    assert ex["fuzz"] is False and ex["today"] == 19 and ex["fails_to_restudy"] == 2
    assert ex["retry_chance"] == ml_engine.RETRY_CHANCE and ex["target_pass"] == ml_engine.TARGET_PASS
    model = types.SimpleNamespace(decay=w[20])
    T = ex["today"]
    batch1 = {}
    for name in ("Alekhine Defense", "Ruy Lopez"):
        o = opening(name)
        b1, _, _, _ = o.batch1()
        batch1[name] = [s["id"] for s in b1]
    assert batch1 == {"Alekhine Defense": [1005, 1008, 985, 986], "Ruy Lopez": [2854, 2851]}
    lines = {}
    for l in ex["lines"]:
        o = opening(l["opening"])
        assert l["line_id"] in batch1[l["opening"]] and l["moves"] == len(o.own(l["line_id"])), l["line_id"]
        rv = l["reviews"]
        assert rv[0]["day"] == l["first_day"] and all(a["next_day"] == b["day"] for a, b in zip(rv, rv[1:])) and rv[-1]["day"] < T
        r = ml_engine.MLEngine.recall_after(model, rv[-1]["stability"], T - rv[-1]["day"])
        p = ml_engine.p_pass(r, l["moves"])
        assert abs(p - l["pass_today"]) < 1e-9
        relearn = [x["grade"] for x in rv[-2:]] == ["Again", "Again"]
        assert l["to_relearn"] == relearn and l["due_today"] == (not relearn and rv[-1]["next_day"] <= T)
        lines[l["line_id"]] = dict(l, pc=round(100 * p), name=o.lines[l["line_id"]]["short"], o=o)
    assert {k: v["pc"] for k, v in lines.items()} == {1005: 90, 1008: 90, 986: 96, 985: 20, 2854: 92, 2851: 91}
    assert [k for k, v in lines.items() if v["due_today"]] == [1005, 1008] and [k for k, v in lines.items() if v["to_relearn"]] == [985]
    assert T - lines[986]["reviews"][-1]["day"] == 4  # the page: the Voronezh, reviewed four days ago
    kar = lines[985]["reviews"]
    assert [(x["day"], x["grade"]) for x in kar] == [(0, "Good"), (1, "Good"), (2, "Good"), (4, "Good"), (7, "Good"), (12, "Again"), (13, "Again")]
    assert [lines[k]["reviews"][-1]["next_day"] for k in (2854, 2851)] == [21, 20] and ex["study"]["session_1_day"] == T - 1
    return ex, lines


def rep_bar(segs, label):
    return f'<div class="lx-rp-bar" role="img" aria-label="{label}">' + "".join(f'<i class="is-{k}"></i>' for k in segs) + "</div>"


def rep_cards():
    """The three cards of the example, most urgent first: (opening, chip kind, chip, text, bar, bar label, button, primary)."""
    ex, lines = rep_example()
    al = [v for v in lines.values() if v["opening"] == "Alekhine Defense"]
    it = [v for v in lines.values() if v["opening"] == "Ruy Lopez"]
    due = sum(v["due_today"] for v in al)
    rl = sum(v["to_relearn"] for v in al)
    nxt = min(v["reviews"][-1]["next_day"] for v in it) - ex["today"]
    assert (len(al), due, rl, len(it), nxt) == (4, 2, 1, 2, 1)
    ck, b1, _ = caro_batch1()
    return [
        ("Alekhine Defense", "rep", "In Repeating", f"{len(al)} lines learned · {due} reviews due today · {rl} line to relearn",
         "rl", "Batch 1 learned and in Repeating; the rest not learned yet", "Review opening", True),
        ("Caro-Kann Defense", "study", "In study", f"Batch 1 · {len(b1)} lines · study session 2 of 3 today",
         "sl", "Batch 1 in study; the rest not learned yet", "Start session 2", True),
        ("Ruy Lopez", "rep", "In Repeating", f"{len(it)} lines learned · next review tomorrow",
         "rl", "Batch 1 learned and in Repeating; the rest not learned yet", "Review opening", False),
    ]


def rep_card(card, pins=False):
    name, kind, chip, text, _segs, _barlabel, button, primary = card
    o = opening(name)
    uci, san = family_start(o)
    pin = (lambda n, cls="": f'<span class="lx-rp-pin{cls}" aria-hidden="true">{n}</span>') if pins else (lambda n, cls="": "")
    board = rep_board(o, uci, f"{name} where it starts, {san}, seen from {side_name(o)}")
    return (f'<div class="lx-rp-card is-{kind}{" has-pins" if pins else ""}"><div class="lx-rp-thumb">{board}{pin(1, " is-left")}</div><div class="lx-rp-cbody">'
            f'<div class="lx-rp-ctop"><b>{html.escape(name)}</b><span class="lx-side is-{side_name(o).lower()}">{side_name(o)}</span>{pin(2)}</div>'
            f'<div class="lx-rp-row"><span class="lx-chip is-{kind}">{chip}</span>{pin(3)}</div>'
            f'<p class="lx-rp-cline">{text}</p>'
            f'<div class="lx-rp-row lx-rp-cfoot"><span class="lx-btn{" is-primary" if primary else ""}">{button}</span>'
            f'<span class="lx-btn is-lines">Show lines</span>{pin(4)}</div></div></div>')


def rep_home():
    ex, lines = rep_example()
    cards = rep_cards()
    assert [c[0] for c in cards] == REP_OPENINGS
    al_due = [v for v in lines.values() if v["opening"] == "Alekhine Defense" and v["due_today"]]
    rl = next(v for v in lines.values() if v["to_relearn"])
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{DESIGN_TAG}<b>Repertoire</b></div><div class="lx-mock-body">'
            '<div class="lx-rp-today">'
            '<div class="lx-rp-tile"><span>Study today</span><b>1 session</b><small>Caro-Kann Defense, session 2 of 3</small></div>'
            f'<div class="lx-rp-tile is-r"><span>To review</span><b>1 opening</b><small>Alekhine Defense, {len(al_due)} lines due</small></div>'
            f'<div class="lx-rp-tile"><span>To relearn</span><b>1 line</b><small>Alekhine Defense, {html.escape(rl["name"])}</small></div></div>'
            '<div class="lx-rp-grid">' + "".join(rep_card(c) for c in cards)
            + '<div class="lx-rp-add"><b>+ Start an opening</b><small>Pick an opening, then check its first batch</small></div></div></div></div>')


def rep_card_parts():
    o = opening("Alekhine Defense")
    _, san = family_start(o)
    return ('<div class="lx-rp-anat"><div class="lx-rp-anat-card">' + rep_card(rep_cards()[0], pins=True) + '</div><ol class="lx-rp-anat-list">'
            f'<li><b>Where the opening starts.</b> The board shows its first moves, <code>{san}</code>, turned so that your pieces are at the bottom.</li>'
            f'<li><b>Its name and the side you play.</b> You play an opening from the side that chooses it: {side_name(o)} for the {o.name}.</li>'
            '<li><b>What is happening now.</b> One label: <span class="lx-chip is-study">In study</span> or '
            '<span class="lx-chip is-rep">In Repeating</span>, followed by a short summary line.</li>'
            '<li><b>What you can do.</b> One main button: review the opening or start the next study session. Next to it, '
            '<span class="lx-btn is-lines">Show lines</span> opens the opening\'s lines, shown in the next figure.</li></ol></div>')


def rep_tree_nodes(o, learned):
    """The Show lines tree: a node at every catalog split on the learned lines, the learned lines as leaves, and one grey
    stub for each opponent move off them (with its number of lines) and one for the player's other moves at a split."""
    start, _ = family_start(o)
    nodes = []
    through = lambda p: [l for l in o.lines.values() if tuple(l["uci"][:len(p)]) == p]
    on_learned = lambda p: any(tuple(o.lines[i]["uci"][:len(p)]) == p for i in learned)

    def edge_label(p, end):
        l = through(end)[0]
        if o.own_turn(len(p)):
            return "your move"
        opp = [numbered(l["san"], i, i + 1) for i in range(len(p), len(end)) if not o.own_turn(i)]
        k = 1 if tuple(l["uci"]) == end else 2  # a branch that ends in a line shows its first move only
        return " ".join(opp[:k]) + (" …" if len(opp) > k else "")

    def add(p, parent, depth, label):
        q = p
        while len(o.kids.get(q, [])) == 1 and q not in o.ends:
            q = q + (o.kids[q][0],)
        leaf = [i for i in learned if tuple(o.lines[i]["uci"]) == q]
        n = dict(id=len(nodes), parent=parent, depth=depth, label=label, prefix=q, line=leaf[0] if leaf else None, stub=None)
        nodes.append(n)
        if leaf:
            assert not o.kids.get(q), "a learned line ends where the catalog goes on"
            return
        others = []
        for m in o.order(q):
            c = q + (m,)
            if on_learned(c):
                ends = c
                while len(o.kids.get(ends, [])) == 1 and ends not in o.ends:
                    ends = ends + (o.kids[ends][0],)
                add(c, n["id"], depth + 1, edge_label(q, ends))
            elif o.own_turn(len(q)):
                others.append(m)
            else:
                k = len(through(c))
                nodes.append(dict(id=len(nodes), parent=n["id"], depth=depth + 1, prefix=c, line=None,
                                  stub=f"{numbered(through(c)[0]['san'], len(q), len(q) + 1)} · {k} line{'s' if k > 1 else ''}"))
        if others:
            k = sum(len(through(q + (m,))) for m in others)
            nodes.append(dict(id=len(nodes), parent=n["id"], depth=depth + 1, prefix=q, line=None,
                              stub=f"another move of yours · {k} line{'s' if k > 1 else ''}"))
    add(tuple(start), None, 0, "")
    return nodes, start


def rep_opening():
    """Figure 3 of the Repertoire page: Caro-Kann Show lines tree mockup (sample pass chances on real catalog lines)."""
    o = opening("Caro-Kann Defense")
    (b1, _), (b2, _) = o.batches()[:2]
    assert [s["id"] for s in b1] == [1193, 1191] and [s["id"] for s in b2][:2] == [1122, 1135] and o.main == 1193
    assert [o.lines[i]["short"] for i in (1193, 1191, 1122, 1135)] == [
        "Classical, Lobron System", "Martian Gambit", "Advance, Botvinnik-Carls Defense", "Maróczy, Maróczy Gambit"]
    assert [numbered(o.lines[i]["san"], 4, 5) for i in (1122, 1135)] == ["3.e5", "3.f3"]
    rep_tree = (
        '<svg class="lx-rp-tree lx-rp-old" viewBox="0 0 760 300" role="img" aria-label="The Caro-Kann as a tree of what you have learned: '
        'after 1.e4 c6 2.d4 d5, the main line through 3.Nd2 and the Martian Gambit were batch 1, and the Botvinnik-Carls Defense after 3.e5 and the Maróczy Gambit after 3.f3 come from batch 2, all learned; '
        'each learned line shows its pass chance today: Classical, the main line, 94%, Martian Gambit 91%, Botvinnik-Carls 58%, Maróczy Gambit 83%. '
        'White\'s other third and second moves are not learned yet. The Botvinnik-Carls line has been tapped and shows a small menu '
        'with its pass chance, a note that it failed in the last two reviews, and one button, Relearn">'
        '<g class="lx-rp-e is-r"><path d="M40 150 L150 150"/><path d="M150 150 C 200 150 200 70 250 70"/>'
        '<path d="M250 70 C 295 70 295 40 335 40"/><path d="M250 70 C 295 70 295 95 335 95"/></g>'
        '<g class="lx-rp-e is-r2"><path d="M150 150 C 230 150 230 135 335 135"/>'
        '<path d="M150 150 C 230 150 230 175 335 175"/></g>'
        '<g class="lx-rp-e is-l"><path d="M150 150 C 200 150 200 225 250 225"/><path d="M250 225 L335 225"/>'
        '<path d="M40 150 C 90 150 90 275 150 275"/><path d="M150 275 L250 275"/></g>'
        '<g class="lx-rp-dots"><circle cx="40" cy="150" r="7"/><circle cx="150" cy="150" r="7"/><circle cx="250" cy="70" r="7"/>'
        '<circle cx="250" cy="225" r="6"/><circle cx="150" cy="275" r="6"/></g>'
        '<text class="lx-rp-tt" x="44" y="128" text-anchor="middle">1.e4 c6</text>'
        '<text class="lx-rp-tt" x="140" y="128" text-anchor="middle">2.d4 d5</text>'
        '<text class="lx-rp-tt" x="218" y="60" text-anchor="end">3.Nd2</text>'
        '<text class="lx-rp-tt" x="326" y="128" text-anchor="end">3.e5</text>'
        '<text class="lx-rp-tt" x="326" y="194" text-anchor="end">3.f3</text>'
        '<text class="lx-rp-tt is-l" x="250" y="250" text-anchor="middle">3.exd5 …</text>'
        '<text class="lx-rp-pch" x="347" y="16">% = pass chance today</text>'
        '<text class="lx-rp-tn is-r" x="347" y="45">Classical, main line <tspan class="lx-rp-pc">94%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
        '<text class="lx-rp-tn is-r" x="347" y="100">Martian Gambit <tspan class="lx-rp-pc">91%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
        '<text class="lx-rp-tn is-r is-on" x="347" y="140">Botvinnik-Carls <tspan class="lx-rp-pc is-low">58%</tspan> <tspan class="lx-rp-dd">▴</tspan></text>'
        '<text class="lx-rp-tn is-r" x="347" y="180">Maróczy Gambit <tspan class="lx-rp-pc">83%</tspan> <tspan class="lx-rp-dd">▾</tspan></text>'
        '<text class="lx-rp-tn is-l" x="347" y="230">Exchange and others · not learned yet</text>'
        '<text class="lx-rp-tn is-l" x="262" y="280">2.c4, 2.Nf3, 2.Nc3 … · not learned yet</text>'
        '<g class="lx-rp-pop"><path class="lx-rp-popbox" d="M554 112h188a10 10 0 0 1 10 10v74a10 10 0 0 1-10 10h-188a10 10 0 0 1-10-10v-50l-10-10 10-10v-4a10 10 0 0 1 10-10z"/>'
        '<text class="lx-rp-pt" x="558" y="136">Botvinnik-Carls</text><text class="lx-rp-pc is-low lx-rp-pbig" x="740" y="136" text-anchor="end">58%</text>'
        '<text class="lx-rp-ps" x="558" y="156">Failed in the last two reviews</text>'
        '<rect class="lx-rp-pb is-primary" x="558" y="166" width="180" height="30" rx="15"/><text class="lx-rp-pbt is-primary" x="648" y="186" text-anchor="middle">Relearn</text></g></svg>'
    )
    rep_lines = [
        ("Classical, main line", 94, False),
        ("Martian Gambit", 91, False),
        ("Maróczy Gambit", 83, False),
        ("Botvinnik-Carls", 58, True),
    ]
    narrow = '<ol class="lx-rp-lines">' + "".join(
        f'<li><b>{n}</b><span class="lx-rp-pcn">{pc}%</span>'
        f'<small>{"failed in the last two reviews · Relearn" if rl else "in Repeating"}</small></li>'
        for n, pc, rl in rep_lines) + "</ol>"
    return (f'<div class="lx-mock"><div class="lx-mock-bar">{DESIGN_TAG}<b>Caro-Kann Defense · you play Black</b></div>'
            f'<div class="lx-mock-body">{rep_tree}{narrow}'
            '<div class="lx-adj-btns"><span class="lx-btn is-primary">Review opening</span>'
            '<span class="lx-btn">Learn a new batch</span></div></div></div>')


def rep_relearn():
    """Figure 4 of the Repertoire page: the two ways to relearn a line, with the example's Exchange, Karpov."""
    ex, lines = rep_example()
    k = lines[985]
    rv = k["reviews"]
    good = [x["day"] for x in rv if x["grade"] == "Good"]
    a1, a2 = [x["day"] for x in rv if x["grade"] == "Again"]
    step = lambda n, t, s, cls="": f'<li class="{cls}"><span class="lx-rl-n">{n}</span><b>{t}</b><small>{s}</small></li>'
    forced = ('<ol class="lx-rl-steps">'
              + step(1, f"Days {good[0]} to {good[-1]}", f"{len(good)} reviews passed")
              + step(2, f"Day {a1}", "a review failed")
              + step(3, f"Day {a2}", "failed again: 2 in a row")
              + step(4, "To relearn", f"listed on the Repertoire screen; reviews pause. Pass chance today: {k['pc']}%")
              + step(5, "Relearn session", "show, less help, alone; recorded; the count of failed reviews goes back to 0")
              + step(6, "Back in Repeating", "the next review is planned as for a newly studied line", "is-rep") + "</ol>")
    own = ('<ol class="lx-rl-steps">'
           + step(1, "Any learned line, any time", "tap it in Show lines, then Relearn")
           + step(2, "The same short session", "show, less help, alone")
           + step(3, "Nothing recorded", "the line's due day and memory stay as they were") + "</ol>")
    return (f'<div class="bs-grid g2 lx-rl"><div><span class="lx-tag">After 2 failed reviews in a row · {html.escape(k["name"])}</span>{forced}</div>'
            f'<div><span class="lx-tag">When you choose to relearn</span>{own}</div></div>')


# ---------------------------------------------------------------- Repeating page: the worked example

# repeating-redesign/evidence/repeating_example.json continues the Repertoire example (same player, same lines):
# day 19 the Alekhine Defense is reviewed, day 21 the Ruy Lopez. Its grades come from the app's grading function
# and its days from the app's scheduler (repeating_example.py says how); this script checks the example against
# the Repertoire example, the catalog and the app's formulas, and asserts every number the Repeating page states.
RV_EXAMPLE = TOPICS / "repeating-redesign/evidence/repeating_example.json"
FORGET_PASS = 0.6  # Repeating record, section 9


def rv_example():
    """The Repeating example, checked: (example, {line id: line}, pass chance pc(line, stability, days))."""
    ex = json.loads(RV_EXAMPLE.read_text(encoding="utf-8"))
    rex, rlines = rep_example()
    with open(WEIGHTS_FILE, encoding="utf-8-sig", newline="") as f:
        w = [float(v) for v in next(csv.DictReader(f)).values()]
    assert ex["weights"] == w == rex["weights"], "repeating_example.json is out of date: run repeating_example.py"
    assert ex["fuzz"] is False and ex["forget_pass"] == FORGET_PASS and ex["target_pass"] == ml_engine.TARGET_PASS == 0.9
    assert ex["retry_chance"] == ml_engine.RETRY_CHANCE
    model = types.SimpleNamespace(decay=w[20])
    pc = lambda l, s, t: ml_engine.p_pass(ml_engine.MLEngine.recall_after(model, s, t), l["moves"])
    # the tie-break walk orders are batch 1 of the Batching record, as the Repertoire example checks
    assert ex["walk"] == {"Alekhine Defense": [1005, 1008, 986, 985], "Ruy Lopez": [2854, 2851]}
    lines = {}
    for k, l in ex["lines"].items():
        lid = int(k)
        r = rlines[lid]
        o = r["o"]
        assert l["moves"] == r["moves"] and l["uci"] == o.lines[lid]["uci"] and l["to_relearn"] == r["to_relearn"]
        assert [(h["day"], h["grade"]) for h in l["history"][:len(r["reviews"])]] == [(x["day"], x["grade"]) for x in r["reviews"]]
        for rv in l["reviews"]:
            d = rv["details"]
            assert (d["grade"], d["moves"], d["limit"]) == (rv["grade"], l["moves"], ml_engine.mistake_limit(l["moves"]))
            assert d["mistakes"] == len(rv["mistakes"]) and d["ended"] == "finished"
            assert rv["new_moves"] == list(range(rv["start_move"], l["moves"] + 1))
        if l["reviews"]:
            last = l["reviews"][-1]
            # the next review comes when the pass chance has fallen to about 0.9 (whole days)
            assert abs(pc(l, last["stability"], last["next_day"] - last["day"]) - l["pass_at_next"]) < 1e-9
            assert 0.89 <= l["pass_at_next"] <= 0.91 and pc(l, last["stability"], last["next_day"] - last["day"] - 1) > 0.9
            # the forgetting date: the first whole day the pass chance is below 0.6
            t = l["forget_day"] - last["day"]
            assert pc(l, last["stability"], t) < FORGET_PASS <= pc(l, last["stability"], t - 1)
        if not l["to_relearn"]:
            # every line on the calendar: due at a pass chance of 89% to 91%, forgotten on the first day below 60%
            assert 0.89 <= l["pass_at_next"] <= 0.91 and l["pass_at_forget"] < FORGET_PASS, lid
        lines[lid] = dict(l, name=r["name"], o=o, short=o.lines[lid]["short"])
    d19, d21 = ex["days"]
    st = lambda d, lid: d["status"][str(lid)]
    # day 19: the Repertoire page's today; Alekhine first, its two due lines tie at 90.2% and go in walk order
    assert d19["day"] == rex["today"] == 19 and d19["opening_order"] == ["Alekhine Defense"] and d19["line_order"] == [1005, 1008]
    assert st(d19, 1005)["pass"] == st(d19, 1008)["pass"] and round(100 * st(d19, 1005)["pass"], 1) == 90.2
    assert all(abs(st(d19, lid)["pass"] - rlines[lid]["pass_today"]) < 1e-12 for lid in rlines)
    assert st(d19, 985)["to_relearn"] and not st(d19, 985)["due"]
    # day 21: Ruy Lopez; 2851 (89.0%) before 2854 (89.8%), the reverse of the walk order
    assert d21["day"] == 21 and d21["opening_order"] == ["Ruy Lopez"] and d21["line_order"] == [2851, 2854]
    assert [round(100 * st(d21, lid)["pass"], 1) for lid in (2851, 2854)] == [89.0, 89.8]
    assert [round(100 * st(d21, lid)["pass"], 1) for lid in (1005, 1008, 986)] == [99.0, 99.0, 94.6]
    y2 = lines[2851]
    assert round(100 * y2["pass_at_next"], 1) == 89.8  # Figure 1: 89.8% on day 33, 90.5% the day before
    assert round(100 * pc(y2, y2["reviews"][-1]["stability"], y2["next_day"] - 1 - y2["reviews"][-1]["day"]), 1) == 90.5
    a, b = lines[1005]["reviews"][0], lines[1008]["reviews"][0]
    assert (a["start_move"], b["start_move"], b["new_moves"], a["grade"], b["grade"]) == (1, 5, [5], "Good", "Good")
    assert a["details"]["mean_ms"] == 2300 and b["details"]["mean_ms"] is None and b["details"]["band"] == "normal"
    y, p = lines[2851]["reviews"][0], lines[2854]["reviews"][0]
    assert y["mistakes"] == [{"move": 9, "played": "d2d4"}] and y["details"]["mistakes"] == 1 and y["details"]["limit"] == 2
    assert (y["grade"], y["details"]["band"], y["details"]["mean_ms"]) == ("Good", "normal", 2417)
    assert (p["start_move"], p["grade"], p["details"]["mistakes"], p["details"]["mean_ms"]) == (9, "Good", 0, 2050)
    # the shared moves: 2854 shares its first 12 moves of yours with 2851; the mistake at move 9 makes it start there
    o = lines[2851]["o"]
    shared = sum(1 for i in range(len(o.lines[2854]["uci"])) if o.lines[2854]["uci"][:i + 1] == o.lines[2851]["uci"][:i + 1] and o.own_turn(i))
    assert shared == 12
    assert [(l["next_day"], l["forget_day"]) for l in (lines[1005], lines[1008], lines[986], lines[2851], lines[2854])] == \
        [(44, 243), (44, 243), (27, 94), (33, 94), (34, 102)]
    # longer lines come back sooner: after Good on days 19 and 21, a 5-move line with stability 85.7 days returns in
    # 25 days, a 14-move line with stability 123.9 days in 12
    gap = lambda lid: lines[lid]["next_day"] - lines[lid]["reviews"][-1]["day"]
    stab = lambda lid: round(lines[lid]["reviews"][-1]["stability"], 1)
    assert (gap(1005), stab(1005), gap(2851), stab(2851), gap(2854), stab(2854)) == (25, 85.7, 12, 123.9, 13, 123.9)
    # the forgetting date comes 61 (2851) to 199 (1005, 1008) days after the review date: "more than two months"
    spans = {lid: l["forget_day"] - l["next_day"] for lid, l in lines.items() if not l["to_relearn"]}
    assert min(spans.values()) == spans[2851] == 61 and max(spans.values()) == spans[1005] == spans[1008] == 199
    assert ex["calendar"] == {"Alekhine Defense": {"review_day": 27, "forget_day": 94}, "Ruy Lopez": {"review_day": 33, "forget_day": 94}}
    return ex, lines, pc


def rv_due_forget():
    """Figure 1 of the Repeating page: one line's pass chance after a review, its review date and forgetting date."""
    ex, lines, pc = rv_example()
    l = lines[2851]
    last = l["reviews"][-1]
    d0, nd, fd = last["day"], l["next_day"], l["forget_day"]
    s = last["stability"]
    end = 110
    W, H = 1000, 330
    L, R, T, B = 90, 970, 30, 250
    X = lambda d: L + (R - L) * (d - d0) / (end - d0)
    Y = lambda q: B - (B - T) * (q - 0.4) / 0.6
    o = [f'<svg class="lx-chart lx-rv-due" viewBox="0 0 {W} {H}" role="img" aria-label="The pass chance of the Ruy Lopez, '
         f'Chigorin, Yugoslav System after its review on day {d0}: it is due again on day {nd}, the first whole day its pass chance '
         f'is at or below 90% ({100 * l["pass_at_next"]:.1f}%), and if it is never reviewed it falls below 60% on day {fd}, its forgetting date.">']
    for q, lab in [(1, "100%"), (0.4, "40%")]:
        o.append(f'<line class="lx-grid-l" x1="{L}" x2="{R}" y1="{Y(q):.0f}" y2="{Y(q):.0f}"/>'
                 f'<text class="lx-ax" x="{L - 10}" y="{Y(q) + 6:.0f}" text-anchor="end">{lab}</text>')
    o.append(f'<line class="lx-mem-target" x1="{L}" x2="{R}" y1="{Y(0.9):.0f}" y2="{Y(0.9):.0f}"/>'
             f'<text class="lx-ax is-target" x="{L - 10}" y="{Y(0.9) + 6:.0f}" text-anchor="end">90%</text>'
             f'<line class="lx-rv-forget" x1="{L}" x2="{R}" y1="{Y(FORGET_PASS):.0f}" y2="{Y(FORGET_PASS):.0f}"/>'
             f'<text class="lx-ax is-forget" x="{L - 10}" y="{Y(FORGET_PASS) + 6:.0f}" text-anchor="end">60%</text>')
    for d in range(d0 - d0 % 10 + 10, end + 1, 10):
        o.append(f'<text class="lx-ax" x="{X(d):.0f}" y="{B + 28}" text-anchor="middle">{d}</text>')
    o.append(f'<text class="lx-ax-title" x="{(L + R) / 2:.0f}" y="{B + 62}" text-anchor="middle">day</text>'
             f'<text class="lx-ax-title" x="24" y="{(T + B) / 2:.0f}" transform="rotate(-90 24 {(T + B) / 2:.0f})" text-anchor="middle">pass chance</text>')
    assert min(pc(l, s, end - d0), 1) > 0.4  # the curve stays inside the 40% to 100% window
    pts = " ".join(f"{X(d0 + (end - d0) * i / 300):.1f},{Y(pc(l, s, (end - d0) * i / 300)):.1f}" for i in range(301))
    o.append(f'<polyline class="lx-curve is-rep" points="{pts}"/>')
    o.append(f'<circle class="lx-mem-r" cx="{X(d0):.1f}" cy="{Y(1):.1f}" r="8"/>'
             f'<text class="lx-mem-lab" x="{X(d0) + 14:.0f}" y="{Y(1) - 12:.0f}">review, day {d0}</text>')
    yn, yf = Y(pc(l, s, nd - d0)), Y(pc(l, s, fd - d0))
    o.append(f'<line class="lx-rv-drop is-due" x1="{X(nd):.1f}" x2="{X(nd):.1f}" y1="{yn:.1f}" y2="{B}"/>'
             f'<circle class="lx-rv-pt is-due" cx="{X(nd):.1f}" cy="{yn:.1f}" r="8"/>'
             f'<text class="lx-rv-lab is-due" x="{X(nd) + 14:.0f}" y="{B - 112}">review date: day {nd}</text>'
             f'<text class="lx-rv-sub" x="{X(nd) + 14:.0f}" y="{B - 88}">due: pass chance {100 * l["pass_at_next"]:.1f}%</text>')
    o.append(f'<line class="lx-rv-drop is-forget" x1="{X(fd):.1f}" x2="{X(fd):.1f}" y1="{yf:.1f}" y2="{B}"/>'
             f'<circle class="lx-rv-pt is-forget" cx="{X(fd):.1f}" cy="{yf:.1f}" r="8"/>'
             f'<text class="lx-rv-lab is-forget" x="{X(fd) - 14:.0f}" y="{yf + 30:.0f}" text-anchor="end">forgetting date: day {fd}</text>'
             f'<text class="lx-rv-sub" x="{X(fd) - 14:.0f}" y="{yf + 54:.0f}" text-anchor="end">below 60% if never reviewed</text>')
    o.append("</svg>")
    return ('<div class="lx-graph-wrap">' + "".join(o) + "</div>"
            + legend([("is-mem-r", "review"), ("is-mem-rep", "pass chance if never reviewed again"),
                      ("is-mem-target", "90%: due"), ("is-rv-forget", "60%: likely forgotten")]))


def _rv_pct(q):
    return f"{100 * q:.1f}%"


_RV_IDS = [0]


def _svg(w, h, label, body, cls=""):
    """A Repeating figure: one SVG, wide enough to fill a slide face and a chapter alike. A page may show a figure
    twice (on a chapter's slide face and in the chapter), so each drawing numbers its arrow marker: ids stay unique."""
    _RV_IDS[0] += 1
    body = [x.replace("rv-head\"", f"rv-head-{_RV_IDS[0]}\"").replace("url(#rv-head)", f"url(#rv-head-{_RV_IDS[0]})") for x in body]
    return (f'<div class="lx-graph-wrap"><svg class="lx-chart lx-rv {cls}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{html.escape(label)}">{"".join(body)}</svg></div>')


def _t(x, y, text, cls="rv-b", anchor="start"):
    return f'<text class="{cls}" x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}">{html.escape(str(text))}</text>'


def _box(x, y, w, h, cls="rv-box", rx=12):
    return f'<rect class="{cls}" x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}"/>'


def _arrow(d, cls="rv-arr"):
    return f'<path class="{cls}" d="{d}" marker-end="url(#rv-head)"/>'


_RV_DEFS = ('<defs><marker id="rv-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path class="rv-head" d="M0,0 L10,5 L0,10 z"/></marker></defs>')


# ---------------------------------------------------------------- overview page

def rv_loop():
    """How does Repeating mode work?, Figure 1: the loop every learned line goes round."""
    b = [_RV_DEFS]
    b += [_box(20, 40, 190, 92), _t(115, 78, "Learning", "rv-h", "middle"), _t(115, 108, "study the batch", "rv-s", "middle")]
    b += [_box(270, 40, 200, 92, "rv-box is-rep"), _t(370, 78, "Due", "rv-h is-rep", "middle"),
          _t(370, 108, "pass chance 90%", "rv-s", "middle")]
    b += [_box(530, 40, 190, 92, "rv-box is-rep"), _t(625, 78, "Review", "rv-h is-rep", "middle"),
          _t(625, 108, "no help", "rv-s", "middle")]
    b += [_arrow("M210,86 L266,86"), _arrow("M470,86 L526,86")]
    outs = [(30, "Passed", "Hard, Good or Easy", "is-rep"), (150, "Failed once", "Again", "is-warn"),
            (270, "Failed twice", "Again twice in a row", "is-bad")]
    for y, h1, h2, cls in outs:
        b += [_box(790, y, 195, 80, f"rv-box {cls}"), _t(887, y + 34, h1, f"rv-b {cls}", "middle"),
              _t(887, y + 60, h2, "rv-s", "middle"), _arrow(f"M720,86 C750,86 755,{y + 40} 786,{y + 40}")]
    b += [_arrow("M887,28 C887,-2 380,-2 372,34", "rv-arr is-rep"), _t(620, 30, "comes back later", "rv-s is-rep", "middle")]
    b += [_arrow("M790,182 C640,190 470,190 400,136", "rv-arr is-warn"), _t(560, 206, "comes back soon", "rv-s is-warn", "middle")]
    b += [_box(530, 268, 190, 82, "rv-box is-warn"), _t(625, 302, "To relearn", "rv-b is-warn", "middle"),
          _t(625, 328, "reviews paused", "rv-s", "middle"), _arrow("M790,310 L724,310", "rv-arr is-bad")]
    b += [_box(270, 268, 200, 82), _t(370, 302, "One study session", "rv-b", "middle"), _t(370, 328, "show, help, alone", "rv-s", "middle"),
          _arrow("M530,310 L474,310"), _arrow("M330,268 L330,140")]
    b += [_t(342, 228, "back to Repeating", "rv-s")]
    return _svg(1000, 370, "The loop of Repeating. After Learning a line is due when its pass chance falls to 90%; it is reviewed "
                "without help. Passed, it comes back later; failed once, it comes back soon; failed twice in a row, it goes on "
                "To relearn, its reviews pause, it gets one study session and then returns to Repeating.", b)


def rv_length():
    """How does Repeating mode work?, Figure 2: a short and a long line after a review graded Good."""
    ex, lines, pc = rv_example()
    W, H, L, R, T, B = 1000, 400, 90, 760, 30, 330
    D = 30
    X = lambda d: L + (R - L) * d / D
    Y = lambda q: B - (B - T) * (q - 0.6) / 0.4
    b = []
    for q, lab in [(1, "100%"), (0.9, "90%"), (0.8, "80%"), (0.7, "70%"), (0.6, "60%")]:
        cls = "lx-mem-target" if q == 0.9 else "lx-grid-l"
        b.append(f'<line class="{cls}" x1="{L}" x2="{R}" y1="{Y(q):.0f}" y2="{Y(q):.0f}"/>')
        b.append(_t(L - 10, Y(q) + 6, lab, "lx-ax is-target" if q == 0.9 else "lx-ax", "end"))
    for d in range(0, D + 1, 5):
        b.append(_t(X(d), B + 28, d, "lx-ax", "middle"))
    b.append(_t((L + R) / 2, B + 62, "days since the review", "lx-ax-title", "middle"))
    rows = []
    for lid, cls in ((1005, "is-short"), (2851, "is-long")):
        l = lines[lid]
        r = l["reviews"][-1]
        gap = l["next_day"] - r["day"]
        pts = " ".join(f"{X(D * i / 200):.1f},{Y(pc(l, r['stability'], D * i / 200)):.1f}" for i in range(201))
        b.append(f'<polyline class="rv-curve {cls}" points="{pts}"/>')
        y = Y(pc(l, r["stability"], gap))
        b.append(f'<line class="rv-drop {cls}" x1="{X(gap):.1f}" x2="{X(gap):.1f}" y1="{y:.1f}" y2="{B}"/>'
                 f'<circle class="rv-dot {cls}" cx="{X(gap):.1f}" cy="{y:.1f}" r="8"/>')
        rows.append((l, gap, r["stability"], cls))
    for k, (l, gap, s, cls) in enumerate(rows):
        y0 = 60 + 160 * k
        name = l["short"].rsplit(", ", 1) if len(l["short"]) > 20 else [l["short"]]
        b += [f'<line class="rv-curve {cls}" x1="790" x2="830" y1="{y0 - 8}" y2="{y0 - 8}"/>',
              _t(842, y0, f"{l['moves']} moves", f"rv-h {cls}")]
        b += [_t(790, y0 + 28 + 22 * j, part + ("," if j < len(name) - 1 else ""), "rv-s") for j, part in enumerate(name)]
        yy = y0 + 28 + 22 * len(name)
        b += [_t(790, yy + 28, f"due after {gap} days", "rv-b"), _t(790, yy + 52, f"stability {s:.1f} days", "rv-s")]
    assert [(l["moves"], gap, round(s, 1)) for l, gap, s, _ in rows] == [(5, 25, 85.7), (14, 12, 123.9)]
    assert [round(100 * l["pass_at_next"], 1) for l, _, _, _ in rows] == [89.9, 89.8]
    return _svg(W, H, "Pass chance after a review graded Good, for a line of 5 moves and one of 14. The 14-move line has the "
                "higher stability, 123.9 days against 85.7, yet is due after 12 days, the 5-move line after 25.", b)


RV_PARTS = [("Pass chance and due date", True), ("Review without hints", True), ("Grade and corrections", True),
            ("Play it again as practice", True), ("Suggested opening", False), ("Hidden line name", False),
            ("Next line from shared moves", False), ("To relearn and relearn", False), ("Calendar", False)]


def rv_built():
    """How does Repeating mode work?, Figure 3: which parts run in the app and which are accepted but not built."""
    b = [_t(20, 34, "In the app", "rv-h is-rep"), _t(520, 34, "Accepted, not built yet", "rv-h")]
    built = [p for p, ok in RV_PARTS if ok]
    todo = [p for p, ok in RV_PARTS if not ok]
    for k, p in enumerate(built):
        b += [_box(20, 56 + 58 * k, 460, 46, "rv-box is-rep", 10), _t(44, 86 + 58 * k, p, "rv-b")]
    for k, p in enumerate(todo):
        b += [_box(520, 56 + 58 * k, 460, 46, "rv-box is-todo", 10), _t(544, 86 + 58 * k, p, "rv-b is-todo")]
    assert (len(built), len(todo)) == (4, 5)
    return _svg(1000, 56 + 58 * len(todo) + 8, "Parts of Repeating. In the app: " + ", ".join(built)
                + ". Accepted, not built yet: " + ", ".join(todo) + ".", b)


def rv_values():
    """How does Repeating mode work?, Figure 4: the starting values on one pass-chance scale."""
    L, R, Y0 = 40, 960, 120
    X = lambda q: L + (R - L) * q
    b = [f'<line class="rv-scale" x1="{L}" x2="{R}" y1="{Y0}" y2="{Y0}"/>']
    for q in (0, 0.25, 0.5, 0.75, 1):
        b += [f'<line class="rv-tick" x1="{X(q):.0f}" x2="{X(q):.0f}" y1="{Y0 - 8}" y2="{Y0 + 8}"/>',
              _t(X(q), Y0 + 36, f"{round(100 * q)}%", "lx-ax", "middle")]
    b += [f'<rect class="rv-band is-forget" x="{X(0):.0f}" y="{Y0 - 14}" width="{X(0.6) - X(0):.0f}" height="28" rx="4"/>',
          f'<rect class="rv-band is-due" x="{X(0.9):.0f}" y="{Y0 - 14}" width="{X(1) - X(0.9):.0f}" height="28" rx="4"/>',
          f'<circle class="rv-dot is-forget" cx="{X(0.6):.0f}" cy="{Y0}" r="10"/>', f'<circle class="rv-dot is-due" cx="{X(0.9):.0f}" cy="{Y0}" r="10"/>',
          _t(X(0.6), Y0 - 60, "60%: forgetting date", "rv-b is-warn", "middle"), _t(X(0.6), Y0 - 34, "FORGET_PASS", "rv-s", "middle"),
          _t(X(0.9), Y0 - 60, "90%: due", "rv-b is-rep", "end"), _t(X(0.9), Y0 - 34, "TARGET_PASS", "rv-s", "end"),
          _t(L, 40, "pass chance", "lx-ax-title")]
    tiles = [("Mistakes allowed", "1 up to 8 moves, 2 from 9"), ("Retry chance", "0.5, assumed"),
             ("To relearn after", "2 failed reviews in a row")]
    for k, (h, v) in enumerate(tiles):
        x = 40 + 310 * k
        b += [_box(x, 196, 290, 92, "rv-box", 10), _t(x + 20, 232, h, "rv-s"), _t(x + 20, 266, v, "rv-b")]
    return _svg(1000, 300, "Starting values of Repeating: a line is due at a pass chance of 90% and counts as likely forgotten "
                "below 60%; 1 mistake allowed up to 8 moves, 2 from 9; a retry chance of 0.5, assumed; to relearn after 2 failed "
                "reviews in a row.", b)


# ---------------------------------------------------------------- one review

def _rv_phone(x, title, rows):
    out = [_box(x, 14, 330, 346, "rv-phone", 28), _t(x + 24, 48, title, "rv-s"), f'<line class="rv-sep" x1="{x}" x2="{x + 330}" y1="62" y2="62"/>']
    return out + [r(x) for r in rows]


def rv_review():
    """One review, Figure 1: what the screen shows during a review and after it (design)."""
    ex, lines, pc = rv_example()
    l = lines[2851]
    d = l["reviews"][0]["details"]
    assert (d["grade"], d["mistakes"], d["limit"], d["band"]) == ("Good", 1, 2, "normal")
    san = l["o"].lines[2851]["san"]
    during = [lambda x: _t(x + 24, 98, "Ruy Lopez", "rv-h"), lambda x: _t(x + 24, 124, "line 1 of 2 · no line name", "rv-s"),
              lambda x: f'<line class="rv-bad-bar" x1="{x + 26}" x2="{x + 26}" y1="146" y2="190"/>',
              lambda x: _t(x + 40, 164, "Not this move.", "rv-b"), lambda x: _t(x + 40, 188, "One more try.", "rv-b"),
              lambda x: _t(x + 24, 228, "No arrow, no hint,", "rv-s"), lambda x: _t(x + 24, 252, "no right move shown.", "rv-s"),
              lambda x: _box(x + 24, 292, 282, 46, "rv-btn", 23), lambda x: _t(x + 165, 322, "I don't remember", "rv-b", "middle")]
    after = [lambda x: _t(x + 24, 94, "Closed, Chigorin,", "rv-h"), lambda x: _t(x + 24, 120, "Yugoslav System", "rv-h"),
             lambda x: _t(x + 24, 154, f"Grade: {d['grade']}", "rv-b is-rep"),
             lambda x: _t(x + 24, 180, f"{d['mistakes']} mistake (limit {d['limit']}) · normal speed", "rv-s"),
             lambda x: _t(x + 24, 214, "Move 9:", "rv-b"), lambda x: _t(x + 112, 214, "9.d4", "rv-b is-bad rv-strike"),
             lambda x: _t(x + 170, 214, f"→ 9.{san[16]}", "rv-b is-you"),
             lambda x: _box(x + 24, 240, 282, 42, "rv-btn", 21), lambda x: _t(x + 165, 267, "Play it again as practice", "rv-b", "middle"),
             lambda x: _box(x + 24, 294, 282, 42, "rv-btn is-primary", 21), lambda x: _t(x + 165, 321, "Next line ›", "rv-b is-dark", "middle")]
    b = [_RV_DEFS]
    b += _rv_phone(125, "DURING THE REVIEW", during) + [_arrow("M475,190 L527,190")] + _rv_phone(545, "AFTER THE REVIEW", after)
    return _svg(1000, 370, "Design of one review, the first line of day 21. During it the screen names the opening, Ruy Lopez, not "
                "the line; a wrong move gets one more try. After it the result card names the line, gives the grade, Good, with "
                "1 mistake under a limit of 2 at normal speed, shows the mistake 9.d4 and the right move 9.h3, and offers Play it "
                "again as practice and Next line.", b)


def _catalog_limits():
    """Learnable catalog lines by mistake limit (Session Grading record, section 3.2), counted again here."""
    con = sqlite3.connect(f"file:{CATALOG}?mode=ro", uri=True)
    rows = con.execute("select l.moves_uci, f.family_side from opening_lines l join opening_families f "
                       "on f.family_id = l.family_id where l.learnable = 1").fetchall()
    M = [(len(u.split()) + 1) // 2 if s == "white" else len(u.split()) // 2 for u, s in rows]
    n1, n2 = sum(ml_engine.mistake_limit(m) == 1 for m in M), sum(ml_engine.mistake_limit(m) == 2 for m in M)
    assert (len(M), n1, n2, round(100 * n1 / len(M), 1), round(100 * n2 / len(M), 1)) == (1466, 1176, 290, 80.2, 19.8)
    return n1, n2


def rv_attempt():
    """One review, Figure 2: what happens at each of your moves, and the mistake limit by line length."""
    n1, n2 = _catalog_limits()
    b = [_RV_DEFS]
    b += [_box(20, 40, 170, 70), _t(105, 82, "Your move", "rv-h", "middle")]
    b += [_box(260, 40, 170, 70, "rv-box is-rep"), _t(345, 72, "Right", "rv-b is-rep", "middle"), _t(345, 96, "next move", "rv-s", "middle")]
    b += [_box(260, 150, 170, 80, "rv-box is-warn"), _t(345, 182, "Wrong", "rv-b is-warn", "middle"),
          _t(345, 208, "taken back", "rv-s", "middle")]
    b += [_box(500, 150, 210, 80, "rv-box is-warn"), _t(605, 182, "Retry right", "rv-b", "middle"), _t(605, 208, "1 mistake", "rv-s", "middle")]
    b += [_box(500, 270, 210, 70, "rv-box is-bad"), _t(605, 300, "Retry wrong", "rv-b is-bad", "middle"),
          _t(605, 324, "Again: review ends", "rv-s", "middle")]
    b += [_box(20, 270, 210, 70, "rv-box is-bad"), _t(125, 300, "I don't remember", "rv-b is-bad", "middle"),
          _t(125, 324, "Again: review ends", "rv-s", "middle")]
    b += [_arrow("M190,75 L256,75"), _arrow("M150,110 C170,170 210,190 256,190"), _arrow("M430,190 L496,190"),
          _arrow("M400,230 C420,280 460,305 496,305"), _arrow("M105,110 L105,266")]
    b += [_t(610, 120, "more mistakes than the limit:", "rv-s", "middle"), _t(610, 140, "Again", "rv-b is-bad", "middle")]
    b += [_t(760, 60, "Mistake limit", "rv-h"), _t(760, 86, "learnable catalog lines", "rv-s")]
    tot = n1 + n2
    for k, (lab, lim, n) in enumerate((("8 moves or fewer", 1, n1), ("9 moves or more", 2, n2))):
        y = 120 + 110 * k
        w = 220 * n / tot
        b += [_t(760, y, lab, "rv-b"), _t(760, y + 26, f"limit {lim} · {n:,} lines ({100 * n / tot:.1f}%)", "rv-s"),
              f'<rect class="rv-bar" x="760" y="{y + 40}" width="{w:.0f}" height="18" rx="4"/>']
    return _svg(1000, 360, f"At each of your moves: right, the review goes on; wrong, it is taken back and you get one more try; "
                f"a right retry counts as 1 mistake, a wrong retry ends the review as Again, so does I don't remember and so do more "
                f"mistakes than the limit. Limit 1 for lines of 8 moves or fewer, {n1:,} lines; limit 2 from 9 moves, {n2} lines.", b)


def rv_times():
    """One review, Figure 3: how the speed of 2851's review on day 21 is measured, move by move."""
    ex, lines, pc = rv_example()
    r = lines[2851]["reviews"][0]
    miss = {m["move"] for m in r["mistakes"]}
    L, R, T, B = 110, 980, 30, 300
    top = 6000
    Y = lambda ms: B - (B - T) * ms / top
    n = len(r["new_moves"])
    w = (R - L) / n
    b = [f'<rect class="rv-band is-due" x="{L}" y="{Y(3500):.0f}" width="{R - L}" height="{Y(1500) - Y(3500):.0f}"/>',
         _t(R - 8, Y(3500) + 24, "Normal: 1.5 to 3.5 s", "rv-s is-rep", "end")]
    for ms in (0, 2000, 4000, 6000):
        b += [f'<line class="lx-grid-l" x1="{L}" x2="{R}" y1="{Y(ms):.0f}" y2="{Y(ms):.0f}"/>',
              _t(L - 12, Y(ms) + 6, f"{ms / 1000:g} s", "lx-ax", "end")]
    timed = []
    for k, (mv, ms) in enumerate(zip(r["new_moves"], r["times_ms"])):
        x = L + w * k + 6
        if mv in miss:
            b += [f'<rect class="rv-tbar is-miss" x="{x:.0f}" y="{Y(1200):.0f}" width="{w - 12:.0f}" height="{B - Y(1200):.0f}" rx="4"/>',
                  _t(x + (w - 12) / 2, Y(1200) - 10, "mistake", "rv-s is-bad", "middle")]
        elif k == 0:
            b += [f'<rect class="rv-tbar is-skip" x="{x:.0f}" y="{Y(ms):.0f}" width="{w - 12:.0f}" height="{B - Y(ms):.0f}" rx="4"/>',
                  _t(x + (w - 12) / 2, Y(ms) - 10, "not timed", "rv-s", "start")]
        else:
            timed.append(ms)
            b.append(f'<rect class="rv-tbar" x="{x:.0f}" y="{Y(ms):.0f}" width="{w - 12:.0f}" height="{B - Y(ms):.0f}" rx="4"/>')
        b.append(_t(x + (w - 12) / 2, B + 26, mv, "lx-ax", "middle"))
    mean = sum(timed) / len(timed)
    b += [f'<line class="rv-mean" x1="{L}" x2="{R}" y1="{Y(mean):.1f}" y2="{Y(mean):.1f}"/>',
          _t(L + w * 2.2, Y(mean) - 12, f"mean of {len(timed)} timed moves: {round(mean):,} ms", "rv-b is-you"),
          _t((L + R) / 2, B + 58, "your move in the Yugoslav System, day 21", "lx-ax-title", "middle")]
    assert (len(timed), round(mean), r["times_ms"][0], min(timed), max(timed)) == (12, 2417, 5000, 2100, 2700)
    assert r["details"]["band"] == "normal"
    return _svg(1000, 370, "The speed of the Yugoslav System's review on day 21. Move 1 took 5 seconds and is not timed; move 9 "
                "was a mistake and is not timed; the other 12 moves took 2.1 to 2.7 seconds, a mean of 2,417 ms, inside the Normal "
                "band of 1.5 to 3.5 seconds.", b)


RV_BANDS = ["Fast", "Normal", "Slow", "Very slow"]
RV_ROW_LABELS = [["No mistakes"], ["1 mistake,", "line of 9+ moves"], ["At the line's limit"], ["Over the limit,", "2nd miss, gave up"]]
RV_GRADE_ROWS = [("No mistakes", ["Easy", "Good", "Good", "Hard"]),
                 ("1 mistake, line of 9+", ["Good", "Good", "Hard", "Hard"]),
                 ("At the line's limit", ["Hard", "Hard", "Hard", "Hard"]),
                 ("Over it, 2nd miss, gave up", ["Again", "Again", "Again", "Again"])]


def rv_grades():
    """One review, Figure 3: the grade from mistakes and speed, with the example's reviews placed in it."""
    ex, lines, pc = rv_example()
    # the table is the Session Grading rule: check every cell against the app's grading function
    ms = {"Fast": 1000, "Normal": 2500, "Slow": 5000, "Very slow": 9000}
    for (row, grades) in RV_GRADE_ROWS[:3]:
        for band, g in zip(RV_BANDS, grades):
            M = 10 if row.startswith("1 mistake") or row.startswith("At") else 6
            k = {"No mistakes": 0, "1 mistake, line of 9+": 1, "At the line's limit": ml_engine.mistake_limit(M)}[row]
            att = [{"move_index": 1, "is_correct": True, "response_time_ms": 900}]
            for i in range(2, M + 1):
                if i - 1 <= k:
                    att.append({"move_index": i, "is_correct": False, "response_time_ms": 0})
                att.append({"move_index": i, "is_correct": True, "response_time_ms": ms[band]})
            assert ml_engine.MLEngine.grade_details(att, M)["grade"] == g, (row, band)
    for band in RV_BANDS:  # at the limit on a short line: 1 mistake on 6 moves
        att = [{"move_index": 1, "is_correct": True, "response_time_ms": 900},
               {"move_index": 2, "is_correct": False, "response_time_ms": 0}]
        att += [{"move_index": i, "is_correct": True, "response_time_ms": ms[band]} for i in range(2, 7)]
        assert ml_engine.MLEngine.grade_details(att, 6)["grade"] == "Hard", band
    L, T, CW, RH = 250, 70, 180, 72
    b = [_t(20, T - 22, "Mistakes", "rv-s")]
    for j, band in enumerate(RV_BANDS):
        b.append(_t(L + CW * j + CW / 2, T - 22, band, "rv-b", "middle"))
    b.append(_t(L + CW * 2, T - 46, "mean time a move: under 1.5 s · up to 3.5 s · up to 8 s · over 8 s", "rv-s", "middle"))
    for i, (row, grades) in enumerate(RV_GRADE_ROWS):
        y = T + RH * i
        lab = RV_ROW_LABELS[i]
        b += [_t(20, y + 43 - 11 * (len(lab) - 1) + 24 * j, part, "rv-b") for j, part in enumerate(lab)]
        for j, g in enumerate(grades):
            b += [_box(L + CW * j + 4, y + 4, CW - 8, RH - 8, f"rv-cell is-{g.lower()}", 8),
                  _t(L + CW * j + CW / 2, y + 50, g, f"rv-b is-{g.lower()}", "middle")]
    # the example's reviews: 1005 and 1008 no mistakes at normal pace; 2851 1 mistake at normal pace; 2854 none, normal
    marks = {(0, 1): [], (1, 1): []}
    for lid in (1005, 1008, 2854, 2851):
        d = lines[lid]["reviews"][0]["details"]
        assert d["band"] == "normal" and d["grade"] == "Good"
        marks[(min(d["mistakes"], 1), 1)].append(str(lid))
    assert marks == {(0, 1): ["1005", "1008", "2854"], (1, 1): ["2851"]}
    # timed moves: every newly played move but the first, without the mistaken ones (Session Grading, section 3.3)
    timed = {}
    for lid in (1005, 1008, 2851, 2854):
        r = lines[lid]["reviews"][0]
        miss = {m["move"] for m in r["mistakes"]}
        t = [ms for n, ms in zip(r["new_moves"][1:], r["times_ms"][1:]) if n not in miss]
        timed[lid] = (len(t), round(sum(t) / len(t)) if t else None)
        assert timed[lid][1] == r["details"]["mean_ms"], lid
    assert timed == {1005: (4, 2300), 1008: (0, None), 2851: (12, 2417), 2854: (4, 2050)}
    for (i, j), ids in marks.items():
        b.append(_t(L + CW * j + CW / 2, T + RH * i + 26, " ".join(ids), "rv-mark", "middle"))
    return _svg(1000, T + RH * 4 + 8, "The grade from mistakes and the mean time of your right first tries: no mistakes is Easy when "
                "fast, Good at normal or slow pace, Hard when very slow; 1 mistake on a line of 9 moves or more is Good when fast or "
                "normal, else Hard; reaching the limit is Hard; over it, a second miss or I don't remember is Again. The example's "
                "reviews 1005, 1008 and 2854 are Good with no mistakes, 2851 Good with 1 mistake.", b)


# ---------------------------------------------------------------- reviewing an opening

def rv_order():
    """Reviewing an opening, Figure 1: which opening and which line come first, on day 19 and day 21."""
    ex, lines, pc = rv_example()
    b = []
    for k, d in enumerate(ex["days"]):
        x0 = 20 + 495 * k
        st = {int(i): v for i, v in d["status"].items()}
        b.append(_t(x0, 28, f"Day {d['day']}", "rv-h"))
        y = 44
        nm = lambda lid: lines[lid]["short"] if len(lines[lid]["short"]) <= 22 else lines[lid]["short"].rsplit(", ", 1)[1]
        for name in [d["opening"]] + [n for n in ex["walk"] if n != d["opening"]]:
            due = d["line_order"] if name == d["opening"] else []
            rows = [(lid, True) for lid in due] + [(lid, False) for lid in ex["walk"][name] if lid not in due]
            h = 40 + 32 * len(rows)
            b.append(_box(x0, y, 470, h, "rv-box is-rep" if due else "rv-box", 12))
            b += [_t(x0 + 18, y + 28, name, "rv-b"),
                  _t(x0 + 452, y + 28, f"{len(due)} due lines" if due else "nothing due", "rv-s is-rep" if due else "rv-s", "end")]
            for r, (lid, is_due) in enumerate(rows):
                yy = y + 60 + 32 * r
                s = st[lid]
                if is_due:
                    b += [f'<circle class="rv-dot is-due" cx="{x0 + 32}" cy="{yy - 6}" r="12"/>',
                          _t(x0 + 32, yy, r + 1, "rv-n", "middle"), _t(x0 + 56, yy, nm(lid), "rv-b"),
                          _t(x0 + 452, yy, _rv_pct(s["pass"]), "rv-b is-rep", "end")]
                elif s["to_relearn"]:
                    b += [_t(x0 + 56, yy, nm(lid), "rv-s"), _t(x0 + 452, yy, "to relearn", "rv-s is-warn", "end")]
                else:
                    b += [_t(x0 + 56, yy, nm(lid), "rv-s"), _t(x0 + 452, yy, f"{_rv_pct(s['pass'])} · day {s['next_day']}", "rv-s", "end")]
            y += h + 12
    return _svg(1000, 360, "Day 19: the Alekhine Defense has 2 due lines, Modern, Flohr and Modern, Vitolins Attack, both at 90.2%, "
                "so the walk order puts the Flohr first; the Ruy Lopez has nothing due. Day 21: the Ruy Lopez has 2 due lines, the "
                "Yugoslav System at 89.0% first and the Panov System at 89.8% second; the Alekhine Defense has nothing due; the "
                "Exchange, Karpov is to relearn on both days.", b)


def rv_session():
    """Reviewing an opening, Figure 2: day 21, your moves in the two lines; the second line starts at the mistake."""
    ex, lines, pc = rv_example()
    o = lines[2851]["o"]
    b = []
    order = ex["days"][1]["line_order"]
    for k, lid in enumerate(order):
        l, rv = o.lines[lid], lines[lid]["reviews"][0]
        own = [i for i in range(len(l["san"])) if o.own_turn(i)]
        miss = {m["move"] for m in rv["mistakes"]}
        y = 92 + 150 * k
        b += [_t(20, y - 50, f"{k + 1} · {lines[lid]['short']}", "rv-b"),
              _t(980, y - 50, f"{rv['grade']}, starts at move {rv['start_move']}", "rv-b is-rep", "end")]
        for n, i in enumerate(own, start=1):
            x = 40 + 66 * (n - 1)
            skipped = n < rv["start_move"]
            cls = "is-skip" if skipped else ("is-miss" if n in miss else "is-play")
            b += [f'<circle class="rv-mv {cls}" cx="{x}" cy="{y}" r="24"/>', _t(x, y + 7, n, f"rv-mvn {cls}", "middle"),
                  _t(x, y + 48, l["san"][i], "rv-mvs", "middle")]
            if n in miss:
                b.append(_t(x, y - 32, "✗ 9.d4, retry right", "rv-s is-bad", "middle"))
    shared = 12
    xs = 40 + 66 * (shared - 1) + 33
    b += [f'<line class="rv-split" x1="{xs}" x2="{xs}" y1="{y0 - 30}" y2="{y0 + 56}"/>' for y0 in (92, 242)]
    b.append(_t(xs - 8, 338, "the lines share moves 1 to 12", "rv-s", "end"))
    assert [lines[lid]["reviews"][0]["start_move"] for lid in order] == [1, 9]
    return _svg(1000, 350, "Day 21, the Ruy Lopez. Line 1, the Yugoslav System, plays your 14 moves from move 1; move 9 was a "
                "mistake, 9.d4, then a right retry. Line 2, the Panov System, shares your moves 1 to 12 with it and starts at move 9, "
                "the first shared move not played cleanly; both are graded Good.", b)


def rv_when():
    """Reviewing an opening, Figure 3: when 2851 is reviewed next changes its next due day; a same-day review changes nothing."""
    ex, lines, pc = rv_example()
    alt = ex["alternatives_2851"]
    assert [(a["when"], a["day"], a["next_day"], round(a["stability_after"], 1)) for a in alt] == \
        [("same day", 21, 33, 123.9), ("early", 27, 41, 149.4), ("on time", 33, 49, 173.7)]
    assert alt[0]["stability_after"] == alt[0]["stability_before"]  # w17 = 0: a same-day pass changes nothing
    assert [_rv_pct(a["pass_before"]) for a in alt] == ["99.7%", "94.6%", "89.8%"] and alt[0]["hours_later"] == 8
    L, R, D0, D1 = 350, 880, 20, 50
    X = lambda d: L + (R - L) * (d - D0) / (D1 - D0)
    b = [_RV_DEFS]
    for d in range(D0, D1 + 1, 5):
        b += [f'<line class="lx-grid-l" x1="{X(d):.0f}" x2="{X(d):.0f}" y1="40" y2="300"/>', _t(X(d), 326, d, "lx-ax", "middle")]
    b.append(_t((L + R) / 2, 356, "day", "lx-ax-title", "middle"))
    labels = {"same day": "Same day, 8 hours later", "early": "Early, on day 27", "on time": "On its due day, 33"}
    for k, a in enumerate(alt):
        y = 80 + 80 * k
        t = a["day"] + a["hours_later"] / 24
        b += [_t(20, y - 4, f'{labels[a["when"]]} · {_rv_pct(a["pass_before"])}', "rv-b"),
              _t(20, y + 22, f"stability {a['stability_before']:.1f} → {a['stability_after']:.1f} days", "rv-s"),
              f'<circle class="rv-dot is-rev" cx="{X(t):.1f}" cy="{y}" r="9"/>',
              _arrow(f"M{X(t) + 12:.1f},{y} L{X(a['next_day']) - 12:.1f},{y}", "rv-arr is-rep"),
              f'<circle class="rv-dot is-due" cx="{X(a["next_day"]):.1f}" cy="{y}" r="9"/>',
              _t(X(a["next_day"]) + 16, y + 6, f"due day {a['next_day']}", "rv-b is-rep")]
    return _svg(1000, 370, "The Yugoslav System after its review on day 21, due on day 33. Reviewed again the same day, 8 hours later, at a pass "
                "chance of 99.7%: stability stays 123.9 days and it is still due on day 33. Reviewed early on day 27, at 94.6%: "
                "stability 149.4 days, due day 41. Reviewed on day 33, at 89.8%: stability 173.7 days, due day 49. Every "
                "alternative graded Good.", b)


# ---------------------------------------------------------------- a line you keep forgetting

def rv_karpov():
    """A line you keep forgetting, Figure 1: the Exchange, Karpov, from its first review to day 19."""
    rex, rlines = rep_example()
    k = rlines[985]
    model = types.SimpleNamespace(decay=float(rex["weights"][20]))
    pcK = lambda s, t: ml_engine.p_pass(ml_engine.MLEngine.recall_after(model, s, t), k["moves"])
    rv = k["reviews"]
    T = rex["today"]
    L, R, Tp, B = 90, 960, 36, 290
    X = lambda d: L + (R - L) * d / T
    Y = lambda q: B - (B - Tp) * q
    b = []
    for q, lab in [(1, "100%"), (0.5, "50%"), (0, "0%")]:
        b += [f'<line class="lx-grid-l" x1="{L}" x2="{R}" y1="{Y(q):.0f}" y2="{Y(q):.0f}"/>', _t(L - 10, Y(q) + 6, lab, "lx-ax", "end")]
    b += [f'<line class="lx-mem-target" x1="{L}" x2="{R}" y1="{Y(0.9):.0f}" y2="{Y(0.9):.0f}"/>', _t(L - 10, Y(0.9) + 6, "90%", "lx-ax is-target", "end")]
    paused = rv[-1]["day"]
    b.append(f'<rect class="rv-band is-relearn" x="{X(paused):.0f}" y="{Tp}" width="{X(T) - X(paused):.0f}" height="{B - Tp}"/>')
    b += [_t(X(T) - 10, Tp + 56, "To relearn:", "rv-b is-warn", "end"), _t(X(T) - 10, Tp + 80, "reviews paused", "rv-b is-warn", "end")]
    pts = []
    for a, nxt in zip(rv, rv[1:] + [None]):
        end = nxt["day"] if nxt else T
        pts += [f"{X(a['day'] + (end - a['day']) * j / 40):.1f},{Y(pcK(a['stability'], (end - a['day']) * j / 40)):.1f}" for j in range(41)]
    b.append(f'<polyline class="rv-curve" points="{" ".join(pts)}"/>')
    for a in rv:
        cls = "is-again" if a["grade"] == "Again" else "is-rev"
        b.append(f'<circle class="rv-dot {cls}" cx="{X(a["day"]):.1f}" cy="{Y(1):.1f}" r="9"/>')
        b.append(_t(X(a["day"]), B + 28, a["day"], "lx-ax", "middle"))
    b.append(_t(X(T), B + 28, T, "lx-ax", "middle"))
    b += [_t((L + R) / 2, B + 60, "day", "lx-ax-title", "middle"),
          _t(X(T) - 6, Y(k["pass_today"]) + 34, f"day {T}: {_rv_pct(k['pass_today'])}", "rv-b is-warn", "end"),
          _t(X(4), Y(1) - 18, "5 reviews passed", "rv-s is-rep", "middle"), _t(X(12.5), Y(1) - 18, "2 failed", "rv-s is-bad", "middle")]
    assert [(a["day"], a["grade"]) for a in rv] == [(0, "Good"), (1, "Good"), (2, "Good"), (4, "Good"), (7, "Good"), (12, "Again"), (13, "Again")]
    assert _rv_pct(k["pass_today"]) == "20.3%" and k["to_relearn"] and k["moves"] == 10
    assert [(round(a["stability"], 1), a["next_day"]) for a in rv] ==         [(2.2, 1), (7.2, 2), (12.4, 4), (22.1, 7), (36.2, 12), (2.2, 13), (0.7, 14)]
    return _svg(1000, 370, "The Exchange, Karpov, 10 moves: reviews passed on days 0, 1, 2, 4 and 7, then failed on days 12 and 13, "
                "two in a row; from day 13 it is under To relearn and its reviews pause; its pass chance falls to 20.3% on day 19.", b)


def rv_relearn():
    """A line you keep forgetting, Figure 2: the two ways to relearn a line."""
    b = [_RV_DEFS, _t(20, 34, "After 2 failed reviews in a row", "rv-h is-warn"), _t(20, 214, "When you choose to relearn", "rv-h")]
    steps = [("To relearn", "reviews paused"), ("Study session", "show, help, alone"), ("Recorded", "fail count back to 0"),
             ("Back in Repeating", "planned as a new line")]
    for k, (h, s) in enumerate(steps):
        x = 20 + 245 * k
        b += [_box(x, 52, 215, 84, "rv-box is-rep" if k == 3 else ("rv-box is-warn" if k == 0 else "rv-box")),
              _t(x + 107, 88, h, "rv-b", "middle"), _t(x + 107, 116, s, "rv-s", "middle")]
        if k:
            b.append(_arrow(f"M{x - 28},94 L{x - 4},94"))
    own = [("Any learned line", "Relearn in its menu"), ("Same study session", "show, help, alone"), ("Nothing recorded", "date, memory unchanged")]
    for k, (h, s) in enumerate(own):
        x = 20 + 245 * k
        b += [_box(x, 232, 215, 84), _t(x + 107, 268, h, "rv-b", "middle"), _t(x + 107, 296, s, "rv-s", "middle")]
        if k:
            b.append(_arrow(f"M{x - 28},274 L{x - 4},274"))
    b += [_box(755, 232, 225, 84, "rv-box is-todo"), _t(867, 268, "Open:", "rv-b is-todo", "middle"),
          _t(867, 296, "memory kept or fresh?", "rv-s", "middle")]
    return _svg(1000, 330, "Two ways to relearn. After 2 failed reviews in a row: To relearn, reviews paused; one study session; "
                "recorded, the count of failed reviews back to 0; back in Repeating, the next review planned like a new line's. When "
                "you choose: any learned line, the same session, nothing recorded, due date and memory unchanged. Open: whether a "
                "forced relearn keeps the line's memory or starts fresh.", b)


# ---------------------------------------------------------------- the calendar

def rv_calendar():
    """The calendar, Figure 2: real app Month Calendar + Selected-Day Detail Panel mockup (Option 1)."""
    ex, lines, pc = rv_example()
    for name, cal in ex["calendar"].items():
        mine = [l for l in lines.values() if l["opening"] == name and not l["to_relearn"]]
        rev = min(mine, key=lambda l: (l["next_day"], l["line_id"]))
        fog = min(mine, key=lambda l: (l["forget_day"], l["line_id"]))
        assert (rev["next_day"], fog["forget_day"]) == (cal["review_day"], cal["forget_day"])
    # Map example days (day 21 = Today = Fri Jan 1, 2027):
    # day 27 -> Jan 7 (+6d), day 33 -> Jan 13 (+12d), day 34 -> Jan 14 (+13d), day 44 -> Jan 24 (+23d)
    # day 94 -> Mar 15 (+73d; 67d after Jan 7, 61d after Jan 13), day 102 -> Mar 23 (+81d; 68d after Jan 14), day 243 -> Aug 11 (199d after Jan 24)
    events = {
        1: ("is-today", "Today"),
        7: ("is-rev is-sel", "Alekhine"),
        13: ("is-rev", "Ruy Lopez"),
        14: ("is-rev", "Ruy Lopez"),
        24: ("is-rev", "Alekhine"),
    }
    # January 2027 starts on Friday (4 leading empty cells Mon..Thu), 31 days
    cells = ['<span class="lx-mc-d is-pad"></span>' for _ in range(4)]
    for day in range(1, 32):
        cls, tag = events.get(day, ("", ""))
        badge = f'<i class="lx-mc-dot">{tag}</i>' if tag else ""
        cells.append(f'<span class="lx-mc-d {cls}"><b>{day}</b>{badge}</span>')
    grid = (
        '<div class="lx-mc-left">'
        '<div class="lx-mc-top">'
        '<div class="lx-mc-nav"><span class="lx-mc-btn">◀</span><b>January 2027</b><span class="lx-mc-btn">▶</span></div>'
        '<div class="lx-mc-filt"><span class="is-on">All</span><span>Reviews</span><span>Forgetting</span></div>'
        '</div>'
        '<div class="lx-mc-wk"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div>'
        f'<div class="lx-mc-grid">{"".join(cells)}</div>'
        '<div class="lx-mc-jump">'
        '<span><i class="lx-key is-rep-l"></i>Planned review</span>'
        '<span><i class="lx-key is-rv-forget"></i>Forgetting date</span>'
        '<span class="lx-mc-mar">Jump to Mar 15: <b>2 forgetting dates →</b></span>'
        '</div></div>'
    )
    detail = (
        '<div class="lx-mc-right">'
        '<p class="lx-back-state">Selected · Thu, Jan 7 · 1 review due</p>'
        '<div class="lx-mc-card">'
        '<div class="lx-mc-ch"><b>Alekhine Defense</b><small>Exchange, Voronezh · 8 moves</small></div>'
        '<div class="lx-mc-dates">'
        '<div class="is-rev"><span>Review date</span><b>Jan 7</b><small>pass chance 90%</small></div>'
        '<div class="is-fog"><span>Forgetting date</span><b>Mar 15</b><small>below 60% · 67d slack</small></div>'
        '</div>'
        '<div class="lx-adj-btns"><span class="lx-btn is-primary">Review opening</span></div>'
        '</div>'
        '</div>'
    )
    return (f'<div class="lx-mock lx-cal-app"><div class="lx-mock-bar">{DESIGN_TAG}<b>Repeating · Calendar</b></div>'
            f'<div class="lx-mock-body lx-mc-split">{grid}{detail}</div></div>')


def rv_gaps():
    """The calendar, Figure 3: every line's review date and forgetting date; the gap between them."""
    ex, lines, pc = rv_example()
    L, R, D0, D1 = 330, 960, 20, 250
    X = lambda d: L + (R - L) * (d - D0) / (D1 - D0)
    rows = sorted((l for l in lines.values() if not l["to_relearn"]), key=lambda l: (l["next_day"], l["line_id"]))
    b = []
    for d in range(50, D1 + 1, 50):
        b += [f'<line class="lx-grid-l" x1="{X(d):.0f}" x2="{X(d):.0f}" y1="30" y2="{40 + 56 * len(rows)}"/>',
              _t(X(d), 66 + 56 * len(rows), d, "lx-ax", "middle")]
    for k, l in enumerate(rows):
        y = 56 + 56 * k
        gap = l["forget_day"] - l["next_day"]
        nm = l["short"] if len(l["short"]) <= 22 else l["short"].rsplit(", ", 1)[1]
        b += [_t(20, y + 6, f"{l['line_id']} {nm}", "rv-b"),
              f'<line class="rv-span" x1="{X(l["next_day"]):.0f}" x2="{X(l["forget_day"]):.0f}" y1="{y}" y2="{y}"/>',
              f'<circle class="rv-dot is-due" cx="{X(l["next_day"]):.0f}" cy="{y}" r="9"/>',
              f'<circle class="rv-dot is-forget" cx="{X(l["forget_day"]):.0f}" cy="{y}" r="9"/>',
              _t((X(l["next_day"]) + X(l["forget_day"])) / 2, y - 12, f"{gap} days", "rv-s", "middle")]
    b.append(_t((L + R) / 2, 96 + 56 * len(rows), "day", "lx-ax-title", "middle"))
    gaps = [(l["line_id"], l["forget_day"] - l["next_day"]) for l in rows]
    assert gaps == [(986, 67), (2851, 61), (2854, 68), (1005, 199), (1008, 199)]
    assert [(l["line_id"], l["moves"], l["history"][-1]["day"], round(l["stability_now"], 1)) for l in rows] ==         [(986, 8, 15, 71.3), (2851, 14, 21, 123.9), (2854, 13, 21, 123.9), (1005, 5, 19, 85.7), (1008, 5, 19, 85.7)]
    l = lines[2851]
    assert [round(100 * pc(l, l["stability_now"], d - 21), 2) for d in (93, 94)] == [60.27, 59.95]
    return _svg(1000, 110 + 56 * len(rows), "Each line's review date and forgetting date after day 21: 986, day 27 to 94, 67 days; "
                "2851, day 33 to 94, 61 days; 2854, day 34 to 102, 68 days; 1005 and 1008, day 44 to 243, 199 days.", b)


# ---------------------------------------------------------------- page regions

FIGS = {"alekhine-explorer": alekhine_explorer, "batch-count": batch_count, "main-line-rule": main_line_rule, "caro-walk": caro_walk,
             "batch-adjust": batch_adjust, "pop-shares": pop_shares, "pop-reach": pop_reach, "pop-order": pop_order,
             "walk-tree": walk_tree, "pop-tree": pop_tree,
             "more-pacing": more_pacing, "more-batch": more_batch, "more-openings": more_openings, "more-overdue": more_overdue,
             "memory-chart": memory_chart, "mainline-tree": mainline_tree, "study-calendar": study_calendar, "help-steps": help_steps,
             "alekhine-tree": alekhine_tree, "board-white": board_white, "board-you": board_you, "join-board": join_board,
             "tree-catalog": tree_catalog, "tree-branches": tree_branches, "tree-last-move": tree_last_move,
             "tree-orders": tree_orders, "tree-extended": tree_extended,
             "learning-loop": learning_loop, "student-timeline": student_timeline,
             "study-start": study_start, "study-s1-flow": study_s1_flow, "study-s23-flow": study_s23_flow, "board-show": board_show, "board-fade": board_fade, "board-alone": board_alone, "study-back": study_back,
             "study-wrong": study_wrong, "line-order": line_order, "study-cases": study_cases, "study-saved": study_saved,
             "rep-home": rep_home, "rep-card": rep_card_parts, "rep-opening": rep_opening, "rep-relearn": rep_relearn,
             "rv-loop": rv_loop, "rv-length": rv_length, "rv-built": rv_built, "rv-values": rv_values,
             "rv-review": rv_review, "rv-attempt": rv_attempt, "rv-times": rv_times, "rv-grades": rv_grades,
             "rv-order": rv_order, "rv-session": rv_session, "rv-when": rv_when,
             "rv-karpov": rv_karpov, "rv-relearn": rv_relearn,
             "rv-due-forget": rv_due_forget, "rv-calendar": rv_calendar, "rv-gaps": rv_gaps}
REGION = re.compile(r"(<!-- fig:([a-z0-9-]+) -->)(.*?)(<!-- /fig -->)", re.S)


def page_text(current):
    _RV_IDS[0] = 0
    return REGION.sub(lambda m: m.group(1) + FIGS[m.group(2)]() + m.group(4), current)


def outputs():
    check_walks()
    rep_example()
    rv_example()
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
