# Studies beyond the paper

E1 studies one condition of Seobe V. Z1–Z5 check the pattern of Aspasia's quadrangle, which is
collected in [`theory/pattern.md`](../theory/pattern.md). S-A checks the pattern of migrations
([`theory/migrations.md`](../theory/migrations.md)) on the stored traces of Seobe I–IV. They are
checks of the patterns, not simulations of Athens or Pirot, and their outcomes follow from their
rules.

## Common method

- **Registration.** Each study has a design committed before its first run. Changes after that point
  are dated amendments; outcomes that differ from a prediction are reported as deviations.
- **Two instruments.**
  - An oracle that computes the rules directly, in plain Python. Its frequencies are the quantities
    reported.
  - The ZTES system executing the same rules on ZTES Minimal 0.1.4 (commit b16a4f8). Every ZTES run
    passes judgment replay and full derivation replay and must agree with the oracle, run by run.
- **Reproduction across studies.** Each study after Z1 reproduces its predecessor run by run where
  their conditions meet (Z2-H0 to Z5-H0).
- **Checks.**
  - Every study has an offline check that needs no packages. It recomputes everything from the
    stored results and passes on Python 3.10 and 3.13.
  - The workflow in `.github/workflows/checks.yml` runs every check and every re-execution.

## The studies

| Study | Question | Size | Holds | Deviates |
|---|---|---|---|---|
| [E1](e1-simultaneity/README.md) | How much capability can make up for a lack of simultaneity | 180 conditions; 3,600 recorded runs | E1-H1–H5 | — |
| [Z1](z1-golden-age/README.md) | The golden age as a process of the quadrangle: founding, works, succession, window, halt | 12 conditions × 20,000 seeds; 1,200 recorded runs | Z1-H1–H4 | Z1-H5 (rarity threshold) |
| [Z2](z2-concentration/README.md) | Does the creator's capacity (foresight, preparation) concentrate synergy on the quadrangle? | 72 × 10,000; 1,440 | Z2-H0–H4 | Z2-H5 (price of foresight) |
| [Z3](z3-validation/README.md) | Validation: process synergy with enablement, transmission through work, redundancy, the best policy, sensitivity | 4 parts; 960 | Z3-H0–H4, H6–H9 | Z3-H5 (no tension between foresight and transmission) |
| [Z4](z4-succession-valuation/README.md) | Succession through the creator's teaching; the content of the chapter and ε\* | 32 × 10,000 × 8 coalitions; 380 | Z4-H0, H1, H3–H5 | Z4-H2 (teaching alone does not sustain) |
| [Z5](z5-community/README.md) | A community that renews itself | 36 × 10,000 × 8 coalitions; 500 | Z5-H0–H4 | Z5-H5 (teaching becomes redundant, not a cost) |
| [S-A](sa-inheritance/README.md) | What a successor must inherit to verify the grounds of a rule | 39 traces × 2 targets; 10,000 random inheritances per trace and q; 140,400 ZTES verdicts | S-A-H0–H7 | — |

## What each study adds to the pattern

| Study | Property or mechanism (see [`theory/pattern.md`](../theory/pattern.md)) |
|---|---|
| E1 | S1: simultaneity is necessary; capability helps only at intermediate overlap |
| Z1 | S3a, S4, S5: window, class of the halt, rarity; concentration does not follow from the structure |
| Z2 | The two dimensions of capacity; the chain of windows (post hoc), later P3 |
| Z3 | The proposition of the boundary case (S2b); S2a by roles; transmission through work; the policy bound; robust orderings |
| Z4 | Succession as a mechanism: the creator's teaching is not enough; the threshold ε\* for three content rules |
| Z5 | A community that renews itself closes the last exogenous condition of continuity |
| S-A | Pattern of migrations ([`theory/migrations.md`](../theory/migrations.md)): Proposition M1 and Corollary M2 on the executable instance; what a successor must inherit (the answer to Section 9.10) |

## Checks

```
python experiments/e1-simultaneity/check_e1.py             # about 5 s
python experiments/z1-golden-age/check_z1.py               # about 20 s
python experiments/z2-concentration/check_z2.py            # about 1.5 min
python experiments/z3-validation/check_z3.py               # about 5 min
python experiments/z4-succession-valuation/check_z4.py     # about 8 min
python experiments/z5-community/check_z5.py                # about 11 min
python experiments/sa-inheritance/check_sa.py              # about 1 min
```

Each `run.py` executes its study again on ZTES and compares the outcomes with the stored results; it
needs the packages in `requirements.txt`, except S-A's, which uses the copy of ZTES Minimal 0.1.4 in
`online-resource-1/vendor`.
