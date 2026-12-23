"""Coordinate SQLite and the ML engine for Repeating."""

from datetime import timezone

from .store import add_event, is_learnable, timestamp


class MLController:
    def __init__(self, store, engine):
        self.store = store
        self.engine = engine

    def suggest(self, player_id, now):
        with self.store.transaction(write=True) as db:
            repertoire = db.execute(
                "SELECT * FROM player_lines WHERE player_id = ?", (player_id,)
            ).fetchall()
            # A line under "To relearn" is never due: its reviews pause until it is relearned (R23).
            repertoire = [line for line in repertoire if not line["to_relearn"]]
            if not repertoire:
                return "learn_first", None
            line_id = self.engine.select_line(repertoire, now)
            if line_id is None:
                return "none_due", None
            add_event(db, player_id, line_id, "line_suggested", "repeating", now)
            return "ready", line_id

    def initialize_progress(self, db, player_id, line_id, now, zone=timezone.utc, *, studied=False):
        """Put a learned line into Repeating. `studied`: its batch was started when the line could be learned,
        so it joins even if a catalog switch has made it a heading since."""
        existing = db.execute(
            "SELECT 1 FROM player_lines WHERE player_id = ? AND line_id = ?",
            (player_id, line_id),
        ).fetchone()
        if existing:
            return
        if not studied and not is_learnable(db, line_id):
            raise ValueError("Only lines that no other line extends can join a repertoire")
        due, state = self.engine.initial_schedule(now, zone)
        db.execute(
            """INSERT INTO player_lines (player_id, line_id, learned_at, next_review_at, fsrs_state)
               VALUES (?, ?, ?, ?, ?)""",
            (player_id, line_id, timestamp(now), timestamp(due), state),
        )

    @staticmethod
    def _attempts(db, player_id, line_id, session_id):
        return db.execute(
            """SELECT move_index, is_correct, response_time_ms FROM practice_events
               WHERE player_id = ? AND line_id = ? AND session_id = ?
                 AND event_type = 'move_attempted' ORDER BY event_id""",
            (player_id, line_id, session_id),
        ).fetchall()

    def grade_review(self, db, player_id, line_id, session_id, *, moves, gave_up=False):
        """Grade a review's attempts without scheduling it, as a practice replay is (grading record, 11.6)."""
        return self.engine.grade_details(self._attempts(db, player_id, line_id, session_id), moves,
                                         gave_up=gave_up)

    def complete_review(self, db, player_id, line_id, session_id, now, *, moves, forced_grade=None,
                        gave_up=False):
        """Schedule a finished review of a line with `moves` player moves.

        `gave_up` is True when the player pressed "I don't remember". Returns (grade, grading details);
        details are None when the grade is forced.
        """
        progress = db.execute(
            "SELECT fsrs_state FROM player_lines WHERE player_id = ? AND line_id = ?",
            (player_id, line_id),
        ).fetchone()
        attempts = self._attempts(db, player_id, line_id, session_id)
        grading = None if forced_grade else self.engine.grade_details(attempts, moves, gave_up=gave_up)
        grade, due, state = self.engine.schedule_review(
            progress["fsrs_state"], attempts, now, moves=moves,
            grade=forced_grade or grading["grade"],
        )
        # Failed reviews in a row: FAILS_TO_RESTUDY of them put the line under "To relearn"; a pass resets the
        # count (R23, Repertoire record section 7).
        from .learning import FAILS_TO_RESTUDY

        fails = db.execute("SELECT fails_in_row FROM player_lines WHERE player_id = ? AND line_id = ?",
                           (player_id, line_id)).fetchone()["fails_in_row"]
        fails = fails + 1 if grade == "Again" else 0
        db.execute(
            """UPDATE player_lines SET last_reviewed_at = ?, next_review_at = ?, fsrs_state = ?,
                   fails_in_row = ?, to_relearn = ?
               WHERE player_id = ? AND line_id = ?""",
            (timestamp(now), timestamp(due), state, fails, int(fails >= FAILS_TO_RESTUDY), player_id, line_id),
        )
        return grade, grading
