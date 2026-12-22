# Z3: validation of the pattern of Aspasia's quadrangle (preliminary)

Z1 and Z2 found the conditional properties of the pattern: concentration of synergy, a golden age as a
chain of windows, and rarity. Z3 asks whether these findings survive four objections a reviewer would
raise:

- **A. Accounting of value.** In the boundary case of the paper (Seobe V) the actions belong to the
  chapter that a transformation opens, and synergy is a game of coalitions over executions. Z3
  computes that game, with ε the value of a work outside a chapter.
- **B. Continuity given as parameters.** Transmission of competence through work, and a second lineage
  of the philosophical authority (redundancy).
- **C. Dependence on the policy.** The best policy for every presence schedule, computed after the
  fact.
- **D. Arbitrary numbers.** Durations, terms and gaps varied at 33 points.

The design was registered before the first run and is in [DESIGN.md](DESIGN.md). Before the full run
the code was tested on a few seeds; the design was not changed after its registration.

**What was run:**

- **The oracle:**
  - Part A: 10,000 seeds for each of 8 conditions × 8 coalitions;
  - Part B: 10,000 seeds for each of 32 conditions;
  - Part C: 1,000 seeds for each of 8 conditions × 6 objectives;
  - Part D: 2,000 seeds for each of 8 conditions at 33 points.
- **ZTES:** 960 runs (640 of Part A, 320 of Part B), each passing judgment replay and full derivation
  replay.
  - In every run the record and the oracle agree on every work (length, status and enablement), the
    competent presence in every tick, and every anticipation.
  - The competence of every successor is recomputed by the criterion of the term abstraction from the
    record of works and the recorded draw.

## Predictions

| | Prediction | Outcome |
|---|---|---|
| Z3-H0 | with exogenous κ, every run equals Z2's | holds in all runs |
| Z3-H1 | at ε = 0, v(S) = 0 for every S ≠ M and m(M) = v(M) | holds in all 80,000 runs × 8 coalitions |
| Z3-H2 | at ε = 0, the value of the quadrangle m(M) is highest under full continuity (C4) | holds: 1.52–1.76 against 0.32–0.94 |
| Z3-H3 | full capacity does not lower m(M) at ε = 0 | holds: +6 % to +22 % |
| Z3-H4 | transmission through work sustains the chain better than κ = 0.5 | holds: P(≥ 50 years) 0.47–0.79 against 0.02–0.04 |
| Z3-H5 | under transmission through work, full capacity lowers the inheritance rate | **deviation**: it raises it slightly, in all four combinations |
| Z3-H6 | redundancy does not lower P(founding) or P(≥ 50 years) | holds; it raises both |
| Z3-H7 | synergy by roles, not persons: the two F lineages are substitutes | holds: a negative person-level dividend in 93 % of runs |
| Z3-H8 | the policy that maximizes Σ under equal weights has a share of transformations below 1/2 | holds: 0.00–0.02 |
| Z3-H9 | four orderings hold at every one-at-a-time point and at ≥ 90 % of the hypercube points | holds at 9 of 9 and 24 of 24 |

## First observations

**The boundary case is a theorem, and the substance is then the level.**
- When works outside a chapter have no value (ε = 0), all value is the quadrangle's in every run (η = 1).
- What distinguishes a golden age is then how much value only the four yield, m(M):
  - full continuity with anticipation (C4): 1.52 under Z1's policy, 1.76 under full capacity;
  - without anticipation (C3): 0.88–0.94;
  - with imperfect succession (C2): 0.51–0.61;
  - without succession (C1): 0.32–0.39.

**Whether Aspasia's capacity serves the quadrangle depends on enablement** (panel a).
- Under C4, full capacity raises m(M) at ε = 0 (1.52 → 1.76) and lowers it at ε = 1 (1.76 → 1.54).
- The two cross near ε = ½.
- Foresight and preparation are worth it to the quadrangle only if works outside a chapter are worth
  less than about half.

