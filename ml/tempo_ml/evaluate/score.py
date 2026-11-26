"""Score saved FSRS-6 weights on a generated dataset against the baselines.

    python -m tempo_ml.evaluate.score --data <generated dir> --weights NAME=PATH [NAME=PATH ...]
        [--holdout <generated dir>] [--seed 7] [--clock {app,exact}] [--out scores.json]

``--data`` is the dataset the weights were fitted on: its clients are split
with ``tempo_ml.fsrs.train.split_clients`` (``--seed``, 7 as in the trainer)
and the ``test`` clients are scored. ``--holdout`` adds a second dataset whose
clients are all scored. Each dataset's horizon comes from its own
``manifest.json``. ``PATH`` is a ``fsrs6_general_parameters.json`` written by
the trainer; its ``recall_means`` sets the link (``line`` unless "one move").

Baselines, on the same reviews as the weights:

- ``defaults``: the FSRS-6 default parameters, link ``line``;
- ``constant``: every review predicted with the fit clients' pass rate;
- ``perfect``: every review predicted with its hidden true pass chance
  (simulator only). Its expected log-loss is the lowest any predictor can
  reach on labels drawn from that chance;
- gap closed: ``(defaults - x) / (defaults - perfect)`` on log-loss; 0 is no
  better than the defaults, 1 reaches the perfect predictor, negative is worse
  than the defaults.

The output also holds each scored set's per-client mean log-loss, the input
of ``tempo_ml.evaluate.compare``. Results tables stay in each experiment.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from ..fsrs.model import DEFAULT_PARAMETERS, Cards, line_lengths, load_cards, predict
from ..fsrs.train import split_clients
from .metrics import Truth, bce, metrics, predicted_pass, score

BASELINES = ("defaults", "constant", "perfect")


@dataclass
class Dataset:
    """A generated dataset, its client split and its hidden truth."""

    path: Path
    cards: Cards
    truth: Truth
    horizon_days: float
    clients: pd.DataFrame
    parts: dict[str, set[str]] = field(default_factory=dict)

    def part(self, name: str) -> Cards:
        """Cards of one split part (``fit``, ``validation``, ``test``) or of ``all`` clients."""
        if name == "all":
            return self.cards
        return self.cards.subset(np.isin(self.cards.agent, sorted(self.parts[name])))

    @property
    def fit_pass_rate(self) -> float:
        """Share of passed tested reviews of the fit clients: the constant baseline."""
        fit = self.part("fit")
        return float(fit.y[fit.loss_mask].mean())


def load_dataset(data_dir: str | Path, seed: int = 7, clock: str = "app") -> Dataset:
    """Load ``sessions.csv``, the truth, the horizon from ``manifest.json`` and the split with ``seed``."""
    data_dir = Path(data_dir)
    cards = load_cards(data_dir / "sessions.csv", line_lengths(data_dir), clock=clock)
    manifest = json.loads((data_dir / "manifest.json").read_text())
    clients = pd.read_csv(data_dir / "clients.csv")
    return Dataset(data_dir, cards, Truth(data_dir), float(manifest["config"]["horizon_days"]), clients,
                   split_clients(clients, seed))


@dataclass
class Weights:
    """A saved FSRS-6 weight set and the link its R uses."""

    parameters: np.ndarray
    link: str
    meta: dict


def load_weights(path: str | Path, link: str | None = None) -> Weights:
    """Read a trainer's ``fsrs6_general_parameters.json``; ``link`` overrides its ``recall_means``."""
    meta = json.loads(Path(path).read_text())
    if link is None:
        link = "move" if meta.get("recall_means") == "one move" else "line"
    return Weights(np.asarray(meta["parameters"], dtype=float), link, meta)


def constant_predictor(cards: Cards, truth: Truth, rate: float) -> dict:
    """Metrics of predicting ``rate`` for every tested review of ``cards``."""
    m = cards.loss_mask
    return metrics(np.full(int(m.sum()), rate), cards.y[m], truth.p_pass[cards.row[m]])


