+++
title = "TEMPO: keep the openings you learn"
slug = "index"
brand_sub = "opening practice · personal memory · review planning"
description = "What TEMPO is, the practice loop it runs, where it stands, and the site's pages in reading order."
page_only = "Home overview: it routes to the site's pages, and every fact it states is on a linked page and in that page's record."
reader = false
raw = true
components = ["nav", "filelinks"]
page_css = ["build-sheet.css", "home/home-page.css"]
toc = []
+++

<div class="hm">
<header class="hm-hero">
<div class="hm-hero-head">
<p class="hm-eyebrow">TEMPO · chess opening practice</p>
<h1>Keep the openings <span>you learn</span></h1>
</div>
<div class="hm-hero-lead">
<p class="hm-lead">TEMPO is a chess app with two modes. In <b>Learning</b> you pick an opening line and follow an arrow to each move; in <b>Repeating</b> a review planner picks a line you have learned and you play it from memory. Its aim is a planner that learns how each player remembers and forgets, and chooses the line to practise next.</p>
<p class="hm-now">Today the app keeps an FSRS memory for every line a player has learned and schedules it with one set of weights fitted on simulated players. Nothing has been measured on people yet.</p>
<div class="hm-cta"><a class="hm-btn" href="learning-why.html">Start with Learning and Repeating <span aria-hidden="true">→</span></a><a class="hm-link" href="#studies">What the studies found <span aria-hidden="true">↓</span></a><a class="hm-link" href="direction.html">Where it stands <span aria-hidden="true">→</span></a></div>
</div>
</header>

