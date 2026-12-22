"""Pass chance of a line when today's scheduler makes it due with per-move weights.

Design arithmetic for the direction record (docs/topics/direction/direction.md,
section 5), not a measurement. Historical: its output in section 5 is from the run of
2026-11-26 at 54c6d0c. It runs only at that commit or one like it; the
catalog was rebuilt on 2026-12-07 (2dc24ce) and the mistake limits and pass
chance were revised on 2026-12-09, so on the current tree its first assertion
fails. Run from the repository root with the app
Python:

    python -I docs/topics/direction/evidence/pass_chance_at_due.py

Today's runtime scheduler makes a line due when FSRS recall falls to the
desired retention 0.9. With per-move weights that recall means one move, so
under the decided model (move recall record, section 3.3) the line's pass
chance at that moment is p_pass(0.9, M). The decided scheduler instead waits
until p_pass equals 0.9 for every length.

Line counts come from a read-only query of backend/tempo_demo.sqlite. Player
moves per line count White's odd plies or Black's even plies, as in the
session grading record, section 8.1; the script asserts that its count of all
lines equals that table. Only learnable leaves (lines that no other catalog
line extends) can be learned and scheduled, so the claim counts those; the
headings are reported beside them.

The script uses the reference implementation ml/tempo_ml/pass_chance.py and
asserts the two values the move recall record states (0.729 at 3 moves,
0.956 at 14 moves).
"""

from collections import Counter
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "ml"))

from tempo_ml.pass_chance import mistake_limit, p_pass  # noqa: E402

RETENTION = 0.9
# Session grading record, section 8.1 (measured 2026-11-16 at d69e01d): all catalog lines.
SECTION_8_1 = {3: 164, 4: 601, 5: 574, 6: 481, 7: 344, 8: 218, 9: 146,
               10: 98, 11: 45, 12: 21, 13: 19, 14: 7, 18: 1}

db = sqlite3.connect(f"file:{ROOT / 'backend' / 'tempo_demo.sqlite'}?mode=ro", uri=True)
query = """SELECT f.family_side, l.moves_uci,
                  NOT EXISTS (SELECT 1 FROM opening_lines c WHERE c.parent_line_id = l.line_id)
           FROM opening_lines l JOIN opening_families f USING (family_id)"""
all_lines, leaves = Counter(), Counter()
for side, moves, learnable in db.execute(query):
    plies = len(moves.split())
    m = (plies + 1) // 2 if side == "white" else plies // 2
    all_lines[m] += 1
    if learnable:
        leaves[m] += 1
db.close()
assert dict(all_lines) == SECTION_8_1, dict(all_lines)

# (moves, mistake limit, pass chance when due today, learnable leaves, all lines)
rows = [(m, mistake_limit(m), float(p_pass(RETENTION, m)), leaves[m], all_lines[m])
        for m in sorted(all_lines)]

assert round(rows[0][2], 3) == 0.729
assert round(dict((r[0], r[2]) for r in rows)[14], 3) == 0.956

total_lines, total_leaves = sum(all_lines.values()), sum(leaves.values())
assert (total_lines, total_leaves) == (2719, 1889)
below = [r for r in rows if r[2] < RETENTION]
below_leaves = sum(r[3] for r in below)
below_lines = sum(r[4] for r in below)


def main():
    print("| Moves M | Mistake limit L(M) | Pass chance when due today | Learnable leaves | All lines |")
    print("|---|---|---|---|---|")
    for m, lim, p, leaf, n in rows:
        print(f"| {m} | {lim} | {p:.3f} | {leaf} | {n} |")
    print()
    print(f"Lengths due below {RETENTION}: {[r[0] for r in below]}")
    print(f"Learnable leaves at those lengths: {below_leaves:,} of {total_leaves:,} "
          f"({100 * below_leaves / total_leaves:.1f}%)")
    print(f"All lines at those lengths, headings included: {below_lines:,} of {total_lines:,} "
          f"({100 * below_lines / total_lines:.1f}%)")
    print(f"Lowest: {min(r[2] for r in rows):.3f}; highest: {max(r[2] for r in rows):.3f}")


if __name__ == "__main__":
    main()
