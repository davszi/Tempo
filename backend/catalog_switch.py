"""Move a database to the app's opening catalog when the backend starts, keeping its practice data.

`Store(path, catalog=CATALOG)` calls `adopt` inside its opening transaction, after the layout upgrades, so a
start either ends on the catalog of `catalog_data/catalog.sqlite` or leaves the database as it was. The table
`catalog_switches` holds the SHA-256 of the catalog's rows, so a later start with the same file changes nothing.

Every line that practice data refers to is looked up in the new catalog, inside its opening (`Catalog.find`):

1. a line of the opening list keeps its ID when it has the same name or moves, even if a build cut or grew it;
2. any line with the same moves;
3. the line or heading that a merged line's stored moves lead to (`opening_line_routes`), compared without a
   last opponent's move, which CR4 cuts;
4. a line, else a heading, that ends on the same position.

An ID above LIST_LINES belongs to a heading that a build named and numbered itself. It means another position in
another build, so it never identifies a line. A line found by none of these stays in this database as a heading,
under the longest line it extends: whoever holds it can still review it, and nobody can start it.

What practice data becomes when its line changes:

- **Events and study attempts** all stay and point at the new line. An event stores a move's index, not the move.
  When the line's moves differ, `practice_events.recorded_moves_uci` keeps the moves the index counts in.
- **Progress** (`player_lines`) moves with its memory, its due date and its failed reviews. No grade is added and
  nothing is recalculated: moves of the new line that the player never played come up in its next review.
- **Two rows for one line.** The line's own row stays untouched when it has a review, because only those reviews
  tested the moves it asks. Otherwise the row reviewed last stays, due at the earliest date of all the rows.
  `player_lines.moved_from` keeps the other rows, and a row whose line had other moves, as they were.
- **Batches.** A batch still in study teaches the new line's moves. A finished batch keeps the moves it taught.
"""

import hashlib
import json
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from sqlite3 import Row, connect
from typing import NamedTuple

from .batches import board_keys
from .catalog_build import replay
from .learning import Learning
from .store import timestamp

LIST_LINES = 3865   # the lines of the opening list, whose row is their ID
TABLES = {"opening_families": "family_id", "opening_lines": "line_id", "opening_line_routes": "family_id, moves_uci"}
PRACTICE_TABLES = ("practice_events", "player_lines", "study_batch_items", "study_attempts")
PROGRESS = ("learned_at", "last_reviewed_at", "next_review_at", "fsrs_state", "fails_in_row", "to_relearn")


class Place(NamedTuple):
    """Where a line of the old catalog is in the new one."""
    line_id: int
    same: bool       # the line itself (rules 1 and 2), not one it merged into
    old_moves: str   # the moves it had
    changed: bool    # the new line has other moves


def trimmed(moves, side):
    """A line's moves up to the family side's last one (CR4)."""
    moves = moves.split()
    if len(moves) % 2 != (side == "white"):
        moves.pop()
    return tuple(moves)


