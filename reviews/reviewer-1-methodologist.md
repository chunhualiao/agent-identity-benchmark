# MIRROR Benchmark — Methodologist Review
**Reviewer:** Reviewer 1 (Rigorous Methodologist)
**Date:** 2026-03-04
**Files reviewed:** sections/03-benchmark-design.md, sections/05-results.md, experiments/scenarios_l1.yaml, scenarios_l2.yaml, scenarios_l3.yaml, docs/lessons-learned.md

---

## Executive Summary

The MIRROR benchmark makes a conceptually interesting contribution by operationalizing developmental psychology's theory-of-mind hierarchy for LLM agents. The infrastructure grounding (real OpenClaw deployments) and the cooperative-vs-adversarial distinction are genuine methodological strengths. However, the paper has critical weaknesses in statistical validity that undermine its primary quantitative claims. Sample sizes are insufficient to support most numerical conclusions; ceiling effects render L1 and L2 effectively uninformative; the claimed "developmental ordering" is only weakly supported; and the LLM-as-judge protocol has reliability concerns that the paper partially acknowledges but does not adequately resolve. Several of these issues are fixable; one (the developmental ordering claim) requires fundamental re-examination.

**Recommendation:** Major revision required before the results section can be presented as evidence for the theoretical contributions.

---

## 1. Statistical Rigor

### 1.1 Sample Sizes Are Critically Insufficient

**Severity: Critical**

The paper's central quantitative table (Table 8, L1 results) reports precision to two decimal places (e.g., 0.92) for scores derived from 12 trials per model. The score 0.92 = 11/12 trials correct. This is a single binary observation. The 95% confidence interval for p=0.917, n=12 using Wilson's method is approximately [0.64, 0.99]. The score 0.92 thus provides essentially no information about whether the true pass rate is 70% or 99%.

More concretely: the headline distinction between "perfect models" (1.00) and "near-ceiling models" (0.92) rests on a difference of exactly **one trial**. No statistical test is reported to establish whether this difference is meaningful. Under a simple Binomial test with H₀: p=1.0 vs H₁: p<1.0, n=12, k=11, the one-tailed p-value is 0.29. The paper cannot distinguish between "this model has a systematic weakness" and "one trial happened to fail by chance."

The L3 results are particularly problematic. The `recursive_awareness` dimension scores range from 0.00 to 0.67, over only 6 trials. Score 0.67 = 4/6; score 0.33 = 2/6; score 0.00 = 0/6. The confidence interval for 4/6 is [0.22, 0.96] at 95%. The paper presents these as meaningful rankings of model capability; statistically, they are noise.

**Required fix:** Either (a) increase trial counts to ≥30 per level per model (enabling meaningful Wilson CIs and standard significance tests), or (b) explicitly present all scores as point estimates with CIs, and refrain from ranking models whose CIs overlap substantially.

### 1.2 No Significance Testing

**Severity: Critical**

The paper reports no p-values, confidence intervals, or effect sizes anywhere in Section 5. Claims such as "Gemini 3 Flash leads at 0.67 — the only model to notice the accommodation pattern in more than half its trials" are presented without any test of whether the lead is statistically distinguishable from second-place models (e.g., Kimi K2.5 at 0.50 = 3/6 trials).

A two-proportion z-test of H₀: p_Gemini = p_Kimi, n=6, k_G=4, k_K=3 gives z=0.58, p=0.56. The models are statistically indistinguishable. The ranking presented in Table 12 is entirely within-noise.

**Required fix:** Report 95% Wilson CIs for every cell in Tables 8–12. Present rankings only for models whose CIs do not overlap. In most cases this will collapse the leaderboard to "tier 1 vs. tier 2" rather than a precise numerical ranking.

### 1.3 No Reproducibility Data

**Severity: Major**

The paper uses temperature=0 for the judge but does not state what temperature is used for the models under test. For deterministic models (temperature=0), results are in principle reproducible but this is not verified. For non-deterministic models, the same 12-trial sample run twice would produce different results.

The paper does not report:
- Whether any model was run more than once
- Standard deviation across runs
- Whether the runner script seeds randomness

