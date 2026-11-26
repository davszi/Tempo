+++
toc = []
title = "Synthetic players"
slug = "synthetic-clients"
description = "How a simulated player is built: traits, per-move recall from one line memory, move times, hidden FSRS memory, benchmark profiles and the collection policy."
brand_sub = "simulated players · hidden memory · move times · collection policy"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "synthetic-clients/synthetic-clients.css"]
math = true
+++

# Synthetic players

<section class="card" id="overview">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · what one is</p>
<p class="slide-title">A simulated player is fixed traits plus a hidden memory; the trainer sees only its session rows</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-anatomy-face.svg" alt="A synthetic player: the collection policy chooses the day and the line; the player holds fixed traits and a hidden memory per line; each session writes an observable row that FSRS fitting reads, and hidden truth that only scores the fit."></div><div class="sc-n"><img src="../figures/synthetic-clients-anatomy-narrow.svg" alt="A synthetic player: the collection policy chooses the day and the line; the player holds fixed traits and a hidden memory per line; each session writes an observable row that FSRS fitting reads, and hidden truth that only scores the fit."></div></div></div>
<p class="slide-scope">The simulator in ml/tempo_ml/simulator/ · a model with stated assumptions, not calibrated against human players</p>
<!-- /slide -->

<span id="synthetic-clients-simulating-human-opening-review"></span>

## A simulated player is fixed traits plus a hidden memory, driven by a separate schedule

<p class="bs-lead">Tempo trains its memory model on simulated practice because no human practice history exists yet, and each simulated player keeps a hidden truth that the trainer never sees, so training can be checked against it.</p>

