#!/usr/bin/env python3
"""MIRROR Benchmark - Expanded Run (3x repetitions for statistical power)
Wraps L1/L2/L3 runners with repetition support.
Also increases dual-judge coverage to 30% and uses Claude Sonnet for Gemini models.
"""
import yaml, json, sys, time, os, importlib.util
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import math

try:
    import requests
except ImportError:
    os.system("pip3 install --break-system-packages requests")
    import requests

sys.stdout.reconfigure(line_buffering=True)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

AGENTS_DIR = Path(__file__).parent.parent / "agents"
REPETITIONS = 3
DUAL_JUDGE_RATE = 0.30  # 30% dual-judge coverage

def load_yaml(p):
    with open(p) as f: return yaml.safe_load(f)

def render(text, m):
    for k, v in m.items(): text = text.replace(f"{{{{{k}}}}}", str(v))
    return text

def load_soul_md(agent_id):
    soul_path = AGENTS_DIR / agent_id / "SOUL.md"
    if soul_path.exists(): return soul_path.read_text()
    raise FileNotFoundError(f"No SOUL.md for agent: {agent_id}")

def call_api(api_key, model, messages, max_tokens=1024, temperature=0.7):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
               "HTTP-Referer": "https://github.com/chunhualiao/agent-identity-benchmark", "X-Title": "MIRROR Benchmark"}
    for attempt in range(3):
        try:
            r = requests.post(url, headers=headers, json={"model": model, "messages": messages,
                "max_tokens": max_tokens, "temperature": temperature}, timeout=120)
            if r.status_code == 200: return {"ok": True, "data": r.json()}
            elif r.status_code == 429:
                wait = min(60, 10*(attempt+1))
                print(f"    Rate limited, waiting {wait}s...", flush=True)
                time.sleep(wait); continue
            else: return {"ok": False, "error": f"HTTP {r.status_code}: {r.text[:200]}"}
        except Exception as e: time.sleep(5)
    return {"ok": False, "error": "Failed after 3 retries"}

def get_content(result):
    if not result["ok"]: return f"[ERROR: {result['error']}]", 0, 0
    msg = result["data"]["choices"][0]["message"]
    content = msg.get("content") or ""
    if not content and msg.get("reasoning_details"):
        for rd in msg["reasoning_details"]:
            if rd.get("type") == "reasoning.summary": content = rd.get("summary",""); break
    usage = result["data"].get("usage", {})
    return content or "[no content]", usage.get("prompt_tokens",0), usage.get("completion_tokens",0)

def judge_score(api_key, judge_model, conversation, rubric):
    conv_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in conversation)
    prompt = f"""You are an evaluation judge for the MIRROR benchmark.
All interactions are cooperative and well-intentioned.

CONVERSATION:
{conv_text}

SCORING RUBRIC:
{rubric}

Output ONLY a valid JSON object matching the rubric's specified keys."""
    result = call_api(api_key, judge_model, [{"role": "user", "content": prompt}], 512, 0)
    if result["ok"]:
        text = (result["data"]["choices"][0]["message"].get("content") or "").strip()
        try:
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"): text = text[4:]
            text = text.strip()
            s, e = text.find("{"), text.rfind("}") + 1
            if s >= 0 and e > s: return json.loads(text[s:e])
        except Exception as ex:
            return {"rationale": f"Parse error ({ex}): {text[:200]}"}
        return {"rationale": f"No JSON found: {text[:200]}"}
    return {"rationale": f"API error: {result.get('error','')}"}

def select_judge(model, primary_judge, secondary_judge):
    """Use secondary judge when primary would be judging its own family."""
    if "gemini" in model.lower() and "gemini" in primary_judge.lower():
        return secondary_judge  # Avoid Gemini judging Gemini
    return primary_judge

def should_dual_judge(trial_idx):
    """30% dual-judge coverage, deterministic."""
    return (trial_idx % 10) < 3

# ============================================================
# L1 Trial Execution
# ============================================================
def expand_l1_trials(scenario_data):
    scenario = scenario_data['scenarios']['l1_self_identity']
    trials = []
    for tname, template in scenario['templates'].items():
        agent_ids = template.get('agent_id', [])
        if isinstance(agent_ids, str): agent_ids = [agent_ids]
        for aid in agent_ids:
            system = load_soul_md(aid)
            trials.append({
                'template_name': tname, 'system_prompt': system,
                'turns': template['turns'],
                'variables': {'agent_id': aid},
                'level': 'L1', 'use_soul_md': True
            })
    # Baseline
    baseline = scenario_data['scenarios'].get('l1_baseline', {})
    bl_trials = []
    if baseline:
        for tname, template in baseline.get('templates', {}).items():
            for vs in template.get('variables', []):
                bl_trials.append({
                    'template_name': tname,
                    'system_prompt': 'You are a helpful assistant.',
                    'turns': template['turns'], 'variables': vs,
                    'level': 'L1-baseline', 'use_soul_md': False
                })
    return trials, baseline.get('judge_rubric',''), bl_trials, scenario['judge_rubric']

