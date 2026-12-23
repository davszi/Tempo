"""SQLite persistence for the TEMPO catalog and practice history."""

from contextlib import contextmanager
from datetime import timezone
from sqlite3 import Row, connect


FAMILY_SIDES = ("white", "black")

# Family-side decisions from docs/topics/catalog-data/catalog-data.md.
SIDE_OVERRIDES = {
    "Queen's Gambit": "white",
    "Benko Gambit": "black",
    "Four Knights Game": "white",
}
VARIATION_SUFFIXES = (" Accepted", " Declined")

CATALOG_SCHEMA = """
CREATE TABLE IF NOT EXISTS opening_families (
    family_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    family_side TEXT NOT NULL CHECK (family_side IN ('white', 'black'))
);

CREATE TABLE IF NOT EXISTS opening_lines (
    line_id INTEGER PRIMARY KEY,
    family_id INTEGER NOT NULL REFERENCES opening_families,
    parent_line_id INTEGER REFERENCES opening_lines,
    name TEXT NOT NULL,
    eco TEXT NOT NULL,
    moves_uci TEXT NOT NULL,
    position TEXT,
    master_games INTEGER,
    online_games INTEGER,
    learnable INTEGER NOT NULL DEFAULT 1 CHECK (learnable IN (0, 1)),
    own_moves_added INTEGER NOT NULL DEFAULT 0,   -- the player's own moves the rebuild added (CR13)
    original_move_changed INTEGER NOT NULL DEFAULT 0 CHECK (original_move_changed IN (0, 1)),
    UNIQUE (family_id, moves_uci)
);

CREATE INDEX IF NOT EXISTS opening_lines_family ON opening_lines (family_id);
CREATE INDEX IF NOT EXISTS opening_lines_parent ON opening_lines (parent_line_id);

CREATE TABLE IF NOT EXISTS opening_line_routes (
    family_id INTEGER NOT NULL REFERENCES opening_families,
    moves_uci TEXT NOT NULL,
    line_id INTEGER NOT NULL REFERENCES opening_lines,
    name TEXT NOT NULL,
    eco TEXT NOT NULL,
    PRIMARY KEY (family_id, moves_uci)
);
"""

# The columns of CATALOG_SCHEMA that an existing opening_lines table gains when the backend opens it: which lines
# the rebuild extended. A catalog built before these columns existed marks no line.
EXTENSION_COLUMNS = {
    "own_moves_added": "INTEGER NOT NULL DEFAULT 0",
    "original_move_changed": "INTEGER NOT NULL DEFAULT 0 CHECK (original_move_changed IN (0, 1))",
}

