# Seobe | A shared ending and two successor ontologies

The fourth act and epilogue of *An Ontology of History and Creation for Evolutionary AI Systems* motivate the boundary between two processes. The first ends with the inscription on the cliff. The second inherits an entry recorded in silence. The experiment uses synthetic scores to test whether observed order can govern the form of that entry in a successor process.

## 1. Problem and observable state

Let A = {glas, truba, korak, pljesak} denote voice, trumpet, step and clap. Let S(A) denote the 24 permutations of A. Each episode supplies a motif and a score in S(A). A history H consists of three scores in the fixed motif order zemlja, zora, kolo.

Let C be the admitted OEE prefix through the epilogue. Define π(C) as the epilogue payload, comprising dance status, musical cue, inscription, the witness's silence, the recorded line and the last score. The word *state* below refers to this projection. The full prefixes satisfy

    C_A ≠ C_B,    π(C_A) = π(C_B),    active(C_A) = active(C_B).

The only different input payload through closure is the second score, at zero-based position 16. Later links to preceding events necessarily differ. Both histories have the same action frequencies, common first and last scores, the same line and the same initial ontology and criterion addresses. Each episode encodes relative order directly. No causal relation between performers is assumed.

## 2. Relations and purpose

Use the binary relations episode → score, prefix → closing state, history → order relation, relation → program, (priority, played prefix) → next action and (entry, complete score) → accepted opening. Composite inputs are encoded as single values.

The fixed goal G requires that the successor preserve the recorded entry and complete each of the four actions exactly once. The original inscription remains the last image of the old process. No result about aesthetic value is encoded by G.

For each pair x ≠ y define

    x P_H y  ⇔  for every score s in H, position_s(x) < position_s(y).

This intersection of strict total orders is a strict partial order. It is the strongest set of pairwise precedence constraints consistent with the three demonstrations. These are empirical constraints relative to H. An additional episode can overturn one.

## 3. Lifting into OEE

ZTES applies Axiom 0 to each invocation. A completed candidate is judged against the preceding prefix under the current authority. The record grows only on admission. In the table, ω is the realization and τ the admission criterion.

| Abstraction | Mapping and ω | What τ checks | Read horizon of ω and τ together |
| --- | --- | --- | --- |
| scene | External episode → observed score | Correct motif, permutation and position of the last episode | scene, speech |
| speech | External utterance → Agathon's line | One nonempty line after two episodes | scene, speech |
| epilogue | Closed performance → silent record | Last order, line, closing cue and fixed inscription | scene, speech, epilogue |
| learn | History → relation and complete successor program | Exact pair support, program and scope, once before a priority is bound | scene, epilogue, learn, priority |
| priority | External preference → permutation | One permutation following closure | epilogue, priority |
| chapter | Current bindings → one action | A fresh action after closure and receipt of the priority | epilogue, priority, chapter |
| seal | Four actions → opening with inherited entry | Exact text, completeness and actual order | epilogue, chapter, seal |

The witness is represented by the epilogue payload. Z₀ is the sole writer. The application binds the observations and invokes abstractions. ZTES executes all proposal and admission bodies. The priority is a preference over artistic actions supplied to the system, distinct from the schedule of ZTES invocations.

## 4. How the ontology is produced

The initial chapter ontology ω₁ copies the last score, one action per step. Both runs start with the same seven criteria and seven ontologies. No version 2 is installed at bootstrap.

The learn realization eliminates contradicted pairs and compiles the survivors into one eligibility guard per action. Its criterion tallies ordered pairs independently, demands all and only the unanimous pairs, and compares the submitted code to the authorized compiler output. The compiler is shared. An independent enumeration checks its behavior in §6. Z₀ binds the existing chapter criterion and checks the carried specification's interface and version under τ_root. The admitted governing event g_H contains the entire program. Its new immutable address becomes active on the next prefix. All prior judgments remain checkable under their original versions.

For a preference p and the actions d already played, the generated ω₂ selects the first x in p satisfying

    x ∉ d    and    {y : y P_H x} ⊆ d.

Without p, or after all four actions, the chapter realization has no candidate. Every proper prefix generated under this rule has a minimal remaining action. Each successful step reduces the remaining set by one, so exactly four successful chapter invocations suffice after the priority arrives. The schedule explicitly invokes these steps and seal.

