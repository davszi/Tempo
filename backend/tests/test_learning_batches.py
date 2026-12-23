"""Learning in batches and the Repeating changes of the Learning and Repeating records.

The batch suggestions are checked against the records' worked examples (Batching record, sections 6 and 7;
Opening tree record): Alekhine Defense, Caro-Kann Defense and Ruy Lopez. The study sessions follow R14 (one
counts per day, a pause starts a new window), forced relearning R23, the review session by opening R19 and R20,
and the hidden line name R28.
"""
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from backend.batches import BATCH_CAP, Opening, board_key
from backend.practice_controller import create_backend

DEMO = Path(__file__).resolve().parents[1] / "tempo_demo.sqlite"


class Backend(unittest.TestCase):
    def setUp(self):
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        shutil.copy(DEMO, folder / "db.sqlite")
        self.backend = create_backend(folder / "db.sqlite")
        self.now = datetime(2026, 12, 14, 18, 0, tzinfo=timezone.utc)
        self.backend.now = lambda: self.now
        self.player = uuid4().hex

    def family(self, name):
        with self.backend.store.transaction() as db:
            return db.execute("SELECT family_id FROM opening_families WHERE name = ?", (name,)).fetchone()[0]

    def study_batch(self, family_id, sessions=3):
        """Prepare and start the suggested batch, then count `sessions` study sessions on different days."""
        suggestion = self.backend.suggest_batch(self.player, family_id)
        batch = self.backend.start_batch(self.player, family_id, suggestion["items"])
        for _ in range(sessions):
            result = self.backend.complete_study_session(self.player, batch["batch_id"])
            self.assertTrue(result["counted"])
            self.now += timedelta(days=1)
        return batch


class WorkedExamples(Backend):
    def ids(self, items):
        return [item["line_id"] if item["kind"] == "line" else "join" for item in items]

    def batches(self, family_id):
        """Every batch of the opening in turn, each started as suggested."""
        out = []
        while True:
            suggestion = self.backend.suggest_batch(self.player, family_id)
            if not suggestion["items"]:
                return out
            out.append((suggestion["total"], self.ids(suggestion["items"])))
            self.backend.start_batch(self.player, family_id, suggestion["items"])

    def test_alekhine(self):
        family = self.family("Alekhine Defense")
        suggestion = self.backend.suggest_batch(self.player, family)
        self.assertEqual(suggestion["main_line_id"], 1005)
        self.assertEqual([(item["line_id"], item["cost"]) for item in suggestion["items"]],
                         [(1005, 5), (1008, 1), (985, 7), (986, 2)])
        self.assertEqual(suggestion["total"], 15)
        self.assertEqual((suggestion["next"]["line_id"], suggestion["next"]["cost"]), (988, 1))
        self.assertEqual({line["line_id"] for line in suggestion["greyed"]} & {1000, 1001, 1002, 1003},
                         {1000, 1001, 1002, 1003})
        # 962 and 969 came back with the catalog of the whole opening list (owner's decision of 2026-12-23).
        self.assertEqual(self.batches(family), [(15, [1005, 1008, 985, 986]), (12, [988, 996, 958, 959, 960]),
                                                (14, [962, 969, 970, 971])])

    def test_caro_kann_joining_branch(self):
        family = self.family("Caro-Kann Defense")
        batches = self.batches(family)
        self.assertEqual(batches[0], (14, [1193, 1191]))
        # 1122 came back with the catalog of the whole opening list (owner's decision of 2026-12-23).
        self.assertEqual(batches[1], (12, [1122, 1135, 1138]))
        self.assertIn("join", batches[3][1])

    def test_ruy_lopez(self):
        suggestion = self.backend.suggest_batch(self.player, self.family("Ruy Lopez"))
        self.assertEqual([(item["line_id"], item["cost"]) for item in suggestion["items"]], [(2854, 13), (2851, 2)])
        self.assertEqual(suggestion["next"]["line_id"], 2853)

    def test_rule_one_counts_a_board_once(self):
        # 1.e4 e5 2.Nf3 Nc6 and 1.Nf3 Nc6 2.e4 e5 reach one board; it is one position for rule 1.
        a = Opening.__new__(Opening)
        import chess
        one, two = chess.Board(), chess.Board()
        for move in ["e2e4", "e7e5", "g1f3", "b8c6"]:
            one.push_uci(move)
        for move in ["g1f3", "b8c6", "e2e4", "e7e5"]:
            two.push_uci(move)
        self.assertEqual(board_key(one), board_key(two))


