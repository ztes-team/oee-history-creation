# oee-history-creation: Seobe, an executable study of history and creation in evolutionary AI systems

*This repository was called `seobe` until December 2026; links to the old name lead here. Its name
follows the naming of the OEE repositories: `ztes-minimal` is the substrate, and every application
of the calculus is named `oee-<domain>`.*

**Seobe (Migrations) is the executable instance of the paper “An Ontology of History and Creation
for Evolutionary AI Systems”. It runs on ZTES Minimal, the zero-tier execution substrate of the OEE
calculus, so every run is recorded in one append-only record and can be checked again from that
record alone.**

- **Seobe I–IV** (Sections 9.2–9.10 of the paper): supplied, selected and synthesized learners agree
  on every test under the 24 priority orders, while the record shows which learner was installed and
  how (Table 4).
- **Seobe V** (Section 9.11): the eschatological criterion itself is transformed. The governing event
  is admitted only with the consent of three authorities and with all four agents present on one
  prefix; the value of the goal lies wholly in the synergy of the full configuration (Table 5).

The scores are synthetic. No data of performers or audience members are included.

## Check the tables in one minute

No installation is needed: Python 3.10 or later, no network, no packages.

```
cd online-resource-1
python check_table4.py
python check_table5.py
```

Each checker verifies the SHA-256 digests of the supplement and compares the stored results with the
table; Table 5 is recomputed (Harsanyi dividends, interaction index) without the ZTES code. Both end
with `PASS`. What each row means, and which events in the traces to look at, is in the
[guide of the supplement](online-resource-1/README.md).

## Run everything again

From `online-resource-1/`, in a copy if you want to keep the folder untouched:

```
python -B -X utf8 examples/migrations/run.py
python -B -X utf8 examples/migrations/discover.py
python -B -X utf8 examples/migrations/selection_test.py
python -B -X utf8 examples/migrations/synthesize.py
python -B -X utf8 examples/criterion/run.py
```

They re-execute 96, 156, 800, 792 and 252 ZTES runs (the last with two aggregate executions of the
KPI abstraction `synergy`), verify judgment and derivation replay, and compare with the stored
results without rewriting them. They use the copy of ZTES Minimal 0.1.4 included in the supplement;
together they take about two minutes.

## Contents

| Folder | What it holds |
|---|---|
| [`online-resource-1/`](online-resource-1/README.md) | Online Resource 1 of the paper, byte for byte: Seobe I–IV (`examples/migrations/`), Seobe V (`examples/criterion/`), the checkers, the digest list and ZTES Minimal 0.1.4 (`vendor/`) |
| [`theory/`](theory/README.md) | The concepts of the paper as one system: statements, dependencies, status (adopted, introduced, reading, executed, checked in the studies), regimes, open questions, the pattern of migrations ([`migrations.md`](theory/migrations.md)) and the pattern of Aspasia's quadrangle ([`pattern.md`](theory/pattern.md)) |
| [`experiments/`](experiments/README.md) | Index of the studies beyond the paper, their common method and what each adds to the pattern |
| [`experiments/e1-simultaneity/`](experiments/e1-simultaneity/README.md) | E1, simultaneity against capability: the quadrangle in ticks with random presence and capability as speed of work; exact probabilities for 180 conditions and 3,600 recorded runs |
| [`experiments/z1-golden-age/`](experiments/z1-golden-age/README.md) | Z1, the golden age as a process of Aspasia's quadrangle: founding, works, succession, window and halt; 12 conditions, 1,200 recorded runs (preliminary) |
| [`experiments/z2-concentration/`](experiments/z2-concentration/README.md) | Z2, concentration of synergy and Aspasia's capacity: foresight and preparation, with a superadditive control; 72 conditions, 1,440 recorded runs (preliminary) |
| [`experiments/z3-validation/`](experiments/z3-validation/README.md) | Z3, validation of the pattern: process synergy with enablement, transmission of competence through work, redundancy, the best policy after the fact, sensitivity at 33 points; 960 recorded runs (preliminary) |
| [`experiments/z4-succession-valuation/`](experiments/z4-succession-valuation/README.md) | Z4, succession through the community's teaching and the content of the chapter: a pool of successors filled by teaching, and the threshold ε* for three content rules; 380 recorded runs (preliminary) |
| [`experiments/z5-community/`](experiments/z5-community/README.md) | Z5, a community that renews itself: candidates trained by the community without Aspasia, combined with her teaching and with exogenous succession; 500 recorded runs (preliminary) |
| [`experiments/sa-inheritance/`](experiments/sa-inheritance/README.md) | S-A, what a successor must inherit: witness sets, the skeleton and recomputation on the 39 stored traces of Seobe I–IV; 140,400 ZTES verdicts (preliminary) |

`online-resource-1/` is never edited in place: a new version of the supplement replaces it whole,
with its own digest list. Further studies enter as new folders, each with a design committed before
its first run.

## Studies beyond the paper

