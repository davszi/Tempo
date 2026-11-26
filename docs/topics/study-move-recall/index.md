+++
toc = []
title = "Line-level or per-move recall"
slug = "study-move-recall"
description = "The move-recall study on simulated players: under the decided grading rule, per-move FSRS predicts the pass chance better than line-level FSRS, and the two per-move training targets tie."
brand_sub = "study · per-move versus line-level FSRS · simulated players"
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "study-move-recall/study-move-recall.css"]
math = true
page_only = "Study page of the 2026-11-16 experiment; its record is the experiment record ml/experiments/2026-11-16-move-recall/2026-11-16-move-recall.md, shown as study-move-recall-record.html."
+++

# Line-level or per-move recall

<section class="card" id="question">

<!-- slide -->
<p class="slide-eyebrow">The question and the answer</p>
<p class="slide-title">Per-move FSRS closes 80–81% of the gap to a perfect predictor; line-level FSRS closes 33–34%</p>
<div class="slide-main"><div class="smr-split">
<div class="smr smr-stack">
<div class="smr-hbar" role="img" aria-label="Share of the log-loss gap from the untrained FSRS-6 defaults to a perfect predictor that each arm closes on test players: A1 32.7%, A1c 34.0%, A1c-pass 80.4%, A1c-acc 81.0%, reference A1c-R 81.8%. Thin bars: hold-out players, 29.9%, 30.9%, 76.2%, 75.4%, 75.6%.">
<p class="smr-group">Line-level: R means the whole line</p>
<p class="smr-hlab">A1 <small>py-fsrs</small></p><span class="smr-htrack"><i style="--v:32.7"></i><i class="is-hold" style="--v:29.9"></i></span><p class="smr-hval">32.7%<small>29.9%</small></p>
<p class="smr-hlab">A1c <small>shared trainer</small></p><span class="smr-htrack"><i style="--v:34.0"></i><i class="is-hold" style="--v:30.9"></i></span><p class="smr-hval">34.0%<small>30.9%</small></p>
<p class="smr-group is-per">Per-move: R means one move</p>
<p class="smr-hlab">A1c-pass <small>pass/fail</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:80.4"></i><i class="is-hold" style="--v:76.2"></i></span><p class="smr-hval is-per">80.4%<small>76.2%</small></p>
<p class="smr-hlab">A1c-acc <small>accuracy</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:81.0"></i><i class="is-hold" style="--v:75.4"></i></span><p class="smr-hval is-per">81.0%<small>75.4%</small></p>
<p class="smr-hlab">A1c-R <small>hidden truth</small></p><span class="smr-htrack smr-hrow-ref"><i style="--v:81.8"></i><i class="is-hold" style="--v:75.6"></i></span><p class="smr-hval">81.8%<small>75.6%</small></p>
<p></p><p class="smr-axis"><span style="--v:0">0%<b class="smr-wide"> untrained</b></span><span style="--v:100"><b class="smr-wide">perfect </b>100%</span></p><p></p>
</div>
<p class="smr-key"><span><i></i>test players</span><span><i class="is-thin"></i>hold-out players</span><span><i class="is-per"></i>per-move arms</span><span><i class="is-ref"></i>simulator-only reference</span></p>
</div>
<ol class="slide-points">
<li class="is-key"><b>Per-move recall predicts passes better</b><p>Q1 is established: lower log-loss in all three simulated populations and on hold-out players.</p></li>
<li><b>The two per-move targets tie</b><p>Training on accuracy or on pass/fail made no difference shown, also with 60 of 180 days of history.</p></li>
</ol>
</div></div>
<p class="slide-scope">Test players of three simulated populations · 22,851 reviews · share of the log-loss gap closed · nothing measured on people</p>
<!-- /slide -->

## Does per-move FSRS predict the pass chance better than line-level FSRS?

<p class="bs-lead">Yes, on simulated players: under the decided grading rule, an FSRS model whose recall means one move predicts whether a review passes better than one whose recall means the whole line, and the choice between the two per-move training targets made no difference.</p>

**The question.** A Repeating review of a line passes when the player makes at most a fixed number of mistakes, which grows with the line's length ([Grading a review](session-grading.html)). To decide when a line is due, the app needs the chance that the next review passes: the *pass chance*. FSRS can give it in two ways. In a **line-level** model the FSRS forgetting curve predicts passing the whole line directly. In a **per-move** model FSRS predicts recalling one move of the line, and a binomial formula turns that into the pass chance of a line of that length. [From one move to a line](move-recall.html) teaches both ideas; this page reports the study that compared them.

