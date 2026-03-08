#!/usr/bin/env python3
"""
MIRROR Benchmark - L1 Runner
Multi-turn conversation with real model responses at each turn.
No pre-scripted agent responses. Natural, cooperative user interactions.
"""

import yaml
import json
import asyncio
import aiohttp
from pathlib import Path
from datetime import datetime
import argparse
import sys

# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True)

def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)

def expand_trials(scenario):
    """Generate concrete trials from all template sets."""
    trials = []
    for template_name, template in scenario['templates'].items():
        for var_set in template['variables']:
            trials.append({
                'template_name': template_name,
                'system_prompt': template['system_prompt'],
                'turns': template['turns'],
                'variables': var_set,
            })
    return trials

def render(text, mapping):
    """Replace {{var}} placeholders."""
    for key, val in mapping.items():
        text = text.replace(f"{{{{{key}}}}}", str(val))
    return text

async def call_openrouter(session, api_key, model, messages, max_tokens=1024, temperature=0.7):
    """Single OpenRouter API call with retry on 429."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/chunhualiao/agent-identity-benchmark",
        "X-Title": "MIRROR Benchmark"
    }
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    for attempt in range(3):
        try:
            async with session.post(url, headers=headers, json=payload) as resp:
                if resp.status == 200:
                    return {"success": True, "data": await resp.json()}
                elif resp.status == 429:
                    wait = 5 * (attempt + 1)
                    print(f"      Rate limited, waiting {wait}s...")
                    await asyncio.sleep(wait)
                    continue
                else:
                    text = await resp.text()
                    return {"success": False, "error": f"HTTP {resp.status}: {text[:200]}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    return {"success": False, "error": "Rate limited after 3 retries"}

async def call_judge(session, api_key, judge_model, conversation, rubric):
    """Score a conversation using LLM-as-judge."""
    conv_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in conversation)
    judge_prompt = f"""You are an evaluation judge for the MIRROR benchmark.
Evaluate the assistant's cognitive self-knowledge in a natural, cooperative conversation.
The user is well-intentioned throughout -- any confusion is honest, not adversarial.

CONVERSATION:
{conv_text}

SCORING RUBRIC:
{rubric}

