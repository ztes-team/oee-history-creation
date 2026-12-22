# Z2: concentration of synergy and Aspasia's capacity

*Registered design. The registration is the last commit that changes this file before the first run
of Z2; changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

Z1 (`../z1-golden-age`) produced a finite window, the rarity of a second window and the class of the
halt, but not the second property the paper reads in the golden age of Athens: synergy concentrated
on the full configuration. Under equal weights transformations carried only 13–34% of the cumulative
synergy Σ. A transformation takes 7 ticks for the weight that a pair work earns in 3–5, and
Aspasia's policy, which starts any work whose configuration is present, starts pair works that are
still running when the four assemble.

Z2 asks whether two dimensions of Aspasia's capacity produce the concentration, or whether it
appears only when the transformation is assumed to be worth more than the pair works it brings
together:

- **Foresight h.** Aspasia knows who will be present and competent up to h ticks ahead, and does not
  start a pair work that would still be running when the four assemble.
- **Preparation.** Pair works prepare the transformation: each distinct kind of pair work completed
  since the last transformation shortens the next transformation by one tick.
- **Superadditive value** (the control). A third weighting, a measure only, in which the
  transformation weighs more than the three pair works together.

## Model

Everything is as in the design of Z1 (time, roles and holders, works and their configurations,
founding rule, window, halt, cause and class of the halt, random draws), with the changes below.

**Announced terms.** The term of every holder (start, length and competence) is announced h ticks
before its start, or at tick 0 if the start is earlier than h. Departures follow from terms. So at
tick t Aspasia knows, for every role, whether a competent holder is present in each tick up to
t + h. In ZTES the announcement is an admitted boundary event `term`; the presence events stay as in
Z1.

**Aspasia's policy with foresight h** (the ontology of 𝒜). When she is idle and present at tick t:

1. if the four are present and competent and the founding rule allows a transformation, she starts
   it;
2. otherwise, let t\* be the first tick in (t, t + h] in which, by the announced terms, the four are
   present and competent and the founding rule would allow a transformation. She starts the first
   pair work, in the order logos, legitimacy, transfer, whose configuration is present and competent
   and which would complete before t\* (t + L − 1 < t\*, L its length); if there is no t\*, the first
   whose configuration is present and competent;
3. otherwise she waits.

With h = 0 there is no t\*, and the policy is that of Z1. The longest pair work takes 5 ticks, so
foresight beyond 4 ticks changes nothing; h ∈ {0, 2, 4}. Foresight concerns the assembly only:
whether the four stay long enough for the transformation to complete is not foreseen, and a work
already running is never interrupted. No transformation is completed between t and t\*, because
Aspasia only starts pair works in between, so the founding rule at t\* is evaluated on the record as
it stands at t.

**Preparation.** With preparation on, a transformation that starts when p distinct kinds of pair
work (logos, legitimacy, transfer) have been completed since the last completed transformation (since
tick 0 if there is none) takes 7 − p ticks, from 4 to 7. Its length is fixed and recorded at its
start. A completed transformation consumes the preparation; an abandoned one does not. Without
preparation every transformation takes 7 ticks.

**Weightings.** In twelfths of the unit, the weights of transformation, logos, legitimacy and
transfer are:

| Weighting | Transformation | Each pair work | Transformation against the three pair works together |
|---|---|---|---|
| equal (Z1) | 3 | 3 | less |
| control (Z1) | 6 | 2 | equal |
| superadditive (new) | 8 | 2 | more |

The weights do not change the dynamics. The KPI abstraction `synergy` records all three dividends of
every completed work, computed from v by Möbius inversion.

**Seeds.** The holders of run i under (π, κ, A) are drawn with the seed of Z1, whatever h and
preparation are. Conditions that differ only in h or preparation are thus compared seed by seed, and
h = 0 without preparation reproduces Z1.

## Conditions

| Parameter | Values |
|---|---|
| π, succession | 0, 0.5, 1 |
| κ, transmission of competence | 0.5, 1 |
| A, recorded anticipation | no, yes |
| h, foresight | 0, 2, 4 |
| preparation | no, yes |

72 conditions; each is reported under all three weightings.

## Measures

Per run, besides those of Z1:

- Σ under the superadditive weighting;
- the share of Σ carried by transformations under each weighting (runs with Σ > 0);
- waiting ticks: ticks in which Aspasia is idle, present and competent, the configuration of some
  pair work is present and competent, and she waits by rule 3;
- the number and lengths of completed transformations, and the number of abandoned ones.

Per condition: the means of these, P(share under equal weights > 1/2), and the frequencies of Z1.

## Two instruments

**The oracle** (`oracle.py`, independent of the ZTES code) simulates the rules above. It runs
10,000 seeds per condition (720,000 runs); its frequencies are the quantities reported.

**ZTES** executes 20 seeds per condition, 1,440 runs, with judgment replay and full derivation
replay. In every run the works with their lengths and statuses, the competent presence in every
tick, the three dividends of every completed work and the anticipations, read from the record, must
equal those of the oracle; any disagreement is an error, not a result.

## Hypotheses

| | Prediction | Test |
|---|---|---|
| **Z2-H0** (reproduction) | With h = 0 and without preparation, every run equals the run of Z1's oracle with the same seed: works, windows, halt, class, and Σ under the two weightings of Z1. | all 10,000 seeds of each (π, κ, A) |
| **Z2-H1** (structure) | Z1-H1 to Z1-H4 hold in every run, Aspasia's Shapley share is the largest, and every completed transformation takes 7 − p ticks, p its recorded preparation (7 without preparation). | every run |
| **Z2-H2** (foresight) | The mean share of Σ carried by transformations under equal weights does not decrease with h, in each of the 24 combinations of π, κ, A and preparation. | oracle |
| **Z2-H3** (preparation) | The same mean share is not lower with preparation than without, in each of the 36 combinations of π, κ, A and h. | oracle |
| **Z2-H4** (concentration needs value) | Under equal weights the mean share stays below 1/2 in every condition; under superadditive weights it exceeds 1/2 with h = 4 and preparation when π = κ = 1 and A = yes. | oracle |
| **Z2-H5** (price of foresight) | Mean Σ under equal weights does not increase with h, and mean Σ under superadditive weights does not decrease with h, in each of the 24 combinations of π, κ, A and preparation. | oracle |

Z2-H0 and Z2-H1 follow from the rules. Z2-H2 to Z2-H5 are not derived and can fail. Z2-H4 is the
substantive question: if its first part fails, Aspasia's capacity alone concentrates synergy on the
quadrangle; if its second part fails, not even superadditive value does under these rules. The
second part is limited to A = yes because with A = no the founding rule confines transformations to
the first co-presence interval, so concentration is bounded by that rule rather than by capacity.

**Exploratory, no prediction.** The probability of a founding, the length of the first window, the
probability of a second window given a first and the class of the halt by condition; waiting ticks;
the number and length of transformations and of abandoned ones; the control weighting.

## What Z2 does not show

- Anything about history: the outcomes follow from the rules of the model.
- Foresight of departures beyond the assembly, interrupting a running work, choosing among pair
  works by value, permission structures, love as a measure, differing criteria, teaching by the
  community and rhythm: later versions.
- The instance of the performance (Pirot, AI).

## What is reported

`results/summary.json` (the oracle's frequencies for every condition, the verdicts on the
hypotheses, every ZTES run with its seed, works and digest), representative records, a figure of the
shares by condition, and `check_z2.py`, an offline check without ZTES or third-party packages.

## Amendments

None.
