import pandas as pd, numpy as np, sys
from pathlib import Path
D = Path(sys.argv[1]); out = []
for seed in ("20261111","20261121"):
  for sess in ("random","fixed"):
    for r2 in ("0.3","0.5","0.7"):
      b = D/f"seed-{seed}/unlimited/{sess}/r2-{r2}"
      s = pd.read_csv(b/"shipped/days.csv", usecols=["agent_name","reviews","reviews_13"])
      l = pd.read_csv(b/"limit-plus-one/days.csv", usecols=["agent_name","reviews"])
      gs = s.groupby("agent_name"); has = gs.reviews_13.sum() > 0
      ts, tl = gs.reviews.sum()[~has], l.groupby("agent_name").reviews.sum()[~has]
      out.append((seed, sess, r2, int((~has).sum()), round(float((100*(tl/ts-1)).mean()),2), round(float(100*(tl.sum()/ts.sum()-1)),2)))
for o in out: print(*o)
a = np.array([o[4] for o in out]); r = np.array([o[5] for o in out])
print("untouched players, mean over 12 worlds: mean-of-ratios %.2f, ratio-of-totals %.2f" % (a.mean(), r.mean()))
