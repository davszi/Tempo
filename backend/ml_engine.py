"""Line selection, session grading and FSRS scheduling."""

import csv
from datetime import datetime, time, timedelta, timezone
import json
from math import isfinite
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


# Session grading rule, from docs/topics/session-grading/session-grading.md (section 3; mistake
# limits, retries and early ends from sections 3 and 4, accepted on 2026-12-09).
CAP_MS = 20000
T_EASY_MS = 1500
T_SLOW_MS = 3500
T_VERY_SLOW_MS = 8000


# First review timing, from docs/open/first-review-timing.md: a learned line is first
# due when the player's next day starts, at this local hour (as in Anki's day rollover).
DAY_STARTS_AT_HOUR = 4


def player_zone(name):
    """The player's IANA time zone, or UTC when the browser sent none."""
    if name is None:
        return timezone.utc
    if not isinstance(name, str) or not name:
        raise ValueError("time_zone must be an IANA time zone name")
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise ValueError(f"Unknown time zone: {name}") from error


def first_review_due(learned_at, zone=timezone.utc):
    """Start of the player's next day after learning: DAY_STARTS_AT_HOUR local time, returned in UTC.

    A day runs from DAY_STARTS_AT_HOUR to DAY_STARTS_AT_HOUR, so a line learned at 01:00 belongs
    to the day before and is due at 04:00 that morning.
    """
    local = learned_at.astimezone(zone)
    learning_day = (local - timedelta(hours=DAY_STARTS_AT_HOUR)).date()
    due = datetime.combine(learning_day + timedelta(days=1), time(DAY_STARTS_AT_HOUR), tzinfo=zone)
    return due.astimezone(timezone.utc)


def mistake_limit(moves):
    """Most first-attempt mistakes a review of a line with this many player moves may have and stay non-Again."""
    return 1 if moves <= 8 else 2


# Scheduling target, from docs/topics/move-recall/move-recall.md (section 3.3): the shipped
# weights mean recall of one player move, and a line is due when its pass chance, not that
# per-move recall, falls to this value.
TARGET_PASS = 0.9

# Pass chance below which a line counts as likely forgotten: the calendar's forgetting date (Calendar record,
# section 2). A starting value, not measured.
FORGET_PASS = 0.6

# Chance that the player's own retry of a missed move is right (session grading record, section
# 11.7): a starting value, not measured. A second miss on the same move ends the review as Again.
RETRY_CHANCE = 0.5


def player_moves(plies, side):
    """M: the moves the player plays in a line of `plies` half-moves from `side` (every ply for Both)."""
    if side == "both":
        return plies
    if side == "white":
        return (plies + 1) // 2
    if side == "black":
        return plies // 2
    raise ValueError("side must be white, black or both")


def p_pass(recall, moves, retry=RETRY_CHANCE):
    """Chance of a non-Again review: at most mistake_limit(moves) misses among `moves` independent
    moves, each of them followed by a right retry (chance `retry`)."""
    from math import comb

    return sum(
        comb(moves, k) * ((1 - recall) * retry) ** k * recall ** (moves - k)
        for k in range(mistake_limit(moves) + 1)
    )


def per_move_target(moves, target=TARGET_PASS):
    """R*(M): the per-move recall at which p_pass equals `target` (bisection; p_pass rises with recall)."""
    if moves < 1:
        raise ValueError("A line needs at least one player move")
    low, high = 0.0, 1.0
    for _ in range(100):
        middle = (low + high) / 2
        if p_pass(middle, moves) < target:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def time_band(mean_ms):
    """Fast, normal, slow or very_slow, from the mean of the capped times of the timed moves."""
    if mean_ms is None or T_EASY_MS <= mean_ms <= T_SLOW_MS:
        return "normal"
    if mean_ms < T_EASY_MS:
        return "fast"
    if mean_ms <= T_VERY_SLOW_MS:
        return "slow"
    return "very_slow"


