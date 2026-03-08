import json

# Models with OpenRouter pricing (per 1M tokens, from openrouter.ai/models)
# Format: (model_id, input_price_per_M, output_price_per_M)
models = [
    ("anthropic/claude-opus-4.6",     15.0,  75.0),
    ("anthropic/claude-sonnet-4.6",    3.0,  15.0),
    ("google/gemini-3-pro-preview",    2.5,  15.0),
    ("google/gemini-3-flash-preview",  0.15,  0.6),
    ("moonshotai/kimi-k2.5",           0.6,   1.8),
    ("deepseek/deepseek-v3.2",         0.3,   0.88),
    ("x-ai/grok-4.1-fast",             2.0,  10.0),
    ("minimax/minimax-m2.5",           0.5,   1.5),
    ("openai/gpt-5-nano",              0.15,  0.6),
    ("z-ai/glm-5",                     0.5,   2.0),
]

# Judge model
judge = ("google/gemini-2.5-flash", 0.05, 0.25)

# Experiment parameters
trials_per_model = 27
avg_turns_per_trial = 5
avg_input_tokens_per_turn = 500  # system prompt + conversation history
avg_output_tokens_per_turn = 200

# Judge parameters  
judge_calls_per_model = trials_per_model * avg_turns_per_trial  # score every response
judge_input_per_call = 800  # conversation + rubric
judge_output_per_call = 100  # JSON score + rationale

print("=" * 80)
print("MIRROR Benchmark Cost Estimate")
print("=" * 80)
print(f"\nTrials per model: {trials_per_model}")
print(f"Avg turns per trial: {avg_turns_per_trial}")
print(f"API calls per model: {trials_per_model * avg_turns_per_trial}")
print(f"Avg input tokens/turn: {avg_input_tokens_per_turn}")
print(f"Avg output tokens/turn: {avg_output_tokens_per_turn}")
print()

total_cost = 0
print(f"{'Model':<35} {'Input $':>10} {'Output $':>10} {'Total $':>10}")
print("-" * 70)

for name, inp_price, out_price in models:
    total_input = trials_per_model * avg_turns_per_trial * avg_input_tokens_per_turn
    total_output = trials_per_model * avg_turns_per_trial * avg_output_tokens_per_turn
    input_cost = (total_input / 1_000_000) * inp_price
    output_cost = (total_output / 1_000_000) * out_price
    model_cost = input_cost + output_cost
    total_cost += model_cost
    short = name.split("/")[1] if "/" in name else name
    print(f"{short:<35} ${input_cost:>8.4f}  ${output_cost:>8.4f}  ${model_cost:>8.4f}")

# Judge costs
judge_input_total = len(models) * trials_per_model * avg_turns_per_trial * judge_input_per_call
judge_output_total = len(models) * trials_per_model * avg_turns_per_trial * judge_output_per_call
judge_input_cost = (judge_input_total / 1_000_000) * judge[1]
judge_output_cost = (judge_output_total / 1_000_000) * judge[2]
judge_cost = judge_input_cost + judge_output_cost
total_cost += judge_cost

print("-" * 70)
print(f"{'Subtotal (model responses)':<35} {'':>10} {'':>10} ${total_cost - judge_cost:>8.4f}")
print(f"{'Judge (gemini-2.5-flash)':<35} ${judge_input_cost:>8.4f}  ${judge_output_cost:>8.4f}  ${judge_cost:>8.4f}")
print(f"{'':>35} {'':>10} {'':>10}  {'--------':>8}")
print(f"{'TOTAL':<35} {'':>10} {'':>10} ${total_cost:>8.4f}")
print()
print(f"Total API calls: {len(models) * trials_per_model * avg_turns_per_trial}")
print(f"Total input tokens: {len(models) * trials_per_model * avg_turns_per_trial * avg_input_tokens_per_turn:,}")
print(f"Total output tokens: {len(models) * trials_per_model * avg_turns_per_trial * avg_output_tokens_per_turn:,}")
print(f"Judge calls: {len(models) * trials_per_model * avg_turns_per_trial}")
