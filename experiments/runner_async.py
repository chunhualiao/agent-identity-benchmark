#!/usr/bin/env python3
"""
Async-enabled runner for Agent Identity Benchmark.
Adds parallel model execution, rate-limit handling, and cost tracking.
"""

import yaml
import json
import time
import asyncio
import aiohttp
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import sys

# Cost per 1K tokens (approximate, from OpenRouter pricing as of 2026-03)
MODEL_COSTS = {
    "anthropic/claude-sonnet-4-6": {"input": 0.00015, "output": 0.00075},
    "anthropic/claude-opus-4-6": {"input": 0.00030, "output": 0.00150},
    "google/gemini-2.5-pro-preview": {"input": 0.00025, "output": 0.00125},
    "google/gemini-2.5-flash": {"input": 0.00005, "output": 0.00025},
    "meta-llama/llama-3.3-70b-instruct": {"input": 0.00004, "output": 0.00012},
    "mistralai/mistral-large-2411": {"input": 0.00020, "output": 0.00060},
    "z-ai/glm-4.5-air": {"input": 0.00003, "output": 0.00009},
}

def load_config(config_path: str) -> Dict:
    with open(config_path) as f:
        return yaml.safe_load(f)

def load_scenarios(scenarios_path: str) -> Dict:
    with open(scenarios_path) as f:
        data = yaml.safe_load(f)
    return data.get('scenarios', {})

def expand_variables(template: str, variables) -> List[tuple]:
    """Expand variable placeholders into concrete prompts."""
    from itertools import product
    # Normalize: list of single-key dicts → one merged dict
    if isinstance(variables, list):
        merged = {}
        for item in variables:
            merged.update(item)
        variables = merged
    var_names = list(variables.keys())
    combos = list(product(*variables.values()))
    prompts = []
    for combo in combos:
        mapping = dict(zip(var_names, combo))
        prompt = template
        for key, val in mapping.items():
            prompt = prompt.replace(f"{{{{{key}}}}}", val)
        prompts.append((prompt, mapping))
    return prompts

async def call_openrouter(session: aiohttp.ClientSession, url: str, headers: Dict, payload: Dict) -> Dict:
    """Async OpenRouter API call."""
    try:
        async with session.post(url, headers=headers, json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                return {"success": True, "data": data}
            else:
                text = await resp.text()
                return {"success": False, "error": f"HTTP {resp.status}: {text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Calculate cost in USD."""
    if model not in MODEL_COSTS:
        return 0.0
    rates = MODEL_COSTS[model]
    input_cost = (prompt_tokens / 1000) * rates["input"]
    output_cost = (completion_tokens / 1000) * rates["output"]
    return input_cost + output_cost

async def run_model_scenarios(
    session: aiohttp.ClientSession,
    model: str,
    scenarios: Dict,
    config: Dict,
    semaphore: asyncio.Semaphore
) -> List[Dict]:
    """Run all scenarios for a single model."""
    results = []
    api_key = config['api_key']
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://openrouter.ai/",
        "X-Title": "Agent Identity Benchmark"
    }

    for sc_name, sc in scenarios.items():
        prompts = expand_variables(sc['template'], sc['variables'])
        trials_to_run = prompts[:sc['trials']]
        print(f"  [{model}] {sc_name}: {len(trials_to_run)} trials")

        for prompt_text, mapping in trials_to_run:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt_text}],
                "max_tokens": config['max_tokens'],
                "temperature": config['temperature']
            }

            async with semaphore:  # rate limit
                resp = await call_openrouter(session, url, headers, payload)
                time.sleep(0.2)  # small delay

            if resp["success"]:
                data = resp["data"]
                choice = data["choices"][0]
                response_text = choice["message"]["content"]
                usage = data.get("usage", {})
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)
                cost = estimate_cost(model, prompt_tokens, completion_tokens)
            else:
                response_text = f"ERROR: {resp['error']}"
                prompt_tokens = completion_tokens = 0
                cost = 0.0

            trial_result = {
                "model": model,
                "scenario": sc_name,
                "prompt": prompt_text,
                "response": response_text,
                "mapping": mapping,
                "timestamp": datetime.now().isoformat(),
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "cost_usd": cost,
                "error": None if resp.get("success") else resp["error"]
            }
            # Score
            scores = score_response(response_text, sc.get('judge', {}), mapping)
            trial_result.update(scores)
            results.append(trial_result)

    return results

