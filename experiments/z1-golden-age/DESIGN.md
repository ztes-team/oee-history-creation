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

All members of M_j must be present and competent at every tick of the work; a work whose
configuration breaks before its last tick is recorded as abandoned and has no value. The creator
performs one work at a time. **Aspasia's policy** (the ontology of T): when idle, she starts the
work with the largest configuration that is present and competent, the transformation first, then
logos, legitimacy and transfer.

**Value and synergy.** The value of a work for a coalition S is v(S) = Σ_j w_j · [S ⊇ M_j] over the
goals; with exclusive competences this is a sum of unanimity games, so the dividend of a work's
configuration equals its goal's weight. Two weightings: equal (1/4 each), and a control in which the
transformation weighs 1/2 and each other work 1/6. The weights do not change the dynamics; both are
computed from the same records.

**Founding, window and halt.**

- *Founding*: the first completed transformation (Definition 7 under evolutive consensus).
- *Window*: from the founding to the end of the last transformation before the four competences are
  no longer co-present again; a *second window* begins with a later founding.
- *Halt*: the first tick after which no work of any kind is admitted again within the horizon.
- *Anticipation*: with A = yes, a holder of T who leaves after at least one transformation records an
  anticipation, a criterion in K that is not in force (Definition 8). A transformation after a
  window has closed (a second founding) requires a recorded anticipation; with A = no it cannot
  occur.
- *Class of the halt at the end of the first window*:
  - `end`: no anticipation recorded;
  - `migration`: an anticipation recorded and a second founding realized within the horizon;
  - `open`: an anticipation recorded and no second founding within the horizon — Not Yet at T.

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
| **Z1-H3** (window, S3) | Every window lies within the intersection of the presence intervals of competent holders of the four roles, and ends with the departure or loss of competence of one of them. | every run |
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

None.
