"""Reproduce the design arithmetic of the session-grading record for the rule of 2026-12-09.

Prints (1) the learnable lines of the rebuilt catalog by player moves, read from
backend/catalog_data/catalog_2026-12-08.sqlite; (2) the chance of Again by line length under the
current rule (limits 1 up to 8 moves and 2 from 9, one retry right with chance
r2 = 0.5), the same limits with a retry that is always right, and the rule of
2026-11-16 (limits 0/1/2/3, unlimited retries); (3) how an Again review ends at
per-move recall 0.9: a second miss on one move or a mistake over the limit;
(4) the share of reviews that are Hard because of mistakes under two Good
rules; (5) the per-move target R*(M) for a 0.9 pass chance, the pass chance at
R = 0.9 and the days until a line is due for two decays.

Every move is right on the first attempt with chance R independently of the
others, and a missed move's single retry is right with chance r2. This is
design arithmetic, not a simulation or a measurement.

Usage, from the repository root: python -I <this file>
"""
import sqlite3
from collections import Counter
from math import comb

R2 = 0.5
APP_DECAY = 0.119761  # w20 of backend/fitted_global.csv

db = sqlite3.connect("file:backend/catalog_data/catalog_2026-12-08.sqlite?mode=ro", uri=True)
lengths = Counter()
for side, moves in db.execute(
    "SELECT f.family_side, l.moves_uci FROM opening_lines l JOIN opening_families f USING (family_id)"
    " WHERE l.learnable = 1"
):
    plies = len(moves.split())
    lengths[(plies + 1) // 2 if side == "white" else plies // 2] += 1
COLS = sorted(lengths)
TOTAL = sum(lengths.values())
print("(1) learnable lines", [(m, lengths[m]) for m in COLS], TOTAL)


def limit_now(m):
    return 1 if m <= 8 else 2


def limit_1116(m):
    return 0 if m <= 3 else 1 if m <= 7 else 2 if m <= 12 else 3


def p_pass(r, m, limit, r2):
    return sum(comb(m, k) * ((1 - r) * r2) ** k * r ** (m - k) for k in range(limit + 1))


def ends(r, m, limit, r2):
    """Chance that a review ends with a second miss, ends over the limit, or is finished."""
    state = {0: 1.0}
    double = over = 0.0
    for _ in range(m):
        nxt = Counter()
        for k, p in state.items():
            nxt[k] += p * r
            double += p * (1 - r) * (1 - r2)
            if k + 1 > limit:
                over += p * (1 - r) * r2
            else:
                nxt[k + 1] += p * (1 - r) * r2
        state = nxt
    return double, over, sum(state.values())


def avg(f):
    return sum(f(m) * lengths[m] for m in COLS) / TOTAL


rules = {
    "current (1 | 2, r2 = 0.5)": lambda r, m: 1 - p_pass(r, m, limit_now(m), R2),
    "current limits, retry always right": lambda r, m: 1 - p_pass(r, m, limit_now(m), 1.0),
    "2026-11-16 (0/1/2/3, retries until right)": lambda r, m: 1 - p_pass(r, m, limit_1116(m), 1.0),
}
print("(2) Again chance, M =", COLS)
for name, again in rules.items():
    for r in (0.95, 0.9, 0.8, 0.7):
        row = [round(100 * again(r, m)) for m in COLS]
        print(f"  {name} R={r}", row, f"catalog avg {100 * avg(lambda m: again(r, m)):.1f}")

print("(3) how Again ends at R = 0.9 (double miss %, over limit %, finished %)")
for m in COLS:
    d, o, f = ends(0.9, m, limit_now(m), R2)
    assert abs(1 - f - (1 - p_pass(0.9, m, limit_now(m), R2)) - 0) < 1e-12 and abs(d + o + f - 1) < 1e-12
    print(f"  M={m}", round(100 * d, 1), round(100 * o, 1), round(100 * f, 1))
d_avg = avg(lambda m: ends(0.9, m, limit_now(m), R2)[0])
o_avg = avg(lambda m: ends(0.9, m, limit_now(m), R2)[1])
print(f"  catalog avg double miss {100 * d_avg:.1f}, over limit {100 * o_avg:.1f}")

print("(4) Hard share from mistakes, current rule, M =", COLS)
for r in (0.95, 0.9):
    def share(m, lo):
        L = limit_now(m)
        return sum(comb(m, k) * ((1 - r) * R2) ** k * r ** (m - k) for k in range(lo(L), L + 1))
    print(f"  any mistake caps at Hard R={r}", [round(100 * share(m, lambda L: 1)) for m in COLS],
          f"catalog avg {100 * avg(lambda m: share(m, lambda L: 1)):.1f}")
    print(f"  current: Good up to L-1   R={r}", [round(100 * share(m, lambda L: L)) for m in COLS],
          f"catalog avg {100 * avg(lambda m: share(m, lambda L: L)):.1f}")


def target(m, goal=0.9):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p_pass(mid, m, limit_now(m), R2) < goal else (lo, mid)
    return (lo + hi) / 2


def days(r_star, decay, s=10.0):
    factor = 0.9 ** (-1 / decay) - 1
    return s * (r_star ** (-1 / decay) - 1) / factor


print("(5) M, L, R*(M), pass chance at R=0.9, days C=0.5 S=10, days app decay S=10, lines")
for m in [1, 2, 3, 4] + COLS:
    t = target(m)
    print(f"  {m} {limit_now(m)} {t:.4f} {p_pass(0.9, m, limit_now(m), R2):.3f} "
          f"{days(t, 0.5):.1f} {days(t, APP_DECAY):.2f} {lengths.get(m, '-')}")
