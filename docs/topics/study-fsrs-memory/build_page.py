"""Write the study page index.md in this folder from its text and figures.py.

    python docs/topics/study-fsrs-memory/build_page.py          # write index.md
    python docs/topics/study-fsrs-memory/build_page.py --check  # exit 1 if index.md differs

The page text lives here; edit this file, not index.md. Needs only the
Python standard library. Styles of the figures and faces are in page.css.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import figures as F  # noqa: E402

OUT = HERE / "index.md"
EXP = "study-fsrs-memory-record.html"  # the experiment record, registered under the study's former record slug
TAB = "ml.experiments.2026-11-14-fsrs-memory.results.tables.md.html"
REC = EXP + "#page-figures-and-number-sources"




def face(eyebrow, title, wide, tall, scope, points=None):
    pts = ""
    if points:
        pts = '<ul class="sfm-pts">' + "".join(
            f'<li{" class=\"is-key\"" if k else ""}><b>{h}</b>{p}</li>' for h, p, k in points) + "</ul>"
    return (f"<!-- slide -->\n<p class=\"slide-eyebrow\">{eyebrow}</p>\n<p class=\"slide-title\">{title}</p>\n"
            f"<div class=\"slide-main sfm-main\">\n<figure class=\"sfm-fig\">{wide}{tall}</figure>\n{pts}\n</div>\n"
            f"<p class=\"slide-scope\">{scope}</p>\n<!-- /slide -->\n")


def figure(fid, svg_, minw, caption, label):
    return (f'<figure id="{fid}">\n<div class="scroll" role="region" aria-label="{label}; scroll horizontally on narrow screens" '
            f'tabindex="0" data-reader-horizontal style="overflow-x:auto">\n<div class="sfm-chart" style="min-width:{minw}px">\n{svg_}\n</div>\n</div>\n'
            f"<figcaption>{caption}</figcaption>\n</figure>\n")


def table(label, minw, md):
    return (f'<div class="scroll" role="region" aria-label="{label}; scroll horizontally on narrow screens" tabindex="0" '
            f'data-reader-horizontal style="overflow-x:auto">\n<div style="min-width:{minw}px">\n\n{md.strip()}\n\n</div>\n</div>\n')


SRC = f'Source: <a href="{TAB}">results tables</a> of the <a href="{EXP}">2026-11-14 experiment</a>; ledger in the <a href="{REC}">experiment record</a>. Generator: this page\'s HTML.'

parts = []
parts.append('''+++
toc = []
title = "Fitting FSRS on FSRS memory"
slug = "study-fsrs-memory"
description = "When simulated players forget the way FSRS-6 says, how close do three FSRS-6 fits get? A synthetic study from 2026-11-14."
brand_sub = "study · 2026-11-14 · synthetic players with FSRS-6 memory"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "study-fsrs-memory/page.css"]
page_only = "Study page of the 2026-11-14 experiment; its record is the experiment record ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md, shown as study-fsrs-memory-record.html."
+++

# Fitting FSRS on FSRS memory
''')

# 1 ---------------------------------------------------------------------------------------
parts.append('<section class="card" id="question">\n\n' + face(
    "The question and the answer",
    "Fitted on pass/fail, FSRS-6 closes 86% of the gap to a perfect predictor",
    F.gap_face(1200), F.gap_face(290, True),
    "Synthetic · 60 test players, 44,560 reviews, exact clock · hidden memory is FSRS-6 per move, so a best case · one run per arm",
    [("Fitting beats the defaults", "A1c and B1 close 86% of the gap; the defaults score worse than a constant.", True),
     ("The true-chance target adds nothing", "B1 is 0.0008 worse than A1c in log-loss.", False),
     ("py-fsrs trails only on the wrong clock", "On calendar days A1 scores 0.6127, A1c 0.6117.", False)]) + f'''
## When players forget the way FSRS says, fitting recovers most of the prediction

<p class="bs-lead">On simulated players whose hidden memory follows FSRS-6, a pass/fail fit closes 86% of the log-loss gap between the default weights and a perfect predictor.</p>

FSRS predicts the chance that a player still knows a line; its 21 weights set how fast that chance falls ([how FSRS models memory](fsrs-memory.html)). FSRS-6 comes with published default weights. Fitting tunes the weights to recorded reviews ([fitting FSRS weights](fsrs-training.html)). This study asks the question in the most favourable setting: **when the simulated players' hidden memory is FSRS-6 itself, does fitting recover it, and how close do three ways of fitting get?**

The three fits, called arms, are A1 (the official py-fsrs optimizer on pass/fail), A1c (the project's shared trainer on pass/fail) and B1 (the shared trainer on the hidden true chance of a clean review, which real players cannot supply). The score is log-loss on reviews of 60 test players the fits never saw: lower is better. The test players have 44,560 reviews. A perfect predictor that knows the hidden true chance scores 0.5735; the defaults score 0.8307. "Gap closed" is (defaults − arm) / (defaults − perfect): the defaults close 0% of the gap and the perfect predictor 100%.

<a href="#fig-logloss">Figure 1</a> answers the three questions of the study:

- **Does fitting beat the defaults?** Yes. A1c (0.6084) and B1 (0.6091) close 86% of the gap. A1 closes 46% when scored on exact elapsed time (0.7135). A constant that always predicts the players' pass rate scores 0.6661, better than the defaults.
- **Does training on the hidden true chance add anything?** No. B1 is 0.0008 worse than A1c ([chapter 4](#target)).
- **Does the py-fsrs optimizer differ from the shared trainer?** Not once the clock is matched. py-fsrs counts whole calendar days; scored that way, A1 reaches 0.6127 and A1c 0.6117 ([chapter 5](#clock)).

{figure("fig-logloss", F.ll_dots_chapter(), 900,
        "<strong>Figure 1.</strong> Exact-clock log-loss of each weight set on test players (filled) and hold-out players (open); lower is better. The hold-out players, generated separately, agree with the test players. The perfect predictor is stated for test players only. " + SRC,
        "Log-loss by weight set")}
These are synthetic results with the fitted model family equal to the hidden one per move. They show what fitting can reach in the best case, not what it will reach on people ([chapter 9](#limits)).

</section>
''')

# 2 ---------------------------------------------------------------------------------------
arms_md = """
| | A1 | A1c | B1 |
|---|---|---|---|
| Trainer | py-fsrs 6.3.2 `Optimizer` (Adam, 5 epochs) | shared trainer `tempo_ml.fsrs.train` (L-BFGS-B, at most 300 iterations) | shared trainer, same settings |
| Learns from | pass or fail of each review | pass or fail of each review | hidden true chance of a clean review |
| Loss | log-loss | log-loss | squared error |
| Elapsed time it trains on | whole calendar days | exact time | exact time |
| Usable with real players | yes | yes | no: a diagnostic |
"""
parts.append('<section class="card" id="setup">\n\n' + face(
    "What was run",
    "Each simulated player forgets by its own FSRS-6 weights; the fits see only the reviews",
    F.design_face(1200), F.design_face(290, True),
    "Synthetic players, 82 opening families, 180 days · one dataset seed per player set · weights start at the FSRS-6 defaults for every arm") + f'''
## Three fits learn one set of weights from 210 simulated players

<p class="bs-lead">Each simulated player carries its own noisy copy of the FSRS-6 weights; each arm fits one global set from 210 players and is scored on players it never saw.</p>

**The hidden memory.** Each of 300 simulated players gets its own 21 FSRS-6 weights: the defaults multiplied by log-normal noise with standard deviation 0.15, with w20, the decay C, set to the player's own value ([synthetic players](synthetic-clients.html)). Memory is tracked per line, but recall is decided per move: each move is recalled with chance R, and a line passes only if every move is, with chance R^M for a line of M player moves. Under the grading rule of the time, a pass meant a review without mistakes ([grading a review](session-grading.html)). After a lapse, hidden stability stays at least 1 day.

**The data.** The players practise for 180 days: 283,149 sessions and 216,271 tested reviews over 82 opening families. <a href="#fig-split">Figure 2</a> shows how they are used. 210 players (149,972 reviews) are used for fitting, 30 are set aside and unused, and 60 (44,560 reviews) are the test players. A separate dataset of 60 new hold-out players (44,484 reviews) checks the result again. Scoring uses tested reviews at least one day after the previous session.

{figure("fig-split", F.split_chapter(), 900,
        "<strong>Figure 2.</strong> Players by role. Fitting sees only the 210 fit players; test and hold-out players are scored only. " + SRC,
        "Players by role")}
**The arms.** All three start at the FSRS-6 defaults and return one global set of 21 weights, the same for every player:

{table("Arms of the study", 620, arms_md)}
B1 is a diagnostic: it tells whether a richer target would help, but only the simulator knows the true chance. The study also scores two references: a constant equal to the fit players' pass rate, and a perfect predictor that outputs the hidden true chance. The [experiment record](study-fsrs-memory-record.html#protocol) lists every setting with its source.

</section>
''')

# 3 ---------------------------------------------------------------------------------------
res_md = """
| Weights | Log-loss | Calibration RMSE (bins) | RMSE vs hidden truth | Mean predicted |
|---|---:|---:|---:|---:|
| Constant pass rate | 0.6661 | 0.7 pp | 20.1 pp | 39.1% |
| FSRS-6 defaults | 0.8307 | 29.9 pp | 32.5 pp | 67.7% |
| A1 · py-fsrs | 0.7135 | 18.1 pp | 24.7 pp | 54.8% |
| A1c · shared trainer | 0.6084 | 2.3 pp | 12.2 pp | 38.9% |
| B1 · true chance | 0.6091 | 2.5 pp | 12.3 pp | 39.2% |
"""
parts.append('<section class="card" id="overestimate">\n\n' + face(
    "Training fixes a large overestimate",
    "The defaults expect 67.7% of reviews to pass; 38.4% do, and pass/fail fitting lands within 1 pp",
    F.over_face(1200), F.over_face(290, True),
    "Synthetic · 60 test players, exact clock · hold-out players agree (observed 37.7%) · RMSE vs truth exists only in a simulator") + f'''
## The default weights expect far more passes than happen

<p class="bs-lead">The defaults predict 67.7% of reviews to pass where 38.4% pass; A1c and B1 predict within 1 percentage point of the observed rate.</p>

Log-loss mixes two things: whether the predicted chances are right on average, and whether they rank reviews correctly. <a href="#fig-mean-pred">Figure 3</a> isolates the first. The default weights expect 67.7% of the test reviews to pass; 38.4% do. That overestimate is why the defaults score worse than a constant. A1c (38.9%) and B1 (39.2%) land within 1 percentage point of the observed rate; A1, scored on exact time, still expects 54.8%.

{figure("fig-mean-pred", F.over_chapter(), 900,
        "<strong>Figure 3.</strong> Mean predicted pass chance of each weight set against the observed pass rate (vertical line), for test and hold-out players, exact clock. " + SRC,
        "Mean predicted pass chance")}
The calibration error (RMSE over bins of similar predictions) falls from 29.9 percentage points for the defaults to 2.3 for A1c. The error against the hidden true chance, which only a simulator can measure, falls from 32.5 to 12.2 percentage points. The metrics are explained on [fitting FSRS weights](fsrs-training.html#metrics).

{table("Prediction metrics on test players", 640, res_md)}
Test players, exact clock ([results tables](ml.experiments.2026-11-14-fsrs-memory.results.tables.md.html)). Hold-out players: observed 37.7%; calibration error 30.0 pp for the defaults, 19.5 for A1, 2.6 for A1c and 2.8 for B1.

</section>
''')

# 4 ---------------------------------------------------------------------------------------
gain_md = """
| Players, clock | Gain of B1 over A1c | 95% interval |
|---|---:|---:|
| Test, exact | −0.0008 | −0.0012 to −0.0004 |
| Hold-out, exact | −0.0006 | −0.0010 to −0.0002 |
| Test, calendar | −0.0004 | −0.0008 to −0.0000 |
| Hold-out, calendar | −0.0001 | −0.0005 to +0.0002 |
"""
parts.append('<section class="card" id="target">\n\n' + face(
    "The true-chance target",
    "Training on the hidden true chance did not help: B1 is 0.0008 worse than pass/fail",
    F.target_face(1200), F.target_face(290, True),
    "Synthetic · paired over the same reviews, 1,000 resamples of whole players · one run per arm · B1 is a diagnostic real players cannot supply") + f'''
## Learning from the hidden true chance adds nothing over pass/fail

<p class="bs-lead">B1, trained on a value only the simulator knows, scores 0.0008 worse in log-loss than A1c, trained on pass or fail.</p>

A pass/fail review carries one bit. The hidden true chance of a clean review carries the whole probability, so B1 might have learned faster or better. It did not. The table compares B1 and A1c on the same reviews: a negative gain means B1 is worse. The interval comes from resampling whole players 1,000 times.

{table("Paired gains of B1 over A1c", 520, gain_md)}
Every interval lies at or below zero except the hold-out calendar one, which includes zero. For scale, A1c gains +0.2223 over the defaults on test players (+0.2099 to +0.2348). The differences between B1 and A1c are tiny either way; an unretained earlier exploration saw reruns move these two arms by up to 0.0003, so differences of that size are not meaningful ([attempts](#attempts)).

This answers the decision the study informs: pass/fail, the only target real players supply, was enough here. It does not show that it is enough for people.

Read the retained comparison tables with care: their legend says a positive gain favours the second-named weights, but the scoring script computes the opposite, and a positive gain favours the first-named ([driver audit](fsrs-training-record.html#clock-presentation-and-uncertainty-limits)). The values on this page follow the computation.

</section>
''')

# 5 ---------------------------------------------------------------------------------------
cal_md = """
| Players | Gain of A1c over A1, calendar days | 95% interval |
|---|---:|---:|
| Test | +0.0010 | −0.0006 to +0.0028 |
| Hold-out | −0.0012 | −0.0027 to +0.0005 |
"""
parts.append('<section class="card" id="clock">\n\n' + face(
    "The clock convention",
    "Scored on the calendar days py-fsrs trains on, A1 matches the shared trainer",
    F.clock_face(1200), F.clock_face(290, True),
    "Synthetic · 60 test players · both clocks score the same reviews · the calendar comparison was added after A1 was first scored") + f'''
## The same history on two clocks: why A1 first looked worse

<p class="bs-lead">py-fsrs counts whole calendar days; scored on that clock, A1 reaches 0.6127 against A1c's 0.6117, and the trainers do not differ.</p>

Elapsed time can be counted in two ways. The shared trainer uses the exact time between sessions. py-fsrs, the library the app schedules with, stamps every review at midnight of its day and counts whole calendar days. <a href="#fig-clock-rule">Figure 4</a> shows the difference on a ruler of days 2 to 5, with a mark at each midnight: a session on day 2.2 and the next on day 2.7 are 0.5 d apart exactly but 0 d apart on the calendar; sessions on day 3.9 and day 4.1 are 0.2 d apart exactly but 1 d apart on the calendar. These positions are an illustration of the rounding, not data.

{figure("fig-clock-rule", F.clock_mech_chapter(), 900, "<strong>Figure 4.</strong> Two pairs of sessions measured on both clocks. Exact time keeps the fraction of a day; calendar days count midnights crossed. Illustration of <code>floor</code>, not data. Source: <code>train_pyfsrs.py</code> of the <a href=\"" + EXP + "\">2026-11-14 experiment</a>. Generator: this page's HTML.", "Exact and calendar elapsed time")}
A1 was first scored only on exact time, where it reached 0.7135 and looked far worse than A1c. Because py-fsrs trains on calendar days, every arm was then also scored on calendar days. Both clocks score the same set of reviews. <a href="#fig-clock">Figure 5</a> shows what changed.

{figure("fig-clock", F.clock_chapter(), 900,
        "<strong>Figure 5.</strong> Log-loss of each weight set on the exact clock (left end of each line) and on calendar days (right end), for test and hold-out players. A1 improves when scored on the clock it trained on; the other weight sets get slightly worse. " + SRC,
        "Log-loss on two clocks")}
On calendar days A1 scores 0.6127 and A1c 0.6117 on test players; on hold-out players A1 is ahead, 0.6133 against 0.6145. Neither difference is distinguishable from zero:

{table("Paired gains of A1c over A1 on calendar days", 520, cal_md)}
The lesson the experiment draws is that the clock used for training and the clock used for scheduling must be the same. It did not establish a trainer advantage either way, and scoring on calendar days does not show that the app uses that clock for every scheduler step ([FSRS training record](fsrs-training-record.html#fsrs-memory-arms-a1-a1c-and-b1)). The defaults also get worse on calendar days (0.9003), so the clock matters for every weight set.

</section>
''')

# 6 ---------------------------------------------------------------------------------------
days_md = """
| Weights | All sessions | < 7 d | 7–30 d | ≥ 30 d | Called too early |
|---|---:|---:|---:|---:|---:|
| Sessions | 57,800 | 55,973 | 1,154 | 673 | |
| FSRS-6 defaults | +0.01 d | −0.01 d | +54.2 d | +236.4 d | 49.3% |
| A1 · py-fsrs | −0.01 d | −0.01 d | −5.5 d | −18.0 d | 53.5% |
| A1c · shared trainer | −0.09 d | −0.09 d | −4.1 d | −21.0 d | 89.3% |
| B1 · true chance | −0.09 d | −0.09 d | −3.0 d | −10.8 d | 89.7% |
"""
parts.append('<section class="card" id="days">\n\n' + face(
    "Days to a 90% pass chance",
    "On long-lived lines the defaults are months late and the fits weeks early",
    F.days_face(1200), F.days_face(290, True),
    "Synthetic · 60 test players, 57,800 sessions, exact clock · median of predicted minus true days · a curve crossing, not reviews saved") + f'''
## Better probabilities still schedule long-lived lines weeks early

<p class="bs-lead">On lines whose true time to a 90% pass chance is 30 days or more, the fitted weights call the review a median 10.8 to 21.0 days early; the defaults are 236.4 days late.</p>

A scheduler uses the model to choose when to review: when the predicted pass chance falls to 90%. The days metric compares that predicted day with the true day from the hidden memory, as predicted minus true, so negative means too early ([days metric](fsrs-training.html#metrics)). The table splits sessions by their true interval.

{table("Days-to-90% error by true interval", 680, days_md)}
60 test players, exact clock, medians; 0 means on time ([results tables](ml.experiments.2026-11-14-fsrs-memory.results.tables.md.html)). Most sessions have true intervals under 7 days, where every weight set is within 0.09 days. The long intervals tell them apart. The defaults are 54.2 days late between 7 and 30 days and 236.4 days late beyond 30. The fits are early instead: −21.0 days for A1c, −18.0 for A1 and −10.8 for B1 beyond 30 days.

A1c and B1 call about 89% of sessions too early, where the defaults call 49.3%. A1 calls 53.5% too early on exact time but 90.3% on calendar days, its own clock. This metric measures a curve crossing, not reviews saved or lines forgotten.

</section>
''')

# 7 ---------------------------------------------------------------------------------------
parts.append('<section class="card" id="weights">\n\n' + face(
    "What the fits learned",
    "The fits move decay C from 0.154 to about the players' 0.500, but the other weights scatter",
    F.weights_face(1200), F.weights_face(290, True),
    "Synthetic · players' weights are in a git-ignored file, so no retained result compares fitted weights with them") + f'''
## Good predictions, but the weights are not shown to be recovered

<p class="bs-lead">All three fits raise the decay C from the default 0.154 to between 0.499 and 0.591, near the players' median of 0.500; the other weights differ between arms that predict almost equally well.</p>

The question "does fitting recover the hidden memory?" has two parts. For predictions, the answer is mostly yes ([chapter 1](#question)). For the weights themselves, the retained files allow only a partial answer.

**Decay C.** The players' decay C has a median of 0.500; the three archetypes use 0.35, 0.50 and 0.65. The FSRS-6 default is 0.154, and the FSRS-6 bounds allow 0.1 to 0.8. A1 fits 0.499, B1 0.563 and A1c 0.591. This looks like recovery, but the players' C describes the recall of one move, while the fitted C describes a single curve for a whole line, whose pass chance R^M falls faster. The closeness is therefore not by itself evidence of recovery.

**The other weights.** <a href="#fig-weights">Figure 6</a> shows all 21 weights. A1c and B1 reach log-loss 0.6084 and 0.6091 with visibly different weights: the initial stability after an Easy first review, w3, is 6.509 for A1c and 10.091 for B1, and w8, which scales growth after a success, is 0.831 and 0.000. All three fits push the Hard multiplier w15 to its upper bound, 1.000. Different weights giving nearly the same predictions suggests the data do not pin every weight down; this was not analysed in the experiment.

{figure("fig-weights", F.weights_chapter(), 1066,
        "<strong>Figure 6.</strong> All 21 FSRS-6 weights of the defaults and the three fits, rounded to 3 decimals; warm cells lie above the default and blue cells below it. " + f'Source: <code>results/scores.json</code> of the <a href="{EXP}">2026-11-14 experiment</a>; full table in the <a href="{EXP}#fitted-weights">experiment record</a>. Generator: this page\'s HTML.',
        "Fitted FSRS-6 weights")}
Each player's own weights are in a git-ignored data file, so no retained result compares the fitted weights with them; weight recovery was not measured.

**Optimizer.** A1c stopped at its 300-iteration limit without converging (412 s); B1 converged after 242 iterations (322 s); A1 took 219 s including data preparation. Stricter stopping might change A1c slightly.

</section>
''')

# 8 ---------------------------------------------------------------------------------------
parts.append('<section class="card" id="attempts">\n\n' + face(
    "Attempts and changed settings",
    "Earlier attempts gave the 1-day lapse floor; the first A1 score added the calendar clock",
    F.attempts_face(1200), F.attempts_face(290, True),
    "First three: earlier 1,000-player simulator, exploratory, code and outputs not kept · fourth: this run, retained") + f'''
## Four attempts, two changes that shaped the run

<p class="bs-lead">Exploration in an earlier simulator led to the 1-day lapse floor and per-move recall; the first A1 score led to scoring every arm on both clocks.</p>

The study was not run in one go. Before it, the same question was explored in a separate 1,000-player simulator that has since been removed. That simulator decided recall once per line. Its variants were never committed, and their code and outputs are not kept, so the numbers below are the experiment record's account, not reproducible evidence ([historical evidence gaps](fsrs-training-record.html#historical-evidence-gaps)).

1. **Per-move recall alone.** Lines locked up: 6% of reviews passed and 92% of sessions were relearning, because a lapse could drive FSRS stability down to 0.01 days. A 1-day lapse floor, as in the earlier memory model, removed this. The run keeps that floor.
2. **The practice policy re-implemented with FSRS memory.** 37% of reviews passed; A1c and B1 closed 85–86% of the gap, and B1 was no better than A1c. On a second machine A1 was identical while A1c and B1 reached different weights with log-loss within 0.0003. This version drew opening families by popularity, unlike the package simulator, so this run supersedes it.
3. **The same policy with recall once per line.** 92% of reviews passed, and no arm beat the defaults: the defaults were within 0.003 log-loss of perfect.
4. **This run, in the package simulator.** A1 was first scored only on exact time (0.7135) and looked far behind A1c. Because py-fsrs trains on calendar days, every arm was then also scored on calendar days ([chapter 5](#clock)). This was a change after seeing a result; the run reports both clocks.

The [experiment record](study-fsrs-memory-record.html#attempts-and-changes) keeps the full account.

</section>
''')

# 9 ---------------------------------------------------------------------------------------
lim_md = """
| | Hidden memory (simulator) | Fitted model (each arm) |
|---|---|---|
| Model family | FSRS-6 | FSRS-6 |
| What one curve describes | one move | a whole line |
| Chance of passing a line | R^M | R |
| Weights | 21 per player | one global set of 21 |
| After a lapse | stability at least 1 day | FSRS-6 forget update, no 1-day floor |
"""
parts.append('<section class="card" id="limits">\n\n' + face(
    "Limits and what came next",
    "The fit shares the hidden model's family, so these scores are a best case for synthetic players",
    F.limits_face(1200), F.limits_face(290, True),
    "Synthetic only · one run per arm · 82 families here, 91 in the 2026-11-13 study · trained weights must not ship as real-player weights") + f'''
## A best case on synthetic players, and the mismatch that came next

<p class="bs-lead">The hidden memory and the fit share the FSRS-6 family, so the gains are an optimistic best case; where they differ, one move against a whole line, set the next study.</p>

**Why the results are optimistic.** The fit is searching for a model of the same family as the one that generated the data. Real players' memory follows no known formula, so a fit on people has no such advantage. The table shows where the two models still differ:

{table("Hidden memory against the fitted model", 560, lim_md)}
**Other limits that change the reading.**

- Synthetic players only. Which memory model resembles real players is open, and the trained weights must not ship as weights for real players.
- One run per arm, and A1c did not converge. Differences of a few ten-thousandths in log-loss are not meaningful.
- The 2026-11-13 study ([fitting on multiplicative memory](study-multiplicative-memory.html)) used 91 opening families and this one 82. Comparing the two studies does not isolate the memory model.
- The days metric measures when a curve crosses 90%, not reviews saved.

**What came next.** The mismatch in the second row of the table mattered most. A line's chance of passing, R^M, falls faster on longer lines, so one FSRS curve cannot fit every line length with one set of weights. The project then decided that FSRS recall means one move, with the line's pass chance derived from it ([move recall record, section 3.2](move-recall-record.html#32-fsrs-recall-means-one-move)), and made FSRS memory the only hidden memory of the simulator. The 2026-11-16 study compares line-level and per-move fitting under the decided grading rule: [fitting per move](study-move-recall.html). Which weights the app ships remains open; the project's next steps are on [direction](direction.html).

The [experiment record](study-fsrs-memory-record.html#page-figures-and-number-sources) lists the source of every number on this page.

</section>
''')

text = "\n".join(parts)
if "--check" in sys.argv[1:]:
    if not OUT.exists() or OUT.read_text() != text:
        sys.exit(f"{OUT} differs from build_page.py output; run build_page.py")
    print(f"{OUT.name} is up to date ({len(text.encode())} bytes)")
else:
    OUT.write_text(text)
    print(f"wrote {OUT} ({len(text.encode())} bytes)")
