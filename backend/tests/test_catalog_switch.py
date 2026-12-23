"""The app's catalog, older layouts upgraded, and databases moved to a new catalog when the backend starts.

Works on copies in a temporary folder; the tracked databases are only read. The practice data is made here.
"""
import json
import os
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from backend import catalog_switch
from backend.catalog_build import CATALOG, DATA, FILTERED_SOURCE, source_from_list
from backend.opening_walk import load as load_walk
from backend.practice_controller import create_backend
from backend.store import Store, is_learnable

APP_DB = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
EARLIER = DATA / "catalog_2026-12-08.sqlite"   # the app's database from 2026-12-08 to 2026-12-23


class Copy(unittest.TestCase):
    source = APP_DB

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "copy.sqlite")
        shutil.copy(self.source, self.path)
        self.store = Store(self.path)

    def tearDown(self):
        self.dir.cleanup()

    def q(self, sql, *args):
        with self.store.transaction() as db:
            return [tuple(r) for r in db.execute(sql, args).fetchall()]


class OlderCatalog(Copy):
    """The catalog before the rebuild, with its two learned lines and 34 practice events."""
    source = FILTERED_SOURCE

    def test_upgrade_keeps_every_row(self):
        self.assertEqual(self.q("SELECT COUNT(*), SUM(learnable) FROM opening_lines"), [(2719, 1889)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM player_lines"), [(2,)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM practice_events"), [(34,)])
        self.assertEqual(self.q("PRAGMA foreign_key_check"), [])

    def test_upgrade_keeps_learnable_as_before(self):
        # before the rebuild a line was learnable when no line hangs under it
        self.assertEqual(self.q("""SELECT COUNT(*) FROM opening_lines AS o WHERE learnable != NOT EXISTS
                                   (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = o.line_id)"""), [(0,)])

    def test_practice_tables_still_point_at_opening_lines(self):
        with self.store.transaction() as db:
            sql = db.execute("SELECT sql FROM sqlite_master WHERE name = 'practice_events'").fetchone()[0]
        self.assertIn("REFERENCES opening_lines,", sql)

    def test_upgrade_runs_once(self):
        Store(self.path)
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines"), [(2719,)])

    def test_no_line_of_the_older_catalog_is_marked_extended(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines WHERE own_moves_added OR original_move_changed"),
                         [(0,)])


