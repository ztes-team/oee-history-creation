# Z2: concentration of synergy and Aspasia's capacity (preliminary)

In Z1 most of the synergy came from pair works, not from the quadrangle. Z2 asks whether two
dimensions of Aspasia's capacity change that:

- **foresight h:** she knows who will be present up to h ticks ahead, and does not start a pair work
  that would still be running when the four assemble;
- **preparation:** each distinct kind of pair work completed since the last transformation shortens
  the next transformation by one tick (7 down to 4).

As a control, a third weighting is added, a measure only: a **superadditive** one, in which the
transformation is worth more than the three pair works together.

The design was registered before the first run and is in [DESIGN.md](DESIGN.md). Before the full run
the code was tested on a few seeds; the design was not changed after its registration.

**What was run:**

- **The oracle:** 10,000 seeds for each of 72 conditions: π, κ and A as in Z1, h ∈ {0, 2, 4}, and
  preparation on or off. The holders are drawn with Z1's seeds, so conditions are compared seed by
  seed.
- **ZTES:** 1,440 runs, 20 per condition. Every run passes judgment replay and full derivation
  replay. In every run the record and the oracle agree on:
  - every work, with its length and status;
  - the competent presence in every tick;
  - the three dividends of every completed work;
  - every anticipation.

## Predictions

| | Prediction | Outcome |
|---|---|---|
| Z2-H0 | with h = 0 and no preparation, every run equals Z1's | holds in all 120,000 runs |
| Z2-H1 | the rules of Z1 hold; every transformation takes 7 − p ticks | holds in all runs |
| Z2-H2 | foresight does not lower the share of transformations (equal weights) | holds in all 24 combinations |
| Z2-H3 | preparation does not lower that share | holds in all 36 combinations |
| Z2-H4 | equal weights: the share stays below 1/2 everywhere; superadditive: above 1/2 at π = κ = 1, A = yes, h = 4, with preparation | holds: at most 0.495; 0.78 |
| Z2-H5 | foresight does not raise Σ under equal weights and does not lower it under superadditive weights | **deviation** in 3 of 24 combinations, all at π = κ = 1: there Σ is nearly flat in h (changes within 1.3 %), so the monotonicity fails |

## First observations

Z1's policy (h = 0, no preparation) against full capacity (h = 4, preparation):

| π | κ | A | share of Σ from transformations, equal | superadditive | Σ equal | Σ superadditive | P(founding) | P(second \| first) |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.5 | yes | 0.23 → 0.30 | 0.40 → 0.48 | 1.19 → 1.15 | 1.25 → 1.34 | 0.59 → 0.69 | 0 |
| 0.5 | 1 | yes | 0.20 → 0.27 | 0.39 → 0.48 | 1.94 → 1.88 | 1.89 → 2.01 | 0.70 → 0.79 | 0.11 → 0.17 |
| 1 | 1 | no | 0.13 → 0.14 | 0.35 → 0.37 | 3.19 → 3.19 | 2.90 → 2.98 | 0.99 → 1.00 | 0 |
| 1 | 1 | yes | 0.34 → 0.49 | 0.64 → 0.78 | 2.68 → 2.46 | 3.54 → 3.97 | 0.99 → 1.00 | 0.90 → 0.99 |

**Capacity moves synergy towards the quadrangle, but only so far.** Under equal weights the share of
transformations stays below one half everywhere. It nearly reaches one half (0.495) only with full
succession, recorded anticipation and full capacity. With full capacity in the other settings it
stays between 0.14 and 0.30.

**Superadditive value alone is not enough either.** It gives a majority only together with the
continuity of the four (π = κ = 1, A = yes: 0.64 to 0.78). Without succession it stays at 0.39–0.48.

**The two dimensions of capacity act differently** (π = κ = 1, A = yes):

- **Preparation is a pure gain.** Transformations become shorter (mean 6.2–6.4 ticks), so there are
  more of them, and Σ rises under every weighting (equal 2.68 → 2.83, superadditive 3.54 → 3.94).
- **Foresight is a reallocation.** It raises the share of transformations most (0.34 → 0.46). But it
  costs about four waiting ticks per run, so Σ under equal weights falls (2.68 → 2.32), and Σ under
  superadditive weights barely moves (3.54 → 3.61). This is the deviation from Z2-H5.

**Capacity also makes golden ages more frequent.** A founding becomes more likely (0.59 → 0.69 without
succession, 0.70 → 0.79 at π = 0.5, κ = 1). A second golden age, given a first, becomes more likely too
(0.11 → 0.17 at π = 0.5, κ = 1), so the rarity of Z1 weakens.

**The largest remaining loss is abandoned transformations.** At π = κ = 1, A = yes, about four
transformations per run are abandoned, about as many as are completed. They start in co-presence intervals
shorter than a transformation. Aspasia foresees when the four assemble, but not whether they will stay
long enough: that is the next dimension of her capacity to examine.

These are consequences of the rules of the model, not findings about history.

![Shares and synergy](figures/z2-shares.png)

*Share of Σ carried by transformations under equal and superadditive weights, by foresight h, with
(solid) and without (dashed) preparation, for four settings of succession; right: mean Σ at
π = κ = 1, A = yes. 10,000 seeds per point.*

![Timelines of one seed](figures/z2-timelines.png)

*The same seed under Z1's policy (top) and under full capacity (bottom). Under full capacity Aspasia
waits for the assembly, the first transformation is shortened by preparation (5 ticks), and there is
one more transformation; Σ under equal weights falls and under superadditive weights rises.*

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: tick, presence, announced terms, the quadrangle as one abstraction, the KPI abstraction `synergy` |
| `oracle.py` | The rules computed directly, without ZTES; draws the holders with Z1's oracle; the verdicts on the hypotheses |
| `run.py` | Oracle frequencies and every ZTES run again, compared with `results/` |
| `check_z2.py` | Offline check: digests, the oracle for every stored run, all frequencies and verdicts, the representative records |
| `figures.py` | The two figures |
| `results/` | `summary.json`, two representative records (the same seed under Z1's policy and under full capacity), `SHA256SUMS.txt` |

```
python experiments/z2-concentration/check_z2.py            # offline, about 1.5 min on two cores, no packages
python -B -X utf8 experiments/z2-concentration/run.py      # everything again, about 2 min
```
