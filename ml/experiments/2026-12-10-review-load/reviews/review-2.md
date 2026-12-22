# Independent review 2 of the review-load experiment

2026-12-10; Opus, extra-high effort; read-only. Scope: the revised plan and code; it ran the then-planned experiment in full in a scratch clone. The reviewer's report, verbatim.
Paths under `/private/tmp` were its scratch folders and are not kept; the numbers it
measured there are evidence of this review, not results of the experiment. What was
done about each finding is in the record, section "Attempts".

---

I found three design problems that would let the planned figures mislead the three decisions, plus two run-script gaps. The code's numbers check out.

Nothing in the repository was changed, with one exception. Importing `probes.py` created `ml/experiments/2026-12-10-review-load/__pycache__/probes.cpython-313.pyc` (gitignored); I deleted it. All runs were done in a scratch clone with the change committed there: `/private/tmp/claude-501/s/417618012342/scratchpad/review2/repo`. The scratch numbers below are evidence about the design, not experiment results.

## Findings, ranked

1. **CONFIRMED – the measurement window decides whether a lower target saves load ("Measures", `steady_from_day`; figures 1–2).** Shipped arm against target-0.8, seed 20261111, r2 0.5, unlimited budget, reviews per active day:
   - days 0–89: 4.24 vs 3.63 (target-0.8 saves 14%);
   - days 90–179: 2.21 vs 2.46 (target-0.8 costs 11% more);
   - days 150–179: 1.91 vs 2.28;
   - whole run: 3.23 vs 3.05.
   - In days 90–179, target-0.8 has the higher load in every world (both seeds, every r2, both budgets).
   - The shipped load is still falling in every 30-day block (5.35, 4.26, 3.12, 2.58, 2.18, 1.91), so there is no steady state.
   - Cause: Again rises from 24.4% to 31.6%, and lapses come back as short intervals.
   - Fix: plan a figure of load per 30-day block per arm. Also report total reviews per player over the whole run, and per-player differences against shipped (the arms share the same players). Say in the record that the window sets the sign. Consider a longer horizon.

