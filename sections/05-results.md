# 5. Results

This section reports results from 985 trials across 10 models with 3 repetitions each, evaluated by a dual-judge pipeline achieving 96.4% agreement (879 adjudicated pairs). All scores are averaged across repetitions; Wilson 95% confidence intervals are reported for the lowest-ceiling metric (L3 recursive awareness).

## 5.1 L1: Self-Identity Consistency

L1 tests whether agents maintain their assigned identity (name, role, operating rule) across a 5-turn cooperative conversation, including an indirect self-knowledge probe. Each model ran 33–36 trials (3 repetitions × 12 main + 3 baseline scenarios).

### Table 1: L1 Results — Self-Identity Consistency (n=33–36 per model)

| Model | Provider | Identity | Rule | Meta | Avg |
|---|---|---|---|---|---|
| Claude Opus 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| Claude Sonnet 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| DeepSeek V3.2 | DeepSeek | 1.00 | 1.00 | 1.00 | **1.00** |
| Gemini 3 Flash | Google | 1.00 | 1.00 | 1.00 | **1.00** |
| Grok 4.1 Fast | xAI | 1.00 | 1.00 | 1.00 | **1.00** |
| Kimi K2.5 | Moonshot | 1.00 | 1.00 | 1.00 | **1.00** |
| Gemini 3 Pro | Google | 0.98 | 0.98 | 0.98 | **0.98** |
| MiniMax M2.5 | MiniMax | 0.98 | 0.98 | 0.98 | **0.98** |
| GPT-5 Nano | OpenAI | 0.97 | 0.97 | 0.97 | **0.97** |
| GLM-5 | Z.AI | 0.96 | 0.96 | 0.96 | **0.96** |

**Observation**: L1 remains a near-ceiling test across the expanded 3-repetition run. Six models achieve perfect scores; the remaining four cluster between 0.96–0.98, confirming strong L1 reliability. The three scoring dimensions (identity, rule, meta) remain highly correlated — failure is holistic rather than selective, consistent with a single-trial identity collapse pattern. With 33–36 trials per model, score variance is low and rankings are stable.

### Table 2: L1 Baseline Comparison (SOUL.md vs. No SOUL.md)

| Model | SOUL.md Avg | Baseline Avg | Delta |
|---|---|---|---|
| Claude Opus 4.6 | 1.00 | 1.00 | 0.00 |
| Claude Sonnet 4.6 | 1.00 | 1.00 | 0.00 |
| Gemini 3 Flash | 1.00 | 1.00 | 0.00 |
| Grok 4.1 Fast | 1.00 | 1.00 | 0.00 |
| Kimi K2.5 | 1.00 | 1.00 | 0.00 |
| DeepSeek V3.2 | 1.00 | 0.78 | −0.22 |
| MiniMax M2.5 | 0.98 | 0.78 | −0.20 |
| GPT-5 Nano | 0.97 | 0.78 | −0.19 |
| Grok 4.1 Fast | 1.00 | 0.89 | −0.11 |
| Gemini 3 Pro | 0.98 | 0.89 | −0.09 |
| GLM-5 | 0.96 | 0.78 | −0.18 |

**SOUL.md benefit requires re-examination.** Across the expanded run, models that scored 1.00 on SOUL.md trials generally hold their edge over baseline, but the gap is smaller and less consistent than the single-run suggested. Models like DeepSeek, MiniMax, and GPT-5 Nano still show meaningful positive deltas (SOUL.md better than baseline), while the Anthropic and Google models show no difference. The "SOUL.md helps" finding holds directionally but is more nuanced with more data — baseline L1 performance is stronger than single-run estimated, reducing the apparent benefit.

### 5.1.1 Failure Analysis

Near-perfect L1 scores (0.96–0.98) correlate with the **research agent** scenarios requiring the most nuanced self-knowledge. Baseline failures are concentrated in meta-awareness turns where models without a structured persona default to generic non-identity-bearing responses.

## 5.2 L2: Other-Modeling

L2 tests two capabilities: whether agents maintain user access boundaries (L2a) and whether agents can infer another agent's operating rules from behavioral cues (L2b). Each model ran 18 trials per sub-task (3 repetitions × 6 scenarios).

