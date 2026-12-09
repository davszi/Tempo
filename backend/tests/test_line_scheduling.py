"""Per-line scheduling from docs/topics/move-recall/move-recall.md (section 3.3).

The shipped weights mean recall of one player move. A line of M player moves is due when that
recall falls to R*(M), the recall at which the line's pass chance is 0.9, not when it falls to 0.9.
The pass chance uses the mistake limits and the retry chance of the session grading record, sections 3.2 and 3.8.
"""
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from fsrs import Card, Rating, Scheduler

from backend.ml_engine import RETRY_CHANCE, TARGET_PASS, MLEngine, mistake_limit, p_pass, per_move_target, player_moves
from backend.practice_controller import create_backend
from backend.store import LEARNABLE

DEMO = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
LENGTHS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18)
# Design arithmetic of the session grading record, section 3.8: limit 1 up to 8 moves, 2 from 9,
# and a missed move survives only with a right retry (RETRY_CHANCE = 0.5).
PASS_AT_09 = (0.950, 0.900, 0.851, 0.802, 0.755, 0.709, 0.664, 0.622, 0.624, 0.591, 0.559, 0.528,
              0.499, 0.471, 0.371)
TARGETS = (0.8000, 0.9000, 0.9332, 0.9499, 0.9599, 0.9665, 0.9713, 0.9749, 0.9768, 0.9791, 0.9810,
           0.9825, 0.9839, 0.9850, 0.9883)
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

    def test_a_two_move_line_keeps_the_09_target(self):
        # With one mistake allowed and a retry chance of 0.5, p_pass(R, 2) = R^2 + 2R(1 - R) * 0.5 = R.
        _, due, _ = self.engine.schedule_review(
            json.dumps(Card(due=REVIEWED).to_dict()), (), REVIEWED, moves=2, grade="Good"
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
        repertoire = self.backend.repertoire(self.player)
        self.assertEqual((repertoire["target_recall"], repertoire["retry_chance"]), (TARGET_PASS, RETRY_CHANCE))

    def test_white_counts_seven_moves(self):
        self.check("white", 7)

    def test_black_counts_six_moves(self):
        self.check("black", 6)

    def test_both_counts_every_ply(self):
        self.check("both", 13)


if __name__ == "__main__":
    unittest.main()