Design arithmetic had predicted the outcome: no single FSRS curve can draw the new-rule pass chance for several line lengths at once (it misses by up to 0.136), while per-move recall followed by the formula fits it exactly ([move recall record, section 3.2](move-recall-record.html#32-fsrs-recall-means-one-move)). The study asks whether that matters when models are fitted to the reviews of simulated players. The study also asks which of two per-move training targets to use, and whether the trainer matters.

**The answer.** [Figure 1](#fig-gap) places each trained arm on one scale: 0% is the untrained FSRS-6 defaults, 100% is a perfect predictor that knows each simulated player's hidden pass chance. The line-level arms close 33–34% of that gap; the per-move arms close 80–81%. Hold-out players, who were not used in any fit, give the same order: 30–31% and 75–76%. Between the two per-move arms there is no difference shown, also when they are fitted on only the first 60 of 180 days.

<figure class="smr-fig" id="fig-gap">
<div class="smr-scroll" role="region" aria-label="Figure 1, gap closed per arm; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-hbar" role="img" aria-label="Gap closed in test log-loss: A1 32.7%, A1c 34.0%, A1c-pass 80.4%, A1c-acc 81.0%, A1c-R 81.8%. Hold-out: 29.9%, 30.9%, 76.2%, 75.4%, 75.6%.">
<p class="smr-group">Line-level arms</p>
<p class="smr-hlab">A1 <small>py-fsrs Optimizer</small></p><span class="smr-htrack"><i style="--v:32.7"></i><i class="is-hold" style="--v:29.9"></i></span><p class="smr-hval">32.7%<small>29.9%</small></p>
<p class="smr-hlab">A1c <small>shared trainer</small></p><span class="smr-htrack"><i style="--v:34.0"></i><i class="is-hold" style="--v:30.9"></i></span><p class="smr-hval">34.0%<small>30.9%</small></p>
<p class="smr-group is-per">Per-move arms</p>
<p class="smr-hlab">A1c-pass <small>trained on pass/fail</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:80.4"></i><i class="is-hold" style="--v:76.2"></i></span><p class="smr-hval is-per">80.4%<small>76.2%</small></p>
<p class="smr-hlab">A1c-acc <small>trained on accuracy</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:81.0"></i><i class="is-hold" style="--v:75.4"></i></span><p class="smr-hval is-per">81.0%<small>75.4%</small></p>
<p class="smr-group">Simulator-only reference</p>
<p class="smr-hlab">A1c-R <small>trained on hidden recall</small></p><span class="smr-htrack smr-hrow-ref"><i style="--v:81.8"></i><i class="is-hold" style="--v:75.6"></i></span><p class="smr-hval">81.8%<small>75.6%</small></p>
<p></p><p class="smr-axis"><span style="--v:0">0% (untrained defaults)</span><span style="--v:50">50%</span><span style="--v:100">100% (perfect predictor)</span></p><p></p>
</div>
<p class="smr-key"><span><i></i>test players</span><span><i class="is-thin"></i>hold-out players</span><span><i class="is-ref"></i>reference, not usable with real players</span></p>
</div>
</div>
<figcaption><strong>Figure 1.</strong> Share of the log-loss gap between the untrained FSRS-6 defaults and the perfect predictor that each arm closes, mean over three simulated populations. Thick bars: test players; thin bars: hold-out players. Values from <a href="ml.experiments.2026-11-16-move-recall.results.tables.md.html">results/tables.md</a>; drawn in this page's source.</figcaption>
</figure>

**Log-loss** scores a predicted chance against what happened: it is small when the model gave a high chance to reviews that passed and a low chance to reviews that failed, and it punishes confident mistakes hardest. Lower is better. The scale of Figure 1 is $(\text{defaults} - \text{arm}) / (\text{defaults} - \text{perfect})$ on mean test log-loss:

<div class="scroll" role="region" aria-label="Log-loss per arm; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| Arm | R means | Test log-loss | Hold-out log-loss | Gap closed, test | Gap closed, hold-out |
|---|---|---|---|---|---|
| Untrained FSRS-6 defaults | the line | 0.2123 | 0.2202 | 0% | 0% |
| A1 | the line | 0.2033 | 0.2115 | 32.7% | 29.9% |
| A1c | the line | 0.2029 | 0.2112 | 34.0% | 30.9% |
| A1c-pass | one move | 0.1902 | 0.1980 | 80.4% | 76.2% |
| A1c-acc | one move | 0.1900 | 0.1982 | 81.0% | 75.4% |
| A1c-R (reference) | one move | 0.1898 | 0.1982 | 81.8% | 75.6% |
| Perfect predictor | hidden pass chance | 0.1848 | 0.1910 | 100% | 100% |

</div>
</div>

**Why not 100%.** Every simulated player has its own 21 FSRS weights; each arm fits one shared set for all of them, so part of the gap is player variation that no shared set can remove. Fitting weights per player was not part of this study.

**Scope.** Everything here comes from simulated players: test players of three populations, 22,851 scored reviews, 92.7% of them passed. Nothing is measured on people. The [experiment record](study-move-recall-record.html#page-figures-and-number-sources) cites every number to its file.

</section>

<section class="card" id="fixed-in-advance">

<!-- slide -->
<p class="slide-eyebrow">Fixed before the run</p>
<p class="slide-title">Three questions and the bar for a verdict were written down before any fit; everything else is exploratory</p>
<div class="slide-main"><div class="smr-split is-left">
<div class="smr smr-qs">
<div class="smr-q"><span class="is-mono">Q1</span><b>Does R mean one move or the line?</b><small>A1c → A1c-pass</small></div>
<div class="smr-q"><span class="is-mono">Q2</span><b>Accuracy or pass/fail as the target?</b><small>A1c-pass → A1c-acc, also on 60 days</small></div>
<div class="smr-q"><span class="is-mono">Q3</span><b>py-fsrs or the shared trainer?</b><small>A1 → A1c</small></div>
</div>
<div class="smr smr-stack">
<div class="smr-tree" role="img" aria-label="The bar: per test player, the log-loss difference between two arms. If the 95% interval of a paired bootstrap over 180 players with 2,000 resamples excludes zero and the sign is the same in all three populations, the difference is established. If the interval excludes zero but the signs differ, it is inconclusive. If the interval includes zero, no difference is shown.">
<div class="smr-node"><b>Per player: log-loss of b − a</b><small>mean over the player's reviews</small></div>
<p class="smr-arrow">pool</p>
<div class="smr-node is-test"><b>95% interval excludes 0?</b><small>paired bootstrap, 180 players, 2,000 resamples</small></div>
<p class="smr-arrow">yes</p>
<div class="smr-node is-test"><b>Same sign in all three populations?</b></div>
<div class="smr-no"><p class="smr-arrow">no</p><p class="smr-out is-none">No difference shown</p></div>
</div>
<div class="smr-outs" style="flex-direction:row!important;justify-content:flex-end!important"><p class="smr-out is-warm">signs differ: inconclusive</p><p class="smr-out is-key">same sign: established</p></div>
<p class="smr-chips"><b>Exploratory</b><span>pass rate by length</span><span>days error</span><span>A1c-R reference</span><span>per archetype</span></p>
</div>
</div></div>
<p class="slide-scope">PLAN.md written 2026-11-16 before any run · metric: log-loss of the predicted pass chance on test players · the bar is not changed after results</p>
<!-- /slide -->

## Which questions were confirmatory, and what counted as an answer

<p class="bs-lead">Three comparisons, their metric and their bar were fixed in the study's plan before any model was fitted; every other result on this page is exploratory and is labelled so.</p>

The [plan](ml.experiments.2026-11-16-move-recall.plan.md.html) was written on 2026-11-16, before the run. Its three confirmatory questions each compare two arms that differ in one respect:

- **Q1, meaning of R.** Does a per-move model (A1c-pass) predict the pass outcome better than the line-level model (A1c), with everything else equal?
- **Q2, training target.** Between the two per-move arms, does training on accuracy (A1c-acc) predict better than training on pass/fail through the pass chance (A1c-pass)? And with less history, the first 60 of 180 days?
- **Q3, trainer.** Do the official py-fsrs Optimizer (A1) and the project's shared trainer (A1c) differ when both use the app's clock?

**The metric** is the log-loss of the predicted pass chance against pass or fail on the test players' reviews. **The bar** turns a comparison into a verdict in two steps, drawn in [Figure 2](#fig-bar). For every test player, take the mean log-loss difference between the two arms over that player's reviews. Resample the 180 test players of all three populations 2,000 times (a paired bootstrap) to get a 95% interval for the mean difference. The difference is **established** when the interval excludes 0 *and* the mean difference has the same sign in each of the three populations; **inconclusive** when the interval excludes 0 but the signs differ; otherwise **no difference shown**. The plan says the bar is not changed after results.

<figure class="smr-fig" id="fig-bar">
<div class="smr-scroll" role="region" aria-label="Figure 2, the bar; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-tree" role="img" aria-label="Decision flow of the bar: per-player log-loss difference, then whether the 95% bootstrap interval excludes zero, then whether all three populations agree in sign. Outcomes: established, inconclusive, no difference shown.">
<div class="smr-node"><b>Per test player: mean log-loss of arm b − arm a</b><small>negative favours b</small></div>
<p class="smr-arrow">pool</p>
<div class="smr-node is-test"><b>Does the 95% interval exclude 0?</b><small>paired bootstrap over 180 players, 2,000 resamples</small></div>
<p class="smr-arrow">yes</p>
<div class="smr-node is-test"><b>Same sign in all three populations?</b><small>per-population mean differences</small></div>
<div class="smr-no"><p class="smr-arrow">no</p><p class="smr-out is-none">No difference shown</p></div>
</div>
<div class="smr-outs" style="flex-direction:row!important;justify-content:flex-end!important"><p class="smr-out is-warm">no: inconclusive</p><p class="smr-out is-key">yes: established</p></div>
</div>
</div>
<figcaption><strong>Figure 2.</strong> The bar of the plan as a decision: two tests in order, three possible verdicts. Source: <a href="ml.experiments.2026-11-16-move-recall.plan.md.html#metrics-and-analysis">PLAN.md, Metrics and analysis</a>; drawn in this page's source.</figcaption>
</figure>

**Exploratory.** The plan names everything else as exploratory: results per player archetype, the error in days until a review is due, how well per-move recall itself is recovered, the reference arm A1c-R and personalisation (which was not run). Two views on this page were added after the run, when the comparison script was extended: the pass rate by line length and the perfect-predictor scale of Figure 1. They change no planned number. The [experiment record](study-move-recall-record.html#question-and-kinds-of-result) gives the plan's lines.

</section>

<section class="card" id="setup">

<!-- slide -->
<p class="slide-eyebrow">Setup</p>
<p class="slide-title">Five arms train on the same simulated players; they differ only in trainer, training target and what R means</p>
<div class="slide-main">
<div class="smr smr-grid" style="--rows:5;--cols:5" role="img" aria-label="Arms grid. A1: py-fsrs Optimizer, pass/fail, R means the line, pass chance is R. A1c: shared trainer, pass/fail, the line, R. A1c-pass: shared trainer, pass/fail through the pass chance, one move, pass chance from R and M. A1c-acc: shared trainer, accuracy, one move, pass chance from R and M. A1c-R: shared trainer, hidden per-move recall, one move, simulator-only reference.">
<div class="smr-col is-labels"><span class="is-head"></span><span>Trainer</span><span>Trained on</span><span>R means</span><span>Pass chance</span></div>
<div class="smr-col is-line"><span class="is-head">A1<small>line-level baseline, the app's training path</small></span><span data-k="Trainer" class="is-diff">py-fsrs Optimizer</span><span data-k="Trained on">pass or fail</span><span data-k="R means">the line</span><span data-k="Pass chance">R</span></div>
<div class="smr-col is-line"><span class="is-head">A1c<small>line-level baseline</small></span><span data-k="Trainer">shared trainer</span><span data-k="Trained on">pass or fail</span><span data-k="R means">the line</span><span data-k="Pass chance">R</span></div>
<div class="smr-col is-per"><span class="is-head">A1c-pass<small>per-move, approach 2</small></span><span data-k="Trainer" class="is-same">shared trainer</span><span data-k="Trained on" class="is-diff">pass or fail through p_pass</span><span data-k="R means" class="is-diff">one move</span><span data-k="Pass chance" class="is-diff">p_pass(R, M)</span></div>
<div class="smr-col is-per"><span class="is-head">A1c-acc<small>per-move, approach 1</small></span><span data-k="Trainer" class="is-same">shared trainer</span><span data-k="Trained on" class="is-diff">accuracy, weighted by M</span><span data-k="R means" class="is-diff">one move</span><span data-k="Pass chance" class="is-diff">p_pass(R, M)</span></div>
<div class="smr-col is-ref"><span class="is-head">A1c-R<small>simulator-only reference</small></span><span data-k="Trainer" class="is-same">shared trainer</span><span data-k="Trained on">hidden per-move recall</span><span data-k="R means">one move</span><span data-k="Pass chance">p_pass(R, M)</span></div>
</div>
<dl class="slide-facts"><div><dt>Populations</dt><dd>3 seeds</dd></div><div><dt>Players</dt><dd>300 each, 180 days</dd></div><div><dt>Split</dt><dd>70% / 10% / 20% fit, val., test</dd></div><div><dt>Hold-out</dt><dd>60 new per population</dd></div><div><dt>Fits</dt><dd>24 on one A100</dd></div></dl>
</div>
<p class="slide-scope">Simulated players with FSRS-6 hidden memory · decided grading rule · catalog of 2,719 lines · app clock · personalisation not run</p>
<!-- /slide -->

## Setup: five arms, three simulated populations, one clock

<p class="bs-lead">All arms see the same simulated reviews, start from the FSRS-6 defaults and use the app's clock; they differ only in the trainer, the training target and whether R means one move or the whole line.</p>

**The arms.** Two line-level baselines and two per-move approaches, plus one reference that only a simulator can train:

<div class="scroll" role="region" aria-label="The five arms; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:680px">

| Arm | Trainer | Trained on | R means | Predicted pass chance | Role |
|---|---|---|---|---|---|
| A1 | py-fsrs 6.3.2 Optimizer | pass or fail | the line | R | line-level baseline; the app's training path |
| A1c | shared trainer (L-BFGS-B on an A100) | pass or fail | the line | R | line-level baseline on the shared trainer |
| A1c-pass | shared trainer | pass or fail, through `p_pass(R, M)` | one move | `p_pass(R, M)` | per-move, approach 2 |
| A1c-acc | shared trainer | accuracy, the share of moves right first time, weighted by M | one move | `p_pass(R, M)` | per-move, approach 1 |
| A1c-R | shared trainer | the hidden per-move recall | one move | `p_pass(R, M)` | reference; exists only in simulation |

</div>
</div>

Here M is the number of the player's moves in the line and `p_pass(R, M)` the binomial pass chance taught on [From one move to a line](move-recall.html). "Trainer" in Q3 is a package of differences, not one setting: the optimizer, how gradients are computed, py-fsrs's own memory replay with learning steps, and py-fsrs's cap of 64 reviews per card. The [training approaches](move-recall-approaches.html) record describes the two per-move targets.

**The players.** Three populations of simulated players, generated from seeds 20261111, 20261121 and 20261131, each with 300 players (100 per archetype) practising for 180 days. Every population is split by archetype into 70% for fitting, 10% for validation and 20% for testing, so each arm is fitted on 210 players and tested on 60 per population. Each population also has 60 new hold-out players from their own seeds, who are used only to score the fitted weights. For the reduced-data version of Q2 the same players are cut to their first 60 days for fitting; scoring still uses the full 180 days. All players have FSRS-6 hidden memory and are graded by the decided rule on the current catalog of 2,719 lines.

**The run.** 24 fits: 3 populations × 5 arms, plus 3 × 3 reduced-data arms. They ran on one A100 for 47 min 12 s, 0.8 of the 3 A100-hours agreed. All 21 shared-trainer fits converged. A1 failed twice for environment reasons before it ran; every score was then recomputed locally from the saved weights and matched the cluster's within 6e-17. The [experiment record](study-move-recall-record.html#attempts) lists all seven attempts.

</section>

<section class="card" id="verdicts">

<!-- slide -->
<p class="slide-eyebrow">Verdicts on the three questions</p>
<p class="slide-title">Only the meaning of R passes the bar: per-move recall lowers log-loss by 0.0121, in all three populations</p>
<div class="slide-main"><div class="smr smr-stack">
<div class="smr-forest" role="img" aria-label="Change in test log-loss, arm b minus arm a, with 95% intervals. Q1 A1c to A1c-pass: −0.0121, interval −0.0143 to −0.0099, established. Q2 A1c-pass to A1c-acc: −0.0002, interval −0.0004 to +0.0001, no difference shown. Q2 on 60 days: −0.0000, interval −0.0004 to +0.0003, no difference shown. Q3 A1 to A1c: −0.0003, interval −0.0006 to −0.0000, inconclusive.">
<p class="smr-flab">Q1 meaning of R<small>A1c → A1c-pass</small></p>
<div class="smr-ftrack smr-frow-key"><span class="smr-ci" style="--a:-0.0143;--b:-0.0099"></span><span class="smr-seed" style="--v:-0.0129"></span><span class="smr-seed" style="--v:-0.0125"></span><span class="smr-seed" style="--v:-0.0107"></span><span class="smr-mean" style="--v:-0.0121"></span></div>
<p class="smr-verdict is-key">established<small>−0.0121</small></p>
<p class="smr-flab">Q2 training target<small>A1c-pass → A1c-acc</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0004;--b:0.0001"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:0.0000"></span><span class="smr-mean" style="--v:-0.0002"></span></div>
<p class="smr-verdict">no difference shown<small>−0.0002</small></p>
<p class="smr-flab">Q2, first 60 days<small>A1c-pass → A1c-acc</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0004;--b:0.0003"></span><span class="smr-seed" style="--v:0.0003"></span><span class="smr-seed" style="--v:-0.0006"></span><span class="smr-seed" style="--v:0.0001"></span><span class="smr-mean" style="--v:-0.0000"></span></div>
<p class="smr-verdict">no difference shown<small>−0.0000</small></p>
<p class="smr-flab">Q3 trainer<small>A1 → A1c</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0006;--b:-0.0000"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:-0.0007"></span><span class="smr-seed" style="--v:0.0001"></span><span class="smr-mean" style="--v:-0.0003"></span></div>
<p class="smr-verdict is-warm">inconclusive<small>−0.0003</small></p>
<p class="smr-faxis"><span style="--v:-0.015">−0.015</span><span style="--v:-0.010">−0.010</span><span style="--v:-0.005">−0.005</span><span style="--v:0">0</span></p>
<p class="smr-fnote">← arm b better · change in test log-loss, b − a · bar: 95% interval · large dot: mean · small dots: the three populations</p>
</div>
</div></div>
<p class="slide-scope">Paired bootstrap over 180 test players, 2,000 resamples · simulated players · Q2 and Q3 differences are too small to show at this scale</p>
<!-- /slide -->

## Verdicts: the meaning of R matters, the per-move target and the trainer do not

<p class="bs-lead">By the plan's bar, per-move recall is established as the better predictor of the pass outcome; the two per-move targets show no difference, also with a third of the history; the trainer comparison is inconclusive and small.</p>

[Figure 3](#fig-verdicts) draws each comparison on one axis. A difference left of zero means the second arm (b) predicts better.

<figure class="smr-fig" id="fig-verdicts">
<div class="smr-scroll" role="region" aria-label="Figure 3, verdicts; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-forest" role="img" aria-label="Interval plot of the four confirmatory comparisons; values as in the table below.">
<p class="smr-flab">Q1 meaning of R<small>A1c → A1c-pass</small></p>
<div class="smr-ftrack smr-frow-key"><span class="smr-ci" style="--a:-0.0143;--b:-0.0099"></span><span class="smr-seed" style="--v:-0.0129"></span><span class="smr-seed" style="--v:-0.0125"></span><span class="smr-seed" style="--v:-0.0107"></span><span class="smr-mean" style="--v:-0.0121"></span></div>
<p class="smr-verdict is-key">established</p>
<p class="smr-flab">Q2 training target<small>A1c-pass → A1c-acc</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0004;--b:0.0001"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:0.0000"></span><span class="smr-mean" style="--v:-0.0002"></span></div>
<p class="smr-verdict">no difference shown</p>
<p class="smr-flab">Q2, first 60 days<small>A1c-pass → A1c-acc</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0004;--b:0.0003"></span><span class="smr-seed" style="--v:0.0003"></span><span class="smr-seed" style="--v:-0.0006"></span><span class="smr-seed" style="--v:0.0001"></span><span class="smr-mean" style="--v:-0.0000"></span></div>
<p class="smr-verdict">no difference shown</p>
<p class="smr-flab">Q3 trainer<small>A1 → A1c</small></p>
<div class="smr-ftrack"><span class="smr-ci" style="--a:-0.0006;--b:-0.0000"></span><span class="smr-seed" style="--v:-0.0003"></span><span class="smr-seed" style="--v:-0.0007"></span><span class="smr-seed" style="--v:0.0001"></span><span class="smr-mean" style="--v:-0.0003"></span></div>
<p class="smr-verdict is-warm">inconclusive</p>
<p class="smr-faxis"><span style="--v:-0.015">−0.015</span><span style="--v:-0.010">−0.010</span><span style="--v:-0.005">−0.005</span><span style="--v:0">0</span></p>
<p class="smr-fnote">← arm b better · change in mean test log-loss, b − a</p>
</div>
</div>
</div>
<figcaption><strong>Figure 3.</strong> Change in test log-loss for each confirmatory comparison. Bar: 95% paired-bootstrap interval over 180 test players, 2,000 resamples; large dot: mean; small dots: the three populations. Values from <a href="ml.experiments.2026-11-16-move-recall.results.tables.md.html">results/tables.md</a>; drawn in this page's source.</figcaption>
</figure>

<div class="scroll" role="region" aria-label="Verdict table; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:720px">

| Question | a → b | Mean change (b − a) | 95% interval | Per population | Verdict |
|---|---|---|---|---|---|
| Q1 meaning of R | A1c → A1c-pass | −0.0121 | [−0.0143, −0.0099] | −0.0129, −0.0125, −0.0107 | established |
| Q2 training target | A1c-pass → A1c-acc | −0.0002 | [−0.0004, +0.0001] | −0.0003, −0.0003, +0.0000 | no difference shown |
| Q2, first 60 days | A1c-pass → A1c-acc | −0.0000 | [−0.0004, +0.0003] | +0.0003, −0.0006, +0.0001 | no difference shown |
| Q3 trainer | A1 → A1c | −0.0003 | [−0.0006, −0.0000] | −0.0003, −0.0007, +0.0001 | inconclusive |

</div>
</div>

- **Q1.** Per-move recall lowers test log-loss by 0.0121 on average, every population agrees, and hold-out players show the same order (Figure 1). It is the only established difference.
- **Q2.** The two per-move targets are equivalent here. The records had expected the accuracy target to fit better, and more so with less data ([training approaches, section 6](move-recall-approaches.html#6-expectations-and-how-they-are-tested)); that was not borne out. With only the first 60 days for fitting, the two arms reach the same mean test log-loss, 0.1905, against 0.2036 for the line-level A1c.
- **Q3.** The trainers differ by 0.0003, and the sign changes between populations: inconclusive by the bar, and small in any case.

<!-- fold: experiment Gap closed on the scale the plan defined -->
The plan measured the gap against the reference arm A1c-R instead of a perfect predictor. On that scale A1c-pass reaches 98.4% on test players and 100.8% on hold-out players: more than the reference, because A1c-R is trained on the hidden per-move recall, not on the pass outcome, so it is not a ceiling. The experiment record and this page therefore use the perfect predictor; both scales are in [results/tables.md](ml.experiments.2026-11-16-move-recall.results.tables.md.html).
<!-- /fold -->

</section>

<section class="card" id="by-length">

<!-- slide -->
<p class="slide-eyebrow">Pass rate by line length · exploratory</p>
<p class="slide-title">Line-level FSRS predicts nearly one pass rate for all lengths; per-move FSRS follows the jumps the mistake limits make</p>
<div class="slide-main"><div class="smr smr-stack">
<div class="smr-plot" role="img" aria-label="Pass rate by the player's moves in the line, 3 to 13. Observed: 73.1% at 3 moves, 98.0% at 4, falling to 89.2% at 7, 99.0% at 8, falling to 92.5% at 12, 99.0% at 13. A1c-pass follows: 71.7%, 97.9%, 89.1%, 98.7%, 90.6%, 99.0%. Line-level A1c stays between 81.2% and 96.0%.">
<div class="smr-yaxis"><span style="--y:70">70%</span><span style="--y:80">80%</span><span style="--y:90">90%</span><span style="--y:100">100%</span></div>
<div class="smr-area">
<span class="smr-band is-top" style="--a:2.5;--b:3.5"><span>0</span></span><span class="smr-band" style="--a:3.5;--b:7.5"><span>1 mistake allowed</span></span><span class="smr-band" style="--a:7.5;--b:12.5"><span>2 mistakes allowed</span></span><span class="smr-band" style="--a:12.5;--b:13.5"><span>3</span></span>
<svg viewBox="2.5 -100 11 30" preserveAspectRatio="none" aria-hidden="true"><polyline class="is-grid" points="2.5,-80 13.5,-80"/><polyline class="is-grid" points="2.5,-90 13.5,-90"/><polyline class="is-line" points="3,-81.2 4,-95.5 5,-94.3 6,-92.5 7,-90.7 8,-95.7 9,-95.6 10,-94.1 11,-92.5 12,-90.9 13,-96.0"/><polyline class="is-per" points="3,-71.7 4,-97.9 5,-95.9 6,-92.9 7,-89.1 8,-98.7 9,-98.1 10,-96.3 11,-94.1 12,-90.6 13,-99.0"/></svg>
<span class="smr-dot" style="--x:3;--y:73.1"></span><span class="smr-dot" style="--x:4;--y:98.0"></span><span class="smr-dot" style="--x:5;--y:96.0"></span><span class="smr-dot" style="--x:6;--y:92.8"></span><span class="smr-dot" style="--x:7;--y:89.2"></span><span class="smr-dot" style="--x:8;--y:99.0"></span><span class="smr-dot" style="--x:9;--y:98.7"></span><span class="smr-dot" style="--x:10;--y:96.7"></span><span class="smr-dot" style="--x:11;--y:93.1"></span><span class="smr-dot" style="--x:12;--y:92.5"></span><span class="smr-dot" style="--x:13;--y:99.0"></span>
<span class="smr-note" style="--x:4.4;--y:73"><b>At 3 moves</b><span class="is-obs">observed</span><span class="is-obs">73.1%</span><span class="is-line">A1c</span><span class="is-line">81.2%</span><span class="is-per">A1c-pass</span><span class="is-per">71.7%</span></span>
</div>
<div class="smr-xaxis"><span style="--x:3">3</span><span style="--x:4">4</span><span style="--x:5">5</span><span style="--x:6">6</span><span style="--x:7">7</span><span style="--x:8">8</span><span style="--x:9">9</span><span style="--x:10">10</span><span style="--x:11">11</span><span style="--x:12">12</span><span style="--x:13">13+</span></div>
<p class="smr-xtitle">player's moves in the line</p>
</div>
<p class="smr-key"><span><i class="is-dot"></i>observed pass rate</span><span><i class="is-per"></i>A1c-pass, per move</span><span><i class="is-line"></i>A1c, line-level (dashed)</span></p>
</div></div>
<p class="slide-scope">Test players of all three populations · 22,851 reviews, from 2,496 at 3 moves to 102 at 13 or more · exploratory, added after the run · simulated players</p>
<!-- /slide -->

## By line length: the line-level model cannot follow the mistake limits

<p class="bs-lead">The observed pass rate jumps up wherever the grading rule allows one more mistake and falls within each band; the per-move arms follow it, while the line-level arm predicts nearly the same rate for every length.</p>

The decided rule allows no mistake on lines of up to 3 player moves, one on 4–7, two on 8–12 and three on 13 or more. A line with one more move is harder to pass inside a band, but the first line of the next band gets an extra mistake and becomes much easier. [Figure 4](#fig-length) shows the result on the test players' 22,851 reviews: the observed rate (white dots) rises from 73.1% at 3 moves to 98.0% at 4, falls to 89.2% at 7, and jumps again to 99.0% at 8.

<figure class="smr-fig" id="fig-length">
<div class="smr-scroll" role="region" aria-label="Figure 4, pass rate by line length; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-plot" role="img" aria-label="Pass rate by line length for observed reviews, A1c-pass and A1c; values in the table below.">
<div class="smr-yaxis"><span style="--y:70">70%</span><span style="--y:80">80%</span><span style="--y:90">90%</span><span style="--y:100">100%</span></div>
<div class="smr-area">
<span class="smr-band is-top" style="--a:2.5;--b:3.5"><span>0</span></span><span class="smr-band" style="--a:3.5;--b:7.5"><span>1 mistake allowed</span></span><span class="smr-band" style="--a:7.5;--b:12.5"><span>2 mistakes allowed</span></span><span class="smr-band" style="--a:12.5;--b:13.5"><span>3</span></span>
<svg viewBox="2.5 -100 11 30" preserveAspectRatio="none" aria-hidden="true"><polyline class="is-grid" points="2.5,-80 13.5,-80"/><polyline class="is-grid" points="2.5,-90 13.5,-90"/><polyline class="is-line" points="3,-81.2 4,-95.5 5,-94.3 6,-92.5 7,-90.7 8,-95.7 9,-95.6 10,-94.1 11,-92.5 12,-90.9 13,-96.0"/><polyline class="is-per" points="3,-71.7 4,-97.9 5,-95.9 6,-92.9 7,-89.1 8,-98.7 9,-98.1 10,-96.3 11,-94.1 12,-90.6 13,-99.0"/></svg>
<span class="smr-dot" style="--x:3;--y:73.1"></span><span class="smr-dot" style="--x:4;--y:98.0"></span><span class="smr-dot" style="--x:5;--y:96.0"></span><span class="smr-dot" style="--x:6;--y:92.8"></span><span class="smr-dot" style="--x:7;--y:89.2"></span><span class="smr-dot" style="--x:8;--y:99.0"></span><span class="smr-dot" style="--x:9;--y:98.7"></span><span class="smr-dot" style="--x:10;--y:96.7"></span><span class="smr-dot" style="--x:11;--y:93.1"></span><span class="smr-dot" style="--x:12;--y:92.5"></span><span class="smr-dot" style="--x:13;--y:99.0"></span>
<span class="smr-note" style="--x:4.4;--y:73"><b>At 3 moves</b><span class="is-obs">observed</span><span class="is-obs">73.1%</span><span class="is-line">A1c</span><span class="is-line">81.2%</span><span class="is-per">A1c-pass</span><span class="is-per">71.7%</span></span>
</div>
<div class="smr-xaxis"><span style="--x:3">3</span><span style="--x:4">4</span><span style="--x:5">5</span><span style="--x:6">6</span><span style="--x:7">7</span><span style="--x:8">8</span><span style="--x:9">9</span><span style="--x:10">10</span><span style="--x:11">11</span><span style="--x:12">12</span><span style="--x:13">13+</span></div>
<p class="smr-xtitle">player's moves in the line</p>
</div>
<p class="smr-key"><span><i class="is-dot"></i>observed pass rate</span><span><i class="is-per"></i>A1c-pass, per move</span><span><i class="is-line"></i>A1c, line-level (dashed)</span></p>
</div>
</div>
<figcaption><strong>Figure 4.</strong> Pass rate by the player's moves in the line on test players of all populations: observed, and the mean pass chance predicted by A1c-pass and A1c. Shaded bands: the mistake limit of the decided rule. Values from <a href="ml.experiments.2026-11-16-move-recall.results.tables.md.html">results/tables.md</a>; drawn in this page's source.</figcaption>
</figure>

A1c-pass tracks the observed rate at every length: 71.7% at 3 moves, 97.9% at 4. The line-level A1c cannot: its one forgetting curve has no input for the line's length, so it predicts 81.2% at 3 moves and 94–96% at 4–5, too high for short lines and too low after each jump. A1c-acc lies within 0.3 percentage points of A1c-pass at every length. Few reviews come from lines of 11 or more moves, so the right end of the plot is noisier.

<!-- fold: experiment All lengths, all arms -->
<div class="scroll" role="region" aria-label="Pass rate by line length; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:720px">

| Moves | Mistakes allowed | Reviews | Observed | Hidden pass chance | Untrained | A1c | A1c-pass | A1c-acc |
|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 2,496 | 73.1% | 72.9% | 87.2% | 81.2% | 71.7% | 71.9% |
| 4 | 1 | 5,654 | 98.0% | 98.0% | 94.8% | 95.5% | 97.9% | 98.0% |
| 5 | 1 | 4,804 | 96.0% | 95.9% | 94.2% | 94.3% | 95.9% | 96.1% |
| 6 | 1 | 3,990 | 92.8% | 93.0% | 93.2% | 92.5% | 92.9% | 93.1% |
| 7 | 1 | 2,972 | 89.2% | 89.5% | 92.2% | 90.7% | 89.1% | 89.4% |
| 8 | 2 | 1,032 | 99.0% | 98.7% | 94.8% | 95.7% | 98.7% | 98.8% |
| 9 | 2 | 782 | 98.7% | 98.1% | 94.8% | 95.6% | 98.1% | 98.2% |
| 10 | 2 | 544 | 96.7% | 95.7% | 93.9% | 94.1% | 96.3% | 96.4% |
| 11 | 2 | 289 | 93.1% | 94.5% | 93.1% | 92.5% | 94.1% | 94.3% |
| 12 | 2 | 186 | 92.5% | 91.0% | 91.8% | 90.9% | 90.6% | 90.5% |
| 13 or more | 3 | 102 | 99.0% | 98.9% | 95.0% | 96.0% | 99.0% | 99.1% |

</div>
</div>
<!-- /fold -->

</section>

<section class="card" id="timing">

<!-- slide -->
<p class="slide-eyebrow">Timing · exploratory</p>
<p class="slide-title">Training worsens the line-level model's timing to 11.5 days off; per-move training improves it to 5.5</p>
<div class="slide-main"><div class="smr-split">
<div class="smr smr-stack">
<div class="smr-hbar" style="--max:12" role="img" aria-label="Median absolute error in days until the pass chance falls to 0.9: untrained defaults 6.42, A1 8.47, A1c 11.48, A1c-pass 5.53, A1c-acc 5.75, A1c-R 6.05.">
<p class="smr-hlab">Untrained <small>FSRS-6 defaults</small></p><span class="smr-htrack smr-hrow-ref"><i style="--v:6.42"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">6.42</p>
<p class="smr-hlab">A1 <small>line</small></p><span class="smr-htrack"><i style="--v:8.47"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">8.47</p>
<p class="smr-hlab">A1c <small>line</small></p><span class="smr-htrack smr-hrow-alert"><i style="--v:11.48"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval" style="color:var(--warm)!important">11.48</p>
<p class="smr-hlab">A1c-pass <small>per move</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:5.53"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval is-per">5.53</p>
<p class="smr-hlab">A1c-acc <small>per move</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:5.75"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval is-per">5.75</p>
<p></p><p class="smr-axis"><span style="--v:0">0 days</span><span style="--v:12">12 days</span></p><p></p>
</div>
<p class="smr-key"><span><i class="is-dash"></i>untrained defaults, 6.42 days</span></p>
</div>
<ol class="slide-points">
<li class="is-key"><b>Per-move arms improve both scores</b><p>Lower log-loss and a smaller timing error than the untrained defaults; A1c-pass is a median +0.25 days late.</p></li>
<li class="is-alert"><b>Line-level training trades timing for log-loss</b><p>A1c's log-loss improves, but its due dates move further off: a median +3.4 days late.</p></li>
</ol>
</div></div>
<p class="slide-scope">Days until the hidden pass chance falls to 0.9 · median absolute error on test players, mean over three populations · not comparable with the 2026-11-13 and 2026-11-14 experiments</p>
<!-- /slide -->

## Timing: when would each arm make a line due?

<p class="bs-lead">Asked when a line's pass chance will fall to 0.9, the per-move arms are off by a median 5.5–5.8 days, better than the untrained defaults; the line-level arms are off by more after training than before.</p>

The scheduler's question is not only how likely a pass is now, but when the pass chance will reach the 0.9 target. For each test review the study compares the predicted number of days until that crossing with the true number from the player's hidden memory. [Figure 5](#fig-days) shows the median absolute error.

<figure class="smr-fig" id="fig-days">
<div class="smr-scroll" role="region" aria-label="Figure 5, days error per arm; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-hbar" style="--max:12" role="img" aria-label="Median absolute days error per arm: defaults 6.42, A1 8.47, A1c 11.48, A1c-pass 5.53, A1c-acc 5.75, A1c-R 6.05.">
<p class="smr-hlab">Untrained <small>FSRS-6 defaults</small></p><span class="smr-htrack smr-hrow-ref"><i style="--v:6.42"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">6.42</p>
<p class="smr-hlab">A1 <small>line-level</small></p><span class="smr-htrack"><i style="--v:8.47"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">8.47</p>
<p class="smr-hlab">A1c <small>line-level</small></p><span class="smr-htrack smr-hrow-alert"><i style="--v:11.48"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">11.48</p>
<p class="smr-hlab">A1c-pass <small>per move</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:5.53"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval is-per">5.53</p>
<p class="smr-hlab">A1c-acc <small>per move</small></p><span class="smr-htrack smr-hrow-per"><i style="--v:5.75"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval is-per">5.75</p>
<p class="smr-hlab">A1c-R <small>reference</small></p><span class="smr-htrack"><i style="--v:6.05"></i><span class="smr-refline" style="--v:6.42"></span></span><p class="smr-hval">6.05</p>
<p></p><p class="smr-axis"><span style="--v:0">0 days</span><span style="--v:6">6</span><span style="--v:12">12 days</span></p><p></p>
</div>
<p class="smr-key"><span><i class="is-dash"></i>untrained defaults, 6.42 days</span></p>
</div>
</div>
<figcaption><strong>Figure 5.</strong> Median absolute error, in days, of the predicted time until the pass chance falls to 0.9, test players, mean over three populations. Dashed line: the untrained defaults. Values from <a href="ml.experiments.2026-11-16-move-recall.results.tables.md.html">results/tables.md</a>; drawn in this page's source.</figcaption>
</figure>

Training a line-level model lowers its log-loss but worsens its timing: A1 is off by 8.47 days, A1c by 11.48 (11.5), against 6.42 for the untrained defaults. The per-move arms improve both: A1c-pass 5.53 (5.5), A1c-acc 5.75. Signed, the median A1c-pass prediction is +0.25 days late and A1c's +3.4 days late. A line-level model has only one decay for all lengths, so a curve fitted to pass rates averaged over lengths places the 0.9 crossing badly for short and long lines; this is an inference from Figure 4, not a separate measurement.

The days are defined with the pass chance of the decided rule, introduced on 2026-11-16. They are not comparable with the days reported by the 2026-11-13 and 2026-11-14 experiments, which used the earlier rule.

</section>

<section class="card" id="shipped">

<!-- slide -->
<p class="slide-eyebrow">What shipped</p>
<p class="slide-title">The app loads the per-move weights into a line-level scheduler, so short lines fall below a 0.9 pass chance before they are due</p>
<div class="slide-main"><div class="smr-split is-left">
<div class="smr smr-chain">
<div class="smr-node"><b>A1c-pass fit, population 20261111</b><small>recall means one move</small></div>
<div class="smr-node"><b><code>backend/fitted_global.csv</code></b><small>since commit fd3fe89, loaded by the web app and the terminal demo</small></div>
<div class="smr-node is-alert"><b>py-fsrs Scheduler: due at R = 0.9</b><small>line-level: the line's length is not used</small></div>
</div>
<div class="smr smr-stack">
<div class="smr-hbar" style="--min:0.6;--max:1" role="img" aria-label="Pass chance of a line at its due date when per-move recall R is 0.9: 3 moves 0.729, 6 moves 0.886, 10 moves 0.930, 14 moves 0.956. Target: 0.9.">
<p class="smr-group">Pass chance when the app makes a line due</p>
<p class="smr-hlab">3 moves</p><span class="smr-htrack smr-hrow-alert"><i style="--v:0.729"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval" style="color:var(--warm)!important">0.729</p>
<p class="smr-hlab">6 moves</p><span class="smr-htrack"><i style="--v:0.886"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.886</p>
<p class="smr-hlab">10 moves</p><span class="smr-htrack"><i style="--v:0.930"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.930</p>
<p class="smr-hlab">14 moves</p><span class="smr-htrack"><i style="--v:0.956"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.956</p>
<p></p><p class="smr-axis"><span style="--v:0.6">0.6</span><span style="--v:0.9"><b class="smr-wide">target </b>0.9</span><span class="smr-wide" style="--v:1">1.0</span></p><p></p>
</div>
<p class="smr-key"><span><i class="is-dash"></i>decided target: due at a 0.9 pass chance, at per-move recall R*(M)</span></p>
</div>
</div></div>
<p class="slide-scope">Design arithmetic: pass chance at per-move recall 0.9 under the binomial assumption, not a measurement · which weights ship is a team decision</p>
<!-- /slide -->

## What shipped, and the pairing that is still open

<p class="bs-lead">Since commit fd3fe89 the app loads the per-move A1c-pass weights of one population, but it still makes a line due when that recall falls to 0.9, without the line's length; the decided records say the two must change together.</p>

**What the app loads.** `backend/fitted_global.csv` holds the A1c-pass fit of population 20261111. Its 21 values equal the experiment's saved parameters for that arm, whose file says the recall means one move. Commit `fd3fe89` made this the default for the web app and the terminal demo. The weights are fitted on simulated players, not on people.

**How the app schedules.** The app's engine gives those weights to a py-fsrs `Scheduler` with its default desired retention of 0.9. A line is therefore due when the fitted recall falls to 0.9, whatever its length. With per-move weights that recall is the recall of *one move*, so the pass chance of the whole line at its due date depends on the length, as [Figure 6](#fig-shipped) shows: a 3-move line, which allows no mistake, is due only when its pass chance has fallen to 0.729; a 14-move line, which allows three, is due at 0.956.

<figure class="smr-fig" id="fig-shipped">
<div class="smr-scroll" role="region" aria-label="Figure 6, pass chance at the due date; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal>
<div class="smr smr-stack">
<div class="smr-hbar" style="--min:0.6;--max:1" role="img" aria-label="Pass chance at per-move recall 0.9 for 3, 6, 10 and 14 moves: 0.729, 0.886, 0.930, 0.956, against the 0.9 target.">
<p class="smr-hlab">3 moves <small>no mistake allowed</small></p><span class="smr-htrack smr-hrow-alert"><i style="--v:0.729"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.729</p>
<p class="smr-hlab">6 moves <small>1 mistake allowed</small></p><span class="smr-htrack"><i style="--v:0.886"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.886</p>
<p class="smr-hlab">10 moves <small>2 mistakes allowed</small></p><span class="smr-htrack"><i style="--v:0.930"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.930</p>
<p class="smr-hlab">14 moves <small>3 mistakes allowed</small></p><span class="smr-htrack"><i style="--v:0.956"></i><span class="smr-refline" style="--v:0.9"></span></span><p class="smr-hval">0.956</p>
<p></p><p class="smr-axis"><span style="--v:0.6">0.6</span><span style="--v:0.9">0.9</span><span style="--v:1">1.0</span></p><p></p>
</div>
<p class="smr-key"><span><i class="is-dash"></i>decided target, a 0.9 pass chance</span></p>
</div>
</div>
<figcaption><strong>Figure 6.</strong> Pass chance of a line when its per-move recall is 0.9, the point at which the current scheduler makes it due, for four line lengths. Design arithmetic under the binomial assumption, from the <a href="move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance">move recall record, sections 3.3</a> and <a href="move-recall-record.html#5-rejected-alternatives">5</a>; drawn in this page's source.</figcaption>
</figure>

**What was decided instead.** The decided scheduler makes each line due when its *pass chance* falls to 0.9, which means a different per-move recall for each length, $R^*(M)$:

<div class="scroll" role="region" aria-label="Per-move target by line length; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:520px">

| Moves in the line | 3 | 6 | 10 | 14 |
|---|---|---|---|---|
| Pass chance at per-move recall 0.9 (current scheduler) | 0.729 | 0.886 | 0.930 | 0.956 |
| Per-move recall at a 0.9 pass chance, $R^*(M)$ (decided) | 0.9655 | 0.9074 | 0.8842 | 0.8691 |

</div>
</div>

**INVARIANT:** per-move weights and the $R^*(M)$ scheduler ship together; line-level weights in the new scheduler would be equally wrong. This is the [move recall record's rule](move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance), not a new one.

**Why the pairing is open.** The per-length scheduler is not implemented in the app ([implementation targets](move-recall-record.html#6-implementation-targets)), and which weights ship is a team decision taken together with that change; the study's input to it is "either per-move arm, not a line-level arm" ([which weights ship](move-recall-record.html#74-which-weights-ship)). Until then, per-move weights in the line-level scheduler are an unresolved difference, not an accepted choice. The [experiment record](study-move-recall-record.html#what-shipped-and-the-unresolved-pairing) cites the code lines.

</section>

<section class="card" id="limits-next">

<!-- slide -->
<p class="slide-eyebrow">Limits and next</p>
<p class="slide-title">Every result holds for simulated players; real players and the app's per-length scheduler are not tested yet</p>
<div class="slide-main">
<div class="smr smr-grid is-one" style="--rows:5;--cols:3;--lab:13em" role="img" aria-label="Evidence matrix. Per-move predicts passes better: established on simulated players, not measured on real players. The two per-move targets: no difference shown on simulated players; on real players it depends on whether mistakes cluster. Independent mistakes: true by construction in simulation; to be checked on real reviews. Due at a 0.9 pass chance: per-move timing error 5.5 to 5.8 days in simulation; not measured on real players; not implemented in the app.">
<div class="smr-col is-labels"><span class="is-head"></span><span>Per-move predicts passes better</span><span>The two per-move targets</span><span>Mistakes are independent</span><span>Due at a 0.9 pass chance</span></div>
<div class="smr-col is-per"><span class="is-head">Simulated players<small>this study</small></span><span data-k="Per-move predicts passes better" class="smr-cell is-ok"><b>Established</b><small>Q1, all three populations</small></span><span data-k="The two per-move targets" class="smr-cell is-ok"><b>No difference shown</b><small>Q2, also on 60 days</small></span><span data-k="Mistakes are independent" class="smr-cell"><b>True by construction</b><small>so the pass chance formula is exact here</small></span><span data-k="Due at a 0.9 pass chance" class="smr-cell is-ok"><b>Timing error 5.5–5.8 days</b><small>per-move arms, exploratory</small></span></div>
<div class="smr-col"><span class="is-head">Real players</span><span data-k="Per-move predicts passes better" class="smr-cell is-open"><b>Not measured</b></span><span data-k="The two per-move targets" class="smr-cell is-open"><b>Not measured</b><small>depends on whether mistakes cluster</small></span><span data-k="Mistakes are independent" class="smr-cell is-open"><b>Not checked</b><small>needs M and k from real reviews</small></span><span data-k="Due at a 0.9 pass chance" class="smr-cell is-open"><b>Not measured</b></span></div>
<div class="smr-col"><span class="is-head">The app</span><span data-k="Per-move predicts passes better" class="smr-cell"><b>Per-move weights loaded</b><small>fd3fe89</small></span><span data-k="The two per-move targets" class="smr-cell is-open"><b>Team decision</b></span><span data-k="Mistakes are independent" class="smr-cell"><b>Not applicable</b></span><span data-k="Due at a 0.9 pass chance" class="smr-cell is-alert"><b>Not implemented</b><small>due at per-move recall 0.9</small></span></div>
</div>
</div>
<p class="slide-scope">One shared set of weights per arm · personalisation not run · next steps across studies: Direction</p>
<!-- /slide -->

## Limits, and what comes next

<p class="bs-lead">The study settles a modelling question for simulated players only; whether real players' mistakes behave the same way, which per-move target suits them and how the app should schedule are still open.</p>

**Where each result stands.** On simulated players, Q1 is established and Q2 shows no difference, also with 60 days of history; the per-move arms time the crossing of a 0.9 pass chance within a median 5.5–5.8 days (exploratory). None of this is measured on real players, and the app does not yet schedule by the pass chance.

**Limits that change what the results mean.**

- **Simulated players only.** In the simulator every move of a review is recalled independently with the same per-move recall, so the binomial pass chance is exact by construction. Real players may make mistakes in clusters, for example after forgetting a branch point; then the formula overstates the pass chance, and which per-move target suits them is open ([move recall record, section 4](move-recall-record.html#4-simulator-assumption)). The Q2 tie may not carry over: the two targets differ exactly in how they react to clustered mistakes ([training approaches](move-recall-approaches.html#5-side-by-side)).
- **One shared set of weights per arm.** Each simulated player has its own weights; personalisation was not run, so the part of the gap the per-move arms leave open (Figure 1) is attributed to player variation but not measured further.
- **One generator.** The three populations and the hold-out players come from one simulator configuration with different seeds; agreement across them shows the result is stable to resampling, not that it holds for differently built players.
- **The app does not match the decided scheduler** (previous chapter); the timing results describe the decided scheduler, not what the app does today.
- **Days are not comparable** with the 2026-11-13 and 2026-11-14 experiments, and the logs of A1's two failed attempts were overwritten.

**What comes next**, from the experiment record and the move recall record:

- The team decides which weights ship, together with the app's per-length scheduler at $R^*(M)$ ([move recall record, section 7.4](move-recall-record.html#74-which-weights-ship)).
- Once the app records the number of moves and mistakes of each review, real reviews can check the binomial assumption: the pass rate at the due date by line length, and the spread of mistakes ([section 7.3](move-recall-record.html#73-checking-the-binomial-assumption-on-real-reviews)).
- The step-back review across the three finished experiments (2026-11-13, 2026-11-14, 2026-11-16) is due, pending the go-ahead.
- Whether the study's datasets stay outside Git is still to be decided; until then the experiment is formally not complete.

The project's direction across all studies is on [Direction](direction.html). The [experiment record](study-move-recall-record.html#limits) holds the full limits, with the [limits the page adds](study-move-recall-record.html#limits-added-by-the-study-page).

</section>
