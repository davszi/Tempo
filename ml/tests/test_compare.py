"""The paired bootstrap of ``tempo_ml.evaluate.compare``: estimator, sign, determinism."""

import json

import numpy as np
import pandas as pd
import pytest

from tempo_ml.evaluate.compare import ESTIMATOR, main, paired_bootstrap


def _losses(n=180, shift=-0.01, seed=1):
    rng = np.random.default_rng(seed)
    a = rng.uniform(0.3, 0.6, n)
    return a, a + shift + rng.normal(0, 0.005, n)


def reference(diff, rng, resamples):
    """The loop of ml/experiments/2026-11-16-move-recall/compare.py (comparisons section)."""
    boot = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(resamples)])
    return np.percentile(boot, [2.5, 97.5])


def test_sign_negative_favours_b():
    a, b = _losses(shift=-0.01)  # b has the lower loss
    r = paired_bootstrap(a, b, resamples=500, seed=0)
    assert r.mean == pytest.approx(np.mean(b - a)) and r.mean < 0
    assert r.interval[0] < r.mean < r.interval[1] < 0
    flipped = paired_bootstrap(b, a, resamples=500, seed=0)
    assert flipped.mean == pytest.approx(-r.mean) and flipped.interval[0] > 0
    assert r.estimator == ESTIMATOR


def test_seeded_runs_are_identical_and_seeds_differ():
    a, b = _losses()
    r1 = paired_bootstrap(a, b, resamples=300, seed=20261116)
    r2 = paired_bootstrap(a, b, resamples=300, seed=20261116)
    r3 = paired_bootstrap(a, b, resamples=300, seed=7)
    assert r1 == r2
    assert r1.interval != r3.interval and r1.mean == r3.mean
    assert (r1.resamples, r1.seed, r1.clients, r1.level) == (300, 20261116, 180, 0.95)


def test_matches_the_2026_11_16_loop_with_a_shared_generator():
    """One generator for several comparisons in order, as that script did."""
    pairs = [_losses(seed=s) for s in (1, 2, 3)]
    ref_rng, rng = np.random.default_rng(20261116), np.random.default_rng(20261116)
    for a, b in pairs:
        expected = reference(b - a, ref_rng, 2000)
        got = paired_bootstrap(a, b, resamples=2000, seed=rng)
        assert got.interval == pytest.approx(tuple(expected), abs=0, rel=0)
        assert got.seed is None


def test_series_align_on_client_and_groups():
    a, b = _losses(n=6)
    names = [f"c{i}" for i in range(6)]
    sa, sb = pd.Series(a, index=names), pd.Series(b, index=names)
    shuffled = sb.iloc[[3, 1, 5, 0, 2, 4]]
    assert paired_bootstrap(sa, shuffled, resamples=50, seed=0) == paired_bootstrap(a, b, resamples=50, seed=0)
    groups = ["s1"] * 3 + ["s2"] * 3
    r = paired_bootstrap(a, b, resamples=50, seed=0, groups=groups)
    assert r.per_group == pytest.approx({"s1": np.mean((b - a)[:3]), "s2": np.mean((b - a)[3:])})
    with pytest.raises(ValueError):
        paired_bootstrap(sa, sb.rename(index={"c0": "other"}), resamples=50, seed=0)
    with pytest.raises(ValueError):
        paired_bootstrap(a, b[:-1], resamples=50, seed=0)


def test_cli_pools_score_files_as_groups(tmp_path):
    files = []
    for s in (1, 2):
        a, b = _losses(n=5, seed=s)
        per_client = {"x": {f"c{i}": v for i, v in enumerate(a)}, "y": {f"c{i}": v for i, v in enumerate(b)}}
        f = tmp_path / f"seed-{s}.json"
        f.write_text(json.dumps({"parts": {"test": {"per_client_log_loss": per_client}}}))
        files.append(f)
    out = tmp_path / "cmp.json"
    main(["--scores", *map(str, files), "--a", "x", "--b", "y", "--resamples", "100", "--seed", "3", "--out", str(out)])
    r = json.loads(out.read_text())
    assert r["clients"] == 10 and set(r["per_group"]) == set(map(str, files))
    assert r["mean"] < 0 and (r["a"], r["b"]) == ("x", "y")
