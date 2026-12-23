"""The catalog import tool against the requirements CR1 to CR16 (docs/open/catalog-rebuild.md).

The full build reads the opening list and the committed counts in backend/catalog_data/, makes no network
request and writes only into a temporary folder. It must give the committed catalog.sqlite; from
source_catalog.sqlite, the list without its short lines, it must give the app's earlier catalog.
"""
import contextlib
import io
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from backend import catalog_build as cb
from backend import catalog_rules as R

SEED = cb.FILTERED_SOURCE
EARLIER = cb.DATA / "catalog_2026-12-08.sqlite"   # the app's database from 2026-12-08 to 2026-12-23
TABLES = ("opening_families", "opening_lines", "opening_line_routes")


def build_to(path, source=None):
    masters = cb.Counts(cb.DATA / "masters.json", R.MASTERS_URL)
    online = cb.Counts(cb.DATA / "online.json", R.ONLINE_URL, token=True)
    families, lines, routes, summary = cb.build(source or cb.source_from_list(), masters, online)
    cb.write(path, families, lines, routes)
    return summary


def rows(path, table):
    with contextlib.closing(sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return db.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()


class Rules(unittest.TestCase):
    def test_illegal_move_is_refused(self):  # CR1
        with self.assertRaisesRegex(cb.CatalogError, "e2e5"):
            cb.replay(["e2e5"], "a line")

    def test_positions_ignore_move_order(self):  # CR9 compares positions
        a = cb.replay("e2e4 c7c6 d2d4 d7d5 b1c3 d5e4 c3e4".split())[0][-1]
        b = cb.replay("e2e4 c7c6 d2d4 d7d5 b1d2 d5e4 d2e4".split())[0][-1]
        self.assertEqual(a, b)

    def test_move_order_cases(self):  # CR6, seen from Black (plies 1, 3, ...)
        self.assertEqual(cb.case("d2d4 g7g6 e2e4 f8g7 b1c3 c7c5".split(), "d2d4 g7g6 b1c3 f8g7 e2e4 c7c5".split(), 1),
                         "1")
        self.assertEqual(cb.case("e2e4 g7g6 d2d4 f8g7".split(), "e2e4 g7g6 d2d4 d7d6".split(), 1), "2")
        self.assertEqual(cb.case("e2e4 g7g6 d2d4 f8g7".split(), "e2e4 d7d6 g1f3 g7g6".split(), 1), "3a")
        self.assertEqual(cb.case("e2e4 e7e6 d2d4 d7d5 b1c3 g8f6 e4d5 e6d5".split(),
                                 "e2e4 e7e6 d2d4 d7d5 e4d5 e6d5 b1c3 g8f6".split(), 1), "3b")

    def test_missing_count_stops_the_build(self):  # CR11: counts come from the committed file
        empty = cb.Counts(Path(tempfile.gettempdir()) / "no-such-counts.json", R.MASTERS_URL)
        with self.assertRaisesRegex(cb.CatalogError, "--fetch"):
            empty.get(["e2e4"])

    def test_fetched_counts_are_saved_on_the_way(self):  # an interrupted fetch loses little
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "counts.json"
            path.write_text('{"e2e4":{"n":7,"moves":[]}}', encoding="utf-8")
            counts = cb.Counts(path, R.MASTERS_URL, fetch=True)
            counts._fetch = lambda key: dict(n=1, moves=[])
            with mock.patch.object(cb.time, "sleep"):
                for i in range(20):
                    counts.get([f"move{i}"])
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual((len(saved), saved["e2e4"]["n"]), (21, 7))

    def test_token_goes_to_the_explorer_only(self):
        reply = io.BytesIO(b'{"white": 1, "draws": 1, "black": 1, "moves": []}')
        with tempfile.TemporaryDirectory() as d, mock.patch.object(cb.Path, "home", return_value=Path(d)), \
                mock.patch.dict(os.environ, LICHESS_TOKEN="test-value"), \
                mock.patch.object(cb.urllib.request, "urlopen", return_value=reply) as urlopen:
            self.assertEqual(cb.Counts(Path(d) / "none.json", R.ONLINE_URL, token=True)._fetch("e2e4")["n"], 3)
        request = urlopen.call_args.args[0]
        self.assertTrue(request.full_url.startswith("https://explorer.lichess.ovh/lichess?"))
        self.assertEqual(request.unredirected_hdrs, {"Authorization": "Bearer test-value"})  # dropped on a redirect
        self.assertNotIn("Authorization", request.headers)

    def test_existing_output_is_not_overwritten(self):  # CR16 writes a new file
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "catalog.sqlite"
            out.write_bytes(b"keep")
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                cb.main(["--source", str(SEED), "--out", str(out)])
            self.assertEqual(out.read_bytes(), b"keep")


class SourceFromList(unittest.TestCase):
    """The source made from the whole Lichess opening list, without the length filter."""
    @classmethod
    def setUpClass(cls):
        cls.known = cb.read_source(SEED)
        cls.families, cls.lines = cb.source_from_list()

    def test_the_old_filter_gives_the_known_source(self):
        self.assertEqual(cb.source_from_list(min_white_moves=4), self.known)

    def test_every_line_is_restored_and_no_known_line_changes(self):
        self.assertEqual((len(self.lines), len({l["id"] for l in self.lines}), len(self.families)), (3865, 3865, 125))
        by_id = {l["id"]: l for l in self.lines}
        for l in self.known[1]:
            self.assertEqual(by_id[l["id"]], l)
        self.assertEqual({i: self.families[i] for i in self.known[0]}, self.known[0])
        self.assertTrue(all(len(l["mv"]) < 7 for l in self.lines if l["id"] not in {k["id"] for k in self.known[1]}))

    def test_grouping(self):  # catalog decisions 1 and 3, and the classifier's name rules
        self.assertEqual(cb.list_family("Englund Gambit Declined: Reversed Alekhine"), "Englund Gambit")
        self.assertEqual(cb.list_family("Rapport-Jobava System, with e6"), "Rapport-Jobava System")
        self.assertEqual(cb.list_family("Queen's Pawn, Mengarini Attack"), "Queen's Pawn Game")
        sides = {f["name"]: f["side"] for f in self.families.values()}
        self.assertEqual((sides["Rat Defense"], sides["Slav Indian"], sides["Mieses Opening"]),
                         ("black", "black", "white"))
        self.assertFalse([n for n in sides if n.endswith((" Accepted", " Declined"))])

    def test_a_changed_known_line_stops_it(self):
        with tempfile.TemporaryDirectory() as d:
            other = Path(d) / "list.tsv"
            other.write_text(cb.OPENING_LIST.read_text(encoding="utf-8").replace("Paris Gambit, Gent", "Paris, Gent"),
                             encoding="utf-8")
            with self.assertRaisesRegex(cb.CatalogError, "line 3, "):
                cb.source_from_list(other)


class OwnerDroppedLines(unittest.TestCase):
    """The lines the owner dropped from the catalog of the whole list on 2026-12-23."""
    def test_a_list_that_no_longer_fits_the_source_stops_the_build(self):
        lines = cb.source_from_list()[1]
        cb.check_dropped_lines(lines)
        wade = next(l for l in lines if l["id"] == 216)
        for change in (dict(name="Zukertort Opening: Another Defense"), dict(mv=wade["mv"][:-1])):
            with self.assertRaisesRegex(cb.CatalogError, "OWNER_DROPPED_LINES"):
                cb.check_dropped_lines([{**wade, **change}])


class EarlierCatalog(unittest.TestCase):
    def test_the_filtered_source_still_gives_the_catalog_before_the_switch(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "catalog.sqlite")
            build_to(path, cb.read_source(SEED))
            differ = [(new[0], new[:7] + new[9:] == old[:7] + old[9:], old[7:9])
                      for new, old in zip(rows(path, "opening_lines"), rows(EARLIER, "opening_lines"), strict=True)
                      if new != old]
            for table in ("opening_families", "opening_line_routes"):
                self.assertEqual(rows(path, table), rows(EARLIER, table), table)
        # Positions counted since fill the empty counts of six headings; nothing else differs.
        self.assertEqual([line_id for line_id, *_ in differ], [1078, 4049, 4050, 4060, 4073, 4074])
        self.assertTrue(all(same and None in counts for _, same, counts in differ))


class FullBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.path = os.path.join(cls.dir.name, "catalog.sqlite")
        cls.summary = build_to(cls.path)
        cls.db = sqlite3.connect(cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.dir.cleanup()

    def test_the_committed_catalog_is_this_build(self):
        for table in TABLES:
            self.assertEqual(rows(self.path, table), rows(cb.CATALOG, table), table)

    def test_owner_dropped_lines_leave_and_absorb_nothing(self):  # owner's decision of 2026-12-23
        dropped = set(R.OWNER_DROPPED_LINES)
        self.assertEqual(len(dropped), 37)
        self.assertEqual(self.summary["outcomes"]["drop: owner's decision, lost its named move"], 37)
        self.assertFalse(dropped & {i for i, in self.q("SELECT line_id FROM opening_lines "
                                                       "UNION SELECT line_id FROM opening_line_routes")})

    def q(self, sql, *args):
        return self.db.execute(sql, args).fetchall()

    def line(self, name):
        return self.q("SELECT moves_uci, learnable, parent_line_id FROM opening_lines WHERE name = ?", name)

    def test_whole_catalog(self):  # the whole opening list, adopted by the owner on 2026-12-23
        s = self.summary
        self.assertEqual(s["learnable_before"], 2531)
        self.assertEqual((s["families"], len(s["families_dropped"])), (101, 24))
        self.assertEqual((s["learnable"], s["headings"], s["routes"]), (1466, 796, 657))
        self.assertEqual(s["under_floor"], 0)  # no learnable line under 5 own moves
        self.assertEqual(s["median_own_moves"], 6)

    def test_tables_hold_together(self):
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines l LEFT JOIN opening_lines p "
                                "ON p.line_id = l.parent_line_id WHERE l.parent_line_id IS NOT NULL "
                                "AND (p.line_id IS NULL OR p.family_id != l.family_id)"), [(0,)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines h WHERE learnable = 0 AND NOT EXISTS "
                                "(SELECT 1 FROM opening_lines c WHERE c.parent_line_id = h.line_id)"), [(0,)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_line_routes r LEFT JOIN opening_lines l "
                                "USING (line_id) WHERE l.line_id IS NULL"), [(0,)])
        self.assertEqual(self.q("SELECT SUM(learnable) FROM opening_lines"), [(self.summary["learnable"],)])

    def test_trim_and_merge_into_a_heading(self):  # CR4, CR5, CR7, CR8, CR10
        rows = self.q("SELECT l.name, l.learnable FROM opening_line_routes r JOIN opening_lines l USING (line_id) "
                      "WHERE r.moves_uci = ?", "e2e4 c7c6 d2d4 d7d5 e4e5 c8f5 g2g4")
        self.assertEqual(rows, [("Caro-Kann Defense: Advance", 0)])

    def test_move_order_merges_and_keeps(self):  # CR6
        rows = self.q("SELECT l.name FROM opening_line_routes r JOIN opening_lines l USING (line_id) "
                      "WHERE r.name = 'Pterodactyl Defense: Eastern, Benoni'")
        self.assertEqual(rows, [("Pterodactyl Defense: Eastern",)])  # case 1 merges
        self.assertEqual(self.line("French Defense: Exchange Variation, Svenonius Variation")[0][1], 1)  # 3b stays

    def test_played_enough_online_or_not_at_all(self):  # CR12
        self.assertEqual(self.line("Caro-Kann Defense: Martian Gambit")[0][1], 1)  # 0 master, 25,998 online
        self.assertEqual(self.line("Scotch Game: Sea-Cadet Mate"), [])  # no game in either database

    def test_short_lines_grow(self):  # CR13, the four former traps included
        moves = self.line("Italian Game: Jerome Gambit")[0][0]
        self.assertEqual(moves, "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c4f7 e8f7 f3e5 c6e5 d1h5 e5g6 h5c5")
        self.assertEqual(self.line("French Defense: Exchange Variation, Svenonius Variation")[0][0],
                         "e2e4 e7e6 d2d4 d7d5 b1c3 g8f6 e4d5 e6d5 c1g5 f8e7")

    def test_extended_lines_say_how_many_own_moves_were_added(self):  # CR13
        def stored(line_id):
            return self.q("SELECT own_moves_added, original_move_changed FROM opening_lines WHERE line_id = ?", line_id)
        self.assertEqual(stored(1103), [(2, 1)])  # Hector Gambit, 3 to 5: CR4 cut 4.Ng5, CR13 went on with 4.Nxe4
        self.assertEqual(stored(1117), [(6, 0)])  # Mindeno Variation, Retreat Line, 4 to 10
        self.assertEqual(self.q("SELECT COUNT(*), SUM(original_move_changed), COUNT(DISTINCT family_id), "
                                "SUM(own_moves_added = 1) FROM opening_lines WHERE own_moves_added > 0"),
                         [(455, 61, 88, 103)])
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines WHERE learnable = 0 "
                                "AND (own_moves_added OR original_move_changed)"), [(0,)])  # headings

    def test_added_own_moves_match_the_source(self):  # CR13, against the moves in the opening list
        before = {line["id"]: line["mv"] for line in cb.source_from_list()[1]}
        for line_id, moves, side, added, changed in self.q(
                "SELECT line_id, moves_uci, family_side, own_moves_added, original_move_changed "
                "FROM opening_lines JOIN opening_families USING (family_id) WHERE learnable = 1"):
            old, new, off = before[line_id], moves.split(), 0 if side == "white" else 1
            self.assertEqual(added, cb.own_count(len(new), off) - cb.own_count(len(old), off), line_id)
            differs = [i for i, move in enumerate(old) if i < len(new) and move != new[i]]
            # One original move changed: the stored last move, the opponent's.
            self.assertEqual(differs, [len(old) - 1] if changed else [], line_id)
            self.assertFalse(changed and (len(old) - 1) % 2 == off, line_id)

    def test_case_3b_lines_stay_learnable_inside_the_tree(self):  # owner's decision of 2026-12-08
        self.assertGreater(self.summary["learnable_with_children"], 0)
        self.assertEqual(self.q("SELECT COUNT(*) FROM opening_lines h WHERE learnable = 1 AND EXISTS "
                                "(SELECT 1 FROM opening_lines c WHERE c.parent_line_id = h.line_id)"),
                         [(self.summary["learnable_with_children"],)])

    def test_same_moves_in_two_families(self):  # CR16, unique per family
        same = "c2c4 c7c5 g1f3 g8f6 b1c3 b8c6 g2g3 d7d5 d2d4"
        fams = self.q("SELECT f.name FROM opening_lines JOIN opening_families f USING (family_id) "
                      "WHERE moves_uci = ? ORDER BY f.name", same)
        self.assertEqual(fams, [("English Opening",), ("Queen's Gambit",)])

    def test_same_input_same_catalog(self):  # CR3
        with tempfile.TemporaryDirectory() as d:
            other = os.path.join(d, "again.sqlite")
            build_to(other)
            again = sqlite3.connect(other)
            self.assertEqual(list(again.iterdump()), list(self.db.iterdump()))
            again.close()


if __name__ == "__main__":
    unittest.main()
