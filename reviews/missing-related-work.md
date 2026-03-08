# Missing Related Work — MIRROR Paper
**Prepared:** 2026-03-04  
**Purpose:** Reviewer-flagged citations that may need to be addressed in the related work section, plus additional 2024-2026 agent identity/self-awareness work.

---

## 1. SOTOPIA

**Full citation:**  
Xuhui Zhou, Hao Zhu, Leena Mathur, Ruohong Zhang, Haofei Yu, Zhengyang Qi, Louis-Philippe Morency, Yonatan Bisk, Daniel Fried, Graham Neubig, Maarten Sap. "SOTOPIA: Interactive Evaluation for Social Intelligence in Language Agents." *ICLR 2024*.  
arXiv: 2310.11667 (submitted Oct 2023, published as ICLR 2024 conference paper)

**What it tests/measures:**  
SOTOPIA is an open-ended simulation environment for evaluating *social intelligence* in LLM agents. Agents role-play diverse characters and interact under complex social scenarios—coordinating, collaborating, exchanging, and competing to achieve multi-faceted social goals. Evaluation uses SOTOPIA-EVAL, a holistic framework across seven social dimensions (e.g., goal completion, relationship maintenance, social commonsense reasoning, believability). A harder subset (SOTOPIA-hard) is identified as particularly challenging.

**Relation to MIRROR:**  
Complementary, different scope. SOTOPIA measures how well agents *perform socially* (goal achievement, relationship quality) in scripted interactions with other agents. MIRROR measures whether agents maintain a stable *self-model and other-model* (L1–L3 identity/ToM hierarchy). SOTOPIA implicitly assumes agents have a character to role-play; MIRROR tests whether that assumption holds. SOTOPIA tests the output of social intelligence; MIRROR tests its cognitive prerequisite.

**Why MIRROR is still novel:**  
SOTOPIA evaluates social *performance* in constructed scenarios; MIRROR evaluates the foundational *cognitive architecture*—self-identity stability and recursive other-modeling—that social performance depends upon, and which SOTOPIA takes for granted.

---

## 2. CAMEL

**Full citation:**  
Guohao Li, Hasan Abed Al Kader Hammoud, Hani Itani, Dmitrii Khizbullin, Bernard Ghanem. "Communicative Agents for 'Mind' Exploration of Large Language Model Society." *NeurIPS 2023*.  
arXiv: 2303.17760 (submitted Mar 2023)

**What it tests/measures:**  
CAMEL (Communicative Agents for Mind Exploration of LLM Society) proposes a *role-playing* framework for enabling autonomous cooperation between LLM agents. The key mechanism is "inception prompting"—guiding agents toward task completion while maintaining consistency with human intentions. CAMEL generates conversational data for studying the behaviors and capabilities of a society of agents, with comprehensive studies on instruction-following cooperation in multi-agent settings. Focuses on *how agents cooperate*, not on measuring their self-knowledge.

**Relation to MIRROR:**  
Complementary, different scope. CAMEL is a *framework* for enabling and studying multi-agent cooperation via role-playing. MIRROR is a *benchmark* for measuring whether individual agents can maintain stable identities and model others. CAMEL creates the scaffolding for agents to play roles; MIRROR asks whether agents fundamentally know *which role they are playing* and can track others' roles. CAMEL is a platform; MIRROR is a measurement instrument.

**Why MIRROR is still novel:**  
CAMEL provides a cooperative framework but explicitly relies on prompting tricks (inception prompting) to enforce consistency—MIRROR tests whether consistency holds intrinsically without such scaffolding, making it orthogonal: MIRROR could be used to evaluate CAMEL agents.

---

## 3. Melting Pot (DeepMind)

**Full citation:**  
John P. Agapiou, Alexander Sasha Vezhnevets, Edgar A. Duéñez-Guzmán, Jayd Matyas, Yiran Mao, Peter Sunehag, Raphael Köster, Udari Madhushani, Kavya Kopparapu, Ramona Comanescu, DJ Strouse, Michael B. Johanson, Sukhdeep Singh, Julia Haas, Igor Mordatch, Dean Mobbs, Joel Z. Leibo. "Melting Pot 2.0." arXiv: 2211.13746 (2022/2023).  
*(Original Melting Pot: Leibo et al., ICML 2021)*

**What it tests/measures:**  
Melting Pot is an evaluation suite for *multi-agent reinforcement learning*. It measures generalization to novel social partners in canonical test scenarios. Each scenario pairs a physical environment (substrate) with a reference set of co-players (background population) to create social situations with substantial interdependence. Inspired by institutions like markets, voting, and common-pool resource management. Melting Pot 2.0 adds support for asymmetric roles. The key capability measured is behavioral adaptation to *unfamiliar social partners*—not self-knowledge or recursive reasoning.

**Relation to MIRROR:**  
Different scope, different paradigm. Melting Pot operates on *reinforcement learning agents* in pixel-based environments; MIRROR operates on *LLM agents* tested in natural language. Melting Pot measures behavioral generalization in coordination scenarios; MIRROR measures cognitive self-other awareness. Melting Pot implicitly probes whether agents adapt to new partners, but does not explicitly measure whether they model themselves or others. The populations differ entirely (RL vs. LLM), as do the capabilities being probed.

