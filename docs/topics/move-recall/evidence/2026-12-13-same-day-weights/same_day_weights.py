"""Why the shipped refit has w17 = 0, and what it does to same-day reviews.

Exploratory probe of 2026-12-13 (move-recall record, section 7.5). Prints:

1. How many reviews of the refit's training data come less than one day
   after the previous review of the same line.
2. The training loss of the shipped refit with w17 changed, and with
   w17-w19 set to the simulated players' values (the FSRS-6 defaults,
   ``tempo_ml.simulator.memory.fsrs``), first alone and then with the other
   18 weights refitted.
3. The same fit with the simulator's lapse floor added to the fitted model:
   after an Again, stability never falls below 1 day unless it was already
   lower (``FSRSMemory.update``). Fitted twice, from the FSRS-6 defaults and
   with w17-w19 started at 0.
4. With the app's scheduler (``backend.ml_engine.MLEngine``), the next due
   day after a second review on the same day, for the shipped and the
   previous weights.

Inputs: the 2026-12-09 refit's training data, checked against its dataset
manifest; the refit's parameters; ``backend/fitted_global.csv``; the previous
weights from Git (``d64931c~1``). Fit: the refit's own objective, pass arm,
app clock, fit clients of split seed 7, L-BFGS-B from the package.

Usage, from the repository root (about 3 minutes on a laptop CPU):
    PYTHONPATH=ml:. .build/app-env/bin/python \
        docs/topics/move-recall/evidence/2026-12-13-same-day-weights/same_day_weights.py
"""
import hashlib
import json
import random
import subprocess
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from fsrs import Card

import tempo_ml.fsrs.torch_model as TM
import tempo_ml.fsrs.train as T
from tempo_ml.fsrs.model import DEFAULT_PARAMETERS, line_lengths, load_cards
from backend.ml_engine import MLEngine

EXP = Path("ml/experiments/2026-12-09-retrain-revised-rule")
DATA = Path("ml/data/retrain-revised-rule/train")
CPU = torch.device("cpu")
TRUE_SAME_DAY = np.array(DEFAULT_PARAMETERS[17:20], float)


def check_inputs():
    manifest = (EXP / "dataset_MANIFEST.txt").read_text().split("\n")
    checked = 0
    for line in manifest:
        if line.startswith(tuple("0123456789abcdef")) and "/train/" in line:
            digest, name = line.split()
            path = Path("ml") / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise SystemExit(f"{path} differs from the dataset manifest")
            checked += 1
    if checked != 5:
        raise SystemExit(f"expected 5 training files in the dataset manifest, found {checked}")
    return checked


def replay_with_floor(w, t, g, valid):
    """``torch_model.replay`` plus the simulator's lapse floor of 1 day."""
    n, steps = t.shape
    g0 = g[:, 0]
    s = w[(g0 - 1).long()].clamp_min(TM.STABILITY_MIN)
    d = TM.initial_difficulty(w, g0)
    rs, ss = [torch.ones(n, dtype=TM.DTYPE, device=t.device)], [s]
    for k in range(1, steps):
        v, tk, gk = valid[:, k], t[:, k], g[:, k]
        r = TM.forgetting_curve(w, tk, s)
        s_new = torch.where(tk < 1.0, TM.short_term_stability(w, s, gk), TM.next_stability(w, d, s, r, gk))
        s_new = torch.where(gk == 1, torch.minimum(s, s_new.clamp_min(1.0)), s_new)
        d_new = TM.next_difficulty(w, d, gk)
        rs.append(torch.where(v, r, torch.ones_like(r)))
        s, d = torch.where(v, s_new, s), torch.where(v, d_new, d)
        ss.append(s)
    return torch.stack(rs, 1), torch.stack(ss, 1)


def fit_with_bounds(w0, cards, lo, hi):
    saved = T.LOWER_BOUNDS, T.UPPER_BOUNDS
    T.LOWER_BOUNDS, T.UPPER_BOUNDS = lo, hi
    try:
        return T.fit(np.clip(w0, lo, hi), cards, cards.loss_mask, arm="pass", device=CPU)
    finally:
        T.LOWER_BOUNDS, T.UPPER_BOUNDS = saved


