# Review load under the app's own scheduler (2026-12-10)

**Status: run on 2026-12-11 (attempt 2), results below; exploratory.** Its
design was changed after a full run of an earlier version was seen in an
independent review (section "Changes after seeing a run"), so its findings
need fresh evidence before a decision rests on them. The 1.5 GB of daily
data the results are computed from stays outside Git, by the owner's choice
(section "Run output").

## Results

Attempt 2, source pin `52fc869`; every number below is from
`results/tables.md` (true r2 = 0.5, no daily budget, random session time,
unless stated; intervals are 95% bootstrap intervals over the 300 players).
Changes against shipped are the same players under the shipped arm.

1. **A lower target saves reviews only while lines are young, and costs
   more later.** By the age of a line (figure 7), target-0.8 reviews a line
   20.9% and 19.6% less often in its first 30 days (seeds 20261111 and
   20261121), about as often at 30–89 days (−3.9% and −0.7%), and 17.2% and
   19.9% more often at 90–179 days; target-0.85 does the same at about half
   the size (−12.7% and −13.1%; then +9.2% and +11.3%). More of the lower
   target's reviews fail (pass at later reviews 72.3% and 70.9% against
   80.9% and 79.6% for shipped), and a failed review starts the line again
   at short intervals. Over a year with one repertoire the lower targets
   cost more reviews in total: +11.8% and +14.8% for target-0.8, +3.5% and
   +6.3% for target-0.85 (figure 1). In 30-day blocks the change for
   target-0.8 goes from −20.5% in days 0–29 to +73.8% in days 330–359 (seed
   20261111; figure 6).
2. **And they always cost readiness.** Target-0.8 lowers readiness by 4.5
   and 4.6 points over the run (from 94.3% and 94.1%), target-0.85 by 2.1
   and 2.2, at every line age (figure 7, right).
3. **Neither holds only in this world.** Across the six worlds (figure 2;
   the comparison table), target-0.8 costs 3.0 to 6.0 points of readiness
   everywhere; its change in total reviews runs from +0.8% (r2 = 0.7) to
   +14.8%, never a saving whose interval excludes zero. It costs most
   readiness at r2 = 0.3 (−5.8 to −6.0 points) and least at 0.7 (−3.0 to
   −3.2); its extra reviews are similar at 0.3 and 0.5 (+11.1% to +14.8%)
   and smallest at 0.7 (+0.8% to +6.5%).
4. **One more mistake on long lines changes almost nothing.** Limit-plus-one
   moves total reviews by −1.0% to +1.0% and readiness by less than 0.1
   point in every world. Lines of 13 or more moves carry 0.10 and 0.09 of
   the shipped arm's 2.34 and 2.43 reviews per active day, about 4% (figure
   5); most of the load is lines of 2–8 moves (1.55 and 1.62).
5. **The refit weights change the load little and lower readiness by about
   half a point.** On seed 20261121, whose players the refit never saw:
   total reviews +0.1% (−2.4 to +2.7), readiness −0.5 points (−0.6 to
   −0.4); in the six worlds −2.2% to +2.6% and −0.4 to −0.5 points. In the
   first 30 days of a line it reviews 5.2% less often.
6. **The app predicts too low a pass chance for every kind of player, the
   refit less so.** Observed minus predicted pass at reviews after a line's
   first, seed 20261121 (figure 3): shipped +6.2 (balanced), +6.1
   (blitzer), +7.9 points (diligent); refit +4.6, +4.6 and +5.9. The
   diligent players are under-predicted most under both weights, by 1.3 to
   1.8 points more than the others. Seed 20261111, on which the refit was
   fitted, gives the same picture (refit +4.7, +4.4, +6.2).
7. **The daily budget hardly binds.** Under the player budget of 8–30
   lines, it stops a session on 1.1% and 1.7% of active days for shipped,
   and leaves 0.03 and 0.08 lines overdue per active day (figure 4).
8. **When players practise matters less than expected.** With a fixed
   session time per player the comparisons with shipped keep their sign and
   size (for target-0.8, +12.0% and +12.5% reviews, −4.6 and −4.7 points),
   though in the shipped arm pass at later reviews is 1.9 and 2.0 points
   lower than with a time drawn each day (79.0% and 77.6%).

