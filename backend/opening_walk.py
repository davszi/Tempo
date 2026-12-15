"""Each opening's main line and the default walk order of its lines (Batching record, sections 5 and 6).

The walk is fixed for an opening: batch 1 starts with the main line, then the lines come in the order of a
pre-order depth-first walk of the opening's tree. Children of a position are walked with the main line's move
first; at a split where the opponent chooses, the reply masters play most comes next; where no count exists,
catalog order decides (the line ID of the first line through the move).

The app reads the result from `opening_walk.json`, built from the catalog and the main-line evidence with

    python -m backend.opening_walk

so the app needs neither the evidence files nor the masters counts at run time. This is the same walk as
`docs/topics/learning-redesign/learning_figures.py` (Opening.order and Opening.walk), whose asserts check the
record's worked examples.
"""

import csv
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WALK_FILE = Path(__file__).with_name("opening_walk.json")
EVIDENCE = ROOT / "docs/topics/learning-redesign/evidence/main-lines"
MASTERS_CACHE = ROOT / "docs/topics/catalog-data/evidence/rebuild-analysis/masters.json"
MASTERS_EXTRA = EVIDENCE / "masters_extra.json"
CATALOG = Path(__file__).with_name("tempo_demo.sqlite")
_CASTLE = {"e1h1": "e1g1", "e1a1": "e1c1", "e8h8": "e8g8", "e8a8": "e8c8"}   # the explorer writes castling as king takes rook


def _counts_file(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return {key: {_CASTLE.get(move[0], move[0]): move[2] for move in value["moves"]} for key, value in data.items()}


class _Masters:
    def __init__(self, cache, extra):
        self.cache, self.extra = cache, extra

    def counts(self, prefix, moves):
        """Master games of each move at a position, or None when no count is stored (learning_figures.master_counts)."""
        key = ",".join(prefix)
        cache, extra = self.cache, self.extra
        if key in cache and all(move in cache[key] for move in moves):
            return {move: cache[key][move] for move in moves}
        if key in extra:
            return {move: extra[key].get(move, 0) for move in moves}
        if key in cache and any(move in cache[key] for move in moves):
            return {move: cache[key].get(move, -1) for move in moves}
        return None


def family_walk(lines, main_line_id, side, masters):
    """The walk order of one opening's learnable lines: the main line first, then depth first.

    `lines` maps line ID to its UCI moves; `side` is "white" or "black".
    """
    kids, first, ends = {}, {}, {}
    for line_id in sorted(lines):
        moves = lines[line_id]
        for index, move in enumerate(moves):
            prefix = tuple(moves[:index])
            children = kids.setdefault(prefix, [])
            if move not in children:
                children.append(move)
            first.setdefault(prefix + (move,), line_id)
        ends.setdefault(tuple(moves), []).append(line_id)
    main = lines[main_line_id]
    own_first = 0 if side == "white" else 1

    def order(prefix):
        children = kids.get(prefix, [])
        main_move = main[len(prefix)] if tuple(main[:len(prefix)]) == prefix and len(prefix) < len(main) else None
        own_turn = len(prefix) % 2 == own_first
        counts = (None if own_turn else masters.counts(prefix, children)) or {}
        return sorted(children, key=lambda move: (move != main_move, -counts.get(move, -1), first[prefix + (move,)]))

    walk = []

    def visit(prefix):
        walk.extend(ends.get(prefix, []))
        for move in order(prefix):
            visit(prefix + (move,))

    visit(())
    walk.remove(main_line_id)
    return [main_line_id, *walk]


def build(catalog=CATALOG, out=WALK_FILE):
    masters = _Masters(_counts_file(MASTERS_CACHE), _counts_file(MASTERS_EXTRA))
    with open(EVIDENCE / "main_lines.csv", encoding="utf-8", newline="") as handle:
        main_lines = {int(row["family_id"]): int(row["main_line_id"]) for row in csv.DictReader(handle)}
    db = sqlite3.connect(f"file:{catalog}?mode=ro", uri=True)
    result = {}
    for family_id, side in db.execute("SELECT family_id, family_side FROM opening_families ORDER BY family_id"):
        lines = {line_id: moves.split() for line_id, moves in db.execute(
            "SELECT line_id, moves_uci FROM opening_lines WHERE family_id = ? AND learnable = 1", (family_id,))}
        if not lines:
            continue
        main = main_lines.get(family_id)
        if main not in lines:
            raise ValueError(f"Family {family_id} has no learnable main line in main_lines.csv")
        result[str(family_id)] = {"main_line_id": main, "walk": family_walk(lines, main, side, masters)}
    out.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    return result


_LOADED = None


def load(path=WALK_FILE):
    """{family_id: {"main_line_id": int, "walk": [line IDs]}} as the app uses it."""
    global _LOADED
    if _LOADED is None or path != WALK_FILE:
        data = {int(key): value for key, value in json.loads(Path(path).read_text(encoding="utf-8")).items()}
        if path != WALK_FILE:
            return data
        _LOADED = data
    return _LOADED


if __name__ == "__main__":
    families = build()
    print(f"Wrote {WALK_FILE.name}: {len(families)} openings, {sum(len(f['walk']) for f in families.values())} lines",
          file=sys.stderr)