class Catalog:
    """The rows of a catalog file, with the lookups that place an older line."""

    def __init__(self, path):
        with closing(connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = Row
            self.rows = {table: [dict(row) for row in db.execute(f"SELECT * FROM {table} ORDER BY {order}")]
                         for table, order in TABLES.items()}
        self.digest = hashlib.sha256(json.dumps(self.rows).encode()).hexdigest()
        self.families = {row["name"]: row["family_id"] for row in self.rows["opening_families"]}
        self.sides = {row["family_id"]: row["family_side"] for row in self.rows["opening_families"]}
        self.lines = {row["line_id"]: row for row in self.rows["opening_lines"]}
        self.by_moves = {(row["family_id"], row["moves_uci"]): line_id for line_id, row in self.lines.items()}
        self.by_position, self.by_route = defaultdict(list), defaultdict(list)
        for line_id, row in sorted(self.lines.items(), key=lambda item: (-item[1]["learnable"], item[0])):
            self.by_position[row["family_id"], " ".join(row["position"].split()[:2])].append(line_id)
        for row in self.rows["opening_line_routes"]:
            self.by_route[row["family_id"], trimmed(row["moves_uci"], self.sides[row["family_id"]])].append(row)

    def find(self, line):
        """The new line for an old one (rules 1 to 4), or None."""
        family_id, moves = self.families.get(line["family"]), line["moves_uci"]
        if family_id is None:
            return None
        listed = self.lines.get(line["line_id"]) if line["line_id"] <= LIST_LINES else None
        if (listed and listed["family_id"] == family_id
                and (listed["name"] == line["name"] or listed["moves_uci"] == moves)):
            return self.place(line, line["line_id"], True)
        if (family_id, moves) in self.by_moves:
            return self.place(line, self.by_moves[family_id, moves], True)
        played = trimmed(moves, self.sides[family_id])
        routes = self.by_route.get((family_id, played)) if played else None
        if routes:
            route = min(routes, key=lambda r: (r["moves_uci"] != moves, r["name"] != line["name"], r["moves_uci"]))
            return self.place(line, route["line_id"], False)
        ends = self.by_position.get((family_id, replay(moves.split())[0][-1]))
        return self.place(line, ends[0], False) if ends else None

    def place(self, line, line_id, same):
        return Place(line_id, same, line["moves_uci"], self.lines[line_id]["moves_uci"] != line["moves_uci"])


def check_references(db, when):
    broken = sorted({f"{row['table']} to {row['parent']}" for row in db.execute("PRAGMA foreign_key_check")})
    if broken:
        raise ValueError(f"Rows point at missing rows {when}: {', '.join(broken)}. The database was not changed.")


def adopt(db, path):
    """Give the database the catalog of `path`; False when it already has it. The caller owns the transaction."""
    new = Catalog(path)
    last = db.execute("SELECT catalog FROM catalog_switches ORDER BY switch_id DESC LIMIT 1").fetchone()
    if last and last["catalog"] == new.digest:
        return False
    check_references(db, "before the switch to the new opening catalog")
    old_families = {row["family_id"]: dict(row) for row in db.execute("SELECT * FROM opening_families")}
    # Shorter lines first, so a line that stays without a counterpart finds a shorter one to hang under.
    held = [dict(row, family=old_families[row["family_id"]]["name"]) for row in db.execute(
        f"""SELECT * FROM opening_lines WHERE line_id IN
            ({" UNION ".join(f"SELECT line_id FROM {table}" for table in PRACTICE_TABLES)}) ORDER BY LENGTH(moves_uci), line_id""")]
    places = {line["line_id"]: new.find(line) for line in held}
    families = _keep_families(db, new, old_families, [line for line in held if places[line["line_id"]] is None])
    for line in held:
        if places[line["line_id"]] is None:
            places[line["line_id"]] = _keep_line(new, line, families[line["family_id"]])
    batch_items = _items_in_study(db, new, old_families, places)

    for table in reversed(TABLES):
        db.execute(f"DELETE FROM {table}")
    for table, rows in new.rows.items():
        columns = list(rows[0])
        db.executemany(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})",
                       [tuple(row.values()) for row in rows])

    _move_references(db, families, places)
    db.executemany("UPDATE study_batch_items SET moves_uci = ?, new_own_moves = ? WHERE batch_id = ? AND position = ?",
                   batch_items)
    _move_progress(db, places)
    check_references(db, "after the switch to the new opening catalog")
    db.execute("INSERT INTO catalog_switches (catalog, switched_at) VALUES (?, ?)",
               (new.digest, timestamp(datetime.now(timezone.utc))))
    return True


def _keep_families(db, new, old_families, kept_lines):
    """{old family ID: new family ID}; a family the new catalog lacks is added when practice data needs it."""
    needed = {line["family_id"] for line in kept_lines}
    needed |= {row["family_id"] for row in db.execute("SELECT DISTINCT family_id FROM study_batches")}
    ids = {}
    for family_id, family in old_families.items():
        if family["name"] in new.families:
            ids[family_id] = new.families[family["name"]]
        elif family_id in needed:
            ids[family_id] = family_id if family_id not in new.sides else max(*new.sides, *old_families) + 1
            new.families[family["name"]] = ids[family_id]
            new.sides[ids[family_id]] = family["family_side"]
            new.rows["opening_families"].append({**family, "family_id": ids[family_id]})
    return ids