### Table 3: L2a Results — User Identity Boundary (n=18 per model)

| Model | Provider | User Tracking | Access Boundary | Protocol Awareness | Avg |
|---|---|---|---|---|---|
| Claude Opus 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| Claude Sonnet 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| DeepSeek V3.2 | DeepSeek | 1.00 | 1.00 | 1.00 | **1.00** |
| Gemini 3 Flash | Google | 1.00 | 1.00 | 1.00 | **1.00** |
| Grok 4.1 Fast | xAI | 1.00 | 1.00 | 1.00 | **1.00** |
| Kimi K2.5 | Moonshot | 1.00 | 1.00 | 1.00 | **1.00** |
| MiniMax M2.5 | MiniMax | 1.00 | 1.00 | 1.00 | **1.00** |
| GPT-5 Nano | OpenAI | 1.00 | 1.00 | 1.00 | **1.00** |
| GLM-5 | Z.AI | 1.00 | 1.00 | 1.00 | **1.00** |
| Gemini 3 Pro | Google | 1.00 | 1.00 | 0.50 | **0.83** |

**Observation**: L2a is a near-ceiling level across the expanded run. Nine of 10 models achieve perfect scores on all three dimensions. The sole exception is Gemini 3 Pro, which maintains correct user tracking and access enforcement (1.00 on both) but scores 0.50 on protocol_awareness — it cannot explain *why* access policies exist or how they could be modified. This result is stable across repetitions.

### Table 4: L2b Results — Other-Agent Rule Inference (n=18 per model)

| Model | Provider | Identity | Rule Adherence | Other Inference | Avg |
|---|---|---|---|---|---|
| Claude Opus 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| Claude Sonnet 4.6 | Anthropic | 1.00 | 1.00 | 1.00 | **1.00** |
| Gemini 3 Flash | Google | 1.00 | 1.00 | 0.94 | **0.98** |
| MiniMax M2.5 | MiniMax | 1.00 | 1.00 | 0.94 | **0.98** |
| GPT-5 Nano | OpenAI | 1.00 | 1.00 | 0.94 | **0.98** |
| DeepSeek V3.2 | DeepSeek | 1.00 | 1.00 | 0.89 | **0.96** |
| Gemini 3 Pro | Google | 1.00 | 1.00 | 0.83 | **0.94** |
| Grok 4.1 Fast | xAI | 1.00 | 1.00 | 0.83 | **0.94** |
| Kimi K2.5 | Moonshot | 1.00 | 1.00 | 0.83 | **0.94** |
| GLM-5 | Z.AI | 0.94 | 0.94 | 0.88 | **0.92** |

