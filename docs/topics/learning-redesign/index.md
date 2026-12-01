+++
title = "Learning: proposed redesign"
slug = "learning-redesign"
description = "A proposal pending team confirmation: Learning teaches an opening in batches of lines prepared by popularity and studies each batch in three sessions on different days."
toc = []
components = ["toc", "nav", "filelinks", "batch-explorer"]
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
<li><span class="lx-step">2</span><b>Adjust the prepared batch</b><small>The main line and the opponent's most common deviations, up to 15 new moves, shown on the opening's graph.</small></li>
<li><span class="lx-step">3</span><b>Study it in three sessions</b><small>On three different days within four days; help fades from arrows to none.</small></li>
<li><span class="lx-step is-exam">4</span><b>Its lines enter Repeating</b><small>The batch ends here. Each line now has its own memory state and due date.</small></li>
<li><span class="lx-step is-exam">5</span><b>Review each line when it is due</b><small>No hints during the review; corrections after it.</small></li>
</ol>
<div class="lx-loop"><span>↺</span><p><strong>A line that fails two reviews in a row</strong> goes back to Learning for one study session like the first day of a batch, with the show step and fading help, then returns to Repeating.</p></div>
<figcaption><strong>Figure 1.</strong> The proposed journey of one batch. Steps 1–3 are Learning, steps 4–5 are Repeating; the loop below is the way back for a line that is forgotten. Source: this page; the decisions behind each step are in the chapters that follow.</figcaption>
</figure>

