+++
toc = [
  ["Two rows per review", "#schema"],
  ["The generated files", "#generated-files"],
  ["Grades and their inputs", "#grading"],
  ["Checking against people", "#calibration"],
]
title = "Simulated review dataset"
slug = "review-dataset"
description = "What one simulated review leaves behind: a row any app could record, hidden truth kept beside it for scoring, the grading inputs the export carries, and the planned check against human players."
brand_sub = "session export · hidden truth · human calibration"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "review-dataset/review-dataset.css"]
math = true
+++

# Simulated review dataset

<section class="card" id="schema">
<!-- slide -->
<p class="slide-eyebrow">Simulated review dataset · one review</p>
<p class="slide-title">Each review writes a row any app could record, and a hidden row only the simulator knows</p>
<div class="slide-main"><div class="rd-f1">
<div class="rd-f1-name"><b>Move events</b><span>first attempts and retries; kept in memory, never written</span></div>
<ol class="rd-moves" aria-label="Five moves with their attempt times">
<li><span>move 1</span><b>1300 ms</b></li>
<li><span>move 2</span><b>1100 ms</b></li>
<li><span>move 3</span><b>1250 ms</b></li>
<li class="is-miss"><span>move 4 · wrong, retried</span><b><s>1900</s> then 1400 ms</b></li>
<li><span>move 5</span><b>1150 ms</b></li>
</ol>
<p class="rd-sum"><svg class="rd-arrow" viewBox="0 0 16 32" aria-hidden="true"><path d="M8 1V24"/><path class="rd-head" d="M8 31L2 22H14Z"/></svg><span>sum of all six attempts gives <b>total time</b>; four of five right first time gives <b>accuracy</b></span></p>
<div class="rd-f1-name is-obs"><b>sessions.csv</b><span>observable: a real app could log the same</span></div>
<dl class="rd-cells is-obs">
<div><dt>agent_name</dt><dd class="is-mono">synth_balanced_007</dd></div>
<div><dt>opening_name</dt><dd>Italian Game: Scotch Gambit</dd></div>
<div><dt>review_status</dt><dd>review</dd></div>
<div><dt>t_days</dt><dd>3.2</dd></div>
<div><dt>grade</dt><dd>2 Hard</dd></div>
<div><dt>total_time_ms</dt><dd>8100</dd></div>
<div><dt>accuracy</dt><dd>0.8</dd></div>
</dl>
<p class="rd-line"><b>observable above</b><i>·</i><span>hidden below, at the same row position</span></p>
<div class="rd-f1-name is-hid"><b>ground_truth.csv</b><span>hidden: simulator state, used only to score</span></div>
<dl class="rd-cells is-hid">
<div><dt>line_id</dt><dd>2565</dd></div>
<div><dt>num_moves</dt><dd>5</dd></div>
<div><dt>blunders</dt><dd>1</dd></div>
<div><dt>retrievability</dt><dd>0.956149</dd></div>
<div><dt>p_pass</dt><dd>0.982403</dd></div>
<div><dt>stability (days)</dt><dd>8.0 → 12.715509</dd></div>
<div><dt>reps</dt><dd>3 → 4</dd></div>
</dl>
</div></div>
<p class="slide-scope">Illustrative review: move times chosen by hand, other values computed with the package's own formulas · not a row of a generated dataset · no human telemetry has been collected</p>
<!-- /slide -->

<span id="review-dataset-schema--human-calibration-pipeline"></span>

## A review leaves an observable row and a hidden row

<p class="bs-lead">Every simulated review writes one row of seven fields that a real app could also record, and one row of hidden memory state, known only to the simulator, at the same position in a second file.</p>

