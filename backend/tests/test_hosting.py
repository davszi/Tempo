"""The hosted database: filled with the app's catalog when empty, moved to it when a restored one holds an older
catalog (catalog_switch.py; test_catalog_switch.py has the cases).

Works in a temporary folder; the tracked databases are only read.
"""
import os
import shutil
import tempfile
import unittest
from contextlib import closing
from sqlite3 import connect
from unittest import mock

from backend.catalog_build import CATALOG, DATA
from backend.hosting import hosted_app

TABLES = ("opening_families", "opening_lines", "opening_line_routes")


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

    def assert_shipped_catalog(self):
        for table in TABLES:
            everything = f"SELECT * FROM {table} ORDER BY 1, 2"
            self.assertEqual(self.q(everything), self.q(everything, CATALOG), table)

    def test_an_empty_database_gets_the_whole_catalog(self):
        self.start()
        self.assert_shipped_catalog()

    def test_a_restored_database_gets_the_catalog_and_keeps_its_progress(self):
        """A restored database of 2026-12-08, from before the extension columns, with one learned line."""
        shutil.copy(DATA / "catalog_2026-12-08.sqlite", self.path)
        with closing(connect(self.path)) as db:
            db.execute("ALTER TABLE opening_lines DROP COLUMN own_moves_added")
            db.execute("ALTER TABLE opening_lines DROP COLUMN original_move_changed")
            db.execute("INSERT INTO player_lines (player_id, line_id, learned_at, next_review_at, fsrs_state) "
                       "VALUES ('a player', 1103, '2026-12-10', '2026-12-11', '{}')")
            db.commit()
        for _ in range(2):   # a second start changes nothing
            self.start()
            self.assert_shipped_catalog()
            self.assertEqual(self.q("SELECT player_id, line_id, learned_at, next_review_at, fsrs_state FROM player_lines"),
                             [("a player", 1103, "2026-12-10", "2026-12-11", "{}")])


if __name__ == "__main__":
    unittest.main()
