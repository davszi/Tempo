import json, sys, itertools
from pathlib import Path
sys.path.insert(0, ".")
import tempo_ml.simulator.app_load as al
S = Path(sys.argv[1]); E = Path("experiments/2026-12-10-review-load")
cfg = json.load(open(E / "config.json"))
cfg["generation"].update(clients_per_archetype=2, horizon_days=200)
cfg["weights"] = {k: str((E / v).resolve()) for k, v in cfg["weights"].items()}
cfg["bootstrap"]["resamples"] = 200
cp = S / "mini-config.json"; cp.write_text(json.dumps(cfg))
for s, b, t, r, a in itertools.product(cfg["seeds"], cfg["budgets"], cfg["session_worlds"], cfg["r2_worlds"], cfg["arms"]):
    al.run(cp, a, r, b, s, S / "mini" / f"seed-{s}" / b / t / f"r2-{r}" / a, session=t)
print("done")
