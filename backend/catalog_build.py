"""Build the opening catalog from source lines under the rebuild rules CR1 to CR16.

The rules, their reasons and the owner's decisions are in
docs/open/catalog-rebuild.md; the settings are in catalog_rules.py. In order,
per family: check every move (CR1); trim a learnable line's last opponent move
(CR4); merge a line whose end another line reaches, unless the opponent can
force the other move order (CR5 to CR8, case 3b kept); keep, extend or drop by
master and online games against the typical count for a line's length (CR11,
CR12); extend short lines along master moves, then online moves (CR13); merge
an extended line that reaches another (CR14); then hang lines under the
closest branch point by position and add headings where lines branch (CR9,
CR10). A family left with no learnable line is not written.

The tool reads the source catalog read-only and writes a new SQLite file with
opening_families, opening_lines and opening_line_routes (CR16), in the layout
of store.CATALOG_SCHEMA. It does not touch the app's database.

Run from the repository root:

    python -m backend.catalog_build --out new_catalog.sqlite

The source is backend/catalog_data/source_catalog.sqlite, the catalog before the
rebuild; the app's own database holds the rebuilt catalog. That source lacks the
1,146 lines of the Lichess opening list with fewer than four White moves. To
write a source with every line of the list, grouped in the same way:

    python -m backend.catalog_build --from-list --out full_source.sqlite

and pass it to a build with --source.

Counts come from backend/catalog_data/masters.json and online.json, keyed by
comma-joined UCI moves. A position missing from them stops the build unless
--fetch is given; online counts then need a personal Lichess token in
~/.lichess-token or LICHESS_TOKEN.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sqlite3
import statistics
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import chess

from . import catalog_rules as R
from .store import CATALOG_SCHEMA, family_name, family_side, link_parents, mark_learnable_by_children

DATA = Path(__file__).with_name("catalog_data")
# The catalog as it was before the rebuild (SHA-256 5eb848f1...), the source of every rebuild:
# rebuilding an already rebuilt catalog would apply the rules twice.
SOURCE = DATA / "source_catalog.sqlite"
# The Lichess opening list SOURCE was made from (eco, name, pgn; CC0, docs/topics/catalog-data/provenance.md).
OPENING_LIST = DATA / "lichess_openings.tsv"
# The explorer writes castling as king-takes-rook; the catalog writes the king's two-square move.
EXPLORER_CASTLING = {"e1h1": "e1g1", "e1a1": "e1c1", "e8h8": "e8g8", "e8a8": "e8c8"}


class CatalogError(Exception):
    """The source or the counts cannot be built into a catalog."""


# ---------------------------------------------------------------- positions

def replay(moves, label=""):
    """Replay UCI moves from the start (CR1). Return (position keys, FEN without counters, SAN list).

    A key is the piece placement and the side to move; keys[i] is the position after i plies.
    """
    board = chess.Board()
    keys, sans = [board.board_fen() + " w"], []
    for i, uci in enumerate(moves):
        try:
            move = chess.Move.from_uci(uci)
        except ValueError:
            move = None
        if move is None or move not in board.legal_moves:
            raise CatalogError(f"{label}: move {i + 1}, {uci}, is not legal")
        sans.append(board.san(move))
        board.push(move)
        keys.append(board.board_fen() + (" w" if board.turn else " b"))
    return keys, " ".join(board.fen().split()[:4]), sans


def case(mine, other, off):
    """How two move lists to one position differ, seen from the side that plays plies off, off+2, ... (CR6)."""
    if mine[off::2] == other[off::2]:
        return "1"
    if mine[1 - off::2] == other[1 - off::2]:
        return "2"
    first = next(i for i, (a, b) in enumerate(zip(mine, other)) if a != b)
    return "3a" if first % 2 == off else "3b"


def name_parts(name):
    return set(re.split(r": |, ", name))


def short(name):
    return name.split(": ", 1)[1] if ": " in name else name


# ---------------------------------------------------------------- counts

class Counts:
    """Games reaching a position, from a committed file; fetched once when allowed."""

    def __init__(self, path, url, token=False, fetch=False):
        self.path, self.url, self.token, self.fetch = Path(path), url, token, fetch
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        self.fetched = 0

    def get(self, moves):
        key = ",".join(moves)
        if key not in self.data:
            if not self.fetch:
                raise CatalogError(f"{self.path.name} has no count for {key}; rebuild with --fetch")
            self.data[key] = self._fetch(key)
            self.fetched += 1
            if self.fetched % 20 == 0:  # an interrupted run keeps what it fetched
                self.save()
            time.sleep(1.0)
        return self.data[key]

    def _fetch(self, key):
        request = urllib.request.Request(self.url + key, headers={"User-Agent": "opening-catalog-build"})
        if self.token:
            path = Path.home() / ".lichess-token"
            value = path.read_text(encoding="ascii").strip() if path.exists() else os.environ.get("LICHESS_TOKEN", "")
            if not value:
                raise CatalogError("online counts need a Lichess token in ~/.lichess-token or LICHESS_TOKEN")
            request.add_unredirected_header("Authorization", "Bearer " + value)  # never sent to another host
        for _ in range(6):
            try:
                r = json.load(urllib.request.urlopen(request, timeout=30))
                return dict(n=r["white"] + r["draws"] + r["black"],
                            moves=[(m["uci"], m["san"], m["white"] + m["draws"] + m["black"]) for m in r["moves"]])
            except urllib.error.HTTPError as e:
                if e.code == 401:
                    raise CatalogError("the explorer refused the Lichess token") from e
                time.sleep(65 if e.code == 429 else 5)
            except OSError:
                time.sleep(10)
        raise CatalogError(f"the explorer did not answer for {key}")

    def save(self):
        if self.fetched:
            new = self.path.with_name(self.path.name + ".new")
            new.write_text(json.dumps(self.data, sort_keys=True, separators=(",", ":")), encoding="utf-8")
            new.replace(self.path)


# ---------------------------------------------------------------- the source from the opening list

def list_family(name):
    """The family of a name in the Lichess list: the part before ":", without a ", with ..." suffix,
    Accepted and Declined folded into the gambit."""
    family = name.split(":", 1)[0].strip()
    if family == "Queen's Pawn, Mengarini Attack":  # the only name spelled this way
        return "Queen's Pawn Game"
    return family_name(family.split(", ", 1)[0])


def source_from_list(path=OPENING_LIST, known=SOURCE, min_white_moves=1):
    """Group the lines of the opening list into families. Return (families, lines) as read_source does.

    A line's ID is its row in the list, which is how the lines of the known source got theirs; a known
    family keeps its ID and side, and a new one gets the next free ID in name order. Every known line
    must come out unchanged. The known source is this list with min_white_moves=4.
    """
    known_families, known_lines = read_source(known)
    by_name = {f["name"]: f for f in known_families.values()}
    lines = []
    with open(path, encoding="utf-8", newline="") as f:
        for lid, row in enumerate(csv.DictReader(f, delimiter="\t"), 1):
            board, mv = chess.Board(), []
            for san in (t for t in row["pgn"].split() if not re.match(r"\d+\.", t)):
                try:
                    move = board.parse_san(san)
                except ValueError as e:
                    raise CatalogError(f"line {lid}, {row['name']}: {san} is not legal") from e
                mv.append(move.uci())
                board.push(move)
            if (len(mv) + 1) // 2 >= min_white_moves:
                lines.append(dict(id=lid, family=list_family(row["name"]), name=row["name"], eco=row["eco"], mv=mv))
    next_id = max(known_families) + 1
    for name in sorted({l["family"] for l in lines} - set(by_name)):
        by_name[name] = dict(id=next_id, name=name, side=family_side(name, [R.RESTORED_FAMILY_SIDES.get(name)]))
        next_id += 1
    used = {l["family"] for l in lines}
    prefixes = {(l["family"], tuple(l["mv"][:i])) for l in lines for i in range(1, len(l["mv"]))}
    for l in lines:
        family = l.pop("family")
        l.update(fam=by_name[family]["id"], keys=replay(l["mv"])[0], leaf=(family, tuple(l["mv"])) not in prefixes)
    same = {l["id"]: (l["fam"], l["name"], l["eco"], l["mv"]) for l in lines}
    for l in known_lines:
        if same.get(l["id"]) != (l["fam"], l["name"], l["eco"], l["mv"]):
            raise CatalogError(f"line {l['id']}, {l['name']}, of the known source differs in the opening list")
    families = sorted((f for f in by_name.values() if f["name"] in used), key=lambda f: f["id"])
    return {f["id"]: f for f in families}, lines


def write_source(path, families, lines):
    """Write source lines in the catalog layout, with parents by move prefix as before the rebuild."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(CATALOG_SCHEMA)
    db.executemany("INSERT INTO opening_families VALUES (?, ?, ?)",
                   [(f["id"], f["name"], f["side"]) for f in families.values()])
    db.executemany("INSERT INTO opening_lines (line_id, family_id, name, eco, moves_uci) VALUES (?, ?, ?, ?, ?)",
                   [(l["id"], l["fam"], l["name"], l["eco"], " ".join(l["mv"])) for l in lines])
    link_parents(db)
    mark_learnable_by_children(db)
    db.commit()
    db.close()


