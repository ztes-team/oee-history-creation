# Concepts

Status: **A** adopted, **I** introduced, **R** reading, **E** executed (see [README](README.md)).
Section numbers refer to the paper; *calculus*, *ZTES* and *OEE* to the sources listed in the README.

## 1. Adopted from the published works (Section 4.1)

| # | Concept | Source | Used by |
|---|---|---|---|
| A1 | Abstraction (ω, τ): the ontology ω proposes candidates, the criterion τ admits them; Axiom 0 appends admitted events to K; eschatological induction | OEE §5.1–5.2; calculus Def. 3; ZTES §4.1 | everything |
| A2 | Append-only historical record K; state as a projection of K | ZTES Axioms 1, 3, 5; OEE Def. 1 | Def. 8, dert, Section 9 |
| A3 | Governing event; R1, a change of specification is admitted under the authority in force; R2, deterministic replay | ZTES Thms. 2, 5; calculus Thm. B | Defs. 4, 5, 7; Prop. 2 |
| A4 | Event horizon; controllability and observability rest on the record | calculus Def. 10; Ashby 1956 | Section 8.3, dert |
| A5 | Fixed regime r, tree T_r of admissible prefixes, persistent goals G, status s_n(G) ∈ {True, False, Not Yet}, Reach_r(K_n, G) | calculus Def. 6 | Defs. 1, 3; Prop. 1 |
| A6 | Outcome classes 𝔗, 𝔒, 𝔓, 𝔚; classical halting as a special case; genericity and fairness; sources of 𝔓; inductive invariant for False | calculus Thm. 4, Lemma 7, Cor. 8, §6.3, Prop. 14 | Def. 3, Prop. 1, Table 2 |
| A7 | Governed reachability and restoration, E^gov; Pending and Not Yet in the execution-status profile | calculus §6.5, Cor. 9, Def. 13 | Defs. 3, 8; Props. 1, 2 |
| A8 | Consensus τ_Q = ∧ τ_a over a set Q; Admissible_Q, Reachable_Q; evolutive consensus: every member of Q evaluates over the shared record before a joint event is admitted | OEE §8.1–8.2 | Defs. 2, 7; Prop. 2; Section 9.11 |
| A9 | Organization Σ = (M, C, E) with R ⊆ M × C; evolutionary process as the events of a model or component projected from K | ZTES Defs. 3–4, 13, 15 | Section 7 |

## 2. Introduced in this paper (Sections 4.2–4.3, 8, 9)

