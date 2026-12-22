# Z4: succession as a mechanism, and the valuation of the chapter

*Registered design. The registration is the last commit that changes this file before the first run
of Z4; changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

After Z3 two things in the pattern of Aspasia's quadrangle were still given from outside rather than
produced by it.

**Succession.** Whether a holder of a role has a successor at all was still a parameter, π. Z3 made
the transmission of competence a mechanism, through work, and found succession to be the only
remaining exogenous bottleneck.

**The valuation of the chapter.** What a chapter that a transformation opens contains, and how much
a work outside a chapter is worth, ε, decides whether Aspasia's capacity serves the quadrangle. In Z3
it served it when ε was below about one half.

Z4 asks two questions:

1. Can **teaching by the community** produce successors, so that the chain of windows (the golden
   age) is sustained by the pattern itself?
2. How does the conclusion about capacity depend on the **content of a chapter**? Where exactly, for
   each setting, is the threshold ε\* at which capacity stops serving the quadrangle?

## Base model

The model of Z3 (`../z3-validation/DESIGN.md`), with:
- recorded anticipation (A = yes);
- transmission of competence through work with κ₀ = 0;
- one lineage per role;
- equal weights.

The two capacity levels are those of Z3:
- **Z1's policy:** h = 0, no preparation;
- **full capacity:** h = 4, preparation.

## Succession

**Exogenous stream.**
- Every lineage first follows Z1's draws. The first holder is drawn; each successor follows with
  probability π₀, in Z1's order, until the first failure.
- With π₀ = 1 every holder has an exogenous successor, as in Z3.
- With π₀ = 0 the stream holds only the first holder.

**The community's pool.** After the stream of a role has ended, a departing holder is succeeded by a
candidate from the community's pool:
- the candidate's gap, term and draw u come from a separate stream for that role, in order. One draw
  is taken at every attempt, whether the pool holds a candidate or not;
- if the successor's start would lie at or beyond the horizon, there is no successor and the pool is
  untouched;
- otherwise, if the pool holds a candidate at the departure, the candidate leaves the pool and
  becomes the successor;
- otherwise the lineage ends.

The pool starts empty and is shared by all roles.

**Teaching.**
- A new work, configuration {T, P} (Aspasia with the community), 3 ticks.
- Each completed teaching adds one candidate to the pool.
- Teaching has no weight in the synergy (its goal is the continuity of the process).
- It counts as a work in which T and P took part, and it is not a pair kind for preparation or for
  the content of a chapter.

**Two mechanisms.** The community supplies people (succession); work transmits competence
(transmission). A successor, exogenous or from the pool, is competent if his predecessor was
competent and took part in a completed work with Aspasia during his term (κ₀ = 0). A lineage that has
lost competence does not regain it.

**Announcement.** A pool successor is known at the departure, and his term is announced then. Since
Aspasia's foresight reaches only h ticks ahead, this is equivalent to announcing it at
max(start − h, departure tick). The order of departures within a tick is the order of the roles
T, P, F, I.

## Teaching policies (rule 2 of Aspasia's policy)

| Policy | Rule |
|---|---|
| none | Aspasia never teaches |
| need | teaching comes first among the pair works when the pool holds fewer candidates than the competent holders now present whose announced term ends within the next 10 ticks; otherwise she does not teach |
| reserve | teaching comes first among the pair works whenever the pool holds fewer than 2 candidates; otherwise she does not teach |

Teaching obeys the foresight rule like any pair work: with an assembly foreseen at t\*, it starts only
if it completes before t\*. Rule 1 (the transformation first) is unchanged.

## Content of a chapter (valuation)

A completed transformation opens a chapter. Three rules say which completed pair works (logos,
legitimacy, transfer) the chapter enables:

| Rule | Content of a chapter |
|---|---|
| **K1** (Z3) | one work of each pair kind |
| **K2**, broad | every pair work completed while a chapter is in force, i.e. after the first completed transformation |
| **K3**, narrow | one work of each pair kind, completed within 10 ticks of the chapter's opening |

The value of a run is v = 1/4 · (transformations + enabled pair works + ε · unenabled pair works).

**Process game** (as in Z3, Part A).
- v(S) is the value of the run with only the lineages of S, on the same draws, under the same policy;
  coalitions without T have v = 0.
- m(M) is obtained by Möbius inversion.
- In coalitions without P there is no teaching.

**Threshold ε\*.** For each setting and content rule, ε\* is the value of ε at which full capacity and
Z1's policy give the same mean m(M). Since m(M) is linear in ε, it is computed exactly.
- If capacity raises m(M) for every ε in [0, 1], ε\* is reported as "always".
- If it lowers m(M) for every ε, as "never".

