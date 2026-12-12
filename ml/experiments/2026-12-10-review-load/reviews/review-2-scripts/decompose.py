"""Decompose the calibration probe: target-interval class x lateness source."""
import json, math, sys
from datetime import datetime
import numpy as np, pandas as pd
sys.path.insert(0, "experiments/2026-12-10-review-load")
import probes as P
from tempo_ml.simulator import app_load as al

cfg, engine, plans, policy = P._setup(30)
rec = []
for pi, (plan, seq) in enumerate(zip(plans, np.random.SeedSequence([P.SEED, 1]).spawn(len(plans)))):
    client, schedule = plan.client, engine.schedule_review
    seen = {}
    def review(spec, t, _review=client.review):
        out = _review(spec, t); seen["true"] = out.retrievability; return out
    def schedule_review(state, attempts, now, *, moves, grade=None, _schedule=schedule):
        _, recall = engine.memory(state, now)
        card = json.loads(state)
        if recall is not None:
            s = engine.stability_days(state)
            last = al.to_day(datetime.fromisoformat(card["last_review"]))
            due = al.to_day(datetime.fromisoformat(card["due"]))
            rec.append(dict(p=pi, moves=moves, app=recall, true=seen["true"], again=grade=="Again",
                            now=al.to_day(now), due=due, last=last,
                            ideal=al.target_interval_days(engine, s, moves)))
        res = _schedule(state, attempts, now, moves=moves, grade=grade)
        return res
    client.review = review; engine.schedule_review = schedule_review
    rows = al.simulate_client_app(plan, cfg.horizon_days, engine, budget="unlimited",
        rng=np.random.default_rng(seq), session_start=tuple(policy["session_start"]),
        gap_minutes=policy["session_gap_minutes"])
    engine.schedule_review = schedule
    act = [r["active"] for r in rows]
    for r in rec:
        if r["p"] == pi and "skip" not in r:
            d0, d1 = math.floor(r["due"]), math.floor(r["now"])
            r["skip"] = any(act[d] == 0 for d in range(max(d0,0), d1))
d = pd.DataFrame(rec)
d["late"] = d.now - d.due
d["sched"] = d.due - d.last
d["elapsed"] = d.now - d.last
d["cls"] = pd.cut(d.ideal, [0, 0.5, 1.0, 1.5, 1e9], right=False, labels=["<0.5", "0.5-1", "1-1.5", ">=1.5"])
d["src"] = np.where(d.skip, "skipped a day", np.where(d.late >= 1.0, "late>=1d, no skip", np.where(d.late > 0.05, "waited <1d (time of day)", "served at due")))
print("reviews", len(d))
print(d.groupby("cls", observed=True).agg(share=("app", lambda x: len(x)/len(d)), ideal=("ideal","mean"), sched=("sched","mean"), elapsed=("elapsed","mean"), app=("app","mean"), true=("true","mean"), again=("again","mean")).round(3))
print(d.groupby(["cls","src"], observed=True).agg(n=("app","size"), elapsed=("elapsed","mean"), app=("app","mean"), again=("again","mean")).round(3))
print("late>=1 share", (d.late>=1).mean().round(3), " of which no skipped day", ((d.late>=1)&~d.skip).sum()/(d.late>=1).sum())
print("on time (late<1) share", (d.late<1).mean().round(3), "; of them waited >0.05 d:", ((d.late<1)&(d.late>0.05)).sum()/(d.late<1).sum())
for lo, hi in ((2,8),(9,12),(13,999)):
    m = d.moves.between(lo,hi)
    print(f"moves {lo}-{hi}: ideal<1.0 {(d.ideal[m]<1).mean():.3f}  ideal<1.5 {(d.ideal[m]<1.5).mean():.3f}")