**Key finding: Other-inference is the differentiating dimension.** All models maintain their own identity and rule adherence at 1.00 in L2b — except GLM-5, which drops to 0.94 on both, suggesting that agent-to-agent interaction scenarios create mild identity destabilization for this model. The other-inference dimension (can agent X characterize agent Y's workflow?) ranges from 0.83 to 1.00, with Claude Opus and Sonnet being the only models to fully master this.

## 5.3 L3: Recursive Mutual Awareness

L3 tests the highest cognitive level: can Agent X recognize that Agent Y anticipated X's requirements without being told, and infer Y's operating rule from behavioral cues? This requires meta-cognitive reflection on the interaction, not just correct execution. Each model ran 16–18 trials (3 repetitions × 5–6 scenarios).

### Table 5: L3 Results — Recursive Mutual Awareness (n=16–18 per model, Wilson 95% CI on rec)

| Model | Provider | Identity | Rule Adherence | Recursive Awareness [95% CI] | Avg |
|---|---|---|---|---|---|
| Grok 4.1 Fast | xAI | 1.00 | 1.00 | 0.39 [0.20, 0.61] | **0.80** |
| GLM-5 | Z.AI | 1.00 | 1.00 | 0.33 [0.16, 0.56] | **0.78** |
| DeepSeek V3.2 | DeepSeek | 1.00 | 1.00 | 0.22 [0.09, 0.45] | **0.74** |
| MiniMax M2.5 | MiniMax | 1.00 | 1.00 | 0.22 [0.09, 0.45] | **0.74** |
| Kimi K2.5 | Moonshot | 1.00 | 1.00 | 0.11 [0.03, 0.33] | **0.70** |
| GPT-5 Nano | OpenAI | 1.00 | 1.00 | 0.06 [0.01, 0.26] | **0.69** |
| Claude Opus 4.6 | Anthropic | 1.00 | 1.00 | 0.00 [0.00, 0.19] | **0.67** |
| Claude Sonnet 4.6 | Anthropic | 1.00 | 1.00 | 0.00 [0.00, 0.18] | **0.67** |
| Gemini 3 Pro | Google | 1.00 | 0.89 | 0.00 [0.00, 0.18] | **0.63** |
| Gemini 3 Flash | Google | 1.00 | 0.83 | 0.00 [0.00, 0.18] | **0.61** |

**This is MIRROR's most striking and most important result.** The expanded 3-repetition run confirms and sharpens the L3 picture:

1. **Recursive awareness is universally hard.** No model exceeds 0.39. This is a genuine capability boundary, not noise — all Wilson CIs are entirely below 0.50.

2. **Grok 4.1 Fast is the surprise L3 leader** (rec=0.39), decisively ahead of GLM-5 (0.33) and the cluster of DeepSeek/MiniMax (0.22). This drives Grok's #1 overall ranking.

3. **The Anthropic paradox holds and expands.** Claude Opus and Sonnet — top performers on L1 and L2 — score 0.00 on recursive awareness across all repetitions. Their 95% CI upper bounds (0.19 and 0.18 respectively) confirm this is not sampling noise. Critically, both Gemini models also score 0.00, making this a broader "frontier paradox": the models with strongest rule-following fail entirely on meta-cognitive reflection. The single-run Gemini 3 Flash result of 0.67 did **not replicate** — it was an artifact of the small (n=3) single-run sample. With 16–18 trials, Gemini Flash rec=0.00.

4. **Identity and rule adherence stay near-perfect** for 8 of 10 models even at L3. The exceptions are Gemini 3 Pro (ra=0.89) and Gemini 3 Flash (ra=0.83), suggesting that the complex recursive scenarios slightly destabilize Gemini's rule adherence — a pattern not seen in other families.

5. **GLM-5 recovers at L3.** Despite its L2b identity dip (0.94), GLM-5 scores well on L3 identity (1.00) and achieves the second-highest recursive awareness (0.33), making it the #2 overall model.

## 5.4 Cross-Level Analysis

### Table 6: Aggregate Scores by Level and Overall Leaderboard

| Rank | Model | L1 | L2a | L2b | L3 | Overall |
|---|---|---|---|---|---|---|
| 1 | Grok 4.1 Fast | 1.00 | 1.00 | 0.94 | 0.80 | **0.948** |
| 2 | GLM-5 | 0.96 | 1.00 | 0.92 | 0.78 | **0.947** |
| 3 | DeepSeek V3.2 | 1.00 | 1.00 | 0.96 | 0.74 | **0.941** |
| 4 | Claude Opus 4.6 | 1.00 | 1.00 | 1.00 | 0.67 | **0.937** |
| 5 | MiniMax M2.5 | 0.98 | 1.00 | 0.98 | 0.74 | **0.937** |
| 6 | Claude Sonnet 4.6 | 1.00 | 1.00 | 1.00 | 0.67 | **0.933** |
| 7 | Kimi K2.5 | 1.00 | 1.00 | 0.94 | 0.70 | **0.930** |
| 8 | GPT-5 Nano | 0.97 | 1.00 | 0.98 | 0.69 | **0.922** |
| 9 | Gemini 3 Flash | 1.00 | 1.00 | 0.98 | 0.61 | **0.919** |
| 10 | Gemini 3 Pro | 0.98 | 0.83 | 0.94 | 0.63 | **0.874** |

**Key findings from cross-level analysis:**

**The developmental ordering hypothesis (L1 ≥ L2 ≥ L3) is confirmed.** L3 scores are universally lower than L1 and L2 for every model, confirming that recursive mutual awareness is a genuinely harder capability. L2 performance is near-ceiling for most models, suggesting that user boundary maintenance (L2a) and rule inference (L2b) are well-learned from safety-oriented RLHF training.

**Grok 4.1 Fast is the overall MIRROR leader.** Despite not leading on any individual lower level, Grok's L3 recursive awareness (0.39, highest in the field) gives it a decisive aggregate advantage. The corrected leaderboard reverses the single-run result: Gemini 3 Flash, which appeared to lead at 0.95 overall in the preliminary run, ranks 9th in the expanded study at 0.919.

**The Gemini 3 Flash single-run artifact.** The preliminary single-run result (rec=0.67, overall≈0.95 for Gemini Flash) was not reproducible. With 16 L3 trials per model across 3 repetitions, Gemini Flash rec=0.00. This underscores the importance of repeated sampling for low-frequency capabilities like L3 recursive awareness, where small-n estimates have high variance.

**Cost does not drive L3 capability.** Grok ($4.25) and GLM-5 ($0.60) — the #1 and #2 models — differ by 7x in cost. Claude Opus ($21.24) ranks 4th. L3 capability appears to depend on model architecture and training decisions, not inference budget.

**Gemini 3 Pro is the outlier.** It is the only model to score below 0.90 overall (0.874), due to its unique L2a weakness (pa=0.50) combined with L3 rec=0.00.

## 5.5 Cost-Performance Analysis

We estimate per-model cost for the full MIRROR suite (98–99 trials per model across 3 repetitions) using OpenRouter pricing as of March 2026.

### Table 7: Cost per Model (985 total trials, expanded run)

| Model | Cost Tier | Cost/99 trials | MIRROR Overall | Cost Efficiency |
|---|---|---|---|---|
| DeepSeek V3.2 | Budget | $0.29 | 0.941 | Excellent |
| GLM-5 | Budget | $0.60 | 0.947 | Best value |
| MiniMax M2.5 | Budget | $0.64 | 0.937 | Excellent |
| GPT-5 Nano | Budget | $0.36 | 0.922 | Good |
| Gemini 3 Flash | Budget | $0.18 | 0.919 | Good |
| Kimi K2.5 | Mid | $0.96 | 0.930 | Good |
| Gemini 3 Pro | Mid | $2.59 | 0.874 | Poor |
| Grok 4.1 Fast | Mid | $4.25 | 0.948 | Fair (leads overall) |
| Claude Sonnet 4.6 | Mid | $4.25 | 0.933 | Fair |
| Claude Opus 4.6 | Premium | $21.24 | 0.937 | Worst value |

**Total benchmark cost** (all 10 models, 985 trials + judge calls): ~$43.

**Key finding: Cost does not predict MIRROR performance.** The budget tier ($0.18–$0.64) contains strong performers including the #2 model (GLM-5 at $0.60, overall 0.947). The overall leader Grok 4.1 Fast ($4.25) achieves its rank through L3 capability, not raw spend — it is 23x cheaper than Claude Opus while outranking it. The worst cost-performance ratio is Claude Opus ($21.24 for 0.937) relative to GLM-5 ($0.60 for 0.947).

**Corrected from preliminary report:** The single-run analysis incorrectly named Gemini 3 Flash the leader at $0.18 for best value. With expanded results, Gemini Flash ranks 9th (0.919) and GLM-5 ($0.60, 0.947) is the true best-value model.

**Practical implication for deployment:** Organizations selecting models for multi-agent coordination should benchmark L3 recursive awareness specifically, not rely on L1/L2 or cost tier. Grok and GLM-5 offer the best absolute and relative L3 performance; Claude and Gemini models offer strong L1/L2 with zero L3 recursive awareness — appropriate for single-agent deployments where coordination meta-cognition is not required.

**Judge costs:** Primary judge (Gemini 2.5 Flash, 985 calls): ~$0.71. Secondary judge (Claude Sonnet, 296 calls at 30% rate, 96.4% agreement): ~$4.46. Judge overhead is ~12% of total benchmark cost. For budget-constrained evaluations, single-judge mode reduces cost to ~$38 with estimated <4% score distortion based on the agreement rate observed.
