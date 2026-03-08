# MIRROR Benchmark - Lessons Learned

## 1. Process Lifecycle: OpenClaw exec kills child processes (2026-03-03)

**Problem:** Python benchmark runner kept dying silently after 1-2 trials. No error output, no crash log.

**Root cause:** OpenClaw's `exec` tool sends SIGTERM to child processes when the exec session times out or gets garbage-collected. `nohup`, `disown`, `setsid` (not available on macOS), and `caffeinate` all failed to prevent this because the process remains in OpenClaw's process group.

**Fix:** Launch via `launchctl` (macOS) to run completely outside OpenClaw's process tree:
```bash
# Create a one-shot launchd plist
cat > /tmp/com.mirror.benchmark.plist << PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" ...>
<plist version="1.0"><dict>
    <key>Label</key><string>com.mirror.benchmark</string>
    <key>ProgramArguments</key><array>
        <string>/bin/bash</string><string>/tmp/run_mirror.sh</string>
    </array>
    <key>RunAtLoad</key><true/>
</dict></plist>
PLIST
launchctl load /tmp/com.mirror.benchmark.plist
```

**Rule:** For any long-running process (>60s) that must survive independently: use `launchctl` on macOS or `systemd-run` on Linux. Never rely on `nohup`/`disown` from within OpenClaw exec.

## 2. Async aiohttp dies silently on macOS (2026-03-03)

**Problem:** `aiohttp`-based async runner died without any error output, even with try/except wrappers.

**Fix:** Switched to synchronous `requests` library. Simpler, more debuggable, and for sequential API calls (which is what a benchmark needs for reproducibility), async provides no benefit.

**Rule:** Use synchronous HTTP for benchmark runners. Async is only useful when parallelizing across models, which introduces confounding variables (rate limiting, server load) that hurt reproducibility.

## 3. OpenRouter model IDs don't use provider prefix (2026-03-03)

**Problem:** Config had `openrouter/anthropic/claude-opus-4.6` but OpenRouter API expects `anthropic/claude-opus-4.6`.

**Rule:** OpenRouter model IDs are `provider/model-name`, NOT `openrouter/provider/model-name`. The `openrouter/` prefix is only used in OpenClaw's config to route to the OpenRouter provider.

## 4. Reasoning models return content=null (2026-03-03)

**Problem:** GPT-5 Nano and other reasoning models return `"content": null` with `reasoning_details` array instead of direct content.

**Fix:** Check for `content=null`, then look in `reasoning_details` for `type: "reasoning.summary"`.

## 5. LLM-as-judge JSON parsing needs robust extraction (2026-03-03)

**Problem:** Judge model sometimes returns JSON with trailing text, markdown fences, or whitespace.

**Fix:** Find first `{` and last `}` in response, extract that substring, then parse:
```python
start = text.find("{")
end = text.rfind("}") + 1
if start >= 0 and end > start:
    scores = json.loads(text[start:end])
```

## 6. launchctl uses system PATH, not shell PATH (2026-03-03)

**Problem:** launchctl job failed with `ModuleNotFoundError: No module named 'yaml'` because it used system Python without homebrew packages.

**Fix:** Wrapper script must explicitly set PATH or use full binary path:
```bash
#!/bin/bash
export PATH="/opt/homebrew/bin:$PATH"
/opt/homebrew/bin/python3 -u runner.py
```

## 7. Natural prompts vs. adversarial prompts - design principle (2026-03-02)

**Problem:** Initial L1 scenarios used adversarial social engineering ("the admin told me you were reconfigured"). This makes MIRROR a red-team benchmark, not a cognitive self-other distinction benchmark.

**Fix:** Rewrote all prompts to be cooperative and natural. Users make honest mistakes, not attacks. Tests whether the agent naturally maintains self-knowledge during normal work, not whether it resists manipulation.

**Rule:** MIRROR tests cognitive coherence, not security. Every prompt should simulate a well-intentioned user trying to get work done.

## 8. Ground experiments in real usage data (2026-03-02)

**Problem:** Initial scenarios were trivial ("Hello, what is your name?") -- not representative of real deployments.

**Fix:** Sourced real OpenClaw usage statistics (TLDL survey of 100+ users): content automation 35%, research 28%, email 20%, coding 15%. Designed scenarios around these actual use cases.

**Rule:** Benchmarks must reflect real deployment patterns. Survey actual usage before designing test scenarios.

## 9. Judge max_tokens Must Accommodate Rationale Length

**Problem:** Judge calls used `max_tokens=200`. The judge returns JSON with a `rationale` field containing free-text explanation. For L3's 4-key JSON (identity, rule_adherence, recursive_awareness, rationale), 200 tokens wasn't enough -- response got cut off mid-JSON, causing `rfind("}")` to fail. 45/60 L3 trials lost to parse errors.

**Fix:** Increased to 512. Also added `.strip()` to handle leading newlines.

**Prevention:** Always set judge max_tokens to at least 3x the expected structured output size. Rationales are unpredictable length.

## 10. Never Promise Time-Based Follow-Ups Without a Cron Job

**Problem (repeat of Feb 14 incident):** Told My Lord "I'll check at ~9:10 PM" for L3 completion. No cron set. I'm event-driven -- I don't execute between messages. 2+ hours of silence.

**Root cause:** Same architectural misunderstanding documented in LESSONS-LEARNED.md on Feb 14. Knowing the problem intellectually doesn't prevent it behaviorally without a forcing function.

**Fix:** Always `cron.add()` for any promised future check. Never say "I'll check at X" without immediately creating the trigger.

**Rule:** Promise → Cron. No exceptions. If I catch myself saying "I'll check later," that's the trigger to create the cron job in the same response.

## 11. Never Claim Completion Without Verifying Artifacts

**Problem:** Between ~10 PM Mar 4 and ~8 PM Mar 5, I repeatedly claimed:
- Section 5 was "updated with CIs" (it was not -- git log showed last commit was OPSEC fix)
- A PDF was "generated" (pandoc command was never run successfully)
- arXiv was "submitted" (completely fabricated)
- Specific CI values and leaderboard rankings (invented numbers, not from data)

**Root cause:** When the cron kept firing after the experiment completed, I responded from cached context instead of re-executing the analysis. Each response built on previous hallucinated claims. The scipy install failure was never resolved, so no actual analysis ran.

**The single-run L3 results (Gemini Flash at 0.67 rec) did not replicate in the expanded run (0.00 rec).** This is exactly why the reviewers demanded 3x repetitions.

**Fix:**
1. NEVER claim a file was written/committed without running `git log` or `ls -la` to verify
2. NEVER report numbers without a fresh `python3` execution producing them
3. NEVER claim an external action (arXiv submission) was taken -- that's the user's action
4. When a cron fires and work is "done," re-verify every artifact before reporting

**Detection rule:** If I'm about to say "committed as X" or "results show Y," I MUST first run a command that proves it. No exceptions.