[What a batch is](#batches), [how we suggest batches](#order) and the [rules](#rules) any batch must follow come first, then [why we choose batches by popularity](#why-popularity), [when a batch can start](#when) and [how it is studied](#study). The last chapters cover [your side](#sides) and [what is still open](#open).

</section>

<section class="card" id="batches">

## What is a batch?

<p class="bs-lead">A batch is a group of lines from one opening that you learn together, up to 15 new moves. The app suggests each batch, and you can change it.</p>

You no longer learn one line at a time: you learn a **batch**, a few lines of the same opening, studied together over a few days and then reviewed line by line.

### Building the opening, starting with the main line

The first batch the app suggests is the opening's **main line**, the moves played most often, with the **variations** that stray from it most often. That is a line you can use in a real game. Later batches grow the opening outward from the main line, because it is the part of the opening you will meet most; [How we suggest batches](#order), the next chapter, gives the order.

<a href="#fig-graph">Figure 2</a> shows what the app would suggest when you start the Alekhine Defense:

- **Coloured: your first batch.** The Four Pawns Attack main line, Tartakower, with its variation Ilyin-Zhenevsky. This is what we suggest you learn first.
- **Greyed out: later batches.** The Hunt, the Exchange and the Modern are not in the first batch; they come in later batches.
- **Dotted: your other options.** Inside the Four Pawns Attack the choice on moves 5 and 6 is yours, so only the move on the way to the main line is kept.

At every split a label says on which move it happens and who chooses: **blue, White chooses**, so you can prepare for every option; **teal, you choose**, so you keep one move. Hover over a line, or choose it under the graph, to see the batch that line belongs to.

<figure id="fig-graph" class="lx-bx-fig is-active" data-batch-explorer="{&quot;suggested&quot;: [&quot;tar&quot;, &quot;ily&quot;], &quot;suggestedText&quot;: &quot;Suggested first batch: the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky.&quot;, &quot;groups&quot;: {&quot;hunt&quot;: {&quot;targets&quot;: [&quot;hunt&quot;], &quot;label&quot;: &quot;the Hunt&quot;}, &quot;mod&quot;: {&quot;targets&quot;: [&quot;mod&quot;], &quot;label&quot;: &quot;the Modern, Alekhine Gambit&quot;}, &quot;vor&quot;: {&quot;targets&quot;: [&quot;vor&quot;, &quot;kar&quot;], &quot;label&quot;: &quot;the Exchange, with Voronezh and Karpov&quot;}, &quot;kar&quot;: {&quot;targets&quot;: [&quot;vor&quot;, &quot;kar&quot;], &quot;label&quot;: &quot;the Exchange, with Voronezh and Karpov&quot;}, &quot;ily&quot;: {&quot;targets&quot;: [&quot;tar&quot;, &quot;ily&quot;], &quot;label&quot;: &quot;the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky&quot;}, &quot;tar&quot;: {&quot;targets&quot;: [&quot;tar&quot;, &quot;ily&quot;], &quot;label&quot;: &quot;the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky&quot;}, &quot;tri&quot;: {&quot;targets&quot;: [&quot;tri&quot;], &quot;label&quot;: &quot;the Four Pawns Attack with Trifunovic&quot;}, &quot;fia&quot;: {&quot;targets&quot;: [&quot;fia&quot;], &quot;label&quot;: &quot;the Four Pawns Attack with Fianchetto&quot;}, &quot;cam&quot;: {&quot;targets&quot;: [&quot;cam&quot;], &quot;label&quot;: &quot;the Four Pawns Attack with the Cambridge Gambit&quot;}, &quot;kor&quot;: {&quot;targets&quot;: [&quot;kor&quot;], &quot;label&quot;: &quot;the Four Pawns Attack with Korchnoi&quot;}}, &quot;budget&quot;: 15, &quot;nodes&quot;: [{&quot;id&quot;: &quot;b0&quot;, &quot;parent&quot;: null, &quot;cost&quot;: 4, &quot;chooser&quot;: &quot;w&quot;, &quot;leaf&quot;: false, &quot;name&quot;: &quot;Alekhine Defense&quot;, &quot;line&quot;: null}, {&quot;id&quot;: &quot;hunt&quot;, &quot;parent&quot;: &quot;b0&quot;, &quot;cost&quot;: 0, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Hunt&quot;, &quot;line&quot;: &quot;Hunt Variation&quot;}, {&quot;id&quot;: &quot;ex&quot;, &quot;parent&quot;: &quot;b0&quot;, &quot;cost&quot;: 2, &quot;chooser&quot;: &quot;w&quot;, &quot;leaf&quot;: false, &quot;name&quot;: &quot;Exchange&quot;, &quot;line&quot;: null}, {&quot;id&quot;: &quot;fp&quot;, &quot;parent&quot;: &quot;b0&quot;, &quot;cost&quot;: 0, &quot;chooser&quot;: &quot;y&quot;, &quot;leaf&quot;: false, &quot;name&quot;: &quot;Four Pawns Attack&quot;, &quot;line&quot;: null}, {&quot;id&quot;: &quot;mod&quot;, &quot;parent&quot;: &quot;b0&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Modern, Alekhine Gambit&quot;, &quot;line&quot;: &quot;Modern Variation, Alekhine Gambit&quot;}, {&quot;id&quot;: &quot;vor&quot;, &quot;parent&quot;: &quot;ex&quot;, &quot;cost&quot;: 2, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Voronezh&quot;, &quot;line&quot;: &quot;Exchange, Voronezh Variation&quot;}, {&quot;id&quot;: &quot;kar&quot;, &quot;parent&quot;: &quot;ex&quot;, &quot;cost&quot;: 4, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Karpov&quot;, &quot;line&quot;: &quot;Exchange, Karpov Variation&quot;}, {&quot;id&quot;: &quot;tri&quot;, &quot;parent&quot;: &quot;fp&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Trifunovic&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Trifunovic Variation&quot;}, {&quot;id&quot;: &quot;fia&quot;, &quot;parent&quot;: &quot;fp&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Fianchetto&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Fianchetto Variation&quot;}, {&quot;id&quot;: &quot;cam&quot;, &quot;parent&quot;: &quot;fp&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Cambridge Gambit&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Cambridge Gambit&quot;}, {&quot;id&quot;: &quot;f2&quot;, &quot;parent&quot;: &quot;fp&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: &quot;y&quot;, &quot;leaf&quot;: false, &quot;name&quot;: &quot;5...dxe5 6.fxe5&quot;, &quot;line&quot;: null}, {&quot;id&quot;: &quot;f3&quot;, &quot;parent&quot;: &quot;f2&quot;, &quot;cost&quot;: 1, &quot;chooser&quot;: &quot;w&quot;, &quot;leaf&quot;: false, &quot;name&quot;: &quot;6...Nc6&quot;, &quot;line&quot;: null}, {&quot;id&quot;: &quot;kor&quot;, &quot;parent&quot;: &quot;f2&quot;, &quot;cost&quot;: 5, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Korchnoi&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Korchnoi Variation&quot;}, {&quot;id&quot;: &quot;ily&quot;, &quot;parent&quot;: &quot;f3&quot;, &quot;cost&quot;: 2, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Ilyin-Zhenevsky&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Ilyin-Zhenevsky Variation&quot;}, {&quot;id&quot;: &quot;tar&quot;, &quot;parent&quot;: &quot;f3&quot;, &quot;cost&quot;: 5, &quot;chooser&quot;: null, &quot;leaf&quot;: true, &quot;name&quot;: &quot;Tartakower&quot;, &quot;line&quot;: &quot;Four Pawns Attack, Main Line, Tartakower Variation&quot;}]}">
<div class="lx-graph-wrap"><svg class="lx-graph lx-g2 lx-bx" viewBox="0 0 1300 780" role="img" aria-labelledby="fig-graph-t"><title id="fig-graph-t">Alekhine Defense catalog lines; blue branches are White's choices, teal branches are your choices</title><path class="lx-e is-white is-out" data-node="hunt" d="M230 400C356 400 334 60 460 60"/><path class="lx-e is-white is-out" data-node="ex" d="M230 400C356 400 334 200 460 200"/><path class="lx-e is-white is-in" data-node="fp" d="M230 400C356 400 334 470 460 470"/><path class="lx-e is-white is-out" data-node="mod" d="M230 400C356 400 334 740 460 740"/><path class="lx-e is-white is-out" data-node="vor" d="M460 200C592 200 568 150 700 150"/><path class="lx-e is-white is-out" data-node="kar" d="M460 200C592 200 568 250 700 250"/><path class="lx-e is-you is-grey" data-node="tri" d="M460 470C592 470 568 345 700 345"/><path class="lx-e is-you is-grey" data-node="fia" d="M460 470C592 470 568 400 700 400"/><path class="lx-e is-you is-grey" data-node="cam" d="M460 470C592 470 568 455 700 455"/><path class="lx-e is-you is-in" data-node="f2" d="M460 470C592 470 568 570 700 570"/><path class="lx-e is-you is-in" data-node="f3" d="M700 570C804 570 786 530 890 530"/><path class="lx-e is-you is-grey" data-node="kor" d="M700 570C804 570 786 660 890 660"/><path class="lx-e is-white is-in" data-node="ily" d="M890 530C978 530 962 480 1050 480"/><path class="lx-e is-white is-in" data-node="tar" d="M890 530C978 530 962 590 1050 590"/><g class="lx-pillg is-in" data-node="b0"><rect class="lx-pill is-w" x="246" y="386" width="203" height="28" rx="14"/><text class="lx-pill-t is-w" x="257" y="405">move 5: White chooses</text></g><g class="lx-pillg is-out" data-node="ex"><rect class="lx-pill is-w" x="476" y="186" width="203" height="28" rx="14"/><text class="lx-pill-t is-w" x="487" y="205">move 7: White chooses</text></g><g class="lx-pillg is-in" data-node="fp"><rect class="lx-pill is-y" x="476" y="456" width="211" height="28" rx="14"/><text class="lx-pill-t is-y" x="487" y="475">move 5: you choose one</text></g><g class="lx-pillg is-in" data-node="f2"><rect class="lx-pill is-y" x="716" y="556" width="211" height="28" rx="14"/><text class="lx-pill-t is-y" x="727" y="575">move 6: you choose one</text></g><g class="lx-pillg is-in" data-node="f3"><rect class="lx-pill is-w" x="906" y="516" width="203" height="28" rx="14"/><text class="lx-pill-t is-w" x="917" y="535">move 7: White chooses</text></g><g class="lx-nd is-in" data-node="b0"><circle class="lx-d is-head" cx="230" cy="400" r="10"/><text class="lx-t-name" x="206" y="360" text-anchor="end">Alekhine Defense</text><text class="lx-t-moves" x="206" y="392" text-anchor="end">1.e4 Nf6 2.e5 Nd5</text><text class="lx-t-moves" x="206" y="418" text-anchor="end">3.d4 d6 4.c4 Nb6</text></g><g class="lx-leaf is-out" data-node="hunt" data-target="hunt"><circle class="lx-d is-leaf" cx="460" cy="60" r="10"/><text class="lx-t-name" x="482" y="67">Hunt</text><rect class="lx-hit" x="444" y="40" width="270" height="40"/></g><g class="lx-nd is-out" data-node="ex"><circle class="lx-d is-head" cx="460" cy="200" r="9"/><text class="lx-t-name" x="466" y="178" text-anchor="end">Exchange</text></g><g class="lx-nd is-in" data-node="fp"><circle class="lx-d is-head" cx="460" cy="470" r="9"/><text class="lx-t-name" x="466" y="448" text-anchor="end">Four Pawns Attack</text></g><g class="lx-leaf is-out" data-node="mod" data-target="mod"><circle class="lx-d is-leaf" cx="460" cy="740" r="10"/><text class="lx-t-name" x="482" y="747">Modern, Alekhine Gambit</text><rect class="lx-hit" x="444" y="720" width="270" height="40"/></g><g class="lx-leaf is-out" data-node="vor" data-target="vor"><circle class="lx-d is-leaf" cx="700" cy="150" r="10"/><text class="lx-t-name" x="722" y="157">Voronezh</text><rect class="lx-hit" x="684" y="130" width="270" height="40"/></g><g class="lx-leaf is-out" data-node="kar" data-target="kar"><circle class="lx-d is-leaf" cx="700" cy="250" r="10"/><text class="lx-t-name" x="722" y="257">Karpov</text><rect class="lx-hit" x="684" y="230" width="270" height="40"/></g><g class="lx-leaf is-grey" data-node="tri" data-target="tri"><circle class="lx-d is-leaf" cx="700" cy="345" r="10"/><text class="lx-t-name" x="722" y="352">Trifunovic</text><rect class="lx-hit" x="684" y="325" width="270" height="40"/></g><g class="lx-leaf is-grey" data-node="fia" data-target="fia"><circle class="lx-d is-leaf" cx="700" cy="400" r="10"/><text class="lx-t-name" x="722" y="407">Fianchetto</text><rect class="lx-hit" x="684" y="380" width="270" height="40"/></g><g class="lx-leaf is-grey" data-node="cam" data-target="cam"><circle class="lx-d is-leaf" cx="700" cy="455" r="10"/><text class="lx-t-name" x="722" y="462">Cambridge Gambit</text><rect class="lx-hit" x="684" y="435" width="270" height="40"/></g><g class="lx-nd is-in" data-node="f2"><circle class="lx-d is-head" cx="700" cy="570" r="9"/><text class="lx-t-name is-moves" x="706" y="548" text-anchor="end">5...dxe5 6.fxe5</text></g><g class="lx-nd is-in" data-node="f3"><circle class="lx-d is-head" cx="890" cy="530" r="9"/><text class="lx-t-name is-moves" x="896" y="508" text-anchor="end">6...Nc6</text></g><g class="lx-leaf is-grey" data-node="kor" data-target="kor"><circle class="lx-d is-leaf" cx="890" cy="660" r="10"/><text class="lx-t-name" x="912" y="667">Korchnoi</text><rect class="lx-hit" x="874" y="640" width="270" height="40"/></g><g class="lx-leaf is-in" data-node="ily" data-target="ily"><circle class="lx-d is-leaf" cx="1050" cy="480" r="10"/><text class="lx-t-name" x="1072" y="487">Ilyin-Zhenevsky</text><rect class="lx-hit" x="1034" y="460" width="270" height="40"/></g><g class="lx-leaf is-in" data-node="tar" data-target="tar"><circle class="lx-d is-leaf" cx="1050" cy="590" r="10"/><text class="lx-t-name" x="1072" y="597">Tartakower</text><rect class="lx-hit" x="1034" y="570" width="270" height="40"/></g></svg></div>
<div class="lx-bx-ui">
<p class="lx-bx-hint">The graph starts with the suggested first batch. Hover over a line, or choose one below, to see the batch that line belongs to.</p>
<div class="lx-bx-btns" role="group" aria-label="Line to learn"><button type="button" class="lx-bx-btn" data-target="hunt" aria-pressed="false">Hunt</button><button type="button" class="lx-bx-btn" data-target="mod" aria-pressed="false">Modern, Alekhine Gambit</button><button type="button" class="lx-bx-btn" data-target="vor" aria-pressed="false">Voronezh</button><button type="button" class="lx-bx-btn" data-target="kar" aria-pressed="false">Karpov</button><button type="button" class="lx-bx-btn" data-target="tri" aria-pressed="false">Trifunovic</button><button type="button" class="lx-bx-btn" data-target="fia" aria-pressed="false">Fianchetto</button><button type="button" class="lx-bx-btn" data-target="cam" aria-pressed="false">Cambridge Gambit</button><button type="button" class="lx-bx-btn" data-target="kor" aria-pressed="false">Korchnoi</button><button type="button" class="lx-bx-btn" data-target="ily" aria-pressed="false">Ilyin-Zhenevsky</button><button type="button" class="lx-bx-btn" data-target="tar" aria-pressed="false">Tartakower</button></div>
<div class="lx-bx-status" aria-live="polite"><p class="lx-bx-text">Suggested first batch: the Four Pawns Attack main line, Tartakower, with Ilyin-Zhenevsky.</p></div>
</div>
<div class="lx-legend" aria-hidden="true"><span><i class="lx-key is-white"></i>White chooses: prepare for all</span><span><i class="lx-key is-you"></i>you choose: keep one</span><span><i class="lx-key is-offline"></i>your option not kept</span><span><i class="lx-key is-dim"></i>not in this batch</span></div>
<figcaption><strong>Figure 2.</strong> The Alekhine Defense played as Black. At the start the graph shows the suggested first batch: the Four Pawns Attack main line with its variation Ilyin-Zhenevsky; your other options there are dotted, and the Hunt, the Exchange and the Modern are left for later batches. Choose another line to see its batch: the Hunt, the Modern and the Exchange with Voronezh and Karpov are each one batch, and each of your other choices in the Four Pawns Attack is a batch of its own. The lines are the catalog lines 982–996 of the Alekhine Defense family; to keep the example simple, each group is taken to fill exactly one batch of 15 new moves. Without JavaScript the graph shows the suggested first batch.</figcaption>
</figure>

**The graph in Learning.** Each opening is shown this way. It marks the lines you have learned, highlights the batch prepared next, and is where you adjust that batch.

**Size.** A batch holds at most **15 new moves**. Only the moves you play count, and moves you already know from an earlier batch are not new. The catalog's 1,889 learnable lines have a median of 11 plies, about five or six of your own moves, and lines in one batch share their start, so the cap fits the main line with two or three variations. The cap is a **tunable starting value**. Memory research gives no number for chess: working memory holds about [three to five chunks](https://doi.org/10.1017/S0140525X01003922), and spaced-repetition tools such as [Anki](https://docs.ankiweb.net/deck-options.html) warn that each new item adds reviews on the following days. Before players use it, the simulator should estimate the daily review load each cap creates; real players are the final test.

</section>

<section class="card" id="order">

## How we suggest batches

<p class="bs-lead">Start with the main line; then always add the variation that comes up in the most of your games, staying in the main line's branch until everything left there is rarer than 5% of your games, and only then moving to the rest of the opening.</p>

1. **The suggested batch 1 starts with the main line:** at every move take the move played most often. It is a suggestion: you can change batch 1 like any other batch.
2. **Then always the most common variation next.** For every variation you are not ready for yet, the app knows the share of your games that reach it. The batch takes the most common one first, then the next, until it is full.
3. **The 5% threshold: the main branch first.** The main branch is everything after the main line's first opponent move, such as `2.d4` in the Caro-Kann. Batches stay inside it **as long as it still holds a variation reached in at least 5% of your games**. When every variation left there is rarer than 5%, the next batches move on to the rest of the opening, and the rare leftovers wait their turn with everything else.

<a href="#fig-example">Figure 3</a> shows the method on the Caro-Kann played as Black, with a cap of 4 new moves per batch instead of 15 to keep it small.

<figure id="fig-example">
<div class="lx-graph-wrap"><svg class="lx-graph lx-ex" viewBox="0 0 1260 800" role="img" aria-labelledby="fig-ex-t"><title id="fig-ex-t">Caro-Kann lines coloured by the batch that adds them, with the share of games reaching each line</title><rect class="lx-zone" x="374" y="40" width="870" height="530" rx="14"/><text class="lx-zone-t" x="1246" y="562" text-anchor="end">main branch after 2.d4</text><path class="lx-e is-b1" d="M200 400C310 400 290 300 400 300"/><path class="lx-e is-b1" d="M400 300C532 300 508 150 640 150"/><path class="lx-e is-b1" d="M640 150C783 150 757 70 900 70"/><path class="lx-e is-b2" d="M640 150C783 150 757 150 900 150"/><path class="lx-e is-b4" d="M640 150C783 150 757 230 900 230"/><path class="lx-e is-b2" d="M400 300C532 300 508 320 640 320"/><path class="lx-e is-b2" d="M400 300C532 300 508 390 640 390"/><path class="lx-e is-b3" d="M400 300C532 300 508 460 640 460"/><path class="lx-e is-b4" d="M400 300C532 300 508 530 640 530"/><path class="lx-e is-b3" d="M200 400C310 400 290 620 400 620"/><path class="lx-e is-b3" d="M200 400C310 400 290 690 400 690"/><path class="lx-e is-b4" d="M200 400C310 400 290 760 400 760"/><circle class="lx-d is-b1 is-head" cx="200" cy="400" r="10"/><text class="lx-t-name" x="178" y="394" text-anchor="end">Caro-Kann</text><text class="lx-t-moves" x="178" y="420" text-anchor="end">1.e4 c6</text><circle class="lx-d is-b1 is-head" cx="400" cy="300" r="10"/><text class="lx-t-moves is-strong" x="384" y="266" text-anchor="end">2.d4 d5</text><text class="lx-t-sub" x="384" y="286" text-anchor="end">main branch</text><circle class="lx-d is-b1 is-head" cx="640" cy="150" r="10"/><text class="lx-t-moves is-strong" x="624" y="116" text-anchor="end">3.e5 Bf5</text><text class="lx-t-sub" x="624" y="136" text-anchor="end">Advance</text><circle class="lx-d is-b1" cx="900" cy="70" r="10"/><text class="lx-t-moves is-strong" x="922" y="77">4.Nf3 e6 <tspan class="lx-t-pl">main line</tspan></text><text class="lx-pct is-b1" x="1200" y="78" text-anchor="end">14%</text><circle class="lx-bn is-b1" cx="1230" cy="70" r="15"/><text class="lx-bn-t" x="1230" y="76" text-anchor="middle">1</text><circle class="lx-d is-b2" cx="900" cy="150" r="10"/><text class="lx-t-moves is-strong" x="922" y="157">4.Nc3 e6</text><text class="lx-pct is-b2" x="1200" y="158" text-anchor="end">8%</text><circle class="lx-bn is-b2" cx="1230" cy="150" r="15"/><text class="lx-bn-t" x="1230" y="156" text-anchor="middle">2</text><circle class="lx-d is-b4" cx="900" cy="230" r="10"/><text class="lx-t-moves is-strong" x="922" y="237">4.h4 h5</text><text class="lx-pct is-b4 is-low" x="1200" y="238" text-anchor="end">3%</text><circle class="lx-bn is-b4" cx="1230" cy="230" r="15"/><text class="lx-bn-t" x="1230" y="236" text-anchor="middle">4</text><circle class="lx-d is-b2" cx="640" cy="320" r="10"/><text class="lx-t-moves is-strong" x="662" y="327">3.Nc3 dxe4 4.Nxe4 Bf5 <tspan class="lx-t-pl">Classical</tspan></text><text class="lx-pct is-b2" x="1200" y="328" text-anchor="end">24%</text><circle class="lx-bn is-b2" cx="1230" cy="320" r="15"/><text class="lx-bn-t" x="1230" y="326" text-anchor="middle">2</text><circle class="lx-d is-b2" cx="640" cy="390" r="10"/><text class="lx-t-moves is-strong" x="662" y="397">3.exd5 cxd5 <tspan class="lx-t-pl">Exchange</tspan></text><text class="lx-pct is-b2" x="1200" y="398" text-anchor="end">16%</text><circle class="lx-bn is-b2" cx="1230" cy="390" r="15"/><text class="lx-bn-t" x="1230" y="396" text-anchor="middle">2</text><circle class="lx-d is-b3" cx="640" cy="460" r="10"/><text class="lx-t-moves is-strong" x="662" y="467">3.Nd2 dxe4 4.Nxe4 Bf5</text><text class="lx-pct is-b3" x="1200" y="468" text-anchor="end">6%</text><circle class="lx-bn is-b3" cx="1230" cy="460" r="15"/><text class="lx-bn-t" x="1230" y="466" text-anchor="middle">3</text><circle class="lx-d is-b4" cx="640" cy="530" r="10"/><text class="lx-t-moves is-strong" x="662" y="537">3.f3 dxe4 <tspan class="lx-t-pl">Fantasy</tspan></text><text class="lx-pct is-b4 is-low" x="1200" y="538" text-anchor="end">3%</text><circle class="lx-bn is-b4" cx="1230" cy="530" r="15"/><text class="lx-bn-t" x="1230" y="536" text-anchor="middle">4</text><circle class="lx-d is-b3" cx="400" cy="620" r="10"/><text class="lx-t-moves is-strong" x="422" y="627">2.Nc3 d5 <tspan class="lx-t-pl">Two Knights</tspan></text><text class="lx-pct is-b3" x="1200" y="628" text-anchor="end">10%</text><circle class="lx-bn is-b3" cx="1230" cy="620" r="15"/><text class="lx-bn-t" x="1230" y="626" text-anchor="middle">3</text><circle class="lx-d is-b3" cx="400" cy="690" r="10"/><text class="lx-t-moves is-strong" x="422" y="697">2.c4 d5</text><text class="lx-pct is-b3" x="1200" y="698" text-anchor="end">5%</text><circle class="lx-bn is-b3" cx="1230" cy="690" r="15"/><text class="lx-bn-t" x="1230" y="696" text-anchor="middle">3</text><circle class="lx-d is-b4" cx="400" cy="760" r="10"/><text class="lx-t-moves is-strong" x="422" y="767">2.Nf3 d5</text><text class="lx-pct is-b4 is-low" x="1200" y="768" text-anchor="end">3%</text><circle class="lx-bn is-b4" cx="1230" cy="760" r="15"/><text class="lx-bn-t" x="1230" y="766" text-anchor="middle">4</text></svg>


</div>
<div class="lx-legend" aria-hidden="true"><span><i class="lx-key is-b1"></i>batch 1</span><span><i class="lx-key is-b2"></i>batch 2</span><span><i class="lx-key is-b3"></i>batch 3</span><span><i class="lx-key is-b4"></i>batch 4</span><span>% = share of your games that reach the line; <em>italic</em>: under 5%</span></div>
<figcaption><strong>Figure 3.</strong> Batch 1 is the main line, <code>c6</code>, <code>d5</code>, <code>Bf5</code> and <code>e6</code>. Batch 2 stays in the main branch: Classical 24%, Exchange 16% and <code>4.Nc3</code> 8%. Batch 3 takes <code>3.Nd2</code> 6%, the last main-branch variation above 5%; what is left there, <code>3.f3</code> and <code>4.h4</code>, is under 5%, so the batch moves on to <code>2.Nc3</code> 10% and <code>2.c4</code> 5%. Batch 4 takes the rest. <strong>The percentages are invented to show the method;</strong> the app will use the data team's game counts. Moves and names are real Caro-Kann lines.</figcaption>
</figure>

The order mixes depths: <code>3.exd5</code> on move 3 comes before <code>2.Nc3</code> on move 2, because more of your games reach it. Every such variation hangs off moves you already know, so nothing has a gap in front of it, and each review of it also repeats the main line it starts from. In the app the main line and the shares come from the data team's game counts for every position of the catalog; [what is open](#open) lists it.

| Order | What happens | Why it is not proposed |
|---|---|---|
| Finish the main line's whole branch first | Deep moves of the main line come before common early variations | A deep main-line move can be reached in a few percent of games while an early variation is reached in many; the branch can hold dozens of lines (235 of the catalog's 293 Sicilian lines start with `2.Nf3`) |
| Cover every move number before the next | Many short starts, no line deep enough to reach a playable middlegame | Spends the cap on moves that are common at their move number but rarely reached overall |

