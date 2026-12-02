+++
title = "Your repertoire"
slug = "learning-repertoire"
description = "A proposal pending team confirmation: what a repertoire is in TEMPO, the openings and lines in it, the side you play, and how it grows batch by batch."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# Your repertoire

<section class="card" id="what">

## Your repertoire is the set of openings you have chosen to learn and keep

<p class="bs-lead">Every player has a few openings they play; in TEMPO those openings, each from your side of the board, make up your repertoire, and everything in Learning and Repeating is organised around it.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>A proposed design, pending team confirmation; none of it is built yet.</strong> The screens on this page are mockups.</p></div>

A few words come back on every page:

| Word | Meaning | Example |
|---|---|---|
| **Opening** | A named way to start a game, with all its variations | the Alekhine Defense |
| **Line** | One exact sequence of moves inside an opening | `1.e4 Nf6 2.e5 Nd5 3.d4 d6 4.c4 Nb6 5.f4` |
| **Your side** | The colour you play in that opening | Black, in the Alekhine Defense |
| **Your move** | The move a line tells you to play in a position | `5...dxe5` after `5.f4` |
| **Repertoire** | All the openings you have started, each with your side | Alekhine Defense as Black, Italian Game as White |

<figure id="fig-repertoire">
<div class="lx-mock">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built · sample content</span><b>Repertoire</b></div>
<div class="lx-mock-body lx-rep">
<div class="lx-rep-card is-study"><div class="lx-rep-top"><b>Alekhine Defense</b><span class="lx-side is-black">Black</span></div><span class="lx-chip is-study">In study · session 2 of 3</span><p>Batch 1: 4 lines · next session today</p></div>
<div class="lx-rep-card is-rep"><div class="lx-rep-top"><b>Italian Game</b><span class="lx-side is-white">White</span></div><span class="lx-chip is-rep">In Repeating · 2 lines due</span><p>9 lines learned in 2 batches</p></div>
<div class="lx-rep-card is-next"><div class="lx-rep-top"><b>Caro-Kann Defense</b><span class="lx-side is-black">Black</span></div><span class="lx-chip is-next">Next batch ready</span><p>6 lines learned · batch 2 prepared</p></div>
<div class="lx-rep-card is-wait"><div class="lx-rep-top"><b>Sicilian Defense</b><span class="lx-side is-black">Black</span></div><span class="lx-chip is-wait">3 reviews overdue</span><p>New batches wait until you review</p></div>
</div>
</div>
<figcaption><strong>Figure 1.</strong> Mockup of the Repertoire screen with sample content: one card per opening and side, with what is happening in it now. The four states are explained below. Source: this proposal; the openings and numbers are sample content, not data.</figcaption>
</figure>

<a href="#fig-repertoire">Figure 1</a> shows the idea: your repertoire is a short list of openings, and each card tells you what to do next in it.

</section>

<section class="card" id="side">

## Each opening is played from one side, chosen when you start it

<p class="bs-lead">When you start an opening, you choose whether you play it or face it; the app preselects the side that chooses the opening, such as Black for the Sicilian.</p>

Most openings are chosen by one side. The Sicilian Defense is something **Black** decides to play after `1.e4`; the Italian Game is **White's** choice. But a White player also meets the Sicilian whenever they open `1.e4`, so the same opening can be learned from either side.

<figure id="fig-side">
<div class="lx-mock lx-mock-narrow">
<div class="lx-mock-bar"><span class="lx-mock-tag">Mockup · proposed, not built</span><b>Start the Sicilian Defense</b></div>
<div class="lx-mock-body">
<p class="lx-mock-q">Which side do you want to learn?</p>
<div class="lx-sidepick">
<div class="lx-sidebtn is-picked"><span class="lx-side is-black">Black</span><b>You play it</b><small>Suggested: Black chooses this opening</small></div>
<div class="lx-sidebtn"><span class="lx-side is-white">White</span><b>You face it</b><small>You prepare for Black's choices</small></div>
</div>
</div>
</div>
<figcaption><strong>Figure 2.</strong> Mockup of the side choice when an opening is started. Source: this proposal.</figcaption>
</figure>

The side you pick decides **which moves are yours**. As Black in the Sicilian you choose between your own variations, such as the Najdorf or the Dragon, and you prepare for White's choices. As White it is the other way round: Black's variations are what you prepare for. The two sides are **two separate entries** in your repertoire, each with its own lines and its own reviews; you do not switch sides inside one ([An opening is a tree](learning-opening-tree.html) shows why).

</section>

<section class="card" id="grows">

## A repertoire grows batch by batch, and each opening is always in one of four states

<p class="bs-lead">You add an opening one batch at a time; between batches its lines are reviewed in Repeating, and the next batch is prepared for whenever you want it.</p>

<figure id="fig-states">
<div class="lx-states">
<div class="lx-state is-study"><span class="lx-chip is-study">In study</span><p>A batch is being studied: three sessions on different days.</p></div>
<div class="lx-arrow"><span>batch studied</span></div>
<div class="lx-state is-rep"><span class="lx-chip is-rep">In Repeating</span><p>Its lines are reviewed when they are due.</p></div>
<div class="lx-arrow"><span>you continue</span></div>
<div class="lx-state is-next"><span class="lx-chip is-next">Next batch ready</span><p>Prepared on the opening's graph; starting it puts the opening back in study.</p></div>
</div>
<div class="lx-states-note"><span class="lx-chip is-wait">Reviews overdue</span><p>If reviews of the opening are overdue, its next batch waits until they are done.</p></div>
<figcaption><strong>Figure 3.</strong> The states of one opening in your repertoire. An opening in Repeating can stay there as long as you like; you decide when to learn more. Source: this proposal.</figcaption>
</figure>

As <a href="#fig-states">Figure 3</a> shows, learning more of an opening is always your choice; the app prepares the next batch but never pushes it. Two limits keep the reviews manageable: one batch at a time per opening, and at most **three openings in study** at once. [When you can learn more](learning-more.html) explains them.

</section>

<section class="card" id="catalog">

## The lines come from the opening catalog

<p class="bs-lead">Every line you can learn comes from TEMPO's opening catalog: named lines from a public list, grouped into opening families.</p>

The catalog holds 2,719 lines in 82 opening families; 1,889 of them can be learned, and the others are the shared starts that longer lines extend. The names, such as "Alekhine Defense: Four Pawns Attack, Main Line", come from the public Lichess opening list. A separate proposal would rebuild the catalog with fewer short and duplicate lines. [The database and the catalog rebuild](opening-catalog.html) explains the catalog and that proposal.

</section>
