import pandas as pd, numpy as np, sys
from pathlib import Path
base = Path(sys.argv[1])/"seed-20261111/unlimited/random/r2-0.5"
s = pd.read_csv(base/"shipped/days.csv"); l = pd.read_csv(base/"limit-plus-one/days.csv")
gs, gl = s.groupby("agent_name"), l.groupby("agent_name")
has13 = (gs.reviews_13.sum() > 0)
for name, m in (("with 13+ lines", has13), ("without", ~has13)):
    ts, tl = gs.reviews.sum()[m], gl.reviews.sum()[m]
    print(name, int(m.sum()), "players; mean paired %:", round(float((100*(tl/ts-1)).mean()),2),
          "ratio of totals %:", round(float(100*(tl.sum()/ts.sum()-1)),2),
          "13+ reviews shipped/plus1:", int(gs.reviews_13.sum()[m].sum()), int(gl.reviews_13.sum()[m].sum()),
          "short-bucket reviews 2_8:", int(gs.reviews_2_8.sum()[m].sum()), int(gl.reviews_2_8.sum()[m].sum()))
# Jensen check: shipped vs refit-like noise: compare shipped to itself? compare target-0.85 r2 world pairs not possible; use two seeds? skip
