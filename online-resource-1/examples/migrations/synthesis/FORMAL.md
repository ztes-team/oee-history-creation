# Seobe IV | Synthesis of a history-to-ontology program

## The levels of change

The observations are the [same synthetic scores](../inputs.json) and their six adjacent-swap controls. Let U be all 24 permutations of the four action tokens. Let H₂ be the two initial scores, y the observed third score and H₃ the history after receiving y. The fixed purpose of the chapter remains to preserve the recorded entry and perform each action once.

For a closed expression p and an arbitrary history H define

    Lₚ(H) = {w ∈ U | p(w,H)}.

The synthesized program is the map H ↦ Lₚ(H). Its application to H₃ produces a particular language. A fixed compiler embeds that language in the chapter ontology. At each step the chapter takes the highest-priority next action among the words extending the current prefix. Every output therefore belongs to the language, and using any member as the priority produces that member. Exhausting the priorities checks the entire range.

## Grammar and experience

For a candidate word w, an observed score s and a slot i, let Mᵢ mean wᵢ = sᵢ. Open expressions have a free witness s. Closed expressions bind every witness.

    O ::= Mᵢ | (O ∧ O) | (O ∨ O)
    C ::= ∃s ∈ H. O | (C ∧ C) | (C ∨ C)

The bound is three distinct slot tests without repetition. Commutative siblings are put in canonical order. Each test, connective and quantifier costs one node. In the record, digits denote 1-based slots and E denotes existential quantification in postfix notation.

    14&E   ∃s ∈ H. (w₁ = s₁ ∧ w₄ = s₄)
    1E4E&  (∃s ∈ H. w₁ = s₁) ∧ (∃t ∈ H. w₄ = t₄)

Before y arrives, the probe logs one match set per slot per witness in H₂. No compound learner is committed at this point. After observing y the synthesizer combines these recorded sets by intersection and union. Quantification takes a union over witnesses. Keeping the witness until after a conjunction can change the result.

**Claim 1.** The computed set of each expression is its denotation on H₂.

**Proof.** The probe gives exactly the set satisfying each atomic match for each witness. Intersection and union preserve the truth conditions of the two connectives pointwise. Union over the witness axis gives existential quantification. Structural induction proves the claim. □

## Selection criterion and search bound

The admissibility condition is the strict inclusion set(H₃) ⊊ Lₚ(H₂). Thus all observed scores must be represented and at least one option must remain unseen. The primary objective minimizes (|Lₚ(H₂)|, nodes(p)) lexicographically. The control reverses the two components. A remaining syntactic tie causes abstention. The dormant learner and the last-score fallback stay unchanged. A successful revision installs the compiled expression and refits on H₃ before receiving any priority.

**Claim 2.** The stopping condition in the primary search cannot discard a better or tied expression.

**Proof.** Every admissible language contains at least |set(H₃)| + 1 words. A closed tree with k leaves needs k − 1 binary connectives and at least one quantifier, hence at least 2k nodes. After completing level k, a candidate reaching the cardinality bound with fewer than 2(k + 1) nodes cannot be matched by any deeper expression. When syntax size is the primary objective the strict node bound alone suffices. □

The independent checker enumerates the entire bounded grammar. Four single tests give four closed expressions. With two tests there are six slot pairs, two connectives and two witness scopes, giving 24. With three tests there are four choices of the singled-out slot, three choices of the remaining pair, four choices of connectives and three possible witness scopes, giving 144. The resulting 172 syntax trees are evaluated by direct set semantics. Some have the same denotation.

## What the example establishes

Both original histories yield 14&E under the primary objective. The five narrowest expressions on each produce the same four-word language there. The syntax cost resolves the ambiguity. The A-12 and B-34 controls yield 1E4E&. Reapplying the two programs to the same pre-Kolo prefix of A-12 distinguishes them before refitting. This is evidence of a changed history-to-language mapping.

For A and B the selected outputs differ from both original methods on eight of 24 matched priorities each. All four attainable words remain attainable under the earlier six-word languages. The evidence supports a different decision rule, without implying a larger creative repertoire or better prediction.

The [driver](../synthesize.py) loads only the common ending helper from the original domain library into the synthesis system. Its [grammar](grammar.py) emits a scoped expression over arbitrary scores. A separate stack interpreter checks the generated language at the learning event. The governance checks protect both ontology changes and the existing criteria. The study is exploratory. The grammar, scoring and tie policy are supplied by the authors, and the observation used to synthesize the learner is not a held-out assessment.
