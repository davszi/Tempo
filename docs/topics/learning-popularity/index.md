+++
title = "How popularity is measured"
slug = "learning-popularity"
description = "How the optional popularity order measures how often you will meet a line in real games: the share of games at each of your opponent's choices, multiplied along the way, and the game counts it still needs. Accepted design, not built yet."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
+++

# How popularity is measured

<section class="card" id="share">

## At each of your opponent's choices, popularity is the share of games that go each way

<p class="bs-lead">Out of all games that reach a position, a share continues with each of your opponent's moves; that share is how likely you are to meet the move in your own games.</p>

**The app does not work this way yet.** This page explains an accepted design that is not built; its status is in the [popularity record, section 1](../topics/learning-popularity/learning-popularity.md#1-status). Popularity is used only by an option: by default the app suggests batches by walking the opening from its main line, which needs none of these numbers ([Batching](learning-redesign.html#order)).

<dl class="lx-terms">
<div><dt>Opening, line</dt><dd>An opening is a named way to start a game, such as the Caro-Kann Defense; a line is one exact sequence of moves the app can teach.</dd></div>
<div><dt>Share</dt><dd>Of all games that reach a position, the part in which your opponent plays a given move.</dd></div>
<div><dt>Reach</dt><dd>The part of all games of the opening in which you meet a given position: the shares on the way, multiplied.</dd></div>
<div><dt>Move notation</dt><dd><code>2.d4</code> is White's second move and <code>2...d5</code> is Black's answer, as in chess books.</dd></div>
</dl>

<figure id="fig-shares">
<!-- fig:pop-shares --><div class="lx-bars"><p class="lx-bars-h">After <code>1.e4 c6</code> · 147,559 games · White chooses</p><div class="lx-bar"><span><code>2.d4</code></span><i style="width:79.2%"></i><b>79.2%</b></div><div class="lx-bar"><span><code>2.Nc3</code></span><i style="width:7.7%"></i><b>7.7%</b></div><div class="lx-bar"><span><code>2.Nf3</code></span><i style="width:4.8%"></i><b>4.8%</b></div><div class="lx-bar"><span><code>2.c4</code></span><i style="width:4.1%"></i><b>4.1%</b></div><p class="lx-bars-h">After <code>2.d4 d5</code> · 113,391 games · White chooses</p><div class="lx-bar"><span><code>3.e5</code></span><i style="width:29.9%"></i><b>29.9%</b></div><div class="lx-bar"><span><code>3.Nc3</code></span><i style="width:29.3%"></i><b>29.3%</b></div><div class="lx-bar"><span><code>3.exd5</code></span><i style="width:26.5%"></i><b>26.5%</b></div><div class="lx-bar"><span><code>3.Nd2</code></span><i style="width:12.6%"></i><b>12.6%</b></div></div><!-- /fig -->
<figcaption><strong>Figure 1.</strong> Share of games that continue with each White move, at two positions of the Caro-Kann Defense. Rarer moves are left out, so the bars do not add up to 100%. Source: game counts from the <a href="https://www.365chess.com/opening.php">365chess opening explorer</a>, read in November 2026, as listed in the <a href="../topics/learning-popularity/learning-popularity.md#6-example-counts">popularity record, section 6</a>; they are an example, not the counts the app would use. Drawn by <a href="../topics/learning-redesign/learning_figures.py">the Learning figure script</a>.</figcaption>
</figure>

Take the **Caro-Kann Defense**, played as Black, which starts with `1.e4 c6`. <a href="#fig-shares">Figure 1</a> shows two very different positions. After `1.e4 c6` one move dominates: about four games in five go on with `2.d4`. After `2.d4 d5` three moves are almost equally common, and even the fourth, `3.Nd2`, comes up in about one game in eight.

The share is counted out of **every** game at the position, including moves too rare to be in the catalog. So the shares at one position add up to less than 100%, and each line keeps its true chance of coming up ([popularity record, section 2](../topics/learning-popularity/learning-popularity.md#2-share)).

</section>

<section class="card" id="reach">

## The chance of meeting a line is the shares along the way, multiplied

<p class="bs-lead">To reach a position, your opponent has to choose the line's move at every choice on the way, so the shares are multiplied; the product is the position's reach.</p>

<figure id="fig-reach">
<!-- fig:pop-reach --><div class="lx-calc"><div><span>White plays <code>2.d4</code></span><b>79.2%</b></div><div><span>× then White plays <code>3.e5</code></span><b>29.9%</b></div><div class="is-total"><span>= games in which you meet the Advance Variation</span><b>23.7%</b></div></div><!-- /fig -->
<figcaption><strong>Figure 2.</strong> The reach of the Advance Variation, <code>3.e5</code>: White plays <code>2.d4</code>, then <code>3.e5</code>. Source: the shares of <a href="#fig-shares">Figure 1</a>, multiplied by <a href="../topics/learning-redesign/learning_figures.py">the Learning figure script</a>.</figcaption>
</figure>

As <a href="#fig-reach">Figure 2</a> shows, the Advance Variation needs White to play `2.d4` and then `3.e5`, so you meet it in 23.7% of games. Worked out the same way, `3.Nc3` is reached in 23.2% of games, `3.exd5` in 21.0% and `3.Nd2` in 10.0%, while `2.Nc3` on its own is reached in 7.7%. So although `2.Nc3` comes a move earlier, you meet it less often than the three common moves on move 3.

**Your own moves count as 100%.** Between `2.d4` and `3.e5` comes your move `2...d5`. In your games you decide to play it, so it happens every time; only your opponent's choices are multiplied.

**Why the opening's total is not simply divided.** The games that reach the end of a line also leave out every player who chose a different move of yours on the way; some Black players answer `2.d4` with something other than `2...d5`. That does not make the line rarer for you, because you always play `2...d5`. Multiplying only your opponent's shares removes that effect. The [popularity record, section 3](../topics/learning-popularity/learning-popularity.md#3-reach) holds the definition.

</section>

<section class="card" id="order">

## With the option on, the app takes the main line first, then the most-reached branches near it, then the rest

<p class="bs-lead">Batch 1 is still the main line. Then the app takes the branches with the highest reach inside the main branch until only rare ones are left there, then looks across the whole opening.</p>

<figure id="fig-order">
<!-- fig:pop-order --><div class="lx-graph-wrap is-wide" role="region" aria-label="Reach of each Caro-Kann branch, scrolls sideways on narrow screens" tabindex="0"><svg class="lx-graph lx-pop" viewBox="0 0 1200 508" role="img" aria-label="The Caro-Kann lines in the order of the popularity option: first the main line through 3.Nd2, 10% of games; then inside the main branch after 2.d4, by reach: 3.e5 23.7%, 3.Nc3 23.2%, 3.exd5 21.0%; then the rest of the opening by reach: 2.Nc3 7.7%, 2.Nf3 4.8%, 2.c4 4.1%. A line at 5% marks the threshold."><rect class="lx-pop-zone is-main" x="8" y="54" width="1184" height="54" rx="10"/><text class="lx-pop-g" x="22" y="74">batch 1: the main line</text><text class="lx-pop-m" x="256" y="104" text-anchor="end">3.Nd2</text><rect class="lx-pop-bar is-main" x="270" y="87" width="208.0" height="22" rx="4"/><text class="lx-pop-v" x="488.0" y="104">10.0%<tspan class="lx-pop-n"> · the main line</tspan></text><rect class="lx-pop-zone is-branch" x="8" y="144" width="1184" height="146" rx="10"/><text class="lx-pop-g" x="22" y="164">main branch, by reach</text><text class="lx-pop-m" x="256" y="194" text-anchor="end">3.e5</text><rect class="lx-pop-bar is-branch" x="270" y="177" width="493.0" height="22" rx="4"/><text class="lx-pop-v" x="773.0" y="194">23.7%<tspan class="lx-pop-n"> · Advance</tspan></text><text class="lx-pop-m" x="256" y="240" text-anchor="end">3.Nc3</text><rect class="lx-pop-bar is-branch" x="270" y="223" width="482.6" height="22" rx="4"/><text class="lx-pop-v" x="762.6" y="240">23.2%<tspan class="lx-pop-n"> · joining branch: +1, 3...dxe4, then the main line's board</tspan></text><text class="lx-pop-m" x="256" y="286" text-anchor="end">3.exd5</text><rect class="lx-pop-bar is-branch" x="270" y="269" width="436.8" height="22" rx="4"/><text class="lx-pop-v" x="716.8" y="286">21.0%<tspan class="lx-pop-n"> · Exchange</tspan></text><rect class="lx-pop-zone is-rest" x="8" y="326" width="1184" height="146" rx="10"/><text class="lx-pop-g" x="22" y="346">then the whole opening, by reach</text><text class="lx-pop-m" x="256" y="376" text-anchor="end">2.Nc3</text><rect class="lx-pop-bar is-rest" x="270" y="359" width="160.2" height="22" rx="4"/><text class="lx-pop-v" x="440.2" y="376">7.7%</text><text class="lx-pop-m" x="256" y="422" text-anchor="end">2.Nf3</text><rect class="lx-pop-bar is-rest" x="270" y="405" width="99.8" height="22" rx="4"/><text class="lx-pop-v" x="379.8" y="422">4.8%</text><text class="lx-pop-m" x="256" y="468" text-anchor="end">2.c4</text><rect class="lx-pop-bar is-rest" x="270" y="451" width="85.3" height="22" rx="4"/><text class="lx-pop-v" x="365.3" y="468">4.1%<tspan class="lx-pop-n"> · Accelerated Panov</tspan></text><line class="lx-pop-th" x1="374.0" x2="374.0" y1="32" y2="504"/><text class="lx-pop-tht" x="374.0" y="24" text-anchor="middle">5% threshold</text></svg></div><!-- /fig -->
<figcaption><strong>Figure 3.</strong> The popularity option on the Caro-Kann Defense, with the example counts of <a href="#fig-shares">Figure 1</a>: the reach of each branch, in the order the option takes them. The dashed line marks the 5% threshold. <code>3.Nc3 dxe4 4.Nxe4</code> reaches the main line's board, so it is taught as a joining branch: you learn only <code>3...dxe4</code>, then play the main line's <code>4...Bf5</code> (<a href="learning-redesign.html#order">Batching</a>). Moves without an example count, such as <code>3.f3</code> or <code>2.d3</code>, are left out. Source: the popularity record, section 6, and the rebuilt catalog, drawn by <a href="../topics/learning-redesign/learning_figures.py">the Learning figure script</a>.</figcaption>
</figure>

The **main branch** is everything after your opponent's first choice on the main line: the Caro-Kann starts with `1.e4 c6`, so its main branch is everything after `2.d4`. <a href="#fig-order">Figure 3</a> shows the three steps of the option:

1. **The main line comes first**, as batch 1, just as in the default order. In the Caro-Kann it goes through `3.Nd2`, reached in 10.0% of games.
2. **Then the main branch, by reach**, as long as a branch there is reached in at least 5% of games: `3.e5`, `3.Nc3` and `3.exd5`, each in more than one game in five.
3. **Then the whole opening, by reach**, once everything left in the main branch is below 5%: `2.Nc3`, `2.Nf3`, `2.c4`.

The 5% is a starting value that can be tuned. Each batch is filled to about 15 new moves of yours, as in the default order. Where you have not chosen a move of yours yet, the option takes the most popular one. The [popularity record, section 4](../topics/learning-popularity/learning-popularity.md#4-the-popularity-option) holds the option; [Batching](learning-redesign.html#order) explains the default order it replaces.

</section>

<section class="card" id="counts">

## The option needs real game counts at every position, which do not exist yet

<p class="bs-lead">For the option, the data team would count, for every position on the catalog's lines, how many games reached it and which move came next; until then, the option cannot be offered.</p>

<div class="bs-checks lx-rules3">
<div class="bs-check"><span class="bs-badge bs-ok">All ratings</span><h3>One popularity for everyone, to start with</h3><p>The counts cover games at all ratings together. Separate counts per rating band could come later; that is not decided.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Move order</span><h3>Counted by the moves played, in order</h3><p>A position is matched by the moves that led to it, the way the catalog's lines are written, so every split of a line has its own count.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Recorded</span><h3>Source and rules written down</h3><p>The source, the dates, the game speeds counted and the minimum number of games are recorded with the catalog.</p></div>
</div>

The catalog already stores two game counts per line, from master games and from online games, but each counts only the games that reach the line's last position. They do not give the share at every split, so the new counts are still needed. The [popularity record, section 5](../topics/learning-popularity/learning-popularity.md#5-game-counts-w1) holds what the data team counts.

<div class="bs-board lx-open">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>The game counts and their source</b><span>The counts at every position, for the data team. Until they exist, the popularity option is not offered.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Very fast games</b><span>Whether bullet games, the fastest online games, are left out of the counts: suggested, not decided.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>A board reached in two ways</b><span>The app treats a board reached by two move orders as one position, but the counts go by move order, so such a board has two counts. How reach combines them is not decided.</span></div>
</div>

</section>
