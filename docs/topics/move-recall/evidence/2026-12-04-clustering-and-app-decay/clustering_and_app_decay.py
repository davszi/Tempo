"""Two checks on the design arithmetic of the move-recall record.

1. Clustered mistakes. The binomial pass chance assumes every move is
   recalled independently with the per-move recall R. As one example of
   clustered mistakes, let the number of mistakes k in a review follow a
   beta-binomial with the same mean (1 - R per move) and intra-review
   correlation rho. Prints the pass chance under the mistake limits L(M)
   for both models at R = 0.9.
2. App decay. The record's interval row uses the example decay C = 0.5.
   Prints the same interval, S = 10 days, with the decay w20 of the weights
   the app loads, backend/fitted_global.csv.

Design arithmetic, not a simulation or a measurement.
Usage, from the repository root: python -I <this file>   (standard library only)
"""
import csv
from math import comb, exp, lgamma
from pathlib import Path

TARGET = 0.9
S = 10.0
LENGTHS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18]


def limit(m):
    return 0 if m <= 3 else 1 if m <= 7 else 2 if m <= 12 else 3


def p_pass(r, m):
    return sum(comb(m, k) * (1 - r) ** k * r ** (m - k) for k in range(limit(m) + 1))


def p_pass_clustered(r, m, rho):
    s = 1 / rho - 1
    a, b = (1 - r) * s, r * s  # beta parameters of the per-review mistake chance

    def pmf(k):
        return comb(m, k) * exp(lgamma(k + a) + lgamma(m - k + b) - lgamma(m + a + b)
                                - lgamma(a) - lgamma(b) + lgamma(a + b))

    return sum(pmf(k) for k in range(limit(m) + 1))


def r_star(m):
    lo, hi = 0.5, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if p_pass(mid, m) < TARGET else (lo, mid)
    return (lo + hi) / 2


def days(r, c, s=S):
    factor = TARGET ** (-1 / c) - 1
    return s * (r ** (-1 / c) - 1) / factor


print("1. pass chance at R = 0.9: binomial / beta-binomial rho = 0.05 / 0.2")
for m in LENGTHS:
    print(f"M={m:<2} L={limit(m)}  {p_pass(0.9, m):.3f} / "
          f"{p_pass_clustered(0.9, m, 0.05):.3f} / {p_pass_clustered(0.9, m, 0.2):.3f}")

root = Path(__file__).resolve().parents[5]
with open(root / "backend" / "fitted_global.csv") as f:
    w20 = float(next(csv.DictReader(f))["w20"])
print(f"\n2. days until R*(M), S = 10: decay 0.5 / app decay w20 = {w20}")
for m in LENGTHS:
    rs = r_star(m)
    print(f"M={m:<2} R*={rs:.4f}  {days(rs, 0.5):5.1f} / {days(rs, w20):5.1f}")