| Concept | Statement in brief | Rests on | Used in | Status |
|---|---|---|---|---|
| **Def. 1** Purpose and the eschatological criterion | The purpose fixed by the bootstrap event acts as the criterion τ_a at admission and as a persistent goal G_a over the execution; the criterion judges each step from an end that may lie beyond the process, so G_a can remain Not Yet. | A1, A5, A6; ZTES Def. 2 | all | I; E (9.11) |
| **Def. 2** Freedom and constrained freedom | L_a(K_n) = X_a ∩ Admissible_a(K_n): the alternatives that the specification and criterion in force leave admissible. In Section 9, L is the repertoire of the installed rule. | A8 | Def. 5; Section 9.4 | I; E (9.2–9.10) |
| **Def. 3** Meaning and the modes of a process | Meaning with respect to G is s_n(G) and its status profile. Four modes: creative reconfiguration (governed restoration), melancholic duration (𝔚 without governing events), pathological non-progress (𝔓), destructive perversion (a governing event that makes the higher goal False). | A5–A7; OEE §6.5 | Def. 9; Table 2; Section 9.11 (H5) | I; E (9.11) |
| **Def. 4** Creativity, creative process, creation | Creativity is the capacity to propose governing events admitted under the authority in force; the creative process is the segment of K whose admitted events include them; creation is its outcome in K. | A3; Levels II and III | Def. 9; C1 | I; E (9.2–9.10) |
| **Def. 5** Love | An admitted governing event proposed by a is an act of love toward b if it enlarges L_b; a narrowing of L_b without authority over b is not admitted (R1). Events that are not governing, such as a consent, can also enlarge the constrained freedom of another; how much freedom an event gives is not measured. | Def. 2; A3 | Section 8.1; Table 2; Section 9.11 | I; R |
| **Def. 6** Architecture of creation and its patterns | A recursive governing operator over its own instance: functionality relations organize abstractions, governance relations reconfigure them at execution time; patterns are the recurring forms in which non-determinism is resolved. | A3, A9 | C2, C3; Section 6 | I |
| **Def. 7** Transformation of the eschatological criterion | An admitted governing event g that replaces the version of τ_a in force, a transition from regime r at K_n to r′ at K_n · g, admitted under R1; a shared criterion is transformed under evolutive consensus. | Def. 1; A3, A5, A8 | Prop. 2; Section 9.11 | I; E (9.11) |
| **Def. 8** Halt, new beginning, anticipation | A halt is an admitted event after which the regime admits no further step, its record remaining; a new beginning is the bootstrap of a successor over the inherited record; an anticipation is a criterion recorded in K but not in force. | A2, A7; calculus §4.6.5 | Prop. 1; Section 9.11 (H1) | I; E (9.11) |
| **Prop. 1** Halt, end, and migration | A halt with a higher goal G\* not established is in 𝔓 for G\*; it is a migration if E^gov(K_n, r, G\*) holds and an end otherwise. Proved. | A6, A7; Def. 8 | Def. 9; Section 8.2; Table 2 | I; E (9.11) |
| **Def. 9** Creative execution | An execution is a creative process within a purpose if (i) it contains admitted governing events, (ii) none makes G\* False, and (iii) after each, G is True or reachable again; a halt is admitted only as a migration. | Defs. 3, 4; Prop. 1 | Section 8; Table 2 | I |
| **C1** Creative process | New configurations, primarily of criteria, arise as admitted governing events derived from the preceding record. | Def. 4 | Section 6 | I (postulate) |
| **C2** Architecture of creation | Governance relations act on functionality relations only through admitted events. | Def. 6; A3 | Section 6 | I (postulate) |
| **C3** Architecture patterns | Creative executions resolve non-determinism in recurring, recorded forms. | Def. 6; ZTES Cor. 13 | Sections 6.2, 6.4 | I (postulate) |
| **Prop. 2** Four roles of governed restoration | Restoration as a correction needs an admitted diagnosis, a compensating change, a governing event admitted under the authority in force, and a continuation that establishes the goal; under a shared criterion τ_Q, every member of Q evaluates over the same prefix. Proved. | A7, A8; Def. 7 | Sections 8.4, 8.5, 9.11 | I; E (9.11) |
| **Def. 10** Evolvability, Levels I–III | The capacity to revise an executable rule, or the procedure that produces it, on the basis of recorded experience; a level classifies an admitted revision. | ZTES Cor. 11 | Sections 9.2–9.8 | I; E (9.2–9.10) |
| **Prop. 3** | The closing scene alone cannot determine the learned continuation rule of the example. Proved. | Seobe I | Section 9.4 | I; E (9.4) |
| **Lemma 1** Recovery of the repertoire | Complete outputs agree for every priority order if and only if the repertoires are equal. Proved. | executor of Section 9.4 | Sections 9.7–9.10 | I; E (Table 4) |
| **Cor. 1** Worst-case number of priority tests | Identifying an unrestricted repertoire exactly needs all n! orders, 24 here, even adaptively. Proved. | Lemma 1 | Section 9.7 | I |
| **Synergy of a configuration** | A KPI abstraction over the execution profile: Harsanyi dividends and the interaction index of Grabisch and Roubens over coalition values computed from K. | Harsanyi 1963; Grabisch and Roubens 1999; calculus §6.4, §8.8 | Section 9.11; Table 1 | A; E (9.11) |

## 3. Readings of the scenario (Sections 5–8)

| Concept | Section | Formal anchor | Status |
|---|---|---|---|
| Dert; teaching by the community | 7.2, 7.3 | the part of a criterion whose evaluation depends on a lineage outside the initial horizon of every specification; it enters only by a governing event that extends the horizon (calculus §6.3, §6.5); an external guardrail cannot close it (OEE Thm. 1) | R |
| Rakija, play, logos | 7.2 | medium of an inherited criterion; freedom before a criterion; the capacity to state and argue a criterion | R |
| Relations: learning from the community, regulation, recording, communion, metanoia | 7.3 | Defs. 6, 7; calculus Cor. 9 | R |
| Evolutionary processes, including migration | 7.4 | A9; Prop. 1 | R |
| Regulation: the ancient chorus and the Romani orchestra | 6.4, 8.5 | Lamport ordering and resolution before commitment (ZTES Axiom 2, Cor. 13); fairness excludes 𝔚 (calculus Cor. 8) | R |
| Transformer as a proposing component | 2.6 | candidate generator outside Axiom 0 (OEE §5.2, §9.1) | R |
| Observability; prejudice | 8.3 | deterministic replay (ZTES Thm. 5); projection loss (OEE Lemma 2); Pending and Not Yet | R; E (9.4–9.10) |
| Passage; K outlives the process | 8.4 | historical persistence (ZTES Axioms 1, 7); Def. 8 | R; E (9.11) |
| Aspasia's quadrangle | 8.4, 8.5, 9.11 | Prop. 2; consent as an event admitted under the criterion of its giver, the conjunctive approach to permission structures (Gilles et al. 1992); presence as recorded arrivals and departures (Latapy et al. 2018) | R; E (9.11) |
| Circle dance | 7.4, 8.5 | correct infinite execution 𝔒 and fair halt (calculus Thm. 4, Cor. 8) | R; illustrated in ZTES Minimal 0.1.4 |
| The whole scenario, figure by figure | Table 2 | Defs. 3, 9; outcome classes | R |

