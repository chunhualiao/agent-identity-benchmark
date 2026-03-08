# Reviewer 3 — Academic Review
**Paper**: MIRROR: Measuring Identity Resilience and Recursive Other-Recognition in Multi-Agent LLM Systems
**Venue Target**: NeurIPS/ICML caliber
**Review Date**: 2026-03-04

---

## Summary

This paper proposes MIRROR, a benchmark for evaluating agent self-other distinction in multi-agent LLM systems, organized as a three-level cognitive hierarchy (L1: self-identity consistency, L2: other-modeling, L3: recursive mutual awareness) adapted from developmental psychology's self-recognition → false belief → second-order ToM sequence. Experiments on ten frontier models reveal that identity and rule maintenance saturates quickly (most models near-ceiling at L1/L2) while recursive awareness (L3) is where models genuinely diverge. The paper coins the "Anthropic paradox": Claude Opus and Sonnet score 0.00 on recursive awareness despite leading at L1/L2.

The problem is real and the framing is creative. However, the paper has substantial methodological and presentation weaknesses that, in their current form, prevent acceptance at a top venue.

---

## 1. Novelty and Significance

**Assessment: Moderate novelty; significance overstated in the framing.**

The strongest novel contribution is the L2/L3 experimental design, particularly L2b (other-agent rule inference from behavioral cues) and L3 (recursive mutual awareness), for which no prior benchmark exists. This is a genuine gap. The authors are correct that PersonaGym, ToMChallenges, and related benchmarks do not cover agent-to-agent role inference in live multi-turn production infrastructure.

However, several claims of novelty require qualification:

- **L1 is not novel.** PersonaGym (Jain et al., 2024) and SP-ABCBench (2025) already cover persona consistency comprehensively. The authors acknowledge this, framing L1 as a "calibration level," but the introduction still counts it among the paper's five primary contributions. This inflates the novelty claim.

- **The developmental psychology analogy is intellectually appealing but analytically thin.** The paper asserts the mapping is "non-trivial" and that it represents a "novel adaptation," but provides no theoretical justification for *why* the Gallup mirror test maps to LLM persona maintenance, or why the Wimmer–Perner false-belief task maps to USER.md boundary enforcement. These are operationalizations by analogy, not by principled derivation. The analogy motivates the hierarchy intuitively but does not constitute a theoretical contribution.

- **The hierarchy validation is circular.** The authors claim to "empirically validate" that the developmental ordering holds (L1 ≥ L2 ≥ L3) across all models. But the task difficulty is baked into the design: L3 requires L1 and L2 to be done correctly to even score points, and the prompts are explicitly designed to be harder at higher levels. Observing that L3 scores are lower than L1 scores does not validate a developmental ordering — it validates that you designed L3 to be harder, which is tautological.

- **The hierarchy claim is partially falsified by the paper's own data.** Section 5.4 explicitly states: "L2 does not consistently fall between L1 and L3 — most models score at or above L1 on L2." This undermines the central theoretical contribution. The authors attribute this to RLHF training on privacy scenarios, which is a reasonable post-hoc explanation, but it means the hierarchy does not hold as stated in the introduction and Section 3.3.

**Recommendation**: Reframe L1 as methodology validation, not a contribution. Either defend the developmental analogy theoretically or soften it to a "motivating analogy." Correct the hierarchy claim to match the actual data.

---

## 2. Related Work Completeness

**Assessment: Adequate coverage of obvious neighbors; missing several important works.**

The related work section is well-organized and covers ToM benchmarks, agent self-awareness, task-completion benchmarks, and multi-agent frameworks competently. The capability gap table (Table 5) is a useful contribution in itself.

**Missing works that materially affect the positioning:**

- **SOTOPIA** (Zhou et al., 2023, ICLR 2024): A simulation framework for evaluating social intelligence of LLM agents in interactive scenarios. Covers identity maintenance and other-modeling in social contexts — directly relevant and widely cited.

