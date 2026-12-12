# Lessons from the first three experiments and the site refactor

## 1. Scope and ownership

This record holds the facts behind the [lessons page](index.md): what went
wrong in the three experiments under `ml/experiments/` and in the topic
records up to 2026-11-26, why each failure made the owner clean up after it,
and the rule that prevents it next time. It is written for contributors,
people and agents, who run experiments or edit records and pages.

It names roles, not people: the **experiment author** runs an experiment and
writes its record; the **page author** writes a topic page and its record;
the **coordinator** assigns and merges page work; the **owner** decides.

| Item | Owner |
|---|---|
| Each experiment's results, attempts and pins | Its own record, `ml/experiments/<folder>/<folder>.md` (named `SUMMARY.md` until 2026-11-26) |
| Needs seen but not built, each with its decision | [Capability map, "Seen but not built"](../../CAPABILITY_MAP.md#seen-but-not-built) |
| The dated step-back review and the record fixes | [Worklog](../../worklog.md), entries of 2026-11-26 |
| Routes to open work | [`docs/open/OPEN.md`](../../open/OPEN.md) |
| Which failures this page shows, the counts below, the four lessons and what the refactor changed | this record |

Written on 2026-11-26 from the repository at `eb06693`. It reads files and
Git history only: no experiment, simulator run, training or test was run for
it. Every count below was made with the command or file named beside it.
Where it repeats a finding of the step-back review, it was checked again
against the files; corrections to that review are listed in section 10.

**Updated on 2026-11-26 at `860e1f2`**, after the experiments refactor
that section 8 describes was approved by the owner and merged. The counts
of sections 2 to 7 stay as they were at `eb06693`; where a fact has changed
since, a dated note under it says what changed and in which commit. The
four lessons the owner wants every contributor to understand are in
[section 11](#11-four-lessons).

**Cost.** The owner's time spent on cleanup was never recorded, so it is
**not measured**. This record counts what had to be redone or corrected,
not minutes.

Kit rules are cited at the kit version the project pins, `v6.5.0`
(`.docs-kit` submodule), by their GitHub address under
`https://github.com/davszi/documentation-kit/blob/v6.5.0/`.

## 2. At a glance

Five kinds of failure, each seen more than once:

| Failure | 2026-11-13 experiment | 2026-11-14 experiment | 2026-11-16 experiment | Topic records |
|---|---|---|---|---|
| Same code written again (section 3) | two scorers and a table writer | py-fsrs fit, scorer, paired bootstrap, table writer | py-fsrs fit; scorer, paired bootstrap and table writer in `compare.py` | does not apply |
| Uncommitted code, scattered settings (section 4) | 866-line `code.diff` on `09f8a22` | ran on uncommitted changes; pin named only as "this experiment's landing commit" | 2,160-line `code.diff` on `b854419`; settings in four places | does not apply |
| One number in many places (section 5) | not counted | 0.6084 typed by hand 26 times in 8 files | not counted | 161 line-number citations in the three study records |
| Records drifted from the code (section 6) | does not apply | does not apply | does not apply | 6 contradictions in 8 records and a misplaced README, each 9 to 10 days |
| Bookkeeping missing or wrong (section 7) | no running totals; stale "Reproduce" | no running totals; reversed sign legend | running totals stop at attempt 4 of 7 | does not apply |

The three hand-written dataset manifests use three formats (section 7.4).

## 3. The same code written again

Kit rule: [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives):
"When a second user appears, move the code before adding the second import.
From a finished experiment, copy it into the tooling tree instead." The rule
arrived with kit 5.0.0, which the project adopted on 2026-11-15 (`5e709b8`).
The 2026-11-16 experiment landed on 2026-11-17 (`54446db`), after the
adoption.

### 3.1 The py-fsrs fit, three copies

| Copy | Lines | State |
|---|---|---|
| `ml/ml_1000bots/fit_global.py` | 85 | last at `825e9d8` (2026-11-13); removed in `ea3d01d` (2026-11-14); `git show 825e9d8:ml/ml_1000bots/fit_global.py \| wc -l` |
| [`2026-11-14-fsrs-memory/train_pyfsrs.py`](../../../ml/experiments/2026-11-14-fsrs-memory/train_pyfsrs.py) | 110 | finished experiment |
| [`2026-11-16-move-recall/train_pyfsrs.py`](../../../ml/experiments/2026-11-16-move-recall/train_pyfsrs.py) | 90 | finished experiment |

The two kept copies differ in 72 lines (`diff` of the two files, lines
marked `<` or `>`). The differences change behaviour, not only wording:

- clock: the 11-14 copy stamps each review at `floor(day)` (line 43) and adds
  `calendar_cards()` (lines 47–54) to score on both clocks; the 11-16 copy
  stamps the exact day (line 36) and scores on the app clock only;
- hidden truth: `truth.p_clean` (11-14, line 87) against `truth.p_pass`
  (11-16, line 68);
- the 11-16 copy loads line lengths (`line_lengths`, line 59) and writes the
  split into its metrics (line 76).

The package trainer already does the rest of the work both copies repeat:
[`ml/tempo_ml/fsrs/train.py`](../../../ml/tempo_ml/fsrs/train.py) lines
215–311 load the cards, read the horizon, split the clients, score the test
part and write the metrics; only the fitting call differs. The py-fsrs
`Optimizer` is installed only by the `test` extra
([`ml/pyproject.toml`](../../../ml/pyproject.toml), line 15, at `eb06693`).

Since `d615ed6` (2026-11-26) the package does the fit itself:
`python -m tempo_ml.fsrs.train --trainer pyfsrs`, and `fsrs[optimizer]` is
in the `train` extra as well (`ml/pyproject.toml`, line 15). The two copies
stay in their finished experiments (section 8).

Cost: attempt 1 of the 2026-11-16 run failed with
`ModuleNotFoundError: No module named 'tempo_ml'` because the copied script
runs as a file
([move-recall record, Attempts, row 1](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#attempts));
attempt 2 failed because the `optimizer` extra's `tqdm` was missing (row 2).

### 3.2 Scoring saved weights, four scorers

| Experiment | Scorer | Lines |
|---|---|---|
| 2026-11-13 | [`holdout_benchmark.py`](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/holdout_benchmark.py), [`compare_v1.py`](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/compare_v1.py) | 75, 48 |
| 2026-11-14 | [`score_all.py`](../../../ml/experiments/2026-11-14-fsrs-memory/score_all.py) | 92 |
| 2026-11-16 | [`compare.py`](../../../ml/experiments/2026-11-16-move-recall/compare.py) | 169 |

Line counts with `wc -l`. The same idioms are typed again in each:

- the horizon read from the dataset's `manifest.json`: 6 copies in the
  experiment scripts (`grep -rn horizon_days ml/experiments --include=*.py`)
  and one in the package, `train.py` line 218;
- the client split followed by a subset of the cards: 5 experiment scripts
  call `split_clients` and subset by its parts (`compare_v1.py` 39–40,
  `score_all.py` 68 with 39, both `train_pyfsrs.py`, `compare.py` 67–68);
  the package does it once, `train.py` lines 221–222.

[`ml/tempo_ml/evaluate/metrics.py`](../../../ml/tempo_ml/evaluate/metrics.py)
already holds part of a shared scorer (`score`, `metrics`, `bce`,
`predicted_pass`, `Truth`).

### 3.3 The paired bootstrap, two statistics under one name

| | 2026-11-14 `score_all.py` | 2026-11-16 `compare.py` |
|---|---|---|
| Where | function `paired`, lines 44–56 | lines 42, 59 and 115–128; "paired bootstrap" in its `PLAN.md`, line 80 |
| Statistic | review-weighted mean gain: per resample, sum of loss differences over resampled clients divided by their review count | mean of per-client loss differences, pooled over three seeds |
| Resamples, seed | 1,000, seed 0 | 2,000, seed 20261116 |
| Sign | gain = loss of the second-named weights minus loss of the first-named | change = loss of arm b minus loss of arm a |

No test in `ml/tests/` covers either (`grep -rln bootstrap ml/tests ml/tempo_ml`
finds nothing). The two intervals are therefore not comparable across the
two experiments.

### 3.4 Results tables, three writers

[`benchmark_data.py`](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/benchmark_data.py)
(147 lines), [`tables.py`](../../../ml/experiments/2026-11-14-fsrs-memory/tables.py)
(40 lines) and lines 134–164 of `compare.py`. The 2026-11-14 writer printed
a reversed legend (section 7.2).

## 4. Runs on uncommitted code and scattered settings

Kit rule: [Numbers and staleness](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#numbers-and-staleness).
A source pin stands for the producing code only when "the run started from a
clean tree" and "the experiment directory records the pin, the command and
the identities of the inputs". Uncommitted code "is kept in the experiment
directory as a diff against the commit the run started from". The kit
therefore allows a `code.diff`; what cost cleanup here is its size and reach,
and the missing pin and settings.

### 4.1 Size of the uncommitted change against the experiment's own scripts

| Experiment | Started from | Uncommitted package change | Experiment's own scripts |
|---|---|---|---|
| 2026-11-13 | `09f8a22` | [`code.diff`](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/code.diff): 866 lines, 7 files, 436 added and 138 removed lines (574 changed) | 270 lines: `benchmark_data.py` 147, `holdout_benchmark.py` 75, `compare_v1.py` 48 |
| 2026-11-14 | `825e9d8` | not kept as a diff; landed with the results in `ea3d01d`: 11 files in `ml/tempo_ml`, `ml/configs`, `ml/tests`, 258 added and 6 removed lines (264 changed) | 242 lines: `train_pyfsrs.py` 110, `score_all.py` 92, `tables.py` 40 |
| 2026-11-16 | `b854419` | [`code.diff`](../../../ml/experiments/2026-11-16-move-recall/code.diff): 2,160 lines, 25 files (3 new, 3 deleted), 907 added and 540 removed lines (1,447 changed) | 259 lines: `compare.py` 169, `train_pyfsrs.py` 90 |

Counts: `wc -l`; changed lines are the `+` and `-` lines inside the diff
hunks (`awk` over each `code.diff`, headers excluded); the 2026-11-14 change
is `git show --numstat ea3d01d` restricted to those three folders. The
2026-11-13 diff is written against the earlier layout
`ml/ml_300bots/ml_engine/` (its `diff --git` headers).

In all three experiments the package change was larger than the
experiment's own scripts.

### 4.2 What the 2026-11-16 diff reached

The diff deletes the multiplicative memory model
(`ml/tempo_ml/simulator/memory/multiplicative.py`) and its two configs, and
edits `ml/configs/fsrs-memory.json` and `fsrs-memory-holdout.json` (it
removes `"memory": "fsrs"`, `code.diff` lines 1–24). Those two configs are
the inputs of the finished 2026-11-14 experiment
([its record, Inputs](../../../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md#inputs-code-and-environment)).
The change landed in `54446db` (2026-11-17).

### 4.3 Pins

- 2026-11-13: data from `09f8a22` plus `code.diff`; the "Reproduce" section
  names no source commit for training (section 7.3).
- 2026-11-14: "Source: this experiment's landing commit"
  ([record, Inputs](../../../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md#inputs-code-and-environment)).
  That commit is `ea3d01d` (`git log --diff-filter=A` on its record, then
  named `SUMMARY.md`);
  the record never writes the hash.
- 2026-11-16: `b854419` plus `code.diff`
  ([record, Source and environment](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#source-and-environment)).

Corrected on 2026-11-26 (`7605e78`): the 2026-11-14 record's
[Corrections](../../../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md#corrections)
name its pin `ea3d01d`, and the 2026-11-13 record's
[Corrections](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md#corrections)
name `825e9d8` for training and `09f8a22` with `code.diff` for the data.

### 4.4 Settings of the 2026-11-16 run, four places

- `ml/configs/fsrs-memory.json` and `fsrs-memory-holdout.json`, shared with
  the 2026-11-14 experiment and outside the experiment folder;
- [`run.sbatch`](../../../ml/experiments/2026-11-16-move-recall/run.sbatch)
  line 29, the training seeds 20261111, 20261121, 20261131 passed as
  `--seed`, and line 34, `--horizon-days 60` for the reduced data;
- `run.sbatch` line 28, the hold-out seeds 20261112, 20261122, 20261132,
  each the training seed plus one;
- the split seed 7, hard-coded in `compare.py` line 67 and the default of
  `train.py --seed`.

No experiment folder holds a copy of its config (`ls ml/experiments/*/`).

## 5. One number in many places, and line-number citations

Kit rules: [Rendered pages are for people](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rendered-pages-are-for-people-records-stay-markdown)
("their overlap is expected, not duplication to remove"; "a page never adds
a rule, number or limit its record lacks") and
[Generated figures](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/site/authoring.md#generated-figures)
("A figure generator reads tracked data, asserts the values its page
states"). A page repeating its record is sanctioned; the copies below go
further.

### 5.1 One result, 0.6084

0.6084 is the test log-loss of arm A1c in the 2026-11-14 experiment
([`results/tables.md`](../../../ml/experiments/2026-11-14-fsrs-memory/results/tables.md),
line 12). Occurrences of the string, per tracked file at `eb06693`
(`git grep -l` then `grep -o … | wc -l`):

| File | Kind | Occurrences |
|---|---|---|
| `ml/experiments/2026-11-14-fsrs-memory/SUMMARY.md` | experiment record | 1 |
| `docs/topics/study-fsrs-memory/study-fsrs-memory.md` | study record | 4 |
| `docs/topics/fsrs-training/fsrs-training.md` | topic record | 2 |
| `docs/topics/study-fsrs-memory/figures.py` | page generator | 10 |
| `docs/topics/study-fsrs-memory/build_page.py` | page generator | 3 |
| `docs/topics/fsrs-training/build_page.py` | page generator | 2 |
| `docs/topics/fsrs-training/index.md.tmpl` | page template | 3 |
| `docs/open/neural-fsrs-weights.md` | open-work note | 1 |
| **8 hand-edited files** | | **26** |
| `docs/worklog.md` | dated entries, never edited | 4 |
| `results/tables.md`, `results/binary.log` | run output | 1 each |
| `study-fsrs-memory/index.md`, `fsrs-training/index.md` | generated pages | 20, 7 |

The header of `figures.py` says: "Every value drawn is copied from
study-fsrs-memory.md in this folder". A change to the number needs 26 hand
edits in 8 files, and no check compares them.

At `860e1f2` (same count): the study record is deleted and its 4
occurrences are in the experiment record `2026-11-14-fsrs-memory.md`,
which also replaced the single one of `SUMMARY.md`. 7 hand-edited files hold
the number 25 times. The generator and template copies (`figures.py` 10,
the two `build_page.py` 3 and 2, `index.md.tmpl` 3) are unchanged: the
refactor did not cover them, and `figures.py` now says its values are
"copied from the experiment record". This failure is still open.

### 5.2 Citations by line number

The three study records cite other files by line number: 54 times in
`study-move-recall.md`, 59 in `study-fsrs-memory.md` and 48 in
`study-multiplicative-memory.md`, 161 in all (pattern `line N` or
`lines N–M`, each checked to follow a file or record name).
`study-move-recall.md` names `SUMMARY.md` 26 times.

Some are already wrong. `study-multiplicative-memory.md` (added in
`e5d9945`) cites the synthetic-clients record by line at its lines 20, 68,
71, 73 and 267: lines 194, 228, 243 and 266–268. Those lines held the cited
text at `54446db`; `84f8ac6` rewrote that record on the same day, and at
`eb06693` line 194 is blank, line 228 is about a cap and line 243 about
`TraitDistribution`. The cited factor 5.08 is now on line 366.

No kit rule forbids a line-number citation; nothing checks one either.
The [records format rule](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#format)
asks to "preserve anchors referenced by other documents", which a section
link uses and a line number does not.

Since `11e06f3` (2026-11-26) the three study records are deleted, and the
facts only they held moved into the experiment records, which cite
sections, table rows and result keys. The five stale citations went with
the deleted record. The three experiment records hold two `line N`
references, both in the 2026-11-14 correction note and both to code
(`tables.py` line 27, `score_all.py` line 81).

## 6. Records that drifted from the code

Kit rule: [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology):
"Keep code, owning documentation, tests and worklog in the same logical
deliverable commit."

| What changed | Code commit | What the records still said | Fixed in |
|---|---|---|---|
| `backend/fitted_global.csv` became the per-move A1c-pass fit of seed 20261111 | `fd3fe89`, 2026-11-17 | line-level or older weights, in the move-recall, session-grading and FSRS-training records | `27cb846`, `a0dc611`, `cae7222`, 2026-11-26 |
| Repeating shows the right move after each of the first four mistakes (`REVIEW_HINT_LIMIT = 4`) | `42a6810`, 2026-11-17 | a hint after the first mistake and a relearn choice after the second (App & Practice); 2- and 4-attempt prompts (session grading, section 4.2) | `0ac006f`, `a0dc611`, 2026-11-26 |
| Hosting keeps the database with Litestream; no persistent volume | `b76e12d`, 2026-11-17 | "the persistent volume" (project context) | `05e8641`, 2026-11-26 |
| The decided grading rule implemented in app and simulator | `52e9535`, 2026-11-16 | "not yet implemented" (review dataset record) | `27a0013`, 2026-11-26 |
| The multiplicative configs removed | `54446db`, 2026-11-17 | the removed configs (synthetic-clients record, section 9) | `84f8ac6`, 2026-11-26 |
| The app passes empty learning and relearning steps (`backend/ml_engine.py` lines 89, 98) | `41f1cb0`, 2026-11-16 | "does not set custom learning steps", true when written in `5e709b8` (system-architecture record) | `0e17d17`, 2026-11-26 |
| A `README.md` below the root | `deploy/README.md` added in `b76e12d`, 2026-11-17 | against [README is the bounded exception](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#readme-is-the-bounded-exception) | moved to `docs/development/deploy.md` in `fcb6f40`, 2026-11-26 |

Sources: the removed lines of each fixing commit (`git show <commit>`) and
the worklog entries of 2026-11-26. For the hint row, `7b4643f` (2026-11-17)
updated one bullet of the App & Practice record; its other passages and the
session-grading record kept the old behaviour until 2026-11-26.

Six contradictions in eight records (move recall, session grading, FSRS
training, App & Practice, project context, review dataset, synthetic
clients, system architecture), plus one misplaced file. Each lasted 9 or 10
days, from the code commit to the fix, and was found by the record checks
of the 2026-11-25/26 site refactor, not by the commit that changed the
code.

## 7. Bookkeeping missing or wrong

### 7.1 Running totals

Kit rule: [Show the total](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/experiments/workflow.md#show-the-total),
added in kit 5.0.0 (adopted 2026-11-15).

- 2026-11-13 and 2026-11-14: no running totals; both ran before the rule.
- 2026-11-16: totals after attempts 1 to 4, none after attempts 5 to 7
  ([record, Attempts](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#attempts)).
  Each says "the person's minutes not recorded".

Since `7605e78` (2026-11-26) a correction note in the 2026-11-16 record
says what is known of attempts 5 to 7, without adding totals; the new
experiment convention asks for a total after every attempt
([ML guide, New experiments](../../development/ml.md#new-experiments)).

### 7.2 A reversed sign legend

[`tables.py`](../../../ml/experiments/2026-11-14-fsrs-memory/tables.py)
line 27 prints "positive = the second-named weights are better". The row
key is `f"{b} vs {x}"` and the call `paired(cards, truth, W[x], W[b])`
([`score_all.py`](../../../ml/experiments/2026-11-14-fsrs-memory/score_all.py)
line 81); `paired` returns loss of its third argument minus loss of its
fourth (lines 47–56). A positive gain therefore means the **first-named**
weights are better. Example, [`results/tables.md`](../../../ml/experiments/2026-11-14-fsrs-memory/results/tables.md):
"A1 vs default +0.1171" (line 19), while A1's test log-loss 0.7135 (line 11)
is lower, so better, than the defaults' 0.8307 (line 10). The legend appears
four times in `tables.md` (one per client set and clock). The numbers are
right; only the sentence is wrong.

Since `7605e78` (2026-11-26) the 2026-11-14 record's
[Corrections](../../../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md#corrections)
explain the reversed legend; `tables.py` and `results/tables.md` are
unchanged. The package's `tempo_ml.evaluate.compare` names its estimator:
mean of per-client log-loss differences b − a, negative favours b.

### 7.3 A "Reproduce" section that no longer runs

The [2026-11-13 record, Reproduce](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md#reproduce)
runs training "in the current layout" with `--target pass` and
`--target true`, and points to `ml/configs/multiplicative-memory.json`.
`54446db` replaced `--target` with `--arm` and removed both multiplicative
configs. The section names no source commit for training.

Since `7605e78` (2026-11-26) the 2026-11-13 record's Corrections say what
reproduces the run as recorded: the data from `09f8a22` with `code.diff`,
training and scoring in a checkout of `825e9d8`.

### 7.4 Dataset manifests in three formats

Kit rule: Numbers and staleness: when data stays outside Git, the record
says "how to check they are the same files, for example by hash".

| Experiment | Lines | Hash line format |
|---|---|---|
| [2026-11-13](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/dataset_MANIFEST.txt) | 46 | `clients.csv  33,699 bytes  sha256 b2d6c15b…` |
| [2026-11-14](../../../ml/experiments/2026-11-14-fsrs-memory/dataset_MANIFEST.txt) | 36 | `sha256 7cf532d4…  clients.csv` |
| [2026-11-16](../../../ml/experiments/2026-11-16-move-recall/dataset_MANIFEST.txt) | 94 | `a7968783…  clients.csv` |

All three are written by hand. The generator already writes every output's
SHA-256 to `manifest.json`
([`ml/tempo_ml/simulator/generate.py`](../../../ml/tempo_ml/simulator/generate.py),
lines 52–58 and 158–164). None of the three can be checked with one
standard command.

Since `22ecadc` (2026-11-26) a new experiment writes its manifest in
`sha256sum` format from `manifest.json` and checks copies with
`sha256sum -c` ([ML guide, Dataset manifests](../../development/ml.md#dataset-manifests));
the three finished manifests keep their formats.

### 7.5 Reproduction from a pin, by hand three times

- 2026-11-13: regenerated byte for byte from `09f8a22` plus `code.diff`
  ([dataset manifest](../../../ml/experiments/2026-11-13-fsrs-synthetic-v2/dataset_MANIFEST.txt), lines 9–12);
- 2026-11-14: a clean checkout of `825e9d8` with the changes
  ([record, Inputs](../../../ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md#inputs-code-and-environment));
- 2026-11-16: attempts 5 and 6
  ([record, Attempts](../../../ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md#attempts)).

No script for these checks was kept.

### 7.6 Compute was not the cost

2026-11-13: generation 4.4 s and 1.1 s, A2 183 s, B2 418 s on a laptop.
2026-11-14: "about 10 minutes on one machine" planned; A1c 412 s, B1 322 s,
A1 219 s on an Apple M4. 2026-11-16: one A100 for 47 min 12 s, 0.8 of the
agreed 3 A100-hours. Failures: B2 (11-13) and A1c (11-14) stopped at the
300-iteration limit; the 2026-11-16 run failed twice on cluster setup
(section 3.1). Sources: each record's Inputs or Source section and Attempts.

## 8. Proposed scope of the experiments refactor

**Done.** The owner approved this scope on 2026-11-26, and both parts were
merged into `site-refactor` the same day. The heading keeps its name so
that links to it keep working; the scope below is what was proposed, and
section 8.1 is what was built. Sources: the worklog entry "Refactor the
experiments: one record per study, shared code once" (2026-11-26), the
commits named, and [`docs/development/ml.md`](../../development/ml.md).
Experiments stay under `ml/experiments/` (the owner's decision of
2026-11-26, in the ML guide).

The scope as proposed:

1. **One record per study.** Rename each `SUMMARY.md` to `<folder-name>.md`;
   move facts that exist only in `docs/topics/study-*/study-*.md` into it;
   delete the three study records; each study topic folder keeps only its
   page, with `page_only` naming the experiment record; replace line-number
   citations with section links.
2. **Shared code once, in the package, with tests.** `tempo_ml.fsrs.train`
   gains `--trainer pyfsrs`, and `fsrs[optimizer]` moves to the `train`
   extra; new `tempo_ml/evaluate/score.py` and `tempo_ml/evaluate/compare.py`.
   Tables stay per experiment. Finished experiments keep their copies and
   pins.
3. **Manifests** in `sha256sum` format, checked with `sha256sum -c`.
4. **New experiments**: a committed pin, the experiment's own `config.json`,
   reproduction commands and running totals in the record, no `code.diff`.
5. **Correction notes on finished records, results untouched.**
6. **Open, not part of this refactor**: the cluster copy and whether
   datasets stay outside Git.

### 8.1 What was built

| Part | Commits | What changed | Where |
|---|---|---|---|
| A, records | `11e06f3`, `7605e78`; merged in `95dac7c` | Each `SUMMARY.md` renamed to `<folder>.md`, now the one record of its study; the study records' own facts moved into a section "Page figures and number sources" that cites sections, table rows and result keys; the three study records deleted (recoverable at `ee92f03`); the `study-*-record` pages now show the experiment records; each study page declares `page_only`. Correction notes: 2026-11-14 pin `ea3d01d` and the reversed legend; 2026-11-13 reproduction from `825e9d8` and `09f8a22` with `code.diff`; 2026-11-16 what is known of attempts 5 to 7 | `ml/experiments/*/<folder>.md`, section "Corrections" or the correction note; `docs/site/site.toml` |
| B, code | `d615ed6`; merged in `860e1f2` | `tempo_ml.fsrs.train --trainer pyfsrs` (py-fsrs `Optimizer`, arm `line`, the trainer's own load, split, score and write); `tempo_ml/evaluate/score.py` (dataset and split, weights, defaults, constant and perfect-predictor baselines, gap closed, per-client log-loss) and `tempo_ml/evaluate/compare.py` (one paired bootstrap: mean of per-client log-loss differences b − a, negative favours b), each with a CLI; `fsrs[optimizer]` also in the `train` extra; `tests/conftest.py` shares a tiny dataset | `ml/tempo_ml/fsrs/train.py`, `ml/tempo_ml/evaluate/`, `ml/tests/test_score.py`, `ml/tests/test_compare.py` |
| B, docs | `22ecadc`; merged in `860e1f2` | The new-experiment convention and the manifest commands; the capability map moves the three built needs to Capabilities and records the owner's decision on each other row | [ML guide, New experiments](../../development/ml.md#new-experiments), [Dataset manifests](../../development/ml.md#dataset-manifests), [capability map](../../CAPABILITY_MAP.md#capabilities) |

Tests: `ml` pytest 73 before and 91 after (`d615ed6` message: "91 passed
(73 before)"; 18 new). Rerun for this record on 2026-11-26 at `860e1f2`
(section 12).

Equivalence, as recorded in the worklog entry and the `d615ed6` message
(not rerun for this record):

- On a tiny generated dataset, `--trainer pyfsrs` and the 2026-11-16
  `train_pyfsrs.py` gave the same parameters, split and test metrics.
- `gap_closed` reproduces the 16 gap-closed values stored in the 2026-11-16
  `scores.json`; the coordinator rechecked A1 and A1c.
- The bootstrap could not be checked against the recorded intervals: no
  per-client losses were retained.

Still open, not part of this refactor, each routed in
[`docs/open/OPEN.md`](../../open/OPEN.md): the 3.1 GB copy of the
2026-11-16 run on the cluster, and whether generated datasets stay outside
Git. Also not covered: page generators that type numbers by hand (section
5.1) and a shared results-table writer, which the capability map keeps as
seen, not built.

Tree before and after, as built at `860e1f2` (abridged; checked with `ls`):

```text
BEFORE (eb06693)
docs/topics/study-*/{index.md, study-*.md}       study record restates SUMMARY
ml/experiments/<date>-<name>/{SUMMARY.md, PLAN.md, *.py (own fit and scoring copies),
    code.diff, run.sbatch, dataset_MANIFEST.txt, results/}
ml/tempo_ml/evaluate/{days.py, metrics.py}

AFTER (860e1f2)
docs/topics/study-*/index.md                       page_only, names the experiment record
ml/experiments/<date>-<name>/<date>-<name>.md       the one study record, with Corrections
ml/experiments/<date>-<name>/…                      finished: scripts, code.diff, pins unchanged
ml/tempo_ml/fsrs/train.py                           --trainer {shared,pyfsrs}
ml/tempo_ml/evaluate/{days.py, metrics.py, score.py, compare.py}
ml/tests/{conftest.py, test_score.py, test_compare.py, …}
ml/experiments/<next>/{<next>.md, PLAN.md, config.json, run.sh, dataset_MANIFEST.txt, results/}
                                                    convention in docs/development/ml.md; no such folder yet
```

The study page of 2026-11-14 keeps its generators `build_page.py` and
`figures.py` in its topic folder.

## 9. Checklist

Eight checks at three moments. Each names the failure it prevents, the rule
it applies and, since 2026-11-26, the tool or convention that now exists.

**Before the next experiment runs**

1. Search the package and the capability map before writing a script; when
   a second user appears, move the code first (section 3;
   [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives),
   [Name the need first](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#name-the-need-first)).
   Tools: `python -m tempo_ml.fsrs.train --trainer pyfsrs`,
   `python -m tempo_ml.evaluate.score`, `python -m tempo_ml.evaluate.compare`
   ([ML guide](../../development/ml.md)).
2. Commit the producing code, then write the commit hash in the record
   (sections 4.1 and 4.3;
   [Numbers and staleness](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#numbers-and-staleness)).
   Convention: [New experiments](../../development/ml.md#new-experiments),
   "Source pin", no `code.diff`.
3. Keep every setting in one `config.json` in the experiment folder, and
   never edit a config or module that a finished experiment names; add a
   new one (sections 4.2 and 4.4). Convention: New experiments, "Settings".

**At each attempt**

4. Add the running-total line, with the person's minutes or "not recorded"
   (section 7.1;
   [Show the total](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/experiments/workflow.md#show-the-total)).
   Convention: New experiments, "Running totals".
5. Check that each table's legend matches the sign the code computes
   (section 7.2). Tool: `tempo_ml.evaluate.compare` states its sign (b − a,
   negative favours b).

**At each record or page edit**

6. Change code and the records that describe it in the same commit; search
   the records for the changed name, file or constant (section 6;
   [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology)).
   No tool.
7. Cite a section, never a line number (section 5.2;
   [Format](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#format)). No tool.
8. Let a page generator read a number from its record or run output
   instead of typing it again (section 5.1;
   [Generated figures](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/site/authoring.md#generated-figures)). No tool;
   still open for the existing generators.

For a dataset, write and check its manifest with `sha256sum` and
`sha256sum -c` ([Dataset manifests](../../development/ml.md#dataset-manifests)).

Checks 3, 5, 7 and 8 are project rules drawn from these failures; the kit
does not state them in these words.

## 10. Corrections to the step-back review and the coordinator's notes

Checked against the files on 2026-11-26:

- The client split and subset is typed in **5** experiment scripts, not 4
  (section 3.2).
- 0.6084 has **8** hand-edited homes with 26 occurrences, not "four to six
  places"; the "4× in the study record, 2× in the FSRS-training record, 1×
  in the experiment record" part holds (section 5.1).
- "26 references in `study-move-recall.md`" counts mentions of
  `SUMMARY.md`; the line-number citations in that record number 54
  (section 5.2).
- The session-grading passage on prompts is section **4.2**, not 4.1
  (section 6).
- "About 72 `SUMMARY.md` references in about 20 files" is 76 mentions on 70
  lines in 22 files (section 8, step 1).
- The package code that both py-fsrs copies repeat runs to line 311 of
  `train.py`, not 305 (section 3.1).
- Five citations in `study-multiplicative-memory.md` point at moved lines of
  the synthetic-clients record; the review did not report this (section 5.2).
- The coordinator's notes list seven record drifts; six are contradictions
  between a record and the code, and the seventh is a `README.md` below the
  root, a file in the wrong place (section 6).

Added on 2026-11-26 at `860e1f2`, from the coordinator's notes for the
four lessons:

- The notes said the session-grading record's renamed section 4.1 broke the
  review-dataset merge. The worklog says otherwise: at the "Grading a
  review" merge, the session-grading record's link to the review dataset
  record's section 3.2 broke, because `27a0013` (merged in `5d47b12`) had
  renamed that section; at the direction merge, the direction record's
  anchor into the session grading record (`#41-hints-after-mistakes` until 2026-12-09, then `#7101-hints-after-mistakes`)
  and its link to the moved weight-space note broke (section 11.4).

## 11. Four lessons

The owner wants every contributor to understand these four. Each lesson
answers failures in sections 3 to 7 or in this refactor, and names the kit
rule behind it where one exists.

### 11.1 An experiment must end

What an experiment produced moves to its permanent home: reusable code into
`tempo_ml` with tests, results into the records the pages cite, shipped
weights into the app by a recorded step, decisions into the project's
records. The experiment folder keeps the evidence: plan, record, scripts,
pins, run output.

Evidence:

- Package development was carried in experiment folders as `code.diff`:
  866 lines (2026-11-13) and 2,160 lines (2026-11-16) (section 4.1).
- The per-move weights were copied by hand into `backend/fitted_global.csv`
  in `fd3fe89` (2026-11-17), which "landed without a worklog entry"
  (worklog, "Record the per-move runtime weights in the project context",
  2026-11-17); three records went on describing older weights (section 6).
- The study records restated each experiment's results in a second home
  until `11e06f3` (section 8.1).

Kit rule: [From open work to subject knowledge](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#from-open-work-to-subject-knowledge):
"Move established behavior, accepted requirements and durable rationale to
the owning topic" and "A closed record supports current knowledge through a
link; it does not become a second current knowledge home."

### 11.2 Find reusable components before writing

Search `tempo_ml` and the capability map first; the second user of some
code moves it into the package.

Evidence: the py-fsrs fit written three times, four scorers, two paired
bootstraps with different statistics under one name (section 3).

Kit rules: [Name the need first](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#name-the-need-first)
and [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives): "When a
second user appears, move the code before adding the second import."

### 11.3 Change the code and its record together; one home per fact

A commit that changes behaviour changes the records that describe it. Each
fact has one home; everything else links to it.

Evidence: six contradictions between records and code, each for 9 to 10
days (section 6); 0.6084 typed by hand 26 times in 8 files at `eb06693`,
and 25 times in 7 files at `860e1f2` (section 5.1).

Kit rule: [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology):
"Keep code, owning documentation, tests and worklog in the same logical
deliverable commit."

### 11.4 Agents are not perfect; a person double-checks

Agents did most of this work, and each of the following was caught only
because someone checked a claim against its source. Roles, not names; no
blame is meant.

- **A review's counts.** The step-back review, run by a fresh agent, gave
  several counts that a recount from the files corrected: 5 scripts, not 4;
  8 homes of 0.6084, not four to six; section 4.2, not 4.1; and others
  (section 10).
- **Breaks at merge.** Pages written in parallel broke each other's links
  when they were merged. At the "Grading a review" merge, a link to the
  review dataset record's section 3.2 broke because `27a0013` (merged in
  `5d47b12`) had renamed it; at the "What comes next" merge, an anchor
  into the session grading record (`#41-hints-after-mistakes` until 2026-12-09, then `#7101-hints-after-mistakes`) and the
  path to the moved weight-space note broke. Both were fixed at the merge
  (worklog entries "Merge the rewritten \"Grading a review\" page" and "Add
  the \"What comes next\" direction page", 2026-11-26).
- **A check that reported false failures.** The coordinator's browser-check
  script reported about 681 px of sideways overflow on later chapters until
  the cause was found: capturing a face with `captureElement` and `unclip`
  left styles on its ancestors. The fix, a fresh page load per chapter, is
  described in the header of
  [`docs/site/checks/browser_checks.cjs`](../../site/checks/browser_checks.cjs)
  ("fixed 2026-11-26"). That two page authors traced it is the
  coordinator's account of 2026-11-26; no tracked file records who found it.
- **A wrong premise in a brief.** The coordinator's brief to the review
  data page author said that all recorded grades used the earlier grading
  rule (the coordinator's account of 2026-11-26; the brief is not tracked).
  The page author found that the nine datasets of 2026-11-16 used the
  decided rule and corrected the record (worklog, "Merge the rewritten
  \"What the simulator records\" page"; [review dataset record, section
  3](../review-dataset/record.md#3-the-session-grading-function)).
- **The notes for this lesson.** The coordinator's notes described the
  first merge break the other way round; the worklog corrected it
  (section 10).

Rule for people: do not accept "done". Read the verified, inferred and
unchecked parts of a report; recompute a few of its numbers from the
source; look at the captures; read the diff.

Rule for agents: label every claim as verified (a check was run or the
source was read), inferred or unchecked.

Kit rules: [Reporting completion](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/handoffs.md#reporting-completion):
"Distinguish work completed from behavior verified. State whether a claim
comes from an executed check, source inspection or an inference." And
[Receiving a handoff](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/handoffs.md#receiving-a-handoff):
"Before relying on a consequential claim, check its supporting evidence".

## 12. Checks behind this update

Run on 2026-11-26 in a worktree at `860e1f2`: `ml` pytest, 91 passed;
`ls` of the study topic folders, the three experiment folders,
`ml/tempo_ml/evaluate/` and `ml/tests/` for the tree in section 8.1;
`git grep` for the 0.6084 count of section 5.1; `grep` for `line N` in the
three experiment records (section 5.2). Not rerun: the equivalence checks
of section 8.1.