How the interpretation developed: the plan expected a lower target to save
load at some cost in readiness. The second review's run of an earlier
version first showed the saving reversing with the window; this run shows
why, by line age: the saving is real for young lines and is paid back with
interest on old ones, as lapses at the lower target bring lines back to
short intervals.

Caveats: every result holds for the synthetic players' memory model, one
memory per line; the whole-run totals hold for a player who keeps one
repertoire for a year and learns it within about 52 days; the 180+ day age
group depends on the horizon; two seeds of 300 players; exploratory, as the
status says.

What it informs: decision 1, the simulation gives no case for a lower
target or one more mistake on long lines; decision 2, the refit weights
would not change the load and would cost about half a point of readiness;
decision 3, one set of global weights under-predicts every archetype in this
simulation, the diligent most, so a single calibration offset would not fit
all of them. Each needs fresh evidence, ideally people's data, before it
decides anything.

## Question

How many reviews does the app's scheduler ask of a player, and what does
lowering the target or allowing one more mistake on long lines save, and cost
in readiness? Asked because long lines come back very often: at a stability of
10 days, a line of 5 player moves is due after 2.89 days and one of 14 after
0.95 days with the shipped weights ([refit experiment](../2026-12-09-retrain-revised-rule/2026-12-09-retrain-revised-rule.md),
`results/tables.md`, "Days until per-move recall falls to R*(M)"). No
measurement of the load existed.

Kind: exploratory investigation; no verdict rule. It informs three decisions:

- whether to propose a lower target or a larger mistake limit for long lines
  to the owner of the grading rule;
- whether the refit weights change the load, as part of the open question of
  shipping them;
- whether one set of global weights predicts the pass chance of every kind of
  player.

## What the simulator can and cannot answer

The synthetic players' hidden memory is one FSRS-6 memory per line, with the
FSRS-6 default weights perturbed per player and each player's own decay
(`tempo_ml/simulator/clients.py`, `SyntheticClient`; `practice.py`,
`build_plans`); each move is recalled independently with the line's recall,
and a missed move's retry is right with chance r2. The app assumes the same
shape. Every result here therefore reads "if memory works the way the model
assumes". Two further assumptions shape the load:

- **When players practise.** A player practises on a day with their own
  fixed probability, once, at a time of day either drawn anew each day
  between 0.3 and 0.7 of the day (as the data-collection policy of
  `practice.py` does) or fixed per player. The app's due times are exact,
  so with a new time each day a line due a day after a 15:00 review waits a
  further day whenever the next session starts before 15:00. Both worlds are
  run because neither is measured.
- **The daily budget.** Each player reviews at most 8–30 lines a day in the
  budgeted runs, as in the generator; whether people stop earlier is not
  known.
- **How long a player keeps the same repertoire.** Every player has learned
  the whole repertoire by about day 52 and learns nothing after it, so the
  horizon decides how many days fall on young lines, which the lower targets
  review less often, and how many on old ones, which they review more often
  because more of them lapse. The third independent review measured, for
  target-0.8 against shipped (seed 20261111, r2 0.5, random session time, no
  budget), a change in total reviews of −13.6% at 90 days, −4.6% at 180,
  +3.5% at 270 and +10.7% at 360. The whole-run totals therefore describe a
  player who keeps one repertoire for 360 days and no other. The measures by
  the age of a line (figure 7) for ages 0–29, 30–89 and 90–179 days do not
  depend on the horizon, since every line reaches 179 days within it; the
  group of 180 days and older mixes ages up to the horizon and does depend
  on it. Decision 1 rests on the first three groups, compared with shipped
  player by player, and on the 30-day blocks.

Not answerable here, and listed under Next:

- whether moves shared by several lines are remembered once (the players
  keep one memory per line);
- the value of r2 for people (varied below, not measured);
- the effect of the proposed three-day study of a batch (not simulated);
- which target is right (a product choice; this prices each one).

## Arms