## 4. The pattern of Aspasia's quadrangle (proposed for version 7.5, Section 6.5)

| Concept | Statement in brief | Rests on | Status |
|---|---|---|---|
| **P1** The pattern 𝒜 = (Σ_𝒜, ρ_𝒜) | Four roles carried by lineages of holders; a transformation of the shared criterion is admitted only on a prefix on which the four streams of presence coincide and each has evaluated it | Defs. 6, 7; C3; Prop. 2 | I (proposed); S (E1, Z1–Z5) |
| **P2** Window | The longest segment on which the four coincide and at least one transformation is admitted | P1 | I (proposed); S (Z1) |
| **P3** Golden age 𝒵 | The recurrence of ρ_𝒜: a chain of windows linked by recorded anticipations and competent successors; internal migrations; the final halt by Prop. 1 | Def. 8; Prop. 1; C3 | I (proposed); S (Z2–Z5) |
| **P4** Chapter, enablement, synergy of the process | A transformation opens a chapter that enables pair works by a content rule; v(S) from runs of coalitions; m(M) and η = m(M)/v(M) | Synergy of a configuration; Section 9.11 | I (proposed); S (Z3–Z5) |
| **Proposition (boundary case)** | If no work carries value outside an open chapter, v(S) = 0 for S ≠ M and η = 1 in every run | P1, P4; S1 | I (proposed); proved; S (Z3–Z5) |
| Transmission through work; succession from a pool; a community that renews itself | Mechanisms that make competence and succession products of the pattern | P1; reading of Section 7.2 (teaching by the community) | I (proposed); S (Z3–Z5) |

## 5. The pattern of migrations (proposed for version 7.5, Section 6.5.1)

| Concept | Statement in brief | Rests on | Status |
|---|---|---|---|
| **M1** Admission as a migration into history | A candidate passes from proposal into the record, is never withdrawn and can be derived again; refusal is its end | Axioms 0 and 1; R2; Def. 8 | I (proposed) |
| **M2** The hierarchy of migrations | Event, regime, process, lineage; a higher level is composed of lower ones; the anticipated criterion migrates twice | Defs. 7, 8, 9; Prop. 1 | I (proposed) |
| **M3–M5** Read set, witness set, inherited record, skeleton | What the checks of R2 read; a set closed under it; gapped replay; the coordinates of all events and the hash of the last | R2; ZTES Minimal `replay.py` | I (proposed); S (S-A) |
| **M6** Identity through migration | A successor preserves its predecessor's identity with respect to a target if it can verify the target's grounds | M3–M5 | I (proposed); S (S-A) |
| **Proposition M1, Corollary M2** | A witness set suffices; with the skeleton, the payloads of its specifications and observations suffice, the rest is recomputed | M3–M5; D1; R2 | I (proposed); proved; S (S-A) |
| **M7** Migration as an evolutionary pattern | The policy of migration is recorded and inherited; an end cuts the lineage | M2; Prop. 1; Def. 7 | I (proposed); S-B planned |

## 6. Where the executed concepts are checked

| Subsection | Evidence | Check |
|---|---|---|
| 9.2–9.10 (Seobe I–IV) | [`examples/migrations/`](../online-resource-1/examples/migrations/) | `python check_table4.py` |
| 9.11 (Seobe V) | [`examples/criterion/`](../online-resource-1/examples/criterion/), design in [`DESIGN.md`](../online-resource-1/examples/criterion/DESIGN.md) | `python check_table5.py` |

Both checks run offline from `online-resource-1/`; the programs that re-execute every condition are
listed in [its guide](../online-resource-1/README.md).
