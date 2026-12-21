# Seobe V: the transformation of the eschatological criterion

This example extends `examples/migrations` (Seobe). It executes the primary object of the paper, the transformation of the eschatological criterion under evolutive consensus (Definitions 7 and 8, Propositions 1 and 2). It also measures the synergy of the configuration that performs the transformation.

The hypotheses, the predicted outcomes and every change to them were recorded before the first run. The authors' design document lists four amendments, all made before any run. The design was not changed after the runs. The one outcome that differs from a registered prediction is reported below as a deviation.

## The model

**First process.** Three episodes (`scene`), Agathon's line (`speech`) before the last one, and the epilogue. As in `migrations`, John records what the criterion in force admits. If Agathon speaks, his line is recorded as the first word of a new chapter; if he is silent, silence is recorded. Then a priority of the four actions is bound (`priority`).

**Second process.**
- **The goal G\*** (`seal`): the inherited word opens the new chapter, and each of the four actions is performed exactly once. `seal` never changes: it measures the goal and is not an object of transformation.
- **The old regime r**: `chapter/criterion.v1` is the criterion of the play. The inscription is the last image, so no event of a new chapter is admissible after the ending. The process halts with G\* False: class 𝔓 (Theorem 4 of the calculus).
- **Presence** (`presence`): agents enter and leave. Each entry and departure is an admitted event.

**The quadrangle: four agents** (`aspasia`, `pericles`, `socrates`, `alcibiades`).
- **Aspasia, the creator.** She records the obstruction certificate (Proposition 14: under v1 the chapter lineage stays empty). She then proposes the change Δ derived from John's entry, and finally submits the governing event g. g carries `chapter/criterion.v2` and, as its tool, `chapter/ontology.v2`, compiled from Δ by `compile_chapter`.
- **Pericles (political authority), Socrates (philosophical and scientific authority) and Alcibiades (the instrument)** each consent once, under their own criterion (`member_ok`):
  - Pericles: the inherited word stays first;
  - Socrates: the certificate holds over the record, and G\* is reachable under Δ (all 24 orders);
  - Alcibiades: Δ is executable.
- **Alcibiades' execution** is the `chapter` lineage: the opening word, then four actions in priority order, and only while he is present.

**Evolutive consensus is an abstraction** (`consensus`).
- It stays Not Yet while the proposal or any consent is missing (horizon: `requires`), and then while the four are not all present on one prefix (body).
- Its criterion evaluates every member's condition again on that one prefix: τ_Q = ∧ τ_a over the same Cᵏ (FUEE §8.1–8.2).
- Its payload carries the attributes used for computation: Δ, the members and their authorities, the consents with their logical times, who is present, the logical time, the window from the first consent, and the coalition.
- g is admitted only with a recorded consensus for the same Δ and all four present.

**John** has no abstraction and no criterion. His criterion is the criterion in force: he is Axiom 0 applied with it. When g changes the chapter rule, what is recorded changes with it, without any act of his.

**Synergy is a KPI abstraction** (`synergy/`, `"kpi": "synergy"`).
- **The aggregate execution.** Its boundary events are the runs of one hypothesis. Each run event carries the coalition, the history, the profile (calculus §8.8), n_A of the second process, G\* and the SHA-256 of the run's record.
- **The KPI step.** It computes, for n_A and for G\*:
  - the Harsanyi dividends m(T), the Möbius inversion of the coalition values (Harsanyi 1963);
  - the interaction index I(T) of Grabisch and Roubens (1999), with I(Q) = m(Q) and the Shapley value for one agent.
- **Its criterion** computes them again from the recorded runs.

## Hypotheses and outcomes

| | Configuration | Registered prediction | Observed |
|---|---|---|---|
| H1-E | Agathon silent, all four present, 24 priorities × 2 histories | 48 in 𝔓, no governing event | 48 in 𝔓, no governing event |
| H1-M | line recorded, all four present | G\* in 48 | G\* in 48 |
| H2 | 16 coalitions × 2 histories, priority KPGT | G\* only with all four (2 of 32); cause = first absent member | as predicted; cause from ZTES `missing` |
| S-H2 | synergy over n_A | v(Q)=13; m(Asp)=2, m(Asp,x)=1, m(Q)=8; I(Q)=8; Shapley 11/2 and 5/2 | as predicted |
| S-H2 | synergy over G\* | m(Q)=1, others 0; Shapley 1/4; pairs 1/3 | as predicted |
| H3 | Pericles and Socrates as one agent, 8 coalitions × 2 | G\* only in the full configuration; v(Q₃)=12, I(Q₃)=8 | as predicted |
| H4 | rule governed by g (G) or installed by `govern` (P), 24 × 2 | identical outputs; records differ in provenance | identical outputs in 48; see the deviation |
| H5 | destructive Δ⁻ (no inherited word); consent vs coercion | 2 admitted (coercion), 2 refused (consent); G\* in none | as predicted |
| H6 | S1 overlap, S2 stepwise, S3 instrument leaves after g, S4 capable but disjoint | G\* only in S1 (2 of 8) | as predicted |

Total: 252 ZTES runs and 2 aggregate executions. Judgment replay and full derivation replay pass for every one of them. Structural check J also passes for every run: no specification belongs to John, and the chapter rule changes only through g (in arm P, only through `govern` before the performance).

**Deviation (H4).**
- *Registered:* the chapter events of arms G and P refer to different specification addresses.
- *Observed:* the addresses are identical in all 48 pairs. Specifications are content-addressed, so G and P execute literally the same rule.
- *What differs is provenance only.* In G, seven exec events carry the rule into the record: certificate, proposal, three consents, consensus and g. In P, two specification events do so, before the performance.
- A witness of the outputs, or even of the rule's address, cannot tell G from P; the record can. This makes the answer to Q2 sharper than predicted.

## What this example does not test

- Whether the assignment of authorities to the figures is historically accurate.
- The historical thesis on simultaneity. The model shows only that, in the model, simultaneity is necessary and capability does not replace it. In S4 the capability is nominal: a recorded constant `CAPABILITY`, not a different rule.
- Schedule independence. The agenda order is fixed: `epilogue`, `chapter`, `seal`, `aspasia`, the consenting agents, `consensus`. Boundary occurrences come from the driver at stated points.
- Domain discovery. H2, H5 and H6 follow from the criteria as defined. The value of the runs is an executable, replayable record that separates the causes. The synergy numbers depend on the event inventory; their pattern does not.

## Run

From the directory containing the guide:

    python -B -X utf8 examples/criterion/run.py

The run re-executes everything, verifies both replays, and compares the outcomes with `results/` without rewriting them (`--write` regenerates them). The stored traces are:
- `H1-E-*` and `H1-M-*`;
- `H4-G-*` and `H4-P-*`;
- `H5-consent-A` and `H5-coercion-A`;
- `H6-S2-A` and `H6-S3-A`;
- `synergy-H2` and `synergy-H3`.

All traces use the focal priority KPGT; `summary.json` holds every outcome.