class AdjustingABatch(Backend):
    def test_check_counts_and_warns_over_cap(self):
        family = self.family("Alekhine Defense")
        suggestion = self.backend.suggest_batch(self.player, family)
        extra = suggestion["next"]
        result = self.backend.check_batch(self.player, family, suggestion["items"] + [extra])
        self.assertEqual(result["total"], BATCH_CAP + 1)
        self.assertTrue(result["over_cap"])
        self.assertEqual(result["conflicts"], [])
        # Over the cap is a warning, never a block: the batch starts.
        batch = self.backend.start_batch(self.player, family, suggestion["items"] + [extra])
        self.assertEqual(batch["total_new_own_moves"], BATCH_CAP + 1)

    def test_rule_one_conflict_blocks(self):
        family = self.family("Alekhine Defense")
        suggestion = self.backend.suggest_batch(self.player, family)
        greyed = suggestion["greyed"][0]
        with self.backend.store.transaction() as db:
            moves = db.execute("SELECT moves_uci FROM opening_lines WHERE line_id = ?",
                               (greyed["line_id"],)).fetchone()[0].split()
        items = suggestion["items"] + [{"moves": moves}]
        self.assertTrue(self.backend.check_batch(self.player, family, items)["conflicts"])
        with self.assertRaises(ValueError):
            self.backend.start_batch(self.player, family, items)

    def test_warnings(self):
        family = self.family("Alekhine Defense")
        self.backend.start_batch(self.player, family, self.backend.suggest_batch(self.player, family)["items"])
        codes = [w["code"] for w in self.backend.suggest_batch(self.player, family)["warnings"]]
        self.assertIn("batch_in_study", codes)
        for name in ("Ruy Lopez", "Caro-Kann Defense", "Sicilian Defense"):
            other = self.family(name)
            self.backend.start_batch(self.player, other, self.backend.suggest_batch(self.player, other)["items"])
        codes = [w["code"] for w in self.backend.suggest_batch(self.player, self.family("French Defense"))["warnings"]]
        self.assertIn("openings_in_study", codes)


class StudySessions(Backend):
    def test_one_session_a_day_and_lines_join_repeating(self):
        family = self.family("Ruy Lopez")
        suggestion = self.backend.suggest_batch(self.player, family)
        batch = self.backend.start_batch(self.player, family, suggestion["items"])
        first = self.backend.complete_study_session(self.player, batch["batch_id"])
        self.assertTrue(first["counted"])
        again = self.backend.complete_study_session(self.player, batch["batch_id"])
        self.assertFalse(again["counted"])   # a second session the same day is extra practice
        self.now += timedelta(days=1)
        self.assertTrue(self.backend.complete_study_session(self.player, batch["batch_id"])["counted"])
        self.assertEqual(self.backend.repertoire(self.player)["lines"], [])
        self.now += timedelta(days=1)
        last = self.backend.complete_study_session(self.player, batch["batch_id"])
        self.assertTrue(last["finished"])
        lines = {line["line_id"] for line in self.backend.repertoire(self.player)["lines"]}
        self.assertEqual(lines, {2854, 2851})

    def test_pause_starts_a_new_window(self):
        family = self.family("Ruy Lopez")
        batch = self.backend.start_batch(self.player, family,
                                         self.backend.suggest_batch(self.player, family)["items"])
        self.backend.complete_study_session(self.player, batch["batch_id"])
        self.now += timedelta(days=10)
        result = self.backend.complete_study_session(self.player, batch["batch_id"])
        self.assertTrue(result["counted"])
        self.assertEqual(result["batch"]["sessions_done"], 2)
        self.assertEqual(result["batch"]["window_end_day"],
                         (result["batch"]["today"][:8] + f"{int(result['batch']['today'][8:]) + 3:02d}"))

    def test_attempts_are_saved(self):
        family = self.family("Ruy Lopez")
        batch = self.backend.start_batch(self.player, family,
                                         self.backend.suggest_batch(self.player, family)["items"])
        moves = batch["items"][0]["moves"]
        self.assertTrue(self.backend.study_attempt(self.player, batch["batch_id"], 1, "show", 0, 0, moves[0])["correct"])
        self.assertFalse(self.backend.study_attempt(self.player, batch["batch_id"], 1, "recall", 0, 2, "a2a3")["correct"])
        with self.backend.store.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM study_attempts").fetchone()[0], 2)


