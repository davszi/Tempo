"""Backend entry points for a chess UI."""

from dataclasses import dataclass, field
from datetime import datetime, timezone, tzinfo
from threading import Lock
from time import monotonic
from uuid import uuid4

from datetime import timedelta

from .catalog_build import CATALOG, case, replay
from .learning import Learning
from .ml_controller import MLController
from .ml_engine import (FORGET_PASS, RETRY_CHANCE, TARGET_PASS, MLEngine, mistake_limit, p_pass, player_moves,
                        player_zone)
from .opening_walk import load as load_walk
from .store import Store, add_event, is_learnable, repertoire_rows, timestamp


MAX_RESPONSE_MS = 3_600_000   # one hour: longer than any real move, short enough to reject nonsense


def checked_response_time(value):
    """The browser-measured time of one move attempt, in whole milliseconds."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= MAX_RESPONSE_MS:
        raise ValueError("response_time_ms must be a number of milliseconds from 0 to 3600000")
    return round(value)


def utc_now():
    return datetime.now(timezone.utc)


def review_orders(db, line_id):
    """The move orders Repeating plays a line in, in turn: its own moves, then its case-1 routes.

    A stored route (opening_line_routes) belongs to the line when it was merged into the line or into a
    heading on the line's path. It is played when, trimmed to end on an own move as CR4 trims, it reaches the
    line's position after the same number of plies with the family side's moves the same and in the same
    order, only the opponent's differ (case 1 of CR6). The route's moves then replace the line's up to that
    position. Routes of cases 2 and 3a are the player's own choice and are not played. Returns
    [(moves, route name or None)], the line's own moves first and then each distinct order once, from the
    routes taken by their moves.
    """
    line = db.execute(
        """SELECT o.moves_uci, o.family_id, f.family_side FROM opening_lines AS o
           JOIN opening_families AS f USING (family_id) WHERE o.line_id = ?""",
        (line_id,),
    ).fetchone()
    own = tuple(line["moves_uci"].split())
    orders = [(own, None)]
    path = [line_id]
    while (parent := db.execute("SELECT parent_line_id FROM opening_lines WHERE line_id = ?",
                                (path[-1],)).fetchone()["parent_line_id"]) is not None:
        path.append(parent)
    routes = db.execute(
        f"""SELECT moves_uci, name FROM opening_line_routes
            WHERE family_id = ? AND line_id IN ({", ".join("?" * len(path))}) ORDER BY moves_uci""",
        (line["family_id"], *path),
    ).fetchall()
    if not routes:
        return orders
    off = 0 if line["family_side"] == "white" else 1
    keys = replay(own)[0]
    for route in routes:
        moves = tuple(route["moves_uci"].split())
        t = len(moves)
        while t and (t - 1) % 2 != off:
            t -= 1
        if not t or t > len(own) or moves[:t] == own[:t] or case(own[:t], moves[:t], off) != "1":
            continue
        order = moves[:t] + own[t:]
        # Two routes that differ only after the point they join the line give one order, played once per turn.
        if replay(moves[:t])[0][t] == keys[t] and all(order != seen for seen, _ in orders):
            orders.append((order, route["name"]))
    return orders


@dataclass
class Session:
    player_id: str
    line_id: int
    mode: str
    name: str
    moves: tuple[str, ...]
    side: str | None = None
    move_index: int = 0
    move_started: float = 0.0
    zone: tzinfo = field(default=timezone.utc)   # Learning: the player's time zone for the first review
    family_side: str | None = None
    order: tuple[tuple[str, ...], str | None] | None = None   # Repeating: the move order this review plays
    route: str | None = None   # the stored route's name when the review plays one
    practice: bool = False   # Repeating: a replay from the result screen, never passed to FSRS (grading record, 11.6)
    misses: dict[int, list[str]] = field(default_factory=dict)   # Repeating: wrong attempts by move index
    start_index: int = 0   # Repeating: where a part-way line of a review session starts (R20)
    opening: str | None = None   # the opening's name, shown while the line's own name is hidden (R28)


class PracticeController:
    """Own active sessions, move checking and feedback for one app process."""

    def __init__(self, store, ml, *, now=utc_now, timer=monotonic):
        self.store = store
        self.ml = ml
        self.now = now
        self.timer = timer
        self.sessions = {}
        self.ended = {}   # player_id -> (session_id, Session) of the last ended review, for a replay
        self.graded = {}   # player_id -> Session of the last graded review, where the opening's next line starts (R20)
        self.queues = {}   # player_id -> the review session of one opening: {family_id, remaining line IDs} (R19, R20)
        self.lock = Lock()
        self.learning = Learning(store, ml, lambda: self.now())

    def list_lines(self):
        return self.store.list_lines()

    def learning_catalog(self, player_id):
        return self.store.learning_catalog(player_id)

    def start_learning(self, player_id, line_id, side, resume_at=0, time_zone=None):
        """Open a Learning session, optionally at a saved position where the player is to move.

        time_zone is the browser's IANA zone; it sets when a newly learned line is first due.
        """
        zone = player_zone(time_zone)
        with self.lock:
            view = self._open_line(player_id, line_id, "learning", side)
            session_id, session = self.sessions[player_id]
            session.zone = zone
            if resume_at:
                own_turn = side == "both" or resume_at % 2 == (side == "black")
                if not (isinstance(resume_at, int) and 0 < resume_at < len(session.moves) and own_turn):
                    raise ValueError("The saved position does not belong to this line and side")
                session.move_index = resume_at
                view = self._view(session_id, session)
            return view

    def repertoire(self, player_id):
        """Every learned line with its schedule, current recall, pass chance and review history."""
        now = self.now()
        engine = self.ml.engine
        with self.store.transaction() as db:
            rows = repertoire_rows(db, player_id)
        lines = []
        for row in rows:
            stability, recall = engine.memory(row.pop("fsrs_state"), now)
            # The line's moves M come from the side its last review was played from, as its due date does.
            side = row["reviews"][-1]["side"] if row["reviews"] else row["family_side"]
            moves = player_moves(len(row["moves_uci"].split()), side)
            # Forgetting date (R29): the first day the pass chance, never reviewed again, is below FORGET_PASS.
            forget_at = None
            if stability is not None and row["last_reviewed_at"]:
                days = engine.forgetting_day(stability, moves)
                if days is not None:
                    forget_at = timestamp(datetime.fromisoformat(row["last_reviewed_at"]) + timedelta(days=days))
            lines.append({**row, "to_relearn": bool(row["to_relearn"]), "stability_days": stability,
                          "recall": recall, "moves": moves, "mistake_limit": mistake_limit(moves),
                          "pass_chance": None if recall is None else p_pass(recall, moves), "forget_at": forget_at})
        # target_recall is the pass chance every line is due at; the browser shows pass_chance against it.
        return {"now": timestamp(now), "target_recall": TARGET_PASS, "retry_chance": RETRY_CHANCE,
                "forget_pass": FORGET_PASS, "decay": engine.decay, "lines": lines,
                "suggested_family_id": self._suggested_opening(lines, now)}

    @staticmethod
    def _due(line, now):
        return not line["to_relearn"] and datetime.fromisoformat(line["next_review_at"]) <= now

    def _suggested_opening(self, lines, now):
        """R19: the opening with the most due lines; ties go to the lowest pass chance among its due lines."""
        due = {}
        for line in lines:
            if self._due(line, now):
                due.setdefault(line["family_id"], []).append(line["pass_chance"] if line["pass_chance"] is not None else 0)
        if not due:
            return None
        return min(due, key=lambda family: (-len(due[family]), min(due[family]), family))

    # ------------------------------------------------------------------ Learning in batches (learning.py)

    def suggest_batch(self, player_id, family_id):
        return self.learning.suggest_batch(player_id, family_id)

    def check_batch(self, player_id, family_id, items):
        return self.learning.check_batch(player_id, family_id, items)

    def start_batch(self, player_id, family_id, items):
        return self.learning.start_batch(player_id, family_id, items)

    def learning_state(self, player_id, time_zone=None):
        return self.learning.learning_state(player_id, time_zone)

    def study_attempt(self, player_id, batch_id, session_number, step, position, move_index, move_uci,
                      response_time_ms=None):
        return self.learning.study_attempt(player_id, batch_id, session_number, step, position, move_index,
                                           move_uci, response_time_ms)

    def complete_study_session(self, player_id, batch_id, time_zone=None):
        return self.learning.complete_session(player_id, batch_id, time_zone)

    def relearn_attempt(self, player_id, line_id, step, move_index, move_uci, response_time_ms=None):
        return self.learning.relearn_attempt(player_id, line_id, step, move_index, move_uci, response_time_ms)

    def complete_relearn(self, player_id, line_id, time_zone=None):
        return self.learning.complete_relearn(player_id, line_id, time_zone)

    # ------------------------------------------------------------------ Repeating by opening (R19, R20)

    def _review_queue(self, player_id, family_id):
        """The opening's lines for a review session: due lines, lowest pass chance first, ties by walk order.
        With nothing due, every learned line of the opening is reviewed early, in the same order."""
        now = self.now()
        lines = [line for line in self.repertoire(player_id)["lines"]
                 if line["family_id"] == family_id and not line["to_relearn"]]
        if not lines:
            raise LookupError("You have no lines of this opening to review")
        due = [line for line in lines if self._due(line, now)] or lines
        walk = (load_walk().get(family_id) or {}).get("walk", [])
        rank = {line_id: index for index, line_id in enumerate(walk)}
        due.sort(key=lambda line: (line["pass_chance"] if line["pass_chance"] is not None else 0,
                                   rank.get(line["line_id"], len(rank)), line["line_id"]))
        return [line["line_id"] for line in due]

    def start_review_opening(self, player_id, family_id):
        """"Review opening": play the opening's due lines one after another, a review session."""
        queue = self._review_queue(player_id, family_id)
        with self.lock:
            self.queues[player_id] = {"family_id": family_id, "remaining": queue[1:], "total": len(queue)}
            view = self._open_line(player_id, queue[0], "repeating", self._family_side(queue[0]))
        return {**view, "queue": self._queue_view(player_id)}

    def _family_side(self, line_id):
        with self.store.transaction() as db:
            return db.execute(
                """SELECT f.family_side FROM opening_lines AS o JOIN opening_families AS f USING (family_id)
                   WHERE o.line_id = ?""", (line_id,)).fetchone()["family_side"]

    def _queue_view(self, player_id):
        queue = self.queues.get(player_id)
        if queue is None:
            return None
        return {"family_id": queue["family_id"], "remaining": len(queue["remaining"]), "total": queue["total"]}

    def next_in_opening(self, player_id):
        """The next line of the review session. It starts from the last position it shares with the line
        just played, at the first shared move that line did not play cleanly or did not reach (R20); the
        moves before are not replayed and count as recalled. A practice replay does not count: it follows the
        corrections, so it says nothing about memory (grading record, sections 4.2 and 4.3)."""
        with self.lock:
            queue = self.queues.get(player_id)
            if queue is None or not queue["remaining"]:
                self.queues.pop(player_id, None)
                return {"status": "session_done"}
            line_id = queue["remaining"].pop(0)
            played = self.graded.get(player_id)
            view = self._open_line(player_id, line_id, "repeating", self._family_side(line_id))
            session_id, session = self.sessions[player_id]
            if played is not None:
                clean = len(played.moves) if played.move_index >= len(played.moves) else played.move_index
                if played.misses:
                    clean = min(clean, min(played.misses))
                shared = 0
                while (shared < min(len(played.moves), len(session.moves), clean)
                       and played.moves[shared] == session.moves[shared]):
                    shared += 1
                start = shared
                own = int(session.side == "black")
                if session.side != "both" and start % 2 != own:
                    start += 1   # the app plays the opponent's move from the shared position
                if own < start < len(session.moves):
                    session.move_index = session.start_index = start
                    session.move_started = self.timer()
                    view = self._view(session_id, session)
        return {**view, "queue": self._queue_view(player_id)}

    def start_review_line(self, player_id, line_id):
        """Review one chosen repertoire line now, from its opening family's side."""
        with self.lock:
            with self.store.transaction() as db:
                row = db.execute(
                    """SELECT f.family_side FROM player_lines AS p
                       JOIN opening_lines AS o USING (line_id)
                       JOIN opening_families AS f USING (family_id)
                       WHERE p.player_id = ? AND p.line_id = ?""",
                    (player_id, line_id),
                ).fetchone()
            if row is None:
                raise LookupError("This line is not in your repertoire")
            with self.store.transaction() as db:
                paused = db.execute("SELECT to_relearn FROM player_lines WHERE player_id = ? AND line_id = ?",
                                    (player_id, line_id)).fetchone()["to_relearn"]
            if paused:
                raise ValueError("This line is under To relearn: relearn it before reviewing it again")
            self.queues.pop(player_id, None)
            return self._open_line(player_id, line_id, "repeating", row["family_side"])

    def abandon_review(self, player_id, session_id):
        """Close a review the player leaves (grading record, section 4.2).

        A review left while a wrong attempt waits for its retry is graded Again; any other review, and any
        practice replay, is discarded without a grade.
        """
        with self.lock:
            session = self._get_session(player_id, session_id)
            if session.mode != "repeating":
                raise ValueError("Only a running review can be left")
            if session.practice or session.side is None or session.move_index not in session.misses:
                del self.sessions[player_id]
                return {"status": "discarded", "line_id": session.line_id, "fsrs_rating": None}
            now = self.now()
            with self.store.transaction(write=True) as db:
                grade, _ = self.ml.complete_review(
                    db, player_id, session.line_id, session_id, now,
                    moves=player_moves(len(session.moves), session.side), forced_grade="Again",
                )
                add_event(
                    db, player_id, session.line_id, "session_completed", session.mode, now,
                    session_id=session_id, side=session.side, fsrs_rating=grade,
                )
            del self.sessions[player_id]
            return {"status": "closed", "line_id": session.line_id, "fsrs_rating": grade}

    def give_up_review(self, player_id, session_id):
        """End a review as Again because the player pressed "I don't remember" (grading record, 11.2)."""
        with self.lock:
            session = self._get_session(player_id, session_id)
            if session.mode != "repeating" or session.side is None:
                raise ValueError("Only a running review can be given up")
            return self._end_review(player_id, session_id, session, self.now(), gave_up=True)

    def replay_review(self, player_id, session_id):
        """Play the review that just ended again, in the same order and from the same side, as practice.

        Only the player's last ended review can be replayed (grading record, 11.6): the replay follows its
        corrections, so it is saved as practice and never passed to FSRS.
        """
        with self.lock:
            ended = self.ended.get(player_id)
            if ended is None or ended[0] != session_id:
                raise LookupError("Only the review that just ended can be played again")
            done = ended[1]
            session = Session(player_id, done.line_id, "repeating", done.name, done.moves, side=done.side,
                              move_index=int(done.side == "black"), move_started=self.timer(),
                              family_side=done.family_side, route=done.route, practice=True)
            replay_id = uuid4().hex
            self.sessions[player_id] = (replay_id, session)
            return self._view(replay_id, session)

    def start_repeating(self, player_id):
        with self.lock:
            status, line_id = self.ml.suggest(player_id, self.now())
            if line_id is None:
                return {"status": status}
            return self._open_line(player_id, line_id, "repeating")

    def _open_line(self, player_id, line_id, mode, side=None):
        with self.store.transaction() as db:
            line = db.execute(
                """SELECT o.name, o.moves_uci, f.family_side, f.name AS opening FROM opening_lines AS o
                   JOIN opening_families AS f USING (family_id) WHERE o.line_id = ?""",
                (line_id,),
            ).fetchone()
            if line is None:
                raise LookupError("Unknown opening line")
            if mode == "learning" and not is_learnable(db, line_id):
                raise ValueError("This line is a heading; learn one of the lines below it instead")
            order = None
            if mode == "repeating":
                # The review after k completed reviews of the line plays order k modulo the number of orders
                # (catalog rebuild, section 5, owner's decision of 2026-12-08).
                orders = review_orders(db, line_id)
                done = db.execute(
                    """SELECT COUNT(*) FROM practice_events WHERE player_id = ? AND line_id = ?
                         AND event_type = 'session_completed' AND mode = 'repeating'
                         AND fsrs_rating IS NOT NULL""",
                    (player_id, line_id),
                ).fetchone()[0]
                order = orders[done % len(orders)]

        session_id = uuid4().hex
        session = Session(player_id, line_id, mode, line["name"], tuple(line["moves_uci"].split()),
                          family_side=line["family_side"], order=order, opening=line["opening"])
        if side is not None:
            self._choose_side(session, side)
        elif mode == "learning":
            raise ValueError("Learning requires a side")

        # One active session per player in this app process.
        self.sessions[player_id] = (session_id, session)
        return self._view(session_id, session)

    def choose_review_side(self, player_id, session_id, side):
        with self.lock:
            session = self._get_session(player_id, session_id)
            if session.mode != "repeating" or session.side is not None:
                raise ValueError("The review is not waiting for a side")
            self._choose_side(session, side)
            return self._view(session_id, session)

    def _get_session(self, player_id, session_id):
        active = self.sessions.get(player_id)
        if active is None or active[0] != session_id:
            raise LookupError("Unknown or closed practice session")
        return active[1]

    @staticmethod
    def _available_sides(session):
        return ["white", "black", "both"] if len(session.moves) >= 2 else ["white"]

    def _choose_side(self, session, side):
        if side not in self._available_sides(session):
            raise ValueError("This line cannot be played from the selected side")
        session.side = side
        if session.order is not None and side == session.family_side:
            # A route keeps the family side's moves, so it is played only from that side.
            session.moves, session.route = session.order
        session.move_index = int(side == "black")
        session.move_started = self.timer()

    @staticmethod
    def _view(session_id, session, ended=False):
        index = session.move_index
        complete = ended or index == len(session.moves)
        status = "choose_side" if session.side is None else "complete" if complete else "play"
        return {
            "status": status,
            "session_id": session_id,
            "line_id": session.line_id,
            # A review shows the opening's name only; the line's name would tell which branch comes next (R28).
            "name": session.name if session.mode != "repeating" or complete else None,
            "opening": session.opening,
            "start_index": session.start_index,
            "mode": session.mode,
            "side": session.side,
            "available_sides": PracticeController._available_sides(session),
            "move_index": index,
            "total_plies": len(session.moves),
            "played_moves": list(session.moves[:index]),
            "hint": session.moves[index] if session.mode == "learning" and not complete else None,
            "route": session.route,
            "practice": session.practice,
        }

    def submit_move(self, player_id, session_id, move_index, move_uci, response_time_ms=None):
        with self.lock:
            session = self._get_session(player_id, session_id)
            if session.side is None or move_index != session.move_index:
                raise ValueError("The move does not belong to the current position")

            correct = move_uci == session.moves[move_index]
            next_index = move_index
            if correct:
                step = 1 if session.side == "both" else 2
                next_index = min(move_index + step, len(session.moves))
            complete = next_index == len(session.moves)
            now = self.now()
            if response_time_ms is None:
                elapsed_ms = max(0, round((self.timer() - session.move_started) * 1000))
            else:
                elapsed_ms = checked_response_time(response_time_ms)

            if session.mode == "repeating":
                with self.store.transaction(write=True) as db:
                    add_event(
                        db, player_id, session.line_id, "move_attempted", session.mode, now,
                        session_id=session_id, side=session.side, move_index=move_index,
                        is_correct=correct, response_time_ms=elapsed_ms,
                    )
                if not correct:
                    # One unaided retry per move; a second miss, or a miss over the limit, ends the review
                    # (grading record, section 4.1). The browser is not told the expected move until the end.
                    misses = session.misses.setdefault(move_index, [])
                    misses.append(move_uci)
                    limit = mistake_limit(player_moves(len(session.moves), session.side))
                    if len(misses) > 1 or len(session.misses) > limit:
                        return {**self._end_review(player_id, session_id, session, now), "correct": False}
                    session.move_started = self.timer()
                    return {**self._view(session_id, session), "correct": False, "fsrs_rating": None,
                            "grading": None}
                session.move_index = next_index
                session.move_started = self.timer()
                if complete:
                    return {**self._end_review(player_id, session_id, session, now), "correct": True}
                return {**self._view(session_id, session), "correct": True, "fsrs_rating": None, "grading": None}

            with self.store.transaction(write=True) as db:
                add_event(
                    db, player_id, session.line_id, "move_attempted", session.mode, now,
                    session_id=session_id, side=session.side, move_index=move_index,
                    is_correct=correct, response_time_ms=elapsed_ms,
                )
                if complete:
                    self.ml.initialize_progress(db, player_id, session.line_id, now, session.zone)
                    add_event(
                        db, player_id, session.line_id, "session_completed", session.mode, now,
                        session_id=session_id, side=session.side,
                    )

            session.move_index = next_index
            session.move_started = self.timer()
            if complete:
                del self.sessions[player_id]
            return {**self._view(session_id, session), "correct": correct, "fsrs_rating": None,
                    "grading": None}

    def _end_review(self, player_id, session_id, session, now, *, gave_up=False):
        """Grade and close a Repeating review, and return its final view with the corrections.

        A practice replay is graded for the player to see but saved without a grade and not scheduled.
        """
        moves = player_moves(len(session.moves), session.side)
        with self.store.transaction(write=True) as db:
            if session.practice:
                grade = None
                grading = self.ml.grade_review(db, player_id, session.line_id, session_id, moves=moves,
                                               gave_up=gave_up)
            else:
                grade, grading = self.ml.complete_review(db, player_id, session.line_id, session_id, now,
                                                         moves=moves, gave_up=gave_up)
            add_event(
                db, player_id, session.line_id, "session_completed", session.mode, now,
                session_id=session_id, side=session.side, fsrs_rating=grade,
            )
        del self.sessions[player_id]
        self.ended[player_id] = (session_id, session)
        if not session.practice:
            self.graded[player_id] = session
        return {**self._view(session_id, session, ended=True), "fsrs_rating": grade, "grading": grading,
                "corrections": self._corrections(session, gave_up)}

    @staticmethod
    def _corrections(session, gave_up):
        """What the player sees after a review (grading record, 11.2): each missed move with the right one,
        then, when the review ended early, where it stopped; the rest of `moves` from there was not tested.

        `missed` lists a move given up on with no wrong attempt too, with `played` empty.
        """
        index = session.move_index
        early = index < len(session.moves)
        missed = dict(session.misses)
        if gave_up:
            missed.setdefault(index, [])
        return {
            "moves": list(session.moves),
            "missed": [{"move_index": at, "played": played, "expected": session.moves[at]}
                       for at, played in sorted(missed.items())],
            "ended_at": index if early else None,
        }


def create_backend(database_path, *, weights_file=None):
    """Build a controller for a file-backed SQLite database, moved to the app's catalog if it holds another."""
    engine = MLEngine() if weights_file is None else MLEngine.from_weights_file(weights_file)
    store = Store(database_path, catalog=CATALOG)
    return PracticeController(store, MLController(store, engine))
