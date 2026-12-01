+++
title = "Learning: proposed redesign"
slug = "learning-redesign"
description = "A proposal pending team confirmation: Learning teaches an opening in batches of lines prepared by popularity and studies each batch in three sessions on different days."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
math = true
+++

# Learning: proposed redesign

<section class="card" id="proposal">

## Learning becomes studying an opening in batches, over several days

<p class="bs-lead">Proposed on 2026-11-30 and pending team confirmation: you learn an opening in batches of lines, prepared from how often games reach each position, and study each batch in three sessions on different days before its lines go to Repeating.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>Nothing on this page is decided or built.</strong> It records a design agreed in a discussion on 2026-11-30 so that the team can confirm, change or reject it. The app today works as <a href="learning-and-repeating.html">Learning and Repeating</a> describes; until the team confirms, the settled rules in <a href="docs.project_context.md.html#4-the-two-modes">project context, section 4</a> stay in force. <a href="repeating-redesign.html">Repeating: proposed redesign</a> is the companion page.</p></div>

The redesign starts from one observation: Learning is **studying** and Repeating is a **recurring exam** that keeps the memory over time. Today a single pass with arrows counts as learned, so a line reaches Repeating before its memory is strong. <a href="#fig-journey">Figure 1</a> shows the proposed path of an opening from the first batch to its reviews; this page covers steps 1–3, and [Repeating: proposed redesign](repeating-redesign.html) covers steps 4–5.

<figure id="fig-journey">
<ol class="lx-journey">
<li><span class="lx-step">1</span><b>Choose an opening and your side</b><small>The opening's usual side is preselected; the other side is a separate repertoire.</small></li>
<li><span class="lx-step">2</span><b>Adjust the prepared batch</b><small>The main line and the opponent's most common deviations, up to 12–15 of your own moves, shown on the opening's graph.</small></li>
<li><span class="lx-step">3</span><b>Study it in three sessions</b><small>On three different days within four days; help fades from arrows to none.</small></li>
<li><span class="lx-step is-exam">4</span><b>Its lines enter Repeating</b><small>The batch ends here. Each line now has its own memory state and due date.</small></li>
<li><span class="lx-step is-exam">5</span><b>Review each line when it is due</b><small>No hints during the review; corrections after it.</small></li>
</ol>
<div class="lx-loop"><span>↺</span><p><strong>A line that fails two reviews in a row</strong> goes back to Learning for one short study session, then returns to Repeating.</p></div>
<figcaption><strong>Figure 1.</strong> The proposed journey of one batch. Steps 1–3 are Learning, steps 4–5 are Repeating; the loop below is the way back for a line that is forgotten. Source: this page; the decisions behind each step are in the chapters that follow.</figcaption>
</figure>

