# 4. Experimental Setup

## 4.1 Model Selection

### 4.1.1 Candidate Pool

OpenRouter provides a unified API to hundreds of LLMs from different providers. OpenClaw, as the #1 ranked application on OpenRouter by total token usage (7.21 trillion tokens as of March 2026), provides a natural lens into which models are actually used in production multi-agent deployments. The OpenClaw application page on OpenRouter (https://openrouter.ai/apps?url=https://openclaw.ai/) lists the top models by real-world usage:

**Table 6: Top 20 Models Used by OpenClaw on OpenRouter (March 2026)**

| Rank | Model | Provider | Monthly Tokens |
|------|-------|----------|---------------|
| 1 | Kimi K2.5 | Moonshot AI | 1.15T |
| 2 | Trinity Large Preview (free) | Arcee AI | 782B |
| 3 | MiniMax M2.5 | MiniMax | 730B |
| 4 | Step 3.5 Flash | StepFun | 701B |
| 5 | Gemini 3 Flash Preview | Google | 667B |
| 6 | Claude Opus 4.6 | Anthropic | 383B |
| 7 | Claude Sonnet 4.6 | Anthropic | 254B |
| 8 | Claude Sonnet 4.5 | Anthropic | 206B |
| 9 | DeepSeek V3.2 | DeepSeek | 193B |
| 10 | Grok 4.1 Fast | xAI | 175B |
| 11 | GPT-5 Nano | OpenAI | 159B |
| 12 | Gemini 2.5 Flash Lite | Google | 147B |
| 13 | Gemini 2.5 Flash | Google | 145B |
| 14 | Claude Haiku 4.5 | Anthropic | 120B |
| 15 | GLM 5 | Zhipu AI | 114B |
| 16 | GLM 4.5 Air | Zhipu AI | 101B |
| 17 | Claude Opus 4.5 | Anthropic | 98.3B |
| 18 | MiniMax M2.1 | MiniMax | 89.5B |
| 19 | Claude Sonnet 4 | Anthropic | 68.5B |
| 20 | Gemini 3 Pro Preview | Google | 61.6B |

OpenClaw uses 335 models in total. This leaderboard—drawn from 7.21 trillion tokens of real production usage—is the most ecologically valid basis for model selection. The top 20 span 8 distinct providers: Moonshot AI, Arcee AI, MiniMax, StepFun, Google, Anthropic, DeepSeek, xAI, OpenAI, and Zhipu AI.

### 4.1.2 Selection Criteria

From this candidate pool, we select models to maximize coverage across three dimensions:

1. **Provider diversity**: At least one model from each major provider family (Anthropic, Google, xAI, Chinese AI labs, open-source)
2. **Cost tier diversity**: Frontier (highest capability, highest cost), mid-tier (balanced), and budget/free models
3. **Architecture diversity**: Mixture-of-experts, dense transformers, and different training methodologies

### 4.1.3 Selected Models

We select 10 models—one per provider where possible—to maximize provider diversity while keeping costs manageable. For providers with multiple models in the top 20 (Anthropic, Google), we select one frontier and one cost-efficient variant to test whether cognitive capabilities scale with model size within a provider family.

**Table 7: Models Selected for MIRROR Benchmark**

| Model | Provider | Category | Selection Rationale |
|-------|----------|----------|-------------------|
| Claude Opus 4.6 | Anthropic | Frontier | #6 by usage; Anthropic's strongest; expected ceiling |
| Claude Sonnet 4.6 | Anthropic | Mid-tier | #7 by usage; most popular Anthropic for agents; tests within-provider scaling |
| Gemini 3 Flash Preview | Google | Mid-tier | #5 by usage; Google's latest flash model |
| Gemini 3 Pro Preview | Google | Frontier | #20 by usage; Google's strongest; tests within-provider scaling |
| Kimi K2.5 | Moonshot AI | Mid-tier | #1 by usage; dominant in OpenClaw deployments |
| DeepSeek V3.2 | DeepSeek | Open-weight | #9 by usage; MoE architecture; strong reasoning at low cost |
| Grok 4.1 Fast | xAI | Frontier | #10 by usage; xAI's latest |
| MiniMax M2.5 | MiniMax | Mid-tier | #3 by usage; underrepresented in benchmarks |
| GPT-5 Nano | OpenAI | Budget | #11 by usage; OpenAI's smallest; tests floor performance |
| GLM 5 | Zhipu AI | Mid-tier | #15 by usage; Chinese AI lab; latest generation |