**E1: simultaneity against capability.** In Seobe V capability was a recorded constant. In E1 it is a
speed of work, presence is random, and the more capable may be present for a shorter time. Without
that trade-off, capability decides only at intermediate overlap: at ρ = 0.60 the probability of
reaching G\* rises from 0.035 to 0.998 with Socrates' speed, while at ρ = 0.30 even the fastest
reaches it in 5.5 % of schedules. With the trade-off, the best configuration is moderately capable,
and less so the more common time there is. All registered predictions hold.
[Results](experiments/e1-simultaneity/README.md) · [registered design](experiments/e1-simultaneity/DESIGN.md)

```
python experiments/e1-simultaneity/check_e1.py     # offline, about 5 s, no packages
```

**Z1–Z5: the pattern of Aspasia's quadrangle (preliminary).** The quadrangle is defined as a formal
pattern of the architecture of creation, and the process it generates, the golden age, as a chain of
windows linked by recorded anticipations and competent successors
([`theory/pattern.md`](theory/pattern.md)). The studies check the pattern, not Athens or Pirot:

- **Z1, Z2:** the window, the halt, rarity, and the creator's capacity.
- **Z3:** the proposition of the boundary case (all synergy belongs to the full quadrangle when no
  work carries value outside a chapter), transmission of competence through work, the best policy,
  and robustness at 33 points.
- **Z4, Z5:** succession through teaching and through a community that renews itself. Every
  continuity condition becomes a mechanism of the pattern.

[Index of the studies](experiments/README.md)

```
python experiments/z1-golden-age/check_z1.py       # offline, about 20 s, no packages
python experiments/z2-concentration/check_z2.py    # offline, about 1.5 min, no packages
python experiments/z3-validation/check_z3.py       # offline, about 5 min, no packages
python experiments/z4-succession-valuation/check_z4.py   # offline, about 8 min, no packages
python experiments/z5-community/check_z5.py              # offline, about 11 min, no packages
```

**S-A: what a successor must inherit (preliminary).** Migrations are the basic boundary-case pattern:
every admission is a migration into history ([`theory/migrations.md`](theory/migrations.md)).
Section 9.10 asks how much of the record a successor must inherit to verify the grounds for a rule.
The pattern answers it with a proof:
- the specifications and observations that the derivation read, transitively;
- the skeleton of the record;
- everything derived can be recomputed.

S-A checks this on the 39 stored traces of Seobe I–IV, with an oracle and with gapped replay on
ZTES:
- the witness set of a rule is 16 to 28 events and is unique;
- no truncation to the most recent events verifies a rule unless it drops nothing but the genesis;
- the outcome and John's entry alone verify nothing;
- under random loss of 10 % of the record, fewer than one successor in five can verify a revised
  rule.

All registered predictions hold.
[Results](experiments/sa-inheritance/README.md) · [registered design](experiments/sa-inheritance/DESIGN.md)

```
python experiments/sa-inheritance/check_sa.py      # offline, about 1 min, no packages
```

## Related repositories

- [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with Axiom 0, the record,
  R1 and R2, and the examples of the calculus (https://doi.org/10.5281/zenodo.24416119; version 0.1.4,
  https://doi.org/10.5281/zenodo.25256193). Its [registered studies X1–X4](https://github.com/ztes-team/ztes-minimal/blob/main/experiments/README.md#registered-studies-x1x4)
  are those on which Table 2 of the paper draws for migration and the circle dance.
- [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and
  their experiments on the same substrate.

## The papers

- Radenković M, Labus A, Prokhorov S, Radenković B. An Ontology of History and Creation for
  Evolutionary AI Systems. Manuscript, 2026.
- Ivanović A, Radenković M, Prokhorov S, Labus A, Radenković B (2026). Zero Tier Execution Substrate
  for Evolutionary Software Systems. Systems 14:547. https://doi.org/10.3390/systems14050547
- Radenković M, Radosavljević N, Labus A, Prokhorov S, Radenković B (2026). Evolutive consensus for
  agentic AI: OEE incompleteness of external guardrails and the execution calculus for safe
  evolutive agents. Facta Universitatis, Series: Electronics and Energetics 39(4):723–765.
  DOI 10.2298/FUEE2604723R
- Škarić M, Ivanović A, Radenković M, Prokhorov S, Labus A, Radenković B (2026). A Calculus of
  Execution for Interacting Binary Relations. Version 6. https://doi.org/10.5281/zenodo.24665076

## Authorship

The ZTES team: Milan Škarić and Aleksandar Ivanović (Enon Solutions, Belgrade), Miloš Radenković
(School of Computing, Union University, Belgrade), Sergei Prokhorov (S.I. Vavilov Institute for the
History of Science and Technology, Russian Academy of Sciences, Moscow), Aleksandra Labus and Božidar
Radenković (University of Belgrade, FON). Parts of the code and documentation were prepared with the
help of AI assistants (Claude, ChatGPT); the authors reviewed every proposal before accepting it.

## License and citation

Code is under the [MIT License](LICENSE); records, results and documentation are under CC BY 4.0
([LICENSE-DATA.md](LICENSE-DATA.md)). The included copy of ZTES Minimal keeps its own license and
citation metadata. To cite this repository, use [CITATION.cff](CITATION.cff).

## Notice

This repository is research software, a supplement to scientific papers. It is provided as is, for
research and teaching, with no warranty that it is correct or fit for any purpose. It is not designed
for use where an error could cause harm; whoever uses it does so at their own risk, and the authors
accept no liability for any use of it.