For example, one review of a 5-move opening line with one mistake writes the observable row `synth_balanced_007,Italian Game: Scotch Gambit,review,3.2,2,8100,0.8`. In the hidden file, the same review records the two chances the simulator used to produce it: the per-move recall 0.956149 and the pass chance 0.982403. The [worked example](#schema-example) below explains each field.

A synthetic player is a simulated person with its own speed and memory ([Synthetic players](synthetic-clients.html)). When it reviews a line, it plays the line's moves from memory. Each move has a first attempt, and a wrong first attempt is taken back and retried. When the review ends, the simulator writes two rows at once. [Figure 1](#fig-destinations) shows where each part of the review is kept, in the simulator and in the app a real player uses.

<figure class="rd-fig" id="fig-destinations">
<div class="rd-dest" role="table" aria-label="Where each part of one review is kept, in the app and in the simulator">
<div class="rd-h" role="columnheader">Part of a review</div><div class="rd-h" role="columnheader">The app a real player uses</div><div class="rd-h" role="columnheader">The simulator</div>
<div class="rd-k" role="rowheader">Move attempts<small>right or wrong, and how long each took</small></div>
<div class="is-obs" role="cell" data-who="The app"><span class="rd-tag">stored</span>Every attempt is a <code>practice_events</code> row with its correctness and its browser-measured time.</div>
<div class="is-gone" role="cell" data-who="The simulator"><span class="rd-tag">not written</span>Kept in memory while the review is graded, then dropped.</div>
<div class="rd-k" role="rowheader">Seven-field summary<small>who, which line, grade, time, accuracy</small></div>
<div class="is-obs" role="cell" data-who="The app"><span class="rd-tag">computable</span>The stored attempts hold everything it needs; no export to the trainer exists.</div>
<div class="is-obs" role="cell" data-who="The simulator"><span class="rd-tag">observable</span>One row of <code>sessions.csv</code>.</div>
<div class="rd-k" role="rowheader">Memory state<small>recall chance, stability, practice count</small></div>
<div class="is-hid" role="cell" data-who="The app"><span class="rd-tag">does not exist</span>A person's memory cannot be read; it can only be estimated.</div>
<div class="is-hid" role="cell" data-who="The simulator"><span class="rd-tag">hidden</span>The same row position of <code>ground_truth.csv</code>.</div>
</div>
<figcaption><strong>Figure 1.</strong> Where each part of one review is kept. The app stores more of what it observes than the simulator writes. Only the simulator has the hidden memory. Generator: this page's HTML; inputs: <a href="review-dataset-record.html#23-observable-and-hidden-outputs">observable and hidden outputs</a>.</figcaption>
</figure>

**The observable row.** The seven fields of `sessions.csv` say who played (`agent_name`), which line (`opening_name`) and what kind of session it was (`review_status`: first exposure, guided learning, an unassisted review, or a review after a failed one). They also give how many days passed since the line was last practised (`t_days`), the grade from 1 Again to 4 Easy, the summed time of every attempt including retries (`total_time_ms`), and the share of moves right on the first attempt (`accuracy`). A real app sees all of this. The [record](review-dataset-record.html#21-csv-columns--specifications) gives each field's type, units and permitted values.

**The hidden row.** `ground_truth.csv` holds what the simulator used to produce the review, at the same row position. It records the per-move recall chance before the review (`retrievability`) and the chance of passing the line (`p_pass`). It also records the memory stability and the practice count, each before and after the review, the line's identifier and move count, and the number of first-attempt mistakes. No person can report these values about themselves.

<span id="schema-example"></span>**A worked example.** The face above draws one illustrative review. A balanced player reviews *Italian Game: Scotch Gambit* (catalog line `2565`, played from White, 5 moves) 3.2 days after the last practice. The move times are chosen by hand: 1300, 1100, 1250, 1900 (wrong, then 1400 on the retry) and 1150 ms. The rest follows from the package's own formulas:

```text
sessions.csv      synth_balanced_007,Italian Game: Scotch Gambit,review,3.2,2,8100,0.8
ground_truth.csv  line_id 2565, num_moves 5, blunders 1, retrievability 0.956149, p_pass 0.982403,
                  stability 8.0 -> 12.715509 days, reps 3 -> 4
```

One mistake in five moves gives accuracy 0.8, and the six attempts sum to 8100 ms. One mistake is the most a 5-move line allows without failing, so the review is graded 2, Hard ([Grading a review](session-grading.html)). The recall of 0.956149 follows from a stability of 8.0 days and 3.2 elapsed days. The grade Hard raises the stability to 12.715509 days and the practice count from 3 to 4. These numbers are an illustration, not a row of any generated dataset. The [record](review-dataset-record.html#24-worked-example-one-illustrative-review) shows how each was computed.

**What identifies a line.** Opening names are not unique: *Italian Game: Giuoco Pianissimo* names 4 lines of the catalog. The simulator keeps names unique within one player's repertoire. The trainer, the code that fits FSRS weights, can therefore key a card by player and name. A card is one player's line, the unit whose memory state the trainer follows. The app keys lines by `line_id`. How an export of human reviews would keep that identity is an open decision. The [record](review-dataset-record.html#21-csv-columns--specifications) states it with a provisional recommendation.

Some rows update the line's memory state but are left out of the training loss: guided sessions and reviews less than one day after the previous one. The [training explanation](fsrs-training.html#state-replay) shows this exclusion, the loss mask.

</section>

<section class="card" id="generated-files">
<!-- slide -->
<p class="slide-eyebrow">Simulated review dataset · one generator run</p>
<p class="slide-title">The fit uses only the observable files; the hidden files score its predictions</p>
<div class="slide-main"><div class="rd-f2">
<div class="rd-inputs">
<div class="rd-box"><h4>Configuration</h4><p>population, days, seed</p></div>
<div class="rd-box"><h4>Opening catalog</h4><p>real lines and their moves</p></div>
</div>
<svg class="rd-arrow rd-a1" viewBox="0 0 30 20" aria-hidden="true"><path d="M2 10H21"/><path class="rd-head" d="M29 10L20 4V16Z"/></svg>
<div class="rd-box rd-gen"><span class="rd-lab">generate</span>
<ol>
<li><span><b>Draw players</b>traits, side, repertoire</span></li>
<li><span><b>Practise day by day</b>a policy picks the lines</span></li>
<li><span><b>Play each review</b>writes one observable and one hidden row</span></li>
</ol></div>
<svg class="rd-arrow rd-a2 is-top" viewBox="0 0 30 20" aria-hidden="true"><path d="M2 10H21"/><path class="rd-head" d="M29 10L20 4V16Z"/></svg>
<svg class="rd-arrow rd-a2 is-bot" viewBox="0 0 30 20" aria-hidden="true"><path d="M2 10H21"/><path class="rd-head" d="M29 10L20 4V16Z"/></svg>
<div class="rd-files is-obs"><span class="rd-lab">observable</span><code>sessions.csv</code><code>repertoires.csv</code><small>reviews, and each player's lines with move counts</small></div>
<div class="rd-files is-hid"><span class="rd-lab">hidden</span><code>ground_truth.csv</code><code>clients.csv</code><code>memory_weights.csv</code><small>memory state, traits, hidden FSRS weights</small></div>
<svg class="rd-arrow rd-a3 is-top" viewBox="0 0 30 20" aria-hidden="true"><path d="M2 10H21"/><path class="rd-head" d="M29 10L20 4V16Z"/></svg>
<svg class="rd-arrow rd-a3 is-bot" viewBox="0 0 30 20" aria-hidden="true"><path d="M2 10H21"/><path class="rd-head" d="M29 10L20 4V16Z"/></svg>
<div class="rd-box rd-reader is-top"><h4>Trainer</h4><p>fits FSRS weights, as it could on human data</p></div>
<div class="rd-box rd-reader is-bot"><h4>Scorer</h4><p>compares predictions with the hidden truth</p><span class="rd-except">one diagnostic arm fits on hidden recall; never shipped</span></div>
<div class="rd-manifest"><code>manifest.json</code><span>configuration, counts, source commit and a hash of every CSV in the folder</span></div>
<p class="rd-align"><svg class="rd-arrow" viewBox="0 0 30 20" aria-hidden="true" style="width:3cqi;height:2cqi"><path d="M2 10H28"/></svg><span>Hidden rows match the sessions by <b>row position</b>, not by a key: reorder one file and the scores are wrong.</span></p>
</div></div>
<p class="slide-scope">Package generator <code>tempo_ml.simulator.generate</code> as of this page · the backend demo producer writes the same seven columns without hidden files</p>
<!-- /slide -->

## One run writes six files, and the observable–hidden boundary decides what the fit may use

<p class="bs-lead">Training reads only the files an app could also produce, while the hidden files serve only to score its predictions and must stay in the same row order as the sessions they match.</p>

The generator takes a configuration (how many players of each kind, how many days, a random seed) and the opening catalog. It draws each player's traits, side and repertoire. It then lets every player practise day by day under a practice policy and plays each chosen review from the player's hidden memory. Each review writes its observable and hidden rows in the same step, so the two files line up row for row. The table below lists the six files and the side of the boundary that each is on.

<div class="scroll" role="region" aria-label="The six files of one generator run; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:640px">

| File | What it holds | Side | Read by |
|---|---|---|---|
| `sessions.csv` | One row per review, the seven fields of [Figure 1](#fig-destinations) | Observable | Trainer |
| `repertoires.csv` | Each player's lines and their move counts | Observable: the app knows its lines | Trainer (move counts) |
| `ground_truth.csv` | Hidden memory state per review, row-aligned with `sessions.csv` | Hidden | Scorer |
| `clients.csv` | Each player's traits, practice habits and repertoire size | Hidden | Scorer (forgetting power); training script (profile label, only to split players into fit and test groups) |
| `memory_weights.csv` | Each player's hidden FSRS weights | Hidden | Not read by training or scoring |
| `manifest.json` | Configuration, counts, catalog identity, file hashes, source commit | Reproduction evidence | People checking a run |

</div>
</div>

**Why the boundary matters.** The trainer's own description gives the reason: it uses only observable columns so that the same code works on human data. A fit that reads only what a real history could supply can then be measured from outside, against hidden truth: the hidden rows that the fit never saw. The one exception is a diagnostic training arm, which fits against the hidden per-move recall. An arm is one of the training variants that the experiments compare. This diagnostic arm shows how close a fit could get with perfect information. It is unavailable for real players, and its weights are never copied into the app ([Fitting FSRS weights](fsrs-training.html)). The record gives the [code locations of each read](review-dataset-record.html#23-observable-and-hidden-outputs).

<figure class="rd-fig" id="fig-alignment">
<div class="rd-rows">
<div class="rd-panel"><h4>Aligned: row i scores row i</h4>
<div class="rd-pair"><span class="rd-ph is-obs">sessions.csv</span><span></span><span class="rd-ph">ground_truth.csv</span>
<span class="rd-r is-obs">row 0 · Scotch</span><i aria-hidden="true"></i><span class="rd-r is-hid">row 0 · Scotch</span>
<span class="rd-r is-obs">row 1 · Berlin</span><i aria-hidden="true"></i><span class="rd-r is-hid">row 1 · Berlin</span>
<span class="rd-r is-obs">row 2 · Najdorf</span><i aria-hidden="true"></i><span class="rd-r is-hid">row 2 · Najdorf</span>
</div></div>
<div class="rd-panel is-bad"><h4>Reordered: still loads, scores the wrong review</h4>
<div class="rd-pair"><span class="rd-ph is-obs">sessions.csv</span><span></span><span class="rd-ph">ground_truth.csv</span>
<span class="rd-r is-obs">row 0 · Scotch</span><i aria-hidden="true"></i><span class="rd-r is-hid is-wrong">row 0 · Najdorf</span>
<span class="rd-r is-obs">row 1 · Berlin</span><i aria-hidden="true"></i><span class="rd-r is-hid is-wrong">row 1 · Scotch</span>
<span class="rd-r is-obs">row 2 · Najdorf</span><i aria-hidden="true"></i><span class="rd-r is-hid is-wrong">row 2 · Berlin</span>
</div></div>
</div>
<figcaption><strong>Figure 2.</strong> The scorer pairs a session with its hidden truth by row position, without joining on a key or checking identities. Line names are illustrative. Generator: this page's HTML; inputs: <a href="review-dataset-record.html#5-generated-files-and-producer-boundaries">generated files and producer boundaries</a>.</figcaption>
</figure>

[Figure 2](#fig-alignment) shows the cost of matching rows by position. A hidden file that is sorted or filtered on its own still loads, and every prediction is then scored against another review's truth. Keep the files of one run together. When they arrive from elsewhere, check them against the manifest's hashes.

**Use a fresh folder for each dataset.** The manifest hashes every CSV file it finds in the output folder, not only the ones this run wrote. An unrelated CSV left in a reused folder is therefore hashed as if it belonged to the run. Earlier generator versions could also leave a stale hidden-weights file behind. Both risks follow from the code, and no retained dataset is known to be affected.

<!-- fold: detail Rounding in the export, and the app's own demo generator -->

**Rounding and what is lost.** The export rounds elapsed days to four decimals, hidden probabilities and stabilities to six, and total time to whole milliseconds. Grading happens before this rounding and uses the unrounded first-attempt times of the moves. The move events themselves are not written, so neither file can recover move order, single attempt times, or whether a capped final retry succeeded. The [record](review-dataset-record.html#5-generated-files-and-producer-boundaries) lists the exact columns and precisions.

**A second producer.** The app's backend has its own small demo generator. It writes the same seven columns, but it counts moves, handles retries and schedules reviews differently, and it writes no hidden files. [Synthetic players](synthetic-clients.html) compares the two producers.

<!-- /fold -->

</section>

<section class="card" id="grading">
<!-- slide -->
<p class="slide-eyebrow">Simulated review dataset · grading inputs</p>
<p class="slide-title">No generated file keeps the move times the decided rule needs, so earlier-rule grades cannot be redone</p>
<div class="slide-main"><div class="rd-f3">
<div class="rd-matrix" role="table" aria-label="Which file holds each input of the decided grading rule">
<div class="rd-colh" role="columnheader"><span class="rd-lab">input the rule needs</span></div>
<div class="rd-colh is-obs" role="columnheader"><code>sessions.csv</code><span>observable export</span></div>
<div class="rd-colh" role="columnheader"><code>ground_truth.csv</code><span>hidden</span></div>
<div class="rd-colh" role="columnheader"><code>repertoires.csv</code><span>observable</span></div>
<div class="rd-colh is-mem" role="columnheader"><code>move events</code><span>memory only</span></div>
<div class="rd-rowh" role="rowheader">Move count of the line</div>
<div class="rd-c is-no" role="cell" data-f="sessions.csv">no</div><div class="rd-c is-yes" role="cell" data-f="ground_truth.csv">num_moves</div><div class="rd-c is-yes" role="cell" data-f="repertoires.csv">num_moves</div><div class="rd-c is-yes" role="cell" data-f="move events">yes</div>
<div class="rd-rowh" role="rowheader">Number of first-try mistakes</div>
<div class="rd-c is-part" role="cell" data-f="sessions.csv">from accuracy, given the move count</div><div class="rd-c is-yes" role="cell" data-f="ground_truth.csv">blunders</div><div class="rd-c is-no" role="cell" data-f="repertoires.csv">no</div><div class="rd-c is-yes" role="cell" data-f="move events">yes</div>
<div class="rd-rowh is-key" role="rowheader">First-try time of each timed move</div>
<div class="rd-c is-gone is-key" role="cell" data-f="sessions.csv">only the sum of all attempts</div><div class="rd-c is-gone is-key" role="cell" data-f="ground_truth.csv">no</div><div class="rd-c is-gone is-key" role="cell" data-f="repertoires.csv">no</div><div class="rd-c is-yes is-key" role="cell" data-f="move events">yes, then dropped</div>
</div>
<ol class="rd-time">
<li><span class="rd-lab">2026-11-13 and 2026-11-14</span><b>Earlier rule</b>datasets of the first two training experiments</li>
<li class="is-new"><span class="rd-lab">2026-11-16</span><b>First version of the decided rule</b>in the simulator and the app; its mistake limits changed on 2026-12-09</li>
<li class="is-new"><span class="rd-lab">2026-11-16 move-recall experiment</span><b>First version</b>its nine datasets</li>
</ol>
</div></div>
<p class="slide-scope">Synthetic datasets only; none is tracked in Git · an earlier-rule dataset has to be generated again to carry decided-rule grades</p>
<!-- /slide -->

## The export carries each review's grade, but not the inputs to recompute it

<p class="bs-lead">Each row keeps its grade, but no generated file keeps the per-move times that the decided grading rule (2026-11-16, revised 2026-12-09) needs, so a dataset graded by the earlier rule cannot be regraded and has to be generated again.</p>

The simulator computes the grade in a row from the move events while the review is played. The decided rule, explained on [Grading a review](session-grading.html), needs three inputs: the line's move count, the number of moves wrong on the first attempt, and the first-attempt time of each *timed* move. A timed move is a move right on its first try, other than the line's first move. [Table 1](#tab-inputs) shows which generated file holds each input.

<figure class="rd-fig" id="tab-inputs">
<div class="scroll" role="region" aria-label="Which file holds each input of the decided grading rule; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:640px">
<table class="rd-inputs-table">
<thead><tr><th>Input of the decided rule</th><th><code>sessions.csv</code></th><th><code>ground_truth.csv</code></th><th><code>repertoires.csv</code></th><th>Move events</th></tr></thead>
<tbody>
<tr><td>Move count of the line</td><td class="n">no</td><td class="y">yes</td><td class="y">yes</td><td class="y">yes</td></tr>
<tr><td>Number of first-try mistakes</td><td class="n">only from accuracy, given the move count</td><td class="y">yes</td><td class="n">no</td><td class="y">yes</td></tr>
<tr class="is-key"><td>First-try time of each timed move</td><td class="x">no: only the sum of all attempts, retries and first move included</td><td class="x">no</td><td class="x">no</td><td class="y">yes, but never written</td></tr>
</tbody>
</table>
</div>
</div>
<figcaption><strong>Table 1.</strong> The hidden and repertoire files supply the move count and the mistakes, but the timed-move times exist only in memory during generation. Source: <a href="review-dataset-record.html#31-grading-inputs-in-the-export">grading inputs in the export</a>.</figcaption>
</figure>

**Which datasets this affects.** The datasets of the 2026-11-13 and 2026-11-14 training experiments were generated before the decided rule was implemented on 2026-11-16. Their grades come from the [earlier rule](session-grading-record.html#71-earlier-rule-superseded), which gave Again for any mistake and judged speed from the mean time per move. The nine datasets of the 2026-11-16 move-recall experiment were generated with the decided rule. None of these datasets is kept in Git.

As [Table 1](#tab-inputs) shows, an earlier-rule dataset cannot be converted. To carry decided-rule grades, it has to be generated again with the current code. The [record](review-dataset-record.html#3-the-session-grading-function) keeps the earlier rule and the synthetic evidence gathered while the new rule was chosen. Adding the missing inputs to the export is recommended, not decided ([session grading record, exported inputs](session-grading-record.html#63-exported-inputs)).

</section>

<section class="card" id="calibration">
<!-- slide -->
<p class="slide-eyebrow">Simulated review dataset · checking against people</p>
<p class="slide-title">Fitting the simulator to human players is a plan; what would count as a pass is not agreed</p>
<div class="slide-main"><div class="rd-f4">
<div class="rd-seq">
<div class="rd-gate is-open"><i>A</i></div>
<div class="rd-stage"><span class="rd-lab">stage 1</span><h4>Collect human reviews</h4><p>move times, first-try mistakes, review history</p></div>
<div class="rd-gate is-open"><i>B</i></div>
<div class="rd-stage"><span class="rd-lab">stage 2</span><h4>Estimate traits</h4><p>physical speed, hesitation, practice, forgetting</p></div>
<div class="rd-gate is-none"></div>
<div class="rd-stage"><span class="rd-lab">stage 3</span><h4>Form cohorts</h4><p>synthetic players drawn from human clusters</p></div>
<div class="rd-gate is-none"></div>
<div class="rd-stage"><span class="rd-lab">stage 4</span><h4>Compare</h4><p>synthetic against human times and grades</p></div>
<div class="rd-gate is-key"><i>C</i></div>
<div class="rd-stage is-end"><h4>Calibrated players</h4></div>
</div>
<ul class="rd-gates">
<li><i>A</i><b>An export of human reviews</b><p>No app-to-training export exists, and how it keeps each line's identity is open.</p></li>
<li><i>B</i><b>Gaps in the estimation method</b><p>Non-positive delays, practice versus strain, and the effort trait are unspecified.</p></li>
<li class="is-key"><i>C</i><b>Tests and acceptance criteria</b><p>Methods, data split, tolerances and uncertainty reporting must be agreed before a fit can qualify.</p></li>
</ul>
</div></div>
<p class="slide-scope">Future specification · no human data collected, no trait fitted, no goodness-of-fit test run · dashed stages are not built</p>
<!-- /slide -->

## Checking the simulator against people waits on agreed acceptance criteria

<p class="bs-lead">Checking the synthetic players against real ones is only a plan: no human data exists yet, and three decisions are open, the last of which is what result would count as a pass.</p>

Today each synthetic player's traits are drawn around one of three configured profiles, and nothing ties them to real people. The record specifies how human data would calibrate them. [Figure 3](#fig-calibration) shows the plan as four stages, together with the decisions that gate them. Every stage is future work. The arrows do not describe a pipeline that runs.

<figure class="rd-fig" id="fig-calibration">
<div class="rd-plan">
<div><h4>Collect human reviews</h4><ul><li>Move times and first-attempt mistakes per move</li><li>Each player's review history</li></ul><p class="rd-g"><b>Gate A · open</b>No app-to-training export exists; whether human rows carry the catalog's line identifier is undecided.</p></div>
<div><h4>Estimate traits</h4><ul><li>Physical move time from the 5th percentile of move times on familiar lines</li><li>Hesitation spread from logarithms of delays converted to seconds</li><li>Practice rate from the speed-up across reviews 1, 2, 5 and 10</li><li>Forgetting from recall over varying intervals</li></ul><p class="rd-g"><b>Gate B · open</b>Unspecified: non-positive delays, separating practice from strain, and the effort trait.</p></div>
<div><h4>Form cohorts</h4><ul><li>Cluster human players into 3–4 groups</li><li>Draw each synthetic player's traits from its group</li></ul></div>
<div><h4>Compare</h4><ul><li>Kolmogorov–Smirnov tests on hesitation times are recorded as the method</li><li>The test for grade counts is not chosen</li></ul><p class="rd-g is-key"><b>Gate C · not agreed</b>Tests, sampling assumptions, data split, tolerances and uncertainty reporting.</p></div>
</div>
<figcaption><strong>Figure 3.</strong> The calibration plan as four future stages and three open gates. Dashed borders mark work that is not built. Generator: this page's HTML; input: <a href="review-dataset-record.html#4-stage-2-human-calibration-pipeline">calibration specification</a>.</figcaption>
</figure>

**Gate A: human data.** The app already stores every move attempt with its time ([Figure 1](#fig-destinations)), but nothing turns those events into training rows. A human export also needs a stable line identity. The record provisionally recommends a versioned format with an explicit `line_id`, and this recommendation is not yet agreed.

**Gate B: estimation.** The specification estimates each trait from human times, as [Figure 3](#fig-calibration) lists. Delays must be converted from milliseconds to seconds before their logarithms are taken. Without that conversion, generated hesitations would be a thousand times too long. Three steps are still unspecified: the treatment of non-positive delays, the separation of practice from strain, and the estimation of the effort trait. A fit to the observed delay alone cannot recover the raw hesitation parameters.

**Gate C: what counts as realistic.** The recorded method compares synthetic and human hesitation distributions with two-sample Kolmogorov–Smirnov tests. This page once proposed a $\chi^2$ test for grade counts, but that test is not an accepted requirement. A test that fails to reject, that is, finds no significant difference, is not by itself evidence of realism. The record's provisional recommendation is therefore to check times and grades separately and to agree practical tolerances before fitting. No tolerance is proposed without human evidence.

Until all three gates are settled and human data exists, every result on this site that uses synthetic players remains a statement about the simulator, not about people. The [calibration limits](review-dataset-record.html#42-cohort-personas--distribution-sampling) state the open decisions in full.

</section>