# ---------------------------------------------------------------- the build

def read_source(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    families = {f: dict(id=f, name=n, side=s) for f, n, s in
                db.execute("SELECT family_id, name, family_side FROM opening_families ORDER BY family_id")}
    rows = list(db.execute("SELECT line_id, family_id, parent_line_id, name, eco, moves_uci FROM opening_lines "
                           "ORDER BY line_id"))
    db.close()
    has_child = {p for _, _, p, _, _, _ in rows if p}
    lines = []
    for lid, fid, _p, name, eco, mv in rows:
        mv = mv.split()
        keys, _fen, _san = replay(mv, f"line {lid}, {name}")
        lines.append(dict(id=lid, fam=fid, name=name, eco=eco, mv=mv, keys=keys, leaf=lid not in has_child))
    return families, lines


def check_dropped_lines(lines):
    """Refuse a source whose lines are not the ones the owner reviewed for OWNER_DROPPED_LINES."""
    for l in lines:
        reviewed = R.OWNER_DROPPED_LINES.get(l["id"])
        if reviewed and reviewed != (l["name"], " ".join(l["mv"])):
            raise CatalogError(f"line {l['id']}, {l['name']}, is not the line the owner dropped, {reviewed[0]}: "
                               "review OWNER_DROPPED_LINES")


def own_count(n_plies, off):
    return sum(1 for i in range(n_plies) if i % 2 == off)


def covers(items, off):
    """CR5 to CR7: longest first, ties by moves; a line whose end another kept line's route reaches merges
    into it, unless both sides' moves differ and the routes part on an opponent's move (case 3b).

    items carry "mv" (their moves) and "keys"; returns (kept, [(merged, end position, covering item)]).
    """
    inside = defaultdict(list)  # position -> [(kept item, ply at which its route reaches it)]
    kept, merged = [], []
    for l in sorted(items, key=lambda l: (-len(l["mv"]), l["mv"])):
        mine, end = l["mv"], l["keys"][len(l["mv"])]
        cover = next((o for o, i in inside.get(end, [])
                      if o["mv"][:i] == mine or case(mine, o["mv"][:i], off) != "3b"), None)
        if cover:
            merged.append((l, end, cover))
            continue
        for i in range(1, len(mine) + 1):
            inside[l["keys"][i]].append((l, i))
        kept.append(l)
    return kept, merged


def trim_and_merge(fam, lines, routes):
    """CR4 to CR8 for one family. Return the lines left, each with its trimmed moves."""
    off = 0 if fam["side"] == "white" else 1
    items = []
    for l in lines:
        if not l["leaf"]:
            continue
        t = len(l["mv"])
        while t and (t - 1) % 2 != off:
            t -= 1
        if t:
            items.append(dict(src=l, mv=l["mv"][:t], keys=l["keys"]))
    kept, merged = covers(items, off)
    for it, end, cover in merged:
        routes.append(dict(line=it["src"], into_key=end, into=dict(id=cover["src"]["id"])))
    return [dict(id=it["src"]["id"], fam=fam["id"], name=it["src"]["name"], eco=it["src"]["eco"], src=it["src"]["mv"],
                 raw=list(it["mv"]), own=own_count(len(it["mv"]), off), own_added=0) for it in kept]


def typical(cards, key):
    groups = defaultdict(list)
    for c in cards:
        groups[min(c["own"], R.TYPICAL_POOL_FROM)].append(c[key])
    return {b: statistics.median(v) for b, v in groups.items()}


def classify(cards, masters, online):
    """CR11 and CR12: count each line, then keep, extend or drop it."""
    for c in cards:
        c["master_games"] = masters.get(c["raw"])["n"]
        c["online_games"] = online.get(c["raw"])["n"]
    tm, to = typical(cards, "master_games"), typical(cards, "online_games")
    for c in cards:
        b = min(c["own"], R.TYPICAL_POOL_FROM)
        played = lambda share: c["master_games"] >= share * tm[b] or c["online_games"] >= share * to[b]  # noqa: E731
        joke = bool(name_parts(c["name"]) & R.JOKE_NAMES)
        if joke and not played(R.JOKE_SHARE):
            c["outcome"] = "drop: joke name"
        elif c["own"] < R.SHORT_OWN_MOVES:
            c["outcome"] = "extend" if played(R.PLAYED_SHARE) else "drop: short, not played enough"
        else:
            c["outcome"] = "keep" if played(R.PLAYED_SHARE) else "drop: not played enough"
    return tm, to


def extend(c, side, masters, online, tm, to):
    """CR13: grow a short line along the most-played moves, master games first, then online games."""
    off = 0 if side == "white" else 1
    raw, own, online_steps = list(c["raw"]), c["own"], 0
    while own < R.EXTEND_CAP_OWN_MOVES:
        b = min(max(own, 3), R.TYPICAL_POOL_FROM)
        need = R.EXTEND_MIN_GAMES if own < R.EXTEND_FLOOR_OWN_MOVES else R.EXTEND_PAST_FLOOR_GAMES
        p, src = masters.get(raw), "masters"
        if p["n"] < need or not p["moves"]:
            p, src = online.get(raw), "online"
            need = R.PLAYED_SHARE * to[b] if own < R.EXTEND_FLOOR_OWN_MOVES else need * to[b] / tm[b]
            if p["n"] < need or not p["moves"]:
                break
        uci, _san, games = p["moves"][0]
        if len(raw) % 2 == off:  # the player's move
            if own >= R.EXTEND_FLOOR_OWN_MOVES and games < R.EXTEND_TOP_SHARE * p["n"]:
                break
            own += 1
        raw.append(uci)
        online_steps += src == "online"
    while raw and (len(raw) - 1) % 2 != off:  # a line ends on an own move
        raw.pop()
    c["own_added"] = own - c["own"]
    c["raw"], c["own"], c["online_steps"] = raw, own, online_steps


def normal(raw):
    """Catalog moves from explorer moves: castling as the king's two-square move."""
    board, out = chess.Board(), []
    for uci in raw:
        move = chess.Move.from_uci(EXPLORER_CASTLING.get(uci, uci) if board.piece_type_at(
            chess.parse_square(uci[:2])) == chess.KING else uci)
        out.append(move.uci())
        board.push(move)
    return out


def build_tree(fam, cards, heads):
    """CR9 and CR10 for one family: parents by position and headings where lines branch.

    Returns (heading rows, parent position of each line, position key of each row).
    """
    for c in cards:
        c["keys"], c["fen"], c["san"] = replay(c["mv"], f"line {c['id']}, {c['name']}")
    cnt, preds, info = Counter(), defaultdict(set), {}
    for c in sorted(cards, key=lambda c: c["mv"]):
        for i in range(len(c["mv"])):
            e = (c["keys"][i], c["keys"][i + 1])
            cnt[e] += 1
            preds[e[1]].add(e[0])
            info.setdefault(e, (c, i))
    route = lambda p, q: " ".join(info[(p, q)][0]["mv"][:info[(p, q)][1] + 1])  # noqa: E731
    par = {q: min(ps, key=lambda p: (-cnt[(p, q)], route(p, q))) for q, ps in preds.items()}
    ends = defaultdict(list)
    for c in sorted(cards, key=lambda c: c["id"]):
        ends[c["keys"][-1]].append(c)
    ch = defaultdict(list)
    for q in sorted(par, key=lambda q: route(par[q], q)):
        ch[par[q]].append(q)
    changed = True
    while changed:  # a position whose onward routes were re-parented elsewhere is a dead end
        changed = False
        for p in list(ch):
            for q in list(ch[p]):
                if not ch.get(q) and q not in ends:
                    ch[p].remove(q)
                    changed = True
    root = cards[0]["keys"][0]
    while len(ch[root]) == 1 and root not in ends:
        root = ch[root][0]

    def moves_to(q):
        path = []
        while q != cards[0]["keys"][0]:
            c, i = info[(par[q], q)]
            path.append(c["mv"][i])
            q = par[q]
        return path[::-1]

    def below(q):
        out, stack = [], [q]
        while stack:
            x = stack.pop()
            out += ends.get(x, [])
            stack += ch[x]
        return out

    rows, parent_pos = [], {}

    def walk(q, parent_key, parent_label, chain):
        """chain: the positions since the last row above, q included."""
        here = ends.get(q, [])
        branch = len(ch[q]) > 1
        key, label = parent_key, parent_label
        if here:
            key, label = q, short(here[0]["name"])
            for c in here:
                parent_pos[c["id"]] = parent_key
        elif branch and q != root:
            # A stored heading that ends at this branch point, or on the moves leading to it, names the row.
            on_chain = set(chain)
            seed = sorted((h for h in heads if h["keys"][-1] in on_chain), key=lambda h: (-len(h["mv"]), h["id"]))
            if seed:
                h = seed[0]
                row = dict(id=h["id"], name=h["name"], eco=h["eco"], mv=moves_to(q), new=False)
            else:
                words = [short(c["name"]).replace(",", "").split() for c in sorted(below(q), key=lambda c: c["id"])]
                common = []
                for ws in zip(*words):
                    if len(set(ws)) > 1:
                        break
                    common.append(ws[0])
                lab = " ".join(common)
                mv = moves_to(q)
                if not lab or lab == parent_label:
                    san = replay(mv)[2]
                    n = len(mv) - 1
                    lab = "after " + (f"{n // 2 + 1}." if n % 2 == 0 else f"{n // 2 + 1}…") + san[-1]
                lines_below = sorted(below(q), key=lambda c: c["mv"])
                row = dict(id=None, name=f"{fam['name']}: {lab}", eco=lines_below[0]["eco"], mv=mv, new=True)
            row["parent_key"], row["key"] = parent_key, q
            rows.append(row)
            key, label = q, short(row["name"])
        for c in ch[q]:
            walk(c, key, label, [c] if key == q or q == root else chain + [c])

    walk(cards[0]["keys"][0], None, None, [])
    return rows, parent_pos


def build(source, masters, online):
    """Build the catalog in memory. Returns (families, lines, routes, summary)."""
    families, lines = read_source(source)
    check_dropped_lines(lines)
    by_fam = defaultdict(list)
    for l in lines:
        by_fam[l["fam"]].append(l)
    routes, cards = [], []
    for fid in sorted(families):
        cards += trim_and_merge(families[fid], by_fam[fid], routes)
    tm, to = classify(cards, masters, online)
    side = {fid: f["side"] for fid, f in families.items()}
    for c in cards:
        if c["outcome"] == "extend":
            extend(c, side[c["fam"]], masters, online, tm, to)
            if c["own"] < R.SHORT_OWN_MOVES:
                c["outcome"] = "drop: cannot reach the floor"
        # Before CR14, so that a dropped line absorbs no other.
        if c["id"] in R.OWNER_DROPPED_LINES and not c["outcome"].startswith("drop"):
            c["outcome"] = "drop: owner's decision, lost its named move"
        c["mv"] = normal(c["raw"])
    learn = sorted((c for c in cards if not c["outcome"].startswith("drop")), key=lambda c: c["id"])
    # CR14: an extended line whose end lies on another learnable line's route merges into it.
    for c in learn:
        c["keys"] = replay(c["mv"])[0]
    on_path = defaultdict(set)
    for c in learn:
        for k in c["keys"][1:]:
            on_path[(c["fam"], k)].add(c["id"])
    merged = set()
    for c in learn:
        if c["outcome"] != "extend":
            continue
        others = on_path[(c["fam"], c["keys"][-1])] - {c["id"]} - merged
        if others:
            c["outcome"] = "merge: extension reaches another line"
            merged.add(c["id"])
            routes.append(dict(line=dict(id=c["id"], name=c["name"], eco=c["eco"], mv=c["src"], fam=c["fam"]),
                               into_key=None, into=dict(id=min(others))))
    learn = [c for c in learn if c["id"] not in merged]
    # Extension can make a line redundant: CR5 to CR7 again on the final moves.
    again = []
    for fid in sorted(families):
        fl = [c for c in learn if c["fam"] == fid]
        kept, gone = covers(fl, 0 if families[fid]["side"] == "white" else 1)
        for c, end, cover in gone:
            c["outcome"] = "merge: covered after extension"
            routes.append(dict(line=dict(id=c["id"], name=c["name"], eco=c["eco"], mv=c["src"], fam=fid),
                               into_key=end, into=dict(id=cover["id"])))
        again += kept
    learn = sorted(again, key=lambda c: c["id"])

    out_lines, out_fams = [], []
    next_id = max(l["id"] for l in lines) + 1
    pos_row = {}
    for fid in sorted(families):
        fl = [c for c in learn if c["fam"] == fid]
        if not fl:
            continue
        out_fams.append(families[fid])
        heads = [l for l in by_fam[fid] if not l["leaf"]]
        rows, parent_pos = build_tree(families[fid], fl, heads)
        for r in sorted((r for r in rows if r["new"]), key=lambda r: r["mv"]):
            r["id"], next_id = next_id, next_id + 1
        for r in rows:
            pos_row[(fid, r["key"])] = r["id"]
        for c in fl:
            pos_row.setdefault((fid, c["keys"][-1]), c["id"])
        for r in rows:
            keys, fen, _ = replay(r["mv"])
            out_lines.append(dict(id=r["id"], fam=fid, parent=pos_row.get((fid, r["parent_key"])), name=r["name"],
                                  eco=r["eco"], mv=r["mv"], fen=fen, learnable=0, own_added=0, changed=False,
                                  master_games=masters.data.get(",".join(r["mv"]), {}).get("n"),
                                  online_games=online.data.get(",".join(r["mv"]), {}).get("n")))
        for c in fl:
            # CR4 cut the stored last opponent move and CR13 grew the line along another one.
            changed = c["own_added"] > 0 and c["mv"][:len(c["src"])] != c["src"]
            out_lines.append(dict(id=c["id"], fam=fid, parent=pos_row.get((fid, parent_pos.get(c["id"]))),
                                  name=c["name"], eco=c["eco"], mv=c["mv"], fen=c["fen"], learnable=1,
                                  own_added=c["own_added"], changed=changed,
                                  master_games=masters.get(c["raw"])["n"], online_games=online.get(c["raw"])["n"]))
    # CR8: every merged line's stored moves point at the row it merged into.
    alive = {l["id"] for l in out_lines}
    by_id_moves = {(l["fam"], " ".join(l["mv"])) for l in out_lines}
    out_routes, unrouted = [], 0
    for r in routes:
        l = r["line"]
        fam = l.get("fam", next(x["fam"] for x in lines if x["id"] == l["id"]))
        target = pos_row.get((fam, r["into_key"])) if r["into_key"] else None
        if target is None and r["into"] is not None and r["into"]["id"] in alive:
            target = r["into"]["id"]
        if target is None or (fam, " ".join(l["mv"])) in by_id_moves:
            unrouted += 1  # its target was dropped, or its moves are a row of their own
            continue
        out_routes.append(dict(fam=fam, mv=l["mv"], line_id=target, name=l["name"], eco=l["eco"]))
    learnable = [l for l in out_lines if l["learnable"]]
    own = sorted(own_count(len(l["mv"]), 0 if families[l["fam"]]["side"] == "white" else 1) for l in learnable)
    summary = dict(
        families=len(out_fams), families_dropped=sorted(f["name"] for f in families.values() if f not in out_fams),
        learnable_before=sum(1 for l in lines if l["leaf"]), after_trim_and_merge=len(cards),
        outcomes=dict(sorted(Counter(c["outcome"] for c in cards).items())),
        extended_using_online=sum(1 for c in cards if c.get("online_steps")),
        learnable=len(learnable), headings=len(out_lines) - len(learnable),
        new_headings=sum(1 for l in out_lines if l["id"] >= max(x["id"] for x in lines) + 1),
        learnable_with_children=sum(1 for l in learnable if any(x["parent"] == l["id"] for x in out_lines)),
        median_own_moves=own[len(own) // 2], under_floor=sum(1 for x in own if x < R.SHORT_OWN_MOVES),
        learnable_by_own_moves=dict(sorted(Counter(own).items())), routes=len(out_routes),
        merged_lines_without_route=unrouted,
        typical_master_games=dict(sorted(tm.items())), typical_online_games=dict(sorted(to.items())))
    return out_fams, out_lines, out_routes, summary


def write(path, families, lines, routes):
    """CR16: one SQLite file with the three catalog tables."""
    db = sqlite3.connect(path)
    db.executescript(CATALOG_SCHEMA)
    db.executemany("INSERT INTO opening_families VALUES (?, ?, ?)",
                   [(f["id"], f["name"], f["side"]) for f in families])
    db.executemany("INSERT INTO opening_lines VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                   [(l["id"], l["fam"], l["parent"], l["name"], l["eco"], " ".join(l["mv"]), l["fen"],
                     l["master_games"], l["online_games"], l["learnable"], l["own_added"], int(l["changed"]))
                    for l in sorted(lines, key=lambda l: l["id"])])
    db.executemany("INSERT INTO opening_line_routes VALUES (?, ?, ?, ?, ?)",
                   [(r["fam"], " ".join(r["mv"]), r["line_id"], r["name"], r["eco"])
                    for r in sorted(routes, key=lambda r: (r["fam"], r["mv"]))])
    db.commit()
    db.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", default=SOURCE, help="catalog to read the source lines from (read-only)")
    ap.add_argument("--from-list", action="store_true",
                    help="write a source catalog with every line of the Lichess opening list, and do not build")
    ap.add_argument("--out", required=True, help="new SQLite file to write; must not exist")
    ap.add_argument("--masters", default=DATA / "masters.json", help="master-games counts file")
    ap.add_argument("--online", default=DATA / "online.json", help="online-games counts file")
    ap.add_argument("--fetch", action="store_true", help="fetch counts missing from the files and add them")
    ap.add_argument("--summary", help="also write the summary as JSON to this file")
    args = ap.parse_args(argv)
    if os.path.exists(args.out):
        sys.exit(f"{args.out} exists; the tool writes a new file and never overwrites one")
    if args.from_list:
        try:
            families, lines = source_from_list(known=args.source)
        except CatalogError as e:
            sys.exit(f"source not written: {e}")
        write_source(args.out, families, lines)
        print(f"{len(lines)} lines, {len(families)} families, {sum(l['leaf'] for l in lines)} without a longer line")
        return
    masters = Counts(args.masters, R.MASTERS_URL, fetch=args.fetch)
    online = Counts(args.online, R.ONLINE_URL, token=True, fetch=args.fetch)
    try:
        families, lines, routes, summary = build(args.source, masters, online)
    except CatalogError as e:
        sys.exit(f"catalog not built: {e}")
    finally:
        masters.save()
        online.save()
    write(args.out, families, lines, routes)
    text = json.dumps(summary, ensure_ascii=False, indent=1)
    if args.summary:
        Path(args.summary).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
