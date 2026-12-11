"""Does test_players_an_arm_cannot_affect_stay_identical catch a run-wide (shared) fuzz stream?"""
import sys, random, json
from pathlib import Path
sys.path.insert(0, "."); sys.path.insert(0, "tests")
import tempo_ml.simulator.app_load as al
from conftest import write_tiny_catalog
real_seed = random.seed
class R:  # old behaviour: seed once per run, every later player shares the stream
    first = True
    def seed(self, x):
        if R.first: real_seed(5); R.first = False
al.random = R()
tmp = Path(sys.argv[1]); tmp.mkdir(parents=True, exist_ok=True)
cat = write_tiny_catalog(tmp / "catalog.sqlite") if not (tmp / "catalog.sqlite").exists() else tmp / "catalog.sqlite"
SH = (0.212, 1.2931, 2.01454, 9.681611, 6.175234, 0.754793, 3.315901, 0.001, 1.598997, 0.163431,
      1.084093, 4.525247, 0.022574, 0.089338, 3.72068, 0.535142, 1.89156, 0.37429, 0.115077, 0.061497, 0.119761)
w = tmp / "w.csv"; w.write_text(",".join(f"w{i}" for i in range(21)) + "\n" + ",".join(map(str, SH)) + "\n")
cfg = {"generation": {"clients_per_archetype": 4, "horizon_days": 120, "min_moves": 2},
       "app_policy": {"session_start": [0.3, 0.7], "session_gap_minutes": 1.0}, "seeds": [5],
       "weights": {"shipped": str(w)},
       "arms": {"shipped": {"target": 0.9, "limit": "shipped", "weights": "shipped"},
                "limit-plus-one": {"target": 0.9, "limit": {"plus_one_from": 13}, "weights": "shipped"}},
       "app_assumed_retry": 0.5, "r2_worlds": [0.5], "budgets": ["unlimited"], "session_worlds": ["random", "fixed"]}
c = tmp / "config.json"; c.write_text(json.dumps(cfg))
out = {}
for arm in cfg["arms"]:
    R.first = True
    al.run(c, arm, 0.5, "unlimited", 5, tmp / arm, cat)
    out[arm] = (tmp / arm / "days.csv").read_text()
print("identical under the shared-stream mutation:", out["shipped"] == out["limit-plus-one"])