Scheduling policy: the app's own `MLEngine` from `backend/ml_engine.py`, run
by `tempo_ml.simulator.app_load` with the simulated grade, so the shipped path
runs unchanged ([synthetic-clients record](../../../docs/topics/synthetic-clients/record.md),
"App-scheduler policy"). Learning sets no memory and the first review is due
when the next day begins, as in the app. In a session the line due longest is
reviewed next, picked anew after each review as `MLEngine.select_line` picks
it, and scheduled at the time the review ends, as `_end_review` in
`backend/practice_controller.py` does. py-fsrs's interval fuzz stays on, as in
the app. One minute separates sessions (`config.json`,
`app_policy`). Python's `random`, which py-fsrs uses for the fuzz, is
reseeded for each player (`player_fuzz_seed`), and a fixed session time
comes from a stream of its own, so the arms of one seed and world keep the
same players, active days and new lines, and an arm that cannot change a
player leaves that player's days identical. Within a player whom an arm
does change, the player's recall draws and fuzz go out of step after the
first review that differs, so that player's other lines change too: by −14%
to +10% in reviews, 5.3% on average, for the ten players with a long line in
the fourth review's small run. This adds noise to the comparison with
shipped, not bias; one random stream per line and review would remove it
and is not built.

| Arm | Target pass chance | Mistake limit L(M) | Weights |
|---|---|---|---|
| shipped (baseline) | 0.9 | 1 up to 8 moves, 2 from 9 | `backend/fitted_global.csv` at the source pin, read by the app's own loader |
| target-0.85 | 0.85 | as shipped | as shipped |
| target-0.8 | 0.8 | as shipped | as shipped |
| limit-plus-one | 0.9 | 1 up to 8, 2 for 9–12, 3 from 13 | as shipped |
| refit | 0.9 | as shipped | 2026-12-09 refit, `results/refit/fsrs6_general_parameters.json` there |

The shipped and refit arms use `MLEngine` itself; the others subclass it and
override only `target_recall`. The target arms change only the app. The
mistake limit of limit-plus-one changes the app's pass chance, the grade the
app records and when a review ends; the players' hidden memory still updates
with the grade the shipped limit gives the same moves. Otherwise a review
with three mistakes on a 13-move line would be Hard instead of Again in the
players' memory too, and they would remember better only because the label
is kinder; the first independent review measured that effect before this
choice.