class AppCatalog(Copy):
    """The values are of the catalog of the whole opening list, which the owner adopted on 2026-12-23."""

    def test_the_learning_catalog_says_which_lines_were_extended(self):  # CR13
        lines = {line["line_id"]: line for line in self.store.learning_catalog("a player")}
        shown = lambda line_id: (lines[line_id]["own_moves_added"], lines[line_id]["original_move_changed"])  # noqa: E731
        self.assertEqual(shown(1103), (2, True))
        self.assertEqual(shown(1117), (6, False))
        self.assertEqual(shown(1163), (0, False))  # Panov Attack, Main Line: long enough before the rebuild
        self.assertEqual(shown(3887), (0, False))  # the heading "Advance"
        self.assertEqual(sum(line["own_moves_added"] > 0 for line in lines.values()), 455)

    def test_the_app_reads_the_rebuilt_catalog(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_families"), [(101,)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM player_lines"), [(0,)])  # CR15
        self.assertTrue(self.q("SELECT COUNT(*) FROM opening_line_routes")[0][0] > 0)

    def test_the_walk_holds_every_learnable_line_once(self):
        walk = sorted(line_id for data in load_walk().values() for line_id in data["walk"])
        self.assertEqual(walk, [row[0] for row in self.q(
            "SELECT line_id FROM opening_lines WHERE learnable = 1 ORDER BY line_id")])

    def test_a_case_3b_line_inside_the_tree_can_be_learned(self):
        line_id = self.q("""SELECT o.line_id FROM opening_lines AS o WHERE learnable = 1 AND EXISTS
                            (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = o.line_id) LIMIT 1""")[0][0]
        with self.store.transaction() as db:
            self.assertTrue(is_learnable(db, line_id))

    def test_headings_cannot_be_learned(self):
        line_id = self.q("SELECT line_id FROM opening_lines WHERE learnable = 0 LIMIT 1")[0][0]
        with self.store.transaction() as db:
            self.assertFalse(is_learnable(db, line_id))

    def test_adding_a_line_keeps_the_other_parents(self):
        parents = self.q("SELECT line_id, parent_line_id FROM opening_lines ORDER BY line_id")
        leaf_id, moves = self.q("""SELECT line_id, moves_uci FROM opening_lines AS o WHERE learnable = 1 AND NOT EXISTS
                                   (SELECT 1 FROM opening_lines AS c WHERE c.parent_line_id = o.line_id)
                                   ORDER BY line_id LIMIT 1""")[0]
        family = self.q("""SELECT f.name FROM opening_lines JOIN opening_families AS f USING (family_id)
                           WHERE line_id = ?""", leaf_id)[0][0]
        longer = moves + " h2h3 h7h6"
        new_id = self.store.add_line(family, f"{family}: test line", "A00", longer)
        self.assertNotIn(new_id, dict(parents))
        self.assertEqual(self.q("SELECT parent_line_id, learnable FROM opening_lines WHERE line_id = ?", new_id),
                         [(leaf_id, 1)])
        self.assertEqual(self.q("SELECT learnable FROM opening_lines WHERE line_id = ?", leaf_id), [(0,)])
        after = dict(self.q("SELECT line_id, parent_line_id FROM opening_lines"))
        self.assertTrue(all(after[line_id] == parent for line_id, parent in parents))

    def catalog(self):
        return self.q("SELECT * FROM opening_lines ORDER BY line_id"), self.q("SELECT * FROM opening_line_routes")

    def test_adding_a_merged_lines_moves_returns_the_line_it_merged_into(self):  # CR15
        before = self.catalog()
        line_id = self.store.add_line("Caro-Kann Defense", "Caro-Kann Defense: Advance Variation, Bayonet Attack",
                                      "B12", " e2e4 c7c6 d2d4  d7d5 e4e5 c8f5 g2g4 ")
        self.assertEqual(line_id, 3887)
        self.assertEqual(self.catalog(), before)

    def test_another_familys_route_does_not_catch_a_new_line(self):
        lines = self.q("SELECT COUNT(*) FROM opening_lines")[0][0]
        new_id = self.store.add_line("Alekhine Defense", "Alekhine Defense: test line", "A00",
                                     "e2e4 c7c6 d2d4 d7d5 e4e5 c8f5 g2g4")
        self.assertNotEqual(new_id, 3887)
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines")[0][0], lines + 1)

    def test_adding_an_existing_line_keeps_its_id_and_updates_its_name(self):  # CR15
        lines = self.q("SELECT COUNT(*) FROM opening_lines")[0][0]
        family, moves = self.q("""SELECT f.name, o.moves_uci FROM opening_lines AS o
                                  JOIN opening_families AS f USING (family_id) WHERE line_id = 1163""")[0]
        self.assertEqual(self.store.add_line(family, "renamed", "A00", moves), 1163)
        self.assertEqual(self.q("SELECT name, eco, moves_uci FROM opening_lines WHERE line_id = 1163"),
                         [("renamed", "A00", moves)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines")[0][0], lines)

    def test_the_same_moves_may_belong_to_two_families(self):
        same = self.q("""SELECT moves_uci, COUNT(DISTINCT family_id) FROM opening_lines
                         GROUP BY moves_uci HAVING COUNT(*) > 1 LIMIT 1""")
        self.assertEqual(same[0][1], 2)


T0 = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)
TABLES = ("opening_families", "opening_lines", "opening_line_routes")
PRACTICE = {"practice_events": "event_id", "player_lines": "player_id, line_id", "study_batches": "batch_id",
            "study_batch_items": "batch_id, position", "study_attempts": "attempt_id"}


def day(number):
    return (T0 + timedelta(days=number)).isoformat(timespec="microseconds")


def without(row, *columns):
    return {column: value for column, value in row.items() if column not in columns}


class Database(unittest.TestCase):
    """A database that already holds practice data when the backend with the new catalog opens it."""

    source = EARLIER
    player = "a player"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "app.sqlite")
        self.make()

    def make(self):
        shutil.copy(self.source, self.path)
        if self.source == EARLIER:
            Store(self.path)   # the layout a running app gave it, still with the earlier catalog

    def q(self, sql, *args, path=None):
        with closing(sqlite3.connect(path or self.path)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(sql, args)]

    def insert(self, table, **values):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("PRAGMA synchronous = OFF")
            return db.execute(f"INSERT INTO {table} ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})",
                              tuple(values.values())).lastrowid

    def learn(self, line_id, reviewed=None, due=5, player=None, **more):
        """Progress on a line: learned on day 0, last reviewed and next due on the given days."""
        self.insert("player_lines", player_id=player or self.player, line_id=line_id, learned_at=day(0),
                    last_reviewed_at=None if reviewed is None else day(reviewed), next_review_at=day(due),
                    fsrs_state=json.dumps({"stability": 3.0 + line_id, "last_review": reviewed}), **more)

    def review(self, line_id, moves, player=None):
        """A finished review: one event for each own move index, and one for the session."""
        for index in moves:
            self.insert("practice_events", player_id=player or self.player, line_id=line_id, session_id=f"s{line_id}",
                        event_type="move_attempted", mode="repeating", occurred_at=day(1), move_index=index,
                        is_correct=int(index != 4), response_time_ms=900 + index)
        self.insert("practice_events", player_id=player or self.player, line_id=line_id, session_id=f"s{line_id}",
                    event_type="session_completed", mode="repeating", occurred_at=day(1), fsrs_rating="Good")

    def start(self):
        return create_backend(self.path)

    def practice(self):
        present = {row["name"] for row in self.q("SELECT name FROM sqlite_master WHERE type = 'table'")}
        return {table: self.q(f"SELECT * FROM {table} ORDER BY {order}") if table in present else []
                for table, order in PRACTICE.items()}

    def dump(self):
        with closing(sqlite3.connect(self.path)) as db:
            return list(db.iterdump())

    def line(self, line_id):
        return self.q("""SELECT o.*, f.name AS family FROM opening_lines AS o JOIN opening_families AS f
                         USING (family_id) WHERE line_id = ?""", line_id)[0]

    def progress(self, player=None):
        return self.q("SELECT * FROM player_lines WHERE player_id = ? ORDER BY line_id", player or self.player)

    def assert_same_practice(self, before, moved):
        """Every row is still there with its content; only lines in `moved` {old ID: new ID} point elsewhere."""
        after = self.practice()
        for table in PRACTICE:
            self.assertEqual(len(after[table]), len(before[table]), table)
        for table, ignored in (("practice_events", ("line_id", "recorded_moves_uci")), ("study_attempts", ("line_id",)),
                               ("study_batches", ("family_id",)),
                               ("study_batch_items", ("line_id", "moves_uci", "new_own_moves"))):
            self.assertEqual([without(row, *ignored) for row in after[table]],
                             [without(row, *ignored) for row in before[table]], table)
            if "line_id" in ignored:
                self.assertEqual([row["line_id"] for row in after[table]],
                                 [moved.get(row["line_id"], row["line_id"]) for row in before[table]], table)
        key = lambda row: (row["player_id"], row["line_id"])  # noqa: E731
        kept = {key(row): without(row, "moved_from") for row in after["player_lines"]}
        for row in before["player_lines"]:
            new = {**without(row, "moved_from"), "line_id": moved.get(row["line_id"], row["line_id"])}
            self.assertEqual({column: kept[key(new)][column] for column in new}, new)
        self.assertEqual(self.q("PRAGMA foreign_key_check"), [])