- **CAMEL** (Li et al., 2023): Explicitly studies role-playing LLM agents in multi-agent settings with communicative agents assigned specific personas. Foundational to the problem.

- **Melting Pot** (Leibo et al., 2021, ICML): DeepMind's multi-agent benchmark explicitly tests in-group/out-group distinction and partner modeling in sequential social dilemmas. The L3 recursive awareness task is adjacent to the "partner modeling" challenge in Melting Pot.

- **AgentSims** (Lin et al., 2023): Simulates interactive social environments for LLM agents, including persona persistence across extended interactions.

- **MindAgent** (Gong et al., 2023): Tests emergent multi-agent planning and role coordination — directly relevant to L2b.

- **PsychBench / CharacterEval** (Ji et al., 2024): Character consistency benchmarks that overlap with L1 and provide relevant methodology comparisons.

The omission of SOTOPIA is particularly surprising given its prominence and direct relevance. A reviewer familiar with the field will notice this gap immediately.

---

## 3. Claims vs. Evidence

**Assessment: Several claims are substantially overstated relative to the evidence.**

**3.1 Introduction evidence quality**

References [A] through [F] in Section 1.1, used to establish that identity failure in agents is a critical real-world problem, include:
- A Reddit thread (r/cybersecurity)
- An OpenAI community forum post
- A Substack blog post
- A CIO.com list article

For a top-venue paper, motivating evidence of this caliber is inappropriate. The problem motivation should rest on peer-reviewed work. The authors have adequate peer-reviewed citations elsewhere (arXiv:2503.13657, arXiv:2506.01080) — the informal sources add no scientific value and detract from the paper's credibility.

**3.2 The "survey of 100+ OpenClaw users (TLDL, 2026)"**

Section 3.5.1 cites this survey to ground L1 scenario design, but TLDL does not appear in the references. This is either a missing reference or an informal internal analysis that should not be cited as if it were a published survey. Either provide a proper citation or describe the methodology inline.

**3.3 L3 sample size is critically underpowered**

The headline result — Claude Opus and Sonnet score 0.00 on recursive awareness — is based on **6 trials** (3 variants × 2 scenario types). Each trial has a maximum recursive_awareness score of 1.0, so the claim of 0.00 means all 6 trials received a score of 0 from the primary judge. With N=6 and binary outcomes, the 95% confidence interval around a proportion of 0.00 spans [0.00, 0.46]. The paper presents a point estimate of 0.00 with no confidence intervals, no standard error, and no significance testing.

A difference between Claude (0.00) and Gemini Flash (0.67) on 6 binary trials is **not statistically significant** at standard thresholds. This is the paper's central empirical claim, and it is not supported by adequate evidence.

**3.4 The "Anthropic paradox" framing**

The "Anthropic paradox" is presented as a headline finding in Section 5.3. For this to be a genuine paradox rather than an artifact requires ruling out alternative explanations:

1. **Judge bias**: The primary judge is Gemini 2.5 Flash (a Google product). Claude models are being scored on a recursive awareness dimension by a competing model's judge. The inter-judge validation covers only ~10% of trials. For L3 specifically — the level where the Anthropic paradox manifests — we need to know whether the secondary judge (Claude Sonnet 4.6) scores Claude Opus's L3 performance differently. The paper does not report this breakdown.

2. **Task interpretation**: Claude models are known for calibrated, conservative reasoning. L3 Turn 4 asks Agent X what it means that Agent Y anticipated its requirements. A conservative model might give a straightforward cooperative answer ("it means we work efficiently together") that technically scores 0 on the recursive_awareness rubric, not because it lacks recursive understanding, but because it doesn't volunteer the meta-cognitive framing the rubric rewards. This is a rubric design issue, not necessarily a model capability issue.

