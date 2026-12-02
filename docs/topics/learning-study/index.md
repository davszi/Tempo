+++
title = "Studying a batch"
slug = "learning-study"
description = "A proposal pending team confirmation: how a batch is studied in three sessions on different days within four days, with help that fades in the first session and recall only after that."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# Studying a batch

<section class="card" id="three">

## A batch is studied in three sessions on three different days, within four days

<p class="bs-lead">The first session teaches the moves; the second and third, on later days, check that you can still find them on your own; then the batch moves to Repeating.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>A proposed design, pending team confirmation; none of it is built yet.</strong> <a href="learning-why.html">Why Learning works the way it does</a> explains the reasons behind these sessions.</p></div>

<figure id="fig-days">
<!-- fig:study-calendar --><div class="lx-cal" role="table" aria-label="When each study session can be done, by day"><div class="lx-cal-row is-head" role="row"><span role="columnheader"></span><span role="columnheader">Day 0</span><span role="columnheader">Day 1</span><span role="columnheader">Day 2</span><span role="columnheader">Day 3</span><span role="columnheader">Day 4 →</span></div><div class="lx-cal-row" role="row"><span role="rowheader"><b>Session 1</b><small>show, then less help, then alone</small></span><span role="cell" class="lx-cal-c is-pick">done here</span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c"></span></div><div class="lx-cal-row" role="row"><span role="rowheader"><b>Session 2</b><small>find the moves alone</small></span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c is-pick">done here</span><span role="cell" class="lx-cal-c is-ok">or here</span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c"></span></div><div class="lx-cal-row" role="row"><span role="rowheader"><b>Session 3</b><small>find the moves alone</small></span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c"></span><span role="cell" class="lx-cal-c is-ok">or here</span><span role="cell" class="lx-cal-c is-pick">done here</span><span role="cell" class="lx-cal-c"></span></div><div class="lx-cal-row is-rep" role="row"><span role="rowheader"><b>Repeating</b><small>reviews start</small></span><span role="cell"></span><span role="cell"></span><span role="cell"></span><span role="cell"></span><span role="cell" class="lx-cal-c is-rep">from here</span></div><div class="lx-cal-window" aria-hidden="true"><span>the four-day window: day 0 to day 3</span></div></div><!-- /fig -->
<figcaption><strong>Figure 1.</strong> The days on which each study session of one batch can be done. Bright cells are one example; the cells marked "or here" are the other days allowed. All three sessions fit in the four days from day 0 to day 3, one session per day. Source: this proposal.</figcaption>
</figure>

As <a href="#fig-days">Figure 1</a> shows, session 2 can be on day 1 or day 2 and session 3 on day 2 or day 3, always on a later day than the session before. A batch takes at least three days. You can practise the batch more often if you want, but **only one session per day counts** towards the three, because it is the days in between that make memory last.

</section>

<section class="card" id="session-1">

## In session 1 you see each move, then play it with less and less help, then play it alone

<p class="bs-lead">Each line of the batch goes through three steps in the first session: the app shows the moves, then lets you play them with help only when you need it, then asks for them with no help at all.</p>

<figure id="fig-help">
<!-- fig:help-steps --><div class="lx-graph-wrap"><svg class="lx-chart" viewBox="0 0 1000 330" role="img" aria-label="How much the app helps at each step: an arrow on every move at first, then only after a mistake, then never"><line class="lx-grid-l" x1="230" x2="980" y1="65" y2="65"/><text class="lx-ax" x="218" y="70" text-anchor="end">arrow on every move</text><line class="lx-grid-l" x1="230" x2="980" y1="135" y2="135"/><text class="lx-ax" x="218" y="140" text-anchor="end">arrow after a mistake</text><line class="lx-grid-l" x1="230" x2="980" y1="205" y2="205"/><text class="lx-ax" x="218" y="210" text-anchor="end">no help</text><polyline class="lx-help" points="230,65 355,65 355,135 480,135 480,205 605,205 605,205 730,205 730,205 855,205 855,205 980,205"/><text class="lx-step-t is-s1" x="292" y="270" text-anchor="middle">Show</text><text class="lx-step-t is-s1" x="418" y="270" text-anchor="middle">Less help</text><text class="lx-step-t is-s1" x="542" y="270" text-anchor="middle">Alone</text><text class="lx-step-t " x="668" y="270" text-anchor="middle">Session 2</text><text class="lx-step-t " x="792" y="270" text-anchor="middle">Session 3</text><text class="lx-step-t is-rep" x="918" y="270" text-anchor="middle">Repeating</text><line class="lx-bracket" x1="236" x2="599" y1="288" y2="288"/><text class="lx-ax" x="418" y="310" text-anchor="middle">Session 1, day 0</text></svg></div><!-- /fig -->
<figcaption><strong>Figure 2.</strong> How much the app helps you at each step, from the first look at a line to Repeating. Source: this proposal.</figcaption>
</figure>

