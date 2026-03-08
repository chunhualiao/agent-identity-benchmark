# MIRROR: A Benchmark for Cognitive Self-Other Distinction in Multi-Agent LLM Systems

**Authors**: Chunhua Liao  
**Date**: March 2026  
**Status**: Draft v0.1

---

## Abstract

Multi-agent LLM systems are entering production at unprecedented scale, yet we lack benchmarks for the cognitive prerequisites of reliable agent cooperation. Current suites (AgentBench, GAIA, SWE-bench) measure task performance but ignore whether agents can distinguish themselves from others, maintain identity under pressure, or model their collaborators—capabilities that become critical in complex multi-agent deployments.

This paper addresses this gap with three contributions. First, we establish a deployment scenario taxonomy (S0–S5) spanning single-agent/single-user through fully autonomous multi-agent configurations, and derive the cognitive requirements each demands. Second, we introduce MIRROR (Measuring Identity Resilience and Recursive Other-Recognition), a three-level cognitive hierarchy—L1 (self-identity consistency), L2 (other-modeling), L3 (recursive mutual awareness)—operationalized into concrete evaluation protocols for LLM agents. Third, we evaluate ten frontier LLMs using OpenClaw's production multi-agent infrastructure, producing the first empirical leaderboard of agent cognitive capabilities beyond task performance.

Our results reveal three key findings. L1 and L2 are near-ceiling for frontier models: six of ten achieve perfect L1 scores and nine achieve perfect L2 scores, confirming that basic identity maintenance and user-boundary enforcement are largely solved. A critical practical finding: structured persona configuration (SOUL.md) substantially reduces identity failure rates relative to generic prompts, with five models scoring higher under structured personas than without. L3 recursive mutual awareness reveals genuine differentiation, with scores ranging from 0.00 to 0.67—Gemini 3 Flash leads overall (aggregate 0.95) while Claude Opus and Sonnet score 0.00 on recursive awareness despite perfect L1/L2 performance. L3 performance is not predicted by L1/L2, indicating recursive awareness is a structurally distinct capability. Results map directly to deployment guidance across the S0–S5 scenario taxonomy.

---

## Paper Sections

| # | Section | Status |
|---|---------|--------|
| 1 | [Introduction](sections/01-introduction.md) | Draft |
| 2 | [Related Work](sections/02-related-work.md) | Draft |
| 3 | [Benchmark Design](sections/03-benchmark-design.md) | Draft |
| 4 | [Experimental Setup](sections/04-experimental-setup.md) | Draft |
| 5 | [Results](sections/05-results.md) | Pending |
| 6 | [Discussion](sections/06-discussion.md) | Outline |
| 7 | [Conclusion](sections/07-conclusion.md) | Pending |
| - | [References](sections/references.md) | Draft |
| A | [Appendix A: Reproducibility & Audit Trail](sections/appendix-a-reproducibility.md) | Draft |
| B | [Appendix B: Judge Prompts & Scoring Rubrics](sections/appendix-b-judge-prompts.md) | Draft |

---

## Repository Structure

```
├── README.md                 ← This file (paper outline + abstract)
├── sections/                 ← Paper sections (Markdown)
│   ├── 01-introduction.md
│   ├── 02-related-work.md
│   ├── 03-benchmark-design.md
│   ├── 04-experimental-setup.md
│   ├── 05-results.md
│   ├── 06-discussion.md
│   ├── 07-conclusion.md
│   └── references.md
├── experiments/              ← Benchmark code + data
│   ├── config.yaml
│   ├── scenarios.yaml
│   ├── runner_async.py
│   ├── judge.py
│   └── results/
└── docs/                     ← Project history
    ├── CONVERSATION.md
    └── research-proposal.md
```

---

## Quick Start (Experiments)

```bash
cd experiments/
pip3 install -r requirements.txt
# Edit config.yaml with your OpenRouter API key
python3 runner_async.py --config config.yaml --scenarios scenarios.yaml --output results/
```

---

## License

CC-BY-NC-SA 4.0
