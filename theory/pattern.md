# The pattern of Aspasia's quadrangle

This document collects in one place the pattern that the studies Z1–Z5 define and check. It is
proposed for version 7.5 of the paper, as a new Section 6.5, and is not part of manuscript
version 7.4. It changes when the paper or the studies change.

## Order of derivation

The paper derives the pattern deductively, from the general formal pattern to its application, and
not the other way round:

1. **The pattern at the level of the calculus.**
   - Aspasia's quadrangle and the process it generates, the golden age 𝒵, are defined as a pure
     formal pattern of the architecture of creation (Definition 6, Postulate C3).
   - The pattern has its ontology Σ_𝒜, its eschatological criteria 𝒢_𝒵 and its properties S1–S5.
   - The definition is independent of any historical or scenic story. It is a boundary case.
2. **Checking the properties in an abstract simulation** ([Z1–Z5](../experiments/README.md)).
   - These are checks of the pattern itself, not simulations of Athens or of Pirot.
   - They ask under which conditions the pattern produces the properties that make it a golden age:
     continuity, the value of the transformation, and the capacity of the coordinator.
3. **Application.**
   - The pattern becomes an instrument of analysis in Sections 8.4–8.5.
   - It is instantiated in Seobe V (Section 9.11), where Pirot and AI enter as parameters.

## Definitions

**P1. The pattern 𝒜 = (Σ_𝒜, ρ_𝒜).**

- **Σ_𝒜 = (M, C, E)**, with M = {T, P, F, I}: the creator, the political authority, the
  philosophical authority and the instrument.
  - The four are roles (authorities), not persons.
  - Each role is carried by a lineage of holders. Its presence and competence are a stream of
    recorded events: arrivals, departures, competence.
  - Competences are exclusive at the level of roles.
