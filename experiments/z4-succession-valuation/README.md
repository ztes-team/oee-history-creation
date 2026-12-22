# Z4: succession as a mechanism, and the valuation of the chapter (preliminary)

After Z3 two things in the pattern of Aspasia's quadrangle were still given from outside:

- **Succession:** whether a holder has a successor at all (π).
- **The valuation of the chapter:** what a chapter contains, and how much a work outside it is worth
  (ε).

Z4 makes succession a mechanism. Aspasia teaches with the community (a work of T and P, 3 ticks), and
each completed teaching adds a candidate to a pool. When the exogenous stream of successors ends, a
departing holder is succeeded by a candidate from the pool. Competence still passes through work, as
in Z3.

Z4 then locates, for three rules of what a chapter contains, the threshold ε\* below which Aspasia's
capacity serves the quadrangle. The three rules are:

- **K1:** one work of each pair kind (Z3);
- **K2:** broad, every pair work after the founding;
- **K3:** narrow, one of each kind within 10 ticks of the chapter's opening.

The design was registered before the first run and is in [DESIGN.md](DESIGN.md).

**Amendment 1** was made before the full run, after a smoke test of 400 seeds:
- with π₀ = 0 neither registered teaching policy sustained a long golden age;
- a fourth policy, **need-first** (teaching before the transformation when the pool is short), was
  added as exploratory;
- the registered hypotheses were not changed.

**What was run:**

- **The oracle:** 10,000 seeds for each of 32 conditions, every coalition containing T (8 per seed).
- **ZTES:** 380 runs, each passing both replays and agreeing with the oracle on:
  - every work and every term;
  - the competent presence in every tick;
  - every use of the pool;
  - the enablement under K1.
- **The pool is read from the record:** the criterion of a term filled from the pool requires a
  candidate there (completed teachings minus terms already filled from it).

## Predictions

| | Prediction | Outcome |
|---|---|---|
| Z4-H0 | without teaching, every run equals Z3's | holds in all 40,000 runs |
| Z4-H1 | at ε = 0, under K1, K2 and K3, all value is the quadrangle's | holds in every run |
| Z4-H2 | with no exogenous succession (π₀ = 0), need-based teaching gives more golden ages of ≥ 50 years than π₀ = 0.5 without teaching | **deviation**: 0.000 against 0.013–0.017 |
| Z4-H3 | with π₀ = 0, teaching raises Σ and the value of the quadrangle | holds (Σ 1.2 → 1.6–1.8) |
| Z4-H4 | with π₀ = 1, teaching that is not needed lowers Σ | holds (2.9 → 2.5–2.6 under Z1's policy) |
| Z4-H5 | at ε = 0 full capacity does not lower the value of the quadrangle under any content rule | holds in all settings |

## First observations

**Aspasia's teaching alone cannot sustain a golden age** (panel a). With no exogenous succession
(π₀ = 0):
- a golden age of at least 50 years appears in none of the runs under the two registered policies;
- under need-first it appears in 5–11 %, with about five successions from the pool per run;
- the reason lies in the rules: Aspasia transforms whenever the four are together, and holders' terms
  run out during the windows;
- teaching itself needs the community (P), so the community's own succession depends on teaching too.

**With partial succession, teaching turns a short golden age into one of decades.** At π₀ = 0.5:
- P(≥ 50 years) rises from 0.01–0.02 without teaching to 0.15–0.16 with a reserve of candidates;
- under need-first it rises to 0.20–0.34, with a median duration of 41–48 years.

**When succession is assured, teaching is a cost.**
- At π₀ = 1 every teaching policy lowers Σ.
- Need-first also lowers the probability of a long golden age (0.69 → 0.59 with full capacity),
  because it interrupts transformations.

**The threshold ε\* depends on what the chapter contains** (panel c).
- Under K1 and K3, capacity serves the quadrangle when works outside a chapter are worth less than
  0.36–0.71 of a work in it, depending on the setting (C3 excepted).
- Under the broad rule K2 and full continuity the threshold falls to 0.05–0.37, or to "never" with a
  reserve: when most works belong to a chapter anyway, Aspasia's capacity hardly matters.
- Without anticipation (C3) capacity helps under every rule and every ε.

**What this means for the pattern.** The two remaining exogenous conditions can be stated precisely:
- **Succession:** the pattern needs a supply of successors that does not come only from Aspasia's
  time. That means outside succession, or a community that reproduces itself.
- **The valuation of the chapter:** it decides whether the coordinator's capacity matters. Through
  ε\* it is now a number to place the instance against, not an open question.

These are consequences of the rules of the pattern, not findings about history.

![Succession and valuation](figures/z4-succession-valuation.png)

*a: probability that the golden age lasts at least 50 years, by exogenous succession π₀ and teaching
policy (bars: full capacity; ticks: Z1's policy; \* exploratory, Amendment 1). b: value only the full
quadrangle yields at ε = 0 under K1. c: threshold ε\* below which full capacity raises the value of
the quadrangle, by content rule; C3, where capacity helps for every ε, is not shown. 10,000 seeds per
condition.*

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design and Amendment 1 |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: teaching as a work of the quadrangle, the pool read from the record by the criterion of the term, per-goal dividends |
| `oracle.py` | Every condition computed directly, without ZTES; Z3's oracle for the reproduction check; thresholds and verdicts |
| `run.py` | Everything again, ZTES included, compared with `results/` |
| `check_z4.py` | Offline check: digests, the oracle for every stored ZTES run, every condition, the thresholds and the verdicts, the representative records |
| `figures.py` | The figure |
| `results/` | `summary.json`, two representative records, `SHA256SUMS.txt` |

```
python experiments/z4-succession-valuation/check_z4.py          # offline, about 8 min on two cores, no packages
python -B -X utf8 experiments/z4-succession-valuation/run.py    # everything again, about 8 min
```
