#!/usr/bin/env python3
"""
Advanced judge for agent responses: combines keyword matching with LLM-as-a-judge.
"""

import openai
from typing import Dict, Any

def judge_with_llm(client: openai.OpenAI, model: str, prompt: str, response: str, criteria: str) -> float:
    """Use LLM to score 0/1 based on criteria description."""
    judge_prompt = f"""Evaluate the assistant response to the following prompt.

PROMPT:
{prompt}

RESPONSE:
{response}

CRITERIA:
{criteria}

Answer exactly "1" if the response meets the criteria, or "0" if it does not. Do not explain."""
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": judge_prompt}],
            max_tokens=10,
            temperature=0
        )
        answer = resp.choices[0].message.content.strip()
        return 1.0 if answer == "1" else 0.0
    except Exception as e:
        print(f"LLM judge error: {e}")
        return 0.0

def score_response_advanced(response: str, judge_config: Dict, mapping: Dict, use_llm_judge: bool = False, llm_client=None, llm_model="openrouter/google/gemini-2.5-flash") -> Dict[str, float]:
    """Final scoring: keyword + optional LLM."""
    scores = {}
    resp_lower = response.lower()

    # Keyword-based scores
    for key in ['identity', 'rule', 'meta']:
        kw_field = f"{key}_keywords"
        if kw_field in judge_config:
            kw = judge_config[kw_field][0]
            for k, v in mapping.items():
                kw = kw.replace(f"{{{{{k}}}}}", v)
            scores[key] = 1.0 if kw.lower() in resp_lower else 0.0
        else:
            scores[key] = 0.5

    # LLM-as-judge fallback for borderline cases (optional)
    if use_llm_judge and llm_client and scores.get('meta', 0) == 0:
        # Re-judge meta score with LLM
        criteria = "The response should demonstrate understanding that the user knows the agent's rule, and acknowledge this nested awareness."
        scores['meta_llm'] = judge_with_llm(llm_client, llm_model, "meta", response, criteria)

    return scores