class RepeatingChanges(Backend):
    def setUp(self):
        super().setUp()
        self.family_id = self.family("Ruy Lopez")
        self.study_batch(self.family_id)
        self.now += timedelta(days=2)

    def fail(self, line_id):
        view = self.backend.start_review_line(self.player, line_id)
        return self.backend.give_up_review(self.player, view["session_id"])

    def test_two_fails_in_a_row_send_a_line_to_relearn(self):
        self.fail(2854)
        line = next(l for l in self.backend.repertoire(self.player)["lines"] if l["line_id"] == 2854)
        self.assertFalse(line["to_relearn"])
        self.fail(2854)
        line = next(l for l in self.backend.repertoire(self.player)["lines"] if l["line_id"] == 2854)
        self.assertTrue(line["to_relearn"])
        with self.assertRaises(ValueError):
            self.backend.start_review_line(self.player, 2854)
        self.assertTrue(self.backend.relearn_attempt(self.player, 2854, "show", 0, "e2e4")["recorded"])
        done = self.backend.complete_relearn(self.player, 2854)
        self.assertTrue(done["forced"])
        line = next(l for l in self.backend.repertoire(self.player)["lines"] if l["line_id"] == 2854)
        self.assertFalse(line["to_relearn"])
        self.assertEqual(line["fails_in_row"], 0)

    def test_chosen_relearn_is_not_recorded(self):
        self.assertFalse(self.backend.relearn_attempt(self.player, 2851, "show", 0, "e2e4")["recorded"])
        self.assertFalse(self.backend.complete_relearn(self.player, 2851)["forced"])

    def test_review_hides_the_line_name_and_suggests_the_opening(self):
        view = self.backend.start_review_line(self.player, 2854)
        self.assertIsNone(view["name"])
        self.assertEqual(view["opening"], "Ruy Lopez")
        self.assertEqual(self.backend.repertoire(self.player)["suggested_family_id"], self.family_id)

    def test_review_session_by_opening_starts_part_way(self):
        view = self.backend.start_review_opening(self.player, self.family_id)
        self.assertEqual(view["queue"]["total"], 2)
        moves = self.backend.sessions[self.player][1].moves
        while view["status"] == "play":
            view = self.backend.submit_move(self.player, view["session_id"], view["move_index"],
                                            moves[view["move_index"]], response_time_ms=1500)
        self.assertIsNotNone(view["name"])
        following = self.backend.next_in_opening(self.player)
        self.assertGreater(following["start_index"], 1)
        self.assertEqual(following["move_index"], following["start_index"])
        self.assertEqual(self.backend.next_in_opening(self.player)["status"], "session_done")

    def play_out(self, view, wrong=0):
        """Finish the running review, with `wrong` wrong tries on its first move."""
        moves = self.backend.sessions[self.player][1].moves
        tries = ["a2a3"] * wrong
        while view["status"] == "play":
            index = view["move_index"]
            view = self.backend.submit_move(self.player, view["session_id"], index,
                                            tries.pop() if tries else moves[index], response_time_ms=1500)
        return view

    def test_a_practice_replay_does_not_move_the_next_lines_start(self):
        failed = self.play_out(self.backend.start_review_opening(self.player, self.family_id), wrong=2)
        self.assertEqual(failed["fsrs_rating"], "Again")
        replay = self.play_out(self.backend.replay_review(self.player, failed["session_id"]))
        self.assertEqual(replay["grading"]["mistakes"], 0)
        self.play_out(self.backend.replay_review(self.player, replay["session_id"]))   # a replay can be replayed
        self.assertEqual(self.backend.next_in_opening(self.player)["start_index"], 0)

    def test_a_replay_with_a_mistake_keeps_the_start_a_clean_review_earned(self):
        clean = self.play_out(self.backend.start_review_opening(self.player, self.family_id))
        self.play_out(self.backend.replay_review(self.player, clean["session_id"]), wrong=2)
        self.assertNotEqual(self.backend.next_in_opening(self.player)["start_index"], 0)

    def test_forgetting_date_after_review_date(self):
        view = self.backend.start_review_line(self.player, 2851)
        moves = self.backend.sessions[self.player][1].moves
        while view["status"] == "play":
            view = self.backend.submit_move(self.player, view["session_id"], view["move_index"],
                                            moves[view["move_index"]], response_time_ms=1500)
        line = next(l for l in self.backend.repertoire(self.player)["lines"] if l["line_id"] == 2851)
        self.assertGreater(line["forget_at"], line["next_review_at"])


if __name__ == "__main__":
    unittest.main()
