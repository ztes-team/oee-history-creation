# Online Resource 1 · Seobe (Migrations)

This supplement accompanies “An Ontology of History and Creation for Evolutionary AI Systems” (Section 9: Seobe, and Seobe V in Section 9.11). The scores are synthetic. No performer or audience data are included.

## Verify Table 4 offline

Extract the archive and, in the directory containing this guide, run

    python check_table4.py

The script keeps the name it had when the table was numbered 2.

Python 3.10 or later is sufficient. Use the default interpreter settings. The checker reads local files, checks their SHA-256 digests and compares recorded outcomes. It requires no network, external packages or ZTES installation. It does not import the example programs, generate new trials or repeat judgment and derivation replay. The digest list covers the guide, the checker and all example files. It does not authenticate the origin of the archive.

For each history, expect six distinct scores for each of the first three rows. They agree at every one of the 24 priorities. The fourth row gives four scores and differs at eight priorities. The first difference is at action three in A and action one in B. The displayed priority KPGT gives GKPT in A and KGTP in B for all four rows. The letters stand for korak (K), pljesak (P), glas (G) and truba (T).

## Inspect the evidence

Start in `examples/migrations/`. In each of the following summaries, match the complete priority tuple within a fixed history, never the row number. Use H for A or B. Event numbers in the JSONL files start at zero.

| Table 4 row | File and field | Example trace and event numbers |
| --- | --- | --- |
| Supplied | `results/summary.json`, orders → H | `results/H.jsonl`, learning 20, first action 22 |
| Selected | `selection/results/summary.json`, cases → H → orders → selected | `selection/results/H.jsonl`, forecast 23, assessment 27, choice 28, learning 29, first action 31 |
| Shortest program | `synthesis/results/summary.json`, cases → H → orders → shortest | `synthesis/results/H-shortest.jsonl`, ranking 30, installation 31, learning 32, first action 34 |
| Smallest repertoire | Same file, cases → H → orders → selective | `synthesis/results/H.jsonl`, same event numbers as for shortest program |

The summaries cover all priority orders. The detailed traces used for the event comparison refer to KPGT. The first two traces share an installed rule address within each history. Only the second includes a choice of learner. The synthesis traces record the winning expression and the installed learner. The check compares complete scores and verifies these event links. It cannot establish the origin of a learner from scores alone. The worst-case observation bound is a mathematical result in Section 9.7.

## Verify Table 5 offline (Seobe V)

In the same directory, run

    python check_table5.py

The checker verifies the same digest list. It then recomputes, without the ZTES code, the Harsanyi dividends and the interaction index of Grabisch and Roubens from the coalition values stored in `examples/criterion/results/summary.json`. It compares them with the stored KPI events and with the predictions registered before the runs. Finally, it checks the event links in the stored traces.

Expect the following outcomes:
- **H1:** in all 48 runs without Agathon's line the process ends in 𝔓 for G\* with no governing event; in all 48 runs with the line, G\* holds.
- **H2 and H3:** G\* holds only when the full configuration is present.
- **Synergy:**
  - H2 (four agents): I(Q) = 8 of 13 admissions;
  - H3 (Pericles and Socrates as one agent): I(Q) = 8 of 12;
  - for G\* itself, the whole value is the dividend of the full configuration.
- **H4:** identical outputs and identical rule addresses in all 48 pairs. The records differ only in provenance: the governing route against the installed rule.
- **H5:** the destructive rule is admitted only without consent, and G\* fails.
- **H6:** G\* holds only when all four are present on one prefix.

The one deviation from the registered design (H4, rule addresses) is printed with the table. Event numbers and fields are described in `examples/criterion/DESIGN.md`.

## Source and scope

The directory `examples/migrations/` is copied byte for byte from version 4 of the Seobe companion. It includes inputs, formal specifications, programs, summaries and traces, including additional control cases. The original example notes describe the larger source tree. Kolo supplies feedback for synthesis and is not an independent test. `examples/criterion/` (Seobe V) is new in this version. Run only the offline checks above to preserve the stored results.

The execution engine is ZTES Minimal 0.1.4 (DOI 10.5281/zenodo.25256193), included unchanged in `vendor/ztes-minimal` with its MIT license and citation metadata. It is unnecessary for the check. To study the programs, copy the archive to a separate working directory and run, from the directory containing this guide,

    python -B -X utf8 examples/migrations/run.py
    python -B -X utf8 examples/migrations/discover.py
    python -B -X utf8 examples/migrations/selection_test.py
    python -B -X utf8 examples/migrations/synthesize.py
    python -B -X utf8 examples/criterion/run.py

Each program re-executes all conditions, verifies judgment and derivation replay, and compares its outcomes with the stored results without rewriting them. With CPython 3.13 and ZTES Minimal 0.1.4 they report 96, 156, 800, 792 and 252 ZTES executions, the last with two aggregate executions of the KPI abstraction `synergy`, all agreeing with the stored results. The stored results of `examples/migrations/` were produced with ZTES Minimal 0.1.3; the change of engine version leaves every outcome unchanged. Those of `examples/criterion/` were produced with 0.1.4.
