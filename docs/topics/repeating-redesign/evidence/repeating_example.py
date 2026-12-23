"""The worked example of the Repeating record (section 12): two days of reviews, graded and scheduled by the app.

It continues the example repertoire of the Repertoire record (section 10), whose script
docs/topics/learning-repertoire/evidence/repertoire_example.py gives every line's reviews up to day 18:
Alekhine Defense batch 1 (1005, 1008, 986, 985) and Ruy Lopez batch 1 (2854, 2851). The Karpov Variation
(985) failed its last two reviews and is under "To relearn"; in this example the player does not relearn it,
so its reviews stay paused.

- Day 19. The player opens the Alekhine Defense, the opening with the most due lines, and reviews its two due
  lines (Repeating record, section 5).
- Day 20. The player does not open the app.
- Day 21. The player reviews the Ruy Lopez: both its lines are due. One mistake on a shared move makes the
  second line start at that move (Session Grading record, section 4.3).

Every review is graded by the app's grading function, `MLEngine.grade_details` (Session Grading record,
section 3), from the attempts and move times below, which are the example's own inputs; the grade then goes
to the app's scheduler, `MLEngine.schedule_review`, with the shipped FSRS-6 weights (backend/fitted_global.csv).
Pass chances are the app's `p_pass` of `recall_after`. The forgetting date of a line is the first whole day
after its last review on which its pass chance, if it is never reviewed again, is below FORGET_PASS (0.6,
Repeating record, section 9). The scheduler's random fuzz is switched off, as in the Repertoire example, and
every review is at 12:00.

Writes repeating_example.json beside this file. Run from the repository root with a Python that has the
backend requirements (backend/requirements.txt: py-fsrs 6 and python-chess):

    python docs/topics/repeating-redesign/evidence/repeating_example.py
"""

import csv
import importlib.util
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "backend"))

import chess  # noqa: E402
import ml_engine  # noqa: E402
from fsrs import Scheduler  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "repertoire_example", ROOT / "docs/topics/learning-repertoire/evidence/repertoire_example.py")
rep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rep)

WEIGHTS = ROOT / "backend/fitted_global.csv"
CATALOG = ROOT / "backend/catalog_data/catalog_2026-12-08.sqlite"   # the app's catalog when this was made
FORGET_PASS = 0.6  # starting value, Repeating record, section 9
SIDE = {"Alekhine Defense": "black", "Ruy Lopez": "white"}
# Each batch's walk order (Batching record, section 12; the Learning figure script checks it): the tie-break.
WALK = {"Alekhine Defense": [1005, 1008, 986, 985], "Ruy Lopez": [2854, 2851]}
# The example's inputs: per day, the opening the player reviews and, per line, its mistakes and move times.
# A mistake is (player move number, the wrong move in UCI); its retry is right. Times are in milliseconds,
# one per newly played player move, in order; a mistaken move's time is ignored by the grading function.
SESSIONS = {
    19: {"opening": "Alekhine Defense",
         "lines": {1005: {"mistakes": [], "times": [4000, 2200, 2600, 2400, 2000]},
                   1008: {"mistakes": [], "times": [3000]}}},
    21: {"opening": "Ruy Lopez",
         "lines": {2851: {"mistakes": [(9, "d2d4")], "times": [5000, 2400, 2100, 2600, 2300, 2500, 2200, 2400,
                                                              0, 2600, 2300, 2700, 2500, 2400]},
                   2854: {"mistakes": [], "times": [3000, 2000, 2200, 1900, 2100]}}},
}
DAYS = sorted(SESSIONS)


def own_moves(uci, side):
    """The player's moves of a line: (player move number from 1, ply index, UCI move)."""
    first = 0 if side == "white" else 1
    return [(n + 1, p, uci[p]) for n, p in enumerate(range(first, len(uci), 2))]


