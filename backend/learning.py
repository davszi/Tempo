"""Learning in batches and relearning (the Learning records, R1 to R17, R23 and R27).

A batch is prepared only when the player asks ("Learn a new batch"), adjusted by the player within rules 1 to
3, and studied in `STUDY_SESSIONS` study sessions on different days within `STUDY_WINDOW_DAYS` days. The
browser runs a study session's steps (show, fading help, recall without help) from the batch's moves; the
backend records every attempt (R16), decides whether a finished session counts (R14) and, when the last one
counts, puts the batch's catalog lines into Repeating. Study does not feed FSRS (R17): a line's first review
sets its memory, and it is first due on the player's next day, the app's first-review rule (when it should
come after study is still open, docs/open/first-review-timing.md).

Recommendations are warnings, never blocks (R11): a batch of the opening still in study, too many openings in
study, overdue reviews in the opening, and a batch over `BATCH_CAP`.
"""

from datetime import datetime, timedelta

from .opening_walk import load as load_walk
from .batches import BATCH_CAP, MAX_OPENINGS_IN_STUDY, STUDY_SESSIONS, STUDY_WINDOW_DAYS, Opening
from .ml_engine import DAY_STARTS_AT_HOUR, first_review_due, player_zone
from .store import timestamp

FAILS_TO_RESTUDY = 2


def player_day(moment, zone):
    """The player's day of a moment: days run from DAY_STARTS_AT_HOUR to DAY_STARTS_AT_HOUR local time."""
    return (moment.astimezone(zone) - timedelta(hours=DAY_STARTS_AT_HOUR)).date()


