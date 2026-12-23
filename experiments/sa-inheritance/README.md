# S-A: what a successor must inherit (preliminary)

Section 9.10 of the paper leaves open how much of the record a successor must inherit to verify
the grounds for a rule after the original observations are gone.

The pattern of migrations ([`theory/migrations.md`](../../theory/migrations.md)) answers it
deductively:
- **Proposition M1:** a witness set suffices. A witness set is closed under what the checks of R2
  read.
- **Corollary M2:** with the skeleton of the record (the coordinates of all events and the hash of
  the last), the payloads of the specifications and observations in a witness set suffice. Every
  derived payload can be computed again and authenticated by the hash links.

S-A checks both on the executable instance itself: the 39 stored traces of Seobe I–IV in Online
Resource 1. The traces are read only, after their digests are checked. It compares the witness set
and the evidence with the inheritances a successor might otherwise receive:
- the whole record;
- its most recent part;
- the outcome alone;
- the anticipation alone.

S-A also asks what a successor without the skeleton would wrongly accept.

The design was registered before the first run and is in [DESIGN.md](DESIGN.md).

**What was run:**

- **The oracle** (plain Python; it does not import ZTES):
  - read sets, minimum witness sets and structural verifiability for two targets in every trace;
  - **T1, the rule:** the event that admitted the chapter ontology in force;
  - **T2, the opening:** the seal, with the inherited entry;
  - every inheritance of Part A;
  - every single deletion of Part B;
  - 10,000 random inheritances per trace and per q in Part C.
- **ZTES Minimal 0.1.4**, the copy in `online-resource-1/vendor`:
  - **gapped replay**, the checks of `replay.py` except the position and the hash link, which need
    the whole chain;
  - **a verifier with the skeleton:** it follows the reads of the target and rejects a read that
    the skeleton shows to exist when it is missing;
  - **a naive verifier without it;**
  - **recomputation** of the derived payloads, for the evidence inheritance;
  - in Part C, the first 300 of the oracle's random inheritances for each trace and q, with the same
    seeds: 140,400 verdicts.
- **Agreement.** The oracle and the verifier with the skeleton agree on every inheritance in Parts
  A, B and C, and on every output of every rule.

## Predictions

| | Prediction | Outcome |
|---|---|---|
| S-A-H0 | the full record replays without error; the rules' outputs agree between ZTES and the oracle and reproduce Table 4 | holds: 39 of 39 traces; Table 4 as in the paper: 6, 6, 6 and 4 scores, 0, 0 and 8 differences of 24, in A and B |
| S-A-H1 | the outcome alone gives the outputs of every revised rule, but not of the initial rule, which reads the epilogue; it verifies neither target | holds in all 39 traces |
| S-A-H2 | the anticipation alone verifies neither target, not even the admission of the entry | holds in all 39 traces |
| S-A-H3 | the least sufficient suffix is k\* = N − m, and m = 1 for T2 and for every revised rule | holds; a suffix verifies these grounds only if it drops nothing but the genesis |
| S-A-H4 | the minimum witness set verifies; every event of it is needed; supplied < selected < constructed; for the rule it is smaller than any sufficient suffix; for the opening of a revised rule it is the whole record but the genesis | holds in every trace; the minimum witness set is unique in every trace |
| S-A-H5 | the skeleton and the payloads of the specifications and observations of the witness set verify; every one of those payloads is needed | holds in every trace and for both targets |
| S-A-H6 | false acceptances of the naive verifier (exploratory) | none: 0 among the suffixes, 0 in Part B, 0 of 140,400 in Part C |
| S-A-H7 | random loss: the instruments agree, and P(verifiable) ≥ q^{\|W\*\|} | holds; P equals q^{\|W\*\|} within sampling error |

## First observations

**What a successor must inherit.** This answers Section 9.10 for Seobe I–IV.

| Route | N | \|W\*\| for the rule | of it: specifications, observations, derived | Least sufficient suffix |
|---|---|---|---|---|
| initial rule | 26–38 | 2 | 2, 0, 0 | N − 6 |
| supplied (precedence) | 27 | 16 | 10, 4, 2 | N − 1 |
| selected | 36 | 25 | 16, 4, 5 | N − 1 |
| constructed | 39 | 28 | 18, 4, 6 | N − 1 |

- **What to inherit.** A successor must inherit:
  - the specifications that the derivation of the rule read;
  - the observations it read: the three scores and John's entry;
  - the skeleton.
- **What need not be inherited.** The derived events can be computed again: two for the supplied
  rule, five for the selected and six for the constructed.
- **The minimum witness set is unique in every trace.**
- **Nothing less verifies.** Every single deletion from the witness set, and every single payload
  removed from the evidence, makes the rule unverifiable.

