# S-A: what a successor must inherit

*Registered design. The registration is the last commit that changes this file before the first run
of S-A. Changes after that point are listed under Amendments with their dates, and outcomes that
differ from a prediction are reported as deviations.*

## Question

Section 9.10 of the paper leaves open how much of the record a successor must inherit to verify
the grounds for a rule after the original observations are gone. The pattern of migrations
([`theory/migrations.md`](../../theory/migrations.md)) gives an answer:

- **Proposition M1:** a witness set, closed under what the checks of R2 read, is enough.
- **Corollary M2:** with the skeleton of the record, the payloads of the specifications and
  observations in a witness set are enough; everything derived can be computed again.

S-A checks the proposition and the corollary on the executable instance itself. It compares them
with the inheritances a successor might otherwise receive:

- the whole record;
- its most recent part;
- the outcome alone;
- the anticipation alone.

S-A also asks what a successor that has no skeleton would wrongly accept.

S-A checks the pattern, not Athens or Pirot. The scores are the constructed scores of Seobe I–IV.

## Corpus

- **The traces.** All 39 stored traces of Seobe I–IV in `online-resource-1/examples/migrations/`:
  - `results/` (4);
  - `selection/results/` (19);
  - `synthesis/results/` (16).
- **Integrity.** Each trace is checked against `online-resource-1/SHA256SUMS.txt` before use and
  read only. `online-resource-1/` is not changed.
- **The route of a trace** is read from the record. It is decided by the event that admitted the
  chapter ontology in force at the seal:
  - **initial:** a specification event (no revision was admitted);
  - **supplied:** an execution of `learn` under learn ontology version 1;
  - **selected:** an execution of `learn` whose ontology was carried by `choose`;
  - **constructed:** an execution of `learn` whose ontology was carried by `invent`.

## Targets

- **T1, the rule:** the event that admitted the chapter ontology in force at the seal event.
- **T2, the opening:** the seal event, which carries the inherited entry and the order played.

## Inheritances

N is the number of events of the trace.

| Inheritance | S |
|---|---|
| full | all N events |
| suffix-k | the last k events, k = 1, …, N |
| outcome | {T1, T2}: the rule as admitted and the opening, without their grounds |
| anticipation | {the execution of `speech`}: John's entry alone |
| witness | W\*(t), a minimum witness set for the target |
| evidence | the skeleton Σ and the payloads of W\*_E(t); the derived payloads of W\*(t) are recomputed |

**Part B, minimality:**

- the witness inheritance with any one event removed;
- the evidence inheritance with any one payload removed.

**Part C, random loss:**

- each event is kept independently with probability q ∈ {0.5, 0.7, 0.8, 0.9, 0.95, 0.99};
- 10,000 inheritances per trace and q for the oracle;
- the first 300 of the same inheritances, with the same seeds, for ZTES.

When more than one minimum witness set exists, W\*(t) is the first in a fixed order: alternative
reads are resolved by enumerating candidates in record order. The number of minimum sets is
reported.

## Instruments

**The oracle (`oracle.py`).**
- It uses the standard library only and does not import ZTES.
- **Read sets.** It computes read sets from the coordinates and from the binding declarations of
  the specification payloads (M3).
- **Witness sets.** It computes minimum witness sets by enumerating the alternative reads that the
  mandatory closure leaves open.
- **Structural verifiability.** V(S, t) holds when some witness set for t lies in S.
- **Outputs.** It computes the outputs of the rule under the 24 priority orders from the repertoire
  stated in the record:
  - for the supplied and selected routes, the linear extensions of the precedence pairs in the
    payload of `learn`;
  - for the constructed route, the learned words;
  - for the initial rule, the last score.

  The executor is that of Section 9.4.

**ZTES (`verify.py`).** It runs on the copy of ZTES Minimal 0.1.4 in `online-resource-1/vendor/`.
It has three verifiers:
- **The skeleton verifier.**
  - From Σ and S, it follows the reads of t with ZTES's own binding declarations, loading
    specifications only from S.
  - It rejects as soon as a read that Σ shows to exist is missing from S.
  - Otherwise it runs gapped replay of the closure: the checks of `substrate/replay.py` except the
    position and the hash link.
- **The naive verifier.**
  - It follows the reads over S alone, without Σ, and runs gapped replay.
  - It accepts if the target is in S and every event it reaches passes.
