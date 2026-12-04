+++
toc = [
  ["Why per-move recall", "#why"],
  ["The pass chance", "#meaning"],
  ["The per-move target", "#target"],
  ["Line-level arms", "#earlier"],
  ["Training targets", "#training"],
]
title = "Per-move recall and line pass chance"
slug = "move-recall"
description = "How the FSRS recall of one move becomes the chance of passing a whole line, what a 0.9 pass-chance target asks of each line length, and how the training targets differ."
brand_sub = "per-move recall · pass chance · training targets"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "move-recall/move-recall.css"]
math = true
+++

# Per-move recall and line pass chance

<section class="card" id="why">

## Lines differ in length, so one recall number per line cannot serve them all

<p class="bs-lead">Tempo tracks the recall of one move and computes each line's pass chance from it, because the same memory of each move gives a short line and a long line very different chances of passing.</p>

Consider a player who gets each move right 9 times in 10, independently of the other moves. A review passes if its mistakes stay within the line's mistake limit. Longer lines allow more mistakes. This player passes a 3-move line, which allows no mistake, with chance 0.729. The same player passes a 14-move line, which allows three mistakes, with chance 0.956. These values are design arithmetic from [the pass chance formula](#meaning), not measurements:

<div class="bs-specs">
<div><span class="bs-label">3 moves · no mistake allowed</span><b>0.729<small> pass chance</small></b></div>
<div><span class="bs-label">6 moves · 1 mistake allowed</span><b>0.886<small> pass chance</small></b></div>
<div><span class="bs-label">10 moves · 2 mistakes allowed</span><b>0.930<small> pass chance</small></b></div>
<div><span class="bs-label">14 moves · 3 mistakes allowed</span><b>0.956<small> pass chance</small></b></div>
</div>

One recall number per line cannot tell when each of these lines falls to a 0.9 chance of passing. The decided design computes each line's pass chance from the recall of one move. The app does not schedule this way yet ([what the app does today](#target)).

<!-- fold: detail What the model must do, and the alternatives that fail -->

