<!-- source: DeepWiki mcp.deepwiki.com · repo TsinghuaC3I/Awesome-RL-Reasoning-Recipes · page 2 RL Reasoning Taxonomy · fetched 2026-11-19 -->

# RL Reasoning Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains the high-level categorization of Reinforcement Learning (RL) reasoning projects into three main categories: Large Language Models (LLMs), Multimodal Models, and Agentic Applications. This taxonomy provides the organizational framework for understanding how different RL reasoning approaches relate to each other, what technical components they share, and how they differ in their applications.

For information about specific technical components like algorithms and reward functions, see [Technical Components](#3).

## Overview of the RL Reasoning Taxonomy

The field of applying reinforcement learning to enhance reasoning capabilities can be organized into three distinct but interconnected categories, each with its own focus, techniques, and applications.

### Taxonomy Diagram

```mermaid
graph TD
    RLR["RL for Reasoning"]
    RLR --> LLM["Large Language Models"]
    RLR --> MM["Multimodal Models"]
    RLR --> AA["Agentic Applications"]
    
    LLM --> L1["PRIME-RL"]
    LLM --> L2["DeepSeek-R1"]
    LLM --> L3["Kimi k1.5"]
    LLM --> L4["TinyZero"]
    LLM --> L5["OREAL"]
    LLM --> L6["..."]
    
    MM --> M1["Open-R1-MultiModal"]
    MM --> M2["R1-V"]
    MM --> M3["VLM-R1"]
    MM --> M4["Visual-RFT"]
    MM --> M5["MM-Eureka"]
    MM --> M6["..."]
    
    AA --> A1["RAGEN"]
    AA --> A2["Verifiers"]
    AA --> A3["ReSearch"]
    AA --> A4["Search-R1"]
    AA --> A5["R1-Searcher"]
    AA --> A6["..."]
```

Sources: [README.md:17-25]()

## Main Categories

### Large Language Models (LLMs)

This category focuses on using reinforcement learning to enhance the reasoning capabilities of text-only language models. Projects in this category typically work with foundation models like Qwen, DeepSeek, Llama, and others, applying various RL algorithms to teach them advanced reasoning skills.

Key characteristics:
- Focus on textual reasoning tasks (math, coding, logic)
- Often employ long chain-of-thought processes
- Typically use rule-based reward systems

Example projects include PRIME-RL, DeepSeek-R1, Kimi k1.5, TinyZero, OREAL, and others.

Sources: [README.md:22-50](), [README.md:83-117]()

### Multimodal Models

This category covers projects that apply reinforcement learning to enhance reasoning in models that process both text and visual (or other sensory) information. These projects extend RL techniques to help models reason about visual content, spatial relationships, and multimodal tasks.

Key characteristics:
- Combine visual and textual understanding
- Often focus on spatial reasoning, visual grounding, and object detection
- May use specialized rewards like IoU (Intersection over Union) for visual tasks

Example projects include Open-R1-MultiModal, R1-V, VLM-R1, Visual-RFT, MM-Eureka, and others.

Sources: [README.md:23-24](), [README.md:120-142]()

### Agentic Applications

This category includes projects that implement RL-enhanced reasoning models in interactive systems that act as agents. These projects focus on using RL to teach models to interact with environments, use tools, and execute multi-step plans.

Key characteristics:
- Enable models to interact with external tools and environments
- Focus on search capabilities and retrieval-augmented generation
- Often involve multi-turn interactions and planning

Example projects include RAGEN, Verifiers, ReSearch, Search-R1, R1-Searcher, and others.

Sources: [README.md:24-25](), [README.md:145-154]()

## Project Composition and Common Patterns

### Components of a Typical RL Reasoning Project

```mermaid
graph TD
    Project["RL Reasoning Project"]
    Project --> BM["Backbone Model"]
    Project --> RLA["RL Algorithm"]
    Project --> TD["Training Dataset"]
    Project --> RC["Rollout Configuration"]
    Project --> RF["Reward Function"]
    Project --> PO["Policy Optimization"]
    
    BM --> BM1["LLMs: Qwen, DeepSeek, Llama, etc."]
    BM --> BM2["VLMs: Qwen-VL, LLaVA, etc."]
    
    RLA --> RLA1["GRPO"]
    RLA --> RLA2["PPO"]
    RLA --> RLA3["REINFORCE++"]
    RLA --> RLA4["RLOO"]
    RLA --> RLA5["Custom Variants"]
    
    RF --> RF1["Rule-based Rewards"]
    RF --> RF2["Outcome Rewards"]
    RF --> RF3["Process Rewards"]
    RF --> RF4["Length Penalty Rewards"]
    
    PO --> PO1["KL Loss"]
    PO --> PO2["Length Penalty"]
    PO --> PO3["Token-level Loss"]
    
    TD --> TD1["Math Problems"]
    TD --> TD2["Code/Logic Problems"]
    TD --> TD3["Visual Reasoning Tasks"]
    TD --> TD4["QA Datasets"]
```

Sources: [README.md:77-159](), [README.md:160-461]()

This diagram illustrates the common components that make up a typical RL reasoning project. Each project typically includes a backbone model (LLM or visual-language model), an RL algorithm, training datasets, rollout configurations, reward functions, and policy optimization techniques.

### Evolution of R1-Style Models in Text and Vision

One significant pattern observed in the repository is the evolution and influence of DeepSeek-R1 on numerous derivative projects across different domains:

```mermaid
flowchart LR
    DeepSeekR1["DeepSeek-R1"] --> OpenR1["Open-R1"]
    DeepSeekR1 --> SimpleRL["SimpleRL-Reason"]
    DeepSeekR1 --> DeepScaleR["DeepScaleR"]
    DeepSeekR1 --> OpenRZ["Open-Reasoner-Zero"]
    DeepSeekR1 --> OatZero["Oat-Zero"]
    
    DeepSeekR1 --> MMExtension["Multimodal Extensions"]
    MMExtension --> OpenR1MM["Open-R1-MultiModal"]
    MMExtension --> R1V["R1-V"]
    MMExtension --> VLMR1["VLM-R1"]
    MMExtension --> VisualR1Zero["VisualThinker-R1-Zero"]
    
    DeepSeekR1 --> AgentExtension["Agent Extensions"]
    AgentExtension --> R1Searcher["R1-Searcher"]
    AgentExtension --> SearchR1["Search-R1"]
    
    subgraph "R1-Style Extensions"
        MMExtension
        AgentExtension
    end
    
    subgraph "Core LLM Improvements"
        OpenR1
        SimpleRL
        DeepScaleR
        OpenRZ
        OatZero
    end
```

Sources: [README.md:177-191](), [README.md:212-240](), [README.md:555-619](), [README.md:783-826]()

This diagram shows how the DeepSeek-R1 approach has influenced the development of numerous derivative projects. The evolution has three main branches:

1. **Core LLM Improvements**: Projects that refine or scale the original R1 approach
2. **Multimodal Extensions**: Projects that apply R1-style training to vision-language models
3. **Agent Extensions**: Projects that incorporate search capabilities and other interactive functionalities

## Technical Foundation: RL Algorithms and Reward Functions

### RL Algorithm Taxonomy

```mermaid
graph TD
    RL["RL Algorithms for Reasoning"]
    RL --> PolicyGradient["Policy Gradient Methods"]
    RL --> ValueBased["Value-Based Methods"]
    RL --> Hybrid["Hybrid Methods"]
    
    PolicyGradient --> PPO["PPO"]
    PolicyGradient --> GRPO["GRPO"]
    PolicyGradient --> REINFORCE["REINFORCE++"]
    PolicyGradient --> TOPR["TOPR"]
    PolicyGradient --> LCPO["LCPO"]
    
    ValueBased --> RLOO["RLOO"]
    
    Hybrid --> VCPPO["VC-PPO"]
    Hybrid --> VAPO["VAPO"]
    Hybrid --> DAPO["DAPO"]
    
    PPO --> DrGRPO["Dr. GRPO"]
    PPO --> DiffuGRPO["diffu-GRPO"]
    
    subgraph "Length Control"
        LCPO
    end
    
    subgraph "Value Improvements"
        VCPPO
        VAPO
    end
    
    subgraph "Stability Enhancements"
        DAPO
        DrGRPO
    end
```

Sources: [README.md:160-507]()

This diagram categorizes the various reinforcement learning algorithms used in reasoning models into policy gradient methods, value-based methods, and hybrid approaches. Each algorithm has specific applications and advantages:

- **Policy Gradient Methods**: Predominantly variations of PPO and GRPO, focus on directly optimizing the policy
- **Value-Based Methods**: Including RLOO, more focused on estimating value functions
- **Hybrid Methods**: Approaches that incorporate value function improvements while still using policy gradient updates

Many projects have introduced specialized variants designed to address specific challenges in RL for reasoning, such as:
- Length control for reasoning chains (LCPO)
- Value estimation improvements (VC-PPO, VAPO)
- Training stability enhancements (DAPO, Dr. GRPO)

### Reward Functions Taxonomy

```mermaid
graph LR
    RWD["Reward Functions"]
    RWD --> RB["Rule-based"]
    RWD --> PB["Process-based"]
    RWD --> OB["Outcome-based"]
    
    RB --> Format["Format Reward"]
    RB --> Logic["Logic Verification"]
    RB --> Syntax["Syntax Checking"]
    
    PB --> Length["Length Penalty"]
    PB --> Step["Step-wise Rewards"]
    PB --> Token["Token-level Rewards"]
    PB --> PRM["Process Reward Models (PRM)"]
    
    OB --> Accuracy["Accuracy Reward"]
    OB --> EM["Exact Match"]
    OB --> F1["F1 Score"]
    OB --> IoU["IoU for Visual Tasks"]
    
    subgraph "Multimodal Specific"
        IoU
        Physics["Physics Reward"]
        Rendering["Rendering-based"]
    end
    
    PB --> Physics
    PB --> Rendering
```

Sources: [README.md:166-173](), [README.md:184-187](), [README.md:204-205](), [README.md:220-221](), [README.md:254-255](), [README.md:273-274](), [README.md:306-307](), [README.md:392-393](), [README.md:458-459](), [README.md:474-475](), [README.md:532-533](), [README.md:612-613](), [README.md:632-633](), [README.md:648-649](), [README.md:664-665](), [README.md:679-680](), [README.md:726-727](), [README.md:759-760](), [README.md:794-795](), [README.md:808-809](), [README.md:821-822](), [README.md:837-838]()

This diagram maps the reward functions used in RL for reasoning, categorized into:

- **Rule-based**: Rewards focusing on adherence to predefined rules (format checking, logic verification)
- **Process-based**: Rewards evaluating the reasoning process itself (length penalties, step-wise rewards)
- **Outcome-based**: Rewards assessing final results (accuracy, exact match)

Multimodal models often require specialized reward functions like IoU for visual tasks, physics-based rewards for spatial reasoning, or rendering-based rewards for 3D tasks.

## Comparative Analysis

The following table summarizes key characteristics of projects across the three main taxonomy categories:

| Category | Typical Backbone Models | Common RL Algorithms | Primary Reward Types | Representative Benchmarks |
|----------|------------------------|---------------------|---------------------|--------------------------|
| **Large Language Models** | Qwen, DeepSeek, Llama | GRPO, PPO, REINFORCE++ | Rule-based, Outcome | AIME, MATH, GSM8K, GPQA, CodeForces |
| **Multimodal Models** | Qwen-VL, InternVL | GRPO, PPO | IoU, Format, Accuracy | MathVista, MMMU, CLEVR, RefCOCO |
| **Agentic Applications** | Various LLMs + Tool APIs | GRPO, REINFORCE++ | Format, Exact Match | HotpotQA, NaturalQuestions, 2WikiMultiHopQA |

Sources: [README.md:83-154]()

## Summary

The RL Reasoning Taxonomy provides a framework for understanding and organizing the diverse landscape of projects applying reinforcement learning to enhance reasoning capabilities in AI systems. The three main categories—Large Language Models, Multimodal Models, and Agentic Applications—share many technical foundations while addressing different domains and challenges.

Common patterns observed across the taxonomy include:

1. The widespread adoption of GRPO and PPO-based algorithms, often with domain-specific modifications
2. The use of rule-based rewards as a primary signal for learning
3. The influence of DeepSeek-R1 as a foundational approach that has been adapted across domains
4. The evolution towards specialized techniques for handling long reasoning chains
5. The emergence of hybrid methods that combine value-based and policy-based approaches

For more details on specific implementation approaches and technical components, refer to the [RL Algorithms for Reasoning](#3.1) and [Reward Functions in RL Reasoning](#3.2) pages.

Sources: [README.md:77-81]()

---

