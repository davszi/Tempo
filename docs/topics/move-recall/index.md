+++
toc = []
title = "From one move to a line"
slug = "move-recall"
description = "How the FSRS recall of one move becomes the chance of passing a whole line, what a 0.9 pass-chance target asks of each line length, and how the training targets differ."
brand_sub = "per-move recall · pass chance · training targets"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "move-recall/move-recall.css"]
math = true
+++

# From one move to a line

<section class="card" id="meaning">

<!-- slide -->
<p class="slide-eyebrow">From one move to a line · the pass chance</p>
<p class="slide-title">A line's pass chance follows from the recall of one move and the line's length</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-pass-curves.html --></figure></div>
<p class="slide-scope">Binomial arithmetic: every move recalled independently with the same R, mistake limits of the decided grading rule · not a measurement</p>
<!-- /slide -->

## FSRS recall means one move, and the line's pass chance is computed from it

<p class="bs-lead">In Tempo, FSRS predicts the chance of getting one move of a line right; the chance of passing the whole line follows from that recall and the number of moves in the line.</p>

**The ingredients.** A line asks the player for $M$ moves of their own colour. [FSRS](fsrs-memory.html) keeps a memory state for each line and a forgetting curve that gives its recall $R$ on any day. Since 2026-11-16, $R$ is read as the chance that the player gets **one** move of the line right on the first attempt. The [session grading rule](session-grading.html) then passes a review with at most $L(M)$ mistakes: none for lines of up to 3 moves, 1 for 4 to 7, 2 for 8 to 12 and 3 for 13 or more.

**The pass chance.** If each move is right with chance $R$, independently of the others, the chance of at most $L(M)$ mistakes is

$$p_\text{pass}(R, M) = \sum_{k=0}^{L(M)} \binom{M}{k} (1-R)^k R^{M-k}$$

Worked once: a 6-move line may have one mistake. At $R = 0.9$, no mistake has chance $0.9^6 = 0.531$ and exactly one mistake $6 \cdot 0.9^5 \cdot 0.1 = 0.354$, so the pass chance is $0.886$.

<figure class="mr-fig" id="fig-meaning">
<div class="figure-scroll" role="region" aria-label="Pass chance against per-move recall, for lines of 3, 6, 10 and 14 moves" tabindex="0" data-reader-horizontal>
<!-- include: fragments/move-recall/fig-pass-curves.html -->
</div>
<figcaption><strong>Figure 1.</strong> The pass chance of a line against the per-move recall <i>R</i>, for four line lengths, with the reading at <i>R</i> = 0.9 beside it. The dashed diagonal is a 1-move line, whose pass chance is its recall. Design arithmetic from the formula above; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>, values in the <a href="move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance">record's target table</a>.</figcaption>
</figure>

