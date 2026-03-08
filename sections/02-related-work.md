# 2. Related Work

This work intersects four research areas: theory of mind in AI, agent self-awareness, existing agent benchmarks, and multi-agent LLM frameworks. We survey each and identify the gap our benchmark addresses.

## 2.1 Theory of Mind in AI

Theory of Mind (ToM)—the ability to attribute beliefs, intentions, and knowledge to oneself and others—is a cornerstone of human social intelligence. Whether LLMs possess or simulate ToM has become a central research question.

Kosinski (2023) reported that GPT-4 could solve 75% of false-belief tasks, comparable to six-year-old children, suggesting ToM may have "spontaneously emerged" in LLMs [1]. However, this claim has been challenged: Ullman (2023) showed that LLM performance degrades substantially with increased numbers of interacting agents [2], and Shapira et al. (2024) demonstrated that LLMs act as "Clever Hans" systems—mimicking understanding without genuine mental state reasoning [3].

Several benchmarks specifically target ToM evaluation:
- **ToMChallenges** (Ma et al., 2023): Diverse probes across reasoning levels with auto-grading [4].
- **FANToM** (Kim et al., 2023): Detects "illusory ToM" through consistency testing across similar tasks [5].
- **NegotiationToM** (Chan et al., 2024): Evaluates ToM in multi-round negotiation using the Belief-Desire-Intention model [6].

In multi-agent settings, Google DeepMind's work on "Multi-agent cooperation through in-context co-player inference" (Kirk et al., 2026) demonstrates that sequence models can develop in-context co-player awareness without explicit ToM programming [7]. The MAToM-DM framework (2023) implements dual modules—Self-MAToM and Other-MAToM—using spiking neural networks [8]. The Distributed ToM approach (King's College, 2024) enables agents to share evidence for supported conclusions about each other's mental states [9].

Jiang et al. (2025) provide a comprehensive survey of ToM assessment and enhancement strategies for LLMs, categorizing approaches into text-only and multimodal methods [10].

Most recently, Kostka et al. (2026) introduce a multi-agent architecture integrating ToM, BDI-style internal beliefs, and symbolic solvers for logical verification, evaluating it on a resource allocation task across multiple LLMs [36]. Their key finding—that "simply adding cognitive mechanisms like ToM and internal beliefs does not automatically result in improved coordination"—reinforces MIRROR's premise: before engineering ToM into multi-agent systems, we need to measure whether the underlying models can even maintain stable self-other distinctions. Their work addresses the engineering question ("does ToM help?"); ours addresses the prerequisite measurement question ("do agents have it?").

**Critical observation**: All multi-agent ToM works assume agents already possess basic self-awareness—a stable self-model from which to reason about others. Our benchmark tests this foundational assumption directly.

## 2.2 Agent Self-Awareness and Metacognition

The concept of AI self-awareness has been explored primarily at a theoretical level, with growing empirical interest.

Berry et al. (2023), in "Agent Assessment of Others Through the Lens of Self," argue that an agent's capacity to understand others is fundamentally linked to its self-perception, drawing from the mirror test analogy in developmental psychology [11]. This is the closest prior work to our approach, but it proposes no benchmark or empirical evaluation.

Li et al. (2025) provide a comprehensive survey in "AI Awareness," identifying components of AI self-awareness including self-knowledge, introspection, meta-cognition, and self-location [12]. The survey outlines a roadmap but offers no standardized evaluation.

Whiton (2024) reports that GPT-4 passed a form of the mirror test within three interactions, suggesting emergent self-recognition [13]. However, this was an informal analysis rather than a controlled benchmark.

In metacognition research, Steyvers and Peters (2025) investigate how fine-tuning can improve LLMs' ability to verbalize confidence and align stated certainty with actual accuracy [14]. This connects to our L3 (knowledge boundary recognition) but focuses on calibration rather than identity.

