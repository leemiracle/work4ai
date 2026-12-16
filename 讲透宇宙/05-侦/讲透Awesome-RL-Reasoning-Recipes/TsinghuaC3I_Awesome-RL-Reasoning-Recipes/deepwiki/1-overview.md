<!-- source: DeepWiki mcp.deepwiki.com · repo TsinghuaC3I/Awesome-RL-Reasoning-Recipes · page 1 Overview · fetched 2026-11-19 -->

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