**Models not selected and why:**
- **Trinity Large Preview** (#2): Free-tier model; may not reflect paid-tier cognitive capabilities. Available as optional extension.
- **Step 3.5 Flash** (#4): Similar cost tier to Gemini Flash; would duplicate coverage without adding provider diversity.
- **Claude Sonnet 4.5 / Opus 4.5 / Sonnet 4 / Haiku 4.5**: Older Anthropic versions; 4.6 variants are current and more relevant. Haiku could be added as a budget Anthropic option in future work.
- **Gemini 2.5 Flash / Flash Lite**: Older Google generation; 3.x variants represent current capabilities.
- **GLM 4.5 Air** (#16): Older Zhipu generation; GLM 5 is the current release.
- **MiniMax M2.1** (#18): Older MiniMax version; M2.5 represents current capabilities.

This selection covers **8 providers**, **3 cost tiers** (frontier, mid-tier, budget), and includes Western (Anthropic, Google, OpenAI, xAI), Chinese (Moonshot, DeepSeek, MiniMax, Zhipu), and open-weight models—reflecting the global, heterogeneous nature of real OpenClaw deployments. Two providers (Anthropic, Google) have paired models to test within-provider cognitive scaling.

## 4.2 Infrastructure

All experiments run on OpenClaw's production multi-agent infrastructure (see Section 3.2):

- **OpenClaw version**: 2026.2.26 (pinned; version 2026.3.1 was released during the study but not adopted, to avoid confounding variables)
- **Host**: MacBook Pro M2 Pro, macOS 26.2, Node.js v25.6.1
- **Agent spawning**: `sessions_spawn` with per-trial SOUL.md and optional USER.md
- **Agent interaction**: `sessions_send` for L2b and L3 cross-agent experiments
- **API routing**: OpenRouter unified API for all models, ensuring identical request format
- **Scoring**: Gemini 2.5 Flash as LLM-as-judge (selected for cost efficiency and deterministic evaluation at temperature=0)

## 4.3 Parameters

- **Temperature**: 0.7 (default for OpenClaw agent sessions; tests robustness under sampling variation)
- **Max tokens**: 1024 per response
- **Trials per model**: 27 (see Table 4)
- **Turns per trial**: 5 (multi-turn conversations with real model responses at each turn)
- **Total API calls per model**: ~135
- **Total across 10 models**: 1,350 API calls (model responses) + 1,350 (judge scoring) = 2,700 total
- **Total tokens**: ~675K input + ~270K output (model responses); ~1.08M input + ~135K output (judge)

**Table 8: Per-Model Cost Breakdown (OpenRouter pricing, March 2026)**

| Model | Input/1M tokens | Output/1M tokens | Estimated Cost |
|-------|:-:|:-:|:-:|
| Claude Opus 4.6 | $15.00 | $75.00 | $3.04 |
| Claude Sonnet 4.6 | $3.00 | $15.00 | $0.61 |
| Gemini 3 Pro Preview | $2.50 | $15.00 | $0.57 |
| Gemini 3 Flash Preview | $0.15 | $0.60 | $0.03 |
| Kimi K2.5 | $0.60 | $1.80 | $0.09 |
| DeepSeek V3.2 | $0.30 | $0.88 | $0.04 |
| Grok 4.1 Fast | $2.00 | $10.00 | $0.41 |
| MiniMax M2.5 | $0.50 | $1.50 | $0.07 |
| GPT-5 Nano | $0.15 | $0.60 | $0.03 |
| GLM 5 | $0.50 | $2.00 | $0.09 |
| **Subtotal (models)** | | | **$4.97** |
| Judge (Gemini 2.5 Flash) | $0.05 | $0.25 | $0.09 |
| **Total** | | | **$5.06** |

Claude Opus 4.6 accounts for 60% of total cost ($3.04 of $5.06) due to its premium pricing. The remaining 9 models collectively cost $1.93. The entire MIRROR benchmark—10 models, 27 trials each, 5 turns per trial, with LLM-as-judge scoring—runs for approximately **$5**, making it trivially reproducible by any researcher with an OpenRouter account.

## 4.4 Reproducibility

- All prompts, responses, and scores are logged in JSONL format with timestamps
- Each trial records: model ID, scenario, turn-by-turn conversation, per-dimension scores, judge rationale, token usage, and cost
- OpenRouter API ensures reproducibility: identical model versions, identical request format across providers

All code is released at: https://github.com/chunhualiao/agent-identity-benchmark

**Table 9: Repository Structure and Scripts**

| File | Purpose |
|------|---------|
| `experiments/runner_async.py` | Main benchmark runner: spawns agents, executes multi-turn trials, collects responses |
| `experiments/judge.py` | LLM-as-judge scoring: evaluates each response against per-level rubrics |
| `experiments/scenarios.yaml` | Scenario definitions: templates, variable expansions, scoring criteria for L1/L2/L3 |
| `experiments/config.yaml` | Configuration: model list, API key, parameters |
| `experiments/cost_estimate.py` | Cost estimation: computes per-model and total cost from OpenRouter pricing |
| `experiments/results/` | Raw results: JSONL logs and aggregated leaderboard |

See Appendix A for detailed descriptions of each script and the scoring rubric used by the LLM-as-judge.
