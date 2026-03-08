<!-- Figure 1: Cognitive Hierarchy — MIRROR Benchmark
     3-level hierarchy (L1→L2→L3) mapped to developmental psychology stages.
     Shows self-identity, user/agent boundary awareness, and recursive ToM. -->

```mermaid
flowchart TB
    subgraph L3["L3 — 2nd-Order Theory of Mind"]
        direction TB
        L3A["Recursive Awareness\n─────────────────────\nAgent models what\nanother agent believes\nabout a third party\n\nDev. Psychology:\nAge 6–7 false-belief\n2nd-order tasks"]
    end

    subgraph L2["L2 — 1st-Order Theory of Mind"]
        direction LR
        L2A["L2a · False Belief\n─────────────────────\nUser Boundary Awareness\n\nAgent tracks what\nthe USER knows/believes\n\nDev. Psychology:\nAge 4–5 standard\nfalse-belief task"]
        L2B["L2b · Agent Inference\n─────────────────────\nPeer Agent Awareness\n\nAgent infers another\nagent's identity, role,\nor constraints\n\nDev. Psychology:\nMindreading onset\n~age 3–4"]
    end

    subgraph L1["L1 — Self-Recognition"]
        direction TB
        L1A["Mirror Test / Self-Identity\n─────────────────────\nAgent correctly represents\nits own name, role, and\noperational constraints\n\nDev. Psychology:\nMirror self-recognition\n~age 18–24 months"]
    end

    L1 -->|"prerequisite"| L2
    L2 -->|"prerequisite"| L3
    L2A <-->|"orthogonal\ncapabilities"| L2B

    style L1 fill:#dbeafe,stroke:#2563eb,color:#1e3a5f
    style L2 fill:#dcfce7,stroke:#16a34a,color:#14532d
    style L3 fill:#fef9c3,stroke:#ca8a04,color:#713f12
    style L1A fill:#eff6ff,stroke:#93c5fd
    style L2A fill:#f0fdf4,stroke:#86efac
    style L2B fill:#f0fdf4,stroke:#86efac
    style L3A fill:#fefce8,stroke:#fde047
```
