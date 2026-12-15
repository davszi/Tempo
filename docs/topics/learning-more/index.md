+++
title = "When you can start more"
slug = "learning-more"
description = "When to learn a new batch or start a new opening: three suggestions on how much you study at once, the one warning each shows, and Learning's starting values. Nothing is blocked. Accepted design, not built yet."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
+++

# When you can start more

<section class="card" id="you-decide">

## You decide when to learn more; the app suggests, warns once, and never blocks

<p class="bs-lead">The app never asks you to start something new and never locks anything. When you ask for a new batch or a new opening, it checks three suggestions; if you are past one, it shows one warning with two choices.</p>

**The app does not work this way yet.** This page explains an accepted design that is not built; its status is in the [starting-more record, section 1](../topics/learning-more/learning-more.md#1-status).

<dl class="lx-terms">
<div><dt>Batch</dt><dd>A few lines of one opening that you study together. <a href="learning-redesign.html">Batching</a> explains how the app suggests them.</dd></div>
<div><dt>In study</dt><dd>A batch is in study from its first study session until its last one is done; then its lines go to Repeating.</dd></div>
<div><dt>Review</dt><dd>One test of one learned line in Repeating, without help, on the day it is due.</dd></div>
<div><dt>Overdue</dt><dd>A review whose due date has passed and that you have not done yet.</dd></div>
</dl>

<figure id="fig-check">
<div class="bs-flow">
<div class="bs-node"><span class="bs-label">You ask</span><b>Learn a new batch, or start an opening</b><small>Nothing is prepared before you tap; the Repertoire screen suggests nothing new.</small></div>
<div class="bs-arrow"><span>checks</span></div>
<div class="bs-node"><span class="bs-label">Three suggestions</span><b>One batch per opening, up to three openings, overdue reviews first</b><small>Each is checked for the opening you asked about.</small></div>
<div class="bs-arrow"><span>if passed</span></div>
<div class="bs-node"><span class="bs-label">One warning</span><b>What it costs, and two buttons</b><small>Follow the suggestion, or go ahead anyway. Either way, you decide.</small></div>
</div>
<figcaption><strong>Figure 1.</strong> What happens when you ask for more. When no suggestion is passed, the app prepares the batch at once and shows no warning. Source: the <a href="../topics/learning-more/learning-more.md#2-suggestions-not-gates">starting-more record, section 2</a>; diagram authored in this page.</figcaption>
</figure>

<a href="#fig-check">Figure 1</a> shows where the suggestions come in. They exist because every new move of yours comes back as reviews in the following days and weeks, and the suggestions keep that load manageable. How many reviews a day a batch creates is not measured yet; [the last chapter](#open) lists that work.

<div class="bs-checks lx-rules3">
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 1</span><h3>One batch at a time per opening</h3><p>Start an opening's next batch after its current batch has finished studying.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 2</span><h3>Up to three openings in study</h3><p>An opening counts while one of its batches is in study. An opening whose learned lines are all in Repeating does not count, even if it has more lines to learn.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 3</span><h3>Overdue reviews first</h3><p>While an opening has an overdue review, do it before that opening's next batch. Your other openings are not affected.</p></div>
</div>

The batch size works the same way: about 15 new moves of yours are recommended, and going past it brings one warning ([Batching](learning-redesign.html#rules)). The [starting-more record, sections 2 to 5](../topics/learning-more/learning-more.md#2-suggestions-not-gates) holds the suggestions.

</section>

<section class="card" id="warnings">

## Each suggestion has its own warning, shown when you ask for more

<p class="bs-lead">A warning names the suggestion you are past and what going ahead means, and offers two buttons: follow the suggestion, or go ahead anyway.</p>

<div class="bs-grid g3 lx-warns">
<figure id="one-batch">
<!-- fig:more-batch --><div class="lx-mock"><div class="lx-mock-bar"><span class="lx-mock-tag">Design · not in the app yet</span><b>Alekhine Defense · Learn a new batch</b></div><div class="lx-mock-body"><p class="lx-mock-q">Batch 1 is still in study</p><p>Batch 1 (4 lines, 15 new moves) has done 2 of its 3 study sessions. A new batch now puts two batches of this opening in study at once, with more reviews in the coming days.</p><div class="lx-adj-btns"><span class="lx-btn is-primary">Finish batch 1 first</span><span class="lx-btn is-warn">Learn a new batch anyway</span></div></div></div><!-- /fig -->
<figcaption><strong>Figure 2.</strong> Design of the warning for suggestion 1: you tap "Learn a new batch" in the Alekhine Defense while its batch 1 is in study. Example: batch 1 is the one <a href="learning-redesign.html#fig-graph">Batching</a> suggests, 4 lines with 15 new moves, and 2 of its 3 study sessions are done. Source: the rebuilt catalog, counted by <a href="../topics/learning-redesign/learning_figures.py">the Learning figure script</a>.</figcaption>
</figure>
<figure id="three-openings">
<!-- fig:more-openings --><div class="lx-mock"><div class="lx-mock-bar"><span class="lx-mock-tag">Design · not in the app yet</span><b>Start an opening · French Defense</b></div><div class="lx-mock-body"><p class="lx-mock-q">3 openings are already in study</p><p>Caro-Kann Defense, Alekhine Defense and Italian Game each have a batch in study. A fourth opening adds its study sessions to theirs.</p><div class="lx-adj-btns"><span class="lx-btn is-primary">Wait until one has finished</span><span class="lx-btn is-warn">Start it anyway</span></div></div></div><!-- /fig -->
<figcaption><strong>Figure 3.</strong> Design of the warning for suggestion 2: you start the French Defense while three openings each have a batch in study. Example: the Caro-Kann Defense, the Alekhine Defense and the Italian Game. Source: openings of the rebuilt catalog; the starting value 3 from the <a href="../topics/learning-more/learning-more.md#4-openings-in-study">starting-more record, section 4</a>.</figcaption>
</figure>
<figure id="overdue">
<!-- fig:more-overdue --><div class="lx-mock"><div class="lx-mock-bar"><span class="lx-mock-tag">Design · not in the app yet</span><b>Caro-Kann Defense · Learn a new batch</b></div><div class="lx-mock-body"><p class="lx-mock-q">2 reviews of this opening are overdue</p><p>Both lines of batch 1 are past their due date. We suggest reviewing them before a new batch; your other openings are not affected.</p><div class="lx-adj-btns"><span class="lx-btn is-primary">Review now</span><span class="lx-btn is-warn">Learn a new batch anyway</span></div></div></div><!-- /fig -->
<figcaption><strong>Figure 4.</strong> Design of the warning for suggestion 3: you tap "Learn a new batch" in the Caro-Kann Defense while its reviews are overdue. Example: batch 1 is the one <a href="learning-redesign.html#fig-dfs">Batching</a> suggests, 2 lines, both past their due date. Source: the rebuilt catalog, counted by <a href="../topics/learning-redesign/learning_figures.py">the Learning figure script</a>.</figcaption>
</figure>
</div>

<a href="#one-batch">Figure 2</a>, <a href="#three-openings">Figure 3</a> and <a href="#overdue">Figure 4</a> show the three warnings. Each comes at the moment you ask: when you tap "Learn a new batch" in an opening, or when you start a new opening. The warning for overdue reviews is per opening: overdue reviews in the Caro-Kann say nothing about a new batch of the Italian Game. Whichever button you press, the app does what you chose.

</section>

<section class="card" id="open">

## Learning's numbers are starting values, to be tuned with the simulator and real players

<p class="bs-lead">Every number of Learning is a starting value or a recommendation, not a measured choice; how many reviews a day these values create is the open question that decides them.</p>

<div class="bs-specs">
<div><span class="bs-label">New moves per batch, recommended</span><b>15</b></div>
<div><span class="bs-label">Openings in study, recommended</span><b>3</b></div>
<div><span class="bs-label">Study sessions per batch</span><b>3</b></div>
<div><span class="bs-label">Days to fit them in</span><b>4</b></div>
<div><span class="bs-label">Failed reviews in a row before relearning</span><b>2</b></div>
<div><span class="bs-label">Main-branch threshold, popularity option</span><b>5%</b></div>
</div>

The table in the [starting-more record, section 7](../topics/learning-more/learning-more.md#7-starting-values) says where each value is used.

<div class="bs-board lx-open">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Daily reviews per batch</b><span>How many reviews a day the values above create, for example a batch of 15 new moves against smaller or larger ones. The simulator team checks it.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Study moves and first reviews</b><span>Whether the moves saved in study sessions can set better dates for a line's first reviews. For the machine-learning team.</span></div>
</div>

</section>