**Most of the grounds are specifications.**
- **Size of the evidence.** Measured in bytes of payload, against the whole record (history A), the
  evidence for the rule is:
  - 76 % for the supplied route (9,008 of 11,907);
  - 85 % for the constructed route (30,124 of 35,582);
  - 88 % for the selected route (40,442 of 46,201).
- **What recomputation saves:** little here. The skeleton costs 6.3–9.9 kB.
- **Where the grounds of a rule lie:** in this instance mostly in the programs that admitted and
  derived it, and only a little in the data. This follows from Axiom 0 and R1: every rule enters
  the record as an admitted event.

**Recency is the wrong criterion of inheritance.**
- **The grounds include the oldest events:** the criterion of the scenes, at position 1, is in every
  witness set of a revised rule.
- **So no truncation to the most recent events verifies a rule** unless it drops nothing but the
  genesis. For the supplied rule, k\* = 26 of 27 events against a witness set of 16.
- **The minimum inheritance is not a suffix of the record.** It is a set of events scattered through
  it.

**The outcome and the anticipation do not carry their grounds.**
- **The outcome alone:**
  - the rule as admitted, together with the opening, reproduces every output of a revised rule
    (Lemma 1), and verifies nothing;
  - the initial rule repeats the last score, so it cannot even be executed without part of its
    grounds.
- **John's entry alone** cannot verify even its own admission, because the criterion of `speech`
  reads the scores.
- **The entry is in the grounds of every rule:** each witness set contains it, because the rule is
  learned after the epilogue that records it.

**Verification is fragile under random loss.**
- **The formula.** Each witness set is unique, so the probability that the rule is verifiable when
  each event is kept with probability q is q^{|W\*|}:

| q | initial (\|W\*\| = 2) | supplied (16) | selected (25) | constructed (28) |
|---|---|---|---|---|
| 0.9 | 0.81 | 0.19 | 0.07 | 0.05 |
| 0.95 | 0.90 | 0.44 | 0.28 | 0.24 |
| 0.99 | 0.98 | 0.85 | 0.78 | 0.75 |

  The frequencies observed in Part C agree with these values within sampling error, for every trace.

- **In words.** With 10 % of the record lost at random, fewer than one successor in five can verify
  a revised rule.
- **The richer the route by which a rule was obtained, the more fragile its grounds:** selection
  and construction leave more witnesses than direct learning.
- **Consequence for S-B:** a lineage needs inheritance that keeps the witness set, not a share of
  the record.

**No false acceptance without the skeleton, in this instance.**
- **What was observed.** The naive verifier never accepted grounds that were incomplete. Every
  missing piece of evidence changed a judged or derived value, so gapped replay failed.
- **The reason:**
  - the criteria of Seobe re-check what they read: the position of each episode, the support of
    every pair over all scores, the completeness of the opening;
  - this makes the record check itself.
- **The limit of the claim.** This is a property of these criteria, not of the substrate. The
  Remark to Proposition M1 shows why a verifier needs the skeleton in general: an `all` over a
  shorter list is still a list.

## Reading

- **Within the pattern of migrations**, S-A answers the question of identity through migration (M6)
  for one executable instance. The successor preserves the identity of its predecessor with respect
  to the rule exactly when it inherits a witness set, or the skeleton and the evidence of one.
- **Of the inheritances a successor might naturally receive**, two fail completely: the most recent
  events, and the outcome with the anticipation.
- **What S-B asks next** is what happens over many generations, when what is inherited is itself a
  policy that can change.

## Checks

```
python experiments/sa-inheritance/check_sa.py            # offline, about 1 min on two cores, no packages
python -B -X utf8 experiments/sa-inheritance/run.py      # ZTES again (the copy in online-resource-1/vendor), about 10 min
```

`check_sa.py` does the following:
- verifies the digests of the traces and of the results;
- recomputes everything that the oracle computes, Part C included;
- recomputes the verdicts of the hypotheses and the agreement of the instruments from the stored
  ZTES results.

It passes on Python 3.10 and 3.13. `run.py` executes ZTES again and compares every result with the
stored ones.

## Files

| File | Contents |
|---|---|
| `corpus.py` | the 39 traces with their digests; the random inheritances and their seeds; the executor of Section 9.4 |
| `oracle.py` | read sets, witness sets, verifiability, outputs from the repertoire stated in the record |
| `verify.py` | gapped replay on ZTES, the verifiers with and without the skeleton, recomputation, the outputs of a rule evaluated in ZTES's language |
| `hypotheses.py` | the verdicts of the registered hypotheses and the agreement of the instruments |
| `run.py`, `check_sa.py` | the driver and the offline check |
| `results/` | `oracle.json`, `ztes.json`, `partc.json`, `summary.json` and their digests |