[Figure 1](#fig-meaning) draws the formula. Read it along the dotted line at $R = 0.9$: the same per-move recall gives a 3-move line, which allows no mistake, a pass chance of 0.729, and a 14-move line, which allows three, a pass chance of 0.956. The 6-move line of the worked example sits at 0.886 and the 10-move line at 0.930. So the line length cannot be left out: it decides, through the mistake limit, how much one move's recall is worth for the whole line.

**The independence assumption.** The formula is exact in the simulator, which draws every move of a review independently with the line's recall ([record, section 4](move-recall-record.html#4-simulator-assumption)). Real players may make mistakes in clusters, for example after forgetting a branch point. Then the formula overstates the pass chance at a given mean per-move recall. Real reviews can check this once the app records $M$ and the number of mistakes $k$.

<div class="bs-checks">
<div class="bs-check"><span class="bs-badge bs-ok">Decided</span><h3>Decided on 2026-11-16</h3><p>Per-move recall, the pass chance above and a 0.9 pass-chance target.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Implemented in ML</span><h3>Simulator, training and scoring</h3><p>All three use per-move recall and the pass chance.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Open in the app</span><h3>The app's scheduler is still line level</h3><p>It loads per-move weights but makes every line due at one target; see <a href="#target">the next chapter</a>.</p></div>
</div>

</section>

<section class="card" id="target">

<!-- slide -->
<p class="slide-eyebrow">From one move to a line · the scheduling target</p>
<p class="slide-title">Each line length needs its own per-move recall to reach a 0.9 pass chance</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-targets.html --></figure></div>
<p class="slide-scope">Design arithmetic under the independence assumption · catalog counts measured in the demo database · the app still makes every line due at per-move recall 0.9</p>
<!-- /slide -->

## A 0.9 pass chance sets a different per-move target for each line length

<p class="bs-lead">A line is due when its pass chance falls to 0.9; because the mistake limit depends only on the length, that moment is one fixed per-move recall, <i>R</i>*(<i>M</i>), for each length.</p>

**The target.** The team's target of 90% keeps its meaning: a 90% chance to pass the line under the decided grading rule. Solving $p_\text{pass}(R^*, M) = 0.9$ for each length gives the per-move recall at which a line becomes due. Neither the player nor the fitted weights enter, so $R^*(M)$ is a fixed table.

<figure class="mr-fig" id="fig-target">
<div class="figure-scroll" role="region" aria-label="Per-move recall needed for a 0.9 pass chance, for every line length in the catalog" tabindex="0" data-reader-horizontal>
<!-- include: fragments/move-recall/fig-targets.html -->
</div>
<figcaption><strong>Figure 2.</strong> The per-move target <i>R</i>*(<i>M</i>) for every line length in the catalog, grouped by mistake limit, against the 0.9 at which the app makes lines due today. Below: the pass chance a line has when its per-move recall is 0.9, and the number of catalog lines of each length. Targets and pass chances are design arithmetic (<a href="move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance">record, section 3.3</a>); line counts are measured in <code>backend/tempo_demo.sqlite</code> (<a href="session-grading-record.html#81-catalog-line-lengths-measured">session grading record, section 8.1</a>). Generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

[Figure 2](#fig-target) shows the target for the catalog's 2,719 lines, which have 3 to 14 moves and one line of 18. The pattern is a sawtooth. A 3-move line allows no mistake, so it needs a per-move recall of 0.9655. At 4 moves one mistake is allowed and the target drops to 0.8574; within the same limit it climbs with every extra move, up to 0.9212 at 7 moves, and drops again where the next mistake is allowed: 0.8531 at 8 moves and 0.8584 at 13. Most catalog lines have 4 to 7 moves, where the target lies between 0.8574 and 0.9212.

**In days.** For an example player with stability $S = 10$ days and decay $C = 0.5$, the target makes a 3-move line due after 3.1 days, a 6-move line after 9.1 days and an 8-move line after 15.9 days. The [record's table](move-recall-record.html#33-the-scheduler-targets-a-09-pass-chance) lists every length. This is arithmetic for one example player, not a measured interval.

**What the app does today.** Since commit `fd3fe89` the web and terminal demos load per-move weights, the A1c-pass fit from the move-recall experiment. The scheduler, however, is still one py-fsrs scheduler with a target of 0.9 for every line, so a line becomes due when its per-move recall falls to 0.9, not to $R^*(M)$. The middle row of [Figure 2](#fig-target) shows the pass chance at that moment: 0.729 for a 3-move line, which is reviewed later than the target, and 0.956 for a 14-move line, which is reviewed earlier. The record requires per-move weights and the $R^*(M)$ scheduler to ship together; which weights ship and the scheduler change are still a team decision ([record, sections 6.1 and 7.4](move-recall-record.html#61-current-app-pairing-checked-2026-11-25)).

</section>

<section class="card" id="earlier">

<!-- slide -->
<p class="slide-eyebrow">From one move to a line · the earlier arms</p>
<p class="slide-title">A whole line's recall decays faster the longer the line is</p>
<div class="slide-main"><div class="slide-split is-wide-side"><figure class="mr-face"><!-- include: fragments/move-recall/face-decay-curves.html --></figure><ol class="slide-points">
<li><b>One move, one curve</b><p>This player's per-move recall decays with C = 0.5 on every line.</p></li>
<li class="is-key"><b>A clean line needs a steeper curve</b><p>Decay 1.5, 3.0, 5.0 and 7.0 for 3, 6, 10 and 14 moves: line-level weights must absorb the length.</p></li>
<li><b>Mistakes allowed: no curve fits</b><p>One FSRS curve for all four lengths misses the pass chance by up to 0.136.</p></li>
</ol></div></div>
<p class="slide-scope">One example player, S = 10 days and C = 0.5, over 40 days · design arithmetic under the independence assumption, not a measurement</p>
<!-- /slide -->

## The earlier arms predicted the whole line, so line length had to sit in the weights

<p class="bs-lead">When FSRS recall meant passing the whole line, lines of different lengths needed differently shaped forgetting curves, and one set of FSRS weights cannot draw them all.</p>

The 2026-11-13 experiment trained two arms, A2 and B2, with multiplicative memory and the earlier grading rule, under which a pass meant a review without any mistake. In both, FSRS recall meant the chance of passing the whole line:

<div class="scroll" role="region" aria-label="Earlier arms A2 and B2; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:560px">

| | A2 | B2 |
|---|---|---|
| Learns from | pass or fail of each review (pass = no mistakes) | the hidden true chance of a clean review, $R^M$ |
| Usable with real players | yes | no: $R^M$ exists only inside the simulator |
| Information per review | one bit | the hidden chance itself |

</div>
</div>

<figure class="mr-fig" id="fig-earlier">
<div class="figure-scroll" role="region" aria-label="Per-move recall and the chance of a line without mistakes over 40 days for one example player" tabindex="0" data-reader-horizontal>
<!-- include: fragments/move-recall/fig-decay-curves.html -->
</div>
<figcaption><strong>Figure 3.</strong> For one example player (<i>S</i> = 10 days, <i>C</i> = 0.5), the per-move recall over 40 days and the chance of a line without mistakes, <i>R</i><sup><i>M</i></sup>, for 3, 6, 10 and 14 moves, each labelled with the FSRS decay that draws it exactly. Design arithmetic from the <a href="move-recall-record.html#32-fsrs-recall-means-one-move">record, section 3.2</a>; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

**Why that limits both.** [Figure 3](#fig-earlier) follows one player. The per-move recall falls along one FSRS curve with decay $C = 0.5$. The chance of a clean line, $R^M$, is again an FSRS curve, but its decay is $M$ times larger: 1.5, 3.0, 5.0 and 7.0 for 3, 6, 10 and 14 moves. FSRS fits one decay for all lines, so one set of line-level weights cannot fit short and long lines at once; the line length has to hide in the weights.

**Under the decided rule it is worse.** Once mistakes are allowed, the pass chance of a 6-, 10- or 14-move line is not an FSRS curve at all: the best single curve misses it by up to 0.051, 0.086 and 0.112, and one curve for all four lengths misses by up to 0.136. The line-level baselines A1 and A1c of the new experiment share this limit. FSRS recall per move followed by $p_\text{pass}(R, M)$ recovers $S = 10$ and $C = 0.5$ with no error. All of this is arithmetic under the independence assumption ([evidence script](move-recall-record.html#32-fsrs-recall-means-one-move)), not a measurement.

</section>

<section class="card" id="training">

<!-- slide -->
<p class="slide-eyebrow">From one move to a line · training targets</p>
<p class="slide-title">The same review gives each training target a different number to learn</p>
<div class="slide-main"><figure class="mr-face"><!-- include: fragments/move-recall/face-same-review.html --></figure></div>
<p class="slide-scope">One worked review · B2's 0.531 assumes a hidden per-move recall of 0.9 · how the arms compared on simulated players is in the move-recall study</p>
<!-- /slide -->

## Both per-move arms are judged on the pass chance; only what they train on differs

<p class="bs-lead">Both per-move arms schedule and are scored by the pass chance. A1c-acc fits per-move recall to the accuracy of each review; A1c-pass fits the pass chance to pass or fail.</p>

<figure class="mr-fig" id="fig-review">
<div class="figure-scroll" role="region" aria-label="The training target that one review gives each of the four arms" tabindex="0" data-reader-horizontal>
<!-- include: fragments/move-recall/fig-same-review.html -->
</div>
<figcaption><strong>Figure 4.</strong> One review of a 6-move line with one mistake, a pass under the decided grading rule, and the training target it gives each arm. B2's hidden target assumes per-move recall 0.9. Values from the <a href="move-recall-approaches.html#8-compared-with-the-2026-11-13-arms-a2-and-b2">training approaches record, section 8</a>; generator <a href="../topics/move-recall/draw_figures.py"><code>draw_figures.py</code></a>.</figcaption>
</figure>

[Figure 4](#fig-review) takes one review: a 6-move line with one mistake, which passes because the 6-move limit is one mistake. The earlier arm A2 records 0, a failure, although 5 of 6 moves were right. B2 learns the hidden clean chance $R^6$, for example 0.531 at $R = 0.9$, which exists only in the simulator. The per-move arm A1c-pass records 1, the same label as a review without mistakes. A1c-acc records the accuracy $5/6 = 0.83$, the share of moves right on the first attempt.

**Why accuracy.** Accuracy is the observable counterpart of B2's hidden target. On average it equals the per-move recall $R$, even when mistakes cluster, because an average needs no independence. It is already exported for bots and real players, and it does not depend on the mistake limits: if they change, the weights stay valid and only $R^*(M)$ is recomputed. It also carries more information about $R$ than the pass bit, most of all on long lines a player knows well, where almost every review passes and a pass says little. For a 3-move line at $R = 0.97$ the mistake count tells 1.03 times as much as the pass bit; for a 14-move line at $R = 0.97$, 48.16 times as much ([approaches record, section 3](move-recall-approaches.html#3-approach-1-accuracy-target)).

<!-- fold: math The accuracy loss is the binomial likelihood -->
With accuracy $a = (M-k)/M$ and fitted per-move recall $R$, A1c-acc uses the cross-entropy with a fractional target, weighted by the number of moves:

$$M \cdot \ell = -\left[(M-k)\log R + k \log(1-R)\right]$$

This is the negative log-likelihood of $k$ mistakes under the binomial, up to a constant, so every move counts the same. Its expected value is smallest at $R = \mathbb{E}[a]$, the mean per-move recall of the review.
<!-- /fold -->

**Where the pass chance enters.** Neither per-move arm can be trained by the py-fsrs Optimizer, whose loss is fixed; both use the project's shared trainer.

<div class="scroll" role="region" aria-label="Where the pass chance enters each arm; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:640px">

| Stage | A1c-acc (accuracy) | A1c-pass (pass chance) |
|---|---|---|
| Training: what is compared | $R$ with the accuracy | $p_\text{pass}(R, M)$ with pass or fail |
| Scheduling: when the line is due | $p_\text{pass}(R, M)$ falls to 0.9 | the same |
| Evaluation: what is scored | $p_\text{pass}(R, M)$ against real passes and the hidden pass chance | the same |

</div>
</div>

The line-level arms A1 and A1c are scored on the same passes and hidden pass chance with their own line-level recall, so all four arms are compared on one quantity. The experiment therefore asks whether the extra information in accuracy gives better pass-chance predictions than training on pass or fail directly.

### What each target risks

<div class="scroll" role="region" aria-label="Trade-off between the two targets; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| | A1c-acc (accuracy) | A1c-pass (pass chance) |
|---|---|---|
| Uses | the number of mistakes | pass or fail only |
| If the mistake limits change | the weights stay valid | refit needed |
| If real mistakes come in clusters | $R$ stays the mean move recall, but the computed pass chance is too high | the pass chance stays calibrated, but $R$ loses its per-move meaning |

</div>
</div>

In the simulator every move is drawn independently, so both targets are correctly specified there. Whether real players' mistakes cluster only real reviews can show, so both were trained. How the four arms compared on simulated players, including whether accuracy helped, is reported in the [move-recall study](study-move-recall.html); the [side-by-side comparison](move-recall-approaches.html#5-side-by-side) in the record has the full list of differences.

</section>
