# Independent review 1 of the review-load experiment

2026-12-10; Opus, high effort; read-only. Scope: the planned experiment and its code, before any full run. The reviewer's report, verbatim.
Paths under `/private/tmp` were its scratch folders and are not kept; the numbers it
measured there are evidence of this review, not results of the experiment. What was
done about each finding is in the record, section "Attempts".

---

## Review of the uncommitted review-load experiment (read-only)

The worst problem is the first finding: it changes how the limit-plus-one arm's results can be read. The shipped arm does run the shipped scheduling code. The default behaviour of the changed simulator modules is unchanged. The rest are small fidelity gaps and gaps against the project's rules.

### Findings, most severe first

**1. The limit-plus-one rule also changes the players' true memory, not only the grade label. CONFIRMED (traced, and numbers below).**
- **Where:** `clients.py`, `SyntheticClient.review`. `_grade` now uses `limit_rule`, and that grade feeds `memory_model.update(..., grade)`.
- **What goes wrong:** a 13+ move review with 3 mistakes becomes Hard instead of Again. The hidden FSRS memory therefore loses less stability. The players remember better only because the app labels the review more kindly.
- **Evidence:** a full run each, seed 20261111, r2 0.5, no daily budget, days 30–179, using HEAD's `fitted_global.csv` copied to scratch:
  - reviews of 13+ move lines: 3,544 shipped, 3,121 limit-plus-one;
  - Again on those lines: 1,677 shipped, 1,187 limit-plus-one;
  - readiness under the shipped rule still rose: 0.9411 shipped, 0.9416 limit-plus-one.
- **Fix:** update the hidden memory with the shipped-rule grade and give the app the arm's grade. Otherwise, state this effect in the record's "cannot answer" list.

**2. The simulation differs slightly from the app in timing. PLAUSIBLE, small effect.**
- **Where:** `app_load.simulate_client_app`.
- **What differs:**
  - Reviews are scheduled at session start `t`. The app uses `now` at the end of the review (`_end_review` → `complete_review`).
  - The set of due lines is fixed when the session starts. The app's `select_line` re-checks with the current time after each review. A line that falls due during the session waits for the next active day in the simulation; the app would serve it.
- **Size:** about session length ÷ the 0.4-day start window.
- **Fix:** re-select due lines after each review and pass the time at the end of each review. Or document the difference.

**3. The limit-plus-one arm can barely move the load. CONFIRMED, informational.**
- Only 20 catalog lines have 13+ player moves for the side played (14 white, 6 black).
- In the run above they were 3,544 of 88,523 reviews (4%), and only 77 of 300 players reviewed any of them.
- The record's motivating example is a 14-move line. It should say this ceiling.

**4. Pass at review in the shipped arm is about 79%, not 90%. Observation, not traced to a bug.**
- Again was 26,338 of 123,817 reviews in that run.
- Worth explaining before results are read, for example how much comes from the first review after Learning and how much from players whose memory differs from the global weights.

**5. The running total misses a required field. CONFIRMED.**
- The record's "Total before attempt 1" line has no wall time. ml.md "Running totals" requires wall time.

**6. The planned figures fall short of "Plan the figures first". CONFIRMED.**
- Figures 1 and 2 are "cut to the data range" with no reason given.
- Figure 2's axis choice is not stated.
- Figure 5 has no spread, planned or drawn.

**7. The record describes the bootstrap seeding wrongly. CONFIRMED, trivial.**
- The record says the generator is seeded from "the run's position in the config".
- The code seeds `[20261210, seed value, int(r2*10), budget index, arm index]`: the seed value and r2, not their positions.

**8. Some settings are hard-coded instead of in the one `config.json`. CONFIRMED.**
- Hard-coded in `app_load.py`: session start window 0.3–0.7, the one-minute gap, `EPOCH` and its UTC zone.
- The config's `interval_noise_sigma` and `max_interval_days` are unused by `app_load` and may mislead a reader.

**9. Risks in `run.sh` and `summarise.py`. PLAUSIBLE, low.**
- `run.sh`: nothing clears `data/review-load` first. The manifest step collects every `manifest.json` under it, so leftovers from a run with a different config would enter `dataset_MANIFEST.txt`.
- `run.sh` / `app_load.run`: the per-run manifest records the config path but not its hash.
- `summarise.boot` would raise on an empty bucket (`rng.integers(0, 0)`). It also keeps `inf` from a player with no active days. Neither happens at the full settings.

**10. Records not updated (lessons checklist). CONFIRMED, minor.**
- `docs/topics/synthetic-clients/record.md` cites "`grading.py` lines 22–83". `calculate_session_grade` now ends at about line 89; it was already out of date before this change (ended at 86). Checklist item 7 says to cite a section, never a line number.
- `docs/CAPABILITY_MAP.md` has no entry for the new app-scheduler simulation (checklist item 1).

### Checked and found correct
- **Shipped arm:** `make_engine` returns a plain `app.MLEngine` built exactly as `from_weights_file` builds it (no learning steps, fuzz on). Weights are read with the app's own loader and checked for adjustment.
- **Fuzz seeding:** py-fsrs 6.3.2 uses `from random import random`, which is the global generator, so `random.seed(seed)` controls it. Players run one after another, so the result is deterministic.
- **Day rollover:** `EPOCH` at 04:00 UTC with zone UTC matches `first_review_due`. First reviews land exactly on the next whole day, and no session can run past the end of its day (at most 40 lines).
- **Review order:** sorting by `(due_day, learned_day, line_id)` gives the same order as `select_line`'s ISO-string order. Due when `due <= now`, as in the app.
- **Grades:** the simulator's `calculate_session_grade` matches `MLEngine.grade_details` (Again, the Hard-at-limit case, time bands). The grade names map correctly, and player move counts match `player_moves`.
- **Variant arms:** `VariantEngine.target_recall` is picked up by `scheduler_for` and cached per move count for each engine. The arm's mistake limit reaches the players' early stop, their grading and the app's target. The app's assumed retry chance stays 0.5 in every r2 world. For 2–20 moves `per_move_target_for` equals `per_move_target`.
- **Default behaviour unchanged:** I regenerated both 2026-12-09 datasets. All 10 files match that experiment's manifest. The random draw order is unchanged, and making `_grade` an instance method breaks no caller.
- **Measures:** overdue = due before the day began and still not reviewed at its end; readiness = binomial pass chance with true R, true r2 and the shipped limit, which matches `play_move`. Pass and load are computed per player and averaged with equal weight. The three-archetype table's separator rows are right.
- **`run.sh`:** works under bash 3.2. `set -euo pipefail` stops the script when pytest fails or when any run fails (xargs exits nonzero after all runs end). I tested the `":!"` pathspec exclusions in a scratch repo, and `ml/data/` is gitignored. The manifest paths are relative to `ml/`, and `sha256sum` exists on this Mac.
- **Record numbers:** the full suite gives 110 passed, the new test file 9. Supporting code is 662 lines (44 changed lines in the package plus 618 in new files) and tests are 169 lines. The days-until-due figures, 2.89 for 5 moves and 0.95 for 14, are right.
- **Not checked:** the worklog's "`docsite.py check`" claim.

Scratch outputs are in /private/tmp/claude-501/s/417618012342/scratchpad/review/.
