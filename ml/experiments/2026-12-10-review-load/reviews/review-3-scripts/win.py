import pandas as pd, numpy as np, sys
from pathlib import Path
D = Path(sys.argv[1]); base = D/"seed-20261111/unlimited/random/r2-0.5"
tot = {}
for arm in ["shipped","target-0.85","target-0.8","limit-plus-one","refit"]:
    d = pd.read_csv(base/arm/"days.csv")
    d["block"] = d.day//30
    b = d.groupby("block").apply(lambda g: g.reviews.sum()/g.active.sum())
    print(arm, " ".join(f"{x:.2f}" for x in b.values))
    for H in (90,180,270,360):
        tot[(arm,H)] = d[d.day<H].groupby("agent_name").reviews.sum()
for arm in ["target-0.85","target-0.8","refit","limit-plus-one"]:
    print(arm, "paired mean % change in total reviews by horizon:",
          {H: round(float((100*(tot[(arm,H)]/tot[("shipped",H)]-1)).mean()),1) for H in (90,180,270,360)},
          "ratio of totals %:", {H: round(float(100*(tot[(arm,H)].sum()/tot[("shipped",H)].sum()-1)),1) for H in (180,360)})
