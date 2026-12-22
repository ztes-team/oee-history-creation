# Z1: the golden age as a process of Aspasia's quadrangle

*Registered design. The registration is the last commit that changes this file before the first run
of Z1; changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

Aspasia's quadrangle is an abstraction 𝒜; the process it generates is the golden age 𝒵. E1 studied
one condition (simultaneity) for one event. Z1 is the first executable model of the whole process:
a founding, a sequence of works, conditions that change over time, and a halt. It asks whether a
process defined only by the specification below shows the properties of the golden age of Athens —
singularity, synergy concentrated on the full configuration, a finite window, rarity of a second
window, and the class of the halt — and how succession, transmission and recorded anticipation
change them.

The specification, in the terms of the OEE calculus, is in the project document on Aspasia's
quadrangle and the golden age; the paper's concepts are those of manuscript version 7.4.

## Purpose of the process

Synergy maximized by the process, on two levels:

- **G\*_r**, the maximum within the regime: no continuation admits a further work with a positive
  dividend. Not Yet during the process, True at its halt; relative to G\*_r the process is a
  terminating solution (𝔗).
- **G\*\***, the eschatological end beyond the process (the progress of a society). It is not
  established at the halt; Proposition 1 then classifies the halt as a migration or an end.

A work counts towards the synergy of the process only if the Harsanyi dividend of the configuration
that performed it is positive; the cumulative synergy Σ is the sum of these dividends over the
works in the record, computed by a KPI abstraction from K.

## Model

**Time.** T = 100 ticks; a tick stands for a year. The synchronous rule of E1 holds: a step in tick
t rests only on steps of earlier ticks.

**Roles and holders.** Four roles with exclusive competences: creator T (Aspasia; record and
governance), political authority P (legitimacy), philosophical authority F (logos), instrument I
(execution). Each role is held by a sequence of persons:

- the first holder starts at a tick drawn uniformly from {0, …, 30} and is active for ℓ ticks, ℓ
  drawn uniformly from {20, …, 40};
- when a holder leaves, a successor arrives with probability π, after a gap drawn uniformly from
  {0, …, 10}, and is again active for ℓ ticks drawn the same way;
- a successor of a competent holder inherits the competence with probability κ; a role that has lost
  its competence does not regain it.

Arrivals, departures and the loss of a competence are admitted boundary events, with a recorded seed.