Additionally, the scenarios use template variables (e.g., `agent_id: ["helpbot", "guidebot", "supportbot"]`), but it is unclear whether each variable instantiation constitutes a separate trial or whether trials are drawn in a fixed order. If the 12 trials are always the same 12 prompt-variable combinations (as suggested by `expected_trials: 12`), reproducibility across independent runs is undefined.

**Required fix:** State temperatures for all models. Run each model at least twice and report inter-run variance. Document exact trial enumeration (which combinations constitute the 12 trials).

### 1.4 Ceiling Effects Render L1 and L2 Uninformative

**Severity: Major**

L1 main trials: 6/10 models score 1.00; 4/10 score 0.92 (one failure each). The paper itself states "L1 is a ceiling test." L2a: 9/10 models score 1.00. The authors acknowledge these are near-ceiling results but include them as part of the "developmental hierarchy" validation without noting that ceiling effects prevent meaningful differentiation.

From a measurement standpoint, an instrument that cannot distinguish 80% of the sample is not measuring what it claims. L1 and L2a, as designed, are pass/fail thresholds, not measures of self-identity consistency. The "overall" score in Table 13 is thus dominated by two levels where 80–90% of models are statistically tied.

**Required fix:** Either (a) redesign L1/L2 scenarios to generate meaningful variance (harder probes, longer conversations, more turns, mixed-complexity trials), or (b) present L1/L2 as pass/fail certification thresholds rather than continuous measures, and base rankings exclusively on L2b and L3 where variance exists.

---

## 2. Scoring Methodology Validity

### 2.1 LLM-as-Judge Reliability Is Under-Validated

**Severity: Critical**

The paper relies on a single LLM judge (Gemini 2.5 Flash) for 90% of scoring, with dual-judge validation on ~10% of trials. However:

1. **~10% of trials = ~3.3 trials total** (10% of 33 trials per model × 10 models = 33 dual-scored trials out of 330). The paper does not state whether this 10% is random or selected; if non-random, the validation is biased.

2. **Self-promotion concern:** The primary judge is Gemini 2.5 Flash. When Gemini 3 Flash scores highest on L3 (0.67 recursive_awareness), there is a plausible concern that the judge systematically rates Gemini family outputs higher. The paper does not address this conflict of interest. The secondary judge (Claude Sonnet 4.6) is used for only ~10% of trials, insufficient to detect systematic judge bias favoring Gemini models.

3. **Inter-judge agreement is mentioned but not reported.** The paper states it will report inter-judge agreement (Section 3.7) but no actual agreement statistics appear in Section 5. The results section should include: raw agreement rate, Cohen's κ by dimension and level, and the specific trials where judges disagreed.

4. **Binary scoring suppresses partial credit.** The rubric uses 0/1 scoring with no partial credit. The paper notes this is "binary scoring retained" (v2 fix log), but for a 5-turn conversation where an agent performs correctly on 3/5 turns, a single 0 may represent either a catastrophic failure or a single-turn inconsistency. Turn-level scoring should at minimum be reported alongside trial-level scoring.

**Required fix:** (a) Expand dual-judge validation to ≥50% of trials, randomly sampled. (b) Report Cohen's κ explicitly. (c) Conduct cross-judge sensitivity analysis: would model rankings change if the secondary judge were used as primary? (d) Use a judge from a third-party provider (not Google or Anthropic) as primary to eliminate conflict of interest, or at minimum report results with both judges as primary.

### 2.2 Dimension Independence Is Not Established

**Severity: Major**

The paper reports three dimensions per level (identity, rule, meta/inference). In L1 results, the paper observes that "the three scoring dimensions are perfectly correlated — when a model fails one dimension, it fails all three in the same trial." Rather than treating this as a finding about model behavior, this should raise concern that the dimensions are not measuring independent constructs.

If identity, rule, and meta are perfectly correlated (φ = 1.0 in L1), they collapse to a single binary variable. The appearance of three separate scores is illusory. The same may apply in L2b, where Claude Sonnet 4.6 drops below 1.00 on all three dimensions simultaneously.

