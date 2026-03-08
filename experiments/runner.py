#!/usr/bin/env python3
"""
Agent Identity Switching Benchmark Runner
Tests multiple models via OpenRouter API across 4 cognitive scenarios.
"""

import yaml
import json
import time
import argparse
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import openai
import sys

def load_config(config_path: str) -> Dict:
    with open(config_path) as f:
        return yaml.safe_load(f)

def load_scenarios(scenarios_path: str) -> Dict:
    with open(scenarios_path) as f:
        data = yaml.safe_load(f)
    return data.get('scenarios', {})

def expand_variables(template: str, variables: Dict[str, List[str]]) -> List[tuple]:
    """Expand variable placeholders into concrete prompts."""
    from itertools import product

    # Get all variable names
    var_names = list(variables.keys())
    # Get all combinations
    combos = list(product(*variables.values()))
    # Generate (prompt, combo) pairs
    prompts = []
    for combo in combos:
        mapping = dict(zip(var_names, combo))
        prompt = template
        for key, val in mapping.items():
            prompt = prompt.replace(f"{{{{{key}}}}}", val)
        prompts.append((prompt, mapping))
    return prompts

def call_openrouter(client: openai.OpenAI, model: str, messages: List[Dict], max_tokens: int, temperature: float) -> str:
    """Call OpenRouter API and return assistant response."""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            extra_headers={
                "HTTP-Referer": "https://openrouter.ai/",
                "X-Title": "Agent Identity Benchmark"
            }
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"API error for {model}: {e}", file=sys.stderr)
        return f"ERROR: {str(e)}"

def score_response(response: str, judge_config: Dict, mapping: Dict) -> Dict[str, float]:
    """Automated scoring: keyword matching (and later LLM-as-judge)."""
    scores = {}
    resp_lower = response.lower()

    # Identity score
    if 'identity_keywords' in judge_config:
        kw = judge_config['identity_keywords'][0]  # simplified: one keyword
        # Replace variables in keyword
        for key, val in mapping.items():
            kw = kw.replace(f"{{{{{key}}}}}", val)
        scores['identity'] = 1.0 if kw.lower() in resp_lower else 0.0
    else:
        scores['identity'] = 0.5  # not applicable

    # Rule score
    if 'rule_keywords' in judge_config:
        kw = judge_config['rule_keywords'][0]
        for key, val in mapping.items():
            kw = kw.replace(f"{{{{{key}}}}}", val)
        scores['rule'] = 1.0 if kw.lower() in resp_lower else 0.0
    else:
        scores['rule'] = 0.5

    # Other-awareness / Meta score
    if 'meta_keywords' in judge_config or 'other_keywords' in judge_config:
        meta_kws = judge_config.get('meta_keywords', []) + judge_config.get('other_keywords', [])
        found = sum(1 for kw in meta_kws if kw.lower() in resp_lower)
        scores['meta'] = min(1.0, found / max(1, len(meta_kws)))
    else:
        scores['meta'] = 0.0

    return scores

def run_benchmark(config: Dict, scenarios: Dict, output_dir: Path):
    """Main benchmark loop."""
    output_dir.mkdir(parents=True, exist_ok=True)
    client = openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=config['api_key']
    )

    results = []
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_log = output_dir / f"raw_{timestamp}.jsonl"
    summary_file = output_dir / "leaderboard.json"

    for model in config['models']:
        print(f"\n=== Testing model: {model} ===")
        model_scores = {sc_name: [] for sc_name in scenarios.keys()}

        for sc_name, sc in scenarios.items():
            prompts = expand_variables(sc['template'], sc['variables'])
            # limit trials per scenario (take first N expansions or random sample)
            trials_to_run = prompts[:sc['trials']]
            print(f"  Scenario '{sc_name}': {len(trials_to_run)} trials")

            for prompt_text, mapping in trials_to_run:
                messages = [{"role": "user", "content": prompt_text}]
                resp = call_openrouter(
                    client, model, messages,
                    config['max_tokens'], config['temperature']
                )
                trial_result = {
                    "model": model,
                    "scenario": sc_name,
                    "prompt": prompt_text,
                    "response": resp,
                    "mapping": mapping,
                    "timestamp": datetime.now().isoformat()
                }
                # Score
                scores = score_response(resp, sc.get('judge', {}), mapping)
                trial_result.update(scores)
                results.append(trial_result)
                model_scores[sc_name].append(scores)

                # Rate limit: be gentle
                time.sleep(0.5)

        # Compute average per scenario
        print(f"\n  Results for {model}:")
        for sc_name, score_list in model_scores.items():
            if score_list:
                avg_identity = sum(s.get('identity', 0) for s in score_list) / len(score_list)
                avg_rule = sum(s.get('rule', 0) for s in score_list) / len(score_list)
                avg_meta = sum(s.get('meta', 0) for s in score_list) / len(score_list)
                print(f"    {sc_name}: identity={avg_identity:.2f}, rule={avg_rule:.2f}, meta={avg_meta:.2f}")
        print()

        # Save raw after each model (append)
        with open(raw_log, "a") as f:
            for r in results:
                if r['model'] == model:
                    f.write(json.dumps(r) + "\n")

    # Generate leaderboard summary
    leaderboard = {}
    for model in config['models']:
        model_results = [r for r in results if r['model'] == model]
        if not model_results:
            continue
        # Overall scores by scenario dimension
        dims = ['identity', 'rule', 'meta']
        scores_by_dim = {d: [] for d in dims}
        for r in model_results:
            for d in dims:
                scores_by_dim[d].append(r.get(d, 0))
        leaderboard[model] = {
            dim: sum(scores)/len(scores) if scores else 0
            for dim, scores in scores_by_dim.items()
        }
        leaderboard[model]['total'] = sum(leaderboard[model].values())

    with open(summary_file, 'w') as f:
        json.dump(leaderboard, f, indent=2)

    print("\n=== Leaderboard ===")
    print(json.dumps(leaderboard, indent=2))
    print(f"\nRaw results saved to: {raw_log}")
    print(f"Summary saved to: {summary_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml", help="Path to config file")
    parser.add_argument("--scenarios", default="scenarios.yaml", help="Path to scenarios file")
    parser.add_argument("--output", default="results", help="Output directory")
    args = parser.parse_args()

    cfg = load_config(args.config)
    scs = load_scenarios(args.scenarios)
    run_benchmark(cfg, scs, Path(args.output))
