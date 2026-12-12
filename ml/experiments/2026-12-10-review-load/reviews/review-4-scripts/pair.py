"""Pairing checks on the real catalog, small config."""
import json, sys, csv, random
from pathlib import Path
import pandas as pd
sys.path.insert(0, ".")
import tempo_ml.simulator.app_load as al
from tempo_ml.catalog import load_opening_lines
from tempo_ml.simulator.practice import GenerationConfig, build_plans

S = Path(sys.argv[1]); mode = sys.argv[2]  # "fixed" (current code) or "old" (one seed per run)
cfg = json.load(open("experiments/2026-12-10-review-load/config.json"))
cfg["generation"]["clients_per_archetype"] = 10
cfg["generation"]["horizon_days"] = 120
cfg["weights"] = {k: str((Path("experiments/2026-12-10-review-load") / v).resolve()) for k, v in cfg["weights"].items()}
cp = S / f"cfg-{mode}.json"; cp.write_text(json.dumps(cfg))

if mode == "old":   # emulate the pre-fix behaviour: Python's random seeded once per run, shared by players
    real_seed = random.seed
    state = {"n": 0}
    class R:
        def seed(self, x):
            if state["n"] == 0: real_seed(12345)
            state["n"] += 1
    al.random = R()

seed = 20261111
for arm in ("shipped", "limit-plus-one"):
    if mode == "old": state = {"n": 0}; al.random.seed.__func__  # reset
    if mode == "old":
        state["n"] = 0
    al.run(cp, arm, 0.5, "unlimited", seed, S / mode / arm, session="random")
a = pd.read_csv(S / mode / "shipped" / "days.csv"); b = pd.read_csv(S / mode / "limit-plus-one" / "days.csv")
lines = load_opening_lines()
gen = {k: tuple(v) if isinstance(v, list) else v for k, v in cfg["generation"].items()}; gen["seed"] = seed
plans = build_plans(lines, GenerationConfig(**gen))
long = {p.client.name for p in plans if any(ol.moves_for(p.side) >= 13 for ol in p.repertoire)}
same = diff = 0; dl = []
for name, ga in a.groupby("agent_name"):
    gb = b[b.agent_name == name]
    eq = ga.reset_index(drop=True).equals(gb.reset_index(drop=True))
    if name in long: dl.append((name, ga.reviews.sum(), gb.reviews.sum(), eq))
    else: same += eq; diff += (not eq)
print(mode, "players without 13+ lines: identical", same, "differ", diff)
print(mode, "players with 13+ lines (name, shipped reviews, plus-one reviews, identical):", dl)
