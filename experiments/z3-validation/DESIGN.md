# Z3: validation of the pattern of Aspasia's quadrangle

*Registered design. The registration is the last commit that changes this file before the first run
of Z3; changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

The pattern is defined at the level of the calculus in the project document on the pattern of
Aspasia's quadrangle (Definitions P1–P4, properties S1–S5). S1, S2a, S3a and S4 follow from its
rules. S2b (concentration of synergy), S3b (a golden age as a chain of windows) and S5 (rarity) are
conditional properties: Z1 and Z2 found them under particular conditions. Z3 asks whether these
conditional findings survive four objections an outside reviewer would raise:

- **A. Accounting of value.** Z1 and Z2 credited every work with its own weight. In the boundary case
  of the paper (Seobe V, §9.11) the actions belong to the chapter that the transformation opens, and
  synergy is a game of coalitions over executions. Z3 computes that process game.
- **B. Continuity given as parameters.** Z1 and Z2 drew the transmission of competence with a fixed
  probability κ. Z3 makes it a mechanism (transmission through work) and adds redundancy (a second
  lineage of the philosophical authority).
- **C. Dependence on the policy.** Z2's conclusions concern Aspasia's heuristic policies. Z3
  computes, for every schedule of presence, the best policy after the fact.
- **D. Arbitrary numbers.** Z3 varies the durations of works, the terms of holders and the gaps
  between them.

## Base model

The model of Z2 (`../z2-concentration/DESIGN.md`), with Z1's seeds, unchanged unless stated:

- four roles T, P, F, I with exclusive competences;
- holders with first start U{0, …, 30}, term ℓ U{20, …, 40}, successor with probability π after a gap
  U{0, …, 10};
- works: transformation {T, P, F, I} 7 ticks; logos {T, F} 5; legitimacy {T, P} 3; transfer {T, I} 4;
- the founding rule and recorded anticipation A;
- Aspasia's policy with foresight h and optional preparation.

Two capacity levels are used throughout:
- **Z1's policy:** h = 0, no preparation;
- **full capacity:** h = 4, preparation.

Part D also uses the two single dimensions. Weights are equal (1/4 for every work) unless stated.

**Continuity settings** (π, κ, A):
- C1 = (0, 0.5, yes);
- C2 = (0.5, 1, yes);
- C3 = (1, 1, no);
- C4 = (1, 1, yes).

## Measures common to all parts (pattern, Definition P3)

- **Window:** as in Z1, the span of completed transformations within one co-presence interval.
- **Chain:** the windows of a run. With A = yes every window after the first is opened under a
  recorded anticipation; with A = no only the first can exist.
- **Chain measures:**
  - number of windows;
  - number of internal migrations (windows − 1);
  - duration, from the founding of the first window to the end of the last;
  - P(duration ≥ 50) over all runs.
- **Per-work share:** the share of Σ (equal weights) carried by transformations, as in Z2. It is
  measured over runs with Σ > 0.

## Part A: process synergy with enablement (D2)

**Chapters.**
- A completed transformation opens a chapter and closes the previous one.
- A chapter's content is one work of each pair kind: logos, legitimacy and transfer.
- A completed pair work is *enabled* if a chapter is open and its kind has not yet been completed in
  that chapter. Otherwise it is *unenabled*.

**Value of a run** for ε ∈ {1, ½, 0}:

v = Σ_transformations 1/4 + Σ_enabled pair works 1/4 + ε · Σ_unenabled pair works 1/4.

- ε = 1 is the accounting of Z1 and Z2.
- ε = 0 is the boundary case of Seobe V, in which every action belongs to a chapter.
- ε does not change the dynamics, only the accounting.

**Process game.**
- For every coalition S ⊆ {T, P, F, I}, the run in which only the lineages of S are present, on the
  same draws and under the same policy; v(S) is its value.
- Coalitions without T admit no work, so v(S) = 0 for them.
- The dividends m(S) are obtained by Möbius inversion over the 16 coalitions.
- Reported:
  - m(M), the value only the full quadrangle yields;
  - v(M);
  - η = m(M) / v(M) over runs with v(M) > 0.
- Dividends of smaller coalitions may be negative when works compete for Aspasia's time; they are
  reported as they are.