def main():
    with open(WEIGHTS, encoding="utf-8-sig", newline="") as f:
        row = next(csv.DictReader(f))
    weights = [float(row[f"w{i}"]) for i in range(21)]
    engine = ml_engine.MLEngine(Scheduler(parameters=weights, learning_steps=(), relearning_steps=(), enable_fuzzing=False))
    origin = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    db = sqlite3.connect(CATALOG)

    # Each line's state at the start of day 19, rebuilt exactly as the Repertoire example builds it.
    lines = {}
    for name, lid, moves, first, grades in rep.LINES:
        _, state = engine.initial_schedule(origin)
        now, history = origin + timedelta(days=first), []
        for grade in grades:
            if (now - origin).days >= rep.TODAY:
                break
            _, due, state = engine.schedule_review(state, None, now, moves=moves, grade=grade)
            history.append({"day": (now - origin).days, "grade": grade, "next_day": (due - origin).days})
            now = due
        relearn = [r["grade"] for r in history[-rep.FAILS_TO_RESTUDY:]] == ["Again"] * rep.FAILS_TO_RESTUDY
        uci = db.execute("select moves_uci from opening_lines where line_id = ?", (lid,)).fetchone()[0].split()
        own = own_moves(uci, SIDE[name])
        assert len(own) == moves, (lid, len(own), moves)
        lines[lid] = {"opening": name, "line_id": lid, "moves": moves, "uci": uci, "state": state,
                      "history": history, "to_relearn": relearn, "reviews": []}

    def status(day):
        """Each line's pass chance on `day` at 12:00 and whether it is due (not paused, scheduled day reached)."""
        out = {}
        for lid, ln in lines.items():
            _, recall = engine.memory(ln["state"], origin + timedelta(days=day))
            nxt = ln["history"][-1]["next_day"]
            out[lid] = {"pass": ml_engine.p_pass(recall, ln["moves"]), "next_day": nxt,
                        "due": not ln["to_relearn"] and nxt <= day, "to_relearn": ln["to_relearn"]}
        return out

    def opening_order(st):
        """Openings with due lines: most due lines first; a tie goes to the lowest pass chance among them."""
        due = {}
        for lid, s in st.items():
            if s["due"]:
                due.setdefault(lines[lid]["opening"], []).append(s["pass"])
        return sorted(due, key=lambda o: (-len(due[o]), min(due[o])))

    def line_order(st, opening):
        """Due lines of one opening: lowest pass chance first; a tie goes to the batch's walk order."""
        due = [lid for lid in WALK[opening] if st[lid]["due"]]
        return sorted(due, key=lambda lid: (st[lid]["pass"], WALK[opening].index(lid)))

    days = []
    for day in DAYS:
        plan = SESSIONS[day]
        st = status(day)
        order = opening_order(st)
        assert order[0] == plan["opening"], (day, order)
        played_order = line_order(st, plan["opening"])
        assert played_order == list(plan["lines"]), (day, played_order)
        session, before = [], None  # before: the previous line's player moves and the ones played cleanly
        for lid in played_order:
            ln, inp = lines[lid], plan["lines"][lid]
            own = own_moves(ln["uci"], SIDE[ln["opening"]])
            start = 1
            if before is not None:
                # Section 4.3: skip the shared player moves the previous line played cleanly, up to the first
                # shared move it did not play cleanly. Shared moves: same plies from the start.
                shared_plies = 0
                prev_uci = lines[before["line_id"]]["uci"]
                while shared_plies < min(len(prev_uci), len(ln["uci"])) and prev_uci[shared_plies] == ln["uci"][shared_plies]:
                    shared_plies += 1
                shared = [n for n, p, _ in own if p < shared_plies]
                start = 1
                for n in shared:
                    if n not in before["clean"]:
                        break
                    start = n + 1
            new = [m for m in own if m[0] >= start]
            assert len(inp["times"]) == len(new), (lid, len(inp["times"]), len(new))
            wrong = dict(inp["mistakes"])
            attempts, board = [], chess.Board()
            for p in range(new[0][1]):
                board.push_uci(ln["uci"][p])
            for (n, p, move), ms in zip(new, inp["times"]):
                if n in wrong:
                    assert chess.Move.from_uci(wrong[n]) in board.legal_moves and wrong[n] != move, (lid, n)
                    attempts.append({"move_index": n, "is_correct": False, "response_time_ms": ms})
                attempts.append({"move_index": n, "is_correct": True, "response_time_ms": ms})
                board.push_uci(move)
                if p + 1 < len(ln["uci"]):
                    board.push_uci(ln["uci"][p + 1])
            details = engine.grade_details(attempts, ln["moves"])
            now = origin + timedelta(days=day)
            grade, due, ln["state"] = engine.schedule_review(ln["state"], attempts, now, moves=ln["moves"])
            assert grade == details["grade"]
            card = json.loads(ln["state"])
            record = {"day": day, "pass_before": st[lid]["pass"], "start_move": start,
                      "new_moves": [n for n, _, _ in new], "mistakes": [{"move": n, "played": u} for n, u in inp["mistakes"]],
                      "times_ms": inp["times"], "details": details, "grade": grade,
                      "stability": card["stability"], "difficulty": card["difficulty"], "next_day": (due - origin).days}
            ln["history"].append({"day": day, "grade": grade, "next_day": record["next_day"]})
            ln["reviews"].append(record)
            session.append(lid)
            clean = {n for n, _, _ in own if n < start} if before is not None else set()
            clean |= {n for n, _, _ in new if n not in wrong}
            before = {"line_id": lid, "clean": clean}
        days.append({"day": day, "status": {str(k): v for k, v in st.items()}, "opening_order": order,
                     "opening": plan["opening"], "line_order": session})

    # What if 2851's next review came at another time? Three alternatives to the example's path, each a review
    # graded Good from the state after day 21: the same day 8 hours later, early on day 27, and on its due day.
    # Not part of the example's history: the line's state is copied, not changed.
    base = lines[2851]["state"]
    alternatives = []
    for label, when in (("same day", origin + timedelta(days=21, hours=8)), ("early", origin + timedelta(days=27)),
                        ("on time", origin + timedelta(days=lines[2851]["history"][-1]["next_day"]))):
        s_before, r_before = engine.memory(base, when)
        _, due, state = engine.schedule_review(base, None, when, moves=lines[2851]["moves"], grade="Good")
        card = json.loads(state)
        alternatives.append({"when": label, "day": (when - origin).days, "hours_later": (when - origin).seconds // 3600,
                             "pass_before": ml_engine.p_pass(r_before, lines[2851]["moves"]),
                             "stability_before": s_before, "stability_after": card["stability"],
                             "next_day": (due - origin).days})

    # After day 21: each line's next review day and forgetting date (never reviewed again).
    end = DAYS[-1]
    calendar = {}
    for lid, ln in lines.items():
        last = ln["history"][-1]["day"]
        stability, _ = engine.memory(ln["state"], origin + timedelta(days=last))
        t = last
        while ml_engine.p_pass(engine.recall_after(stability, t - last), ln["moves"]) >= FORGET_PASS:
            t += 1
        ln.update({"last_day": last, "stability_now": stability, "next_day": ln["history"][-1]["next_day"],
                   "forget_day": t, "pass_at_next": ml_engine.p_pass(
                       engine.recall_after(stability, ln["history"][-1]["next_day"] - last), ln["moves"]),
                   "pass_at_forget": ml_engine.p_pass(engine.recall_after(stability, t - last), ln["moves"])})
        if not ln["to_relearn"]:
            cal = calendar.setdefault(ln["opening"], {"review_day": None, "forget_day": None})
            cal["review_day"] = min(x for x in (cal["review_day"], ln["next_day"]) if x is not None)
            cal["forget_day"] = min(x for x in (cal["forget_day"], t) if x is not None)
    out = {"weights_file": "backend/fitted_global.csv", "weights": weights, "fuzz": False,
           "target_pass": ml_engine.TARGET_PASS, "forget_pass": FORGET_PASS, "retry_chance": ml_engine.RETRY_CHANCE,
           "walk": WALK, "days": days, "end_day": end, "alternatives_2851": alternatives,
           "lines": {str(lid): {k: v for k, v in ln.items() if k != "state"} for lid, ln in lines.items()},
           "calendar": calendar}
    path = Path(__file__).with_name("repeating_example.json")
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