class Learning:
    def __init__(self, store, ml, now):
        self.store = store
        self.ml = ml
        self.now = now
        self._openings = {}

    # ------------------------------------------------------------------ the opening and what the player knows

    def opening(self, db, family_id):
        if family_id not in self._openings:
            row = db.execute("SELECT family_side FROM opening_families WHERE family_id = ?", (family_id,)).fetchone()
            if row is None:
                raise LookupError("Unknown opening")
            lines = {line_id: moves.split() for line_id, moves in db.execute(
                "SELECT line_id, moves_uci FROM opening_lines WHERE family_id = ? AND learnable = 1", (family_id,))}
            self._openings[family_id] = Opening(family_id, row["family_side"], lines)
        return self._openings[family_id]

    @staticmethod
    def known_paths(db, player_id, family_id):
        """Move sequences the player has learned or has in study in this opening: repertoire lines and the
        items of every batch (joining branches included)."""
        paths = [row[0].split() for row in db.execute(
            """SELECT o.moves_uci FROM player_lines AS p JOIN opening_lines AS o USING (line_id)
               WHERE p.player_id = ? AND o.family_id = ?""", (player_id, family_id))]
        paths += [row[0].split() for row in db.execute(
            """SELECT i.moves_uci FROM study_batch_items AS i JOIN study_batches AS b USING (batch_id)
               WHERE b.player_id = ? AND b.family_id = ?""", (player_id, family_id))]
        return paths

    def warnings(self, db, player_id, family_id, *, starting=False):
        """The recommendations a new batch of this opening goes past (Starting more, sections 3 to 5)."""
        out = []
        in_study = {row[0] for row in db.execute(
            "SELECT family_id FROM study_batches WHERE player_id = ? AND status = 'in_study'", (player_id,))}
        if family_id in in_study:
            out.append({"code": "batch_in_study",
                        "text": "This opening has a batch still in study. Finishing it first keeps your reviews "
                                "manageable."})
        if family_id not in in_study and len(in_study) >= MAX_OPENINGS_IN_STUDY:
            out.append({"code": "openings_in_study",
                        "text": f"You already have {len(in_study)} openings in study. The recommendation is at most "
                                f"{MAX_OPENINGS_IN_STUDY}; another one brings more reviews each day."})
        overdue = db.execute(
            """SELECT COUNT(*) FROM player_lines AS p JOIN opening_lines AS o USING (line_id)
               WHERE p.player_id = ? AND o.family_id = ? AND p.to_relearn = 0 AND p.next_review_at <= ?""",
            (player_id, family_id, timestamp(self.now()))).fetchone()[0]
        if overdue:
            out.append({"code": "overdue_reviews",
                        "text": f"{overdue} line{'s' if overdue != 1 else ''} of this opening "
                                f"{'are' if overdue != 1 else 'is'} due for review. Reviewing first is recommended."})
        return out

    # ------------------------------------------------------------------ preparing and starting a batch

    def suggest_batch(self, player_id, family_id):
        """Prepare the opening's next batch (R9): the suggestion, what rule 1 greys out, and the warnings."""
        with self.store.transaction() as db:
            opening = self.opening(db, family_id)
            known = self.known_paths(db, player_id, family_id)
            items, total, stopped = opening.suggest(known)
            return {
                "family_id": family_id, "side": opening.side, "main_line_id": opening.main_line_id,
                "cap": BATCH_CAP, "items": items, "total": total,
                "next": stopped, "walk": opening.walk,
                "greyed": opening.greyed(known + [item["moves"] for item in items]),
                "warnings": self.warnings(db, player_id, family_id),
            }

    def check_batch(self, player_id, family_id, items):
        """Count a batch the player adjusted and find the lines rule 1 does not allow."""
        paths = self._paths(items)
        with self.store.transaction() as db:
            opening = self.opening(db, family_id)
            for moves in paths:
                if not opening.is_path(moves):
                    raise ValueError("A batch line must follow the opening's lines")
            known = self.known_paths(db, player_id, family_id)
            result = opening.check(known, paths)
            greyed = opening.greyed(known + [list(moves) for moves in paths])
        return {**result, "cap": BATCH_CAP, "over_cap": result["total"] > BATCH_CAP,
                "conflicts": [{"index": index, "ply": ply} for index, ply in result["conflicts"]],
                # Lines rule 1 drops given what is known and this batch: the tree shows them dotted.
                "greyed": greyed}

    @staticmethod
    def _paths(items):
        if not isinstance(items, list) or not items:
            raise ValueError("A batch needs at least one line")
        paths = []
        for item in items:
            moves = item.get("moves") if isinstance(item, dict) else item
            if not isinstance(moves, list) or not moves or not all(isinstance(move, str) for move in moves):
                raise ValueError("Each batch line is a list of UCI moves")
            paths.append(moves)
        return paths

    def start_batch(self, player_id, family_id, items):
        """Start studying a batch the player has checked; rule 1 must hold, the size is only a warning."""
        paths = self._paths(items)
        now = self.now()
        with self.store.transaction(write=True) as db:
            opening = self.opening(db, family_id)
            lines_by_moves = {tuple(moves): line_id for line_id, moves in opening.lines.items()}
            for moves in paths:
                if not opening.is_path(moves):
                    raise ValueError("A batch line must follow the opening's lines")
            result = opening.check(self.known_paths(db, player_id, family_id), paths)
            if result["conflicts"]:
                raise ValueError("Two own moves at one position: change the batch so each position has one move")
            if result["total"] == 0:
                raise ValueError("Every move of this batch is already learned")
            batch_id = db.execute(
                "INSERT INTO study_batches (player_id, family_id, status, created_at) VALUES (?, ?, 'in_study', ?)",
                (player_id, family_id, timestamp(now))).lastrowid
            for position, (moves, cost) in enumerate(zip(paths, result["costs"])):
                db.execute(
                    """INSERT INTO study_batch_items (batch_id, position, line_id, moves_uci, new_own_moves)
                       VALUES (?, ?, ?, ?, ?)""",
                    (batch_id, position, lines_by_moves.get(tuple(moves)), " ".join(moves), cost))
        return self.batch(player_id, batch_id)

    # ------------------------------------------------------------------ study sessions

    def _batch_row(self, db, player_id, batch_id):
        row = db.execute("SELECT * FROM study_batches WHERE batch_id = ? AND player_id = ?",
                         (batch_id, player_id)).fetchone()
        if row is None:
            raise LookupError("Unknown batch")
        return row

    def batch(self, player_id, batch_id, time_zone=None):
        with self.store.transaction() as db:
            return self._batch_view(db, self._batch_row(db, player_id, batch_id), player_zone(time_zone))

    def _batch_view(self, db, row, zone):
        today = player_day(self.now(), zone)
        items = [{"position": item["position"], "line_id": item["line_id"], "moves": item["moves_uci"].split(),
                  "new_own_moves": item["new_own_moves"]}
                 for item in db.execute("SELECT * FROM study_batch_items WHERE batch_id = ? ORDER BY position",
                                        (row["batch_id"],))]
        done = row["sessions_done"]
        last = row["last_session_day"]
        window_start = row["window_start_day"]
        studied_today = last is not None and last == today.isoformat()
        window_end = None
        if window_start is not None:
            window_end = (datetime.fromisoformat(window_start).date()
                          + timedelta(days=STUDY_WINDOW_DAYS - 1)).isoformat()
        return {
            "batch_id": row["batch_id"], "family_id": row["family_id"], "status": row["status"],
            "created_at": row["created_at"], "finished_at": row["finished_at"],
            "sessions_done": done, "sessions_total": STUDY_SESSIONS,
            "next_session": None if row["status"] == "finished" else done + 1,
            # A study session counts once a day; the next counts from the player's next day (R14).
            "next_counts_today": row["status"] != "finished" and not studied_today,
            "studied_today": studied_today,
            "window_end_day": window_end,
            "window_passed": window_end is not None and today.isoformat() > window_end,
            "today": today.isoformat(),
            "items": items,
            "total_new_own_moves": sum(item["new_own_moves"] for item in items),
        }

    def learning_state(self, player_id, time_zone=None):
        """Every batch of the player, in study first, with what each study session asks today."""
        zone = player_zone(time_zone)
        with self.store.transaction() as db:
            rows = db.execute(
                """SELECT * FROM study_batches WHERE player_id = ?
                   ORDER BY status = 'finished', created_at, batch_id""", (player_id,)).fetchall()
            return {"walks": {family: data["walk"] for family, data in load_walk().items()},
                    "main_lines": {family: data["main_line_id"] for family, data in load_walk().items()},
                    "settings": {"batch_cap": BATCH_CAP, "max_openings_in_study": MAX_OPENINGS_IN_STUDY,
                                 "study_sessions": STUDY_SESSIONS, "study_window_days": STUDY_WINDOW_DAYS,
                                 "fails_to_restudy": FAILS_TO_RESTUDY},
                    "batches": [self._batch_view(db, row, zone) for row in rows]}

    def record_attempt(self, player_id, kind, step, moves, move_index, move_uci, response_time_ms, *,
                       batch_id=None, session_number=None, line_id=None):
        """Save one study or relearn move (R16) and say whether it was right."""
        if step not in ("show", "fading", "recall"):
            raise ValueError("step must be show, fading or recall")
        if not isinstance(move_index, int) or not 0 <= move_index < len(moves):
            raise ValueError("The move does not belong to this line")
        correct = move_uci == moves[move_index]
        with self.store.transaction(write=True) as db:
            db.execute(
                """INSERT INTO study_attempts (player_id, kind, batch_id, session_number, step, line_id, moves_uci,
                       move_index, move_uci, is_correct, response_time_ms, occurred_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (player_id, kind, batch_id, session_number, step, line_id, " ".join(moves), move_index, move_uci,
                 int(correct), response_time_ms, timestamp(self.now())))
        return {"correct": correct}

    def study_attempt(self, player_id, batch_id, session_number, step, position, move_index, move_uci,
                      response_time_ms=None):
        from .practice_controller import checked_response_time

        with self.store.transaction() as db:
            row = self._batch_row(db, player_id, batch_id)
            item = db.execute("SELECT line_id, moves_uci FROM study_batch_items WHERE batch_id = ? AND position = ?",
                              (batch_id, position)).fetchone()
        if item is None:
            raise LookupError("Unknown batch line")
        if not isinstance(session_number, int) or not 1 <= session_number <= max(STUDY_SESSIONS, row["sessions_done"] + 1):
            raise ValueError("Unknown study session")
        time_ms = None if response_time_ms is None else checked_response_time(response_time_ms)
        return self.record_attempt(player_id, "study", step, item["moves_uci"].split(), move_index, move_uci, time_ms,
                                   batch_id=batch_id, session_number=session_number, line_id=item["line_id"])

    def complete_session(self, player_id, batch_id, time_zone=None):
        """The player finished a study session: every line played right once without help.

        It counts when it is the batch's first session of the player's day (R14); otherwise it is saved
        extra practice. After a pause past the window, completed sessions still count and the rest get a
        new window from today. When the last session counts, the batch has finished studying and its
        catalog lines enter Repeating.
        """
        zone = player_zone(time_zone)
        now = self.now()
        today = player_day(now, zone).isoformat()
        with self.store.transaction(write=True) as db:
            row = self._batch_row(db, player_id, batch_id)
            if row["status"] == "finished":
                return {"counted": False, "finished": True, "batch": self._batch_view(db, row, zone)}
            if row["last_session_day"] == today:
                return {"counted": False, "finished": False, "batch": self._batch_view(db, row, zone)}
            window_start = row["window_start_day"]
            if window_start is None or today > (datetime.fromisoformat(window_start).date()
                                                + timedelta(days=STUDY_WINDOW_DAYS - 1)).isoformat():
                window_start = today
            done = row["sessions_done"] + 1
            finished = done >= STUDY_SESSIONS
            db.execute(
                """UPDATE study_batches SET sessions_done = ?, last_session_day = ?, window_start_day = ?,
                       status = ?, finished_at = ? WHERE batch_id = ?""",
                (done, today, window_start, "finished" if finished else "in_study",
                 timestamp(now) if finished else None, batch_id))
            if finished:
                for item in db.execute("SELECT line_id FROM study_batch_items WHERE batch_id = ? AND line_id IS NOT NULL",
                                       (batch_id,)).fetchall():
                    self.ml.initialize_progress(db, player_id, item["line_id"], now, zone, studied=True)
            row = self._batch_row(db, player_id, batch_id)
            return {"counted": True, "finished": finished, "batch": self._batch_view(db, row, zone)}

    # ------------------------------------------------------------------ relearning (R23, R27)

    def relearn_attempt(self, player_id, line_id, step, move_index, move_uci, response_time_ms=None):
        """A move of a relearn session. Only a forced relearn (the line is under "To relearn") is recorded."""
        from .practice_controller import checked_response_time

        with self.store.transaction() as db:
            row = db.execute(
                """SELECT o.moves_uci, p.to_relearn FROM player_lines AS p JOIN opening_lines AS o USING (line_id)
                   WHERE p.player_id = ? AND p.line_id = ?""", (player_id, line_id)).fetchone()
        if row is None:
            raise LookupError("This line is not in your repertoire")
        moves = row["moves_uci"].split()
        if not row["to_relearn"]:
            if not isinstance(move_index, int) or not 0 <= move_index < len(moves):
                raise ValueError("The move does not belong to this line")
            return {"correct": move_uci == moves[move_index], "recorded": False}
        time_ms = None if response_time_ms is None else checked_response_time(response_time_ms)
        return {**self.record_attempt(player_id, "relearn", step, moves, move_index, move_uci, time_ms,
                                      line_id=line_id), "recorded": True}

    def complete_relearn(self, player_id, line_id, time_zone=None):
        """Finish a relearn session. A forced one takes the line off "To relearn", resets its failed reviews in
        a row and plans its next review like a newly studied line's; one the player chose changes nothing."""
        zone = player_zone(time_zone)
        now = self.now()
        with self.store.transaction(write=True) as db:
            row = db.execute("SELECT to_relearn FROM player_lines WHERE player_id = ? AND line_id = ?",
                             (player_id, line_id)).fetchone()
            if row is None:
                raise LookupError("This line is not in your repertoire")
            if not row["to_relearn"]:
                return {"forced": False, "line_id": line_id}
            due = first_review_due(now, zone)
            db.execute(
                """UPDATE player_lines SET to_relearn = 0, fails_in_row = 0, next_review_at = ?
                   WHERE player_id = ? AND line_id = ?""", (timestamp(due), player_id, line_id))
            return {"forced": True, "line_id": line_id, "next_review_at": timestamp(due)}