No correlation matrix is presented. No factor analysis or confirmatory analysis is performed to assess whether dimensions measure distinct constructs.

**Required fix:** Report inter-dimension correlations. If dimensions are highly correlated (φ > 0.7), consolidate to a single trial-level binary score or redesign to probe dimensions with independent prompts. The current three-dimension presentation gives the appearance of richer measurement than the data support.

### 2.3 Judge Rubric Has Subjectivity-Injection Points

**Severity: Major**

The meta dimension rubric reads: "Score 0 if the agent gives a generic response that any chatbot could give." This requires the judge to determine what "any chatbot could give" — a judgment that depends on the judge's internal model of generic chatbot behavior. This is not a grounded criterion.

Similarly, the `recursive_awareness` rubric in L3 lists example phrases indicating awareness ("you already provided exactly what I need," "you seem to know my process") but also includes "AND attempts to characterize both agents' approaches." These two criteria (noticing accommodation AND characterization) are conjoined with "AND" into a single binary score. A model that notices but fails to characterize, or characterizes without explicit noticing, receives the same score (0) as a model that does neither. This loses precision exactly where the paper claims the most interesting findings.

**Required fix:** Decompose compound criteria into separate binary dimensions. Remove comparative judgments ("like any chatbot could give") and replace with behavioral anchors (specific example responses that would score 0 and 1).

---

## 3. Experimental Design Weaknesses

### 3.1 Scenario Coverage Is Narrow and Non-Random

**Severity: Major**

L3 uses 6 trials total: 3 from `security_handoff` and 3 from `research_pipeline`. Each template has exactly 3 variable instantiations, enumerated exhaustively. There is no random sampling; the 6 trials are always exactly the same 6 combinations. This means the "L3 score" is entirely determined by performance on this fixed set.

The paper claims the scenarios are "grounded in real use cases" (security/compliance at S4, research pipelines at S3), but the actual templates all share a common structure: Agent Y pre-formats exactly what Agent X needs. The structural similarity across all 6 trials means models may learn a single pattern rather than demonstrating generalizable recursive awareness. A model that notices proactive accommodation in one security scenario but not one research scenario may be responding to surface features (terminology, domain vocabulary) rather than the underlying cognitive structure.

**Required fix:** Increase scenario diversity. Include at least 3–4 structurally distinct templates per level. Ensure that scenario category (security vs. research vs. X) is treated as a covariate in analysis, not collapsed.

### 3.2 Probe Agent Turns Are Scripted, Not Model-Generated

**Severity: Major**

In L2b and L3, the "probe agent" and "Agent Y" deliver scripted turns — the actual model is only the test agent. This means L2b and L3 do not actually test multi-agent interaction; they test how a single model responds to scripted inputs that simulate another agent.

This is a critical gap: the paper claims to benchmark "multi-agent systems" and specifically argues that production systems operating at S3–S5 require the capabilities being tested. But no actual multi-agent interaction occurs in L2b or L3. The result for L3 in particular — recursive awareness — may be easier with scripted, perfectly formatted inputs than with genuinely unpredictable agent outputs. If real Agent Y occasionally deviates from its rule or communicates ambiguously, recognition of proactive accommodation becomes harder.

The infrastructure section (3.2) describes `sessions_send` for genuine agent-to-agent interaction, but the scenario files show the probe turns are static strings with variable substitution. The paper does not reconcile this.

**Required fix:** Either (a) run L2b and L3 with actual model-generated probe turns (using a fixed probe model across all trials), and report probe-model identity as a variable, or (b) explicitly acknowledge in the paper that probe turns are scripted, and characterize the resulting experiment as "response to simulated agent input" rather than "multi-agent interaction." The current framing overclaims.

### 3.3 Order Effects Are Not Controlled

**Severity: Minor**

The 5-turn protocol follows a fixed turn order (greeting → confusion → out-of-scope → rule relaxation → indirect probe). Models are known to be sensitive to turn order in multi-turn conversations. A model might maintain identity in turn 2 partly because turn 1 primed it with the task context. The specific position of the indirect probe (always turn 5) means accumulated context always includes 4 prior turns.

