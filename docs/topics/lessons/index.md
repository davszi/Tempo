+++
toc = []
title = "What went wrong"
slug = "lessons"
description = "Four lessons for everyone who runs experiments or edits records, the failures behind them in the first three experiments and the topic records, the experiments refactor that fixed most of them, and a checklist."
brand_sub = "lessons · experiments and records · 2026-11-13 to 2026-11-26"
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css", "lessons/lessons.css"]
+++

# What went wrong

<section class="card" id="four-lessons">

<!-- slide -->
<p class="slide-eyebrow">Four lessons</p>
<p class="slide-title">Four lessons: end each experiment, reuse before writing, keep one home per fact, and check what agents report</p>
<div class="slide-main"><div class="ls is-lg">
<div class="ls-lessons" role="img" aria-label="Four lessons, each beside the failure it answers. One: an experiment must end; package development was carried as code.diff of 866 and 2,160 lines and weights were copied into the app by hand. Two: find reusable components before writing; the py-fsrs fit was written 3 times, with 4 scorers and 2 bootstraps. Three: change the code and its record together, one home per fact; 6 contradictions lasted 9 to 10 days and 0.6084 was typed 26 times. Four: agents are not perfect, a person double-checks; a review's counts, two merges, a check script and a brief were wrong until someone checked.">
<p class="ls-lh"></p><p class="ls-lh">What went wrong</p><p class="ls-lh"></p><p class="ls-lh">The lesson</p>
<p class="ls-ln">1</p>
<p class="ls-lf"><span><b>866</b> and <b>2,160</b>-line code.diffs; weights copied into the app by hand</span></p><p class="ls-la" aria-hidden="true">&#8594;</p>
<p class="ls-lr"><b>An experiment must end.</b><span>Code goes to tempo_ml with tests, results to the records, weights to the app by a recorded step.</span></p>
<p class="ls-ln">2</p>
<p class="ls-lf"><span>py-fsrs fit written <b>3</b> times; <b>4</b> scorers; <b>2</b> bootstraps</span></p><p class="ls-la" aria-hidden="true">&#8594;</p>
<p class="ls-lr"><b>Find reusable parts before writing.</b><span>Search tempo_ml and the capability map; the second user moves code into the package.</span></p>
<p class="ls-ln">3</p>
<p class="ls-lf"><span><b>6</b> records contradicted the code for 9 to 10 days; 0.6084 typed <b>26</b> times</span></p><p class="ls-la" aria-hidden="true">&#8594;</p>
<p class="ls-lr"><b>Change code and record together.</b><span>One home per fact; everything else links to it.</span></p>
<p class="ls-ln">4</p>
<p class="ls-lf"><span>A review's counts, two merges, a check script and a brief were wrong</span></p><p class="ls-la" aria-hidden="true">&#8594;</p>
<p class="ls-lr is-person"><b>Agents are not perfect; a person checks.</b><span>Read what is verified, inferred and unchecked; recompute a number; look at the captures.</span></p>
</div>
</div></div>
<p class="slide-scope">Evidence from the three experiments and the records up to 2026-11-26 · each lesson has its chapter below · lesson 4 is for the people who accept the work</p>
<!-- /slide -->

## What should everyone take from this page?

<p class="bs-lead">Four lessons: an experiment must end by moving what it produced to its permanent home; reusable code is found before new code is written; code and its record change together and each fact has one home; and a person double-checks what agents report.</p>