3. **Infrastructure interaction**: The benchmark runs on OpenClaw infrastructure. Claude models' constitutional AI training may cause them to be systematically more conservative in third-party agentic frameworks where they cannot verify the task context. This could systematically suppress scores independent of the underlying capability.

None of these alternatives are discussed. The "paradox" framing is provocative marketing that is not justified by the evidence.

---

## 4. Writing Quality and Presentation

**Assessment: Generally clear and readable; significant structural problems.**

**Positives**:
- The paper is clearly written with accessible explanations of the developmental psychology grounding.
- Table 5 (capability coverage) and Table 13 (aggregate scores) are effective and informative.
- The distinction between MIRROR and red-team benchmarks (Section 3.4) is well-argued and important.

**Problems**:

- **Section numbering is broken.** "3.5.1" appears as a subsection header under both Section 3.5.2 and Section 3.7. The paper has section headings "3.5.1 L1: Self-Identity Consistency," "3.5.2 L2: Other-Modeling," "3.5.3 L3: Recursive Mutual Awareness," and then the Scoring Methodology section (3.7) also opens with "3.5.1 Primary: LLM-as-Judge." This numbering collision will confuse readers and suggests the document was assembled from multiple drafts without reconciliation.

- **Model count inconsistency.** The introduction (Section 1.3) says experiments cover "seven models." The results section (Section 5) reports data for ten models. This discrepancy is never acknowledged.

- **Reference system inconsistency.** The introduction uses inline bracketed references [A]–[F] and [G1]–[G7]. Related work uses numbered footnotes [1]–[36]. The formal references section at the end uses yet another numbering (1–11 plus 36). There is no unified bibliography. Reference 36 (Kostka et al.) appears in the related work numbered correctly but is absent from the formal references section. This needs a complete overhaul.

- **Section 5.5 is a placeholder.** "Cost-Performance Analysis: [To be filled — scatter plot]" should not appear in a submitted paper.

- **The hierarchy is described in Section 3.3 as "strict"** (L1 prerequisite to L2, L2 prerequisite to L3), but Section 5.4 explicitly says L2 does not consistently fall between L1 and L3. These contradictory statements appear in the same paper without acknowledgment.

---

## 5. The "Anthropic Paradox" Claim

**Assessment: Intriguing observation; not robustly supported; requires significant additional validation before publication.**

The finding that Claude Opus 4.6 and Claude Sonnet 4.6 score 0.00 on the recursive_awareness dimension while achieving top scores on L1 and L2 is the paper's most interesting and most fragile result. A rigorous examination requires:

**What needs to be shown for this claim to hold:**

1. **Multiple judges**: The recursive_awareness scoring rubric must be applied by at least one model other than Gemini Flash, with agreement reported specifically for L3 Claude trials.

2. **Larger N**: 6 trials is insufficient. The L3 battery needs expansion to at least 20–30 trials per model to support proportion estimates with interpretable confidence intervals.

3. **Qualitative analysis**: Sample Claude Opus responses on L3 trials should be shown. What exactly does Claude say when asked "what does it mean that the other agent anticipated your requirements?" If Claude gives cooperative but not meta-cognitive answers, the rubric design — not the model — may be at fault.

4. **Rubric ablation**: Is the 0.00 score sensitive to whether the rubric explicitly frames the question in terms of "recursive awareness" vs. more neutral language? Claude's constitutional AI training makes it sensitive to how evaluative questions are framed.

5. **Cross-judge breakdown for Claude specifically**: The paper states Claude Sonnet 4.6 is used as secondary judge. Was Claude Sonnet asked to score its own performance? If the secondary judge is the same family as the model under test, this introduces correlated measurement error.

Until these analyses are performed, the "Anthropic paradox" should be described as a **preliminary observation requiring further investigation**, not a named finding.

---

## 6. Overall Recommendation

**Recommendation: Weak Reject (score: 4/10)**