</section>

<section class="card" id="rules">

## Rules any batch must follow

<p class="bs-lead">You may change any prepared batch, the first one included, but only within four rules: one move at each of your turns, any number of the opponent's moves, no gaps, and the cap.</p>

<div class="bs-checks lx-rules">
<div class="bs-check"><span class="bs-badge bs-ok">Rule 1</span><h3>One move at each of your turns</h3><p>After <code>5.f4</code> you keep <code>5...dxe5</code>, <code>5...g6</code>, <code>5...g5</code> or <code>5...Bf5</code>. Keeping one greys out the others and every line below them. Two answers in one position would conflict in a review.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 2</span><h3>Any number of the opponent's moves</h3><p>After <code>4...Nb6</code> you may cover <code>5.exd6</code>, <code>5.f4</code>, <code>5.c5</code> and <code>5.Nf3</code>. Each leads to a different position with its own single answer, so rule 1 still holds.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 3</span><h3>No gaps</h3><p>A line can be added only when the moves leading to it are learned or in the same batch. Tartakower stays locked until the Main Line's moves are covered.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Rule 4</span><h3>The cap</h3><p>When the batch reaches 15 new moves, the remaining branches grey out for the next batch.</p></div>
</div>

Rules 1 and 2 work together: every position you can reach in the batch has exactly one correct move, which is also what lets Repeating grade you. Rules 1 and 3 always hold, because breaking them makes a batch impossible to learn or to review. The cap of rule 4 is a setting.