**At ε = 1 the process game is not a clean measure of concentration.**
- It credits the full configuration with more than the per-work accounting does: η 0.34–0.73, against a
  per-work share of 0.13–0.50.
- The reason is that partners substitute for one another in Aspasia's time. The dividends of pairs
  are then negative, and the full configuration gets an inclusion–exclusion residual.
- ε = 0 gives the clean reading.

**Transmission through work makes continuity a mechanism** (panel b).
- Under it, a successor inherits the competence in 93–96 % of successions at π = 1, and the golden age
  lasts at least 50 years in 47–69 % of runs (61–79 % with two F lineages). That is close to perfect
  exogenous transmission and far above κ = 0.5 (2–4 %).
- **The expected tension did not appear (Z3-H5).** Full capacity slightly raises inheritance, because
  the transformation itself involves all four roles and so transmits competence to every lineage.
- **Succession remains the exogenous bottleneck.** At π = 0.5 a golden age of 50 years stays at
  most 4 %.

**Redundancy of the philosophical authority helps throughout.**
- With two F lineages at π = κ = 1, A = yes and full capacity:
  - P(≥ 50 years) is 0.91;
  - the per-work share of transformations exceeds one half (0.62) under equal weights.
- The two lineages are substitutes, so synergy belongs to roles, not persons (as H3 of Seobe V).

**No policy buys concentration under equal weights without giving up value** (panel c).
- The best policy for Σ almost never transforms: share 0.00–0.02, Σ 5.44 at C4.
- The best policy for the number of transformations reaches a share of 0.31 at C4 with preparation.
- The heuristics have a higher share (0.49) only because they wait, at less than half the attainable
  value (2.46).
- They come close to the maximum number of transformations:
  - full capacity reaches 4.61 of 5.12;
  - foresight without preparation reaches the bound (4.06 of 4.06).

**The orderings are robust; the levels are not** (`figures/z3-sensitivity.png`).
- At all 33 points continuity lengthens the golden age, foresight raises the share, preparation raises
  Σ, and continuity raises the value of the quadrangle.
- The share of transformations at C4 with full capacity ranges from 0.13 to 0.92 across the points. It
  exceeds one half when terms are longer, gaps shorter or transformations shorter.
- Z2's finding that it stays below one half is a property of the base numbers, not of the pattern.

These are consequences of the rules of the pattern, not findings about history.

![Process synergy, continuity and the best policy](figures/z3-validation.png)

*a: value only the full quadrangle yields, m(M), against ε, for four continuity settings, with full
capacity (solid) and Z1's policy (dashed). b: probability that the golden age lasts at least 50
years at π = 1, A = yes, by transmission, with one or two F lineages (bars: full capacity; ticks:
Z1's policy). c: the best policy's frontier (λ = 0.5 to 0.99) and two heuristics, C4 with
preparation. 10,000 seeds per point in a and b, 1,000 in c.*

![Sensitivity](figures/z3-sensitivity.png)

*Share of Σ carried by transformations at C4 under Z1's policy (open) and full capacity (filled) at the
base, 8 one-at-a-time points (dark) and 24 Latin hypercube points (light); 2,000 seeds each.*

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: tick, presence, terms with transmission recomputed by their criterion, the quadrangle, the KPI abstraction `synergy` with enablement |
| `oracle.py` | Parts A–D computed directly, without ZTES; Z2's oracle for the reproduction check; the verdicts |
| `run.py` | Everything again, ZTES included, compared with `results/` |
| `check_z3.py` | Offline check: digests, the oracle for every stored ZTES run, every part and every verdict, the representative records |
| `figures.py` | The two figures |
| `results/` | `summary.json`, two representative records, `SHA256SUMS.txt` |

```
python experiments/z3-validation/check_z3.py              # offline, about 5 min on two cores, no packages
python -B -X utf8 experiments/z3-validation/run.py        # everything again, about 5 min
```
