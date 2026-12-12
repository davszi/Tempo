import pandas as pd, numpy as np, sys
from pathlib import Path
D = Path(sys.argv[1])
arms = ["shipped","target-0.85","target-0.8","limit-plus-one","refit"]
for seed in sys.argv[2].split(","):
  for budget in sys.argv[3].split(","):
    for sess in ("random","fixed"):
      ref = None
      for r2 in ("0.3","0.5","0.7"):
        for arm in arms:
            p = D/f"seed-{seed}"/budget/sess/f"r2-{r2}"/arm/"days.csv"
            if not (p.parent/"manifest.json").exists(): continue
            d = pd.read_csv(p)
            key = d[["agent_name","day","active","learned"]]
            same = "ref" if ref is None else bool(key.equals(ref))
            if ref is None: ref = key
            bad_pred = int((d.pred_n != d.reviews - d.first_reviews).sum())
            ag = int((d.again != d.again_shipped).sum())
            ag_gt = int((d.again > d.again_shipped).sum())
            ovd = d.loc[d.active==1,"overdue"].sum()
            bh = d.budget_hit.sum()
            print(seed,budget,sess,r2,arm,"active/learned same:",same,"pred_n!=:",bad_pred,"again!=shipped rows:",ag,"again>shipped:",ag_gt,
                  "overdue(active):",ovd,"budget_hit:",bh,"readiness NaN:",int(d.readiness.isna().sum()),
                  "short:",round(d.short_interval.sum()/d.reviews.sum(),3))