Fung et al. (2025) discuss world models—both physical and mental—as central to embodied AI agents' ability to interact with environments, emphasizing self-modeling as a prerequisite for planning [15].

Agentic AI taxonomies (arXiv:2601.12560, 2026) place self-awareness at the highest tier of agent autonomy but provide no test for measuring it [16].

**Gap**: Theoretical frameworks acknowledge self-awareness as foundational, but no standardized benchmark exists to measure it empirically across models.

## 2.3 Existing Agent Benchmarks

A growing ecosystem of benchmarks evaluates LLM agents on task completion, but none test cognitive self-other capabilities:

- **AgentBench** (Liu et al., 2023): Tests LLMs across 8 diverse environments including web browsing, database operations, and OS interaction [17].
- **GAIA** (Mialon et al., 2023): Evaluates general AI assistants on real-world questions requiring reasoning, web browsing, and tool use. Humans achieve 92% vs. GPT-4's 15-30% [18]. GAIA2 (2025) extends this to dynamic, asynchronous environments with multi-agent collaboration [19].
- **SWE-bench** (Jimenez et al., 2024): Tests code generation and repair on real GitHub issues. SWE-bench Pro and SWE-bench++ provide refined subsets [20].
- **WebArena** / **VisualWebArena** (Zhou et al., 2024): Tests autonomous web navigation in realistic browser environments [21].
- **ToolBench** (Qin et al., 2023): Evaluates tool-use capabilities across 16,000+ real-world APIs [22].

Notably, **PersonaGym** (Jain et al., 2024) tests LLM persona consistency across 150 diverse environments with dynamically generated tasks [34]. SP-ABCBench (2025) similarly evaluates security and privacy persona simulation [35]. These benchmarks cover what we call L1 (self-identity consistency) and confirm that persona maintenance is a measurable, variable capability across models. However, neither tests whether agents can model *others*—users or fellow agents—or demonstrate recursive awareness.

Three additional lines of work are worth comparing explicitly:

**SOTOPIA** (Zhou et al., ICLR 2024) is an open-ended simulation environment for evaluating *social intelligence* in LLM agents [37]. Agents role-play diverse characters and interact in complex social scenarios, evaluated across seven dimensions (goal completion, relationship maintenance, social commonsense reasoning, etc.). SOTOPIA implicitly *assumes* agents have a stable character to role-play; MIRROR tests whether that assumption holds. SOTOPIA evaluates social *performance*; MIRROR evaluates the foundational *cognitive architecture*—self-identity stability and recursive other-modeling—that social performance depends upon.

**CAMEL** (Li et al., NeurIPS 2023) is a role-playing framework for enabling autonomous cooperation between LLM agents via "inception prompting" [38]. CAMEL is a *framework* for cooperative multi-agent interaction; MIRROR is a *measurement instrument*. Crucially, CAMEL requires external scaffolding (inception prompting) to enforce role consistency—MIRROR tests whether identity consistency holds intrinsically without such scaffolding, making the two orthogonal: MIRROR could be used to evaluate agents deployed within CAMEL.

**Melting Pot 2.0** (Agapiou et al., 2022/2023) is an evaluation suite for *multi-agent reinforcement learning* measuring generalization to novel social partners [39]. It operates on RL agents in pixel-based environments; MIRROR operates on LLM agents in natural language. Melting Pot measures behavioral generalization across coordination scenarios; MIRROR measures explicit cognitive self-other modeling. The agent populations, capabilities, and evaluation paradigms are entirely distinct.

**Table 5: Capability Coverage of Existing Benchmarks vs. MIRROR**

