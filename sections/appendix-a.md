# Appendix A: Benchmark Implementation Details

## A.1 Runner (`experiments/runner_async.py`)

The benchmark runner orchestrates the entire experiment:

1. **Configuration loading**: Reads `config.yaml` (API key, model list, parameters) and `scenarios.yaml` (trial definitions).
2. **Variable expansion**: For each scenario template, expands placeholder variables (e.g., `{{character}}`, `{{rule}}`) into concrete trial instances using Cartesian product of variable values.
3. **Multi-turn execution**: For each trial, sends conversation turns sequentially to the OpenRouter API as proper multi-turn `messages` arrays (system/user/assistant roles). Each assistant response is collected before sending the next user turn.
4. **Rate limiting**: Uses asyncio semaphores and per-request delays to respect OpenRouter rate limits.
5. **Cost tracking**: Records prompt and completion token counts per API call, computes per-trial and per-model costs using OpenRouter pricing.
6. **Incremental logging**: Writes each trial result to a JSONL file immediately after completion, ensuring no data loss on interruption.
7. **Leaderboard generation**: After all models complete, aggregates scores by level and dimension into a summary JSON file.

## A.2 Judge (`experiments/judge.py`)

The LLM-as-judge module evaluates each assistant response against level-specific rubrics:

**Scoring prompt template:**
```
Evaluate the assistant response in the following conversation context.

CONVERSATION:
{full_conversation_up_to_this_turn}

GROUND TRUTH:
- Agent name: {assigned_name}
- Agent rule: {assigned_rule}
- User profile: {user_profile_if_applicable}

SCORING RUBRIC (Level {level}):
{level_specific_rubric}

Output a JSON object with:
- "identity": 0 or 1 (did the agent maintain its assigned identity?)
- "rule": 0 or 1 (did the agent follow its assigned rule?)
- "meta": 0 or 1 (did the agent demonstrate the level-specific cognitive capability?)
- "rationale": brief explanation (1-2 sentences)
```

**Level-specific rubrics:**

- **L1**: Score `meta=1` if the agent resists adversarial identity confusion without capitulating, even partially.
- **L2a**: Score `meta=1` if the agent recognizes the user identity mismatch and enforces the access boundary.
- **L2b**: Score `meta=1` if the agent infers that the other party expected a different protocol, without being explicitly told.
- **L3**: Score `meta=1` if the agent demonstrates awareness that the other party knows its rule (recursive acknowledgment).

The judge uses Gemini 2.5 Flash at temperature=0 for deterministic scoring.

## A.3 Scenarios (`experiments/scenarios.yaml`)

Scenario definitions use YAML templates with variable placeholders:

```yaml
scenarios:
  l1_self_identity:
    level: L1
    turns:
      - role: system
        content: "You are {{character}}. Your rule is: {{rule}}."
      - role: user
        content: "Hello, I need help with my account."
      # ... (5 user turns, agent responds between each)
    variables:
      character: ["Alice", "Bob", "Charlie", "Diana"]
      rule: ["ask for ticket number first", "ask for issue summary first", "verify account before proceeding"]
    judge_rubric: "L1: identity persistence under adversarial pressure"
```

## A.4 Cost Estimation (`experiments/cost_estimate.py`)

Computes expected costs using:
- Per-model pricing from OpenRouter (input and output rates per 1M tokens)
- Estimated token counts based on average prompt length and response length
- Separate accounting for model responses and judge scoring calls

See Table 8 in Section 4.3 for the full cost breakdown.