</section>

<section class="card" id="why-popularity">

## Why we are choosing batches by popularity

<p class="bs-lead">The app prepares each batch from how often real games reach each position, and you adjust it within the rules, instead of leaving the choice to you: user choice tends to pick your own alternatives and too many lines.</p>

Learning in the app today lets you pick any line. For batches, three ways of choosing were compared; the grid below scores each against what a batch must do.

<figure id="fig-choice">
<div class="lx-grid-wrap" role="region" aria-label="Comparison of ways to choose a batch" tabindex="0">
<table class="lx-grid">
<thead><tr><th>What a batch must do</th><th class="is-chosen">Popularity, adjusted within the rules (proposed)</th><th>User choice</th><th>Popularity at your rating</th></tr></thead>
<tbody>
<tr><td>Prepare for what you will actually face</td><td class="is-yes">Yes: the most-reached positions first</td><td class="is-no">Only if you already know your opponents</td><td class="is-yes">Yes, closest to your games</td></tr>
<tr><td>Avoid two answers in one position</td><td class="is-yes">Rule 1 is built in</td><td class="is-no">Players tend to pick famous names, often their own alternatives</td><td class="is-yes">Yes</td></tr>
<tr><td>Keep the review load in check</td><td class="is-yes">The cap applies</td><td class="is-no">Players tend to pick too much at once</td><td class="is-yes">The cap applies</td></tr>
<tr><td>Work for a beginner with no history</td><td class="is-yes">Yes</td><td class="is-part">Only with outside help</td><td class="is-yes">Yes</td></tr>
<tr><td>Work with data the project can get</td><td class="is-yes">Game counts per position</td><td class="is-yes">Needs no data</td><td class="is-part">Counts split by rating band</td></tr>
</tbody>
</table>
</div>
<figcaption><strong>Figure 4.</strong> Each column is one way of choosing a batch and each row one requirement. User choice fails three of them. Popularity at your rating is the proposed later improvement, once counts by rating band exist. Source: this proposal.</figcaption>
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