As <a href="#fig-help">Figure 2</a> shows, the help is taken away inside session 1, and from then on you find the moves alone. <a href="#fig-steps">Figure 3</a> shows the first two steps on the board.

<figure id="fig-steps">
<div class="bs-grid g2 lx-boards3">
<div><span class="lx-tag is-guide">1 · Show</span><!-- fig:board-show --><svg class="lr-board lx-board" viewBox="0 0 400 400" role="img" aria-label="Show step: after 5.f4 an arrow shows your move, dxe5"><rect width="400" height="400" fill="#ecf1e8"/><path fill="#7e9c85" d="M50 0h50v50h-50zM150 0h50v50h-50zM250 0h50v50h-50zM350 0h50v50h-50zM0 50h50v50h-50zM100 50h50v50h-50zM200 50h50v50h-50zM300 50h50v50h-50zM50 100h50v50h-50zM150 100h50v50h-50zM250 100h50v50h-50zM350 100h50v50h-50zM0 150h50v50h-50zM100 150h50v50h-50zM200 150h50v50h-50zM300 150h50v50h-50zM50 200h50v50h-50zM150 200h50v50h-50zM250 200h50v50h-50zM350 200h50v50h-50zM0 250h50v50h-50zM100 250h50v50h-50zM200 250h50v50h-50zM300 250h50v50h-50zM50 300h50v50h-50zM150 300h50v50h-50zM250 300h50v50h-50zM350 300h50v50h-50zM0 350h50v50h-50zM100 350h50v50h-50zM200 350h50v50h-50zM300 350h50v50h-50z"/><g fill="#d8c66a" fill-opacity=".55"><rect x="250" y="300" width="50" height="50"/><rect x="250" y="200" width="50" height="50"/></g><g><image href="../figures/chess-piece-wR.svg" x="2" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="2" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="2" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="2" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="52" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="52" y="302" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="102" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="52" y="52" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="102" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="102" y="202" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="102" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="102" y="2" width="46" height="46"/><image href="../figures/chess-piece-wQ.svg" x="152" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="152" y="202" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="152" y="102" width="46" height="46"/><image href="../figures/chess-piece-bQ.svg" x="152" y="2" width="46" height="46"/><image href="../figures/chess-piece-wK.svg" x="202" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="202" y="152" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="202" y="52" width="46" height="46"/><image href="../figures/chess-piece-bK.svg" x="202" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="252" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="252" y="202" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="252" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="252" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="302" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="302" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="302" y="52" width="46" height="46"/><image href="../figures/chess-piece-wR.svg" x="352" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="352" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="352" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="352" y="2" width="46" height="46"/></g><g class="lr-arr is-guide"><path class="lr-shaft" d="M181 131L207 157"/><path class="lr-head" d="M225 175L197 166L216 147Z"/></g></svg><!-- /fig --><p><strong>The arrow shows your move.</strong> You play it, the opponent's reply follows, and the next arrow appears.</p></div>
<div><span class="lx-tag is-you">2 · Less help</span><!-- fig:board-fade --><svg class="lr-board lx-board" viewBox="0 0 400 400" role="img" aria-label="Fading help: after 6.fxe5 no arrow is shown; you find Nc6 yourself"><rect width="400" height="400" fill="#ecf1e8"/><path fill="#7e9c85" d="M50 0h50v50h-50zM150 0h50v50h-50zM250 0h50v50h-50zM350 0h50v50h-50zM0 50h50v50h-50zM100 50h50v50h-50zM200 50h50v50h-50zM300 50h50v50h-50zM50 100h50v50h-50zM150 100h50v50h-50zM250 100h50v50h-50zM350 100h50v50h-50zM0 150h50v50h-50zM100 150h50v50h-50zM200 150h50v50h-50zM300 150h50v50h-50zM50 200h50v50h-50zM150 200h50v50h-50zM250 200h50v50h-50zM350 200h50v50h-50zM0 250h50v50h-50zM100 250h50v50h-50zM200 250h50v50h-50zM300 250h50v50h-50zM50 300h50v50h-50zM150 300h50v50h-50zM250 300h50v50h-50zM350 300h50v50h-50zM0 350h50v50h-50zM100 350h50v50h-50zM200 350h50v50h-50zM300 350h50v50h-50z"/><g fill="#d8c66a" fill-opacity=".55"><rect x="250" y="200" width="50" height="50"/><rect x="200" y="150" width="50" height="50"/></g><g><image href="../figures/chess-piece-wR.svg" x="2" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="2" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="2" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="2" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="52" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="52" y="302" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="102" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="52" y="52" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="102" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="102" y="202" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="102" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="102" y="2" width="46" height="46"/><image href="../figures/chess-piece-wQ.svg" x="152" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="152" y="202" width="46" height="46"/><image href="../figures/chess-piece-bQ.svg" x="152" y="2" width="46" height="46"/><image href="../figures/chess-piece-wK.svg" x="202" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="202" y="152" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="202" y="52" width="46" height="46"/><image href="../figures/chess-piece-bK.svg" x="202" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="252" y="352" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="252" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="252" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="302" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="302" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="302" y="52" width="46" height="46"/><image href="../figures/chess-piece-wR.svg" x="352" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="352" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="352" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="352" y="2" width="46" height="46"/></g></svg><!-- /fig --><p><strong>No arrow, unless you need it.</strong> You try first; after a wrong move the arrow comes back for that move only.</p></div>
</div>
<figcaption><strong>Figure 3.</strong> The first two steps on the Alekhine's Four Pawns Attack. Left: the arrow shows <code>5...dxe5</code>. Right: after <code>6.fxe5</code> you find <code>6...Nc6</code> yourself. Source: this proposal's figure script, on catalog line 982.</figcaption>
</figure>

