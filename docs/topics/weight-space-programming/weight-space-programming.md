# Weight-space programming

Status: concept proposal for discussion, requested on 2026-11-16. This
record explains the idea; it does not propose a Tempo implementation or
experiment. Tempo has run no weight editing, network construction or
comparison for it. The [explanation page](index.md) presents this record
for readers.

## The concept

Weight-space programming treats a neural network's weights and biases as
something to inspect and edit directly. An LLM reasons about the intended
behavior and writes parameter values, rather than delegating that edit to
gradient-based training. The authors of
[Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/)
describe three activities: reading what a network does, fixing an existing
network, and constructing one from a specification.

In [Figure 1](#figure-1-direct-parameter-writing), writing parameters comes
before checking whether the resulting behavior actually meets the goal.

### Figure 1: direct parameter writing

![A goal and an architecture lead to reasoning about parameters and writing weights and biases; the written network is executed and checked on new cases, and a failed check sends the writer back to reasoning.](../../figures/weight-space-programming.svg)

Figure 1. Conceptual workflow, drawn for this record. Arrows mean
information flow, not a measured performance improvement. Evaluation may
reveal that the written parameters do not implement the intended behavior.
The dashed return path is optional: repeating it is a search over
candidates, which needs separate evaluation
([what the concept does not establish](#what-the-concept-does-not-establish)).

[`figures.py`](figures.py) in this folder draws this figure
(`docs/figures/weight-space-programming.svg`) and every inline figure on
the explanation page, including a stacked version of this workflow for
narrow columns, from the values stated in this record. Regenerate with
`python docs/topics/weight-space-programming/figures.py`; `--check` fails
when a written file differs.

The programmer needs the architecture, activations and input/output meanings:
the same list of numbers can mean different things in different networks.
The program is the network computation together with its parameters, not
the parameter file alone.

### Same parameters, different computation

Original illustrative arithmetic, checked with Python on 2026-11-25; this is
not a Tempo model or a research benchmark. Weight 1 and bias −2 inside a
ReLU neuron, `max(0, 1·x − 2)`, give 0, 0 and 3 at inputs 1, 2 and 5. The
same two numbers in a neuron without an activation, `1·x − 2`, give −1, 0
and 3. The parameter list is identical; the computation differs at every
input below 2.

## A tiny example

Suppose the desired behavior is: return zero up to an input of two, and return
the excess above two afterward. A single ReLU neuron can do this with weight
one and bias minus two. Those values can be written from the rule rather
than fitted from examples.

How the rule fixes the two values (design arithmetic, not a measurement):

- The output above the threshold rises one for one with the input, so the
  weight, which sets that slope, is 1.
- ReLU returns zero while `w·x + b ≤ 0`. With `w = 1`, the output stays zero
  up to `x = −b`; a threshold of 2 therefore needs `b = −2`.
- In general, for a positive weight, `max(0, w·x + b)` is zero up to
  `x = −b/w` and then rises with slope `w`. Bias 0 with weight 1 puts the
  hinge at 0; weight 2 with bias −4 keeps the hinge at 2 and doubles the
  slope, giving 2 at input 3. Only weight 1 with bias −2 matches the rule.

Original illustrative arithmetic, checked with Python; this is not a Tempo
model or a research benchmark:

```python
def neuron(x):
    return max(0, 1 * x - 2)

assert [neuron(x) for x in (1, 2, 5)] == [0, 0, 3]
```

At those inputs the pre-activation `1·x − 2` is −1, 0 and 3; ReLU turns the
−1 into 0. This deliberately simple construction illustrates direct
parameter writing. It does not show that an LLM can reliably understand or
repair a large model.

## How it differs from nearby ideas

| Approach | How the parameters are obtained |
|---|---|
| Ordinary fitting | An optimizer adjusts parameters using a loss on data |
| A trained parameter-generating network | A learned mapping produces parameters from inputs |
| Weight-space programming | A programmer reasons about and directly writes or edits parameters |

[HyperNetworks](https://arxiv.org/abs/1609.09106) exemplifies learned parameter
generation. Our [neural FSRS proposal](../../open/neural-fsrs-weights.md) borrows that
idea: train an estimator from history. It is not the same mechanism as asking
an LLM to reason out target weights without training that estimator.

### How Tempo obtains its FSRS weights

Tempo obtains FSRS weights by ordinary fitting, not by writing them. The
[FSRS training record](../fsrs-training/fsrs-training.md#fitting-and-state-replay)
states the mechanism; this summary adds nothing to it:

- The model is long-term FSRS-6 with 21 weights, with defaults and bounds
  matching py-fsrs 6.3.2 (`ml/tempo_ml/fsrs/model.py`).
- The default `line` arm minimizes the mean binary cross-entropy of the
  predicted recall against `grade > 1` on the fit clients' review rows.
- `fit` uses SciPy L-BFGS-B within the FSRS bounds, with exact gradients
  from the torch replay (`ml/tempo_ml/fsrs/train.py`, `fit`).
- Saving weights proves neither convergence nor a global optimum.
- The data are synthetic session histories; no fit has been validated on
  human players.

## What the concept does not establish

No gradient training during an edit does not mean no prior training: the LLM
was pretrained, and an edited target may already have been trained. Some
weight-space workflows also use execution feedback. Such feedback is not
automatically forbidden, but repeated candidate selection is still a search
process and needs separate evaluation.

The original report presents early demonstrations, not a general guarantee.
A subsequent [known-rule game study](https://arxiv.org/abs/2611.16981) reports
limits relative to ordinary programs and fragility of written weights in
its tested setting. These are the authors' reported findings, not results
reproduced in Tempo. A persuasive parameter edit still needs behavioral
checks and evidence of generalization beyond the examples used to devise it.

### Source check (2026-11-25)

Read on 2026-11-25 to confirm the statements above; nothing was reproduced.

- [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/)
  (Takehi, Teoh, Zhang and Khattab, published 2026-11-02). Its
  "Weight-Space Programming" section lists "LLMs can read neural network
  weights", "LLMs can fix neural network weights" and "LLMs can write neural
  network weights from scratch", and says "we share very early results".
  Its closing section calls the capabilities "exciting but still limited".
- [Compiling Known Rules into Compact Neural Agents: Weight-Space Programming on Unseen Games](https://arxiv.org/abs/2611.16981)
  (Lehmann, submitted 2026-11-12). The abstract reports "limited benefits
  over Python programs" and that "Written fixed-network weights are
  fragile, and standard PPO removes most of their success". Its setting is
  compiling known game mechanics into compact agents, evaluated on unseen
  levels within game families.

## Possible relevance to Tempo

One discussion direction is reasoning about parameters or constructing a
small network from an explicit scheduling rule. That is a possibility, not
evidence that it would outperform ordinary code or fitting.

Tempo's current FSRS weights are parameters of explicit memory equations,
not a neural-network checkpoint. Asking an LLM to suggest those numbers is
reasoning about model parameters; it would not by itself demonstrate the
neural weight-space capability described above. It also cannot establish
human memory behavior or resolve the
[possible move/line recall mismatch](../../open/recall-target-mismatch.md) by explanation
alone. The existing fitting and neural-estimation proposals remain separate.

Sources were checked on 2026-11-16 and again on 2026-11-25. This concept
record runs no model training, weight editing or performance comparison.
