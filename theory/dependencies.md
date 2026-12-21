# Dependencies

An arrow X → Y means that Y is stated with X. Adopted concepts (A1–A9, see
[concepts.md](concepts.md)) form the base; the paper's own concepts build on them in layers.

```mermaid
flowchart TD
  subgraph adopted [Adopted: ZTES, OEE, calculus]
    A1[A1 abstraction ω, τ; Axiom 0]
    A2[A2 record K]
    A3[A3 governing event; R1, R2]
    A4[A4 event horizon; observability]
    A5[A5 regime, goals, status]
    A6[A6 outcome classes 𝔗 𝔒 𝔓 𝔚]
    A7[A7 governed reachability E^gov]
    A8[A8 consensus τ_Q; evolutive consensus]
    A9[A9 organization Σ]
  end
  A1 --> A2 --> A3
  A1 --> A5 --> A6 --> A7
  A2 --> A4
  A3 --> A8
  A1 --> A9

  D1[Def. 1 purpose, eschatological criterion]
  D2[Def. 2 freedom, constrained freedom]
  D3[Def. 3 meaning, four modes]
  D4[Def. 4 creativity]
  D5[Def. 5 love]
  D6[Def. 6 architecture of creation]
  D7[Def. 7 transformation of the criterion]
  D8[Def. 8 halt, new beginning, anticipation]
  P1[Prop. 1 end or migration]
  D9[Def. 9 creative execution]
  C[C1–C3 postulates]
  P2[Prop. 2 four roles of governed restoration]
  D10[Def. 10 evolvability]
  P3[Prop. 3 closing scene]
  L1[Lemma 1, Cor. 1 priority tests]
  SY[Synergy KPI]

  A1 & A5 & A6 --> D1
  A8 --> D2
  A5 & A6 & A7 --> D3
  A3 --> D4
  D2 & A3 --> D5
  A3 & A9 --> D6
  D1 & A3 & A5 & A8 --> D7
  A2 & A7 --> D8
  D8 & A6 & A7 --> P1
  D3 & D4 & P1 --> D9
  D4 & D6 --> C
  A7 & A8 & D7 --> P2
  A3 --> D10 --> P3 --> L1
  A8 --> SY

  subgraph executed [Executed in Section 9]
    S14[Seobe I–IV: 9.2–9.10]
    S5[Seobe V: 9.11]
  end
  D2 & D4 & D10 & L1 --> S14
  D7 & D8 & P1 & P2 & D3 & SY --> S5
```

The layers, read from the top:

1. **Base:** A1–A3, then A4 and A5, then A6 and A7, then A8 and A9.
2. **Purpose and freedom:** Definitions 1 and 2.
3. **Modes and action:** Definitions 3–6.
4. **The criterion in change:** Definition 7, Definition 8, Proposition 1.
5. **The whole:** Definition 9 and Postulates C1–C3.
6. **Mechanisms:** Proposition 2 (Aspasia's quadrangle); the circle dance (calculus Cor. 8 with
   Proposition 1).
7. **Execution:** Definition 10, Proposition 3, Lemma 1 and Corollary 1 for Seobe I–IV; Seobe V with
   the synergy KPI for the transformation of the criterion.
