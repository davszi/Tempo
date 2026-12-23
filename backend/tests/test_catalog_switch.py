"""The app on the rebuilt catalog, and older catalogs upgraded when the backend starts.

Works on copies in a temporary folder; the tracked databases are only read.
"""
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.catalog_build import FILTERED_SOURCE
from backend.store import Store, is_learnable

APP_DB = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"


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


class RebuiltCatalog(Copy):
    def test_the_learning_catalog_says_which_lines_were_extended(self):  # CR13
        lines = {line["line_id"]: line for line in self.store.learning_catalog("a player")}
        shown = lambda line_id: (lines[line_id]["own_moves_added"], lines[line_id]["original_move_changed"])  # noqa: E731
        self.assertEqual(shown(1103), (2, True))
        self.assertEqual(shown(1117), (6, False))
        self.assertEqual(shown(1163), (0, False))  # Panov Attack, Main Line: long enough before the rebuild
        self.assertEqual(shown(3900), (0, False))  # the heading "Advance"
        self.assertEqual(sum(line["own_moves_added"] > 0 for line in lines.values()), 231)

    def test_the_app_reads_the_rebuilt_catalog(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_families"), [(72,)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM player_lines"), [(0,)])  # CR15
        self.assertTrue(self.q("SELECT COUNT(*) FROM opening_line_routes")[0][0] > 0)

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
        self.assertEqual(line_id, 3900)
        self.assertEqual(self.catalog(), before)

    def test_another_familys_route_does_not_catch_a_new_line(self):
        lines = self.q("SELECT COUNT(*) FROM opening_lines")[0][0]
        new_id = self.store.add_line("Alekhine Defense", "Alekhine Defense: test line", "A00",
                                     "e2e4 c7c6 d2d4 d7d5 e4e5 c8f5 g2g4")
        self.assertNotEqual(new_id, 3900)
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


if __name__ == "__main__":
    unittest.main()