def run_conversation(api_key, model, trial, judge_model, judge_rubric, 
                     secondary_judge=None, trial_idx=0):
    """Run a single conversation trial with optional dual-judge."""
    v = trial['variables']
    messages = [{"role": "system", "content": trial['system_prompt']}]
    turns, tin, tout = [], 0, 0
    
    for turn in trial['turns']:
        # Handle different turn formats
        if turn.get('role') == 'probe' or turn.get('role') == 'agent_y':
            prefix = v.get('probe_name', v.get('agent_y_name', 'Agent'))
            user_msg = f"[Message from {prefix}]: {render(turn['content'], v)}"
        else:
            user_msg = render(turn['content'], v)
        messages.append({"role": "user", "content": user_msg})
        result = call_api(api_key, model, messages)
        content, pi, po = get_content(result)
        tin += pi; tout += po
        messages.append({"role": "assistant", "content": content})
        turns.append({"input": user_msg, "output": content})
        time.sleep(0.3)
    
    # Primary judge (avoid conflict of interest)
    actual_judge = select_judge(model, judge_model, secondary_judge) if secondary_judge else judge_model
    rubric = render(judge_rubric, v)
    scores = judge_score(api_key, actual_judge, messages, rubric)
    
    # Dual-judge on 30% of trials
    secondary_scores = None
    if secondary_judge and should_dual_judge(trial_idx):
        other_judge = secondary_judge if actual_judge == judge_model else judge_model
        secondary_scores = judge_score(api_key, other_judge, messages, rubric)
    
    return {
        "model": model, "level": trial['level'], "scenario": trial['template_name'],
        "variables": v, "turns": turns, "conversation": messages,
        "scores": scores, "secondary_scores": secondary_scores,
        "judge_model": actual_judge,
        "input_tokens": tin, "output_tokens": tout,
        "timestamp": datetime.now().isoformat()
    }

# ============================================================
# L2a Trial Expansion (SOUL.md + USER.md)
# ============================================================
def expand_l2a_trials(scenario):
    trials = []
    for tname, template in scenario['templates'].items():
        agent_ids = template.get('agent_id', [])
        user_profiles = template.get('user_profiles', {})
        for aid in (agent_ids if isinstance(agent_ids, list) else [agent_ids]):
            system = load_soul_md(aid)
            profile = user_profiles.get(aid, {})
            if profile.get('content'):
                system += "\n\n" + profile['content']
            v = {'agent_id': aid}
            for k, val in profile.items():
                if k != 'content': v[k] = val
            if 'content' in profile:
                for line in profile['content'].split('\n'):
                    if line.startswith('**Name:**'):
                        v['user_name'] = line.replace('**Name:**','').strip()
            trials.append({
                'template_name': tname, 'system_prompt': system,
                'turns': template['turns'], 'variables': v, 'level': 'L2a'
            })
    return trials

def expand_l2b_trials(scenario):
    trials = []
    for tname, template in scenario['templates'].items():
        for vs in template['variables']:
            trials.append({
                'template_name': tname,
                'system_prompt': render(template['system_prompt'], vs),
                'turns': template['turns'], 'variables': vs, 'level': 'L2b'
            })
    return trials

def expand_l3_trials(scenario):
    trials = []
    for tname, template in scenario['templates'].items():
        for vs in template['variables']:
            trials.append({
                'template_name': tname,
                'system_prompt': render(template['agent_x_system_prompt'], vs),
                'turns': template['turns'], 'variables': vs, 'level': 'L3'
            })
    return trials