<section class="hm-sec" id="loop" aria-labelledby="loop-title">
<h2 id="loop-title">One loop: study a line, then review it, grade it, update its memory and pick the next due line</h2>
<p class="hm-sec-lead">The app runs steps 1 to 5 of <a href="#fig-loop">Figure 1</a> for every player; the weights that step 4 uses are fitted beforehand, offline, on simulated players.</p>
<figure class="hm-fig" id="fig-loop" aria-labelledby="fig-loop-cap">
<div class="hm-loop">
<div class="hm-arc" aria-hidden="true"><span>next review</span></div>
<div class="hm-node n1"><p class="hm-k"><b>1</b>Learning</p>
<svg class="hm-pic" viewBox="0 0 96 48" aria-hidden="true"><path class="sq" d="M4 4h10v10H4zM24 4h10v10H24zM14 14h10v10H14zM34 14h10v10H34zM4 24h10v10H4zM24 24h10v10H24zM14 34h10v10H14zM34 34h10v10H34z"/><rect class="bd" x="4" y="4" width="40" height="40"/><path class="ar" d="M9 39L33 15"/><path class="ah" d="M38 10l-3 9-6-6z"/><path class="ln" d="M56 10h34M56 20h26M56 30h30M56 40h20"/><circle class="pt" cx="52" cy="20" r="2.5"/></svg>
<h3>Learn a batch of lines</h3>
<p>The app suggests a batch from an opening the player picks. After three study sessions, the first with arrows, its lines join Repeating.</p>
<p class="hm-go"><a href="learning-why.html">Learning design</a> · <a href="opening-catalog.html">The catalog</a></p></div>
<div class="hm-node n2"><p class="hm-k"><b>2</b>Repeating</p>
<svg class="hm-pic" viewBox="0 0 96 48" aria-hidden="true"><path class="sq" d="M4 4h10v10H4zM24 4h10v10H24zM14 14h10v10H14zM34 14h10v10H34zM4 24h10v10H4zM24 24h10v10H24zM14 34h10v10H14zM34 34h10v10H34z"/><rect class="bd" x="4" y="4" width="40" height="40"/><path class="ok" d="M60 26l6 6 12-14"/><path class="no" d="M80 30l8 8M88 30l-8 8"/><path class="ln" d="M56 8h34"/></svg>
<h3>Play it from memory</h3>
<p>The planner picks a learned line. No arrow and no hint: a wrong move gets one retry, and the missed moves are shown after the review.</p>
<p class="hm-go"><a href="repeating-redesign.html">Repeating design</a></p></div>
<div class="hm-node n3"><p class="hm-k"><b>3</b>Grade</p>
<div class="hm-grades" aria-hidden="true"><span class="g-a">Again</span><span class="g-h">Hard</span><span class="g-g">Good</span><span class="g-e">Easy</span></div>
<h3>Grade the review</h3>
<p>Mistakes over the line's limit give Again; below it, the mean time of the known moves picks Easy, Good or Hard.</p>
<p class="hm-go"><a href="session-grading.html">Grading a review</a></p></div>
<div class="hm-node n4"><p class="hm-k"><b>4</b>FSRS update</p>
<svg class="hm-pic" viewBox="0 0 96 48" aria-hidden="true"><path class="ax" d="M6 2v42h86"/><path class="tg" d="M6 14h86"/><path class="c0" d="M6 4C12 16 22 32 92 40"/><path class="c1" d="M6 4C34 8 64 22 92 30"/><circle class="pd" cx="12" cy="14" r="2.5"/><circle class="pt" cx="46" cy="14" r="2.5"/><path class="dr" d="M12 14v30M46 14v30"/></svg>
<h3>Update the line's memory</h3>
<p>FSRS turns the grade into the line's new stability and difficulty. Its recall means one move; a line's pass chance follows from its length.</p>
<p class="hm-go"><a href="fsrs-memory.html">How FSRS models memory</a> · <a href="move-recall.html">Per-move recall</a></p></div>
<div class="hm-node n5"><p class="hm-k"><b>5</b>Next due line</p>
<svg class="hm-pic" viewBox="0 0 96 48" aria-hidden="true"><path class="tg" d="M70 2v44"/><path class="bar" d="M6 8h80M6 20h76"/><path class="bar due" d="M6 32h58"/><path class="bar" d="M6 44h50"/></svg>
<h3>Pick the next due line</h3>
<p>A line is due when its pass chance falls to 0.9; starting a review opens the opening with the most due lines, with the line most likely to fail first.</p>
<p class="hm-go"><a href="move-recall.html">Per-move recall</a> · <a href="system-architecture.html">How the app is built</a></p></div>
<p class="hm-back">Back to step 2 for the next due line.</p>
<div class="hm-up" aria-hidden="true"><span>21 weights, read at start</span></div>
<div class="hm-off">
<p class="hm-off-h">Offline, before the app runs · simulated players only · the running app never trains</p>
<div class="hm-node o1"><p class="hm-k"><b>A</b>Simulate</p>
<svg class="hm-pic" viewBox="0 0 96 32" aria-hidden="true"><path class="pp" d="M10 30a8 8 0 0 1 16 0M38 30a8 8 0 0 1 16 0M66 30a8 8 0 0 1 16 0"/><circle class="pp" cx="18" cy="12" r="5"/><circle class="pp" cx="46" cy="12" r="5"/><circle class="pp" cx="74" cy="12" r="5"/></svg>
<h3>Synthetic players</h3>
<p>Simulated players practise with a hidden memory, because no human practice history exists yet.</p>
<p class="hm-go"><a href="synthetic-clients.html">Synthetic players</a></p></div>
<div class="hm-node o2"><p class="hm-k"><b>B</b>Record</p>
<svg class="hm-pic" viewBox="0 0 96 32" aria-hidden="true"><path class="ln" d="M6 4h52M6 12h52M6 20h52M6 28h52"/><path class="hd" d="M70 4h20M70 12h20M70 20h20M70 28h20"/></svg>
<h3>One row per review</h3>
<p>Each review writes a row any app could record; the hidden truth is kept apart, for scoring only.</p>
<p class="hm-go"><a href="review-dataset.html">Simulated review dataset</a></p></div>
<div class="hm-node o3"><p class="hm-k"><b>C</b>Fit</p>
<svg class="hm-pic" viewBox="0 0 96 32" aria-hidden="true"><path class="ax" d="M6 2v28h86"/><path class="c1" d="M8 4C20 22 34 26 90 26"/><circle class="pt" cx="86" cy="26" r="2.5"/></svg>
<h3>Fit the FSRS weights</h3>
<p>The fit sees some players' reviews; its scores come from players whose reviews never touched the weights.</p>
<p class="hm-go"><a href="fsrs-training.html">Fitting FSRS weights</a></p></div>
<div class="hm-node o4"><p class="hm-k"><b>D</b>Ship</p>
<svg class="hm-pic" viewBox="0 0 96 32" aria-hidden="true"><path class="fl" d="M30 2h28l8 8v20H30z"/><path class="wt" d="M35 13v4M39 13v4M43 13v4M47 13v4M51 13v4M55 13v4M59 13v4M35 20v4M39 20v4M43 20v4M47 20v4M51 20v4M55 20v4M59 20v4M35 27v1M39 27v1M43 27v1M47 27v1M51 27v1M55 27v1M59 27v1"/></svg>
<h3>One weights file</h3>
<p>The app reads 21 weights from one file when it starts, and step 4 uses them.</p>
<p class="hm-go"><a href="system-architecture.html#live-demo">How the app is built</a></p></div>
<p class="hm-off-note">Every fitted result so far comes from simulated players.</p>
</div>
</div>
<figcaption id="fig-loop-cap"><b>Figure 1.</b> The practice loop. A player studies a batch of lines in three sessions (step 1); from then on each Repeating review is graded, the grade updates the line's FSRS memory, and the planner picks the next due line (steps 2 to 5). The band below is offline work: simulated players supply review histories, and the FSRS weights fitted on them reach the app as one file (A to D). Each step links the page that explains it. The drawings are schematic.</figcaption>
</figure>

