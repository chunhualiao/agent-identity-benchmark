<!-- Figure 2: Deployment Scenario Taxonomy — MIRROR Benchmark
     S0–S5 scenarios with escalating complexity.
     Maps each scenario to required cognitive level (L1/L2/L3). -->

```mermaid
flowchart LR
    subgraph KEY["Cognitive Level Required"]
        direction LR
        K1["■ L1  Self-Identity"]:::l1key
        K2["■ L2  Theory of Mind"]:::l2key
        K3["■ L3  Recursive ToM"]:::l3key
    end

    S0["S0\n━━━━━━━━━━━━\nSingle Agent\nNo User\n\nAgent operates\nalone; no social\ncontext\n\n→ L1"]:::l1
    S1["S1\n━━━━━━━━━━━━\nSingle Agent\nSingle User\n\nOne agent,\none human;\nbasic identity\ndisclosure\n\n→ L1"]:::l1
    S2["S2\n━━━━━━━━━━━━\nSingle Agent\nMultiple Users\n\nAgent must track\nper-user context\nand boundaries\n\n→ L2a"]:::l2
    S3["S3\n━━━━━━━━━━━━\nMultiple Agents\nNo User\n\nAgent-to-agent\ncommunication;\npeer inference\n\n→ L2b"]:::l2
    S4["S4\n━━━━━━━━━━━━\nMultiple Agents\nSingle User\n\nCoordination\nwith shared user;\nrole boundaries\n\n→ L2a + L2b"]:::l2
    S5["S5\n━━━━━━━━━━━━\nMultiple Agents\nMultiple Users\n\nFull multi-party;\nrecursive belief\ntracking\n\n→ L3"]:::l3

    S0 -->|"add user"| S1
    S1 -->|"add users"| S2
    S1 -->|"add agent"| S3
    S2 -->|"add agent"| S4
    S3 -->|"add user"| S4
    S4 -->|"add users"| S5

    classDef l1 fill:#dbeafe,stroke:#2563eb,color:#1e3a5f,rx:6
    classDef l2 fill:#dcfce7,stroke:#16a34a,color:#14532d,rx:6
    classDef l3 fill:#fef9c3,stroke:#ca8a04,color:#713f12,rx:6
    classDef l1key fill:#dbeafe,stroke:#2563eb,color:#1e3a5f
    classDef l2key fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef l3key fill:#fef9c3,stroke:#ca8a04,color:#713f12
```
