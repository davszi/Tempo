"""One line's predicted pass chance in Repeating, from the app's own scheduler (Learning overview page, Figure 1).

The app's `MLEngine` (backend/ml_engine.py) with the shipped FSRS-6 weights (backend/fitted_global.csv) schedules
one line of 12 moves of the player's, the length of the Caro-Kann Defense's main line. Its first Repeating review
is on day 0; it and every later review are graded Good and take place on the day the scheduler sets, until day
DAYS. The scheduler's random fuzz is switched off so that the days are reproducible; the app keeps it on, which
moves each interval of 3 days or more by a few days at random. Learning sets no memory (Studying record,
section 7, R17), so the example starts at the first review.

Writes memory_example.json beside this file. Run from the repository root with a Python that has the backend
requirements (backend/requirements.txt, py-fsrs 6):

    python docs/topics/learning-why/evidence/memory_example.py
"""

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "backend"))

import ml_engine  # noqa: E402
from fsrs import Scheduler  # noqa: E402

WEIGHTS = ROOT / "backend/fitted_global.csv"
MOVES = 12
DAYS = 60


def main():
    with open(WEIGHTS, encoding="utf-8-sig", newline="") as f:
        row = next(csv.DictReader(f))
    weights = [float(row[f"w{i}"]) for i in range(21)]
    engine = ml_engine.MLEngine(Scheduler(parameters=weights, learning_steps=(), relearning_steps=(), enable_fuzzing=False))
    start = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    _, state = engine.initial_schedule(start)
    now, reviews = start, []
    while (now - start).days <= DAYS:
        _, due, state = engine.schedule_review(state, None, now, moves=MOVES, grade="Good")
        card = json.loads(state)
        reviews.append({"day": (now - start).days, "stability": card["stability"], "difficulty": card["difficulty"],
                        "next_day": (due - start).days})
        now = due
    out = {"weights_file": "backend/fitted_global.csv", "weights": weights, "moves": MOVES, "grade": "Good",
           "fuzz": False, "days": DAYS, "target_pass": ml_engine.TARGET_PASS,
           "per_move_target": ml_engine.per_move_target(MOVES), "reviews": reviews}
    path = Path(__file__).with_name("memory_example.json")
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
