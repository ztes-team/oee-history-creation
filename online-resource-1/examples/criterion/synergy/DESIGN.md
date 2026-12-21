# Synergy as a KPI abstraction (aggregate execution of Seobe V)

Each run of one hypothesis of `examples/criterion` is admitted here as a boundary event `run`, carrying its coalition, history, profile, n_A of the second process, whether G\* holds, and the SHA-256 of its record. The criterion of `run` recomputes n_A from the profile and admits each coalition once per history.

The KPI abstraction `synergy` (`"kpi": "synergy"`) is invoked once, by the plan's KPI step, after all runs are recorded; until then it is Not Yet (`requires`). For n_A and for G\* it computes the Harsanyi dividends m(T), by Möbius inversion of the coalition values (Harsanyi 1963), and the interaction index of Grabisch and Roubens (1999), I(T) = Σ_{B ⊆ Q∖T} m(T∪B)/(|B|+1), with I(Q) = m(Q) and the Shapley value for single agents. Fractions are recorded as [numerator, denominator]. Its criterion computes the same values again from the recorded runs, so the indicator is replayed like every other admission.

The run events refer to records that are not stored here; `run.py` regenerates them and checks their digests.