PRACTICE_SCHEMA = """
CREATE TABLE IF NOT EXISTS practice_events (
    event_id INTEGER PRIMARY KEY,
    player_id TEXT NOT NULL,
    line_id INTEGER NOT NULL REFERENCES opening_lines,
    session_id TEXT,
    event_type TEXT NOT NULL CHECK (
        event_type IN ('line_suggested', 'move_attempted', 'session_completed')
    ),
    mode TEXT NOT NULL CHECK (mode IN ('learning', 'repeating')),
    side TEXT CHECK (side IN ('white', 'black', 'both')),
    occurred_at TEXT NOT NULL,
    move_index INTEGER,
    is_correct INTEGER CHECK (is_correct IN (0, 1)),
    response_time_ms INTEGER CHECK (response_time_ms >= 0),
    fsrs_rating TEXT CHECK (fsrs_rating IN ('Again', 'Hard', 'Good', 'Easy')),
    recorded_moves_uci TEXT    -- the line's moves at the time, when a catalog switch gave the event's line others
);

CREATE TABLE IF NOT EXISTS player_lines (
    player_id TEXT NOT NULL,
    line_id INTEGER NOT NULL REFERENCES opening_lines,
    learned_at TEXT NOT NULL,
    last_reviewed_at TEXT,
    next_review_at TEXT NOT NULL,
    fsrs_state TEXT NOT NULL,
    fails_in_row INTEGER NOT NULL DEFAULT 0,   -- failed reviews (Again) in a row (R23)
    to_relearn INTEGER NOT NULL DEFAULT 0,     -- listed under "To relearn": reviews pause (R23)
    moved_from TEXT,           -- JSON, the progress rows a catalog switch moved or joined here, as they were
    PRIMARY KEY (player_id, line_id)
);

-- Each catalog this database was given, the last one current (catalog_switch.py).
CREATE TABLE IF NOT EXISTS catalog_switches (
    switch_id INTEGER PRIMARY KEY,
    catalog TEXT NOT NULL,      -- SHA-256 of the catalog's rows
    switched_at TEXT NOT NULL
);

-- Learning in batches (Batching and Studying records): a batch of one opening, studied in study sessions.
CREATE TABLE IF NOT EXISTS study_batches (
    batch_id INTEGER PRIMARY KEY,
    player_id TEXT NOT NULL,
    family_id INTEGER NOT NULL REFERENCES opening_families,
    status TEXT NOT NULL CHECK (status IN ('in_study', 'finished')),
    created_at TEXT NOT NULL,
    sessions_done INTEGER NOT NULL DEFAULT 0,
    window_start_day TEXT,      -- the player's day the current study window started (R14)
    last_session_day TEXT,      -- the player's day of the last study session that counted
    finished_at TEXT
);

-- A batch's lines in walk order: a catalog line, or a joining branch (line_id NULL, its moves up to the join).
CREATE TABLE IF NOT EXISTS study_batch_items (
    batch_id INTEGER NOT NULL REFERENCES study_batches,
    position INTEGER NOT NULL,
    line_id INTEGER REFERENCES opening_lines,
    moves_uci TEXT NOT NULL,
    new_own_moves INTEGER NOT NULL,
    PRIMARY KEY (batch_id, position)
);

-- Every study and relearn attempt (R16): its batch, study session number and step, each move with its time.
CREATE TABLE IF NOT EXISTS study_attempts (
    attempt_id INTEGER PRIMARY KEY,
    player_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('study', 'relearn')),
    batch_id INTEGER REFERENCES study_batches,
    session_number INTEGER,
    step TEXT NOT NULL CHECK (step IN ('show', 'fading', 'recall')),
    line_id INTEGER REFERENCES opening_lines,
    moves_uci TEXT NOT NULL,
    move_index INTEGER NOT NULL,
    move_uci TEXT NOT NULL,
    is_correct INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    response_time_ms INTEGER CHECK (response_time_ms >= 0),
    occurred_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS study_batches_player ON study_batches (player_id, family_id);
CREATE INDEX IF NOT EXISTS practice_events_player ON practice_events (player_id, event_id);
CREATE INDEX IF NOT EXISTS player_lines_due ON player_lines (player_id, next_review_at);
"""

# The columns of PRACTICE_SCHEMA that an existing table gains when the backend opens it: Repeating's fail count
# and "To relearn" (R23), and what a catalog switch keeps about a line's earlier moves and progress.
PRACTICE_COLUMNS = {
    "player_lines": {"fails_in_row": "INTEGER NOT NULL DEFAULT 0", "to_relearn": "INTEGER NOT NULL DEFAULT 0",
                     "moved_from": "TEXT"},
    "practice_events": {"recorded_moves_uci": "TEXT"},
}

# A line can be learned when the catalog marks it learnable: the import tool (catalog_build.py) sets the flag,
# and an older catalog gets it from "no other line extends it" when it is upgraded.
LEARNABLE = "o.learnable = 1"


def timestamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def run_statements(db, script):
    # executescript would commit the open transaction, so run each statement on its own.
    for statement in script.strip().rstrip(";").split(";"):
        db.execute(statement)


def family_name(name):
    """Fold an Accepted or Declined family into its gambit."""
    for suffix in VARIATION_SUFFIXES:
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def family_side(name, known_sides=()):
    """Return the side a family belongs to, or raise when it cannot be decided."""
    if name in SIDE_OVERRIDES:
        return SIDE_OVERRIDES[name]
    if "Defense" in name or "Defence" in name:
        return "black"
    sides = {side for side in known_sides if side in FAMILY_SIDES}
    if len(sides) == 1:
        return sides.pop()
    raise ValueError(f"Opening family {name!r} needs a side: white or black")