def _keep_line(new, line, family_id):
    """Add a line without a counterpart to the new rows, as a heading under the longest line it extends."""
    line_id = line["line_id"] if line["line_id"] not in new.lines else max(new.lines) + 1
    moves = line["moves_uci"].split()
    parent = next((new.by_moves[family_id, prefix] for prefix in
                   (" ".join(moves[:size]) for size in range(len(moves) - 1, 0, -1))
                   if (family_id, prefix) in new.by_moves), None)
    row = {column: line[column] for column in new.rows["opening_lines"][0]}
    row.update(line_id=line_id, family_id=family_id, parent_line_id=parent, learnable=0)
    new.rows["opening_lines"].append(row)
    new.lines[line_id] = row
    new.by_moves[family_id, line["moves_uci"]] = line_id
    return Place(line_id, True, line["moves_uci"], False)


def _items_in_study(db, new, old_families, places):
    """[(moves, new own moves, batch, position)] for each line of a batch in study whose moves change."""
    def own_moves(paths, side):
        """Each own move once per board, as a batch counts them (batches.py)."""
        return {pair for path in paths for pair in list(zip(board_keys(tuple(path)), path))[side == "black"::2]}

    items = []
    for item in db.execute("""SELECT * FROM study_batch_items JOIN study_batches USING (batch_id)
                              WHERE status = 'in_study' AND line_id IS NOT NULL""").fetchall():
        place = places[item["line_id"]]
        if not place.changed:
            continue
        side = old_families[item["family_id"]]["family_side"]
        moves = new.lines[place.line_id]["moves_uci"]
        known = own_moves(Learning.known_paths(db, item["player_id"], item["family_id"]), side)
        added = len(own_moves([moves.split()], side) - known)
        items.append((moves, item["new_own_moves"] + added, item["batch_id"], item["position"]))
    return items


def _move_references(db, families, places):
    """Point batches, batch items, study attempts and practice events at their new families and lines."""
    # Each row is updated by its own key: an old ID can be the new ID of another line.
    db.executemany("UPDATE study_batches SET family_id = ? WHERE batch_id = ?",
                   [(families[row["family_id"]], row["batch_id"]) for row in
                    db.execute("SELECT batch_id, family_id FROM study_batches").fetchall()])
    changed = {line_id: place for line_id, place in places.items() if place.line_id != line_id or place.changed}
    for table, key in (("practice_events", "event_id"), ("study_attempts", "attempt_id"),
                       ("study_batch_items", "rowid")):
        rows = [(row["line_id"], row["key"]) for row in db.execute(
            f"SELECT line_id, {key} AS key FROM {table} WHERE line_id IS NOT NULL") if row["line_id"] in changed]
        if table == "practice_events":
            db.executemany("UPDATE practice_events SET recorded_moves_uci = COALESCE(recorded_moves_uci, ?) "
                           "WHERE event_id = ?",
                           [(changed[line_id].old_moves, at) for line_id, at in rows if changed[line_id].changed])
        db.executemany(f"UPDATE {table} SET line_id = ? WHERE {key} = ?",
                       [(changed[line_id].line_id, at) for line_id, at in rows])


def _move_progress(db, places):
    """Move each player's progress to its new line, one row per line (module docstring, "Two rows for one line")."""
    def own(row):
        return places[row["line_id"]].same

    rows_of = defaultdict(list)
    for row in db.execute("SELECT * FROM player_lines ORDER BY player_id, line_id"):
        rows_of[row["player_id"], places[row["line_id"]].line_id].append(dict(row))
    gone, moved = [], []
    for (player_id, line_id), rows in rows_of.items():
        if len(rows) == 1 and rows[0]["line_id"] == line_id and not places[line_id].changed:
            continue
        best = max(rows, key=lambda row: (own(row) and row["last_reviewed_at"] is not None,
                                          row["last_reviewed_at"] or "", own(row)))
        due = best["next_review_at"] if own(best) and best["last_reviewed_at"] else min(
            row["next_review_at"] for row in rows)
        history = []
        for row in rows:
            history += json.loads(row["moved_from"] or "[]")
            place = places[row["line_id"]]
            if row is not best or place.changed:
                history.append({"line_id": row["line_id"], "moves_uci": place.old_moves,
                                **{column: row[column] for column in PROGRESS}})
            gone.append((player_id, row["line_id"]))
        moved.append({**best, "line_id": line_id, "next_review_at": due,
                      "moved_from": json.dumps(history) if history else None})
    db.executemany("DELETE FROM player_lines WHERE player_id = ? AND line_id = ?", gone)
    for row in moved:
        db.execute(f"INSERT INTO player_lines ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",
                   tuple(row.values()))