class ANewCatalog(Database):
    def test_the_shipped_databases_hold_the_same_catalog(self):
        for table in TABLES:
            self.assertEqual(self.q(f"SELECT * FROM {table} ORDER BY 1, 2", path=APP_DB),
                             self.q(f"SELECT * FROM {table} ORDER BY 1, 2", path=CATALOG), table)
        for table in PRACTICE:
            self.assertEqual(self.q(f"SELECT * FROM {table}", path=APP_DB), [], table)

    def test_a_database_without_practice_data_gets_exactly_the_shipped_catalog(self):
        self.start()
        for table in TABLES:
            self.assertEqual(self.q(f"SELECT * FROM {table} ORDER BY 1, 2"),
                             self.q(f"SELECT * FROM {table} ORDER BY 1, 2", path=CATALOG), table)

    def test_an_ordinary_line_keeps_everything(self):
        self.learn(1163, reviewed=2, due=9, fails_in_row=1)
        self.learn(970, due=1, to_relearn=1, fails_in_row=2)
        self.review(1163, (1, 3, 5))
        before = self.practice()
        self.start()
        self.assert_same_practice(before, {})
        self.assertEqual({row["recorded_moves_uci"] for row in self.practice()["practice_events"]}, {None})
        self.assertEqual({row["moved_from"] for row in self.progress()}, {None})

    def test_every_line_of_the_earlier_catalog_finds_its_place(self):
        """One player holds all 1,962 lines and headings: names, families and positions decide, never a reused ID."""
        old = {row["line_id"]: row for row in self.q(
            "SELECT o.*, f.name AS family FROM opening_lines AS o JOIN opening_families AS f USING (family_id)")}
        for line_id in old:
            self.insert("practice_events", player_id=self.player, line_id=line_id, event_type="line_suggested",
                        mode="learning", occurred_at=day(0), response_time_ms=line_id)
        for line_id in (line_id for line_id, row in old.items() if row["learnable"]):
            self.learn(line_id)
        self.start()
        events = self.practice()["practice_events"]
        self.assertEqual([event["response_time_ms"] for event in events], list(old))
        other_moves, other_ids, reused = {}, 0, 0
        for event in events:
            before, after = old[event["response_time_ms"]], self.lines_now()[event["line_id"]]
            self.assertEqual(after["family"], before["family"])
            if after["moves_uci"] != before["moves_uci"]:
                other_moves[before["line_id"]] = after["line_id"]
                self.assertEqual(event["recorded_moves_uci"], before["moves_uci"])
            else:
                self.assertIsNone(event["recorded_moves_uci"])
                other_ids += after["line_id"] != before["line_id"]
            now = self.lines_now().get(before["line_id"])
            reused += now is not None and (now["family"], now["moves_uci"]) != (before["family"], before["moves_uci"])
        self.assertEqual(set(other_moves), {451, 1235, 1269, 3110})
        self.assertEqual((other_moves[451], other_moves[1235], other_moves[3110]), (429, 1260, 3110))
        self.assertEqual(self.position(other_moves[1269]), old[1269]["position"].split()[:2])
        self.assertGreater(min(other_ids, reused), 200)   # generated headings, most with an ID that now means another
        self.assertEqual(len(self.progress()), 1243)
        # 4015, a heading for the one move 1.Nf3, has no counterpart: it stays, and nobody can start it.
        kept = [row for row in self.lines_now().values() if (row["family"], row["moves_uci"]) == ("Modern Defense", "g1f3")]
        self.assertEqual([row["learnable"] for row in kept], [0])
        self.assertEqual(len(self.lines_now()), 2262 + 1)

    def lines_now(self):
        if not hasattr(self, "_now"):
            self._now = {row["line_id"]: row for row in self.q(
                "SELECT o.*, f.name AS family FROM opening_lines AS o JOIN opening_families AS f USING (family_id)")}
        return self._now

    def position(self, line_id):
        return self.line(line_id)["position"].split()[:2]

    def test_a_reused_heading_id_does_not_take_another_headings_practice(self):
        # 3900 was the Caro-Kann heading "Advance"; now it is an English Opening heading, and "Advance" is 3887.
        # The old 3887 is another line again, so a wrong order of updates would show.
        self.learn(3900, reviewed=1)
        self.learn(3887, reviewed=2)
        old = {line_id: self.line(line_id) for line_id in (3900, 3887)}
        before = self.practice()
        self.start()
        moved = {}
        for line_id, row in old.items():
            moved[line_id] = self.q("""SELECT line_id FROM opening_lines JOIN opening_families AS f USING (family_id)
                                       WHERE f.name = ? AND moves_uci = ?""", row["family"], row["moves_uci"])[0]["line_id"]
        self.assertEqual(moved[3900], 3887)
        self.assertNotEqual(moved[3887], 3887)
        self.assert_same_practice(before, moved)

    def test_a_line_that_is_gone_stays_with_its_holder_and_can_be_reviewed(self):
        with closing(sqlite3.connect(self.path)) as db, db:   # a family and a line that no new catalog has
            db.execute("INSERT INTO opening_families VALUES (95, 'House Opening', 'white')")   # 95: Amazon Attack now
            db.execute("""INSERT INTO opening_lines (line_id, family_id, name, eco, moves_uci) VALUES
                          (3000000, 95, 'House Opening: Main Line', 'A00', 'a2a3 a7a6 b2b3 b7b6 c2c3 c7c6 d2d3 d7d6 e2e3')""")
        self.learn(3000000, reviewed=1, due=-20)
        self.review(3000000, (0, 2, 4, 6, 8))
        before = self.practice()
        backend = self.start()
        backend.now = lambda: T0
        self.assert_same_practice(before, {})
        kept = self.line(3000000)
        self.assertEqual((kept["family"], kept["learnable"]), ("House Opening", 0))
        self.assertNotEqual(kept["family_id"], 95)
        self.assertEqual(backend.start_repeating(self.player)["line_id"], 3000000)