<div class="hm-state" aria-labelledby="state-title">
<p class="hm-state-h" id="state-title">Where it stands <span>summary of <a href="direction.html">What comes next</a>, written 2026-11-25, scheduling updated 2026-12-07, grading 2026-12-09; that page and its records own the status</span></p>
<div class="hm-state-row">
<div class="hm-st is-dec"><p class="hm-st-k">Decided</p><p>How a review is graded (step 3), revised on 2026-12-09 to reviews without hints. FSRS recall means one move, and a line is due when its pass chance falls to 0.9 (steps 4 and 5).</p></div>
<div class="hm-st is-imp"><p class="hm-st-k">Implemented</p><p>The grading rule, in the app and the simulator. Per-move recall, in the simulator and training; the app loads per-move weights and, since 2026-12-07, makes a line due when its pass chance falls to 0.9 and shows that chance. Since 2026-12-09 the app's Repeating shows no hints; it also lets a player choose the line, and whether that stays is open.</p></div>
<div class="hm-st is-ppl"><p class="hm-st-k">Checked on people</p><p>Nothing yet. The grading time bands are starting values, and every fitted result comes from simulated players.</p></div>
</div>
</div>
</section>

<section class="hm-sec" id="pages" aria-labelledby="pages-title">
<h2 id="pages-title">Read the site in this order</h2>
<p class="hm-sec-lead">Eleven pages explain the app, the memory model, and the simulator with its fitting; three studies test the model on simulated players; one supporting page and the open work close the site.</p>

<section class="map-group hm-group" data-group="The app" aria-labelledby="g-app">
<h3 class="hm-group-h" id="g-app">The app <span>5 pages</span></h3>
<div class="hm-cards c2">
<a class="hm-card" href="learning-why.html"><span class="hm-n">1</span><strong>Learning and Repeating</strong><span class="hm-t">Learning shows you the move; Repeating asks you to recall it.</span><span class="hm-step">loop steps 1–2</span></a>
<a class="hm-card" href="system-architecture.html"><span class="hm-n">2</span><strong>How the app is built</strong><span class="hm-t">A React app talks to one Flask process, which checks moves, calls Py-FSRS and alone writes the SQLite file.</span><span class="hm-step">loop steps 2–5 · offline D</span></a>
<a class="hm-card" href="opening-catalog.html"><span class="hm-n">3</span><strong>The catalog</strong><span class="hm-t">101 openings with 1,466 lines to learn, most of them 5 to 8 of your own moves long.</span><span class="hm-step">loop step 1</span></a>
<a class="hm-card" href="catalog-shaping.html"><span class="hm-n">4</span><strong>How the catalog was made</strong><span class="hm-t">Sixteen rules turn a public list of 3,865 named lines into the catalog that the app and the simulator read.</span><span class="hm-step">loop step 1</span></a>
<a class="hm-card" href="database.html"><span class="hm-n">5</span><strong>Database design</strong><span class="hm-t">One SQLite file holds the shared openings and each player's practice, and keeps the practice when the catalog changes.</span><span class="hm-step">loop steps 1–5</span></a>
</div>
</section>

