+++
toc = []
title = "Grading a review"
slug = "session-grading"
description = "How Tempo grades a full review today, and a proposal for grading two opening lines that share moves and ending a failed review."
brand_sub = "mistake limits · time bands · FSRS grade"
components = ["toc", "nav", "code", "filelinks"]
page_css = ["build-sheet.css", "session-grading/session-grading.css"]
math = true
+++

<!-- tab: How grading works today -->

# Grading a review

<section class="card" id="rule">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · the rule</p>
<p class="slide-title">Mistakes decide first; only below the limit does time pick the grade</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 400" class="sgv sg-w" role="img" aria-label="Three reviews of one 10-move line, whose mistake limit is 2. One mistake and a mean of 1000 ms: below the limit, Fast, Good. One mistake and a mean of 4000 ms: below the limit, Slow, Hard. Three mistakes: over the limit, Again, and the time is not used."><text x="20" y="26" font-size="18" class="g-d g-m">THE SAME 10-MOVE LINE, REVIEWED THREE TIMES</text><text x="530" y="26" font-size="18" class="g-w g-h g-m">1 · MISTAKES</text><text x="770" y="26" font-size="18" class="g-a g-h g-m">2 · TIME BAND</text><text x="1000" y="26" font-size="18" class="g-d g-c g-m">GRADE</text><circle cx="36" cy="88" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="88" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="80" x2="90" y2="96" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="96" x2="90" y2="80" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="174" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="220" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="132" font-size="18" class="g-s">1 mistake · 8 timed moves at 1000 ms</text><line x1="486" y1="88" x2="514" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M522 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="55" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="633" y="84" font-size="21" class="g-c g-b">k = 1, limit 2</text><text x="633" y="109" font-size="18" class="g-s g-c">below the limit</text><line x1="740" y1="88" x2="756" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M764 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="768" y="55" width="170" height="66" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="853" y="84" font-size="21" class="g-c g-b">mean 1000 ms</text><text x="853" y="109" font-size="18" class="g-s g-c">Fast</text><line x1="940" y1="88" x2="950" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M958 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="960" y="63" width="82" height="50" rx="25" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="2"/><text x="1001" y="95.6" font-size="21" class="g-c g-b">Good</text><circle cx="36" cy="196" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="196" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="188" x2="90" y2="204" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="204" x2="90" y2="188" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="174" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="220" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="240" font-size="18" class="g-s">1 mistake · 8 timed moves at 4000 ms</text><line x1="486" y1="196" x2="514" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M522 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="163" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="633" y="192" font-size="21" class="g-c g-b">k = 1, limit 2</text><text x="633" y="217" font-size="18" class="g-s g-c">below the limit</text><line x1="740" y1="196" x2="756" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M764 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="768" y="163" width="170" height="66" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="853" y="192" font-size="21" class="g-c g-b">mean 4000 ms</text><text x="853" y="217" font-size="18" class="g-s g-c">Slow</text><line x1="940" y1="196" x2="950" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M958 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="960" y="171" width="82" height="50" rx="25" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="2"/><text x="1001" y="203.6" font-size="21" class="g-c g-b">Hard</text><circle cx="36" cy="304" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="296" x2="90" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="312" x2="90" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="120" y1="296" x2="136" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="120" y1="312" x2="136" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="174" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="166" y1="296" x2="182" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="166" y1="312" x2="182" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="220" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="348" font-size="18" class="g-s">3 mistakes · 6 timed moves at 1000 ms</text><line x1="486" y1="304" x2="514" y2="304" stroke="#7d8896" stroke-width="2"/><path d="M522 304 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="271" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ff7b72" stroke-width="2"/><text x="633" y="300" font-size="21" class="g-c g-b">k = 3, limit 2</text><text x="633" y="325" font-size="18" class="g-r g-c">over the limit</text><rect x="768" y="271" width="170" height="66" rx="8" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="853" y="310" font-size="18" class="g-d g-c">not used</text><line x1="740" y1="304" x2="768" y2="304" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="3 3"/><path d="M738 324 h6 q12 0 12 12 v6 q0 12 12 12 h170 q12 0 12 -12 v-6" fill="none" stroke="#ff7b72" stroke-width="2"/><path d="M950 326 l-6 10 h12z" fill="#ff7b72"/><rect x="960" y="279" width="82" height="50" rx="25" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="2"/><text x="1001" y="311.6" font-size="21" class="g-c g-b">Again</text><circle cx="30" cy="382" r="9" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="46" y="388" font-size="18" class="g-s">timed move</text><circle cx="196" cy="382" r="9" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="191.5" y1="377.5" x2="200.5" y2="386.5" stroke="#ff7b72" stroke-width="2.5"/><line x1="191.5" y1="386.5" x2="200.5" y2="377.5" stroke="#ff7b72" stroke-width="2.5"/><text x="212" y="388" font-size="18" class="g-s">mistake, not timed</text><circle cx="420" cy="382" r="9" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><text x="436" y="388" font-size="18" class="g-s">first move, not timed</text><text x="1042" y="388" font-size="18" class="g-d g-e">limit for 8–12 moves: 2</text></svg><svg viewBox="0 0 340 382" class="sgv sg-n" role="img" aria-label="Three reviews of one 10-move line with limit 2: one mistake and mean 1000 ms is Good; one mistake and mean 4000 ms is Hard; three mistakes is Again without looking at time."><circle cx="10" cy="12" r="7" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="22" y="17" font-size="14" class="g-s">timed</text><circle cx="84" cy="12" r="7" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="80.5" y1="8.5" x2="87.5" y2="15.5" stroke="#ff7b72" stroke-width="2.5"/><line x1="80.5" y1="15.5" x2="87.5" y2="8.5" stroke="#ff7b72" stroke-width="2.5"/><text x="96" y="17" font-size="14" class="g-s">mistake</text><circle cx="170" cy="12" r="7" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><text x="182" y="17" font-size="14" class="g-s">first move</text><text x="0" y="42" font-size="14.5" class="g-d">One 10-move line, limit 2</text><circle cx="12" cy="76" r="9.5" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="35.5" cy="76" r="9.5" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="30.8" y1="71.2" x2="40.2" y2="80.8" stroke="#ff7b72" stroke-width="2.5"/><line x1="30.8" y1="80.8" x2="40.2" y2="71.2" stroke="#ff7b72" stroke-width="2.5"/><circle cx="59" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="82.5" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="106" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="129.5" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="153" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="176.5" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="200" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="223.5" cy="76" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><rect x="254" y="60" width="84" height="32" rx="16" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="2"/><text x="296" y="81.8" font-size="16" class="g-c g-b">Good</text><text x="0" y="110" font-size="14.5">1 · k = 1, limit 2: below the limit</text><text x="0" y="130" font-size="14.5">2 · mean 1000 ms: Fast</text><circle cx="12" cy="180" r="9.5" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="35.5" cy="180" r="9.5" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="30.8" y1="175.2" x2="40.2" y2="184.8" stroke="#ff7b72" stroke-width="2.5"/><line x1="30.8" y1="184.8" x2="40.2" y2="175.2" stroke="#ff7b72" stroke-width="2.5"/><circle cx="59" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="82.5" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="106" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="129.5" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="153" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="176.5" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="200" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="223.5" cy="180" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><rect x="254" y="164" width="84" height="32" rx="16" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="2"/><text x="296" y="185.8" font-size="16" class="g-c g-b">Hard</text><text x="0" y="214" font-size="14.5">1 · k = 1, limit 2: below the limit</text><text x="0" y="234" font-size="14.5">2 · mean 4000 ms: Slow</text><circle cx="12" cy="284" r="9.5" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="35.5" cy="284" r="9.5" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="30.8" y1="279.2" x2="40.2" y2="288.8" stroke="#ff7b72" stroke-width="2.5"/><line x1="30.8" y1="288.8" x2="40.2" y2="279.2" stroke="#ff7b72" stroke-width="2.5"/><circle cx="59" cy="284" r="9.5" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="54.2" y1="279.2" x2="63.8" y2="288.8" stroke="#ff7b72" stroke-width="2.5"/><line x1="54.2" y1="288.8" x2="63.8" y2="279.2" stroke="#ff7b72" stroke-width="2.5"/><circle cx="82.5" cy="284" r="9.5" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="77.8" y1="279.2" x2="87.2" y2="288.8" stroke="#ff7b72" stroke-width="2.5"/><line x1="77.8" y1="288.8" x2="87.2" y2="279.2" stroke="#ff7b72" stroke-width="2.5"/><circle cx="106" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="129.5" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="153" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="176.5" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="200" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="223.5" cy="284" r="9.5" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><rect x="254" y="268" width="84" height="32" rx="16" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="2"/><text x="296" y="289.8" font-size="16" class="g-c g-b">Again</text><text x="0" y="318" font-size="14.5" class="g-r">1 · k = 3, limit 2: over the limit</text><text x="0" y="338" font-size="14.5" class="g-d">2 · time not used</text></svg></figure></div>
<p class="slide-scope">Test vectors 8 and 9 of the record and one review with 3 mistakes · rule decided on 2026-11-16, run by the app and the simulator · time values not yet calibrated on people</p>
<!-- /slide -->

## A review is graded by its mistakes first and its time second

<p class="bs-lead">A finished Repeating review is Again when it has more mistakes than its line length allows; otherwise the mean time of the moves the player knew picks Easy, Good or Hard.</p>

<figure id="fig-rule">
<div>
<svg viewBox="0 0 1050 400" class="sgv" role="img" aria-labelledby="fig-rule-svg-title fig-rule-svg-desc" style="display:block;width:100%;max-width:1100px;height:auto"><title id="fig-rule-svg-title">Three reviews of one 10-move line pass the mistake check, then the time check</title><desc id="fig-rule-svg-desc">Three reviews of one 10-move line, whose mistake limit is 2. One mistake and a mean of 1000 ms: below the limit, Fast, Good. One mistake and a mean of 4000 ms: below the limit, Slow, Hard. Three mistakes: over the limit, Again, and the time is not used.</desc><text x="20" y="26" font-size="18" class="g-d g-m">THE SAME 10-MOVE LINE, REVIEWED THREE TIMES</text><text x="530" y="26" font-size="18" class="g-w g-h g-m">1 · MISTAKES</text><text x="770" y="26" font-size="18" class="g-a g-h g-m">2 · TIME BAND</text><text x="1000" y="26" font-size="18" class="g-d g-c g-m">GRADE</text><circle cx="36" cy="88" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="88" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="80" x2="90" y2="96" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="96" x2="90" y2="80" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="174" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="220" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="88" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="132" font-size="18" class="g-s">1 mistake · 8 timed moves at 1000 ms</text><line x1="486" y1="88" x2="514" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M522 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="55" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="633" y="84" font-size="21" class="g-c g-b">k = 1, limit 2</text><text x="633" y="109" font-size="18" class="g-s g-c">below the limit</text><line x1="740" y1="88" x2="756" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M764 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="768" y="55" width="170" height="66" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="853" y="84" font-size="21" class="g-c g-b">mean 1000 ms</text><text x="853" y="109" font-size="18" class="g-s g-c">Fast</text><line x1="940" y1="88" x2="950" y2="88" stroke="#7d8896" stroke-width="2"/><path d="M958 88 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="960" y="63" width="82" height="50" rx="25" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="2"/><text x="1001" y="95.6" font-size="21" class="g-c g-b">Good</text><circle cx="36" cy="196" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="196" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="188" x2="90" y2="204" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="204" x2="90" y2="188" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="174" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="220" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="196" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="240" font-size="18" class="g-s">1 mistake · 8 timed moves at 4000 ms</text><line x1="486" y1="196" x2="514" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M522 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="163" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="633" y="192" font-size="21" class="g-c g-b">k = 1, limit 2</text><text x="633" y="217" font-size="18" class="g-s g-c">below the limit</text><line x1="740" y1="196" x2="756" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M764 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="768" y="163" width="170" height="66" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="853" y="192" font-size="21" class="g-c g-b">mean 4000 ms</text><text x="853" y="217" font-size="18" class="g-s g-c">Slow</text><line x1="940" y1="196" x2="950" y2="196" stroke="#7d8896" stroke-width="2"/><path d="M958 196 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="960" y="171" width="82" height="50" rx="25" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="2"/><text x="1001" y="203.6" font-size="21" class="g-c g-b">Hard</text><circle cx="36" cy="304" r="16" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><circle cx="82" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="74" y1="296" x2="90" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="74" y1="312" x2="90" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="128" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="120" y1="296" x2="136" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="120" y1="312" x2="136" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="174" cy="304" r="16" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="166" y1="296" x2="182" y2="312" stroke="#ff7b72" stroke-width="2.5"/><line x1="166" y1="312" x2="182" y2="296" stroke="#ff7b72" stroke-width="2.5"/><circle cx="220" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="266" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="312" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="358" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="404" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><circle cx="450" cy="304" r="16" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="20" y="348" font-size="18" class="g-s">3 mistakes · 6 timed moves at 1000 ms</text><line x1="486" y1="304" x2="514" y2="304" stroke="#7d8896" stroke-width="2"/><path d="M522 304 l-8 -4.8 v9.6z" fill="#7d8896"/><rect x="528" y="271" width="210" height="66" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ff7b72" stroke-width="2"/><text x="633" y="300" font-size="21" class="g-c g-b">k = 3, limit 2</text><text x="633" y="325" font-size="18" class="g-r g-c">over the limit</text><rect x="768" y="271" width="170" height="66" rx="8" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="853" y="310" font-size="18" class="g-d g-c">not used</text><line x1="740" y1="304" x2="768" y2="304" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="3 3"/><path d="M738 324 h6 q12 0 12 12 v6 q0 12 12 12 h170 q12 0 12 -12 v-6" fill="none" stroke="#ff7b72" stroke-width="2"/><path d="M950 326 l-6 10 h12z" fill="#ff7b72"/><rect x="960" y="279" width="82" height="50" rx="25" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="2"/><text x="1001" y="311.6" font-size="21" class="g-c g-b">Again</text><circle cx="30" cy="382" r="9" fill="#39d2c0" fill-opacity="0.25" stroke="#39d2c0" stroke-width="2"/><text x="46" y="388" font-size="18" class="g-s">timed move</text><circle cx="196" cy="382" r="9" fill="#ff7b72" fill-opacity="0.18" stroke="#ff7b72" stroke-width="2"/><line x1="191.5" y1="377.5" x2="200.5" y2="386.5" stroke="#ff7b72" stroke-width="2.5"/><line x1="191.5" y1="386.5" x2="200.5" y2="377.5" stroke="#ff7b72" stroke-width="2.5"/><text x="212" y="388" font-size="18" class="g-s">mistake, not timed</text><circle cx="420" cy="382" r="9" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><text x="436" y="388" font-size="18" class="g-s">first move, not timed</text><text x="1042" y="388" font-size="18" class="g-d g-e">limit for 8–12 moves: 2</text></svg>
</div>
<figcaption><strong>Figure 1.</strong> Three reviews of the same 10-move line, whose mistake limit is 2. The first two are test vectors 8 and 9 of the <a href="session-grading-record.html#37-test-vectors">record</a>; the third applies the <a href="session-grading-record.html#35-decision-procedure">decision procedure</a> to 3 mistakes. Generator: <code>page_figures.py</code> in the topic folder (<a href="session-grading-record.html#page-presentation-and-numeric-sources">record</a>).</figcaption>
</figure>