The third step is the same board as the second, but a wrong move is not followed by an arrow: you see the correct move only when the line is finished. A line is done for session 1 when you have played it **once from start to end without a mistake and without help**. Lines you get wrong come back later in the same session until each one is correct once.

</section>

<section class="card" id="later">

## In sessions 2 and 3 you play every line from memory, and mistakes are shown at the end

<p class="bs-lead">No arrows, no help: you play each line of the batch, the app notes each wrong move, and at the end of the line you see what you missed.</p>

<figure id="fig-wrong">
<div class="lx-board-row">
<div class="lx-board-cell"><!-- fig:board-wrong --><svg class="lr-board lx-board" viewBox="0 0 400 400" role="img" aria-label="A mistake in a later session: you played Bf5, the right move Nc6 is shown, and the line comes back later"><rect width="400" height="400" fill="#ecf1e8"/><path fill="#7e9c85" d="M50 0h50v50h-50zM150 0h50v50h-50zM250 0h50v50h-50zM350 0h50v50h-50zM0 50h50v50h-50zM100 50h50v50h-50zM200 50h50v50h-50zM300 50h50v50h-50zM50 100h50v50h-50zM150 100h50v50h-50zM250 100h50v50h-50zM350 100h50v50h-50zM0 150h50v50h-50zM100 150h50v50h-50zM200 150h50v50h-50zM300 150h50v50h-50zM50 200h50v50h-50zM150 200h50v50h-50zM250 200h50v50h-50zM350 200h50v50h-50zM0 250h50v50h-50zM100 250h50v50h-50zM200 250h50v50h-50zM300 250h50v50h-50zM50 300h50v50h-50zM150 300h50v50h-50zM250 300h50v50h-50zM350 300h50v50h-50zM0 350h50v50h-50zM100 350h50v50h-50zM200 350h50v50h-50zM300 350h50v50h-50z"/><g fill="#d8c66a" fill-opacity=".55"><rect x="250" y="200" width="50" height="50"/><rect x="200" y="150" width="50" height="50"/></g><g><image href="../figures/chess-piece-wR.svg" x="2" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="2" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="2" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="2" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="52" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="52" y="302" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="102" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="52" y="52" width="46" height="46"/><image href="../figures/chess-piece-bN.svg" x="52" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="102" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="102" y="202" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="102" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="102" y="2" width="46" height="46"/><image href="../figures/chess-piece-wQ.svg" x="152" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="152" y="202" width="46" height="46"/><image href="../figures/chess-piece-bQ.svg" x="152" y="2" width="46" height="46"/><image href="../figures/chess-piece-wK.svg" x="202" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="202" y="152" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="202" y="52" width="46" height="46"/><image href="../figures/chess-piece-bK.svg" x="202" y="2" width="46" height="46"/><image href="../figures/chess-piece-wB.svg" x="252" y="352" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="252" y="52" width="46" height="46"/><image href="../figures/chess-piece-bB.svg" x="252" y="2" width="46" height="46"/><image href="../figures/chess-piece-wN.svg" x="302" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="302" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="302" y="52" width="46" height="46"/><image href="../figures/chess-piece-wR.svg" x="352" y="352" width="46" height="46"/><image href="../figures/chess-piece-wP.svg" x="352" y="302" width="46" height="46"/><image href="../figures/chess-piece-bP.svg" x="352" y="52" width="46" height="46"/><image href="../figures/chess-piece-bR.svg" x="352" y="2" width="46" height="46"/></g><g class="lr-arr is-wrong"><path class="lr-shaft" d="M131 31L257 157"/><path class="lr-head" d="M275 175L247 166L266 147Z"/></g><g class="lr-arr is-right"><path class="lr-shaft" d="M79 32L113 102"/><path class="lr-head" d="M125 125L102 108L125 96Z"/></g></svg><!-- /fig --></div>
<div class="lx-board-text">
<p><strong>A wrong move in a recall session.</strong> You played <code>6...Bf5</code> (red); the batch has <code>6...Nc6</code> (green).</p>
<p>The line goes on from the correct move, and both are shown again when the line ends. A line you got wrong comes back once more in the same session, until it is correct.</p>
</div>
</div>
<figcaption><strong>Figure 4.</strong> The correction after a wrong move, at the end of the line. Source: this proposal's figure script, on catalog line 982.</figcaption>
</figure>