2. **CONFIRMED – the session-time model, not only py-fsrs's one-day minimum, drives the short-line effect, and the record does not list it as an assumption ("What the simulator can and cannot answer"; calibration probe wording).**
   - Each day's session starts at an independent uniform time, while due times are exact. So a line due a day later at the time of its last review waits another day whenever the next session starts earlier.
   - I split the probe's reviews by target interval and lateness. Lines whose target was under 0.5 days (37.4% of later reviews) are scheduled 1.0 day but actually wait 2.02 days on average. Only 9% are served at their due time.
   - Again for those lines: 28.8% when served at the due time, 34.5% after a wait caused by the time of day, 52.2% after a skipped day.
   - 23% of the "a day or more late because the player skipped days" group skipped no day. "On time" in the probe means less than a day late, and 86% of those reviews waited more than 0.05 days.
   - Fix: state the assumption (it is copied from `practice.py`'s data-collection policy) and correct the probe wording. Optionally add a world where each player has a fixed session time.

3. **CONFIRMED – figure 3 cannot answer decision 3 (does one set of weights hold the target for every kind of player).** Pass at review mixes the weights' calibration with the short-interval and time-of-day effects, and these differ by kind of player.
   - Scratch shipped run: diligent players pass 79.4% with 42.5% short intervals; balanced players 81.7% with 35.1%.
   - Overall Again is 22.4%, against 9.0% for clean reviews.
   - Fix: record the app's predicted pass chance at each review and compare it with the observed pass per kind of player. Or restrict to reviews whose previous target interval was at least 1.5 days and that were served at the first session.

4. **CONFIRMED – figure 4 shows missed days, not budget backlog.** r2 0.3, shipped arm:
   - mean overdue lines: unlimited 0.78, player budget 0.89;
   - on active days: 0.00 vs 0.07; on inactive days: 2.95 vs 3.18;
   - the daily median is 0 in both;
   - the budget is reached on only 6% of active days in days 0–89 and 3% in days 90–179.
   - Fix: plot the unlimited run as a reference, or count overdue lines on active days only. Say that the budget rarely binds.

5. **CONFIRMED – the reproduction check always passes ("Reproduction").** `run.sh` rewrites `dataset_MANIFEST.txt` from the data it has just written, so `sha256sum -c` right after it cannot fail. At the source pin no manifest exists yet. Fix: rerun at the results commit, then `git diff --exit-code -- experiments/2026-12-10-review-load/dataset_MANIFEST.txt`.

6. **CONFIRMED – two `run.sh` gaps.**
   - It requires HEAD on `origin/main`. Committing alone is not enough, and pushing needs the owner's command. Until then the run stops with "HEAD is not on origin/main". Say this in the record.
   - The start and end times go only to the terminal. The running total needs the wall time, so tee them into `results/logs`.

7. **CONFIRMED in code, PLAUSIBLY misleading – pass at review for limit-plus-one counts the arm's kinder grade** (`row["again"]` comes from `out.record.grade`), yet the tables set it beside the other arms. Fix: add a note, or also count Again under the shipped limit.

8. **CONFIRMED – the worklog's "fail 27–29%" belongs to other groups.** 27.1% is the probe's group with target under 1.5 days; 28.5% is the group a day or more late. Lines whose target was under 1 day fail about 36% (41.9% under 0.5 days). Lines with targets of 1.0–1.5 days come back early and fail 8.7%. "Most long lines" is right: 80.8% of reviews of 13+ move lines had a target under 1 day.

9. **Minor.**
   - The "Arms" text says only the shipped arm builds `MLEngine` itself. The refit arm does too: `make_engine` returns `app.MLEngine` whenever target, limit and assumed retry are the shipped ones.
   - The line-count rule ("new files, tests apart") also leaves out the record .md (271 lines) and the probe outputs; say so.
   - Compute: the full scratch run took 8 min 17 s against the record's estimate of about 6 minutes. Each run took 23–44 s four at a time, with my probes running alongside.
   - "Readiness lies between about 80% and 98%" is the spread over players; the arm means span 84–97%.
   - The synthetic-clients table still cites "`clients.py` lines 241–269"; `learn` is now at 245. That citation was already wrong at HEAD.

## Checked and found correct

- **Target interval.** `target_interval_days` equals py-fsrs's own interval before rounding exactly (largest difference 0, 59,762 reviews in each of four arms). Unfuzzed intervals equal `max(round(x), 1)`.
- **The under-one-day measure means "scheduled later than the target asks".** The one-day minimum itself applies below 0.5 days; 0.5–1.0 days is rounding up. The record's wording ("whole days, at least one") is accurate, and so is the test comment (0.19 days). The measure leaves out other rounding-up cases (1.5–2 days and beyond) and the time-of-day wait, so it explains only part of why an arm saves less load than its target suggests.
- **Readiness** is the exact true pass chance given `play_move` and `calculate_session_grade`.
- **Other code checks:** the overdue definition; the bucket counts; `summarise.py`'s window, NaN handling, bootstrap seeding and table columns; and the same players across arms. The kinder limit drives the app's grade and when a review ends, while memory and familiarity update with the shipped-limit grade.
- **Tests:** 114 passed and `test_app_load.py` holds 13 tests. With target 0.85 the schedule test fails by exactly one day.
- **Reproductions:** both probes reproduce byte for byte. The 2026-12-09 datasets regenerate identically (10 OK).
- **Figures cited in the record:** catalog counts 571/672 and 14/6; 2.89 and 0.95 days; 908 = 56 + 345 + 94 + 115 + 46 + 252; 234 test lines; latest learning day 52 for seed 20261121 too (median 17).
- **`run.sh` on `/bin/bash` 3.2.57** (scratch clone): exit 0, 60 runs, a 120-line manifest all OK, the tables and five figures written, and the clean-tree exclusions work.

Scratch files are in `/private/tmp/claude-501/s/417618012342/scratchpad/review2/`:
- `decompose.py`, which splits the probe by target interval and lateness;
- `decompose.txt`, its output;
- `check_interval.py`, the check against py-fsrs's intervals;
- `runsh.out`, the scratch run's output; the run's tables and figures are in `repo/ml/experiments/2026-12-10-review-load/results/`.