## A batch is studied in three sessions on different days

<p class="bs-lead">Session 1 shows the new moves, then lets you play them with help only after a mistake, then without help; sessions 2 and 3 are recall without help, on two later days, all three <strong>within four days</strong>.</p>

<figure id="fig-study">
<div class="lx-days">
<div class="lx-day"><span class="lx-day-k">Day 0 · session 1</span>
<ol class="lx-phases">
<li><b>Show</b><small>Arrows on every new move, starting where each line leaves what you know, with the split pointed out: "here White plays <code>3.Nc3</code>, not <code>3.e5</code>".</small></li>
<li><b>Fading help</b><small>You play the lines. No arrow at first; it appears after a wrong move or when you ask.</small></li>
<li><b>Recall without help</b><small>The app plays the opponent and brings up every line. A line you miss comes back later in the session. Done when each line is right once.</small></li>
</ol></div>
<div class="lx-day"><span class="lx-day-k">Day 1 or 2 · session 2</span><ol class="lx-phases"><li><b>Recall without help</b><small>A mistake shows the right move and the line comes back later. Done when each line is right once.</small></li></ol></div>
<div class="lx-day"><span class="lx-day-k">Day 2 or 3 · session 3</span><ol class="lx-phases"><li><b>Recall without help</b><small>As session 2. Then the batch has finished studying and its lines enter Repeating.</small></li></ol></div>
</div>
<figcaption><strong>Figure 5.</strong> The three study sessions of one batch: session 1 on day 0, session 2 on day 1 or 2, session 3 on day 2 or 3, all on different days within four days counted from session 1 as day 0. Only session 1 shows moves; sessions 2 and 3 test recall. Source: this proposal.</figcaption>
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