- **Functionality relations:** consent (P, F and I on the creator's proposal), verification (F),
  execution (I), recording and regulation.
- **Governance relations:** the creator's governing events (Definition 7), with the two tools that
  Definition 7 names:
  - a change of horizon, here foresight;
  - a change of ontology, here preparation, the pair works as conditions of the transformation.
- **ρ_𝒜, the form of resolution (Postulate C3).**
  - A governing event that transforms the shared criterion τ_Q is admitted only on a prefix on which
    the four streams coincide: all four are present and competent, and each has evaluated it.
  - This is evolutive consensus with the conjunctive permission structure (Proposition 2; Gilles et
    al. 1992).

**P2. Window.** The longest segment of the record on which the four streams coincide and in which at
least one transformation is admitted. Its founding is the first.

**P3. The golden age 𝒵.** The recurrence of ρ_𝒜 in the record (Postulate C3).

- **Chain.** 𝒵 is a chain of windows W₁, …, W_n. Each W_{k+1} opens with a new beginning
  (Definition 8) from an anticipation recorded in W_k, carried by a competent configuration of
  successors.
- **Internal migration.** Each passage W_k → W_{k+1} is a migration within the process.
- **Duration.** From the founding of W₁ to the end of W_n.
- **Halt.** The end of W_n. Proposition 1 classifies it:
  - an **end**, if no anticipation is recorded;
  - an **open halt**, if an anticipation is recorded but E^gov is not realized, so G\*\* remains
    Not Yet.
- **Migration of the golden age as a whole** is a new process 𝒵′ over the inherited record
  (Definition 8).

**P4. Chapter, enablement and the synergy of the process.**

- **Chapter.** A completed transformation opens a chapter.
- **Content rule K.** It says which pair works a chapter enables:
  - **K1:** one work of each pair kind;
  - **K2:** every pair work after the founding;
  - **K3:** one of each kind within 10 ticks of the opening.
- **Value of a run:** v = ¼ · (transformations + enabled pair works + ε · unenabled pair works).
- **The game of the process.**
  - v(S) is the value of the run in which only the lineages of S take part, as in Section 9.11.
  - The dividends m(S) are obtained by Möbius inversion (Harsanyi 1963).
  - m(M) is the value that only the full quadrangle yields, and η = m(M)/v(M).
- **The boundary case** is η = 1: every coordinate except the highest vanishes, as in Section 9.11.

## Mechanisms of continuity

| Condition | Mechanism | Study |
|---|---|---|
| Competence | Transmission through work: a successor is competent if his predecessor was competent and took part, during his term, in a completed work with the creator (or, with probability κ₀, without it). | Z3 |
| Succession | An exogenous stream (π₀), then a shared pool of candidates. The pool is filled in two ways: <br>• by the creator's teaching with the community ({T, P}, 3 ticks);<br>• by a community that renews itself: one candidate for every c ticks of competent presence of P, while the pool holds fewer than 3. | Z4, Z5 |
| Anticipation | Recorded at the end of every completed transformation (A). | Z1 |

## Eschatological criteria 𝒢_𝒵

| Goal | Statement |
|---|---|
| G_osnivanje (founding) | the first transformation under evolutive consensus |
| G_dela (works) | after the founding, works are admitted under τ_𝒜 |
| G_sinergija (synergy) | the dividend of the configuration of each admitted work is positive; this is a condition of admission, and it does not by itself distinguish a golden age |
| G_koncentracija (concentration) | η close to 1: the process stays near the boundary case; a measure of the process (KPI) |
| G_istorija, G_smisao, G_obnova (history, meaning, renewal) | as in the specification |
| G_trajanje (duration) | the process is not in 𝔚; duration is measured by the chain (P3) |
| G_seoba (migration) | internal migrations sustain 𝒵; the final halt is classified by Proposition 1 |

The purpose has two levels:
- **G\*_r:** the maximum of synergy within the regime;
- **G\*\*:** an end beyond the process.

## Properties and their status

| | Property | Status |
|---|---|---|
| **S1** | No transformation without a prefix on which all four are present and competent. | Proved (Proposition 2, ρ_𝒜); holds in every run of E1 and Z1–Z5 |
| **S2a** | The dividend of a work lies on the configuration of its goal, by roles and not by persons. | Proved for a single event; holds in Z1–Z3. Two lineages of one role are substitutes, with negative person-level dividends in 93 % of runs ([Z3-H7](../experiments/z3-validation/README.md)) |
| **S2b** | Concentration of synergy on the full configuration. | **Proposition (proposed):** see below. Otherwise conditional on ε, on the content of the chapter and on continuity ([Z3](../experiments/z3-validation/README.md)–[Z5](../experiments/z5-community/README.md)) |
| **S3a** | A window lies within one interval of co-presence and is closed by the first divergence. | Proved; holds in Z1 and Z2 |
| **S3b** | A golden age of decades exists only as a chain, with continuity and anticipation. | Registered and checked in Z3–Z5. The ordering holds at all 33 sensitivity points; in Z5 the mechanisms of the pattern produce it |
| **S4** | Class of the halt: an end or an open halt; migration as a new process. | Proposition 1; holds in Z1 and Z2 |
| **S5** | Rarity of continuation. | Conditional: rare when a lineage is imperfect or the community renews itself slowly; capacity, redundancy and fast renewal weaken it (Z1–Z5) |

**Proposition (the boundary case).** Let every work that carries value require an open chapter
(ε = 0), under any content rule K.

- **Statement.** v(S) = 0 for every coalition S ≠ M, and m(M) = v(M), that is, η = 1, in every run.
- **Proof.**
  1. A coalition that lacks a member of M cannot admit a transformation (S1).
  2. So it never opens a chapter, and none of its works carries value.
  3. Hence v(S) = 0 for every S ≠ M.
  4. All dividends except m(M) therefore vanish, and m(M) = v(M). ∎
- **Check.** It holds in every run of Z3, Z4 and Z5, under K1, K2 and K3.

## Findings of the studies

Each finding is marked:
- **rule**: it follows from the rules;
- **robust**: an ordering that holds at all sensitivity points;
- **level**: a value that depends on the fixed numbers of the model.

| Finding | Mark | Study |
|---|---|---|
| The creator is necessary (the largest Shapley share in every run) but not sufficient. | rule | Z1–Z3 |
| Continuity is needed for a golden age of decades: P(≥ 50 years) 0.59–0.81 under full continuity, ≤ 0.02 otherwise, 0 without anticipation. | robust; levels from Z2 | Z2, Z3 |
| Under equal weights no policy, not even the best one after the fact, buys concentration without giving up value. | rule for the bound; levels | Z3 |
| Foresight raises the share of the quadrangle; preparation raises the total synergy. | robust | Z2, Z3 |
| The share of transformations ranges from 0.13 to 0.92 with the numbers of the model. | level | Z3 |
| The creator's capacity serves the quadrangle only below a threshold ε\*: 0.36–0.71 under K1 and K3; 0.05–0.37 under K2 with full continuity. | level | Z3–Z5 |
| Transmission through work makes competence a mechanism: inheritance 93–96 %. The transformation itself transmits, so the expected tension with foresight does not appear. | level; deviation Z3-H5 | Z3 |
| The creator's teaching alone cannot sustain a golden age: ≤ 0.11 without outside succession. | level; deviation Z4-H2 | Z4 |
| A community that renews itself every 5 ticks makes the golden age self-sustaining: 93–95 % of what assured succession yields. Renewal every 10 ticks is too slow (0.07–0.10); there the creator's teaching complements it (0.29–0.46). | level | Z5 |

## What the pattern does not show

- **Nothing about history.** The pattern is a boundary case, an ideal type, and its outcomes follow
  from its rules.
- **The levels depend on fixed numbers:** the durations of works, the terms and the gaps. Only the
  orderings marked robust are claimed in general.
- **The instance** enters only in the application.

## Open for the application

1. **The community's rate of renewal in the instance:** how many candidates, and how often.
2. **What belongs to the chapter, and the value of work outside it (ε):** to be placed against ε\*.
3. **The role of AI:** instrument, record, redundancy of a role, or a new participant.
4. **The scale of time:** what a tick of the pattern is in the performance.

## References

- Filar, J. A., Petrosjan, L. A. (2000). Dynamic cooperative games. *International Game Theory
  Review*. https://doi.org/10.1142/s0219198900000044
- Gilles, R. P., Owen, G., van den Brink, R. (1992). Games with permission structures: the
  conjunctive approach. *International Journal of Game Theory* 20:277–293.
- Grimm, V. et al. (2005). Pattern-oriented modeling of agent-based complex systems: lessons from
  ecology. *Science*. https://doi.org/10.1126/science.1116681
- Harsanyi, J. C. (1963). A simplified bargaining model for the n-person cooperative game.
  *International Economic Review* 4:194–220.