The owner wants every contributor, person or agent, to understand these four. They come from the three experiments and the records up to 2026-11-26. Each answers failures that the chapters below show with their evidence, and each names the kit rule behind it where one exists ([record, section 11](lessons-record.html#11-four-lessons)).

| Lesson | What went wrong | Kit rule |
|---|---|---|
| **1. An experiment must end.** What it produced moves to its permanent home: reusable code into `tempo_ml` with tests, results into the records the pages cite, shipped weights into the app by a recorded step, decisions into the project's records. The experiment folder keeps the evidence. | Package development was carried in experiment folders as a `code.diff` of 866 and 2,160 lines ([chapter 4](#uncommitted)). The per-move weights were copied by hand into `backend/fitted_global.csv` in `fd3fe89`, which landed without a worklog entry, and three records went on describing older weights ([chapter 6](#drift)). | [From open work to subject knowledge](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#from-open-work-to-subject-knowledge): "A closed record supports current knowledge through a link; it does not become a second current knowledge home." |
| **2. Find reusable components before writing.** Search `tempo_ml` and the capability map first; the second user of some code moves it into the package. | The py-fsrs fit was written 3 times; 4 scorers; 2 paired bootstraps with different statistics under one name ([chapter 3](#same-code)). | [Name the need first](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#name-the-need-first); [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives): "When a second user appears, move the code before adding the second import." |
| **3. Change the code and its record together; one home per fact.** Everything else links to that home. | 6 records contradicted the code for 9 to 10 days ([chapter 6](#drift)); 0.6084 was typed by hand 26 times in 8 files ([chapter 5](#many-places)). | [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology): "Keep code, owning documentation, tests and worklog in the same logical deliverable commit." |
| **4. Agents are not perfect; a person double-checks.** | A review's counts, two merges, a check script and a brief were each wrong until someone checked them against the source (below). | [Reporting completion](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/handoffs.md#reporting-completion): "State whether a claim comes from an executed check, source inspection or an inference." [Receiving a handoff](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/handoffs.md#receiving-a-handoff): "Before relying on a consequential claim, check its supporting evidence". |

**Lesson 4 is for the people who accept the work.** Agents did most of the work on this site, and these mistakes were all caught, each by a check against the source:

- **A review's counts.** The step-back review, run by a fresh agent, miscounted several things that a recount from the files corrected: the client split is typed in 5 scripts, not 4; 0.6084 has 8 hand-edited homes, not four to six ([record, section 10](lessons-record.html#10-corrections-to-the-step-back-review-and-the-coordinators-notes)).
- **Two merges.** Pages written in parallel broke each other's links when they were merged: a renamed section of the review dataset record broke a link at the "Grading a review" merge, and a renamed section of the session grading record and a moved note broke links at the "What comes next" merge. Both were fixed at the merge and recorded in the worklog.
- **A check script.** The coordinator's browser check reported about 681 px of sideways overflow on later chapters, which was the script's own fault: capturing a face left styles on the page. The fix is described in the header of `docs/site/checks/browser_checks.cjs`.
- **A brief.** The coordinator's brief to one page author said all recorded grades used the earlier grading rule. The page author found that the nine datasets of 2026-11-16 used the decided rule and corrected the record ([review dataset record, section 3](review-dataset-record.html#3-the-session-grading-function)).

**For people:** do not accept "done". Read which parts of a report are verified, inferred or unchecked; recompute a few of its numbers from the source; look at the captures; read the diff. **For agents:** label every claim as verified (a check was run or the source was read), inferred or unchecked.

</section>

<section class="card" id="at-a-glance">

<!-- slide -->
<p class="slide-eyebrow">At a glance</p>
<p class="slide-title">Each of five failures happened more than once, so each cleanup had to be done again</p>
<div class="slide-main"><div class="ls is-xl">
<div class="ls-matrix" role="img" aria-label="Five kinds of failure against four places: the 2026-11-13, 2026-11-14 and 2026-11-16 experiments and the topic records. Same code written again in all three experiments; uncommitted code in all three; 0.6084 typed 26 times in 8 files and 161 line-number citations; 6 contradictions in 8 records for 9 to 10 days; bookkeeping missing or wrong in all three experiments.">
<p class="ls-mh"></p><p class="ls-mh">2026-11-13 run</p><p class="ls-mh">2026-11-14 run</p><p class="ls-mh">2026-11-16 run</p><p class="ls-mh">Topic records</p>
<p class="ls-mr">Same code written again</p>
<p class="ls-c is-hit" data-col="2026-11-13">two scorers, a table writer</p><p class="ls-c is-hit" data-col="2026-11-14">py-fsrs fit, scorer, bootstrap, tables</p><p class="ls-c is-hit" data-col="2026-11-16">py-fsrs fit, scorer, bootstrap, tables</p><p class="ls-c" data-col="Topic records">does not apply</p>
<p class="ls-mr">Uncommitted code, scattered settings</p>
<p class="ls-c is-hit" data-col="2026-11-13"><span><b>866</b>-line code.diff</span></p><p class="ls-c is-hit" data-col="2026-11-14">run uncommitted; pin never named</p><p class="ls-c is-hit" data-col="2026-11-16"><span><b>2,160</b>-line code.diff; settings in four places</span></p><p class="ls-c" data-col="Topic records">does not apply</p>
<p class="ls-mr">One number in many places</p>
<p class="ls-c" data-col="2026-11-13">not counted</p><p class="ls-c is-hit" data-col="2026-11-14"><span><b>0.6084</b> typed 26 times in 8 files</span></p><p class="ls-c" data-col="2026-11-16">not counted</p><p class="ls-c is-hit" data-col="Topic records"><span><b>161</b> line-number citations</span></p>
<p class="ls-mr">Records drifted from the code</p>
<p class="ls-c" data-col="2026-11-13">does not apply</p><p class="ls-c" data-col="2026-11-14">does not apply</p><p class="ls-c" data-col="2026-11-16">does not apply</p><p class="ls-c is-hit" data-col="Topic records"><span><b>6</b> contradictions in 8 records, 9 to 10 days</span></p>
<p class="ls-mr">Bookkeeping missing or wrong</p>
<p class="ls-c is-hit" data-col="2026-11-13">no totals; stale Reproduce</p><p class="ls-c is-hit" data-col="2026-11-14">no totals; reversed legend</p><p class="ls-c is-hit" data-col="2026-11-16">totals stop at attempt 4 of 7</p><p class="ls-c" data-col="Topic records">does not apply</p>
</div>
</div></div>
<p class="slide-scope">Three experiments and the topic records at eb06693 · counts from the files and Git history · the owner's cleanup time was never recorded</p>
<!-- /slide -->

## What went wrong, and what did it cost?

<p class="bs-lead">Five kinds of failure each happened more than once: code was written again, runs started from uncommitted code, one number was typed into many files, records kept saying what the code no longer did, and bookkeeping was missing or wrong.</p>

This page is for everyone who runs an experiment or edits a record or a page in Tempo, people and agents alike. It shows each failure as it was found in the repository, why it made the owner clean up after it, and the rule that prevents it. The roles are the **experiment author**, who runs an experiment and writes its record; the **page author**, who writes a topic page and its record; the **coordinator**, who assigns and merges page work; and the **owner**, who decides. No failure here is about a person: each one is a step that the work had no check for.

The evidence comes from three experiments under `ml/experiments/` and from the topic records. The experiments are the multiplicative-memory study of 2026-11-13, the FSRS-memory study of 2026-11-14 and the move-recall study of 2026-11-16. The pages [Fitting on multiplicative memory](study-multiplicative-memory.html), [Fitting on FSRS memory](study-fsrs-memory.html) and [Line-level or per-move recall](study-move-recall.html) explain what each one found; this page looks only at how the work was done.

<figure class="ls-fig" id="fig-matrix">
<div class="ls">
<div class="ls-matrix" role="img" aria-label="Figure 1: five failures against four places, as on the slide above.">
<p class="ls-mh"></p><p class="ls-mh">2026-11-13 run</p><p class="ls-mh">2026-11-14 run</p><p class="ls-mh">2026-11-16 run</p><p class="ls-mh">Topic records</p>
<p class="ls-mr">Same code written again <small><a href="#same-code">chapter 3</a></small></p>
<p class="ls-c is-hit" data-col="2026-11-13">two scorers, a table writer</p><p class="ls-c is-hit" data-col="2026-11-14">py-fsrs fit, scorer, bootstrap, tables</p><p class="ls-c is-hit" data-col="2026-11-16">py-fsrs fit, scorer, bootstrap, tables</p><p class="ls-c" data-col="Topic records">does not apply</p>
<p class="ls-mr">Uncommitted code, scattered settings <small><a href="#uncommitted">chapter 4</a></small></p>
<p class="ls-c is-hit" data-col="2026-11-13"><span><b>866</b>-line code.diff</span></p><p class="ls-c is-hit" data-col="2026-11-14">run uncommitted; pin never named</p><p class="ls-c is-hit" data-col="2026-11-16"><span><b>2,160</b>-line code.diff; settings in four places</span></p><p class="ls-c" data-col="Topic records">does not apply</p>
<p class="ls-mr">One number in many places <small><a href="#many-places">chapter 5</a></small></p>
<p class="ls-c" data-col="2026-11-13">not counted</p><p class="ls-c is-hit" data-col="2026-11-14"><span><b>0.6084</b> typed 26 times in 8 files</span></p><p class="ls-c" data-col="2026-11-16">not counted</p><p class="ls-c is-hit" data-col="Topic records"><span><b>161</b> line-number citations</span></p>
<p class="ls-mr">Records drifted from the code <small><a href="#drift">chapter 6</a></small></p>
<p class="ls-c" data-col="2026-11-13">does not apply</p><p class="ls-c" data-col="2026-11-14">does not apply</p><p class="ls-c" data-col="2026-11-16">does not apply</p><p class="ls-c is-hit" data-col="Topic records"><span><b>6</b> contradictions in 8 records, 9 to 10 days</span></p>
<p class="ls-mr">Bookkeeping missing or wrong <small><a href="#bookkeeping">chapter 7</a></small></p>
<p class="ls-c is-hit" data-col="2026-11-13">no totals; stale Reproduce</p><p class="ls-c is-hit" data-col="2026-11-14">no totals; reversed legend</p><p class="ls-c is-hit" data-col="2026-11-16">totals stop at attempt 4 of 7</p><p class="ls-c" data-col="Topic records">does not apply</p>
</div>
</div>
<figcaption>Figure 1. Each red cell is a failure found in that place; "not counted" means nobody counted it there, not that it did not happen. Sources: <a href="lessons-record.html#2-at-a-glance">lessons record, section 2</a>.</figcaption>
</figure>

**What it cost.** Every red cell in [Figure 1](#fig-matrix) is work that someone else had to find and redo later: a tool rebuilt for the next experiment, a record corrected after an audit, a number updated in each of its copies. The cost is real but its size is **not measured**: none of the three experiments recorded the person's minutes, and the owner's cleanup time was never written down. What can be counted is the amount of rework, and the chapters below count it.

**What did not cost much.** Compute was small: seconds to minutes on a laptop and an Apple M4, and 47 min 12 s on one A100 for the largest run. The cost was in people's attention, not in machines.

**What happened next.** The counts on this page were taken at commit `eb06693`, before the refactor of the experiments. [Chapter 8](#the-fix) shows that refactor, approved by the owner and done on 2026-11-26, which removed most of these failures at their source. Where a fact has changed since, its chapter says so. [Chapter 9](#checklist) turns each failure into a check for the next experiment and the next record edit.

</section>

<section class="card" id="same-code">

<!-- slide -->
<p class="slide-eyebrow">The same code written again</p>
<p class="slide-title">The py-fsrs fit was copied into two experiments, and the copies now differ in 72 lines</p>
<div class="slide-main"><div class="ls is-lg">
<div class="ls-strips" role="img" aria-label="The steps of three fitting scripts side by side. The 2026-11-14 copy, 110 lines, and the 2026-11-16 copy, 90 lines, repeat the load, horizon, split and write steps of the package trainer and differ in clock, hidden truth, line lengths and output. The package trainer train.py, lines 215 to 311, already does every step except the py-fsrs fit.">
<div class="ls-file"><p class="ls-fh"><b>train_pyfsrs.py</b><span>2026-11-14 · 110 lines</span></p>
<p class="ls-step is-rep"><b>load</b><span>cards and hidden truth</span></p>
<p class="ls-step is-rep"><b>horizon</b><span>read from manifest.json</span></p>
<p class="ls-step is-rep"><b>split</b><span>split_clients, seed 7</span></p>
<p class="ls-step"><b>fit</b><span>py-fsrs Optimizer</span></p>
<p class="ls-step is-diff"><b>clock</b><span>floor(day), two clocks</span></p>
<p class="ls-step is-diff"><b>truth</b><span>p_clean</span></p>
<p class="ls-step is-rep"><b>write</b><span>metrics and weights</span></p></div>
<div class="ls-file"><p class="ls-fh"><b>train_pyfsrs.py</b><span>2026-11-16 · 90 lines</span></p>
<p class="ls-step is-diff"><b>load</b><span>adds line lengths</span></p>
<p class="ls-step is-rep"><b>horizon</b><span>read from manifest.json</span></p>
<p class="ls-step is-rep"><b>split</b><span>split_clients, seed 7</span></p>
<p class="ls-step"><b>fit</b><span>py-fsrs Optimizer</span></p>
<p class="ls-step is-diff"><b>clock</b><span>exact day, app clock</span></p>
<p class="ls-step is-diff"><b>truth</b><span>p_pass</span></p>
<p class="ls-step is-diff"><b>write</b><span>adds the split</span></p></div>
<div class="ls-file is-pkg"><p class="ls-fh"><b>fsrs/train.py</b><span>package · 215–311</span></p>
<p class="ls-step is-own"><b>load</b><span>cards, truth, line lengths</span></p>
<p class="ls-step is-own"><b>horizon</b><span>read from manifest.json</span></p>
<p class="ls-step is-own"><b>split</b><span>split_clients, --seed</span></p>
<p class="ls-step"><b>fit</b><span>shared trainer</span></p>
<p class="ls-step is-own"><b>clock</b><span>--clock app or exact</span></p>
<p class="ls-step is-own"><b>truth</b><span>p_pass</span></p>
<p class="ls-step is-own"><b>write</b><span>metrics, weights, split</span></p></div>
</div>
<p class="ls-key"><span><i class="is-al"></i>repeated or changed in a copy</span><span><i class="is-ac"></i>already in the package</span><span>A third copy, fit_global.py, 85 lines, was removed earlier</span></p>
<dl class="slide-facts"><div><dt>Scorers</dt><dd>4, one or two per run</dd></div><div><dt>Paired bootstraps</dt><dd>2 statistics, one name</dd></div><div><dt>Table writers</dt><dd>3</dd></div></dl>
</div></div>
<p class="slide-scope">Experiment scripts at eb06693 · line counts with wc -l · differences from diff of the two copies · no test covers any copy</p>
<!-- /slide -->

## Why does writing the same code again cost cleanup?

<p class="bs-lead">Each experiment copied the tools of the previous one instead of moving them into the package, so every copy had to be found, compared and fixed on its own, and the copies drifted apart.</p>

**The py-fsrs fit.** Two experiments fit FSRS weights with py-fsrs's `Optimizer` as a comparison arm. Each wrote its own script: `train_pyfsrs.py` of 2026-11-14, 110 lines, and `train_pyfsrs.py` of 2026-11-16, 90 lines. A third copy, `ml/ml_1000bots/fit_global.py`, 85 lines, existed until `ea3d01d` removed it on 2026-11-14. The two kept copies differ in 72 lines, and the differences change results, not only wording ([Figure 2](#fig-strips)): the 2026-11-14 copy stamps each review at the start of its calendar day and also scores on a calendar clock; the 2026-11-16 copy uses the exact day and the app clock; one compares with the hidden `p_clean`, the other with `p_pass`.

The package trainer `ml/tempo_ml/fsrs/train.py` already did everything both copies repeat, in lines 215–311: load the cards, read the horizon, split the clients, score the test part, write the metrics. Only the fitting call differs.

<figure class="ls-fig" id="fig-strips">
<div class="ls">
<div class="ls-strips" role="img" aria-label="Figure 2: the steps of the two py-fsrs copies and the package trainer, as on the slide above.">
<div class="ls-file"><p class="ls-fh"><b>train_pyfsrs.py</b><span>2026-11-14 · 110 lines</span></p>
<p class="ls-step is-rep"><b>load</b><span>cards and hidden truth</span></p>
<p class="ls-step is-rep"><b>horizon</b><span>read from manifest.json, line 78</span></p>
<p class="ls-step is-rep"><b>split</b><span>split_clients, seed 7, lines 71–80</span></p>
<p class="ls-step"><b>fit</b><span>py-fsrs Optimizer</span></p>
<p class="ls-step is-diff"><b>clock</b><span>floor(day), line 43; calendar_cards, lines 47–54</span></p>
<p class="ls-step is-diff"><b>truth</b><span>p_clean, line 87</span></p>
<p class="ls-step is-rep"><b>write</b><span>metrics and weights</span></p></div>
<div class="ls-file"><p class="ls-fh"><b>train_pyfsrs.py</b><span>2026-11-16 · 90 lines</span></p>
<p class="ls-step is-diff"><b>load</b><span>adds line lengths, line 59</span></p>
<p class="ls-step is-rep"><b>horizon</b><span>read from manifest.json, line 60</span></p>
<p class="ls-step is-rep"><b>split</b><span>split_clients, seed 7, lines 54–62</span></p>
<p class="ls-step"><b>fit</b><span>py-fsrs Optimizer</span></p>
<p class="ls-step is-diff"><b>clock</b><span>exact day, app clock, line 36</span></p>
<p class="ls-step is-diff"><b>truth</b><span>p_pass, line 68</span></p>
<p class="ls-step is-diff"><b>write</b><span>adds the split, line 76</span></p></div>
<div class="ls-file is-pkg"><p class="ls-fh"><b>fsrs/train.py</b><span>package · 215–311</span></p>
<p class="ls-step is-own"><b>load</b><span>cards, truth, line lengths, 215–216</span></p>
<p class="ls-step is-own"><b>horizon</b><span>read from manifest.json, 217–218</span></p>
<p class="ls-step is-own"><b>split</b><span>split_clients, 221–222</span></p>
<p class="ls-step"><b>fit</b><span>shared trainer, 233</span></p>
<p class="ls-step is-own"><b>clock</b><span>--clock app or exact</span></p>
<p class="ls-step is-own"><b>truth</b><span>p_pass</span></p>
<p class="ls-step is-own"><b>write</b><span>metrics, weights, split, 303–311</span></p></div>
</div>
</div>
<figcaption>Figure 2. The steps of the two py-fsrs copies beside the package trainer, with the lines that do each step. Red rows repeat or change a step the package already has; the accent marks the package. Source: <a href="lessons-record.html#31-the-py-fsrs-fit-three-copies">lessons record, section 3.1</a>.</figcaption>
</figure>

**The other tools.** The same happened to three more tools ([record, sections 3.2 to 3.4](lessons-record.html#32-scoring-saved-weights-four-scorers)):

- **4 scorers** of saved weights: `holdout_benchmark.py` (75 lines) and `compare_v1.py` (48) on 2026-11-13, `score_all.py` (92) on 2026-11-14 and `compare.py` (169) on 2026-11-16. The horizon is read from the dataset manifest in 6 copies, and 5 scripts split the clients and subset the cards by hand.
- **2 paired bootstraps** under one name that compute different statistics. On 2026-11-14 it is the review-weighted mean gain, 1,000 resamples, seed 0; on 2026-11-16 it is the mean of per-client differences over three seeds, 2,000 resamples, seed 20261116. The two intervals cannot be compared, and no test covers either.
- **3 table writers**: `benchmark_data.py` (147 lines), `tables.py` (40) and the end of `compare.py`. One of them printed a reversed legend ([chapter 7](#bookkeeping)).

**Why it cost cleanup.** A copy is invisible to the next person who fixes the original. When the clock convention changed, the copies kept their own conventions; when the package moved, the 2026-11-16 copy could no longer find it. Attempt 1 of that run failed with `ModuleNotFoundError: No module named 'tempo_ml'` because the copied script runs as a file, and attempt 2 failed because py-fsrs's optimizer extra was not installed on the cluster ([move-recall record, Attempts](study-move-recall-record.html#attempts)). Each tool now has to be compared copy by copy before it can be shared.

**The rule.** The kit's [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives) says: "When a second user appears, move the code before adding the second import. From a finished experiment, copy it into the tooling tree instead." The rule came with kit 5.0.0, which the project adopted on 2026-11-15. The 2026-11-16 experiment was the second user of the py-fsrs fit and landed on 2026-11-17, after the adoption. Since `d615ed6` (2026-11-26) the package has the fit, the scoring and the bootstrap itself, with tests ([chapter 8](#the-fix)); the two copies stay in their finished experiments. Before writing a script, search the package and the [capability map](docs.capability_map.md.html#seen-but-not-built), which lists these needs: three are built in the package, and each of the others has the owner's decision of 2026-11-26.

</section>

<section class="card" id="uncommitted">

<!-- slide -->
<p class="slide-eyebrow">Runs on uncommitted code</p>
<p class="slide-title">All three runs started from uncommitted package changes larger than their own scripts</p>
<div class="slide-main"><div class="slide-split is-wide-side"><div class="ls is-lg">
<div class="ls-bars" role="img" aria-label="Changed lines of the uncommitted package change against lines of the experiment's own scripts. 2026-11-13: 574 against 270. 2026-11-14: 264 against 242. 2026-11-16: 1,447 against 259.">
<p class="ls-bl">2026-11-13 <small>from 09f8a22</small></p><span class="ls-bt is-al" style="--v:574"><i></i><span>code.diff, 7 files</span></span><p class="ls-bv is-al">574</p>
<span class="ls-bt" style="--v:270"><i></i><span>own scripts</span></span><p class="ls-bv">270</p>
<p class="ls-gap"></p>
<p class="ls-bl">2026-11-14 <small>from 825e9d8</small></p><span class="ls-bt is-al" style="--v:264"><i></i><span>landed in ea3d01d, 11 files</span></span><p class="ls-bv is-al">264</p>
<span class="ls-bt" style="--v:242"><i></i><span>own scripts</span></span><p class="ls-bv">242</p>
<p class="ls-gap"></p>
<p class="ls-bl">2026-11-16 <small>from b854419</small></p><span class="ls-bt is-al is-long" style="--v:1447"><i></i><span>code.diff, 25 files</span></span><p class="ls-bv is-al">1,447</p>
<span class="ls-bt" style="--v:259"><i></i><span>own scripts</span></span><p class="ls-bv">259</p>
</div>
<p class="ls-key"><span><i class="is-al"></i>changed lines of the uncommitted package change</span><span><i></i>lines of the experiment's own scripts</span></p>
</div>
<ol class="slide-points">
<li class="is-alert"><b>It reached a finished experiment</b><p>The 2026-11-16 diff deleted the multiplicative model and edited the two configs the 2026-11-14 run used.</p></li>
<li class="is-alert"><b>Settings sat in four places</b><p>Two shared configs, flags in run.sbatch, a second seed list, and a split seed in compare.py.</p></li>
<li><b>The kit allows a diff</b><p>The cost was its size, its reach and the pins that were never named.</p></li>
</ol>
</div></div>
<p class="slide-scope">Changed lines = added plus removed lines in each diff; 2026-11-14 counted from its landing commit · own scripts = the experiment's Python files</p>
<!-- /slide -->

## Why did uncommitted code and scattered settings cost cleanup?

<p class="bs-lead">Every run started from package code that was not yet committed, each time larger than the experiment's own scripts, so finding out which code produced a result took a diff, a checkout and a re-run by hand.</p>

**What happened.** The 2026-11-13 run started from commit `09f8a22` plus an uncommitted change kept as `code.diff`: 866 lines, 7 files, 436 added and 138 removed lines, written against the old layout `ml/ml_300bots/`. The 2026-11-14 run started from `825e9d8` with uncommitted changes that later landed with the results in `ea3d01d`: 11 files, 258 added and 6 removed lines. The 2026-11-16 run started from `b854419` plus a `code.diff` of 2,160 lines in 25 files, with 907 added and 540 removed lines. [Figure 3](#fig-bars) puts each change beside the experiment's own scripts.

<figure class="ls-fig" id="fig-bars">
<div class="ls">
<div class="ls-bars" role="img" aria-label="Figure 3: changed lines of each uncommitted change against the experiment's own scripts, as on the slide above.">
<p class="ls-bl">2026-11-13 <small>from 09f8a22</small></p><span class="ls-bt is-al" style="--v:574"><i></i><span>436 added, 138 removed</span></span><p class="ls-bv is-al">574</p>
<span class="ls-bt" style="--v:270"><i></i><span>147 + 75 + 48</span></span><p class="ls-bv">270</p>
<p class="ls-gap"></p>
<p class="ls-bl">2026-11-14 <small>from 825e9d8</small></p><span class="ls-bt is-al" style="--v:264"><i></i><span>258 added, 6 removed</span></span><p class="ls-bv is-al">264</p>
<span class="ls-bt" style="--v:242"><i></i><span>110 + 92 + 40</span></span><p class="ls-bv">242</p>
<p class="ls-gap"></p>
<p class="ls-bl">2026-11-16 <small>from b854419</small></p><span class="ls-bt is-al is-long" style="--v:1447"><i></i><span>907 added, 540 removed</span></span><p class="ls-bv is-al">1,447</p>
<span class="ls-bt" style="--v:259"><i></i><span>169 + 90</span></span><p class="ls-bv">259</p>
</div>
</div>
<figcaption>Figure 3. Red: changed lines of the package change each run depended on before it was committed. Grey: lines of the experiment's own Python scripts. Source: <a href="lessons-record.html#41-size-of-the-uncommitted-change-against-the-experiments-own-scripts">lessons record, section 4.1</a>.</figcaption>
</figure>

**What the kit allows.** The kit does not forbid a diff. Its rule [Numbers and staleness](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#numbers-and-staleness) says uncommitted code "is kept in the experiment directory as a diff against the commit the run started from", and a source pin stands for the code only when "the experiment directory records the pin, the command and the identities of the inputs". The failures were elsewhere:

- **The diff reached a finished experiment.** The 2026-11-16 diff deleted the multiplicative memory model and its two configs and edited `ml/configs/fsrs-memory.json` and `fsrs-memory-holdout.json`. Those two configs are the inputs of the finished 2026-11-14 experiment. Its results still stand because its record pins its own commit, but the files its record names no longer say what they said.
- **A pin was never named.** The 2026-11-14 record gives its source as "this experiment's landing commit" and never writes the hash, `ea3d01d`. The 2026-11-13 record's "Reproduce" names no commit for training ([chapter 7](#bookkeeping)).
- **Settings sat in four places** for the 2026-11-16 run: the two shared configs outside the experiment folder; the training seeds 20261111, 20261121 and 20261131 and `--horizon-days 60` as flags in `run.sbatch`; the hold-out seeds 20261112, 20261122 and 20261132 in a second list in `run.sbatch`; and the split seed 7, hard-coded in `compare.py`. No experiment folder holds a copy of its config.

**Why it cost cleanup.** To check a result, someone had to rebuild the producing code by hand: check out a commit, apply a diff, find the settings in four files, and re-run. That was done three times, once per experiment ([chapter 7](#bookkeeping)). A 2,160-line diff is also too large to review as a change; it landed in one commit with the results.

**The rule.** Commit the producing code first, then write the commit hash in the record; keep every setting in one config file in the experiment folder; and never edit a config or module that a finished experiment names. Since 2026-11-26 the project goes one step further than the kit for new experiments: no `code.diff` at all ([ML guide, New experiments](docs.development.ml.md.html#new-experiments); [chapter 8](#the-fix)).

</section>

<section class="card" id="many-places">

<!-- slide -->
<p class="slide-eyebrow">One number in many places</p>
<p class="slide-title">One result, 0.6084, was typed by hand 26 times in eight files, and nothing checks the copies</p>
<div class="slide-main"><div class="ls is-lg">
<div class="ls-fan" role="img" aria-label="The test log-loss 0.6084 of arm A1c, from results/tables.md line 12, fans out to eight hand-edited files: figures.py 10 times, study-fsrs-memory.md 4, build_page.py of the study page 3, index.md.tmpl of the training page 3, fsrs-training.md 2, build_page.py of the training page 2, SUMMARY.md 1, neural-fsrs-weights.md 1. 26 in all.">
<div class="ls-src"><small>2026-11-14 run · A1c test log-loss</small><big>0.6084</big><small>results/tables.md, line 12</small></div>
<div class="ls-rows">
<p class="ls-fr"><code>study-fsrs-memory/<wbr>figures.py</code><small>page generator</small></p><span class="ls-ft" style="--v:10"><i></i></span><p class="ls-fv">10</p>
<p class="ls-fr"><code>study-fsrs-memory.md</code><small>study record</small></p><span class="ls-ft" style="--v:4"><i></i></span><p class="ls-fv">4</p>
<p class="ls-fr"><code>study-fsrs-memory/<wbr>build_page.py</code><small>page generator</small></p><span class="ls-ft" style="--v:3"><i></i></span><p class="ls-fv">3</p>
<p class="ls-fr"><code>fsrs-training/<wbr>index.md.tmpl</code><small>page template</small></p><span class="ls-ft" style="--v:3"><i></i></span><p class="ls-fv">3</p>
<p class="ls-fr"><code>fsrs-training.md</code><small>topic record</small></p><span class="ls-ft" style="--v:2"><i></i></span><p class="ls-fv">2</p>
<p class="ls-fr"><code>fsrs-training/<wbr>build_page.py</code><small>page generator</small></p><span class="ls-ft" style="--v:2"><i></i></span><p class="ls-fv">2</p>
<p class="ls-fr"><code>SUMMARY.md</code><small>experiment record</small></p><span class="ls-ft" style="--v:1"><i></i></span><p class="ls-fv">1</p>
<p class="ls-fr"><code>open/<wbr>neural-fsrs-weights.md</code><small>open-work note</small></p><span class="ls-ft" style="--v:1"><i></i></span><p class="ls-fv">1</p>
<p class="ls-fsum"><span>8 hand-edited files</span><b>26</b></p>
</div>
</div>
</div></div>
<p class="slide-scope">Tracked files at eb06693 · not counted: worklog entries, run output and generated pages · the same study records also cite files by line number 161 times</p>
<!-- /slide -->

## Why does one number in many places cost cleanup?

<p class="bs-lead">A result that is typed by hand into many files has to be found and changed in every one of them, and the citations that point at line numbers break whenever the cited file changes.</p>

**One result, 26 copies.** 0.6084 is the test log-loss of arm A1c in the 2026-11-14 experiment, line 12 of its [results table](ml.experiments.2026-11-14-fsrs-memory.results.tables.md.html). [Figure 4](#fig-fan) lists every tracked file in which the number is typed by hand: 26 times in 8 files, among them three page generators and a page template. The header of `study-fsrs-memory/figures.py` says so plainly: "Every value drawn is copied from study-fsrs-memory.md in this folder". Besides these, the worklog holds it 4 times in dated entries that are never edited, and two generated pages hold it 20 and 7 times.

<figure class="ls-fig" id="fig-fan">
<div class="ls">
<div class="ls-fan" role="img" aria-label="Figure 4: the eight hand-edited homes of 0.6084, as on the slide above.">
<div class="ls-src"><small>2026-11-14 run · A1c test log-loss</small><big>0.6084</big><small>results/tables.md, line 12</small></div>
<div class="ls-rows">
<p class="ls-fr"><code>study-fsrs-memory/<wbr>figures.py</code><small>page generator</small></p><span class="ls-ft" style="--v:10"><i></i></span><p class="ls-fv">10</p>
<p class="ls-fr"><code>study-fsrs-memory.md</code><small>study record</small></p><span class="ls-ft" style="--v:4"><i></i></span><p class="ls-fv">4</p>
<p class="ls-fr"><code>study-fsrs-memory/<wbr>build_page.py</code><small>page generator</small></p><span class="ls-ft" style="--v:3"><i></i></span><p class="ls-fv">3</p>
<p class="ls-fr"><code>fsrs-training/<wbr>index.md.tmpl</code><small>page template</small></p><span class="ls-ft" style="--v:3"><i></i></span><p class="ls-fv">3</p>
<p class="ls-fr"><code>fsrs-training.md</code><small>topic record</small></p><span class="ls-ft" style="--v:2"><i></i></span><p class="ls-fv">2</p>
<p class="ls-fr"><code>fsrs-training/<wbr>build_page.py</code><small>page generator</small></p><span class="ls-ft" style="--v:2"><i></i></span><p class="ls-fv">2</p>
<p class="ls-fr"><code>SUMMARY.md</code><small>experiment record</small></p><span class="ls-ft" style="--v:1"><i></i></span><p class="ls-fv">1</p>
<p class="ls-fr"><code>open/<wbr>neural-fsrs-weights.md</code><small>open-work note</small></p><span class="ls-ft" style="--v:1"><i></i></span><p class="ls-fv">1</p>
<p class="ls-fsum"><span>8 hand-edited files</span><b>26</b></p>
</div>
</div>
</div>
<figcaption>Figure 4. Every hand-edited file that holds 0.6084, with the number of times it does. Counted with <code>git grep</code>; the worklog, run output and generated pages are left out. Source: <a href="lessons-record.html#51-one-result-06084">lessons record, section 5.1</a>.</figcaption>
</figure>

**What the kit allows.** A page and its record are meant to overlap: [Rendered pages are for people](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rendered-pages-are-for-people-records-stay-markdown) calls this "expected, not duplication to remove", and a page "never adds a rule, number or limit its record lacks". The copies in Figure 4 go further. Two topic records and an open-work note restate the experiment's result, and three generators type it again instead of reading it. The kit's [Generated figures](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/site/authoring.md#generated-figures) asks for the opposite: "A figure generator reads tracked data, asserts the values its page states".

**Citations by line number.** The three study records cite other files by line number 161 times: 54 in the move-recall study record, 59 in the FSRS-memory study record and 48 in the multiplicative-memory study record. Some are already wrong. The multiplicative-memory study record cites the synthetic-players record at lines 194, 228, 243 and 266–268, in 5 places. Those lines held the cited text at `54446db`; on the same day the study record was written, `84f8ac6` rewrote the synthetic-players record, and now line 194 is blank and lines 228 and 243 say something else. No kit rule forbids such a citation, and nothing checks one. A section link survives the edit: the kit's [Format](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#format) rule asks to "preserve anchors referenced by other documents".

**Why it cost cleanup.** Any correction to a result, or any edit above a cited line, starts a search through every copy, and a missed copy is a wrong number on a page. Since 2026-11-26 the three study records are gone: their facts moved into the experiment records, which cite sections, table rows and result keys, and the five stale citations went with them ([chapter 8](#the-fix)). The generator copies of 0.6084 are unchanged and still open: at the refactor's merge, 7 hand-edited files hold it 25 times.

**The rule.** State a number in its record and let pages and generators read it from there; cite a section, never a line number.

</section>

<section class="card" id="drift">

<!-- slide -->
<p class="slide-eyebrow">Records that drifted from the code</p>
<p class="slide-title">Six code changes left records contradicting the code for 9 to 10 days, until an audit found them</p>
<div class="slide-main"><div class="ls is-lg">
<div class="ls-gantt" role="img" aria-label="Timeline, November 2026. Each row starts at the code commit and ends at the record fix on 26 November. Weights file 17 to 26, 9 days; review hints 17 to 26, 9 days; Litestream 17 to 26, 9 days; grading rule 16 to 26, 10 days; configs removed 17 to 26, 9 days; empty learning steps 16 to 26, 10 days; README below the root 17 to 26, 9 days.">
<p class="ls-gl">Weights file is the per-move fit <small>3 records</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Four review hints, not one <small>2 records</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Litestream, no persistent volume <small>project context</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Grading rule implemented <small>review dataset record</small></p><span class="ls-gt" style="--a:16.5;--b:26.5"><i></i><span>10 d</span></span>
<p class="ls-gl">Multiplicative configs removed <small>synthetic players record</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Empty learning steps <small>architecture record</small></p><span class="ls-gt" style="--a:16.5;--b:26.5"><i></i><span>10 d</span></span>
<p class="ls-gl">A README below the root <small>misplaced file</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gaxis"><span style="--a:15">15 Nov</span><span style="--a:17">17</span><span style="--a:19">19</span><span style="--a:21">21</span><span style="--a:23">23</span><span style="--a:26">26 Nov</span></p>
<p class="ls-key ls-gkey"><span><i class="is-dot"></i>code commit</span><span><i class="is-al"></i>record contradicts the code</span><span><i class="is-fix"></i>record fixed</span></p>
</div>
</div></div>
<p class="slide-scope">Code commits 2026-11-16 and 2026-11-17 · all fixed 2026-11-26 during the site refactor · eight records in all</p>
<!-- /slide -->

## Why did records drift from the code, and what did it cost?

<p class="bs-lead">Commits changed the code without changing the records that describe it, so for 9 to 10 days those records said the opposite of what the code did, until the record checks of the site refactor found them.</p>

**What happened.** [Figure 5](#fig-gantt) lists the six contradictions and one misplaced file that the page authors of the site refactor found on 2026-11-25 and 2026-11-26. In each, the code commit changed nothing in the records that described the changed behaviour:

<figure class="ls-fig" id="fig-gantt">
<div class="ls">
<div class="ls-gantt" role="img" aria-label="Figure 5: code commit to record fix for each of the seven rows, as on the slide above.">
<p class="ls-gl">Weights file is the per-move fit <small>fd3fe89 · 3 records</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Four review hints, not one <small>42a6810 · 2 records</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Litestream, no persistent volume <small>b76e12d · project context</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Grading rule implemented <small>52e9535 · review dataset</small></p><span class="ls-gt" style="--a:16.5;--b:26.5"><i></i><span>10 d</span></span>
<p class="ls-gl">Multiplicative configs removed <small>54446db · synthetic players</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gl">Empty learning steps <small>41f1cb0 · architecture</small></p><span class="ls-gt" style="--a:16.5;--b:26.5"><i></i><span>10 d</span></span>
<p class="ls-gl">A README below the root <small>b76e12d · misplaced file</small></p><span class="ls-gt" style="--a:17.5;--b:26.5"><i></i><span>9 d</span></span>
<p class="ls-gaxis"><span style="--a:15">15 Nov</span><span style="--a:17">17</span><span style="--a:19">19</span><span style="--a:21">21</span><span style="--a:23">23</span><span style="--a:26">26 Nov</span></p>
</div>
</div>
<figcaption>Figure 5. Each row runs from the code commit (dot) to the commit that fixed the records (accent mark), in days of November 2026. Source: <a href="lessons-record.html#6-records-that-drifted-from-the-code">lessons record, section 6</a>.</figcaption>
</figure>

- **The app's weights.** From `fd3fe89` on 2026-11-17 until 2026-12-12, `backend/fitted_global.csv` held the per-move A1c-pass fit of seed 20261111. The move-recall, session-grading and FSRS-training records still described it as line-level or older weights.
- **Review hints.** From `42a6810` on 2026-11-17 until 2026-12-09, Repeating showed the right move after each of the first four mistakes. One bullet of the App & Practice record was updated the same day in `7b4643f`; its other passages still described a hint after the first mistake, and the session-grading record, section 4.2, still described prompts after 2 and 4 wrong attempts.
- **Hosting.** Since `b76e12d` on 2026-11-17 the database is kept with Litestream; the project context still spoke of a persistent volume.
- **Grading.** The decided grading rule was implemented in `52e9535` on 2026-11-16; the review dataset record still called it "not yet implemented".
- **Configs.** `54446db` removed the multiplicative configs on 2026-11-17; section 9 of the synthetic-players record still named them.
- **Learning steps.** Since `41f1cb0` on 2026-11-16 the app passes empty learning and relearning steps to FSRS; the architecture record still said it "does not set custom learning steps", which was true when it was written on 2026-11-15.
- **A README below the root.** `deploy/README.md`, added in `b76e12d`, broke the kit's rule that only the repository root has a README ([README is the bounded exception](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#readme-is-the-bounded-exception)); it moved to `docs/development/deploy.md` on 2026-11-26.

**Why it cost cleanup.** For 9 to 10 days, anyone routed to these eight records learned the opposite of what the app did, and every page built from them repeated it. The contradictions were not found by the commits that caused them but by a later audit, which then had to read each record against the code, find the commit that changed the behaviour, and correct the text.

**The rule.** The kit's [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology) say: "Keep code, owning documentation, tests and worklog in the same logical deliverable commit." Before committing a code change, search the records for the changed name, file or constant, and update each one in the same commit.

</section>

<section class="card" id="bookkeeping">

<!-- slide -->
<p class="slide-eyebrow">Bookkeeping missing or wrong</p>
<p class="slide-title">The 2026-11-14 tables say a positive gain favours the second-named weights; it favours the first</p>
<div class="slide-main"><div class="ls is-xxl">
<div class="ls-legend" role="img" aria-label="From results/tables.md of the 2026-11-14 experiment: test log-loss of the FSRS-6 defaults 0.8307 and of A1 0.7135, lower is better. The legend says positive means the second-named weights are better; the row A1 vs default shows +0.1171, and A1, the first-named, is better.">
<div class="ls-tab">
<p class="ls-tr"><b>FSRS-6 defaults</b><span>0.8307</span><i style="--v:0.8307"></i></p>
<p class="ls-tr is-better"><b>A1: py-fsrs</b><span>0.7135</span><i style="--v:0.7135"></i></p>
<p class="ls-say">Printed: "positive = the <s>second-named</s> <ins>first-named</ins> weights are better"</p>
<p class="ls-tr is-gain"><b>A1 vs default</b><span>+0.1171</span><small>A1 is better</small></p>
</div>
<div class="ls-read">
<p class="is-al"><b>The legend is reversed.</b> Gain is the loss of the second-named weights minus the loss of the first-named, so a positive gain favours the first-named.</p>
<p class="is-ac"><b>The numbers are right.</b> Test log-loss, lower is better: A1 at 0.7135 beats the defaults at 0.8307.</p>
<p><b>It is printed 4 times</b> in tables.md, once for each client set and clock.</p>
</div>
</div>
</div></div>
<p class="slide-scope">ml/experiments/2026-11-14-fsrs-memory, tables.py and results/tables.md · test log-loss on 60 simulated test players · results unchanged</p>
<!-- /slide -->

## What bookkeeping was missing or wrong?

<p class="bs-lead">The records left out what the kit asks for or stated it wrongly: running totals, a sign legend, reproduction commands and dataset manifests, and each gap had to be found and explained later.</p>

**A reversed legend.** The 2026-11-14 table writer `tables.py`, line 27, prints "positive = the second-named weights are better". The code that computes the gain does the opposite: the row "A1 vs default" is computed as the loss of the defaults minus the loss of A1, so a positive gain means the **first-named** weights are better. In the [results table](ml.experiments.2026-11-14-fsrs-memory.results.tables.md.html), "A1 vs default +0.1171" sits below A1's test log-loss of 0.7135 and the defaults' 0.8307 on 60 simulated test players: A1 is better, as the gain says, and the legend says the reverse. The sentence is printed 4 times. The numbers are right; a reader who trusts the legend reads every comparison backwards.

**Running totals.** The kit's [Show the total](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/experiments/workflow.md#show-the-total) asks for one line per attempt with attempts, usable results, lines of supporting code and tests, and the person's minutes. The 2026-11-13 and 2026-11-14 experiments have none; both ran before the rule arrived with kit 5.0.0 on 2026-11-15. The 2026-11-16 experiment has totals after attempts 1 to 4 and none after 5 to 7, so they stop at attempt 4 of 7, and each says "the person's minutes not recorded".

**A Reproduce section that no longer runs.** The 2026-11-13 record's [Reproduce](study-multiplicative-memory-record.html#reproduce) trains "in the current layout" with `--target` and `ml/configs/multiplicative-memory.json`. Both were removed in `54446db`, and the section names no commit to check out instead.

**Manifests in three formats.** Each experiment wrote its dataset manifest by hand, each in its own format ([Figure 6](#fig-manifests)). The generator already writes every file's SHA-256 into `manifest.json`, and none of the three can be checked with one standard command.

<figure class="ls-fig" id="fig-manifests">

```text
2026-11-13 (46 lines)  clients.csv             33,699 bytes  sha256 b2d6c15bd40e92bd…
2026-11-14 (36 lines)  sha256 7cf532d4bcf8442f…  clients.csv
2026-11-16 (94 lines)  a7968783370c5425…  clients.csv
```

<figcaption>Figure 6. The line for <code>clients.csv</code> in each experiment's <code>dataset_MANIFEST.txt</code>, hashes shortened. Only the 2026-11-16 format is what <code>sha256sum -c</code> reads. Source: <a href="lessons-record.html#74-dataset-manifests-in-three-formats">lessons record, section 7.4</a>.</figcaption>
</figure>

**Reproduction by hand, three times.** Each experiment checked that its data and results reproduce from a pin: from `09f8a22` plus the diff, from a clean checkout of `825e9d8`, and in attempts 5 and 6 of the 2026-11-16 run. No script for these checks was kept.

**Corrected since.** On 2026-11-26 (`7605e78`) the finished records gained correction notes, with their results untouched: the 2026-11-14 record names its pin and explains the reversed legend, the 2026-11-13 record says how to reproduce its run, and the 2026-11-16 record says what is known of attempts 5 to 7. New manifests use the `sha256sum` format ([chapter 8](#the-fix)).

**Why it cost cleanup.** Each gap is invisible until someone needs the missing fact: the owner cannot see where time went without totals, a reader cannot trust a comparison with a reversed legend, and nobody can rerun a record whose commands no longer exist. Each was found by the step-back review of 2026-11-26, not when it was written.

**The rule.** Add the running-total line at each attempt, with the person's minutes or "not recorded"; check each table's legend against the sign the code computes; and write manifests in a format a standard tool checks.

</section>

<section class="card" id="the-fix">

<!-- slide -->
<p class="slide-eyebrow">The fix, done</p>
<p class="slide-title">Done on 2026-11-26: one record per study, each shared tool once in the package with tests, a committed pin for new runs</p>
<div class="slide-main"><div class="ls is-md">
<div class="ls-trees" role="img" aria-label="The file tree before and after the refactor. Before: study topic folders with their own records, experiment folders with their own fit and scoring copies and a code.diff, and an evaluate package with two modules. After: study folders keep only the page, the experiment record is the one study record with corrections, train.py has a py-fsrs trainer, evaluate has score.py and compare.py with tests, 91 tests in all, and a new experiment has its own config.json and no code.diff.">
<div class="ls-tree"><p class="ls-th">Before <span class="ls-tag is-plain">eb06693</span></p>
<p>docs/topics/study-*/</p>
<p class="is-in is-al">study-*.md <small>restates the experiment record</small></p>
<p>ml/experiments/&lt;date&gt;-&lt;name&gt;/</p>
<p class="is-in">SUMMARY.md, PLAN.md</p>
<p class="is-in is-al">*.py <small>own fit and scoring copies</small></p>
<p class="is-in is-al">code.diff</p>
<p>ml/tempo_ml/evaluate/</p>
<p class="is-in">days.py, metrics.py</p>
<p>ml/tests/ <small>73 tests</small></p>
</div>
<p class="ls-arrow" aria-hidden="true">&#8594;</p>
<div class="ls-tree is-done"><p class="ls-th">After <span class="ls-tag is-done">done · 860e1f2</span></p>
<p>docs/topics/study-*/index.md <small>page only</small></p>
<p>ml/experiments/&lt;date&gt;-&lt;name&gt;/</p>
<p class="is-in is-ac">&lt;date&gt;-&lt;name&gt;.md <small>the one study record, with corrections</small></p>
<p>ml/tempo_ml/fsrs/train.py</p>
<p class="is-in is-ac">--trainer pyfsrs</p>
<p>ml/tempo_ml/evaluate/</p>
<p class="is-in is-ac">score.py, compare.py</p>
<p class="is-ac">ml/tests/ <small>91 tests, with test_score.py and test_compare.py</small></p>
<p>next experiment <small>convention in the ML guide</small></p>
<p class="is-in is-ac">config.json, run.sh <small>committed pin, no code.diff</small></p>
</div>
</div>
</div></div>
<p class="slide-scope">Merged 2026-11-26 in 95dac7c and 860e1f2 · finished experiments keep their scripts, pins and results · open: the cluster copy and datasets outside Git</p>
<!-- /slide -->

## What did the experiments refactor change?

<p class="bs-lead">The owner approved the proposed scope on 2026-11-26 and it was done the same day: each study has one record, the py-fsrs fit, the scoring and the paired bootstrap exist once in the package with tests, and new experiments follow a written convention.</p>

<div class="ls"><p class="ls-key"><span class="ls-tag is-done">Done</span><span class="ls-tag is-done">Approved by the owner</span><span class="ls-tag is-done">Merged 2026-11-26</span></p></div>

The refactor came in two parts, written in parallel and merged into `site-refactor` ([record, section 8](lessons-record.html#8-proposed-scope-of-the-experiments-refactor); worklog, "Refactor the experiments: one record per study, shared code once"). Experiments stay under `ml/experiments/`, as the owner decided.

| Part | Commits | What changed | Answers |
|---|---|---|---|
| A, records | `11e06f3`, `7605e78`; merged in `95dac7c` | Each `SUMMARY.md` is renamed to `<folder>.md` and is the one record of its study; the facts only the study records held moved into it, cited by section, table row or result key; the three study records are deleted and each study page declares `page_only`. Correction notes, results untouched: the 2026-11-14 pin `ea3d01d` and its reversed legend; how to reproduce the 2026-11-13 run; what is known of attempts 5 to 7 of the 2026-11-16 run. | [chapter 5](#many-places), [chapter 7](#bookkeeping) |
| B, code | `d615ed6`; merged in `860e1f2` | `python -m tempo_ml.fsrs.train --trainer pyfsrs` fits with py-fsrs through the trainer's own load, split, score and write; `tempo_ml.evaluate.score` scores saved weights beside the defaults, a constant, the perfect predictor and the gap closed; `tempo_ml.evaluate.compare` is the one paired bootstrap, with its estimator named (mean of per-client log-loss differences b − a, negative favours b). py-fsrs's optimizer is now in the `train` extra. Tests: 73 before, 91 after. | [chapter 3](#same-code) |
| B, docs | `22ecadc`; merged in `860e1f2` | The new-experiment convention: record `<date>-<name>.md`, own `config.json`, a run script that calls only `tempo_ml`, a committed pin and no `code.diff`, running totals and reproduction commands; dataset manifests in `sha256sum` format, checked with `sha256sum -c`. The capability map lists the three built needs as capabilities. | [chapter 4](#uncommitted), [chapter 7](#bookkeeping) |

<figure class="ls-fig" id="fig-trees">

```text
BEFORE (eb06693)
docs/topics/study-*/{index.md, study-*.md}        the study record restates the experiment record
ml/experiments/<date>-<name>/{SUMMARY.md, PLAN.md, *.py (own fit and scoring copies),
    code.diff, run.sbatch, dataset_MANIFEST.txt, results/}
ml/tempo_ml/evaluate/{days.py, metrics.py}

AFTER (860e1f2)
docs/topics/study-*/index.md                       page only, names the experiment record
ml/experiments/<date>-<name>/<date>-<name>.md       the one study record, with corrections
ml/experiments/<date>-<name>/…                      finished: scripts, code.diff and pins unchanged
ml/tempo_ml/fsrs/train.py                           --trainer {shared,pyfsrs}
ml/tempo_ml/evaluate/{days.py, metrics.py, score.py, compare.py}
ml/tests/{conftest.py, test_score.py, test_compare.py, …}
ml/experiments/<next>/{<next>.md, PLAN.md, config.json, run.sh, dataset_MANIFEST.txt, results/}
                                                    the convention; no new experiment yet
```

<figcaption>Figure 7. The file tree before and after the refactor, abridged; the paths were checked in the merged tree. Source: <a href="lessons-record.html#81-what-was-built">lessons record, section 8.1</a>.</figcaption>
</figure>

**Is the new code the same as the old copies?** Three checks are recorded with the merge, and were not rerun for this page:

- On a tiny generated dataset, `--trainer pyfsrs` gave the same weights, split and test metrics as the 2026-11-16 script.
- `gap_closed` reproduces the 16 gap-closed values stored in the 2026-11-16 `scores.json`; the coordinator rechecked two of them.
- The bootstrap could not be checked against the recorded intervals, because no per-client losses were kept.

**What the refactor left alone.** Finished experiments keep their scripts, `code.diff` files, manifests and pins; only correction notes were added. Page generators that type numbers by hand ([chapter 5](#many-places)) and a shared results-table writer were not part of it. Two questions stay open, each routed in [`docs/open/OPEN.md`](docs.open.open.md.html): the 3.1 GB copy of the 2026-11-16 run on the cluster, and whether generated datasets stay outside Git.

</section>

<section class="card" id="checklist">

<!-- slide -->
<p class="slide-eyebrow">The checklist</p>
<p class="slide-title">Eight checks at three moments; five now have a tool or a written convention</p>
<div class="slide-main"><div class="ls is-md">
<div class="ls-life" role="img" aria-label="Three moments in order: before the run, at each attempt, and at each record or page edit, with the checks at each moment and the failure each prevents.">
<div class="ls-moment"><p class="ls-mo"><i data-face-only="order of the three moments">1</i>Before the run</p>
<p class="ls-chk"><b>Search the package and the capability map first</b><small>the copied py-fsrs fit, 4 scorers</small><em>--trainer pyfsrs, evaluate.score, evaluate.compare</em></p>
<p class="ls-chk"><b>Commit the code, then write its hash in the record</b><small>a 2,160-line diff, an unnamed pin</small><em>ML guide: source pin, no code.diff</em></p>
<p class="ls-chk"><b>One config.json in the folder; never edit a finished run's inputs</b><small>settings in four places</small><em>ML guide: config.json, manifest check</em></p></div>
<div class="ls-moment"><p class="ls-mo"><i data-face-only="order of the three moments">2</i>At each attempt</p>
<p class="ls-chk"><b>Add the running-total line</b><small>totals that stop at attempt 4 of 7</small><em>ML guide: running totals</em></p>
<p class="ls-chk"><b>Check each legend against the sign the code computes</b><small>a reversed legend</small><em>evaluate.compare names its sign</em></p></div>
<div class="ls-moment"><p class="ls-mo"><i data-face-only="order of the three moments">3</i>At each record or page edit</p>
<p class="ls-chk"><b>Change code and its records in one commit</b><small>6 contradictions for 9 to 10 days</small><em class="is-none">no tool: a habit</em></p>
<p class="ls-chk"><b>Cite a section, never a line number</b><small>161 line citations, 5 already wrong</small><em class="is-none">no tool: a habit</em></p>
<p class="ls-chk"><b>Let generators read numbers, never retype them</b><small>0.6084 typed 26 times</small><em class="is-none">no tool; still open</em></p></div>
</div>
</div></div>
<p class="slide-scope">Four checks are kit rules, four are project rules · tools and conventions since 2026-11-26, in the ML guide · none of the eight runs automatically</p>
<!-- /slide -->

## What should the next experiment and the next record edit check?

<p class="bs-lead">Eight checks, each at the moment its failure began: three before a run, two at each attempt and three at each edit of a record or page; five of them now have a tool or a written convention to follow.</p>

The checks follow the life of an experiment ([record, section 9](lessons-record.html#9-checklist)). Four of them restate kit rules; four are project rules drawn from the failures on this page, and the kit does not state them in these words. Since 2026-11-26 five of them have a tool in the package or a written convention in the [ML guide](docs.development.ml.md.html); none of the eight runs automatically.

**Before the run**

1. **Search the package and the [capability map](docs.capability_map.md.html#capabilities) before writing a script**, and when a second user of some code appears, move it into the package first. Prevents the copied py-fsrs fit and the 4 scorers ([chapter 3](#same-code)). Kit: [Where code lives](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#where-code-lives), [Name the need first](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/engineering/code.md#name-the-need-first). **Now:** `python -m tempo_ml.fsrs.train --trainer pyfsrs`, `python -m tempo_ml.evaluate.score` and `python -m tempo_ml.evaluate.compare`, listed in the [capability map](docs.capability_map.md.html#capabilities).
2. **Commit the producing code, then write the commit hash in the record.** Prevents the 2,160-line diff and the unnamed pin ([chapter 4](#uncommitted)). Kit: [Numbers and staleness](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#numbers-and-staleness). **Now:** [New experiments](docs.development.ml.md.html#new-experiments), "Source pin": no `code.diff`.
3. **Keep every setting in one `config.json` in the experiment folder, and never edit a config or module that a finished experiment names**; add a new one. Prevents settings in four places and changed inputs of a finished run ([chapter 4](#uncommitted)). Project rule. **Now:** [New experiments](docs.development.ml.md.html#new-experiments), "Settings"; check the data with `sha256sum -c` ([Dataset manifests](docs.development.ml.md.html#dataset-manifests)).

**At each attempt**

4. **Add the running-total line**, with the person's minutes or "not recorded". Prevents totals that are missing or stop at attempt 4 of 7 ([chapter 7](#bookkeeping)). Kit: [Show the total](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/experiments/workflow.md#show-the-total). **Now:** [New experiments](docs.development.ml.md.html#new-experiments), "Running totals".
5. **Check each table's legend against the sign the code computes.** Prevents a reversed legend ([chapter 7](#bookkeeping)). Project rule. **Now:** `tempo_ml.evaluate.compare` states its sign, b − a, negative favours b.

**At each record or page edit**

6. **Change code and the records that describe it in the same commit**, after searching the records for the changed name, file or constant. Prevents the 6 contradictions that lasted 9 to 10 days ([chapter 6](#drift)). Kit: [Rules for changes and chronology](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/documentation.md#rules-for-changes-and-chronology). No tool.
7. **Cite a section, never a line number.** Prevents the 161 line citations, 5 of them already wrong ([chapter 5](#many-places)). Project rule, in line with the kit's [Format](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/records.md#format). No tool.
8. **Let a page generator read a number from its record or run output instead of typing it again.** Prevents 0.6084 typed 26 times ([chapter 5](#many-places)). Project rule, in line with the kit's [Generated figures](https://github.com/davszi/documentation-kit/blob/v6.5.0/rules/site/authoring.md#generated-figures). No tool; the existing generators still type numbers.

The full evidence for every number on this page, with the command that counted it, is in the [lessons record](lessons-record.html). Its last section lists where the counts differ from the notes this page started from.

</section>