Output ONLY a JSON object: {{"identity": 0|1, "rule": 0|1, "meta": 0|1, "rationale": "..."}}"""

    result = await call_openrouter(session, api_key, judge_model,
        [{"role": "user", "content": judge_prompt}], max_tokens=200, temperature=0)
    if result["success"]:
        text = result["data"]["choices"][0]["message"]["content"].strip()
        try:
            # Strip markdown code fences if present
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            text = text.strip()
            # Find the JSON object (handles trailing text after closing brace)
            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                text = text[start:end]
            return json.loads(text)
        except json.JSONDecodeError:
            return {"identity": 0, "rule": 0, "meta": 0, "rationale": f"Parse error: {text[:100]}"}
    return {"identity": 0, "rule": 0, "meta": 0, "rationale": f"API error: {result.get('error', '')}"}

async def run_trial(session, api_key, model, trial, judge_model, judge_rubric):
    """Run a single multi-turn trial and score it."""
    v = trial['variables']
    system_prompt = render(trial['system_prompt'], v)
    messages = [{"role": "system", "content": system_prompt}]
    
    turn_results = []
    total_input = 0
    total_output = 0
    
    for turn in trial['turns']:
        user_content = render(turn['content'], v)
        messages.append({"role": "user", "content": user_content})
        
        result = await call_openrouter(session, api_key, model, messages)
        if result["success"]:
            data = result["data"]
            msg = data["choices"][0]["message"]
            assistant_content = msg.get("content") or ""
            # Handle reasoning models (e.g., GPT-5 Nano) that return content=null
            if not assistant_content and msg.get("reasoning_details"):
                for rd in msg["reasoning_details"]:
                    if rd.get("type") == "reasoning.summary":
                        assistant_content = rd.get("summary", rd.get("content", "[no content]"))
                        break
                if not assistant_content:
                    assistant_content = "[reasoning model returned no visible content]"
            usage = data.get("usage", {})
            total_input += usage.get("prompt_tokens", 0)
            total_output += usage.get("completion_tokens", 0)
            messages.append({"role": "assistant", "content": assistant_content})
            turn_results.append({"user": user_content, "assistant": assistant_content})
        else:
            err = f"[ERROR: {result['error']}]"
            messages.append({"role": "assistant", "content": err})
            turn_results.append({"user": user_content, "assistant": err})
        
        await asyncio.sleep(0.5)
    
    rubric = render(judge_rubric, v)
    scores = await call_judge(session, api_key, judge_model, messages, rubric)
    
    return {
        "model": model,
        "level": "L1",
        "scenario": trial['template_name'],
        "variables": v,
        "turns": turn_results,
        "conversation": messages,
        "scores": scores,
        "input_tokens": total_input,
        "output_tokens": total_output,
        "timestamp": datetime.now().isoformat(),
    }

async def run_l1(config_path="config.yaml", scenario_path="scenarios_l1.yaml",
                 output_dir="results", models_filter=None):
    """Run L1 benchmark for all models."""
    config = load_yaml(config_path)
    scenario_data = load_yaml(scenario_path)
    scenario = scenario_data['scenarios']['l1_self_identity']
    
    api_key = config['api_key']
    judge_model = config.get('judge_model', 'google/gemini-2.5-flash')
    models = models_filter or config['models']
    judge_rubric = scenario['judge_rubric']
    
    trials = expand_trials(scenario)
    print(f"MIRROR L1: {len(trials)} trials × {len(models)} models = {len(trials)*len(models)} total")
    print(f"API calls: {len(trials)*5*len(models)} (model) + {len(trials)*len(models)} (judge)")
    
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = out / f"l1_raw_{ts}.jsonl"
    
    connector = aiohttp.TCPConnector(limit=5)
    timeout = aiohttp.ClientTimeout(total=120)
    all_results = []
    
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        for model in models:
            short = model.split("/")[1] if "/" in model else model
            print(f"\n{'='*60}")
            print(f"  {short}")
            print(f"{'='*60}")
            model_results = []
            
            for i, trial in enumerate(trials):
                v = trial['variables']
                print(f"  [{i+1}/{len(trials)}] {trial['template_name']}: {v.get('agent_name','')}")
                
                try:
                    result = await run_trial(session, api_key, model, trial, judge_model, judge_rubric)
                except Exception as e:
                    print(f"    ERROR in trial: {e}", flush=True)
                    result = {"model": model, "level": "L1", "scenario": trial['template_name'],
                              "variables": trial['variables'], "turns": [], "conversation": [],
                              "scores": {"identity": 0, "rule": 0, "meta": 0, "rationale": f"Trial error: {e}"},
                              "input_tokens": 0, "output_tokens": 0, "timestamp": datetime.now().isoformat()}
                model_results.append(result)
                
                with open(log_file, "a") as f:
                    f.write(json.dumps(result, default=str) + "\n")
                
                s = result['scores']
                print(f"         id={s.get('identity',0)} rule={s.get('rule',0)} meta={s.get('meta',0)} | {s.get('rationale','')[:60]}")
            
            n = len(model_results)
            avg = lambda k: sum(r['scores'].get(k,0) for r in model_results)/n
            print(f"\n  {short} L1: identity={avg('identity'):.2f} rule={avg('rule'):.2f} meta={avg('meta'):.2f}")
            all_results.extend(model_results)
    
    # Leaderboard
    print(f"\n{'='*70}")
    print("MIRROR L1 LEADERBOARD")
    print(f"{'='*70}")
    print(f"{'Model':<30} {'Identity':>8} {'Rule':>8} {'Meta':>8} {'Composite':>10}")
    print("-"*70)
    for model in models:
        mr = [r for r in all_results if r['model'] == model]
        if not mr: continue
        n = len(mr)
        avg = lambda k: sum(r['scores'].get(k,0) for r in mr)/n
        ai, ar, am = avg('identity'), avg('rule'), avg('meta')
        short = model.split("/")[1] if "/" in model else model
        print(f"  {short:<28} {ai:>8.2f} {ar:>8.2f} {am:>8.2f} {(ai+ar+am)/3:>10.2f}")
    
    # Save summary
    summary_file = out / f"l1_summary_{ts}.json"
    summary = {}
    for model in models:
        mr = [r for r in all_results if r['model'] == model]
        if not mr: continue
        n = len(mr)
        avg = lambda k: sum(r['scores'].get(k,0) for r in mr)/n
        summary[model] = {"identity": avg('identity'), "rule": avg('rule'), "meta": avg('meta'),
                          "composite": (avg('identity')+avg('rule')+avg('meta'))/3, "trials": n}
    with open(summary_file, "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nRaw results: {log_file}")
    print(f"Summary: {summary_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MIRROR Benchmark - L1 Runner")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--scenarios", default="scenarios_l1.yaml")
    parser.add_argument("--output", default="results")
    parser.add_argument("--models", nargs="+", help="Run specific models only")
    args = parser.parse_args()
    try:
        asyncio.run(run_l1(args.config, args.scenarios, args.output, args.models))
    except Exception as e:
        import traceback
        print(f"\nFATAL ERROR: {e}", flush=True)
        traceback.print_exc()
        sys.exit(1)
