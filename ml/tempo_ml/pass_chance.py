"""Mistake limits and the pass chance of a line from per-move recall.

Owners: docs/topics/session-grading/session-grading.md (mistake limits and
retries, sections 11.3 and 11.7) and docs/topics/move-recall/move-recall.md
(pass chance and the per-move scheduling target, sections 2 and 3.3).

A review passes when it has at most ``L(M)`` mistakes and every missed move's
own retry is right (chance ``RETRY_CHANCE``). When each of the M player moves
is right independently with per-move recall R, the pass chance is

    p_pass(R, M) = sum_{k=0..L(M)} C(M, k) ((1 - R) r2)^k R^(M - k),

with r2 = ``RETRY_CHANCE``. ``per_move_target(M)`` is the R at which
``p_pass(R, M)`` equals the target (0.9): a line is due when its per-move
recall falls to it.

``p_pass`` works on numpy arrays and torch tensors alike (only arithmetic).
"""

from __future__ import annotations

from math import comb

import numpy as np

from .simulator.grading import RETRY_CHANCE
from .simulator.grading import mistake_limit as _scalar_limit

TARGET_PASS = 0.9
MAX_LIMIT = 2  # largest mistake limit (9 or more moves)


def mistake_limit(num_moves):
    """L(M) for a scalar or an array of line lengths; the rule itself is
    ``simulator.grading.mistake_limit`` (session-grading record, section 3.2)."""
    m = np.asarray(num_moves)
    out = np.vectorize(_scalar_limit, otypes=[int])(m) if m.ndim else _scalar_limit(int(m))
    return int(out) if np.ndim(out) == 0 else out


def binomial_terms(num_moves, retry: float = RETRY_CHANCE) -> np.ndarray:
    """(..., MAX_LIMIT + 1) coefficients C(M, k) retry^k for k <= L(M), else 0."""
    m = np.asarray(num_moves, dtype=int)
    lim = np.asarray(mistake_limit(m))
    coef = np.zeros(m.shape + (MAX_LIMIT + 1,))
    for k in range(MAX_LIMIT + 1):
        c = np.vectorize(lambda x, k=k: comb(int(x), k), otypes=[float])(m) if m.ndim else comb(int(m), k)
        coef[..., k] = np.where(k <= lim, c * retry ** k, 0.0)
    return coef


def p_pass(R, num_moves, coef=None):
    """Chance of at most L(M) mistakes, each retried right, with per-move recall R.

    ``R`` and ``num_moves`` broadcast together. ``coef`` (from
    ``binomial_terms``, shaped like the broadcast plus a last axis of
    MAX_LIMIT + 1) may be
    passed to avoid recomputing it; it must be a torch tensor when ``R`` is.
    """
    if coef is None:
        coef = binomial_terms(num_moves)
    m = num_moves
    total = 0.0
    for k in range(MAX_LIMIT + 1):
        total = total + coef[..., k] * (1.0 - R) ** k * R ** (m - k)
    return total


def per_move_target(num_moves: int, target: float = TARGET_PASS) -> float:
    """R*(M): the per-move recall at which the pass chance equals ``target``."""
    m = int(num_moves)
    if m < 1:
        raise ValueError(f"num_moves must be >= 1, got {m}")
    lo, hi = 0.0, 1.0  # p_pass increases with R: bisection to machine precision
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if p_pass(mid, m) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def line_pass_chance(R: float, num_moves: int, limit: int, retry: float = RETRY_CHANCE) -> float:
    """Pass chance of one line under any mistake limit and retry chance (scalar).

    The same sum as ``p_pass``, with ``limit`` and ``retry`` given instead of
    taken from the shipped rule; experiments that vary the rule use it.
    """
    m = int(num_moves)
    return float(sum(comb(m, k) * ((1.0 - R) * retry) ** k * R ** (m - k) for k in range(min(limit, m) + 1)))


def per_move_target_for(num_moves: int, *, target: float = TARGET_PASS, limit: int | None = None,
                        retry: float = RETRY_CHANCE) -> float:
    """R*(M) under a given target, mistake limit (default: the shipped L(M)) and retry chance."""
    m = int(num_moves)
    if m < 1:
        raise ValueError(f"num_moves must be >= 1, got {m}")
    lim = mistake_limit(m) if limit is None else int(limit)
    lo, hi = 0.0, 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if line_pass_chance(mid, m, lim, retry) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
