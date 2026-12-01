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

## This is a proposal: Learning becomes studying an opening in batches, over several days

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

The [batches](#batches), the [rules](#rules) that keep them learnable and the [order](#order) in which they are prepared come first, then [why popularity prepares them](#why-popularity), [when a batch can start](#when) and [how it is studied](#study). The last chapters cover [your side](#sides) and [what is still open](#open).

</section>

<section class="card" id="batches">

## A batch is the main line plus the opponent's most common deviations, up to 12–15 of your own moves

<p class="bs-lead">You no longer learn one line at a time: a batch groups the lines of one opening that you study together, and its size is counted in the moves you must remember, not in lines.</p>

Reviews will be organised by opening, so Learning should give you enough of an opening to use in a real game: the **main line** and the **deviations** your opponents play most often. Only the opponent's choices create branches. Wherever it is your turn, the batch holds one move, because in a game you decide that move yourself.

<a href="#fig-tree">Figure 2</a> shows real catalog lines of the Alekhine Defense, played as Black, drawn one move at a time. After <code>4...Nb6</code> White has four moves in the catalog, and you can be ready for all of them. After <code>5.f4</code> it is your turn, and the catalog offers four answers; you keep one and the other three grey out.

<figure id="fig-tree">
<div class="lx-legend" aria-hidden="true"><span class="lx-n is-you">your move</span><span class="lx-n is-opp">opponent's move</span><span class="lx-n is-off">your other options, greyed</span><span class="lx-n is-lock">locked until the moves before it are covered</span></div>
<ul class="lx-tree" aria-label="Alekhine Defense catalog lines as a move tree, from Black's side">
<li><span class="lx-path"><span class="lx-n is-start">1.e4 <em>Nf6</em> 2.e5 <em>Nd5</em> 3.d4 <em>d6</em> 4.c4 <em>Nb6</em></span><span class="lx-note">shared start; your moves in italics</span></span>
<ul>
<li><span class="lx-path"><span class="lx-n is-opp">5.exd6</span><span class="lx-name">Exchange</span></span>
<ul><li><span class="lx-path"><span class="lx-n is-you">5...cxd6</span><span class="lx-n is-opp is-plain">6.Nc3</span><span class="lx-n is-you">6...g6</span></span>
<ul>
<li><span class="lx-path"><span class="lx-n is-opp">7.h3 …</span><span class="lx-name">Karpov</span></span></li>
<li><span class="lx-path"><span class="lx-n is-opp">7.Be3 …</span><span class="lx-name">Voronezh</span></span></li>
</ul></li></ul></li>
<li><span class="lx-path"><span class="lx-n is-opp">5.f4</span><span class="lx-name">Four Pawns Attack</span><span class="lx-note">your turn next: keep one answer</span></span>
<ul>
<li><span class="lx-path"><span class="lx-n is-you">5...dxe5</span><span class="lx-n is-opp is-plain">6.fxe5</span><span class="lx-note">your turn next: keep one answer</span></span>
<ul>
<li><span class="lx-path"><span class="lx-n is-you">6...Nc6</span></span>
<ul>
<li><span class="lx-path"><span class="lx-n is-opp">7.Be3</span><span class="lx-name">Main Line</span></span>
<ul><li><span class="lx-path"><span class="lx-n is-lock">7...Bf5 8.Nc3 e6 …</span><span class="lx-name">Tartakower</span></span></li></ul></li>
<li><span class="lx-path"><span class="lx-n is-opp">7.Nf3 …</span><span class="lx-name">Ilyin-Zhenevsky</span></span></li>
</ul></li>
<li><span class="lx-path"><span class="lx-n is-off">6...Bf5 …</span><span class="lx-name">Korchnoi</span></span></li>
</ul></li>
<li><span class="lx-path"><span class="lx-n is-off">5...g6</span><span class="lx-name">Fianchetto</span></span></li>
<li><span class="lx-path"><span class="lx-n is-off">5...g5</span><span class="lx-name">Cambridge Gambit</span></span></li>
<li><span class="lx-path"><span class="lx-n is-off">5...Bf5</span><span class="lx-name">Trifunovic</span></span></li>
</ul></li>
<li><span class="lx-path"><span class="lx-n is-opp">5.c5</span><span class="lx-name">Hunt</span><span class="lx-note">the catalog line ends here</span></span></li>
<li><span class="lx-path"><span class="lx-n is-opp">5.Nf3</span><span class="lx-n is-you">5...Bg4</span><span class="lx-n is-opp is-plain">6.Be2</span><span class="lx-name">Modern, Alekhine Gambit</span></span></li>
</ul></li>
</ul>
<figcaption><strong>Figure 2.</strong> The opening graph branches at the move where a choice is made, not at a named line. Opponent moves (blue) may all be covered; at your turns you keep one move (teal) and its siblings grey out; a line whose earlier moves are not covered is locked. Moves and names are the catalog lines of the Alekhine Defense family; which answers are kept is an example of a player's choice. Source: <a href="opening-catalog.html">opening catalog</a>, lines 984–996.</figcaption>
</figure>

**The proposed graph view.** Learning shows each opening as this kind of tree. It marks what you have already learned and highlights the batch that is prepared next, and you adjust that batch on the graph. It branches at real moves so that you can see where you choose one move and where you may add several. The catalog's named-line view hides both: it draws "Four Pawns Attack" with six children side by side, although four are your own alternatives and two are White's choices two moves later.

**Size.** A batch holds at most **12–15 new moves of your own**; moves you already know from shared starts and the opponent's moves do not count. The catalog's 1,889 learnable lines have a median of 11 plies, about five or six of your own moves, and lines in one batch share their start, so the cap fits the main line with two or three deviations. The cap is a **tunable starting value**. Memory research gives no number for chess: working memory holds about [three to five chunks](https://doi.org/10.1017/S0140525X01003922), and spaced-repetition tools such as [Anki](https://docs.ankiweb.net/deck-options.html) warn that each new item adds reviews on the following days. Before players use it, the simulator should estimate the daily review load each cap creates; real players are the final test.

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

## Batches follow how often a position is reached: the main line first, then its branch, then the whole tree

<p class="bs-lead">The first batch is the main line; later batches take the uncovered opponent move reached in the most of your games, first inside the main line's branch and then anywhere in the opening.</p>

A position's **reach** is the share of your games in this opening that arrive there. Your own moves do not lower it, because you always play them; each opponent move on the way multiplies it by that move's share among the opponent's choices at that point:

$$\text{reach}(p) = \prod_{\text{opponent moves } m \text{ on the way to } p} \text{share}(m)$$

A **candidate** is an opponent move you are not yet prepared for, at a position you already know. Its cost is the number of new moves of your own it adds.

<figure id="fig-order">
<ol class="lx-stages">
<li><span class="lx-stage">Stage 1 · batch 1</span><b>The main line</b><small>The most popular opponent move at every branch point, with your most popular answer at each of your turns, down to the end of the catalog line. Filled up to the cap with the stage 2 candidates; a main line longer than the cap is split over batches.</small></li>
<li><span class="lx-stage">Stage 2</span><b>Best-first inside the main branch</b><small>Always the candidate with the highest reach among those that branch off the main line's first opponent move. Continues until each remaining candidate there is reached in less than 5% of your games.</small></li>
<li><span class="lx-stage">Stage 3</span><b>Best-first across the opening</b><small>All candidates compete by reach, including the main branch's remainder and deeper branches inside lines already learned.</small></li>
</ol>
<figcaption><strong>Figure 3.</strong> The three stages that prepare the next batch. Each batch is filled from the top of the current ranking until the next candidate would exceed the cap. The 5% threshold and the cap are tunable starting values. Source: this proposal.</figcaption>
</figure>

<a href="#fig-order">Figure 3</a> combines two wishes: a beginner starts with one complete, playable line, and after that the deviations he will actually meet come first. A batch can therefore mix depths: a deviation at move 6 comes before one at move 2 when more of your games reach it. Each such deviation hangs off moves you already know, so it never has a gap in front of it, and every review of it also rehearses the main line it starts from.

**No worked numbers yet.** Shares come from game counts that do not exist in the project yet: the old catalog column `n_games` counted whole families, not lines. The data team is to count, for every position of the catalog tree, the games that reach it, matched by move sequence over all ratings; [what is open](#open) lists it. A worked example with real shares belongs here once those counts exist.

| Order | What happens | Why it is not proposed |
|---|---|---|
| Depth-first: finish the main line's branch before anything else | Deep moves of the main line come before common early deviations | A deep main-line move can be reached in a few percent of games while an early deviation is reached in many; the branch can hold dozens of lines (235 of the catalog's 293 Sicilian lines start with `2.Nf3`) |
| Breadth-first: cover every level before the next | Many short starts, no line deep enough to reach a playable middlegame | Spends the cap on moves that are common at their level but rarely reached overall |
| Best-first across the whole tree from batch 2 | Deviations from every branch compete at once | Gives less rehearsal of the main line, which the stage 2 batches repeat on every review |

</section>

<section class="card" id="why-popularity">

## Popularity prepares the batch because a player cannot know in advance what he will face

<p class="bs-lead">The app prepares each batch from how often real games reach each position, and you adjust it within the rules, instead of picking lines freely: free choice tends to pick your own alternatives and too many lines.</p>

Learning in the app today lets you pick any line. For batches, five ways of choosing were compared; the grid below scores each against what a batch must do.

<figure id="fig-choice">
<div class="lx-grid-wrap" role="region" aria-label="Comparison of ways to choose a batch" tabindex="0">
<table class="lx-grid">
<thead><tr><th>What a batch must do</th><th class="is-chosen">Popularity, adjusted within the rules (proposed)</th><th>Free choice</th><th>Your own past games</th><th>Popularity at your rating</th><th>Order written by a coach</th></tr></thead>
<tbody>
<tr><td>Prepare for what you will actually face</td><td class="is-yes">Yes: the most-reached positions first</td><td class="is-no">Only if you already know your opponents</td><td class="is-yes">Yes, for what you have met</td><td class="is-yes">Yes, closest to your games</td><td class="is-part">Depends on the author</td></tr>
<tr><td>Avoid two answers in one position</td><td class="is-yes">Rule 1 is built in</td><td class="is-no">Players tend to pick famous names, often their own alternatives</td><td class="is-yes">Yes</td><td class="is-yes">Yes</td><td class="is-yes">Yes</td></tr>
<tr><td>Keep the review load in check</td><td class="is-yes">The cap applies</td><td class="is-no">Players tend to pick too much at once</td><td class="is-yes">The cap applies</td><td class="is-yes">The cap applies</td><td class="is-yes">The cap applies</td></tr>
<tr><td>Work for a beginner with no history</td><td class="is-yes">Yes</td><td class="is-part">Only with outside help</td><td class="is-no">Needs many games and an account link</td><td class="is-yes">Yes</td><td class="is-yes">Yes</td></tr>
<tr><td>Work with data the project can get</td><td class="is-yes">Game counts per position</td><td class="is-yes">Needs no data</td><td class="is-no">Too difficult for now</td><td class="is-part">Counts split by rating band</td><td class="is-no">Manual work for 82 families</td></tr>
</tbody>
</table>
</div>
<figcaption><strong>Figure 4.</strong> Each column is one way of choosing a batch and each row one requirement. Free choice fails three of them; the player's own games fail the beginner and the data rows; a coach's order does not scale to the catalog. Popularity at your rating is the proposed later improvement. Source: this proposal.</figcaption>
</figure>

**Verdict:** the app prepares each batch from general popularity, over all ratings. You keep control: you can swap your own move at any turn, add or drop opponent branches, and stop at any time, but always within the [four rules](#rules). Ranking by rating band is a later improvement; your own games are left out for now.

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
