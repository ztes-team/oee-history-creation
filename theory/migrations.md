# The pattern of migrations

This document defines migrations as the basic boundary-case pattern of the paper. Its studies are S-A
(what a successor must inherit) and S-B (an evolutionary lineage). The pattern is proposed for
version 7.5 of the paper, as Section 6.5.1. It is not part of manuscript version 7.4, and it changes
when the paper or the studies change.

The authors decided the frame on 22 and 23 December 2026:

- the paper formalizes three boundary-case patterns, and no others: migrations, the circle dance
  and Aspasia's quadrangle ([pattern.md](pattern.md));
- **every admission is a migration into history, and a migration can also be an evolutionary
  pattern.**

Migrations are therefore the basic pattern:

| Pattern | Question | Clause of Definition 9 |
|---|---|---|
| Migrations | What passes into history, and what a successor inherits | (i), governing events as migrations of the regime; and its last sentence, a halt only as a migration |
| The circle dance | When an enabled migration is taken | (ii) |
| Aspasia's quadrangle | By whose consent a criterion passes into a new regime | (iii) |

## Order of derivation

As for the quadrangle ([pattern.md](pattern.md)):

1. the pattern is defined at the level of the calculus (this document);
2. its properties are proved here where they can be, and checked in abstract studies (S-A, S-B);
3. it is applied in Sections 8.4 and 9 of the paper.

## Definitions

Notation, as in Section 4.1 of the paper:

- K = e₀ e₁ … e_{N−1} is a record that satisfies R2;
- Kⁿ is its prefix of length n.

The record has three kinds of events:

- the genesis;
- specification events;
- execution events. An execution event may carry specifications (ZTES Minimal,
  `substrate/governance.py`).

**M1. Admission as a migration into history.** Under Axiom 0 an ontology proposes a candidate x from
Kₙ, the criterion in force judges it, and x is appended exactly when the judgment is true.

- **Before admission**, x exists only as a proposal on the ontological axis.
- **After admission**, x is in the record:
  - it is never withdrawn (Axiom 1);
  - it can be derived again from its prefix (R2);
  - every later proposal and judgment whose horizon contains x reads it.
- **The three parts of Definition 8 at the level of one event:**
  - halt: the candidacy ends in a final decision;
  - new beginning: execution continues over Kₙ · x;
  - anticipation: the candidate before judgment stands to its admission as an anticipation stands
    to a new beginning.
- **Refusal** leaves no trace in K (Axiom 0). It is the end of the candidate. Repeated over the same
  record, refusal is the structural source of 𝔓 that Section 4.1 calls a criterion that refuses the
  candidate.

**M2. The hierarchy of migrations.** All migrations are admissions. They differ in what passes.

| Level | What passes | From → into | End instead of migration | Anchors |
|---|---|---|---|---|
| 1 event | a candidate | proposal → history | refusal | Axioms 0 and 1, R2 |
| 2 regime | a criterion, ontology or horizon | proposal or anticipation → in force (r → r′) | a governing event that makes G\* False | Definitions 7 and 9 (i)–(ii), R1 |
| 3 process | the record of a process | domain D → D′: a halt and a new beginning over the inherited record | a halt without E^gov | Definition 8, Proposition 1 |
| 4 lineage | the core of the inheritance across generations | process → successor → … | loss of verifiability | Seobe I–IV; S-B |

- **Levels compose.** A higher level is made of lower ones. A migration of a process is a sequence
  of admissions:
  - the halt is an admitted event;
  - the anticipation is an admitted record of a criterion not in force;
  - the new beginning is an admitted governing event.
- **The anticipated criterion migrates twice:**
  - into history, when it is recorded;
  - from history into force, when the successor's first event brings it in.
- **Terminology:**
  - "migration" without qualification is a migration of a process (level 3, Proposition 1), as in
    the paper;
  - "migration into history" is an admission;
  - "migration of the regime" is an admitted governing event.

**M3. Read set and witness set.**

- **The read set ρ(n)** of an event eₙ is the set of earlier events whose presence or payload its
  checks under R2 depend on.
- **For a specification event** of abstraction a and role r, τ_root reads:
  - the events that admitted the earlier versions of (a, r), because it counts the versions;
  - for an ontology, also the event that admitted the criterion of a active in Kⁿ, because the
    ontology is bound to it.
- **For an execution event** of a, with the ontology o and criterion c named in its coordinate, ρ(n)
  contains:
  - the events that admitted o and c;
  - for every binding of o and c over lineages L:
    - with select `all`, every execution event of L before n;
    - with select `last`, the latest of them;
    - with select `exists`, one of them, if there is any (an alternative read);
  - for every specification the event carries, what τ_root reads for it. A criterion carried
    earlier in the same event needs no read.
- The other selects of ZTES Minimal (`first`, `one`, `count`, windows, filters, maps) are defined in
  the same way. The traces of Seobe I–IV use only `all`, `last` and `exists`.
- **A witness set** for a target event t is a set W of positions such that:
  - t ∈ W;
  - every mandatory read of every event of W is in W;
  - every alternative read has at least one candidate in W.
- **W\*(t)** is a witness set of minimum size. There may be more than one.
- **W_E** is the part of a witness set W that holds specification events and executions of boundary
  abstractions (observations, §5.2 of the calculus). Everything else in W is derived.

**M4. The inherited record and gapped replay.**

- **An inheritance** is a set S of positions. The inherited record K|S keeps the events of S at their
  positions and leaves the others empty.
- **Gapped replay** of eₙ on K|S applies every check of R2 except two: the position and the hash
  link, which need the whole chain. Bindings and specification lookups are evaluated on (K|S)ⁿ.

**M5. The skeleton.** Σ(K) consists of:

- the coordinates of all events;
- the hash of the last event.

It holds no payloads except the addresses that coordinates contain. It tells a verifier which events
exist, and through the hash links it authenticates any payload of K.

**M6. Identity through migration.** A successor that inherits S preserves the identity of its
predecessor with respect to a target t if the grounds of t are verifiable from S. Identity is
relative to what must remain verifiable.

**M7. Migration as an evolutionary pattern.** Studied in S-B.

- **A lineage** is a sequence of processes r₁, r₂, …. Each new beginning is a migration of a process.
- **The policy of migration** is π_k = (ι_k, the moment of the halt, the successor's criterion),
  where ι_k chooses what is inherited.
- **The policy is recorded and inherited**, so a later migration can read how earlier ones migrated.
  A governing event can change the policy (Definition 7, applied to the criterion of migration).
- **The three elements of evolution are already in iterated Axiom 0:**
  - variation: what the ontology proposes, including a successor regime;
  - selection: the criterion in force;
  - heredity: the record that remains (Axiom 1).
- **Selection among policies is built in.** An end has no successor (Proposition 1), so its policy
  is not passed on.

## Propositions

**Proposition M1 (inheritance of grounds).** If S contains a witness set W for t, then every event
of W passes gapped replay on K|S.

*Proof.* Let eₙ ∈ W.

- **(a) Specification lookups.** The versions named in the coordinate of eₙ were admitted at
  positions in ρ(n) ⊆ W ⊆ S. In K they are the latest versions of their lineages before n. Since
  S ⊆ K, they are also the latest in (K|S)ⁿ, so the checks of the active version give the same
  result.
- **(b) Bindings.**
  - With `all`, every event of the lineages before n is in S, so the list is the same.
  - With `last`, the latest event of K before n is in S, and S has none later, so the value is the
    same.
  - With `exists`, if K has such an event, a candidate is in S; if K has none, S has none.

  So every binding of o and c has the same value on (K|S)ⁿ as on Kⁿ.
- **(c) τ_root.** Every earlier version of the lineage is in S, so the count of versions agrees, and
  the active criterion agrees by (a).

Realization and judgment are deterministic (D1, R2). So every check gives on (K|S)ⁿ the result it
gives on Kⁿ, where it passes because K satisfies R2. ∎

**Remark (the converse, and why a verifier needs the skeleton).**

- If S contains no witness set for t, then t ∉ S, or some event of S that the grounds of t need
  reads over K|S a different set of events than over K.
- Verification of grounds, which means the same evidence, then fails. Gapped replay may still pass if
  the values happen to coincide: "a different derivation that could yield the same program does not
  establish its origin" (Section 9.2).
- **Without Σ** a successor cannot tell missing evidence from evidence that never existed: an `all`
  over a shorter list is still a list.
- **With Σ** it can, because Σ lists the positions of every lineage.

**Corollary M2 (what a successor must inherit).** Let W be a witness set for t. Then Σ(K) and the
payloads of W_E suffice to verify t:

- every payload of W ∖ W_E can be computed again in record order;
- every recomputed event is authenticated by the hash links of Σ;
- all of W then passes gapped replay.

*Proof.* By induction on position over W. Suppose every event of W before n is available, inherited
or recomputed.

- **If eₙ ∈ W_E**, its payload is inherited and its coordinate is in Σ.
- **Otherwise** its ontology is not a boundary ontology. Its reads lie in W ∩ [0, n), which is
  available.
  - By (a)–(c) of Proposition M1, realization on the rebuilt prefix gives the recorded candidate,
    because K satisfies R2.
  - Binding the carried specifications gives the same result.
  - So ⟨coord(eₙ), payload⟩ is the recorded event. Its address is the link that Σ records for eₙ₊₁,
    or the hash of the last event.

Proposition M1 then applies. ∎

**What cannot be recomputed:**

- the payload of a boundary event is an occurrence, not a function of the record (S1.4);
- the payload of a specification is the program itself: Σ holds only its address.

The payloads of W_E are therefore what a verifier that uses gapped replay must receive. The least
such inheritance is W_E of a witness set with the fewest specification and boundary events.

**The answer this gives to the question of Section 9.10.** A successor must inherit:

- the order of the record (Σ);
- the specifications and observations that the derivation of the rule read, transitively.

The derivations themselves can be repeated. This presumes deterministic derivations. Outputs of
external services enter the record as boundary events, and so they belong to W_E.

## Properties and status

| | Property | Status |
|---|---|---|
| SE0 | Every admission has the structure of a migration (Definition 8 at the level of one event); a refusal is an end | M1; a reading of Axioms 0–2 and R2 |
| SE1 | The halt of a process is a migration if and only if E^gov holds | Proposition 1 of the paper |
| SE2 | A migration of a process is composed of migrations of levels 1 and 2; the anticipated criterion migrates twice | M2; follows from Definition 8 and Axiom 0 |
| SE3 | The grounds of t are verifiable from S if S contains a witness set; with Σ, the payloads of W_E suffice | Proposition M1, Corollary M2; checked in S-A |
| SE4 | In a lineage whose inheritance loses part of the record, verifiability falls with the number of generations, unless the witnesses are recorded again | conditional; S-B |
| SE5 | Without fairness toward arrival, a lineage stays in 𝔚 for G\*\* | Corollary 8 of the calculus and Proposition 1; link to the circle dance |
| SE6 | When the policy of migration is inherited and can change, and an end cuts the lineage, surviving lineages approach a policy that keeps verifiability with less inheritance | hypothesis; S-B |

## Studies

- [S-A](../experiments/sa-inheritance/DESIGN.md): what a successor must inherit, on the 39 stored
  traces of Seobe I–IV.
- S-B, an evolutionary lineage: planned.
