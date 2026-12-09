#!/bin/bash
# The whole experiment on a local CPU. Run from ml/ at the commit named in the
# record:
#     PY=../.build/app-env/bin/python bash experiments/2026-12-09-retrain-revised-rule/run.sh
# A second data seed (attempt 2): SEED=20261121 before the command reads
# config-20261121.json and config-holdout-20261121.json and writes under
# results/seed-20261121/; without SEED the paths of attempt 1 are unchanged.
set -euo pipefail

E=experiments/2026-12-09-retrain-revised-rule
SEED=${SEED:-}
if [ -z "$SEED" ]; then
  C=$E/config.json; H=$E/config-holdout.json
  R=$E/results; D=data/retrain-revised-rule; MAN=$E/dataset_MANIFEST.txt
else
  C=$E/config-$SEED.json; H=$E/config-holdout-$SEED.json
  R=$E/results/seed-$SEED; D=data/retrain-revised-rule/seed-$SEED; MAN=$E/dataset_MANIFEST-seed-$SEED.txt
fi
PY=${PY:-python}
export PYTHONHASHSEED=0 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
# The run counts only from a clean, committed tree (docs/development/ml.md, "Source pin").
if [ -n "$(git status --porcelain -- . ../backend/tempo_demo.sqlite ":!$E/results" ":!$E/dataset_MANIFEST*.txt")" ]; then
  echo "uncommitted or untracked changes under ml/ or in the catalog" >&2; exit 1
fi
# The pin must stay on a branch that is never rewritten (same section).
git merge-base --is-ancestor HEAD origin/main || { echo "HEAD is not on origin/main" >&2; exit 1; }
mkdir -p $R/logs
echo "host $(hostname)  start $(date -u +%FT%TZ)  commit $(git rev-parse HEAD)"
$PY -c "import torch, numpy, fsrs, importlib.metadata as m; print('torch', torch.__version__, 'numpy', numpy.__version__, 'py-fsrs', m.version('fsrs'))"
$PY -m pytest -q 2>&1 | tee $R/logs/pytest.log | tail -1

$PY -m tempo_ml.simulator.generate --out $D/train --config $C > $R/logs/generate-train.log
$PY -m tempo_ml.simulator.generate --out $D/holdout --config $H > $R/logs/generate-holdout.log
# Dataset hashes in sha256sum format (docs/development/ml.md, "Dataset manifests").
$PY -c 'import json, pathlib, sys
for d in map(pathlib.Path, sys.argv[1:]):
    for name, digest in sorted(json.loads((d / "manifest.json").read_text())["outputs"].items()):
        print(f"{digest}  {d / name}")' $D/train $D/holdout > $MAN

$PY -m tempo_ml.fsrs.train --data $D/train --out $R/refit --arm pass --device cpu --no-personalise \
    > $R/logs/train-refit.log 2>&1

$PY -m tempo_ml.evaluate.score --data $D/train --holdout $D/holdout \
    --weights shipped=experiments/2026-11-16-move-recall/results/seed-20261111/A1c-pass/fsrs6_general_parameters.json \
              refit=$R/refit/fsrs6_general_parameters.json \
    --out $R/scores.json
for part in test holdout; do
  $PY -m tempo_ml.evaluate.compare --scores $R/scores.json --a shipped --b refit --part $part \
      --resamples 2000 --seed 20261209 --out $R/shipped-vs-refit-$part.json
done
echo "end $(date -u +%FT%TZ)"