Each requirement below comes from a decision in the [move recall record](move-recall-record.html#3-decisions) or the [grading rule](session-grading.html):

<div class="scroll" role="region" aria-label="Requirements and the alternatives that fail them; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:560px">

| Requirement | Why | Alternative that fails it |
|---|---|---|
| Make a line due when its pass chance falls to 0.9 | The team's 90% target means passing the line, not recalling one move | Schedule on 90% per-move recall: changes what the target means |
| Fit every line length with one set of FSRS weights | The app keeps one weight file; the mistake limit grows with the number of moves | Line-level recall: the pass curve has a shape FSRS cannot draw ([earlier arms](#earlier)) |
| Learn only from what an app can record | Real players give pass or fail and mistakes, never a hidden chance | Training on the hidden true chance: exists only in the simulator |

</div>
</div>

<!-- /fold -->

**What makes it hard.** Under the decided grading rule, a review may contain mistakes and still pass. A line's pass chance is therefore not a forgetting curve of its own. The chapters below read FSRS recall as the recall of one move. They compute the pass chance from it and show what the pass-chance target asks of each line length.

</section>

<section class="card" id="meaning">

<!-- slide -->
<p class="slide-eyebrow">Per-move recall and line pass chance · the pass chance</p>
<p class="slide-title">A line's pass chance follows from the recall of one move and the line's length</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-pass-curves.html --></figure></div>
<p class="slide-scope">Binomial arithmetic: every move recalled independently with the same R, mistake limits of the decided grading rule · not a measurement</p>
<!-- /slide -->

## FSRS recall means one move, and the line's pass chance is computed from it

<p class="bs-lead">FSRS gives the chance of getting one move right, and the chance of passing the whole line follows from that chance and from the number of mistakes the line's length allows.</p>

**The ingredients.** A line asks the player for $M$ moves of their own colour. [FSRS](fsrs-memory.html) keeps a memory state for each line. Its forgetting curve gives the line's recall $R$ on any day. Since 2026-11-16, Tempo reads $R$ as the chance that the player gets **one** move of the line right on the first attempt. The [session grading rule](session-grading.html) passes a review with at most $L(M)$ mistakes: none for lines of up to 3 moves, 1 for 4 to 7, 2 for 8 to 12 and 3 for 13 or more.

**The pass chance.** Assume that each move is right with chance $R$, independently of the other moves. The chance of at most $L(M)$ mistakes is then

$$p_\text{pass}(R, M) = \sum_{k=0}^{L(M)} \binom{M}{k} (1-R)^k R^{M-k}$$

A worked example: a 6-move line allows one mistake. At $R = 0.9$, a review with no mistake has chance $0.9^6 = 0.531$. A review with exactly one mistake has chance $6 \cdot 0.9^5 \cdot 0.1 = 0.354$. The pass chance of the line is therefore $0.886$.

<figure class="mr-fig" id="fig-meaning">
<div class="figure-scroll">
<!-- include: fragments/move-recall/fig-pass-curves.html -->
</div>
<figcaption><strong>Figure 1.</strong> The pass chance of a line plotted against the per-move recall <i>R</i>, for four line lengths, with the reading at <i>R</i> = 0.9 beside it. The dashed diagonal is a 1-move line, whose pass chance is its recall. Design arithmetic from the formula above; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>, values in the <a href="move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance">record's target table</a>.</figcaption>
</figure>

[Figure 1](#fig-meaning) draws the formula. Read it along the dotted line at $R = 0.9$. At that per-move recall, a 3-move line, which allows no mistake, has a pass chance of 0.729. A 14-move line, which allows three mistakes, has a pass chance of 0.956. The 6-move line of the worked example has 0.886, and the 10-move line has 0.930. The line length therefore cannot be left out. Through the mistake limit, the length decides how much one move's recall is worth for the whole line.

**The independence assumption.** The formula is exact in the simulator. The simulator draws every move of a review independently, with the line's recall ([record, section 4](move-recall-record.html#4-simulator-assumption)). Real players may make mistakes in clusters, for example after forgetting a branch point. If they do, the formula overstates the pass chance of lines that allow a mistake, at the same mean per-move recall. In that case it also understates the pass chance of lines of up to 3 moves, which allow none. In one model of clustering at $R = 0.9$, a 14-move line passes with 0.910 instead of 0.956. In the same model, a 3-move line passes with 0.741 instead of 0.729 ([record, section 4](move-recall-record.html#4-simulator-assumption)). Real reviews can test the independence assumption once the app records $M$ and the number of mistakes $k$.

<div class="bs-checks">
<div class="bs-check"><span class="bs-badge bs-ok">Decided</span><h3>Decided on 2026-11-16</h3><p>Per-move recall, the pass chance above and a 0.9 pass-chance target.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Implemented in ML</span><h3>Simulator, training and scoring</h3><p>All three use per-move recall and the pass chance.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Open in the app</span><h3>The app's scheduler is still line level</h3><p>It loads per-move weights but makes every line due at one target; see <a href="#target">the next chapter</a>.</p></div>
</div>

</section>

<section class="card" id="target">

<!-- slide -->
<p class="slide-eyebrow">Per-move recall and line pass chance · the scheduling target</p>
<p class="slide-title">Each line length needs its own per-move recall to reach a 0.9 pass chance</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-targets.html --></figure></div>
<p class="slide-scope">Design arithmetic under the independence assumption · catalog counts measured in the demo database · the app still makes every line due at per-move recall 0.9</p>
<!-- /slide -->

## A 0.9 pass chance sets a different per-move target for each line length

<p class="bs-lead">Each line length becomes due at its own per-move recall: 0.9655 for a 3-move line, but only 0.8574 for a 4-move line, which allows one mistake.</p>

**The target.** The team's target of 90% keeps its meaning: a 90% chance to pass the line under the decided grading rule. For each length, solving $p_\text{pass}(R^*, M) = 0.9$ gives the per-move recall at which a line of that length becomes due. This recall depends on neither the player nor the fitted weights. $R^*(M)$ is therefore a fixed table.

<figure class="mr-fig" id="fig-target">
<div class="figure-scroll">
<!-- include: fragments/move-recall/fig-targets.html -->
</div>
<figcaption><strong>Figure 2.</strong> The per-move target <i>R</i>*(<i>M</i>) for every line length in the catalog, grouped by mistake limit, against the 0.9 at which the app makes lines due today. Below: the pass chance a line has when its per-move recall is 0.9, and the number of catalog lines of each length. Targets and pass chances are design arithmetic (<a href="move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance">record, section 3.3</a>); line counts are measured in <code>backend/tempo_demo.sqlite</code> (<a href="session-grading-record.html#81-catalog-line-lengths-measured">session grading record, section 8.1</a>). Generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

[Figure 2](#fig-target) shows the target for the catalog's 2,719 lines. They have 3 to 14 moves, apart from one line of 18. The pattern is a sawtooth. A 3-move line allows no mistake, so it needs a per-move recall of 0.9655. At 4 moves one mistake is allowed, and the target drops to 0.8574. Within the same mistake limit, the target climbs with every extra move, up to 0.9212 at 7 moves. It drops again at each length where one more mistake is allowed: to 0.8531 at 8 moves and to 0.8584 at 13. Most catalog lines have 4 to 7 moves, where the target lies between 0.8574 and 0.9212.

**In days.** For an example player with stability $S = 10$ days and decay $C = 0.5$, the target makes a 3-move line due after 3.1 days, a 6-move line after 9.1 days and an 8-move line after 15.9 days. The [record's table](move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance) lists every length. The decay $C = 0.5$ is an example, not the app's value. The weights the app loads have the decay $w_{20} = 0.119761$. With that decay and the same $S$, the three intervals are 2.4, 8.9 and 19.6 days. The decay changes how many days pass before a line is due, not the recall at which it is due. These intervals are arithmetic for one example player, not measured intervals.

**What the app does today.** Since commit `fd3fe89` the web and terminal demos load per-move weights. These weights are the A1c-pass fit from the move-recall experiment. That fit reads FSRS recall as per-move recall and trains on pass or fail ([training targets](#training)). The app's scheduler, however, is still one py-fsrs scheduler with a target of 0.9 for every line. A line therefore becomes due when its per-move recall falls to 0.9, not to $R^*(M)$. The middle row of [Figure 2](#fig-target) shows the pass chance at that moment. A 3-move line is then at 0.729, so the app reviews it later than the target asks. A 14-move line is then at 0.956, so the app reviews it earlier. The record requires per-move weights and the $R^*(M)$ scheduler to ship together. The choice of weights to ship and the scheduler change are still a team decision ([record, sections 6.1 and 7.4](move-recall-record.html#61-current-app-pairing-checked-2026-11-25)).

</section>

<section class="card" id="earlier">

<!-- slide -->
<p class="slide-eyebrow">Per-move recall and line pass chance · the earlier arms</p>
<p class="slide-title">A whole line's recall decays faster the longer the line is</p>
<div class="slide-main"><div class="slide-split is-wide-side"><figure class="mr-face"><!-- include: fragments/move-recall/face-decay-curves.html --></figure><ol class="slide-points">
<li><b>One move, one curve</b><p>This player's per-move recall decays with C = 0.5 on every line.</p></li>
<li class="is-key"><b>A clean line needs a steeper curve</b><p>Decay 1.5, 3.0, 5.0 and 7.0 for 3, 6, 10 and 14 moves: line-level weights must absorb the length.</p></li>
<li><b>Mistakes allowed: no curve fits</b><p>One FSRS curve for all four lengths misses the pass chance by up to 0.136.</p></li>
</ol></div></div>
<p class="slide-scope">One example player, S = 10 days and C = 0.5, over 40 days · design arithmetic under the independence assumption, not a measurement</p>
<!-- /slide -->

## Line-level models give each line one recall, so one set of weights cannot fit short and long lines

<p class="bs-lead">One set of FSRS weights cannot fit short and long lines at once when a line's recall is the chance of passing it whole, as in the earlier models, because long lines then need steeper forgetting curves than short ones.</p>

An arm is one training variant that an experiment compares. The 2026-11-13 experiment trained two arms, A2 and B2. Both arms used multiplicative memory and the earlier grading rule. Under that rule, a pass meant a review without any mistake. In both arms, FSRS recall meant the chance of passing the whole line. A2 learned from pass or fail. B2 learned from the hidden chance of a clean review, which is a review without mistakes. That hidden chance exists only in the simulator.

<!-- fold: detail The two earlier arms side by side -->

<div class="scroll" role="region" aria-label="Earlier arms A2 and B2; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:560px">

| | A2 | B2 |
|---|---|---|
| Learns from | pass or fail of each review (pass = no mistakes) | the hidden true chance of a clean review, $R^M$ |
| Usable with real players | yes | no: $R^M$ exists only inside the simulator |
| Information per review | one bit | the hidden chance itself |

</div>
</div>

<!-- /fold -->

<figure class="mr-fig" id="fig-earlier">
<div class="figure-scroll">
<!-- include: fragments/move-recall/fig-decay-curves.html -->
</div>
<figcaption><strong>Figure 3.</strong> One example player (<i>S</i> = 10 days, <i>C</i> = 0.5) over 40 days: the per-move recall, and the chance of a line without mistakes, <i>R</i><sup><i>M</i></sup>, for 3, 6, 10 and 14 moves. Each curve is labelled with the FSRS decay that draws it exactly. Design arithmetic from the <a href="move-recall-record.html#32-fsrs-recall-means-one-move">record, section 3.2</a>; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

**Why both earlier arms are limited.** [Figure 3](#fig-earlier) follows one player. The per-move recall falls along one FSRS curve with decay $C = 0.5$. The chance of a clean line, $R^M$, is again an FSRS curve, but its decay is $M$ times larger: 1.5, 3.0, 5.0 and 7.0 for 3, 6, 10 and 14 moves. FSRS fits one decay for all lines. Line-level weights must therefore absorb the line length, and one set of them cannot fit short and long lines at once.

**Under the decided rule, line-level recall fits worse.** Once mistakes are allowed, the pass chance of a 6-, 10- or 14-move line is not an FSRS curve at all. The best single curve for each of these lengths misses it by up to 0.051, 0.086 and 0.112 respectively. One curve for all four lengths misses by up to 0.136. The new experiment's line-level baselines, A1 and A1c, also read FSRS recall as the chance of passing the whole line, so they share this limit. Reading FSRS recall per move and then applying $p_\text{pass}(R, M)$ recovers $S = 10$ and $C = 0.5$ with no error. These results are arithmetic under the independence assumption ([evidence script](move-recall-record.html#32-fsrs-recall-means-one-move)), not measurements.

</section>

<section class="card" id="training">

<!-- slide -->
<p class="slide-eyebrow">Per-move recall and line pass chance · training targets</p>
<p class="slide-title">Accuracy training learns from the share of correct moves, and pass-chance training learns from pass or fail</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-same-review.html --></figure></div>
<p class="slide-scope">One worked review · B2's 0.531 assumes a hidden per-move recall of 0.9 · how the arms compared on simulated players is in the move-recall study</p>
<!-- /slide -->

## Accuracy training learns from the share of correct moves, and pass-chance training learns from pass or fail

<p class="bs-lead">The two per-move arms differ only in what they learn from, the share of moves played right (A1c-acc) or whether the review passed (A1c-pass), and both schedule by the pass chance and are judged by it.</p>

<figure class="mr-fig" id="fig-review">
<div class="figure-scroll">
<!-- include: fragments/move-recall/fig-same-review.html -->
</div>
<figcaption><strong>Figure 4.</strong> One review of a 6-move line with one mistake, which passes under the decided grading rule, and the training target that this review gives each arm. B2's hidden target assumes per-move recall 0.9. Values from the <a href="move-recall-approaches.html#8-compared-with-the-2026-11-13-arms-a2-and-b2">training approaches record, section 8</a>; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

[Figure 4](#fig-review) takes one review of a 6-move line with one mistake. The review passes, because a 6-move line allows one mistake. The earlier arm A2 records 0, a failure, although 5 of 6 moves were right. B2 learns the hidden chance of a clean review, $R^6$, which exists only in the simulator. At $R = 0.9$ that chance is 0.531, for example. The per-move arm A1c-pass records 1, the same label as a review without mistakes. A1c-acc records the accuracy $5/6 = 0.83$, the share of moves right on the first attempt.

**Why accuracy.** Accuracy is the observable counterpart of B2's hidden target. On average it equals the per-move recall $R$, even when mistakes cluster, because an average needs no independence. Accuracy is already exported for bots and real players. It does not depend on the mistake limits. If the limits change, the weights stay valid and only $R^*(M)$ is recomputed. Accuracy also carries more information about $R$ than the pass bit, which is the one-bit outcome pass or fail. The gain is largest on long lines that a player knows well. On those lines almost every review passes, so a pass says little. For a 3-move line at $R = 0.97$, the mistake count carries 1.03 times as much information as the pass bit. For a 14-move line at $R = 0.97$, the mistake count carries 48.16 times as much ([approaches record, section 3](move-recall-approaches.html#3-approach-1-accuracy-target)).

<!-- fold: math The accuracy loss is the binomial likelihood -->
With accuracy $a = (M-k)/M$ and fitted per-move recall $R$, A1c-acc uses the cross-entropy with a fractional target, weighted by the number of moves:

$$M \cdot \ell = -\left[(M-k)\log R + k \log(1-R)\right]$$

Up to a constant, this loss is the negative log-likelihood of $k$ mistakes under the binomial, so every move counts the same. The expected loss is smallest at $R = \mathbb{E}[a]$, the mean per-move recall of the review.
<!-- /fold -->

**Where the pass chance enters.** The py-fsrs Optimizer has a fixed loss, so it cannot train either per-move arm. Both arms use the project's shared trainer instead.

<div class="scroll" role="region" aria-label="Where the pass chance enters each arm; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:640px">

| Stage | A1c-acc (accuracy) | A1c-pass (pass chance) |
|---|---|---|
| Training: what is compared | $R$ with the accuracy | $p_\text{pass}(R, M)$ with pass or fail |
| Scheduling: when the line is due | $p_\text{pass}(R, M)$ falls to 0.9 | the same |
| Evaluation: what is scored | $p_\text{pass}(R, M)$ against real passes and the hidden pass chance | the same |

</div>
</div>

The line-level arms A1 and A1c are scored against the same passes and the same hidden pass chance. They use their own line-level recall as the predicted pass chance, so all four arms are compared on one quantity. The experiment therefore asks whether the extra information in accuracy gives better pass-chance predictions than training on pass or fail directly.

### What each target risks

<div class="scroll" role="region" aria-label="Trade-off between the two targets; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| | A1c-acc (accuracy) | A1c-pass (pass chance) |
|---|---|---|
| Uses | the number of mistakes | pass or fail only |
| If the mistake limits change | the weights stay valid | refit needed |
| If real mistakes come in clusters | $R$ stays the mean move recall, but the computed pass chance is wrong: too high for lines that allow a mistake | the pass chance stays calibrated, but $R$ loses its per-move meaning |

</div>
</div>

The simulator draws every move independently, so both targets are correctly specified there. Only real reviews can show whether real players' mistakes cluster, so the experiment trained both per-move arms. The [move-recall study](study-move-recall.html) reports how the four arms compared on simulated players, including whether accuracy helped. The record's [side-by-side comparison](move-recall-approaches.html#5-side-by-side) has the full list of differences.

</section>