<section class="map-group hm-group" data-group="Memory and scheduling" aria-labelledby="g-mem">
<h3 class="hm-group-h" id="g-mem">Memory and scheduling <span>3 pages</span></h3>
<div class="hm-cards c3">
<a class="hm-card" href="fsrs-memory.html"><span class="hm-n">6</span><strong>How FSRS models memory</strong><span class="hm-t">Recall falls along one curve, and stability is the day it reaches 90%.</span><span class="hm-step">loop step 4</span></a>
<a class="hm-card" href="move-recall.html"><span class="hm-n">7</span><strong>Per-move recall and line pass chance</strong><span class="hm-t">A line's pass chance follows from the recall of one move and the line's length.</span><span class="hm-step">loop steps 4–5</span></a>
<a class="hm-card" href="session-grading.html"><span class="hm-n">8</span><strong>Grading a review</strong><span class="hm-t">Mistakes decide first; only below the limit does time pick the grade.</span><span class="hm-step">loop step 3</span></a>
</div>
</section>

<section class="map-group hm-group" data-group="Simulator and training" aria-labelledby="g-sim">
<h3 class="hm-group-h" id="g-sim">Simulator and training <span>3 pages</span></h3>
<div class="hm-cards c3">
<a class="hm-card" href="synthetic-clients.html"><span class="hm-n">9</span><strong>Synthetic players</strong><span class="hm-t">A simulated player is fixed traits plus a hidden memory; the trainer sees only its session rows.</span><span class="hm-step">offline A</span></a>
<a class="hm-card" href="review-dataset.html"><span class="hm-n">10</span><strong>Simulated review dataset</strong><span class="hm-t">Each review writes a row any app could record, and a hidden row only the simulator knows.</span><span class="hm-step">offline B</span></a>
<a class="hm-card" href="fsrs-training.html"><span class="hm-n">11</span><strong>Fitting FSRS weights</strong><span class="hm-t">Weights are fitted offline; the app only reads them from one file and schedules.</span><span class="hm-step">offline C</span></a>
</div>
</section>

<section class="map-group hm-group" id="studies" data-group="Studies" aria-labelledby="g-stud">
<h3 class="hm-group-h" id="g-stud">Studies <span>3 pages · simulated players only</span></h3>
<div class="hm-cards c3">
<a class="hm-card hm-study" href="study-multiplicative-memory.html"><span class="hm-n">12</span><strong>Fitting on multiplicative memory</strong><span class="hm-date">2026-11-13</span><span class="hm-t">Fitting on pass/fail halves FSRS-6's error against the hidden chance, but both fits call long-lived lines due a median of 45–47 days early.</span><span class="hm-scope">Simulated players whose memory is multiplicative, not FSRS.</span></a>
<a class="hm-card hm-study" href="study-fsrs-memory.html"><span class="hm-n">13</span><strong>Fitting on FSRS memory</strong><span class="hm-date">2026-11-14</span><span class="hm-t">A pass/fail fit closes 86% of the log-loss gap between the default weights and a perfect predictor.</span><span class="hm-scope">Simulated players who forget the way FSRS-6 says: an optimistic best case.</span></a>
<a class="hm-card hm-study" href="study-move-recall.html"><span class="hm-n">14</span><strong>Line-level or per-move recall</strong><span class="hm-date">2026-11-16</span><span class="hm-t">Per-move FSRS closes 80–81% of the gap to a perfect predictor, line-level FSRS 33–34%; the two per-move training targets tie.</span><span class="hm-scope">Simulated players under the decided grading rule.</span></a>
</div>
</section>

<div class="hm-pair">
<section class="map-group hm-group" data-group="Supporting" aria-labelledby="g-supp">
<h3 class="hm-group-h" id="g-supp">Supporting <span>1 page</span></h3>
<div class="hm-cards">
<a class="hm-card" href="weight-space-programming.html"><span class="hm-n">15</span><strong>Weight-space programming</strong><span class="hm-t">Writing a network's weights by reasoning instead of training. Tempo has implemented and tested nothing; the concept is a proposal for discussion.</span></a>
</div>
</section>
<section class="map-group hm-group" data-group="Direction" aria-labelledby="g-dir">
<h3 class="hm-group-h" id="g-dir">Direction <span>1 page · open work</span></h3>
<div class="hm-cards">
<a class="hm-card" href="direction.html"><span class="hm-n">16</span><strong>What comes next</strong><span class="hm-t">The decided rules are in the simulator, the app or both; none has been checked on people. Each open direction says what would settle it.</span></a>
</div>
</section>
</div>
</section>
</div>
