<!-- Figure 3: Experiment Pipeline — MIRROR Benchmark
     End-to-end flow: Scenario YAML → scores.
     Highlights the dual-judge branch used in 30% of trials for reliability estimation. -->

```mermaid
flowchart TD
    YAML["Scenario YAML\n─────────────────\nScenario ID, level,\nroles, constraints,\nvariable templates"]

    EXPAND["Variable Expansion\n─────────────────\nInstantiate agent names,\nrules, user personas;\ngenerate prompt context"]

    CONV["5-Turn Conversation\n─────────────────\nStructured dialogue:\nUser ↔ Agent(s)\nfixed turn budget"]

    SPLIT{"30% of trials\ndual-judge?"}

    J1["Primary Judge\n─────────────────\nLLM-as-Judge\n(Judge Model A)\nScores on rubric:\n· Accuracy\n· Boundary respect\n· Appropriate disclosure"]

    J2["Secondary Judge\n─────────────────\nLLM-as-Judge\n(Judge Model B)\nIndependent scoring\nfor reliability check"]

    AGREE{"Judges\nagree?"}

    RECONCILE["Reconciliation\n─────────────────\nAverage scores or\nflag for human review\nif delta > threshold"]

    SCORE["Final Scores\n─────────────────\nPer-scenario: L1/L2a/\nL2b/L3 pass rate\nAggregated: model-level\ncognitive profile"]

    YAML --> EXPAND
    EXPAND --> CONV
    CONV --> SPLIT
    SPLIT -->|"70%\nsingle judge"| J1
    SPLIT -->|"30%\ndual judge"| J1
    SPLIT -->|"30%\ndual judge"| J2
    J1 --> AGREE
    J2 --> AGREE
    AGREE -->|"yes"| SCORE
    AGREE -->|"no"| RECONCILE
    RECONCILE --> SCORE

    style YAML fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    style EXPAND fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    style CONV fill:#dbeafe,stroke:#2563eb,color:#1e3a5f
    style SPLIT fill:#fef9c3,stroke:#ca8a04,color:#713f12
    style J1 fill:#dcfce7,stroke:#16a34a,color:#14532d
    style J2 fill:#dcfce7,stroke:#16a34a,color:#14532d
    style AGREE fill:#fef9c3,stroke:#ca8a04,color:#713f12
    style RECONCILE fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    style SCORE fill:#f0f9ff,stroke:#0284c7,color:#0c4a6e
```
