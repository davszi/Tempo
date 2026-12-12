"""Two probes that shaped the measures before any result (record, "Attempts").

    PYTHONPATH=. python experiments/2026-12-10-review-load/probes.py calibration > experiments/2026-12-10-review-load/probes/calibration.txt
    PYTHONPATH=. python experiments/2026-12-10-review-load/probes.py learning-day > experiments/2026-12-10-review-load/probes/learning-day.txt

Run from ml/. Both run 180 days with a new uniform session time each day, the settings they
were first run with before the experiment moved to 360 days and two session-time worlds.
``calibration``: 30 players per archetype, seed 20261111, true r2 0.5, no daily budget, shipped arm; at each review after the first, the app's own per-move recall against its
target R*(M), split by lateness and by the interval the target asked for. ``learning-day``: the
full shipped run of the same seed; the day each player had learned the whole repertoire.
"""

from __future__ import annotations

import json
import random
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from tempo_ml.catalog import load_opening_lines
from tempo_ml.simulator import app_load as al
from tempo_ml.simulator.practice import GenerationConfig, build_plans

E = Path(__file__).resolve().parent
SEED, R2 = 20261111, 0.5


def _setup(clients_per_archetype: int | None):
    cfg_all = json.loads((E / "config.json").read_text(encoding="utf-8"))
    gen = {k: tuple(v) if isinstance(v, list) else v for k, v in cfg_all["generation"].items()}
    gen["seed"] = SEED
    gen["horizon_days"] = 180
    if clients_per_archetype:
        gen["clients_per_archetype"] = clients_per_archetype
    cfg = GenerationConfig(**gen)
    app = al.load_app_engine()
    arm = cfg_all["arms"]["shipped"]
    weights = al.load_weights(app, cfg_all["weights"][arm["weights"]], E)
    engine = al.make_engine(app, weights, target=arm["target"], limit_setting=arm["limit"],
                            assumed_retry=cfg_all["app_assumed_retry"])
    plans = build_plans(load_opening_lines(), cfg)
    for plan in plans:
        plan.client.retry_chance = R2
    random.seed(SEED)
    policy = cfg_all["app_policy"]
    return cfg, engine, plans, policy


def calibration() -> None:
    cfg, engine, plans, policy = _setup(30)
    rec = []
    for plan, seq in zip(plans, np.random.SeedSequence([SEED, 1]).spawn(len(plans))):
        client, schedule = plan.client, engine.schedule_review
        seen = {}

        def review(spec, t, _review=client.review):
            out = _review(spec, t)
            seen["true"] = out.retrievability
            return out

        def schedule_review(state, attempts, now, *, moves, grade=None, _schedule=schedule):
            _, recall = engine.memory(state, now)
            if recall is not None:  # the app has no memory of a line before its first review
                card = json.loads(state)
                stability = engine.stability_days(state)
                rec.append({"moves": moves, "app": recall, "true": seen["true"],
                            "target": engine.target_recall(moves), "again": grade == "Again",
                            "late": al.to_day(now) - al.to_day(datetime.fromisoformat(card["due"])),
                            "ideal": al.target_interval_days(engine, stability, moves)})
            return _schedule(state, attempts, now, moves=moves, grade=grade)

        client.review = review
        engine.schedule_review = schedule_review
        al.simulate_client_app(plan, cfg.horizon_days, engine, budget="unlimited",
                               rng=np.random.default_rng(seq), session_start=tuple(policy["session_start"]),
                               gap_minutes=policy["session_gap_minutes"])
        engine.schedule_review = schedule
    d = pd.DataFrame(rec)
    print(f"later reviews {len(d)}; app recall {d.app.mean():.3f}, target {d.target.mean():.3f}, "
          f"true recall {d.true.mean():.3f}, Again {d.again.mean():.3f}")
    # "late" is measured from the due time; "ideal" is the interval the target asked for when the line
    # was last scheduled.
    # "Under a day late" includes the wait until the next session when it starts earlier in the day
    # than the line fell due; "a day or more late" includes skipped days and such waits.
    groups = {
        "under a day late, target >= 1.5 d": (d.late < 1.0) & (d.ideal >= 1.5),
        "under a day late, target < 1.5 d": (d.late < 1.0) & (d.ideal < 1.5),
        "a day or more late": d.late >= 1.0,
    }
    for name, m in groups.items():
        print(f"  {name:36s} share {m.mean():.3f}  app {d.app[m].mean():.3f}  target {d.target[m].mean():.3f}  "
              f"true {d.true[m].mean():.3f}  Again {d.again[m].mean():.3f}")
    for lo, hi in ((2, 8), (9, 12), (13, 10**9)):
        m = d.moves.between(lo, hi)
        print(f"  moves {lo}-{hi if hi < 10**9 else '+'}: reviews {m.sum()}, target interval < 1.5 d "
              f"{(d.ideal[m] < 1.5).mean():.3f}, Again {d.again[m].mean():.3f}")


def learning_day() -> None:
    cfg, engine, plans, policy = _setup(None)
    days = []
    for plan, seq in zip(plans, np.random.SeedSequence([SEED, 1]).spawn(len(plans))):
        rows = al.simulate_client_app(plan, cfg.horizon_days, engine, budget="unlimited",
                                      rng=np.random.default_rng(seq),
                                      session_start=tuple(policy["session_start"]),
                                      gap_minutes=policy["session_gap_minutes"])
        done = [r["day"] for r in rows if r["learned"] == len(plan.repertoire)]
        days.append(done[0] if done else None)
    s = pd.Series(days, dtype="float")
    print(f"players {len(s)}; whole repertoire learned by: median day {s.median():.0f}, latest day "
          f"{s.max():.0f}, never {s.isna().sum()}")


if __name__ == "__main__":
    {"calibration": calibration, "learning-day": learning_day}[sys.argv[1]]()
