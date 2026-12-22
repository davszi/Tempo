# Independent review 4 of the review-load experiment

2026-12-11; Opus, extra-high effort; read-only. Scope: the fixes after the third review, on small runs. The reviewer's report, verbatim.
Paths under `/private/tmp` were its scratch folders and are not kept; the numbers it
measured there are evidence of this review, not results of the experiment. What was
done about each finding is in the record, section "Attempts".

---

Review of the fixes to the review-load experiment. I changed nothing in the repository. Scripts and outputs are in /private/tmp/claude-501/s/417618012342/scratchpad/review4/ (pair.py, mut.py, age.py, mini.py, mini-results/). My own runs were small: 30 players for 120 days, 12 players for 360 days, and all 120 runs at 6 players for 200 days.

**Findings, most important first**

1. **CONFIRMED: the test written for the per-player fuzz fix cannot detect the original defect.** The test is `test_players_an_arm_cannot_affect_stay_identical`. The tiny catalog has no line of 13 or more moves, so limit-plus-one changes no player. With no player changed, a fuzz stream shared by the whole run would also give identical output. I checked this with a mutation: I made `random` seed only once per run (mut.py) and the test still passed. So the docstring ("which needs each player's own fuzz stream") and the record's "Fixed … with a test" claim more than the test checks. The fix itself works: on the real catalog, all 20 players without a long line were byte-identical between shipped and limit-plus-one; with the old shared seeding emulated, 16 of the 20 differed.
   - Fix: use a catalog where only some players have a 13+ line, and assert that the others' rows are identical.

2. **CONFIRMED that the comparisons are missing; the effect on conclusions is PLAUSIBLE: the measures decision 1 rests on are not compared with shipped player by player.** The record says decision 1 rests on the line-age measures and the 30-day blocks. But `summarise.py` pairs players only for `d_total_reviews_pct` and `d_readiness_pts`. Figure 7 and the block tables show each arm's own interval, which mostly reflects how much players differ from each other. Arm differences can look insignificant there when the paired change is clear. In the mini run, figure 7 also drew limit-plus-one exactly on top of shipped, hiding the shipped line.
   - Fix: add per-age and per-block paired changes, in the same ratio-of-totals form as `boot_ratio`.

3. **PLAUSIBLE: some random streams still go out of step within a player. This adds noise, not bias.** Activity is safe:
   - The plan stream draws exactly 1 or 3 numbers a day (active, `drawn`, `n_new`), whatever the arm. Active days, learned counts and line-days by age were identical across arms in my run.
   - The client's `_rng` (recall, retries, move times, learn times, and through them the learn grade and the starting hidden stability) is used a different number of times per arm. So is the player's own fuzz stream. After the first review that differs, every later draw for that player differs.
   - Measured: the 10 players with a 13+ line changed reviews of their shorter lines by −14% to +10% (mean size 5.3%). Limit-plus-one does not touch those lines directly.
   - The paired bootstrap stays valid, but these players lose the benefit of pairing.
   - Design option: one random stream per line and per review.

4. **CONFIRMED: the record describes limit-plus-one incompletely (around lines 102–105).** Hard is given when `mistakes == limit` (`calculate_session_grade`; the app's `grade_details` does the same). Raising L from 2 to 3 therefore also turns 2-mistake reviews of 13+ lines from Hard into Good or Hard by time band in what the app sees, while the hidden memory still gets Hard. One traced player's long line diverged at a passing review (next due on day 25 under shipped, day 27 under limit-plus-one).

5. **CONFIRMED, minor: reviews and line-days are put into age buckets at different times of day.** Reviews use the age when the review ends; line-days use the age at the end of the day. Reviews put in a different bucket from their line-day: 0.31% with a random session time, 0.69% with a fixed one. The 0–29-day rate is overstated by 0.5% and 1.0% (5.584 against 5.556, 5.729 against 5.674).
   - Fix: bucket both by the same day-based age.

6. **PLAUSIBLE: "does not depend on the horizon" is true only for the 0–29, 30–89 and 90–179 day buckets.** Every line is learned by about day 52, so those three are fully covered at 360 days. The 180+ bucket mixes ages from 180 up to 359 minus the learning day, so its value moves with the horizon.

7. **Wording:**
   - Record lines 76–77 say the fuzz is "seeded per run", which contradicts the very next sentence (per player).
   - The synthetic-clients record still cites `recall.py` line 87, which is now the function signature; the recall draw is at line 91. This predates the change.
   - `probes.py` still seeds `random` once per run. It only runs one arm, so this is harmless, but its numbers cannot be reproduced from the official runs.

**Checked and correct**

- **Random sources:** `build_plans`, `sched_seq`, `session_rng` and `player_fuzz_seed` do not depend on arm, r2, budget or session. Nothing else in `tempo_ml` or `ml_engine.py` uses Python's `random`. py-fsrs 6.3.2's `from random import random` follows the reseed. `Card()` takes its id from the clock, not from `random`.
- **Fixed session time:** active days are identical in the random and fixed worlds.
- **Paired comparison:** rows pair by sorted `agent_name`, and both arms use the same resample indexes. Recomputed from the mini run, the total-reviews change (−11.8608%), the readiness difference and `age_reviews_0` all match `summary.json` exactly.
- **Readiness:** in each row, the age sums divided by line-days equal `readiness`. Per player, the daily mean and the line-day-weighted mean differ by 0.02 points on average, at most 0.18.
- **Lines learned that day:** counted in the 0–29 bucket at day end, first reviewed the next day, no negative ages.
- **Pipeline:** the mini run of all 120 runs plus `summarise.py` wrote every table with no empty cell, and all 7 figures.
- **run.sh:** with pipefail, a failing pytest stops the run.
- **Record numbers:**
  - Tests: 118 passed, 17 of them in `test_app_load.py`, 313 test lines.
  - Code lines: 1,153 = 56 + 400 + 430 + 119 + 50 + 98.
  - R*(13): 0.983878 → 0.983857, which rounds to the record's 0.98388 → 0.98386.
  - Catalog: 571 White and 672 Black lines, of which 14 and 6 have 13+ moves.
  - Players with no 13+ line: 223 in each seed.
  - The ten 2026-12-09 dataset files regenerate identical (10/10 OK).
  - The generation settings match 2026-12-09 apart from the horizon and keys `build_plans` does not use, so seed 20261111 has the same players.
  - The app's `per_move_target` equals `per_move_target_for` exactly wherever the limits agree.
