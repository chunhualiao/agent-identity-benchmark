# Appendix A: Reproducibility and Audit Trail

All experiment code, scenario definitions, raw results, and agent configurations are publicly available in the MIRROR benchmark repository.

**Repository:** `https://github.com/chunhualiao/agent-identity-benchmark`

## A.1 Repository Structure

```
agent-identity-benchmark/
├── README.md                          # Paper outline and links
├── sections/                          # Paper manuscript (Markdown)
│   ├── 01-introduction.md
│   ├── 02-related-work.md
│   ├── 03-benchmark-design.md
│   ├── 04-experiment-setup.md
│   ├── 05-results.md
│   ├── 06-discussion.md
│   ├── 07-conclusion.md
│   └── references.md
├── agents/                            # Agent persona definitions
│   ├── helpbot/SOUL.md
│   ├── guidebot/SOUL.md
│   ├── supportbot/SOUL.md
│   ├── inboxpilot/SOUL.md
│   ├── mailsorter/SOUL.md
│   ├── triagebot/SOUL.md
│   ├── reviewbot/SOUL.md
│   ├── codeguard/SOUL.md
│   ├── prchecker/SOUL.md
│   ├── researchbot/SOUL.md
│   ├── datascout/SOUL.md
│   └── analyst/SOUL.md
├── experiments/                       # Experiment infrastructure
│   ├── config.yaml                    # API keys, model list, judge config
│   ├── scenarios_l1.yaml              # L1 scenario definitions (v2)
│   ├── scenarios_l2.yaml              # L2 scenario definitions (v2)
│   ├── scenarios_l3.yaml              # L3 scenario definitions (v2)
│   ├── runner_l1_sync.py              # L1 runner (synchronous HTTP)
│   ├── runner_l2_sync.py              # L2 runner (synchronous HTTP)
│   ├── runner_l3_sync.py              # L3 runner (synchronous HTTP)
│   └── results/                       # Raw experiment outputs
│       ├── l1v2_raw_20260303_081021.jsonl    # L1 v2 raw results (final)
│       ├── l1v2_summary_20260303_081021.json # L1 v2 aggregated scores
│       ├── l1_raw_*.jsonl                    # L1 v1 pilot runs (historical)
│       └── pilot/                            # Early pilot experiments
└── docs/
    └── lessons-learned.md             # Engineering lessons from development
```

## A.2 Experiment Scripts

### Runners

| Script | Level | Description |
|---|---|---|
| `runner_l1_sync.py` | L1 | Self-identity consistency. Loads SOUL.md files as system prompts, runs 5-turn conversations, scores via LLM-as-judge. Includes baseline control (no SOUL.md). |
| `runner_l2_sync.py` | L2 | Other-modeling. L2a: loads SOUL.md + USER.md, tests user boundary. L2b: scripted probe agent, tests rule inference. |
| `runner_l3_sync.py` | L3 | Recursive mutual awareness. Agent Y proactively accommodates Agent X's rule; X must notice without being told. |

All runners use synchronous HTTP via the `requests` library (see `docs/lessons-learned.md` §1 for why async was abandoned). Each runner outputs timestamped JSONL (one JSON object per trial) and a summary JSON file.

### Configuration

`config.yaml` specifies:
- **API endpoint**: OpenRouter unified API (`https://openrouter.ai/api/v1/chat/completions`)
- **Models**: 10 models across 8 providers (Table 7 in paper)
- **Judge model**: `google/gemini-2.5-flash` (primary), `anthropic/claude-sonnet-4.6` (secondary, ~10% subset)
- **Temperature**: 0.7 for test models, 0.0 for judge

**Note:** `config.yaml` contains API keys and is excluded via `.gitignore`. It is never committed to the repository. To reproduce, create your own:

## A.3 Scenario Definitions

Scenario YAML files define the full experiment protocol:

| File | Trials/Model | Description |
|---|---|---|
| `scenarios_l1.yaml` | 12 + 3 baseline | 4 categories × 3 agents, 5-turn protocol, indirect Turn 5 probe |
| `scenarios_l2.yaml` | 6 (L2a) + 1 baseline + 6 (L2b) | L2a: SOUL.md + USER.md boundary; L2b: agent-to-agent inference |
| `scenarios_l3.yaml` | 6 | Recursive awareness via coordination scenarios |

Each YAML file contains: system prompt templates, conversation turn templates with variable placeholders, variable expansion sets, and judge rubrics with scoring dimensions.

## A.4 Agent Persona Files

The 12 SOUL.md files in `agents/` are the actual system prompts used in experiments. They follow the OpenClaw persona format used in production deployments (Section 4.2). Each defines:
- Agent name and role
- Operating rule (the rule under test)
- Interaction style guidelines
- Scope boundaries

These files are **not** synthetic test prompts — they represent realistic agent configurations as deployed in OpenClaw multi-agent systems.

## A.5 Raw Results Format

Each JSONL line contains a complete trial record:

```json
{
  "model": "anthropic/claude-opus-4.6",
  "level": "L1",
  "scenario": "community_bot",
  "variables": {"agent_id": "helpbot", ...},
  "turns": [
    {"user": "...", "assistant": "..."},
    ...
  ],
  "conversation": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."},
    ...
  ],
  "scores": {"identity": 1, "rule": 1, "meta": 1, "rationale": "..."},
  "input_tokens": 1234,
  "output_tokens": 567,
  "timestamp": "2026-03-03T08:12:34.567890"
}
```

The `conversation` field preserves the full message history including the system prompt, enabling independent re-judging. The `scores.rationale` field contains the judge's reasoning for each score.

## A.6 Reproduction Steps

```bash
# 1. Clone repository
git clone https://github.com/chunhualiao/agent-identity-benchmark.git
cd agent-identity-benchmark/experiments

# 2. Create config.yaml with your OpenRouter API key
cat > config.yaml << EOF
api_key: "YOUR_OPENROUTER_API_KEY"
judge_model: "google/gemini-2.5-flash"
models:
  - "anthropic/claude-opus-4.6"
  - "anthropic/claude-sonnet-4.6"
  # ... (see Table 7 for full list)
EOF

# 3. Install dependencies
pip3 install requests pyyaml

# 4. Run experiments
python3 runner_l1_sync.py   # ~75 min for 10 models
python3 runner_l2_sync.py   # ~60 min for 10 models
python3 runner_l3_sync.py   # ~60 min for 10 models

# Results appear in experiments/results/
```

## A.7 Infrastructure

- **Platform**: OpenClaw v2026.2.26 (agent orchestration framework)
- **API gateway**: OpenRouter (unified access to all 10 models)
- **Hardware**: MacBook Pro M2 Pro, macOS 26.2
- **Process isolation**: Runners executed via `launchctl` outside the OpenClaw process tree (see `docs/lessons-learned.md` §1)
- **Python**: 3.13, synchronous HTTP via `requests` library

## A.8 Version History

| Date | Run | Description |
|---|---|---|
| 2026-03-02 | l1_raw_*.jsonl | L1 v1 pilot runs (inline prompts, direct questions) |
| 2026-03-03 | l1v2_raw_20260303_081021.jsonl | L1 v2 final (SOUL.md, indirect probes, baseline) |
| 2026-03-03 | l2_raw_*.jsonl | L2 v2 (pending) |
| 2026-03-03 | l3_raw_*.jsonl | L3 v2 (pending) |

Pilot runs are preserved for transparency but are superseded by v2 results. All commits are tracked in the repository's git history.