- **Recomputation**, for the evidence inheritance.
  - It computes the derived payloads of the closure again in record order with `realize` and
    `carry`.
  - It authenticates each recomputed event by the hash links of Σ, then runs the skeleton verifier.

The outputs of the rule are evaluated with ZTES's language on the chapter ontology obtained from S,
directly or by recomputation.

**Agreement.**
- The oracle's V and the skeleton verifier must agree on every inheritance in Parts A, B and C.
- The outputs must be identical.
- The naive verifier is not expected to agree. Its accepted inheritances that the oracle rejects are
  false acceptances (H6).

## Hypotheses

**H0, reproduction.**
- With the full inheritance, gapped replay passes for every event of all 39 traces, as ZTES's
  `verify` does.
- The outputs of the rule under the 24 priorities agree between ZTES and the oracle, and the output
  at the recorded priority equals the order recorded at the seal.
- For histories A and B the outputs reproduce Table 4 of the paper:
  - 6, 6, 6 and 4 distinct scores for the supplied, selected, shortest and smallest routes;
  - 0, 0 and 8 differences of 24 against the supplied route.

**H1, outputs without grounds.**
- In every trace with a revised rule, the outcome inheritance gives the 24 outputs of the rule. The
  revised rules read only the priority and the actions already played.
- In the traces with the initial rule it does not. The initial rule repeats the last score, so it
  reads the epilogue: a rule that reads history cannot even be executed without part of its
  grounds.
- It verifies neither target in any trace.

**H2, the anticipation alone.**
- The anticipation inheritance verifies neither target in any trace.
- It does not verify even the admission of the entry, because the criterion of `speech` reads the
  scores.

**H3, recency.**
- The least k for which suffix-k verifies t is k\* = N − m, where m is the largest earliest position
  over the witness sets of t.
- For T2 in every trace, and for T1 in every trace with a revised rule, m = 1: the criterion of
  `scene`, the first event after the genesis, is in every witness set.
- So k\* = N − 1. A recency truncation verifies these grounds only if it drops nothing but the
  genesis.

**H4, witness sets.**
- (a) W\*(t) verifies its target in every trace and for both targets, under both instruments.
- (b) Removing any one event of W\*(t) makes the target unverifiable, under the oracle and under the
  skeleton verifier.
- (c) For T1 within each of histories A and B, |W\*| is smallest for the supplied route, larger for
  the selected route, and largest for the constructed route.
- (d) |W\*(T1)| < N − 1 in every trace: a minimum witness set for the rule is strictly smaller than
  the least sufficient suffix.
- (e) For T2 in every trace with a revised rule, |W\*(T2)| = N − 1: the opening reads every event
  after the genesis, directly or transitively. In traces with the initial rule, |W\*(T2)| < N − 1:
  the events of the revision that was not admitted, its specifications included, lie outside it.

**H5, evidence.**
- The skeleton and the payloads of W\*_E(t) verify t in every trace and for both targets.
  Recomputation reproduces every derived payload of W\*(t), and each matches its hash link.
- Removing any one payload of W\*_E(t) makes the target unverifiable.
- The number of payloads inherited is reported against |W\*(t)| and N.

**H6, without the skeleton (exploratory).** The false acceptances of the naive verifier in Parts B
and C are reported without a prediction.

**H7, random loss.**
- In Part C the oracle and the skeleton verifier agree on every one of the shared inheritances.
- The estimated probability that t is verifiable is at least q^{|W\*(t)|}, within sampling error. It
  is reported for every trace, target and q.

## Reported quantities

**Per trace and target:**
- N;
- the route;
- |W\*(t)|, the number of minimum witness sets, and the composition of W\*(t): specifications,
  observations, derived events;
- the positions in W\*(t);
- k\*;
- the payloads and bytes inherited by each inheritance.

**Per inheritance:** the verdicts of the oracle, the skeleton verifier and the naive verifier, and
the outputs.

**Part C:** the frequencies of each verdict.

## Checks

- `check_sa.py` recomputes everything that the oracle computes from the stored traces and compares
  it with `results/`. It needs no packages and runs on Python 3.10 and 3.13.
- `run.py` executes ZTES again and compares with the stored results.

## Amendments

None yet.