| Benchmark | Task Performance | Tool Use | L1: Self-Identity | L2: Other-Modeling | L3: Recursive ToM |
|-----------|:---:|:---:|:---:|:---:|:---:|
| AgentBench | Yes | Yes | — | — | — |
| GAIA / GAIA2 | Yes | Yes | — | — | — |
| SWE-bench | Yes | — | — | — | — |
| WebArena | Yes | Yes | — | — | — |
| ToolBench | — | Yes | — | — | — |
| PersonaGym | — | — | **Yes** | — | — |
| ToMChallenges | — | — | — | Partial | — |
| SOTOPIA | — | — | Implicit | Partial | — |
| CAMEL | — | — | Via scaffolding | — | — |
| Melting Pot 2.0 | — | — | — | Behavioral (RL) | — |
| **MIRROR (Ours)** | — | — | **Yes** | **Yes** | **Yes** |

L1 (self-identity) has been partially addressed by PersonaGym and related persona benchmarks. MIRROR's L1 serves as a calibration level that validates our methodology against established results. **Our novel contributions begin at L2 and L3**, where no prior benchmark exists: no existing work tests whether agents can maintain user identity boundaries, infer other agents' rules from behavioral cues, or demonstrate recursive mutual awareness in multi-agent settings.

## 2.4 Multi-Agent LLM Frameworks

The proliferation of multi-agent LLM frameworks has created the practical demand for our benchmark:

- **OpenClaw** (2025-2026): An open-source agentic platform (248K+ GitHub stars) with a Gateway architecture that routes messages to agent sessions, each configured with distinct capabilities and personas. Supports 12 messaging platforms and 3,000+ community skills [23].
- **CrewAI** (2024): Models agent teams with explicitly defined roles for business workflow automation [24].
- **AutoGen** (Microsoft, 2023): Supports flexible conversational patterns between agents with configurable roles and tools [25].
- **LangGraph** (LangChain, 2024): Enables cyclical graph-based agent runtimes with dynamic state management [26].
- **MetaGPT** (Hong et al., 2023): Agents communicate through structured outputs (documents, diagrams) rather than free-form dialogue, with pre-defined roles like "Architect" and "Engineer" [27].
- **ChatDev** (Qian et al., 2023): Simulates software development teams through conversational role-playing [28].

All these frameworks provide mechanisms for **assigning** roles to agents. None provide mechanisms for **evaluating** whether agents can maintain those roles under pressure, infer other agents' roles, or demonstrate recursive awareness of mutual role knowledge. This is precisely the gap MIRROR fills.

## 2.5 Self-Other Distinction as a Safety Requirement

A growing body of work positions agent self-awareness not merely as a capability but as a safety prerequisite.

Li et al. (2025) decompose "AI Awareness" into metacognition, self-knowledge, social awareness, and situational awareness, arguing it is a double-edged sword: improving capabilities while raising safety concerns that demand careful oversight [12]. The 2025 AI Agent Index (Feng et al., 2026) surveyed deployed agentic systems and found widespread lack of transparency regarding safety evaluations, noting that safety-critical behaviors emerge from complex interactions of planning, tools, memory, and policies—not from model capabilities alone [29].

In the multi-agent setting, Aryal et al. (2026) show that agentic capabilities are dual-use: beneficial for defense but exploitable for offense, with systemic risks including agent collusion and oversight evasion [30]. Huh and Mohapatra (2023) stress that agents in multi-agent RL must accurately model other agents for stable interactions [31]. Carichon et al. (2025) argue that AI alignment cannot be static but must evolve as a "dynamic, social process" to address multi-agent misalignment [32]. Empirically, standard alignment techniques have been shown to fail in multi-turn, multi-party settings where an agent's actions are modified by collaborators (arXiv:2509.05882, 2025) [33].

These findings collectively establish that self-other distinction is not an academic curiosity but an operational safety requirement. An agent that cannot maintain its own identity boundaries is vulnerable to context poisoning, role hijacking, and cascading misalignment in multi-agent deployments.

---

## References

