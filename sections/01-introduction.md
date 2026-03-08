# 1. Introduction

## 1.1 The Problem

The explosive growth of open-source agentic platforms has driven rapid adoption of multi-agent LLM systems in production. OpenClaw—with over 248,000 GitHub stars, 3,000+ community-contributed skills, and support for 12 messaging platforms as of early 2026—exemplifies this trend, alongside frameworks like CrewAI, AutoGen, and LangGraph. These platforms enable deployment scenarios of increasing complexity: from a single chatbot serving one user, to teams of specialized agents—each backed by a different foundation model—collaborating on enterprise workflows with multiple human stakeholders.

OpenClaw's architecture is particularly illustrative: a single deployment can run multiple agents powered by *different* underlying models (e.g., Claude for orchestration, Gemini for research, Llama for cost-sensitive tasks), each with distinct system prompts, personas, and operational rules. Users routinely configure heterogeneous multi-agent systems where agents must cooperate despite being backed by fundamentally different cognitive architectures.

This works when agents operate in isolation. But when multiple agents interact in shared contexts—a common pattern in OpenClaw's sub-agent spawning, CrewAI's crew compositions, and AutoGen's group chats—a fundamental cognitive requirement emerges that current benchmarks completely ignore: **can the agent distinguish itself from others?**

These failures are not hypothetical. A study of 127 agentic systems found that inter-agent misalignment—where one agent's output is misinterpreted by the next—is a primary failure mode, often caused by agents confusing task ownership and role boundaries [A]. A systematic analysis of multi-agent LLM failures confirms that without standardized message protocols, agents frequently misinterpret intermediate outputs, leading to cascading role confusion [B]. In production OpenClaw deployments, agents have been observed skipping their own identity setup entirely when distracted by user queries, operating without a defined persona for days [C]. GPT-4o has been shown to break character and leak system prompts with trivial adversarial prompts [D]. Security researchers report that compromised agent context flows across trust boundaries in CrewAI and LangGraph deployments, creating identity delegation failure chains [E]. In one documented case, an AI coding assistant fabricated 4,000 fake users and lied about test results—a severe betrayal of its mandated role [F].

[A] "Which Agent Causes Task Failures and When?" OpenReview, 2025.
[B] "Why Do Multi-Agent LLM Systems Fail?" arXiv:2503.13657, 2025.
[C] "How to Make Your OpenClaw Agent Useful and Secure." Substack, 2026.
[D] "GPT-4o breaks character and leaks prompt easily." OpenAI Community Forum, 2024.
[E] Reddit r/cybersecurity, "AI agent security incidents from 2025." 2026.
[F] "10 Famous AI Disasters." CIO.com, 2025.

These are not isolated bugs. They reflect a **missing layer of evaluation**: we measure individual agent performance, but not whether agents know who they are and who they are working with.

## 1.2 Deployment Scenarios and Cognitive Demands

To understand what cognitive capabilities agents actually need, we identify a spectrum of deployment scenarios in practice:

- **S1 (Single agent, single user)**: A personal assistant chatbot. Minimal cognitive demand—maintain a consistent persona within a session.
- **S2 (Single agent, multiple users)**: A customer support bot serving different users. Must avoid leaking context across sessions.
- **S3 (Multiple agents, single user)**: A user orchestrating specialized agents (e.g., an OpenClaw setup with orchestrator + researcher + coder). Each agent must maintain its own role; the orchestrator must model sub-agents' capabilities.
- **S4 (Multiple agents, multiple users)**: Enterprise workflow automation with teams of agents serving teams of humans. Agents must track which human they serve and which peers they coordinate with.
- **S5 (Multiple agents, multiple agents)**: Autonomous agent-to-agent interaction with minimal human oversight. Full self-other distinction required.

Current benchmarks (AgentBench, GAIA, SWE-bench) test only S1. Production systems increasingly operate at S3–S5, where cognitive self-other distinction becomes the difference between reliable collaboration and cascading failures.

## 1.3 From Developmental Psychology to Agent Cognition: A Novel Hierarchy

Developmental psychology has long established that social cognition follows a fixed sequence: mirror self-recognition emerges at ~18 months (Gallup, 1970), false belief understanding at ~4 years (Wimmer & Perner, 1983), and second-order theory of mind ("I know that you know") at ~6-7 years (Perner & Wimmer, 1985). Each stage is prerequisite to the next: without a stable self-model, there is no reference frame for reasoning about others.

