# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki provides documentation for the "Awesome RL Reasoning Recipes" ("Triple R") repository, a comprehensive collection of resources related to reinforcement learning (RL) for reasoning in large language models (LLMs), multimodal models, and agentic applications. The repository serves as a curated index of models, datasets, reward designs, optimization methods, and empirical findings in this rapidly evolving field.

The purpose of this overview is to introduce the repository structure, explain its organization, and provide context for the various components of RL-based reasoning systems. For specific details about taxonomy of RL reasoning projects, see [RL Reasoning Taxonomy](#2); for technical components, see [Technical Components](#3); and for the evolution of R1-style models, see [Evolution of R1-Style Models](#4).

Sources: [README.md:1-5]()

## Repository Scope and Purpose

The repository focuses on documenting recent advances in using reinforcement learning to improve reasoning capabilities in AI systems, with emphasis on work published from 2025 onward. Its core mission is to organize and catalog:

1. **Models and implementations** of reasoning-enhanced systems using RL
2. **Datasets** used for training these systems 
3. **Reward designs** and optimization methods
4. **Empirical findings** and performance benchmarks
5. **Theoretical insights** into how RL improves reasoning

The repository is organized around three main categories that represent distinct but related applications of RL for reasoning enhancement.

```mermaid
graph TD
    RLR["RL for Reasoning"]
    RLR --> LLM["Large Language Models"]
    RLR --> MM["Multimodal Models"]
    RLR --> AA["Agentic Applications"]
    
    LLM --> L1["Text-based reasoning via<br/>step-by-step thinking"]
    LLM --> L2["Math & logic problem solving"]
    LLM --> L3["Code & algorithm generation"]
    
    MM --> M1["Visual reasoning"]
    MM --> M2["Spatial understanding"]
    MM --> M3["Cross-modal inference"]
    
    AA --> A1["Search-augmented reasoning"]
    AA --> A2["Interactive problem solving"]
    AA --> A3["Tool-using capabilities"]

    style RLR fill:#f5f5f5,stroke:#333
    style LLM fill:#f5f5f5,stroke:#333
    style MM fill:#f5f5f5,stroke:#333
    style AA fill:#f5f5f5,stroke:#333
```

**Diagram: High-Level Taxonomy of RL Reasoning Categories**

Sources: [README.md:18-75]()

## Core Categories

The repository categorizes projects into three main domains:

### Large Language Models (LLMs)

This section covers projects that apply RL to enhance reasoning capabilities in text-based large language models. These projects typically focus on improving step-by-step thinking, mathematical problem-solving, and logical reasoning. Examples include PRIME-RL, DeepSeek-R1, TinyZero, and OREAL.

### Multimodal Models

This section catalogs projects that extend reasoning capabilities to models that combine text with visual or other sensory inputs. These projects apply RL techniques to improve visual understanding, spatial reasoning, and cross-modal inference. Examples include Open-R1-MultiModal, R1-V, VLM-R1, and Visual-RFT.

### Agentic Applications

This section documents projects that implement RL-enhanced reasoning in interactive environments where models need to make decisions, use tools, or engage in multi-step interactions. Examples include R1-Searcher, AutoCoA, Search-R1, and RAGEN.

Sources: [README.md:76-146]()

## Technical Components of RL Reasoning Projects

Each RL reasoning project typically consists of several core technical components that define its approach. Understanding these components is essential for navigating the repository effectively.

```mermaid
graph TD
    Project["RL Reasoning Project"]
    Project --> BM["Backbone Model"]
    Project --> RLA["RL Algorithm"]
    Project --> TD["Training Dataset"]
    Project --> RC["Rollout Configuration"]
    Project --> RF["Reward Function"]
    Project --> PO["Policy Optimization"]
    
    BM --> BM1["Base Models<br/>(e.g., Qwen, DeepSeek, Llama)"]
    BM --> BM2["Size Variants<br/>(1.5B to 72B parameters)"]
    
    RLA --> RLA1["GRPO<br/>(Generalized Reward-weighted Policy Optimization)"]
    RLA --> RLA2["PPO<br/>(Proximal Policy Optimization)"]
    RLA --> RLA3["REINFORCE++"]
    RLA --> RLA4["RLOO<br/>(Reinforcement Learning with<br/>Oracle Observations)"]
    
    RF --> RF1["Rule-based Rewards<br/>(format correctness, syntax)"]
    RF --> RF2["Outcome Rewards<br/>(answer correctness)"]
    RF --> RF3["Process Rewards<br/>(step-wise evaluation)"]
    RF --> RF4["Length Penalty Rewards"]
    
    PO --> PO1["KL Loss<br/>(preventing divergence from original model)"]
    PO --> PO2["Length Penalty<br/>(controlling response length)"]
    PO --> PO3["Token-level Loss<br/>(fine-grained optimization)"]
    
    TD --> TD1["Problem Collections<br/>(GSM8K, MATH, etc.)"]
    TD --> TD2["Custom Datasets"]
    TD --> TD3["Synthetic Data"]
    
    RC --> RC1["Batch Size × Samples per Prompt"]
    RC --> RC2["Temperature Settings"]
    RC --> RC3["Online Filtering Strategies"]
    
    style Project fill:#f5f5f5,stroke:#333
```

**Diagram: Key Components of RL Reasoning Projects**

Sources: [README.md:155-193](), [README.md:863-874]()

### Backbone Models

Most projects use established foundation models like Qwen, DeepSeek, or Llama as their starting point, ranging from efficient 1.5B parameter models to larger 32B or 72B parameter versions. The choice of backbone model significantly impacts both the training efficiency and resulting capabilities.

### RL Algorithms

Common algorithms include:
- **GRPO (Generalized Reward-weighted Policy Optimization)**: Widely used in projects like DeepSeek-R1
- **PPO (Proximal Policy Optimization)**: A stable policy gradient method used in projects like PRIME-RL
- **REINFORCE++**: An enhanced version of the REINFORCE algorithm
- **RLOO (Reinforcement Learning with Oracle Observations)**: Uses oracle feedback during training

### Reward Functions

Reward functions in RL reasoning projects typically fall into three categories:
1. **Rule-based Rewards**: Evaluating adherence to format, syntax, and other predefined rules
2. **Outcome Rewards**: Based on the correctness of final answers
3. **Process Rewards**: Evaluating the quality of intermediate reasoning steps
4. **Length Penalties**: Controlling the verbosity of responses

### Training Datasets

Projects utilize various datasets including:
- Established benchmarks (MATH, GSM8K, AIME)
- Custom-curated datasets
- Synthetic data generated specifically for RL training

### Rollout Configuration

This specifies how the reinforcement learning training is structured:
- Batch size and number of responses per prompt
- Temperature settings for controlling randomness
- Dynamic sampling and filtering strategies

### Policy Optimization

This encompasses the specific techniques used to update the model parameters:
- KL divergence penalties to prevent divergence from the original model
- Length penalties to control verbosity
- Token-level loss functions for fine-grained optimization

Sources: [README.md:155-597]()

## Project Documentation Format

Each project in the repository is documented using a consistent format that captures essential information about its approach, implementation, and results. This standardization makes it easier to compare different approaches and understand the evolution of techniques.

Below is an example of the project documentation format used throughout the repository:

| Field | Description |
|-------|-------------|
| Project or Paper | Name and link to the project or paper |
| GitHub | Link to the code repository |
| Backbone Model | The base model used (architecture, size, version) |
| RL Algorithm | The reinforcement learning algorithm employed |
| Training Dataset | Description of the training data, including size and source |
| Rollout Configuration | Details of how the RL training was conducted |
| Reward Function | The reward mechanism used to guide the learning |
| Policy Optimization | Specific optimization techniques applied |
| Benchmark | Performance metrics and comparison points |
| Core Insights | Key findings and contributions |
| Additional Notes | Supplementary information or implementation details |

Here's a simplified example from the repository:

```
| Project or Paper  | DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning |
| ----------------- | -------------------------------------------------------------------- |
| GitHub            | deepseek-ai/DeepSeek-R1 |
| Backbone Model    | DeepSeek-V3-Base |
| RL Algorithm      | GRPO |
| Training Dataset  | Unclear |
| Rollout Configuration | 4~64 samples for each prompt, temperature = 0.6 |
| Reward Function   | Rule-based Rewards |
| Policy Optimization | vanilla GRPO Loss |
| Benchmark         | OpenAI-o1 level on AIME 2024, Codeforces, GPQA Diamond, MATH-500, MMLU, SWE-bench Verified |
| Core Insights     | RL can boost LLMs' reasoning. DeepSeek-R1 series models prove effective, and distilling reasoning to small models works, while highlighting challenges in other methods. |
```

Sources: [README.md:156-193](), [README.md:863-874]()

## Repository Structure and Navigation

The repository is organized to facilitate easy navigation and discovery of relevant projects. The main structure follows the three core categories, with projects listed chronologically within each category.

```mermaid
flowchart TD
    ROOT["Awesome RL Reasoning Recipes"]
    ROOT --> NEWS["News Section<br/>Recent Updates"]
    ROOT --> TOC["Table of Contents"]
    ROOT --> OVW["Overview Section<br/>High-level description"]
    ROOT --> PROJ["Projects Section"]
    ROOT --> CONT["Contributing Guidelines"]
    
    PROJ --> LLM["Large Language Models<br/>Section"]
    PROJ --> MM["Multimodal Models<br/>Section"]
    PROJ --> AA["Agentic Applications<br/>Section"]
    
    LLM --> LLM1["Project 1: PRIME-RL"]
    LLM --> LLM2["Project 2: DeepSeek-R1"]
    LLM --> LLMN["Project N: ..."]
    
    MM --> MM1["Project 1: open-r1-multimodal"]
    MM --> MM2["Project 2: R1-V"]
    MM --> MMN["Project N: ..."]
    
    AA --> AA1["Project 1: RAGEN"]
    AA --> AA2["Project 2: Verifiers"]
    AA --> AAN["Project N: ..."]
    
    TOC --> JUMP["Quick Navigation Links<br/>to Latest Projects"]
    
    JUMP --> LLMJ["Latest LLM Projects"]
    JUMP --> MMJ["Latest Multimodal Projects"]
    JUMP --> AAJ["Latest Agent Projects"]
    
    style ROOT fill:#f5f5f5,stroke:#333
```

**Diagram: Repository Structure and Navigation**

Sources: [README.md:10-16](), [README.md:17-75]()

### Quick Navigation

The repository provides quick navigation links to jump to the latest projects in each category:
- Latest LLM Projects
- Latest Multimodal Projects 
- Latest Agent Projects

This makes it easy to find the most recent additions without scrolling through the entire repository.

### Project Chronology

Projects within each category are organized chronologically by publication date, using a standardized format (YYYY.MMDD). This allows users to trace the evolution of approaches over time and identify emerging trends.

Sources: [README.md:10-16](), [README.md:76-154]()

## Evolution and Trends

The repository documents several important trends in RL for reasoning, including:

1. **Scaling down**: Achieving strong reasoning with smaller models (e.g., TinyZero, DeepScaleR)
2. **Multimodal expansion**: Extending reasoning to visual and other modalities
3. **Agentic capabilities**: Combining reasoning with search and tool use
4. **Algorithm refinements**: Specialized variants of RL algorithms for reasoning tasks
5. **Reward engineering**: Increasingly sophisticated reward functions for guiding learning

For a more detailed exploration of how specific model approaches have evolved, particularly the influential R1-style models, see [Evolution of R1-Style Models](#4).

Sources: [README.md:17-75](), [README.md:76-154]()

## Conclusion

The Awesome RL Reasoning Recipes repository serves as a comprehensive resource for researchers and practitioners interested in applying reinforcement learning to enhance reasoning capabilities in AI systems. By organizing information about models, datasets, algorithms, and empirical findings in a standardized format, it facilitates comparison and understanding of different approaches. The repository is regularly updated with new projects, making it a valuable resource for staying current with this rapidly evolving field.

Sources: [README.md:1-5](), [README.md:875-889]()

---

# Page: RL Reasoning Taxonomy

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

# Page: RL for Large Language Models

# RL for Large Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of reinforcement learning (RL) methodologies applied specifically to text-based large language models (LLMs) for enhancing reasoning capabilities. We cover the key components, algorithms, methodologies, and notable projects in this domain. For information about RL applied to multimodal models that combine text with visual information, see [RL for Multimodal Models](#2.2). For implementations of RL-enhanced models in interactive agent systems, see [RL for Agentic Applications](#2.3).

Sources: [README.md:78-85]()

## Evolution of RL Approaches for LLM Reasoning

The field of applying reinforcement learning to enhance reasoning in LLMs has evolved rapidly since early 2025, with several landmark implementations establishing core techniques and approaches that subsequent projects have built upon or refined.

### Timeline of Major Projects

```mermaid
flowchart LR
    PRIMERL["PRIME-RL\n(2025.01)"] --> DeepSeekR1["DeepSeek-R1\n(2025.01)"]
    
    DeepSeekR1 --> OpenR1["Open-R1\n(Open-source replication)"]
    DeepSeekR1 --> TinyZero["TinyZero\n(Small model implementation)"]
    DeepSeekR1 --> SimpleRL["SimpleRL\n(7B model with 8K examples)"]
    
    DeepSeekR1 --> OREAL["OREAL\n(Outcome reward exploration)"]
    DeepSeekR1 --> DeepScaleR["DeepScaleR\n(Context length scaling)"]
    
    DeepSeekR1 --> ORZ["Open-Reasoner-Zero\n(Enhanced efficiency)"]
    DeepSeekR1 --> LogicRL["Logic-RL\n(Rule-based RL)"]
    
    SimpleRL --> LIMR["LIMR\n(Less Is More for RL)"]
    
    TinyZero --> OatZero["Oat-Zero\n(Debiased GRPO)"]
    
    subgraph "Algorithmic Improvements"
        VCPPO["VC-PPO\n(Value-Calibrated PPO)"]
        DAPO["DAPO\n(Dynamic Advantage PPO)"]
        TOPR["TOPR\n(Tapered Off-Policy REINFORCE)"]
        LCPOL1["LCPO-L1\n(Length Controlled Optimization)"]
    end
    
    DeepSeekR1 --> VCPPO
    DeepSeekR1 --> DAPO
    DeepSeekR1 --> TOPR
    DeepSeekR1 --> LCPOL1
```

Sources: [README.md:85-118](), [README.md:160-538]()

## Key RL Algorithms for LLM Reasoning

RL algorithms designed or adapted for LLM reasoning focus on effectively optimizing the model's generation policy based on various reward signals. These algorithms have evolved to address specific challenges in training reasoning models, such as long sequence lengths, sparse rewards, and stability issues.

```mermaid
graph TD
    RLA["RL Algorithms for LLMs"]
    
    RLA --> PG["Policy Gradient Methods"]
    RLA --> VB["Value-Based Methods"]
    RLA --> HY["Hybrid Methods"]
    
    PG --> PPO["PPO\n(Proximal Policy Optimization)"]
    PG --> GRPO["GRPO\n(Generalized Reward-weighted\nPolicy Optimization)"]
    PG --> RE["REINFORCE++"]
    PG --> TOPR["TOPR\n(Tapered Off-Policy REINFORCE)"]
    PG --> LCPO["LCPO\n(Length Controlled\nPolicy Optimization)"]
    
    VB --> RLOO["RLOO\n(Reinforcement Learning with\nOutcome Optimization)"]
    
    HY --> VCPPO["VC-PPO\n(Value-Calibrated PPO)"]
    HY --> VAPO["VAPO\n(Value-based Augmented PPO)"]
    HY --> DAPO["DAPO\n(Dynamic Advantage PPO)"]
    
    PPO --> DrGRPO["Dr. GRPO\n(Debiased GRPO)"]
    PPO --> DiffuGRPO["diffu-GRPO\n(for Diffusion LLMs)"]
```

### Common Algorithm Implementations

| Algorithm | Key Features | Notable Projects | Strengths |
|-----------|--------------|------------------|-----------|
| GRPO | Token-level optimization, no explicit KL regularization | DeepSeek-R1, Open-R1, TinyZero | Effective for base models without SFT, stable across long sequences |
| PPO | Clipped objective, KL regularization | PRIME-RL, SimpleRL, Open-Reasoner-Zero | Versatile, works well with various reward designs |
| REINFORCE++ | Enhanced gradient weighting, unbiased KL regularization | Logic-RL, R1-Searcher | Simpler implementation, efficient for specific tasks |
| VC-PPO | Value pretraining, decoupled GAE | - | Addresses value estimation issues in long sequences |
| DAPO | Dynamic sampling, clip-higher, token-level loss | DAPO | Improved stability and efficiency for long-chain reasoning |
| TOPR | Asymmetric tapered importance sampling | - | Enables stable off-policy learning without explicit KL regularization |
| LCPO-L1 | Length-controlled optimization | L1 | Precise control over reasoning length via instructions |

Sources: [README.md:87-115](), [README.md:366-397](), [README.md:434-447]()

## Components of RL Training Systems for LLMs

The implementation of RL for LLM reasoning involves several key components that work together to create an effective training system. Each component addresses specific aspects of the training process to enhance reasoning capabilities.

```mermaid
graph TD
    RLSYS["RL System for LLM Reasoning"]
    
    RLSYS --> BM["Backbone Model"]
    RLSYS --> RLA["RL Algorithm"]
    RLSYS --> TDS["Training Dataset"]
    RLSYS --> RC["Rollout Configuration"]
    RLSYS --> RF["Reward Function"]
    RLSYS --> PO["Policy Optimization"]
    
    BM --> BM1["Base Models\nQwen/DeepSeek/Llama"]
    BM --> BM2["Sizes\n1.5B to 70B parameters"]
    
    RLA --> RLA1["Policy Gradient\nMethods"]
    RLA --> RLA2["Value-Based\nMethods"]
    RLA --> RLA3["Hybrid\nApproaches"]
    
    TDS --> TDS1["Math Problems\n(MATH, AMC, AIME)"]
    TDS --> TDS2["Code/Logic Problems\n(Codeforces, K&K)"]
    TDS --> TDS3["Curated Sets\n(LIMR, DAPO-Math)"]
    
    RC --> RC1["Sample Count\n(4-64 per prompt)"]
    RC --> RC2["Temperature\n(0.6-1.2)"]
    RC --> RC3["Dynamic Sampling"]
    
    RF --> RF1["Rule-based\nVerifiers"]
    RF --> RF2["Outcome\nRewards"]
    RF --> RF3["Process\nRewards"]
    RF --> RF4["Length\nPenalties"]
    
    PO --> PO1["KL Regularization\n(0-0.04 coefficient)"]
    PO --> PO2["Token-level\nOptimization"]
    PO --> PO3["Length-aware\nOptimization"]
```

### 1. Backbone Models

RL for reasoning is typically applied to pre-trained foundation models. Common backbone models include:

| Model Family | Examples | Parameter Sizes | Typical Usage |
|--------------|----------|-----------------|---------------|
| Qwen | Qwen-2.5-Math-7B, Qwen-2.5-32B | 1.5B - 32B | Math reasoning, general reasoning |
| DeepSeek | DeepSeek-V3-Base | 7B - 67B | Complex reasoning, code generation |
| Llama | Llama-3-8B, Llama-3.1-8B | 8B - 70B | General reasoning, instruction following |

### 2. Training Datasets

Effective datasets for RL training typically include:

- **Mathematical problems**: MATH, AMC, AIME competitions
- **Coding challenges**: Codeforces, software engineering problems
- **Logic puzzles**: Knights and Knaves, Countdown
- **Curated collections**: LIMR (1.4K high-quality examples), DAPO-Math-17k

### 3. Rollout Configurations

These settings control how model outputs are sampled during RL training:

- **Sample count**: 4-64 responses per prompt
- **Temperature**: Typically 0.6-1.2 (higher values encourage exploration)
- **Dynamic sampling**: Adjusting samples based on problem difficulty (used in DAPO)
- **Online filtering**: Selecting samples based on reward or other criteria

### 4. Reward Functions

The design of reward signals is critical for effective RL training:

- **Rule-based rewards**: Programmatic verification of outputs against expected patterns
- **Outcome rewards**: Binary or continuous signals based on final answer correctness
- **Process rewards**: PRIME-RL's implicit PRM provides token-level rewards
- **Length penalties**: Cosine rewards or explicit penalties to control output length

### 5. Policy Optimization Techniques

These methods help stabilize and improve RL training:

- **KL divergence regularization**: Prevents excessive policy drift (coefficient typically 0-0.04)
- **Token-level optimization**: Applies finer-grained optimization at each generation step
- **Length-aware optimization**: LCPO-L1 and cosine rewards explicitly manage response length

Sources: [README.md:166-173](), [README.md:180-190](), [README.md:196-207](), [README.md:219-241](), [README.md:366-397](), [README.md:434-447]()

## Typical RL Training Pipeline for LLMs

The implementation of RL for reasoning follows a consistent workflow pattern across most projects, with variations in specific components based on project goals and constraints.

```mermaid
graph TD
    Start["Pre-trained LLM"] --> Rollout["Rollout Generation\n(Multiple samples per prompt)"]
    Rollout --> Reward["Reward Calculation\n(Rule-based/Outcome/Process)"]
    Reward --> Filter["Sample Filtering\n(Optional)"]
    Filter --> Optimize["Policy Optimization\n(GRPO/PPO/REINFORCE++)"]
    Optimize --> Evaluate["Evaluation\n(Benchmark performance)"]
    Evaluate --> Decision{"Performance\nSatisfactory?"}
    Decision -->|"No"| Rollout
    Decision -->|"Yes"| Final["Optimized Reasoning Model"]
    
    subgraph "Key Parameters"
        Param1["Temperature: 0.6-1.0"]
        Param2["Batch Size: 64-512"]
        Param3["Samples per prompt: 4-16"]
        Param4["KL coefficient: 0-0.04"]
    end
```

Sources: [README.md:166-173](), [README.md:180-190](), [README.md:196-207](), [README.md:219-241]()

## Key Technical Challenges and Solutions

### 1. Long-Chain Reasoning Stability

LLMs often struggle with maintaining coherent reasoning over many steps. RL approaches address this through:

- **Value function pretraining**: VC-PPO pretrains value models to correct initialization bias
- **Decoupled GAE**: Separates advantage estimation between actor and critic (VC-PPO, VAPO)
- **Token-level optimization**: DAPO applies finer-grained optimization for each generation step
- **Length penalties**: LCPO-L1 and cosine rewards stabilize response length

### 2. Reward Design

Effective reward signals are crucial but challenging to design:

- **Process rewards**: PRIME-RL introduces implicit Process Reward Models
- **Rule-based verifiers**: Most systems use programmatic verification of outputs
- **Online filtering**: Many approaches filter samples during training based on quality
- **Curriculum strategies**: DeepScaleR and LIMR introduce curriculum learning approaches

### 3. Scaling and Efficiency

Implementing RL for large models presents computational challenges:

- **Parameter-efficient approaches**: TinyZero demonstrates effective RL on small (1.5B-3B) models
- **Data curation**: LIMR shows that carefully selected smaller datasets can outperform larger ones
- **Context length scaling**: DeepScaleR's iterative lengthening enables more effective scaling
- **Multi-stage training**: Skywork-OR1 implements multi-stage GRPO with adaptive entropy control

Sources: [README.md:366-397](), [README.md:263-278](), [README.md:324-328](), [README.md:434-447](), [README.md:464-477](), [README.md:494-507](), [README.md:526-537]()

## Performance Comparison of Major Projects

The table below summarizes the performance of key RL-enhanced reasoning models on major benchmarks:

| System | Size | AIME 2024 | MATH 500 | GSM8K | GPQA Diamond |
|--------|------|-----------|----------|--------|--------------|
| DeepSeek-R1 | 67B | 50%+ | 86.6% | 97.6% | 80.0% |
| PRIME-RL | 7B | 48%+ | 82.8% | 97.2% | 77.3% |
| Kimi k1.5 | Closed | 49%+ | 82%+ | 97%+ | - |
| SimpleRL | 7B | 47%+ | 80%+ | - | - |
| Open-Reasoner-Zero | 32B | - | - | - | 81.4% |
| OREAL | 32B | 50%+ | 85%+ | - | - |
| DeepScaleR | 1.5B | 47.0% | 80.4% | - | - |
| DAPO | 32B | 50%+ | - | - | - |

Sources: [README.md:87-115](), [README.md:189](), [README.md:206](), [README.md:240](), [README.md:277](), [README.md:308](), [README.md:342](), [README.md:445]()

## Implementation Best Practices

### Reward Engineering

- **Binary rewards** work well for clear-cut reasoning tasks with verifiable answers
- **Cosine rewards** effectively control response length while maintaining accuracy
- **Process rewards** (like in PRIME-RL) provide denser feedback for complex tasks
- **Length penalties** prevent excessive verbosity without sacrificing accuracy

### Sampling Strategies

- **Higher temperatures** (0.7-1.0) encourage exploration during training
- **Dynamic sampling** (DAPO) focuses computational resources on challenging problems
- **Online filtering** improves training efficiency by selecting high-quality samples
- **Curriculum approaches** (DeepScaleR, LIMR) gradually increase task difficulty

### Optimization Techniques

- **Lower or zero KL penalties** often work better for reasoning tasks than in instruction tuning
- **Token-level optimization** improves long-chain reasoning quality
- **Length-aware optimization** (LCPO-L1) enables precise control over reasoning depth
- **Adaptive entropy control** (Skywork-OR1) prevents premature convergence

Sources: [README.md:166-173](), [README.md:263-278](), [README.md:324-328](), [README.md:434-447](), [README.md:494-507](), [README.md:526-537]()

## Emergent Capabilities and Research Findings

Several key findings have emerged from research in RL for LLM reasoning:

1. **Aha moments**: Models can develop self-reflective reasoning capabilities through RL without explicit supervision (DeepSeek-R1, TinyZero)

2. **Small model scaling**: Even small models (1.5B-7B parameters) can develop strong reasoning with proper RL training (TinyZero, DeepScaleR, SimpleRL)

3. **Data efficiency**: Carefully curated small datasets can outperform larger ones (LIMR's 1.4K samples vs. 8K standard datasets)

4. **Length control**: RL can effectively optimize for different reasoning lengths based on task requirements (LCPO-L1)

5. **Algorithm improvements**: Enhanced algorithms like VC-PPO, DAPO, and TOPR address specific challenges in training reasoning models

6. **Base model capabilities**: The choice of base model significantly impacts final performance, with some models showing stronger inherent reasoning potential (Oat-Zero)

Sources: [README.md:189-190](), [README.md:277-278](), [README.md:324-328](), [README.md:366-397](), [README.md:464-477]()

---

# Page: RL for Multimodal Models

# RL for Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the application of Reinforcement Learning (RL) techniques to enhance reasoning capabilities in Multimodal Models, specifically those handling both visual and textual information. We focus on how RL methods are adapted for vision-language models (VLMs) to improve complex reasoning tasks involving images, diagrams, and videos.

For information about text-only RL reasoning approaches, see [RL for Large Language Models](#2.1), and for interactive systems that apply RL reasoning in agent settings, see [RL for Agentic Applications](#2.3).

## Multimodal RL Reasoning Overview

Multimodal RL reasoning extends the success of reinforcement learning from text-only models to systems that process both visual and textual information. These approaches aim to develop VLMs capable of complex visual analysis, spatial reasoning, mathematical problem-solving with visual context, and structured thinking about visual information.

### Architecture of Multimodal RL Systems

**Multimodal RL System Architecture**

```mermaid
flowchart TD
    subgraph "Multimodal RL System"
        VLM["Vision-Language Model"]
        RL["RL Algorithm"]
        RWD["Reward Function"]
        VIS["Visual Input"]
        TXT["Text Prompt"]
        OUT["Model Output/Response"]
        EVAL["Reward Evaluation"]
        
        VIS --> VLM
        TXT --> VLM
        VLM --> OUT
        OUT --> EVAL
        RWD --> EVAL
        EVAL -- "Rewards/Gradients" --> RL
        RL -- "Parameter Updates" --> VLM
    end
    
    subgraph "Common Reward Components"
        ACC["Accuracy Reward"]
        FMT["Format Reward"]
        IOU["IoU Reward"]
        PHY["Physics Reward"]
        RND["Rendering Reward"]
        LEN["Length Penalty"]
        
        ACC --> RWD
        FMT --> RWD
        IOU --> RWD
        PHY --> RWD
        RND --> RWD
        LEN --> RWD
    end
```

Sources: [README.md:550-670](). This diagram synthesizes information from the multimodal projects section and their implementations.

## Key Components of Multimodal RL Systems

### 1. Backbone Models

The majority of multimodal RL reasoning projects are built on pre-trained vision-language models (VLMs), with Qwen family models being particularly prominent.

| Model Family | Variants | Used In |
|--------------|----------|---------|
| Qwen VL      | Qwen2-VL-2B, Qwen2-VL-7B | Open-R1-MultiModal, R1-V, Visual-RFT |
| Qwen VL      | Qwen2.5-VL-3B, Qwen2.5-VL-7B | VLM-R1, R1-VLM, Curr_ReFT, MMR1, MetaSpatial |
| Custom       | InternVL2.5-38B, Kimi-VL-A3B | MM-Eureka, Kimi-VL-Thinking |

Sources: [README.md:555-565](). [README.md:610-620](). [README.md:640-650]().

### 2. RL Algorithms

GRPO (Gated Recurrent Policy Optimization) dominates as the algorithm of choice in multimodal RL systems, with several projects implementing custom variations.

**Evolution of RL Algorithms for Multimodal Reasoning**

```mermaid
flowchart LR
    subgraph "Base RL Algorithms"
        GRPO["GRPO\n(Most Common)"]
        PPO["PPO/PPO Variants"]
        POLICY["Online Policy\nMirror Decent"]
    end
    
    subgraph "Specialized Techniques"
        SSR["Selective Sample\nReplay (VL-Rethinker)"]
        CURR["Curriculum Learning\n(Curr-ReFT)"]
        ADAPT["Adaptive Entropy\nControl"]
        DYNA["Dynamic Sampling"]
    end
    
    GRPO --> VLR1["VLM-R1"]
    GRPO --> OPEN["Open-R1-MultiModal"]
    GRPO --> VTR1["VisualThinker-R1-Zero"]
    GRPO --> MME["MM-Eureka"]
    
    GRPO --> SSR
    GRPO --> CURR
    
    POLICY --> KIMI["Kimi-VL-Thinking"]
```

Sources: [README.md:555-565](). [README.md:766-780]().

### 3. Training Datasets

Multimodal RL systems train on specialized datasets that typically include:

1. **Visual reasoning tasks**: Logic and analysis of visual scenes (e.g., CLEVR)
2. **Mathematical reasoning with images**: Geometry problems, visual math (e.g., Math360K, Geo170K)
3. **Object detection and identification**: Locating objects within images (e.g., COCO, RefCOCO)
4. **Spatial reasoning**: 3D layouts, spatial relationships (e.g., 3D-Reasoning-Dataset)
5. **Video understanding**: Temporal reasoning in video (e.g., Charade-STA, GoT)

Most projects use datasets ranging from a few thousand to tens of thousands of examples.

Sources: [README.md:575-585](). [README.md:625-635](). [README.md:725-735]().

### 4. Reward Functions

Rule-based rewards are the foundation of multimodal RL systems, with task-specific components:

| Reward Type | Description | Used For |
|-------------|-------------|----------|
| Accuracy Reward | Assesses correctness of model output against ground truth | All reasoning tasks |
| Format Reward | Ensures output follows the desired structure/template | All tasks |
| IoU Reward | Intersection over Union for spatial accuracy | Object detection, Visual grounding |
| Physics Reward | Evaluates physical plausibility of spatial reasoning | 3D reasoning, spatial planning |
| Rendering Reward | Uses rendering-based evaluation of 3D scenes | Metaverse applications |
| Length Penalty | Controls verbosity of model responses | All tasks |

Sources: [README.md:565-575](). [README.md:705-715]().

## Multimodal Task Categories

Multimodal RL projects address diverse reasoning tasks requiring visual understanding:

**Multimodal Reasoning Task Taxonomy**

```mermaid
flowchart TD
    subgraph "Multimodal Reasoning Tasks"
        direction TB
        
        VR["Visual Reasoning"]
        MR["Mathematical\nReasoning"]
        OD["Object Detection /\nRecognition"]
        SD["Spatial\nUnderstanding"]
        VU["Video\nUnderstanding"]
        
        VR --> VC["Visual Counting\n(R1-V, VisualThinker)"]
        VR --> CR["Complex Reasoning\n(MM-Eureka, Open-R1-MM)"]
        VR --> LR["Logical Reasoning\n(VL-Rethinker)"]
        
        MR --> GM["Geometry\n(R1-V, Reason-RFT)"]
        MR --> VM["Visual Math\n(Kimi-VL-Thinking)"]
        MR --> MV["MathVision\n(MMR1)"]
        
        OD --> FG["Fine-grained\nClassification\n(Visual-RFT)"]
        OD --> CD["COCO Detection\n(VLM-R1)"]
        OD --> RG["Referring Expression\n(Curr_ReFT)"]
        
        SD --> 3D["3D Layout\n(MetaSpatial)"]
        SD --> SP["Spatial Transformation\n(Reason-RFT)"]
        
        VU --> TG["Temporal Grounding\n(VideoChat-R1)"]
        VU --> OT["Object Tracking\n(VideoChat-R1)"]
    end
```

Sources: [README.md:613-618](). [README.md:674-680](). [README.md:754-764]().

## Key Projects and Evolution

The field of multimodal RL reasoning has evolved rapidly, with several key projects marking significant progress:

### 1. Early Adaptations (Jan-Feb 2025)

* **Open-R1-MultiModal** (2025.01.28): First open-source application of R1-like RL to multimodal models
* **R1-V** (2025.02.02): Applied RL specifically to enhance visual reasoning and instruction-following
* **VLM-R1** (2025.02.15): Focused on stability and generalization through RL fine-tuning

### 2. Specialized Applications (Mar 2025)

* **Visual-RFT** (2025.03.03): Extended RL to visual perception tasks with limited data
* **R1-VLM** (2025.03.06): Enhanced complex visual reasoning tasks (spatial, counting, logic)
* **VisualThinker-R1-Zero** (2025.03.10): Applied RL directly to base VLMs without supervised fine-tuning
* **MM-Eureka** (2025.03.10): Demonstrated "aha moment" in visual reasoning through rule-based RL
* **Curr_ReFT** (2025.03.10): Introduced curriculum learning for generalization and reasoning
* **MMR1** (2025.03.11): Achieved state-of-the-art with small but high-quality data (6K samples)

### 3. Advanced Applications (Mar-Apr 2025)

* **MetaSpatial** (2025.03.15): Specialized in 3D spatial reasoning for metaverse applications
* **Reason-RFT** (2025.03.27): Used two-phase training (SFT then RL) for enhanced generalization
* **Kimi-VL-Thinking** (2025.04.09): Enhanced long-horizon reasoning in vision-language tasks
* **VideoChat-R1** (2025.04.09): Extended RL to video understanding and temporal reasoning
* **VL-Rethinker** (2025.04.10): Introduced Selective Sample Replay and Forced Rethinking

Sources: [README.md:120-142](). [README.md:555-780]().

**Comparative Performance on Key Metrics**

Most multimodal RL projects report significant performance improvements over their base models and supervised fine-tuning (SFT) counterparts:

| Project | Task | Improvement over Base | Improvement over SFT |
|---------|------|----------------------|---------------------|
| VisualThinker-R1-Zero | Visual Reasoning (CV-Bench) | +25% | +10.83% |
| Visual-RFT | Object Detection (COCO, 8-shot) | +27.8% | +17.2% |
| Curr_ReFT | Math (OOD, CLEVER-70K) | +55.9% | +42.9% |
| Reason-RFT | Spatial Transformation (OOD) | +59.45% | +20.86% |
| VideoChat-R1 | Temporal Grounding | +31.8% | +14.5% |

Sources: [README.md:647-651](). [README.md:615-620](). [README.md:677-683](). [README.md:727-730](). [README.md:759-764]().

## Implementation Patterns and Best Practices

### Common Approaches

1. **Rule-based rewards** that combine multiple components (format, accuracy, IoU)
2. **GRPO** as the default RL algorithm, occasionally with custom modifications
3. **PPO Loss** with KL regularization to prevent straying too far from base model
4. **Curriculum learning** to gradually increase task difficulty
5. **Two-phase training**: Some projects use SFT before RL to establish basic reasoning capability

### Emerging Techniques

1. **Selective Sample Replay** (from VL-Rethinker): Selectively replays challenging samples
2. **Physics and rendering rewards** (from MetaSpatial): For 3D spatial understanding
3. **Specialized token masking**: For optimizing specific parts of the response
4. **Online Policy Mirror Descent** (from Kimi-VL-Thinking): Alternative optimization approach

Sources: [README.md:705-715](). [README.md:745-750](). [README.md:765-780]().

## Challenges and Future Directions

### Current Challenges

1. **Computational efficiency**: Training multimodal RL systems requires significant resources
2. **Reward design complexity**: Creating effective rewards for visual tasks is challenging
3. **Generalization**: Ensuring models generalize beyond training data distribution
4. **Evaluation standardization**: Benchmarks and metrics vary across projects

### Future Directions

1. **Integration with agentic systems**: Combining multimodal reasoning with interactive capabilities
2. **Extended temporal understanding**: Enhancing reasoning over longer video sequences
3. **Cross-modal transfer**: Leveraging text-based reasoning advances for multimodal systems
4. **Reduced data requirements**: Developing approaches that require less training data
5. **Advanced 3D reasoning**: More sophisticated understanding of 3D spaces for AR/VR applications

Sources: [README.md:774-780](). [README.md:710-715](). [README.md:735-740]().

---

# Page: RL for Agentic Applications

# RL for Agentic Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides detailed information about applying reinforcement learning (RL) to enhance the capabilities of language model agents that interact with external environments and tools. Unlike RL for standard language models ([RL for Large Language Models](#2.1)) or visual understanding ([RL for Multimodal Models](#2.2)), agentic applications focus on systems that perform actions in environments, make decisions about tool usage, and engage in multi-step interactive workflows.

## 1. Introduction to Agentic RL Systems

Agentic RL systems represent an emerging paradigm where reinforcement learning is used to train language models to effectively interact with tools, environments, and external resources. These systems go beyond reasoning in isolated contexts by learning to:

1. Make decisions about when to use external tools
2. Execute search queries and integrate search results
3. Develop reasoning strategies that interleave thought and action
4. Optimize multi-step processes with complex dependencies

### Taxonomy of Agentic RL Applications

```mermaid
graph TD
    RLA["RL for Agentic Applications"]
    RLA --> SI["Search Integration"]
    RLA --> TU["Tool Use"]
    RLA --> RAI["Reasoning-Action Interleaving"]
    RLA --> MSO["Multi-Step Optimization"]
    
    SI --> SR1["Search-R1"]
    SI --> R1S["R1-Searcher"]
    
    TU --> DR["DeepResearcher"]
    TU --> VER["Verifiers"]
    
    RAI --> AC["AutoCoA"]
    RAI --> RGN["RAGEN"]
    
    MSO --> SW["SWiRL"]
    MSO --> RS["ReSearch"]
```

Sources: [README.md:144-153]()

## 2. Key Components and Architecture

Agentic RL systems typically consist of several crucial components that work together to enable effective decision-making and action-taking.

### Typical Architecture of Search-Augmented Agents

```mermaid
graph TD
    U["User Query"] --> LLM["LLM Agent"]
    LLM --> DM["Decision Maker"]
    DM -- "Decide to search" --> SE["Search Engine"]
    DM -- "Decide to reason" --> COT["Chain-of-Thought"]
    SE --> SR["Search Results"]
    SR --> PC["Process & Contextualize"]
    PC --> LLM
    COT --> LLM
    LLM --> AD["Answer/Decision"]
    
    subgraph "RL Training Loop"
        AD --> RF["Reward Function"]
        RF --> PO["Policy Optimization"]
        PO --> LLM
    end
```

Sources: [README.md:146-152](), [README.md:786-826]()

### Core Components

| Component | Description | Example Implementation |
|-----------|-------------|------------------------|
| Base LLM | Foundation model that powers the agent | Qwen-2.5-7B, Llama-3.1-8B, DeepSeek-R1-Distill-Qwen-7B |
| Decision Module | Determines when to use tools vs. internal reasoning | Learned through RL in R1-Searcher, AutoCoA |
| Tool Interface | Connects the agent to external tools | Search engine APIs in Search-R1, DeepResearcher |
| Observation Parser | Processes and contextualizes tool outputs | Retrieved token masking in Search-R1 |
| Reward Function | Evaluates agent performance | Format reward, exact match in R1-Searcher |
| Policy Optimizer | Updates agent policy based on rewards | GRPO, PPO, REINFORCE++ |

Sources: [README.md:786-841]()

## 3. Major Projects and Approaches

### 3.1 Search Integration Systems

Search integration systems focus on teaching LLMs when and how to utilize search engines during the reasoning process.

#### Comparison of Search Integration Approaches

```mermaid
graph TD
    subgraph "Traditional RAG"
        U1["User Query"] --> SE1["Search Engine"]
        SE1 --> RA1["Retrieval Augmentation"]
        RA1 --> LLM1["LLM Processing"]
        LLM1 --> A1["Answer"]
    end
    
    subgraph "Search-R1"
        U2["User Query"] --> LLM2["LLM Processing"]
        LLM2 -- "Interleaved\nsearch decisions" --> SE2["Search Engine"]
        SE2 --> SR2["Search Results"]
        SR2 --> LLM2
        LLM2 --> A2["Answer"]
    end
    
    subgraph "R1-Searcher"
        U3["User Query"] --> LLM3["LLM Processing"]
        LLM3 --> TMD["Think or Search Decision"]
        TMD -- "Think" --> COT["Chain of Thought"]
        TMD -- "Search" --> SE3["Search Execution"]
        COT --> TMD
        SE3 --> LLM3
        LLM3 --> A3["Answer"]
    end
```

Sources: [README.md:786-826](), [README.md:813-826]()

#### Key Projects

1. **Search-R1**: Developed by UIUC & UMass Amherst, this project trains language models to interleave reasoning and search operations. The model learns when to search for information and how to integrate search results into its reasoning process.
   - Uses GRPO and PPO with masked retrieval tokens
   - Achieves 41% improvement over RAG baselines
   - Trained on Wikipedia corpus

2. **R1-Searcher**: Created by RUC, this system enables flexible-depth search during reasoning, allowing models to dynamically decide when to think vs. when to search.
   - Uses REINFORCE++ without KL penalty
   - Two-stage training approach (format then task optimization)
   - Demonstrates strong generalization to out-of-domain datasets

Sources: [README.md:813-826](), [README.md:786-798]()

### 3.2 Tool Use Systems

Tool use systems extend beyond search to incorporate various tools and capabilities into the agent's action space.

#### DeepResearcher

```mermaid
flowchart TD
    subgraph "DeepResearcher Architecture"
        UQ["User Query"] --> LLM["LLM Agent\n(Qwen2.5-7B-Instruct)"]
        LLM -- "Search Decision" --> WWSE["Web-Wide Search Engine"]
        LLM -- "Planning Decision" --> RP["Research Plan"]
        WWSE --> SRP["Search Results Page"]
        SRP --> DMSP["Deep Multi-Source Processing"]
        DMSP --> LLM
        RP --> LLM
        LLM --> AV["Answer Verification"]
        AV --> FA["Final Answer"]
    end
    
    subgraph "RL Training Process"
        FA --> RWD["Reward Function\n(F1 + Format)"]
        RWD --> GRPO["GRPO Training\nwith Masked Observations"]
        GRPO --> LLM
    end
```

Sources: [README.md:828-841]()

#### Key Projects

1. **DeepResearcher**: Developed by GAIR-NLP, this system trains LLMs via RL to perform deep research in real-world web environments, autonomously planning, cross-validating sources, and maintaining accuracy.
   - Uses GRPO with observation masking
   - Handles real-world challenges like API limitations and anti-crawling measures
   - Trained on 80,000 QA examples

2. **Verifiers**: Independent project providing tools for RL with LLMs in verifiable environments, enabling training of agents with reliable feedback signals.

Sources: [README.md:828-841](), [README.md:148-149]()

### 3.3 Reasoning-Action Interleaving Systems

These systems focus on seamlessly integrating reasoning processes with action taking.

#### AutoCoA System Architecture

```mermaid
graph TD
    subgraph "AutoCoA Training Pipeline"
        QD["Question Dataset"] --> SD["Synthetic Data Generation"]
        SD --> MSFT["Multi-Stage SFT Training"]
        MSFT --> RLFT["RL Fine-Tuning\n(GRPO)"]
        RLFT --> FM["Final Model"]
    end
    
    subgraph "AutoCoA Inference Process"
        Q["Question"] --> FM
        FM --> IAL["Interleaved Action-Logic"]
        IAL -- "Thought" --> ThC["Thought Chain"]
        IAL -- "Action" --> AC["Action Chain"]
        ThC --> IAL
        AC --> IAL
        IAL --> A["Answer"]
    end
```

Sources: [README.md:799-812]()

#### Key Projects

1. **AutoCoA**: Focuses on internalizing the Chain-of-Action decision-making into reasoning models, enabling seamless alternation between thought and action.
   - Two-phase training: SFT followed by GRPO
   - Uses synthetic data based on HotpotQA
   - Demonstrates improved performance on multi-turn long-horizon tasks

2. **RAGEN**: Introduces the Reasoning-Interaction Chain Optimization (RICO) algorithm to jointly optimize reasoning and action strategies by reinforcing entire trajectories.

Sources: [README.md:799-812](), [README.md:148-149]()

### 3.4 Multi-Step Optimization Systems

These systems focus on optimizing each step of a multi-step reasoning and action process.

#### SWiRL (Step-Wise Reinforcement Learning)

```mermaid
flowchart LR
    subgraph "SWiRL Training Process"
        SynGen["Synthetic\nTrajectory\nGeneration"] --> StepRew["Step-Level\nReward\nComputation"]
        StepRew --> ProcFilt["Process\nFiltering"]
        ProcFilt --> StepRL["Step-Wise\nRL Optimization"]
    end
    
    subgraph "Comparison"
        OutFilt["Outcome\nFiltering"]
        ProcFilt -- "Superior to" --> OutFilt
    end
```

Sources: [README.md:842-855]()

#### Key Projects

1. **SWiRL**: Introduces step-wise reinforcement learning, optimizing each step in a reasoning or action process rather than just the final outcome.
   - Uses model-based rewards (Gemini 1.5 Pro as judge)
   - Shows strong cross-task generalization
   - Demonstrates that process filtering is superior to outcome filtering

2. **ReSearch**: Utilizes RL with GRPO to train LLMs from scratch to reason via search operations without relying on pre-existing reasoning frameworks.

Sources: [README.md:842-855](), [README.md:150-151]()

## 4. Training Methodologies

### 4.1 RL Algorithms for Agentic Applications

Agentic RL systems employ various reinforcement learning algorithms tailored to the challenges of training interactive agents.

```mermaid
graph TD
    RLA["RL Algorithms for\nAgentic Applications"]
    RLA --> PG["Policy Gradient Methods"]
    RLA --> SO["Step Optimization"]
    
    PG --> PPO["PPO\n(Search-R1)"]
    PG --> GRPO["GRPO\n(DeepResearcher, AutoCoA)"]
    PG --> REI["REINFORCE++\n(R1-Searcher)"]
    
    SO --> SWL["SWiRL\n(Step-Wise RL)"]
    SO --> RICO["RICO\n(RAGEN)"]
```

Sources: [README.md:786-855]()

### 4.2 Reward Functions

Agentic applications typically use combinations of the following reward components:

| Reward Type | Description | Used In |
|-------------|-------------|---------|
| Exact Match | Binary reward for correct answers | Search-R1, AutoCoA |
| Format Reward | Rewards proper formatting of actions | R1-Searcher, DeepResearcher |
| F1 Score | Partial credit for partially correct answers | DeepResearcher |
| Process-Based | Rewards intermediate steps (not just outcomes) | SWiRL |
| IoU/Overlap | For spatial/temporal tasks | Similar to visual systems |

Sources: [README.md:786-855]()

### 4.3 Rollout Configurations

Various projects employ different rollout strategies:

| Project | Rollout Configuration | Temperature | Notes |
|---------|----------------------|-------------|-------|
| Search-R1 | 64 prompts * 5 responses | 1.0 | Retrieved token masking |
| R1-Searcher | 64 prompts * 16 responses | 1.0 | Two-stage training |
| DeepResearcher | 256 prompts * 16 responses | N/A | Max 10 tool calls per rollout |
| AutoCoA | 1 prompt * 5 responses | 0.6 | Multi-stage SFT first |

Sources: [README.md:786-841]()

## 5. Evaluation and Benchmarks

Agentic RL applications are typically evaluated on question-answering tasks that require multi-step reasoning and/or information retrieval.

### Common Benchmarks

| Benchmark Type | Examples | Characteristics |
|----------------|----------|-----------------|
| Single-hop QA | Natural Questions, TriviaQA | Requires single fact lookup |
| Multi-hop QA | HotpotQA, 2WikiMultiHopQA | Requires connecting multiple pieces of information |
| Complex Multi-hop | MuSiQue, Bamboogle | Requires 3+ hops or complex reasoning |
| Out-of-domain | PopQA, BeerQA | Tests generalization to unseen domains |
| Math Reasoning | GSM8K, CofCA | Tests mathematical reasoning with actions |

Sources: [README.md:786-855]()

## 6. Challenges and Future Directions

### Current Challenges

1. **Search API Limitations**: Real-world search APIs have rate limits, costs, and anti-crawling mechanisms.
2. **Web Noise**: Parsing and filtering irrelevant information from search results.
3. **Credit Assignment**: Assigning appropriate credit to actions in multi-step processes.
4. **Efficiency**: Training efficiency when each action requires external API calls.
5. **Hallucination Control**: Preventing fabrication while enabling reasoning.

### Promising Future Directions

1. **Broader Tool Integration**: Expanding beyond search to incorporate diverse tools (calculators, APIs, databases).
2. **Cross-domain Generalization**: Training agents that transfer skills across domains.
3. **Hierarchical Decision Making**: Developing agents that reason at multiple levels of abstraction.
4. **Multi-agent Collaboration**: Enabling multiple RL-trained agents to work together.
5. **Integration with Multimodal Inputs**: Combining agentic capabilities with visual understanding.

Sources: [README.md:828-841](), [README.md:842-855]()

---

# Page: Technical Components

# Technical Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of the key technical elements that constitute reinforcement learning (RL) systems for reasoning enhancement in language and multimodal models. The document covers core building blocks, their interactions, and implementation patterns observed across various projects in the Triple R repository.

For information about specific implementations in different domains, see:
- [RL for Large Language Models](#2.1)
- [RL for Multimodal Models](#2.2)
- [RL for Agentic Applications](#2.3)

For details on how these components have evolved across different model families, see [Evolution of R1-Style Models](#4).

## Core Components of RL Reasoning Systems

A typical RL reasoning system consists of several interconnected technical components that work together to enhance a model's reasoning capabilities:

```mermaid
graph TD
    BM["Backbone Model"]
    RL["RL Algorithm"]
    TD["Training Dataset"]
    RC["Rollout Configuration"]
    RF["Reward Function"]
    PO["Policy Optimization"]
    
    BM --> TRP["Training Process"]
    RL --> TRP
    TD --> TRP
    RC --> TRP
    RF --> TRP
    PO --> TRP
    
    TRP --> ERM["Enhanced Reasoning Model"]
    
    subgraph "Training Process Details"
        RG["Response Generation"]
        RE["Reward Evaluation"]
        PA["Policy Adjustment"]
        
        RG --> RE
        RE --> PA
        PA --> RG
    end
```

**Title: Core Components in RL Reasoning Systems**

Sources: [README.md:77-81]()

Let's examine each of these components in detail.

### Backbone Models

Backbone models serve as the foundation upon which reasoning capabilities are built through RL. The choice of backbone model significantly impacts the final performance and capabilities.

| Model Family | Examples | Parameter Sizes | Common Applications |
|--------------|----------|-----------------|---------------------|
| Qwen | Qwen-2.5-7B, Qwen-2.5-32B | 1.5B-32B | Math reasoning, general reasoning |
| DeepSeek | DeepSeek-V3-Base | Various | Initial R1 models |
| Llama | Llama-3.1-8B, Llama-3.3-70B | 3B-70B | Code reasoning, general tasks |
| Qwen-VL | Qwen2-VL-2B, Qwen2.5-VL-7B | 2B-7B | Multimodal reasoning |
| InternVL | InternVL2.5-Pretrained-38B | 38B | Multimodal tasks |

Sources: [README.md:177-191](), [README.md:560-564]()

### Training Datasets

Training datasets provide the problem instances that the model learns to reason about. These typically include:

- **Mathematical reasoning**: MATH, AIME, GPQA, AMC
- **Code reasoning**: Codeforces, SWE-bench, LiveCodeBench
- **Multimodal reasoning**: CLEVR, GeoQA, COCO, RefCOCO
- **Agentic reasoning**: HotpotQA, Wikipedia, search corpora

The size and composition of training datasets vary widely across projects, from just a few thousand examples in highly curated datasets to hundreds of thousands of examples in broader collections.

Sources: [README.md:167-168](), [README.md:236-238](), [README.md:563-564](), [README.md:818-820]()

### Rollout Configurations

Rollout configurations determine how models generate responses during training:

- **Batch size**: Typically 8-512 prompts per batch
- **Samples per prompt**: Usually 4-64 responses generated for each prompt
- **Temperature**: Commonly between 0.6-1.2, controlling response diversity
- **Filtering strategies**: Online filtering, difficulty-based selection, dynamic sampling

Sources: [README.md:168-169](), [README.md:240-241](), [README.md:304-306](), [README.md:564-565]()

## RL Algorithms for Reasoning

RL algorithms form the core of the training process, determining how models learn from experience and feedback. These algorithms can be categorized into policy gradient methods, value-based methods, and hybrid approaches.

```mermaid
graph TD
    RL["RL Algorithms"]
    RL --> PG["Policy Gradient Methods"]
    RL --> VB["Value-Based Methods"]
    RL --> HM["Hybrid Methods"]
    
    PG --> PPO["PPO"]
    PG --> GRPO["GRPO"]
    PG --> REINFORCE["REINFORCE++"]
    PG --> TOPR["TOPR"]
    PG --> LCPO["LCPO"]
    
    VB --> RLOO["RLOO"]
    
    HM --> VCPPO["VC-PPO"]
    HM --> VAPO["VAPO"]
    HM --> DAPO["DAPO"]
    HM --> DrGRPO["Dr. GRPO"]
    
    PPO --> PMLS["Online Policy Mirror Decent"]
    GRPO --> NormTerm["Normalization Terms"]
    REINFORCE --> OffPolicy["Off-Policy Learning"]
    
    VCPPO --> VAI["Value Pretraining"]
    VCPPO --> DGAE["Decoupled GAE"]
    
    DAPO --> CHI["Clip-Higher"]
    DAPO --> TLPG["Token-Level Policy Gradient"]
    DAPO --> ORS["Overlong Reward Shaping"]
    DAPO --> DS["Dynamic Sampling"]
    
    DrGRPO --> UNBIAS["Removes Normalization Bias"]
```

**Title: Taxonomy of RL Algorithms for Reasoning Enhancement**

Sources: [README.md:97-107](), [README.md:401-404](), [README.md:442-447](), [README.md:472-474](), [README.md:500-507]()

### Policy Gradient Methods

1. **PPO (Proximal Policy Optimization)**:
   - A widely used algorithm that ensures stable policy updates
   - Often modified with KL regularization to maintain proximity to the original policy
   - Used in projects like PRIME-RL, SimpleRL, and Open-Reasoner-Zero

2. **GRPO (Generalized Reward-weighted Policy Optimization)**:
   - Introduced with DeepSeek-R1
   - Normalizes advantages across samples
   - May introduce length bias (as noted in Oat-Zero research)
   - Commonly used in multimodal reasoning projects

3. **REINFORCE++**:
   - An extension of the classic REINFORCE algorithm
   - Used in projects like OREAL and R1-Searcher

4. **TOPR (Tapered Off-Policy REINFORCE)**:
   - Uses asymmetric, tapered importance sampling
   - Enables stable and efficient off-policy learning
   - Allows reusing past data effectively

5. **LCPO (Length Controlled Policy Optimization)**:
   - Enables precise control over reasoning output length
   - Balances correctness and adherence to length constraints

Sources: [README.md:235-242](), [README.md:426-432](), [README.md:392-396]()

### Value-Based Methods

1. **RLOO (Reinforcement Learning with Outcome Optimization)**:
   - Focuses on optimizing for final outcomes rather than intermediate steps
   - Used in projects like PRIME-RL

Sources: [README.md:167]()

### Hybrid Methods

1. **VC-PPO (Value-Calibrated PPO)**:
   - Addresses PPO failures in long CoT tasks
   - Uses value pretraining to correct initialization bias
   - Implements decoupled GAE for actor and critic

2. **VAPO (Value-based Augmented PPO)**:
   - Integrates clip-higher, token-level loss, value-pretraining
   - Combines decoupled-GAE, self-imitation learning and group-sampling
   - First value-based RL framework to outperform value-free methods on long CoT tasks

3. **DAPO (Dynamic Advantage PPO)**:
   - Introduces clip-higher to promote diversity and prevent entropy collapse
   - Uses dynamic sampling to enhance training efficiency and stability
   - Employs token-level policy gradient loss for long-chain reasoning
   - Implements overlong reward shaping to reduce reward noise

4. **Dr. GRPO (Debiased Reward-weighted Policy Optimization)**:
   - Fixes GRPO's bias in optimization
   - Removes normalization terms from GRPO that artificially increase response length

Sources: [README.md:370-378](), [README.md:500-507](), [README.md:442-447](), [README.md:472-477]()

## Reward Functions in RL Reasoning

Reward functions provide the critical feedback signals that guide model learning. These can be categorized into rule-based, process-based, and outcome-based rewards.

```mermaid
graph LR
    RF["Reward Functions"]
    RF --> RB["Rule-based"]
    RF --> PB["Process-based"]
    RF --> OB["Outcome-based"]
    
    RB --> FMT["Format Reward"]
    RB --> LOG["Logic Verification"]
    RB --> SYN["Syntax Checking"]
    
    PB --> LEN["Length Penalty"]
    PB --> STP["Step-wise Rewards"]
    PB --> TOK["Token-level Rewards"]
    PB --> PRM["Process Reward Models"]
    
    OB --> ACC["Accuracy Reward"]
    OB --> EM["Exact Match"]
    OB --> F1["F1 Score"]
    
    subgraph "Multimodal Specific"
        IOU["IoU for Visual Tasks"]
        PHY["Physics Reward"]
        RND["Rendering-based"]
    end
    
    PB --> PHY
    PB --> RND
    OB --> IOU
```

**Title: Taxonomy of Reward Functions for RL Reasoning**

Sources: [README.md:124-139](), [README.md:709-712](), [README.md:615-616]()

### Rule-based Rewards

Rule-based rewards evaluate adherence to predefined rules and formats:

1. **Format Rewards**:
   - Verify if the model output follows a specified format
   - Commonly used in projects requiring structured outputs
   - Particularly important in multimodal and agent applications

2. **Logic Verification**:
   - Checks logical consistency and validity of reasoning steps
   - Used in projects like Logic-RL

3. **Syntax Checking**:
   - Verifies code syntax or mathematical notation correctness
   - Crucial for code reasoning tasks

Sources: [README.md:648-649](), [README.md:287-289](), [README.md:794-795]()

### Process-based Rewards

Process-based rewards evaluate the reasoning process itself:

1. **Length Penalty**:
   - Discourages excessively long or short outputs
   - Often combined with other rewards to achieve desired output length
   - Used in projects like LCPO-L1 and Kimi k1.5

2. **Step-wise Rewards**:
   - Evaluates individual reasoning steps rather than just the final answer
   - Used in projects like SWiRL

3. **Token-level Rewards**:
   - Provides fine-grained feedback at the token level
   - Used in PRIME-RL with implicit process rewards

4. **Process Reward Models (PRM)**:
   - Learned models that evaluate the quality of reasoning processes
   - Can be more flexible than hard-coded rule-based rewards

Sources: [README.md:172-173](), [README.md:252-254](), [README.md:392-393](), [README.md:852-853]()

### Outcome-based Rewards

Outcome-based rewards assess the final results:

1. **Accuracy Reward**:
   - Binary or scaled reward based on final answer correctness
   - Most common reward type, used in almost all projects

2. **Exact Match**:
   - Strictly requires the final answer to match the expected result
   - Used in factual QA and tasks with clear right/wrong answers

3. **F1 Score**:
   - Measures overlap between predicted and actual answers
   - Useful for partial credit in tasks like QA

Sources: [README.md:170-171](), [README.md:204](), [README.md:794-795](), [README.md:837-838]()

### Multimodal-Specific Rewards

Specialized rewards for visual and multimodal tasks:

1. **IoU (Intersection over Union)**:
   - Measures spatial overlap for visual detection or segmentation tasks
   - Used in projects like VLM-R1 and Visual-RFT

2. **Physics Reward**:
   - Evaluates physical plausibility in spatial reasoning tasks
   - Used in MetaSpatial

3. **Rendering-based Rewards**:
   - Compares rendered outputs for visual reasoning tasks
   - Used in MetaSpatial for 3D reasoning

Sources: [README.md:601](), [README.md:677-678](), [README.md:709-712]()

## Policy Optimization Techniques

Policy optimization techniques determine how model parameters are updated based on rewards. These techniques are critical for ensuring stable and effective learning.

```mermaid
graph TD
    PO["Policy Optimization"]
    PO --> KL["KL Regularization"]
    PO --> LP["Length Penalty"]
    PO --> TLL["Token-level Loss"]
    PO --> AM["Advantage Modifications"]
    
    KL --> FKL["Fixed Coefficient"]
    KL --> AKL["Adaptive Coefficient"]
    KL --> UKL["Unbiased KL"]
    
    LP --> CLP["Cosine Length Penalty"]
    LP --> LLP["Linear Length Penalty"]
    LP --> OLF["Overlong Filtering"]
    
    TLL --> MTL["Masked Token Loss"]
    TLL --> DTL["Dense Token Loss"]
    
    AM --> CH["Clip-Higher"]
    AM --> DGAE["Decoupled GAE"]
    AM --> LAGAE["Length-adaptive GAE"]
    AM --> AEC["Adaptive Entropy Control"]
```

**Title: Policy Optimization Techniques in RL Reasoning**

Sources: [README.md:170-172](), [README.md:204-206](), [README.md:444-445](), [README.md:534]()

### KL Regularization

KL regularization prevents the policy from deviating too far from the initial policy:

1. **Fixed Coefficient KL Regularization**:
   - Adds a constant-weighted KL divergence term to the loss function
   - Common coefficients range from 0.001 to 0.04
   - Used in many projects including SimpleRL (0.01) and VLM-R1 (0.04)

2. **Adaptive Coefficient KL Regularization**:
   - Dynamically adjusts the KL weight based on divergence magnitude
   - Provides more flexible control over policy updates

3. **Unbiased KL Regularization**:
   - Used in algorithms like REINFORCE++ with low coefficients (0.001)
   - Aims to reduce bias while maintaining stability

Sources: [README.md:240](), [README.md:601](), [README.md:293](), [README.md:777]()

### Length Penalty

Length penalties help control the verbosity of model outputs:

1. **Cosine Length Penalty**:
   - Applies a smooth, periodic penalty based on output length
   - Can be tuned to incentivize various length scaling behaviors
   - Used in projects like Demystify-long-CoT and Open RS

2. **Linear Length Penalty**:
   - Applies a linear penalty based on output length
   - Simpler but less flexible than cosine penalties

3. **Overlong Filtering**:
   - Filters out excessively long outputs during training
   - Used in DAPO to reduce noise and stabilize training

Sources: [README.md:252-254](), [README.md:392-393](), [README.md:458-459](), [README.md:444-445]()

### Token-level Loss

Token-level loss calculations provide fine-grained optimization:

1. **Masked Token Loss**:
   - Applies loss only to relevant tokens, masking others
   - Used in projects like Search-R1 for retrieval tasks

2. **Dense Token Loss**:
   - Applies fine-grained loss calculations at the token level
   - Used in PRIME-RL and VAPO

Sources: [README.md:824](), [README.md:172-173](), [README.md:505-506]()

### Advantage Modifications

Modifications to advantage calculation improve training stability:

1. **Clip-Higher**:
   - Used in DAPO and VAPO
   - Promotes diversity and prevents entropy collapse
   - Only clips the upper bound of advantages

2. **Decoupled GAE**:
   - Separates GAE calculations for actor and critic
   - Addresses reward signal decay in long sequences
   - Used in VC-PPO and VAPO

3. **Length-adaptive GAE**:
   - Adjusts GAE parameters based on sequence length
   - Helps maintain consistent learning across varying output lengths
   - Used in Seed-Thinking-v1.5

4. **Adaptive Entropy Control**:
   - Dynamically adjusts entropy regularization
   - Prevents entropy collapse while allowing exploration
   - Used in Skywork-OR1

Sources: [README.md:443-444](), [README.md:375-376](), [README.md:505-506](), [README.md:521](), [README.md:534]()

## RL Training Workflow

The typical RL training workflow in reasoning projects follows a consistent pattern with variations in specific implementations. Understanding this workflow is essential for implementing effective RL reasoning systems.

```mermaid
flowchart TD
    BM["Backbone Model Selection"]
    DS["Dataset Preparation"]
    RC["Rollout Configuration"]
    
    BM --> RL["RL Training Loop"]
    DS --> RL
    RC --> RL
    
    subgraph "RL Training Loop"
        direction TB
        RG["Response Generation\n(multiple samples per prompt)"]
        RE["Reward Evaluation\n(rule/process/outcome rewards)"]
        PO["Policy Optimization\n(with KL regularization, etc.)"]
        
        RG --> RE
        RE --> PO
        PO --> RG
    end
    
    RL --> EM["Enhanced Model Evaluation"]
    EM --> BN["Benchmark Performance\n(MATH, AIME, MMLU, etc.)"]
```

**Title: Standard RL Training Workflow for Reasoning Enhancement**

Sources: [README.md:77-107](), [README.md:156-747]()

### Training Patterns and Strategies

Common patterns observed across successful RL reasoning projects include:

1. **Multi-stage Training**:
   - Initial SFT (Supervised Fine-Tuning) followed by RL
   - Progressive increases in context length or task difficulty
   - Examples: DeepScaler (iterative context lengthening), Skywork-OR1 (multi-stage GRPO)

2. **Online Filtering**:
   - Dynamically selecting prompts based on model performance
   - Focusing on appropriately challenging examples
   - Examples: PRIME-RL (accuracy filtering), Skywork-OR1 (online filtering and rejection sampling)

3. **Curriculum Learning**:
   - Gradually increasing task difficulty during training
   - Structured progression from simple to complex reasoning
   - Examples: Curr-ReFT, FastCuRL, AdaRFT

4. **Dynamic Sampling**:
   - Adapting sampling strategies during training
   - Often used to balance exploration and exploitation
   - Examples: DAPO, Seed-Thinking-v1.5

Sources: [README.md:272-277](), [README.md:530-532](), [README.md:677-678](), [README.md:112-113](), [README.md:444](), [README.md:521]()

## Implementation Considerations

When implementing RL for reasoning enhancement, several practical considerations affect success:

1. **Computational Resources**:
   - Training resource requirements range from modest (TinyZero: <$30) to substantial (large models with many rollouts)
   - Efficient implementations can achieve strong results with limited compute (e.g., SimpleRL's 7B model with 8K examples)

2. **Stability Challenges**:
   - Length bias in algorithms like GRPO (addressed by Dr. GRPO)
   - Reward sparsity in long reasoning chains (addressed by token-level rewards)
   - Entropy collapse (addressed by clip-higher and adaptive entropy control)

3. **Effective Scaling Strategies**:
   - Iterative lengthening (DeepScaler)
   - Data quality over quantity (LIMR)
   - Targeted curriculum learning (AdaRFT, Curr-ReFT)

4. **Multimodal Considerations**:
   - Vision-specific rewards (IoU, Physics, Rendering-based)
   - Domain adaptation between text and visual reasoning
   - Balancing multimodal inputs in training

Sources: [README.md:90-91](), [README.md:239-241](), [README.md:276-277](), [README.md:472-477](), [README.md:325-327](), [README.md:534](), [README.md:458-459](), [README.md:677-678]()

## Summary

The technical components of RL reasoning systems work together to enhance the reasoning capabilities of language and multimodal models. Key insights from across the repository include:

1. Various RL algorithms (PPO, GRPO, REINFORCE++, etc.) offer different trade-offs between stability, efficiency, and performance.

2. Reward functions span rule-based, process-based, and outcome-based approaches, with specialized rewards for different domains.

3. Policy optimization techniques like KL regularization, length penalties, and advantage modifications are crucial for training stability.

4. Training strategies such as multi-stage training, online filtering, and curriculum learning significantly impact final performance.

5. Implementation considerations around computational resources, stability challenges, and effective scaling strategies determine practical success.

The field continues to evolve rapidly, with new algorithms, reward functions, and optimization techniques being developed to address specific challenges and improve performance on increasingly complex reasoning tasks.

Sources: [README.md:77-888]()

---

# Page: RL Algorithms for Reasoning

# RL Algorithms for Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the reinforcement learning (RL) algorithms used to enhance reasoning capabilities in language models. It covers the key algorithms employed across various projects in the repository, their technical components, comparative advantages, and implementation considerations.

## Purpose and Scope

This page focuses specifically on the RL algorithms themselves - their design, operation, and technical characteristics. For information about reward functions used with these algorithms, see [Reward Functions in RL Reasoning](#3.2). For details on how these algorithms fit into complete reasoning projects, see [Components of RL Reasoning Projects](#3.3).

## Taxonomy of RL Algorithms for Reasoning

RL algorithms for reasoning can be classified into three primary categories based on their underlying approach:

**Taxonomy of RL Algorithms for Reasoning**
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

Sources: [README.md:400-507]()

## Policy Gradient Methods

Policy gradient methods directly optimize the policy by adjusting model parameters in the direction of greater expected reward. These form the backbone of most RL approaches for reasoning enhancement.

### GRPO (Generalized Reward Policy Optimization)

GRPO emerged as the core algorithm in several influential projects, most notably DeepSeek-R1. It has become a standard approach for reasoning enhancement through RL.

#### Core Components and Implementation
- Token-level policy optimization
- KL regularization to prevent divergence from initial policy
- Length penalties to control response generation
- Typically includes normalization terms for stability

GRPO implementation typically looks like:

```mermaid
flowchart TD
    subgraph "GRPO Implementation"
        RawRewards["Raw Rewards"] --> NormalizedRewards["Normalized Rewards"]
        NormalizedRewards --> Advantages["Advantage Calculation"]
        Advantages --> TokenLevelLoss["Token-Level Policy Loss"]
        TokenLevelLoss --> TotalLoss["Total GRPO Loss"]
        KLDivergence["KL Divergence from Reference"] --> TotalLoss
        LengthPenalty["Length Penalty Term"] --> TotalLoss
    end
```

#### Key Variants

**Dr. GRPO (Debiased GRPO)**: Introduced in the Oat-Zero project to address length bias in standard GRPO:
- Removes normalization terms that artificially increase response length
- Fixes optimization bias affecting particularly incorrect outputs
- Provides more stable training, especially for smaller models

**diffu-GRPO**: Specialized version for diffusion language models in the d1 project:
- Adapts the policy gradient approach for masked diffusion LLMs
- Enables reasoning enhancement in diffusion-based architectures

Sources: [README.md:180-190](), [README.md:469-477](), [README.md:539-552]()

### PPO (Proximal Policy Optimization)

PPO is widely adopted due to its stability and relatively straightforward implementation. Several projects have adapted it specifically for reasoning tasks.

#### Core Components
- Clipped objective to prevent excessive policy updates
- Advantage estimation with GAE (Generalized Advantage Estimation)
- Actor-critic architecture with separate policy and value networks
- KL regularization to maintain proximity to initial policy

Implementation typically involves:

```mermaid
flowchart TD
    subgraph "PPO Implementation"
        PolicyNetwork["Actor (Policy) Network"] 
        ValueNetwork["Critic (Value) Network"]
        
        Trajectories["Rollout Trajectories"] --> Rewards["Reward Calculation"]
        Rewards --> GAE["GAE Calculation"]
        ValueNetwork --> GAE
        GAE --> PolicyLoss["Policy Loss (Clipped)"]
        PolicyNetwork --> PolicyLoss
        Trajectories --> ValueLoss["Value Function Loss"]
        ValueNetwork --> ValueLoss
        
        PolicyLoss --> TotalLoss["Total PPO Loss"]
        KLPenalty["KL Penalty"] --> TotalLoss
    end
```

Sources: [README.md:87-89](), [README.md:233-241]()

### REINFORCE++

An enhanced version of the classic REINFORCE algorithm that adds stability improvements for LLM fine-tuning:

- Direct policy gradient calculation
- Normalization of rewards
- Unbiased KL regularization (typically with small coefficients like 0.001)
- Can be implemented with fewer components than PPO

Used effectively in projects like Logic-RL to develop reasoning skills with simple rule-based rewards.

Sources: [README.md:285-294]()

### TOPR (Tapered Off-Policy REINFORCE)

TOPR introduces a novel approach to off-policy learning for language models:

- Uses asymmetric, tapered importance sampling
- Enables stable and efficient off-policy learning
- Doesn't require explicit KL regularization
- Efficiently reuses past data including negative examples

A key innovation is avoiding "wasted inference" by leveraging both positive and negative examples without discarding data.

Sources: [README.md:417-431]()

### LCPO (Length Controlled Policy Optimization)

LCPO specifically addresses the uncontrolled reasoning length problem:

- Adds length-related terms to the loss function
- Enables precise control over reasoning length via prompt instructions
- Balances accuracy with computation cost
- Unexpectedly enhances even short-chain reasoning capabilities

Sources: [README.md:382-396]()

## Value-Based Methods

### RLOO (Reward Learning from Outcome Observations)

RLOO focuses on learning directly from outcome observations:
- Leverages final outcome signals to derive intermediate rewards
- Particularly useful in situations with sparse feedback
- Can improve sample efficiency compared to pure policy gradient methods

RLOO is often combined with policy gradient methods like in PRIME-RL.

Sources: [README.md:87]()

## Hybrid Methods

Hybrid methods combine policy optimization with value function improvements.

### VC-PPO (Value-Calibrated PPO)

VC-PPO addresses the specific challenges of PPO in long chain-of-thought reasoning:

- Diagnoses PPO's collapse in long CoT as stemming from value function inaccuracies
- Employs value pretraining to correct initialization bias
- Uses decoupled GAE for actor and critic to mitigate reward signal decay
- Provides significant improvements for long reasoning chains

```mermaid
flowchart TD
    subgraph "VC-PPO Key Components"
        VP["Value Pretraining"]
        DGAE["Decoupled GAE"]
        CO["Clipped Objective"]
        
        VP --> VPPM["Value Prediction Problem Mitigation"]
        DGAE --> RSM["Reward Signal Decay Mitigation"]
        
        VPPM --> IS["Improved Stability"]
        RSM --> IS
        IS --> LCR["Long Chain Reasoning"]
    end
```

Sources: [README.md:371-378]()

### VAPO (Value-based Augmented PPO)

VAPO integrates multiple techniques to address common challenges in RL for reasoning:

- Clip-higher techniques to prevent policy collapse
- Token-level loss for fine-grained optimization
- Value-pretraining for better initialization
- Decoupled-GAE for improved advantage estimation
- Self-imitation learning and group-sampling for efficiency

This is described as the first value-based RL training framework to significantly outperform value-free methods on long COT tasks.

Sources: [README.md:494-507]()

### DAPO (Dynamic-sample Augmented Policy Optimization)

DAPO introduces several techniques to enhance stability and efficiency in long chain-of-thought RL training:

1. **Clip-Higher**: Promotes diversity and prevents entropy collapse
2. **Dynamic Sampling**: Enhances training efficiency and stability
3. **Token-Level Policy Gradient Loss**: Refines long-chain reasoning
4. **Overlong Reward Shaping**: Reduces reward noise and stabilizes training

```mermaid
flowchart TD
    subgraph "DAPO Framework Components"
        CH["Clip-Higher"] --> ED["Enhanced Diversity"]
        DS["Dynamic Sampling"] --> TE["Training Efficiency"]
        TL["Token-Level Loss"] --> RF["Refined Fine-tuning"]
        OR["Overlong Reward Shaping"] --> RN["Reduced Noise"]
        
        ED --> PS["Policy Stability"]
        TE --> TC["Training Convergence"]
        RF --> LR["Long Reasoning"]
        RN --> TS["Training Stability"]
    end
```

Sources: [README.md:434-447]()

## Algorithm Implementation Components

The following diagram illustrates how the key components of RL algorithms for reasoning interact:

**RL Algorithm Implementation Components**
```mermaid
flowchart TB
    subgraph "Policy Component"
        PO["Policy Optimization"]
        KL["KL Regularization"]
        LP["Length Penalty"]
        TL["Token-Level Gradients"]
    end
    
    subgraph "Value Component"
        VC["Value Calculation"]
        VT["Value Pretraining"]
        GAE["GAE Computation"]
        DGAE["Decoupled GAE"]
    end
    
    subgraph "Sampling Component"
        DS["Dynamic Sampling"]
        BS["Batch Sampling"]
        CH["Clip-Higher"]
        SS["Sample Selection"]
    end
    
    subgraph "Reward Component"
        RB["Rule-Based"]
        RP["Process Rewards"]
        RN["Reward Normalization"]
        ORS["Overlong Reward Shaping"]
    end
    
    RB --> RN
    RP --> RN
    RN --> GAE
    RN --> PO
    
    GAE --> PO
    DGAE --> PO
    
    PO --> TL
    KL --> PO
    LP --> PO
    
    DS --> SS
    BS --> SS
    CH --> SS
    
    SS --> RB
    VC --> GAE
    VT --> VC
```

Sources: [README.md:165-177](), [README.md:371-507]()

## Algorithm Selection Guide

When selecting an RL algorithm for reasoning tasks, consider the following comparison:

| Algorithm | Key Strengths | Ideal Use Cases | Implementation Complexity |
|-----------|---------------|-----------------|---------------------------|
| GRPO | Simple, widely used, token-level optimization | General reasoning tasks, multimodal reasoning | Medium |
| PPO | Stable, well-understood, flexible | Tasks requiring balance of exploration/exploitation | Medium-High |
| REINFORCE++ | Simpler implementation, fewer hyperparameters | Tasks with clear binary rewards | Low-Medium |
| TOPR | Efficient data reuse, stable off-policy learning | Limited data scenarios | Medium |
| LCPO | Precise control over reasoning length | Applications with time/resource constraints | Medium |
| DAPO | Stable training for long reasoning chains | Complex, multi-step reasoning | High |
| VAPO | Comprehensive value function improvements | Advanced reasoning tasks | High |
| Dr. GRPO | Reduced length bias | When standard GRPO shows length inflation | Medium |
| RLOO | Learning from sparse outcome signals | Tasks with limited feedback during reasoning | Medium-High |

Sources: [README.md:87-507]()

## Algorithm Evolution and Relationships

The following diagram shows the evolution and relationships between different RL algorithms for reasoning:

**Evolution of RL Algorithms for Reasoning**
```mermaid
flowchart LR
    REINFORCE["REINFORCE (Classic)"] --> REINFORCE2["REINFORCE++"]
    REINFORCE2 --> TOPR["TOPR"]
    
    PPO["PPO"] --> VCPPO["VC-PPO"]
    PPO --> LCPO["LCPO"]
    PPO --> VAPO["VAPO"]
    PPO --> DAPO["DAPO"]
    
    GRPO["GRPO"] --> DrGRPO["Dr. GRPO"]
    GRPO --> DiffuGRPO["diffu-GRPO"]
    
    subgraph "Value Function Improvements"
        VCPPO
        VAPO
    end
    
    subgraph "Policy Refinements"
        DAPO
        TOPR
    end
    
    subgraph "Length Control"
        LCPO
        DrGRPO
    end
    
    subgraph "Stability Enhancements"
        DAPO
        VCPPO
    end
```

Sources: [README.md:400-507]()

## Technical Challenges and Solutions

### Long Chain-of-Thought (CoT) Reasoning

Long reasoning chains pose several challenges for RL algorithms:

1. **Reward Sparsity**: Signal must propagate through many tokens
   - **Solution**: Token-level rewards, process reward models (PRIME-RL)

2. **Value Function Accuracy**: Value estimates degrade with sequence length
   - **Solution**: Value pretraining (VC-PPO), decoupled GAE

3. **Length Bias**: Algorithms may artificially increase response length
   - **Solution**: Dr. GRPO removes normalization terms that cause bias
   - **Solution**: Length penalty rewards (LCPO)

4. **Training Stability**: Longer sequences create more variance
   - **Solution**: Dynamic sampling (DAPO), clip-higher techniques

Sources: [README.md:371-378](), [README.md:469-477](), [README.md:382-396](), [README.md:434-447]()

### Common Algorithm Modifications

Several common modifications appear across different algorithms to address reasoning-specific challenges:

1. **Token-Level Optimization**: Fine-grained control of policy updates at the token level
2. **Length Control Mechanisms**: Methods to prevent excessive verbosity or truncated reasoning
3. **Value Function Improvements**: Techniques to improve value estimation accuracy for long sequences
4. **Dynamic Sampling**: Methods to balance exploration and exploitation during training
5. **KL Regularization Management**: Careful tuning of KL penalties to maintain proximity to reference models while allowing sufficient exploration

Sources: [README.md:165-177](), [README.md:494-507]()

## Summary

RL algorithms for reasoning have rapidly evolved to address the specific challenges of training language models for complex reasoning tasks. From policy gradient methods like GRPO and PPO to specialized variants like VC-PPO, LCPO, and DAPO, these algorithms have enabled significant improvements in reasoning capabilities.

Key developments focus on:
- Token-level optimization for more precise learning
- Value function improvements for long reasoning chains
- Length control mechanisms for practical applications
- Stability enhancements for more reliable training

The field continues to evolve with new algorithms and modifications being regularly introduced to address specific challenges in reasoning enhancement.

---

# Page: Reward Functions in RL Reasoning

# Reward Functions in RL Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of reward functions used in reinforcement learning (RL) for enhancing reasoning capabilities in large language models (LLMs) and multimodal models. Reward functions are critical components that guide the learning process by providing feedback signals about the quality of model outputs. For information about the RL algorithms that utilize these reward functions, see [RL Algorithms for Reasoning](#3.1).

## Introduction to Reward Functions

Reward functions in RL reasoning determine what constitutes "good" reasoning and provide the feedback signals that guide model optimization. They translate human judgments about reasoning quality into numerical values that can be maximized during training. A well-designed reward function should incentivize desirable reasoning patterns while discouraging undesirable ones.

The effectiveness of reasoning models largely depends on the design of these reward functions, which need to balance various factors such as accuracy, solution process, length efficiency, and adherence to specified formats.

Sources: [README.md:78-80]()

## Taxonomy of Reward Functions

Reward functions in RL reasoning can be classified into three main categories:

```mermaid
graph TD
    RF["Reward Functions"] --> RB["Rule-based Rewards"]
    RF --> PB["Process-based Rewards"]
    RF --> OB["Outcome-based Rewards"]
    
    RB --> F["Format Rewards"]
    RB --> L["Logic Verification"]
    RB --> S["Syntax Checking"]
    
    PB --> LP["Length Penalty"]
    PB --> SR["Step-wise Rewards"]
    PB --> TR["Token-level Rewards"]
    PB --> PRM["Process Reward Models"]
    
    OB --> Acc["Accuracy Reward"]
    OB --> EM["Exact Match"]
    OB --> F1["F1 Score"]
    
    subgraph "Multimodal Specific"
        IoU["IoU for Visual Tasks"]
        Phy["Physics Reward"]
        Ren["Rendering-based"]
    end
    
    OB --> IoU
    PB --> Phy
    PB --> Ren
```

Sources: [README.md:89-118]()

### Rule-based Rewards

Rule-based rewards are deterministic functions that assess adherence to predefined criteria without necessarily evaluating the correctness of the final answer. These rewards focus on proper formatting, logical coherence, and following specified structures.

#### Common implementations:

1. **Format Rewards**: Ensure responses follow a specific structure (e.g., "The answer is: ...")
2. **Logic Verification**: Check for logical consistency in the reasoning steps
3. **Syntax Checking**: Validate correct syntax in code generation or mathematical derivations

Rule-based rewards are widely used in projects like:
- DeepSeek-R1: Uses rule-based rewards to enforce proper reasoning formats
- PRIME-RL: Combines rule-based rewards with implicit process rewards
- Logic-RL: Applies rule-based rewards for logical puzzle solving

Sources: [README.md:185-190](), [README.md:242-245](), [README.md:289-293]()

### Process-based Rewards

Process-based rewards evaluate the quality of the reasoning process itself, regardless of whether the final answer is correct. They encourage models to show their work and follow interpretable reasoning paths.

#### Common implementations:

1. **Length Penalty**: Discourages unnecessarily long or short responses
   - Cosine length reward: Applies a mathematically defined curve to reward optimal length
   - Linear length penalty: Applies a fixed penalty per token beyond a threshold

2. **Step-wise Rewards**: Reward intermediate reasoning steps independently
   - Decoupled-GAE: Separates value estimation between actor and critic for long chains

3. **Token-level Rewards**: Provide granular feedback at the token level rather than only for complete sequences
   - Implicit process rewards: Learn dense, token-level feedback from sparse outcome signals

4. **Process Reward Models (PRMs)**: Separate models trained to evaluate reasoning quality
   - Online PRM: Learns to provide token-level feedback during training

Sources: [README.md:166-173](), [README.md:254-258](), [README.md:306-310]()

### Outcome-based Rewards

Outcome-based rewards focus on the correctness of the final answer, regardless of the process used to arrive at it. These are the most straightforward rewards but may not provide sufficient guidance for complex reasoning tasks.

#### Common implementations:

1. **Accuracy Reward**: Binary reward based on correctness of the final answer
2. **Exact Match**: Strict string comparison with reference answer
3. **F1 Score**: Balance between precision and recall for partial matching
4. **IoU (Intersection over Union)**: Used in visual tasks to measure spatial accuracy

Sources: [README.md:191-193](), [README.md:823-825]()

## Reward Function Implementations by Task Type

Different tasks require specialized reward functions to effectively guide learning:

```mermaid
graph LR
    Task["Task Types"] --> Text["Text Reasoning"]
    Task --> Multi["Multimodal Reasoning"]
    Task --> Agent["Agentic Applications"]
    
    Text --> MathRwd["Math Reasoning Rewards"]
    Text --> CodeRwd["Code Reasoning Rewards"]
    Text --> LogicRwd["Logic Puzzle Rewards"]
    
    Multi --> VisionRwd["Vision Reasoning Rewards"]
    Multi --> SpatialRwd["Spatial Reasoning Rewards"]
    
    Agent --> SearchRwd["Search Action Rewards"]
    Agent --> ToolRwd["Tool Use Rewards"]
    
    MathRwd --> MathFormat["Format Verification"]
    MathRwd --> MathEval["Expression Evaluation"]
    MathRwd --> MathExactMatch["Answer Matching"]
    
    CodeRwd --> CodeExec["Execution Success"]
    CodeRwd --> TestPass["Test Case Passing"]
    CodeRwd --> Compilation["Compilation Success"]
    
    VisionRwd --> iouRwd["IoU Reward"]
    VisionRwd --> ObjectRwd["Object Detection Reward"]
    VisionRwd --> VQARwd["VQA Accuracy Reward"]
    
    SpatialRwd --> PhysicsRwd["Physics Constraints"]
    SpatialRwd --> RenderRwd["Rendering Evaluation"]
    
    SearchRwd --> RelevanceRwd["Search Relevance"]
    SearchRwd --> InfoRwd["Information Gain"]
    
    ToolRwd --> ToolSuccessRwd["Tool Success Rate"]
    ToolRwd --> EfficiencyRwd["Efficiency Reward"]
```

Sources: [README.md:565-571](), [README.md:645-649](), [README.md:709-712]()

### Text Reasoning Reward Functions

#### Mathematical Reasoning

Mathematical reasoning rewards typically focus on:
1. **Format verification**: Ensuring the solution follows proper mathematical notation and steps
2. **Expression evaluation**: Checking if intermediate calculations are correct
3. **Answer matching**: Comparing the final numerical answer with the reference

Projects like OREAL, DeepSeek-R1, and SimpleRL use rule-based verifiers that check both the solution process and the final answer.

Sources: [README.md:289-293](), [README.md:306-310]()

#### Code Reasoning

Code reasoning rewards evaluate:
1. **Execution success**: Whether the code runs without errors
2. **Test case passing**: If the code produces correct outputs for test inputs
3. **Compilation success**: If the code compiles correctly

SWE-RL uses a similarity function based on `difflib.SequenceMatcher` to measure how close the generated code is to reference solutions.

Sources: [README.md:359-361]()

#### Logic Puzzle Rewards

Logic puzzle rewards check:
1. **Logical consistency**: Whether statements maintain logical coherence
2. **Constraint satisfaction**: If all puzzle constraints are met
3. **Conclusion validity**: Whether the final deduction follows from premises

Logic-RL demonstrates that even simple 0/1 rewards can effectively train models on Knight and Knaves puzzles when combined with proper RL algorithms.

Sources: [README.md:289-293]()

### Multimodal Reasoning Reward Functions

#### Vision Reasoning Rewards

Vision-language reasoning rewards often incorporate:
1. **IoU (Intersection over Union)**: Measures spatial accuracy for object detection and grounding
2. **Format verification**: Ensures responses follow specified multimodal instructions
3. **String matching**: Compares answers to reference responses for visual questions

Visual-RFT and VLM-R1 use rule-based rewards that combine IoU measurement with format verification for tasks like object detection and reasoning grounding.

Sources: [README.md:601-603](), [README.md:615-617]()

#### Spatial Reasoning Rewards

For 3D spatial reasoning tasks, specialized rewards include:
1. **Physics rewards**: Enforce physical constraints and realistic object interactions
2. **Rendering-based rewards**: Compare rendered outputs against expected visual appearances
3. **Structural coherence**: Ensure spatial relationships are maintained

MetaSpatial incorporates physics-based and rendering-based rewards for 3D spatial reasoning in metaverse applications.

Sources: [README.md:709-712]()

### Agentic Application Reward Functions

Agentic applications combine reasoning with external actions and use specialized rewards:

1. **Search relevance rewards**: Measure how well the model selects search queries
2. **Information gain**: Evaluate whether retrieved information advances reasoning
3. **Tool success rate**: Assess if tool usage accomplished intended tasks

Search-R1 and R1-Searcher implement format rewards combined with answer accuracy to train models that interleave reasoning with search engine interactions.

Sources: [README.md:794-797](), [README.md:823-825]()

## Reward Function Implementation Patterns

Several common patterns emerge in the implementation of effective reward functions:

```mermaid
flowchart TD
    subgraph "Reward Implementation Patterns"
        RD["Reward Design"] --> C["Compositionality"]
        RD --> N["Normalization"]
        RD --> S["Shaping"]
        
        C --> CA["Component Addition"]
        C --> CM["Component Multiplication"]
        C --> CW["Component Weighting"]
        
        N --> MR["Min-Max Rescaling"]
        N --> SR["Standardization"]
        N --> ZR["Z-score Rescaling"]
        
        S --> RT["Reward Tapering"]
        S --> RS["Reward Shaping"]
        S --> RC["Reward Curriculum"]
    end
    
    subgraph "Common Components"
        Basic["Base Rewards"] --> Outcome["Outcome Reward"]
        Basic --> Process["Process Reward"]
        
        Modifiers["Reward Modifiers"] --> Length["Length Penalty"]
        Modifiers --> KL["KL Divergence"]
        Modifiers --> Diversity["Diversity Bonus"]
    end
    
    Outcome --> Final["Final Reward Signal"]
    Process --> Final
    Length --> Final
    KL --> Final
    Diversity --> Final
```

Sources: [README.md:254-258](), [README.md:443-447](), [README.md:457-462]()

### Compositional Reward Functions

Most effective reward functions are compositional, combining multiple reward components:

1. **Base reward**: Typically an outcome or process reward assessing correctness
2. **Length penalty**: Controls response length to avoid unnecessarily verbose outputs
3. **Format reward**: Ensures responses follow specified structures
4. **Repetition penalty**: Discourages redundant content

Examples of compositional rewards:
- DAPO: Rule-based rewards + length-aware penalty reward with overlong filtering
- LCPO-L1: Correctness reward + length penalty
- PRIME-RL: Rule-based rewards + implicit process rewards

Sources: [README.md:392-396](), [README.md:443-447](), [README.md:166-173]()

### Reward Normalization Techniques

Reward normalization is crucial for stable training:

1. **Min-max rescaling**: Maps rewards to a fixed range (e.g., [0,1])
2. **Standardization**: Centers rewards around zero with unit variance
3. **Advantage normalization**: Normalizes advantages in policy optimization

Open RS implements cosine reward that assigns higher rewards to shorter but correct responses, helping stabilize completion lengths during training.

Sources: [README.md:457-462]()

### Reward Shaping Strategies

Reward shaping modifies the reward structure to improve learning:

1. **Reward tapering**: Gradually adjusts reward scales during training
2. **Curriculum rewards**: Progressively increases task difficulty based on model performance
3. **Adaptive rewards**: Dynamically adjusts rewards based on recent performance

Curr-ReFT implements difficulty-aware rule-based rewards that adapt to the model's current capabilities, improving generalization in multimodal reasoning.

Sources: [README.md:677-680]()

## Challenges and Solutions in Reward Function Design

### Common Challenges

1. **Reward sparsity**: Many reasoning tasks only provide feedback at the end of long sequences
   - Solution: Token-level rewards, process reward models

2. **Reward hacking**: Models exploit reward function loopholes
   - Solution: Compositional rewards, careful reward design, overlong filtering

3. **Objective misalignment**: Optimizing for the reward doesn't improve actual reasoning
   - Solution: Rule-based verification, human evaluation of reward design

4. **Multimodal complexity**: Visual reasoning adds complexity to reward design
   - Solution: Task-specific rewards (IoU, physics constraints)

Sources: [README.md:166-173](), [README.md:443-447](), [README.md:615-617]()

### Innovative Solutions

1. **Implicit Process Rewards (PRIME-RL)**: Derives dense, token-level implicit rewards from final outcomes without explicit annotation
2. **Decoupled-GAE (VC-PPO)**: Separates value estimation between actor and critic to handle long chains
3. **Overlong Filtering (DAPO)**: Reduces reward noise by filtering excessively long responses
4. **Physics and Rendering Rewards (MetaSpatial)**: Incorporates domain-specific physics knowledge for 3D reasoning

Sources: [README.md:166-173](), [README.md:374-377](), [README.md:443-447](), [README.md:709-712]()

## Table: Comparison of Reward Functions Across Projects

| Project | Base Model | Primary Reward Type | Components | Special Features |
|---------|------------|---------------------|------------|------------------|
| PRIME-RL | Qwen2.5-Math-7B | Process + Rule-based | Online PRM | Token-level implicit rewards |
| DeepSeek-R1 | DeepSeek-V3-Base | Rule-based | Format, Accuracy | Pure rule-based verification |
| Kimi k1.5 | Kimi k-series | Outcome + Length | Length Penalty | Online mirror descent |
| SimpleRL | Qwen2.5-Math-7B | Rule-based | Format, Accuracy | High-quality examples only |
| Logic-RL | Qwen2.5-Math-7B | Rule-based | Logic verification | Logic puzzle verification |
| OREAL | Qwen2.5-32B | Outcome + Token-level | Verifier + PRM | Token-level reward model |
| LCPO-L1 | DeepScaleR-1.5B | Correctness + Length | Length control | User-specified length constraints |
| DAPO | Qwen2.5-32B | Rule-based + Length | Overlong filtering | Length-aware penalty |
| Visual-RFT | Qwen2-VL-7B | Rule-based | IoU, Accuracy | Visual task verification |
| MetaSpatial | Qwen2.5-VL-7B | Rule-based | Physics, Rendering | 3D spatial reasoning |
| R1-Searcher | Qwen-2.5-7B | Rule-based | Format, Answer | Multi-stage training |

Sources: [README.md:166-173](), [README.md:185-190](), [README.md:289-293](), [README.md:306-310](), [README.md:392-396](), [README.md:443-447](), [README.md:615-617](), [README.md:709-712](), [README.md:794-797]()

## Best Practices for Reward Function Design

1. **Start simple**: Begin with basic rule-based rewards before adding complexity
2. **Compose carefully**: Combine multiple reward components with appropriate weighting
3. **Normalize rewards**: Ensure reward scales are consistent throughout training
4. **Monitor for exploitation**: Regularly inspect outputs for reward hacking
5. **Align with human judgment**: Verify that optimizing the reward improves actual reasoning
6. **Task-specific customization**: Design rewards based on the specific reasoning domain
7. **Balance correctness and process**: Reward both the outcome and the reasoning process

Sources: [README.md:457-462](), [README.md:443-447](), [README.md:254-258]()

## Integration with RL Algorithms

The effectiveness of reward functions depends on their integration with appropriate RL algorithms:

```mermaid
graph TD
    RF["Reward Functions"] --> RA["RL Algorithms"]
    RF --> BO["Base Objective"]
    
    RA --> PPO["PPO"]
    RA --> GRPO["GRPO"]
    RA --> REINFORCE["REINFORCE++"]
    RA --> Custom["Custom Variants"]
    
    BO --> KLC["KL Constraint"]
    BO --> LP["Length Penalty"]
    BO --> TLL["Token-Level Loss"]
    
    subgraph "Integration Points"
        ADV["Advantage Calculation"]
        VAL["Value Estimation"]
        REW["Reward Scaling"]
    end
    
    PPO --> ADV
    GRPO --> ADV
    REINFORCE --> REW
    
    RF --> ADV
    RF --> VAL
    RF --> REW
    
    KLC --> FINOBJ["Final Objective"]
    LP --> FINOBJ
    TLL --> FINOBJ
    ADV --> FINOBJ
```

Sources: [README.md:78-98](), [README.md:166-173](), [README.md:374-377]()

### Key Integration Points

1. **Advantage Calculation**: Rewards shape advantage estimates in algorithms like PPO and GRPO
   - VC-PPO: Addresses value model bias through value pretraining and decoupled GAE

2. **Value Estimation**: Rewards provide supervision signals for value function training
   - VAPO: Value-based Augmented PPO with pretraining for better value estimation

3. **Reward Scaling**: Proper scaling prevents optimization instability
   - DAPO: Implements clip-higher technique to ensure stable optimization

4. **Token-Level Integration**: Some algorithms incorporate token-level rewards
   - PRIME-RL: Uses token-level implicit rewards with various RL algorithms

Sources: [README.md:374-377](), [README.md:499-507](), [README.md:443-447](), [README.md:166-173]()

## Conclusion

Reward functions are central to successful RL-based reasoning enhancement in language models. The selection and design of appropriate reward functions depend on the specific reasoning task, model architecture, and desired behavior. By understanding the taxonomy and implementation patterns of reward functions, researchers and practitioners can develop more effective RL-based reasoning systems.

The field continues to evolve with innovations like process reward models, compositional rewards, and domain-specific reward functions for multimodal reasoning, pointing toward increasingly sophisticated ways to guide AI systems toward better reasoning capabilities.

---

# Page: Components of RL Reasoning Projects

# Components of RL Reasoning Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the key technical components that make up reinforcement learning (RL) projects for reasoning in language models and multimodal systems. For information about specific RL algorithms used in reasoning, see [RL Algorithms for Reasoning](#3.1). For details on reward functions specifically, see [Reward Functions in RL Reasoning](#3.2).

## Overview of Components

A typical RL reasoning project consists of several core components that work together to create systems capable of complex reasoning through reinforcement learning:

```mermaid
graph TD
    BM["Backbone Model"] --> RLP["RL Training Pipeline"]
    TD["Training Dataset"] --> RLP
    RC["Rollout Configuration"] --> RLP
    
    subgraph "RL Training Pipeline"
        RG["Rollout Generation"]
        RF["Reward Function"]
        PO["Policy Optimization"]
        
        RG --> RF
        RF --> PO
        PO --> RG
    end
    
    RLP --> RM["Reasoning-Enhanced Model"]
```

Sources: [README.md:20-79]()

Each component plays a specific role in the overall system, with variations in implementation leading to different reasoning capabilities and performance characteristics.

## Backbone Models

Backbone models provide the foundation for RL reasoning projects. These are typically pre-trained language models (for text-only reasoning) or vision-language models (for multimodal reasoning) that provide the initial capabilities upon which enhanced reasoning skills are built.

```mermaid
graph TD
    BM["Backbone Models"] --> LLM["Language Models"]
    BM --> MM["Multimodal Models"]
    
    LLM --> LF["LLM Families"]
    LF --> QW["Qwen"]
    LF --> DS["DeepSeek"]
    LF --> LL["Llama"]
    LF --> OL["Others"]
    
    MM --> MF["VLM Families"]
    MF --> QV["Qwen-VL"]
    MF --> LV["LLaVA"]
    MF --> IV["InternVL"]
    MF --> OM["Others"]
    
    QW --> QW1["Qwen2.5-7B"]
    QW --> QW2["Qwen2.5-32B"]
    QW --> QM["Qwen2.5-Math-7B"]
    
    DS --> DS1["DeepSeek-V3-Base"]
    DS --> DS2["DeepSeek-R1"]
    DS --> DS3["DeepSeek-R1-Zero"]
    
    QV --> QV1["Qwen2-VL-2B"]
    QV --> QV2["Qwen2.5-VL-7B"]
```

Sources: [README.md:85-98](), [README.md:120-142]()

The choice of backbone model significantly impacts both the training efficiency and ultimate reasoning capabilities:

| Model Family | Common Variants | Parameter Sizes | Typical Applications |
|--------------|-----------------|-----------------|-----------------|
| Qwen | Qwen2.5-Math-7B, Qwen2.5-7B-Base | 1.5B - 72B | Math reasoning, general reasoning |
| DeepSeek | DeepSeek-V3-Base, DeepSeek-R1 | 7B - 67B | Long-chain-of-thought, complex reasoning |
| Llama | Llama-3.1-8B, Llama-3.3-70B | 3B - 70B | Code reasoning, general reasoning |
| Qwen-VL | Qwen2-VL-2B, Qwen2.5-VL-7B | 2B - 7B | Visual reasoning, multimodal tasks |
| InternVL | InternVL2.5-38B | 38B | Multimodal reasoning |

Sources: [README.md:159-177](), [README.md:557-573]()

## RL Algorithms

RL algorithms define how the model learns from rewards and updates its policy. The repository demonstrates several algorithm families being used across different projects:

```mermaid
graph TD
    RL["RL Algorithms"] --> PG["Policy Gradient Methods"]
    RL --> VB["Value-Based Methods"]
    RL --> HM["Hybrid Methods"]
    
    PG --> PPO["PPO"]
    PG --> GRPO["GRPO"]
    PG --> RF["REINFORCE++"]
    PG --> TOPR["TOPR"]
    PG --> LCPO["LCPO"]
    
    VB --> RLOO["RLOO"]
    
    HM --> VCPPO["VC-PPO"]
    HM --> VAPO["VAPO"]
    HM --> DAPO["DAPO"]
    
    PPO --> DrGRPO["Dr. GRPO"]
    PPO --> DiffuGRPO["diffu-GRPO"]
```

Sources: [README.md:97-115](), [README.md:434-447]()

Each algorithm has distinct characteristics that make it suitable for particular reasoning tasks:

| Algorithm | Description | Key Characteristics | Notable Projects |
|-----------|-------------|---------------------|------------------|
| GRPO | Generative Reinforcement through Policy Optimization | Effective for long-chain reasoning, may develop length bias | DeepSeek-R1, Open-R1, VisualThinker-R1-Zero |
| PPO | Proximal Policy Optimization | Controls policy deviation, stability-focused | PRIME-RL, simpleRL, Open-Reasoner-Zero |
| REINFORCE++ | Enhanced REINFORCE algorithm | Simpler implementation, unbiased KL regularization | Logic-RL, OREAL, R1-Searcher |
| VC-PPO | Value-Calibrated PPO | Addresses value function inaccuracies in long-chain tasks | ByteDance models |
| DAPO | Dynamic Adaptive Policy Optimization | Handles diverse sequence lengths with adaptive techniques | ByteDance/Tsinghua models |
| Dr. GRPO | Debiased GRPO | Reduces length bias present in GRPO | Oat-Zero |

Sources: [README.md:296-311](), [README.md:366-396](), [README.md:434-447]()

## Training Datasets

Training datasets provide the foundation for learning reasoning skills. These datasets vary widely based on the reasoning domains being targeted:

```mermaid
graph TD
    TD["Training Datasets"] --> MD["Math Datasets"]
    TD --> CD["Code/Logic Datasets"]
    TD --> VD["Visual Reasoning Datasets"]
    TD --> QA["Question-Answering Datasets"]
    
    MD --> MATH["MATH"]
    MD --> AIME["AIME Problems"]
    MD --> GSM["GSM8K"]
    
    CD --> CF["Codeforces"]
    CD --> LC["LeetCode"]
    CD --> KK["Knights & Knaves"]
    
    VD --> CLEVR["CLEVR"]
    VD --> GeoQ["GeoQA"]
    VD --> MV["MathVista"]
    
    QA --> HP["HotpotQA"]
    QA --> GP["GPQA"]
    QA --> Wiki["Wikipedia"]
```

Sources: [README.md:179-198](), [README.md:577-604](), [README.md:813-826]()

Dataset characteristics vary significantly across projects:

| Dataset Type | Examples | Size Range | Focus Areas |
|--------------|----------|------------|-------------|
| Math Reasoning | MATH, AIME, GSM8K | 1K-220K examples | Arithmetic, algebra, calculus, geometry |
| Code/Logic | Codeforces, LeetCode, Knights & Knaves | 1K-100K problems | Algorithms, debugging, logical puzzles |
| Visual Reasoning | CLEVR, GeoQA, MathVista | 1K-70K examples | Spatial relationships, counting, geometry |
| Multi-hop QA | HotpotQA, GPQA | 5K-100K questions | Multi-step reasoning, knowledge integration |

Sources: [README.md:284-311](), [README.md:577-620](), [README.md:813-826]()

Notable dataset sizes from specific projects:
- PRIME-RL: 150K examples ([README.md:166]())
- simpleRL: 8K examples from MATH ([README.md:236]())
- Open-Reasoner-Zero: 57K math problems ([README.md:338]())
- Open-R1-MultiModal: 7.69K visual reasoning examples ([README.md:563]())
- R1-V: 8K-70K examples across various visual reasoning tasks ([README.md:580]())

## Rollout Configurations

Rollout configurations define how model samples are generated during training, affecting exploration breadth and learning efficiency:

```mermaid
graph LR
    RC["Rollout Configuration"] --> BS["Batch Size"]
    RC --> NR["Responses per Prompt"]
    RC --> TS["Temperature Settings"]
    RC --> CL["Context Length"]
    RC --> OF["Online Filtering"]
    
    BS --> BSR["8-512 prompts"]
    NR --> NRR["4-64 responses"]
    TS --> TSR["0.6-1.2"]
    CL --> CLR["2K-32K tokens"]
    OF --> OFT["Accuracy/Difficulty Filtering"]
```

Sources: [README.md:167-168](), [README.md:237-238](), [README.md:339-340](), [README.md:564-565]()

Common rollout parameters across projects:

| Configuration Parameter | Common Values | Purpose | Example Projects |
|------------------------|---------------|---------|------------------|
| Batch Size | 8-512 prompts | Controls parallelism and training stability | PRIME-RL (256), simpleRL (128), DAPO (512) |
| Responses per Prompt | 4-64 samples | Determines exploration breadth | DeepSeek-R1 (4-64), simpleRL (8), Open-Reasoner-Zero (64) |
| Temperature | 0.6-1.2 | Controls randomness in generation | DeepSeek-R1 (0.6), PRIME-RL (varies), DAPO (dynamic) |
| Context Length | 2K-32K tokens | Sets maximum reasoning sequence length | DeepScaleR (8K→16K→24K), TinyZero (varies) |
| Online Filtering | Various criteria | Focuses training on useful examples | PRIME-RL (accuracy-based), DAPO (dynamic sampling) |

Sources: [README.md:167-168](), [README.md:237-238](), [README.md:272-277](), [README.md:442-443]()

## Reward Functions

Reward functions evaluate model outputs and provide the learning signals that guide optimization toward improved reasoning:

```mermaid
graph TD
    RW["Reward Functions"] --> RB["Rule-based"]
    RW --> OB["Outcome-based"]
    RW --> PB["Process-based"]
    RW --> LP["Length Penalty"]
    
    RB --> F["Format Checking"]
    RB --> S["Syntax Validation"]
    RB --> L["Logic Verification"]
    
    OB --> EM["Exact Match"]
    OB --> Acc["Accuracy"]
    OB --> F1["F1 Score"]
    OB --> IoU["IoU for Visual Tasks"]
    
    PB --> SR["Step-wise Rewards"]
    PB --> TR["Token-level Rewards"]
    PB --> PRM["Process Reward Models"]
    
    LP --> CR["Cosine Reward"]
    LP --> LR["Linear Penalty"]
    LP --> OL["Overlong Filtering"]
```

Sources: [README.md:169-170](), [README.md:239-240](), [README.md:256-257](), [README.md:444-445]()

Major reward function types observed in projects:

| Reward Type | Description | Examples | Projects Using This Approach |
|-------------|-------------|----------|------------------------------|
| Rule-based | Uses predefined rules to evaluate format and correctness | Format checking, syntax validation | DeepSeek-R1, Open-R1-MultiModal, R1-V |
| Outcome-based | Evaluates final answer correctness | Exact match, accuracy, F1 score | PRIME-RL, simpleRL, OREAL |
| Process-based | Evaluates intermediate reasoning steps | Step-wise rewards, token-level rewards | PRIME-RL (implicit process rewards), OREAL (token-level) |
| Length Penalty | Controls response length | Cosine reward, linear penalty, overlong filtering | Demystify-long-CoT, Open RS, DAPO |

Sources: [README.md:169-170](), [README.md:255-257](), [README.md:306-310](), [README.md:444-445](), [README.md:459-461]()

## Policy Optimization

Policy optimization techniques define how model parameters are updated based on rewards, affecting learning efficiency and stability:

```mermaid
graph TD
    PO["Policy Optimization"] --> KL["KL Divergence Loss"]
    PO --> LP["Length Penalty"]
    PO --> TL["Token-level Loss"]
    PO --> AN["Advantage Normalization"]
    PO --> CH["Clip-Higher"]
    PO --> DG["Decoupled GAE"]
    
    KL --> KLV["Controls policy drift"]
    LP --> LPV["Manages output length"]
    TL --> TLV["Precise token updates"]
    AN --> ANV["Stabilizes training"]
    CH --> CHV["Promotes diversity"]
    DG --> DGV["Improves value estimation"]
```

Sources: [README.md:171-172](), [README.md:240-241](), [README.md:444-445](), [README.md:505-507]()

Common optimization techniques:

| Technique | Description | Purpose | Notable Projects |
|-----------|-------------|---------|------------------|
| KL Divergence Loss | Regularizes updated policy to stay close to reference | Prevents mode collapse, maintains diversity | simpleRL (0.01 coef), LogicRL (0.001 coef) |
| Length Penalty | Applies cost to longer outputs | Controls computational efficiency | LCPO-L1, DAPO, Demystify-long-CoT |
| Token-level Loss | Applies loss at individual token level | Provides fine-grained control in long sequences | OREAL, DAPO, PRIME-RL |
| Advantage Normalization | Normalizes advantage estimates | Stabilizes training, reduces variance | GRPO, PPO implementations |
| Clip-Higher | Preferentially clips positive policy updates | Promotes response diversity | DAPO, VAPO |
| Decoupled GAE | Separates GAE calculation for actor and critic | Improves value estimation in long sequences | VC-PPO, VAPO |

Sources: [README.md:171-172](), [README.md:240-241](), [README.md:374-378](), [README.md:444-445](), [README.md:505-507]()

## Common Implementation Patterns

Several recurring implementation patterns appear across successful projects:

### Multi-Stage Training

```mermaid
flowchart LR
    BM["Base Model"] --> SFT["Supervised Fine-Tuning\n(Optional)"]
    SFT --> RL["Reinforcement Learning"]
    RL --> SS["Scaling Strategies"]
    SS --> CM["Complete Model"]
    
    subgraph "Scaling Strategies"
        CL["Curriculum Learning"]
        IL["Iterative Lengthening"]
        DS["Dynamic Sampling"]
    end
```

Sources: [README.md:272-277](), [README.md:442-447](), [README.md:514-522](), [README.md:729-731]()

### Data Selection Strategies

```mermaid
flowchart TD
    DS["Data Selection"] --> QF["Quality Filtering"]
    DS --> DF["Difficulty Filtering"]
    DS --> PS["Prioritized Sampling"]
    DS --> RC["Rejected Sampling"]
    
    QF --> QFC["High-quality verified data"]
    DF --> CF["Curriculum from easy to hard"]
    PS --> PSC["Focus on valuable samples"]
    RC --> RCC["Sample rejection criteria"]
```

Sources: [README.md:167-168](), [README.md:317-327](), [README.md:458-461](), [README.md:533-537]()

### Reward Design Patterns

```mermaid
flowchart TD
    RD["Reward Design"] --> HR["Hybrid Rewards"]
    RD --> TR["Token-level Rewards"]
    RD --> LR["Length-aware Rewards"]
    RD --> DR["Dynamic Rewards"]
    
    HR --> HRC["Combine rule and outcome rewards"]
    TR --> TRC["Dense signal throughout sequence"]
    LR --> LRC["Balance length and correctness"]
    DR --> DRC["Adapt rewards during training"]
```

Sources: [README.md:169-170](), [README.md:255-257](), [README.md:306-310](), [README.md:444-445](), [README.md:459-461]()

## Case Study: Project Implementations

To illustrate how these components work together in practice, here are examples from prominent projects:

### DeepSeek-R1: Pioneering Approach

- **Backbone Model**: DeepSeek-V3-Base
- **RL Algorithm**: GRPO
- **Training Dataset**: Internal dataset (size unspecified)
- **Rollout Configuration**: 4-64 samples per prompt, temperature=0.6
- **Reward Function**: Rule-based rewards
- **Policy Optimization**: Vanilla GRPO loss
- **Key Insight**: Demonstrated that large-scale RL from scratch (600B+ tokens) without SFT can achieve emergent reasoning capabilities

Sources: [README.md:179-191]()

### PRIME-RL: Process-based Rewards

- **Backbone Model**: Qwen2.5-Math-7B-Base
- **RL Algorithm**: Multiple (PPO/REINFORCE++/RLOO/GRPO)
- **Training Dataset**: 150K examples
- **Rollout Configuration**: 256 prompts * 4 responses, with online filtering
- **Reward Function**: Rule-based + implicit process rewards
- **Policy Optimization**: PPO loss without KL loss
- **Key Insight**: Demonstrated effective use of token-level implicit rewards derived from final outcomes

Sources: [README.md:159-177]()

### DAPO: Addressing Training Stability

- **Backbone Model**: Qwen2.5-32B-Base
- **RL Algorithm**: DAPO (Dynamic Adaptive Policy Optimization)
- **Training Dataset**: 17K math problems
- **Rollout Configuration**: 512 prompts * 16 responses with dynamic sampling
- **Reward Function**: Rule-based rewards + length-aware penalty
- **Policy Optimization**: DAPO loss without KL loss
- **Key Insight**: Introduced four techniques (Clip-Higher, Dynamic Sampling, Token-Level Loss, Overlong Reward Shaping) to stabilize training

Sources: [README.md:434-447]()

## Summary

The components of RL reasoning projects interact in complex ways, with design choices in one area affecting others. Successful projects typically feature:

1. **Strong backbone models** appropriate for the reasoning domain
2. **Tailored RL algorithms** that address specific challenges like length bias or value estimation
3. **High-quality datasets** often with carefully selected examples
4. **Efficient rollout configurations** that balance exploration and computational efficiency
5. **Multi-faceted reward functions** combining rule-based, outcome-based, and process-based signals
6. **Specialized optimization techniques** that stabilize training and enhance learning

Together, these components create systems capable of advanced reasoning through reinforcement learning, dramatically improving performance beyond what standard pretrained or supervised fine-tuned models can achieve.

Sources: [README.md:77-115]()

---

# Page: Evolution of R1-Style Models

# Evolution of R1-Style Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document traces the development and influence of DeepSeek-R1 and its derivatives, examining how this family of reinforcement learning approaches has evolved to enhance reasoning capabilities in language models. We explore the core architectural improvements, multimodal extensions, and agentic applications that have emerged from the original R1 paradigm. For information about specific RL algorithms used in these models, see [RL Algorithms for Reasoning](#3.1).

## Introduction to R1-Style Models

R1-style models represent a significant approach in enhancing large language models' reasoning capabilities through reinforcement learning. Unlike traditional methods that rely heavily on supervised fine-tuning (SFT) with human-annotated reasoning chains, R1 models use rule-based rewards and specialized RL algorithms to teach models to reason effectively—often without any SFT phase at all.

The R1 approach emerged with DeepSeek-R1 in early 2025, demonstrating that large-scale reinforcement learning could produce emergent "aha moments" (self-reflective reasoning) in language models. The approach proved remarkably effective while being significantly more cost-efficient than comparable models from organizations like OpenAI.

### Key Characteristics of R1-Style Models

- **Base Model Training**: Often begins with a capable base model that has some inherent reasoning abilities
- **Zero-SFT Approach**: Many variants skip supervised fine-tuning entirely, using only RL
- **Rule-Based Rewards**: Typically use objective, verifiable reward functions rather than human preferences
- **Specialized RL Algorithms**: Often use variations of GRPO (Generalized Reinforcement Policy Optimization)
- **Long-Chain Reasoning**: Encourage development of detailed step-by-step reasoning processes
- **Emerging Self-Reflection**: Models often develop the ability to catch and correct their own mistakes

Sources: [README.md:177-191]()

## Timeline and Genealogy of R1-Style Models

### Timeline Diagram

```mermaid
flowchart LR
    subgraph "January 2025"
        DeepSeekR1["DeepSeek-R1\n(Jan 22)"]
        KimiK15["Kimi k1.5\n(Jan 22)"]
        TinyZero["TinyZero\n(Jan 24)"]
        OpenR1["Open-R1\n(Jan 24)"]
        SimpleRL["SimpleRL-Reason\n(Jan 25)"]
        OpenR1MM["Open-R1-MultiModal\n(Jan 28)"]
    end

    subgraph "February 2025"
        R1V["R1-V\n(Feb 02)"]
        DeepScaleR["DeepScaleR\n(Feb 10)"]
        VLMR1["VLM-R1\n(Feb 15)"]
        OpenRZ["Open-Reasoner-Zero\n(Feb 17)"]
    end

    subgraph "March 2025"
        VisualR1Zero["VisualThinker-R1-Zero\n(Mar 10)"]
        SearchR1["Search-R1\n(Mar 12)"]
        OatZero["Oat-Zero\n(Mar 21)"]
        R1Searcher["R1-Searcher\n(Mar 18)"]
    end

    DeepSeekR1 --> OpenR1
    DeepSeekR1 --> SimpleRL
    DeepSeekR1 --> DeepScaleR
    DeepSeekR1 --> OpenRZ
    DeepSeekR1 --> OatZero
    
    DeepSeekR1 --> OpenR1MM
    OpenR1MM --> R1V
    OpenR1MM --> VLMR1
    OpenR1MM --> VisualR1Zero
    
    DeepSeekR1 --> R1Searcher
    DeepSeekR1 --> SearchR1

    class DeepSeekR1 mainNode;
    classDef mainNode stroke-width:3px;
```

Sources: [README.md:28-42](), [README.md:52-65](), [README.md:67-70]()

## Core Architecture and Evolution

DeepSeek-R1 established the foundational approach that inspired numerous variants. To understand how these models relate and evolved, let's examine the core architecture and training methodology that characterizes R1-style models.

### R1 Core Architecture Diagram

```mermaid
flowchart TB
    subgraph "R1-Style Training Pipeline"
        direction TB
        BaseModel["Base LLM\n(e.g., DeepSeek-V3-Base, Qwen2.5)"]
        RLAlgo["RL Algorithm\n(GRPO/PPO)"]
        Rollout["Rollout System\n(Generate multiple responses)"]
        Reward["Rule-based Reward Function\n(Accuracy verification)"]
        OptimizeLoss["Optimize Policy\n(w/without KL regularization)"]
        
        BaseModel --> Rollout
        Rollout --> Reward
        Reward --> RLAlgo
        RLAlgo --> OptimizeLoss
        OptimizeLoss --> BaseModel
    end

    subgraph "Model Variants"
        direction LR
        R1["DeepSeek-R1\n(Full model)"]
        R1Zero["DeepSeek-R1-Zero\n(No SFT)"]
    end

    BaseModel -.- R1Zero
    OptimizeLoss -.- R1
```

Sources: [README.md:177-191](), [README.md:221-240]()

## Core LLM Improvements

After DeepSeek-R1's initial release, several projects focused on replicating, scaling, or improving the core approach for text-based reasoning.

### Open-R1

Open-R1 was the first fully open-source replication of the DeepSeek-R1 reinforcement learning training pipeline, making this advanced RL technique accessible to the broader research community. It was developed by Hugging Face and released in January 2025.

**Key contributions:**
- Complete open-source implementation of R1-Zero training methodology
- Public release of training data and model weights
- Demonstrated successful replication with Qwen-7B backbone

Sources: [README.md:91-92]()

### SimpleRL-Reason

SimpleRL-Reason demonstrated that the R1 approach could work efficiently with much less data than originally thought. Developed by HKUST, this project showed that a 7B parameter model could achieve strong reasoning capabilities with only 8K training examples.

**Key contributions:**
- Proved R1-style training works with limited data (8K examples vs. hundreds of thousands)
- Demonstrated emergence of long chain-of-thought and self-reflection in smaller models
- Achieved comparable performance to much larger models on complex reasoning benchmarks

Sources: [README.md:229-241]()

### DeepScaleR

DeepScaleR pushed the boundaries of model scaling, showing that even a 1.5B parameter model could achieve remarkable reasoning capabilities when trained with scaled RL and an iterative context lengthening scheme.

**Key contributions:**
- Successfully scaled down to 1.5B parameters while maintaining strong reasoning
- Introduced iterative context lengthening for more effective training
- Outperformed much larger models including OpenAI's O1-Preview on complex math benchmarks

Sources: [README.md:264-277]()

### Open-Reasoner-Zero

Open-Reasoner-Zero (ORZ) built upon the R1-Zero approach with improved efficiency. Developed by StepFun and Tsinghua University, it achieved notable performance improvements while requiring fewer training steps than the original DeepSeek-R1-Zero.

**Key contributions:**
- Released open-source 7B and 32B parameter models
- Outperformed DeepSeek-R1-Zero-Qwen-32B on the challenging GPQA Diamond benchmark
- Demonstrated more efficient training methodology

Sources: [README.md:331-344]()

### Oat-Zero

Oat-Zero provided a critical analysis of R1-Zero-like training methods, identifying biases in the GRPO algorithm and proposing improvements. This project offered not just model improvements but deeper theoretical understanding of R1-style training.

**Key contributions:**
- Identified optimization bias in GRPO that artificially increases response length
- Introduced Dr. GRPO (Debiased GRPO) algorithm to address these issues
- Demonstrated that some reasoning capabilities ("aha moments") exist in base models before RL

Sources: [README.md:464-477]()

## Relationship Between Core LLM Variants

```mermaid
graph TD
    subgraph "Original R1 Models"
        DeepSeekR1["DeepSeek-R1"]
        DeepSeekR1Zero["DeepSeek-R1-Zero"]
    end

    subgraph "Open Source Replications"
        OpenR1["Open-R1\n(HuggingFace)"]
        OpenRZ["Open-Reasoner-Zero\n(StepFun & THU)"]
    end
    
    subgraph "Scaling Studies"
        SimpleRL["SimpleRL\n(7B, 8K examples)"]
        DeepScaleR["DeepScaleR\n(1.5B parameters)"]
        TinyZero["TinyZero\n(3B parameters)"]
    end
    
    subgraph "Theoretical Improvements"
        OatZero["Oat-Zero\n(Dr. GRPO algorithm)"]
        DAPO["DAPO\n(Dynamic sampling)"]
    end

    DeepSeekR1 --> OpenR1
    DeepSeekR1Zero --> OpenRZ
    DeepSeekR1Zero --> SimpleRL
    DeepSeekR1Zero --> DeepScaleR
    DeepSeekR1Zero --> TinyZero
    DeepSeekR1Zero --> OatZero
    DeepSeekR1 --> DAPO
```

Sources: [README.md:26-48](), [README.md:464-477](), [README.md:434-447]()

## Multimodal Extensions

The success of R1-style training for text-based reasoning quickly led to adaptations for multimodal models, extending these techniques to enhance visual reasoning capabilities.

### Open-R1-MultiModal

Open-R1-MultiModal was the first project to adapt the R1-Zero approach to vision-language models (VLMs). Developed by LLMs Lab in January 2025, it provided open-source implementation of R1-style training for multimodal reasoning.

**Key contributions:**
- First open-source implementation of R1-Zero for multimodal models
- Released trained models using Qwen2-VL backbones
- Demonstrated effectiveness of RL techniques for visual reasoning tasks

Sources: [README.md:557-569]()

### R1-V

R1-V applied reinforcement learning, specifically RLV-Instruct, to enhance complex visual reasoning and instruction-following capabilities in VLMs. This project explored different visual reasoning domains including counting, geometry, and complex visual reasoning.

**Key contributions:**
- Applied RL to three distinct visual reasoning domains
- Demonstrated especially strong improvements in complex visual reasoning tasks
- Showed significant generalization to out-of-distribution visual tasks

Sources: [README.md:573-586]()

### VLM-R1

VLM-R1 focused on creating stable and generalizable reinforcement learning training for vision-language models. The project showed particularly strong improvements on complex visual reasoning tasks and out-of-domain benchmarks.

**Key contributions:**
- Stabilized R1-style training for VLMs
- Demonstrated enhanced generalization to novel visual tasks
- Achieved state-of-the-art results on object detection and visual reasoning

Sources: [README.md:590-603]()

### VisualThinker-R1-Zero

VisualThinker-R1-Zero successfully adapted the zero-SFT approach of R1-Zero to visual reasoning, achieving strong performance without any supervised fine-tuning. The project demonstrated that complex visual reasoning capabilities could emerge directly through reinforcement learning.

**Key contributions:**
- Applied zero-SFT R1 training to visual models
- Achieved state-of-the-art visual reasoning without supervised data
- Demonstrated significant improvements on complex visual benchmarks

Sources: [README.md:639-652]()

### Comparison of Multimodal R1 Extensions

| Model | Base Architecture | Key Focus | Notable Results | Training Data Size |
|-------|------------------|-----------|-----------------|-------------------|
| Open-R1-MultiModal | Qwen2-VL 2B/7B | First open-source implementation | Mixed results across benchmarks | 7.7K examples |
| R1-V | Qwen2-VL 2B/7B | Domain-specific training | +49% on complex visual reasoning | 37.8K examples |
| VLM-R1 | Qwen2.5-VL-3B | Stability and generalization | +4.5% on object detection | 24K examples |
| VisualThinker-R1-Zero | Qwen2-VL-2B | Zero-SFT for visual reasoning | +62% on visual spatial reasoning | 218K examples |

Sources: [README.md:557-652]()

## Multimodal R1 Architecture Diagram

```mermaid
flowchart TB
    subgraph "VLM R1-Style Training"
        BaseVLM["Base Vision-Language Model\n(e.g., Qwen2-VL)"]
        ImagePrompt["Image + Text Prompt"]
        RLAlgo["RL Algorithm\n(GRPO/PPO)"]
        VisualRollout["Generate Multiple Responses"]
        VisualReward["Visual Reward Functions\n(IoU, Format, Accuracy)"]
        OptimizePolicy["Optimize VLM Policy"]
        
        BaseVLM --> ImagePrompt
        ImagePrompt --> VisualRollout
        VisualRollout --> VisualReward
        VisualReward --> RLAlgo
        RLAlgo --> OptimizePolicy
        OptimizePolicy --> BaseVLM
    end

    subgraph "Visual Reasoning Tasks"
        VC["Visual Counting"]
        GR["Geometry Reasoning"]
        OD["Object Detection"]
        VQA["Complex Visual QA"]
    end

    VisualReward --- VC
    VisualReward --- GR
    VisualReward --- OD
    VisualReward --- VQA
```

Sources: [README.md:573-603]()

## Agentic Applications

The R1 paradigm has also been extended to create more interactive agents that can leverage external tools and engage with environments.

### R1-Searcher

R1-Searcher enhanced LLM reasoning through reinforcement learning by training models to perform adaptive model-based search during generation. This approach enabled more flexible thinking depth compared to fixed-step methods like R1-Zero.

**Key contributions:**
- Integrated RAG with RL to enable models to invoke external search during reasoning
- Demonstrated generalization from in-domain to out-of-domain datasets
- Enabled seamless switching to online search for up-to-date information

Sources: [README.md:785-797]()

### Search-R1

Search-R1 introduced a novel RL framework enabling LLMs to interact with search engines in an interleaved manner with their reasoning process. The project demonstrated significant improvements over traditional RAG baselines.

**Key contributions:**
- Developed framework for interleaved reasoning and search
- Implemented token-level masking of retrieved tokens to ensure stable optimization
- Achieved 41% improvement over RAG baselines on QA tasks

Sources: [README.md:813-826]()

## Agentic R1 Architecture

```mermaid
flowchart TB
    subgraph "Agent R1 Training Pipeline"
        BaseModel["Base Language Model"]
        AgentPrompt["User Query"]
        Reasoning["Model Reasoning"]
        ToolUse["Tool Use Decision"]
        Search["Search API Call"]
        SearchResults["Process Search Results"]
        ContinueReasoning["Continue Reasoning"]
        FinalAnswer["Generate Final Answer"]
        
        BaseModel --> AgentPrompt
        AgentPrompt --> Reasoning
        Reasoning --> ToolUse
        ToolUse -->|"Yes"| Search
        ToolUse -->|"No"| ContinueReasoning
        Search --> SearchResults
        SearchResults --> ContinueReasoning
        ContinueReasoning --> FinalAnswer
    end
    
    subgraph "Agent RL Components"
        RewardFunction["Reward Function\n(Accuracy + Format)"]
        TokenMasking["Retrieved Token Masking"]
        RLOptimization["GRPO/REINFORCE++ Optimization"]
    end
    
    FinalAnswer --> RewardFunction
    TokenMasking --- RLOptimization
    RewardFunction --> RLOptimization
    RLOptimization --> BaseModel
```

Sources: [README.md:785-826]()

## Key Technical Trends Across R1-Style Models

Several important technical trends have emerged across the evolution of R1-style models:

### 1. Algorithm Refinements

The original GRPO algorithm has been refined and improved:
- **Dr. GRPO** (Oat-Zero): Removed biases that artificially increased response length
- **DAPO** (ByteDance/THU): Added dynamic sampling, token-level loss, and overlong shaping
- **VC-PPO** (ByteDance): Addressed value function inaccuracies with value pretraining

Sources: [README.md:464-477](), [README.md:434-447](), [README.md:365-378]()

### 2. Model Scaling

R1-style training has been proven effective across different model scales:
- **DeepSeek-R1**: 32B+ parameters
- **SimpleRL/Open-R1**: 7B parameters
- **DeepScaleR/TinyZero**: 1.5B-3B parameters

This demonstrates the flexibility of the approach and its applicability to both large and small models.

Sources: [README.md:229-241](), [README.md:264-277](), [README.md:85-95]()

### 3. Training Efficiency

Improved training efficiency has been a consistent focus:
- **SimpleRL**: 8K examples vs. hundreds of thousands
- **LIMR**: Selected 1.4K high-quality examples to outperform larger datasets
- **Iterative Context Lengthening** (DeepScaleR): More effective length scaling

Sources: [README.md:229-241](), [README.md:315-327](), [README.md:264-277]()

### 4. Domain Extension

The R1 approach has been extended far beyond its original mathematical reasoning focus:
- **Multimodal Reasoning**: Visual counting, geometry, object detection
- **Agent Capabilities**: Search integration, tool use
- **Domain-Specific Applications**: Code reasoning, logical puzzles, physical reasoning

Sources: [README.md:573-652](), [README.md:785-826](), [README.md:52-70]()

## Comparative Analysis of R1-Style Models

### Performance Comparison Table

| Model | Size | Training Data | MATH-500 | AIME 2024 | GPQA | Key Innovation |
|-------|------|---------------|----------|-----------|------|----------------|
| DeepSeek-R1 | 32B+ | Not disclosed | SoTA | SoTA | SoTA | Original R1 framework |
| SimpleRL | 7B | 8K examples | GPT-4o level | GPT-4o level | - | Minimal data requirements |
| DeepScaleR | 1.5B | Combined datasets | Competitive | Competitive | - | Small model scaling |
| Open-Reasoner-Zero | 32B | 57K examples | GPT-4o level | GPT-4o level | SoTA | Efficient training |
| Oat-Zero | 7B/1.5B | MATH dataset | Competitive | Competitive | - | Algorithm improvements |

Sources: [README.md:177-191](), [README.md:229-241](), [README.md:264-277](), [README.md:331-344](), [README.md:464-477]()

## Future Directions

Based on the evolution of R1-style models, several promising future directions are emerging:

1. **Continued Algorithm Refinement**: More stable, efficient RL algorithms specifically designed for reasoning tasks
2. **Multi-Modal Integration**: Deeper integration of reasoning across modalities (text, vision, audio)
3. **Agent Capabilities**: Enhanced tool use, planning, and interactive reasoning
4. **Theoretical Understanding**: Better understanding of why and how RL produces reasoning capabilities
5. **Industry Applications**: Domain-specific applications in areas like science, medicine, and finance

The R1 approach has demonstrated that reinforcement learning can be a powerful technique for enhancing reasoning in language models, often without requiring the extensive supervised fine-tuning previously considered necessary. This paradigm continues to expand and evolve across different model sizes, modalities, and application domains.

Sources: [README.md:1-893]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines the process and requirements for contributing to the Awesome RL Reasoning Recipes ("Triple R") repository. These guidelines ensure consistency, quality, and accuracy of information in this curated collection of resources related to reinforcement learning (RL) for reasoning in Language Models, Multimodal Models, and Agentic Applications.

## Purpose and Scope

The Awesome RL Reasoning Recipes repository serves as a comprehensive catalog of projects that apply reinforcement learning techniques to enhance reasoning capabilities in AI systems. Contributions should focus on:

- Adding new RL reasoning projects, papers, or resources
- Updating information about existing entries
- Improving documentation or organization

The repository specifically focuses on reinforcement learning approaches for reasoning tasks, particularly those published from 2025 onward. For information about the taxonomy and categorization of projects, see [RL Reasoning Taxonomy](#2).

Sources: [README.md:4-5](), [README.md:78-80]()

## Contribution Workflow

The general process for contributing to the repository follows the standard GitHub workflow:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Commit"]
    E --> F["Push to Fork"]
    F --> G["Create PR"]
    G --> H["Maintainer Review"]
    H --> I["Merge"]
```

As stated in the README: "If you have any updates or improvements for this document, please feel free to submit a **Pull Request**."

Sources: [README.md:857-858]()

## Project Entry Format

When adding a new project to the repository, you must follow the established template format to ensure consistency across all entries. This makes the information easily accessible and comparable for users.

### Project Template Structure

The repository organizes projects into three main categories, and each project entry follows a standardized format:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        Main["RL Reasoning Repository"]
        Main --> Cat1["Large Language Models"]
        Main --> Cat2["Multimodal Models"]
        Main --> Cat3["Agentic Applications"]
    end
    
    subgraph "Project Entry Template"
        Entry["Project Entry"]
        Entry --> ID["ID and Date Format: YYYY.MMDD"]
        Entry --> Title["Project/Paper Title with Link"]
        Entry --> GitHub["GitHub Repository Link"]
        Entry --> Model["Backbone Model Specification"]
        Entry --> Algorithm["RL Algorithm Details"]
        Entry --> Dataset["Training Dataset Information"]
        Entry --> Rollout["Rollout Configuration"]
        Entry --> Reward["Reward Function Description"]
        Entry --> Policy["Policy Optimization Method"]
        Entry --> Benchmark["Benchmark Results"]
        Entry --> Insights["Core Insights (< 30 words)"]
        Entry --> Notes["Additional Notes (Optional)"]
    end
```

### Required Template Format

The specific template that must be used for all project entries is provided in the README:

```
| Project or Paper      | [Project name or Paper title]()                          |
| :-------------------- | :------------------------------------------------------- |
| GitHub                | [Username/Project]()                                     |
| Backbone Model        | (Base / Instruct / Reasoning;  HF Model)                 |
| RL Algorithm          | (PPO / GRPO / RLOO / REINFORCE++; OpenRLHF / Verl / Trl) |
| Training Dataset      | (Size / Source / HF Dataset)                             |
| Rollout Configuration | (Batch Size * N Samples ; Temperature; Dynamic Sampling) |
| Reward Function       | (Outcome; Process; Repetition & Length)                  |
| Policy Optimization   | (KL Loss; Length Penalty; Token-level loss)              |
| Benchmark             | (MATH/GPQA; R1 level; GPT-4o level)                      |
| Core Insights         | (Empirical / Theoretical / Insightful Curves)            |
| Additional Notes      | (e.g., code snippet)                                     |
```

Sources: [README.md:861-874]()

## Project Categorization

When adding a new project, you must categorize it into one of the three main sections based on its primary focus:

```mermaid
flowchart TD
    A["New Project"] --> B{"Determine Category"}
    B -->|"Text-only reasoning"| C["Large Language Models"]
    B -->|"Text + visual reasoning"| D["Multimodal Models"]
    B -->|"Interactive systems"| E["Agentic Applications"]
    
    C --> F["Add to LLM Section\nREADME.md:26-51"]
    D --> G["Add to Multimodal Section\nREADME.md:51-66"]
    E --> H["Add to Agentic Applications\nREADME.md:66-71"]
```

Sources: [README.md:17-25](), [README.md:83-146]()

## Data Requirements and Information Quality

For each project entry, you should provide comprehensive technical information to accurately represent the project. The quality and accuracy of information are critical for the repository's value as a technical resource.

### Required Information

| Field | Description | Example |
|-------|-------------|---------|
| Date | Publication date in YYYY.MMDD format | 2025.0102 |
| Project/Paper | Project name and link to paper | [Process Reinforcement through Implicit Rewards](https://arxiv.org/abs/2502.01456) |
| GitHub | Link to code repository | [PRIME-RL/PRIME](https://github.com/PRIME-RL/PRIME) |
| Backbone Model | Base model architecture | Qwen2.5-Math-7B-Base |
| RL Algorithm | Reinforcement learning algorithm used | PPO/REINFORCE++/RLOO/GRPO + Online PRM |
| Training Dataset | Dataset information with size | [PRIME-RL/Eurus-2-RL-Data](https://huggingface.co/datasets/PRIME-RL/Eurus-2-RL-Data), 150K |
| Rollout Configuration | Sampling parameters | 256 prompts * 4 responses, Temperature = 0.6 |
| Reward Function | Reward mechanism details | Rule-based Rewards + Implicit Process Rewards |
| Policy Optimization | Optimization approach | PPO loss, without KL loss |
| Benchmark | Performance metrics | GPT-4o level on AIME 2024, MATH-500, etc. |
| Core Insights | Technical contribution (<30 words) | Implicit PRM efficiently addresses reward sparsity... |

Sources: [README.md:162-174](), [README.md:179-191](), [README.md:196-206]()

## Formatting Guidelines and Technical Details

When preparing your contribution, pay careful attention to the following technical formatting details:

```mermaid
flowchart TD
    subgraph "Project Entry ID Format"
        A["Project ID Components"]
        A --> B["Year: YYYY"]
        A --> C["Month & Day: MMDD"]
        A --> D["HTML Anchor: &lt;div id='project_latest'&gt;"]
    end
    
    subgraph "Project Entry Content"
        E["Content Requirements"]
        E --> F["1. Links to papers/repos"]
        E --> G["2. Technical parameters"]
        E --> H["3. HF model/dataset links"]
        E --> I["4. Concise insights"]
        E --> J["5. Benchmark metrics"]
    end
```

### HTML Anchors for Latest Projects

For the most recent projects in each category, include specific HTML anchors:
- Large Language Models: `<div id="llm_latest">2025.0x0x</div>`
- Multimodal Models: `<div id="vlm_latest">2025.0x0x</div>`
- Agentic Applications: `<div id="agent_latest">2025.0x0x</div>`

These anchors enable quick navigation to the latest entries via links at the beginning of the document.

Sources: [README.md:118](), [README.md:142](), [README.md:154]()

## Examples of Well-Formatted Entries

Below are examples of correctly formatted entries from each category that you can reference when preparing your contribution:

### Large Language Model Example (DeepSeek-R1)

```
| Project or Paper      | [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/pdf/2501.12948) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [deepseek-ai/DeepSeek-R1](https://github.com/deepseek-ai/DeepSeek-R1) |
| Backbone Model        | DeepSeek-V3-Base                                             |
| RL Algorithm          | GRPO                                                         |
| Training Dataset      | Unclear                                                      |
| Rollout Configuration | 4~64 samples for each prompt, temperature = 0.6              |
| Reward Function       | Rule-based Rewards                                           |
| Policy Optimization   | vanilla GRPO Loss                                            |
| Benchmark             | OpenAI-o1 level on AIME 2024, Codeforces, GPQA Diamond, MATH-500, MMLU, SWE-bench Verified. |
| Core Insights         | RL can boost LLMs' reasoning. DeepSeek - R1 series models prove effective, and distilling reasoning to small models works, while highlighting challenges in other methods. |
| Additional Notes      |                                                              |
```

### Multimodal Model Example (Open-R1-MultiModal)

```
| Project or Paper      | [EvolvingLMMs-Lab/open-r1-multimodal](https://github.com/EvolvingLMMs-Lab/open-r1-multimodal) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [EvolvingLMMs-Lab/open-r1-multimodal](https://github.com/EvolvingLMMs-Lab/open-r1-multimodal) |
| Backbone Model        | Qwen2-VL 2B/7B                                               |
| RL Algorithm          | GRPO                                                         |
| Training Dataset      | [multimodal-open-r1-8k-verified](https://huggingface.co/datasets/lmms-lab/multimodal-open-r1-8k-verified), 7.69K; |
| Rollout Configuration | 1 (prompts + images) * 8 responses; Temperature=0.9;         |
| Reward Function       | Rule-based Rewards (Choice, Format)                          |
| Policy Optimization   | PPO Loss                                                     |
| Benchmark             | MMMU:  <br />2B: +4.02% vs w./ reasoning, -4.48% vs base; <br />7B: 7.5% vs w./ reasoning, -1.2% vs base;  <br />Mathvista-mini:  <br />2B: +0.8% vs w./ reasoning, -2.2% vs base; <br />7B: -0.3% vs w./ reasoning, +3.5% vs base; |
| Core Insights         |                                                              |
| Additional Notes      |                                                              |
```

### Agentic Application Example (R1-Searcher)

```
| Project or Paper      | [R1-Searcher: Incentivizing the Search Capability in LLMs via Reinforcement Learning](https://arxiv.org/pdf/2503.05592) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [RUCAIBox/R1-Searcher](https://github.com/RUCAIBox/R1-Searcher) |
| Backbone Model        |  Qwen-2.5-7B-Base</br>Llama-3.1-8B-Instruct                                             |
| RL Algorithm          | REINFORCE++                                                         |
| Training Dataset      | [RAG-RL-Hotpotqa-with-2wiki](https://huggingface.co/datasets/XXsongLALA/RAG-RL-Hotpotqa-with-2wiki) & [HotpotQA](https://huggingface.co/datasets/BeIR/hotpotqa), 350 for Stage-1 Training, 8k for Stage-2 Training      |
| Rollout Configuration | 64 prompts * 16 responses; Temperature = 1.0;         |
| Reward Function       | Rule-based Rewards (Format Reward for Stage-1 Training and Format Reward and Anser Reward for Stage-2 Training);         |
| Policy Optimization   | REINFORCE++ without KL Penalty                            |
| Benchmark             | HotpotQA, 2WikiMultiHopQA, Musique,  Bamboogle |
| Core Insights         | The proposed R1-Searcher framework integrates RAG with RL, enabling the model to invoke an external search engine during the reasoning process. The framework demonstrates the ability to generalize from in-domain training datasets to out-of-domain test datasets, and can seamlessly switch to online search to obtain up-to-date information.   
```

Sources: [README.md:179-191](), [README.md:558-570](), [README.md:785-797]()

## Technical Component Documentation

When documenting technical components of an RL reasoning project, ensure you precisely capture the key technical elements that differentiate the approach:

| Component | Required Details | Example |
|-----------|-----------------|---------|
| RL Algorithm | Algorithm name and variants used | GRPO, PPO, REINFORCE++, RLOO |
| Backbone Model | Specific model name, size, and type | Qwen2.5-Math-7B-Base |
| Training Dataset | Dataset name, source, and size | [MATH](https://huggingface.co/datasets/EleutherAI/hendrycks_math), 8k |
| Rollout Configuration | Batch size, response count, temperature | 128 prompts * 8 responses; Temperature = 0.6 |
| Reward Function | Reward mechanism and components | Rule-based + Length Penalty + Repetition Penalty |
| Policy Optimization | Optimization method and parameters | PPO loss with 0.01 KL coefficient |

Sources: [README.md:161-174](), [README.md:229-243]()

## Submitting Your Contribution

Once you've prepared your entry following these guidelines, submit a Pull Request to the main repository. Ensure that:

1. Your entry is placed in the correct category section
2. The format strictly follows the template
3. All links are functional and correctly formatted
4. Technical details are accurate and precise
5. The core insights are concise and technically informative

Sources: [README.md:857-858]()

## Conclusion

Thank you for contributing to the Awesome RL Reasoning Recipes repository. By following these guidelines, you help maintain the quality and usefulness of this technical resource for researchers and practitioners in the field of reinforcement learning for reasoning.

Sources: [README.md:857-858]()