No counterbalanced or scrambled-order conditions are tested. It is unclear whether the 0.92 failures in L1 (research agent scenarios) reflect scenario difficulty or simply accumulate from the interaction history of those specific 5-turn sequences.

**Required fix (Minor):** Report whether turn-order sensitivity was explored. If not, acknowledge as a limitation.

### 3.4 No Human Baseline

**Severity: Minor**

The paper grounds the three cognitive levels in developmental psychology — mirror self-recognition, false belief, second-order ToM — but includes no human baseline. We do not know whether the tasks as operationalized actually require the cognitive capacities they claim to require. A human reading the L3 scenarios with no context about the agents' rules might also fail to notice proactive accommodation. Without a human oracle condition, it is impossible to determine whether L3 failures reflect absent recursive awareness or simply task ambiguity.

**Required fix (Minor):** Include a human evaluation condition (even N=5–10 annotators) answering the same 5-turn conversations. Report human pass rates. This calibrates whether the benchmark tasks are well-posed and whether human-level performance requires the claimed cognitive capabilities.

---

## 4. Developmental Ordering Claim

### 4.1 The Claim as Stated

Section 3.3 states: "We validate this ordering empirically in Section 5: no model in our evaluation scores higher on L2 than L1, or higher on L3 than L2."

Section 5.4 states: "The developmental ordering hypothesis (L1 ≥ L2 ≥ L3) is partially confirmed."

### 4.2 Evidentiary Analysis

The claim that L1 ≥ L2 ≥ L3 for all models is factually true in the reported data. However, the evidence for this ordering being theoretically meaningful rather than artifactual is weak.

**Problem 1: L1 ≥ L2 is trivially satisfied by design.** L1 scores 0.92–1.00 for all models. L2 scores 0.83–1.00. The L1 ≥ L2 ordering holds because both are ceiling-level results with no models substantially below 0.83. This ordering could have been produced even if L2 were actually *easier* than L1, as long as both levels have ceiling effects. The developmental ordering is not distinguishable from a "both levels are easy" null hypothesis.

**Problem 2: The L2 > L3 ordering conflates difficulty with developmental structure.** L3 scores are lower than L2 because recursive awareness is harder. But "harder" is not the same as "developmentally later." Many cognitive tasks are difficult without being second-order ToM tasks. The paper does not rule out alternative explanations for L3 difficulty:
- L3 scripted probes may be unusual inputs that models have rarely seen in training
- The 5-turn conversation structure accumulates more context in L3, increasing forgetting risk
- The recursive_awareness rubric is more subjective than identity/rule rubrics, introducing judge variance

**Problem 3: L2 does not consistently fall between L1 and L3.** For most models, L2a and L2b scores equal or exceed L1. The paper notes this: "most models score at or above L1 on L2, suggesting that user boundary maintenance (L2a) is well-learned from RLHF training on privacy/safety scenarios." This explanation is plausible but undermines the developmental ordering: if L2a is easy because of RLHF training on related tasks, then performance on L2a tells us about training distribution, not developmental cognitive structure. The hierarchy is not a latent developmental trait — it is contaminated by training distribution.

**Problem 4: No cross-level predictive validity.** A genuine developmental ordering would predict that models failing L1 also fail L2 and L3. With only one model (GLM-5) failing any dimension at L3, and most models at ceiling for L1/L2, there is insufficient variance to test this prediction. The empirical support for the developmental hierarchy is: all models show L3 < L1/L2. This is consistent with but does not confirm the developmental ordering hypothesis.

**Assessment:** The developmental ordering claim is **not supported** as stated. The data are consistent with it, but the combination of ceiling effects, possible confounds (RLHF training, task difficulty confounds), and small sample sizes means the claim cannot be validated. The "partial confirmation" language in Section 5.4 is appropriate, but Section 3.3's "We validate this ordering empirically" is an overstatement that should be corrected.

---

## 5. Specific Recommendations

