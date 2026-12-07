+++
title = "When you can start more"
slug = "learning-more"
description = "A proposal pending team confirmation: when to start the next batch or a new opening, the suggested limits on how much you study at once, and the warnings the app shows instead of blocking you."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# When you can start more

<section class="card" id="you-decide">

## You decide when to learn more; the app suggests, warns, and never blocks

<p class="bs-lead">There are no reminders to start something new, and no locks. When a batch is done, the next one of that opening is ready on its graph; the app recommends how much to study at once and warns you when you go past it.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>A proposed design, pending team confirmation; none of it is built yet.</strong> <a href="learning-repertoire.html">Your repertoire</a> shows where these warnings appear.</p></div>

Learning too much at once is the most common way to lose an opening: every new move brings reviews in the following weeks, and too many reviews at once make people give up. So the app never prompts you to start more, and it suggests three habits that keep your reviews manageable. They are suggestions: you can always go ahead, after one warning.

<div class="bs-checks lx-rules lx-rules3">
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 1</span><h3>One batch at a time per opening</h3><p>Finish a batch's three study sessions before starting the next batch of the same opening.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 2</span><h3>Up to three openings in study</h3><p>An opening counts while one of its batches is being studied; openings that are only in Repeating do not count.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Suggestion 3</span><h3>Overdue reviews first</h3><p>If an opening has overdue reviews, do them before its next batch. Other openings are not affected.</p></div>
</div>

<a href="#fig-warn">Figure 1</a> shows what happens when you go past a suggestion: one warning that says what it will cost, and two buttons.

<figure id="fig-warn">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Start batch 2 of the Alekhine Defense?</b></div>
<div class="lx-mock-body">
<p class="lx-mock-q">Batch 1 is still in study</p>
<p>Session 3 of batch 1 is due tomorrow. Starting batch 2 now means two batches of this opening at once: about twice the study today and more reviews next week.</p>
<div class="lx-adj-btns"><span class="lx-btn is-primary">Finish batch 1 first</span><span class="lx-btn">Start batch 2 anyway</span></div>
</div>
</div>
<figcaption><strong>Figure 1.</strong> Mockup of the warning when you start a second batch of an opening before the first is studied. The other two suggestions use the same kind of warning. Source: this proposal; sample content.</figcaption>
</figure>

</section>

<section class="card" id="one-batch">

## We suggest one batch at a time per opening

<p class="bs-lead">While a batch is in its three sessions, the opening's next batch is already prepared; you can look at it and change it, and start it early after a warning.</p>

<figure id="fig-next">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Alekhine Defense · Black</b></div>
<div class="lx-mock-body">
<div class="lx-rep-card">
<div class="lx-rep-top"><span class="lx-side is-black">Black</span><b>Alekhine Defense</b></div>
<p><span class="lx-chip is-study">Studying batch 1</span> Session 2 of 3 done · session 3 today or tomorrow</p>
<p><span class="lx-chip is-wait">Batch 2 prepared</span> Exchange: Voronezh, Karpov · best started after session 3</p>
</div>
</div>
</div>
<figcaption><strong>Figure 2.</strong> Mockup of an opening in study: batch 1 is in its sessions and batch 2 is prepared, with the suggestion to start it after session 3. Source: this proposal; sample content.</figcaption>
</figure>

As <a href="#fig-next">Figure 2</a> shows, you can already see what comes next and change it on the opening's graph. Two batches of one opening at once double the study and the first reviews, and lines of the same opening are easy to mix up while they are new; that is why the app suggests waiting.

</section>

<section class="card" id="three-openings">

## We suggest up to three openings in study at the same time

<p class="bs-lead">You can study batches of up to three different openings in parallel without much risk; a fourth is possible after a warning.</p>

Three openings covers what most players need at once, for example one opening as White, one against `1.e4` and one against `1.d4`. Each side of an opening counts on its own, since the two sides are separate entries in your [repertoire](learning-study.html#side). An opening whose batches are all studied is in Repeating only and does not count, even if it has more batches still to learn.

<figure id="fig-full">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Start a new opening</b></div>
<div class="lx-mock-body">
<p class="lx-mock-q">Three openings are already in study</p>
<p>Caro-Kann Defense (Black), Italian Game (White) and Alekhine Defense (Black) each have a batch in its sessions. A fourth adds about one more session a day; the Italian Game finishes tomorrow.</p>
<div class="lx-adj-btns"><span class="lx-btn is-primary">Wait for the Italian Game</span><span class="lx-btn">Start it anyway</span></div>
</div>
</div>
<figcaption><strong>Figure 3.</strong> Mockup of the warning when you start a fourth opening. Source: this proposal; sample content.</figcaption>
</figure>

<a href="#fig-full">Figure 3</a> shows the warning: it says what a fourth opening costs each day and when a place frees up, and leaves the choice to you.

</section>

<section class="card" id="overdue">

## We suggest doing overdue reviews before an opening's next batch

<p class="bs-lead">If an opening has reviews past their due date, the app suggests doing them before you start its next batch; your other openings are not affected.</p>

A review is **overdue** when its due date has passed and you have not done it yet. New moves of an opening you are already forgetting would only add more reviews to a pile, so the card shows the overdue reviews first and the next batch as best started after them. The warning is per opening: overdue reviews in the Caro-Kann say nothing about a new batch of the Italian Game, as <a href="#fig-overdue">Figure 4</a> shows.

<figure id="fig-overdue">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Caro-Kann Defense · Black</b></div>
<div class="lx-mock-body">
<div class="lx-rep-card">
<div class="lx-rep-top"><span class="lx-side is-black">Black</span><b>Caro-Kann Defense</b></div>
<p><span class="lx-chip is-rep">7 reviews overdue</span> We suggest reviewing them first</p>
<p><span class="lx-chip is-wait">Batch 3 prepared</span> Best started after the overdue reviews</p>
<div class="lx-adj-btns"><span class="lx-btn is-primary">Review now</span><span class="lx-btn">Start batch 3 anyway</span></div>
</div>
</div>
</div>
<figcaption><strong>Figure 4.</strong> Mockup of an opening with overdue reviews. Source: this proposal; sample content.</figcaption>
</figure>

</section>

<section class="card" id="open">

## Learning's numbers are starting values, to be tuned with real players

<p class="bs-lead">Every number in this group is a starting value or a suggestion; the simulator and real players decide the final ones.</p>

<div class="bs-specs">
<div><span class="bs-label">Recommended new moves per batch</span><b>15</b></div>
<div><span class="bs-label">Main-branch threshold, popularity option</span><b>5%</b></div>
<div><span class="bs-label">Study sessions per batch</span><b>3</b></div>
<div><span class="bs-label">Days to fit them in</span><b>4</b></div>
<div><span class="bs-label">Suggested openings in study</span><b>3</b></div>
</div>

<div class="bs-board lx-open">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Game counts</b><span>The data team's counts behind the popularity option; see <a href="learning-popularity.html#counts">How popularity is measured</a>.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Daily reviews per batch</b><span>How many reviews a day the settings above create; checked with the simulator.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Study moves and first reviews</b><span>Whether saved study moves can set better first review dates; for the machine-learning team.</span></div>
</div>

</section>