Training on synthetic players before human data exists is a settled project decision ([project context, section 7](../PROJECT_CONTEXT.md#7-training-data-synthetic-clients)). How a player is built, the subject of this page, is the current model in `ml/tempo_ml/simulator/`; it is not a settled product decision, and which human patterns it should reproduce remains open.

<figure id="fig-anatomy">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-anatomy.svg" alt="A synthetic player: the collection policy chooses the day and the line; the player holds fixed traits and a hidden memory per line; each session writes an observable row that FSRS fitting reads, and hidden truth that only scores the fit."></div><div class="sc-n"><img src="../figures/synthetic-clients-anatomy-narrow.svg" alt="A synthetic player: the collection policy chooses the day and the line; the player holds fixed traits and a hidden memory per line; each session writes an observable row that FSRS fitting reads, and hidden truth that only scores the fit."></div></div>
<figcaption><strong>Figure 1.</strong> The parts of one synthetic player and what each session writes. Dashed boxes are hidden from the trainer. Drawn by <a href="../topics/synthetic-clients/figures.py">the page's figure generator</a> from the simulator's code; see the <a href="synthetic-clients-record.html#6-implementation-and-open-choices">record</a>.</figcaption>
</figure>

[Figure 1](#fig-anatomy) separates three roles. A **collection policy** decides on which simulated days a player practises and which line it plays. The **player** answers one question: what happens if this player plays this line now? It has six fixed traits: a baseline time in milliseconds, two numbers $\mu$ and $\sigma$ that shape its hesitation, an effort $\beta$, a practice rate $\alpha$ and a forgetting power $C$. For every line it has learned it also keeps a **hidden memory**: a stability $S$, a difficulty $D$ and a familiarity count $n$.

Each session writes two things. The **session row** has the seven columns a real app session would give: who played, which opening, the review status, the days since the last session, the grade, the total time and the share of first attempts that were right. FSRS fitting reads only these rows ([What the simulator records](review-dataset.html) defines them). The **hidden truth** holds what a real player never shows: the true recall chance, the stability before and after, the familiarity and each player's own memory weights. It scores a fitted model against the truth and never enters training ([Fitting FSRS weights](fsrs-training.html)).

The page follows one session from the inside out: where a move's recall chance comes from, how long a move takes, one review played move by move, how the hidden memory changes afterwards, the earlier multiplicative memory, the three benchmark profiles and the collection policy.

Every rule here is an assumption written into code. None has been calibrated against human players; that calibration (Stage 2) is future work. Numbers on this page are formula values, configured settings or synthetic experiment results, each labelled where it appears.

</section>

<section class="card" id="memory-dynamics">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · recall</p>
<p class="slide-title">Every move of a line reads the same recall chance from one forgetting curve</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-memory-face.svg" alt="Forgetting curves of the three benchmark decay powers C 0.65, 0.50 and 0.35: all pass R 0.9 at t equal to S and separate in the tail, reaching 0.565, 0.590 and 0.626 at eight times S. Every move of a line reads the same R from its curve and draws its recall on its own."></div><div class="sc-n"><img src="../figures/synthetic-clients-memory-narrow.svg" alt="Forgetting curves of the three benchmark decay powers C 0.65, 0.50 and 0.35: all pass R 0.9 at t equal to S and separate in the tail, reaching 0.565, 0.590 and 0.626 at eight times S. Every move of a line reads the same R from its curve and draws its recall on its own."></div></div></div>
<p class="slide-scope">Formula values of the simulator's forgetting curve · one stability, difficulty and familiarity per line, not per move</p>
<!-- /slide -->

<span id="3-memory--lapse-dynamics"></span>

## Every move of a line reads the same recall chance from one forgetting curve

<p class="bs-lead">A line has one hidden memory; when the player reviews it, every move gets the same recall chance R from that line's forgetting curve, and each move then succeeds or fails on its own draw.</p>

[How FSRS models memory](fsrs-memory.html) explains stability and the forgetting curve; this chapter uses them. Stability $S$ is the time in days after which the chance of recalling falls to 0.9. A synthetic player's chance of recalling a move of a line, $t$ days after it last practised that line, is

$$R(t, S) = \left(1 + F\,\frac{t}{S}\right)^{-C}, \qquad F = 0.9^{-1/C} - 1 .$$

The factor $F$ is chosen so that $R = 0.9$ at $t = S$ for every player. The forgetting power $C$ is one of the player's traits and shapes how fast recall falls after that point.

<figure id="fig-memory">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-memory.svg" alt="Forgetting curves of the three benchmark decay powers C 0.65, 0.50 and 0.35: all pass R 0.9 at t equal to S and separate in the tail, reaching 0.565, 0.590 and 0.626 at eight times S. Every move of a line reads the same R from its curve and draws its recall on its own."></div><div class="sc-n"><img src="../figures/synthetic-clients-memory-narrow.svg" alt="Forgetting curves of the three benchmark decay powers C 0.65, 0.50 and 0.35: all pass R 0.9 at t equal to S and separate in the tail, reaching 0.565, 0.590 and 0.626 at eight times S. Every move of a line reads the same R from its curve and draws its recall on its own."></div></div>
<figcaption><strong>Figure 2.</strong> Left: the forgetting curve for the forgetting powers of the three benchmark profiles, against time measured in units of $S$. Right: every move of the line reads the same $R$. Computed from <code>retrievability</code> in <code>memory/state.py</code>; values in the <a href="synthetic-clients-record.html#32-memory-retrievability-r">record, section 3.2</a>.</figcaption>
</figure>

[Figure 2](#fig-memory) shows two things. On the left, the three curves almost coincide until $t = S$ and then separate: at $t = 8S$ a player with $C = 0.65$ recalls a move with chance 0.565, one with $C = 0.50$ with 0.590 and one with $C = 0.35$ with 0.626. A larger $C$ therefore means faster forgetting once a line is overdue.

On the right, the line's one memory serves all its moves. When a player reviews a line of $M$ moves, each move's first attempt is right with the same chance $R$, drawn independently of the others. A wrong move is taken back and tried again, as in the app's Repeating Mode. Since 2026-11-16 a review passes when its mistakes stay within a limit that grows with the line's length; [From one move to a line](move-recall.html) derives the resulting pass chance and [Grading a review](session-grading.html) gives the limits.

The memory stays per line, not per move: one stability $S$, one difficulty $D$ and one familiarity count $n$. Familiarity rises by one after every passed session and falls by two, never below zero, after a review graded Again. Keeping part of it after a lapse is a modelling choice, not an established psychological result. The effort trait $\beta$ does not change recall; it changes only time, as the next chapter shows.

In a Learning session the arrows show every move, so every move is right and its time is drawn as if $R = 1$. The session still counts: it raises familiarity and updates the hidden memory.

</section>

<section class="card" id="hesitation-model">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · move time</p>
<p class="slide-title">A move takes a fixed floor plus a skewed hesitation that grows as memory fades and shrinks with practice</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-latency-face.svg" alt="Distribution of one attempt's time for the balanced profile in three states: a practised line, median 752 ms; a new line, median 1,119 ms; a faded line, median 1,650 ms. No time falls below the 300 ms baseline. The grade's time bands are marked at 1,500 and 3,500 ms."></div><div class="sc-n"><img src="../figures/synthetic-clients-latency-narrow.svg" alt="Distribution of one attempt's time for the balanced profile in three states: a practised line, median 752 ms; a new line, median 1,119 ms; a faded line, median 1,650 ms. No time falls below the 300 ms baseline. The grade's time bands are marked at 1,500 and 3,500 ms."></div></div></div>
<p class="slide-scope">Balanced profile's mean traits · formula distributions, not measured human move times</p>
<!-- /slide -->

<span id="2-the-hesitation-latency-engine"></span>

## A move takes a fixed floor plus a skewed hesitation that grows as memory fades and shrinks with practice

<p class="bs-lead">Each attempt's time is the player's baseline plus a random hesitation that a faded memory stretches and familiarity shortens; the grade later reads these times.</p>

The time of one attempt, in milliseconds, is

$$T = b + 1000\,H\;e^{\beta(1-R)}\;\frac{1}{1+\alpha n}, \qquad \ln H \sim \operatorname{Normal}(\mu, \sigma).$$

Read it term by term. The **baseline** $b$ is a floor for seeing the board and moving a piece; no attempt is faster. The **raw hesitation** $H$ is a time in seconds, hence the factor 1000. Its logarithm is normally distributed, so $H$ is never negative and has a long right tail: most attempts are quick, a few are slow. Its median is $e^{\mu}$ seconds and $\sigma$ sets the spread. The **strain** $e^{\beta(1-R)}$ equals 1 when recall is certain and grows as $R$ falls; the effort trait $\beta$ sets how strongly a player slows down when unsure. The **practice factor** $1/(1+\alpha n)$ shrinks hesitation as familiarity $n$ grows, so a well-practised line approaches the baseline.

<figure id="fig-latency">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-latency.svg" alt="Distribution of one attempt's time for the balanced profile in three states: a practised line, median 752 ms; a new line, median 1,119 ms; a faded line, median 1,650 ms. No time falls below the 300 ms baseline. The grade's time bands are marked at 1,500 and 3,500 ms."></div><div class="sc-n"><img src="../figures/synthetic-clients-latency-narrow.svg" alt="Distribution of one attempt's time for the balanced profile in three states: a practised line, median 752 ms; a new line, median 1,119 ms; a faded line, median 1,650 ms. No time falls below the 300 ms baseline. The grade's time bands are marked at 1,500 and 3,500 ms."></div></div>
<figcaption><strong>Figure 3.</strong> How one attempt's time is distributed for a player with the balanced profile's traits ($b$ = 300 ms, $\mu = -0.2$, $\sigma = 0.40$, $\beta = 1.0$, $\alpha = 0.25$), in three states; dotted lines mark each median. Shaded: the normal band of the grade. Computed from the formula of <code>sample_move_time_ms</code> in <code>recall.py</code>; values in the <a href="synthetic-clients-record.html#34-hesitation-latency-model">record, section 3.4</a>.</figcaption>
</figure>

[Figure 3](#fig-latency) shows both effects on one player. On a new line with certain recall ($R = 1$, $n = 0$) the median attempt takes 1,119 ms. When the line has faded to $R = 0.5$, strain stretches the whole distribution: the median becomes 1,650 ms and the tail reaches past 2.5 s. A practised line ($R = 0.9$, $n = 4$) is faster than both, with a median of 752 ms, because familiarity halves the hesitation. The means are 1,187, 1,762 and 790 ms.

Every attempt draws its own time with the same $R$ and $n$, retries included. The grade uses only first attempts: it averages the first-attempt times of the right moves after the first move, calls a mean below 1.5 s fast and one above 3.5 s slow ([Grading a review](session-grading.html)). So time is not only an output. Through the grade it changes how much the hidden memory grows, as the session in the next chapter shows.

These are assumptions. How human move times are distributed in Repeating Mode has not been measured, and the multipliers for move depth and position sharpness that the specification names are deferred ([record, section 5](synthetic-clients-record.html#5-deferred-context-extensions-post-demo-scope)).

</section>

<section class="card" id="session-walkthrough">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · one review</p>
<p class="slide-title">One wrong draw in a 6-move review costs a retry, makes the grade Hard and still grows the memory to 10.2 days</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-session-face.svg" alt="One constructed review of a 6-move line at R 0.9 by the balanced profile: each move's recall draw and time; move 3's first draw, 0.95, is above 0.9, so the move is taken back and retried. One mistake reaches the limit for 6 moves, so the grade is Hard; total time 6,500 ms, accuracy 0.833; hidden stability grows from 4 to 10.2 days."></div><div class="sc-n"><img src="../figures/synthetic-clients-session-narrow.svg" alt="One constructed review of a 6-move line at R 0.9 by the balanced profile: each move's recall draw and time; move 3's first draw, 0.95, is above 0.9, so the move is taken back and retried. One mistake reaches the limit for 6 moves, so the grade is Hard; total time 6,500 ms, accuracy 0.833; hidden stability grows from 4 to 10.2 days."></div></div></div>
<p class="slide-scope">Constructed example: chosen draws and state, computed with the simulator's functions · not a simulator run</p>
<!-- /slide -->

## One review, move by move: draws, a retry, times, then a grade and a memory update

<p class="bs-lead">A review chains the previous chapters: one recall chance for every move, a draw and a time per attempt, a grade from mistakes and times, and an update of the hidden memory.</p>

The example is constructed: the state and the draws are chosen, and every value follows from the simulator's own functions. A player with the balanced profile's traits reviews a line of 6 moves whose stability is $S$ = 4 days, difficulty $D$ = 5 and familiarity 2, exactly 4 days after the last session. Every move therefore has $R = 0.9$.

<figure id="fig-session">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-session.svg" alt="One constructed review of a 6-move line at R 0.9 by the balanced profile: each move's recall draw and time; move 3's first draw, 0.95, is above 0.9, so the move is taken back and retried. One mistake reaches the limit for 6 moves, so the grade is Hard; total time 6,500 ms, accuracy 0.833; hidden stability grows from 4 to 10.2 days."></div><div class="sc-n"><img src="../figures/synthetic-clients-session-narrow.svg" alt="One constructed review of a 6-move line at R 0.9 by the balanced profile: each move's recall draw and time; move 3's first draw, 0.95, is above 0.9, so the move is taken back and retried. One mistake reaches the limit for 6 moves, so the grade is Hard; total time 6,500 ms, accuracy 0.833; hidden stability grows from 4 to 10.2 days."></div></div>
<figcaption><strong>Figure 4.</strong> The review attempt by attempt. Each gauge runs from 0 to 1; a draw $u$ in the shaded part above 0.9 is a wrong move. Bars give each attempt's time in milliseconds. Bottom: what the session produces. The draws and times are listed in the <a href="synthetic-clients-record.html#worked-session-one-review-move-by-move">record's worked session</a>.</figcaption>
</figure>

Follow [Figure 4](#fig-session) from left to right. Each attempt draws a number $u$ between 0 and 1 and is right when $u < R$. Moves 1 and 2 draw 0.42 and 0.77 and are right. Move 3 draws 0.95: the wrong move is taken back and the player tries again, drawing 0.31, which is right. Moves 4 to 6 are right. Each attempt also draws its own time, here 903, 817, 1,145 and 1,004, 968, 761 and 903 ms.

The grade comes next. One first-attempt mistake is exactly the limit for a line of 6 moves, so the review is Hard whatever its pace. Had move 3 been right at once, the mean of the timed moves 2 to 6 would have been 919 ms, below the 1.5 s fast bound, and the review would have been Easy.

The session row records a total time of 6,500 ms, every attempt included, and an accuracy of 0.833: five of six first attempts were right. Hidden memory then updates: Hard is a pass, so familiarity rises from 2 to 3; FSRS memory, the next chapter, takes stability from 4 to 10.2 days and difficulty from 5 to 6.67. Finally the collection policy sets the next interval to 1.2 times the previous one, times noise.

A retry is not unlimited. The simulator allows at most five attempts per move. If the fifth is also wrong, the session moves on and memory updates without a correct attempt ever being recorded; the client's own description assumes the fifth attempt succeeds. What exhausting the cap should mean is an open decision; the [record](synthetic-clients-record.html#6-implementation-and-open-choices) lists the options and a provisional recommendation. The app instead shows hints after mistakes and can end a review early.

</section>

<section class="card" id="hidden-memory">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · hidden memory</p>
<p class="slide-title">FSRS memory turns each session's grade into new stability: from 4 days, Hard gives 10.2 and Easy 23.2</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-fsrs-update-face.svg" alt="FSRS memory on a log scale of days. A line's first session sets stability from its grade: 0.21, 1.29, 2.31 or 8.30 days for Again, Hard, Good or Easy. An on-time review of a line at 4 days moves it to 1.0, 10.2, 14.3 or 23.2 days, and its difficulty from 5 to 8.34, 6.67, 4.99 or 3.31."></div><div class="sc-n"><img src="../figures/synthetic-clients-fsrs-update-narrow.svg" alt="FSRS memory on a log scale of days. A line's first session sets stability from its grade: 0.21, 1.29, 2.31 or 8.30 days for Again, Hard, Good or Easy. An on-time review of a line at 4 days moves it to 1.0, 10.2, 14.3 or 23.2 days, and its difficulty from 5 to 8.34, 6.67, 4.99 or 3.31."></div></div></div>
<p class="slide-scope">FSRS-6 default weights with C = 0.5 · each simulated player has its own weights around these · the only hidden memory since 2026-11-16</p>
<!-- /slide -->

## FSRS memory turns each session's grade into new stability and difficulty

<p class="bs-lead">Since 2026-11-16 every simulated player's hidden memory is FSRS-6 itself: after each session the grade, the line's difficulty, its current stability and the recall chance set the new stability.</p>

The hidden memory decides how the line's stability $S$ and difficulty $D$ change after a session. The simulator uses the FSRS-6 update for this, the same model the trainer fits; [How FSRS models memory](fsrs-memory.html) gives its formulas, and this chapter shows what they do to a synthetic player's line.

<figure id="fig-hidden-models">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-fsrs-update.svg" alt="FSRS memory on a log scale of days. A line's first session sets stability from its grade: 0.21, 1.29, 2.31 or 8.30 days for Again, Hard, Good or Easy. An on-time review of a line at 4 days moves it to 1.0, 10.2, 14.3 or 23.2 days, and its difficulty from 5 to 8.34, 6.67, 4.99 or 3.31."></div><div class="sc-n"><img src="../figures/synthetic-clients-fsrs-update-narrow.svg" alt="FSRS memory on a log scale of days. A line's first session sets stability from its grade: 0.21, 1.29, 2.31 or 8.30 days for Again, Hard, Good or Easy. An on-time review of a line at 4 days moves it to 1.0, 10.2, 14.3 or 23.2 days, and its difficulty from 5 to 8.34, 6.67, 4.99 or 3.31."></div></div>
<figcaption><strong>Figure 5.</strong> Left: stability after a line's first session, by its grade. Right: stability after an on-time review of a line at 4 days ($R = 0.9$, $D = 5$), by grade, with the new difficulty. Days on a log scale. Computed with <code>FSRSMemory.start</code> and <code>update</code> and the FSRS-6 default weights with $w_{20} = C = 0.5$; values in the <a href="synthetic-clients-record.html#worked-example-one-review-under-both-rules">record's worked example</a>.</figcaption>
</figure>

[Figure 5](#fig-hidden-models) reads in two steps. A line's **first session**, normally the Learning session, sets stability from its grade alone: 0.21 days for Again, 1.29 for Hard, 2.31 for Good and 8.30 for Easy, with difficulty 6.41, 5.11, 2.12 and 1.00. Every **later session** updates both. On the right, the same on-time review ends at 10.2 days if graded Hard, 14.3 if Good and 23.2 if Easy. Again uses FSRS's forget update instead, and stability drops to the one-day floor; difficulty rises from 5 to 8.34, so the line's next clean reviews grow less. The floor holds for every lapse: after Again, stability never falls below one day unless it was already lower. A second session on the same day, less than a day later, uses FSRS's short-term update.

The grade comes from the review's mistakes and times, as the previous chapter showed. Hesitation therefore changes memory: the same clean review grows a line to 23.2 days when fast and 14.3 days when at normal pace.

Players do not share one set of weights. Each gets its own 21 FSRS-6 weights: the defaults multiplied by log-normal noise with standard deviation 0.15 on $w_0$ to $w_{16}$, the same-day weights $w_{17}$ to $w_{19}$ left at their defaults, the four initial stabilities sorted so that a better first grade never starts weaker, and $w_{20}$ set to the player's forgetting power $C$. All are then clipped to the FSRS bounds. The weights come from their own random stream, so changing them leaves the players, sides and repertoires unchanged. Recall always uses the trait $C$; for a $C$ outside FSRS's range of 0.1 to 0.8 the exported weight is clipped while the simulation is not, a boundary the [record](synthetic-clients-record.html#7-offline-simulator-and-hidden-memory) explains.

Why FSRS as the hidden memory? Because then each move behaves exactly as FSRS-6 assumes, so the simulation checks whether the trainers can recover a model of the right kind. Three things still differ from a plain FSRS process: a line passes or fails as a whole, the update uses the whole session's grade, and the lapse floor. Whether real players forget like this is unmeasured.

</section>

<section class="card" id="multiplicative-memory">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · the earlier memory model</p>
<p class="slide-title">Multiplicative memory grew every clean on-time review by ×2.83, whatever the grade, difficulty or strength</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-multiplicative-face.svg" alt="Growth factor of stability after one review in seven cases. Multiplicative memory gives 2.83 to every clean on-time review and 3.13 to a late one; FSRS memory gives 3.57 for Good, 2.54 for Hard, 5.81 for Easy, 1.86 for an often-failed line, 5.63 for a late review and 2.75 for a strong line. After a mistake multiplicative memory keeps 0.30 of S and FSRS memory falls to the one-day floor, 0.25 of S here."></div><div class="sc-n"><img src="../figures/synthetic-clients-multiplicative-narrow.svg" alt="Growth factor of stability after one review in seven cases. Multiplicative memory gives 2.83 to every clean on-time review and 3.13 to a late one; FSRS memory gives 3.57 for Good, 2.54 for Hard, 5.81 for Easy, 1.86 for an often-failed line, 5.63 for a late review and 2.75 for a strong line. After a mistake multiplicative memory keeps 0.30 of S and FSRS memory falls to the one-day floor, 0.25 of S here."></div></div></div>
<p class="slide-scope">Historical model, removed on 2026-11-16 · kept to read the 2026-11-13 study · update arithmetic, not simulation results</p>
<!-- /slide -->

## Multiplicative memory, kept for the 2026-11-13 study, grew every clean review by recall alone

<p class="bs-lead">Until 2026-11-16 the simulator could instead use a multiplicative memory whose growth depended only on the recall chance; it explains the 2026-11-13 study and shows what FSRS memory adds.</p>

The multiplicative memory was removed from the code on 2026-11-16 (commit `54446db`; the last version is at `b854419`). It is described here because the [2026-11-13 study](study-multiplicative-memory.html) used it. Its rule was short. A new line started at $S$ = 1 day. A clean session multiplied stability by a factor that depended only on the recall chance at the start of the session,

$$S' = S\,\bigl(1 + 1.5\,e^{2(1-R)}\bigr),$$

which is ×2.83 at $R = 0.9$ and ×5.08 at $R = 0.5$. A lapse multiplied stability by 0.3, with the same one-day floor as FSRS memory. Players shared these constants and differed only in their forgetting power $C$. Everything else, the recall curve, the draws, the times, the retries and the collection policy, was the same in both memories; under the grading rule of that time any first-attempt mistake was a lapse.

<figure id="fig-multiplicative">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-multiplicative.svg" alt="Growth factor of stability after one review in seven cases. Multiplicative memory gives 2.83 to every clean on-time review and 3.13 to a late one; FSRS memory gives 3.57 for Good, 2.54 for Hard, 5.81 for Easy, 1.86 for an often-failed line, 5.63 for a late review and 2.75 for a strong line. After a mistake multiplicative memory keeps 0.30 of S and FSRS memory falls to the one-day floor, 0.25 of S here."></div><div class="sc-n"><img src="../figures/synthetic-clients-multiplicative-narrow.svg" alt="Growth factor of stability after one review in seven cases. Multiplicative memory gives 2.83 to every clean on-time review and 3.13 to a late one; FSRS memory gives 3.57 for Good, 2.54 for Hard, 5.81 for Easy, 1.86 for an often-failed line, 5.63 for a late review and 2.75 for a strong line. After a mistake multiplicative memory keeps 0.30 of S and FSRS memory falls to the one-day floor, 0.25 of S here."></div></div>
<figcaption><strong>Figure 6.</strong> New stability divided by old stability after one review, for seven cases of a balanced player ($C = 0.5$) reviewing a 6-move line at $S$ = 4 days unless stated; FSRS memory with the default weights. The dashed line marks ×2.83. Computed with both models' update functions on 2026-11-16 (<a href="synthetic-clients-record.html#worked-example-one-review-under-both-rules">record's worked example</a>); the Again factor of FSRS memory is its 1.0-day floor divided by 4 days.</figcaption>
</figure>

[Figure 6](#fig-multiplicative) puts the two rules side by side. Multiplicative memory gives every clean on-time review the same ×2.83, whether it was graded Hard, Good or Easy, whether the line had often failed and whether its memory was already strong. FSRS memory separates these cases: Easy grows the line ×5.81 and Hard ×2.54; a line with difficulty 9 grows only ×1.86; a late but clean review, at $R = 0.825$ after 8 days, grows ×5.63 against ×3.13; a strong line at 40 days grows slightly less, ×2.75. After a mistake the two end close together, ×0.30 against the one-day floor, but FSRS memory also raises the line's difficulty.

The two memories answered different questions. FSRS memory follows the model the trainer fits, so it tests whether training recovers the right kind of model. Multiplicative memory was a separate construction, so it tested how FSRS copes when players do not forget the way FSRS assumes. Which one resembles human players is unknown.

Reviews in the studies' test clients passed 58.2% of the time with multiplicative memory and 38.4% with FSRS memory. Those are synthetic results from two different studies, the [2026-11-13 study](study-multiplicative-memory.html) and the [2026-11-14 study](study-fsrs-memory.html), under the earlier grading rule. They also used different groupings of the opening catalog, 91 against 82 families, so the gap does not isolate the memory change, and which rule difference causes it was not measured.

</section>

<section class="card" id="archetypes">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · benchmark profiles</p>
<p class="slide-title">Three profiles span fast to deliberate play: on a faded line the Diligent profile slows to 4,691 ms, the Fast one only to 962 ms</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-profiles-face.svg" alt="Mean first-attempt time against recall R for the three benchmark profiles on a new line: Fast rises from 827 to 962 ms, Balanced from 1,187 to 1,762 ms and Diligent from 1,815 to 4,691 ms as R falls from 1 to 0.5. Beside it, each profile's traits."></div><div class="sc-n"><img src="../figures/synthetic-clients-profiles-narrow.svg" alt="Mean first-attempt time against recall R for the three benchmark profiles on a new line: Fast rises from 827 to 962 ms, Balanced from 1,187 to 1,762 ms and Diligent from 1,815 to 4,691 ms as R falls from 1 to 0.5. Beside it, each profile's traits."></div></div></div>
<p class="slide-scope">Chosen benchmark settings, not fitted human cohorts · expected times from the formula, familiarity 0</p>
<!-- /slide -->

## Three benchmark profiles set the traits, and each is spread into 100 players

<p class="bs-lead">The three profiles are chosen settings that span fast, average and deliberate play; they are benchmarks for testing the trainers, not fitted human cohorts.</p>

Every synthetic player starts from one of three benchmark profiles: Fast (impulsive), Balanced (average) and Diligent (deliberate). A profile fixes the six traits of the previous chapters. The Fast profile has a 220 ms baseline, a median hesitation of 0.55 s, little effort ($\beta = 0.4$) and the fastest forgetting ($C = 0.65$). The Balanced profile has 300 ms, 0.82 s, $\beta = 1.0$ and $C = 0.50$. The Diligent profile has 380 ms, 1.35 s, high effort ($\beta = 2.2$) and the slowest forgetting ($C = 0.35$). The practice rates $\alpha$ are 0.35, 0.25 and 0.20, and the hesitation spreads $\sigma$ are 0.45, 0.40 and 0.35.

<figure id="fig-profiles">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-profiles.svg" alt="Mean first-attempt time against recall R for the three benchmark profiles on a new line: Fast rises from 827 to 962 ms, Balanced from 1,187 to 1,762 ms and Diligent from 1,815 to 4,691 ms as R falls from 1 to 0.5. Beside it, each profile's traits."></div><div class="sc-n"><img src="../figures/synthetic-clients-profiles-narrow.svg" alt="Mean first-attempt time against recall R for the three benchmark profiles on a new line: Fast rises from 827 to 962 ms, Balanced from 1,187 to 1,762 ms and Diligent from 1,815 to 4,691 ms as R falls from 1 to 0.5. Beside it, each profile's traits."></div></div>
<figcaption><strong>Figure 7.</strong> Left: the expected time of a first attempt as recall falls from 1 to 0.5, for each profile's own traits and familiarity 0; the shaded band is the grade's normal pace. Right: the profiles' traits; hesitation is the median $e^{\mu}$. Traits from <code>ARCHETYPES</code> in <code>clients.py</code>; times from the formula of the move-time chapter (<a href="synthetic-clients-record.html#4-benchmark-archetypes-stage-1-demo-profiles">record, section 4</a>).</figcaption>
</figure>

[Figure 7](#fig-profiles) shows how differently the profiles react to a fading memory. As recall falls from 1 to 0.5, the Fast profile's expected first attempt grows only from 827 to 962 ms. The Balanced profile's grows from 1,187 to 1,762 ms. The Diligent profile's grows from 1,815 to 4,691 ms, because its high effort multiplies hesitation by 3.0 at $R = 0.5$.

Since the grade reads pace, the profiles also differ in grades. The Fast profile's expected time stays in the fast band at every recall shown; the Balanced profile's is fast at $R = 1$ and $R = 0.9$ (1,280 ms) and normal at $R = 0.5$; the Diligent profile's is normal at $R = 1$ and $R = 0.9$ (2,168 ms) and slow at $R = 0.5$. This compares expected single times with bounds on a review's mean time, so it describes tendencies, not a measured distribution of grades.

The generator does not copy the profiles exactly. Each player's traits are drawn around its profile with standard deviations of 25 ms for the baseline, 0.15 for $\mu$, 0.05 for $\sigma$, 0.2 for $\beta$, 0.04 for $\alpha$ and 0.05 for $C$, then clamped to the allowed ranges, such as a baseline of 150 to 500 ms. Each configured population has 100 players per profile; the hold-out population has 20.

Nothing here is fitted to people. The trait distribution is the place where a future human calibration would supply a measured mean and spread; no fitting of traits to human data exists yet.

</section>

<section class="card" id="collection-policy">

<!-- slide -->
<p class="slide-eyebrow">Synthetic players · collection policy</p>
<p class="slide-title">A separate policy decides when a player practises, which lines, and the next interval from the grade</p>
<div class="slide-main"><div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-policy-face.svg" alt="Left: one active day of a synthetic player, starting between 0.3 and 0.7 of the day: due reviews oldest first up to a budget of 8 to 30, then 1 to 3 new lines, each a Learning session followed 3 minutes later by a test review. Right: intervals without noise after repeated Hard, Good and Easy reviews: Good grows 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap."></div><div class="sc-n"><img src="../figures/synthetic-clients-policy-narrow.svg" alt="Left: one active day of a synthetic player, starting between 0.3 and 0.7 of the day: due reviews oldest first up to a budget of 8 to 30, then 1 to 3 new lines, each a Learning session followed 3 minutes later by a test review. Right: intervals without noise after repeated Hard, Good and Easy reviews: Good grows 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap."></div></div></div>
<p class="slide-scope">Configured synthetic settings · a data-collection policy, not FSRS scheduling and not the app's schedule</p>
<!-- /slide -->

## A separate policy decides when a player practises, which lines, and the next interval

<p class="bs-lead">The player model only answers what happens in a session; a separate collection policy decides attendance, which lines are reviewed or learned, and when each line comes back.</p>

Before practice starts, each player gets a plan: a side, White or Black; a repertoire of 15 to 40 lines from 2 to 6 opening families, drawn uniformly, each line needing at least 2 moves from the player's side and a display name unique within the repertoire; a chance between 0.50 and 0.95 of practising on any given day; and a daily review budget between 8 and 30. The simulation then runs for 180 days.

<figure id="fig-collection">
<div class="sc-fig"><div class="sc-w"><img src="../figures/synthetic-clients-policy.svg" alt="Left: one active day of a synthetic player, starting between 0.3 and 0.7 of the day: due reviews oldest first up to a budget of 8 to 30, then 1 to 3 new lines, each a Learning session followed 3 minutes later by a test review. Right: intervals without noise after repeated Hard, Good and Easy reviews: Good grows 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap."></div><div class="sc-n"><img src="../figures/synthetic-clients-policy-narrow.svg" alt="Left: one active day of a synthetic player, starting between 0.3 and 0.7 of the day: due reviews oldest first up to a budget of 8 to 30, then 1 to 3 new lines, each a Learning session followed 3 minutes later by a test review. Right: intervals without noise after repeated Hard, Good and Easy reviews: Good grows 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap."></div></div>
<figcaption><strong>Figure 8.</strong> Left: the order of sessions on one active day. Right: the interval after each review if every review got the same grade and no noise applied, on a log scale; the shaded band is the middle two thirds of the noise around Good. Computed from <code>simulate_client</code> and <code>_next_interval</code> in <code>practice.py</code> (<a href="synthetic-clients-record.html#9-practice-policy-generation-and-demo-producer">record, section 9</a>).</figcaption>
</figure>

The left of [Figure 8](#fig-collection) is one active day. The player starts at a random time between 0.3 and 0.7 of the day. It first reviews the lines that are due by the end of the day, oldest first, up to its budget. Then it learns 1 to 3 new lines: a Learning session with arrows and, 3 minutes after it ends, a test review without them. Sessions are one minute apart, and each session's recorded time advances the clock.

The right of the figure is the next-interval rule. After every review the policy sets when the line is due again: Again sends it back to one day; Hard, Good and Easy multiply the previous interval by 1.2, 2.5 and 3.5, with a minimum of one day, or two for Easy. A log-normal noise with $\sigma$ = 0.35 then multiplies the interval, and a cap of 365 days applies. Without noise, repeated Good reviews would give 2.5, 6.25, 15.6, 39.1, 97.7 and 244.1 days, then the cap; repeated Easy reviews 3.5, 12.25, 42.9 and 150.1 days; repeated Hard reviews only 1.2, 1.44, 1.73, 2.07 and 2.49. The noise moves an interval by a factor between 0.70 and 1.42 two times in three, and each noisy interval is the one the next review multiplies.

This rule is deliberately not FSRS's scheduler, and it is not the app's schedule either. The app schedules with Py-FSRS, sets a learned line's first review for the next local morning without grading the Learning session, and admits only lines that no other line extends ([How the app is built](system-architecture.html)). These differences have not been measured for their effect on training. The separate demo generator `backend/synthetic_clients.py` counts every half-move, schedules with the backend's FSRS and always succeeds on the first retry, so its output is not interchangeable with the simulator's even though the session columns match.

Main and hold-out populations use seeds 20261111 and 20261112. Each run writes a manifest of its settings, inputs and output hashes; [What the simulator records](review-dataset.html) describes the files and the [ML development guide](docs.development.ml.md.html) the commands.

</section>