[How the opening is built from the main line](#batches), the [rules](#rules) that keep batches learnable and [how we suggest batches](#order) come first, then [why we choose batches by popularity](#why-popularity), [when a batch can start](#when) and [how it is studied](#study). The last chapters cover [your side](#sides) and [what is still open](#open).

</section>

<section class="card" id="batches">

## Building the opening, starting with the main line

<p class="bs-lead">Your first batch is the opening's main line with a few of the variations that leave it most often; every later batch grows the opening outward from that main line, because it is the part of the opening you will meet most.</p>

You no longer learn one line at a time. A **batch** groups lines of one opening that you study together. The first one gives you a line you can play in a real game: the **main line**, the moves played most often, plus the **variations** that stray from it most often. After that, the opening is built out from the main line, one batch at a time, always adding next the variation that comes up in the most games. [How we suggest batches](#order) shows the order step by step.

<a href="#fig-graph">Figure 2</a> shows the opening as Learning would draw it: one dot per named line from the catalog, the shared start on the left and the variations branching to the right. A small label under each line says **on which move it branches off** and **who chooses there**. Where White chooses, you can prepare for every option. Where you choose, you keep one move and the other options grey out.

<figure id="fig-graph">
<div class="lx-graph-wrap"><svg class="lx-graph" viewBox="0 0 1215 730" role="img" aria-labelledby="fig-graph-t"><title id="fig-graph-t">Alekhine Defense catalog lines as a graph of named lines, with the move and the side that chooses at each branch</title><path class="lx-e" d="M250 360C376 360 354 70 480 70"/><path class="lx-e" d="M250 360C376 360 354 200 480 200"/><path class="lx-e" d="M250 360C376 360 354 430 480 430"/><path class="lx-e" d="M250 360C376 360 354 690 480 690"/><path class="lx-e" d="M480 200C640 200 610 150 770 150"/><path class="lx-e" d="M480 200C640 200 610 232 770 232"/><path class="lx-e is-off" d="M480 430C640 430 610 318 770 318"/><path class="lx-e is-off" d="M480 430C640 430 610 372 770 372"/><path class="lx-e is-off" d="M480 430C640 430 610 426 770 426"/><path class="lx-e is-off" d="M480 430C640 430 610 480 770 480"/><path class="lx-e" d="M480 430C640 430 610 534 770 534"/><path class="lx-e" d="M480 430C640 430 610 622 770 622"/><path class="lx-e" d="M770 622C891 622 869 622 990 622"/><circle class="lx-d is-head" cx="250" cy="360" r="10"/><text class="lx-t-name" x="226" y="320" text-anchor="end">Alekhine Defense</text><text class="lx-t-moves" x="226" y="352" text-anchor="end">1.e4 Nf6 2.e5 Nd5</text><text class="lx-t-moves" x="226" y="378" text-anchor="end">3.d4 d6 4.c4</text><text class="lx-t-sub" x="226" y="404" text-anchor="end">heading · 7 plies</text><circle class="lx-d is-leaf" cx="480" cy="70" r="10"/><text class="lx-t-name" x="502" y="72">Hunt <tspan class="lx-t-pl">9 plies</tspan></text><text class="lx-t-sub" x="502" y="94">on move 5 · White’s choice</text><circle class="lx-d is-head" cx="480" cy="200" r="10"/><text class="lx-t-name" x="466" y="162">Exchange <tspan class="lx-t-pl">9 plies</tspan></text><text class="lx-t-sub" x="466" y="183">on move 5 · White’s choice</text><circle class="lx-d is-head" cx="480" cy="430" r="10"/><text class="lx-t-name" x="466" y="392">Four Pawns Attack <tspan class="lx-t-pl">9 plies</tspan></text><text class="lx-t-sub" x="466" y="413">on move 5 · White’s choice</text><circle class="lx-d is-leaf" cx="480" cy="690" r="10"/><text class="lx-t-name" x="502" y="692">Modern, Alekhine Gambit <tspan class="lx-t-pl">11 plies</tspan></text><text class="lx-t-sub" x="502" y="714">on move 5 · White’s choice</text><circle class="lx-d is-leaf" cx="770" cy="150" r="10"/><text class="lx-t-name" x="792" y="152">Voronezh <tspan class="lx-t-pl">17 plies</tspan></text><text class="lx-t-sub" x="792" y="174">on move 7 · White’s choice</text><circle class="lx-d is-leaf" cx="770" cy="232" r="10"/><text class="lx-t-name" x="792" y="234">Karpov <tspan class="lx-t-pl">21 plies</tspan></text><text class="lx-t-sub" x="792" y="256">on move 7 · White’s choice</text><circle class="lx-d is-off" cx="770" cy="318" r="10"/><text class="lx-t-name is-off" x="792" y="320">Trifunovic <tspan class="lx-t-pl">10 plies</tspan></text><text class="lx-t-sub is-off" x="792" y="342">on move 5 · your choice</text><circle class="lx-d is-off" cx="770" cy="372" r="10"/><text class="lx-t-name is-off" x="792" y="374">Fianchetto <tspan class="lx-t-pl">10 plies</tspan></text><text class="lx-t-sub is-off" x="792" y="396">on move 5 · your choice</text><circle class="lx-d is-off" cx="770" cy="426" r="10"/><text class="lx-t-name is-off" x="792" y="428">Cambridge Gambit <tspan class="lx-t-pl">10 plies</tspan></text><text class="lx-t-sub is-off" x="792" y="450">on move 5 · your choice</text><circle class="lx-d is-off" cx="770" cy="480" r="10"/><text class="lx-t-name is-off" x="792" y="482">Korchnoi <tspan class="lx-t-pl">20 plies</tspan></text><text class="lx-t-sub is-off" x="792" y="504">on move 6 · your choice</text><circle class="lx-d is-leaf" cx="770" cy="534" r="10"/><text class="lx-t-name" x="792" y="536">Ilyin-Zhenevsky <tspan class="lx-t-pl">17 plies</tspan></text><text class="lx-t-sub" x="792" y="558">on move 7 · White’s choice</text><circle class="lx-d is-head" cx="770" cy="622" r="10"/><text class="lx-t-name" x="756" y="584">Main Line <tspan class="lx-t-pl">13 plies</tspan></text><text class="lx-t-sub" x="756" y="605">on move 7 · White’s choice</text><circle class="lx-d is-leaf" cx="990" cy="622" r="10"/><text class="lx-t-name" x="1012" y="624">Tartakower <tspan class="lx-t-pl">22 plies</tspan></text><text class="lx-t-sub" x="1012" y="646">extends the Main Line</text></svg>


</div>
<div class="lx-legend" aria-hidden="true"><span><i class="lx-key is-leaf"></i>a line you can learn</span><span><i class="lx-key is-head"></i>a heading, extended by longer lines</span><span><i class="lx-key is-off"></i>your other choice, not kept</span></div>
<figcaption><strong>Figure 2.</strong> The Alekhine Defense played as Black. At move 5 White has four ways to go on, and you can be ready for all of them. After the Four Pawns Attack the choice on move 5 and move 6 is yours: in this example you keep <code>5...dxe5</code> and <code>6...Nc6</code>, so Trifunovic, Fianchetto, Cambridge Gambit and Korchnoi grey out. Names are shortened: "Voronezh" is the catalog's Exchange Variation, Voronezh Variation, and so on. Names, plies and branch moves are the catalog lines of the Alekhine Defense family; which moves are kept is an example of a player's choice. Source: <a href="opening-catalog.html">opening catalog</a>, lines 982–996.</figcaption>
</figure>

**The graph in Learning.** Each opening is shown this way. It marks the lines you have learned, highlights the batch prepared next, and is where you adjust that batch.

**Size.** A batch holds at most **12–15 new moves of your own**; moves you already know from shared starts and the opponent's moves do not count. The catalog's 1,889 learnable lines have a median of 11 plies, about five or six of your own moves, and lines in one batch share their start, so the cap fits the main line with two or three variations. The cap is a **tunable starting value**. Memory research gives no number for chess: working memory holds about [three to five chunks](https://doi.org/10.1017/S0140525X01003922), and spaced-repetition tools such as [Anki](https://docs.ankiweb.net/deck-options.html) warn that each new item adds reviews on the following days. Before players use it, the simulator should estimate the daily review load each cap creates; real players are the final test.

</section>

<section class="card" id="rules">

## Four rules keep exactly one answer in every position you can meet

<p class="bs-lead">You may change the prepared batch, but only within four rules: one move at each of your turns, any number of the opponent's moves, no gaps, and the cap.</p>

<div class="bs-checks lx-rules">
<div class="bs-check"><span class="bs-badge bs-ok">Rule 1</span><h3>One move at each of your turns</h3><p>After <code>5.f4</code> you keep <code>5...dxe5</code>, <code>5...g6</code>, <code>5...g5</code> or <code>5...Bf5</code>. Keeping one greys out the others and every line below them. Two answers in one position would conflict in a review.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 2</span><h3>Any number of the opponent's moves</h3><p>After <code>4...Nb6</code> you may cover <code>5.exd6</code>, <code>5.f4</code>, <code>5.c5</code> and <code>5.Nf3</code>. Each leads to a different position with its own single answer, so rule 1 still holds.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 3</span><h3>No gaps</h3><p>A line can be added only when the moves leading to it are learned or in the same batch. Tartakower stays locked until the Main Line's moves are covered.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 4</span><h3>The cap</h3><p>When the batch reaches 12–15 new moves of your own, the remaining branches grey out for the next batch.</p></div>
</div>

Rules 1 and 2 work together: every position you can reach in the batch has exactly one correct move, which is also what lets Repeating grade you. Rules 1 and 3 always hold, because breaking them makes a batch impossible to learn or to review. The cap of rule 4 is a setting.

</section>

<section class="card" id="order">

## How we suggest batches

<p class="bs-lead">Start with the main line; then always add the variation that comes up in the most of your games, first the variations of the main line itself and then the rest of the opening, until the batch is full.</p>

1. **Batch 1 starts with the main line:** at every move take the move played most often.
2. **Then grow from the main line.** For every variation you are not ready for yet, count how often your games get there: multiply the shares of the opponent's moves on the way. Your own moves do not lower it, because you always play them. Add the variation with the highest share first, then the next, until the batch is full.
3. **Main line's variations first.** While a variation of the main line is reached in at least 5% of your games, those come first. After that, every variation of the opening competes.

<a href="#fig-example">Figure 3</a> works this through for the Caro-Kann played as Black, with a cap of 5 of your own moves instead of 12–15 to keep it small. The shares are real counts from one game database.

<figure id="fig-example">
<div class="bs-grid g2 lx-example">
<div>
<div class="lx-grid-wrap" role="region" aria-label="Shares of the Caro-Kann example" tabindex="0"><table class="lx-shares">
<thead><tr><th>Batch · White's move</th><th>Share there</th><th>Your games that reach it</th><th>Your new moves</th></tr></thead>
<tbody>
<tr class="is-b1"><td>① <code>2.d4</code> then <code>3.e5</code></td><td>79.2% · 29.9%</td><td>79.2% × 29.9% = 23.7%</td><td>main line: 3</td></tr>
<tr class="is-b1"><td>① <code>3.Nc3</code></td><td>29.3%</td><td>79.2% × 29.3% = 23.2%</td><td>2</td></tr>
<tr class="is-b2"><td>② <code>3.exd5</code></td><td>26.5%</td><td>79.2% × 26.5% = 21.0%</td><td>1</td></tr>
<tr class="is-b2"><td>② <code>3.Nd2</code></td><td>12.6%</td><td>79.2% × 12.6% = 10.0%</td><td>2</td></tr>
<tr class="is-b2"><td>② <code>2.Nc3</code></td><td>7.7%</td><td>7.7%</td><td>1</td></tr>
<tr class="is-b2"><td>② <code>2.Nf3</code></td><td>4.8%</td><td>4.8%</td><td>1</td></tr>
<tr class="is-b3"><td>③ <code>2.c4</code></td><td>4.1%</td><td>4.1%</td><td>1</td></tr>
</tbody>
</table></div>
</div>
<div>
<pre class="lx-tree-text" aria-label="Caro-Kann tree with batch numbers">1.e4 c6 ①
├─ 2.d4 d5 ①
│  ├─ 3.e5 Bf5 ① main line
│  ├─ 3.Nc3 dxe4
│  │  4.Nxe4 Bf5 ①
│  ├─ 3.exd5 cxd5 ②
│  └─ 3.Nd2 dxe4
│     4.Nxe4 Bf5 ②
├─ 2.Nc3 d5 ②
├─ 2.Nf3 d5 ②
└─ 2.c4 d5 ③</pre>
</div>
</div>
<figcaption><strong>Figure 3.</strong> Batch ① is the main line, <code>c6</code>, <code>d5</code> and <code>Bf5</code>, plus the Classical <code>3.Nc3</code>, reached almost as often: 5 of your moves. Batch ② adds the next most-reached variations: <code>3.exd5</code> and <code>3.Nd2</code> from the main line, then White's second-move alternatives <code>2.Nc3</code> and <code>2.Nf3</code>. Batch ③ takes what is left. Shares are counts of the <a href="https://www.365chess.com/eco/B10_Caro-Kann_defence">365chess.com</a> database, read on 2026-12-01: after <code>1.e4 c6</code>, 2.d4 116,829, 2.Nc3 11,413, 2.Nf3 7,037 and 2.c4 6,018 of 147,559 games; after <code>2.d4 d5</code>, 3.e5 33,884, 3.Nc3 33,255, 3.exd5 30,044 and 3.Nd2 14,267 of 113,391. That database mixes games of all levels; the app will use the data team's counts, and longer lines.</figcaption>
</figure>

The order mixes depths: <code>3.exd5</code> on move 3 comes before <code>2.Nc3</code> on move 2, because more of your games reach it. Every such variation hangs off moves you already know, so nothing has a gap in front of it, and each review of it also repeats the main line it starts from. In the app the main line and the shares come from the data team's game counts for every position of the catalog; [what is open](#open) lists it.

| Order | What happens | Why it is not proposed |
|---|---|---|
| Finish the main line's whole branch first | Deep moves of the main line come before common early variations | A deep main-line move can be reached in a few percent of games while an early variation is reached in many; the branch can hold dozens of lines (235 of the catalog's 293 Sicilian lines start with `2.Nf3`) |
| Cover every move number before the next | Many short starts, no line deep enough to reach a playable middlegame | Spends the cap on moves that are common at their move number but rarely reached overall |

</section>

<section class="card" id="why-popularity">

## Why we are choosing batches by popularity

<p class="bs-lead">The app prepares each batch from how often real games reach each position, and you adjust it within the rules, instead of picking lines freely: free choice tends to pick your own alternatives and too many lines.</p>

Learning in the app today lets you pick any line. For batches, three ways of choosing were compared; the grid below scores each against what a batch must do.

<figure id="fig-choice">
<div class="lx-grid-wrap" role="region" aria-label="Comparison of ways to choose a batch" tabindex="0">
<table class="lx-grid">
<thead><tr><th>What a batch must do</th><th class="is-chosen">Popularity, adjusted within the rules (proposed)</th><th>Free choice</th><th>Popularity at your rating</th></tr></thead>
<tbody>
<tr><td>Prepare for what you will actually face</td><td class="is-yes">Yes: the most-reached positions first</td><td class="is-no">Only if you already know your opponents</td><td class="is-yes">Yes, closest to your games</td></tr>
<tr><td>Avoid two answers in one position</td><td class="is-yes">Rule 1 is built in</td><td class="is-no">Players tend to pick famous names, often their own alternatives</td><td class="is-yes">Yes</td></tr>
<tr><td>Keep the review load in check</td><td class="is-yes">The cap applies</td><td class="is-no">Players tend to pick too much at once</td><td class="is-yes">The cap applies</td></tr>
<tr><td>Work for a beginner with no history</td><td class="is-yes">Yes</td><td class="is-part">Only with outside help</td><td class="is-yes">Yes</td></tr>
<tr><td>Work with data the project can get</td><td class="is-yes">Game counts per position</td><td class="is-yes">Needs no data</td><td class="is-part">Counts split by rating band</td></tr>
</tbody>
</table>
</div>
<figcaption><strong>Figure 4.</strong> Each column is one way of choosing a batch and each row one requirement. Free choice fails three of them. Popularity at your rating is the proposed later improvement, once counts by rating band exist. Source: this proposal.</figcaption>
</figure>

**Verdict:** the app prepares each batch from general popularity, over all ratings. You keep control: you can swap your own move at any turn, add or drop opponent branches, and stop at any time, but always within the [four rules](#rules). Ranking by rating band is a later improvement.

</section>

<section class="card" id="when">

## You decide when to continue an opening; the app prepares the next batch and suggests nothing

<p class="bs-lead">The next batch of each opening is ready whenever you want it, but a new batch waits until the current one has finished studying, at most three openings are in study at once, and overdue reviews hold back new batches of their own opening.</p>

<div class="bs-grid g3 lx-gates">
<div class="lx-gate"><span class="lx-gate-k">Per opening</span><b>One batch in study at a time</b><p>A new batch of the Sicilian waits until the current Sicilian batch has finished its three study sessions and entered Repeating.</p></div>
<div class="lx-gate"><span class="lx-gate-k">Across openings</span><b>At most 3 openings in study</b><p>Openings whose lines are all in Repeating do not count: five openings in review and three in study is allowed. The limit may change after the team discussion.</p></div>
<div class="lx-gate"><span class="lx-gate-k">Overdue reviews</span><b>Block only their own opening</b><p>With Sicilian reviews overdue, no new Sicilian batch starts; the Italian Game is not affected. A new batch would build on a memory that is fading.</p></div>
</div>

The app does not prompt you to learn more. When you open an opening, its next batch is prepared and highlighted on the graph; you start it when you choose.

</section>

<section class="card" id="study">

## A batch is studied in three sessions on different days, and the help fades within the first

<p class="bs-lead">Session 1 shows the new moves, then lets you play them with help only after a mistake, then without help; sessions 2 and 3 are recall without help, on two later days within four days.</p>

<figure id="fig-study">
<div class="lx-days">
<div class="lx-day"><span class="lx-day-k">Day 0 · session 1</span>
<ol class="lx-phases">
<li><b>Show</b><small>Arrows on every new move, starting where each line leaves what you know, with the split pointed out: "here White plays <code>3.Nc3</code>, not <code>3.e5</code>".</small></li>
<li><b>Fading help</b><small>You play the lines. No arrow at first; it appears after a wrong move or when you ask.</small></li>
<li><b>Recall without help</b><small>The app plays the opponent and brings up every line. A line you miss comes back later in the session. Done when each line is right once.</small></li>
</ol></div>
<div class="lx-day"><span class="lx-day-k">A later day · session 2</span><ol class="lx-phases"><li><b>Recall without help</b><small>A mistake shows the right move and the line comes back later. Done when each line is right once.</small></li></ol></div>
<div class="lx-day"><span class="lx-day-k">Another day · session 3</span><ol class="lx-phases"><li><b>Recall without help</b><small>As session 2. Then the batch has finished studying and its lines enter Repeating.</small></li></ol></div>
</div>
<figcaption><strong>Figure 5.</strong> The three study sessions of one batch, on three different days within four days counted from session 1 as day 0. Only session 1 shows moves; sessions 2 and 3 test recall. Source: this proposal.</figcaption>
</figure>

<a href="#fig-study">Figure 5</a> follows three findings of memory research. Recalling builds memory more than reading again: in [Karpicke and Roediger (2008)](https://doi.org/10.1126/science.1152408), dropping recalled items from further testing hurt long-term retention. Too much guidance makes learners depend on it, the [guidance hypothesis](https://doi.org/10.1080/02701367.1994.10607635) of motor learning, so the arrow fades. Studying again on later days, [successive relearning](https://doi.org/10.1177/09637214221100484), keeps more than one long session, and a high bar in the first session gains little once relearning follows; so each session asks for one correct recall per line.

**Where a line starts.** In a session the first line starts from move 1, as in a game. Each next line starts from the last position it shares with a line you have just played, so a shared move is played once per session. In the show step a line starts where it leaves what you know.

**The schedule is lenient.** Days 0, 1 and 3, days 0, 2 and 3, or days 0, 1 and 2 all fit; two sessions on the same day do not count as two. You may practise a batch as often as you like, and every attempt is saved to the practice record, but only one session per day counts. After a pause, the sessions already done still count and the remaining ones get a new four-day window from the day you return. Three sessions and four days are starting values to tune after testing.

**Memory state.** Study sessions do not feed FSRS: the first Repeating review of a line sets its starting stability and difficulty, as the first review does today. Whether study results should set those starting values instead is an open question for the ML work; saving every study attempt keeps that question answerable.

</section>

<section class="card" id="sides">

## You choose your side when you start an opening; the other side is a separate repertoire

<p class="bs-lead">The app preselects the side that chooses the opening, such as Black for the Sicilian; choosing the other side turns the opponent's alternatives into the branches you prepare for.</p>

<div class="bs-grid g2">
<div class="bs-part bs-teal"><h3>Sicilian as Black: you play it</h3><p><strong>Your moves:</strong> Black's. You keep one of the Najdorf, the Dragon or the Sveshnikov; the others grey out.</p><p><strong>Branches you prepare for:</strong> White's choices, such as <code>2.Nf3</code>, <code>2.c3</code> or <code>2.Nc3</code>.</p></div>
<div class="bs-part bs-blue"><h3>Sicilian as White: you face it</h3><p><strong>Your moves:</strong> White's. At each of White's turns you keep one move, such as <code>6.Be3</code> or <code>6.Bg5</code>.</p><p><strong>Branches you prepare for:</strong> Black's choices, so the Najdorf, the Dragon and the Sveshnikov are all branches you may add.</p></div>
</div>

The batch rules and the ranking work the same from either side, and one set of game counts serves both. The two sides are two repertoires with separate memories, so each learned line is saved with its side, and each side counts as one opening toward the limit of three in study. The side is chosen once, when you start the opening; you do not switch inside a repertoire.

**Delivered in two steps.** Step 1 builds batches, study sessions, the graph and the new Repeating with the opening's usual side, but treats the side as an input everywhere: it is saved with each line, passed to the batch builder, and the graph marks "your move" and "opponent's move" rather than White and Black. Step 2 adds the side choice and shows the two repertoires apart.

</section>

<section class="card" id="open">

## Learning's numbers are starting values, and three pieces of work belong to other parts of the team

<p class="bs-lead">The cap, the 5% threshold, the three sessions in four days and the three openings in study are all tunable; game counts, the review load of each cap and one detail of filling a batch are still open.</p>

<div class="bs-specs">
<div><span class="bs-label">New own moves per batch</span><b>12–15</b></div>
<div><span class="bs-label">Main-branch threshold</span><b>5%<small> of games</small></b></div>
<div><span class="bs-label">Study sessions</span><b>3<small> in 4 days</small></b></div>
<div><span class="bs-label">Openings in study</span><b>3<small> at once</small></b></div>
</div>

<div class="bs-board lx-board">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Team confirmation</b><span>This page and its companion are a proposal. Once confirmed, the project context, the App &amp; Practice record and an implementation plan are updated before any building starts.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Game counts per position</b><span>For the data team: games reaching every position of the catalog tree, matched by move sequence over all ratings. Leaving out bullet games is suggested, not decided.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Review load of each cap</b><span>For the simulator: the daily reviews that a cap of 12, 15 or other values creates.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Filling a batch to the cap</b><span>When the next candidate does not fit, the batch stops rather than skipping to a smaller one further down. Suggested, not yet agreed.</span></div>
</div>

One recorded decision would change once this is confirmed: the first review on the next day, whose role study sessions 2 and 3 take over for new batches ([first-review timing](docs.open.first-review-timing.md.html)). What changes in Repeating is on [its page](repeating-redesign.html#changes).

</section>