class MLEngine:
    @classmethod
    def from_weights_file(cls, path):
        """Load one ordered FSRS-6 parameter vector from a training export."""
        from fsrs import Scheduler

        columns = [f"w{index}" for index in range(21)]
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != columns:
                raise ValueError("The weights file must have columns w0 through w20 in order")
            row = next(reader, None)
            if row is None or None in row or next(reader, None) is not None:
                raise ValueError("The weights file must contain one complete parameter row")
        try:
            weights = tuple(float(row[column]) for column in columns)
        except (TypeError, ValueError) as error:
            raise ValueError("Each FSRS weight must be numeric") from error
        if not all(map(isfinite, weights)):
            raise ValueError("Each FSRS weight must be finite")

        scheduler = Scheduler(parameters=weights, learning_steps=(), relearning_steps=())
        if tuple(scheduler.parameters) != weights:
            raise ValueError("FSRS adjusted the supplied weights. Check the parameter bounds")
        return cls(scheduler)

    def __init__(self, scheduler=None):
        if scheduler is None:
            from fsrs import Scheduler

            scheduler = Scheduler(learning_steps=(), relearning_steps=())
        self.scheduler = scheduler
        self._schedulers = {}

    def scheduler_for(self, moves):
        """The scheduler with this scheduler's settings and desired retention R*(moves), built once per M."""
        if moves not in self._schedulers:
            from fsrs import Scheduler

            settings = self.scheduler.to_dict()
            settings["desired_retention"] = self.target_recall(moves)
            self._schedulers[moves] = Scheduler.from_dict(settings)
        return self._schedulers[moves]

    @staticmethod
    def select_line(repertoire, now):
        due = [line for line in repertoire if datetime.fromisoformat(line["next_review_at"]) <= now]
        if not due:
            return None
        return min(due, key=lambda line: (
            line["next_review_at"], line["learned_at"], line["line_id"]
        ))["line_id"]

    @staticmethod
    def grade_details(attempts, moves, *, gave_up=False):
        """Grade one review and explain it (session grading record, sections 3 and 11).

        `attempts` are the move attempts in the order they were made; `moves` is the line's player move
        count M, passed in because a review that ends early plays fewer moves. `gave_up` is True when
        the player pressed "I don't remember". A mistake is a move whose first attempt was wrong; a
        second wrong attempt on the same move ends the review as Again. A timed move is a correct
        first attempt that is not the review's first player move; its time is capped at CAP_MS.

        `ended` says why the review ended: double_miss, gave_up, over_limit or finished.
        """
        if not attempts and not gave_up:
            raise ValueError("A review must contain at least one move")
        by_move = {}
        for attempt in attempts:
            by_move.setdefault(attempt["move_index"], []).append(attempt)
        played = sorted(by_move)
        if moves < max(1, len(played)):
            raise ValueError("A review cannot play more moves than its line has")
        first = {index: by_move[index][0] for index in played}
        mistakes = sum(1 for index in played if not first[index]["is_correct"])
        double_miss = any(
            sum(1 for attempt in by_move[index] if not attempt["is_correct"]) >= 2 for index in played
        )
        timed = [
            min(first[index]["response_time_ms"], CAP_MS)
            for index in played[1:]
            if first[index]["is_correct"]
        ]
        mean_ms = sum(timed) / len(timed) if timed else None
        band = time_band(mean_ms)
        limit = mistake_limit(moves)

        if double_miss:
            ended = "double_miss"
        elif gave_up:
            ended = "gave_up"
        elif mistakes > limit:
            ended = "over_limit"
        else:
            ended = "finished"

        if ended != "finished":
            grade = "Again"
        elif mistakes == limit and mistakes > 0:
            grade = "Hard"
        elif mistakes == 0:
            grade = {"fast": "Easy", "very_slow": "Hard"}.get(band, "Good")
        else:
            grade = "Good" if band in ("fast", "normal") else "Hard"
        return {
            "grade": grade,
            "ended": ended,
            "moves": moves,
            "mistakes": mistakes,
            "limit": limit,
            "mean_ms": None if mean_ms is None else round(mean_ms),
            "band": band,
        }

    @classmethod
    def grade_session(cls, attempts, moves, *, gave_up=False):
        return cls.grade_details(attempts, moves, gave_up=gave_up)["grade"]

    def initial_schedule(self, now, zone=timezone.utc):
        """An empty FSRS card for a newly learned line, first due on the player's next day.

        Learning sets no memory: the first Repeating review initializes stability and difficulty.
        """
        from fsrs import Card

        card = Card(due=first_review_due(now, zone))
        return card.due, json.dumps(card.to_dict())

    @staticmethod
    def target_recall(moves):
        """The per-move recall a line of `moves` player moves is scheduled at: R*(moves), pass chance 0.9."""
        return per_move_target(moves)

    @property
    def decay(self):
        """FSRS-6 forgetting-curve decay (w20); the browser uses it to keep recall current between fetches."""
        return float(self.scheduler.parameters[20])

    def recall_after(self, stability, elapsed_days):
        """FSRS-6 forgetting curve: chance of recall after `elapsed_days` (fractional) at this stability.

        Same curve as py-fsrs, which reaches desired retention 0.9 after `stability` days.
        """
        decay = -self.decay
        factor = 0.9 ** (1 / decay) - 1
        return (1 + factor * max(0.0, elapsed_days) / stability) ** decay

    def forgetting_day(self, stability, moves, limit_days=3650):
        """Whole days after the last review until the pass chance, never reviewed again, is below FORGET_PASS."""
        for days in range(1, limit_days + 1):
            if p_pass(self.recall_after(stability, days), moves) < FORGET_PASS:
                return days
        return None

    def memory(self, state, now):
        """Return (stability in days, chance of recall now), or (None, None) before the first review.

        Elapsed time is measured in fractional days. py-fsrs's get_card_retrievability counts whole
        days only, so it reports 100% for the first 24 hours after every review.
        """
        from fsrs import Card

        card = Card.from_dict(json.loads(state))
        if card.stability is None or card.last_review is None:
            return None, None
        elapsed_days = (now - card.last_review).total_seconds() / 86400
        return card.stability, self.recall_after(card.stability, elapsed_days)

    @staticmethod
    def stability_days(state):
        """Return the FSRS card's current stability, if a review has initialized it."""
        from fsrs import Card

        return Card.from_dict(json.loads(state)).stability

    def schedule_review(self, state, attempts, now, *, moves, grade=None):
        """Grade a review of a line with `moves` player moves and schedule the next one.

        The line is due when its per-move recall falls to R*(moves), so that its pass chance is 0.9.
        """
        from fsrs import Card, Rating

        grade = grade or self.grade_session(attempts, moves)
        card = Card.from_dict(json.loads(state))
        card, _ = self.scheduler_for(moves).review_card(card, Rating[grade], review_datetime=now)
        return grade, card.due, json.dumps(card.to_dict())