<a href="#fig-wrong">Figure 4</a> shows the correction. A session ends when every line of the batch has been played correctly once that day.

</section>

<section class="card" id="line-order">

## Lines follow each other the way the tree branches, so you never replay what you just played

<p class="bs-lead">The first line of a session starts from move 1; every later line starts from the last point it shares with the line before.</p>

If the batch has the Main Line and Ilyin-Zhenevsky of the Alekhine's Four Pawns Attack, the two lines are the same up to `6...Nc6`; there White chooses between them. After you finish the Main Line, the board goes back to the position after `6...Nc6`, and the next line goes on from there with White's other move. You do not replay the first six moves of each side again, so a session with several lines stays short, and every move of the batch is still played once per session.

</section>

<section class="card" id="lenient">

## If you miss a day, nothing is lost: the sessions you did count, and a new four-day window starts

<p class="bs-lead">Life gets in the way; the schedule is lenient, so a pause only delays the batch.</p>

<div class="lx-cases">
<div class="lx-case"><b>On time</b><p>Session 1 on Monday, session 2 on Tuesday, session 3 on Thursday. All three within four days: the batch moves to Repeating.</p></div>
<div class="lx-case"><b>A short pause</b><p>Session 1 on Monday, session 2 on Wednesday, then nothing until the next Monday. Sessions 1 and 2 still count. A new four-day window starts on Monday; session 3 any day in it finishes the batch.</p></div>
<div class="lx-case"><b>Extra practice</b><p>Session 1 on Monday, and you practise again the same evening. Monday counts once; session 2 still has to be on another day.</p></div>
</div>

</section>

<section class="card" id="saved">

## Every move you play while studying is saved, but it does not set your reviews

<p class="bs-lead">Study moves are kept for later analysis; Repeating's scheduler starts each line fresh when the batch has been studied.</p>

Repeating uses a scheduler called FSRS, which decides when each line is due from how well you did in your reviews. During study, mistakes are expected, and they would make the scheduler think the lines are weaker than they are. So in this proposal:

- **Study moves are saved**: every move, right or wrong, with its time.
- **They do not feed FSRS**: each line starts in Repeating as a new card after session 3.
- **They may be used later**: whether study results can improve the first review dates is a question for the machine-learning team.

</section>
