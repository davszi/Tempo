import json, random, numpy as np
from pathlib import Path
from tempo_ml.catalog import load_opening_lines
from tempo_ml.simulator import app_load as al
from tempo_ml.simulator.practice import GenerationConfig, build_plans
E = Path("experiments/2026-12-10-review-load"); cfg_all = json.loads((E/"config.json").read_text())
gen = {k: tuple(v) if isinstance(v, list) else v for k, v in cfg_all["generation"].items()}
gen.update(seed=20261111, horizon_days=120, clients_per_archetype=8); cfg = GenerationConfig(**gen)
app = al.load_app_engine(); W = al.load_weights(app, cfg_all["weights"]["shipped"], E)
def go(limit, per_player):
    eng = al.make_engine(app, W, target=0.9, limit_setting=limit, assumed_retry=0.5); rule = al.limit_rule_from(limit)
    plans = build_plans(load_opening_lines(), cfg); out = []
    random.seed(20261111)
    seqs = np.random.SeedSequence([20261111, 1]).spawn(len(plans))
    for i, (p, s) in enumerate(zip(plans, seqs)):
        p.client.retry_chance = 0.5; p.client.limit_rule = rule
        if per_player: random.seed(int(np.random.SeedSequence([20261111, 3, i]).generate_state(1)[0]))
        rows = al.simulate_client_app(p, cfg.horizon_days, eng, budget="unlimited", rng=np.random.default_rng(s), limit_rule=rule)
        out.append((any(l.moves_for(p.side) >= 13 for l in p.repertoire), [r["reviews"] for r in rows]))
    return out
for pp in (False, True):
    a, b = go("shipped", pp), go({"plus_one_from": 13}, pp)
    untouched = [x[1] == y[1] for x, y in zip(a, b) if not x[0]]
    print("per-player fuzz seed" if pp else "one fuzz seed per run", ": untouched players identical", sum(untouched), "of", len(untouched))