class MergedLines(Database):
    """451 is now part of 429, and 1235 of 1260: the same moves in another order (CR8)."""

    OLD_451 = "c2c4 e7e5 b1c3 g8f6 g1f3 b8c6 g2g3 d7d5 c4d5 f6d5 f1g2"
    PAIRS = ((451, 429, (0, 2, 4, 6, 8, 10)), (1235, 1260, (1, 3, 5, 7, 9, 11, 13, 15, 17)))

    def test_progress_moves_with_its_schedule_and_no_new_grade(self):
        for old, new, moves in self.PAIRS:
            with self.subTest(old=old):
                self.make()
                self.learn(old, reviewed=3, due=8, fails_in_row=1)
                self.review(old, moves)
                before, old_moves = self.practice(), self.line(old)["moves_uci"]
                self.start()
                self.assert_same_practice(before, {old: new})
                self.assertEqual(self.q("SELECT 1 FROM opening_lines WHERE line_id = ?", old), [])
                events = self.practice()["practice_events"]
                self.assertEqual({event["recorded_moves_uci"] for event in events}, {old_moves})
                history = json.loads(self.progress()[0]["moved_from"])
                self.assertEqual(history, [{"line_id": old, "moves_uci": old_moves,
                                            **without(before["player_lines"][0], "player_id", "line_id", "moved_from")}])

    def test_a_player_in_study_learns_the_moves_of_the_new_line(self):
        batch = self.insert("study_batches", player_id=self.player, family_id=26, status="in_study", created_at=day(0),
                            sessions_done=2, window_start_day="2026-12-10", last_session_day="2026-12-11")
        done = self.insert("study_batches", player_id="another", family_id=26, status="finished", created_at=day(0),
                           sessions_done=3, finished_at=day(3))
        for batch_id in (batch, done):
            self.insert("study_batch_items", batch_id=batch_id, position=0, line_id=451, moves_uci=self.OLD_451,
                        new_own_moves=6)
        self.insert("study_attempts", player_id=self.player, kind="study", batch_id=batch, session_number=1,
                    step="recall", line_id=451, moves_uci=self.OLD_451, move_index=4, move_uci="g1f3", is_correct=1,
                    occurred_at=day(1))
        before = self.practice()
        backend = self.start()
        backend.now = lambda: T0 + timedelta(days=2)
        self.assert_same_practice(before, {451: 429})
        study, finished = self.practice()["study_batch_items"]
        # Two own moves on boards the old order did not reach: 3.Nf3 after 2...Nc6, and 7.O-O.
        self.assertEqual((study["moves_uci"], study["new_own_moves"]), (self.line(429)["moves_uci"], 8))
        self.assertEqual((finished["moves_uci"], finished["new_own_moves"]), (self.OLD_451, 6))
        self.assertEqual(self.practice()["study_attempts"][0]["moves_uci"], self.OLD_451)
        self.assertTrue(backend.complete_study_session(self.player, batch)["finished"])
        self.assertEqual([row["line_id"] for row in self.progress()], [429])


