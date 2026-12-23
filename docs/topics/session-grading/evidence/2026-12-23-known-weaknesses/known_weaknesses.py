"""Evidence for sections 6.8 and 6.11 of the session grading record.

Part 1 is design arithmetic: the recall below which an 8-move line passes less often than a 9-move one.
Part 2 runs the backend on temporary copies of the demo database: where the next line of a review session
starts after a clean review, after an Again, and after an Again followed by a clean practice replay.

Run from the repository root with the application environment:
    python docs/topics/session-grading/evidence/2026-12-23-known-weaknesses/known_weaknesses.py
"""
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

from backend.ml_engine import p_pass, per_move_target
from backend.practice_controller import create_backend

LINES = (2851, 2854)   # two Ruy Lopez lines with shared first moves


def crossing():
    low, high = 0.5, 0.99
    for _ in range(60):
        middle = (low + high) / 2
        if p_pass(middle, 8) < p_pass(middle, 9):
            low = middle
        else:
            high = middle
    return low


def play(backend, player, view, wrong=0):
    moves = backend.sessions[player][1].moves
    for _ in range(wrong):
        index = view["move_index"]
        view = backend.submit_move(player, view["session_id"], index, "a2a3", response_time_ms=1500)
    while view["status"] == "play":
        index = view["move_index"]
        view = backend.submit_move(player, view["session_id"], index, moves[index], response_time_ms=1500)
    return view


def next_start(wrong, replay):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        database = Path(folder) / "db.sqlite"
        shutil.copy(ROOT / "backend" / "tempo_demo.sqlite", database)
        backend = create_backend(database)
        player = "0" * 32
        with backend.store.transaction(write=True) as db:
            for line_id in LINES:
                backend.ml.initialize_progress(db, player, line_id, backend.now())
            family = db.execute("SELECT family_id FROM opening_lines WHERE line_id = ?", LINES[:1]).fetchone()[0]
        ended = play(backend, player, backend.start_review_opening(player, family), wrong)
        if replay:
            play(backend, player, backend.replay_review(player, ended["session_id"]))
        return ended["fsrs_rating"], backend.next_in_opening(player)["start_index"]


if __name__ == "__main__":
    edge, target = crossing(), per_move_target(8)
    print(f"8 moves passes less often than 9 only below recall {edge:.4f} (pass chance {p_pass(edge, 8):.3f})")
    print(f"at R*(8) = {target:.4f}: 8 moves {p_pass(target, 8):.4f}, 9 moves {p_pass(target, 9):.4f}")
    for label, wrong, replay in (("clean review", 0, False), ("first move missed twice", 2, False),
                                 ("first move missed twice, then a clean practice replay", 2, True)):
        grade, start = next_start(wrong, replay)
        print(f"{label}: {grade}; next line starts at half-move index {start}")
