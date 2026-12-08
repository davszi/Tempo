"""Per-line scheduling from docs/topics/move-recall/move-recall.md (section 3.3).

The shipped weights mean recall of one player move. A line of M player moves is due when that
recall falls to R*(M), the recall at which the line's pass chance is 0.9, not when it falls to 0.9.
"""
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from fsrs import Card, Rating, Scheduler

from backend.ml_engine import TARGET_PASS, MLEngine, mistake_limit, p_pass, per_move_target, player_moves
from backend.practice_controller import create_backend
from backend.store import LEARNABLE

DEMO = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
LENGTHS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18)
# The section 3.3 table of the move recall record.
PASS_AT_09 = (0.900, 0.810, 0.729, 0.948, 0.919, 0.886, 0.850, 0.962, 0.947, 0.930, 0.910, 0.889,
              0.966, 0.956, 0.902)
TARGETS = (0.9000, 0.9487, 0.9655, 0.8574, 0.8878, 0.9074, 0.9212, 0.8531, 0.8705, 0.8842, 0.8952,
           0.9043, 0.8584, 0.8691, 0.8994)
REVIEWED = datetime(2026, 11, 17, 9, 0, tzinfo=timezone.utc)


def expected_days(engine, stability, target):
    """Whole days until the FSRS-6 curve reaches `target`, as py-fsrs rounds them (at least one)."""
    decay = -engine.decay
    factor = 0.9 ** (1 / decay) - 1
    return max(1, round(stability / factor * (target ** (1 / decay) - 1)))


class PassChanceArithmetic(unittest.TestCase):
    def test_pass_chance_at_recall_09_matches_the_record(self):
        for moves, expected in zip(LENGTHS, PASS_AT_09):
            with self.subTest(moves=moves):
                self.assertAlmostEqual(p_pass(0.9, moves), expected, places=3)

    def test_per_move_target_matches_the_record(self):
        for moves, expected in zip(LENGTHS, TARGETS):
            with self.subTest(moves=moves):
                self.assertAlmostEqual(per_move_target(moves), expected, places=4)
                self.assertAlmostEqual(p_pass(per_move_target(moves), moves), TARGET_PASS, places=9)

    def test_a_line_needs_a_player_move(self):
        with self.assertRaises(ValueError):
            per_move_target(0)

    def test_player_moves_count_the_players_side(self):
        self.assertEqual(player_moves(13, "white"), 7)
        self.assertEqual(player_moves(13, "black"), 6)
        self.assertEqual(player_moves(13, "both"), 13)
        self.assertEqual(player_moves(12, "white"), 6)
        with self.assertRaises(ValueError):
            player_moves(12, "red")


class ScheduleAtTheLinesTarget(unittest.TestCase):
    def setUp(self):
        self.engine = MLEngine(Scheduler(learning_steps=(), relearning_steps=(), enable_fuzzing=False))

    def review(self, moves):
        _, due, state = self.engine.schedule_review(
            json.dumps(Card(due=REVIEWED).to_dict()), (), REVIEWED, moves=moves, grade="Good"
        )
        return (due - REVIEWED) / timedelta(days=1), json.loads(state)["stability"]

    def test_due_when_per_move_recall_reaches_the_lines_target(self):
        for moves in LENGTHS:
            with self.subTest(moves=moves):
                days, stability = self.review(moves)
                self.assertEqual(days, expected_days(self.engine, stability, per_move_target(moves)))

    def test_the_target_changes_the_date_not_the_memory(self):
        stabilities = {self.review(moves)[1] for moves in LENGTHS}
        self.assertEqual(len(stabilities), 1)

    def test_a_one_move_line_keeps_the_09_target(self):
        _, due, _ = self.engine.schedule_review(
            json.dumps(Card(due=REVIEWED).to_dict()), (), REVIEWED, moves=1, grade="Good"
        )
        card, _ = self.engine.scheduler.review_card(Card(due=REVIEWED), Rating.Good, review_datetime=REVIEWED)
        self.assertEqual(due, card.due)

    def test_the_per_length_scheduler_keeps_the_weights_and_settings(self):
        scheduler = self.engine.scheduler_for(14)
        self.assertEqual(tuple(scheduler.parameters), tuple(self.engine.scheduler.parameters))
        self.assertFalse(scheduler.enable_fuzzing)
        self.assertAlmostEqual(scheduler.desired_retention, per_move_target(14))
        self.assertIs(self.engine.scheduler_for(14), scheduler)


class ReviewsUseTheSidePlayed(unittest.TestCase):
    """End to end: the side chosen for a review sets M for its next due date and its shown pass chance."""

    def setUp(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        shutil.copy(DEMO, folder / "db.sqlite")
        self.backend = create_backend(folder / "db.sqlite")
        self.backend.ml.engine = MLEngine(Scheduler(learning_steps=(), relearning_steps=(), enable_fuzzing=False))
        self.now = datetime(2026, 11, 17, 20, 0, tzinfo=timezone.utc)
        self.backend.now = lambda: self.now
        self.player = uuid4().hex
        with self.backend.store.transaction() as db:
            self.line = db.execute(
                f"""SELECT line_id, moves_uci FROM opening_lines AS o
                    WHERE {LEARNABLE} AND length(moves_uci) - length(replace(moves_uci, ' ', '')) + 1 = 13
                    ORDER BY line_id LIMIT 1"""
            ).fetchone()
        self.moves = self.line["moves_uci"].split()

    def play(self, view):
        while view["status"] == "play":
            index = view["move_index"]
            view = self.backend.submit_move(self.player, view["session_id"], index, self.moves[index],
                                            response_time_ms=2000)
        return view

    def review_as(self, side):
        self.play(self.backend.start_learning(self.player, self.line["line_id"], "white"))
        self.now += timedelta(days=1)
        review = self.backend.start_repeating(self.player)
        self.play(self.backend.choose_review_side(self.player, review["session_id"], side))
        line, = self.backend.repertoire(self.player)["lines"]
        return line

    def check(self, side, moves):
        line = self.review_as(side)
        engine = self.backend.ml.engine
        days = (datetime.fromisoformat(line["next_review_at"]) - self.now) / timedelta(days=1)
        self.assertEqual(days, expected_days(engine, line["stability_days"], per_move_target(moves)))
        self.assertEqual((line["moves"], line["mistake_limit"]), (moves, mistake_limit(moves)))
        self.assertAlmostEqual(line["pass_chance"], p_pass(line["recall"], moves))
        self.assertEqual(self.backend.repertoire(self.player)["target_recall"], TARGET_PASS)

    def test_white_counts_seven_moves(self):
        self.check("white", 7)

    def test_black_counts_six_moves(self):
        self.check("black", 6)

    def test_both_counts_every_ply(self):
        self.check("both", 13)


if __name__ == "__main__":
    unittest.main()