class OpeningListLayout(Database):
    """The oldest layout: one table of all 3,865 opening lines. Here a player can hold 451 and 429."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.source = os.path.join(folder.name, "opening_list.sqlite")
        family, lines = source_from_list()
        with closing(sqlite3.connect(cls.source)) as db, db:
            db.executescript("""
                CREATE TABLE opening_lines (line_id INTEGER PRIMARY KEY, opening_family TEXT NOT NULL,
                    name TEXT NOT NULL, eco TEXT NOT NULL, moves_uci TEXT NOT NULL, family_side TEXT, side_in_games TEXT);
                CREATE TABLE practice_events (event_id INTEGER PRIMARY KEY, player_id TEXT NOT NULL,
                    line_id INTEGER NOT NULL REFERENCES opening_lines, session_id TEXT, event_type TEXT NOT NULL,
                    mode TEXT NOT NULL, side TEXT, occurred_at TEXT NOT NULL, move_index INTEGER, is_correct INTEGER,
                    response_time_ms INTEGER, fsrs_rating TEXT);
                CREATE TABLE player_lines (player_id TEXT NOT NULL, line_id INTEGER NOT NULL REFERENCES opening_lines,
                    learned_at TEXT NOT NULL, last_reviewed_at TEXT, next_review_at TEXT NOT NULL,
                    fsrs_state TEXT NOT NULL, PRIMARY KEY (player_id, line_id));""")
            db.executemany("INSERT INTO opening_lines VALUES (?, ?, ?, ?, ?, ?, NULL)", [
                (row["id"], family[row["fam"]]["name"], row["name"], row["eco"], " ".join(row["mv"]),
                 family[row["fam"]]["side"]) for row in lines])

    def test_progress_on_the_old_or_the_new_line_only(self):
        for old, new, _ in MergedLines.PAIRS:
            for held in (old, new):
                with self.subTest(held=held):
                    self.make()
                    self.learn(held, reviewed=3, due=8)
                    self.review(held, (0, 1, 2))
                    before = self.practice()
                    self.start()
                    self.assert_same_practice(before, {old: new})

    def test_the_new_lines_own_reviews_win(self):
        for old, new, _ in MergedLines.PAIRS:
            with self.subTest(old=old):
                self.make()
                self.learn(old, reviewed=4, due=6)
                self.learn(new, reviewed=2, due=30)
                self.review(old, (0, 1))
                self.review(new, (0, 1))
                rows = {row["line_id"]: row for row in self.progress()}
                events = self.practice()["practice_events"]
                self.start()
                merged, = self.progress()
                self.assertEqual({column: merged[column] for column in rows[new]}, rows[new])
                history = {entry["line_id"]: entry for entry in json.loads(merged["moved_from"])}
                self.assertEqual(set(history), {old, new})
                for column in ("last_reviewed_at", "next_review_at", "fsrs_state"):
                    self.assertEqual(history[old][column], rows[old][column])
                self.assertEqual([without(event, "line_id", "recorded_moves_uci")
                                  for event in self.practice()["practice_events"]],
                                 [without(event, "line_id") for event in events])

    def test_a_new_line_without_a_review_takes_the_old_lines_memory_and_the_earliest_date(self):
        for reviewed, due_old, due_new, due in ((4, 6, 3, 3), (4, 2, 3, 2), (None, 2, 3, 2), (None, 6, 3, 3)):
            with self.subTest(reviewed=reviewed, due_old=due_old):
                self.make()
                self.learn(451, reviewed=reviewed, due=due_old)
                self.learn(429, due=due_new)
                rows = {row["line_id"]: row for row in self.progress()}
                self.start()
                merged, = self.progress()
                source = rows[451 if reviewed else 429]   # without any review the line's own row stays
                self.assertEqual({column: merged[column] for column in source},
                                 {**source, "line_id": 429, "next_review_at": day(due)})
                self.assertEqual({entry["line_id"] for entry in json.loads(merged["moved_from"])}, {429, 451})

    def test_players_are_kept_apart(self):
        self.learn(451, reviewed=4)
        self.learn(429, reviewed=1, player="another")
        self.start()
        self.assertEqual(json.loads(self.progress()[0]["fsrs_state"])["last_review"], 4)
        self.assertEqual(json.loads(self.progress("another")[0]["fsrs_state"])["last_review"], 1)

    def test_every_event_and_line_of_a_large_history_is_kept(self):
        ids = [row["line_id"] for row in self.q("SELECT line_id FROM opening_lines ORDER BY line_id")][::7]
        families = {row["line_id"]: row["opening_family"] for row in self.q("SELECT * FROM opening_lines")}
        for line_id in ids:
            self.insert("practice_events", player_id=self.player, line_id=line_id, event_type="move_attempted",
                        mode="learning", occurred_at=day(0), move_index=0, is_correct=1, response_time_ms=line_id)
            self.learn(line_id, reviewed=line_id % 5)
        before = self.practice()
        self.start()
        after = self.practice()
        self.assertEqual([without(row, "line_id", "recorded_moves_uci") for row in after["practice_events"]],
                         [without(row, "line_id") for row in before["practice_events"]])
        # Each memory (its text names the line it was made for) is there, or in the history of the line it joined.
        found = {row["fsrs_state"] for row in after["player_lines"]}
        found |= {entry["fsrs_state"] for row in after["player_lines"] for entry in json.loads(row["moved_from"] or "[]")}
        self.assertEqual(found, {row["fsrs_state"] for row in before["player_lines"]})
        for event in after["practice_events"]:
            old = families[event["response_time_ms"]].removesuffix(" Accepted").removesuffix(" Declined")
            self.assertEqual(self.families_now()[event["line_id"]], old)
        self.assertEqual(self.q("PRAGMA foreign_key_check"), [])

    def families_now(self):
        if not hasattr(self, "_families"):
            self._families = {row["line_id"]: row["name"] for row in self.q(
                "SELECT line_id, f.name FROM opening_lines JOIN opening_families AS f USING (family_id)")}
        return self._families


class OtherOlderLayouts(Database):
    def test_two_tables_with_parents_and_its_own_practice_data(self):
        self.source = FILTERED_SOURCE
        self.make()
        before = self.practice()
        self.assertEqual((len(before["practice_events"]), len(before["player_lines"])), (34, 2))
        self.start()
        # 983, one opponent move after 3...d6, is that heading now (CR4).
        self.assert_same_practice(before, {983: 981})
        self.start()
        self.assert_same_practice(before, {983: 981})

    def test_the_rebuilt_layout_without_the_extension_columns(self):
        shutil.copy(EARLIER, self.path)   # as committed: without the columns of "To relearn" too
        with closing(sqlite3.connect(self.path)) as db, db:
            for column in ("own_moves_added", "original_move_changed"):
                db.execute(f"ALTER TABLE opening_lines DROP COLUMN {column}")
        self.learn(451, reviewed=1)
        self.learn(1103, reviewed=1)
        before = self.practice()
        self.start()
        self.assert_same_practice(before, {451: 429})
        self.assertEqual(self.line(1103)["own_moves_added"], 2)


class OnceAndWhole(Database):
    def seed(self):
        self.learn(451, reviewed=1)
        self.learn(3900, reviewed=1)
        self.review(451, (0, 2, 4))

    def test_a_second_start_changes_nothing(self):
        self.seed()
        self.start()
        first = self.dump()
        self.start()
        self.assertEqual(self.dump(), first)
        self.assertEqual(len(self.q("SELECT * FROM catalog_switches")), 1)

    def test_an_interrupted_switch_leaves_the_database_as_it_was(self):
        for source in (EARLIER, FILTERED_SOURCE):   # the second also upgrades its layout in the same transaction
            for step in ("_move_references", "_move_progress", "timestamp"):
                with self.subTest(source=source.name, step=step):
                    self.source = source
                    self.make()
                    if source == EARLIER:
                        self.seed()
                    before = self.dump()
                    with mock.patch.object(catalog_switch, step, side_effect=RuntimeError("power cut")):
                        with self.assertRaises(RuntimeError):
                            self.start()
                    self.assertEqual(self.dump(), before)
                    self.start()
                    self.assertEqual(len(self.q("SELECT * FROM opening_families")), 101)

    def test_a_database_with_broken_references_is_not_touched(self):
        self.insert("player_lines", player_id=self.player, line_id=999999, learned_at=day(0), next_review_at=day(1),
                    fsrs_state="{}")
        before = self.dump()
        with self.assertRaisesRegex(ValueError, "player_lines to opening_lines"):
            self.start()
        self.assertEqual(self.dump(), before)

    def test_the_way_back_keeps_practice_data_too(self):
        """The earlier catalog can be given back: a line it lacks stays with its holder, and study goes on."""
        self.seed()
        self.start()
        self.learn(962, reviewed=1, player="another")   # a line that came back on 2026-12-23
        self.insert("study_batches", player_id="another", family_id=1, status="in_study", created_at=day(0),
                    sessions_done=2, window_start_day="2026-12-10", last_session_day="2026-12-11")
        self.insert("study_batch_items", batch_id=1, position=0, line_id=969, moves_uci=self.line(969)["moves_uci"],
                    new_own_moves=5)
        before = self.practice()
        with mock.patch("backend.practice_controller.CATALOG", EARLIER):
            backend = self.start()
        backend.now = lambda: T0 + timedelta(days=2)
        self.assert_same_practice(before, {3887: 3900})
        self.assertEqual({line_id: self.line(line_id)["learnable"] for line_id in (429, 962, 969)},
                         {429: 0, 962: 0, 969: 0})
        self.assertTrue(backend.complete_study_session("another", 1)["finished"])
        self.assertEqual([row["line_id"] for row in self.progress("another")], [962, 969])


if __name__ == "__main__":
    unittest.main()
