# Topic Record: Synthetic Client Behavioral & Cognitive Model

## 1. Scope & Ownership

| Item | Canonical Owner |
|---|---|
| Technical specification & parameters | `docs/topics/synthetic-clients/record.md` |
| Human-facing documentation & explanation | `docs/topics/synthetic-clients/index.md` |
| Project context & product vocabulary | `docs/PROJECT_CONTEXT.md` |
| Review session dataset | `docs/topics/review-dataset/record.md` (Topic 2) |
| Session grading function (decided rule) | `docs/topics/session-grading/session-grading.md` |

This record specifies the behavioral, cognitive, and latency simulation engine for **Synthetic Clients** in TEMPO. Synthetic clients generate simulated practice histories (repetitions, move accuracy, and move hesitation times) across opening lines to train and calibrate the Review Planner and FSRS without cold-start dependencies on human user data.

Why they exist: training data is synthetic before any human data exists. That
use of synthetic clients is a settled project decision
([project context, section 7](../../PROJECT_CONTEXT.md#7-training-data-synthetic-clients)).
How a client is built, below, is the current specification and implementation;
it is not a settled product decision, and which human patterns it should
reproduce remains open there.

Status: the demo specification below is implemented by the offline package
`ml/tempo_ml/` with the additions and limits in section 6. It defines a
synthetic model; its realism for human players has not been validated.
Stage 2 human calibration is future work, not a completed measurement.

---

## 2. Settled Decisions (Demo Specification)

1. **Dual-Signal Telemetry:** Every move played produces two explicit signals:
   - **Move Accuracy:** Binary correctness relative to the line's repertoire move.
   - **Hesitation Time:** Total latency in milliseconds, comprising physical motor baseline and cognitive search latency.
2. **Effort Decoupled from Accuracy:** Cognitive effort ($\beta$) influences hesitation and cognitive strain, but does **not** directly boost accuracy. Move accuracy is governed purely by memory Retrievability ($R$).
3. **Practice Fluency Decay:** Repeated successful reviews of an opening line reduce cognitive hesitation toward physical baseline latency via a dedicated practice multiplier ($m_{\text{practice}}$).
4. **Soft Penalty on Blunder:** A mistake or blunder during Repeating Mode decrements accumulated familiarity by a 2-step penalty rather than hard-resetting all motor automaticity to zero. Implementation since 2026-11-16: the penalty applies after a review graded Again, not after every mistake (section 3.5).
5. **Context Penalties Deferred:** Position-specific multipliers ($m_{\text{depth}}$ and $m_{\text{sharpness}}$) are formally specified as future extensions and omitted from the initial demo.

---

## 3. Mathematical Formulation

### 3.1 Client Traits (Hyperparameters)

Each synthetic client instance is defined by a vector of cognitive traits:

$$\theta = \langle \text{baseline\_ms}, \mu, \sigma, \beta, \alpha, F, C \rangle$$

- $\text{baseline\_ms} \in [150, 500]$: Physical motor, visual processing, and interface latency floor (ms).
- $\mu \in \mathbb{R}$: Mean of the logarithm of raw cognitive hesitation measured in seconds (the median raw hesitation is $e^\mu$ seconds).
- $\sigma > 0$: Shape / dispersion parameter of the raw cognitive hesitation distribution.
- $\beta \ge 0$: Effort parameter dictating cognitive strain under memory uncertainty.
- $\alpha \in [0.1, 0.5]$: Practice automaticity rate (how rapidly repetitions eliminate cognitive delay).
- $F > 0, C > 0$: Forgetting curve scaling factor and decay power.

---

### 3.2 Memory Retrievability ($R$)

Following the DSR power-law formulation in modern FSRS:

$$R(t, S) = \left(1 + F \cdot \frac{t}{S}\right)^{-C}$$

- $t$: Elapsed time since the previous review of this line (in days).
- $S$: Current memory stability of the opening line (days until $R = 0.9$).
- $C$: Personal forgetting curve decay power.
- $F$: Calibration factor satisfying $F = 0.9^{-1/C} - 1$.

Arithmetic from `simulator/memory/state.py` (`retrievability`, lines 17–24),
not a measurement: at $t = S$ every client has $R = 0.9$, whatever its $C$.
The decay power shapes the tail after that point:

| $C$ (benchmark profile) | $F$ | $R$ at $t = 2S$ | $R$ at $t = 4S$ | $R$ at $t = 8S$ |
|---|---|---|---|---|
| 0.65 (Fast / Impulsive) | 0.176 | 0.822 | 0.707 | 0.565 |
| 0.50 (Balanced / Average) | 0.235 | 0.825 | 0.718 | 0.590 |
| 0.35 (Diligent / Deliberate) | 0.351 | 0.830 | 0.736 | 0.626 |

A larger $C$ therefore means faster forgetting once a line is overdue; before
$t = S$ the three curves almost coincide.

---

### 3.3 Move Accuracy Decision

When tested on a repertoire move in Repeating Mode:

$$P(\text{Move is Repertoire Move}) = R(t, S)$$
$$P(\text{Blunder / Wrong Move}) = 1 - R(t, S)$$

- If the sampled outcome is correct, the move is placed and the session advances.
- If a blunder occurs, TEMPO Repeating Mode rules apply: the wrong move is not played out on the board; it is immediately retracted for retry.

---

### 3.4 Hesitation Latency Model

Move latency represents the sum of physical baseline reaction and scaled cognitive strain:

$$\text{final\_time\_ms} = \text{baseline\_ms} + \text{total\_hesitation\_ms}$$

Where:

$$\text{raw\_hesitation} \sim \text{Lognormal}(\mu, \sigma) \quad \text{(seconds)}$$

$$\text{cognitive\_strain} = \exp\big(\beta \cdot (1 - R)\big)$$

$$m_{\text{practice}} = \frac{1}{1 + \alpha \cdot \text{reps}}$$

$$\text{total\_hesitation\_ms} = (\text{raw\_hesitation} \times 1000) \times \text{cognitive\_strain} \times m_{\text{practice}}$$

#### Boundary Dynamics:
- **At high retrievability ($R \to 1.0$):** $(1 - R) \to 0 \implies \text{cognitive\_strain} \to 1.0$.
- **At high repetition ($reps \gg 1$):** $m_{\text{practice}} \to 0 \implies \text{total\_hesitation\_ms} \to 0$. The move executes at pure motor baseline ($\text{baseline\_ms}$).
- **Under forgetting ($t \gg S, R \ll 1$):** $\text{cognitive\_strain}$ exponentially amplifies hesitation scaled by client effort $\beta$.

#### Distribution of one attempt's time

Arithmetic from the formula, not a measurement. Given $R$ and familiarity
$n$ (reps), the time minus the baseline is log-normal: $T - b = K H$ with
$K = 1000\,e^{\beta(1-R)}/(1+\alpha n)$. Its median is
$b + K e^{\mu}$, its mean $b + K e^{\mu + \sigma^2/2}$, and its quantile $q$
is $b + K e^{\mu + \sigma z_q}$ with $z_q$ the standard normal quantile.
For the balanced profile's mean traits (section 4):

| State | 10% quantile | Median | 90% quantile | Mean |
|---|---|---|---|---|
| New line, $R = 1$, $n = 0$ | 790 ms | 1,119 ms | 1,667 ms | 1,187 ms |
| Faded line, $R = 0.5$, $n = 0$ | 1,108 ms | 1,650 ms | 2,554 ms | 1,762 ms |
| Practised line, $R = 0.9$, $n = 4$ | 571 ms | 752 ms | 1,055 ms | 790 ms |

Nothing in these values is fitted to people; how human move times are
distributed in Repeating Mode has not been measured.

---

### 3.5 Practice Accumulation & Lapse Transitions

After a review session for an opening line:

$$\text{reps}_{k+1} = \begin{cases} \text{reps}_k + 1 & \text{if the review passed (Hard, Good or Easy)} \\ \max(0, \text{reps}_k - 2) & \text{if it was graded Again} \end{cases}$$

Since 2026-11-16 a lapse is a review graded Again under the
[session grading rule](../session-grading/session-grading.md); a review with
mistakes within the line's limit is a pass. Before, any first-attempt mistake
was a lapse.

---

## 4. Benchmark Archetypes (Stage 1 Demo Profiles)

| Parameter | Fast / Impulsive | Balanced / Average | Diligent / Deliberate |
|---|---|---|---|
| `baseline_ms` | 220 ms | 300 ms | 380 ms |
| $\mu$ | -0.6 | -0.2 | 0.3 |
| $\sigma$ | 0.45 | 0.40 | 0.35 |
| $\beta$ (Effort) | 0.4 | 1.0 | 2.2 |
| $\alpha$ (Practice rate) | 0.35 | 0.25 | 0.20 |
| $C$ (Decay) | 0.65 | 0.50 | 0.35 |

Implemented identically as `ARCHETYPES` in `simulator/clients.py`
(lines 83–87). Derived values, arithmetic from the formulas of sections 3.2
and 3.4, not measurements:

| Derived value | Fast / Impulsive | Balanced / Average | Diligent / Deliberate |
|---|---|---|---|
| Median raw hesitation $e^{\mu}$ | 0.549 s | 0.819 s | 1.350 s |
| Strain $e^{\beta(1-R)}$ at $R = 0.5$ | 1.221 | 1.649 | 3.004 |
| Practice multiplier at $n = 4$ | 0.417 | 0.500 | 0.556 |
| Mean first-attempt time, $R = 1$, $n = 0$ | 827 ms | 1,187 ms | 1,815 ms |
| Mean first-attempt time, $R = 0.9$, $n = 0$ | 852 ms | 1,280 ms | 2,168 ms |
| Mean first-attempt time, $R = 0.5$, $n = 0$ | 962 ms | 1,762 ms | 4,691 ms |

The [session grading rule](../session-grading/session-grading.md) calls a
review's timed moves fast below a mean of 1,500 ms and slow above 3,500 ms
(`simulator/grading.py`, lines 22–25). Against those bounds, the mean first
attempt of the Fast profile lies in the fast band at every listed $R$; the
Balanced profile's lies in the fast band at $R = 1$ and $R = 0.9$ and in the
normal band at $R = 0.5$; the Diligent profile's lies in the normal band at
$R = 1$ and $R = 0.9$ and in the slow band at $R = 0.5$. This compares expected single
times with bounds on a mean of several times; it is not a measured grade
distribution.

The generator does not use the archetypes exactly: `build_plans`
(`simulator/practice.py`, lines 100–132) samples each client's traits from
`TraitDistribution.diagonal` around its archetype with the standard
deviations of section 9, clamped to the trait bounds (`clamp_traits`,
`simulator/clients.py`, lines 92–101). Each configured population has 100
clients per archetype (20 in the hold-out configuration).

---

## 5. Deferred Context Extensions (Post-Demo Scope)

In advanced iterations, context multipliers will be reintroduced to account for board complexity:

$$\text{total\_hesitation\_ms} = (\text{raw\_hesitation} \times 1000) \times \text{cognitive\_strain} \times m_{\text{practice}} \times m_{\text{depth}} \times m_{\text{sharpness}}$$

1. **Depth Multiplier ($m_{\text{depth}}$):**
   $$m_{\text{depth}} = 1.0 + (0.02 \times \text{ply\_number})$$
2. **Sharpness Multiplier ($m_{\text{sharpness}}$):** Evaluated from tactical volatility (e.g. branching factor and engine evaluation delta across alternatives).

## 6. Implementation and open choices

Source inspection: `ml/tempo_ml/simulator/clients.py` implements traits,
archetypes, per-line memory and guided/unassisted sessions;
`recall.py` implements per-attempt latency and recall; `practice.py` owns
the data-collection policy. Sections 7–9 below own hidden stability,
collection policy and producer differences. The [FSRS training record](../fsrs-training/fsrs-training.md)
owns fitting, evaluation and historical results.

- Every repertoire move has an independent first-attempt recall draw with
  the same line-level R. A review passes with at most L(M) mistakes,
  each put right on its one retry, so its
  chance is `p_pass(R, M)` (`ml/tempo_ml/pass_chance.py`), where M is the
  number of the player's moves. Hidden stability and familiarity remain per
  line, not separate states for each move.
- Learning follows the arrows: every move is correct and latency uses
  R = 1. Guided sessions also increment familiarity and update hidden
  stability. The generator adds an unassisted test after the guided session
  duration plus three minutes. These are package policy additions to the
  formulas above, not evidence about human learning.
- `recall.py`, `play_move`, caps attempts at five by default. If the final
  draw fails, no successful final attempt is represented; the move/session
  nevertheless advances and hidden memory updates. The client docstring
  assumes the move is found on that last attempt, but the implementation
  does not force that outcome. Whether to force success, keep retrying or
  represent incomplete sessions remains an unresolved implementation choice;
  the cap is not part of the accepted demo specification.
  **Decision needed:** what does exhausting the retry cap mean? Options are
  to force the final attempt to succeed, continue until a correct draw, or
  represent an incomplete session. **Provisional recommendation:** represent
  incomplete sessions explicitly, preserving the bounded attempt count and
  observed failures rather than claiming an unobserved success. This needs
  an agreed completion field and rules for grading and memory updates;
  changing those behaviors, the telemetry schema and affected datasets waits
  for that decision. Existing experiment outputs retain their original
  retry semantics.
- The current CSV omits individual move events; `total_time_ms` includes
  all attempted moves, including retries. Accuracy counts only first attempts.
  The grade uses each move's first-attempt time (`grading.calculate_session_grade`).
  The [review dataset record](../review-dataset/record.md) owns those fields.
- Archetype values are benchmark settings, not fitted human cohorts.
  `TraitDistribution` supplies bounded multivariate-normal sampling as a
  calibration hook; no parameter-estimation or human-fit validation pipeline
  is implemented in `ml/tempo_ml/`.

### Specification versus implementation

Checked against the source at `54c6d0c` on 2026-11-25 by reading it; no
simulator run. "Same" means the code computes what sections 2–5 specify.

| Element | Specification (sections 2–5) | `ml/tempo_ml/simulator/` | Relation |
|---|---|---|---|
| Traits and bounds | Section 3.1: baseline 150–500 ms, $\alpha$ 0.1–0.5, $\sigma > 0$, $\beta \ge 0$, $C > 0$ | `clients.py` lines 33–34 and 57–69 (`ClientTraits`) | Same |
| Forgetting curve | Section 3.2 | `memory/state.py` lines 17–24 (`retrievability`) | Same |
| Move recall | Section 3.3: correct with probability $R$ | `recall.py`, `play_move`; one $R$ for every move of the line (`clients.py`, `SyntheticClient.review`) | Same; per-line $R$ is the package's reading |
| Retry after a wrong move | Section 3.3: retracted and retried | Since 2026-12-09 `recall.py` `play_move`: one retry, right with `RETRY_CHANCE` = 0.5; a wrong retry ends the review as Again, as does a mistake over the limit ([session grading record, section 4.1](../session-grading/session-grading.md#41-review-behaviour)). Until then: at most five attempts, each right with $R$ | Differs: one retry with a fixed chance instead of retries until right |
| Where a review starts | Not specified | `clients.py`, `SyntheticClient.review`: always at the line's first move. Since 2026-12-15 the app may start a line part-way, after shared moves the line before played cleanly; the simulator has no part-way lines (read on 2026-12-23 at `754ac3d`) | Differs from the app; open item of the [session grading record, section 6.9](../session-grading/session-grading.md#69-part-way-lines) |
| Move time | Section 3.4 | `recall.py`, `sample_move_time_ms` | Same; every attempt draws its own time with the same $R$ and reps |
| Context multipliers | Section 5, deferred | Not implemented | Deferred in both |
| Familiarity | Section 3.5: +1, or minus 2 with floor 0 | `memory/state.py` lines 14 and 27–31 (`next_reps`) | Same rule; the lapse is a review graded Again since 2026-11-16 |
| Stability and difficulty | Not specified | `memory/fsrs.py` (`FSRSMemory`), section 7 | Addition |
| Session grade | Not specified here; owned by the session grading record | `grading.py`, `calculate_session_grade` | Implements that record's rule |
| Learning sessions | Not specified | `clients.py`, `SyntheticClient.learn`: every move correct, times at $R = 1$ | Addition |
| Archetypes | Section 4 | `clients.py` lines 83–87 (`ARCHETYPES`) | Same values |
| Trait spread and population | Not specified | `clients.py` lines 104–135 (`TraitDistribution`); `practice.py` lines 45–50 and 100–132 | Addition |
| Collection policy | Not specified | `practice.py` (section 9) | Addition |

### Worked session: one review move by move

A constructed example for the page, computed with the package's functions
(`sample_move_time_ms` arithmetic, `calculate_session_grade`,
`FSRSMemory.update`, `next_reps`); not a simulator run. The draws are chosen,
not sampled: each first-attempt recall draw $u$ is correct when $u < R$, the
retry since 2026-12-09 when $u <$ `RETRY_CHANCE` = 0.5 (until then when
$u < R$; 0.31 is right under both, so the example holds under both), and
each time is the stated quantile $q$ of the balanced profile's time
distribution (section 3.4).

Setup: balanced profile mean traits, a line of 6 player moves, stability
$S = 4$ days, difficulty $D = 5$, familiarity 2, reviewed after 4 days, so
every move has $R = 0.9$. FSRS memory uses the FSRS-6 default weights with
$w_{20} = C = 0.5$, as in the worked example of section 7.

| Move | Draw $u$ | Result | Time quantile | Time |
|---|---|---|---|---|
| 1 | 0.42 | correct | 0.50 | 903 ms |
| 2 | 0.77 | correct | 0.35 | 817 ms |
| 3 | 0.95 | wrong, retracted | 0.80 | 1,145 ms |
| 3, retry | 0.31 | correct | 0.65 | 1,004 ms |
| 4 | 0.18 | correct | 0.60 | 968 ms |
| 5 | 0.63 | correct | 0.25 | 761 ms |
| 6 | 0.55 | correct | 0.50 | 903 ms |

Outcome: one first-attempt mistake, which is the mistake limit for 6 moves
($L(6) = 1$), so the grade is Hard whatever the pace. Had move 3 been right
at once, the mean of the timed moves 2–6 would be 919 ms, below the 1,500 ms
fast bound, and the grade would be Easy. The session row records
`total_time_ms` 6,500 (every attempt, the retry included) and `accuracy`
0.833 (5 of 6 first attempts). Hidden memory: $S$ 4 → 10.2 days, $D$ 5 →
6.67, familiarity 2 → 3. The collection policy then sets the next interval
to 1.2 times the previous one, times noise (section 9).

The separate `backend/synthetic_clients.py` is a demo telemetry generator,
not this package: it counts all plies, uses the backend scheduler and one
successful retry after a failed first attempt. Do not treat its output as
one of the package experiment datasets or as a validated human calibration.

## 7. Offline simulator and hidden memory

Code: `ml/tempo_ml/`; setup: [ML development](../../development/ml.md).
Since 2026-11-17 FSRS memory is the only hidden memory
([move recall record, section 3.1](../move-recall/move-recall.md#31-fsrs-memory-is-the-only-hidden-memory-model)):

| Implementation | Initial state and updates |
|---|---|
| `simulator/memory/fsrs.py`, `FSRSMemory`; state in `simulator/memory/state.py`, `LineMemory` | First grade initializes S and D. Later sessions below one elapsed day use short-term stability; later sessions use the recall update for Hard, Good and Easy and the forget update for Again. After Again, S is clamped to min(previous S, max(1 day, updated S)) |

The multiplicative model (`memory/multiplicative.py`, `MultiplicativeStability`;
first exposure S = 1 day, clean session S × (1 + 1.5·exp(2(1−R))), lapse
min(previous S, max(1 day, S × 0.3))) was removed in `54446db` on 2026-11-17 (decided 2026-11-16) and is
retrievable at commit `b854419`. It remains the hidden memory of the
historical 2026-11-13 experiment; the two subsections below describe it for
reading that experiment.

Recall follows section 3.2's power-law curve. State is per client and line:
stability, difficulty, familiarity, last session time, last-review lapse and
session count. Guided Learning updates hidden memory too, with its
latency-derived grade. A client built without sampled weights gets the
FSRS-6 defaults with w20 = its C (`FSRSMemory.default`).
`LineMemory.elapsed` rejects time going backwards.

FSRS hidden weights start at defaults with log-normal noise (sd 0.15) on
w0–w16; w17–w19 stay at defaults, w0–w3 are sorted, and w20 is assigned the
client's C before all weights are clipped to FSRS bounds. Weights have a
separate random stream, preserving client/side/repertoire draws when the
memory setting changes. For C outside the model's w20 range 0.1–0.8, the
exported hidden weight vector contains a clipped w20 while recall still
uses the trait's C. The current `FSRSMemory.start/update` functions do not
read w20: update receives the recall R computed by the client from trait C.
Clipping that exported coefficient therefore does not change the current
hidden simulation. The exported vector's forgetting curve and the fitter's
bounded decay may not represent that trait-C recall curve outside the range.
This source-derived representability limit was not measured in the historical
populations.

### How the two updates differ

Historical: the multiplicative model was removed on 2026-11-17 (decided 2026-11-16).

Until 2026-11-16, with the earlier grading rule, everything except the
stability update was shared: the recall curve and per-move draws
(clean-session chance R^M), latency, grading, retries and the collection
policy. With the same seed and catalog the clients, sides and
repertoires are identical (2026-11-14 experiment). The two update rules, read
from `memory/multiplicative.py` and `fsrs/model.py` (`recall_stability`,
`forget_stability`, `next_difficulty`):

| Question | Multiplicative | FSRS hidden memory |
|---|---|---|
| What sets the growth after a clean session? | R only: the factor 1 + 1.5·exp(2(1−R)) | Grade, difficulty D, current S and R: S·(1 + e^w8·(11 − D)·S^(−w9)·(e^(w10(1−R)) − 1)·hard·easy) |
| Does the grade (Hard, Good, Easy) matter? | No; any clean session counts the same | Yes; w15 scales Hard and w16 scales Easy, and the FSRS bounds keep w15 ≤ 1 ≤ w16, so Easy grows memory most and Hard least |
| Does a line keep a difficulty? | No | Yes; D moves with every grade (Again raises it), and growth shrinks as D rises toward its maximum of 10 |
| Does growth shrink for strong memories? | No; the factor does not depend on S | Yes, through S^(−w9) |
| What happens after a lapse? | S × 0.3 | Forget update; both use the same lapse clamp |
| Are the parameters per client? | Shared constants; clients differ in C | Each client's own sampled 21 weights |

Arithmetic from the multiplicative formula: the factor is 2.83 at R = 0.9 and
5.08 at R = 0.5. Observed pass rates of tested reviews on test clients:
58.2% with multiplicative memory (2026-11-13 experiment, 91 families) and
38.4% with FSRS memory (2026-11-14 experiment, 82 families). Which rule
difference causes the lower FSRS-memory pass rate was not measured, and the
catalog grouping also differed.

### Worked example: one review under both rules

Historical: the multiplicative model was removed on 2026-11-17 (decided 2026-11-16), and the
pass chance R^6 below is the earlier no-mistake rule.

Computed on 2026-11-16 with the package's own update functions
(`MultiplicativeStability.after_success/after_lapse` and
`FSRSMemory.start/update`), not a simulation run. Setup: a balanced client
(C = 0.5), a 6-move line with stability S = 4 days, reviewed after t days.
FSRS memory uses the FSRS-6 default weights with w20 = C; a real client's
own weights are sampled around these (±15% log-normal noise), so its
numbers differ somewhat. R is per-move recall; the line passes with
chance R^6.

| Review | R | Pass chance | Multiplicative: new S | FSRS memory: new S | FSRS: new D (from 5) |
|---|---|---|---|---|---|
| On time (t = 4), clean, Good, D = 5 | 0.900 | 53% | 11.3 d (×2.83) | 14.3 d (×3.57) | 4.99 |
| On time, clean, Hard, D = 5 | 0.900 | 53% | 11.3 d (×2.83) | 10.2 d (×2.54) | 6.67 |
| On time, clean, Easy, D = 5 | 0.900 | 53% | 11.3 d (×2.83) | 23.2 d (×5.81) | 3.31 |
| On time, clean, Good, hard line D = 9 | 0.900 | 53% | 11.3 d (×2.83) | 7.4 d (×1.86) | 8.99 (from 9) |
| Late (t = 8), clean, Good, D = 5 | 0.825 | 32% | 12.5 d (×3.13) | 22.5 d (×5.63) | 4.99 |
| On time, mistake (Again), D = 5 | 0.900 | 53% | 1.2 d (×0.30) | 1.0 d (one-day floor) | 8.34 |
| Strong line S = 40, on time, Good, D = 5 | 0.900 | 53% | 113.3 d (×2.83) | 109.9 d (×2.75) | 4.99 |

First exposure: multiplicative memory always starts at S = 1 day; FSRS
memory starts from the first grade, at S = 0.21 / 1.29 / 2.31 / 8.30 days
and D = 6.41 / 5.11 / 2.12 / 1.00 for Again / Hard / Good / Easy.

Reading the table: multiplicative memory gives every clean on-time review
the same ×2.83, whatever the grade, the line's history or its strength.
FSRS memory gives Easy more than twice the growth of Hard, grows a hard
line (D = 9) less than half as fast, rewards a late but clean review more
(×5.63 against ×3.13), and after a mistake also raises D, so the next clean
reviews grow less. For a strong line its factor falls slightly below the
multiplicative one, through S^(−w9).

The byte-identity check in the 2026-11-14 experiment found the multiplicative
generator unchanged when FSRS memory was added, on the same catalog. This
is historical evidence, not a fresh run. The published A2/B2 and A1/A1c/B1
studies used different catalog groupings (91 versus 82 families), so their
results do not isolate the hidden-memory change alone.

## 8. Simulator, app and accepted specification

The offline producer uses grade-based noisy intervals and, since
2026-11-16, the decided grading rule without a baseline. The app uses py-fsrs
scheduling, persisted move events with browser-measured times and, since
`52e9535`, the decided rule. Its runtime
selection/storage boundary belongs to [App & practice](../app-practice/app-practice.md).

The package grades guided sessions, updates hidden memory, then tests after
the guided duration plus three minutes. In the app, finishing Learning
initializes a due card without grading or initializing stability; the first
Repeating session does that (`backend/ml_controller.py`,
`initialize_progress`, `complete_review`). The package samples eligible
catalog lines with unique names within a repertoire; the app admits only
lines no other catalog line extends. The package caps attempts at five;
the app supports retries and explicitly stopped reviews. These implemented
differences do not amend the accepted product requirements. Their effect on
transfer to human app practice has not been measured. "Lines no other
catalog line extends" describes the catalog before 2026-12-08: since then the
stored `learnable` flag decides, 16 learnable lines have lines below them, and
since 2026-12-09 the package reads only learnable lines too.

Hidden FSRS memory is not an exact unmodified FSRS process: its stability
update has a lapse floor and the whole session's grade, while the chance
of passing a line is `p_pass(R, M)`. Whether it resembles human players
remains open; Stage 2 calibration is future work.

## 9. Practice policy, generation and demo producer

### Offline collection policy

`SyntheticClient` answers what happens when a specified player practises a
specified line at a simulation day. `ClientPlan` and `simulate_client`
choose the time and line. Memory uses `line_id`; `_pick_repertoire` rejects
duplicate display names per client so the seven-column export can key cards
by `(agent_name, opening_name)`.

`catalog.load_opening_lines` opens SQLite read-only, joins lines/families,
orders by `line_id`, and derives side-specific move counts as
`(plies + 1) // 2` and `plies // 2`. A line must have the player's family
side and the configured minimum move count. When `opening_lines` has the
`learnable` column, as the rebuilt catalog has since 2026-12-08, only rows
with `learnable = 1` are read, so the 719 heading rows the app never
schedules are skipped; a catalog without the column is read in full.
[Catalog & data](../catalog-data/catalog-data.md) owns tables,
catalog provenance and app learnability.

The two configuration files `ml/configs/fsrs-memory.json` and
`ml/configs/fsrs-memory-holdout.json` set the following values, which are
synthetic settings, not measured human traits. They repeat the
`GenerationConfig` defaults (`simulator/practice.py`, lines 29–50) except
the hold-out seed and size. Until 2026-11-17 two further files configured the
multiplicative memory; `54446db` removed them.

| Setting | Main / hold-out value |
|---|---|
| Seed; clients per each of three archetypes | 20261111 / 20261112; 100 / 20 |
| Horizon | 180 days |
| Requested repertoire; families initially sought | 15–40 lines; 2–6 families |
| Minimum repertoire moves from player's side | 2 |
| New lines per active day; fixed per-client review budget | 1–3; sampled 8–30 |
| Per-client active-day probability | Uniform 0.50–0.95 |
| Interval noise sigma; interval cap | 0.35; 365 days |
| Trait standard deviations: baseline, mu, sigma, beta, alpha, C | 25 ms, 0.15, 0.05, 0.2, 0.04, 0.05 |
| Memory | FSRS only; per-client weight noise 0.15 (`fsrs_weight_noise`, no config field) |

Families are permuted uniformly. The pool may extend beyond the sampled
family count to get enough lines; name deduplication or a small pool may
leave the repertoire below the requested size. Active days begin uniformly
between 0.3 and 0.7 days. Lines due before that day's end are sorted oldest
first and capped by the client's budget; new lines follow. Recorded session
duration advances the clock, with one-minute ordinary gaps and three
minutes after guided Learning before its immediate unassisted test.

Again resets the base interval to one day. Hard/Good/Easy multiply the
previous interval by 1.2/2.5/3.5, with minimum base intervals of one day for
Hard/Good and two for Easy. Log-normal noise then applies, followed by the
configured cap. This is a data-collection policy, not FSRS scheduling.
Code: `practice.py`, lines 25 and 135–140.

Arithmetic, without the noise: a line's first interval multiplies the
default previous interval of one day. Repeated Good reviews give 2.5, 6.25,
15.6, 39.1, 97.7 and 244.1 days, then the 365-day cap; repeated Easy reviews
give 3.5, 12.25, 42.9 and 150.1 days, then the cap; repeated Hard reviews
give 1.2, 1.44, 1.73, 2.07 and 2.49 days. The noise multiplies each interval
by a log-normal factor whose middle two thirds lie between 0.70 and 1.42
($e^{\pm 0.35}$), and the noisy interval is the one the next review
multiplies, so real sequences wander from these paths.

`build_plans` separates client, policy and weight random streams; `generate`
uses scheduling seeds derived from `[seed, 1]`. `build_population` is an
in-memory alternative with exact archetypes unless supplied distributions;
the CLI uses `build_plans` with bounded trait spread. The manifest records
config/model/retry cap, counts, ordered catalog-content identity, CSV hashes,
Python/NumPy/platform, source commit when available, and generation seconds.
Its catalog hash excludes mutable practice history. A commit alone cannot
capture uncommitted producing changes; reproduction needs the experiment's
pin, diff and input identities. [Review Dataset](../review-dataset/record.md#5-generated-files-and-producer-boundaries)
owns output fields and sidecar alignment.

### App-scheduler policy

Since 2026-12-10 a second practice policy, `simulator/app_load.py`, lets the
same players practise under the app's own scheduler, for measuring review
load rather than for training data. It loads `MLEngine` from
`backend/ml_engine.py` by file and drives it with the simulated grade: a
learned line gets no memory from Learning and is first due when the next
day begins (day 0 starts at the app's rollover hour, UTC); the line due
longest is reviewed next, picked anew after each review as
`MLEngine.select_line` picks it, and scheduled when the review ends, until
none is due or the player's budget is spent. A session starts at a time
drawn anew each day, as in `practice.py`, or at one time per player. An arm
with the shipped target, mistake limit and assumed retry chance runs
`MLEngine` unchanged; other arms override only `target_recall`. It writes one
row per player and day (reviews, Again grades, review time, overdue lines,
the pass chance the app predicted at each review, and readiness, the mean
true pass chance of the learned lines under the shipped rule), not a
review-session dataset.

For it, `SyntheticClient` has two settings with the old values as defaults:
`retry_chance` (the true r2, default `RETRY_CHANCE`) and `limit_rule`
(default `mistake_limit`), and `calculate_session_grade` takes an optional
`limit`. `limit_rule` sets the grade the app sees and when a review ends;
the hidden memory and familiarity always update with the grade the shipped
limit gives the same moves, so a kinder label alone does not make a player
remember better. With the defaults, regenerating the 2026-12-09 datasets gives files
identical to that experiment's manifest (checked on 2026-12-10). The
[review-load experiment](../../../ml/experiments/2026-12-10-review-load/2026-12-10-review-load.md)
is its first user.

### Backend demo producer

`backend/synthetic_clients.py` is separate from this package. `Profile`
uses the same three cognitive profiles, but `generate_dataset` uses Python
`Random(seed)` and a default py-fsrs `Scheduler(enable_fuzzing=False)`,
rather than the runtime weights or package collection policy.
`simulate_line` counts **all UCI plies**, starts on 2026-01-01 UTC with status
`new` and R = 1, then emits `review` or `relearning`. Each failed first
attempt gets exactly one successful retry, with retry latency sampled at
R = 1. Due dates come from `MLEngine`; attendance varies by 0.5–2 times the
due delay, with a one-second minimum. Familiarity follows +1 / minus 2.

Default demo lines are Sicilian Defence and Italian Game. An optional
read-only catalog input can select the first line per family; duplicate
names gain `[line ID]`. An atomic CSV write replaces the output only after
writing all rows. These rows have no package truth sidecars or manifest;
they are demo telemetry, not either package study or human calibration.
[ML development](../../development/ml.md) owns CLI usage.

## 10. Source coverage and verification limits

The bounded 2026-11-15 source pass at
`788e06039dd2869b23261dd80ea8fc49367ab33c` read every `ml/tempo_ml/` file,
all four generator configs, `ml/pyproject.toml`, four ML test files and the
backend demo producer. It filled scattered memory-model, policy, random-stream,
config and producer-boundary documentation. Schema and fitting remain in
their own records; no additional ML topic is needed for the inspected package.

| Source / symbols | Canonical section or owner |
|---|---|
| `simulator/clients.py`: `ClientTraits`, `TraitDistribution`, `Line`, `SyntheticClient`, `build_population` | Sections 3–4, 6–9 |
| `simulator/recall.py`: `MoveEvent`, `sample_move_time_ms`, `play_move` | Sections 3.3–3.4 and 6 retry discrepancy |
| `simulator/memory/state.py`: `LineMemory`, `retrievability`, `next_reps` (2026-11-16; before, in the removed `memory/multiplicative.py` with `StabilityModel` and `MultiplicativeStability`) | Sections 3.2, 3.5 and 7 |
| `simulator/memory/fsrs.py`: `FSRSMemory.default`, `sample`, `start`, `update` | Section 7; FSRS Training owns fitting formulas |
| `simulator/practice.py`: `GenerationConfig`, `_pick_repertoire`, `build_plans`, `_next_interval`, `simulate_client` | Section 9 |
| `simulator/generate.py`: `generate`, `load_config`, `main`, `_catalog_sha256` | Section 9; Review Dataset owns files; ML development owns commands |
| `catalog.py`: `OpeningLine`, `load_opening_lines` | Section 9 consumer contract; Catalog & data owns source tables |
| `backend/synthetic_clients.py`: `Profile`, `simulate_line`, `generate_dataset`, `read_lines`, `write_dataset`, `main` | Section 9 |
| Package/simulator/memory `__init__.py` files | Exports and package scope; app runtime planner is separate |
| `ml/configs/*.json`; `test_simulator.py`, `test_memory_models.py` | Sections 4, 7 and 9; inspected formula/trait/state/catalog/deterministic generation/hidden-model assertions |

On 2026-11-25 the page refactor rechecked every constant the page shows
against the source at `54c6d0c` (sections 3.2, 3.4, 4, 6, 7 and 9), and
corrected the configuration list of section 9, which still named the removed
multiplicative configs.

Verified implementation facts come from source inspection. Tests were read,
not executed. They bound attempt counts without proving the final attempt
successful, so the retry discrepancy remains. No generation, training,
benchmark, app session or human experiment was run. Historical numeric and
byte-identity results retain their original evidence scope.

## Page presentation and numeric sources

The page (`index.md`, 2026-11-26 refactor) has eight chapters in this order:
overview, recall from one forgetting curve, move time, one review move by
move, FSRS hidden memory, the historical multiplicative memory, benchmark
profiles and the collection policy. Public chapter ids `overview`,
`memory-dynamics`, `hidden-memory`, `hesitation-model`, `archetypes` and
`collection-policy` and the older anchors kept as empty spans remain; the
chapters `session-walkthrough` and `multiplicative-memory` are new.

Figures: `docs/topics/synthetic-clients/figures.py` draws all eight from the
simulator's code (it imports `ml/tempo_ml/simulator/`) and asserts every
value the page states. It writes, per figure, a chapter drawing
`docs/figures/synthetic-clients-<name>.svg`, a slide-face drawing
`-face.svg` (cropped, annotated or redrawn for the face's title) and a
narrow layout `-narrow.svg`, each with a `.light.svg` twin, and their
entries in `docs/figures/manifest.json`. Regenerate from the repository
root with the app environment:

    python docs/topics/synthetic-clients/figures.py
    python docs/topics/synthetic-clients/figures.py --check   # fails when a file on disk differs

`synthetic-clients.css` switches each figure to its narrow layout below
760 px so labels stay at 11 px or more. The figures show formula values and
configured settings, not simulation output or human measurements.

| Displayed numbers | Canonical source |
|---|---|
| $R = 0.9$ at $t = S$; tail values 0.565 / 0.590 / 0.626 at $8S$ for $C$ 0.65 / 0.50 / 0.35 | Section 3.2 |
| Time formula; balanced medians 752 / 1,119 / 1,650 ms and means 790 / 1,187 / 1,762 ms in the three states; baseline 300 ms; 1000 ms per s | Sections 3.4 and 4 |
| Grade bounds 1.5 s and 3.5 s; mistake limit 1 for 6 moves | Session grading record, section 3; `simulator/grading.py` lines 22–36 |
| Familiarity +1, minus 2 with floor 0 | Section 3.5 |
| Worked session: draws 0.42, 0.77, 0.95, 0.31, 0.18, 0.63, 0.55; times 903, 817, 1,145, 1,004, 968, 761, 903 ms; mean 919 ms if clean; total 6,500 ms; accuracy 0.833; $S$ 4 → 10.2 days, $D$ 5 → 6.67, familiarity 2 → 3; five-attempt cap (until 2026-12-09), one retry at chance 0.5 since | Section 6, worked session and implementation bullets |
| FSRS first-exposure $S$ 0.21 / 1.29 / 2.31 / 8.30 days and $D$ 6.41 / 5.11 / 2.12 / 1.00; review from $S$ = 4: 1.0 / 10.2 / 14.3 / 23.2 days, $D$ 8.34 / 6.67 / 4.99 / 3.31; weight noise 0.15; 21 weights; $w_{20}$ range 0.1–0.8; one-day floor | Section 7 and its worked example |
| Multiplicative ×2.83 at $R$ 0.9, ×5.08 at $R$ 0.5, ×3.13 late, lapse ×0.3; FSRS factors ×3.57, ×2.54, ×5.81, ×1.86, ×5.63, ×2.75 and 0.25 (the 1.0-day floor over 4 days); $R$ 0.825 at 8 days | Section 7, worked example (the 0.25 is arithmetic from its table) |
| Pass rates 58.2% (multiplicative) and 38.4% (FSRS memory); 91 and 82 families | Section 7, from `ml/experiments/2026-11-13-fsrs-synthetic-v2/2026-11-13-fsrs-synthetic-v2.md` and `ml/experiments/2026-11-14-fsrs-memory/2026-11-14-fsrs-memory.md` |
| Profile traits; derived medians 0.55 / 0.82 / 1.35 s; mean first-attempt times 827 / 962, 1,187 / 1,280 / 1,762, 1,815 / 2,168 / 4,691 ms; strain 3.0 at $R$ 0.5 for Diligent | Section 4 |
| Trait spread 25 ms, 0.15, 0.05, 0.2, 0.04, 0.05; baseline range 150–500 ms; 100 players per profile, 20 in hold-out | Sections 3.1, 4 and 9 |
| Collection settings: repertoire 15–40 lines, 2–6 families, at least 2 moves, attendance 0.50–0.95, budget 8–30, 1–3 new lines, 180 days, start 0.3–0.7, 3-minute and 1-minute gaps; seeds 20261111 / 20261112 | Section 9 |
| Interval factors 1.2 / 2.5 / 3.5, minimum 1 or 2 days, noise $\sigma$ 0.35, middle two thirds 0.70–1.42, cap 365 days; noise-free ladders | Section 9 |

These are formula constants, configured settings and arithmetic, not
measured human results; only the two pass rates are synthetic experiment
measurements. Figure and chapter numbers are presentation identifiers.
