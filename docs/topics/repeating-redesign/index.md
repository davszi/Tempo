+++
title = "Repeating: proposed redesign"
slug = "repeating-redesign"
description = "A proposal pending team confirmation: Repeating reviews each learned line on its own schedule, suggests the opening with the most due lines, gives no hints until the review ends and sends a line forgotten twice back to study."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# Repeating: proposed redesign

<section class="card" id="proposal">

## Repeating suggests whole openings to review, and schedules every line on its own

<p class="bs-lead">Proposed on 2026-11-30 and pending team confirmation: the planner picks the due lines, as it does today, and the app shows them by opening: the opening with the most due lines first, and inside it the most urgent lines first; each line keeps its own due date, there are no hints until the review ends, and you may review any opening at any time.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>Nothing on this page is decided or built.</strong> It records a design agreed in a discussion on 2026-11-30 so that the team can confirm, change or reject it. The app today works as <a href="learning-and-repeating.html">Learning and Repeating</a> describes; until the team confirms, the settled rules in <a href="docs.project_context.md.html#4-the-two-modes">project context, section 4</a> stay in force. <a href="learning-why.html">Learning: proposed redesign</a> is the companion page; it explains how lines are studied before they reach Repeating.</p></div>

<a href="#fig-review">Figure 1</a> shows one Repeating session. A line arrives here after its batch has finished its three study sessions in Learning.

<figure id="fig-review">
<ol class="lx-journey is-review">
<li><span class="lx-step is-exam">1</span><b>The planner picks the due lines</b><small>As today. Grouped by opening, the opening with the most due lines comes first. You may pick any other opening at any time, or stop.</small></li>
<li><span class="lx-step is-exam">2</span><b>Its most urgent line first</b><small>Then the next due lines; then, if you wish, lines not yet due, early, under the usual FSRS rules.</small></li>
<li><span class="lx-step is-exam">3</span><b>Play the line from memory</b><small>The first line from move 1; the next from the last position shared with the one before. Shared moves played correctly count as recalled.</small></li>
<li><span class="lx-step is-exam">4</span><b>A wrong move is taken back</b><small>No arrow and no hint; you try again until the review ends.</small></li>
<li><span class="lx-step is-exam">5</span><b>After the review: corrections</b><small>The moves you missed are shown with the right answer. The grade sets the next due date.</small></li>
</ol>
<div class="lx-loop"><span>↺</span><p><strong>A failed line comes back soon,</strong> as FSRS schedules after Again. <strong>Two failed reviews in a row</strong> send it back to Learning for one study session like the first day of a batch: show, fading help, then recall without help.</p></div>
<figcaption><strong>Figure 1.</strong> One Repeating session in the proposal. Help comes only after the review ends, so the grade measures recall without help. Source: this proposal.</figcaption>
</figure>

Reviewing by line uses the decided [per-move recall model](move-recall.html) unchanged: each line is due when its chance of being passed falls to 0.9. Lines studied together forget at different speeds, so a weak line comes back sooner and a strong one later. A line studied as White and the same line studied as Black are two lines with separate schedules ([your side](learning-study.html#side)).

</section>

<section class="card" id="changes">

## What changes compared with today's Repeating

<p class="bs-lead">The app suggests whole openings instead of single lines, and a line forgotten twice goes back to study. Reviews without hints, part of this proposal, were accepted by the owner and built on 2026-12-09.</p>

| | Proposed Repeating | Repeating in the app today ([details](learning-and-repeating.html#open-difference)) |
|---|---|---|
| What is suggested | The planner picks the due lines, as today, and they are shown by opening: the opening with the most due lines first, its most urgent lines first | One due line, chosen by the planner |
| Can you review something else? | Yes: any opening, at any time, even if it is not due | Yes: any learned line, from its card |
| After a wrong move | Taken back; no hints; corrections after the review | The same since 2026-12-09: one retry without help, corrections after the review ([grading a review](session-grading.html#review)) |
| A forgotten line | A failed review brings the line back soon; two in a row send it to one study session like the first day of a batch | A second miss at one move, or a mistake over the line's limit, ends the review as Again; FSRS brings the line back soon, and two failures in a row do not send it to study |

Keeping hints out of the review keeps its grade honest, which is why the owner accepted this part first: a review passed with revealed moves would tell the scheduler the memory is stronger than it is. Help now lives in Learning, where the [study sessions](learning-study.html) give it.

**A forgotten line.** A failed review is normal forgetting, and FSRS already brings the line back soon after an Again. Two failed reviews in a row suggest the memory is gone, so the line returns to Learning for one study session like the first day of a batch: the line is shown again, then played with help that fades, then recalled without help. Then it comes back to Repeating.

</section>

<section class="card" id="open">

## Two numbers are starting values, and the grading and the first memory state are open

<p class="bs-lead">Two failed reviews before a restudy and one restudy session are tunable starting values; how a line that starts part-way is graded, and whether study results should set a line's first memory state, belong to the grading and ML work.</p>

<div class="bs-specs">
<div><span class="bs-label">Failed reviews to restudy</span><b>2<small> in a row</small></b></div>
<div><span class="bs-label">Restudy</span><b>1<small> session, as on day 0</small></b></div>
</div>

<div class="bs-board lx-board">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Team confirmation</b><span>This page and its companion are a proposal. Once confirmed, the project context, the App &amp; Practice record and an implementation plan are updated before any building starts.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Grading lines that start part-way</b><span>For the grading work: a line reviewed after the moves it shares with the line before, and the mistake limit that ends a review.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Memory state from study</b><span>For the ML work: study sessions do not feed FSRS, so a line's first Repeating review sets its starting stability and difficulty, as the first review does today. Whether study results should set them instead is open; every study attempt is saved so that it can be answered.</span></div>
</div>

Some recorded decisions would change once this is confirmed: "the player cannot choose the line to review" in [project context, section 9](docs.project_context.md.html#9-the-earlier-prototype), and the open Repeating difference in the [App &amp; Practice record](app-practice-record.html#unresolved-repeating-behavior), which the proposal resolves.

</section>
