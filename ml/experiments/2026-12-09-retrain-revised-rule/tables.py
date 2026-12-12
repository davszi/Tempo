"""Tables of this experiment: pass rate by line length and the intervals.

    python experiments/2026-12-09-retrain-revised-rule/tables.py [SEED]      (from ml/, after run.sh)

Writes results/tables.json and results/tables.md, or with a SEED, as
``run.sh`` takes it, the same files under results/seed-SEED/. By length: for the test
and the hold-out clients, the observed pass rate of tested Repeating reviews,
the mean hidden true pass chance and the mean pass chance each weight set
predicts, for M = 5 to 12 and 13 or more (as Figure 4 of the 2026-11-16
experiment). Intervals: the decay w20 of each weight set and the days until
per-move recall falls to R*(M) at stability S = 10 days.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

E = Path(__file__).resolve().parent
sys.path.insert(0, str(E.parents[1]))  # ml/, so the script also runs as a file

from tempo_ml.evaluate.metrics import predicted_pass  # noqa: E402
from tempo_ml.evaluate.score import load_dataset, load_weights  # noqa: E402
from tempo_ml.fsrs.model import predict  # noqa: E402
from tempo_ml.pass_chance import per_move_target  # noqa: E402

DATA = E.parents[1] / "data" / "retrain-revised-rule"
RESULTS = E / "results"
SHIPPED = E.parent / "2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json"
TOP = 13  # lengths of 13 or more share one row
S_DAYS = 10.0
INTERVAL_MOVES = (5, 8, 9, 14, 18)


def by_length(cards, truth, weights) -> dict:
    m = cards.loss_mask
    lengths = np.minimum(cards.m_grid()[m], TOP)
    rows = {}
    pred = {}
    for name, w in weights.items():
        r = np.nan_to_num(predict(w.parameters, cards.t, cards.g, cards.valid), nan=1.0)
        pred[name] = predicted_pass(r, cards.m_grid(), w.link)[m]
    y = cards.y[m]
    true = truth.p_pass[cards.row[m]]
    for b in sorted(set(lengths.tolist())):
        sel = lengths == b
        rows[str(int(b))] = {"reviews": int(sel.sum()), "observed": float(y[sel].mean()),
                             "true": float(true[sel].mean()),
                             **{k: float(v[sel].mean()) for k, v in pred.items()}}
    return rows


def interval_days(w20: float, target: float, s: float = S_DAYS) -> float:
    """Days until recall falls to ``target`` at stability ``s`` under FSRS-6 decay ``w20``."""
    return s * (target ** (-1 / w20) - 1) / (0.9 ** (-1 / w20) - 1)


def main(seed: str | None = None) -> None:
    data, results = (DATA, RESULTS) if seed is None else (DATA / f"seed-{seed}", RESULTS / f"seed-{seed}")
    weights = {"shipped": load_weights(SHIPPED), "refit": load_weights(results / "refit/fsrs6_general_parameters.json")}
    out = {"by_length": {}, "intervals": {}}
    train = load_dataset(data / "train")
    hold = load_dataset(data / "holdout")
    out["by_length"]["test"] = by_length(train.part("test"), train.truth, weights)
    out["by_length"]["holdout"] = by_length(hold.part("all"), hold.truth, weights)
    for name, w in weights.items():
        w20 = float(w.parameters[20])
        out["intervals"][name] = {"w20": w20, **{str(mv): interval_days(w20, per_move_target(mv))
                                                 for mv in INTERVAL_MOVES}}
    (results / "tables.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    md = ["# Tables (written by tables.py)", ""]
    for part, rows in out["by_length"].items():
        md += [f"## Pass rate by player moves M, {part} clients", "",
               "| M | reviews | observed | true | shipped | refit |", "|---|---|---|---|---|---|"]
        for b, v in rows.items():
            label = f"{b}+" if int(b) == TOP else b
            md.append(f"| {label} | {v['reviews']:,} | {v['observed']:.3f} | {v['true']:.3f} "
                      f"| {v['shipped']:.3f} | {v['refit']:.3f} |")
        md.append("")
    md += [f"## Days until per-move recall falls to R*(M), stability {S_DAYS:g} days", "",
           "| weights | w20 | " + " | ".join(f"M = {mv}" for mv in INTERVAL_MOVES) + " |",
           "|---|---|" + "---|" * len(INTERVAL_MOVES)]
    for name, v in out["intervals"].items():
        md.append(f"| {name} | {v['w20']:.4f} | " + " | ".join(f"{v[str(mv)]:.2f}" for mv in INTERVAL_MOVES) + " |")
    (results / "tables.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
