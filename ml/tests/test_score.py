"""Scoring saved weights against the baselines: ``tempo_ml.evaluate.score``."""

import json

import numpy as np
import pytest

from tempo_ml.evaluate.score import (Weights, baselines, gap_closed, load_dataset, load_weights, main,
                                     per_client_log_loss, score_part)
from tempo_ml.fsrs.model import DEFAULT_PARAMETERS


@pytest.fixture(scope="module")
def ds(tiny_dataset):
    return load_dataset(tiny_dataset)


def test_gap_closed_arithmetic():
    assert gap_closed(0.8, 0.7, 0.6) == pytest.approx(0.5)
    assert gap_closed(0.8, 0.8, 0.6) == 0.0
    assert gap_closed(0.8, 0.6, 0.6) == 1.0
    assert gap_closed(0.8, 0.9, 0.6) == pytest.approx(-0.5)


def test_dataset_split_horizon_and_parts(ds, tiny_dataset):
    manifest = json.loads((tiny_dataset / "manifest.json").read_text())
    assert ds.horizon_days == manifest["config"]["horizon_days"] == 120
    assert {k: len(v) for k, v in ds.parts.items()} == {"fit": 21, "validation": 3, "test": 6}
    test = ds.part("test")
    assert set(np.unique(test.agent)) == ds.parts["test"]
    assert ds.part("all") is ds.cards


def test_constant_baseline_is_the_fit_pass_rate(ds):
    fit = ds.part("fit")
    rate = ds.fit_pass_rate
    assert rate == pytest.approx(fit.y[fit.loss_mask].mean())
    assert 0 < rate < 1
    b = baselines(ds.part("test"), ds.truth, ds.horizon_days, rate)
    assert b["constant"]["mean_predicted"] == pytest.approx(rate)
    assert b["constant"]["reviews"] == b["defaults"]["reviews"] == b["perfect"]["reviews"]


def test_perfect_predictor_has_the_lowest_log_loss(ds):
    for part in ("test", "all"):
        c = ds.part(part)
        assert (c.y[c.loss_mask] == 0).sum() >= 5  # enough failures for the comparison to mean something
        b = baselines(ds.part(part), ds.truth, ds.horizon_days, ds.fit_pass_rate)
        assert b["perfect"]["log_loss"] < b["defaults"]["log_loss"]
        assert b["perfect"]["log_loss"] < b["constant"]["log_loss"]
        assert b["perfect"]["rmse_vs_truth"] == 0.0


def test_perfect_predictor_lowest_in_expectation():
    """Labels drawn from a known chance: predicting that chance beats shifted predictions."""
    from tempo_ml.evaluate.metrics import bce

    rng = np.random.default_rng(0)
    p = rng.uniform(0.5, 0.99, 200_000)
    y = (rng.random(p.size) < p).astype(float)
    truth = bce(p, y).mean()
    for other in (np.full(p.size, y.mean()), np.clip(p + 0.05, 0, 1), p ** 2):
        assert truth < bce(other, y).mean()


def test_defaults_as_weights_close_no_gap(ds, tmp_path):
    w = Weights(DEFAULT_PARAMETERS.copy(), "line", {})
    out = score_part(ds.part("test"), ds.truth, ds.horizon_days, ds.fit_pass_rate, {"d": w})
    assert out["gap_closed"]["d"] == pytest.approx(0.0, abs=1e-12)
    assert out["scores"]["d"]["log_loss"] == out["scores"]["defaults"]["log_loss"]
    assert set(out["per_client_log_loss"]["d"]) == ds.parts["test"]
    pc = per_client_log_loss(DEFAULT_PARAMETERS, ds.part("test"))
    assert out["per_client_log_loss"]["defaults"] == pytest.approx(pc.to_dict())


def test_load_weights_link(tmp_path):
    f = tmp_path / "p.json"
    f.write_text(json.dumps({"parameters": DEFAULT_PARAMETERS.tolist(), "recall_means": "one move"}))
    assert load_weights(f).link == "move"
    assert load_weights(f, link="line").link == "line"
    f.write_text(json.dumps({"parameters": DEFAULT_PARAMETERS.tolist()}))
    assert load_weights(f).link == "line"


def test_cli_scores_test_and_holdout(tiny_dataset, tmp_path):
    f = tmp_path / "p.json"
    f.write_text(json.dumps({"parameters": DEFAULT_PARAMETERS.tolist(), "recall_means": "the line"}))
    out = tmp_path / "scores.json"
    main(["--data", str(tiny_dataset), "--weights", f"mine={f}", "--holdout", str(tiny_dataset), "--out", str(out)])
    s = json.loads(out.read_text())
    assert set(s["parts"]) == {"test", "holdout"}
    assert s["parts"]["holdout"]["clients"] == 30 and s["parts"]["test"]["clients"] == 6
    assert set(s["parts"]["test"]["scores"]) == {"defaults", "constant", "perfect", "mine"}
    with pytest.raises(SystemExit):
        main(["--data", str(tiny_dataset), "--weights", f"perfect={f}"])