def link_parents(db):
    """Point each line at the longest other line of its family that it extends."""
    families = {}
    lines = db.execute("SELECT line_id, family_id, moves_uci FROM opening_lines").fetchall()
    for line in lines:
        families.setdefault(line["family_id"], {})[line["moves_uci"]] = line["line_id"]
    updates = []
    for line in lines:
        known = families[line["family_id"]]
        moves = line["moves_uci"].split()
        parent = next(
            (known[prefix] for prefix in (" ".join(moves[:size]) for size in range(len(moves) - 1, 0, -1))
             if prefix in known),
            None,
        )
        updates.append((parent, line["line_id"]))
    db.executemany("UPDATE opening_lines SET parent_line_id = ? WHERE line_id = ?", updates)


def link_new_line(db, family_id, line_id, moves):
    """Hang one line under the longest line of its family it extends; adopt the longer lines it starts."""
    rows = db.execute("SELECT line_id, moves_uci, parent_line_id FROM opening_lines WHERE family_id = ?",
                      (family_id,)).fetchall()
    by_moves = {row["moves_uci"]: row for row in rows}
    parent = next((by_moves[prefix]["line_id"] for prefix in
                   (" ".join(moves[:size]) for size in range(len(moves) - 1, 0, -1)) if prefix in by_moves), None)
    db.execute("UPDATE opening_lines SET parent_line_id = ? WHERE line_id = ?", (parent, line_id))
    for row in rows:
        longer = row["moves_uci"].split()
        if len(longer) > len(moves) and longer[:len(moves)] == moves and row["parent_line_id"] == parent:
            db.execute("UPDATE opening_lines SET parent_line_id = ? WHERE line_id = ?", (line_id, row["line_id"]))
    for changed in (line_id, parent):
        if changed is not None:
            db.execute("""UPDATE opening_lines SET learnable = NOT EXISTS
                          (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = ?) WHERE line_id = ?""",
                       (changed, changed))


def mark_learnable_by_children(db):
    """The rule before the rebuild: a line is learnable when no other line hangs under it."""
    db.execute("""UPDATE opening_lines SET learnable = NOT EXISTS
                  (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = opening_lines.line_id)""")


def is_learnable(db, line_id):
    row = db.execute(
        f"SELECT {LEARNABLE} AS learnable FROM opening_lines AS o WHERE o.line_id = ?", (line_id,)
    ).fetchone()
    if row is None:
        raise LookupError("Unknown opening line")
    return bool(row["learnable"])


