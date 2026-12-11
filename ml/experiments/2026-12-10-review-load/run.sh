#!/bin/bash
# The whole experiment on a local CPU. Run from ml/ at the commit named in the record:
#     PY=../.build/app-env/bin/python bash experiments/2026-12-10-review-load/run.sh
# Every setting is in config.json; this script only loops over the arms, r2 worlds,
# budgets, session-time worlds and seeds it lists, four runs at a time. HEAD must be
# committed and pushed: the run refuses a commit that is not on origin/main.
set -euo pipefail

E=experiments/2026-12-10-review-load
C=$E/config.json; R=$E/results; D=data/review-load
PY=${PY:-python}
export PYTHONHASHSEED=0
# The run counts only from a clean, committed tree (docs/development/ml.md, "Source pin"): the
# simulator, the app's engine and shipped weights it loads, and the catalog.
if [ -n "$(git status --porcelain -- . ../backend/ml_engine.py ../backend/fitted_global.csv \
    ../backend/tempo_demo.sqlite ":!$R" ":!$E/dataset_MANIFEST.txt")" ]; then
  echo "uncommitted or untracked changes under ml/ or in the app files the run loads" >&2; exit 1
fi
# The pin must stay on a branch that is never rewritten (same section).
git merge-base --is-ancestor HEAD origin/main || { echo "HEAD is not on origin/main" >&2; exit 1; }
# The manifest collects every run under $D, so the run starts from no data.
[ ! -e $D ] || { echo "$D exists: move or remove it first" >&2; exit 1; }
mkdir -p $R/logs
# Start and end times go to the log: the running total needs the wall time.
echo "host $(hostname)  start $(date -u +%FT%TZ)  commit $(git rev-parse HEAD)" | tee $R/logs/wall-time.log
$PY -c "import numpy, pandas, matplotlib, importlib.metadata as m; print('numpy', numpy.__version__, 'pandas', pandas.__version__, 'matplotlib', matplotlib.__version__, 'py-fsrs', m.version('fsrs'))" | tee $R/logs/versions.log
$PY -m pytest -q 2>&1 | tee $R/logs/pytest.log | tail -1

# One line per run: seed budget session r2 arm.
$PY -c 'import json, sys
c = json.load(open(sys.argv[1]))
for s in c["seeds"]:
    for b in c["budgets"]:
        for t in c["session_worlds"]:
            for r in c["r2_worlds"]:
                for a in c["arms"]:
                    print(s, b, t, r, a)' $C > $R/logs/runs.txt
export PY C D R
# Four runs at a time; xargs exits nonzero if any run fails.
xargs -P 4 -n 5 sh -c '"$PY" -m tempo_ml.simulator.app_load --config "$C" --seed "$1" --budget "$2" \
    --session "$3" --r2 "$4" --arm "$5" --out "$D/seed-$1/$2/$3/r2-$4/$5" \
    > "$R/logs/run-$1-$2-$3-$4-$5.log" 2>&1' sh < $R/logs/runs.txt
# Dataset hashes in sha256sum format (docs/development/ml.md, "Dataset manifests").
$PY -c 'import json, pathlib, sys
for m in sorted(pathlib.Path(sys.argv[1]).rglob("manifest.json")):
    for name, digest in sorted(json.loads(m.read_text())["outputs"].items()):
        print(f"{digest}  {m.parent / name}")' $D > $E/dataset_MANIFEST.txt

$PY $E/summarise.py $C $D $R
echo "end $(date -u +%FT%TZ)" | tee -a $R/logs/wall-time.log