[Figure 1](#fig-rule) shows the order of the two checks. The first review has 1 mistake, below the line's limit of 2, so the time decides: its 8 timed moves average 1000 ms, which is Fast, and with a mistake Fast gives Good. The second review has the same mistake but averages 4000 ms, Slow, and becomes Hard. The third has 3 mistakes, over the limit: it is Again, and its time is never looked at.

The rule uses two signals, recall counted as mistakes and fluency measured as time, and no third. It receives one finished review and returns one grade; it optimizes nothing and has no per-player settings. Five terms carry the rest of this page:

- **$M$** is the number of moves the player plays in the line. Opponent moves do not count.
- **A mistake** is a player move whose first attempt was wrong; further wrong attempts on the same move add nothing. **$k$** is the number of mistakes.
- **The mistake limit $L(M)$** is the most mistakes a review may have without being Again.
- **The Good limit $G(M) = \max(0,\ L(M) - 1)$** is the most mistakes a review may have and still be Good.
- **$\bar{T}$** is the mean time of the timed moves, defined in [the time chapter](#time).

<div class="bs-checks">
<div class="bs-check"><span class="bs-badge bs-ok">Decided</span><h3>Rule decided on 2026-11-16</h3><p>Mistake limits by line length, four time bands, Easy only without mistakes.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Implemented</span><h3>The app and the simulator run it</h3><p>Since commit <code>52e9535</code>. Synthetic data and weights were regenerated under it; older ones used <a href="#earlier-rule">the earlier rule</a>.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Not calibrated</span><h3>The time values are starting values</h3><p>Chosen from published orders of magnitude, not from human data; <a href="#next">the last chapter</a> says how they will be checked.</p></div>
</div>

The [session grading record](session-grading-record.html#3-the-decided-rule) is the canonical text of the rule; its [decisions section](session-grading-record.html#7-decisions-and-rationale) gives each choice with its reason and the alternatives not taken.

</section>

<section class="card" id="mistake-limits">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · mistake limits</p>
<p class="slide-title">Limits that grow with line length stop chance slips from failing long lines</p>
<div class="slide-main"><div class="slide-split is-wide-side"><figure class="sg-face"><svg viewBox="0 0 780 420" class="sgv sg-w" role="img" aria-label="Again chance by line length at per-move recall 0.9. Any mistake gives Again climbs from 27% to 77%; the decided limits 0, 1, 2 and 3 keep it between 3% and 15% from 4 moves up."><rect x="70" y="36.6" width="58.3" height="315.4" fill="#18202b"/><text x="99.2" y="65.1" font-size="23.8" class="g-a g-c g-b">0</text><rect x="128.3" y="36.6" width="233.3" height="315.4" fill="#131922"/><text x="245" y="65.1" font-size="23.8" class="g-a g-c g-b">1</text><rect x="361.7" y="36.6" width="291.7" height="315.4" fill="#18202b"/><text x="507.5" y="65.1" font-size="23.8" class="g-a g-c g-b">2</text><rect x="653.3" y="36.6" width="116.7" height="315.4" fill="#131922"/><text x="711.7" y="65.1" font-size="23.8" class="g-a g-c g-b">3</text><text x="64" y="65.1" font-size="19" class="g-d g-e">limit</text><line x1="70" y1="352" x2="770" y2="352" stroke="#2f3b4a" stroke-width="1"/><text x="64" y="358.6" font-size="19" class="g-d g-e">0%</text><line x1="70" y1="285.5" x2="770" y2="285.5" stroke="#2f3b4a" stroke-width="1"/><text x="64" y="292.1" font-size="19" class="g-d g-e">20%</text><line x1="70" y1="219" x2="770" y2="219" stroke="#2f3b4a" stroke-width="1"/><text x="64" y="225.7" font-size="19" class="g-d g-e">40%</text><line x1="70" y1="152.5" x2="770" y2="152.5" stroke="#2f3b4a" stroke-width="1"/><text x="64" y="159.2" font-size="19" class="g-d g-e">60%</text><line x1="70" y1="86" x2="770" y2="86" stroke="#2f3b4a" stroke-width="1"/><text x="64" y="92.7" font-size="19" class="g-d g-e">80%</text><text x="99.2" y="378.6" font-size="19" class="g-s g-c">3</text><text x="157.5" y="378.6" font-size="19" class="g-s g-c">4</text><text x="215.8" y="378.6" font-size="19" class="g-s g-c">5</text><text x="274.2" y="378.6" font-size="19" class="g-s g-c">6</text><text x="332.5" y="378.6" font-size="19" class="g-s g-c">7</text><text x="390.8" y="378.6" font-size="19" class="g-s g-c">8</text><text x="449.2" y="378.6" font-size="19" class="g-s g-c">9</text><text x="507.5" y="378.6" font-size="19" class="g-s g-c">10</text><text x="565.8" y="378.6" font-size="19" class="g-s g-c">11</text><text x="624.2" y="378.6" font-size="19" class="g-s g-c">12</text><text x="682.5" y="378.6" font-size="19" class="g-s g-c">13</text><text x="740.8" y="378.6" font-size="19" class="g-s g-c">14</text><polyline points="99.2,262.2 157.5,238.9 215.8,215.7 274.2,195.7 332.5,179.1 390.8,162.5 449.2,149.2 507.5,135.9 565.8,122.6 624.2,112.6 682.5,102.6 740.8,96.0" fill="none" stroke="#7d8896" stroke-width="2.5" stroke-dasharray="7 6" stroke-linejoin="round"/><polyline points="99.2,262.2 157.5,335.4 215.8,325.4 274.2,315.4 332.5,302.1 390.8,338.7 449.2,335.4 507.5,328.7 565.8,322.1 624.2,315.4 682.5,342.0 740.8,338.7" fill="none" stroke="#39d2c0" stroke-width="4.5" stroke-linejoin="round"/><circle cx="99.2" cy="262.2" r="5" fill="#39d2c0"/><circle cx="157.5" cy="335.4" r="5" fill="#39d2c0"/><circle cx="215.8" cy="325.4" r="5" fill="#39d2c0"/><circle cx="274.2" cy="315.4" r="5" fill="#39d2c0"/><circle cx="332.5" cy="302.1" r="5" fill="#39d2c0"/><circle cx="390.8" cy="338.7" r="5" fill="#39d2c0"/><circle cx="449.2" cy="335.4" r="5" fill="#39d2c0"/><circle cx="507.5" cy="328.7" r="5" fill="#39d2c0"/><circle cx="565.8" cy="322.1" r="5" fill="#39d2c0"/><circle cx="624.2" cy="315.4" r="5" fill="#39d2c0"/><circle cx="682.5" cy="342" r="5" fill="#39d2c0"/><circle cx="740.8" cy="338.7" r="5" fill="#39d2c0"/><text x="740.8" y="122.6" font-size="19" class="g-s g-c g-b">77%</text><text x="332.5" y="290.7" font-size="19" class="g-a g-c g-b">15%</text><text x="682.5" y="328.7" font-size="19" class="g-a g-c g-b">3%</text><text x="99.2" y="248.9" font-size="19" class="g-a g-c g-b">27%</text><text x="420" y="400" font-size="19" class="g-d g-c">player moves in the line</text><line x1="72" y1="16" x2="112" y2="16" stroke="#7d8896" stroke-width="2.5" stroke-dasharray="7 6"/><text x="120" y="22" font-size="19" class="g-s">any mistake gives Again (earlier rule)</text><line x1="470" y1="16" x2="510" y2="16" stroke="#39d2c0" stroke-width="4.5"/><text x="518" y="22" font-size="19" class="g-b">decided limits</text></svg><svg viewBox="0 0 340 300" class="sgv sg-n" role="img" aria-label="Again chance by line length at recall 0.9: any mistake climbs to 77%; the decided limits stay between 3% and 15% from 4 moves up."><rect x="40" y="27.6" width="24.7" height="208.4" fill="#18202b"/><text x="52.3" y="48.6" font-size="17.5" class="g-a g-c g-b">0</text><rect x="64.7" y="27.6" width="98.7" height="208.4" fill="#131922"/><text x="114" y="48.6" font-size="17.5" class="g-a g-c g-b">1</text><rect x="163.3" y="27.6" width="123.3" height="208.4" fill="#18202b"/><text x="225" y="48.6" font-size="17.5" class="g-a g-c g-b">2</text><rect x="286.7" y="27.6" width="49.3" height="208.4" fill="#131922"/><text x="311.3" y="48.6" font-size="17.5" class="g-a g-c g-b">3</text><text x="34" y="48.6" font-size="14" class="g-d g-e">limit</text><line x1="40" y1="236" x2="336" y2="236" stroke="#2f3b4a" stroke-width="1"/><text x="34" y="240.9" font-size="14" class="g-d g-e">0%</text><line x1="40" y1="193" x2="336" y2="193" stroke="#2f3b4a" stroke-width="1"/><text x="34" y="197.9" font-size="14" class="g-d g-e">20%</text><line x1="40" y1="150" x2="336" y2="150" stroke="#2f3b4a" stroke-width="1"/><text x="34" y="154.9" font-size="14" class="g-d g-e">40%</text><line x1="40" y1="107" x2="336" y2="107" stroke="#2f3b4a" stroke-width="1"/><text x="34" y="111.9" font-size="14" class="g-d g-e">60%</text><line x1="40" y1="64" x2="336" y2="64" stroke="#2f3b4a" stroke-width="1"/><text x="34" y="68.9" font-size="14" class="g-d g-e">80%</text><text x="52.3" y="255.6" font-size="14" class="g-s g-c">3</text><text x="77" y="255.6" font-size="14" class="g-s g-c">4</text><text x="101.7" y="255.6" font-size="14" class="g-s g-c">5</text><text x="126.3" y="255.6" font-size="14" class="g-s g-c">6</text><text x="151" y="255.6" font-size="14" class="g-s g-c">7</text><text x="175.7" y="255.6" font-size="14" class="g-s g-c">8</text><text x="200.3" y="255.6" font-size="14" class="g-s g-c">9</text><text x="225" y="255.6" font-size="14" class="g-s g-c">10</text><text x="249.7" y="255.6" font-size="14" class="g-s g-c">11</text><text x="274.3" y="255.6" font-size="14" class="g-s g-c">12</text><text x="299" y="255.6" font-size="14" class="g-s g-c">13</text><text x="323.7" y="255.6" font-size="14" class="g-s g-c">14</text><polyline points="52.3,177.9 77.0,162.9 101.7,147.8 126.3,134.9 151.0,124.2 175.7,113.5 200.3,104.8 225.0,96.2 249.7,87.7 274.3,81.2 299.0,74.8 323.7,70.4" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="7 6" stroke-linejoin="round"/><polyline points="52.3,177.9 77.0,225.2 101.7,218.8 126.3,212.3 151.0,203.8 175.7,227.4 200.3,225.2 225.0,220.9 249.7,216.7 274.3,212.3 299.0,229.6 323.7,227.4" fill="none" stroke="#39d2c0" stroke-width="3" stroke-linejoin="round"/><circle cx="52.3" cy="177.9" r="3.5" fill="#39d2c0"/><circle cx="77" cy="225.2" r="3.5" fill="#39d2c0"/><circle cx="101.7" cy="218.8" r="3.5" fill="#39d2c0"/><circle cx="126.3" cy="212.3" r="3.5" fill="#39d2c0"/><circle cx="151" cy="203.8" r="3.5" fill="#39d2c0"/><circle cx="175.7" cy="227.4" r="3.5" fill="#39d2c0"/><circle cx="200.3" cy="225.2" r="3.5" fill="#39d2c0"/><circle cx="225" cy="220.9" r="3.5" fill="#39d2c0"/><circle cx="249.7" cy="216.7" r="3.5" fill="#39d2c0"/><circle cx="274.3" cy="212.3" r="3.5" fill="#39d2c0"/><circle cx="299" cy="229.6" r="3.5" fill="#39d2c0"/><circle cx="323.7" cy="227.4" r="3.5" fill="#39d2c0"/><text x="323.7" y="90" font-size="14" class="g-s g-c g-b">77%</text><text x="151" y="195.3" font-size="14" class="g-a g-c g-b">15%</text><text x="299" y="219.8" font-size="14" class="g-a g-c g-b">3%</text><text x="58.3" y="168.1" font-size="14" class="g-a g-c g-b">27%</text><text x="188" y="272" font-size="14" class="g-d g-c">player moves in the line</text><line x1="0" y1="10" x2="26" y2="10" stroke="#7d8896" stroke-width="2" stroke-dasharray="6 5"/><text x="32" y="15" font-size="14" class="g-s">any mistake gives Again</text><line x1="190" y1="10" x2="216" y2="10" stroke="#39d2c0" stroke-width="3"/><text x="222" y="15" font-size="14" class="g-b">decided limits</text></svg></figure>
<div class="slide-stats">
<div class="slide-stat"><b>9.5%</b><span>Again over the catalog with the decided limits, at per-move recall 0.9</span></div>
<div class="slide-stat is-warm"><b>29.4%</b><span>at recall 0.8: Again still rises steeply when the line is forgotten</span></div>
<div class="slide-stat is-plain"><b>45.4%</b><span>at recall 0.9 if any mistake gave Again</span></div>
</div></div></div>
<p class="slide-scope">Design arithmetic, not a measurement: each move right independently with chance 0.9 (0.8 for the second number) · catalog of 2,719 lines · 3-move lines stay at 27%</p>
<!-- /slide -->

## Longer lines may have more mistakes before the review counts as forgotten

<p class="bs-lead">The limit is 0 mistakes on lines of 3 moves or fewer, 1 on 4–7, 2 on 8–12 and 3 on 13 or more; one mistake more than the limit gives Again.</p>

<div class="scroll" role="region" aria-label="Mistake limits by line length; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:620px">

| Line length $M$ | Mistake limit $L(M)$ | Good limit $G(M)$ | Lines in the catalog |
|---|---|---|---|
| 3 or fewer | 0 | 0 | 164 (6.0%) |
| 4–7 | 1 | 0 | 2,000 (73.6%) |
| 8–12 | 2 | 1 | 528 (19.4%) |
| 13 or more | 3 | 2 | 27 (1.0%) |

</div>
</div>

The catalog counts are measured on the 2,719 lines of the app's catalog ([record section 8.1](session-grading-record.html#81-catalog-line-lengths-measured)). With a largest limit of 3, a review with 4 mistakes is Again on every line.

<figure id="fig-again-chance">
<div>
<svg viewBox="0 0 780 420" role="img" aria-labelledby="again-title again-desc" style="display:block;width:100%;max-width:1100px;height:auto">
<title id="again-title">Again chance by line length at per-move recall 0.9, for the four compared mistake rules</title>
<desc id="again-desc">With any mistake giving Again, the Again chance climbs from 27% on 3-move lines to 77% on 14-move lines. The decided limits keep it between 3% and 15% for lines of 4 to 14 moves: it rises within each length band and drops where the limit rises, from 15% at 7 moves to 4% at 8. 3-move lines stay at 27% under every rule. Design arithmetic assuming independent per-move recall, not a measurement.</desc>
<rect x="82" y="60" width="56" height="300" fill="#18202b"/>
<text x="110" y="80" text-anchor="middle" font-size="13" font-weight="700" fill="#e6edf3">3 moves</text>
<text x="110" y="97" text-anchor="middle" font-size="13" fill="#39d2c0">limit 0</text>
<rect x="138" y="60" width="224" height="300" fill="#131922"/>
<text x="250" y="80" text-anchor="middle" font-size="13" font-weight="700" fill="#e6edf3">4–7 moves</text>
<text x="250" y="97" text-anchor="middle" font-size="13" fill="#39d2c0">limit 1</text>
<rect x="362" y="60" width="280" height="300" fill="#18202b"/>
<text x="502" y="80" text-anchor="middle" font-size="13" font-weight="700" fill="#e6edf3">8–12 moves</text>
<text x="502" y="97" text-anchor="middle" font-size="13" fill="#39d2c0">limit 2</text>
<rect x="642" y="60" width="112" height="300" fill="#131922"/>
<text x="698" y="80" text-anchor="middle" font-size="13" font-weight="700" fill="#e6edf3">13+ moves</text>
<text x="698" y="97" text-anchor="middle" font-size="13" fill="#39d2c0">limit 3</text>
<line x1="82" x2="754" y1="360" y2="360" stroke="#252c36" stroke-width="1"/>
<text x="74" y="364" text-anchor="end" font-size="12" fill="#8b949e">0%</text>
<line x1="82" x2="754" y1="300" y2="300" stroke="#252c36" stroke-width="1"/>
<text x="74" y="304" text-anchor="end" font-size="12" fill="#8b949e">20%</text>
<line x1="82" x2="754" y1="240" y2="240" stroke="#252c36" stroke-width="1"/>
<text x="74" y="244" text-anchor="end" font-size="12" fill="#8b949e">40%</text>
<line x1="82" x2="754" y1="180" y2="180" stroke="#252c36" stroke-width="1"/>
<text x="74" y="184" text-anchor="end" font-size="12" fill="#8b949e">60%</text>
<line x1="82" x2="754" y1="120" y2="120" stroke="#252c36" stroke-width="1"/>
<text x="74" y="124" text-anchor="end" font-size="12" fill="#8b949e">80%</text>
<text x="20" y="240" text-anchor="middle" font-size="12" fill="#8b949e" transform="rotate(-90 20 240)">Again chance</text>
<text x="110" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">3</text>
<text x="166" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">4</text>
<text x="222" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">5</text>
<text x="278" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">6</text>
<text x="334" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">7</text>
<text x="390" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">8</text>
<text x="446" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">9</text>
<text x="502" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">10</text>
<text x="558" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">11</text>
<text x="614" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">12</text>
<text x="670" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">13</text>
<text x="726" y="380" text-anchor="middle" font-size="12" fill="#c9d1d9">14</text>
<text x="418" y="406" text-anchor="middle" font-size="12" fill="#8b949e">Player moves in the line (M)</text>
<polyline points="110,279 166,258 222,237 278,219 334,204 390,189 446,177 502,165 558,153 614,144 670,135 726,129" fill="none" stroke="#8b949e" stroke-width="2" stroke-dasharray="6 5" stroke-linejoin="round"/>
<polyline points="110,279 166,345 222,336 278,327 334,315 390,303 446,291 502,339 558,333 614,327 670,321 726,312" fill="none" stroke="#bc8cff" stroke-width="2" stroke-dasharray="2 4" stroke-linejoin="round"/>
<polyline points="110,279 166,345 222,336 278,327 334,351 390,348 446,345 502,357 558,354 614,351 670,351 726,357" fill="none" stroke="#ffa657" stroke-width="2" stroke-dasharray="10 4 2 4" stroke-linejoin="round"/>
<polyline points="110,279 166,345 222,336 278,327 334,315 390,348 446,345 502,339 558,333 614,327 670,351 726,348" fill="none" stroke="#39d2c0" stroke-width="3.5" stroke-linejoin="round"/>
<text x="726" y="119" text-anchor="middle" font-size="12" fill="#8b949e">77%</text>
<circle cx="110" cy="279" r="4" fill="#39d2c0"/>
<text x="110" y="269" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">27%</text>
<circle cx="166" cy="345" r="4" fill="#39d2c0"/>
<text x="166" y="335" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">5%</text>
<circle cx="222" cy="336" r="4" fill="#39d2c0"/>
<text x="222" y="326" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">8%</text>
<circle cx="278" cy="327" r="4" fill="#39d2c0"/>
<text x="278" y="317" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">11%</text>
<circle cx="334" cy="315" r="4" fill="#39d2c0"/>
<text x="334" y="305" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">15%</text>
<circle cx="390" cy="348" r="4" fill="#39d2c0"/>
<text x="390" y="338" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">4%</text>
<circle cx="446" cy="345" r="4" fill="#39d2c0"/>
<text x="446" y="335" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">5%</text>
<circle cx="502" cy="339" r="4" fill="#39d2c0"/>
<text x="502" y="329" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">7%</text>
<circle cx="558" cy="333" r="4" fill="#39d2c0"/>
<text x="558" y="323" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">9%</text>
<circle cx="614" cy="327" r="4" fill="#39d2c0"/>
<text x="614" y="317" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">11%</text>
<circle cx="670" cy="351" r="4" fill="#39d2c0"/>
<text x="670" y="341" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">3%</text>
<circle cx="726" cy="348" r="4" fill="#39d2c0"/>
<text x="726" y="338" text-anchor="middle" font-size="12" font-weight="700" fill="#39d2c0">4%</text>
<line x1="82" x2="110" y1="24" y2="24" stroke="#8b949e" stroke-width="2" stroke-dasharray="6 5"/>
<text x="118" y="28" font-size="13" fill="#c9d1d9">Any mistake</text>
<line x1="232" x2="260" y1="24" y2="24" stroke="#bc8cff" stroke-width="2" stroke-dasharray="2 4"/>
<text x="268" y="28" font-size="13" fill="#c9d1d9">0/1/2 by 3 &#124; 4–9 &#124; 10+</text>
<line x1="447" x2="475" y1="24" y2="24" stroke="#ffa657" stroke-width="2" stroke-dasharray="10 4 2 4"/>
<text x="483" y="28" font-size="13" fill="#c9d1d9">Accuracy below 70%</text>
<line x1="637" x2="665" y1="24" y2="24" stroke="#39d2c0" stroke-width="3.5"/>
<text x="673" y="28" font-size="13" fill="#c9d1d9">Decided 0/1/2/3</text>
</svg>
</div>
<figcaption><strong>Figure 2.</strong> Chance that a review is Again, by line length, when each move is right independently with chance 0.9, for the four rules compared. Design arithmetic from <a href="session-grading-record.html#82-again-chance-by-rule-design-arithmetic">record section 8.2</a>, not a simulation or a measurement. Shaded columns are the decided length bands. Generator: this page's HTML.</figcaption>
</figure>

[Figure 2](#fig-again-chance) compares the four rules that were considered, for a player who knows each move 9 times out of 10:

- **Any mistake gives Again**, the earlier rule, punishes length: such a player fails a 14-move line 77% of the time, and 45.4% of reviews over the whole catalog.
- **The decided limits** keep Again between 3% and 15% on lines of 4 to 14 moves. Over the catalog it averages 9.5%, close to the 10% failure rate that a desired retention of 0.9 expects.
- **Accuracy below 70%** gives the fewest Again grades on long lines because it is lenient there: on 14-move lines it allows 4 mistakes, the count at which the Repeating screen then forced a relearn. It was rejected.

The decided limits still separate remembering from forgetting. When per-move recall falls, the catalog-average Again chance rises steeply:

<div class="bs-specs">
<div><span class="bs-label">Recall 0.95</span><b>3.0%<small> Again</small></b></div>
<div><span class="bs-label">Recall 0.9</span><b>9.5%<small> Again</small></b></div>
<div><span class="bs-label">Recall 0.8</span><b>29.4%<small> Again</small></b></div>
<div><span class="bs-label">Recall 0.7</span><b>51.4%<small> Again</small></b></div>
</div>

**Why a table of limits instead of an accuracy share.** A fixed share is harsh on short lines, since a 3-move line can only reach 100%, 67%, 33% or 0%, and turns Again into a cliff on long lines. A fixed count is harsh on long lines instead. For the catalog's lines of 3 to 14 moves an 80% share already works out as whole-mistake limits, so a table says the same thing and is easier to explain ([record section 7.3](session-grading-record.html#73-mistake-limits-by-length-not-one-accuracy-share)).

Any table of whole mistakes has two weak spots, both visible in [Figure 2](#fig-again-chance): Again drops sharply where the limit rises, from 15% at 7 moves to 4% at 8, and 3-move lines stay strict at 27% because they allow no mistake. The arithmetic assumes that moves are recalled independently; real mistakes probably cluster after a forgotten branch point.

<!-- fold: dead-end The compared rules in numbers -->

Mistake limits each rule gives, by player moves in the line:

<div class="scroll" role="region" aria-label="Mistake limits of the compared rules; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:760px">

| Rule | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Any mistake | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 0/1/2 (3 \| 4–9 \| 10+) | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 |
| **Decided** 0/1/2/3 (3 \| 4–7 \| 8–12 \| 13+) | 0 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 3 | 3 |
| Accuracy below 70% | 0 | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 4 |

</div>
</div>

Again chance when each move is right with chance 0.8:

<div class="scroll" role="region" aria-label="Again chance of the compared rules at recall 0.8; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:860px">

| Rule | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Catalog average |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Any mistake | 49% | 59% | 67% | 74% | 79% | 83% | 87% | 89% | 91% | 93% | 95% | 96% | 70.9% |
| 0/1/2 | 49% | 18% | 26% | 34% | 42% | 50% | 56% | 32% | 38% | 44% | 50% | 55% | 33.6% |
| **Decided** | 49% | 18% | 26% | 34% | 42% | 20% | 26% | 32% | 38% | 44% | 25% | 30% | 29.4% |
| Accuracy below 70% | 49% | 18% | 26% | 34% | 15% | 20% | 26% | 12% | 16% | 21% | 25% | 13% | 24.6% |

</div>
</div>

At recall 0.9 the catalog averages are 45.4% for any mistake, 11.8% for 0/1/2, 9.5% for the decided limits and 7.6% for accuracy below 70%. The catalog average weights each length by its number of lines; it covers 2,718 of the 2,719 lines, all but the single 18-move line. Exact values per length are in [record section 8.2](session-grading-record.html#82-again-chance-by-rule-design-arithmetic).

<!-- /fold -->

</section>

<section class="card" id="time">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · time</p>
<p class="slide-title">Only the moves the player knew are timed; their capped mean picks one of four bands</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 352" class="sgv sg-w" role="img" aria-label="The four time bands on a logarithmic axis: Fast below 1500 ms, Normal to 3500 ms, Slow to 8000 ms, Very slow above, each move capped at 20000 ms. Test vector 14 on an 8-move line: the first move (900 ms) is not timed, 30000 ms counts as 20000, six moves take 1000 ms; the mean of the 7 timed moves is 3714 ms, Slow, and without mistakes the review is Good."><rect x="30" y="178" width="218.2" height="58" fill="#79c0ff" fill-opacity="0.16" stroke="#79c0ff" stroke-width="1.5"/><text x="139.1" y="214" font-size="21" class="g-c g-b">Fast</text><rect x="248.2" y="178" width="201.8" height="58" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/><text x="349.1" y="214" font-size="21" class="g-c g-b">Normal</text><rect x="449.9" y="178" width="196.8" height="58" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/><text x="548.4" y="214" font-size="21" class="g-c g-b">Slow</text><rect x="646.8" y="178" width="218.2" height="58" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/><text x="755.9" y="214" font-size="21" class="g-c g-b">Very slow</text><rect x="865" y="178" width="165" height="58" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="4 4"/><text x="947.5" y="214" font-size="18" class="g-d g-c">capped</text><line x1="248.2" y1="172" x2="248.2" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="248.2" y="266" font-size="18" class="g-c g-b">1500 ms</text><line x1="449.9" y1="172" x2="449.9" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="449.9" y="266" font-size="18" class="g-c g-b">3500 ms</text><line x1="646.8" y1="172" x2="646.8" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="646.8" y="266" font-size="18" class="g-c g-b">8000 ms</text><line x1="865" y1="172" x2="865" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="865" y="266" font-size="18" class="g-c g-b">20000 ms cap</text><circle cx="126.5" cy="120" r="11" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><text x="126.5" y="74" font-size="18" class="g-d g-c">1st move</text><text x="126.5" y="96" font-size="18" class="g-d g-c">not timed</text><circle cx="179.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="204.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="229.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="179.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="204.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="229.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><line x1="151.6" y1="108" x2="151.6" y2="172" stroke="#39d2c0" stroke-width="1.2" stroke-dasharray="3 3"/><text x="204.6" y="168" font-size="18" class="g-s g-c">6 moves at 1000</text><circle cx="961.5" cy="120" r="11" fill="none" stroke="#ffa657" stroke-width="2"/><text x="961.5" y="98" font-size="18" class="g-s g-c">30000</text><path d="M949.5 120 C 927.4 146 887.6 146 875.0 126" fill="none" stroke="#ffa657" stroke-width="2"/><path d="M869.0 122 l9 1 l-4 8z" fill="#ffa657"/><circle cx="865" cy="120" r="10" fill="#ffa657" fill-opacity="0.35" stroke="#ffa657" stroke-width="2"/><text x="851" y="98" font-size="18" class="g-w g-e">counts as 20000</text><line x1="464.1" y1="52" x2="464.1" y2="236" stroke="#e6edf3" stroke-width="3"/><path d="M464.1 180 l-8 -12 h16z" fill="#e6edf3"/><text x="474.1" y="46" font-size="21" class="g-b">mean of 7 timed moves: 3714 ms</text><text x="474.1" y="72" font-size="18" class="g-w">Slow, no mistakes → Good</text><line x1="30" y1="340" x2="1030" y2="340" stroke="#7d8896" stroke-width="1"/><path d="M1030 340 l-9 -5 v10z" fill="#7d8896"/><text x="30" y="332" font-size="18" class="g-d">mean time of the timed moves, logarithmic axis</text></svg><svg viewBox="0 0 340 300" class="sgv sg-n" role="img" aria-label="Time bands on a logarithmic axis with test vector 14: first move not timed, 30000 counts as 20000, six moves of 1000 ms, mean 3714 ms, Slow, Good."><rect x="4" y="150" width="72.4" height="52" fill="#79c0ff" fill-opacity="0.16" stroke="#79c0ff" stroke-width="1.2"/><text x="40.2" y="181" font-size="15" class="g-c g-b">Fast</text><rect x="76.4" y="150" width="67" height="52" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.2"/><text x="109.9" y="181" font-size="15" class="g-c g-b">Normal</text><rect x="143.4" y="150" width="65.4" height="52" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.2"/><text x="176.1" y="181" font-size="15" class="g-c g-b">Slow</text><rect x="208.8" y="150" width="72.4" height="52" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.2"/><text x="245" y="172" font-size="15" class="g-c g-b">Very</text><text x="245" y="188" font-size="15" class="g-c g-b">slow</text><rect x="281.2" y="150" width="54.8" height="52" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="3 3"/><line x1="76.4" y1="146" x2="76.4" y2="208" stroke="#e6edf3" stroke-width="1.2"/><text x="76.4" y="224" font-size="14" class="g-c g-b">1500</text><line x1="143.4" y1="146" x2="143.4" y2="208" stroke="#e6edf3" stroke-width="1.2"/><text x="143.4" y="224" font-size="14" class="g-c g-b">3500</text><line x1="208.8" y1="146" x2="208.8" y2="208" stroke="#e6edf3" stroke-width="1.2"/><text x="208.8" y="224" font-size="14" class="g-c g-b">8000</text><line x1="281.2" y1="146" x2="281.2" y2="208" stroke="#e6edf3" stroke-width="1.2"/><text x="281.2" y="224" font-size="14" class="g-c g-b">20000</text><text x="4" y="246" font-size="14" class="g-d">ms, logarithmic axis; 20000 is the cap</text><circle cx="36.1" cy="104" r="6" fill="none" stroke="#7d8896" stroke-width="1.5" stroke-dasharray="3 2"/><text x="30.1" y="90" font-size="14" class="g-d g-c">1st</text><circle cx="56.4" cy="98" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><circle cx="68.4" cy="98" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><circle cx="80.4" cy="98" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><circle cx="56.4" cy="110" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><circle cx="68.4" cy="110" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><circle cx="80.4" cy="110" r="5" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="1.5"/><text x="68.4" y="134" font-size="14" class="g-s g-c">6 × 1000</text><circle cx="313.3" cy="104" r="6" fill="none" stroke="#ffa657" stroke-width="1.5"/><circle cx="281.2" cy="104" r="6" fill="#ffa657" fill-opacity="0.35" stroke="#ffa657" stroke-width="1.5"/><text x="315.3" y="90" font-size="14" class="g-s g-c">30000</text><text x="277.2" y="126" font-size="14" class="g-w g-c">→ 20000</text><line x1="148.1" y1="30" x2="148.1" y2="202" stroke="#e6edf3" stroke-width="2.5"/><text x="4" y="16" font-size="14" class="g-s">Vector 14: mean of 7 timed moves</text><text x="154.1" y="44" font-size="14.5" class="g-b">3714 ms: Slow</text><text x="154.1" y="62" font-size="14" class="g-w">no mistakes → Good</text></svg></figure></div>
<p class="slide-scope">Test vector 14 of the record: an 8-move line without mistakes · band values are starting values from published orders of magnitude, not calibrated on people</p>
<!-- /slide -->

## Time counts only the moves the player knew, and sorts the review into four bands

<p class="bs-lead">The browser times each move; the mean of the first-try correct moves after the first, each capped at 20000 ms, puts the review in the Fast, Normal, Slow or Very slow band.</p>

<span id="fig-timing"></span>
<figure id="fig-bands">
<div>
<svg viewBox="0 0 1050 400" class="sgv" role="img" aria-labelledby="fig-bands-svg-title fig-bands-svg-desc" style="display:block;width:100%;max-width:1100px;height:auto"><title id="fig-bands-svg-title">The four time bands, with test vector 14 placed on them</title><desc id="fig-bands-svg-desc">The four time bands on a logarithmic axis: Fast below 1500 ms, Normal to 3500 ms, Slow to 8000 ms, Very slow above, each move capped at 20000 ms. Test vector 14 on an 8-move line: the first move (900 ms) is not timed, 30000 ms counts as 20000, six moves take 1000 ms; the mean of the 7 timed moves is 3714 ms, Slow, and without mistakes the review is Good.</desc><rect x="30" y="178" width="218.2" height="58" fill="#79c0ff" fill-opacity="0.16" stroke="#79c0ff" stroke-width="1.5"/><text x="139.1" y="214" font-size="21" class="g-c g-b">Fast</text><rect x="248.2" y="178" width="201.8" height="58" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/><text x="349.1" y="214" font-size="21" class="g-c g-b">Normal</text><rect x="449.9" y="178" width="196.8" height="58" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/><text x="548.4" y="214" font-size="21" class="g-c g-b">Slow</text><rect x="646.8" y="178" width="218.2" height="58" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/><text x="755.9" y="214" font-size="21" class="g-c g-b">Very slow</text><rect x="865" y="178" width="165" height="58" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="4 4"/><text x="947.5" y="214" font-size="18" class="g-d g-c">capped</text><line x1="248.2" y1="172" x2="248.2" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="248.2" y="266" font-size="18" class="g-c g-b">1500 ms</text><line x1="449.9" y1="172" x2="449.9" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="449.9" y="266" font-size="18" class="g-c g-b">3500 ms</text><line x1="646.8" y1="172" x2="646.8" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="646.8" y="266" font-size="18" class="g-c g-b">8000 ms</text><line x1="865" y1="172" x2="865" y2="244" stroke="#e6edf3" stroke-width="1.5"/><text x="865" y="266" font-size="18" class="g-c g-b">20000 ms cap</text><circle cx="126.5" cy="120" r="11" fill="none" stroke="#7d8896" stroke-width="2" stroke-dasharray="4 3"/><text x="126.5" y="74" font-size="18" class="g-d g-c">1st move</text><text x="126.5" y="96" font-size="18" class="g-d g-c">not timed</text><circle cx="179.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="204.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="229.6" cy="108" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="179.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="204.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><circle cx="229.6" cy="133" r="10" fill="#39d2c0" fill-opacity="0.3" stroke="#39d2c0" stroke-width="2"/><line x1="151.6" y1="108" x2="151.6" y2="172" stroke="#39d2c0" stroke-width="1.2" stroke-dasharray="3 3"/><text x="204.6" y="168" font-size="18" class="g-s g-c">6 moves at 1000</text><circle cx="961.5" cy="120" r="11" fill="none" stroke="#ffa657" stroke-width="2"/><text x="961.5" y="98" font-size="18" class="g-s g-c">30000</text><path d="M949.5 120 C 927.4 146 887.6 146 875.0 126" fill="none" stroke="#ffa657" stroke-width="2"/><path d="M869.0 122 l9 1 l-4 8z" fill="#ffa657"/><circle cx="865" cy="120" r="10" fill="#ffa657" fill-opacity="0.35" stroke="#ffa657" stroke-width="2"/><text x="851" y="98" font-size="18" class="g-w g-e">counts as 20000</text><line x1="464.1" y1="52" x2="464.1" y2="236" stroke="#e6edf3" stroke-width="3"/><path d="M464.1 180 l-8 -12 h16z" fill="#e6edf3"/><text x="474.1" y="46" font-size="21" class="g-b">mean of 7 timed moves: 3714 ms</text><text x="474.1" y="72" font-size="18" class="g-w">Slow, no mistakes → Good</text><text x="248.2" y="290" font-size="18" class="g-s g-c">below: from recognition</text><text x="449.9" y="290" font-size="18" class="g-s g-c">above: had to think</text><text x="646.8" y="290" font-size="18" class="g-s g-c">above: worked it out</text><line x1="30" y1="382" x2="1030" y2="382" stroke="#7d8896" stroke-width="1"/><path d="M1030 382 l-9 -5 v10z" fill="#7d8896"/><text x="30" y="374" font-size="18" class="g-d">mean time of the timed moves, logarithmic axis</text></svg>
</div>
<figcaption><strong>Figure 3.</strong> The four time bands on a logarithmic axis, from <a href="session-grading-record.html#34-time-bands">record section 3.4</a>, with test vector 14 of <a href="session-grading-record.html#37-test-vectors">section 3.7</a> placed on it: 900, 30000 and six moves of 1000 ms. Generator: <code>page_figures.py</code> in the topic folder (<a href="session-grading-record.html#page-presentation-and-numeric-sources">record</a>).</figcaption>
</figure>

[Figure 3](#fig-bands) follows one review from move times to a band. The time is measured in four steps ([record section 3.3](session-grading-record.html#33-measuring-the-time)):

1. **Measure in the browser.** A move's timer starts when the position with the player to move is shown, after the opponent's reply is drawn, and stops when the player drops the piece or makes the second click.
2. **Keep only the moves the player knew.** Every move with a mistake is dropped, and so is the line's first player move, whose time includes taking in the board.
3. **Cap each time** at 20000 ms, so one interruption cannot decide the band.
4. **Average.** With $n$ timed moves of times $t_1, \dots, t_n$ in milliseconds, $\bar{T} = \frac{1}{n}\sum_{i=1}^{n} \min(t_i,\ 20000)$. Without any timed move the band is Normal.

In the figure, the first move's 900 ms is dropped, the pause of 30000 ms counts as 20000, and the six moves of 1000 ms complete the 7 timed moves: $(20000 + 6 \times 1000) / 7 \approx 3714$ ms, which is Slow. Without mistakes, Slow is still Good. Retries and the time spent copying a hint never enter $\bar{T}$, and nothing is subtracted from any time.

On the logarithmic axis the boundaries are about evenly spaced, each about 2.3–2.5 times the one before. That matches how response times spread: by factors, not by fixed amounts. Each boundary has a meaning, and published work supports its order of magnitude but not its exact value:

<div class="scroll" role="region" aria-label="Time constants, band conditions and published support; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:980px">

| Constant | Value | Band condition | What the boundary means | Published support |
|---|---|---|---|---|
| <code style="white-space:nowrap">T_EASY_MS</code> | <span style="white-space:nowrap">1500 ms</span> | Fast: $\bar{T} < 1500$ | Below it the line was played from recognition; the time is mostly the physical move. | Strong players take in chess relations automatically ([Reingold et al. 2001](https://link.springer.com/article/10.3758/BF03196185)); online players think little in the opening ([Russek et al. 2025](https://cocosci.princeton.edu/papers/RussekThinking2025.pdf)). Pointing takes roughly 0.4–1.3 s per movement, dragging is slower ([MacKenzie et al. 2009](https://yorku.ca/mack/hfes2009.html)), so the value leaves room for the physical move. |
| <code style="white-space:nowrap">T_SLOW_MS</code> | <span style="white-space:nowrap">3500 ms</span> | Normal: $1500 \le \bar{T} \le 3500$ | Above it the player had to think. It lowers only reviews **with** mistakes below the limit, from Good to Hard. | In 3-minute blitz, about 5 s, the slowest quarter of moves, marks real thinking ([Lichess blog](https://lichess.org/ublog/Kwxe88CS/redirect)). The value is lower because $\bar{T}$ is a mean over known moves. |
| <code style="white-space:nowrap">T_VERY_SLOW_MS</code> | <span style="white-space:nowrap">8000 ms</span> | Slow: $3500 < \bar{T} \le 8000$; Very slow: $\bar{T} > 8000$ | Above it the player worked the line out rather than remembered it. It is the only time that lowers a review **without** mistakes, from Good to Hard. | One ARTS mastery criterion was 4 correct answers in a row, each under 7 s ([Mettler, Massey & Kellman 2011](https://kellmanlab.psych.ucla.edu/files/mettler_massey_kellman_2011.pdf)). |
| <code style="white-space:nowrap">CAP_MS</code> | <span style="white-space:nowrap">20000 ms</span> | Applied to each move time | Stops one interruption from deciding the band. | SlimStampen caps observed times because interruptions inflate them ([Sense et al. 2016](https://pubmed.ncbi.nlm.nih.gov/26748838/)). |

</div>
</div>

FSRS itself uses no response time. An Anki add-on with a similar shape, Easy under 1 s and Hard from 7 s, gives no reason for its values ([record section 8.4](session-grading-record.html#84-published-research-behind-the-time-constants)).

### Why the time is measured this way

<div class="bs-grid g3">
<div class="bs-part bs-violet"><span class="bs-label">Only first-try correct moves</span><p>Keeps time and mistakes independent. Timing retries or a copied hint would count a mistake twice.</p></div>
<div class="bs-part bs-violet"><span class="bs-label">Browser, not server</span><p>Server intervals add network round trips and drawing time to every move, an offset that depends on the device and the connection.</p></div>
<div class="bs-part bs-violet"><span class="bs-label">Each move capped</span><p>A notification or a tab switch must not decide the grade. Learning systems that use response times cap them too.</p></div>
<div class="bs-part bs-orange"><span class="bs-label">Same values for every player</span><p>A known opening move should be playable within these times on any device, and the app cannot know a player's own baseline. Not taken: comparing with each player's pace, as SlimStampen does. Accepted cost: slower hands or devices reach Easy less often.</p></div>
<div class="bs-part bs-orange"><span class="bs-label">Slow without mistakes stays Good</span><p>Correct recall is not graded as a struggle because of a slow device or slow hands; the generous Very slow boundary catches clear struggle. Not taken: one shared slow boundary.</p></div>
<div class="bs-part bs-teal"><span class="bs-label">How the app does it</span><p>The browser sends each attempt's time with the move. A missing time falls back to the server's own interval; a time outside 0 to 3,600,000 ms is rejected.</p></div>
</div>

These are decisions 7.6 to 7.8 of the [record](session-grading-record.html#77-time-only-first-try-correct-moves-capped-browser-measured-first-move-excluded); the app's part is [section 5.3](session-grading-record.html#53-app-backend-frontend).

</section>

<section class="card" id="grades">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · the grade map</p>
<p class="slide-title">Easy needs a clean, fast review; at the limit a review is Hard whatever the time</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 400" class="sgv sg-w" role="img" aria-label="Grade by mistakes and time band. No mistakes: Easy, Good, Good, Hard. Below the limit, only on lines of 8 or more moves: Good, Good, Hard, Hard. At the limit: Hard in every band. Over the limit: Again in every band."><text x="389" y="24" font-size="21" class="g-c g-b">Fast</text><text x="389" y="48" font-size="18" class="g-d g-c">&lt; 1500 ms</text><text x="577" y="24" font-size="21" class="g-c g-b">Normal</text><text x="577" y="48" font-size="18" class="g-d g-c">1500–3500</text><text x="765" y="24" font-size="21" class="g-c g-b">Slow</text><text x="765" y="48" font-size="18" class="g-d g-c">3500–8000</text><text x="953" y="24" font-size="21" class="g-c g-b">Very slow</text><text x="953" y="48" font-size="18" class="g-d g-c">&gt; 8000 ms</text><text x="0" y="100" font-size="21" class="g-b">No mistakes</text><text x="0" y="126" font-size="18" class="g-d">k = 0</text><rect x="300" y="66" width="178" height="72" rx="8" fill="#79c0ff" fill-opacity="0.22" stroke="#79c0ff" stroke-width="3"/><text x="389" y="110" font-size="23" class="g-c g-b">Easy</text><rect x="488" y="66" width="178" height="72" rx="8" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="577" y="110" font-size="21" class="g-c g-b">Good</text><rect x="676" y="66" width="178" height="72" rx="8" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="765" y="110" font-size="21" class="g-c g-b">Good</text><rect x="864" y="66" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="953" y="110" font-size="21" class="g-c g-b">Hard</text><text x="0" y="184" font-size="21" class="g-b">Below the limit</text><text x="0" y="210" font-size="18" class="g-d">0 &lt; k ≤ G(M), 8+ moves</text><rect x="300" y="150" width="178" height="72" rx="8" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="389" y="194" font-size="21" class="g-c g-b">Good</text><rect x="488" y="150" width="178" height="72" rx="8" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="577" y="194" font-size="21" class="g-c g-b">Good</text><rect x="676" y="150" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="765" y="194" font-size="21" class="g-c g-b">Hard</text><rect x="864" y="150" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="953" y="194" font-size="21" class="g-c g-b">Hard</text><text x="0" y="268" font-size="21" class="g-b">At the limit</text><text x="0" y="294" font-size="18" class="g-d">k = L(M), k &gt; 0</text><rect x="300" y="234" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="3"/><text x="389" y="278" font-size="23" class="g-c g-b">Hard</text><rect x="488" y="234" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="3"/><text x="577" y="278" font-size="23" class="g-c g-b">Hard</text><rect x="676" y="234" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="3"/><text x="765" y="278" font-size="23" class="g-c g-b">Hard</text><rect x="864" y="234" width="178" height="72" rx="8" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="3"/><text x="953" y="278" font-size="23" class="g-c g-b">Hard</text><text x="0" y="352" font-size="21" class="g-b">Over the limit</text><text x="0" y="378" font-size="18" class="g-d">k &gt; L(M)</text><rect x="300" y="318" width="178" height="72" rx="8" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="389" y="362" font-size="21" class="g-c g-b">Again</text><rect x="488" y="318" width="178" height="72" rx="8" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="577" y="362" font-size="21" class="g-c g-b">Again</text><rect x="676" y="318" width="178" height="72" rx="8" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="765" y="362" font-size="21" class="g-c g-b">Again</text><rect x="864" y="318" width="178" height="72" rx="8" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="953" y="362" font-size="21" class="g-c g-b">Again</text><rect x="294" y="228" width="754" height="84" rx="12" fill="none" stroke="#ffa657" stroke-width="0"/></svg><svg viewBox="0 0 340 372" class="sgv sg-n" role="img" aria-label="Grade by mistakes and time band: only no mistakes and Fast is Easy; at the limit Hard; over the limit Again."><text x="40" y="16" font-size="14.5" class="g-c g-b">Fast</text><text x="126" y="16" font-size="14.5" class="g-c g-b">Normal</text><text x="212" y="16" font-size="14.5" class="g-c g-b">Slow</text><text x="298" y="16" font-size="14.5" class="g-c g-b">Very slow</text><text x="0" y="48" font-size="14.5" class="g-b">No mistakes</text><text x="338" y="48" font-size="14" class="g-d g-e">k = 0</text><rect x="0" y="58" width="80" height="44" rx="6" fill="#79c0ff" fill-opacity="0.22" stroke="#79c0ff" stroke-width="2.5"/><text x="40" y="85" font-size="15" class="g-c g-b">Easy</text><rect x="86" y="58" width="80" height="44" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="126" y="85" font-size="15" class="g-c g-b">Good</text><rect x="172" y="58" width="80" height="44" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="212" y="85" font-size="15" class="g-c g-b">Good</text><rect x="258" y="58" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="298" y="85" font-size="15" class="g-c g-b">Hard</text><text x="0" y="132" font-size="14.5" class="g-b">Below the limit</text><text x="338" y="132" font-size="14" class="g-d g-e">0 &lt; k ≤ G(M), 8+ moves</text><rect x="0" y="142" width="80" height="44" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="40" y="169" font-size="15" class="g-c g-b">Good</text><rect x="86" y="142" width="80" height="44" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="126" y="169" font-size="15" class="g-c g-b">Good</text><rect x="172" y="142" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="212" y="169" font-size="15" class="g-c g-b">Hard</text><rect x="258" y="142" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="298" y="169" font-size="15" class="g-c g-b">Hard</text><text x="0" y="216" font-size="14.5" class="g-b">At the limit</text><text x="338" y="216" font-size="14" class="g-d g-e">k = L(M), k &gt; 0</text><rect x="0" y="226" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="2.5"/><text x="40" y="253" font-size="15" class="g-c g-b">Hard</text><rect x="86" y="226" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="2.5"/><text x="126" y="253" font-size="15" class="g-c g-b">Hard</text><rect x="172" y="226" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="2.5"/><text x="212" y="253" font-size="15" class="g-c g-b">Hard</text><rect x="258" y="226" width="80" height="44" rx="6" fill="#ffa657" fill-opacity="0.22" stroke="#ffa657" stroke-width="2.5"/><text x="298" y="253" font-size="15" class="g-c g-b">Hard</text><text x="0" y="300" font-size="14.5" class="g-b">Over the limit</text><text x="338" y="300" font-size="14" class="g-d g-e">k &gt; L(M)</text><rect x="0" y="310" width="80" height="44" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="40" y="337" font-size="15" class="g-c g-b">Again</text><rect x="86" y="310" width="80" height="44" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="126" y="337" font-size="15" class="g-c g-b">Again</text><rect x="172" y="310" width="80" height="44" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="212" y="337" font-size="15" class="g-c g-b">Again</text><rect x="258" y="310" width="80" height="44" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="298" y="337" font-size="15" class="g-c g-b">Again</text></svg></figure></div>
<p class="slide-scope">The decision procedure of the record, section 3.5 · the row below the limit exists only on lines of 8 or more moves</p>
<!-- /slide -->

## Only a clean, fast review is Easy; at the limit a review is Hard, over it Again

<p class="bs-lead">Mistakes decide first: a review over its limit is Again and one at the limit is Hard whatever the time; below the limit the time band picks the grade, and Easy needs no mistakes at all.</p>

<figure id="fig-grade-matrix">
<div>
<svg viewBox="0 0 780 300" role="img" aria-labelledby="grade-title grade-desc" style="display:block;width:100%;max-width:1100px;height:auto">
<title id="grade-title">Grade by mistakes against the line's limits and by time band</title>
<desc id="grade-desc">Rows compare the mistake count with the line's limits; columns are the time bands Fast, Normal, Slow and Very slow. No mistakes: Easy, Good, Good, Hard. Mistakes below the limit, possible only on lines of 8 or more moves: Good, Good, Hard, Hard. At the limit: Hard in every band. Over the limit: Again in every band.</desc>
<text x="333" y="24" text-anchor="middle" font-size="15" font-weight="700" fill="#e6edf3">Fast</text>
<text x="333" y="44" text-anchor="middle" font-size="12" fill="#8b949e">below 1500 ms</text>
<text x="459" y="24" text-anchor="middle" font-size="15" font-weight="700" fill="#e6edf3">Normal</text>
<text x="459" y="44" text-anchor="middle" font-size="12" fill="#8b949e">1500–3500 ms</text>
<text x="585" y="24" text-anchor="middle" font-size="15" font-weight="700" fill="#e6edf3">Slow</text>
<text x="585" y="44" text-anchor="middle" font-size="12" fill="#8b949e">3500–8000 ms</text>
<text x="711" y="24" text-anchor="middle" font-size="15" font-weight="700" fill="#e6edf3">Very slow</text>
<text x="711" y="44" text-anchor="middle" font-size="12" fill="#8b949e">above 8000 ms</text>
<text x="4" y="85" font-size="15" font-weight="700" fill="#e6edf3">No mistakes</text>
<text x="4" y="104" font-size="12" fill="#8b949e">k = 0</text>
<rect x="273" y="62" width="120" height="52" rx="6" fill="#79c0ff" fill-opacity="0.16" stroke="#79c0ff" stroke-width="1.5"/>
<text x="333" y="94" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">4 Easy</text>
<rect x="399" y="62" width="120" height="52" rx="6" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/>
<text x="459" y="94" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">3 Good</text>
<rect x="525" y="62" width="120" height="52" rx="6" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/>
<text x="585" y="94" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">3 Good</text>
<rect x="651" y="62" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="711" y="94" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<text x="4" y="143" font-size="15" font-weight="700" fill="#e6edf3">Mistakes below the limit</text>
<text x="4" y="162" font-size="12" fill="#8b949e">0 &lt; k ≤ G(M); lines of 8+ moves</text>
<rect x="273" y="120" width="120" height="52" rx="6" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/>
<text x="333" y="152" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">3 Good</text>
<rect x="399" y="120" width="120" height="52" rx="6" fill="#39d2c0" fill-opacity="0.16" stroke="#39d2c0" stroke-width="1.5"/>
<text x="459" y="152" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">3 Good</text>
<rect x="525" y="120" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="585" y="152" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<rect x="651" y="120" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="711" y="152" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<text x="4" y="201" font-size="15" font-weight="700" fill="#e6edf3">At the limit</text>
<text x="4" y="220" font-size="12" fill="#8b949e">k = L(M), k &gt; 0</text>
<rect x="273" y="178" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="333" y="210" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<rect x="399" y="178" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="459" y="210" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<rect x="525" y="178" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="585" y="210" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<rect x="651" y="178" width="120" height="52" rx="6" fill="#ffa657" fill-opacity="0.16" stroke="#ffa657" stroke-width="1.5"/>
<text x="711" y="210" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">2 Hard</text>
<text x="4" y="259" font-size="15" font-weight="700" fill="#e6edf3">Over the limit</text>
<text x="4" y="278" font-size="12" fill="#8b949e">k &gt; L(M)</text>
<rect x="273" y="236" width="120" height="52" rx="6" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/>
<text x="333" y="268" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">1 Again</text>
<rect x="399" y="236" width="120" height="52" rx="6" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/>
<text x="459" y="268" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">1 Again</text>
<rect x="525" y="236" width="120" height="52" rx="6" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/>
<text x="585" y="268" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">1 Again</text>
<rect x="651" y="236" width="120" height="52" rx="6" fill="#ff7b72" fill-opacity="0.16" stroke="#ff7b72" stroke-width="1.5"/>
<text x="711" y="268" text-anchor="middle" font-size="16" font-weight="700" fill="#e6edf3">1 Again</text>
</svg>
</div>
<figcaption><strong>Figure 4.</strong> Grade for each combination of mistakes and time band, from the <a href="session-grading-record.html#35-decision-procedure">decision procedure</a>. The number before each grade is its FSRS value. Generator: this page's HTML.</figcaption>
</figure>

Read [Figure 4](#fig-grade-matrix) row by row:

- **No mistakes.** Fast is Easy. Normal and Slow are Good. Only Very slow lowers the review to Hard.
- **Mistakes below the limit.** Never Easy: Easy requires no mistakes, a choice made directly. Fast and Normal are Good; Slow already lowers the review to Hard. This row exists only on lines of 8 or more moves, because below 8 the Good limit is 0.
- **At the limit.** Hard in every band, so a fast review does not hide the mistakes.
- **Over the limit.** Again in every band.

<!-- fold: code The decision procedure -->

The record states the rule as this procedure ([section 3.5](session-grading-record.html#35-decision-procedure)):

```text
L = mistake_limit(M)            # section 3.2
G = max(0, L - 1)
band = time_band(T̄)             # sections 3.3 and 3.4

if k > L:                        return AGAIN
if k == L and k > 0:             return HARD
if k == 0:
    if band == FAST:             return EASY
    if band in (NORMAL, SLOW):   return GOOD
    return HARD                  # VERY_SLOW
# here 0 < k <= G
if band in (FAST, NORMAL):       return GOOD
return HARD                      # SLOW or VERY_SLOW
```

<!-- /fold -->

### Every grade by line length

The full table spells out [Figure 4](#fig-grade-matrix) for each length band. The accuracy column only helps reading: it is the range over the catalog's line lengths in each band, and the rule does not use it.

<div class="scroll" role="region" aria-label="Full grade table by line length; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:760px">

| Line length | Mistakes $k$ | Accuracy | Fast | Normal | Slow | Very slow |
|---|---|---|---|---|---|---|
| 3 or fewer | 0 | 100% | Easy | Good | Good | Hard |
| | 1 or more | ≤ 67% | Again | Again | Again | Again |
| 4–7 | 0 | 100% | Easy | Good | Good | Hard |
| | 1 | 75–86% | Hard | Hard | Hard | Hard |
| | 2 or more | ≤ 71% | Again | Again | Again | Again |
| 8–12 | 0 | 100% | Easy | Good | Good | Hard |
| | 1 | 88–92% | Good | Good | Hard | Hard |
| | 2 | 75–83% | Hard | Hard | Hard | Hard |
| | 3 or more | ≤ 75% | Again | Again | Again | Again |
| 13 or more | 0 | 100% | Easy | Good | Good | Hard |
| | 1–2 | 85–93% | Good | Good | Hard | Hard |
| | 3 | 77–79% | Hard | Hard | Hard | Hard |
| | 4 or more | ≤ 71% | Again | Again | Again | Again |

</div>
</div>

### Worked examples

These reviews are the record's [test vectors](session-grading-record.html#37-test-vectors), which the backend and simulator tests check. Move times are listed per player move in order; `x` marks a move with a mistake, whose time is ignored, and `1000 ×8` means eight moves of 1000 ms. The first move is never timed.

<div class="scroll" role="region" aria-label="Worked grading examples; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:900px">

| Vector | $M$ | Move times (<span class="keep-case">ms</span>) | $k$ | $\bar{T}$ (<span class="keep-case">ms</span>) | Band | Grade | What it shows |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 5000, 900, 1100 | 0 | 1000 | Fast | **Easy** | The slow first move does not count. |
| 3 | 3 | 900, 20000, 1000 | 0 | 10500 | Very slow | **Hard** | On a 3-move line one long pause makes the review Very slow. |
| 4 | 4 | 900, 20000, 1000, 1000 | 0 | 7333 | Slow | **Good** | From 4 moves up the same pause cannot. |
| 6 | 6 | 900, 1000, x, 1200, 1100, 1300 | 1 | 1150 | Fast | **Hard** | One mistake on a 4–7 move line is at the limit; speed does not help. |
| 7 | 6 | 900, x, x, 1000, 1000, 1000 | 2 | 1000 | Fast | **Again** | Two mistakes on a 4–7 move line are over the limit. |
| 8 | 10 | 900, x, 1000 ×8 | 1 | 1000 | Fast | **Good** | One mistake on a 10-move line is below the limit. |
| 9 | 10 | 900, x, 4000 ×8 | 1 | 4000 | Slow | **Hard** | The same review, slow: with a mistake, Slow lowers it. |
| 13 | 8 | 900, 9000 ×7 | 0 | 9000 | Very slow | **Hard** | No mistakes but Very slow. |
| 14 | 8 | 900, 30000, 1000 ×6 | 0 | 3714 | Slow | **Good** | The cap: 30000 counts as 20000. |

</div>
</div>

Vectors 3 and 4 show a trade-off accepted on 2026-11-16. A 3-move line has only two timed moves, so one capped pause and one quick move give a mean of 10500 ms. That was judged real struggle on a short line. Lowering the cap to 15000 ms would remove the case, at the cost of a weaker time signal on every line ([record section 6.4](session-grading-record.html#64-one-pause-on-3-move-lines)).

</section>

<section class="card" id="good-with-mistakes">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · Good with mistakes</p>
<p class="slide-title">Letting Good allow mistakes below the limit keeps long lines from collecting Hard grades</p>
<div class="slide-main"><div class="slide-split is-wide-side"><figure class="sg-face"><svg viewBox="0 0 780 420" class="sgv sg-w" role="img" aria-label="Share of reviews that are Hard because of mistakes at per-move recall 0.9. Equal on 4 and 7 moves (29% and 37%); from 8 moves the decided rule gives 11% to 23% where any mistake capped at Hard would give 53% to 73%."><line x1="66" y1="352" x2="770" y2="352" stroke="#2f3b4a" stroke-width="1"/><text x="60" y="358.6" font-size="19" class="g-d g-e">0%</text><line x1="66" y1="281.5" x2="770" y2="281.5" stroke="#2f3b4a" stroke-width="1"/><text x="60" y="288.1" font-size="19" class="g-d g-e">20%</text><line x1="66" y1="211" x2="770" y2="211" stroke="#2f3b4a" stroke-width="1"/><text x="60" y="217.7" font-size="19" class="g-d g-e">40%</text><line x1="66" y1="140.5" x2="770" y2="140.5" stroke="#2f3b4a" stroke-width="1"/><text x="60" y="147.2" font-size="19" class="g-d g-e">60%</text><line x1="66" y1="70" x2="770" y2="70" stroke="#2f3b4a" stroke-width="1"/><text x="60" y="76.7" font-size="19" class="g-d g-e">80%</text><rect x="77.7" y="249.8" width="44" height="102.2" fill="#7d8896" fill-opacity="0.55"/><text x="99.7" y="242.2" font-size="19" class="g-s g-c">29</text><rect x="127.7" y="249.8" width="44" height="102.2" fill="#39d2c0" fill-opacity="0.9"/><text x="149.7" y="242.2" font-size="19" class="g-a g-c g-b">29</text><text x="124.7" y="376.7" font-size="19" class="g-s g-c">4</text><rect x="195" y="221.6" width="44" height="130.4" fill="#7d8896" fill-opacity="0.55"/><text x="217" y="214" font-size="19" class="g-s g-c">37</text><rect x="245" y="221.6" width="44" height="130.4" fill="#39d2c0" fill-opacity="0.9"/><text x="267" y="214" font-size="19" class="g-a g-c g-b">37</text><text x="242" y="376.7" font-size="19" class="g-s g-c">7</text><rect x="312.3" y="165.2" width="44" height="186.8" fill="#7d8896" fill-opacity="0.55"/><text x="334.3" y="157.6" font-size="19" class="g-s g-c">53</text><rect x="362.3" y="299.1" width="44" height="52.9" fill="#39d2c0" fill-opacity="0.9"/><text x="384.3" y="291.5" font-size="19" class="g-a g-c g-b">15</text><text x="359.3" y="376.7" font-size="19" class="g-s g-c">8</text><rect x="429.7" y="147.6" width="44" height="204.4" fill="#7d8896" fill-opacity="0.55"/><text x="451.7" y="140" font-size="19" class="g-s g-c">58</text><rect x="479.7" y="285" width="44" height="67" fill="#39d2c0" fill-opacity="0.9"/><text x="501.7" y="277.4" font-size="19" class="g-a g-c g-b">19</text><text x="476.7" y="376.7" font-size="19" class="g-s g-c">10</text><rect x="547" y="137" width="44" height="215" fill="#7d8896" fill-opacity="0.55"/><text x="569" y="129.4" font-size="19" class="g-s g-c">61</text><rect x="597" y="270.9" width="44" height="81.1" fill="#39d2c0" fill-opacity="0.9"/><text x="619" y="263.3" font-size="19" class="g-a g-c g-b">23</text><text x="594" y="376.7" font-size="19" class="g-s g-c">12</text><rect x="664.3" y="94.7" width="44" height="257.3" fill="#7d8896" fill-opacity="0.55"/><text x="686.3" y="87.1" font-size="19" class="g-s g-c">73</text><rect x="714.3" y="313.2" width="44" height="38.8" fill="#39d2c0" fill-opacity="0.9"/><text x="736.3" y="305.6" font-size="19" class="g-a g-c g-b">11</text><text x="711.3" y="376.7" font-size="19" class="g-s g-c">14</text><text x="418" y="402" font-size="19" class="g-d g-c">player moves in the line</text><rect x="66" y="8" width="18" height="14" fill="#7d8896" fill-opacity="0.55"/><text x="92" y="21" font-size="19" class="g-s">any mistake gives at most Hard</text><rect x="420" y="8" width="18" height="14" fill="#39d2c0" fill-opacity="0.9"/><text x="446" y="21" font-size="19" class="g-b">decided: Good up to L(M) − 1</text></svg><svg viewBox="0 0 340 290" class="sgv sg-n" role="img" aria-label="Hard share from mistakes at recall 0.9: 73% against 11% on 14-move lines; equal on 4 and 7 moves."><line x1="36" y1="226" x2="336" y2="226" stroke="#2f3b4a" stroke-width="1"/><text x="30" y="230.9" font-size="14" class="g-d g-e">0%</text><line x1="36" y1="183.5" x2="336" y2="183.5" stroke="#2f3b4a" stroke-width="1"/><text x="30" y="188.4" font-size="14" class="g-d g-e">20%</text><line x1="36" y1="141" x2="336" y2="141" stroke="#2f3b4a" stroke-width="1"/><text x="30" y="145.9" font-size="14" class="g-d g-e">40%</text><line x1="36" y1="98.5" x2="336" y2="98.5" stroke="#2f3b4a" stroke-width="1"/><text x="30" y="103.4" font-size="14" class="g-d g-e">60%</text><line x1="36" y1="56" x2="336" y2="56" stroke="#2f3b4a" stroke-width="1"/><text x="30" y="60.9" font-size="14" class="g-d g-e">80%</text><rect x="41.5" y="164.4" width="18" height="61.6" fill="#7d8896" fill-opacity="0.55"/><text x="50.5" y="158.8" font-size="14" class="g-s g-c">29</text><rect x="62.5" y="164.4" width="18" height="61.6" fill="#39d2c0" fill-opacity="0.9"/><text x="71.5" y="158.8" font-size="14" class="g-a g-c g-b">29</text><text x="61" y="244.2" font-size="14" class="g-s g-c">4</text><rect x="91.5" y="147.4" width="18" height="78.6" fill="#7d8896" fill-opacity="0.55"/><text x="100.5" y="141.8" font-size="14" class="g-s g-c">37</text><rect x="112.5" y="147.4" width="18" height="78.6" fill="#39d2c0" fill-opacity="0.9"/><text x="121.5" y="141.8" font-size="14" class="g-a g-c g-b">37</text><text x="111" y="244.2" font-size="14" class="g-s g-c">7</text><rect x="141.5" y="113.4" width="18" height="112.6" fill="#7d8896" fill-opacity="0.55"/><text x="150.5" y="107.8" font-size="14" class="g-s g-c">53</text><rect x="162.5" y="194.1" width="18" height="31.9" fill="#39d2c0" fill-opacity="0.9"/><text x="171.5" y="188.5" font-size="14" class="g-a g-c g-b">15</text><text x="161" y="244.2" font-size="14" class="g-s g-c">8</text><rect x="191.5" y="102.8" width="18" height="123.2" fill="#7d8896" fill-opacity="0.55"/><text x="200.5" y="97.2" font-size="14" class="g-s g-c">58</text><rect x="212.5" y="185.6" width="18" height="40.4" fill="#39d2c0" fill-opacity="0.9"/><text x="221.5" y="180" font-size="14" class="g-a g-c g-b">19</text><text x="211" y="244.2" font-size="14" class="g-s g-c">10</text><rect x="241.5" y="96.4" width="18" height="129.6" fill="#7d8896" fill-opacity="0.55"/><text x="250.5" y="90.8" font-size="14" class="g-s g-c">61</text><rect x="262.5" y="177.1" width="18" height="48.9" fill="#39d2c0" fill-opacity="0.9"/><text x="271.5" y="171.5" font-size="14" class="g-a g-c g-b">23</text><text x="261" y="244.2" font-size="14" class="g-s g-c">12</text><rect x="291.5" y="70.9" width="18" height="155.1" fill="#7d8896" fill-opacity="0.55"/><text x="300.5" y="65.3" font-size="14" class="g-s g-c">73</text><rect x="312.5" y="202.6" width="18" height="23.4" fill="#39d2c0" fill-opacity="0.9"/><text x="321.5" y="197" font-size="14" class="g-a g-c g-b">11</text><text x="311" y="244.2" font-size="14" class="g-s g-c">14</text><text x="186" y="268" font-size="14" class="g-d g-c">player moves in the line</text><rect x="0" y="4" width="12" height="10" fill="#7d8896" fill-opacity="0.55"/><text x="18" y="14" font-size="14" class="g-s">any mistake: at most Hard</text><rect x="0" y="24" width="12" height="10" fill="#39d2c0" fill-opacity="0.9"/><text x="18" y="34" font-size="14" class="g-b">decided: Good up to L(M) − 1</text></svg></figure>
<div class="slide-stats">
<div class="slide-stat is-plain"><b>73%</b><span>of 14-move reviews would be Hard from mistakes alone if any mistake capped the grade</span></div>
<div class="slide-stat"><b>11%</b><span>under the decided rule, which allows Good up to one mistake below the limit</span></div>
<div class="slide-stat is-plain"><b>79.6%</b><span>of catalog lines have 3 to 7 moves, where both rules are the same</span></div>
</div></div></div>
<p class="slide-scope">Design arithmetic at per-move recall 0.9, moves independent · counts only Hard caused by mistakes; slow reviews add Hard under both rules</p>
<!-- /slide -->

## Good allows mistakes below the limit, so long lines do not collect Hard grades by chance

<p class="bs-lead">If any mistake capped a review at Hard, a player who knows a long line well would still get Hard most of the time from chance slips; letting Good go up to one mistake below the limit avoids that.</p>

<figure id="fig-hard-share">
<div>
<svg viewBox="0 0 780 340" role="img" aria-labelledby="hard-title hard-desc" style="display:block;width:100%;max-width:1100px;height:auto">
<title id="hard-title">Share of reviews that are Hard because of mistakes, by line length, under two Good rules</title>
<desc id="hard-desc">Two panels, per-move recall 0.95 and 0.9. On 4- and 7-move lines both rules give the same Hard share: 17% and 26% at 0.95, 29% and 37% at 0.9. From 8 moves up, if any mistake capped the grade at Hard, the Hard share keeps rising, to 51% at 0.95 and 73% at 0.9 on 14-move lines; with Good allowed below the limit it stays between 3% and 23%. Design arithmetic, not a measurement.</desc>
<text x="70" y="66" font-size="14" font-weight="700" fill="#e6edf3">Per-move recall r = 0.95</text>
<line x1="70" x2="370" y1="280" y2="280" stroke="#252c36"/>
<text x="62" y="284" text-anchor="end" font-size="12" fill="#8b949e">0%</text>
<line x1="70" x2="370" y1="228" y2="228" stroke="#252c36"/>
<text x="62" y="232" text-anchor="end" font-size="12" fill="#8b949e">20%</text>
<line x1="70" x2="370" y1="176" y2="176" stroke="#252c36"/>
<text x="62" y="180" text-anchor="end" font-size="12" fill="#8b949e">40%</text>
<line x1="70" x2="370" y1="124" y2="124" stroke="#252c36"/>
<text x="62" y="128" text-anchor="end" font-size="12" fill="#8b949e">60%</text>
<line x1="70" x2="370" y1="72" y2="72" stroke="#252c36"/>
<text x="62" y="76" text-anchor="end" font-size="12" fill="#8b949e">80%</text>
<rect x="74.0" y="235.8" width="20" height="44.2" fill="#8b949e" fill-opacity="0.55"/>
<text x="84.0" y="230.8" text-anchor="middle" font-size="12" fill="#c9d1d9">17</text>
<rect x="96.0" y="235.8" width="20" height="44.2" fill="#39d2c0" fill-opacity="0.9"/>
<text x="106.0" y="230.8" text-anchor="middle" font-size="12" fill="#39d2c0">17</text>
<text x="95.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">4</text>
<rect x="124.0" y="212.4" width="20" height="67.6" fill="#8b949e" fill-opacity="0.55"/>
<text x="134.0" y="207.4" text-anchor="middle" font-size="12" fill="#c9d1d9">26</text>
<rect x="146.0" y="212.4" width="20" height="67.6" fill="#39d2c0" fill-opacity="0.9"/>
<text x="156.0" y="207.4" text-anchor="middle" font-size="12" fill="#39d2c0">26</text>
<text x="145.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">7</text>
<rect x="174.0" y="194.2" width="20" height="85.8" fill="#8b949e" fill-opacity="0.55"/>
<text x="184.0" y="189.2" text-anchor="middle" font-size="12" fill="#c9d1d9">33</text>
<rect x="196.0" y="267.0" width="20" height="13.0" fill="#39d2c0" fill-opacity="0.9"/>
<text x="206.0" y="262.0" text-anchor="middle" font-size="12" fill="#39d2c0">5</text>
<text x="195.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">8</text>
<rect x="224.0" y="178.6" width="20" height="101.4" fill="#8b949e" fill-opacity="0.55"/>
<text x="234.0" y="173.6" text-anchor="middle" font-size="12" fill="#c9d1d9">39</text>
<rect x="246.0" y="261.8" width="20" height="18.2" fill="#39d2c0" fill-opacity="0.9"/>
<text x="256.0" y="256.8" text-anchor="middle" font-size="12" fill="#39d2c0">7</text>
<text x="245.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">10</text>
<rect x="274.0" y="165.6" width="20" height="114.4" fill="#8b949e" fill-opacity="0.55"/>
<text x="284.0" y="160.6" text-anchor="middle" font-size="12" fill="#c9d1d9">44</text>
<rect x="296.0" y="254.0" width="20" height="26.0" fill="#39d2c0" fill-opacity="0.9"/>
<text x="306.0" y="249.0" text-anchor="middle" font-size="12" fill="#39d2c0">10</text>
<text x="295.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">12</text>
<rect x="324.0" y="147.4" width="20" height="132.6" fill="#8b949e" fill-opacity="0.55"/>
<text x="334.0" y="142.4" text-anchor="middle" font-size="12" fill="#c9d1d9">51</text>
<rect x="346.0" y="272.2" width="20" height="7.8" fill="#39d2c0" fill-opacity="0.9"/>
<text x="356.0" y="267.2" text-anchor="middle" font-size="12" fill="#39d2c0">3</text>
<text x="345.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">14</text>
<text x="220" y="322" text-anchor="middle" font-size="12" fill="#8b949e">Player moves in the line</text>
<text x="450" y="66" font-size="14" font-weight="700" fill="#e6edf3">Per-move recall r = 0.9</text>
<line x1="450" x2="750" y1="280" y2="280" stroke="#252c36"/>
<text x="442" y="284" text-anchor="end" font-size="12" fill="#8b949e">0%</text>
<line x1="450" x2="750" y1="228" y2="228" stroke="#252c36"/>
<text x="442" y="232" text-anchor="end" font-size="12" fill="#8b949e">20%</text>
<line x1="450" x2="750" y1="176" y2="176" stroke="#252c36"/>
<text x="442" y="180" text-anchor="end" font-size="12" fill="#8b949e">40%</text>
<line x1="450" x2="750" y1="124" y2="124" stroke="#252c36"/>
<text x="442" y="128" text-anchor="end" font-size="12" fill="#8b949e">60%</text>
<line x1="450" x2="750" y1="72" y2="72" stroke="#252c36"/>
<text x="442" y="76" text-anchor="end" font-size="12" fill="#8b949e">80%</text>
<rect x="454.0" y="204.6" width="20" height="75.4" fill="#8b949e" fill-opacity="0.55"/>
<text x="464.0" y="199.6" text-anchor="middle" font-size="12" fill="#c9d1d9">29</text>
<rect x="476.0" y="204.6" width="20" height="75.4" fill="#39d2c0" fill-opacity="0.9"/>
<text x="486.0" y="199.6" text-anchor="middle" font-size="12" fill="#39d2c0">29</text>
<text x="475.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">4</text>
<rect x="504.0" y="183.8" width="20" height="96.2" fill="#8b949e" fill-opacity="0.55"/>
<text x="514.0" y="178.8" text-anchor="middle" font-size="12" fill="#c9d1d9">37</text>
<rect x="526.0" y="183.8" width="20" height="96.2" fill="#39d2c0" fill-opacity="0.9"/>
<text x="536.0" y="178.8" text-anchor="middle" font-size="12" fill="#39d2c0">37</text>
<text x="525.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">7</text>
<rect x="554.0" y="142.2" width="20" height="137.8" fill="#8b949e" fill-opacity="0.55"/>
<text x="564.0" y="137.2" text-anchor="middle" font-size="12" fill="#c9d1d9">53</text>
<rect x="576.0" y="241.0" width="20" height="39.0" fill="#39d2c0" fill-opacity="0.9"/>
<text x="586.0" y="236.0" text-anchor="middle" font-size="12" fill="#39d2c0">15</text>
<text x="575.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">8</text>
<rect x="604.0" y="129.2" width="20" height="150.8" fill="#8b949e" fill-opacity="0.55"/>
<text x="614.0" y="124.2" text-anchor="middle" font-size="12" fill="#c9d1d9">58</text>
<rect x="626.0" y="230.6" width="20" height="49.4" fill="#39d2c0" fill-opacity="0.9"/>
<text x="636.0" y="225.6" text-anchor="middle" font-size="12" fill="#39d2c0">19</text>
<text x="625.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">10</text>
<rect x="654.0" y="121.4" width="20" height="158.6" fill="#8b949e" fill-opacity="0.55"/>
<text x="664.0" y="116.4" text-anchor="middle" font-size="12" fill="#c9d1d9">61</text>
<rect x="676.0" y="220.2" width="20" height="59.8" fill="#39d2c0" fill-opacity="0.9"/>
<text x="686.0" y="215.2" text-anchor="middle" font-size="12" fill="#39d2c0">23</text>
<text x="675.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">12</text>
<rect x="704.0" y="90.2" width="20" height="189.8" fill="#8b949e" fill-opacity="0.55"/>
<text x="714.0" y="85.2" text-anchor="middle" font-size="12" fill="#c9d1d9">73</text>
<rect x="726.0" y="251.4" width="20" height="28.6" fill="#39d2c0" fill-opacity="0.9"/>
<text x="736.0" y="246.4" text-anchor="middle" font-size="12" fill="#39d2c0">11</text>
<text x="725.0" y="298" text-anchor="middle" font-size="12" fill="#c9d1d9">14</text>
<text x="600" y="322" text-anchor="middle" font-size="12" fill="#8b949e">Player moves in the line</text>
<rect x="70" y="14" width="16" height="12" fill="#8b949e" fill-opacity="0.55"/>
<text x="94" y="25" font-size="13" fill="#c9d1d9">Any mistake gives at most Hard (%)</text>
<rect x="420" y="14" width="16" height="12" fill="#39d2c0" fill-opacity="0.9"/>
<text x="444" y="25" font-size="13" fill="#c9d1d9">Decided: Good up to L(M) − 1 (%)</text>
</svg>
</div>
<figcaption><strong>Figure 5.</strong> Share of reviews that are Hard because of mistakes, under the decided mistake limits, for two ways of setting the Good limit. Design arithmetic from <a href="session-grading-record.html#83-hard-share-by-good-rule-design-arithmetic">record section 8.3</a>, with each move right independently with chance r; not a measurement. Generator: this page's HTML.</figcaption>
</figure>

Hard is still a pass, but in FSRS each Hard raises the card's difficulty and makes its interval grow less. [Figure 5](#fig-hard-share) shows what would happen if any mistake capped the grade at Hard: at recall 0.9 a 14-move line would be Hard 73% of the time from mistakes alone, against 11% under the decided rule. Long lines would gather difficulty just for being long.

With Good allowed up to $L(M) - 1$ mistakes, Hard marks a review that is at the limit or slow. On lines of 4 to 7 moves the two rules are the same, because their Good limit is 0, and 3-move lines allow no mistake at all. Lines of 3 to 7 moves are 79.6% of the catalog, so for most lines the decided rule still means "any mistake gives at most Hard". The figure counts only Hard grades caused by mistakes; slow reviews add more, equally under both rules ([record section 7.4](session-grading-record.html#74-good-allows-mistakes-below-the-limit)).

</section>

<section class="card" id="app">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · the Repeating screen</p>
<p class="slide-title">The screen ends a review at the fifth mistake; four mistakes are already Again on every line</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 420" class="sgv sg-w" role="img" aria-label="Mistakes 0 to 5 in a Repeating review. The screen shows a hint after each of the first four mistakes and ends the review at the fifth, saving it as Again. Under the rule, 4 mistakes are over the limit on every line length (limits 0, 1, 2 and 3), so a finished review with 4 mistakes is Again too."><text x="0" y="36" font-size="18" class="g-v g-h g-m">REPEATING SCREEN</text><text x="0" y="136" font-size="18" class="g-d g-m">GRADE IF FINISHED</text><text x="282" y="120" font-size="24" class="g-c g-b">0</text><text x="418" y="120" font-size="24" class="g-c g-b">1</text><rect x="362" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M396.0 50 L430.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M436.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="418" y="86" font-size="18" class="g-s g-c">hint 1</text><text x="554" y="120" font-size="24" class="g-c g-b">2</text><rect x="498" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M532.0 50 L566.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M572.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="554" y="86" font-size="18" class="g-s g-c">hint 2</text><text x="690" y="120" font-size="24" class="g-c g-b">3</text><rect x="634" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M668.0 50 L702.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M708.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="690" y="86" font-size="18" class="g-s g-c">hint 3</text><text x="826" y="120" font-size="24" class="g-c g-b">4</text><rect x="770" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M804.0 50 L838.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M844.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="826" y="86" font-size="18" class="g-s g-c">hint 4</text><text x="962" y="120" font-size="24" class="g-c g-b">5</text><rect x="898" y="14" width="128" height="52" rx="8" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="2"/><text x="962" y="37" font-size="18" class="g-c g-b">review ends</text><text x="962" y="58" font-size="18" class="g-r g-c">saved as Again</text><text x="0" y="185" font-size="19" class="g-h">≤ 3 moves</text><text x="196" y="185" font-size="18" class="g-d g-e">L = 0</text><rect x="218" y="152" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="185" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="418" y="185" font-size="19" class="g-c g-b">Again</text><rect x="490" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="554" y="185" font-size="19" class="g-c g-b">Again</text><rect x="626" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="185" font-size="19" class="g-c g-b">Again</text><rect x="762" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="185" font-size="19" class="g-c g-b">Again</text><rect x="898" y="152" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="184" font-size="18" class="g-d g-c">not reached</text><text x="0" y="247" font-size="19" class="g-h">4–7 moves</text><text x="196" y="247" font-size="18" class="g-d g-e">L = 1</text><rect x="218" y="214" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="247" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="214" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="418" y="247" font-size="19" class="g-c g-b">Hard</text><rect x="490" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="554" y="247" font-size="19" class="g-c g-b">Again</text><rect x="626" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="247" font-size="19" class="g-c g-b">Again</text><rect x="762" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="247" font-size="19" class="g-c g-b">Again</text><rect x="898" y="214" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="246" font-size="18" class="g-d g-c">not reached</text><text x="0" y="309" font-size="19" class="g-h">8–12 moves</text><text x="196" y="309" font-size="18" class="g-d g-e">L = 2</text><rect x="218" y="276" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="309" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="276" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="418" y="309" font-size="19" class="g-c">Good/Hard</text><rect x="490" y="276" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="554" y="309" font-size="19" class="g-c g-b">Hard</text><rect x="626" y="276" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="309" font-size="19" class="g-c g-b">Again</text><rect x="762" y="276" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="309" font-size="19" class="g-c g-b">Again</text><rect x="898" y="276" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="308" font-size="18" class="g-d g-c">not reached</text><text x="0" y="371" font-size="19" class="g-h">13+ moves</text><text x="196" y="371" font-size="18" class="g-d g-e">L = 3</text><rect x="218" y="338" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="371" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="338" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="418" y="371" font-size="19" class="g-c">Good/Hard</text><rect x="490" y="338" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="554" y="371" font-size="19" class="g-c">Good/Hard</text><rect x="626" y="338" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="690" y="371" font-size="19" class="g-c g-b">Hard</text><rect x="762" y="338" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="371" font-size="19" class="g-c g-b">Again</text><rect x="898" y="338" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="370" font-size="18" class="g-d g-c">not reached</text><rect x="756" y="144" width="140" height="252" rx="10" fill="none" stroke="#ff7b72" stroke-width="2.5"/><text x="214" y="412" font-size="18" class="g-s">Easy–Hard: no mistakes, the time band decides · Good/Hard: below the limit, the time band decides</text></svg><svg viewBox="0 0 340 400" class="sgv sg-n" role="img" aria-label="Mistakes 0 to 5 against line length: hints after mistakes 1 to 4, the review ends at 5; 4 mistakes are already Again on every line length."><text x="0" y="14" font-size="14" class="g-d">mistakes</text><text x="208" y="14" font-size="14" class="g-d g-c">moves in the line</text><text x="109" y="34" font-size="14.5" class="g-c g-b">≤ 3</text><text x="175" y="34" font-size="14.5" class="g-c g-b">4–7</text><text x="241" y="34" font-size="14.5" class="g-c g-b">8–12</text><text x="307" y="34" font-size="14.5" class="g-c g-b">13+</text><text x="0" y="68" font-size="16" class="g-b">0</text><rect x="78" y="46" width="62" height="46" rx="5" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1"/><text x="109" y="66" font-size="14" class="g-c">Easy to</text><text x="109" y="83" font-size="14" class="g-c">Hard</text><rect x="144" y="46" width="62" height="46" rx="5" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1"/><text x="175" y="66" font-size="14" class="g-c">Easy to</text><text x="175" y="83" font-size="14" class="g-c">Hard</text><rect x="210" y="46" width="62" height="46" rx="5" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1"/><text x="241" y="66" font-size="14" class="g-c">Easy to</text><text x="241" y="83" font-size="14" class="g-c">Hard</text><rect x="276" y="46" width="62" height="46" rx="5" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1"/><text x="307" y="66" font-size="14" class="g-c">Easy to</text><text x="307" y="83" font-size="14" class="g-c">Hard</text><text x="0" y="124" font-size="16" class="g-b">1</text><text x="16" y="124" font-size="14" class="g-v">hint</text><rect x="78" y="102" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="109" y="130" font-size="14.5" class="g-c g-b">Again</text><rect x="144" y="102" width="62" height="46" rx="5" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="175" y="130" font-size="14.5" class="g-c g-b">Hard</text><rect x="210" y="102" width="62" height="46" rx="5" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="241" y="122" font-size="14" class="g-c">Good</text><text x="241" y="139" font-size="14" class="g-c">or Hard</text><rect x="276" y="102" width="62" height="46" rx="5" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="307" y="122" font-size="14" class="g-c">Good</text><text x="307" y="139" font-size="14" class="g-c">or Hard</text><text x="0" y="180" font-size="16" class="g-b">2</text><text x="16" y="180" font-size="14" class="g-v">hint</text><rect x="78" y="158" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="109" y="186" font-size="14.5" class="g-c g-b">Again</text><rect x="144" y="158" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="175" y="186" font-size="14.5" class="g-c g-b">Again</text><rect x="210" y="158" width="62" height="46" rx="5" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="241" y="186" font-size="14.5" class="g-c g-b">Hard</text><rect x="276" y="158" width="62" height="46" rx="5" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1"/><text x="307" y="178" font-size="14" class="g-c">Good</text><text x="307" y="195" font-size="14" class="g-c">or Hard</text><text x="0" y="236" font-size="16" class="g-b">3</text><text x="16" y="236" font-size="14" class="g-v">hint</text><rect x="78" y="214" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="109" y="242" font-size="14.5" class="g-c g-b">Again</text><rect x="144" y="214" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="175" y="242" font-size="14.5" class="g-c g-b">Again</text><rect x="210" y="214" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1"/><text x="241" y="242" font-size="14.5" class="g-c g-b">Again</text><rect x="276" y="214" width="62" height="46" rx="5" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1"/><text x="307" y="242" font-size="14.5" class="g-c g-b">Hard</text><text x="0" y="292" font-size="16" class="g-b">4</text><text x="16" y="292" font-size="14" class="g-v">hint</text><rect x="78" y="270" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2"/><text x="109" y="298" font-size="14.5" class="g-c g-b">Again</text><rect x="144" y="270" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2"/><text x="175" y="298" font-size="14.5" class="g-c g-b">Again</text><rect x="210" y="270" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2"/><text x="241" y="298" font-size="14.5" class="g-c g-b">Again</text><rect x="276" y="270" width="62" height="46" rx="5" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2"/><text x="307" y="298" font-size="14.5" class="g-c g-b">Again</text><text x="0" y="348" font-size="16" class="g-b">5</text><text x="16" y="348" font-size="14" class="g-r">ends</text><rect x="78" y="326" width="62" height="46" rx="5" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 3"/><text x="109" y="354" font-size="14" class="g-r g-c">Again</text><rect x="144" y="326" width="62" height="46" rx="5" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 3"/><text x="175" y="354" font-size="14" class="g-r g-c">Again</text><rect x="210" y="326" width="62" height="46" rx="5" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 3"/><text x="241" y="354" font-size="14" class="g-r g-c">Again</text><rect x="276" y="326" width="62" height="46" rx="5" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 3"/><text x="307" y="354" font-size="14" class="g-r g-c">Again</text><rect x="74" y="266" width="266" height="54" rx="7" fill="none" stroke="#ff7b72" stroke-width="2"/></svg></figure></div>
<p class="slide-scope">Inferred from the browser code since commit 42a6810, not observed in a session · the hints themselves are a product choice still open in the App &amp; Practice record</p>
<!-- /slide -->

## The app's hints and its relearn prompt fit the rule

<p class="bs-lead">The Repeating screen shows the expected move after each of the first four mistakes and ends the review at the fifth, saving it as Again; a finished review is graded by the rule, which already gives Again at 4 mistakes on every line.</p>

<figure id="fig-relearn">
<div>
<svg viewBox="0 0 1050 420" class="sgv" role="img" aria-labelledby="fig-relearn-svg-title fig-relearn-svg-desc" style="display:block;width:100%;max-width:1100px;height:auto"><title id="fig-relearn-svg-title">Hints and the end of a review against the mistake limits</title><desc id="fig-relearn-svg-desc">Mistakes 0 to 5 in a Repeating review. The screen shows a hint after each of the first four mistakes and ends the review at the fifth, saving it as Again. Under the rule, 4 mistakes are over the limit on every line length (limits 0, 1, 2 and 3), so a finished review with 4 mistakes is Again too.</desc><text x="0" y="36" font-size="18" class="g-v g-h g-m">REPEATING SCREEN</text><text x="0" y="136" font-size="18" class="g-d g-m">GRADE IF FINISHED</text><text x="282" y="120" font-size="24" class="g-c g-b">0</text><text x="418" y="120" font-size="24" class="g-c g-b">1</text><rect x="362" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M396.0 50 L430.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M436.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="418" y="86" font-size="18" class="g-s g-c">hint 1</text><text x="554" y="120" font-size="24" class="g-c g-b">2</text><rect x="498" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M532.0 50 L566.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M572.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="554" y="86" font-size="18" class="g-s g-c">hint 2</text><text x="690" y="120" font-size="24" class="g-c g-b">3</text><rect x="634" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M668.0 50 L702.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M708.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="690" y="86" font-size="18" class="g-s g-c">hint 3</text><text x="826" y="120" font-size="24" class="g-c g-b">4</text><rect x="770" y="14" width="112" height="52" rx="8" fill="#bc8cff" fill-opacity="0.12" stroke="#bc8cff" stroke-width="1.5"/><path d="M804.0 50 L838.0 26" stroke="#bc8cff" stroke-width="3" fill="none"/><path d="M844.0 22 l-12 2 l6 9z" fill="#bc8cff"/><text x="826" y="86" font-size="18" class="g-s g-c">hint 4</text><text x="962" y="120" font-size="24" class="g-c g-b">5</text><rect x="898" y="14" width="128" height="52" rx="8" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="2"/><text x="962" y="37" font-size="18" class="g-c g-b">review ends</text><text x="962" y="58" font-size="18" class="g-r g-c">saved as Again</text><text x="0" y="185" font-size="19" class="g-h">≤ 3 moves</text><text x="196" y="185" font-size="18" class="g-d g-e">L = 0</text><rect x="218" y="152" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="185" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="418" y="185" font-size="19" class="g-c g-b">Again</text><rect x="490" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="554" y="185" font-size="19" class="g-c g-b">Again</text><rect x="626" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="185" font-size="19" class="g-c g-b">Again</text><rect x="762" y="152" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="185" font-size="19" class="g-c g-b">Again</text><rect x="898" y="152" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="184" font-size="18" class="g-d g-c">not reached</text><text x="0" y="247" font-size="19" class="g-h">4–7 moves</text><text x="196" y="247" font-size="18" class="g-d g-e">L = 1</text><rect x="218" y="214" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="247" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="214" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="418" y="247" font-size="19" class="g-c g-b">Hard</text><rect x="490" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="554" y="247" font-size="19" class="g-c g-b">Again</text><rect x="626" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="247" font-size="19" class="g-c g-b">Again</text><rect x="762" y="214" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="247" font-size="19" class="g-c g-b">Again</text><rect x="898" y="214" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="246" font-size="18" class="g-d g-c">not reached</text><text x="0" y="309" font-size="19" class="g-h">8–12 moves</text><text x="196" y="309" font-size="18" class="g-d g-e">L = 2</text><rect x="218" y="276" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="309" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="276" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="418" y="309" font-size="19" class="g-c">Good/Hard</text><rect x="490" y="276" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="554" y="309" font-size="19" class="g-c g-b">Hard</text><rect x="626" y="276" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.1" stroke="#ff7b72" stroke-width="1.2"/><text x="690" y="309" font-size="19" class="g-c g-b">Again</text><rect x="762" y="276" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="309" font-size="19" class="g-c g-b">Again</text><rect x="898" y="276" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="308" font-size="18" class="g-d g-c">not reached</text><text x="0" y="371" font-size="19" class="g-h">13+ moves</text><text x="196" y="371" font-size="18" class="g-d g-e">L = 3</text><rect x="218" y="338" width="128" height="52" rx="6" fill="#79c0ff" fill-opacity="0.1" stroke="#79c0ff" stroke-width="1.2"/><text x="282" y="371" font-size="19" class="g-c">Easy–Hard</text><rect x="354" y="338" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="418" y="371" font-size="19" class="g-c">Good/Hard</text><rect x="490" y="338" width="128" height="52" rx="6" fill="#39d2c0" fill-opacity="0.1" stroke="#39d2c0" stroke-width="1.2"/><text x="554" y="371" font-size="19" class="g-c">Good/Hard</text><rect x="626" y="338" width="128" height="52" rx="6" fill="#ffa657" fill-opacity="0.1" stroke="#ffa657" stroke-width="1.2"/><text x="690" y="371" font-size="19" class="g-c g-b">Hard</text><rect x="762" y="338" width="128" height="52" rx="6" fill="#ff7b72" fill-opacity="0.2" stroke="#ff7b72" stroke-width="2.5"/><text x="826" y="371" font-size="19" class="g-c g-b">Again</text><rect x="898" y="338" width="128" height="52" rx="6" fill="none" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="5 4"/><text x="962" y="370" font-size="18" class="g-d g-c">not reached</text><rect x="756" y="144" width="140" height="252" rx="10" fill="none" stroke="#ff7b72" stroke-width="2.5"/><text x="214" y="412" font-size="18" class="g-s">Easy–Hard: no mistakes, the time band decides · Good/Hard: below the limit, the time band decides</text></svg>
</div>
<figcaption><strong>Figure 6.</strong> What the Repeating screen does after each mistake (top) and the grade a finished review gets for each mistake count and line length (rows), from <a href="session-grading-record.html#4-interaction-with-the-apps-repeating-screen">record section 4</a>. The outlined column is 4 mistakes. Generator: <code>page_figures.py</code> in the topic folder (<a href="session-grading-record.html#page-presentation-and-numeric-sources">record</a>).</figcaption>
</figure>

Since commit `42a6810` each of the first four mistakes shows the expected move as an arrow, and the board accepts only that move until it is played. A fifth mistake ends the review: the only action left is Learn this line again, which saves the review as Again and starts Learning. Choosing to relearn is the player saying they do not remember the line, so Again is correct.

[Figure 6](#fig-relearn) shows why the two never disagree. After a mistake the board accepts only the hinted move, so in the browser each move can have at most one wrong attempt, and the screen's count of wrong attempts is the rule's mistake count $k$. A review finished in the browser therefore has at most 4 mistakes, and 4 is over every limit, the largest being 3. The screen ends only reviews that the rule would already grade Again. This is inferred from the code, not observed in a browser session; [record section 4.1](session-grading-record.html#41-hints-after-mistakes) cites the lines in `LessonPage.tsx` and `ml_engine.py`. The backend itself does not enforce one wrong attempt per move, so the equality holds for the browser only.

The hints do not touch the time either. A move with a mistake is not timed, so copying the hinted move never enters $\bar{T}$. Whether hints stay is a separate product decision of the [App & Practice record](app-practice-record.html); the rule does not depend on it. When the rule was decided, the screen offered relearning after 2 wrong attempts and forced it after 4; the rule needed no change when the hints replaced those prompts.

The rule grades unassisted Repeating reviews only. Grading of guided Learning sessions is not covered and is [still open](#next).

</section>

<section class="card" id="earlier-rule">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · the earlier rule</p>
<p class="slide-title">The earlier rule made any mistake Again; the decided rule judges one mistake by line length</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 400" class="sgv sg-w" role="img" aria-label="Of 123,891 synthetic reviews, 61.6% had no mistake and 38.4% had one or more; the earlier rule made all of those Again. One mistake: Again on every line under the earlier rule; under the decided rule Again on 3-move lines, Hard on 4 to 7, Good or Hard by time from 8 moves."><text x="0" y="22" font-size="18" class="g-d g-m">SYNTHETIC REVIEWS BY MISTAKES (123,891 REVIEWS)</text><rect x="0" y="96" width="646.8" height="64" fill="#39d2c0" fill-opacity="0.35" stroke="#0d1117" stroke-width="1"/><rect x="646.8" y="96" width="255.2" height="64" fill="#ff7b72" fill-opacity="0.47" stroke="#0d1117" stroke-width="1"/><rect x="901.9" y="96" width="97.7" height="64" fill="#ff7b72" fill-opacity="0.39" stroke="#0d1117" stroke-width="1"/><rect x="999.6" y="96" width="34.6" height="64" fill="#ff7b72" fill-opacity="0.31" stroke="#0d1117" stroke-width="1"/><rect x="1034.2" y="96" width="15.8" height="64" fill="#ff7b72" fill-opacity="0.23" stroke="#0d1117" stroke-width="1"/><text x="10" y="135.6" font-size="21" class="g-b">no mistake: 61.6%</text><text x="774.4" y="135.6" font-size="21" class="g-c g-b">1: 24.3%</text><text x="950.8" y="135.6" font-size="18.9" class="g-c">2: 9.3%</text><line x1="1016.9" y1="160" x2="1016.9" y2="174" stroke="#7d8896" stroke-width="1"/><text x="1020.9" y="190" font-size="18.9" class="g-s g-e">3: 3.3%</text><line x1="1042.1" y1="160" x2="1042.1" y2="200" stroke="#7d8896" stroke-width="1"/><text x="1046.1" y="216" font-size="18.9" class="g-s g-e">4+: 1.5%</text><path d="M646.8 86 v-12 H1050.0 v12" fill="none" stroke="#ff7b72" stroke-width="2.5"/><text x="848.4" y="62" font-size="21" class="g-r g-c g-b">38.4%: every one Again under the earlier rule</text><text x="0" y="226" font-size="18" class="g-d g-m">ONE MISTAKE, BY LINE LENGTH</text><text x="310" y="252" font-size="19" class="g-s g-c">3 moves or fewer</text><text x="520" y="252" font-size="19" class="g-s g-c">4–7 moves</text><text x="730" y="252" font-size="19" class="g-s g-c">8–12 moves</text><text x="940" y="252" font-size="19" class="g-s g-c">13 moves or more</text><text x="0" y="300" font-size="21" class="g-b">Earlier rule</text><text x="0" y="366" font-size="21" class="g-b">Decided rule</text><rect x="210" y="268" width="830" height="50" rx="8" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="2"/><text x="625" y="300" font-size="21" class="g-c g-b">Again on every line</text><rect x="210" y="334" width="200" height="50" rx="8" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="2"/><text x="310" y="366" font-size="21" class="g-c g-b">Again</text><rect x="420" y="334" width="200" height="50" rx="8" fill="#ffa657" fill-opacity="0.14" stroke="#ffa657" stroke-width="2"/><text x="520" y="366" font-size="21" class="g-c g-b">Hard</text><rect x="630" y="334" width="200" height="50" rx="8" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="2"/><text x="730" y="366" font-size="19" class="g-c g-b">Good or Hard by time</text><rect x="840" y="334" width="200" height="50" rx="8" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="2"/><text x="940" y="366" font-size="19" class="g-c g-b">Good or Hard by time</text></svg><svg viewBox="0 0 340 410" class="sgv sg-n" role="img" aria-label="Earlier rule: any mistake Again, 38.4% of synthetic reviews. Decided: one mistake is Again, Hard or Good/Hard by line length."><text x="0" y="14" font-size="14" class="g-d">Synthetic reviews by mistakes</text><rect x="0" y="70" width="209.4" height="40" fill="#39d2c0" fill-opacity="0.35" stroke="#0d1117" stroke-width="1"/><rect x="209.4" y="70" width="82.6" height="40" fill="#ff7b72" fill-opacity="0.47" stroke="#0d1117" stroke-width="1"/><rect x="292.1" y="70" width="31.6" height="40" fill="#ff7b72" fill-opacity="0.39" stroke="#0d1117" stroke-width="1"/><rect x="323.7" y="70" width="11.2" height="40" fill="#ff7b72" fill-opacity="0.31" stroke="#0d1117" stroke-width="1"/><rect x="334.9" y="70" width="5.1" height="40" fill="#ff7b72" fill-opacity="0.23" stroke="#0d1117" stroke-width="1"/><text x="10" y="95" font-size="14" class="g-b">no mistake: 61.6%</text><text x="250.8" y="95" font-size="14" class="g-c g-b">1</text><path d="M209.4 60 v-12 H340.0 v12" fill="none" stroke="#ff7b72" stroke-width="2.5"/><text x="340" y="40" font-size="14.5" class="g-r g-e g-b">38.4%: all Again (earlier)</text><text x="0" y="130" font-size="14" class="g-s">2: 9.3% · 3: 3.3% · 4+: 1.5%</text><text x="340" y="130" font-size="14" class="g-s g-e">1: 24.3%</text><text x="0" y="170" font-size="14" class="g-d">One mistake, by line length</text><text x="150" y="196" font-size="14.5" class="g-c g-b">Earlier</text><text x="272" y="196" font-size="14.5" class="g-c g-b">Decided</text><text x="0" y="235" font-size="14.5" class="g-s">≤ 3 moves</text><rect x="98" y="210" width="104" height="38" rx="6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.5"/><text x="150" y="234" font-size="14.5" class="g-c g-b">Again</text><rect x="218" y="210" width="120" height="38" rx="6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.5"/><text x="278" y="234" font-size="14.5" class="g-c g-b">Again</text><text x="0" y="283" font-size="14.5" class="g-s">4–7 moves</text><rect x="98" y="258" width="104" height="38" rx="6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.5"/><text x="150" y="282" font-size="14.5" class="g-c g-b">Again</text><rect x="218" y="258" width="120" height="38" rx="6" fill="#ffa657" fill-opacity="0.14" stroke="#ffa657" stroke-width="1.5"/><text x="278" y="282" font-size="14.5" class="g-c g-b">Hard</text><text x="0" y="331" font-size="14.5" class="g-s">8–12 moves</text><rect x="98" y="306" width="104" height="38" rx="6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.5"/><text x="150" y="330" font-size="14.5" class="g-c g-b">Again</text><rect x="218" y="306" width="120" height="38" rx="6" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="1.5"/><text x="278" y="330" font-size="14.5" class="g-c g-b">Good/Hard</text><text x="0" y="379" font-size="14.5" class="g-s">13+ moves</text><rect x="98" y="354" width="104" height="38" rx="6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.5"/><text x="150" y="378" font-size="14.5" class="g-c g-b">Again</text><rect x="218" y="354" width="120" height="38" rx="6" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="1.5"/><text x="278" y="378" font-size="14.5" class="g-c g-b">Good/Hard</text></svg></figure></div>
<p class="slide-scope">Synthetic: 123,891 Repeating reviews of the 2026-11-13 run, graded by the earlier rule · human mistakes are unmeasured · the time grading differed too</p>
<!-- /slide -->

## The earlier rule failed every review with a mistake and graded time with the physical move removed

<p class="bs-lead">Until commit <code>52e9535</code> on 2026-11-16, any mistake gave Again and the time per move, minus the player's physical move time, picked Easy, Good or Hard; every synthetic dataset and weight recorded before the move-recall experiment was graded this way.</p>

<figure id="fig-earlier">
<div>
<svg viewBox="0 0 1050 500" class="sgv" role="img" aria-labelledby="fig-earlier-svg-title fig-earlier-svg-desc" style="display:block;width:100%;max-width:1100px;height:auto"><title id="fig-earlier-svg-title">What the earlier rule did with mistakes and with time</title><desc id="fig-earlier-svg-desc">Panel A: of 123,891 synthetic Repeating reviews, 61.6% had no mistake, 24.3% one, 9.3% two, 3.3% three and 1.5% four or more; the earlier rule made all 38.4% with a mistake Again. Panel B: the earlier rule graded the time per move minus the baseline with boundaries at 500 and 1,800 ms; the decided rule grades the mean of the timed moves with boundaries at 1500, 3500 and 8000 ms and a cap at 20000 ms.</desc><text x="0" y="22" font-size="18" class="g-d g-m">A · SYNTHETIC REVIEWS BY MISTAKES, GRADED BY THE EARLIER RULE (123,891 REVIEWS)</text><rect x="0" y="96" width="646.8" height="60" fill="#39d2c0" fill-opacity="0.35" stroke="#0d1117" stroke-width="1"/><rect x="646.8" y="96" width="255.2" height="60" fill="#ff7b72" fill-opacity="0.47" stroke="#0d1117" stroke-width="1"/><rect x="901.9" y="96" width="97.7" height="60" fill="#ff7b72" fill-opacity="0.39" stroke="#0d1117" stroke-width="1"/><rect x="999.6" y="96" width="34.6" height="60" fill="#ff7b72" fill-opacity="0.31" stroke="#0d1117" stroke-width="1"/><rect x="1034.2" y="96" width="15.8" height="60" fill="#ff7b72" fill-opacity="0.23" stroke="#0d1117" stroke-width="1"/><text x="10" y="133.2" font-size="20" class="g-b">no mistake: 61.6%</text><text x="774.4" y="133.2" font-size="20" class="g-c g-b">1: 24.3%</text><text x="950.8" y="133.2" font-size="18" class="g-c">2: 9.3%</text><line x1="1016.9" y1="156" x2="1016.9" y2="170" stroke="#7d8896" stroke-width="1"/><text x="1020.9" y="186" font-size="18" class="g-s g-e">3: 3.3%</text><line x1="1042.1" y1="156" x2="1042.1" y2="196" stroke="#7d8896" stroke-width="1"/><text x="1046.1" y="212" font-size="18" class="g-s g-e">4+: 1.5%</text><path d="M646.8 86 v-12 H1050.0 v12" fill="none" stroke="#ff7b72" stroke-width="2.5"/><text x="848.4" y="62" font-size="20" class="g-r g-c g-b">38.4%: every one Again</text><text x="0" y="266" font-size="18" class="g-d g-m">B · TIME BOUNDARIES ON ONE LOGARITHMIC AXIS (MS)</text><text x="0" y="320" font-size="20" class="g-b">Earlier rule</text><text x="0" y="344" font-size="18" class="g-d">time per move − baseline</text><rect x="250" y="292" width="144.5" height="48" fill="#79c0ff" fill-opacity="0.14" stroke="#79c0ff" stroke-width="1.2"/><text x="322.2" y="323" font-size="19" class="g-c g-b">Easy</text><rect x="394.5" y="292" width="202" height="48" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="1.2"/><text x="495.4" y="323" font-size="19" class="g-c g-b">Good</text><rect x="596.4" y="292" width="443.6" height="48" fill="#ffa657" fill-opacity="0.14" stroke="#ffa657" stroke-width="1.2"/><text x="818.2" y="323" font-size="19" class="g-c g-b">Hard</text><text x="0" y="412" font-size="20" class="g-b">Decided rule</text><text x="0" y="436" font-size="18" class="g-d">mean of timed moves</text><rect x="250" y="384" width="317.7" height="48" fill="#79c0ff" fill-opacity="0.14" stroke="#79c0ff" stroke-width="1.2"/><text x="408.8" y="415" font-size="19" class="g-c g-b">Fast</text><rect x="567.7" y="384" width="133.6" height="48" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="1.2"/><text x="634.5" y="415" font-size="19" class="g-c g-b">Normal</text><rect x="701.3" y="384" width="130.3" height="48" fill="#ffa657" fill-opacity="0.14" stroke="#ffa657" stroke-width="1.2"/><text x="766.4" y="415" font-size="19" class="g-c g-b">Slow</text><rect x="831.6" y="384" width="144.5" height="48" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1.2"/><text x="903.8" y="415" font-size="19" class="g-c g-b">Very slow</text><rect x="976.1" y="384" width="63.9" height="48" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 4"/><text x="394.5" y="284" font-size="18" class="g-c g-b">500</text><text x="596.4" y="284" font-size="18" class="g-c g-b">1,800</text><text x="567.7" y="456" font-size="18" class="g-c g-b">1500</text><text x="701.3" y="456" font-size="18" class="g-c g-b">3500</text><text x="831.6" y="456" font-size="18" class="g-c g-b">8000</text><text x="976.1" y="456" font-size="18" class="g-c g-b">20000</text></svg>
</div>
<figcaption><strong>Figure 7.</strong> Panel A: mistakes per review in the synthetic reviews of the 2026-11-13 run, all graded by the earlier rule (<a href="session-grading-record.html#85-synthetic-evidence-under-the-earlier-rule">record section 8.5</a>). Panel B: the earlier and the decided time boundaries on one logarithmic axis; the two rules time different things (<a href="session-grading-record.html#71-earlier-rule-superseded">record section 7.1</a>). Generator: <code>page_figures.py</code> in the topic folder (<a href="session-grading-record.html#page-presentation-and-numeric-sources">record</a>).</figcaption>
</figure>

**The earlier rule.** Any first-attempt error gave Again. Otherwise the time per move minus the player's physical move time, `total_time_ms / M − baseline_ms`, gave Easy below 500 ms, Good from 500 to 1,800 ms and Hard above 1,800 ms. `total_time_ms` counts every attempt, retries included, and the line's first move. The simulator subtracted each synthetic player's `baseline_ms` (profile means 220, 300 and 380 ms, allowed from 150 to 500 ms); the app subtracted nothing and measured time on the server. The boundaries were therefore set for hesitation without the physical move.

**What it did to mistakes.** [Figure 7](#fig-earlier) panel A counts mistakes in the 123,891 Repeating reviews of the synthetic run of 2026-11-13: 61.6% had none, 24.3% one, 9.3% two, 3.3% three and 1.5% four or more. Under the earlier rule all 38.4% with a mistake were Again. How much one slip costs also depends on the line: one mistake leaves a median accuracy of 0.67 on lines of 2–3 moves, 0.80 on 4–5, 0.83 on 6–7, 0.88 on 8–9 and 0.91 on 10 or more. The decided rule therefore judges one mistake by line length: Again on lines of 3 moves or fewer, Hard on 4–7 moves, and Good or Hard by time on 8–12 moves and on 13 moves or more. [Figure 2](#fig-again-chance) shows what any-mistake-is-Again does to long lines.

**What it did to time.** Panel B puts both sets of boundaries on one axis. Regraded from the recorded times, the 76,287 clean synthetic reviews split as follows:

<div class="scroll" role="region" aria-label="Grade shares of clean synthetic reviews under the earlier rule and two variants; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:640px">

| Rule | Easy | Good | Hard |
|---|---|---|---|
| Earlier rule (baseline removed, 500 / 1,800 ms), as recorded | 31.5% | 65.1% | 3.4% |
| Mean time per move with the baseline kept, 500 / 1,800 ms | 5.8% | 85.5% | 8.7% |
| Mean time per move, candidate 800 / 2,100 ms (superseded) | 35.3% | 60.6% | 4.1% |

</div>
</div>

Kept unchanged without the baseline subtraction, the earlier boundaries would have made Easy rare. A candidate that raised both by 300 ms, about the synthetic players' median baseline of 302 ms, changed 6.5% of clean grades; the four decided bands replaced it. These shares only relate the candidate to the earlier rule; where human recall changes needs browser times from real players.

<div class="scroll" role="region" aria-label="Earlier and decided grading rule compared; scroll horizontally on narrow screens" tabindex="0" data-reader-horizontal style="overflow-x:auto">
<div style="min-width:760px">

| Question | Earlier rule (replaced) | Decided rule (2026-11-16) |
|---|---|---|
| What does one mistake do? | Again, on every line. | Again only on lines of 3 moves or fewer. Hard on 4–7 moves. From 8 moves it can still be Good. |
| How many mistakes give Again? | Any. | More than the line's limit: 0, 1, 2 or 3 by line length. |
| Which time is graded? | All time divided by the moves, minus `baseline_ms`. | The mean of the first-try correct moves without the line's first move, each capped at 20000 ms. Nothing is subtracted. |
| Where is time measured? | On the server in the app, where the baseline is zero. | In the browser. |
| Time boundaries | Easy below 500 ms, Good from 500 to 1,800 ms, Hard above 1,800 ms. | Fast below 1500 ms, Normal up to 3500 ms, Slow up to 8000 ms, Very slow above. |
| Can a review without mistakes be Hard? | Yes, above 1,800 ms. | Only when Very slow, above 8000 ms. |
| Can a review with mistakes be Easy? | No. | No. |

</div>
</div>

**What it graded.** Every synthetic dataset and trained weight recorded before the [move-recall experiment](move-recall.html) used this rule, and so did the app's weights until commit `fd3fe89`. Those experiments stay as results of the earlier rule. The session export cannot regrade them: its seven columns carry `accuracy` and `total_time_ms` but neither $M$, $k$ nor per-move times ([review dataset record, section 3.1](review-dataset-record.html#31-grading-inputs-in-the-export)). The rule and its evidence are in [record section 7.1](session-grading-record.html#71-earlier-rule-superseded) and [section 8.5](session-grading-record.html#85-synthetic-evidence-under-the-earlier-rule); the [review dataset record](review-dataset-record.html#35-evidence-for-choosing-the-boundaries) owns the measurement and its per-profile shares.

</section>

<section class="card" id="next">

<!-- slide -->
<p class="slide-eyebrow">Grading a review · what remains open</p>
<p class="slide-title">Real browser times will test each time boundary; the simulator cannot set them</p>
<div class="slide-main"><figure class="sg-face"><svg viewBox="0 0 1050 410" class="sgv sg-w" role="img" aria-label="The validation plan on the time axis, not run. Check 1, simulation, compares predicted and observed pass rates by line length and tests the mistake limits. Check 2, the physical floor from the fastest first-try moves, and check 4, mouse against touch, test the 1500 ms boundary. Check 3, more mistakes at the next review, tests 3500 and 8000 ms. No check targets the 20000 ms cap."><rect x="250" y="60" width="172.4" height="44" fill="#79c0ff" fill-opacity="0.12" stroke="#79c0ff" stroke-width="1"/><text x="336.2" y="88" font-size="19" class="g-c g-b">Fast</text><rect x="422.4" y="60" width="159.4" height="44" fill="#39d2c0" fill-opacity="0.12" stroke="#39d2c0" stroke-width="1"/><text x="502.1" y="88" font-size="19" class="g-c g-b">Normal</text><rect x="581.7" y="60" width="155.5" height="44" fill="#ffa657" fill-opacity="0.12" stroke="#ffa657" stroke-width="1"/><text x="659.5" y="88" font-size="19" class="g-c g-b">Slow</text><rect x="737.3" y="60" width="172.4" height="44" fill="#ff7b72" fill-opacity="0.12" stroke="#ff7b72" stroke-width="1"/><text x="823.4" y="88" font-size="19" class="g-c g-b">Very slow</text><rect x="909.6" y="60" width="130.4" height="44" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 4"/><line x1="422.4" y1="52" x2="422.4" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="422.4" y="44" font-size="18" class="g-c g-b">1500</text><line x1="581.7" y1="52" x2="581.7" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="581.7" y="44" font-size="18" class="g-c g-b">3500</text><line x1="737.3" y1="52" x2="737.3" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="737.3" y="44" font-size="18" class="g-c g-b">8000</text><line x1="909.6" y1="52" x2="909.6" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="909.6" y="44" font-size="18" class="g-c g-b">20000 cap</text><text x="0" y="88" font-size="19" class="g-s">Time boundaries (ms)</text><rect x="0" y="170" width="236" height="104" rx="8" fill="#bc8cff" fill-opacity="0.08" stroke="#bc8cff" stroke-width="1.5"/><text x="14" y="198" font-size="19" class="g-b">1 · Simulation</text><text x="14" y="224" font-size="18" class="g-s">pass chance vs pass</text><text x="14" y="246" font-size="18" class="g-s">rate by line length</text><text x="0" y="300" font-size="18" class="g-d">tests the mistake limits,</text><text x="0" y="322" font-size="18" class="g-d">not a time value</text><rect x="310.4" y="150" width="236" height="104" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="324.4" y="178" font-size="19" class="g-b">2 · Physical floor</text><text x="324.4" y="204" font-size="18" class="g-s">fastest first-try</text><text x="324.4" y="226" font-size="18" class="g-s">moves (5th percentile)</text><line x1="422.4" y1="148" x2="422.4" y2="116" stroke="#39d2c0" stroke-width="2"/><path d="M422.4 108 l-4.8 8 h9.6z" fill="#39d2c0"/><rect x="310.4" y="280" width="236" height="104" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="324.4" y="308" font-size="19" class="g-b">4 · Device</text><text x="324.4" y="334" font-size="18" class="g-s">mouse vs touch:</text><text x="324.4" y="356" font-size="18" class="g-s">share of Fast</text><path d="M310.36202656068485 332 h-22 V124 H414.36202656068485" fill="none" stroke="#39d2c0" stroke-width="1.5"/><path d="M420.36202656068485 124 l-9 -5 v10z" fill="#39d2c0"/><rect x="587.7" y="170" width="286" height="126" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="601.7" y="198" font-size="19" class="g-b">3 · Next review</text><text x="601.7" y="224" font-size="18" class="g-s">more mistakes at the line&#x27;s</text><text x="601.7" y="246" font-size="18" class="g-s">next review above the</text><text x="601.7" y="268" font-size="18" class="g-s">boundary? move it there</text><line x1="611.7" y1="168" x2="611.7" y2="116" stroke="#ffa657" stroke-width="2"/><path d="M611.7 108 l-4.8 8 h9.6z" fill="#ffa657"/><line x1="767.3" y1="168" x2="767.3" y2="116" stroke="#ffa657" stroke-width="2"/><path d="M767.3 108 l-4.8 8 h9.6z" fill="#ffa657"/><line x1="909.6" y1="116" x2="909.6" y2="186" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="3 3"/><text x="903.6" y="210" font-size="18" class="g-d">cap: no</text><text x="903.6" y="232" font-size="18" class="g-d">planned</text><text x="903.6" y="254" font-size="18" class="g-d">check</text></svg><svg viewBox="0 0 340 420" class="sgv sg-n" role="img" aria-label="Planned checks: floor and device test 1500 ms, next-review mistakes test 3500 and 8000 ms, no check for the cap; simulation tests the limits."><rect x="0" y="20" width="70" height="67.6" fill="#79c0ff" fill-opacity="0.14" stroke="#79c0ff" stroke-width="1"/><text x="35" y="58.8" font-size="15" class="g-c g-b">Fast</text><rect x="0" y="87.6" width="70" height="62.5" fill="#39d2c0" fill-opacity="0.14" stroke="#39d2c0" stroke-width="1"/><text x="35" y="123.9" font-size="15" class="g-c g-b">Normal</text><rect x="0" y="150.2" width="70" height="61" fill="#ffa657" fill-opacity="0.14" stroke="#ffa657" stroke-width="1"/><text x="35" y="185.7" font-size="15" class="g-c g-b">Slow</text><rect x="0" y="211.2" width="70" height="67.6" fill="#ff7b72" fill-opacity="0.14" stroke="#ff7b72" stroke-width="1"/><text x="35" y="250" font-size="15" class="g-c g-b">V. slow</text><rect x="0" y="278.8" width="70" height="51.2" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="3 3"/><line x1="0" y1="87.6" x2="92" y2="87.6" stroke="#e6edf3" stroke-width="1.2"/><text x="96" y="92.6" font-size="14" class="g-b">1500</text><line x1="0" y1="150.2" x2="92" y2="150.2" stroke="#e6edf3" stroke-width="1.2"/><text x="96" y="155.2" font-size="14" class="g-b">3500</text><line x1="0" y1="211.2" x2="92" y2="211.2" stroke="#e6edf3" stroke-width="1.2"/><text x="96" y="216.2" font-size="14" class="g-b">8000</text><line x1="0" y1="278.8" x2="92" y2="278.8" stroke="#e6edf3" stroke-width="1.2"/><text x="96" y="283.8" font-size="14" class="g-b">20000</text><text x="146" y="77.6" font-size="14" class="g-a">2 · floor: fastest moves</text><text x="146" y="97.6" font-size="14" class="g-a">4 · mouse vs touch</text><text x="146" y="159.2" font-size="14" class="g-w">3 · next-review mistakes</text><text x="146" y="220.2" font-size="14" class="g-w">3 · next-review mistakes</text><text x="146" y="287.8" font-size="14" class="g-d">cap: no planned check</text><text x="0" y="366" font-size="14" class="g-v">1 · simulation: pass rate by line</text><text x="0" y="384" font-size="14" class="g-v">length tests the mistake limits</text><text x="0" y="410" font-size="14" class="g-d">time axis in ms, logarithmic</text></svg></figure></div>
<p class="slide-scope">Validation plan, not run · also open: grading of guided Learning, grading inputs in the export, which weights ship with which scheduler</p>
<!-- /slide -->

## The app and the simulator run the rule; the time values, three questions and the weights decision remain open

<p class="bs-lead">The rule runs in the app and the simulator since commit <code>52e9535</code>, and training uses data graded by it; the time values wait for real browser times, and three choices around the rule are not decided.</p>

<div class="bs-checks">
<div class="bs-check"><span class="bs-badge bs-ok">Done</span><h3>Simulator</h3><p>A grading function from per-move data replaced the old one. A lapse now means "graded Again" instead of "any mistake". The test vectors replaced the old threshold tests.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Done</span><h3>Training and evaluation</h3><p>A pass is still a grade above Again, but it now means "mistakes within the limit". The hidden truth is the chance of passing under the limit.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Done</span><h3>App</h3><p>The browser times each move and sends the time with it. The backend grades with the rule, without a baseline, and the result screen explains each grade from its mistakes and pace.</p></div>
<div class="bs-check"><span class="bs-badge bs-ok">Done</span><h3>Data</h3><p>The move-recall experiment regenerated the synthetic data and retrained the weights; existing experiments stay as results of the earlier rule.</p></div>
</div>

The hidden truth for the new pass is the chance of at most $L(M)$ mistakes when each move is recalled with chance $R$, instead of the chance $R^M$ of a clean line:

$$p_{\text{pass}} = \sum_{k=0}^{L(M)} \binom{M}{k} (1-R)^k R^{M-k}$$

[Record section 5](session-grading-record.html#5-implementation-targets) names the files, functions and constants of each change.

<div class="bs-board">
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Which weights ship</b><span>Since commit <code>fd3fe89</code> the app loads per-move weights from the move-recall experiment, trained on data graded by this rule, but its scheduler still works line by line. Which weights ship with which scheduler is a team decision (<a href="move-recall-record.html#74-which-weights-ship">move recall record</a>).</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Guided Learning sessions</b><span>Whether they use the time bands, a fixed grade or no grade is not decided. The app grades no Learning session; the simulator grades them by the time bands, with no mistakes.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Grading inputs in the export</b><span>The session CSV has neither \(M\), \(k\) nor \(\bar{T}\), so a dataset cannot be regraded from it. Adding them is recommended, not decided.</span></div>
<div class="bs-row"><span class="bs-state bs-wait">Open</span><b>Time values</b><span>1500, 3500, 8000 and 20000 ms await the checks below.</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Decided</span><b>Memory after a passed review with mistakes</b><span>A Hard or Good review with mistakes is a success with its grade's update; the practice count drops only after Again (<a href="session-grading-record.html#61-memory-update-for-a-passed-review-with-mistakes">record section 6.1</a>).</span></div>
<div class="bs-row"><span class="bs-state bs-ok">Decided</span><b>One pause on 3-move lines</b><span>Accepted as real struggle on a short line; see vector 3 under <a href="#grades">worked examples</a>.</span></div>
</div>

### How the time values will be checked

<figure id="fig-checks">
<div>
<svg viewBox="0 0 1050 410" class="sgv" role="img" aria-labelledby="fig-checks-svg-title fig-checks-svg-desc" style="display:block;width:100%;max-width:1100px;height:auto"><title id="fig-checks-svg-title">Which planned check tests which boundary</title><desc id="fig-checks-svg-desc">The validation plan on the time axis, not run. Check 1, simulation, compares predicted and observed pass rates by line length and tests the mistake limits. Check 2, the physical floor from the fastest first-try moves, and check 4, mouse against touch, test the 1500 ms boundary. Check 3, more mistakes at the next review, tests 3500 and 8000 ms. No check targets the 20000 ms cap.</desc><rect x="250" y="60" width="172.4" height="44" fill="#79c0ff" fill-opacity="0.12" stroke="#79c0ff" stroke-width="1"/><text x="336.2" y="88" font-size="19" class="g-c g-b">Fast</text><rect x="422.4" y="60" width="159.4" height="44" fill="#39d2c0" fill-opacity="0.12" stroke="#39d2c0" stroke-width="1"/><text x="502.1" y="88" font-size="19" class="g-c g-b">Normal</text><rect x="581.7" y="60" width="155.5" height="44" fill="#ffa657" fill-opacity="0.12" stroke="#ffa657" stroke-width="1"/><text x="659.5" y="88" font-size="19" class="g-c g-b">Slow</text><rect x="737.3" y="60" width="172.4" height="44" fill="#ff7b72" fill-opacity="0.12" stroke="#ff7b72" stroke-width="1"/><text x="823.4" y="88" font-size="19" class="g-c g-b">Very slow</text><rect x="909.6" y="60" width="130.4" height="44" fill="none" stroke="#7d8896" stroke-width="1" stroke-dasharray="4 4"/><line x1="422.4" y1="52" x2="422.4" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="422.4" y="44" font-size="18" class="g-c g-b">1500</text><line x1="581.7" y1="52" x2="581.7" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="581.7" y="44" font-size="18" class="g-c g-b">3500</text><line x1="737.3" y1="52" x2="737.3" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="737.3" y="44" font-size="18" class="g-c g-b">8000</text><line x1="909.6" y1="52" x2="909.6" y2="116" stroke="#e6edf3" stroke-width="1.5"/><text x="909.6" y="44" font-size="18" class="g-c g-b">20000 cap</text><text x="0" y="88" font-size="19" class="g-s">Time boundaries (ms)</text><rect x="0" y="170" width="236" height="104" rx="8" fill="#bc8cff" fill-opacity="0.08" stroke="#bc8cff" stroke-width="1.5"/><text x="14" y="198" font-size="19" class="g-b">1 · Simulation</text><text x="14" y="224" font-size="18" class="g-s">pass chance vs pass</text><text x="14" y="246" font-size="18" class="g-s">rate by line length</text><text x="0" y="300" font-size="18" class="g-d">tests the mistake limits,</text><text x="0" y="322" font-size="18" class="g-d">not a time value</text><rect x="310.4" y="150" width="236" height="104" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="324.4" y="178" font-size="19" class="g-b">2 · Physical floor</text><text x="324.4" y="204" font-size="18" class="g-s">fastest first-try</text><text x="324.4" y="226" font-size="18" class="g-s">moves (5th percentile)</text><line x1="422.4" y1="148" x2="422.4" y2="116" stroke="#39d2c0" stroke-width="2"/><path d="M422.4 108 l-4.8 8 h9.6z" fill="#39d2c0"/><rect x="310.4" y="280" width="236" height="104" rx="8" fill="#39d2c0" fill-opacity="0.08" stroke="#39d2c0" stroke-width="1.5"/><text x="324.4" y="308" font-size="19" class="g-b">4 · Device</text><text x="324.4" y="334" font-size="18" class="g-s">mouse vs touch:</text><text x="324.4" y="356" font-size="18" class="g-s">share of Fast</text><path d="M310.36202656068485 332 h-22 V124 H414.36202656068485" fill="none" stroke="#39d2c0" stroke-width="1.5"/><path d="M420.36202656068485 124 l-9 -5 v10z" fill="#39d2c0"/><rect x="587.7" y="170" width="286" height="126" rx="8" fill="#ffa657" fill-opacity="0.08" stroke="#ffa657" stroke-width="1.5"/><text x="601.7" y="198" font-size="19" class="g-b">3 · Next review</text><text x="601.7" y="224" font-size="18" class="g-s">more mistakes at the line&#x27;s</text><text x="601.7" y="246" font-size="18" class="g-s">next review above the</text><text x="601.7" y="268" font-size="18" class="g-s">boundary? move it there</text><line x1="611.7" y1="168" x2="611.7" y2="116" stroke="#ffa657" stroke-width="2"/><path d="M611.7 108 l-4.8 8 h9.6z" fill="#ffa657"/><line x1="767.3" y1="168" x2="767.3" y2="116" stroke="#ffa657" stroke-width="2"/><path d="M767.3 108 l-4.8 8 h9.6z" fill="#ffa657"/><line x1="909.6" y1="116" x2="909.6" y2="186" stroke="#7d8896" stroke-width="1.2" stroke-dasharray="3 3"/><text x="903.6" y="210" font-size="18" class="g-d">cap: no</text><text x="903.6" y="232" font-size="18" class="g-d">planned</text><text x="903.6" y="254" font-size="18" class="g-d">check</text></svg>
</div>
<figcaption><strong>Figure 8.</strong> The four checks of the <a href="session-grading-record.html#9-validation-plan">validation plan</a>, placed at the boundary each one tests. None has been run. Generator: <code>page_figures.py</code> in the topic folder (<a href="session-grading-record.html#page-presentation-and-numeric-sources">record</a>).</figcaption>
</figure>

[Figure 8](#fig-checks) shows that each check targets a different value:

- **Check 1, simulation.** Check that FSRS's predicted pass chance matches the observed pass rate for short (3–5), medium (6–9) and long (10+) lines, and that long lines do not build up more difficulty than short ones. It tests the mistake limits, not a time value.
- **Check 2, the physical floor.** Once the app stores browser times, estimate the fastest a move can be played from the fastest first-try correct moves, for example the 5th percentile, and check that 1500 ms leaves room for recognition above it.
- **Check 3, the next review.** Check that reviews above 3500 ms and above 8000 ms are followed by more mistakes at the line's next review; move a boundary to where that failure rate clearly rises.
- **Check 4, the device.** Compare how often mouse and touch players land in each band. If touch players rarely reach Fast, the 1500 ms boundary measures the device, not the memory.

The plan names no check for the 20000 ms cap. The simulator cannot set the time values: its times come from modelled players, not real ones ([record section 9](session-grading-record.html#9-validation-plan)). The record was written from the code at commit `d69e01d` and rechecked against the code at `54c6d0c`; the only run behind its numbers is the arithmetic script of Figures 2 and 5, with no simulation, training, app session or human measurement ([record section 10](session-grading-record.html#10-source-coverage-and-verification-limits)). [How the app is built](system-architecture.html#practice) explains the grading path the app runs.

</section>

<!-- tab: What we propose to change -->

<section class="card" id="proposal-overview">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">A review grades accuracy first and speed only after a clean pass</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">PROPOSED GRADING · ONE LINE</div>
<p class="sg-proposal-heading">Count missed positions, then choose the grade</p>
<div class="sg-proposal-timeline"><span>Shared moves credited</span><span>Play remaining moves</span><span>Count missed positions</span><span>Choose grade</span><span>Show corrections</span></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## A review grades accuracy first and speed only after a clean pass

<p class="bs-lead"><strong>New proposal for discussion.</strong> Credit shared moves recalled in the preceding line, test the remaining moves without hints, and award one grade for the whole line.</p>

<figure class="sg-proposal-visual" id="new-rule-overview">
<div class="sg-proposal-label">PROPOSED GRADING · ONE LINE</div>
<p class="sg-proposal-heading">Count missed positions, then choose the grade</p>
<div class="sg-proposal-timeline"><span>Shared moves credited</span><span>Play remaining moves</span><span>Count missed positions</span><span>Choose grade</span><span>Show corrections</span></div>
<figcaption><strong>Figure P1.</strong> The proposed flow for one review. Source: proposed rule on this page.</figcaption>
</figure>

In [Figure P1](#new-rule-overview), a mistake means a position missed on the first attempt. Further attempts at that position do not add mistakes. A player may end a stuck review with Again and see the corrections.

</section>

<section class="card" id="proposal-shared">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">Shared moves are tested once and counted in every line that uses them</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">EXAMPLE · NINE-MOVE LINE</div>
<p class="sg-proposal-heading">Six shared moves + three fresh moves = nine moves in the grade</p>
<div class="sg-demo-track"><span>1 ✓</span><span>2 ✓</span><span>3 ✓</span><span>4 ✓</span><span>5 ✓</span><span>6 ✓</span><span class="sg-b">7</span><span class="sg-b">8</span><span class="sg-b">9</span></div>
<p>✓ Credited from the preceding line · Amber moves are played now</p>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## Shared moves are tested once and counted in every line that uses them

<p class="bs-lead">The second line starts where it diverges from the preceding line. Only consecutive moves recalled correctly on the first try carry forward.</p>

<figure class="sg-proposal-visual" id="new-rule-shared">
<div class="sg-proposal-label">EXAMPLE · NINE-MOVE LINE</div>
<p class="sg-proposal-heading">Six shared moves + three fresh moves = nine moves in the grade</p>
<div class="sg-demo-track"><span>1 ✓</span><span>2 ✓</span><span>3 ✓</span><span>4 ✓</span><span>5 ✓</span><span>6 ✓</span><span class="sg-b">7</span><span class="sg-b">8</span><span class="sg-b">9</span></div>
<p>✓ Credited from the preceding line · Amber moves are played now</p>
<figcaption><strong>Figure P2.</strong> A worked proposal with six credited and three fresh moves. Source: proposal example.</figcaption>
</figure>

If the first missed shared move was move 4, credit moves 1–3 and restart at move 4. In [Figure P2](#new-rule-shared), all six shared moves were correct. Credit applies only within the same review session and never creates response times.

</section>

<section class="card" id="proposal-accuracy">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">The allowance grows with line length and stops at three mistakes</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">PROPOSED PASS RULE</div>
<p class="sg-proposal-heading">Longer lines allow more missed positions before Again</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>Player moves</th><th>Maximum misses for a pass</th><th>Review ends Again</th></tr></thead>
<tbody><tr><th>1–4</th><td class="sg-grade-blue">0</td><td class="sg-grade-stop">1st miss</td></tr>
<tr><th>5–9</th><td class="sg-grade-hard">1</td><td class="sg-grade-stop">2nd miss</td></tr>
<tr><th>10–14</th><td class="sg-grade-hard">2</td><td class="sg-grade-stop">3rd miss</td></tr>
<tr><th>15 or more</th><td class="sg-grade-hard">3</td><td class="sg-grade-stop">4th miss</td></tr></tbody></table></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## The allowance grows with line length and stops at three mistakes

<p class="bs-lead">The proposed allowance is 20% of the whole line, rounded down, with a maximum of three missed positions.</p>

<figure class="sg-proposal-visual" id="new-rule-limits">
<div class="sg-proposal-label">PROPOSED PASS RULE</div>
<p class="sg-proposal-heading">Longer lines allow more missed positions before Again</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>Player moves</th><th>Maximum misses for a pass</th><th>Review ends Again</th></tr></thead>
<tbody><tr><th>1–4</th><td class="sg-grade-blue">0</td><td class="sg-grade-stop">1st miss</td></tr>
<tr><th>5–9</th><td class="sg-grade-hard">1</td><td class="sg-grade-stop">2nd miss</td></tr>
<tr><th>10–14</th><td class="sg-grade-hard">2</td><td class="sg-grade-stop">3rd miss</td></tr>
<tr><th>15 or more</th><td class="sg-grade-hard">3</td><td class="sg-grade-stop">4th miss</td></tr></tbody></table></div>
<figcaption><strong>Figure P3.</strong> The proposed allowance, calculated as the smaller of three and 20% of line length rounded down. Source: proposed rule.</figcaption>
</figure>

In [Figure P3](#new-rule-limits), the nine-move example allows one missed position. The second distinct miss ends the test as Again. The player can retry a missed position without hints until it is correct or choose “I don’t know” to finish with Again.

</section>

<section class="card" id="proposal-timing">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">Only fresh correct moves contribute to the average response time</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">PROPOSED TIMING · NINE-MOVE EXAMPLE</div>
<p class="sg-proposal-heading">Two fresh correct answers provide the average</p>
<div class="sg-proposal-timeline"><span>Moves 1–6 · credited · no time</span><span>Move 7 · first fresh turn · excluded</span><span>Move 8 · correct · timed</span><span>Move 9 · correct · timed</span></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## Only fresh correct moves contribute to the average response time

<p class="bs-lead">Measure the time for a player's first-try correct moves after the first fresh move. Credited moves, wrong moves and retries contribute no time.</p>

<figure class="sg-proposal-visual" id="new-rule-timing">
<div class="sg-proposal-label">PROPOSED TIMING · NINE-MOVE EXAMPLE</div>
<p class="sg-proposal-heading">Two fresh correct answers provide the average</p>
<div class="sg-proposal-timeline"><span>Moves 1–6 · credited · no time</span><span>Move 7 · first fresh turn · excluded</span><span>Move 8 · correct · timed</span><span>Move 9 · correct · timed</span></div>
<figcaption><strong>Figure P6.</strong> Timing inputs for an example review. Source: proposed rule.</figcaption>
</figure>

In [Figure P6](#new-rule-timing), an interruption is limited by capping each timed answer at 20 seconds. An average below 1.5 seconds is Fast. When there are no eligible timed moves, the proposal uses the Normal fallback. The threshold is a starting value awaiting human measurements.

</section>

<section class="card" id="proposal-grades">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">A clean fast review is Easy; a passed review with mistakes is Hard</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">GRADE DECISION</div>
<p class="sg-proposal-heading">One missed move in the nine-move example gives Hard</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>Outcome</th><th>Fast average below 1.5 s</th><th>Average 1.5 s or more</th></tr></thead>
<tbody><tr><th>No mistakes</th><td class="sg-grade-blue">Easy</td><td class="sg-grade-good">Good</td></tr>
<tr><th>Within allowance with mistakes</th><td class="sg-grade-hard">Hard</td><td class="sg-grade-hard">Hard</td></tr>
<tr><th>Above allowance or voluntary stop</th><td class="sg-grade-stop">Again</td><td class="sg-grade-stop">Again</td></tr></tbody></table></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## A clean fast review is Easy; a passed review with mistakes is Hard

<p class="bs-lead">After the accuracy check, speed distinguishes Easy and Good only when every position was recalled on the first try.</p>

<figure class="sg-proposal-visual" id="new-rule-grades">
<div class="sg-proposal-label">GRADE DECISION</div>
<p class="sg-proposal-heading">One missed move in the nine-move example gives Hard</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>Outcome</th><th>Fast average below 1.5 s</th><th>Average 1.5 s or more</th></tr></thead>
<tbody><tr><th>No mistakes</th><td class="sg-grade-blue">Easy</td><td class="sg-grade-good">Good</td></tr>
<tr><th>Within allowance with mistakes</th><td class="sg-grade-hard">Hard</td><td class="sg-grade-hard">Hard</td></tr>
<tr><th>Above allowance or voluntary stop</th><td class="sg-grade-stop">Again</td><td class="sg-grade-stop">Again</td></tr></tbody></table></div>
<figcaption><strong>Figure P4.</strong> The proposed grade decision for all line lengths. The 1.5-second threshold is a starting value. Source: proposed rule.</figcaption>
</figure>

For [Figure P4](#new-rule-grades), average only fresh moves that were right on the first attempt, excluding the first fresh move and capping each time at 20 seconds. If no eligible move is timed, use Good for a clean test. Timings are starting values and need human data before calibration.

</section>

<section class="card" id="proposal-result">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">The saved grade updates the line before corrections are shown</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">AFTER THE REVIEW</div>
<p class="sg-proposal-heading">See the answer, then return when the line is due</p>
<div class="sg-proposal-timeline"><span>Grade saved</span><span>Missed moves shown</span><span>Next review scheduled</span><span>Two Agains in a row → study</span></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## The saved grade updates the line before corrections are shown

<p class="bs-lead">Each completed or stopped review records one grade for its own line. FSRS uses that grade and its existing memory state to schedule the next review.</p>

<figure class="sg-proposal-visual" id="new-rule-result">
<div class="sg-proposal-label">AFTER THE REVIEW</div>
<p class="sg-proposal-heading">See the answer, then return when the line is due</p>
<div class="sg-proposal-timeline"><span>Grade saved</span><span>Missed moves shown</span><span>Next review scheduled</span><span>Two Agains in a row → study</span></div>
<figcaption><strong>Figure P5.</strong> Proposed correction and return-to-study flow. The two-failure threshold is a tunable starting value in the Repeating redesign.</figcaption>
</figure>

[Figure P5](#new-rule-result) distinguishes two missed moves in one test from two failed tests in a row. A completed early review is also graded and updates the schedule. The proposed rule requires team review, implementation in both app and simulator, and evaluation of the new allowance before adoption. [Repeating redesign plan](https://github.com/davszi/Tempo/blob/0292752942136b511f5cd4f361c902983dade409/docs/open/learning-repeating-redesign.md).

</section>

<section class="card" id="proposal-comparison">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">The new rule changes the allowance and reserves speed for clean reviews</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">CURRENT RULE · PROPOSED RULE</div>
<p class="sg-proposal-heading">The same first-try results can produce a different grade</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>One line · player moves</th><th>Mistakes</th><th>Today</th><th>Proposed</th></tr></thead>
<tbody><tr><th>4 moves</th><td>1</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-stop">Again</td></tr>
<tr><th>9 moves · fast</th><td>1</td><td class="sg-grade-good">Good</td><td class="sg-grade-hard">Hard</td></tr>
<tr><th>9 moves</th><td>2</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-stop">Again</td></tr>
<tr><th>10 moves</th><td>2</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-hard">Hard</td></tr></tbody></table></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## The new rule changes the allowance and reserves speed for clean reviews

<p class="bs-lead">The proposal calculates an allowance from 20% of the full line, rounded down and capped at three. A passed review with a mistake always earns Hard.</p>

<figure class="sg-proposal-visual" id="new-rule-comparison">
<div class="sg-proposal-label">CURRENT RULE · PROPOSED RULE</div>
<p class="sg-proposal-heading">The same first-try results can produce a different grade</p>
<div class="sg-proposal-scroll"><table class="sg-proposal-matrix">
<thead><tr><th>One line · player moves</th><th>Mistakes</th><th>Today</th><th>Proposed</th></tr></thead>
<tbody><tr><th>4 moves</th><td>1</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-stop">Again</td></tr>
<tr><th>9 moves · fast</th><td>1</td><td class="sg-grade-good">Good</td><td class="sg-grade-hard">Hard</td></tr>
<tr><th>9 moves</th><td>2</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-stop">Again</td></tr>
<tr><th>10 moves</th><td>2</td><td class="sg-grade-hard">Hard</td><td class="sg-grade-hard">Hard</td></tr></tbody></table></div>
<figcaption><strong>Figure P7.</strong> Worked comparisons using today’s decision procedure and the proposed rule. “Fast” means below 1.5 seconds.</figcaption>
</figure>

[Figure P7](#new-rule-comparison) shows the trade-off: the proposed rule is stricter for four- and nine-move examples. Its percentage and cap are starting values, chosen as a proposal rather than estimated from player data.

</section>

<section class="card" id="proposal-validation">

<!-- slide -->
<p class="slide-eyebrow">GRADING A REVIEW · PROPOSAL</p>
<p class="slide-title">The proposed thresholds need verification before they can guide scheduling</p>
<div class="slide-main"><figure class="sg-proposal-visual">
<div class="sg-proposal-label">PROPOSAL · EVALUATION PLAN</div>
<p class="sg-proposal-heading">Trace the same review through both rules, then check future reviews</p>
<div class="sg-proposal-timeline"><span>Record first attempts and times</span><span>Calculate both grades</span><span>Compare results by line length</span><span>Check the next review</span></div>

</figure></div>
<p class="slide-scope">Proposed rule · examples and thresholds await team review and validation</p>
<!-- /slide -->

## The proposed thresholds need verification before they can guide scheduling

<p class="bs-lead">The allowance and timing boundary are design choices. Compare their outcomes with the current rule before selecting either for implementation.</p>

<figure class="sg-proposal-visual" id="new-rule-validation">
<div class="sg-proposal-label">PROPOSAL · EVALUATION PLAN</div>
<p class="sg-proposal-heading">Trace the same review through both rules, then check future reviews</p>
<div class="sg-proposal-timeline"><span>Record first attempts and times</span><span>Calculate both grades</span><span>Compare results by line length</span><span>Check the next review</span></div>
<figcaption><strong>Figure P8.</strong> A proposed validation sequence. No results are claimed.</figcaption>
</figure>

For [Figure P8](#new-rule-validation), use the same test vectors in app and simulator, including shared prefixes, retries, no timed moves, exact thresholds and every line-length boundary. Compare predicted pass chances with later outcomes by line length. Collect human timing evidence before calibrating the speed boundary. Decide how the new grading rule affects training data and FSRS weights before it is adopted.

</section>
