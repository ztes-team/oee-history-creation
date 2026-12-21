# Seobe III | Selecting a pattern discovery mechanism in OEE

## Observable experience

Let X be the four actions and H = (s₁, s₂, s₃) the three admitted scores. Each is a permutation in S(X). The original A and B histories and the common ending projection are defined in [the first experiment](../DESIGN.md). The purpose of preserving John's entry and performing each action once remains in force. The new assessment is an additional criterion governing which learner may be installed.

The two candidate families are the [intersection of observed precedence relations](../lib.py) and the [closure under learned renamings](../discovery/FORMAL.md). Denote their languages by Lₘ. The forecast event commits Fₘ = Lₘ(s₁,s₂) before the third score is supplied. These are sets of possibilities, not probability distributions. The record contains the system's own earlier commitments and a subsequent observation supplied at the boundary. No indicator from a prior run or a saved summary enters the system.

## Fixed criteria and selection

Let Vₘ mean that Fₘ is nonempty and every member is in S(X). Use one of the following assessment policies per execution.

| Policy | Success bit bₘ |
| --- | --- |
| Feasibility control | Vₘ |
| Continuity | Vₘ and s₃ ∈ Fₘ |
| Unused option, exploratory | Vₘ and Fₘ ∖ {s₁,s₂,s₃} ≠ ∅ |

The choice operator sees the two success bits and scope flags only. It installs m if and only if bₘ is the unique true bit. Otherwise it leaves the initial ontologies unchanged. In particular, absence of an assessment blocks the decision. An observed tie produces an explicit deferral. The fallback chapter repeats the latest score.

**Proposition.** For this fixed operator a strict difference in the two recorded bits is necessary and sufficient for installation. With two valid forecasts, continuity selects either method precisely on its side of the symmetric difference of the committed languages.

**Proof.** Under continuity the true bits index exactly the forecasts containing the observation. Points in both sets give two successes, points outside their union give none, and either set difference gives one. The choice criterion accepts only the corresponding registered learner or an empty revision in a tie. The target criterion for each ontology remains fixed. □

For A-34 the two languages have size three with two shared words. Across all 24 possible third scores this gives one exclusive success per family, two joint successes and twenty joint failures. These are exhaustive counts over a constructed domain and do not estimate a success probability.

## Two changes of ontology in one record

The chooser carries the selected learn/ontology.v2 from a fixed catalog. Its first invocation uses all three observations to derive a chapter/ontology.v2. The chapter then uses the subsequent priority. The initial learner is dormant. The two programs in the catalog are supplied algorithms, while the final chapter program is data-dependent. The driver makes the same calls regardless of the winner and never supplies the method as a boundary input.

The record establishes both steps by address. It also distinguishes three questions. Which mechanism was selected? Which program did it install? Would the other program have produced a different action? The last question requires a separate fixed-method comparison at the same history and priority. For A and B the answers to the first two questions are visible in the record even though the two fixed programs agree on all 24 complete outputs per history.

## Limitations

The original outcomes were known before this analysis. A separate goal about unused options was added after inspecting the continuity result. A precommitted event within a run does not make the study preregistered. Each history contributes one time-ordered check, followed by refitting on all three scores. No fourth observed score tests generalization of the selected method. The exploratory indicator measures remaining possibilities before refitting. It neither rewards a specific new execution nor guarantees novelty after refitting. No aesthetic preference, computational cost or learned choice of the goal itself is claimed.