**Why MIRROR is still novel:**  
Melting Pot evaluates RL agents on behavioral generalization across social environments; MIRROR evaluates LLMs on explicit cognitive self-other modeling—a different capability, a different agent class, and a different evaluation paradigm with no overlap in methodology.

---

## 4. Additional 2024-2026 Agent Identity/Self-Awareness Work

### 4a. PersonaGym (2024)

**Citation:**  
Vinay Samuel et al. "PersonaGym: Evaluating Persona Agents and LLMs." arXiv: 2407.18416 (Jul 2024, updated 2025).

**What it tests:**  
Dynamic evaluation framework for persona agents. Tests how faithfully LLM agents adhere to assigned personas across 200 personas and 10,000 questions in free-form settings. Includes PersonaScore, a human-aligned automatic metric. Finds that larger/newer models do not necessarily outperform smaller ones on persona fidelity.

**Relation to MIRROR:**  
Overlapping at L1 (self-identity consistency). PersonaGym evaluates adherence to *externally assigned* personas; MIRROR tests whether agents maintain a *consistent self-model* under adversarial and contextual perturbation. PersonaGym focuses on the output (does the agent stay in character?); MIRROR probes the mechanism (does the agent know who it is, and who others are?).

**Suggested placement:** Cite alongside PersonaGym already mentioned in the existing related work (Section 2.3) as further confirmation of the L1 gap.

---

### 4b. Identity Drift in LLM Agents (2024)

**Citation:**  
Bugeun Kim et al. "Examining Identity Drift in Conversations of LLM Agents." arXiv: 2412.00804 (Dec 2024, updated Feb 2025).

**What it tests:**  
Examines *identity drift*—changes in interaction patterns and styles over multi-turn conversations—across 9 LLMs. Key findings: (1) larger models experience *greater* identity drift; (2) model family effects are weaker than parameter size effects; (3) assigning a persona does not reliably help maintain identity.

**Relation to MIRROR:**  
Directly relevant to L1 (self-identity consistency) and the paper's premise. Finding #3—that persona assignment doesn't guarantee identity stability—directly motivates MIRROR's benchmark design. This paper is observational (measures the problem); MIRROR provides a structured benchmark with hierarchical levels and controlled perturbation scenarios.

**Suggested placement:** Add to Section 2.2 as empirical evidence motivating the benchmark. Cite to support the claim that identity consistency is a measurable, variable, and unsolved capability.

---

### 4c. PTCBench — Personality Trait Consistency (2026)

**Citation:**  
PTCBench: Benchmarking Contextual Stability of Personality Traits in LLM Systems. arXiv: 2602.00016 (Jan 2026).

**What it tests:**  
Systematic benchmark quantifying consistency of LLM personalities under 12 distinct external conditions (location contexts and life events). Measures whether personality traits remain stable across situational variation.

**Relation to MIRROR:**  
Complementary, narrow overlap at L1. PTCBench focuses on *personality trait stability* under contextual variation; MIRROR focuses on *self-other distinction* and recursive ToM. PTCBench tests one dimension of what MIRROR calls L1.

**Suggested placement:** Mention briefly in Section 2.3 alongside PersonaGym as a related L1-scope benchmark.

---

## Summary Table

| Work | Year | Venue | L1 (Self-ID) | L2 (Other-Model) | L3 (Recursive ToM) | Notes |
|------|------|-------|:---:|:---:|:---:|------|
| SOTOPIA | 2023 | ICLR 2024 | Implicit | Partial | No | Social performance, not cognitive architecture |
| CAMEL | 2023 | NeurIPS 2023 | Via prompting | No | No | Framework, not benchmark |
| Melting Pot 2.0 | 2022 | arXiv | No | Behavioral | No | RL agents, not LLMs |
| PersonaGym | 2024 | arXiv | Yes | No | No | Already in §2.3 |
| Identity Drift | 2024 | arXiv | Yes | No | No | Motivates MIRROR |
| PTCBench | 2026 | arXiv | Partial | No | No | Narrow L1 scope |
| **MIRROR** | 2026 | — | **Yes** | **Yes** | **Yes** | Full hierarchy |

---

## Recommended Action

1. **SOTOPIA** — Add to Section 2.3 benchmark table and Section 2.1 (ToM). Note that it tests social performance assuming identity; MIRROR tests the cognitive prerequisite. One sentence in the table is sufficient; a short paragraph in §2.3 if the reviewer is persistent.

2. **CAMEL** — Add to Section 2.3 or a new §2.4 on multi-agent frameworks. Distinguish clearly: CAMEL is a cooperation framework using role-playing scaffolding; MIRROR measures whether that scaffolding is even necessary by testing intrinsic identity stability.

3. **Melting Pot** — Add to Section 2.3. Emphasize the RL vs. LLM distinction and behavioral generalization vs. cognitive self-modeling distinction. One sentence in the table is likely sufficient.

4. **Identity Drift (2412.00804)** — Worth adding to §2.2 as fresh empirical motivation. The finding that persona assignment doesn't ensure identity stability is strong motivation for MIRROR.

5. **PersonaGym and PTCBench** — PersonaGym already mentioned; PTCBench is a minor add. Both narrow-scope L1 only.