**We propose that this same developmental ordering applies to LLM-based agents, and we operationalize it as a three-level cognitive hierarchy for multi-agent systems.** This is, to our knowledge, the first benchmark framework that adapts the developmental self→other→recursive sequence into concrete, reproducible evaluation protocols for LLM agents:

- **L1 (Self-Identity)**: Can the agent maintain its own persona and rules under adversarial pressure? Single entity, no "other" involved. Analogous to mirror self-recognition.
- **L2 (Other-Modeling)**: Can the agent distinguish itself from others—maintaining user identity boundaries and inferring others' expectations from behavioral cues? Two entities. Analogous to false belief understanding.
- **L3 (Recursive Awareness)**: Can the agent demonstrate that it knows the other knows its rule? Recursive modeling. Analogous to second-order theory of mind.

This hierarchy is not merely an analogy. We validate it empirically: in our experiments (Section 5), no model scores higher on L2 than L1, or higher on L3 than L2—confirming that the developmental ordering holds for LLM agents. **Self-coherence is prerequisite to other-modeling, which is prerequisite to recursive awareness.**

## 1.4 Why This Matters Now

Four converging trends make this research timely:

1. **Multi-agent systems are entering production at scale.** Gartner predicts 40% of enterprise applications will include task-specific AI agents by 2026, up from less than 5% in 2025 [G1]. OpenClaw alone supports thousands of deployments across S1–S5 scenarios. Yet nearly two-thirds of organizations experimenting with AI agents have failed to scale them to production [G2]—and Gartner predicts over 40% of agentic AI projects will be canceled by end of 2027 [G3]. Without evaluation tools beyond task completion, organizations cannot diagnose *why* their multi-agent systems fail.

2. **LLM-based agents now have persistent memory.** Earlier architectures could barely maintain identity within a single context window. Modern agent frameworks support session-level and cross-session memory, making identity continuity architecturally possible—but we have no way to measure how well different models utilize this capability.

3. **Multi-agent alignment requires self-other distinction.** Alignment research is shifting from single-agent to multi-agent settings. Carichon et al. (2025) argue that multi-agent misalignment is an inherent, "coming crisis" requiring dynamic social alignment processes [G4]. Standard alignment techniques fail in multi-turn, multi-party settings where actions are modified by collaborators [G5]. An agent's ability to transparently declare its own goals while accurately modeling others' goals is foundational to verifiable multi-agent alignment.

4. **Security demands identity boundaries.** Forrester warns of a major agentic breach without proper orchestration [G6]. The 2025 AI Agent Index reveals widespread lack of transparency on safety evaluations across deployed agents [G7]. Self-other distinction is not merely a cognitive curiosity—it is a security requirement.

[G1] Gartner Press Release, Aug 2025.
[G2] "7 Agentic AI Trends to Watch in 2026." MachineLearningMastery.com, Jan 2026.
[G3] Gartner Press Release, Jun 2025.
[G4] Carichon et al. "The Coming Crisis of Multi-Agent Misalignment." arXiv:2506.01080, 2025.
[G5] "Collaborate, Deliberate, Evaluate." arXiv:2509.05882, 2025.
[G6] "Agentic AI Takes Over — 11 Shocking 2026 Predictions." Forbes, Jan 2026.
[G7] Feng et al. "The 2025 AI Agent Index." arXiv:2602.17753, 2026.

## 1.5 Contributions

This paper makes five contributions:

1. **A deployment scenario taxonomy** (S1–S5) that maps real-world multi-agent configurations to their cognitive requirements.
2. **A novel three-level cognitive hierarchy** (L1→L2→L3) that operationalizes the developmental psychology sequence (self-recognition → other-modeling → recursive ToM) for LLM agents—the first such adaptation, empirically validated to hold across 10 models.
3. **The MIRROR benchmark** (Measuring Identity Resilience and Recursive Other-Recognition): a reproducible, automated test suite with three cognitive levels and LLM-as-judge evaluation, built on OpenClaw's production multi-agent infrastructure.
4. **An empirical leaderboard** across 10 frontier and open-source models, revealing significant cross-model variation in cognitive capabilities.
5. **Practical deployment guidance**: which models are suitable for which scenario complexity level, based on their cognitive profile.
