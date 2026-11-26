+++
toc = []
title = "Fitting FSRS weights"
slug = "fsrs-training"
description = "How Tempo fits FSRS-6 weights offline on held-out synthetic players, and how each metric judges a fit."
brand_sub = "offline fitting · held-out players · how a fit is judged"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "fsrs-training/fsrs-training.css"]
math = true
+++

# Fitting FSRS weights

<section class="card" id="offline-and-runtime">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · where fitting happens</p>
<p class="slide-title">Weights are fitted offline; the app only reads them from one file and schedules</p>
<div class="slide-main ft-fill">
<div class="ft-lanes" role="img" aria-label="Two lanes. Offline: synthetic review histories, then fit 21 weights, then score held-out players. A weights file, copied by hand in a commit, joins the fit to the runtime lane. Runtime: the player's stored reviews, then the py-fsrs Scheduler with the 21 weights, then each line's next due date.">
<p class="ft-lane-name">Offline<small>ml/tempo_ml</small></p>
<div class="ft-box"><b>Review histories</b><span>synthetic players, hidden truth beside them</span></div>
<p class="ft-arrow">→</p>
<div class="ft-box is-key"><b>Fit 21 weights</b><span>one global set for all players</span></div>
<p class="ft-arrow">→</p>
<div class="ft-box"><b>Score held-out players</b><span><code>metrics.json</code></span></div>
<div class="ft-bridge"><span class="ft-file">fitted_global.csv</span><small>the fit's 21 weights, copied by hand in a commit</small></div>
<p class="ft-note is-alert ft-bridge-note"><b>Loaded now: a per-move fit.</b> The runtime scheduler still reads R as the whole line's recall; that pairing is not accepted.</p>
<p class="ft-lane-name">Runtime<small>backend</small></p>
<div class="ft-box"><b>Stored reviews</b><span>the player's own practice</span></div>
<p class="ft-arrow">→</p>
<div class="ft-box is-key"><b>py-fsrs Scheduler</b><span>the 21 weights, unchanged</span></div>
<p class="ft-arrow">→</p>
<div class="ft-box"><b>Next due date</b><span>of each line, for Repeating</span></div>
</div>
</div>
<p class="slide-scope">Weights fitted on synthetic players only · the app never trains · which weights ship is a team decision</p>
<!-- /slide -->

## Weights are fitted offline; the app only reads them from one file

<p class="bs-lead">Tempo fits FSRS weights in a separate Python package on recorded review histories; the running app never trains, it schedules with 21 numbers read from one file.</p>

FSRS-6 describes each line's memory with a stability, a difficulty and a recall that falls with time. [How FSRS models memory](fsrs-memory.html) explains those three. How fast stability grows after a pass, how far it drops after a fail and how recall decays are set by 21 weights, `w0` to `w20`. py-fsrs 6.3.2 ships a default set. *Fitting* means choosing the 21 values that make the model's predictions agree best with recorded reviews.

<figure id="fig-training-boundary">
<div class="bs-grid g2" role="img" aria-label="Offline lane: synthetic review histories, fit one global set of 21 weights, score held-out players. Runtime lane: stored reviews, the py-fsrs Scheduler with the weights read from backend/fitted_global.csv, each line's next due date. A commit copies weights from the first lane to the second.">
<div class="bs-part bs-violet"><h3>Offline: <code>ml/tempo_ml</code></h3><p><strong>Review histories → fit 21 weights → score held-out players</strong></p><p>Histories come from synthetic players. The simulator's hidden memory sits beside them and serves only diagnostics and scoring.</p></div>
<div class="bs-part bs-teal"><h3>Runtime: <code>backend</code></h3><p><strong>Stored reviews → py-fsrs Scheduler → next due date</strong></p><p>The web app reads <code>backend/fitted_global.csv</code> and passes its 21 values unchanged to the Scheduler. It never refits them.</p></div>
</div>
<figcaption><strong>Figure 1.</strong> The two lanes share only a weights file, which a developer copies in a commit. Source: <a href="fsrs-training-record.html#limits">runtime weights</a> in the training record.</figcaption>
</figure>

