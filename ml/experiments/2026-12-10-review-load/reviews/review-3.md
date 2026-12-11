# Independent review 3 of the review-load experiment

2026-12-10; Opus, extra-high effort; read-only. Scope: the redesigned experiment; it ran all 120 runs in a scratch clone. The reviewer's report, verbatim.
Paths under `/private/tmp` were its scratch folders and are not kept; the numbers it
measured there are evidence of this review, not results of the experiment. What was
done about each finding is in the record, section "Attempts".

---

I changed nothing in the worktree: `git status` still shows the same 16 entries. All scratch work is in /private/tmp/claude-501/s/417618012342/scratchpad/review3/. The full-run outputs are in /private/tmp/claude-501/s/417618012342/scratchpad/review3/repo/ml/experiments/2026-12-10-review-load/results/ and my scripts are in /private/tmp/claude-501/s/417618012342/scratchpad/review3/scripts/.

**Defects, most serious first**

1. **CONFIRMED: an arm with no effect reads as a cost of 2–5% more reviews.**
   - Cause: `app_load.run` seeds the fuzz once per run with `random.seed(seed)`. py-fsrs draws its fuzz from Python's shared `random` module, and the players run one after another. So any arm difference in one player shifts the fuzz of every later player.
   - Evidence (seed 20261111, unlimited, random session time, r2 0.5): only player 0 is identical day by day between shipped and limit-plus-one. 223 players have no 13+ move line, so limit-plus-one cannot affect them (R*(M) and the limits are equal for M ≤ 12; I checked). They still show +4.0% total reviews (95% CI 1.3–6.9; per-player SD 21.6%). Across all 12 unlimited-budget worlds they average +2.8%, positive in 12 of 12.
   - Effect: in tables.md, limit-plus-one shows +2 to +5% with intervals excluding zero in 8 of 12 rows, and refit looks similar. Decision 2 would rest on noise.
   - Fix: seed `random` per player, e.g. from `SeedSequence([seed, 3, i])`. On 24 players × 120 days, the untouched players then match exactly (19 of 19, against 7 of 19 now). Add a test for this.

2. **CONFIRMED: the paired % change is biased upward.** `summarise.py` `main`, `d_total_reviews_pct`, averages per-player ratios. With the noise above that inflates it: untouched players +2.8% against +1.1% as a ratio of totals. Fix: use the ratio of totals (Σarm/Σshipped − 1, bootstrapped over players) or the mean log ratio, and name it in the record.

3. **CONFIRMED: "Keep evaluation separate from tuning" is broken and not disclosed.**
   - Seed 20261111's 300 players are the population the refit weights were fitted on. I checked that `build_plans` gives identical names, traits, hidden weights, repertoires, p_active and budgets.
   - So the refit arm and Figure 3's refit bars for that seed are in-sample. The two seeds agree closely, so the practical effect looks small.
   - Fix: state it, and read decisions 2 and 3 from seed 20261121 or from new seeds.

4. **CONFIRMED: the reproduction check always passes at the pin.**
   - `git diff --exit-code -- …/dataset_MANIFEST.txt` exits 0 for an untracked file. At the source pin the manifest does not exist yet, because `run.sh` writes it after the run. A garbage manifest gave exit 0.
   - Fix: rerun at the commit that holds the results, or `diff` against `git show <results-commit>:ml/…/dataset_MANIFEST.txt`.

5. **CONFIRMED: Figure 1's subtitle is cut off at both edges** ("ue r2 = 0.5 … axes cut to t"). Wrap it.

6. **CONFIRMED: the py-fsrs version is saved nowhere.** Every manifest has `"fsrs": null` because the package has no `__version__`, and `run.sh` prints the versions line to the terminal only. Fix: use `importlib.metadata.version("fsrs")` and `tee` that line into `results/logs`.