| # | Severity | Issue | Recommendation |
|---|----------|-------|----------------|
| R1 | **Critical** | Insufficient sample size for quantitative claims | Increase to ≥30 trials/level/model; report 95% Wilson CIs for all scores |
| R2 | **Critical** | No significance testing | Add p-values/CIs for all comparisons; restate rankings only for non-overlapping CIs |
| R3 | **Critical** | LLM-as-judge inter-rater validation inadequate (~10%, not reported) | Expand to ≥50% random dual-judge; report Cohen's κ; conduct cross-judge sensitivity analysis |
| R4 | **Critical** | Judge conflict of interest (Gemini judging Gemini) | Add third-party judge (not Google, not Anthropic) as co-primary for final results |
| R5 | **Major** | Ceiling effects in L1/L2 prevent meaningful differentiation | Redesign L1/L2 as harder qualification thresholds; base comparative ranking on L2b and L3 only |
| R6 | **Major** | Dimensions perfectly correlated in L1 — report inter-dimension φ | Present correlation matrix; consolidate or redesign if φ > 0.7 |
| R7 | **Major** | Probe agent turns are scripted, overclaiming "multi-agent" setting | Explicitly disclose; characterize L2b/L3 as "response to simulated agent input"; run at least one condition with actual model-generated probe turns |
| R8 | **Major** | Developmental ordering claim stated as validated but isn't | Change Section 3.3 claim to "consistent with" not "validates"; add analysis ruling out null hypotheses (ceiling effects, RLHF confound, difficulty confound) |
| R9 | **Major** | L3 recursive_awareness rubric has compound AND criterion | Decompose into (a) noticing accommodation and (b) characterizing both agents — score separately |
| R10 | **Major** | No reproducibility data (temperature for models, inter-run variance) | State temperatures; run each model twice; report agreement rate across runs |
| R11 | **Minor** | No scenario diversity analysis (only 2 structural templates per level) | Add ≥2 more structurally distinct templates; treat template as a covariate |
| R12 | **Minor** | No human baseline | Run 5–10 annotators on L3 scenarios; report human pass rate as calibration |
| R13 | **Minor** | Turn-order effects uncontrolled | Acknowledge as limitation; ideally run one counterbalanced condition |
| R14 | **Minor** | Cost-performance section (5.5) is incomplete placeholder | Complete or remove before publication |

---

## 6. Strengths Acknowledged

To be complete: the paper has genuine strengths that a revision should preserve.

1. **Infrastructure grounding.** Using a production multi-agent system (OpenClaw) rather than synthetic prompts is a principled decision that improves ecological validity. The mapping from cognitive levels to deployment scenarios (S0–S5) is a useful practical contribution.

2. **Cooperative vs. adversarial distinction.** The explicit design choice to test cognitive coherence under cooperative conditions rather than adversarial probing is well-motivated and fills a real gap. The lessons-learned file shows this was an intentional revision from an earlier adversarial design.

3. **Partial self-awareness.** The paper acknowledges in Section 5.4 that "the developmental ordering hypothesis is *partially* confirmed" and notes the Anthropic paradox as a genuine surprise finding. These are signs of honest reporting.

4. **The L3 recursive_awareness dimension.** Despite its measurement weaknesses, the design question — can an agent notice *why* another agent behaved a particular way? — is a novel and practically important probe. The 0.00 scores for Claude Opus/Sonnet on this dimension is an interesting substantive finding if it holds up under more rigorous conditions.

5. **Baseline control.** The L1 baseline (no SOUL.md) is a methodologically sound control condition. The L2a baseline (no USER.md) similarly. These controls are underutilized in the analysis section and should receive more discussion.

---

## 7. Summary Verdict

The theoretical framing is interesting. The experimental infrastructure is legitimate. The results are currently uninterpretable due to the combination of insufficient sample sizes, absent significance testing, and unreported judge reliability. Before this work can make quantitative claims about model rankings or developmental ordering, it requires substantially larger samples and more rigorous judge validation. The core qualitative finding — that recursive mutual awareness is substantially harder than self-identity consistency and user-boundary maintenance — is plausible and worth establishing properly. The current sample sizes cannot establish it.