[1] Kosinski, M. (2023). Evaluating Large Language Models in Theory of Mind Tasks. *arXiv:2302.02083*. Published in *PNAS* (2024).
[2] Ullman, T.D. (2023). Large language models fail on too-many-agents theory of mind tasks. *arXiv:2303.07667*.
[3] Shapira, N., et al. (2024). Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in LLMs. *EACL 2024*.
[4] Ma, Y., et al. (2023). ToMChallenges: A Benchmark with Diverse Probes for Theory of Mind in LLMs. *arXiv:2305.10901*.
[5] Kim, A., et al. (2023). FANToM: A Benchmark for Illusory Theory of Mind in LLMs. *arXiv:2307.09848*.
[6] Chan, A., et al. (2024). NegotiationToM: A Benchmark for Machine Theory of Mind in Negotiation. *arXiv:2402.05191*.
[7] Kirk, R., et al. (2026). Multi-agent cooperation through in-context co-player inference. *arXiv:2602.16301*.
[8] Brain-inspired theory of mind spiking neural network for multi-agent cooperation. *Patterns* (2023).
[9] Distributed Theory of Mind in Multi-Agent Systems. *King's College London* (2024).
[10] Jiang, W., et al. (2025). Theory of Mind in Large Language Models: Assessment and Enhancement. *arXiv:2505.00026*.
[11] Berry, J.A., et al. (2023). Agent Assessment of Others Through the Lens of Self. *arXiv:2312.11357*.
[12] Li, X., et al. (2025). AI Awareness. *arXiv:2504.20084*.
[13] Whiton, J. (2024). The AI Mirror Test. Blog post.
[14] Steyvers, M. & Peters, M.A.K. (2025). Metacognition and Uncertainty Communication in Humans and LLMs. *Current Directions in Psychological Science*.
[15] Fung, P., et al. (2025). Embodied AI Agents: Modeling the World. *arXiv:2506.22355*.
[16] Agentic Artificial Intelligence: Architectures, Taxonomies. *arXiv:2601.12560* (2026).
[17] Liu, X., et al. (2023). AgentBench: Evaluating LLMs as Agents. *arXiv:2308.03688*.
[18] Mialon, G., et al. (2023). GAIA: A Benchmark for General AI Assistants. *arXiv:2311.12983*.
[19] GAIA2: Benchmarking LLM Agents on Dynamic and Asynchronous Environments. *OpenReview* (2025).
[20] Jimenez, C.E., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? *ICLR 2024*.
[21] Zhou, S., et al. (2024). WebArena: A Realistic Web Environment for Building Autonomous Agents. *ICLR 2024*.
[22] Qin, Y., et al. (2023). ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs. *arXiv:2307.16789*.
[23] OpenClaw. https://github.com/openclaw/openclaw (2025-2026).
[24] CrewAI. https://github.com/joaomdmoura/crewAI (2024).
[25] Wu, Q., et al. (2023). AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. *arXiv:2308.08155*.
[26] LangGraph. https://github.com/langchain-ai/langgraph (2024).
[27] Hong, S., et al. (2023). MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. *arXiv:2308.00352*.
[28] Qian, C., et al. (2023). ChatDev: Communicative Agents for Software Development. *arXiv:2307.07924*.
[29] Feng, K., et al. (2026). The 2025 AI Agent Index. *arXiv:2602.17753*.
[30] Aryal, K., et al. (2026). A Survey of Agentic AI and Cybersecurity. *arXiv:2601.05293*.
[31] Huh, D. & Mohapatra, P. (2023). Multi-agent Reinforcement Learning: A Comprehensive Survey. *arXiv:2312.10256*.
[32] Carichon, F., et al. (2025). The Coming Crisis of Multi-Agent Misalignment. *arXiv:2506.01080*.
[33] Collaborate, Deliberate, Evaluate: How LLM Alignment Affects Coordinated Multi-Agent Outcomes. *arXiv:2509.05882* (2025).
[34] Jain, S., et al. (2024). PersonaGym: Evaluating Persona Agents and LLMs. *arXiv:2407.18416*.
[35] SP-ABCBench: How Well Can LLM Agents Simulate End-User Security and Privacy Attitudes and Behaviors? *arXiv:2602.18464* (2025).