The two learned programs have the following guards in addition to freshness.

| Action | History A | History B |
| --- | --- | --- |
| glas | enabled | enabled |
| truba | after glas | enabled |
| korak | after glas | enabled |
| pljesak | after glas | after glas, truba and korak |

The action alphabet, evidence language, intersection method, compiler, tie-breaking convention and admission criteria are supplied by design. The precedence pairs, their corresponding guard expressions and the resulting chapter ontology are constructed during execution. The model learns structure within that language.

## 5. Experimental plan

The program loads the common bootstrap from `system.json` using `System.run`. The driver calls `Z0.execute` with two episode observations, the line, the third episode and the epilogue. It repeats this prefix for both arms and checks exact equality within a history.

* **Frozen arm.** Keep ω₁ active and bind p.
* **Learning arm.** Invoke learn before binding the very same p. The only change it can carry is chapter/ontology.v2.

The driver probes chapter once before binding p. Pending appends no event. After p is admitted, it invokes chapter four times and then seal. The same sequence is run for each of the 24 preferences in each arm and history. Under the registered schedule each of the 96 runs is deterministic given its boundary occurrences. The exhaustive counts refer to this finite experimental domain.

## 6. Finite result and proof

**Proposition.** The set of action orders reachable under the induced ontology, as p ranges over S(A), is exactly the set L(P_H) of linear extensions of P_H. The ending projection π alone is insufficient to recover this set for the two supplied histories.

**Proof.** At each step all predecessors of the selected action have been emitted. Every completed order therefore extends P_H. Conversely, choose any linear extension as the input priority. Its next unused action has all its predecessors in the prefix, so the program emits that action. Induction gives the whole extension. In A, glas must be first, with the remaining three actions freely ordered. In B, pljesak must be last, with the first three freely ordered. Each set has six members. Their intersection fixes both ends and has two members. As the endings agree and the sets differ, no function of π alone recovers both sets. □

For this learner P_H is sufficient to reconstruct the executable guards. This sufficiency statement concerns the induced rule. Verifying the evidence that justified its admission still uses the earlier scores or equivalent certified evidence.

Each history has three distinct demonstrations, all linear extensions. Thus three of its six attainable orders are absent from its demonstrations. Under the frozen ontology the only attainable order is the final score for every p. Under the same priority (korak, pljesak, glas, truba), the learned A order is (glas, korak, pljesak, truba) and the learned B order is (korak, glas, truba, pljesak). Neither occurs in either history.

A starts with glas for every p. B starts with the first of glas, truba and korak in p. The two first actions coincide for 8 priorities and differ for 16. The two full orders coincide only when p already starts with glas and ends with pljesak. There are two such priorities, leaving 22 differences.

## 7. Files and checks

* `inputs.json` holds both histories, the common utterance and the focal priority. The A/B labels are used only by the driver.
* `system.json`, `abstractions/` and `lib.py` define the ZTES model. The only prewritten chapter ontology is v1.
* `run.py` enumerates all pairs of history and preference, with and without learning. Its independent oracle retains a permutation exactly when **each** of its ordered pairs occurs in that orientation in **at least one** demonstration. This excludes exactly the reversals of unanimous precedences. The oracle then picks the lexicographically earliest retained order by the input priority.
* `results/A.jsonl` and `results/B.jsonl` contain 27 events each. Their frozen controls contain 26 each. In the learned runs, position 19 closes the first process, 20 carries the new ontology, 21 binds the priority, 22 is its first use and 26 seals the opening. Positions start at zero.
* `results/summary.json` contains both programs and addresses, the complete order sets and the paired comparison for every priority.

The verifier checks each record in judgment-only and full modes. For boundary inputs the recorded occurrences are the evidence. The driver also tests each original governance prefix with the other history's rule, a proposed replacement of the criterion, and an altered program body. All six counterfactual judgments must be false. These tests are outside the admitted histories.

## 8. Indicators and scope

The reported indicators count distinct reachable scores, scores absent from the demonstrations, overlap, and priority-matched differences in the first action and full order. Their denominator is 24 preferences per history and regime. The results are exact for these constructed histories. The claim concerns the successor's ability to produce previously unavailable orders with a fixed purpose. It does not estimate performance on human improvisation or establish that any new order is artistically valuable.