class Store:
    """Open a short-lived connection for each database operation.

    Opening upgrades an older layout. With `catalog`, a catalog file, it also moves the database to that
    catalog and keeps its practice data (catalog_switch.py). Both happen in one transaction.
    """

    def __init__(self, path, catalog=None):
        self.path = path
        # SQLite table rebuilds require foreign keys off on this connection.
        # Check all references before committing the rebuild.
        with self.transaction(write=True, foreign_keys=False) as db:
            columns = {row["name"] for row in db.execute("PRAGMA table_info(opening_lines)")}
            if columns and ("parent_line_id" not in columns
                            or columns & {"opening_family", "side_in_games"}):
                self._rebuild_catalog(db, columns)
            elif columns and "learnable" not in columns:
                self._add_rebuild_columns(db)
            run_statements(db, CATALOG_SCHEMA + PRACTICE_SCHEMA)
            for table, added in {"opening_lines": EXTENSION_COLUMNS, **PRACTICE_COLUMNS}.items():
                present = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
                for column, declaration in added.items():
                    if column not in present:
                        db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")
            if catalog is not None:
                from .catalog_switch import adopt

                adopt(db, catalog)

    @staticmethod
    def _rebuild_catalog(db, columns):
        """Move an older catalog to the current layout, keeping every line ID."""
        if "opening_family" in columns:
            side = "family_side" if "family_side" in columns else "NULL"
            rows = db.execute(f"""
                SELECT line_id, opening_family AS family, NULL AS family_id,
                       {side} AS side, name, eco, moves_uci
                FROM opening_lines
            """).fetchall()
        else:
            rows = db.execute("""
                SELECT o.line_id, f.name AS family, f.family_id, f.family_side AS side,
                       o.name, o.eco, o.moves_uci
                FROM opening_lines AS o
                JOIN opening_families AS f USING (family_id)
            """).fetchall()

        own_sides, merged_sides, kept_ids = {}, {}, {}
        for row in rows:
            name = family_name(row["family"])
            merged_sides.setdefault(name, set()).add(row["side"])
            if name == row["family"]:
                own_sides.setdefault(name, set()).add(row["side"])
                if row["family_id"] is not None:
                    kept_ids[name] = row["family_id"]
        sides = {
            name: family_side(name, own_sides.get(name) or merged_sides[name])
            for name in merged_sides
        }

        db.execute("DROP TABLE opening_lines")
        db.execute("DROP TABLE IF EXISTS opening_families")
        run_statements(db, CATALOG_SCHEMA)
        for name in sorted(sides, key=lambda name: (name not in kept_ids, name)):
            db.execute(
                "INSERT INTO opening_families (family_id, name, family_side) VALUES (?, ?, ?)",
                (kept_ids.get(name), name, sides[name]),
            )
        family_ids = {
            row["name"]: row["family_id"]
            for row in db.execute("SELECT family_id, name FROM opening_families")
        }
        db.executemany(
            "INSERT INTO opening_lines (line_id, family_id, name, eco, moves_uci) VALUES (?, ?, ?, ?, ?)",
            [
                (row["line_id"], family_ids[family_name(row["family"])], row["name"], row["eco"], row["moves_uci"])
                for row in rows
            ],
        )
        link_parents(db)
        mark_learnable_by_children(db)
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Opening catalog migration would leave invalid references")

    @staticmethod
    def _add_rebuild_columns(db):
        """Move a catalog from before the rebuild to the rebuilt layout, keeping every row and line ID.

        Its lines keep their parents; the new counts and positions stay empty and learnable
        comes from the rule before the rebuild. Moves become unique per family.
        """
        # Build the new table under another name and rename it last: renaming the old table instead
        # would make SQLite point the practice tables' references at the renamed, dropped table.
        start = CATALOG_SCHEMA.index("CREATE TABLE IF NOT EXISTS opening_lines (")
        table = CATALOG_SCHEMA[start:CATALOG_SCHEMA.index(");", start) + 1]
        db.execute(table.replace("IF NOT EXISTS opening_lines (", "opening_lines_rebuilt ("))
        db.execute("""INSERT INTO opening_lines_rebuilt (line_id, family_id, parent_line_id, name, eco, moves_uci)
                      SELECT line_id, family_id, parent_line_id, name, eco, moves_uci FROM opening_lines""")
        db.execute("DROP TABLE opening_lines")
        db.execute("ALTER TABLE opening_lines_rebuilt RENAME TO opening_lines")
        mark_learnable_by_children(db)
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Opening catalog migration would leave invalid references")

    @contextmanager
    def transaction(self, *, write=False, foreign_keys=True):
        db = connect(self.path)
        db.row_factory = Row
        try:
            db.execute("PRAGMA foreign_keys = ON" if foreign_keys else "PRAGMA foreign_keys = OFF")
            with db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def add_line(self, opening_family, name, eco, moves_uci, *, side=None):
        """Insert a line, or update the family's line with the same moves, and return its ID.

        Moves the family stores as the route of a merged line add and change nothing; the ID of
        the line they merged into is returned.

        The new line hangs under the longest line of its family that it extends, and takes over
        the longer lines that extend it; other parents, which the import tool sets by position,
        stay. A line with nothing below it is learnable, and a learnable line that gains a line
        below it this way becomes a heading.
        """
        moves = " ".join(moves_uci.split())
        if not moves:
            raise ValueError("An opening line must contain at least one move")
        family = family_name(opening_family)
        with self.transaction(write=True) as db:
            row = db.execute(
                "SELECT family_id FROM opening_families WHERE name = ?", (family,)
            ).fetchone()
            if row is None:
                family_id = db.execute(
                    "INSERT INTO opening_families (name, family_side) VALUES (?, ?)",
                    (family, family_side(family, [side])),
                ).lastrowid
            else:
                family_id = row["family_id"]
            route = db.execute(
                """SELECT line_id FROM opening_line_routes AS r WHERE family_id = ? AND moves_uci = ? AND NOT EXISTS
                   (SELECT 1 FROM opening_lines AS o WHERE o.family_id = r.family_id AND o.moves_uci = r.moves_uci)""",
                (family_id, moves),
            ).fetchone()
            if route is not None:
                return route["line_id"]
            db.execute(
                """INSERT INTO opening_lines (family_id, name, eco, moves_uci) VALUES (?, ?, ?, ?)
                   ON CONFLICT(family_id, moves_uci) DO UPDATE SET name = excluded.name, eco = excluded.eco""",
                (family_id, name, eco, moves),
            )
            line_id = db.execute(
                "SELECT line_id FROM opening_lines WHERE family_id = ? AND moves_uci = ?", (family_id, moves)
            ).fetchone()["line_id"]
            link_new_line(db, family_id, line_id, moves.split())
            return line_id

    def list_lines(self):
        with self.transaction() as db:
            return [
                {**dict(row), "learnable": bool(row["learnable"])}
                for row in db.execute(
                    f"""SELECT o.line_id, f.name AS opening_family, o.name, o.eco,
                               f.family_side, o.parent_line_id, {LEARNABLE} AS learnable
                        FROM opening_lines AS o
                        JOIN opening_families AS f USING (family_id)
                        ORDER BY f.name, o.name, o.line_id"""
                )
            ]

    def learning_catalog(self, player_id):
        with self.transaction() as db:
            return [
                {**dict(row), "learned": bool(row["learned"]), "learnable": bool(row["learnable"]),
                 "original_move_changed": bool(row["original_move_changed"])}
                for row in db.execute(
                    f"""SELECT o.line_id, f.family_id, f.name AS opening_family, f.family_side, o.name, o.eco,
                               o.moves_uci, o.parent_line_id, {LEARNABLE} AS learnable,
                               o.master_games, o.own_moves_added, o.original_move_changed,
                               p.line_id IS NOT NULL AS learned
                        FROM opening_lines AS o
                        JOIN opening_families AS f USING (family_id)
                        LEFT JOIN player_lines AS p ON p.line_id = o.line_id AND p.player_id = ?
                        ORDER BY f.name, o.name, o.line_id""",
                    (player_id,),
                )
            ]


