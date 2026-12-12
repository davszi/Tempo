"""Compare two weight sets client by client with a paired bootstrap.

    python -m tempo_ml.evaluate.compare --scores <scores.json> [<scores.json> ...] --a NAME --b NAME
        --resamples N --seed N [--part test] [--level 0.95] [--out comparison.json]

Estimator (``ESTIMATOR``): the mean over clients of the per-client difference
of mean log-loss, ``loss_b - loss_a``. Clients are resampled with
replacement; each client counts once, whatever its number of reviews. This
is the statistic of ``ml/experiments/2026-11-16-move-recall/compare.py``, not
the review-weighted ratio of the 2026-11-14 ``score_all.py``.

Sign: a **negative** difference means ``b`` has the lower log-loss, so ``b``
predicts better; a positive one favours ``a``.

The verdict rule (which interval, which per-group agreement counts as a
result) belongs to each experiment's plan, not to this module.

The command line reads the per-client log-loss that
``tempo_ml.evaluate.score`` writes. Several ``--scores`` files are pooled into
one set of clients, each file a group (for example one per data seed), as the
2026-11-16 experiment pooled its three seeds.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ESTIMATOR = "mean over clients of per-client mean log-loss difference b - a; clients resampled with replacement"


@dataclass(frozen=True)
class PairedBootstrap:
    """Result of ``paired_bootstrap``. ``mean`` and ``per_group`` are ``b - a``; negative favours ``b``."""

    estimator: str
    mean: float
    interval: tuple[float, float]
    level: float
    resamples: int
    seed: int | None
    clients: int
    per_group: dict[str, float]

    def to_dict(self) -> dict:
        return asdict(self)


def paired_bootstrap(loss_a, loss_b, *, resamples: int, seed: int | np.random.Generator,
                     level: float = 0.95, groups=None) -> PairedBootstrap:
    """Paired bootstrap of the mean per-client log-loss difference ``loss_b - loss_a``.

    ``loss_a`` and ``loss_b`` hold one mean log-loss per client, in the same
    order; two ``pandas.Series`` are aligned on their index, which must hold
    the same clients. ``groups`` labels each client (same order as
    ``loss_a``); ``per_group`` is the mean difference within each label.

    ``seed`` is an integer or a ``numpy.random.Generator``. Each resample
    draws ``rng.integers(0, n, n)`` in turn, so a shared generator passed to
    several comparisons in a fixed order reproduces a script that used one
    generator for all of them. The interval is the ``(1 - level) / 2`` and
    ``(1 + level) / 2`` percentiles of the resampled means (numpy's default
    linear interpolation).
    """
    if isinstance(loss_a, pd.Series) and isinstance(loss_b, pd.Series):
        if set(loss_a.index) != set(loss_b.index) or not loss_a.index.is_unique:
            raise ValueError("loss_a and loss_b must hold the same clients, once each")
        loss_b = loss_b.reindex(loss_a.index)
    a = np.asarray(loss_a, dtype=float)
    b = np.asarray(loss_b, dtype=float)
    if a.shape != b.shape or a.ndim != 1 or len(a) == 0:
        raise ValueError("loss_a and loss_b must be one-dimensional, nonempty and of equal length")
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("per-client losses must be finite")
    if resamples < 1 or not 0 < level < 1:
        raise ValueError("resamples must be positive and level in (0, 1)")
    diff = b - a
    n = len(diff)
    rng = seed if isinstance(seed, np.random.Generator) else np.random.default_rng(seed)
    boot = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(resamples)])
    q = round(50 * (1 - level), 10)  # 2.5 exactly for level 0.95, not 2.5000000000000004
    lo, hi = np.percentile(boot, [q, 100 - q])
    per_group = {}
    if groups is not None:
        g = np.asarray(groups)
        if g.shape != diff.shape:
            raise ValueError("groups must label every client")
        per_group = {str(k): float(diff[g == k].mean()) for k in pd.unique(g)}
    return PairedBootstrap(ESTIMATOR, float(diff.mean()), (float(lo), float(hi)), level, resamples,
                           None if isinstance(seed, np.random.Generator) else int(seed), n, per_group)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scores", type=Path, nargs="+", required=True,
                    help="files written by tempo_ml.evaluate.score; each is one group")
    ap.add_argument("--a", required=True, help="name of weight set a (or a baseline: defaults)")
    ap.add_argument("--b", required=True, help="name of weight set b; difference is b - a, negative favours b")
    ap.add_argument("--part", default="test", help="part of the scores files: test or holdout")
    ap.add_argument("--resamples", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--level", type=float, default=0.95)
    ap.add_argument("--out", type=Path, help="write the result here as JSON (default: print)")
    a = ap.parse_args(argv)
    la, lb, groups = [], [], []
    for path in a.scores:
        per_client = json.loads(path.read_text())["parts"][a.part]["per_client_log_loss"]
        for name in (a.a, a.b):
            if name not in per_client:
                ap.error(f"{path}: no per-client log-loss for {name!r} in part {a.part!r}")
        sa, sb = pd.Series(per_client[a.a]), pd.Series(per_client[a.b])
        if set(sa.index) != set(sb.index):
            ap.error(f"{path}: {a.a!r} and {a.b!r} cover different clients")
        la.append(sa.to_numpy())
        lb.append(sb.reindex(sa.index).to_numpy())
        groups += [str(path)] * len(sa)
    res = paired_bootstrap(np.concatenate(la), np.concatenate(lb), resamples=a.resamples, seed=a.seed,
                           level=a.level, groups=groups)
    text = json.dumps({"a": a.a, "b": a.b, "part": a.part, **res.to_dict()}, indent=2) + "\n"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
