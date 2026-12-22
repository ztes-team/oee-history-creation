# Z5: a community that renews itself (preliminary)

Z4 found that Aspasia's teaching alone cannot sustain a golden age: the pattern needs a supply of
successors that does not depend only on her time. Z5 adds a community that trains candidates on its
own:
- one candidate for every c ticks in which a competent holder of the community (P) is present;
- only while the shared pool holds fewer than 3;
- without Aspasia and without any configuration of the quadrangle;
- the community's own successor comes from the pool like any other.

Z5 combines the community with Aspasia's teaching (none, or need-first) and with exogenous succession
π₀ ∈ {0, 0.5, 1}.

The design was registered before the first run and is in [DESIGN.md](DESIGN.md).

**What was run:**

- **The oracle:** 10,000 seeds for each of 36 conditions, every coalition containing T.
- **ZTES:** 500 runs, each passing both replays and agreeing with the oracle on:
  - every work, term and community candidate;
  - the competent presence in every tick;
  - the enablement under K1.
- **The community is an abstraction of its own:** its criterion admits a candidate only when the
  counter, read from the record of presence, has reached c and the pool, read from the record, has
  room.

## Predictions

| | Prediction | Outcome |
|---|---|---|
| Z5-H0 | without the community, every run equals Z4's | holds in all 120,000 runs |
| Z5-H1 | at ε = 0, under K1–K3, all value is the quadrangle's | holds in every run |
| Z5-H2 | with no exogenous succession, a community renewing itself every 5 ticks gives at least half as many golden ages of ≥ 50 years as assured exogenous succession | holds: 0.45 against 0.47 (Z1's policy), 0.64 against 0.69 (full capacity) |
| Z5-H3 | the rate matters: every 5 ticks beats every 10 | holds: 0.45–0.64 against 0.07–0.10 |
| Z5-H4 | the community frees Aspasia: a higher value of the quadrangle than her own teaching | holds: m(M) 1.15–1.38 against 0.45–0.61 |
| Z5-H5 | with the community, Aspasia's teaching lowers Σ | **deviation** in 4 of 6 combinations: Σ unchanged within 0.01 |

## First observations

**A community that renews itself makes the golden age self-sustaining** (panel a). With no outside
succession (π₀ = 0), a community training one candidate every 5 ticks of its presence gives:
- a golden age of at least 50 years in 45 % of runs under Z1's policy and 64 % under full capacity,
  with a median duration of 55–64 years;
- the value of the quadrangle at 93–94 % of what assured outside succession yields (1.15 and 1.38
  against 1.22 and 1.49);
- 95 % and 93 % of the golden ages that assured outside succession gives.

**The rate is decisive.**
- A community training one candidate every 10 ticks gives golden ages of 50 years in only 7–10 % of
  runs.
- There Aspasia's teaching complements it, raising the share to 29–46 %.

**With a fast community, Aspasia's teaching is hardly needed** (Z5-H5). She teaches only about 0.3 times per
run, because the pool is usually full. Her teaching therefore neither helps nor costs: the predicted
loss of Σ did not appear.

**The threshold ε\* stays where Z4 placed it.** Under K1 and K3 it lies at 0.54–0.66. Under the broad K2
it falls to 0.21–0.31 once the community renews itself every 5 ticks: the longer the golden age, the
less Aspasia's capacity matters when most works belong to a chapter.

**What this closes in the pattern.** All three continuity conditions are now mechanisms of the pattern
itself:
- **competence:** transmitted through work (Z3);
- **succession:** a community that renews itself, with Aspasia's teaching as a complement when it is
  slow (Z4, Z5);
- **anticipation:** recorded at the end of every transformation.

What remains for the application is to place the instance:
- the community's rate of renewal;
- what belongs to the chapter, and ε, against ε\*.

These are consequences of the rules of the pattern, not findings about history.

![A community that renews itself](figures/z5-community.png)

*a: probability that the golden age lasts at least 50 years, by exogenous succession π₀ and the
community's rate (bars: full capacity, no teaching by Aspasia; ticks: Z1's policy; circles: with
Aspasia's need-first teaching, full capacity). b: value only the full quadrangle yields at ε = 0
under K1. c: threshold ε\* by content rule, without teaching by Aspasia. 10,000 seeds per
condition.*

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: the community as an abstraction whose criterion reads its counter and the pool from the record; teaching, terms and the quadrangle as in Z4 |
| `oracle.py` | Every condition computed directly, without ZTES; Z4's oracle for the reproduction check; thresholds and verdicts |
| `run.py` | Everything again, ZTES included, compared with `results/` |
| `check_z5.py` | Offline check: digests, the oracle for every stored ZTES run, every condition, the thresholds and the verdicts, the representative records |
| `figures.py` | The figure |
| `results/` | `summary.json`, two representative records, `SHA256SUMS.txt` |

```
python experiments/z5-community/check_z5.py          # offline, about 11 min on two cores, no packages
python -B -X utf8 experiments/z5-community/run.py    # everything again, about 11 min
```