## Conditions

**Part A.** π₀ ∈ {0, 0.5, 1} × teaching (none, need, reserve) × capacity (Z1's policy, full) = 18
conditions.

**Part B.** The four continuity settings of Z3 (C1–C4) × capacity = 8 conditions, recomputed under K1–K3
for the valuation only.

In every condition all 8 coalitions containing T are run. Every condition is reported under K1–K3
and ε ∈ {0, ½, 1}.

## Seeds

- Part A uses for run i the seed of Z1 for (π₀, 1, A = yes).
- The pool stream of role r is seeded from the run's seed and r.
- Part B uses the seeds of Z3, Part A.

## Instruments

**Oracle:** 10,000 seeds per condition, every coalition.

**ZTES:**
- 10 seeds of every condition of Part A with the full coalition (180 runs);
- 10 seeds of the two conditions π₀ = 0, need, both capacities, with each of the 8 coalitions
  (160 runs).

Every run passes both replays. Record and oracle must agree on every work (length, status,
enablement under K1), the competent presence in every tick, every anticipation, every term with its
competence and every use of the pool.

**In ZTES:**
- teaching is a work of the quadrangle;
- the pool is read from the record (completed teachings minus terms filled from the pool);
- the criterion of a term filled from the pool requires a candidate to be in the pool;
- the dividend of a completed work is that of its own goal, so a teaching has dividend 0 although it
  shares its configuration with legitimacy.

## Hypotheses

**Tolerance** as in Z3. An ordering X ≥ Y holds if mean(X) ≥ mean(Y) − δ, with:
- δ = 0.01 for probabilities;
- δ = 1 % of mean(Y) for values.

| | Prediction | Test |
|---|---|---|
| **Z4-H0** (reproduction) | Without teaching and with π₀ ∈ {0.5, 1}, every run equals Z3's run with transmission through work (κ₀ = 0), one F lineage, the same seed and capacity: works, windows, enabled and unenabled works under K1. | all seeds |
| **Z4-H1** (theorem of the boundary case) | At ε = 0, under K1, K2 and K3, v(S) = 0 for every S ≠ M and m(M) = v(M), in every run. | every run |
| **Z4-H2** (succession as a mechanism) | With π₀ = 0 and need-based teaching, P(duration ≥ 50) exceeds that with π₀ = 0.5 without teaching, for both capacities. | Part A |
| **Z4-H3** (continuity pays for itself) | With π₀ = 0, both teaching policies give a higher mean Σ (teaching excluded) and a higher mean m(M) at ε = 0 under K1 than no teaching, for both capacities. | Part A |
| **Z4-H4** (the price of teaching that is not needed) | With π₀ = 1, both teaching policies give a lower mean Σ than no teaching, for both capacities. | Part A |
| **Z4-H5** (capacity under every content) | At ε = 0, full capacity does not lower mean m(M), under K1, K2 and K3, in every setting of Parts A and B. | Parts A and B |

Z4-H0 and Z4-H1 follow from the rules. The others are not derived and can fail.

**Exploratory, no prediction.**
- ε\* for every setting and content rule;
- the number of teachings and of pool successions;
- the inheritance rate;
- the chain duration;
- need-based against reserve teaching.

## What Z4 does not show

- Anything about history or about Pirot: the pattern is a boundary case.
- Which content rule and which ε fit the instance: that is a decision of the application, which Z4
  only prepares by locating ε\*.
- Teaching that creates competence itself, candidates who leave the pool unused, departures foreseen
  by Aspasia: later versions.

## What is reported

- `results/summary.json`: frequencies, ε\* tables and verdicts, and every ZTES run with its digest;
- representative records;
- figures;
- `check_z4.py`, an offline check without ZTES or third-party packages.

## Amendments

1. **22 December 2026, before the full run.** This amendment follows a smoke test of the code on 400
   seeds per condition at full capacity.
   - **What the smoke test showed:** with π₀ = 0, neither teaching policy sustained a chain of
     50 years (0 of 400). Under rule 1 Aspasia always transforms when the four are present, so she
     never teaches during the windows, which is when the holders' terms run out.
   - **What is added:** a fourth policy, as exploratory with no prediction. **need-first:** when the
     pool holds fewer candidates than the need (defined as for "need") and T and P are present,
     teaching comes before rule 1, even when the four are present; otherwise there is no teaching.
     Part A then has 24 conditions; the ZTES runs include its conditions (10 seeds each, full
     coalition).
   - **What is unchanged:** the registered hypotheses and their tests. They are evaluated on the
     registered policies only.
