# E1: simultaneity against capability

**Can a more capable configuration make up for too little common time?** E1 runs Aspasia's
quadrangle of Seobe V in ticks, with random presence and with capability as a speed of work, and
counts exactly how often the criterion is transformed and G\* reached. The design, registered before
the first run, is in [DESIGN.md](DESIGN.md).

## What was run

- 180 conditions: overlap ρ = ℓ₀/T (six values), Socrates' speed k_S (five), Alcibiades' speed
  k_C (two), and the trade-off β between capability and length of presence (three).
- **Exact probabilities:** the oracle counts every start tuple of each condition, up to 4.9 million.
- **ZTES:** 3,600 runs (20 per condition) and 360 repetitions with the agenda in reverse order. Every
  run passes judgment replay and full derivation replay, and in every run the ticks of all steps and
  the cause read from the record equal those of the oracle.

## Predictions

All registered predictions hold; there is no deviation.

| | Prediction | Outcome |
|---|---|---|
| E1-H1 | G\* only with two consecutive ticks of all four present after the last consent | holds in all 670 runs that reach G\* |
| E1-H2 | P(G\*) = 0 at ρ = 0.10; at β = 0, P(G\*) does not decrease with ρ | holds |
| E1-H3 | at β = 0 the gain of k_S = 24 over k_S = 1 is largest at an interior overlap and smaller at ρ = 0.80 | holds: largest at ρ = 0.60 (0.96 and 0.95), at ρ = 0.80 0.23 and 0.04 |
| E1-H4 | at β = 1 the most capable Socrates never reaches G\*, and no condition is best at k_S ≥ 8 | holds |
| E1-H5 | record and oracle agree in every run; the reversed agenda gives the same ticks | holds in 3,600 and 360 runs |

E1-H1, the first part of E1-H2 and E1-H4 follow from the rules and are confirmed; the monotonicity
in E1-H2 and the shape in E1-H3 could have failed.

## What it shows

![Exact probability of G\* against overlap](figures/e1-probability.png)

*Exact probability of reaching G\*, k_C = 1. Left: no trade-off. Right: an agent k times as capable
is present k times shorter; the curves for k_S = 8 and 24 lie at zero.*

**Without a trade-off, capability counts only at intermediate overlap.** At ρ = 0.30 even the
fastest Socrates reaches G\* in 5.5 % of schedules; at ρ = 0.80 the slowest already does in 77 %.
Between them capability decides: at ρ = 0.60 the probability rises from 0.035 (k_S = 1) to 0.998
(k_S = 24). Capability shortens the work that has to fit into the common time; it does not create
common time.

![Gain of the most capable Socrates](figures/e1-gain.png)

**When capability costs presence, the best configuration is moderately capable, and less so the more
common time there is.** At β = 0.5 the best k_S is 8 at ρ = 0.45, 4 at ρ = 0.60 and 2 at ρ = 0.80;
at β = 1 it is 2 at ρ = 0.60 and 1 at ρ = 0.80, the same for both speeds of Alcibiades. At β = 1 a
Socrates with k_S ≥ 8 never succeeds: even when he finishes his inquiry and consents, he is no
longer present for the consensus and g.

**The record names the cause.** With the slowest Socrates and little overlap the configuration fails
because Socrates cannot finish while present (96 % of schedules at ρ = 0.45). With the fastest
Socrates it fails most often for want of simultaneity: all three consents exist, but the four are never
present together for the consensus and g (48 % at ρ = 0.30). Every cause is read from the record of a
run, and the oracle gives the same.

## What it does not show

The probabilities follow from the rules of the model; E1 says nothing about history. It adds a map of
overlap, capability and trade-off that Seobe V did not give, and a replayable record of every run
that separates the causes. One interval of presence per agent is assumed; other presence models are
not studied.

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design and its amendments |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: Seobe V in ticks, with the lineage `inquiry` |
| `oracle.py` | The rules computed directly, without ZTES; exact counts |
| `run.py` | Runs everything again and compares with `results/` |
| `check_e1.py` | Offline check: digests, the oracle for every stored run, exact counts of 20 conditions recounted by enumeration, the representative records and the predictions |
| `figures.py` | The two figures |
| `results/` | `summary.json` (every condition and run), six representative records, `SHA256SUMS.txt` |

From the root of the repository:

```
python experiments/e1-simultaneity/check_e1.py                 # offline, about 5 s, no packages
pip install -r requirements.txt
python -B -X utf8 experiments/e1-simultaneity/run.py           # everything again, about 5 minutes
```
