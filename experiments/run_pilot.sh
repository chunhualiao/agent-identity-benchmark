#!/bin/bash
# Pilot run: test 3 models with reduced trials to validate benchmark design

set -e

echo "=== Agent Identity Benchmark: PILOT RUN ==="
echo "Models: Claude Sonnet, Gemini Flash, Llama 70b"
echo "Trials: 5 per scenario (adjustable)"
echo ""

# Check config exists
if [ ! -f config.yaml ]; then
  echo "❌ config.yaml not found. Run from project root."
  exit 1
fi

# Check API key placeholder
if grep -q "REPLACE_WITH_YOUR_KEY" config.yaml; then
  echo "❌ Please edit config.yaml and set your OpenRouter API key."
  exit 1
fi

# Optional: set trial override via env
TRIALS="${PILOT_TRIALS:-5}"

# Create a temporary pilot config that limits trials
python3 - <<PY > .pilot_config.yaml
import yaml, sys
cfg = yaml.safe_load(open('config.yaml'))
cfg['models'] = [
    "openrouter/anthropic/claude-sonnet-4-6",
    "openrouter/google/gemini-2.5-flash",
    "openrouter/meta-llama/llama-3.3-70b-instruct"
]
# Override trial count in scenarios
scs = yaml.safe_load(open('scenarios.yaml'))
for name in scs.get('scenarios', {}):
    scs['scenarios'][name]['trials'] = int("$TRIALS")
yaml.dump(scs, open('.pilot_scenarios.yaml', 'w'))
print("Pilot config: 3 models, ${TRIALS} trials each")
PY

echo "Starting pilot..."
python3 runner_async.py \
  --config config.yaml \
  --scenarios .pilot_scenarios.yaml \
  --output results/pilot \
  --concurrent 3

echo ""
echo "✅ Pilot complete. Check results/pilot/leaderboard.json"