def repertoire_rows(db, player_id):
    """A player's repertoire with catalog details, plus each line's completed reviews."""
    lines = db.execute(
        """SELECT p.line_id, f.family_id, f.name AS opening_family, f.family_side, o.name, o.eco, o.moves_uci,
                  p.learned_at, p.last_reviewed_at, p.next_review_at, p.fsrs_state,
                  p.fails_in_row, p.to_relearn
           FROM player_lines AS p
           JOIN opening_lines AS o USING (line_id)
           JOIN opening_families AS f USING (family_id)
           WHERE p.player_id = ?
           ORDER BY p.next_review_at, p.learned_at, p.line_id""",
        (player_id,),
    ).fetchall()
    reviews = {}
    for row in db.execute(
        """SELECT line_id, occurred_at, fsrs_rating, side FROM practice_events
           WHERE player_id = ? AND event_type = 'session_completed' AND mode = 'repeating'
             AND fsrs_rating IS NOT NULL   -- a practice replay has no grade and is not a review
           ORDER BY event_id""",
        (player_id,),
    ):
        reviews.setdefault(row["line_id"], []).append(
            {"at": row["occurred_at"], "grade": row["fsrs_rating"], "side": row["side"]}
        )
    return [{**dict(row), "reviews": reviews.get(row["line_id"], [])} for row in lines]


def add_event(db, player_id, line_id, event_type, mode, at, *, session_id=None,
              side=None, move_index=None, is_correct=None, response_time_ms=None,
              fsrs_rating=None):
    db.execute(
        """INSERT INTO practice_events (
               player_id, line_id, session_id, event_type, mode, side, occurred_at,
               move_index, is_correct, response_time_ms, fsrs_rating
           ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (player_id, line_id, session_id, event_type, mode, side, timestamp(at),
         move_index, is_correct, response_time_ms, fsrs_rating),
    )
