# Changelog

## Unreleased

- The base paper is cited by version 8 (all versions: https://doi.org/10.5281/zenodo.20474341) in place of version 6; the
  labels of version 6 are unchanged in it. `LICENSE` names the ZTES team, the author of the software.
- The pattern of migrations in `theory/migrations.md` (proposed for Section 6.5.1 of version 7.5):
  admission as a migration into history, the hierarchy of migrations, witness sets, the inherited
  record and the skeleton, identity through migration, Proposition M1 and Corollary M2 with proofs;
  `theory/` updated (concepts, open questions).
- S-A, what a successor must inherit (`experiments/sa-inheritance/`): registered design with one
  detail before the first run; the oracle and gapped replay on ZTES over the 39 stored traces of
  Seobe I–IV, read only; witness sets, recency, the outcome, the anticipation, the evidence with
  recomputation, single deletions and random loss (140,400 shared verdicts); an offline check.
  S-A-H0 to S-A-H7 hold.
- Z1, the golden age as a process of Aspasia's quadrangle (`experiments/z1-golden-age/`): registered
  design, the ZTES system, the oracle (20,000 seeds for each of 12 conditions), 1,200 runs, an offline
  check and a figure. Z1-H1 to Z1-H4 hold; Z1-H5 deviates. Amendment 1: exact arithmetic in the oracle.
- Z2, concentration of synergy and Aspasia's capacity (`experiments/z2-concentration/`): registered
  design, the ZTES system with announced terms, the oracle (10,000 seeds for each of 72 conditions),
  1,440 runs, an offline check and two figures. Z2-H0 to Z2-H4 hold; Z2-H5 deviates.
- Z3, validation of the pattern (`experiments/z3-validation/`): registered design; process synergy
  over coalitions with enablement, transmission of competence through work recomputed by a criterion,
  redundancy, the best policy after the fact and sensitivity at 33 points; 960 ZTES runs, an offline
  check and two figures. Z3-H0 to Z3-H4 and Z3-H6 to Z3-H9 hold; Z3-H5 deviates.
- Z4, succession through the community's teaching and the content of the chapter
  (`experiments/z4-succession-valuation/`): registered design with Amendment 1 (an exploratory
  need-first policy); a pool of successors filled by teaching and read from the record by the
  criterion of the term; thresholds ε* for three content rules; 380 ZTES runs, an offline check and a
  figure. Z4-H0, Z4-H1 and Z4-H3 to Z4-H5 hold; Z4-H2 deviates.
- Z5, a community that renews itself (`experiments/z5-community/`): registered design; the community
  as an abstraction whose criterion reads its counter and the pool from the record; 500 ZTES runs, an
  offline check and a figure. Z5-H0 to Z5-H4 hold; Z5-H5 deviates.
- The pattern of Aspasia's quadrangle collected in `theory/pattern.md` (proposed for Section 6.5 of
  version 7.5): definitions, mechanisms of continuity, properties with their status and the findings
  of Z1–Z5; an index of the studies in `experiments/README.md`; `theory/` updated (status S, the
  pattern's concepts, open questions, regimes).
- E1, simultaneity against capability (`experiments/e1-simultaneity/`): registered design, the
  ZTES system, the oracle, 3,600 runs with 360 reversed-agenda repetitions, exact probabilities for
  180 conditions, an offline check and two figures. All registered predictions hold.
- `requirements.txt`: ZTES Minimal 0.1.4 at the commit of its release, numpy and matplotlib, for the
  experiments.
- Online Resource 1 of the paper, unchanged: Seobe I–IV and Seobe V with the offline checks of
  Tables 4 and 5 and ZTES Minimal 0.1.4.
- `theory/`: the concepts of manuscript version 7.4 with their dependencies and status, the regimes
  of Section 8 and the open questions.
- Citation metadata and an automatic run of the checks and programs on every push.
