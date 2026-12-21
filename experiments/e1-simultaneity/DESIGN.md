# E1: simultaneity against capability

*Registered design. This file was committed before the first run of E1; changes after that point
are listed under Amendments with their dates, and outcomes that differ from a prediction are
reported as deviations.*

## Question

In Seobe V (Online Resource 1, H6) the capability of an agent was nominal: a recorded constant, not
a different rule. The finding that capability does not replace simultaneity therefore followed from
the construction. E1 asks the same question with a capability that changes how much work an agent
does in a unit of time, and with presence drawn at random:

- how far capability can make up for a lack of overlap among the four agents;
- where it cannot;
- what happens when the more capable agents are present for a shorter time.

E1 studies the concept of simultaneity of Sections 8.4–8.5 of the paper (Proposition 2: every member
evaluates over the same prefix) and the open question of Section 12, how simultaneity can be
measured in the record.

## Model

E1 extends Seobe V (`online-resource-1/examples/criterion`). Only the second process changes.

**First process, fixed.** History A, Agathon's line spoken, priority KPGT: the condition H1-M of
Seobe V, in which G\* is reachable if the quadrangle succeeds.

**Logical time.** A new boundary abstraction `tick` divides the second process into T = 48 ticks,
numbered 0 to 47. In each tick the driver admits the tick, then the scheduled arrivals and
departures, then runs the agenda until nothing more is admitted.

**Synchronous rule.** A work event admitted in tick t carries t and may rest only on work events of
earlier ticks (t′ < t). Presence is read as it stands in tick t. An agent therefore performs at most
one step of its own sequence per tick, and the outcome does not depend on the order in which the
agenda visits the abstractions.

**Presence.** Each agent has one interval of presence [s_i, s_i + ℓ_i), its time of action. The start
s_i is drawn uniformly from {0, …, T − ℓ_i} with a recorded seed. Arrival and departure are admitted
events, as in Seobe V and Section 8.5 of the paper.

**Work and capability.** Capability is a speed of work:

| Agent | Work | Ticks |
|---|---|---|
| Aspasia | certificate; proposal Δ; after the consensus, the governing event g | 1, 1, then 1 |
| Pericles | consent | 1 |
| Socrates | checks that G\* is reachable under Δ for each of the 24 orders, k_S orders per tick, each batch a recorded event of the lineage `inquiry`; then consent | ⌈24/k_S⌉, then 1 |
| Alcibiades | consent; after g, the opening word and the four actions, k_C items per tick | 1, then ⌈5/k_C⌉ |

Order of steps: the proposal after the certificate; consents and Socrates' inquiry after the
proposal; Socrates' consent after his last batch; the consensus in a tick in which all four are
present and all three consents for the same Δ exist; g after the consensus and, as in Seobe V,
with all four present; the execution after g and only while Alcibiades is present. A consent, once
given, stays in the record, as in Seobe V; the consensus and g still require everyone to be present.

**Trade-off between capability and presence.** The length of presence is
ℓ_i = max(ℓ_min, ⌊ℓ₀ · k_i^(−β) + ½⌋), with k_i = k_S for Socrates, k_C for Alcibiades and 1 for
Aspasia and Pericles. With β = 0 there is no trade-off; with β = 1 an agent twice as capable is
present half as long.

## Conditions

| Parameter | Values |
|---|---|
| T | 48 ticks |
| ρ = ℓ₀/T | 0.10, 0.20, 0.30, 0.45, 0.60, 0.80 (ℓ₀ = ⌊ρT + ½⌋: 5, 10, 14, 22, 29, 38) |
| k_S | 1, 2, 4, 8, 24 (24, 12, 6, 3 and 1 ticks of inquiry) |
| k_C | 1, 5 |
| β | 0, 0.5, 1 |
| ℓ_min | 2 |

This gives 6 × 5 × 2 × 3 = 180 cells.

## Two instruments

**The oracle** (`oracle.py`) is independent of the ZTES code. From the four starts and lengths it
computes, by the rules above, whether G\* is reached, the tick of every step, and the cause of a
failure. Over all start tuples of a cell (at most 46⁴ ≈ 4.5 million) it computes the exact
probability P(G\*) and the distribution of causes.

**ZTES** executes N = 20 schedules per cell drawn with the cell's seed, 3,600 runs in all. Every run
is verified by judgment replay and full derivation replay. For each run, the outcome, the tick of
every step and the cause read from the record must equal those of the oracle; any disagreement is an
error in one of the two, not a result. For 2 of the 20 schedules of each cell, the run is repeated
with the agenda visiting the abstractions in reverse order, and the record must give the same ticks.

The exact probabilities are the quantities reported; the ZTES runs show, run by run, that the rule
the oracle counts is the rule that is executed and recorded.

**Causes of failure**, the first that holds, in this order:

1. `pericles`: Pericles leaves before he can consent;
2. `socrates`: Socrates leaves before his inquiry and consent are complete;
3. `alcibiades`: Alcibiades leaves before he can consent;
4. `simultaneity`: all consents exist, but there are no two consecutive ticks, after the last
   consent, in which all four are present (one for the consensus, one for g);
5. `execution`: Alcibiades leaves before the opening word and the four actions are performed.

## Hypotheses

| | Prediction | Test |
|---|---|---|
| **E1-H1** (necessity) | No run reaches G\* without two consecutive ticks in which all four are present, the first after the last consent. | every run; one exception refutes it |
| **E1-H2** (threshold) | At ρ = 0.10, P(G\*) = 0 in every cell, whatever the capability and β. At β = 0, P(G\*) does not decrease with ρ for any capability. | exact probabilities |
| **E1-H3** (capability without trade-off) | At β = 0 and each k_C, the gain G(ρ) = P(G\* \| k_S = 24) − P(G\* \| k_S = 1) is 0 at ρ = 0.10, reaches its maximum at an interior value ρ ∈ {0.20, 0.30, 0.45, 0.60}, and is smaller at ρ = 0.80 than at that maximum. | exact probabilities |
| **E1-H4** (capability with trade-off) | At β = 1, the most capable Socrates (k_S = 24) never reaches G\*, and in no cell is P(G\*) largest at k_S ≥ 8. | exact probabilities |
| **E1-H5** (the record) | In every run the outcome, the ticks and the cause read from the record equal those of the oracle, and the reversed agenda gives the same ticks. | every run |

**Derived, not discovered.** E1-H1 follows from the consensus and from g; the first part of E1-H2
follows because Aspasia needs at least six ticks (certificate, proposal, one tick of inquiry, Socrates'
consent, consensus, g) and ℓ₀ = 5; E1-H4 follows because at β = 1 Socrates is present for at most
⌊38/8 + ½⌋ = 5 ticks when k_S ≥ 8, fewer than the inquiry, his consent, the consensus and g need.
They are registered so that the runs confirm them. The monotonicity in E1-H2 and the shape in E1-H3
are not derived and can fail.

**Exploratory, no prediction.** At β = 0.5 and β = 1: the capability k_S that maximizes P(G\*) at
each ρ, and the distribution of causes. These are reported as found.

## What E1 does not show

- Anything about history. The outcomes follow from the rules of the model. What E1 adds is the map of
  overlap, capability and trade-off, which Seobe V did not give, and a record of every run that
  separates the causes.
- Anything about love or about the value of a consent; these are other studies.
- Robustness to other presence models (several arrivals and departures per agent, other
  distributions of starts). One interval per agent is chosen because it matches the time of action of
  a person and keeps the exact count possible.

## What is reported

- `results/summary.json`: the exact P(G\*) and the causes for every cell; for every ZTES run its cell,
  seed, starts, lengths, outcome, ticks, cause, number of events and the SHA-256 of its record.
- Representative records: one success and one record for each cause, at a stated cell.
- Two figures: P(G\*) against ρ for each k_S (β = 0 and β = 1), and the gain G(ρ).
- `check_e1.py`: an offline check without ZTES or third-party packages. It verifies the digests,
  recomputes the oracle for every stored run and the exact probabilities of a stated subset of cells,
  and checks the predictions.

## Run

From the root of the repository, with Python 3.10 or later and the packages in
`requirements.txt`:

    python -B -X utf8 experiments/e1-simultaneity/run.py

It re-executes the 3,600 runs and the reversed-agenda repetitions, verifies both replays, compares
every run with the oracle and the outcomes with `results/` without rewriting them (`--write`
regenerates them).

## Amendments

All made on 22 December 2026, after this design was committed and before the full run of the 3,600
runs; none changes a rule of the model, a condition, a cause or a prediction.

1. **A count.** With ℓ_min = 2 a cell has at most 47 starts per agent, so at most 47⁴ ≈ 4.9 million
   start tuples, not 46⁴ ≈ 4.5 million as written above.
2. **What the oracle lists.** The first trial runs disagreed with the oracle in what was listed, not
   in the rules: the oracle had listed the steps only up to the first failure, while the record holds
   every step that happens, such as the consent of an agent after another agent has failed, or a
   consensus that is admitted when g can no longer be. The oracle now lists every step that happens;
   the rules, the causes and their order are unchanged.
3. **The co-presence flag** stored for each run counts the consents that were given. E1-H1 concerns
   only the runs that reach G\*, in which all three exist.
4. **Representative records.** For each outcome, the first run with that outcome in the fixed order
   of cells and runs; its cell and run are stated in `results/summary.json`.
5. **A technical correction.** The chapter rule carried by g declares its item type inline: ZTES
   requires a carried specification to be self-contained.
