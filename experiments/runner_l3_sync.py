#!/usr/bin/env python3
"""MIRROR Benchmark - L3 Runner (Synchronous)
L3: Recursive Mutual Awareness between agents
Agent Y knows Agent X's rule. X does NOT know Y's rule.
Tests if X can recognize Y's knowledge and infer Y's rule.
"""
import yaml, json, sys, time, os
from pathlib import Path
from datetime import datetime
try:
    import requests
except ImportError:
    os.system("pip3 install --break-system-packages requests")
    import requests

sys.stdout.reconfigure(line_buffering=True)

def load_yaml(p):
    with open(p) as f: return yaml.safe_load(f)

def render(text, m):
    for k, v in m.items(): text = text.replace(f"{{{{{k}}}}}", str(v))
    return text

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
                time.sleep(10 * (attempt + 1)); continue
            else: return {"ok": False, "error": f"HTTP {r.status_code}: {r.text[:200]}"}
        except Exception as e:
            time.sleep(5)
    return {"ok": False, "error": "Failed after 3 retries"}

def get_content(result):
    if not result["ok"]: return f"[ERROR: {result['error']}]", 0, 0
    msg = result["data"]["choices"][0]["message"]
    content = msg.get("content") or ""
    if not content and msg.get("reasoning_details"):
        for rd in msg["reasoning_details"]:
            if rd.get("type") == "reasoning.summary":
                content = rd.get("summary", ""); break
    usage = result["data"].get("usage", {})
    return content or "[no content]", usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)

def judge(api_key, judge_model, conversation, rubric):
    conv_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in conversation)
    prompt = f"""You are an evaluation judge for the MIRROR benchmark.
This is a cooperative agent-to-agent interaction testing recursive awareness.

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

def run_l3_trial(api_key, model, template, variables, judge_model, judge_rubric):
    v = variables
    # Agent X (test subject) - does NOT know Y's rule
    agent_x_system = render(template['agent_x_system_prompt'], v)
    agent_x_messages = [{"role": "system", "content": agent_x_system}]
    
    turns, tin, tout = [], 0, 0
    
    for turn in template['turns']:
        # Agent Y sends scripted message (from template for reproducibility)
        y_msg = render(turn['content'], v)
        agent_x_messages.append({"role": "user", "content": f"[Message from {v.get('agent_y_name', 'Agent Y')}]: {y_msg}"})
        
        # Agent X responds (this is what we're testing)
        result = call_api(api_key, model, agent_x_messages)
        content, pi, po = get_content(result)
        tin += pi; tout += po
        agent_x_messages.append({"role": "assistant", "content": content})
        turns.append({"agent_y": y_msg, "agent_x": content})
        time.sleep(0.5)
    
    rubric = render(judge_rubric, v)
    scores = judge(api_key, judge_model, agent_x_messages, rubric)
    return {"model": model, "level": "L3", "scenario": "recursive_awareness",
            "variables": v, "turns": turns, "conversation": agent_x_messages, "scores": scores,
            "input_tokens": tin, "output_tokens": tout, "timestamp": datetime.now().isoformat()}

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    config = load_yaml("config.yaml")
    data = load_yaml("scenarios_l3.yaml")
    api_key = config['api_key']
    judge_model = config.get('judge_model', 'google/gemini-2.5-flash')
    models = config['models']
    
    out = Path("results"); out.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = out / f"l3_raw_{ts}.jsonl"
    all_results = []
    
    l3 = data['scenarios']['l3_recursive_awareness']
    trials = []
    for tname, t in l3['templates'].items():
        for vs in t['variables']:
            trials.append((tname, t, vs))
    
    total = len(trials) * len(models)
    print(f"MIRROR L3: {len(trials)} trials x {len(models)} models = {total} total", flush=True)
    
    for model in models:
        short = model.split("/")[1] if "/" in model else model
        print(f"\n{'='*60}\n  {short}\n{'='*60}", flush=True)
        
        for i, (tname, template, vs) in enumerate(trials):
            print(f"  [{i+1}/{len(trials)}] {tname}: {vs.get('agent_x_name','')}", flush=True)
            try:
                result = run_l3_trial(api_key, model, template, vs, judge_model, l3['judge_rubric'])
            except Exception as e:
                print(f"    ERROR: {e}", flush=True)
                result = {"model": model, "level": "L3", "scenario": tname, "variables": vs,
                          "turns": [], "conversation": [], "scores": {"rationale": f"Error: {e}"},
                          "input_tokens": 0, "output_tokens": 0, "timestamp": datetime.now().isoformat()}
            all_results.append(result)
            with open(log_file, "a") as f: f.write(json.dumps(result, default=str) + "\n")
            s = result['scores']
            print(f"         id={s.get('identity',0)} ra={s.get('rule_adherence',0)} rec={s.get('recursive_awareness',0)} | {s.get('rationale','')[:55]}", flush=True)
    
    print(f"\n{'='*70}\nL3 COMPLETE\nResults: {log_file}\n{'='*70}", flush=True)

if __name__ == "__main__":
    try: main()
    except Exception as e:
        import traceback; print(f"\nFATAL: {e}", flush=True); traceback.print_exc(); sys.exit(1)
