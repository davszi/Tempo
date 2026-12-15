"""The example repertoire of the Repertoire page: each learned line's reviews and its pass chance today.

The app's `MLEngine` (backend/ml_engine.py) with the shipped FSRS-6 weights (backend/fitted_global.csv)
schedules every line of two openings' batch 1 (Batching record, section 12; the Learning figure script
checks the lines and their own-move counts against the rebuilt catalog):

- Alekhine Defense, batch 1: four lines. Their first Repeating review is on day 0. Every review is done on
  the day the scheduler sets and graded Good, except the Exchange Variation, Karpov Variation: its sixth and
  seventh reviews are graded Again, two failed reviews in a row, so it is listed under "To relearn" and its
  reviews pause (Repertoire record, section 7).
- Ruy Lopez, batch 1: two lines, first reviewed on day -6, every review graded Good.

Today is day TODAY. Reviews before today are done; a line is due today when the day the scheduler set is today or earlier and it
is not under "To relearn". Its pass chance
today is the app's `p_pass` of the per-move recall `recall_after(stability, days since its last review)`.
The Caro-Kann Defense of the example is in study (study session 1 on day 18, session 2 today) and has no
reviews. The scheduler's random fuzz is switched off so that the days are reproducible, as in
docs/topics/learning-why/evidence/memory_example.py. Every review is at the same time of day.

Writes repertoire_example.json beside this file. Run from the repository root with a Python that has the
backend requirements (backend/requirements.txt, py-fsrs 6):

    python docs/topics/learning-repertoire/evidence/repertoire_example.py
"""

import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "backend"))

import ml_engine  # noqa: E402
from fsrs import Scheduler  # noqa: E402

WEIGHTS = ROOT / "backend/fitted_global.csv"
TODAY = 19
FAILS_TO_RESTUDY = 2  # starting value, Repertoire record, section 7
# (opening, catalog line id, moves of the player in the line, first review day, grades in order)
LINES = [
    ("Alekhine Defense", 1005, 5, 0, ["Good"] * 9),
    ("Alekhine Defense", 1008, 5, 0, ["Good"] * 9),
    ("Alekhine Defense", 986, 8, 0, ["Good"] * 9),
    ("Alekhine Defense", 985, 10, 0, ["Good"] * 5 + ["Again"] * 2),
    ("Ruy Lopez", 2854, 13, -6, ["Good"] * 9),
    ("Ruy Lopez", 2851, 14, -6, ["Good"] * 9),
]
STUDY = {"opening": "Caro-Kann Defense", "session_1_day": 18, "session_2_day": TODAY}


def main():
    with open(WEIGHTS, encoding="utf-8-sig", newline="") as f:
        row = next(csv.DictReader(f))
    weights = [float(row[f"w{i}"]) for i in range(21)]
    engine = ml_engine.MLEngine(Scheduler(parameters=weights, learning_steps=(), relearning_steps=(), enable_fuzzing=False))
    origin = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    lines = []
    for name, lid, moves, first, grades in LINES:
        _, state = engine.initial_schedule(origin)
        now, reviews = origin + timedelta(days=first), []
        for grade in grades:
            if (now - origin).days >= TODAY:
                break
            _, due, state = engine.schedule_review(state, None, now, moves=moves, grade=grade)
            card = json.loads(state)
            reviews.append({"day": (now - origin).days, "grade": grade, "stability": card["stability"],
                            "difficulty": card["difficulty"], "next_day": (due - origin).days})
            now = due
        stability, recall = engine.memory(state, origin + timedelta(days=TODAY))
        relearn = [r["grade"] for r in reviews[-FAILS_TO_RESTUDY:]] == ["Again"] * FAILS_TO_RESTUDY
        lines.append({"opening": name, "line_id": lid, "moves": moves, "first_day": first, "reviews": reviews,
                      "recall_today": recall, "pass_today": ml_engine.p_pass(recall, moves),
                      "to_relearn": relearn,
                      "due_today": not relearn and reviews[-1]["next_day"] <= TODAY})
    out = {"weights_file": "backend/fitted_global.csv", "weights": weights, "fuzz": False, "today": TODAY, "fails_to_restudy": FAILS_TO_RESTUDY,
           "retry_chance": ml_engine.RETRY_CHANCE, "target_pass": ml_engine.TARGET_PASS, "study": STUDY, "lines": lines}
    path = Path(__file__).with_name("repertoire_example.json")
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