7. **CONFIRMED, low: the fixed session time changes the activity draws.** `own_time` comes from the same per-player generator as the active days and new lines, so the fixed world has 80,285 active days against 80,106 for seed 20261111.
   - Arms within one world stay paired: active days and learned counts are identical across all 5 arms and all 3 r2 values.
   - Comparing random with fixed mixes the session time with other draws. Fix: draw `own_time` from a separate stream.

8. **CONFIRMED, minor: the record says more is measured per block than is.** "Measures" says each measure is taken per 30-day block, but `per_block` computes only load and readiness. Readiness per block appears only in `summary.json`.

9. **CONFIRMED, minor: one stale line citation.** In the synthetic-clients record's validation table, the "Learning sessions" row cites `clients.py lines 241–269`, now 9 lines off. Cite `SyntheticClient.learn` instead.

10. **CONFIRMED, minor: the 1,055 count needs `config.json`.** It reproduces only if `config.json` (98 lines) counts as code: 56 + 374 + 358 + 119 + 50 + 98. Name the counted files in the record.

11. **Minor labels.**
    - Figure 2 does not say "no budget" and does not explain circles and squares (the two seeds).
    - Figure 4's plan names no aggregate or spread.
    - The "overdue, no budget" column is all 0.00 by construction. The record says so; the column could be dropped.

**Design (separate from the defects)**

- **The whole run is still a window.** Repertoires are complete by day 52, so the horizon decides how many days fall on young lines and how many on old ones. Paired change in total reviews for target-0.8 (seed 20261111, r2 0.5, random, unlimited):
  - at 90 days: −13.6%
  - at 180 days: −4.6%
  - at 270 days: +3.5%
  - at 360 days: +10.7%

  Target-0.85 runs −7.4, −2.1, +1.8, +5.3%. The table against shipped and Figure 1's x axis carry the 360-day choice. Decision 1 is safe only from Figure 6 (load per block), plus readiness per block. Suggest saying this in "What the simulator can and cannot answer", and adding reviews and readiness per line by days since learned, which does not depend on the horizon.
- **Unpaired intervals hide arm differences.** Figures 1, 2 and 6 show intervals per arm (about ±0.2 reviews a day) that hide the much tighter paired differences. Plotting the paired change against shipped would answer "which arm buys most readiness per review" directly.
- **Limit-plus-one barely moves the target.** It lowers R*(M) by only about 2e-5 for 13+ moves (0.98388 to 0.98386 at 13). It acts almost only through the grade label and longer reviews, which the record should say.

**Checked and correct**

- **Simulator code**
  - Fixed mode keeps one time per player.
  - The predicted pass is taken before each review, at the session time, with the arm's limit and r2 0.5. First reviews are excluded: pred_n = reviews − first_reviews in every row of the 30 runs checked.
  - Again under the shipped limit equals Again for every arm except limit-plus-one, where it is never lower.
  - budget_hit is counted only under the player budget.
  - The readiness formula matches `play_move`.
- **Summary script:** the bootstrap seeds and pairing by player name are as recorded; the six figures and the tables match "Planned figures"; tables.md has no NaN or empty cells.
- **Full run**
  - Under /bin/bash 3.2.57 `run.sh` produced what "Reproduction" describes, given an absolute `PY`.
  - Tests: 116 passed. Runs: 120.
  - Wall time 26 min 38 s alongside my probes; single runs took 30.6–90.1 s.
  - The 240-line manifest passes `sha256sum -c`, and one rerun was byte-identical.
- **Numbers and claims**
  - 2.89 and 0.95 days; 20 long lines (14 of 571 White, 6 of 672 Black); 300 players.
  - Both probes rerun byte-identical.
  - The 2026-12-09 datasets regenerate: all 10 files OK.
  - The schedule test fails at target 0.85 (due 6.36 against 5.36).
  - Line counts: 15 tests, 269 test lines, 374 lines in `app_load.py`.
  - The ml.md command-line row matches the module's arguments, and the worklog figures match.
