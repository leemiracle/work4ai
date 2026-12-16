<!-- source: DeepWiki mcp.deepwiki.com · repo yihedeng9/rlhf-summary-notes · page 2 RLHF Fundamentals · fetched 2026-12-07 -->

# RLHF Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Notes/Intro_RLHF.md](Notes/Intro_RLHF.md)
- [Slides/Intro_RLHF_Reading_Group.pdf](Slides/Intro_RLHF_Reading_Group.pdf)
- [images/bt_model_rlhf_workflow.png](images/bt_model_rlhf_workflow.png)

</details>



## Purpose and Scope

This page provides comprehensive coverage of Reinforcement Learning from Human Feedback (RLHF), including core algorithms, methodologies, and foundational concepts used to align language models with human values. The material covers both theoretical foundations and practical implementations, focusing on the algorithmic approaches that enable models to learn from preference feedback rather than traditional supervised learning objectives.

For detailed analysis of specific algorithmic implementations, see [RLHF Algorithms and Methods](#2.1). For discussion of failure modes and mitigation strategies, see [Reward Hacking and Spurious Correlations](#2.2). For advanced reasoning applications using RLHF techniques, see [DeepSeek-R1 and Advanced LLM Reasoning](#3).

## The Alignment Problem

Large language models pre-trained on web-scale text corpora exhibit behaviors misaligned with human intentions, including hallucinations, bias, toxicity, and instruction-following failures. The core misalignment stems from the fundamental mismatch between the language modeling objective (next token prediction) and human values (helpful, honest, harmless behavior).

RLHF addresses this alignment gap by using human feedback on generated text as a performance measure, then applying reinforcement learning techniques to optimize the model directly against this human preference signal.

**RLHF Pipeline Overview**

```mermaid
flowchart TD
    A["Base LLM"] --> B["Supervised Fine-Tuning"]
    B --> C["SFT Model"]
    C --> D["Preference Data Collection"]
    C --> E["Reward Model Training"]
    D --> E
    E --> F["Reward Model"]
    F --> G["RL Optimization"]
    C --> G
    G --> H["Aligned LLM"]
    
    I["Human Preferences"] --> D
    J["PPO/GRPO/DPO"] --> G
    
    B --> |"High-quality demonstrations"| K["SFT Dataset"]
    D --> |"Pairwise comparisons"| L["Preference Dataset"]
    G --> |"Policy optimization"| M["RL Prompts"]
```

Sources: [Notes/Intro_RLHF.md:5-11](), [Notes/Intro_RLHF.md:26-29]()

## Core Algorithmic Approaches

RLHF algorithms fall into two primary categories based on their optimization strategy:

| Category | Description | Key Algorithms | Characteristics |
|----------|-------------|----------------|-----------------|
| **Online RL** | Requires explicit reward model, uses policy gradient methods | `PPO`, `GRPO`, `RLOO`, `ReMax` | Computationally expensive, sensitive to hyperparameters |
| **Offline RL** | Implicit reward model, direct preference optimization | `DPO`, `RPO`, `SimPO`, `KTO` | More efficient, stable training |

**RLHF Algorithm Taxonomy**

```mermaid
flowchart TD
    A["RLHF Methods"] --> B["Online RL"]
    A --> C["Offline RL"]
    A --> D["Beyond Bradley-Terry"]
    A --> E["Advanced Techniques"]
    
    B --> F["PPO"]
    B --> G["GRPO"] 
    B --> H["RLOO"]
    B --> I["ReMax"]
    B --> J["MaxMin-RLHF"]
    
    C --> K["DPO"]
    C --> L["RPO"]
    C --> M["R-DPO"]
    C --> N["SimPO"]
    
    D --> O["KTO"]
    D --> P["DNO"]
    
    E --> Q["Step-DPO"]
    E --> R["Iterative Methods"]
    E --> S["List Ranking"]
    E --> T["Process Rewards"]
    
    R --> U["SAIL"]
    R --> V["SPIN"]
    R --> W["Self-Reward"]
    
    S --> X["RRHF"]
    S --> Y["LiPO"]
    
    T --> Z["ReST-MCTS"]
    T --> AA["Math-Shepherd"]
```

Sources: [Notes/Intro_RLHF.md:34-43](), [Notes/Intro_RLHF.md:45-57](), [Notes/Intro_RLHF.md:72-77](), [Notes/Intro_RLHF.md:79-82]()

## Bradley-Terry Model Foundation

Most RLHF algorithms assume preference signals can be modeled using the reward-based Bradley-Terry model, which represents human preferences as probabilistic comparisons between response pairs.

The Bradley-Terry assumption enables point-wise reward maximization but has limitations in expressing complex intransitive or cyclic preference relations. Alternative frameworks like `DNO` (Direct Nash Optimization) and `KTO` (Kahneman-Tversky Optimization) address these constraints by moving beyond pairwise preference modeling.

**Preference Modeling Workflow**

```mermaid
flowchart LR
    A["Input Prompt x"] --> B["Model Responses"]
    B --> C["Response y1"]
    B --> D["Response y2"]
    
    C --> E["Human Evaluator"]
    D --> E
    E --> F["Preference Signal"]
    F --> G["Bradley-Terry Model"]
    G --> H["Reward Score r(x,y)"]
    
    H --> I["PPO/GRPO Training"]
    H --> J["DPO Implicit Reward"]
    
    subgraph "Alternative Models"
        K["KTO: Prospect Theory"]
        L["DNO: Nash Optimization"]
    end
    
    F --> K
    F --> L
```

Sources: [Notes/Intro_RLHF.md:23-31](), [Notes/Intro_RLHF.md:50-52]()

## Advanced Training Methodologies

### Step-wise and Process Rewards

Traditional RLHF provides scalar rewards for complete responses, but complex reasoning tasks benefit from intermediate feedback. Process reward models (`PRM`) and step-wise optimization methods like `Step-DPO` enable fine-grained feedback on reasoning chains.

Key implementations include:
- `Step-DPO`: Step-wise preference optimization for long-chain reasoning
- `ReST-MCTS`: Process reward guided tree search
- `Math-Shepherd`: Step-by-step verification without human annotations

### Iterative and Self-Training Approaches

Multiple training iterations can improve alignment quality through techniques like:
- `SAIL`: Self-improving efficient online alignment
- `SPIN`: Self-play fine-tuning 
- `Self-Rewarding`: Models generating their own reward signals

Sources: [Notes/Intro_RLHF.md:59-77](), [Notes/Intro_RLHF.md:84-88]()

## Data Construction and Multi-modal Extensions

RLHF extends beyond text to multi-modal scenarios and alternative preference signal construction:

- **Multi-modal alignment**: Vision-language model preference optimization
- **Self-consistency preference**: Using model consistency as preference signal
- **List ranking**: Beyond pairwise preferences to ranked lists

Sources: [Notes/Intro_RLHF.md:84-89]()

## Integration with Advanced Reasoning

RLHF techniques form the foundation for advanced reasoning capabilities, particularly in mathematical and logical domains. The connection between RLHF optimization and emergence of reasoning patterns is explored extensively in the DeepSeek-R1 research line, demonstrating how reinforcement learning can produce qualitative improvements in model reasoning abilities.

For detailed coverage of how RLHF enables advanced reasoning emergence, see [DeepSeek-R1 and Advanced LLM Reasoning](#3).

Sources: [Notes/Intro_RLHF.md:1-101]()

---

