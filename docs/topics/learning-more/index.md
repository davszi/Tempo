+++
title = "When you can start more"
slug = "learning-more"
description = "A proposal pending team confirmation: when the next batch of an opening and a new opening can be started, the limit of three openings in study, and how overdue reviews pause one opening."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# When you can start more

<section class="card" id="you-decide">

## You decide when to learn more; the app prepares the next batch but does not push it

<p class="bs-lead">There are no reminders to start something new. When a batch is done, the next one of that opening is ready on its graph, and you start it when you want to.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>A proposed design, pending team confirmation; none of it is built yet.</strong> <a href="learning-repertoire.html">Your repertoire</a> shows where these states appear.</p></div>

Learning too much at once is the most common way to lose an opening: every new move brings reviews in the following weeks, and too many reviews at once make people give up. So the app never prompts you to start more. It only makes sure that what you start, you can keep. Three rules do that.

<div class="bs-checks lx-rules lx-rules3">
<div class="bs-check"><span class="bs-badge bs-ok">Rule 1</span><h3>One batch at a time per opening</h3><p>The next batch of an opening can start when the current one has had all three study sessions.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 2</span><h3>At most three openings in study</h3><p>An opening counts while one of its batches is being studied; openings that are only in Repeating do not count.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 3</span><h3>Overdue reviews pause one opening</h3><p>If an opening has overdue reviews, its next batch waits until they are done. Other openings are not affected.</p></div>
</div>

</section>

<section class="card" id="lock">

## The next batch of an opening waits until the current one is studied

<p class="bs-lead">While a batch is in its three sessions, the opening's next batch is shown as prepared but locked, with the day it can start.</p>

<figure id="fig-locked">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Alekhine Defense · Black</b></div>
<div class="lx-mock-body">
<div class="lx-rep-card">
<div class="lx-rep-top"><span class="lx-side is-black">Black</span><b>Alekhine Defense</b></div>
<p><span class="lx-chip is-study">Studying batch 1</span> Session 2 of 3 done · session 3 today or tomorrow</p>
<p><span class="lx-chip is-wait">Batch 2 prepared</span> Exchange: Voronezh, Karpov · can start after session 3</p>
</div>
</div>
</div>
<figcaption><strong>Figure 1.</strong> Mockup of an opening in study: batch 1 is in its sessions, batch 2 is ready but waits. Source: this proposal; sample content.</figcaption>
</figure>

As <a href="#fig-locked">Figure 1</a> shows, you can already see what comes next and change it on the opening's graph; you only cannot start studying it yet.

</section>

<section class="card" id="three-openings">

## At most three openings are in study at the same time

<p class="bs-lead">You can study batches of up to three different openings in parallel; to start a fourth, finish the current batch of one of them.</p>

Three openings covers what most players need at once, for example one opening as White, one against `1.e4` and one against `1.d4`. Each side of an opening counts on its own, since the two sides are separate entries in your [repertoire](learning-repertoire.html#side). An opening whose batches are all studied is in Repeating only and frees its place, even if it has more batches still to learn. <a href="#fig-full">Figure 2</a> shows what you see when all three places are taken.

<figure id="fig-full">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Start a new opening</b></div>
<div class="lx-mock-body">
<p class="lx-mock-q">Three openings are in study</p>
<p>Caro-Kann Defense (Black), Italian Game (White) and Alekhine Defense (Black) each have a batch in its sessions. The first to finish is the Italian Game, after its session 3 tomorrow.</p>
<div class="lx-adj-btns"><span class="lx-btn">Back to your repertoire</span></div>
</div>
</div>
<figcaption><strong>Figure 2.</strong> Mockup of what you see when you try to start a fourth opening. Source: this proposal; sample content.</figcaption>
</figure>

</section>

<section class="card" id="overdue">

## Overdue reviews pause only the opening they belong to

<p class="bs-lead">If an opening has reviews past their due date, its next batch waits; you can keep studying and starting other openings.</p>

A review is **overdue** when its due date has passed and you have not done it yet. New moves of an opening you are already forgetting would only add more reviews to a pile, so the next batch of that opening waits until its overdue reviews are done. The block is per opening: overdue reviews in the Caro-Kann do not stop a new batch of the Italian Game, as <a href="#fig-overdue">Figure 3</a> shows.

<figure id="fig-overdue">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Caro-Kann Defense · Black</b></div>
<div class="lx-mock-body">
<div class="lx-rep-card">
<div class="lx-rep-top"><span class="lx-side is-black">Black</span><b>Caro-Kann Defense</b></div>
<p><span class="lx-chip is-rep">7 reviews overdue</span> Review them to continue</p>
<p><span class="lx-chip is-wait">Batch 3 prepared</span> Waits for the overdue reviews</p>
<div class="lx-adj-btns"><span class="lx-btn is-primary">Review now</span></div>
</div>
</div>
</div>
<figcaption><strong>Figure 3.</strong> Mockup of an opening paused by overdue reviews. Source: this proposal; sample content.</figcaption>
</figure>

</section>

<section class="card" id="open">

## Learning's numbers are starting values, to be tuned with real players

<p class="bs-lead">Every number in this group is a starting value; the simulator and real players decide the final ones.</p>

<div class="bs-specs">
<div><span class="bs-label">New moves per batch</span><b>15</b></div>
<div><span class="bs-label">Main-branch threshold</span><b>5%</b></div>
<div><span class="bs-label">Study sessions per batch</span><b>3</b></div>
<div><span class="bs-label">Days to fit them in</span><b>4</b></div>
<div><span class="bs-label">Openings in study</span><b>3</b></div>
</div>

<div class="bs-board lx-open">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Game counts</b><span>The data team's counts behind popularity; see <a href="learning-popularity.html#counts">How popularity is measured</a>.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Daily reviews per batch</b><span>How many reviews a day the settings above create; checked with the simulator.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Study moves and first reviews</b><span>Whether saved study moves can set better first review dates; for the machine-learning team.</span></div>
</div>

</section>
