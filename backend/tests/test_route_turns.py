"""Repeating plays a line's stored case-1 routes in turn (docs/open/catalog-rebuild.md, CR8 and section 5).

The review after k completed Repeating reviews of a line plays move order k modulo the number of orders:
order 0 is the line's own moves, the others its case-1 routes by their moves.
"""
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import chess

from backend.practice_controller import create_backend, review_orders
from backend.store import LEARNABLE

DEMO = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
# Modern Defense, a Black family: 1.Nf3 g6 2.d4 Bg7 3.e4 d6 is also reached by 1.e4 g6 2.d4 Bg7 3.Nf3 d6, the
# stored route of Geller's System, with Black's moves the same and in the same order (case 1).
PTERODACTYL = "Modern Defense: Semi-Averbakh Variation, Pterodactyl Variation Accepted"
GELLER_ORDER = "e2e4 g7g6 d2d4 f8g7 g1f3 d7d6 c2c4 c7c5 d4c5 d8a5"


def final_board(moves):
    board = chess.Board()
    for move in moves:
        board.push_uci(move)
    return board


class Copy(unittest.TestCase):
    def setUp(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        shutil.copy(DEMO, folder / "db.sqlite")
        self.backend = create_backend(folder / "db.sqlite")
        self.now = datetime(2026, 12, 8, 20, 0, tzinfo=timezone.utc)
        self.backend.now = lambda: self.now
        self.player = uuid4().hex


class Orders(Copy):
    def test_the_pterodactyl_is_also_played_in_gellers_order(self):
        with self.backend.store.transaction() as db:
            line_id, own = db.execute("SELECT line_id, moves_uci FROM opening_lines WHERE name = ?",
                                      (PTERODACTYL,)).fetchone()
            orders = review_orders(db, line_id)
        self.assertEqual(orders[0], (tuple(own.split()), None))
        self.assertIn((tuple(GELLER_ORDER.split()), "Modern Defense: Geller's System"), orders)

    def test_every_order_keeps_the_family_sides_moves_and_ends_on_the_lines_position(self):
        with self.backend.store.transaction() as db:
            rows = db.execute(
                f"""SELECT o.line_id, o.moves_uci, f.family_side FROM opening_lines AS o
                    JOIN opening_families AS f USING (family_id) WHERE {LEARNABLE}"""
            ).fetchall()
            with_routes = 0
            for row in rows:
                own = tuple(row["moves_uci"].split())
                off = 0 if row["family_side"] == "white" else 1
                orders = review_orders(db, row["line_id"])
                with_routes += len(orders) > 1
                self.assertEqual(len({moves for moves, _ in orders}), len(orders))
                for moves, name in orders[1:]:
                    with self.subTest(line=row["line_id"], route=name):
                        self.assertEqual(len(moves), len(own))
                        self.assertEqual(moves[off::2], own[off::2])
                        self.assertEqual(final_board(moves).board_fen(), final_board(own).board_fen())
        self.assertGreater(with_routes, 0)


class Turns(Copy):
    def setUp(self):
        super().setUp()
        with self.backend.store.transaction() as db:
            self.line_id = db.execute("SELECT line_id FROM opening_lines WHERE name = ?",
                                      (PTERODACTYL,)).fetchone()[0]
            self.orders = review_orders(db, self.line_id)
        self.assertGreater(len(self.orders), 1)
        moves = self.orders[0][0]
        view = self.backend.start_learning(self.player, self.line_id, "black")
        self.play(view, moves)

    def play(self, view, moves):
        while view["status"] == "play":
            index = view["move_index"]
            view = self.backend.submit_move(self.player, view["session_id"], index, moves[index],
                                            response_time_ms=2000)
        return view

    def review(self):
        self.now += timedelta(days=1)
        view = self.backend.start_review_line(self.player, self.line_id)
        moves, route = self.backend.sessions[self.player][1].moves, view["route"]
        self.assertEqual(self.play(view, moves)["status"], "complete")
        return moves, route

    def test_reviews_take_turns_and_start_again_after_the_last_order(self):
        played = [self.review() for _ in range(len(self.orders) + 1)]
        expected = [(moves, name) for moves, name in self.orders] + [self.orders[0]]
        self.assertEqual(played, expected)

    def test_a_review_closed_early_counts_as_a_completed_review(self):
        view = self.backend.start_review_line(self.player, self.line_id)
        self.backend.submit_move(self.player, view["session_id"], view["move_index"], "a7a6", response_time_ms=2000)
        self.backend.abandon_review(self.player, view["session_id"])
        self.assertEqual(self.review(), self.orders[1])

    def test_a_review_from_the_other_side_plays_the_lines_own_moves(self):
        self.review()   # the next review would play order 1
        self.now += timedelta(days=365)   # the line is due by then
        view = self.backend.start_repeating(self.player)
        self.assertEqual((view["status"], view["line_id"]), ("choose_side", self.line_id))
        view =self.backend.choose_review_side(self.player, view["session_id"], "white")
        self.assertIsNone(view["route"])
        self.assertEqual(self.backend.sessions[self.player][1].moves, self.orders[0][0])


if __name__ == "__main__":
    unittest.main()