[Figure 1](#fig-training-boundary) shows the only connection between the lanes. Since commit `fd3fe89` the file holds the per-move A1c-pass fit of seed 20261111 from the [move recall study](study-move-recall.html). Those weights were fitted with R as the recall of one move. The runtime scheduler still treats R as the recall of the whole line. The [move recall record](move-recall-record.html#74-which-weights-ship) says the weights and a scheduler change should ship together; the team has not decided which weights ship.

The training data come from [synthetic players](synthetic-clients.html), recorded in the schema described on [What the simulator records](review-dataset.html). The simulator and the app also differ in Learning, review intervals, retries and eligible lines. Those [implemented differences](synthetic-clients-record.html#8-simulator-app-and-accepted-specification) limit how far a synthetic fit transfers, before human realism is even considered.

</section>

<section class="card" id="method">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · holding players out</p>
<p class="slide-title">Whole players are held out, so every score comes from histories the fit never saw</p>
<div class="slide-main">
<div class="ft-split">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 600 364" role="img" aria-label="Three archetype blocks of 100 players each: in every block 70 fit players, 10 validation players and 20 test players. Below, a separate hold-out population of 20 players per archetype, drawn dashed.">
<text x="96" y="34" text-anchor="middle" font-size="21" class="sub">balanced</text>
<path class="r-fit" d="M24,56h144 M24,72h144 M24,88h144 M24,104h144 M24,120h144 M24,136h144 M24,152h144"/>
<path class="r-val" d="M24,168h144"/>
<path class="r-test" d="M24,184h144 M24,200h144"/>
<path class="r-hold" d="M24,280h144 M24,296h144"/>
<text x="288" y="34" text-anchor="middle" font-size="21" class="sub">blitzer</text>
<path class="r-fit" d="M216,56h144 M216,72h144 M216,88h144 M216,104h144 M216,120h144 M216,136h144 M216,152h144"/>
<path class="r-val" d="M216,168h144"/>
<path class="r-test" d="M216,184h144 M216,200h144"/>
<path class="r-hold" d="M216,280h144 M216,296h144"/>
<text x="480" y="34" text-anchor="middle" font-size="21" class="sub">diligent</text>
<path class="r-fit" d="M408,56h144 M408,72h144 M408,88h144 M408,104h144 M408,120h144 M408,136h144 M408,152h144"/>
<path class="r-val" d="M408,168h144"/>
<path class="r-test" d="M408,184h144 M408,200h144"/>
<path class="r-hold" d="M408,280h144 M408,296h144"/>
<line x1="16" y1="228" x2="584" y2="228" class="grid"/>
<text x="16" y="260" font-size="21" class="sub">hold-out: new players, generated with their own seed</text>
<path class="r-fit" d="M24,344h0"/><text x="40" y="352" font-size="21">fit 210</text>
<path class="r-val" d="M146,344h0"/><text x="162" y="352" font-size="21">validation 30</text>
<path class="r-test" d="M318,344h0"/><text x="334" y="352" font-size="21">test 60</text>
<path class="r-hold" d="M442,344h0"/><text x="458" y="352" font-size="21">hold-out 60</text>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 600 400" role="img" aria-label="Three archetype blocks of 100 players each: in every block 70 fit players, 10 validation players and 20 test players. Below, a separate hold-out population of 20 players per archetype, drawn dashed.">
<text x="96" y="34" text-anchor="middle" font-size="25" class="sub">balanced</text>
<path class="r-fit" d="M24,56h144 M24,72h144 M24,88h144 M24,104h144 M24,120h144 M24,136h144 M24,152h144"/>
<path class="r-val" d="M24,168h144"/>
<path class="r-test" d="M24,184h144 M24,200h144"/>
<path class="r-hold" d="M24,280h144 M24,296h144"/>
<text x="288" y="34" text-anchor="middle" font-size="25" class="sub">blitzer</text>
<path class="r-fit" d="M216,56h144 M216,72h144 M216,88h144 M216,104h144 M216,120h144 M216,136h144 M216,152h144"/>
<path class="r-val" d="M216,168h144"/>
<path class="r-test" d="M216,184h144 M216,200h144"/>
<path class="r-hold" d="M216,280h144 M216,296h144"/>
<text x="480" y="34" text-anchor="middle" font-size="25" class="sub">diligent</text>
<path class="r-fit" d="M408,56h144 M408,72h144 M408,88h144 M408,104h144 M408,120h144 M408,136h144 M408,152h144"/>
<path class="r-val" d="M408,168h144"/>
<path class="r-test" d="M408,184h144 M408,200h144"/>
<path class="r-hold" d="M408,280h144 M408,296h144"/>
<line x1="16" y1="228" x2="584" y2="228" class="grid"/>
<text x="16" y="260" font-size="25" class="sub">hold-out: new players, own seed</text>
<path class="r-fit" d="M24,344h0"/><text x="40" y="352" font-size="25">fit 210</text>
<path class="r-val" d="M300,344h0"/><text x="316" y="352" font-size="25">validation 30</text>
<path class="r-test" d="M24,384h0"/><text x="40" y="392" font-size="25">test 60</text>
<path class="r-hold" d="M300,384h0"/><text x="316" y="392" font-size="25">hold-out 60</text>
</svg></div>
<ol class="slide-points">
<li class="is-key"><b>Fit 210 players</b><p>Their eligible reviews choose one global set of 21 weights.</p></li>
<li><b>Validation 30 players</b><p>Choose the personalization strength; idle when personalization is skipped.</p></li>
<li class="is-key"><b>Test 60 players</b><p>Scored only. No review of theirs enters the fit.</p></li>
<li><b>Hold-out 60 players</b><p>A new population from its own seed, scored the same way.</p></li>
</ol>
</div>
</div>
<p class="slide-scope">Split of the dated studies: seed 7, 100 players per archetype · dots grouped by role, not by identity · synthetic players only</p>
<!-- /slide -->

## Hold whole players out before fitting

<p class="bs-lead">The fit sees only some players; its scores come from players whose reviews never touched the weights.</p>

`split_clients` shuffles the players of each archetype with a seed (default 7). It puts 20% of them in the test group and 10% in the validation group; the rest fit. Splitting by player, not by review, keeps every review of a test player out of fitting. The dated studies generate 100 players per archetype, so the split is the one in [Figure 2](#fig-player-split).

<figure id="fig-player-split">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 364" role="img" aria-label="Three archetype blocks of 100 players each, labelled balanced, blitzer and diligent: in every block 70 fit players, 10 validation players and 20 test players. Below, a separate hold-out population of 20 players per archetype, drawn dashed. Legend: fit 210, validation 30, test 60, hold-out 60.">
<text x="96" y="34" text-anchor="middle" font-size="21" class="sub">balanced</text>
<path class="r-fit" d="M24,56h144 M24,72h144 M24,88h144 M24,104h144 M24,120h144 M24,136h144 M24,152h144"/>
<path class="r-val" d="M24,168h144"/>
<path class="r-test" d="M24,184h144 M24,200h144"/>
<path class="r-hold" d="M24,280h144 M24,296h144"/>
<text x="288" y="34" text-anchor="middle" font-size="21" class="sub">blitzer</text>
<path class="r-fit" d="M216,56h144 M216,72h144 M216,88h144 M216,104h144 M216,120h144 M216,136h144 M216,152h144"/>
<path class="r-val" d="M216,168h144"/>
<path class="r-test" d="M216,184h144 M216,200h144"/>
<path class="r-hold" d="M216,280h144 M216,296h144"/>
<text x="480" y="34" text-anchor="middle" font-size="21" class="sub">diligent</text>
<path class="r-fit" d="M408,56h144 M408,72h144 M408,88h144 M408,104h144 M408,120h144 M408,136h144 M408,152h144"/>
<path class="r-val" d="M408,168h144"/>
<path class="r-test" d="M408,184h144 M408,200h144"/>
<path class="r-hold" d="M408,280h144 M408,296h144"/>
<line x1="16" y1="228" x2="584" y2="228" class="grid"/>
<text x="16" y="260" font-size="21" class="sub">hold-out: new players, generated with their own seed</text>
<path class="r-fit" d="M24,344h0"/><text x="40" y="352" font-size="21">fit 210</text>
<path class="r-val" d="M146,344h0"/><text x="162" y="352" font-size="21">validation 30</text>
<path class="r-test" d="M318,344h0"/><text x="334" y="352" font-size="21">test 60</text>
<path class="r-hold" d="M442,344h0"/><text x="458" y="352" font-size="21">hold-out 60</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 2.</strong> The split of one dated study's 300 players, and its separate hold-out population. Each dot is one player, grouped by role. Generator: this page's source; inputs: <a href="fsrs-training-record.html#fitting-and-state-replay">client split</a> and the generation configs it names.</figcaption>
</figure>

[Figure 2](#fig-player-split) shows four roles. The 210 fit players produce one global set of weights. The 30 validation players choose the strength of optional personalization, which the dated studies skip. The 60 test players are only scored. A second population of 60 players, generated with its own seed (20261112 in the configs), is scored the same way. It checks that a result does not depend on one particular set of 300 players.

<figure id="fig-fit-flow">
<div class="bs-flow" role="img" aria-label="Generate synthetic histories, split by player, fit FSRS weights on fit players, then score test and hold-out players. Hidden truth enters fitting only in diagnostic arms, and only for fit players.">
<div class="bs-node bs-violet"><span class="bs-label">Generate</span><b>Synthetic histories</b><p>Catalog, player traits and hidden memory.</p></div>
<div class="bs-arrow"><span>split</span></div>
<div class="bs-node bs-orange"><span class="bs-label">Fit</span><b>21 weights</b><p>Eligible reviews of fit players only.</p></div>
<div class="bs-arrow"><span>score</span></div>
<div class="bs-node bs-teal"><span class="bs-label">Evaluate</span><b>Test and hold-out players</b><p>Probability and days metrics.</p></div>
</div>
<figcaption><strong>Figure 3.</strong> One fit, from generated histories to scores. Source: <a href="fsrs-training-record.html#fitting-and-state-replay">fitting</a> and the <a href="fsrs-training-record.html#accepted-comparison-and-retired-protocol">accepted comparison</a>.</figcaption>
</figure>

The simulator also writes each player's hidden memory: the true recall and pass chance behind every session. [Figure 3](#fig-fit-flow) keeps it out of ordinary fitting. Real players never reveal it, so only a diagnostic arm fits on it, and only on fit players. Hidden truth of test players is evaluation data.

</section>

<section class="card" id="state-replay">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · replaying one line</p>
<p class="slide-title">Every session moves the memory state; only tests a day or more apart add to the loss</p>
<div class="slide-main ft-fill">
<figure class="slide-figure">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 1000 330" role="img" aria-label="Six sessions of one player's line in order: two guided Learning sessions, a passed review one day later, a failed review three days later, a relearning session the same day and a passed relearning session one day later. Every session updates the memory state; only the third, fourth and sixth are scored.">
<line x1="130" y1="175" x2="975" y2="175" class="lane"/>
<text x="10" y="54" font-size="17" class="dim">session</text><text x="10" y="181" font-size="17" class="dim">state</text><text x="10" y="276" font-size="17" class="dim">loss</text>
<line x1="130" y1="92" x2="975" y2="92" class="ax"/>
<text x="175" y="42" text-anchor="middle" font-size="18" class="b">Learning</text><text x="175" y="66" text-anchor="middle" font-size="17" class="sub">guided</text>
<line x1="175" y1="84" x2="175" y2="100" class="tick"/><circle cx="175" cy="175" r="10" class="node"/><text x="175" y="212" text-anchor="middle" font-size="17" class="sub">set from grade</text>
<circle cx="175" cy="270" r="10" class="node-off"/><text x="175" y="306" text-anchor="middle" font-size="17" class="dim">first row</text>
<text x="325" y="42" text-anchor="middle" font-size="18" class="b">Learning</text><text x="325" y="66" text-anchor="middle" font-size="17" class="sub">guided</text>
<line x1="325" y1="84" x2="325" y2="100" class="tick"/><circle cx="325" cy="175" r="10" class="node"/><text x="325" y="212" text-anchor="middle" font-size="17" class="sub">short-term</text>
<circle cx="325" cy="270" r="10" class="node-off"/><text x="325" y="306" text-anchor="middle" font-size="17" class="dim">not a test</text>
<text x="475" y="42" text-anchor="middle" font-size="18" class="b">Review</text><text x="475" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="475" y1="84" x2="475" y2="100" class="tick"/><circle cx="475" cy="175" r="10" class="node"/><text x="475" y="212" text-anchor="middle" font-size="17" class="sub">recall update</text>
<line x1="475" y1="224" x2="475" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="475" cy="270" r="11" class="node-acc"/><text x="475" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="625" y="42" text-anchor="middle" font-size="18" class="b">Review</text><text x="625" y="66" text-anchor="middle" font-size="17" class="t-alert">failed</text>
<line x1="625" y1="84" x2="625" y2="100" class="tick"/><circle cx="625" cy="175" r="10" class="node"/><text x="625" y="212" text-anchor="middle" font-size="17" class="sub">forget update</text>
<line x1="625" y1="224" x2="625" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="625" cy="270" r="11" class="node-acc"/><text x="625" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="775" y="42" text-anchor="middle" font-size="18" class="b">Relearning</text><text x="775" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="775" y1="84" x2="775" y2="100" class="tick"/><circle cx="775" cy="175" r="10" class="node"/><text x="775" y="212" text-anchor="middle" font-size="17" class="sub">short-term</text>
<circle cx="775" cy="270" r="10" class="node-off"/><text x="775" y="306" text-anchor="middle" font-size="17" class="dim">under 1 day</text>
<text x="925" y="42" text-anchor="middle" font-size="18" class="b">Relearning</text><text x="925" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="925" y1="84" x2="925" y2="100" class="tick"/><circle cx="925" cy="175" r="10" class="node"/><text x="925" y="212" text-anchor="middle" font-size="17" class="sub">recall update</text>
<line x1="925" y1="224" x2="925" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="925" cy="270" r="11" class="node-acc"/><text x="925" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="250" y="124" text-anchor="middle" font-size="17" class="mono dim">same day</text>
<text x="400" y="124" text-anchor="middle" font-size="17" class="mono dim">+1 d</text>
<text x="550" y="124" text-anchor="middle" font-size="17" class="mono dim">+3 d</text>
<text x="700" y="124" text-anchor="middle" font-size="17" class="mono dim">same day</text>
<text x="850" y="124" text-anchor="middle" font-size="17" class="mono dim">+1 d</text>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 340 500" role="img" aria-label="Six sessions of one player's line in order: two guided Learning sessions, a passed review one day later, a failed review three days later, a relearning session the same day and a passed relearning session one day later. Every session updates the memory state; only the third, fourth and sixth are scored.">
<text x="6" y="24" font-size="15" class="dim">SESSION</text><text x="146" y="24" font-size="15" class="dim">STATE</text><text x="252" y="24" font-size="15" class="dim">LOSS</text>
<line x1="6" y1="36" x2="336" y2="36" class="grid"/>
<text x="6" y="68" font-size="17" class="b">Learning</text><text x="6" y="90" font-size="15" class="sub">guided · first</text>
<circle cx="152" cy="63" r="6" class="node"/><text x="164" y="68" font-size="15" class="sub">from grade</text>
<text x="252" y="68" font-size="15" class="dim">first row</text>
<line x1="6" y1="112" x2="336" y2="112" class="grid"/>
<text x="6" y="144" font-size="17" class="b">Learning</text><text x="6" y="166" font-size="15" class="sub">guided · same day</text>
<circle cx="152" cy="139" r="6" class="node"/><text x="164" y="144" font-size="15" class="sub">short-term</text>
<text x="252" y="144" font-size="15" class="dim">not a test</text>
<line x1="6" y1="188" x2="336" y2="188" class="grid"/>
<text x="6" y="220" font-size="17" class="b">Review</text><text x="6" y="242" font-size="15" class="sub">passed · +1 d</text>
<circle cx="152" cy="215" r="6" class="node"/><text x="164" y="220" font-size="15" class="sub">recall</text>
<circle cx="260" cy="215" r="7" class="node-acc"/><text x="272" y="220" font-size="15" class="t-acc b">scored</text>
<line x1="6" y1="264" x2="336" y2="264" class="grid"/>
<text x="6" y="296" font-size="17" class="b">Review</text><text x="6" y="318" font-size="15" class="t-alert">failed · +3 d</text>
<circle cx="152" cy="291" r="6" class="node"/><text x="164" y="296" font-size="15" class="sub">forget</text>
<circle cx="260" cy="291" r="7" class="node-acc"/><text x="272" y="296" font-size="15" class="t-acc b">scored</text>
<line x1="6" y1="340" x2="336" y2="340" class="grid"/>
<text x="6" y="372" font-size="17" class="b">Relearning</text><text x="6" y="394" font-size="15" class="sub">passed · same day</text>
<circle cx="152" cy="367" r="6" class="node"/><text x="164" y="372" font-size="15" class="sub">short-term</text>
<text x="252" y="372" font-size="15" class="dim">&lt; 1 day</text>
<line x1="6" y1="416" x2="336" y2="416" class="grid"/>
<text x="6" y="448" font-size="17" class="b">Relearning</text><text x="6" y="470" font-size="15" class="sub">passed · +1 d</text>
<circle cx="152" cy="443" r="6" class="node"/><text x="164" y="448" font-size="15" class="sub">recall</text>
<circle cx="260" cy="443" r="7" class="node-acc"/><text x="272" y="448" font-size="15" class="t-acc b">scored</text>
</svg></div>
<figcaption class="slide-legend"><span><b>●</b>scored: predict recall, then apply the grade</span><span>○ updates the state, adds no loss</span></figcaption>
</figure>
</div>
<p class="slide-scope">A constructed history of one line, not simulator output · elapsed time on the app clock · the long-term FSRS-6 model, without learning steps</p>
<!-- /slide -->

## Every session moves the memory state; only eligible tests add to the loss

<p class="bs-lead">Guided and same-day sessions still change the memory that later tests see, so the replay keeps them even though they add no loss.</p>

A *card* is one player's line, keyed by <code>(agent_name, opening_name)</code>. The trainer replays each card's sessions in file order and runs the same two steps at every row. First it predicts recall from the elapsed time; then it applies the row's grade to update stability and difficulty. The first row has no prediction: its grade sets the starting stability and difficulty.

<figure id="fig-state-replay">
<div class="scroll" role="region" aria-label="Replay of one line; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-wide">
<svg class="ft-svg" viewBox="0 0 1000 330" role="img" aria-label="Six sessions of one player's line in order: Learning guided, Learning guided the same day, Review passed one day later, Review failed three days later, Relearning passed the same day, Relearning passed one day later. Every session updates the memory state; only the third, fourth and sixth sessions are scored.">
<line x1="130" y1="175" x2="975" y2="175" class="lane"/>
<text x="10" y="54" font-size="17" class="dim">session</text><text x="10" y="181" font-size="17" class="dim">state</text><text x="10" y="276" font-size="17" class="dim">loss</text>
<line x1="130" y1="92" x2="975" y2="92" class="ax"/>
<text x="175" y="42" text-anchor="middle" font-size="18" class="b">Learning</text><text x="175" y="66" text-anchor="middle" font-size="17" class="sub">guided</text>
<line x1="175" y1="84" x2="175" y2="100" class="tick"/><circle cx="175" cy="175" r="10" class="node"/><text x="175" y="212" text-anchor="middle" font-size="17" class="sub">set from grade</text>
<circle cx="175" cy="270" r="10" class="node-off"/><text x="175" y="306" text-anchor="middle" font-size="17" class="dim">first row</text>
<text x="325" y="42" text-anchor="middle" font-size="18" class="b">Learning</text><text x="325" y="66" text-anchor="middle" font-size="17" class="sub">guided</text>
<line x1="325" y1="84" x2="325" y2="100" class="tick"/><circle cx="325" cy="175" r="10" class="node"/><text x="325" y="212" text-anchor="middle" font-size="17" class="sub">short-term</text>
<circle cx="325" cy="270" r="10" class="node-off"/><text x="325" y="306" text-anchor="middle" font-size="17" class="dim">not a test</text>
<text x="475" y="42" text-anchor="middle" font-size="18" class="b">Review</text><text x="475" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="475" y1="84" x2="475" y2="100" class="tick"/><circle cx="475" cy="175" r="10" class="node"/><text x="475" y="212" text-anchor="middle" font-size="17" class="sub">recall update</text>
<line x1="475" y1="224" x2="475" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="475" cy="270" r="11" class="node-acc"/><text x="475" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="625" y="42" text-anchor="middle" font-size="18" class="b">Review</text><text x="625" y="66" text-anchor="middle" font-size="17" class="t-alert">failed</text>
<line x1="625" y1="84" x2="625" y2="100" class="tick"/><circle cx="625" cy="175" r="10" class="node"/><text x="625" y="212" text-anchor="middle" font-size="17" class="sub">forget update</text>
<line x1="625" y1="224" x2="625" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="625" cy="270" r="11" class="node-acc"/><text x="625" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="775" y="42" text-anchor="middle" font-size="18" class="b">Relearning</text><text x="775" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="775" y1="84" x2="775" y2="100" class="tick"/><circle cx="775" cy="175" r="10" class="node"/><text x="775" y="212" text-anchor="middle" font-size="17" class="sub">short-term</text>
<circle cx="775" cy="270" r="10" class="node-off"/><text x="775" y="306" text-anchor="middle" font-size="17" class="dim">under 1 day</text>
<text x="925" y="42" text-anchor="middle" font-size="18" class="b">Relearning</text><text x="925" y="66" text-anchor="middle" font-size="17" class="sub">passed</text>
<line x1="925" y1="84" x2="925" y2="100" class="tick"/><circle cx="925" cy="175" r="10" class="node"/><text x="925" y="212" text-anchor="middle" font-size="17" class="sub">recall update</text>
<line x1="925" y1="224" x2="925" y2="256" class="arr" stroke-dasharray="4 4"/><circle cx="925" cy="270" r="11" class="node-acc"/><text x="925" y="306" text-anchor="middle" font-size="17" class="t-acc b">scored</text>
<text x="250" y="124" text-anchor="middle" font-size="17" class="mono dim">same day</text>
<text x="400" y="124" text-anchor="middle" font-size="17" class="mono dim">+1 d</text>
<text x="550" y="124" text-anchor="middle" font-size="17" class="mono dim">+3 d</text>
<text x="700" y="124" text-anchor="middle" font-size="17" class="mono dim">same day</text>
<text x="850" y="124" text-anchor="middle" font-size="17" class="mono dim">+1 d</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 4.</strong> One constructed line replayed session by session. The state lane changes at every session; the loss lane counts only the three eligible tests. Generator: this page's source; input: <a href="fsrs-training-record.html#fitting-and-state-replay">fitting and state replay</a>.</figcaption>
</figure>

[Figure 4](#fig-state-replay) marks why three sessions add no loss. A row counts toward the loss only when it is a review or relearning test, at least one elapsed day after the previous session, and not the card's first row. Learning sessions are guided: the arrow shows the move, so they test nothing. A session less than a day after the previous one gets the short-term stability update instead of the recall or forget update.

Dropping the guided rows from the data would change the model being fitted. The second Learning session in Figure 4 changes the stability from which the first test is predicted; without it, the replay would predict that test from a different memory. The replay uses the long-term FSRS-6 model, as the FSRS optimizers do; it does not replay the runtime scheduler's learning steps. A pass means `grade > 1`, which under the [grading rule](session-grading.html) means at most L(M) mistakes in a line of M moves.

The loader keeps the file's row order and does not sort or check it. Generated data are chronological per card. A future human export needs a stable line identity and the same ordering guarantee; the [review dataset](review-dataset.html) owns that schema.

</section>

<section class="card" id="loss">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · the loss and the optimizer</p>
<p class="slide-title">The fit lowers the average log-loss, and a confident wrong prediction costs the most</p>
<div class="slide-main">
<div class="ft-split">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 600 404" role="img" aria-label="Cost of one review against the predicted pass chance p. The passed curve, minus log p, falls to zero at p equals 1. The failed curve, minus log of 1 minus p, rises steeply toward p equals 1. At p equals 0.9 a pass costs 0.105 nats and a fail costs 2.303 nats.">
<line x1="80" y1="330" x2="570" y2="330" class="grid"/><text x="66" y="338" text-anchor="end" font-size="21" class="dim">0</text>
<line x1="80" y1="265" x2="570" y2="265" class="grid"/><text x="66" y="273" text-anchor="end" font-size="21" class="dim">1</text>
<line x1="80" y1="200" x2="570" y2="200" class="grid"/><text x="66" y="208" text-anchor="end" font-size="21" class="dim">2</text>
<line x1="80" y1="134" x2="570" y2="134" class="grid"/><text x="66" y="142" text-anchor="end" font-size="21" class="dim">3</text>
<line x1="80" y1="69" x2="570" y2="69" class="grid"/><text x="66" y="77" text-anchor="end" font-size="21" class="dim">4</text>
<line x1="80" y1="330" x2="570" y2="330" class="ax"/><line x1="80" y1="30" x2="80" y2="330" class="ax"/>
<text x="80" y="360" text-anchor="middle" font-size="21" class="dim">0</text>
<text x="325" y="360" text-anchor="middle" font-size="21" class="dim">0.5</text>
<text x="521" y="360" text-anchor="middle" font-size="21" class="dim">0.9</text>
<text x="570" y="360" text-anchor="middle" font-size="21" class="dim">1</text>
<text x="325" y="396" text-anchor="middle" font-size="21" class="sub">predicted pass chance p</text>
<text x="0" y="0" text-anchor="middle" font-size="21" class="sub" transform="translate(26 180) rotate(-90)">nats per review</text>
<path d="M90,75 L95,101 L109,147 L124,173 L139,192 L154,206 L168,218 L183,228 L198,237 L212,245 L227,251 L242,258 L256,263 L271,269 L286,273 L300,278 L315,282 L330,286 L345,290 L359,293 L374,297 L389,300 L403,303 L418,306 L433,309 L448,311 L462,314 L477,316 L492,319 L506,321 L521,323 L536,325 L550,327 L560,329 L565,329" class="c-pass"/><path d="M85,329 L95,328 L109,326 L124,324 L139,322 L154,319 L168,317 L183,315 L198,312 L212,309 L227,307 L242,304 L256,301 L271,298 L286,294 L300,291 L315,287 L330,283 L345,279 L359,275 L374,270 L389,265 L403,260 L418,254 L433,247 L448,240 L462,231 L477,222 L492,210 L506,197 L521,180 L536,157 L550,120 L560,75" class="c-fail"/>
<text x="102" y="58" font-size="21" class="t-acc b">if it passed: −ln p</text>
<text x="548" y="58" text-anchor="end" font-size="21" class="t-alert b">if it failed: −ln(1 − p)</text>
<line x1="521" y1="330" x2="521" y2="180" class="grid"/>
<circle cx="521" cy="323" r="8" class="node-acc"/><text x="507" y="309" text-anchor="end" font-size="21" class="t-acc b">0.105</text>
<circle cx="521" cy="180" r="8" fill="var(--alert)"/><text x="505" y="188" text-anchor="end" font-size="21" class="t-alert b">2.303</text>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 600 404" role="img" aria-label="Cost of one review against the predicted pass chance p. The passed curve, minus log p, falls to zero at p equals 1. The failed curve, minus log of 1 minus p, rises steeply toward p equals 1. At p equals 0.9 a pass costs 0.105 nats and a fail costs 2.303 nats.">
<line x1="80" y1="330" x2="570" y2="330" class="grid"/><text x="66" y="338" text-anchor="end" font-size="25" class="dim">0</text>
<line x1="80" y1="265" x2="570" y2="265" class="grid"/><text x="66" y="273" text-anchor="end" font-size="25" class="dim">1</text>
<line x1="80" y1="200" x2="570" y2="200" class="grid"/><text x="66" y="208" text-anchor="end" font-size="25" class="dim">2</text>
<line x1="80" y1="134" x2="570" y2="134" class="grid"/><text x="66" y="142" text-anchor="end" font-size="25" class="dim">3</text>
<line x1="80" y1="69" x2="570" y2="69" class="grid"/><text x="66" y="77" text-anchor="end" font-size="25" class="dim">4</text>
<line x1="80" y1="330" x2="570" y2="330" class="ax"/><line x1="80" y1="30" x2="80" y2="330" class="ax"/>
<text x="80" y="360" text-anchor="middle" font-size="25" class="dim">0</text>
<text x="325" y="360" text-anchor="middle" font-size="25" class="dim">0.5</text>
<text x="521" y="360" text-anchor="middle" font-size="25" class="dim">0.9</text>
<text x="570" y="360" text-anchor="middle" font-size="25" class="dim">1</text>
<text x="325" y="396" text-anchor="middle" font-size="25" class="sub">predicted pass chance p</text>
<text x="0" y="0" text-anchor="middle" font-size="25" class="sub" transform="translate(26 180) rotate(-90)">nats per review</text>
<path d="M90,75 L95,101 L109,147 L124,173 L139,192 L154,206 L168,218 L183,228 L198,237 L212,245 L227,251 L242,258 L256,263 L271,269 L286,273 L300,278 L315,282 L330,286 L345,290 L359,293 L374,297 L389,300 L403,303 L418,306 L433,309 L448,311 L462,314 L477,316 L492,319 L506,321 L521,323 L536,325 L550,327 L560,329 L565,329" class="c-pass"/><path d="M85,329 L95,328 L109,326 L124,324 L139,322 L154,319 L168,317 L183,315 L198,312 L212,309 L227,307 L242,304 L256,301 L271,298 L286,294 L300,291 L315,287 L330,283 L345,279 L359,275 L374,270 L389,265 L403,260 L418,254 L433,247 L448,240 L462,231 L477,222 L492,210 L506,197 L521,180 L536,157 L550,120 L560,75" class="c-fail"/>
<text x="102" y="58" font-size="25" class="t-acc b">if it passed: −ln p</text>
<text x="548" y="100" text-anchor="end" font-size="25" class="t-alert b">if it failed: −ln(1 − p)</text>
<line x1="521" y1="330" x2="521" y2="180" class="grid"/>
<circle cx="521" cy="323" r="8" class="node-acc"/><text x="507" y="309" text-anchor="end" font-size="25" class="t-acc b">0.105</text>
<circle cx="521" cy="180" r="8" fill="var(--alert)"/><text x="505" y="188" text-anchor="end" font-size="25" class="t-alert b">2.303</text>
</svg></div>
<ol class="slide-points">
<li><b>Predicted 0.9, passed: 0.105 nats</b><p>A confident right prediction costs little.</p></li>
<li class="is-key"><b>Predicted 0.9, failed: 2.303 nats</b><p>The same confidence, wrong, costs 22 times as much.</p></li>
<li><b>L-BFGS-B inside the FSRS-6 bounds</b><p>Exact gradients; the saved result records whether the fit converged.</p></li>
</ol>
</div>
</div>
<p class="slide-scope">Curves are the formula, not measurements · line arm shown; per-move arms change what p is computed from</p>
<!-- /slide -->

## The fit lowers the average log-loss over eligible reviews

<p class="bs-lead">Training chooses the 21 weights that minimize the mean log-loss of the fit players' eligible reviews, searching only inside the bounds py-fsrs allows.</p>

For one review with predicted pass chance $p$ and outcome $y$ (1 for a pass, 0 for a fail), the log-loss is

$$\ell(p, y) = -\big[\,y \ln p + (1 - y)\ln(1 - p)\,\big].$$

<figure id="fig-log-loss">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 404" role="img" aria-label="Cost of one review against the predicted pass chance p. The passed curve, minus log p, falls to zero at p equals 1. The failed curve, minus log of 1 minus p, rises steeply toward p equals 1. At p equals 0.9 a pass costs 0.105 nats and a fail costs 2.303 nats.">
<line x1="80" y1="330" x2="570" y2="330" class="grid"/><text x="66" y="338" text-anchor="end" font-size="21" class="dim">0</text>
<line x1="80" y1="265" x2="570" y2="265" class="grid"/><text x="66" y="273" text-anchor="end" font-size="21" class="dim">1</text>
<line x1="80" y1="200" x2="570" y2="200" class="grid"/><text x="66" y="208" text-anchor="end" font-size="21" class="dim">2</text>
<line x1="80" y1="134" x2="570" y2="134" class="grid"/><text x="66" y="142" text-anchor="end" font-size="21" class="dim">3</text>
<line x1="80" y1="69" x2="570" y2="69" class="grid"/><text x="66" y="77" text-anchor="end" font-size="21" class="dim">4</text>
<line x1="80" y1="330" x2="570" y2="330" class="ax"/><line x1="80" y1="30" x2="80" y2="330" class="ax"/>
<text x="80" y="360" text-anchor="middle" font-size="21" class="dim">0</text>
<text x="325" y="360" text-anchor="middle" font-size="21" class="dim">0.5</text>
<text x="521" y="360" text-anchor="middle" font-size="21" class="dim">0.9</text>
<text x="570" y="360" text-anchor="middle" font-size="21" class="dim">1</text>
<text x="325" y="396" text-anchor="middle" font-size="21" class="sub">predicted pass chance p</text>
<text x="0" y="0" text-anchor="middle" font-size="21" class="sub" transform="translate(26 180) rotate(-90)">nats per review</text>
<path d="M90,75 L95,101 L109,147 L124,173 L139,192 L154,206 L168,218 L183,228 L198,237 L212,245 L227,251 L242,258 L256,263 L271,269 L286,273 L300,278 L315,282 L330,286 L345,290 L359,293 L374,297 L389,300 L403,303 L418,306 L433,309 L448,311 L462,314 L477,316 L492,319 L506,321 L521,323 L536,325 L550,327 L560,329 L565,329" class="c-pass"/><path d="M85,329 L95,328 L109,326 L124,324 L139,322 L154,319 L168,317 L183,315 L198,312 L212,309 L227,307 L242,304 L256,301 L271,298 L286,294 L300,291 L315,287 L330,283 L345,279 L359,275 L374,270 L389,265 L403,260 L418,254 L433,247 L448,240 L462,231 L477,222 L492,210 L506,197 L521,180 L536,157 L550,120 L560,75" class="c-fail"/>
<text x="102" y="58" font-size="21" class="t-acc b">if it passed: −ln p</text>
<text x="548" y="58" text-anchor="end" font-size="21" class="t-alert b">if it failed: −ln(1 − p)</text>
<line x1="521" y1="330" x2="521" y2="180" class="grid"/>
<circle cx="521" cy="323" r="8" class="node-acc"/><text x="507" y="309" text-anchor="end" font-size="21" class="t-acc b">0.105</text>
<circle cx="521" cy="180" r="8" fill="var(--alert)"/><text x="505" y="188" text-anchor="end" font-size="21" class="t-alert b">2.303</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 5.</strong> The cost of one review as a function of the predicted pass chance, drawn from the formula above. Generator: this page's source; input: <a href="fsrs-training-record.html#evaluation-metrics">metric definitions</a>.</figcaption>
</figure>

[Figure 5](#fig-log-loss) shows why log-loss rewards honest probabilities. At $p = 0.9$ a pass costs $-\ln 0.9 = 0.105$ nats and a fail costs $-\ln 0.1 = 2.303$ nats, 22 times as much. Probabilities are clipped to 1e-6 through 1 − 1e-6, so one review never costs more than about 13.8 nats. The fit averages this cost over the fit players' eligible reviews.

What $p$ is depends on the training arm. In the `line` arm, the default, $p$ is FSRS recall $R$ itself. The per-move arms read $R$ as the recall of one move and train on the line's pass chance or its accuracy; [From one move to a line](move-recall.html) explains them. A diagnostic arm trains on hidden recall of fit players and is unavailable for real players.

<div class="scroll" role="region" aria-label="Training arms; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:560px">

| CLI arm | R means | Fitted against |
|---|---|---|
| `line` (default) | the line | pass or fail (`grade > 1`) |
| `pass` | one move | pass or fail, through the pass chance of M moves |
| `accuracy` | one move | the review's accuracy, weighted by M |
| `true-recall` | one move | hidden per-move recall of fit players (diagnostic only) |

</div>
</div>

The optimizer is SciPy's L-BFGS-B. It starts at the default weights, stays inside the FSRS-6 bounds and takes exact gradients from a PyTorch replay, on a GPU when one is available. It stops when the loss changes by less than a relative 1e-12, when the projected gradient falls below 1e-7, or after 2,000 iterations. The output records the loss, iterations, convergence message, largest projected gradient and device. Saved weights therefore record one fit attempt; they prove neither convergence nor a global optimum. The studies of 13 and 14 November used an earlier trainer with finite-difference gradients and at most 300 iterations; the [training record](fsrs-training-record.html#fitting-and-state-replay) keeps both versions, and optional personalization.

</section>

<section class="card" id="metrics">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · reading the probability metrics</p>
<p class="slide-title">Log-loss is read between two references: a constant guess and the perfect predictor</p>
<div class="slide-main">
<div class="ft-split">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 600 354" role="img" aria-label="A log-loss scale. The perfect predictor scores 0.5735, the trained weights 0.6084, a constant guess 0.6661 and the default weights 0.8307. A bar from the defaults to the perfect predictor is 86 percent covered by the trained weights.">
<text x="20" y="34" font-size="21" class="sub">test log-loss, nats per review</text>
<text x="20" y="66" font-size="21" class="dim">← lower is better</text>
<line x1="40" y1="190" x2="575" y2="190" class="ax"/>
<line x1="44" y1="182" x2="44" y2="198" class="tick"/>
<line x1="131" y1="182" x2="131" y2="198" class="tick"/>
<line x1="217" y1="182" x2="217" y2="198" class="tick"/>
<line x1="304" y1="182" x2="304" y2="198" class="tick"/>
<line x1="391" y1="182" x2="391" y2="198" class="tick"/>
<line x1="477" y1="182" x2="477" y2="198" class="tick"/>
<line x1="564" y1="182" x2="564" y2="198" class="tick"/>
<circle cx="145" cy="190" r="9" class="node"/>
<text x="137" y="126" text-anchor="middle" font-size="21" class="b">trained</text><text x="137" y="154" text-anchor="middle" font-size="21" class="mono sub">0.6084</text>
<circle cx="245" cy="190" r="9" class="node-acc"/>
<text x="259" y="126" text-anchor="middle" font-size="21" class="b t-acc">constant</text><text x="259" y="154" text-anchor="middle" font-size="21" class="mono sub">0.6661</text>
<circle cx="531" cy="190" r="9" class="node"/>
<text x="531" y="126" text-anchor="middle" font-size="21" class="b">defaults</text><text x="531" y="154" text-anchor="middle" font-size="21" class="mono sub">0.8307</text>
<circle cx="85" cy="190" r="9" class="node-acc"/>
<text x="85" y="238" text-anchor="middle" font-size="21" class="b t-acc">perfect</text><text x="85" y="266" text-anchor="middle" font-size="21" class="mono sub">0.5735</text>
<line x1="85" y1="304" x2="531" y2="304" class="gap-all"/><line x1="145" y1="304" x2="531" y2="304" class="gap-done"/>
<text x="320" y="344" text-anchor="middle" font-size="21">training closes 86% of the gap</text>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 600 354" role="img" aria-label="A log-loss scale. The perfect predictor scores 0.5735, the trained weights 0.6084, a constant guess 0.6661 and the default weights 0.8307. A bar from the defaults to the perfect predictor is 86 percent covered by the trained weights.">
<text x="20" y="34" font-size="25" class="sub">test log-loss, nats per review</text>
<text x="20" y="66" font-size="25" class="dim">← lower is better</text>
<line x1="40" y1="190" x2="575" y2="190" class="ax"/>
<line x1="44" y1="182" x2="44" y2="198" class="tick"/>
<line x1="131" y1="182" x2="131" y2="198" class="tick"/>
<line x1="217" y1="182" x2="217" y2="198" class="tick"/>
<line x1="304" y1="182" x2="304" y2="198" class="tick"/>
<line x1="391" y1="182" x2="391" y2="198" class="tick"/>
<line x1="477" y1="182" x2="477" y2="198" class="tick"/>
<line x1="564" y1="182" x2="564" y2="198" class="tick"/>
<circle cx="145" cy="190" r="9" class="node"/>
<text x="137" y="126" text-anchor="middle" font-size="25" class="b">trained</text><text x="137" y="154" text-anchor="middle" font-size="25" class="mono sub">0.6084</text>
<circle cx="245" cy="190" r="9" class="node-acc"/>
<text x="259" y="126" text-anchor="middle" font-size="25" class="b t-acc">constant</text><text x="259" y="154" text-anchor="middle" font-size="25" class="mono sub">0.6661</text>
<circle cx="531" cy="190" r="9" class="node"/>
<text x="531" y="126" text-anchor="middle" font-size="25" class="b">defaults</text><text x="531" y="154" text-anchor="middle" font-size="25" class="mono sub">0.8307</text>
<circle cx="85" cy="190" r="9" class="node-acc"/>
<text x="85" y="238" text-anchor="middle" font-size="25" class="b t-acc">perfect</text><text x="85" y="266" text-anchor="middle" font-size="25" class="mono sub">0.5735</text>
<line x1="85" y1="304" x2="531" y2="304" class="gap-all"/><line x1="145" y1="304" x2="531" y2="304" class="gap-done"/>
<text x="320" y="344" text-anchor="middle" font-size="25">training closes 86% of the gap</text>
</svg></div>
<ol class="slide-points">
<li class="is-key"><b>Constant guess: 0.6661</b><p>Always predicts the fit players' pass rate. A useful model must beat it.</p></li>
<li class="is-key"><b>Perfect predictor: 0.5735</b><p>Predicts the hidden true pass chance. Only a simulator can supply it.</p></li>
<li class="is-alert"><b>Defaults: 0.8307</b><p>Worse than the constant: they predicted 67.7% passes where 38.4% passed.</p></li>
</ol>
</div>
</div>
<p class="slide-scope">One illustration: test players of the FSRS-memory study of 14 November 2026, synthetic players, exact clock · its own page holds the results</p>
<!-- /slide -->

## Each probability metric answers a different question

<p class="bs-lead">Log-loss, calibration error and error against hidden truth judge the same predictions, but each catches a different failure.</p>

All probability metrics score the test players' eligible reviews, the same rows that the loss uses. Lower is better for every metric below except AUC.

<div class="scroll" role="region" aria-label="Probability metrics; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| Metric | Question it answers | Unit |
|---|---|---|
| Log-loss | How much does each observed outcome surprise the model? | nats per review |
| Calibration RMSE | Among reviews given similar predictions, does the predicted chance match the observed pass rate? | percentage points |
| Error against hidden truth | How far is each prediction from the simulator's true pass chance? | percentage points |
| AUC | Does the model rank passed reviews above failed ones? | 0.5 is chance, 1 is perfect |

</div>
</div>

Log-loss has no meaning on its own, because its value depends on how often players pass. [Figure 6](#fig-log-loss-scale) reads it between two references, using the test players of the [FSRS-memory study](study-fsrs-memory.html) of 14 November 2026. A *constant guess*, the fit players' pass rate given to every review, scores 0.6661. The *perfect predictor* gives each review its hidden true pass chance and scores 0.5735; no model can expect to do better on these outcomes.

<figure id="fig-log-loss-scale">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 354" role="img" aria-label="A log-loss scale. The perfect predictor scores 0.5735, the trained weights 0.6084, a constant guess 0.6661 and the default weights 0.8307. A bar from the defaults to the perfect predictor is 86 percent covered by the trained weights.">
<text x="20" y="34" font-size="21" class="sub">test log-loss, nats per review</text>
<text x="20" y="66" font-size="21" class="dim">← lower is better</text>
<line x1="40" y1="190" x2="575" y2="190" class="ax"/>
<line x1="44" y1="182" x2="44" y2="198" class="tick"/>
<line x1="131" y1="182" x2="131" y2="198" class="tick"/>
<line x1="217" y1="182" x2="217" y2="198" class="tick"/>
<line x1="304" y1="182" x2="304" y2="198" class="tick"/>
<line x1="391" y1="182" x2="391" y2="198" class="tick"/>
<line x1="477" y1="182" x2="477" y2="198" class="tick"/>
<line x1="564" y1="182" x2="564" y2="198" class="tick"/>
<circle cx="145" cy="190" r="9" class="node"/>
<text x="137" y="126" text-anchor="middle" font-size="21" class="b">trained</text><text x="137" y="154" text-anchor="middle" font-size="21" class="mono sub">0.6084</text>
<circle cx="245" cy="190" r="9" class="node-acc"/>
<text x="259" y="126" text-anchor="middle" font-size="21" class="b t-acc">constant</text><text x="259" y="154" text-anchor="middle" font-size="21" class="mono sub">0.6661</text>
<circle cx="531" cy="190" r="9" class="node"/>
<text x="531" y="126" text-anchor="middle" font-size="21" class="b">defaults</text><text x="531" y="154" text-anchor="middle" font-size="21" class="mono sub">0.8307</text>
<circle cx="85" cy="190" r="9" class="node-acc"/>
<text x="85" y="238" text-anchor="middle" font-size="21" class="b t-acc">perfect</text><text x="85" y="266" text-anchor="middle" font-size="21" class="mono sub">0.5735</text>
<line x1="85" y1="304" x2="531" y2="304" class="gap-all"/><line x1="145" y1="304" x2="531" y2="304" class="gap-done"/>
<text x="320" y="344" text-anchor="middle" font-size="21">training closes 86% of the gap</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 6.</strong> Test log-loss of four predictors in one study: the shared trainer's pass/fail fit (A1c), a constant guess, the default weights and the perfect predictor. Source: <a href="fsrs-training-record.html#fsrs-memory-arms-a1-a1c-and-b1">FSRS-memory results</a> in the training record; synthetic players, exact clock.</figcaption>
</figure>

In that study the default weights predicted 67.7% passes where 38.4% passed, and scored 0.8307, worse than the constant. The fitted weights scored 0.6084 and closed 86% of the gap between the defaults and the perfect predictor.

*Calibration RMSE* groups the reviews into 20 equal-width bins of predicted chance. In each bin it compares the mean prediction with the observed pass rate, and it weights the bins by their review counts. A constant guess is perfectly calibrated and still useless, so calibration is read beside log-loss, never alone. *Error against hidden truth* is the root-mean-square gap between each prediction and the simulator's true pass chance. It is the most direct test of a memory model, and it exists only for synthetic players. Hidden truth is matched to reviews by row position in the exported files, not by a checked identity; the [metric definitions](fsrs-training-record.html#evaluation-metrics) list this and the other prerequisites.

</section>

<section class="card" id="days-error">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · the days metric</p>
<p class="slide-title">A median days error near zero can hide reviews scheduled weeks early on long intervals</p>
<div class="slide-main">
<div class="ft-split">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 600 372" role="img" aria-label="Median days error of one fit by true interval. All 26,763 sessions: minus 0.14 days. Under 7 days, 21,185 sessions: minus 0.10 days. 7 to 30 days, 2,975 sessions: minus 5.2 days. 30 days or more, 2,603 sessions: minus 47.0 days.">
<text x="20" y="32" font-size="21" class="dim">← earlier than the true time</text>
<text x="575" y="32" text-anchor="middle" font-size="21" class="dim">0 d</text>
<text x="20" y="96" font-size="21" class="b">all sessions</text><text x="20" y="124" font-size="21" class="dim">26,763 sessions</text>
<rect x="572.0" y="87" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="110" text-anchor="end" font-size="21" class="b t-acc">−0.14 d</text>
<text x="20" y="174" font-size="21" class="b">under 7 days</text><text x="20" y="202" font-size="21" class="dim">21,185</text>
<rect x="572.0" y="165" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="188" text-anchor="end" font-size="21" class="b">−0.10 d</text>
<text x="20" y="252" font-size="21" class="b">7–30 days</text><text x="20" y="280" font-size="21" class="dim">2,975</text>
<rect x="537.4" y="243" width="37.6" height="30" rx="3" class="bar"/>
<text x="527" y="266" text-anchor="end" font-size="21" class="b">−5.2 d</text>
<text x="20" y="330" font-size="21" class="b">30 days or more</text><text x="20" y="358" font-size="21" class="dim">2,603</text>
<rect x="235.0" y="321" width="340.0" height="30" rx="3" class="bar-acc"/>
<text x="247" y="344" text-anchor="start" font-size="21" class="b" style="fill:#0d1117">−47.0 d</text>
<line x1="575" y1="44" x2="575" y2="362" stroke="var(--sub)" stroke-width="2"/>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 600 372" role="img" aria-label="Median days error of one fit by true interval. All 26,763 sessions: minus 0.14 days. Under 7 days, 21,185 sessions: minus 0.10 days. 7 to 30 days, 2,975 sessions: minus 5.2 days. 30 days or more, 2,603 sessions: minus 47.0 days.">
<text x="20" y="32" font-size="25" class="dim">← earlier than the true time</text>
<text x="575" y="32" text-anchor="middle" font-size="25" class="dim">0 d</text>
<text x="20" y="96" font-size="25" class="b">all sessions</text><text x="20" y="124" font-size="25" class="dim">26,763 sessions</text>
<rect x="572.0" y="87" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="110" text-anchor="end" font-size="25" class="b t-acc">−0.14 d</text>
<text x="20" y="174" font-size="25" class="b">under 7 days</text><text x="20" y="202" font-size="25" class="dim">21,185</text>
<rect x="572.0" y="165" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="188" text-anchor="end" font-size="25" class="b">−0.10 d</text>
<text x="20" y="252" font-size="25" class="b">7–30 days</text><text x="20" y="280" font-size="25" class="dim">2,975</text>
<rect x="537.4" y="243" width="37.6" height="30" rx="3" class="bar"/>
<text x="527" y="266" text-anchor="end" font-size="25" class="b">−5.2 d</text>
<text x="20" y="330" font-size="25" class="b">30 days or more</text><text x="20" y="358" font-size="25" class="dim">2,603</text>
<rect x="235.0" y="321" width="340.0" height="30" rx="3" class="bar-acc"/>
<text x="247" y="344" text-anchor="start" font-size="25" class="b" style="fill:#0d1117">−47.0 d</text>
<line x1="575" y1="44" x2="575" y2="362" stroke="var(--sub)" stroke-width="2"/>
</svg></div>
<div class="ft-stack">
<div class="slide-stat is-plain"><b>−0.14 d</b><span>median error over all 26,763 test sessions</span></div>
<div class="slide-stat is-alert"><b>−47.0 d</b><span>median error on the 2,603 sessions whose true interval is 30 days or more</span></div>
<p class="ft-note">Most sessions have short true intervals, so the overall median follows them and hides the long ones.</p>
</div>
</div>
</div>
<p class="slide-scope">One illustration: the pass/fail fit (A2) of the multiplicative-memory study of 13 November 2026 · synthetic players · its 90% threshold is a clean session</p>
<!-- /slide -->

## The days metric asks when the model would schedule the next review

<p class="bs-lead">A model can predict recall well on average and still choose a poor time to revisit long-lived lines; the days metric measures that time directly.</p>

After each session the fitted model predicts how many days pass before the line's pass chance falls to 90%, the app's default desired retention. The simulator knows the true number from its hidden memory. The error is predicted minus true days: negative means the review would come early, positive means late.

<figure id="fig-days-metric">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 372" role="img" aria-label="Schematic. Two decaying pass-chance curves after one session: the hidden truth and the fitted model. Each crosses the dashed 0.9 line; the fitted curve crosses first, so the error, predicted minus true days, is negative: the review would come early.">
<line x1="70" y1="300" x2="590" y2="300" class="ax"/><line x1="70" y1="20" x2="70" y2="300" class="ax"/>
<line x1="70" y1="138" x2="590" y2="138" class="grid"/><text x="60" y="145" text-anchor="end" font-size="21" class="dim">0.9</text><text x="60" y="37" text-anchor="end" font-size="21" class="dim">1</text>
<path d="M70,30 L78,33 L87,36 L96,39 L104,42 L112,45 L121,49 L130,52 L138,54 L146,57 L155,60 L164,63 L172,66 L180,69 L189,72 L198,75 L206,77 L214,80 L223,83 L232,86 L240,88 L248,91 L257,94 L266,96 L274,99 L282,101 L291,104 L300,107 L308,109 L316,112 L325,114 L334,117 L342,119 L350,121 L359,124 L368,126 L376,129 L384,131 L393,133 L402,136 L410,138 L418,140 L427,143 L436,145 L444,147 L452,149 L461,152 L470,154 L478,156 L486,158 L495,160 L504,162 L512,165 L520,167 L529,169 L538,171 L546,173 L554,175 L563,177 L572,179 L580,181" class="curve-true"/><path d="M70,30 L78,35 L87,40 L96,45 L104,51 L112,55 L121,60 L130,65 L138,70 L146,75 L155,79 L164,84 L172,88 L180,93 L189,97 L198,101 L206,106 L214,110 L223,114 L232,118 L240,122 L248,126 L257,130 L266,134 L274,138 L282,142 L291,146 L300,149 L308,153 L316,157 L325,160 L334,164 L342,167 L350,171 L359,174 L368,178 L376,181 L384,184 L393,188 L402,191 L410,194 L418,197 L427,201 L436,204 L444,207 L452,210 L461,213 L470,216 L478,219 L486,222 L495,225 L504,228 L512,231 L520,233 L529,236 L538,239 L546,242 L554,245 L563,247 L572,250 L580,253" class="curve-pred"/>
<line x1="274" y1="62" x2="274" y2="300" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 3"/><circle cx="274" cy="138" r="7" class="node-acc"/><text x="274" y="326" text-anchor="middle" font-size="21" class="t-acc b">fitted</text>
<line x1="410" y1="62" x2="410" y2="300" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 3"/><circle cx="410" cy="138" r="7" class="node"/><text x="410" y="326" text-anchor="middle" font-size="21" class="sub b">true</text>
<line x1="406" y1="62" x2="284" y2="62" class="err"/><path d="M274,62 l14,-8 l0,16 z" fill="var(--alert)"/>
<text x="342" y="46" text-anchor="middle" font-size="21" class="t-alert b">error &lt; 0: early</text>
<text x="330" y="362" text-anchor="middle" font-size="21" class="sub">days since the session</text>
<text x="585" y="128" text-anchor="end" font-size="21" class="sub">hidden truth</text><text x="585" y="286" text-anchor="end" font-size="21" class="t-acc">fitted model</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 7.</strong> How one session's days error is built: where each curve crosses 90%, and the difference. Schematic curves of the FSRS-6 form, not data. Generator: this page's source; input: <a href="fsrs-training-record.html#days-metric">days metric</a>.</figcaption>
</figure>

[Figure 7](#fig-days-metric) shows the construction. The true crossing uses the player's hidden stability after the session, the line's move count M and the player's decay. Since 16 November the threshold is the chance of passing the line, at most L(M) mistakes. The studies of 13 and 14 November used the chance of a clean session, with no mistake, so their days results are not comparable with later ones. A line-level model predicts its fitted stability; a per-move model predicts the day its pass chance falls to 90%. Days metrics use every valid session, guided ones included.

The report gives medians, because a probe found true intervals of up to 1,867 days that dominated means. It also splits the medians by true interval: under 7 days, 7 to 30 days, and 30 days or more. [Figure 8](#fig-days-bands) shows why that split matters, using the pass/fail fit A2 of the [multiplicative-memory study](study-multiplicative-memory.html) of 13 November 2026.

<figure id="fig-days-bands">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 372" role="img" aria-label="Median days error of one fit by true interval. All 26,763 sessions: minus 0.14 days. Under 7 days, 21,185 sessions: minus 0.10 days. 7 to 30 days, 2,975 sessions: minus 5.2 days. 30 days or more, 2,603 sessions: minus 47.0 days.">
<text x="20" y="32" font-size="21" class="dim">← earlier than the true time</text>
<text x="575" y="32" text-anchor="middle" font-size="21" class="dim">0 d</text>
<text x="20" y="96" font-size="21" class="b">all sessions</text><text x="20" y="124" font-size="21" class="dim">26,763 sessions</text>
<rect x="572.0" y="87" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="110" text-anchor="end" font-size="21" class="b t-acc">−0.14 d</text>
<text x="20" y="174" font-size="21" class="b">under 7 days</text><text x="20" y="202" font-size="21" class="dim">21,185</text>
<rect x="572.0" y="165" width="3.0" height="30" rx="3" class="bar"/>
<text x="562" y="188" text-anchor="end" font-size="21" class="b">−0.10 d</text>
<text x="20" y="252" font-size="21" class="b">7–30 days</text><text x="20" y="280" font-size="21" class="dim">2,975</text>
<rect x="537.4" y="243" width="37.6" height="30" rx="3" class="bar"/>
<text x="527" y="266" text-anchor="end" font-size="21" class="b">−5.2 d</text>
<text x="20" y="330" font-size="21" class="b">30 days or more</text><text x="20" y="358" font-size="21" class="dim">2,603</text>
<rect x="235.0" y="321" width="340.0" height="30" rx="3" class="bar-acc"/>
<text x="247" y="344" text-anchor="start" font-size="21" class="b" style="fill:#0d1117">−47.0 d</text>
<line x1="575" y1="44" x2="575" y2="362" stroke="var(--sub)" stroke-width="2"/>
</svg>
</div>
</div>
<figcaption><strong>Figure 8.</strong> Median days error of the A2 fit on 26,763 test sessions, overall and by true interval, with each band's session count. Source: <a href="fsrs-training-record.html#multiplicative-memory-arms-a2-and-b2">multiplicative-memory results</a> in the training record; synthetic players.</figcaption>
</figure>

Over all sessions the median error is −0.14 days. Of the 26,763 sessions, 21,185 have true intervals under 7 days, so the overall median follows them. The 2,603 sessions with true intervals of 30 days or more have a median error of −47.0 days: the model would review those lines weeks early. 82% of A2's predicted intervals were early.

A days error is a curve crossing, not a count of reviews saved, and not a promise of when a person forgets. Predictions beyond the simulated horizon are extrapolations. Review burden and forgetting under matched workloads remain [open product work](docs.open.product-backlog.md.html#3-practical-scheduling-benefit).

</section>

<section class="card" id="clocks">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · counting elapsed time</p>
<p class="slide-title">Training and scheduling must count elapsed days the same way</p>
<div class="slide-main">
<div class="ft-split">
<div class="ft-wide-only"><svg class="ft-svg" viewBox="0 0 600 344" role="img" aria-label="Two sessions at simulation day 3.7 and day 5.2. Exact elapsed time: 1.5 days. The app clock, whole days elapsed: 1 day. Calendar dates: from day 3 to day 5, 2 days.">
<text x="60" y="30" text-anchor="middle" font-size="21" class="dim">day 3</text><line x1="60" y1="42" x2="60" y2="334" class="midnight"/>
<text x="220" y="30" text-anchor="middle" font-size="21" class="dim">day 4</text><line x1="220" y1="42" x2="220" y2="334" class="midnight"/>
<text x="380" y="30" text-anchor="middle" font-size="21" class="dim">day 5</text><line x1="380" y1="42" x2="380" y2="334" class="midnight"/>
<text x="540" y="30" text-anchor="middle" font-size="21" class="dim">day 6</text><line x1="540" y1="42" x2="540" y2="334" class="midnight"/>
<circle cx="172" cy="68" r="9" class="node-acc"/><text x="172" y="104" text-anchor="middle" font-size="21" class="mono sub">3.7</text>
<circle cx="412" cy="68" r="9" class="node-acc"/><text x="412" y="104" text-anchor="middle" font-size="21" class="mono sub">5.2</text>
<text x="20" y="144" font-size="21" class="sub">exact elapsed time</text>
<rect x="172" y="154" width="240" height="24" rx="4" class="span-exact"/><text x="422" y="174" font-size="21" class="b">1.5 d</text>
<text x="20" y="222" font-size="21" class="sub">app: whole days</text>
<rect x="172" y="232" width="160" height="24" rx="4" class="span-app"/><text x="342" y="252" font-size="21" class="b">1 d</text>
<text x="20" y="300" font-size="21" class="sub">calendar dates (A1)</text>
<rect x="60" y="310" width="320" height="24" rx="4" class="span-cal"/><text x="390" y="330" font-size="21" class="b">2 d</text>
</svg></div>
<div class="ft-narrow-only"><svg class="ft-svg" viewBox="0 0 600 344" role="img" aria-label="Two sessions at simulation day 3.7 and day 5.2. Exact elapsed time: 1.5 days. The app clock, whole days elapsed: 1 day. Calendar dates: from day 3 to day 5, 2 days.">
<text x="60" y="30" text-anchor="middle" font-size="25" class="dim">day 3</text><line x1="60" y1="42" x2="60" y2="334" class="midnight"/>
<text x="220" y="30" text-anchor="middle" font-size="25" class="dim">day 4</text><line x1="220" y1="42" x2="220" y2="334" class="midnight"/>
<text x="380" y="30" text-anchor="middle" font-size="25" class="dim">day 5</text><line x1="380" y1="42" x2="380" y2="334" class="midnight"/>
<text x="540" y="30" text-anchor="middle" font-size="25" class="dim">day 6</text><line x1="540" y1="42" x2="540" y2="334" class="midnight"/>
<circle cx="172" cy="68" r="9" class="node-acc"/><text x="172" y="104" text-anchor="middle" font-size="25" class="mono sub">3.7</text>
<circle cx="412" cy="68" r="9" class="node-acc"/><text x="412" y="104" text-anchor="middle" font-size="25" class="mono sub">5.2</text>
<text x="20" y="144" font-size="25" class="sub">exact elapsed time</text>
<rect x="172" y="154" width="240" height="24" rx="4" class="span-exact"/><text x="422" y="174" font-size="25" class="b">1.5 d</text>
<text x="20" y="222" font-size="25" class="sub">app: whole days</text>
<rect x="172" y="232" width="160" height="24" rx="4" class="span-app"/><text x="342" y="252" font-size="25" class="b">1 d</text>
<text x="20" y="300" font-size="25" class="sub">calendar dates (A1)</text>
<rect x="60" y="310" width="320" height="24" rx="4" class="span-cal"/><text x="390" y="330" font-size="25" class="b">2 d</text>
</svg></div>
<div class="ft-stack">
<div class="slide-stat is-alert"><b>0.7135</b><span>test log-loss of weights trained on calendar days, replayed on the exact clock</span></div>
<div class="slide-stat is-plain"><b>0.6127</b><span>the same weights, replayed on the calendar-day clock they were trained on</span></div>
<p class="ft-note"><b>Since 16 November</b> the trainer uses the app clock by default, the whole days the scheduler counts.</p>
</div>
</div>
</div>
<p class="slide-scope">Illustration: py-fsrs-trained arm A1 of the FSRS-memory study of 14 November 2026, test players, synthetic · two clock replays of one set of weights</p>
<!-- /slide -->

## Training and scheduling must count elapsed days the same way

<p class="bs-lead">The same two sessions can be 1, 1.5 or 2 days apart depending on the clock, and weights fitted on one clock are wrong on another.</p>

The simulator exports elapsed time as fractional days. Three ways of turning it into the elapsed time that FSRS uses appear in Tempo's training code.

<figure id="fig-clocks">
<div class="scroll" role="region" aria-label="Figure; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div class="ft-fig">
<svg class="ft-svg" viewBox="0 0 600 344" role="img" aria-label="Two sessions at simulation day 3.7 and day 5.2. Exact elapsed time: 1.5 days. The app clock, whole days elapsed: 1 day. Calendar dates: from day 3 to day 5, 2 days.">
<text x="60" y="30" text-anchor="middle" font-size="21" class="dim">day 3</text><line x1="60" y1="42" x2="60" y2="334" class="midnight"/>
<text x="220" y="30" text-anchor="middle" font-size="21" class="dim">day 4</text><line x1="220" y1="42" x2="220" y2="334" class="midnight"/>
<text x="380" y="30" text-anchor="middle" font-size="21" class="dim">day 5</text><line x1="380" y1="42" x2="380" y2="334" class="midnight"/>
<text x="540" y="30" text-anchor="middle" font-size="21" class="dim">day 6</text><line x1="540" y1="42" x2="540" y2="334" class="midnight"/>
<circle cx="172" cy="68" r="9" class="node-acc"/><text x="172" y="104" text-anchor="middle" font-size="21" class="mono sub">3.7</text>
<circle cx="412" cy="68" r="9" class="node-acc"/><text x="412" y="104" text-anchor="middle" font-size="21" class="mono sub">5.2</text>
<text x="20" y="144" font-size="21" class="sub">exact elapsed time</text>
<rect x="172" y="154" width="240" height="24" rx="4" class="span-exact"/><text x="422" y="174" font-size="21" class="b">1.5 d</text>
<text x="20" y="222" font-size="21" class="sub">app: whole days</text>
<rect x="172" y="232" width="160" height="24" rx="4" class="span-app"/><text x="342" y="252" font-size="21" class="b">1 d</text>
<text x="20" y="300" font-size="21" class="sub">calendar dates (A1)</text>
<rect x="60" y="310" width="320" height="24" rx="4" class="span-cal"/><text x="390" y="330" font-size="21" class="b">2 d</text>
</svg>
</div>
</div>
<figcaption><strong>Figure 9.</strong> One pair of constructed sessions measured on three clocks. Dashed lines are midnights. Generator: this page's source; input: <a href="fsrs-training-record.html#fitting-and-state-replay">clock options</a> and the <a href="fsrs-training-record.html#clock-presentation-and-uncertainty-limits">calendar replay</a>.</figcaption>
</figure>

[Figure 9](#fig-clocks) places two sessions at simulation days 3.7 and 5.2.

- **Exact** elapsed time keeps the fraction: 1.5 days. The studies of 13 and 14 November replayed this clock.
- **App** time counts whole days elapsed, the floor of the exact value: 1 day. The py-fsrs scheduler in the app counts the same way, so since 16 November the trainer uses this clock by default.
- **Calendar** time counts the dates crossed: day 3 to day 5 is 2 days. The A1 arm of the FSRS-memory study of 14 November 2026 trained the py-fsrs optimizer on reviews stamped at midnight of each simulation day, so it learned on this clock.

The clocks can also disagree about which update a session gets. Sessions at days 3.7 and 4.3 are 0.6 days apart, and 0 days on the app clock, so both use the short-term update. On the calendar clock they are 1 day apart and get the full recall update.

The A1 weights scored a test log-loss of 0.7135 when replayed on the exact clock, and 0.6127 on the calendar clock they were trained on. On that calendar clock, the shared trainer's A1c scored 0.6117, and the study found no difference between the two trainers. The apparent advantage on the exact clock came from the clock, not the trainer. Both replays scored the same set of reviews; the [driver audit](fsrs-training-record.html#clock-presentation-and-uncertainty-limits) explains this.

</section>

<section class="card" id="reproduction-and-limits">

<!-- slide -->
<p class="slide-eyebrow">Fitting FSRS weights · reproducing a dated study</p>
<p class="slide-title">A dated study reruns from its own code, catalog and clock, not from today's package</p>
<div class="slide-main ft-fill">
<div class="ft-matrix" role="table" aria-label="Three dated studies and the current package compared by code state, catalog, clock, optimizer and days threshold">
<div role="row" class="ft-head"><span role="columnheader"></span><span role="columnheader">13 Nov<b>Multiplicative memory</b></span><span role="columnheader">14 Nov<b>FSRS memory</b></span><span role="columnheader">16 Nov<b>Move recall</b></span><span role="columnheader" class="is-now">Today<b>Current package</b></span></div>
<div role="row"><span role="rowheader">Code state</span><span role="cell" class="is-diff"><span class="ft-k">13 Nov: </span><code>09f8a22</code> + diff</span><span role="cell" class="is-diff"><span class="ft-k">14 Nov: </span>landing commit <code>ea3d01d</code></span><span role="cell"><span class="ft-k">16 Nov: </span><code>b854419</code> + diff, since landed</span><span role="cell" class="is-now"><span class="ft-k">Today: </span><code>ml/tempo_ml</code></span></div>
<div role="row"><span role="rowheader">Catalog</span><span role="cell" class="is-diff"><span class="ft-k">13 Nov: </span>91 families</span><span role="cell"><span class="ft-k">14 Nov: </span>82 families</span><span role="cell"><span class="ft-k">16 Nov: </span>82 families</span><span role="cell" class="is-now"><span class="ft-k">Today: </span>82 families</span></div>
<div role="row"><span role="rowheader">Clock</span><span role="cell" class="is-diff"><span class="ft-k">13 Nov: </span>exact</span><span role="cell" class="is-diff"><span class="ft-k">14 Nov: </span>exact; A1 on calendar days</span><span role="cell"><span class="ft-k">16 Nov: </span>app</span><span role="cell" class="is-now"><span class="ft-k">Today: </span>app</span></div>
<div role="row"><span role="rowheader">Optimizer</span><span role="cell" class="is-diff"><span class="ft-k">13 Nov: </span>finite differences, ≤ 300 iterations</span><span role="cell" class="is-diff"><span class="ft-k">14 Nov: </span>finite differences, ≤ 300 iterations</span><span role="cell"><span class="ft-k">16 Nov: </span>exact gradients, ≤ 2,000</span><span role="cell" class="is-now"><span class="ft-k">Today: </span>exact gradients, ≤ 2,000</span></div>
<div role="row"><span role="rowheader">Days threshold</span><span role="cell" class="is-diff"><span class="ft-k">13 Nov: </span>clean session</span><span role="cell" class="is-diff"><span class="ft-k">14 Nov: </span>clean session</span><span role="cell"><span class="ft-k">16 Nov: </span>pass</span><span role="cell" class="is-now"><span class="ft-k">Today: </span>pass</span></div>
</div>
</div>
<p class="slide-scope">Orange: differs from the current package · datasets are not in Git; each study's manifest rebuilds them byte for byte · results stay on the study pages</p>
<!-- /slide -->

## Reproduce a dated study from its recorded inputs

<p class="bs-lead">Today's package and catalog generate new data; repeating a dated study also needs that study's code state, catalog, clock and settings.</p>

Each dated study keeps its producing code, input identities, settings, environment and results in its experiment folder. Generated datasets are not in Git. Each folder's `dataset_MANIFEST.txt` records their hashes and how to rebuild them byte for byte. The studies differ from the current package in ways that change their numbers:

<div class="scroll" role="region" aria-label="What each dated study ran with; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:720px">

| | 13 Nov · multiplicative memory | 14 Nov · FSRS memory | 16 Nov · move recall | Current package |
|---|---|---|---|---|
| Code state | `09f8a22` plus `code.diff` | landing commit `ea3d01d` | `b854419` plus `code.diff`, since landed | `ml/tempo_ml` |
| Catalog | 91 families | 82 families | 82 families | 82 families |
| Clock | exact | exact; A1 on calendar days | app | app |
| Optimizer | finite differences, ≤ 300 iterations | finite differences, ≤ 300 iterations | exact gradients, ≤ 2,000 | exact gradients, ≤ 2,000 |
| Days threshold | clean session | clean session | pass | pass |

</div>
</div>

The two earlier studies cannot be rerun with today's command line, which replaced `--target` by `--arm`. Their numbers also cannot be compared directly with each other: the catalog was regrouped from 91 to 82 families between them, as well as the hidden memory changing. Start from each study's own instructions:

- [ML setup](docs.development.ml.md.html) installs and runs the current package.
- [Multiplicative memory, reproduce](ml.experiments.2026-11-13-fsrs-synthetic-v2.summary.md.html#reproduce), [FSRS memory, reproduction](ml.experiments.2026-11-14-fsrs-memory.summary.md.html#reproduction) and [move recall, source and environment](ml.experiments.2026-11-16-move-recall.summary.md.html#source-and-environment) give each study's commands and inputs.
- The [training record](fsrs-training-record.html#artifacts-and-reproduction) lists what the trainer writes: `fsrs6_general_parameters.json` with the fitted and default weights, and `metrics.json` with the split, every metric and the optimizer outcome.

### Where the results are

The studies that use this method report their results on their own pages.

<div class="ft-studies">
<div class="ft-study" id="multiplicative-results"><span class="ft-date">13 November 2026</span><b>Multiplicative memory</b><p>Do weights fitted on pass/fail beat the defaults when hidden memory is not FSRS, and does fitting on hidden truth add much?</p><a href="study-multiplicative-memory.html">Read the study</a></div>
<div class="ft-study" id="fsrs-memory-results"><span class="ft-date">14 November 2026</span><b>FSRS memory</b><p>How close does a pass/fail fit get to a perfect predictor when hidden memory follows FSRS-6, and does the trainer matter?</p><a href="study-fsrs-memory.html">Read the study</a></div>
<div class="ft-study" id="move-recall-results"><span class="ft-date">16 November 2026</span><b>Move recall</b><p>Does reading FSRS recall as one move's recall predict better than reading it as the whole line's?</p><a href="study-move-recall.html">Read the study</a></div>
</div>

All of these results come from synthetic players. No human calibration, and no measured improvement in human retention, is established. The [current limits](fsrs-training-record.html#limits) and [open choices](fsrs-training-record.html#open-research-and-implementation-choices) in the training record say what remains to decide.

</section>
