"""The Repeating review flow without hints (docs/topics/session-grading/session-grading.md, sections 11.2 and 11.6).

A wrong move gets one unaided retry; a second miss, "I don't remember" or a mistake over the limit ends the review
at once as Again. The browser learns the right moves only from the corrections sent when the review ends. A replay
started from the result screen is practice and never reaches FSRS; leaving a review with a pending miss is Again,
and leaving any other review discards it.
"""
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from backend.ml_engine import mistake_limit, player_moves
from backend.practice_controller import create_backend

DEMO = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"
WRONG = "0000"


class ReviewFlow(unittest.TestCase):
    # A White line of `plies` half-moves; 11 plies is 6 player moves (limit 1), 19 plies 10 (limit 2).
    plies = 11

    def setUp(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        shutil.copy(DEMO, folder / "db.sqlite")
        self.backend = create_backend(folder / "db.sqlite")
        self.now = datetime(2026, 12, 9, 20, 0, tzinfo=timezone.utc)
        self.backend.now = lambda: self.now
        self.player = uuid4().hex
        with self.backend.store.transaction() as db:
            candidates = db.execute(
                """SELECT o.line_id, o.moves_uci FROM opening_lines AS o JOIN opening_families AS f USING (family_id)
                   WHERE o.learnable = 1 AND f.family_side = 'white' ORDER BY o.line_id"""
            ).fetchall()
        self.line_id = next(row["line_id"] for row in candidates if len(row["moves_uci"].split()) == self.plies)
        view = self.backend.start_learning(self.player, self.line_id, "white")
        while view["status"] == "play":
            view = self.backend.submit_move(self.player, view["session_id"], view["move_index"], view["hint"],
                                            response_time_ms=800)
        self.now += timedelta(days=1)

    def start(self):
        view = self.backend.start_review_line(self.player, self.line_id)
        self.moves = self.backend.sessions[self.player][1].moves
        self.limit = mistake_limit(player_moves(len(self.moves), "white"))
        return view

    def right(self, view):
        return self.backend.submit_move(self.player, view["session_id"], view["move_index"],
                                        self.moves[view["move_index"]], response_time_ms=1500)

    def wrong(self, view):
        return self.backend.submit_move(self.player, view["session_id"], view["move_index"], WRONG,
                                        response_time_ms=1500)

    def progress(self):
        with self.backend.store.transaction() as db:
            return dict(db.execute(
                """SELECT last_reviewed_at, next_review_at, fsrs_state FROM player_lines
                   WHERE player_id = ? AND line_id = ?""", (self.player, self.line_id)).fetchone())

    def history(self):
        line = next(row for row in self.backend.repertoire(self.player)["lines"] if row["line_id"] == self.line_id)
        return [review["grade"] for review in line["reviews"]]

    def finish(self, view):
        while view["status"] == "play":
            view = self.right(view)
        return view


class OneRetry(ReviewFlow):
    def test_a_wrong_move_is_taken_back_without_naming_the_right_one(self):
        view = self.right(self.start())
        after = self.wrong(view)
        self.assertFalse(after["correct"])
        self.assertEqual((after["status"], after["move_index"]), ("play", view["move_index"]))
        self.assertNotIn("expected_move", after)
        self.assertIsNone(after["hint"])

    def test_a_second_miss_on_the_same_move_ends_the_review_as_again(self):
        view = self.right(self.start())
        index = view["move_index"]
        self.wrong(view)
        done = self.wrong(view)
        self.assertEqual((done["status"], done["fsrs_rating"], done["grading"]["ended"]),
                         ("complete", "Again", "double_miss"))
        self.assertEqual(done["corrections"], {
            "moves": list(self.moves),
            "missed": [{"move_index": index, "played": [WRONG, WRONG], "expected": self.moves[index]}],
            "ended_at": index,
        })
        self.assertEqual(done["played_moves"], list(self.moves[:index]))
        self.assertEqual(self.history(), ["Again"])
        with self.assertRaises(LookupError):
            self.right(view)

    def test_a_corrected_miss_within_the_limit_plays_on_and_is_shown_at_the_end(self):
        view = self.right(self.start())
        index = view["move_index"]
        self.wrong(view)
        done = self.finish(view)
        self.assertEqual((done["fsrs_rating"], done["grading"]["ended"], done["grading"]["mistakes"]),
                         ("Hard", "finished", 1))
        self.assertEqual(done["corrections"]["missed"],
                         [{"move_index": index, "played": [WRONG], "expected": self.moves[index]}])
        self.assertIsNone(done["corrections"]["ended_at"])


class OverTheLimit(ReviewFlow):
    def test_a_mistake_over_the_limit_ends_the_review_at_once(self):
        view = self.start()
        self.assertEqual(self.limit, 1)
        self.wrong(view)
        view = self.right(view)
        done = self.wrong(view)
        self.assertEqual((done["status"], done["fsrs_rating"], done["grading"]["ended"]),
                         ("complete", "Again", "over_limit"))
        self.assertEqual([miss["move_index"] for miss in done["corrections"]["missed"]], [0, view["move_index"]])
        self.assertEqual(done["corrections"]["ended_at"], view["move_index"])


class OverTheLimitOfALongLine(ReviewFlow):
    plies = 19

    def test_a_ten_move_line_allows_two_mistakes(self):
        view = self.start()
        self.assertEqual(self.limit, 2)
        for _ in range(2):
            self.wrong(view)
            view = self.right(view)
        self.assertEqual(view["status"], "play")
        done = self.wrong(view)
        self.assertEqual((done["fsrs_rating"], done["grading"]["ended"]), ("Again", "over_limit"))


class GivingUp(ReviewFlow):
    def test_i_dont_remember_ends_the_review_as_again_and_shows_the_move(self):
        view = self.right(self.start())
        index = view["move_index"]
        done = self.backend.give_up_review(self.player, view["session_id"])
        self.assertEqual((done["status"], done["fsrs_rating"], done["grading"]["ended"]),
                         ("complete", "Again", "gave_up"))
        self.assertEqual(done["corrections"]["missed"],
                         [{"move_index": index, "played": [], "expected": self.moves[index]}])
        self.assertEqual(done["corrections"]["ended_at"], index)
        self.assertEqual(self.history(), ["Again"])

    def test_giving_up_on_the_first_move_needs_no_attempt(self):
        view = self.start()
        done = self.backend.give_up_review(self.player, view["session_id"])
        self.assertEqual((done["fsrs_rating"], done["grading"]["ended"]), ("Again", "gave_up"))


class Leaving(ReviewFlow):
    def test_leaving_with_a_pending_miss_is_again(self):
        view = self.right(self.start())
        self.wrong(view)
        left = self.backend.abandon_review(self.player, view["session_id"])
        self.assertEqual((left["status"], left["fsrs_rating"]), ("closed", "Again"))
        self.assertEqual(self.history(), ["Again"])

    def test_leaving_without_a_pending_miss_is_discarded(self):
        before = self.progress()
        view = self.start()
        self.wrong(view)
        view = self.right(view)
        left = self.backend.abandon_review(self.player, view["session_id"])
        self.assertEqual((left["status"], left["fsrs_rating"]), ("discarded", None))
        self.assertEqual((self.progress(), self.history()), (before, []))
        with self.assertRaises(LookupError):
            self.right(view)


class Replay(ReviewFlow):
    def test_a_replay_from_the_result_screen_is_practice_and_leaves_the_schedule_alone(self):
        view = self.start()
        self.wrong(view)
        done = self.wrong(view)
        after_review = self.progress()
        replay = self.backend.replay_review(self.player, done["session_id"])
        self.assertTrue(replay["practice"])
        self.assertEqual((replay["status"], replay["move_index"], replay["route"]), ("play", 0, done["route"]))
        self.assertEqual(self.backend.sessions[self.player][1].moves, self.moves)
        self.now += timedelta(minutes=5)
        finished = self.finish(replay)
        self.assertEqual((finished["status"], finished["fsrs_rating"], finished["practice"]),
                         ("complete", None, True))
        self.assertEqual(finished["grading"]["grade"], "Good")
        self.assertEqual((self.progress(), self.history()), (after_review, ["Again"]))

    def test_only_the_review_that_just_ended_can_be_replayed(self):
        view = self.start()
        with self.assertRaises(LookupError):
            self.backend.replay_review(self.player, view["session_id"])
        done = self.backend.give_up_review(self.player, view["session_id"])
        self.backend.replay_review(self.player, done["session_id"])
        with self.assertRaises(LookupError):
            self.backend.replay_review(uuid4().hex, done["session_id"])

    def test_leaving_a_replay_with_a_pending_miss_is_discarded(self):
        view = self.start()
        done = self.backend.give_up_review(self.player, view["session_id"])
        after_review = self.progress()
        replay = self.backend.replay_review(self.player, done["session_id"])
        self.wrong(replay)
        left = self.backend.abandon_review(self.player, replay["session_id"])
        self.assertEqual(left["status"], "discarded")
        self.assertEqual((self.progress(), self.history()), (after_review, ["Again"]))


if __name__ == "__main__":
    unittest.main()