**Works.** A work is a creative governing event performed by a configuration M_j that the
competences of its goal require (exclusive competences: the owners of the goal's competences). Every
work derives its proposal from the record (G_history) and none makes the higher goal False
(G_meaning).

| Work | Goal | Configuration M_j | Ticks |
|---|---|---|---|
| transformation | the new chapter is executed (founding and every major work) | {T, P, F, I} | 7: proposal, two of verification, consents, consensus, governing event, execution |
| logos | the rule is verified for all orders | {T, F} | 5: proposal, two of verification, consent, consensus |
| legitimacy | the political authority accepts the rule | {T, P} | 3: proposal, consent, consensus |
| transfer | the instrument's criterion is turned (Aspasia takes Alcibiades) | {T, I} | 4: proposal, consent, governing event, execution |

Every tick of a work is one recorded step of the quadrangle, admitted only if all members of
M_j are present and competent in that tick (evolutive consensus over the same prefix, Proposition 2).
If they are not, the work is recorded as abandoned in that tick and has no value; a work still open
at the end of the horizon is cut and has no value. The creator performs one work at a time and one
step per tick: a new work can start in the tick after the previous work completed or was abandoned.
**Aspasia's policy** (the ontology of 𝒜): when idle and present, she starts the first work, in the
order transformation, logos, legitimacy, transfer, whose configuration is present and competent in
that tick and whose start the founding rule below allows.

**Value and synergy.** The value of a work for a coalition S is v(S) = Σ_j w_j · [S ⊇ M_j] over the
goals; with exclusive competences this is a sum of unanimity games, so the dividend of a work's
configuration equals its goal's weight. Two weightings: equal (1/4 each), and a control in which the
transformation weighs 1/2 and each other work 1/6. The weights do not change the dynamics; both are
computed from the same records. A KPI abstraction `synergy` records, after every completed
work, the dividend of its configuration, computed from v by Möbius inversion over the subsets of M_j.

**Founding, window and halt.**

- *Co-presence*: a tick in which every role has a competent holder present; a *co-presence
  interval* is a maximal run of such ticks.
- *Window*: the span, within one co-presence interval, from the start of its first completed
  transformation to the end of its last. The *founding* of a window is its first completed
  transformation (Definition 7 under evolutive consensus). The first window is the earliest; any
  later window is a *second window*.
- *Founding rule*: a transformation may start in a co-presence interval later than the one that holds
  the first window only if an anticipation is recorded.
- *Anticipation*: with A = yes, every completed transformation records in its last step an
  anticipation, a criterion in K that is not in force (Definition 8); with A = no it records none.
- *Halt*: the tick of the last step of the last work in the horizon; relative to G\*_r the process
  terminates there.
- *Cause of the end of the first window*: the roles without a competent holder present in the tick
  after the co-presence interval of the first window ends, or `horizon` if it ends at T.
- *Class of the halt at the end of the first window*:
  - `end`: no anticipation recorded;
  - `migration`: an anticipation recorded and a second window realized within the horizon;
  - `open`: an anticipation recorded and no second window within the horizon — Not Yet at T.

**Random draws**, in this order for each role T, P, F, I: the first start and length; then, for each
succession, one draw against π and, if it succeeds, the gap, the length and one draw against κ. The
seed of run i in a condition is derived from the condition and i.

## Conditions

| Parameter | Values |
|---|---|
| π, succession | 0, 0.5, 1 |
| κ, transmission of competence | 0.5, 1 |
| A, recorded anticipation | no, yes |

12 dynamic conditions; each is reported under both weightings.

## Two instruments

**The oracle** (`oracle.py`, independent of the ZTES code) simulates the rules above from a seed and
gives every work (type, start, end, completed or abandoned), the founding, the windows, the halt, the
cause of the end of the first window (the first role whose competent holder is no longer present
when the next transformation would be needed), the class of the halt and Σ under both weightings.
It runs 20,000 seeds per condition; its frequencies are the quantities reported.

**ZTES** executes 100 seeds per condition, 1,200 runs, with judgment replay and full derivation
replay. In every run the works, the founding, the windows, the halt and its class read from the
record must equal those of the oracle; any disagreement is an error, not a result.

## Hypotheses

| | Prediction | Test |
|---|---|---|
| **Z1-H1** (simultaneity, S1) | No transformation is completed without all four competent holders present at each of its ticks. | every run |
| **Z1-H2** (synergy, S2) | With exclusive competences, the dividend of every completed work equals the weight of its goal, and Aspasia's Shapley share of Σ is the largest of the four. | every run |
| **Z1-H3** (window, S3) | Every window lies within one co-presence interval of competent holders of the four roles, and that interval ends, or the horizon is reached, less than 7 ticks after the window ends. | every run |
| **Z1-H4** (class of the halt, S4) | With A = no, no halt is a migration and no second window occurs. | every run with A = no |
| **Z1-H5** (rarity, S5) | With A = yes, the probability of a second window given a first is below 0.10 for π ≤ 0.5, and does not decrease with π or with κ. | oracle frequencies |

Z1-H1 to Z1-H4 follow from the rules and are registered so that the runs confirm them. Z1-H5 is not
derived and can fail.

**Exploratory, no prediction.** The probability of a founding; the length of the first window; the
share of Σ carried by transformations under each weighting; the cause of the end of the first
window; the class of the halt by condition; Shapley shares of the four roles.

## What Z1 does not show

- Anything about history: the outcomes follow from the rules of the model. Z1 asks whether these rules
  produce a process with the properties the paper reads in the golden age.
- Relations, permission structures, love as a measure, differing criteria, teaching by the community
  and rhythm: competences are exclusive and permissions conjunctive here; these aspects enter later
  versions.
- The instance of the performance (Pirot, AI), which applies the model after it has been checked.

## What is reported

`results/summary.json` (the oracle's frequencies for every condition; every ZTES run with its seed,
works, windows, halt, class and digest), representative records, a figure of the timelines of
representative runs, and `check_z1.py`, an offline check without ZTES or third-party packages.

## Amendments

1. **22 December 2026, after the first run: exact arithmetic in the oracle.** The offline check
   failed on Python 3.10 and passed on 3.13, because `sum()` over floating-point numbers adds with
   compensation from Python 3.12 on, so the last digits of the oracle's means differed between
   versions. The oracle now adds weights as exact fractions (twelfths) and averages with
   `math.fsum`, which rounds correctly in every version. The rules, the seeds and the ZTES runs are
   unchanged; the largest change in `results/summary.json` is 1.6 × 10⁻¹⁴, below the precision
   reported anywhere. The check passes on Python 3.10 and 3.13.
