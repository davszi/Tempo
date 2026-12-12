import json, random
from datetime import timedelta
import numpy as np
from tempo_ml.simulator import app_load as al
app = al.load_app_engine()
for arm in ("shipped","target-0.8","limit-plus-one","refit"):
    cfg = json.load(open("experiments/2026-12-10-review-load/config.json"))
    a = cfg["arms"][arm]
    w = al.load_weights(app, cfg["weights"][a["weights"]], al.Path("experiments/2026-12-10-review-load"))
    eng = al.make_engine(app, w, target=a["target"], limit_setting=a["limit"], assumed_retry=0.5)
    rng = np.random.default_rng(1); random.seed(1)
    n = bad = mism_short = 0; maxdev=0
    for i in range(20000):
        moves = int(rng.integers(2, 20))
        due0, state = eng.initial_schedule(al.to_datetime(0.5))
        t = 1.0 + rng.random()
        k = int(rng.integers(1, 6))
        for j in range(k):
            g = ["Again","Hard","Good","Easy"][int(rng.integers(0,4))]
            _, due, state = eng.schedule_review(state, (), al.to_datetime(t), moves=moves, grade=g)
            s = eng.stability_days(state)
            ivl = al.to_day(due) - t
            tgt = al.target_interval_days(eng, s, moves)
            # py-fsrs own pre-rounding interval
            sch = eng.scheduler_for(moves)
            raw = (s / sch._FACTOR) * (sch.desired_retention ** (1 / sch._DECAY) - 1)
            maxdev = max(maxdev, abs(raw - tgt))
            exp = min(max(round(raw), 1), sch.maximum_interval)
            n += 1
            if exp < 2.5:
                if abs(ivl - exp) > 1e-6: bad += 1
            # short classification: scheduled later than target <=> tgt<1 ?
            if (tgt < 1.0) != (ivl > tgt + 1e-9) and exp < 2.5:
                mism_short += 1
            t += ivl + rng.random()*3
    print(arm, "n", n, "max |raw-target_interval_days|", maxdev, "unfuzzed interval mismatches", bad, "short-vs-later mismatches", mism_short)
