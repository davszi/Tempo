"""The hosted database: filled from the shipped catalog when empty, completed when it was restored without
the columns that say which lines the rebuild extended (CR13).

Works in a temporary folder; the tracked database is only read.
"""
import os
import shutil
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from sqlite3 import connect
from unittest import mock

from backend.hosting import hosted_app

SHIPPED = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
EXTENSION = "SELECT line_id, own_moves_added, original_move_changed FROM opening_lines ORDER BY line_id"


class HostedDatabase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "hosted.sqlite")

    def tearDown(self):
        self.dir.cleanup()

    def start(self):
        environment = {key: value for key, value in os.environ.items() if not key.startswith("TEMPO_")}
        with mock.patch.dict(os.environ, {**environment, "TEMPO_DATABASE": self.path}, clear=True):
            hosted_app()

    def q(self, sql, path=None):
        with closing(connect(path or self.path)) as db:
            return db.execute(sql).fetchall()

    def restore(self, *changes):
        """A hosted database from before the two columns, with one learned line."""
        shutil.copy(SHIPPED, self.path)
        with closing(connect(self.path)) as db:
            db.execute("ALTER TABLE opening_lines DROP COLUMN own_moves_added")
            db.execute("ALTER TABLE opening_lines DROP COLUMN original_move_changed")
            db.execute("INSERT INTO player_lines (player_id, line_id, learned_at, next_review_at, fsrs_state) "
                       "VALUES ('a player', 1103, '2026-12-10', '2026-12-11', '{}')")
            for change in changes:
                db.execute(change)
            db.commit()

    def test_an_empty_database_gets_the_whole_catalog(self):
        self.start()
        for table in ("opening_families", "opening_lines", "opening_line_routes"):
            everything = f"SELECT * FROM {table} ORDER BY 1, 2"
            self.assertEqual(self.q(everything), self.q(everything, SHIPPED), table)

    def test_a_restored_database_gets_the_extension_values(self):
        self.restore()
        old = ("SELECT line_id, family_id, parent_line_id, name, eco, moves_uci, position, master_games, online_games, "
               "learnable FROM opening_lines ORDER BY line_id")
        lines, players = self.q(old), self.q("SELECT * FROM player_lines")
        self.start()
        self.assertEqual(self.q(EXTENSION), self.q(EXTENSION, SHIPPED))
        self.assertEqual(self.q(old), lines)
        self.assertEqual([row[:len(players[0])] for row in self.q("SELECT * FROM player_lines")], players)
        self.start()  # a second start changes nothing
        self.assertEqual(self.q(EXTENSION), self.q(EXTENSION, SHIPPED))

    def test_a_line_with_other_moves_is_not_marked(self):
        self.restore("UPDATE opening_lines SET moves_uci = moves_uci || ' a7a6' WHERE line_id = 1103")
        self.start()
        marked = {line_id: added for line_id, added, _changed in self.q(EXTENSION)}
        self.assertEqual((marked[1103], marked[1117]), (0, 6))


if __name__ == "__main__":
    unittest.main()
