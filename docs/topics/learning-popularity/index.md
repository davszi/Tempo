+++
title = "How popularity is measured"
slug = "learning-popularity"
description = "A proposal pending team confirmation: how the optional popularity order measures how often a line comes up in real games, by counting games at each branch and multiplying the shares along the way."
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "learning-redesign/learning-redesign.css"]
page_only = "proposal under discussion"
+++

# How popularity is measured

<section class="card" id="share">

## At each of your opponent's choices, popularity is the share of games that go each way

<p class="bs-lead">Out of all games that reach a position, some share continue with each of your opponent's moves; that share is how likely you are to meet the move in your own games.</p>

<div class="lx-banner"><span class="lx-banner-tag">Proposal</span><p><strong>A proposed design, pending team confirmation; none of it is built yet.</strong> The numbers on this page are used only by the <strong>popularity option</strong> of <a href="learning-redesign.html#order">Batching</a>; by default the app suggests batches from the main line outwards and needs no game counts.</p></div>

Take the **Caro-Kann Defense**, played as Black, which starts with `1.e4 c6`. In a large database of games, that position was reached 147,559 times. <a href="#fig-shares">Figure 1</a> shows what White played next, and in the main line what White played a move later.

<figure id="fig-shares">
<div class="lx-bars">
<p class="lx-bars-h">After <code>1.e4 c6</code> · 147,559 games · White chooses</p>
<div class="lx-bar"><span><code>2.d4</code></span><i style="width:79.2%"></i><b>79.2%</b></div>
<div class="lx-bar"><span><code>2.Nc3</code></span><i style="width:7.7%"></i><b>7.7%</b></div>
<div class="lx-bar"><span><code>2.Nf3</code></span><i style="width:4.8%"></i><b>4.8%</b></div>
<div class="lx-bar"><span><code>2.c4</code></span><i style="width:4.1%"></i><b>4.1%</b></div>
<p class="lx-bars-h">After <code>2.d4 d5</code> · 113,391 games · White chooses</p>
<div class="lx-bar"><span><code>3.e5</code></span><i style="width:29.9%"></i><b>29.9%</b></div>
<div class="lx-bar"><span><code>3.Nc3</code></span><i style="width:29.3%"></i><b>29.3%</b></div>
<div class="lx-bar"><span><code>3.exd5</code></span><i style="width:26.5%"></i><b>26.5%</b></div>
<div class="lx-bar"><span><code>3.Nd2</code></span><i style="width:12.6%"></i><b>12.6%</b></div>
</div>
<figcaption><strong>Figure 1.</strong> Share of games continuing with each White move, at two points of the Caro-Kann. Rarer moves are left out, so the bars do not add up to 100%. Source: game counts from the <a href="https://www.365chess.com/opening.php">365chess opening explorer</a>, read in November 2026; these are an example, not the counts the app would use.</figcaption>
</figure>

<a href="#fig-shares">Figure 1</a> shows two very different branches. At move 2, one move dominates: four games in five continue with `2.d4`. At move 3, three moves are almost equally common, and even the fourth comes up in one game in eight.

</section>

<section class="card" id="reach">

## The chance of reaching a line is the shares along the way multiplied together

<p class="bs-lead">To reach a line, your opponent has to choose the line's move at every branch on the way, so the shares are multiplied; this product is called the line's reach.</p>

The Advance Variation, `3.e5`, needs White to play `2.d4` and then `3.e5`:

<div class="lx-calc">
<div><span>White plays <code>2.d4</code></span><b>79.2%</b></div>
<div><span>× then White plays <code>3.e5</code></span><b>29.9%</b></div>
<div class="is-total"><span>= games in which you meet the Advance Variation</span><b>23.7%</b></div>
</div>

Worked out the same way, the Classical with `3.Nc3` is reached in 23.2% of games, the Exchange with `3.exd5` in 21.0% and `3.Nd2` in 10.0%, while `2.Nc3` on its own is reached in 7.7%. So although `2.Nc3` comes a move earlier, it is met less often than the three common answers on move 3, and the popularity option would suggest those first.

**Why the family's total is not simply divided.** The number of games that reach the end of a line also leaves out every player who chose a different move of yours on the way; some Black players answer `2.d4` with something other than `2...d5`. That does not make the line rarer for you, because you will always play `2...d5`. Multiplying only your opponent's shares removes that effect.

**Rare moves stay in the total.** Each share is divided by all the games at the position, including moves that are too rare to be in the catalog. So the shares at one position add up to less than 100%, and each line keeps its true chance of coming up.

**Your own moves do not lower the reach.** Between `2.d4` and `3.e5` there is your move `2...d5`. In a game you decide to play it, so it happens every time and counts as 100%. Only your opponent's choices are multiplied.

</section>

<section class="card" id="order">

## The popularity option suggests lines in order of reach, staying in the main branch first

<p class="bs-lead">If you switch the popularity option on, the line with the highest reach comes first; the app keeps to the branch of the main line until only rare options are left there, then looks across the whole opening.</p>

[Batching](learning-redesign.html#order) explains this option and the default order. In short, with the option on:

1. **The main line comes first**, as the suggested first batch.
2. **Then the line with the highest reach** that you do not know yet, as long as it is in the main branch and its reach is at least **5%**.
3. **Then the whole opening**, in order of reach, once every line left in the main branch is below 5%.

The 5% is a starting value that can be tuned. In the Caro-Kann example, `3.e5`, `3.Nc3` and `3.exd5` would all be suggested before `2.Nc3`, because each of them is reached in more than one game in five.

</section>

<section class="card" id="counts">

## The counts come from real games over all ratings, matched move by move

<p class="bs-lead">The data team would count, for every position on the way through the catalog's lines, how many games reached it and which move came next.</p>

<div class="bs-checks">
<div class="bs-check"><span class="bs-badge bs-ok">All ratings</span><h3>One popularity for everyone, to start with</h3><p>The counts would cover games at all ratings together. Separate counts per rating band, so that a beginner sees what beginners play, could come later.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Move order</span><h3>Counted by the moves played, in order</h3><p>A position is matched by the sequence of moves that led to it, the same way the catalog's lines are written, so every branch point of a line has its own count.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Suggested</span><h3>Very fast games left out</h3><p>Bullet games, with a minute or less per player, are often played with odd moves on purpose. Leaving them out is suggested, not yet agreed.</p></div>
</div>

Until the counts exist, the popularity option cannot be offered; the counts are listed as open on [Batching](learning-redesign.html#open).

</section>
