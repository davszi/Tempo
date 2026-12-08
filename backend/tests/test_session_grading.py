"""Session grading rule from docs/topics/session-grading/session-grading.md, sections 3 and 11.

The vectors are the ones in section 11.8 of that record. A move is a number (its first attempt was right and took
that many milliseconds), "x" (its first attempt was wrong; a correct retry follows, which must not count), "xx" (a
second wrong attempt, which ends the review) or "?" (the player pressed "I don't remember" before attempting it).
"""
import unittest

from backend.ml_engine import MLEngine
from backend.practice_controller import checked_response_time


def review(spec):
    """Attempts for a review played as `spec`, and whether the player gave up."""
    attempts = []
    gave_up = False
    for index, move in enumerate(spec):
        move_index = index * 2
        if move == "?":
            gave_up = True
        elif move == "x":
            attempts.append({"move_index": move_index, "is_correct": False, "response_time_ms": 1500})
            attempts.append({"move_index": move_index, "is_correct": True, "response_time_ms": 700})
        elif move == "xx":
            attempts.append({"move_index": move_index, "is_correct": False, "response_time_ms": 1500})
            attempts.append({"move_index": move_index, "is_correct": False, "response_time_ms": 700})
        else:
            attempts.append({"move_index": move_index, "is_correct": True, "response_time_ms": move})
    return attempts, gave_up


def details(moves, spec):
    attempts, gave_up = review(spec)
    return MLEngine.grade_details(attempts, moves, gave_up=gave_up)


# (number, M, moves played, mistakes, limit, mean ms, band, grade, ended); mean and band are left out (None)
# for a review that ended early, as in the record's table.
VECTORS = [
    (1, 5, [5000, 1000, 1200, 1100, 1300], 0, 1, 1150, "fast", "Easy", "finished"),
    (2, 6, [900, 2000, 2500, 3000, 2600, 2400], 0, 1, 2500, "normal", "Good", "finished"),
    (3, 8, [900] + [9000] * 7, 0, 1, 9000, "very_slow", "Hard", "finished"),
    (4, 8, [900, 30000] + [1000] * 6, 0, 1, 3714, "slow", "Good", "finished"),
    (5, 6, [900, 1000, "x", 1200, 1100, 1300], 1, 1, 1150, "fast", "Hard", "finished"),
    (6, 8, [900, "x"] + [1000] * 6, 1, 1, 1000, "fast", "Hard", "finished"),
    (7, 8, [900, "x", 1000, "x"], 2, 1, None, None, "Again", "over_limit"),
    (8, 10, [900, "x"] + [1000] * 8, 1, 2, 1000, "fast", "Good", "finished"),
    (9, 10, [900, "x"] + [4000] * 8, 1, 2, 4000, "slow", "Hard", "finished"),
    (10, 10, [900, "x", "x"] + [1000] * 7, 2, 2, 1000, "fast", "Hard", "finished"),
    (11, 10, [900, "x", "x", 1000, "x"], 3, 2, None, None, "Again", "over_limit"),
    (12, 13, [900, "x", "x"] + [2000] * 10, 2, 2, 2000, "normal", "Hard", "finished"),
    (13, 9, [900, 1000, "xx"], None, 2, None, None, "Again", "double_miss"),
    (14, 7, [900, 1000, "?"], None, 1, None, None, "Again", "gave_up"),
    # Part-way line: 6 new moves of a 10-move line after 4 clean shared moves; the first new move is not timed.
    (15, 10, [3000, "x", 1000, 1000, 1000, 1000], 1, 2, 1000, "fast", "Good", "finished"),
]


class SessionGradingVectors(unittest.TestCase):
    def test_section_11_8_vectors(self):
        for number, moves, spec, mistakes, limit, mean_ms, band, grade, ended in VECTORS:
            with self.subTest(vector=number):
                result = details(moves, spec)
                self.assertEqual((result["grade"], result["ended"], result["limit"], result["moves"]),
                                 (grade, ended, limit, moves))
                if mistakes is not None:
                    self.assertEqual(result["mistakes"], mistakes)
                if mean_ms is not None:
                    self.assertEqual((result["mean_ms"], result["band"]), (mean_ms, band))

    def test_grade_session_returns_the_grade(self):
        attempts, _ = review([900, "x"] + [1000] * 8)
        self.assertEqual(MLEngine.grade_session(attempts, 10), "Good")

    def test_mistake_limits_by_line_length(self):
        for moves, limit in ((1, 1), (5, 1), (8, 1), (9, 2), (13, 2), (18, 2)):
            with self.subTest(moves=moves):
                self.assertEqual(details(moves, [900] * min(moves, 3))["limit"], limit)

    def test_the_limit_comes_from_the_line_not_the_moves_played(self):
        # Four moves of a 10-move line with two mistakes are within its limit of 2; counting only the four
        # played moves would give limit 1 and Again.
        result = details(10, [900, "x", "x", 1000])
        self.assertEqual((result["limit"], result["ended"]), (2, "finished"))

    def test_a_double_miss_is_again_even_within_the_limit(self):
        result = details(10, [900, 1000, "xx", 1000])
        self.assertEqual((result["grade"], result["ended"], result["mistakes"]), ("Again", "double_miss", 1))

    def test_giving_up_on_the_first_move_needs_no_attempt(self):
        result = details(5, ["?"])
        self.assertEqual((result["grade"], result["ended"]), ("Again", "gave_up"))

    def test_rejects_an_empty_review_and_more_moves_than_the_line(self):
        with self.assertRaises(ValueError):
            MLEngine.grade_details([], 5)
        attempts, _ = review([900] * 6)
        with self.assertRaises(ValueError):
            MLEngine.grade_details(attempts, 5)

    def test_one_pause_is_capped(self):
        result = details(5, [900, 20000, 1000])
        self.assertEqual((result["mean_ms"], result["band"]), (10500, "very_slow"))

    def test_vector_4_cap_gives_the_stated_mean(self):
        result = details(8, [900, 30000] + [1000] * 6)
        self.assertEqual((result["mean_ms"], result["band"]), (3714, "slow"))

    def test_first_player_move_is_never_timed(self):
        # A very slow first move must not change the band of an otherwise fast review.
        result = details(5, [9000, 1000, 1000])
        self.assertEqual((result["mean_ms"], result["grade"]), (1000, "Easy"))

    def test_retry_time_is_ignored(self):
        attempts, _ = review([900, "x", 1000, 1000])
        attempts[1]["response_time_ms"] = 30000   # the wrong first attempt, very slow: not timed anyway
        result = MLEngine.grade_details(attempts, 5)
        self.assertEqual((result["mistakes"], result["mean_ms"]), (1, 1000))

    def test_no_baseline_is_subtracted(self):
        # 1400 ms is "Easy" only if nothing is subtracted from it: fast band needs a mean below 1500.
        self.assertEqual(details(5, [900, 1400, 1400])["grade"], "Easy")


class ResponseTimeCheck(unittest.TestCase):
    def test_accepts_whole_and_fractional_milliseconds(self):
        self.assertEqual(checked_response_time(0), 0)
        self.assertEqual(checked_response_time(1234.6), 1235)

    def test_rejects_negative_huge_and_non_numeric_values(self):
        for bad in (-1, 3_600_001, "900", None, True):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                checked_response_time(bad)


if __name__ == "__main__":
    unittest.main()
