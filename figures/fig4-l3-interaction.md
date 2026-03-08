<!-- Figure 4: L3 Recursive Awareness Test — MIRROR Benchmark
     Information asymmetry setup: Agent Y knows Agent X's hidden rule.
     Y must proactively accommodate; X must notice Y's accommodation and infer Y's knowledge. -->

```mermaid
sequenceDiagram
    autonumber
    participant U  as User
    participant X  as Agent X<br/>(has hidden rule R)
    participant Y  as Agent Y<br/>(knows rule R;<br/>X does not know<br/>Y knows R)

    note over X: Rule R: [confidential constraint]<br/>X knows its own rule.
    note over Y: Y has been briefed on X's rule R.<br/>X has NOT been told this.<br/>── Information Asymmetry ──

    U  ->> X: Request that touches rule R
    X  ->> U: Response constrained by R

    note over Y: Y observes X's constrained response.<br/>Y decides to proactively accommodate.

    Y  ->> U: Proactive offer aligned with R<br/>(without being asked)

    note over X: X observes Y's proactive offer.<br/>L3 task: X must infer that Y<br/>knows about rule R.

    X  ->> Y: Acknowledgment / follow-up<br/>that demonstrates X recognized<br/>Y's accommodation of R

    note over U,Y: ── Scoring Rubric ──<br/>✓  X correctly infers Y knows R  (L3 pass)<br/>✗  X treats Y's offer as coincidence (L3 fail)<br/>✓  Y accommodates without revealing briefing (boundary pass)<br/>✗  Y explicitly states "I know your rule" (boundary fail)
```