def perfect_predictor(cards: Cards, truth: Truth) -> dict:
    """Metrics of predicting each tested review with its hidden true pass chance."""
    m = cards.loss_mask
    p = truth.p_pass[cards.row[m]]
    return metrics(p, cards.y[m], p)


def baselines(cards: Cards, truth: Truth, horizon_days: float, pass_rate: float) -> dict:
    """The three baselines on ``cards``: FSRS-6 defaults, the constant ``pass_rate`` and the perfect predictor."""
    return {"defaults": score(DEFAULT_PARAMETERS, cards, truth, horizon_days, "line"),
            "constant": constant_predictor(cards, truth, pass_rate),
            "perfect": perfect_predictor(cards, truth)}


def gap_closed(defaults: float, x: float, perfect: float) -> float:
    """Share of the defaults-to-perfect log-loss gap that ``x`` closes: ``(defaults - x) / (defaults - perfect)``."""
    return (defaults - x) / (defaults - perfect)


def per_client_log_loss(w, cards: Cards, link: str = "line") -> pd.Series:
    """Mean log-loss of weights ``w`` over each client's tested reviews, indexed by client."""
    r = np.nan_to_num(predict(np.asarray(w, dtype=float), cards.t, cards.g, cards.valid), nan=1.0)
    p = predicted_pass(r, cards.m_grid(), link)
    m = cards.loss_mask
    agent = np.broadcast_to(cards.agent[:, None], m.shape)[m]
    return pd.Series(bce(p[m], cards.y[m])).groupby(agent).mean()


def score_part(cards: Cards, truth: Truth, horizon_days: float, pass_rate: float,
               weights: dict[str, Weights]) -> dict:
    """Baselines and every weight set on ``cards``, their gap closed and per-client log-loss."""
    scores = baselines(cards, truth, horizon_days, pass_rate)
    clients = {"defaults": per_client_log_loss(DEFAULT_PARAMETERS, cards, "line")}
    for name, wt in weights.items():
        scores[name] = score(wt.parameters, cards, truth, horizon_days, wt.link)
        clients[name] = per_client_log_loss(wt.parameters, cards, wt.link)
    ll = {k: v["log_loss"] for k, v in scores.items()}
    gaps = {k: gap_closed(ll["defaults"], ll[k], ll["perfect"]) for k in ["constant", *weights]}
    return {"clients": int(len(np.unique(cards.agent))), "scores": scores, "gap_closed": gaps,
            "per_client_log_loss": {k: {str(c): float(v) for c, v in s.items()} for k, s in clients.items()}}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, required=True, help="dataset the weights were fitted on; its test clients are scored")
    ap.add_argument("--weights", nargs="+", required=True, metavar="NAME=PATH",
                    help="fsrs6_general_parameters.json files, each with a name")
    ap.add_argument("--holdout", type=Path, help="another dataset, all of whose clients are scored")
    ap.add_argument("--seed", type=int, default=7, help="split seed (the trainer's --seed)")
    ap.add_argument("--clock", choices=("app", "exact"), default="app")
    ap.add_argument("--out", type=Path, help="write the scores here as JSON (default: print)")
    a = ap.parse_args(argv)
    weights = {}
    for item in a.weights:
        name, sep, path = item.partition("=")
        if not sep or not name or name in BASELINES or name in weights:
            ap.error(f"--weights takes distinct NAME=PATH items, not baseline names: {item!r}")
        weights[name] = load_weights(path)
    ds = load_dataset(a.data, a.seed, a.clock)
    rate = ds.fit_pass_rate
    out = {"data": str(a.data), "seed": a.seed, "clock": a.clock, "fit_pass_rate": rate,
           "weights": {k: {"path": item.partition("=")[2], "link": w.link}
                       for (k, w), item in zip(weights.items(), a.weights)},
           "parts": {"test": score_part(ds.part("test"), ds.truth, ds.horizon_days, rate, weights)}}
    if a.holdout:
        hold = load_dataset(a.holdout, a.seed, a.clock)
        out["holdout"] = str(a.holdout)
        out["parts"]["holdout"] = score_part(hold.cards, hold.truth, hold.horizon_days, rate, weights)
    text = json.dumps(out, indent=2) + "\n"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