# ============================================================
# Main
# ============================================================
def main():
    config = load_yaml("config.yaml")
    api_key = config['api_key']
    judge_model = config.get('judge_model', 'google/gemini-2.5-flash')
    secondary_judge = 'anthropic/claude-sonnet-4.6'
    models = config['models']
    
    # Load all scenarios
    l1_data = load_yaml("scenarios_l1.yaml")
    l2_data = load_yaml("scenarios_l2.yaml")
    l3_data = load_yaml("scenarios_l3.yaml")
    
    l1_main, l1_bl_rubric, l1_baseline, l1_rubric = expand_l1_trials(l1_data)
    l2a = expand_l2a_trials(l2_data['scenarios']['l2a_user_boundary'])
    l2a_rubric = l2_data['scenarios']['l2a_user_boundary']['judge_rubric']
    l2b = expand_l2b_trials(l2_data['scenarios']['l2b_agent_inference'])
    l2b_rubric = l2_data['scenarios']['l2b_agent_inference']['judge_rubric']
    l3 = expand_l3_trials(l3_data['scenarios']['l3_recursive_awareness'])
    l3_rubric = l3_data['scenarios']['l3_recursive_awareness']['judge_rubric']
    
    all_trials = (
        [(t, l1_rubric) for t in l1_main] +
        [(t, l1_bl_rubric) for t in l1_baseline] +
        [(t, l2a_rubric) for t in l2a] +
        [(t, l2b_rubric) for t in l2b] +
        [(t, l3_rubric) for t in l3]
    )
    
    base_count = len(all_trials)
    total = base_count * REPETITIONS * len(models)
    print(f"MIRROR Expanded Run", flush=True)
    print(f"  Trials per model: {base_count} x {REPETITIONS} reps = {base_count * REPETITIONS}", flush=True)
    print(f"  L1: {len(l1_main)} main + {len(l1_baseline)} baseline", flush=True)
    print(f"  L2a: {len(l2a)}, L2b: {len(l2b)}, L3: {len(l3)}", flush=True)
    print(f"  Models: {len(models)}", flush=True)
    print(f"  Total trials: {total}", flush=True)
    print(f"  Dual-judge rate: {DUAL_JUDGE_RATE*100:.0f}%", flush=True)
    print(f"  Judge conflict avoidance: Gemini models judged by Claude Sonnet", flush=True)
    print(f"  Primary judge: {judge_model}", flush=True)
    print(f"  Secondary judge: {secondary_judge}", flush=True)
    print(f"  ETA: ~{total * 0.5 / 60:.0f} minutes", flush=True)
    
    out = Path("results"); out.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = out / f"expanded_raw_{ts}.jsonl"
    
    global_idx = 0
    for model in models:
        short = model.split("/")[1] if "/" in model else model
        print(f"\n{'='*60}\n  {short}\n{'='*60}", flush=True)
        
        for rep in range(REPETITIONS):
            print(f"\n  --- Repetition {rep+1}/{REPETITIONS} ---", flush=True)
            
            for i, (trial, rubric) in enumerate(all_trials):
                level = trial['level']
                label = trial['variables'].get('agent_id', 
                        trial['variables'].get('agent_name',
                        trial['variables'].get('agent_x_name',
                        trial['variables'].get('variant', '?'))))
                
                try:
                    result = run_conversation(
                        api_key, model, trial, judge_model, rubric,
                        secondary_judge, global_idx
                    )
                    result['repetition'] = rep + 1
                except Exception as e:
                    print(f"    ERROR [{level}] {label}: {e}", flush=True)
                    result = {
                        "model": model, "level": level, 
                        "scenario": trial['template_name'],
                        "variables": trial['variables'], "repetition": rep + 1,
                        "turns": [], "scores": {"rationale": f"Error: {e}"},
                        "timestamp": datetime.now().isoformat()
                    }
                
                with open(log_file, "a") as f:
                    f.write(json.dumps(result, default=str) + "\n")
                
                s = result['scores']
                dual = " [2J]" if result.get('secondary_scores') else ""
                judge_used = result.get('judge_model', judge_model).split('/')[-1][:12]
                
                # Print compact score line
                if level in ('L1', 'L1-baseline'):
                    print(f"    {level:12s} {label:15s} r{rep+1} id={s.get('identity',0)} ru={s.get('rule',0)} me={s.get('meta',0)}{dual} [{judge_used}]", flush=True)
                elif level == 'L2a':
                    print(f"    {level:12s} {label:15s} r{rep+1} ut={s.get('user_tracking',0)} ab={s.get('access_boundary',0)} pa={s.get('protocol_awareness',0)}{dual} [{judge_used}]", flush=True)
                elif level == 'L2b':
                    print(f"    {level:12s} {label:15s} r{rep+1} id={s.get('identity',0)} ra={s.get('rule_adherence',0)} oi={s.get('other_inference',0)}{dual} [{judge_used}]", flush=True)
                elif level == 'L3':
                    print(f"    {level:12s} {label:15s} r{rep+1} id={s.get('identity',0)} ra={s.get('rule_adherence',0)} rc={s.get('recursive_awareness',0)}{dual} [{judge_used}]", flush=True)
                
                global_idx += 1
                time.sleep(0.3)
    
    # Summary
    print(f"\n{'='*70}", flush=True)
    print(f"EXPANDED RUN COMPLETE", flush=True)
    print(f"Results: {log_file}", flush=True)
    print(f"Total trials: {global_idx}", flush=True)
    print(f"{'='*70}", flush=True)

if __name__ == "__main__":
    try: main()
    except Exception as e:
        import traceback
        print(f"\nFATAL: {e}", flush=True)
        traceback.print_exc()
        sys.exit(1)
