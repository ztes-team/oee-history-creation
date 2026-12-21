# Seobe II | Inferring roles by transfer of observed transformations

## OEE boundary

Use the [same stage, prefix C, projection π and goal G](../DESIGN.md). Two admitted prefixes can agree on π and all active specifications yet disagree on one earlier observed score. The only domain change relative to the first study is the learning policy, its candidate type and its admission test. The learner reads the scores available to it and three Boolean facts indicating closure, prior revision and the presence of a priority. No score is read through the closure flag. The learner has no access to a future priority or a history label.

The fixed purpose is to preserve the recorded line and perform each token exactly once. The supplied inductive assumption is transfer of uniform renamings across aligned scores. The inference concerns which transformations, roles and transitions hold under that assumption. It does not infer the assumption itself.

## From an analogy to a finite language

Write a score as a bijection from slots to the alphabet A. Let H be the visible scores and b the first one. Each other score s determines exactly one renaming gₛ with gₛ(bᵢ) = sᵢ for all slots i. A score t can then be transformed to gₛ(t), just as b was transformed to s. Repeated application generates a finite language

    L(H) = {g(b) | g ∈ ⟨s ∘ b⁻¹ : s ∈ H⟩}.

**Claim 1.** L(H) is the least set containing H and closed under the inferred renamings. The result is independent of the chosen anchor.

**Proof.** The identity gives b. Each other demonstration follows in one step. Every closed set containing b must include the result of each finite composition. Conversely, the set of these results is closed. Every generating permutation has finite order, so its inverse is a positive power. For any s and t in H the pairwise transformation s ∘ t⁻¹ equals (s ∘ b⁻¹) ∘ (t ∘ b⁻¹)⁻¹. Every anchor therefore generates exactly the group of all pairwise transformations, and every anchor is in the same orbit. □

The admitted proposal includes the images of A, the words and one parent and generator index for each nonroot word. The criterion checks bijectivity, exact fit to the demonstrations, distinctness, a strictly earlier parent for every derived word, closure under every generator and the compiled chapter specification. Reachability prevents extra words. Closure prevents omissions. The compiler is shared by the proposer and the criterion. The separate test oracle enumerates all 24 renamings and joins connected components over the 24 words using transformations supported by any pair of visible scores.

## From the language to an executable ontology

Let Dᵢ = {wᵢ | w ∈ L(H)}. Equal domains share a role. Write R for the distinct domains and qᵢ for the role index at i.

**Claim 2.** When R partitions A, the independent role schema is exact if and only if

    |L(H)| = ∏_{D ∈ R} |D|! .

**Proof.** Every word in L(H) respects the roles. In b the slots for D contain all and only its elements because b uses each symbol once and the classes are disjoint. Those symbols can be assigned bijectively to their slots in |D|! ways. The product counts every permutation consistent with the roles. Equality of cardinalities gives equality of these finite sets. □

On success ω₂ reads q at the current position and returns the highest-priority unused member of its class. Otherwise it follows exactly the prefix transitions of L(H). Every reachable prefix has a continuation until completion. Choosing a word in L(H) as its own priority realizes that word, so the range is exactly L(H). The driver checks all 24 permutations against the compiled schema or checks all transitions against the oracle. It also compares the actual output to the lexicographic minimum in the priority order.

On the complete histories, A generates the full symmetric group on T, K, P and B on G, T, K. Each has one fixed symbol. The old order constraints consequently yield the same output language here. With the first score hidden, the single remaining generator is a three-cycle. The role product would be six and the orbit has size three. The guard therefore rejects the independent-role encoding and retains exact transitions. This is a counterexample to treating membership in one orbit as permission to exchange roles independently.

## Execution and scope

The single revision is permitted only after closure and before a priority is bound. Z₀ binds the authority. The chapter, learning and seal criteria stay fixed. The two focal governance prefixes also reject a foreign revision, a criterion substitution, altered code, a non-bijection, a circular derivation, a missing word and a changed role layout. These are counterfactual judgments outside the admitted histories.

The [driver](../discover.py) performs 156 ZTES executions. They comprise 96 full-history runs (two histories, 24 priorities, learning on or off), 48 neutral recodings of the focal test and 12 masked runs (two histories, three deleted observations in the learner view, two methods). Both replay modes are checked on every execution. Ten event streams are retained for the focal learned and frozen examples and the six masked transformation tests. The [summary](results/summary.json) reports the full comparison, including the masked original rules. The original full-history results are read only for the post hoc comparison and can be rechecked with [the original driver](../run.py).

All tests concern two constructed histories. The six omission checks measure membership in a proposed language, not prediction of a unique future score. No frequencies here are estimates from independent performances. Exhaustive enumeration and orbit expansion are appropriate at this scale and can grow factorially.
