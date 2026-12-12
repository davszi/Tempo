import pandas as pd, numpy as np, sys
from pathlib import Path
base = Path(sys.argv[1])/"seed-20261111/unlimited/random/r2-0.5"
s = pd.read_csv(base/"shipped/days.csv"); l = pd.read_csv(base/"limit-plus-one/days.csv")
order = list(dict.fromkeys(s.agent_name))  # run order
gs, gl = s.groupby("agent_name", sort=False), l.groupby("agent_name", sort=False)
has13 = (gs.reviews_13.sum() > 0).reindex(order)
first13 = next(i for i, n in enumerate(order) if has13[n])
ts, tl = gs.reviews.sum().reindex(order), gl.reviews.sum().reindex(order)
ident = [(s[s.agent_name==n][["reviews","again","readiness"]].values == l[l.agent_name==n][["reviews","again","readiness"]].values).all() for n in order[:first13+3]]
print("has13 first 6:", [bool(has13[n]) for n in order[:6]]); print("first player with a 13+ line at position", first13, "; players before it identical day by day:", all(ident[:first13]), "; positions after:", ident[first13:])
m = ~has13
d = (100*(tl/ts-1))[m].values
rng = np.random.default_rng(1); bs = d[rng.integers(0,len(d),(2000,len(d)))].mean(1)
print("untouched players", m.sum(), "mean paired pct %.2f, 95%% CI %.2f to %.2f, sd %.1f" % (d.mean(), *np.percentile(bs,[2.5,97.5]), d.std()))
print("players after first13 without 13+: identical totals share", float((tl[m]==ts[m]).mean()))