def same_day_days(engine, first, n_easy, moves, seeds=20):
    days = []
    for seed in range(seeds):
        random.seed(seed)
        t = datetime(2026, 12, 1, 9, tzinfo=timezone.utc)
        state = json.dumps(Card(due=t).to_dict())
        _, due, state = engine.schedule_review(state, (), t, moves=moves, grade=first)
        for _ in range(n_easy):
            t += timedelta(minutes=30)
            _, due, state = engine.schedule_review(state, (), t, moves=moves, grade="Easy")
        days.append((due - t).days)
    return min(days), max(days)


def main():
    from importlib.metadata import version
    checked = check_inputs()
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    print(f"Run {datetime.now(timezone.utc):%Y-%m-%d} at {head}; fsrs {version('fsrs')}, torch {torch.__version__}, "
          f"numpy {np.__version__}, pandas {pd.__version__}; {checked} training files match the dataset manifest")
    sessions = pd.read_csv(DATA / "sessions.csv")
    reviews = sessions[sessions.review_status != "new"]
    same_day = reviews[np.floor(reviews.t_days + 1e-9) == 0]
    print("1. Same-day reviews in the training data")
    print(f"   {len(same_day)} of {len(reviews)} reviews; by grade "
          f"{same_day.grade.value_counts().sort_index().to_dict()}")

    cards = load_cards(DATA / "sessions.csv", line_lengths(DATA), clock="app")
    parts = T.split_clients(pd.read_csv(DATA / "clients.csv"), 7)
    fit_cards = cards.subset(np.isin(cards.agent, sorted(parts["fit"])))
    refit = np.array(json.loads((EXP / "results/refit/fsrs6_general_parameters.json").read_text())["parameters"])
    loss = T.Objective(fit_cards, fit_cards.loss_mask, "pass", device=CPU)

    print("2. Training loss, model as fitted (no lapse floor)")
    for v in (0.0, 0.1, 0.3, 0.5):
        w = refit.copy(); w[17] = v
        print(f"   refit with w17 = {v}: {loss(w)[0]:.6f}")
    w = refit.copy(); w[17:20] = TRUE_SAME_DAY
    print(f"   refit with w17-w19 = {TRUE_SAME_DAY.round(4).tolist()}: {loss(w)[0]:.6f}")
    lo, hi = np.array(T.LOWER_BOUNDS, float), np.array(T.UPPER_BOUNDS, float)
    lo2, hi2 = lo.copy(), hi.copy(); lo2[17:20] = hi2[17:20] = TRUE_SAME_DAY
    _, info = fit_with_bounds(refit, fit_cards, lo2, hi2)
    print(f"   w17-w19 held at those values, other weights refitted: {info['loss']:.6f}")

    print("3. Same fit with the simulator's lapse floor in the model")
    T.replay = replay_with_floor
    floor_loss = T.Objective(fit_cards, fit_cards.loss_mask, "pass", device=CPU)
    starts = {"FSRS-6 defaults": np.array(DEFAULT_PARAMETERS, float)}
    starts["w17-w19 = 0"] = starts["FSRS-6 defaults"].copy(); starts["w17-w19 = 0"][17:20] = 0.0
    for name, w0 in starts.items():
        w, info = fit_with_bounds(w0, fit_cards, lo, hi)
        print(f"   start {name}: loss {info['loss']:.6f}, converged {info['converged']}, "
              f"w17-w19 {np.round(w[17:20], 3).tolist()}")
    for v in (0.0, 0.25, 0.5425, 1.0):
        ww = w.copy(); ww[17] = v
        print(f"   last fit with w17 = {v}: {floor_loss(ww)[0]:.6f}")

    print("4. App scheduler: next due day after a first review and n Easy reviews on the same day")
    old = subprocess.run(["git", "show", "d64931c~1:backend/fitted_global.csv"],
                         capture_output=True, text=True, check=True).stdout
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as handle:
        handle.write(old)
    engines = {"shipped": MLEngine.from_weights_file("backend/fitted_global.csv"),
               "previous": MLEngine.from_weights_file(handle.name)}
    for moves in (5, 8, 14):
        for first in ("Again", "Good"):
            cells = [f"{name} n={n}: {lo_}-{hi_} d" for name, e in engines.items()
                     for n in (10, 15) for lo_, hi_ in [same_day_days(e, first, n, moves)]]
            print(f"   M={moves:2d} first {first:5s} " + "; ".join(cells))
    Path(handle.name).unlink()


if __name__ == "__main__":
    main()
