<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 1 AWorld-RL Overview · fetched 2026-11-22 -->

# AWorld-RL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [LICENSE](LICENSE)
- [RAG-R1/LICENSE](RAG-R1/LICENSE)
- [RAG-R1/assets/RAG-R1-result.png](RAG-R1/assets/RAG-R1-result.png)
- [README.md](README.md)
- [assets/arxiv.png](assets/arxiv.png)
- [assets/aworld_logo.png](assets/aworld_logo.png)
- [assets/framework.png](assets/framework.png)
- [assets/xiaohongshu.png](assets/xiaohongshu.png)

</details>



The **AWorld-RL** repository is a comprehensive collection of cutting-edge agentic reinforcement learning (RL) algorithms developed by the **AWorld Team** [README.md:43-43](). It provides complete codebases, datasets, and model checkpoints for training and evaluating autonomous agents that learn through multi-turn interactions with dynamic environments [README.md:43-44]().

The primary goal of the repository is to enable agents to leverage environmental feedback for complex problem-solving across diverse domains, including multi-modal understanding, deep search, and multi-turn function calling [README.md:45-46]().

## System Architecture

AWorld-RL is organized into four major subsystems, each targeting a specific challenge in agentic learning. These subsystems share a common foundation in the [AWorld Framework](https://github.com/inclusionAI/AWorld) and often utilize the `verl` RL infrastructure for large-scale training.

### High-Level Subsystem Mapping
The following diagram bridges the conceptual goals of the project with the specific code directories and entities that implement them.

```mermaid
graph TD
    subgraph "AWorld-RL Repository"
        Root["AWorld-RL"]
        
        subgraph "Tool Use & Data Synthesis"
            FRMT["FunReason-MT"]
            ET["EnvTuning"]
        end
        
        subgraph "Deep Search"
            R1["RAG-R1"]
        end
        
        subgraph "Visual Grounding"
            V2P["V2P"]
        end
        
        subgraph "Evaluation"
            SW["StressWeb"]
        end
    end

    Root --> FRMT
    Root --> ET
    Root --> R1
    Root --> V2P
    Root --> SW

    FRMT -- "Synthesizes" --> MT_Data["Multi-Turn Training Data"]
    ET -- "Trains on" --> BFCL["BFCL Environment"]
    R1 -- "Incentivizes" --> MQ_Parallel["Multi-Query Parallelism"]
    V2P -- "Backbone" --> Qwen2VL["modeling_qwen25vl.py"]
    SW -- "Benchmarks" --> Adversarial["Adversarial Web Scenarios"]

    classDef code font-family:monospace;
    class Root,FRMT,ET,R1,V2P,SW,Qwen2VL code;
```
**Sources:** [README.md:100-112](), [README.md:43-47]()

---

## Major Subsystems

### 1. FunReason-MT: Multi-Turn Data Synthesis
**FunReason-MT** is a data synthesis framework designed to address bottlenecks in multi-turn **Function Calling (FC)** data generation [README.md:31-32](). It extends the original **FunReason** (which focused on automated data refinement and multiscale loss [README.md:39-40]()) into the multi-turn domain. It includes **HardGen**, a variant for generating hard failure samples to improve agent robustness [README.md:29-30]().

### 2. EnvTuning: Environment-Based RL
**EnvTuning** introduces a training paradigm where agents learn complex multi-turn tool use through direct environmental interaction rather than simple trajectory imitation [README.md:33-34](). It utilizes a simulated environment based on the Berkeley Function Call Leaderboard (BFCL) and a four-stage RL curriculum to achieve high performance with minimal training samples [README.md:33-34]().

### 3. RAG-R1: Reasoning-Incentivized Deep Search
**RAG-R1** is a deep search training framework that incentivizes LLMs to perform parallel multi-query searches and complex reasoning [README.md:37-38](). It uses a tag-based reasoning protocol (e.g., `<think>`, `<search>`, `<answer>`) to structure the agent's internal thought process during retrieval-augmented generation.

### 4. V2P: Visual GUI Grounding
**V2P** (Valley-to-Peak) provides a training method for multi-modal models to perform coordinate-free visual GUI grounding [README.md:35-36](). By shifting from background suppression to center peaking, it enables robust "human-like" interaction with graphical interfaces.

### 5. StressWeb: Adversarial Benchmarking
**StressWeb** is a benchmark for evaluating the resilience of web agents under adversarial conditions, such as layout chaos, popup interference, and semantic conflicts.

---

## Repository Integration

The subsystems are linked through shared infrastructure and data flows. The following diagram illustrates how the `Code Entity Space` (files and modules) supports the `Natural Language Space` (subsystem goals).

```mermaid
graph LR
    subgraph "Training Infrastructure"
        Verl["verl (Submodule)"]
        Ray["Ray Cluster"]
    end

    subgraph "Tool Use Pipeline"
        direction TB
        Synthesis["FunReason-MT Pipeline"]
        Training["EnvTuning / GRPO"]
        Synthesis -->|"Training Samples"| Training
    end

    subgraph "Reasoning & Vision"
        direction TB
        RAG["RAG-R1 / PPO"]
        Vision["V2P / VisionHead"]
    end

    Verl --> Training
    Verl --> RAG
    Ray --> Verl

    Training -.->|"Evaluated by"| StressWeb["StressWeb Benchmark"]
    Vision -.->|"Evaluated by"| ScreenSpot["ScreenSpot Evaluation"]

    classDef code font-family:monospace;
    class Verl,Ray,Synthesis,Training,RAG,Vision,StressWeb,ScreenSpot code;
```
**Sources:** [README.md:43-47](), [README.md:100-112]()

---

## Wiki Navigation

To dive deeper into specific components of the AWorld-RL repository, please refer to the following child pages:

*   **[Repository Structure and Getting Started](#1.1)**: Explains the top-level directory layout, git submodules, and environment setup.
*   **[Core Concepts and Shared Terminology](#1.2)**: Defines Agentic Learning, RL vs SFT, and the multi-turn interaction framework used across the project.

For detailed documentation on specific subsystems, see the dedicated sections for **FunReason-MT**, **EnvTuning**, **RAG-R1**, **V2P**, and **StressWeb** in the sidebar.

**Sources:** [README.md:43-47](), [README.md:98-112]()

---

