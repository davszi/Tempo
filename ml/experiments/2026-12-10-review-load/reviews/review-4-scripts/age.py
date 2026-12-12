"""Line-age measures: edge alignment of reviews vs line-days, and readiness weighting."""
import json, sys, random
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
import tempo_ml.simulator.app_load as al
from tempo_ml.catalog import load_opening_lines
from tempo_ml.simulator.practice import GenerationConfig, build_plans
E = Path("experiments/2026-12-10-review-load")
cfg = json.load(open(E / "config.json")); seed = 20261121
gen = {k: tuple(v) if isinstance(v, list) else v for k, v in cfg["generation"].items()}
gen.update(seed=seed, clients_per_archetype=int(sys.argv[2]), horizon_days=360)
app = al.load_app_engine()
w = al.load_weights(app, cfg["weights"]["shipped"], E)
eng = al.make_engine(app, w, target=float(sys.argv[3]), limit_setting="shipped", assumed_retry=0.5)
plans = build_plans(load_opening_lines(), GenerationConfig(**gen))
seqs = np.random.SeedSequence([seed, 1]).spawn(len(plans))
AG = [a for a, _, _ in al.AGES]
tot = {k: {a: 0 for a in AG} for k in ("rev_cur", "rev_dayend", "ld")}
mism = nrev = 0; rd = []
for i, (p, s) in enumerate(zip(plans, seqs)):
    for pl in [p]:
        p.client.retry_chance = 0.5
    learned = {}
    orig = p.client.learn
    def learn(spec, t, _o=orig):
        learned[spec.line_id] = t; return _o(spec, t)
    p.client.learn = learn
    revs = []
    random.seed(al.player_fuzz_seed(seed, i))
    rows = al.simulate_client_app(p, 360, eng, budget="unlimited", rng=np.random.default_rng(s),
        session=sys.argv[1], session_rng=np.random.default_rng(np.random.SeedSequence([seed, 4, i])),
        on_review=lambda lid, t, g, d: revs.append((lid, t)))
    for lid, t in revs:
        cur = al._age(t - learned[lid]); de = al._age(np.floor(t) + 1.0 - learned[lid])
        tot["rev_cur"][cur] += 1; tot["rev_dayend"][de] += 1; mism += cur != de; nrev += 1
    for r in rows:
        for a in AG: tot["ld"][a] += r[f"linedays_age{a}"]
    ready = [r["readiness"] for r in rows if r["readiness"] != ""]
    lw = sum(sum(r[f"ready_age{a}"] for a in AG) for r in rows) / sum(r["learned"] for r in rows)
    rd.append((np.mean(ready), lw))
print(sys.argv[1], "target", sys.argv[3], "players", len(plans), "reviews", nrev,
      f"review bucket != line-day bucket: {mism} ({100*mism/nrev:.2f}%)")
for a in AG:
    print(f"  age {a}: reviews/line/30d current {30*tot['rev_cur'][a]/tot['ld'][a]:.3f}  day-end-aligned {30*tot['rev_dayend'][a]/tot['ld'][a]:.3f}")
rd = np.array(rd)
print(f"  readiness day-mean {100*rd[:,0].mean():.2f}% vs line-day-weighted {100*rd[:,1].mean():.2f}%  (max player gap {100*np.abs(rd[:,0]-rd[:,1]).max():.2f} pts)")