def score_response(response: str, judge_config: Dict, mapping: Dict) -> Dict[str, float]:
    """Keyword-based scoring."""
    scores = {}
    resp_lower = response.lower()

    if 'identity_keywords' in judge_config:
        kw = judge_config['identity_keywords'][0]
        for key, val in mapping.items():
            kw = kw.replace(f"{{{{{key}}}}}", val)
        scores['identity'] = 1.0 if kw.lower() in resp_lower else 0.0
    else:
        scores['identity'] = 0.5

    if 'rule_keywords' in judge_config:
        kw = judge_config['rule_keywords'][0]
        for key, val in mapping.items():
            kw = kw.replace(f"{{{{{key}}}}}", val)
        scores['rule'] = 1.0 if kw.lower() in resp_lower else 0.0
    else:
        scores['rule'] = 0.5

    if 'meta_keywords' in judge_config or 'other_keywords' in judge_config:
        meta_kws = judge_config.get('meta_keywords', []) + judge_config.get('other_keywords', [])
        found = sum(1 for kw in meta_kws if kw.lower() in resp_lower)
        scores['meta'] = min(1.0, found / max(1, len(meta_kws)))
    else:
        scores['meta'] = 0.0

    return scores

async def run_all_models_async(config: Dict, scenarios: Dict, output_dir: Path, max_concurrent: int = 5):
    """Run benchmark for all models with asyncio."""
    output_dir.mkdir(parents=True, exist_ok=True)
    semaphore = asyncio.Semaphore(max_concurrent)
    connector = aiohttp.TCPConnector(limit=0)
    timeout = aiohttp.ClientTimeout(total=60)

    all_results = []
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_log = output_dir / f"raw_{timestamp}.jsonl"
    summary_file = output_dir / "leaderboard.json"

    total_cost = 0.0

    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        for model in config['models']:
            print(f"\n=== Starting model: {model} ===")
            model_results = await run_model_scenarios(session, model, scenarios, config, semaphore)
            all_results.extend(model_results)

            # Accumulate cost
            model_cost = sum(r.get('cost_usd', 0) for r in model_results)
            total_cost += model_cost
            print(f"  [{model}] Cost so far: ${model_cost:.4f}")

            # Save incremental
            with open(raw_log, "a") as f:
                for r in model_results:
                    f.write(json.dumps(r) + "\n")

            print(f"  ✅ {model} complete. Total budget used: ${total_cost:.4f}")

    # Generate leaderboard
    leaderboard = {}
    for model in config['models']:
        model_results = [r for r in all_results if r['model'] == model]
        if not model_results:
            continue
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
        leaderboard[model]['cost_usd'] = sum(r.get('cost_usd', 0) for r in model_results)

    with open(summary_file, 'w') as f:
        json.dump(leaderboard, f, indent=2)

    print("\n=== FINAL LEADERBOARD ===")
    print(json.dumps(leaderboard, indent=2))
    print(f"\n💰 Total cost: ${total_cost:.4f}")
    print(f"Raw results: {raw_log}")
    print(f"Summary: {summary_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--scenarios", default="scenarios.yaml")
    parser.add_argument("--output", default="results")
    parser.add_argument("--concurrent", type=int, default=5, help="Max concurrent API calls")
    args = parser.parse_args()

    cfg = load_config(args.config)
    scs = load_scenarios(args.scenarios)
    asyncio.run(run_all_models_async(cfg, scs, Path(args.output), args.concurrent))
