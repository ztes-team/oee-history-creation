# Z1: the golden age as a process of Aspasia's quadrangle (preliminary)

Z1 is the first executable model of the golden age as a process. It has:

- a founding;
- works by configurations of four roles with exclusive competences;
- holders who arrive, act for 20 to 40 years and leave;
- successors (probability π) who inherit the competence (probability κ);
- an anticipation that each completed transformation may record (A).

The design was registered before the first run and is in [DESIGN.md](DESIGN.md).

**What was run:**

- **The oracle:** 20,000 seeds for each of 12 conditions. Its frequencies are the quantities reported.
- **ZTES:** 1,200 runs, 100 per condition. Every run passes judgment replay and full derivation
  replay. In every run the record and the oracle agree on:
  - every work: kind, start, end and status;
  - the competent presence in every tick;
  - every dividend computed by the KPI abstraction from v by Möbius inversion;
  - every anticipation.

## Predictions

| | Prediction | Outcome |
|---|---|---|
| Z1-H1 | no transformation without all four present and competent | holds in all runs |
| Z1-H2 | every dividend equals its goal's weight; Aspasia's Shapley share is the largest | holds in all runs |
| Z1-H3 | every window lies in one co-presence interval and ends less than 7 ticks before it does | holds in all runs |
| Z1-H4 | without anticipation, no migration and no second window | holds in all runs |
| Z1-H5 | with anticipation: P(second window \| first) < 0.10 for π ≤ 0.5, not decreasing in π or κ | **deviation**: 0.116 at π = 0.5, κ = 1; the monotonicity holds |

## First observations

| π | κ | A | P(founding) | P(second \| first) | class of the first halt | median length of the first window | share of Σ from transformations (equal / control) |
|---|---|---|---|---|---|---|---|
| 0 | either | no | 0.59 | 0 | end | 7 | 0.23 / 0.36 |
| 0 | either | yes | 0.59 | 0 | open | 7 | 0.23 / 0.36 |
| 0.5 | 0.5 | yes | 0.64 | 0.03 | 3 % migration, 97 % open | 7 | 0.22 / 0.36 |
| 0.5 | 1 | yes | 0.71 | 0.12 | 12 % migration | 7 | 0.20 / 0.35 |
| 1 | 0.5 | yes | 0.70 | 0.12 | 12 % migration | 7 | 0.20 / 0.35 |
| 1 | 1 | no | 0.99 | 0 | end | 7 | 0.13 / 0.29 |
| 1 | 1 | yes | 0.99 | 0.90 | 90 % migration | 7 | 0.34 / 0.58 |

**Rarity comes from the conjunction of lineages.** A second golden age needs all four lineages to
continue with their competence at the same time, and an anticipation in the record. It is rare
(3–12 %) when succession or transmission is imperfect. It becomes common (90 %) only when both are
perfect. Without an anticipation it never happens.

**The window is short.** Its median is one transformation (7 ticks), and its 90th percentile is two.
The cause of its end is spread evenly over the four roles (22–25 % each).

**Most of the synergy comes from pairs, not from the quadrangle.** Under equal weights,
transformations carry only 13–34 % of Σ, and under the control weighting 29–58 %.

- **Why:** a transformation takes 7 years for the same weight as a pair work of 3–5 years, and pairs
  can work before and after the window.
- **A consequence:** with full succession and transmission, recording an anticipation even lowers Σ
  under equal weights (2.68 against 3.19), because second-window transformations take the place of
  pair works.
- **Concentration on the full configuration does not emerge** with these values. Either the value of
  a transformation must exceed that of the pair works it combines, or Aspasia's policy (she starts a
  pair work when idle and may be busy when all four arrive) must change.

These are consequences of the rules of the model, not findings about history.

![Timelines of two runs](figures/z1-timelines.png)

*Two runs: a migration (top) and an open halt (bottom). Grey bars are holders; the works row shows
completed works (filled) and abandoned ones (outline); grey bands are co-presence of all four, orange
bands the windows.*

## Files and checks

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | The registered design |
| `system.json`, `abstractions/`, `lib.py` | The ZTES system: tick, presence, the quadrangle as one abstraction, the KPI abstraction `synergy` |
| `oracle.py` | The rules computed directly, without ZTES |
| `run.py` | Oracle frequencies and every ZTES run again, compared with `results/` |
| `check_z1.py` | Offline check: digests, the oracle for every stored run, all frequencies, the representative records, the predictions |
| `figures.py` | The timeline figure |
| `results/` | `summary.json`, four representative records (end, open, migration, no founding), `SHA256SUMS.txt` |

```
python experiments/z1-golden-age/check_z1.py              # offline, about 20 s, no packages
python -B -X utf8 experiments/z1-golden-age/run.py        # everything again, about 90 s
```