Limit-plus-one barely changes the target: R*(M) at 13 moves goes from
0.98388 to 0.98386 (third review). It acts through the grade the app
records and through longer reviews. The grade is Hard when the mistakes
equal the limit (`calculate_session_grade`, and the app's own grading), so
on lines of 13 or more moves a third mistake becomes Hard instead of Again,
and two mistakes become Good or Hard by the time taken instead of Hard; each
sets a longer next interval. The players' hidden memory gets the
shipped-limit grade in both cases. And it can only move a small part of
the load: 20 catalog lines have
13 or more player moves for the side that plays them (14 for White, 6 for
Black, of 571 and 672 lines with at least 2 moves; counted on 2026-12-10 with
`load_opening_lines`). Figure 5 shows their share of the reviews.

Worlds, crossed with every arm:

- r2, the true chance that a retry is right: 0.3, 0.5, 0.7. The app keeps
  assuming 0.5 in every world, as it would if the assumption were wrong.
- Daily budget: `unlimited` (every due line) and `player` (8–30 lines).
- Session time: `random` (new each day) and `fixed` (one per player).

Players, catalog, repertoires, active days and new lines a day come from the
2026-12-09 generation settings, copied into `config.json` under `generation`,
except the horizon: 360 days, 300 players. Seeds 20261111 and 20261121, the
two data seeds of 2026-12-09. Total 5 arms × 3 r2 × 2 budgets × 2 session
times × 2 seeds = 120 runs. Every setting is in the one `config.json`;
`run.sh` only loops over what it lists.

## Measures

Each measure is taken per player over the whole run of 360 days, then
averaged over players with equal weight; load and readiness also per block
of 30 days and by the age of a line. The arms of one seed and world share the
same players, so each arm is also compared with the shipped arm player by
player. Load falls throughout a run as lines grow stable (see "Changes after
seeing a run"), so no single window stands for "the" load; the blocks and
the ages show its course.

- **Load**: total reviews per player over the run; reviews per active day;
  minutes per active day from the simulated review times; reviews per active
  day by line length 2–8, 9–12, 13+; per block.
- **By the age of a line** (days since learned: 0–29, 30–89, 90–179, 180+):
  reviews per line per 30 days, and readiness of the lines of that age.
- **Readiness**: at the end of each day, the mean over a player's learned
  lines of the true chance to pass the line under the shipped rule (true
  recall, true r2, shipped L(M)). One yardstick for every arm, including
  limit-plus-one.
- **Against shipped, the same players**: change in total reviews, as the
  players' summed reviews under the arm over those under shipped, minus one
  (%), and the mean per-player change in readiness (points); both
  bootstrapped over players resampled in pairs. The ratio of totals, not
  the mean of per-player ratios, which a few players with few reviews would
  pull up. The same for each line-age group and each 30-day block: the arms
  of one seed and world have the same active days and line-days, so a ratio
  of reviews is a ratio of rates.
- **Pass at review**: 1 − Again / reviews, with Again under the arm's own
  grade and, for one yardstick across arms, under the shipped limit; at a
  line's first review and at later ones.
- **Calibration**: at reviews after a line's first, the observed pass
  minus the pass chance the app predicted at that moment (its own recall,
  the arm's limit, r2 = 0.5), overall and by archetype. This, not the pass
  rate, answers the third decision: the pass rate also carries the effects
  of whole-day intervals and session times.
- **Short intervals**: the share of reviews after which the target asked
  for an interval under one day. py-fsrs schedules whole days, at least one
  ("intervals are full days", `Scheduler._next_interval`), so such a line
  comes back later than the target asks. It explains part of why an arm
  saves less load than its target suggests; rounding of longer intervals and
  waits for the next session explain the rest.
- **The daily budget**: the share of active days on which it stopped a
  session with lines still due, and overdue lines on active days (due before
  the day began and still not reviewed at its end). With no budget, overdue
  lines on active days are zero by construction.

Spread: 95% percentile bootstrap over players, 2,000 resamples; each run's
generator is seeded with `[20261210, seed, round(10 × r2), budget index,
session index, arm index]`, the indexes being positions in the config's
lists.

## Planned figures

Written by `summarise.py` into `results/figures/`; tables into
`results/tables.md`.

Made after the results, in the sense of the kit's figure rule: the first
plan had five figures, planned before any run. After the second review's
full run of an earlier version (see "Changes after seeing a run"), figure 2
gained the session-time rows, figure 3 became calibration instead of the
pass rate at review, figure 4 moved to active days, figure 5 gained the
session times, and figure 6 was added. After the third review's full run,
figures 1 and 2 became changes against shipped instead of load against
readiness, and figure 7 was added. The reasons are in "Changes after seeing
a run" and "Attempts". No figure has been changed after the full-scale
scratch run of 2026-12-11.

1. **Each arm against shipped, the same players, whole run, r2 = 0.5, no
   budget, random session time.** One point per arm and seed, x = change in
   total reviews (%), y = change in readiness (points), bars = paired
   bootstrap intervals, shipped at the origin with both zero lines. Answers
   which arm saves the most reviews for the readiness it gives up, over a
   360-day repertoire.
2. **The same for every world** without a budget: rows the two session
   times, columns the three r2 values; shared y axis, each panel its own x
   axis. Answers whether the ordering of the arms depends on r2 or on when
   players practise.
3. **Calibration by archetype**, shipped and refit, both seeds, r2 = 0.5, no
   budget, random session time; bars from zero in both directions with the
   zero line, 95% bootstrap intervals over players. Answers the third decision, read from seed 20261121 (see
   "Keeping evaluation apart from fitting").
4. **Overdue lines on active days over the run**, player budget, shipped and
   target-0.8, seed 20261111, r2 = 0.5, random session time; the no-budget
   runs drawn as the zero reference; the mean over players, without a
   spread. Answers whether the budget lets reviews pile up.
5. **Load by line length**, shipped arm, both seeds and session times,
   r2 = 0.5, no budget, stacked bars from zero with the 95% interval of the
   total. Answers how much of the load long lines cause.
6. **Load per 30-day block**, every arm, both seeds, r2 = 0.5, no budget, one
   panel per session time, from zero; the mean over players with 95%
   bootstrap intervals. Answers whether an arm's saving holds
   early and late in a run.
7. **Each arm against shipped by the age of a line**, the same players, both
   seeds, r2 = 0.5, no budget, random session time: left, change in reviews
   per line (%); right, change in readiness (points); paired bootstrap
   intervals, shipped as the zero line. Answers decision 1 without the
   horizon: what each arm saves and gives up for a line under a month, one
   to three months and three to six months old. The group of 180 days and
   older is drawn but depends on the horizon, as its label says.

Tables also give the comparison with shipped for every world and budget, by
line age and by block for both session times, readiness per block, and the
measures by age themselves.

## Keeping evaluation apart from fitting

The refit weights were fitted on data from seed 20261111's players, and
`build_plans` gives this experiment's seed 20261111 the same 300 players
(names, traits, hidden weights, repertoires, activity and budgets; checked
in the third review). For that seed the refit arm and the refit bars of
figure 3 are in-sample. Decisions 2 and 3 are read from seed 20261121, whose
players the refit never saw; seed 20261111 is shown for comparison.

## Checks before any result is read

- `ml/tests/test_app_load.py`, `test_schedule_matches_the_app_engine_called_directly`:
  for scripted lines of 5 and 14 moves with Again and Hard among Good
  grades, every due date the policy sets equals the one `MLEngine` gives when
  called directly with the same reviews and fuzz seed, and each line is
  reviewed at the first session once due. Checked on 2026-12-10 that the
  test fails when the policy schedules at target 0.85 instead (the due dates
  differ by a day).
- Further tests hold the target interval (it equals the inverse of
  `MLEngine.recall_after`, and gives 0.95 days at stability 10 for 14 moves,
  as the 2026-12-09 table does), the short-interval count, re-picking during
  a session, the memory under a kinder limit, the fixed session time, and
  the predicted pass and shipped-limit Again counts, that an arm which
  cannot change any player (limit-plus-one on a catalog without lines of 13
  moves) leaves every player's days identical to shipped, that the fixed
  session time leaves the active days as in the random world, and that the
  counts by line age add up. The pairing test adds two lines of 14 player
  moves to the test catalog, so that some players have a long line and
  others not, and requires the others' days to be identical; checked on
  2026-12-11 that it fails when py-fsrs's fuzz is seeded once per run.
- With the new settings at their defaults, regenerating the 2026-12-09
  datasets of attempt 1 (main seed 20261111, hold-out seed 20261112) gives
  all ten files identical to that experiment's `dataset_MANIFEST.txt`
  (`sha256sum -c`, 2026-12-10, after every change to `clients.py`).
- Full ML suite: 118 passed on 2026-12-10 before the commit.
- The second independent review checked that the target interval equals
  py-fsrs's own interval before rounding on 59,762 reviews in each of four
  arms, and ran an earlier version of `run.sh` under `/bin/bash` 3.2 to the
  end in a scratch clone.

## Code

- `tempo_ml/simulator/app_load.py`: the app-scheduler policy and its CLI.
- `tempo_ml/simulator/clients.py`, `grading.py`: the players' r2
  (`retry_chance`) and mistake limit (`limit_rule`) become per-player
  settings, defaults unchanged; the hidden memory updates with the
  shipped-limit grade; `calculate_session_grade` takes an optional `limit`.
  These modules, and `pass_chance.py`, are used by
  `tempo_ml.simulator.generate`, which the 2026-12-09 experiment names. The
  rule "never edit a module that a finished experiment names" (ML guide,
  "New experiments") is read here as applying to that module's behaviour:
  every default is unchanged, and regenerating the 2026-12-09 datasets gives
  identical files (see "Checks"). That experiment's source pin keeps its
  code. On 2026-12-11 the owner chose this reading over copying the modules.
- `tempo_ml/pass_chance.py`: `line_pass_chance` and `per_move_target_for`,
  the pass chance and R*(M) for any target, limit and retry chance.
- `ml/tests/test_app_load.py`: 17 tests.
- This folder: `config.json`, `run.sh`, `summarise.py`, the experiment's
  own tables-and-figures script, and `probes.py` with its outputs in
  `probes/`.
- `reviews/`: the four independent reviews' reports, verbatim, and the
  scripts and text outputs the second, third and fourth reviewers wrote in
  their scratch folders (328 lines of Python), kept as the evidence behind
  the reviewers' numbers this record quotes. They ran against scratch
  clones of earlier versions of the code, so they document the reviews and
  are not run scripts; they are not counted as supporting code.

Lines are counted as the added lines of `git diff --numstat 3f4e2e1` under
`ml/tempo_ml/` (56) plus `wc -l` of `app_load.py`, and of `summarise.py`,
`probes.py`, `run.sh` and `config.json` in this folder; tests apart. This
record, `probes/*.txt` and the docs are not counted.

## Budget and stopping

- Compute: 120 runs of 360 days, four at a time: 25 min 20 s at full scale
  on this machine on 2026-12-11, plus 28 s for the summary. Re-plan if one
  run exceeds 5 minutes.
- Supporting code: 1,189 lines and 335 lines of tests (662 and 169 at the
  first plan). That passes the 1,000 lines the plan said to report; it was
  reported to the owner on 2026-12-10. Most of the growth is the summary
  script (466 lines) and the measures the three reviews asked for.
- Stop when the seven figures are drawn, or if the schedule check cannot pass
  without changing the app's code.

## Changes after seeing a run

The second independent review (Opus, extra-high effort, read-only;
`reviews/review-2.md`, its scripts in `reviews/review-2-scripts/`) ran the
then-planned experiment in full in a scratch clone: 180 days, random session
time only, measures over days 90–179. What it saw changed the design, so
these changes were made after results, not before:

- **The window set the sign.** Shipped against target-0.8, seed 20261111,
  r2 0.5, no budget, reviews per active day: days 0–89, 4.24 against 3.63
  (target-0.8 saves 14%); days 90–179, 2.21 against 2.46 (target-0.8 costs
  11% more), in every world of that run. Load fell in every 30-day block
  (5.35, 4.26, 3.12, 2.58, 2.18, 1.91 for shipped), and target-0.8 had more
  lapses (Again 24.4% against 31.6%), which come back at short intervals.
  Hence measures over the whole run, per block and per player against
  shipped, figure 6, and 360 days.
- **Session times.** Lines whose target interval was under half a day
  waited on average 2.02 days, not 1, mostly because the next session began
  earlier in the day than the line fell due. Hence the stated assumption and
  the fixed-session world.
- **Calibration.** Pass at review mixed the weights' calibration with
  those effects. Hence the predicted pass chance at each review and figure 3
  as calibration.
- **The budget.** It stopped a session on 6% of active days in days 0–89
  and 3% in days 90–179. Hence figure 4 on active days, against the no-budget
  zero, and the budget measure.

The arms, the worlds of r2 and the budgets were not changed. The findings
of the official run are exploratory and need fresh evidence before a
decision rests on them, for example new seeds or a longer horizon.

## Attempts

Probes, 2026-12-10, on uncommitted code; none is a result:

- The 2026-12-09 generation settings, seed 20261111, ran in 5.5 s
  (`python -m tempo_ml.simulator.generate`).
- One app-scheduler run, arm shipped, r2 0.5, unlimited budget, seed
  20261111: 19.9 s wall time, 124,067 reviews. The working tree's
  `backend/fitted_global.csv` then held the 2026-12-09 refit weights, not the
  committed ones, so its numbers describe nothing; `run.sh` refuses a
  modified weights file.
- The whole pipeline on a reduced copy of the config (5 players per
  archetype, 60 days, all 60 runs, then `summarise.py`): 14 s. It showed that
  counting as overdue every line due before the day's end also counted lines
  due later that day than the session; the measure became lines due before
  the day began.
- First independent review (Opus, high effort), read-only
  (`reviews/review-1.md`). Fixed after it:
  the players' memory under limit-plus-one (see "Arms"); reviews picked
  anew after each review and scheduled when they end, as in the app; the
  session window and gap moved into `config.json`, and its two unused
  interval settings removed; `run.sh` refuses an existing data folder so no
  stale run enters the manifest; each run's manifest records the config's
  hash; `summarise.py` tolerates a measure with no players; figure plans
  give their axes; two line-number citations in the synthetic-clients
  record replaced by function names; the app-scheduler need entered in the
  capability map, after the code was written, which is the wrong order; the
  owner chose to keep it in the package.
- Calibration probe (`probes.py calibration`, `probes/calibration.txt`), on
  committed weights, 180 days, random session time: 90 players, seed
  20261111, r2 0.5, no budget, shipped arm, 37,861 reviews after a line's
  first; at each the app's own per-move recall against its target R*(M).
  Reviews under a day after their due time whose target interval had been
  at least 1.5 days (29.1%): app recall 0.965 against target 0.969, Again
  9.0%. Under a day late with a target interval under 1.5 days (33.4%): app
  recall 0.878, Again 27.1%. A day or more late (37.5%), from skipped days
  or from waiting for a later session: app recall 0.890, Again 28.5%. Lines
  of 13 or more moves: 83.7% of their reviews had a target interval under
  1.5 days, Again 50.2%. The players' true recall at review was higher than
  the app's (0.932 against 0.908), the same direction as the 2026-12-09
  finding that the shipped weights predict too low a pass chance. "Under a
  day late" includes waits for the next session; the second review found
  that 86% of those reviews waited more than 0.05 days.
- Learning-day probe (`probes.py learning-day`, `probes/learning-day.txt`),
  180 days: all 300 players had learned their whole repertoire by day 52
  (median day 18).
- Second independent review: see "Changes after seeing a run". Also fixed
  after it: the reproduction check (below), the start and end times logged
  for the running total, Again counted under the shipped limit for every
  arm, the probe's labels, and the worklog's figures.
- The reduced-config dry run of that design (5 players per archetype,
  120 days, all 120 runs, then `summarise.py`): 48 s, all six figures
  written and inspected; it showed figure 4's no-budget lines at zero, so
  its caption says why.
- Third independent review (Opus, extra-high effort), read-only
  (`reviews/review-3.md`, scripts in `reviews/review-3-scripts/`), ran the
  whole experiment in a scratch clone under `/bin/bash` 3.2. It found that
  py-fsrs's fuzz drew from one stream for all players in turn, so an arm
  that changed one player shifted the fuzz of every later one: the 223
  players of seed 20261111 who have no line of 13 or more moves, whom
  limit-plus-one cannot affect, still showed +4.0% total reviews (95%
  interval 1.3–6.9), and the comparison with shipped showed limit-plus-one
  costing 2–5% in most worlds. Fixed by a fuzz stream per player, with a
  test. Also fixed after it: the change in total reviews as a ratio of
  totals; the fixed session time from a stream of its own (it had changed
  the activity draws, 80,285 active days against 80,106); the refit's
  in-sample seed stated; the reproduction check, which passed for any
  manifest; py-fsrs's version, saved as `null`, now read from the installed
  package and logged; figures 1 and 2 as paired changes, labels of figures
  1, 2 and 4; the horizon stated as an assumption, and figure 7 and the
  table by line age added; one stale line citation in the
  synthetic-clients record.
- The reduced-config dry run after these fixes (5 players per archetype,
  210 days, all 120 runs, then `summarise.py`): all seven figures written
  and inspected, no empty cell in the tables.
- Fourth independent review (Opus, extra-high effort), read-only
  (`reviews/review-4.md`, scripts in `reviews/review-4-scripts/`),
  2026-12-11, of the fixes above, on small runs. It confirmed that every
  random stream is per player and independent of the arm and world, that
  the pairing matches players by name, and the record's counts. Fixed after
  it: the pairing test, which could not detect the shared fuzz (its catalog
  had no long line, so no player changed); comparisons with shipped
  player by player by line age and by block, on which decision 1 rests, and
  figure 7 redrawn as those changes; reviews counted in the line-age group
  of the day, as line-days are, not of the moment the review ends (0.3–0.7%
  of reviews had fallen into the next group); the group of 180 days and
  older stated as depending on the horizon; the wording of limit-plus-one's
  grades; the within-player noise stated (see "Arms"); two line citations
  in the synthetic-clients record.
- Full-scale run in a scratch folder, 2026-12-11, at the code before the
  line-age fix: all 120 runs in 1,520 s and the summary in 28 s; all seven
  figures and the tables inspected for empty, constant or unreadable
  content, none found; in seed 20261111, r2 0.5, random session time, no
  budget, all 223 players without a long line identical under shipped and
  limit-plus-one. Its numbers are not results and were not used to change
  the design. Then reviews were counted in the line-age group of the day.

Total before attempt 1: 0 attempts, 0 usable results, 1,189 lines of
supporting code and 335 lines of tests, 0 s of run wall time, no GPU (CPU
only), person's minutes not recorded.

- Attempt 1, 2026-12-11, `run.sh` from `52fc869` on the owner's laptop,
  started 10:12:59 UTC: stopped by the owner after about a minute, to move
  the run to the university cluster; no run had finished. The cluster
  (`cloud-201`) did not answer over SSH from outside the university network,
  and the owner chose to run on the laptop. The partial output (four runs'
  folders under `ml/data/review-load`, 20 MB, and `results/logs`, all
  untracked) was deleted before attempt 2. Not usable.

Total after attempt 1: 1 attempt, 0 usable results, 1,189 lines of
supporting code and 335 lines of tests, about 1 min of run wall time, no
GPU, person's minutes not recorded.

- Attempt 2, 2026-12-11, `run.sh` from `52fc869` on the owner's laptop
  (Apple silicon, macOS; numpy 2.5.4, pandas 3.1.1, matplotlib 3.11.2,
  py-fsrs 6.3.2, `results/logs/versions.log`): 118 tests passed, all 120
  runs, summary and seven figures; 14:51:26 to 15:18:06 UTC, 26 min 40 s
  (`results/logs/wall-time.log`). `sha256sum -c` on
  `dataset_MANIFEST.txt`: 240 files OK. Figures inspected: all readable,
  none empty. Usable.

Total after attempt 2: 2 attempts, 1 usable result, 1,189 lines of
supporting code and 335 lines of tests, about 27 min 40 s of run wall time,
no GPU (CPU only), person's minutes not recorded.

## Source pin

`52fc869` on `main` (attempts 1 and 2), pushed before the run; `run.sh`
refuses a commit that is not on `origin/main`, so the pin cannot be lost to
a rebase.

## Run output

Tracked in this folder: `results/summary.json` (every measure of every
run), `results/tables.md`, `results/figures/`, `results/logs/` (wall time,
versions, tests, the list of runs and each run's log) and
`dataset_MANIFEST.txt` (240 lines: `days.csv` and `clients.csv` of each
run). Not tracked: the daily data itself, `ml/data/review-load/`, 1.5 GB,
from which `summarise.py` computes everything. It is rebuilt from the pin
by `run.sh` in about 27 minutes and checked against the manifest. On
2026-12-11 the owner chose to keep it outside Git, on the owner's laptop at
that path; if it is lost, it is rebuilt from the pin and checked with
`sha256sum -c dataset_MANIFEST.txt`.

## Reproduction

From `ml/` at the source pin, with the environment of `docs/development/ml.md`
and no `data/review-load` folder:

```bash
PY=../.build/app-env/bin/python bash experiments/2026-12-10-review-load/run.sh
```

`run.sh` rewrites `dataset_MANIFEST.txt` from the data it has just made.
The check that a rerun reproduces is a second run, from the pin into a clean
data folder, compared with the manifest the results commit holds:

```bash
git show <results commit>:ml/experiments/2026-12-10-review-load/dataset_MANIFEST.txt \
  | diff - experiments/2026-12-10-review-load/dataset_MANIFEST.txt
```

The versions of numpy, pandas, matplotlib and py-fsrs are in
`results/logs/versions.log`, and py-fsrs's in each run's manifest.

A saved copy of the data is checked with
`sha256sum -c experiments/2026-12-10-review-load/dataset_MANIFEST.txt`.

## Next (not in this experiment)

- A second kind of synthetic player with one memory per move, so shared moves
  are remembered once; then compare scheduling on whole lines with
  scheduling that counts only each line's own moves.
- The three-day study of a batch, and whether its second and third sessions
  should count as reviews.
- Due dates by day instead of exact times, as Anki does for review cards,
  if the session-time worlds show a large difference.