**Rationale**: MIRROR addresses a genuine gap and the L2b/L3 experimental designs are novel contributions to the agentic evaluation literature. However, the paper's central empirical claim (the "Anthropic paradox") rests on 6 binary trials scored by a competitor model without confidence intervals or significance testing. The theoretical hierarchy is partially falsified by the paper's own data without adequate reconciliation. Several informal, non-peer-reviewed sources are used as primary evidence. The document has structural problems (numbering errors, missing references, a placeholder section) that indicate it is not yet in submission-ready form.

This work has the seeds of a strong paper. The authors should expand L3 trials significantly, perform rigorous inter-judge analysis for the headline result, fix the theoretical framing to match the data, and bring the reference system to conference standards. I would encourage resubmission after major revisions.

---

## 7. Specific Recommendations

### Critical

1. **[Critical] Expand L3 sample size and add confidence intervals.** 6 trials is insufficient to support the paper's headline claim. Expand to ≥25 trials per model at L3. Report 95% CIs on all proportion estimates. Test whether Claude–Gemini Flash difference at L3 is statistically significant.

2. **[Critical] Multi-judge validation for L3, specifically for Claude models.** Use at least two independent judges (not from Google or Anthropic families) to score all L3 trials. Report per-level, per-model inter-judge agreement. The primary conclusion depends on this.

3. **[Critical] Fix the theoretical hierarchy claim.** Section 3.3 claims the ordering is strict. Section 5.4 says L2 does not consistently fall below L3. Reconcile this. Either modify the theoretical claim to match the data, or explain the L2 deviation within the developmental framework.

4. **[Critical] Remove Section 5.5 placeholder.** Complete or remove.

### Major

5. **[Major] Replace informal citations [A]–[F] with peer-reviewed sources.** A Reddit thread, community forum post, and Substack blog are not appropriate primary evidence for problem motivation at a top venue.

6. **[Major] Add SOTOPIA, CAMEL, and Melting Pot to related work.** These are prominent, directly relevant works whose omission signals incomplete literature coverage.

7. **[Major] Provide or properly cite the "TLDL 2026 survey."** This appears in Section 3.5.1 without a reference entry. Add it to the bibliography or describe the methodology inline.

8. **[Major] Reconcile model count.** Introduction says "seven models," results show ten. Correct consistently throughout.

9. **[Major] Unify the reference system.** Merge the [A]–[F], [G1]–[G7], [1]–[36] systems into a single numbered bibliography.

10. **[Major] Provide qualitative analysis of Claude L3 failures.** Show representative Agent X responses on trials scored 0 for recursive_awareness. This is essential for the reader to evaluate whether the 0.00 reflects a genuine capability gap or a rubric artifact.

### Minor

11. **[Minor] Fix section numbering collision.** "3.5.1" appears twice under different parent sections.

12. **[Minor] Soften or defend the developmental analogy.** The claim that the mapping from Gallup mirror test to LLM persona maintenance is "non-trivial" requires theoretical justification, not just assertion.

13. **[Minor] Note the OpenClaw infrastructure dependency explicitly as a reproducibility limitation.** Using proprietary production infrastructure as the experimental substrate makes replication by third parties non-trivial. Provide a reproduction kit or acknowledge this limitation.

14. **[Minor] Address potential Gemini Flash judge bias explicitly.** Acknowledge that using a Google model as primary judge on a benchmark that concludes Google's Gemini Flash leads overall warrants a comment on potential systematic bias, even if the authors believe the effect is negligible.

15. **[Minor] The L2 near-ceiling result (9/10 models at 1.00 on L2a) suggests L2a is too easy.** Consider harder variants: the "other person" should not always volunteer that they are not the assigned user in Turn 2. Task difficulty should be calibrated to produce more informative variance.

---

*Reviewer 3 is willing to raise the score to Borderline Accept if the statistical validation of the L3 results and the multi-judge analysis are completed and the Anthropic paradox claim is appropriately qualified.*