**Conditions:** C1–C4 × {Z1's policy, full capacity} = 8 dynamic conditions; each is reported for the
three values of ε.

## Part B: continuity as a mechanism (D3)

**Transmission modes.** For a successor of a competent holder:

| Mode | The successor is competent if |
|---|---|
| exogenous κ (Z2), κ ∈ {0.5, 1} | u < κ |
| through work, κ₀ ∈ {0, 0.5} | the predecessor took part, during his term, in at least one completed work with Aspasia, or u < κ₀ |

- u is the uniform draw that Z1 makes for every succession, in Z1's order.
- A successor of a holder without competence has none.
- "Took part" means that the completed work's configuration contains the role, and that its last
  tick lies within the predecessor's term. For role T this holds when Aspasia herself completed any
  work during her term.

**Announcement under transmission through work.** A successor's competence is not known before the
predecessor's term ends. His term is therefore announced at max(0, start − h, end of the
predecessor's term) instead of max(0, start − h). With exogenous κ the announcement is that of Z2.

**Redundancy.**
- A second lineage of role F (Socrates through an intermediary) is drawn like the others.
- It uses a separate seed stream, so the four lineages of Z1 are unchanged.
- Its successors follow the same transmission mode.
- Role F is present when any competent F holder is present.

**Conditions:** transmission (exogenous 0.5, exogenous 1, work κ₀ = 0, work κ₀ = 0.5) × redundancy
(no, yes) × π (0.5, 1) × capacity (Z1's policy, full), with A = yes: 32 conditions.

**Person-level game.**
- For two conditions (work κ₀ = 0 with redundancy, π = 1, both capacities), on the first 1,000
  seeds.
- The game over the five lineages {T, P, F1, F2, I}: 16 coalitions containing T.

## Part C: the best policy after the fact (D6)

For every seed the presence schedule is known after the run. Dynamic programming over (tick,
preparation, state of the founding rule) gives the best policy. In every tick in which Aspasia is
idle and present, it may:
- start any work whose configuration is present and which the founding rule allows;
- or wait.

A work that a departure would interrupt yields nothing. The objective is λ · n_T + (1 − λ) · n_P,
where n_T and n_P are the numbers of completed transformations and pair works.
- λ ∈ {0.5, 0.6, 0.7, 0.8, 0.9, 0.99}.
- λ = 0.5 maximizes Σ under equal weights; λ = 0.99 maximizes the number of transformations.
- Ties are broken in the order transformation, logos, legitimacy, transfer, wait.

**Conditions:** C1–C4 × preparation (no, yes); 1,000 seeds per condition. The bound is an analysis
of the oracle's schedules; ZTES does not execute it.

**Reported:**
- the frontier (mean Σ, mean per-work share) for each λ;
- the heuristic policies' points against it;
- the efficiency of full capacity: its mean n_T against the bound at λ = 0.99.

## Part D: sensitivity (D5)

**Numbers varied:**
- the length of the transformation L_T;
- a scale s of the pair lengths (5, 3, 4), rounded, at least 2;
- the term range [a, b];
- the maximum gap g.

The first start stays U{0, …, 30} and T = 100. Full foresight is h = (longest pair work) − 1. With
preparation a transformation takes max(1, L_T − p) ticks.

**Points:**
- the base (7; 1; [20, 40]; 10);
- 8 one-at-a-time points: L_T ∈ {5, 9}, s ∈ {0.6, 1.4}, [a, b] ∈ {[10, 30], [30, 50]}, g ∈ {5, 20};
- 24 points of a Latin hypercube with seed 2026 over:
  - L_T ∈ {4, …, 10};
  - s ∈ [0.5, 1.5];
  - the midpoint of the term range in [15, 45], half-width 10;
  - g ∈ {0, …, 20}.

**Conditions per point:** C2 and C4 × capacity (Z1's policy, foresight only, preparation only, full) =
8; 2,000 seeds each. Oracle only: only constants change, and the oracle is validated against ZTES
on Parts A and B.

## Seeds

- Parts A and C, and the exogenous conditions of Part B, use the seeds of Z1 and Z2 for (π, κ, A).
- The conditions with transmission through work use the seeds of exogenous κ = 1, so the two are
  compared seed by seed.
- The second F lineage is drawn from a seed derived from the run's seed.
- Part D uses at every point the seeds of (π, κ, A) of C2 and C4. The draws change with the ranges.

The person-level game of Z3-H7 values every work at its weight (ε = 1).

## Instruments

- **Oracle** (`oracle.py`, independent of the ZTES code):
  - Parts A and B: 10,000 seeds per condition;
  - Part C: 1,000 seeds per condition;
  - Part D: 2,000 seeds per condition.
- **ZTES:**
  - Part A: 10 seeds per condition, each of the 8 coalitions containing T (640 runs);
  - Part B: 10 seeds per condition (320 runs).

  Every run passes judgment replay and full derivation replay. In every run the record and the
  oracle must agree on every work (with its length, status and enablement), the competent presence
  in every tick and every anticipation.
- **In ZTES**, transmission is part of the record, not of the driver:
  - the term event carries the predecessor and the outcome of the draw u;
  - its criterion recomputes the successor's competence from the record of works;
  - an arrival must agree with its announced term;
  - the synergy abstraction records for every completed work whether it is enabled.

## Hypotheses

**Tolerance.** Orderings are tested on means over common seeds. An ordering X ≥ Y holds if
mean(X) ≥ mean(Y) − δ, with:
- δ = 0.01 for probabilities and shares;
- δ = 1 % of mean(Y) for values.

| | Prediction | Test |
|---|---|---|
| **Z3-H0** (reproduction) | With exogenous κ, no redundancy and the full coalition, every run equals the run of Z2's oracle with the same seed and condition (works, windows, Σ). | all seeds of Parts A and B |
| **Z3-H1** (theorem of the boundary case) | At ε = 0, v(S) = 0 for every S ≠ M, and m(M) = v(M) (η = 1) in every run with v(M) > 0. | every run of Part A |
| **Z3-H2** (value needs continuity) | At ε = 0, mean m(M) under C4 exceeds that under C1, C2 and C3, for both capacities. | Part A |
| **Z3-H3** (capacity and the value of the quadrangle) | At ε = 0, mean m(M) with full capacity is not lower than with Z1's policy, in each of C1–C4. | Part A |
| **Z3-H4** (transmission through work sustains the chain) | With transmission through work and κ₀ = 0, P(duration ≥ 50) at π = 1 exceeds that with exogenous κ = 0.5, for both capacities and both levels of redundancy. | Part B |
| **Z3-H5** (tension between foresight and transmission) | With transmission through work and κ₀ = 0, the inheritance rate is lower with full capacity than with Z1's policy, for both π and both levels of redundancy. The inheritance rate is the share of successions of competent holders in which the competence passes. | Part B |
| **Z3-H6** (redundancy) | Redundancy does not lower P(founding) or P(duration ≥ 50), in each of the 16 combinations of transmission, π and capacity. | Part B |
| **Z3-H7** (roles, not persons) | With redundancy, every per-work dividend lies on its goal's configuration of roles. In the person-level game, the dividend of some coalition containing both F lineages is negative in at least one run. | Part B |
| **Z3-H8** (policy bound) | In every condition of Part C, the policy that maximizes Σ (λ = 0.5) has a mean per-work share below 1/2. | Part C |
| **Z3-H9** (robustness) | Four orderings hold at every one-at-a-time point and at no fewer than 90 % of the Latin hypercube points. | Part D |

The four orderings of Z3-H9:
- **O1:** P(duration ≥ 50) under C4 exceeds that under C2, for every capacity;
- **O2:** the per-work share with foresight is not lower than without, with and without preparation;
- **O3:** Σ with preparation is not lower than without, with and without foresight;
- **O4:** the enabled value v(M) at ε = 0 under C4 exceeds that under C2, for every capacity.

Z3-H0, Z3-H1 and the first part of Z3-H7 follow from the rules. The others are not derived and can
fail. Z3-H5 states the tension expected between two dimensions of capacity: waiting for the four
leaves fewer works with Aspasia, through which competence passes.

**Exploratory, no prediction.**
- η for each ε;
- m(M) and v(M);
- chain duration and number of windows;
- whether the per-work share stays below 1/2 at the sensitivity points;
- the frontier and the efficiency of the heuristics against it;
- the inheritance rate under the other modes.

## What Z3 does not show

- Anything about history. The pattern is a boundary case, an ideal type, and the outcomes follow
  from its rules.
- Teaching by the community as its own kind of work, permission structures other than the
  conjunctive one, the order of criteria and rhythm: later versions.
- The instance of the performance.

## What is reported

- `results/summary.json`: frequencies and verdicts for every part, and every ZTES run with its
  digest;
- representative records;
- figures;
- `check_z3.py`, an offline check without ZTES or third-party packages that recomputes every part.

## Amendments

None.