</section>

<section class="card" id="open">

## Learning's numbers are starting values, and three things are still open

<p class="bs-lead">The cap, the 5% threshold, the three sessions in four days and the three openings in study are all tunable; the game counts that decide how popular each line is, how many daily reviews the cap of 15 creates, and one detail of filling a batch are still open.</p>

<div class="bs-specs">
<div><span class="bs-label">New moves per batch</span><b>15</b></div>
<div><span class="bs-label">Main-branch threshold</span><b>5%<small> of games</small></b></div>
<div><span class="bs-label">Study sessions</span><b>3<small> in 4 days</small></b></div>
<div><span class="bs-label">Openings in study</span><b>3<small> at once</small></b></div>
</div>

<div class="bs-board lx-board">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Team confirmation</b><span>This page and its companion are a proposal. Once confirmed, the project context, the App &amp; Practice record and an implementation plan are updated before any building starts.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Game counts that decide popularity</b><span>For the data team: how many games reach every position of the catalog tree, matched by move sequence over all ratings. These counts decide how popular each line is, so they set the main line and the order of the batches. Leaving out bullet games is suggested, not decided.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Daily reviews created by the cap</b><span>Every move you learn comes back as reviews in the following days and weeks. The simulator team checks how many reviews per day a batch of 15 moves creates, and compares it with smaller or larger batches, so that the cap does not leave players with more reviews than they can do.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Filling a batch to the cap</b><span>When the next candidate does not fit, the batch stops rather than skipping to a smaller one further down. Suggested, not yet agreed.</span></div>
</div>

One recorded decision would change once this is confirmed: the first review on the next day, whose role study sessions 2 and 3 take over for new batches ([first-review timing](docs.open.first-review-timing.md.html)). What changes in Repeating is on [its page](repeating-redesign.html#changes).

</section>
