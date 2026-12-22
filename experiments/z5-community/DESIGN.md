# Z5: a community that renews itself

*Registered design. The registration is the last commit that changes this file before the first run
of Z5; changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

Z4 found that Aspasia's teaching alone cannot sustain a golden age. Without an outside supply of
successors, a golden age of at least 50 years appeared in at most 11 % of runs, even when teaching
went before the transformation. The pattern needs a supply of successors that does not depend only
on Aspasia's time.

Z5 asks whether a community that renews itself provides that supply. The community trains
candidates on its own, without Aspasia, at a fixed rate. Z5 also asks what then remains of
Aspasia's own teaching.

## Base model

The model of Z4 (`../z4-succession-valuation/DESIGN.md`):
- A = yes;
- transmission through work with κ₀ = 0;
- one lineage per role;
- equal weights;
- the exogenous stream with probability π₀, then the shared pool;
- teaching by Aspasia with the community, {T, P}, 3 ticks;
- the content rules K1–K3;
- capacity levels Z1's policy and full capacity.

Aspasia's teaching policies are "none" and "need-first" (Z4, Amendment 1). Under need-first she
teaches before rule 1 when the pool holds fewer candidates than the competent holders present whose
term ends within 10 ticks.

## The community's own teaching

- **Counter.** It counts the ticks in which a competent holder of P (the community) is present.
- **New candidate.** When the counter reaches c and the pool holds fewer than 3 candidates, a
  candidate joins the pool and the counter returns to 0. If the pool is full, the counter waits at c.
- **What it does not use:** Aspasia's time, and any configuration of the quadrangle. It is not a work
  with Aspasia, so it does not transmit competence.
- **What it needs:** a competent community. If P's lineage ends or loses competence, the community
  stops teaching. P's own successor comes from the pool like any other.
- **Order within a tick:**
  1. departures, and the pool successions they call for;
  2. announcements;
  3. presence;
  4. the community's step;
  5. Aspasia's step.

  The community counts the teachings Aspasia completed up to the previous tick.
- **Rates:** c ∈ {none, 10, 5} ticks.
- **The limit of 3** binds only the community: it adds a candidate only while the pool holds fewer
  than 3. Aspasia's teaching adds to the pool as in Z4, so that without the community Z5 is Z4.

## Conditions

π₀ ∈ {0, 0.5, 1} × community rate (none, 10, 5) × Aspasia's teaching (none, need-first) × capacity
(Z1's policy, full) = 36 conditions. A = yes throughout.

In every condition all 8 coalitions containing T are run. In coalitions without P there is no
teaching of either kind.

## Seeds

As in Z4: run i uses the seed of Z1 for (π₀, 1, yes), and the pool stream of each role is seeded from
the run's seed and the role.

## Measures

As in Z4, by condition:
- P(founding) and P(duration ≥ 50);
- the duration of the chain;
- Σ and the per-work share;
- m(M) and v(M) under K1–K3 for ε ∈ {0, ½, 1};
- the threshold ε\*;
- the numbers of teachings, community candidates and pool successions;
- the inheritance rate.

## Instruments

**Oracle:** 10,000 seeds per condition, every coalition.

**ZTES:**
- 10 seeds of every condition with the full coalition (360 runs);
- 10 seeds of the two conditions π₀ = 0, c = 5, no teaching by Aspasia, both capacities, with each of
  the other 7 coalitions (140 runs).

Every run passes both replays and agrees with the oracle on every work, term and community
candidate, the competent presence and the enablement under K1.

**In ZTES** the community is an abstraction of its own:
- its criterion admits a candidate only when the counter, read from the record of presence since
  its last candidate, has reached c and the pool, read from the record, holds fewer than 3;
- the term criterion and Aspasia's policy count community candidates in the pool.

## Hypotheses

**Tolerance** as in Z3 and Z4: δ = 0.01 for probabilities, δ = 1 % for values.

| | Prediction | Test |
|---|---|---|
| **Z5-H0** (reproduction) | Without the community's teaching, every run equals Z4's run with the same π₀, teaching policy, capacity and seed: works, windows, values under K1–K3, pool successions. | all seeds |
| **Z5-H1** (theorem of the boundary case) | At ε = 0, under K1–K3, v(S) = 0 for every S ≠ M and m(M) = v(M), in every run. | every run |
| **Z5-H2** (a community that renews itself sustains the golden age) | With π₀ = 0, a community rate of 5 and no teaching by Aspasia, P(duration ≥ 50) is at least half of that with π₀ = 1, no teaching of either kind, for both capacities. | conditions |
| **Z5-H3** (the rate matters) | With π₀ = 0 and no teaching by Aspasia, P(duration ≥ 50) at rate 5 exceeds that at rate 10, for both capacities. | conditions |
| **Z5-H4** (the community frees Aspasia) | With π₀ = 0, a community at rate 5 without teaching by Aspasia gives a higher mean m(M) at ε = 0 under K1 than Aspasia's need-first teaching without the community, for both capacities. | conditions |
| **Z5-H5** (Aspasia's teaching becomes a cost) | With a community at rate 5, adding Aspasia's need-first teaching lowers mean Σ, for every π₀ and both capacities. | conditions |

Z5-H0 and Z5-H1 follow from the rules. The others are not derived and can fail.

**Exploratory, no prediction.**
- ε\* for every setting and content rule;
- the community rate 10;
- π₀ = 0.5;
- the number of community candidates left unused.

## What Z5 does not show

- Anything about history or about Pirot: the pattern is a boundary case.
- Candidates who leave the pool, a community whose rate depends on its own works, competence created
  by teaching: later versions.
- Which rate fits the instance: a decision of the application.

## What is reported

- `results/summary.json`;
- representative records;
- a figure;
- `check_z5.py`, an offline check without ZTES or third-party packages.

## Amendments

None.
