# Page: AWorld-RL Overview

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

# Page: Repository Structure and Getting Started

# Repository Structure and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [RAG-R1/.gitignore](RAG-R1/.gitignore)
- [README.md](README.md)

</details>



This page provides a technical overview of the AWorld-RL repository layout, its core subsystems, and instructions for setting up the development environment. AWorld-RL is a collection of agentic reinforcement learning algorithms built upon the AWorld Framework, focusing on multi-turn interactions with dynamic environments [README.md:41-47]().

## Repository Layout

The repository is organized into five major functional subsystems, each corresponding to a specific research project and methodology.

### Top-Level Directory Structure

| Directory | Subsystem / Project | Description |
|:---|:---|:---|
| `FunReason-MT/` | **FunReason-MT** | Pipeline for multi-turn function-calling data synthesis [README.md:51-65](). |
| `EnvTuning/` | **EnvTuning** | RL training framework for tool-use agents using environmental feedback [README.md:67-75](). |
| `RAG-R1/` | **RAG-R1** | Deepsearch training framework for multi-query parallel reasoning [README.md:84-90](). |
| `V2P/` | **V2P** | Multi-modal GUI grounding using Gaussian heatmap peaking [README.md:76-83](). |
| `StressWeb/` | **StressWeb** | Adversarial benchmark for web agents (included in the broader AWorld suite) [README.md:107-107](). |
| `assets/` | **Shared Assets** | Project logos, framework diagrams, and static documentation resources [README.md:4-47](). |

**Sources:** [README.md:41-107]()

### Dependency Management and Submodules

The repository utilizes git submodules to integrate external RL infrastructure, specifically the `verl` library for large-scale RL training.

*   **verl Submodule**: Located at `EnvTuning/verl`. This is a fork of the `verl` framework optimized for the Environment Tuning paradigm [.gitmodules:1-3]().

**Sources:** [.gitmodules:1-4]()

## Data Flow and Subsystem Associations

The following diagram maps the high-level research concepts to their specific implementation directories and key entities within the codebase.

### Concept to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-Turn Tool Use"]
        B["Visual GUI Grounding"]
        C["Deep Search & Reasoning"]
        D["Adversarial Web Testing"]
    end

    subgraph "Code Entity Space (Directories)"
        A --> E["/EnvTuning"]
        A --> F["/FunReason-MT"]
        B --> G["/V2P"]
        C --> H["/RAG-R1"]
        D --> I["/StressWeb"]
    end

    subgraph "Key Infrastructure"
        E --> J["verl submodule"]
        H --> K["FAISS Index / Flask Server"]
        G --> L["Qwen2VL Backbone"]
    end
```
**Sources:** [README.md:49-110](), [.gitmodules:1-4]()

## Development Environment Setup

Each subsystem contains its own specific environment requirements (e.g., vision models for V2P, search servers for RAG-R1). However, the general setup follows a standard pattern.

### 1. Cloning the Repository
Since the project relies on the `verl` framework for RL training, you must clone with submodules:
```bash
git clone --recursive https://github.com/inclusionAI/AWorld-RL.git
cd AWorld-RL
```

### 2. Global Exclusions
The repository includes a `.gitignore` that prevents common build artifacts, virtual environments, and large data files from being tracked [.gitignore:1-101]().
*   **Python Artifacts**: `__pycache__`, `*.pyc`, `.venv` [.gitignore:2-26]()
*   **Data Formats**: `*.npy`, `*.csv`, `*.dat`, `*.xlsx` [.gitignore:58-94]()
*   **Media**: `*.mp4`, `*.webm`, `*.wav` [.gitignore:85-101]()

### 3. Subsystem-Specific Initialization
While shared concepts exist, the environments are often isolated due to conflicting dependencies (e.g., specific CUDA versions for V2P vision heads vs. RL training).

#### EnvTuning (Reinforcement Learning)
Requires the installation of the `verl` submodule dependencies located in `EnvTuning/verl`.
**Sources:** [.gitmodules:1-4]()

#### RAG-R1 (Deep Search)
Requires setting up a retrieval server. Key components include:
*   **Search Server**: `RAG-R1/start_retrieval.py`
*   **Indexing**: `RAG-R1/build_corpus_index.py`

#### V2P (Visual Grounding)
Requires specialized vision backbones and training scripts:
*   **Backbone**: `V2P/modeling_qwen25vl.py`
*   **Trainer**: `V2P/trainer.py`

## System Interaction Diagram

The following diagram illustrates how the various code entities across subsystems interact with external resources and shared infrastructure.

### System Interaction and Execution Flow
```mermaid
flowchart LR
    subgraph "Training Infrastructure"
        VERL["EnvTuning/verl (RL Framework)"]
        DS["DeepSpeed ZeRO-3 (V2P/zero3.json)"]
    end

    subgraph "Data Synthesis"
        FRMT["FunReason-MT Pipeline"]
        SFT_DATA["SFT_train_data.json"]
    end

    subgraph "Execution & Evaluation"
        ENV["BFCL Environment (EnvTuning)"]
        SW["StressWeb Runner"]
        RS["RAG-R1 Retrieval Server"]
    end

    FRMT -- "Generates Trajectories" --> SFT_DATA
    SFT_DATA -- "Warmup" --> VERL
    VERL -- "Action Execution" --> ENV
    ENV -- "Reward Signal" --> VERL
    RS -- "Context Retrieval" --> VERL
```
**Sources:** [README.md:43-47](), [.gitmodules:1-4](), [.gitignore:1-101]()

## Key Files Summary

| File Path | Role |
|:---|:---|
| `README.md` | Entry point for project descriptions and publication links [README.md:1-110](). |
| `.gitmodules` | Defines the connection to the `verl` RL library [.gitmodules:1-4](). |
| `.gitignore` | Manages exclusions for large datasets and local environments [.gitignore:1-101](). |

**Sources:** [README.md:1-110](), [.gitmodules:1-4](), [.gitignore:1-101]()

---

# Page: Core Concepts and Shared Terminology

# Core Concepts and Shared Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/README.md](EnvTuning/README.md)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [README.md](README.md)

</details>



This page defines the cross-cutting technical concepts and shared terminology used across the AWorld-RL repository. AWorld-RL is a collection of agentic reinforcement learning (RL) algorithms designed to enable autonomous agents to solve complex, multi-turn problems through environmental interaction [README.md:41-47]().

## 1. Agentic Learning and Framework

**Agentic Learning** in this repository refers to the paradigm where Large Language Models (LLMs) are trained not just as static text predictors, but as active agents capable of reasoning, using tools, and adapting based on feedback from a dynamic environment [README.md:43-45]().

### The AWorld Framework
The **AWorld Framework** provides the underlying infrastructure for these agents. It bridges the gap between high-level reasoning and low-level environmental execution.
*   **Interaction Loop**: The system facilitates a loop where the agent generates an action (e.g., a function call or search query), the environment executes it, and the result is fed back to the agent for the next turn [EnvTuning/README.md:47-52]().
*   **Multi-turn Interactions**: Unlike single-prompt completion, AWorld-RL focuses on long-horizon tasks where the final goal requires multiple steps of reasoning and action [README.md:31-34]().

### Natural Language Space to Code Entity Space
The following diagram illustrates how abstract agentic concepts map to specific code implementations within the AWorld-RL ecosystem.

**Diagram: Conceptual Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agentic Reasoning"]
        B["Environmental Feedback"]
        C["Tool Use/Function Calling"]
    end

    subgraph "Code Entity Space"
        A --> D["<think> tags in RAG-R1"]
        D --- D1["RAG-R1/data/SFT/SFT_train_data.json"]
        
        B --> E["ExecutionManager"]
        E --- E1["EnvTuning/interaction/execution_manager.py"]
        
        C --> F["<search> or call()"]
        F --- F1["RAG-R1/rag_r1/llm_agent/generation.py"]
    end

    subgraph "Infrastructure"
        G["verl RL Library"]
        G --- G1["verl/ (Submodule)"]
    end
```
Sources: [README.md:47-49](), [RAG-R1/data/SFT/SFT_train_data.json:1-10](), [EnvTuning/README.md:97-103]()

---

## 2. RL vs. SFT in Agentic Tasks

AWorld-RL distinguishes between Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) to solve specific agentic bottlenecks.

| Concept | Definition in AWorld-RL | Primary Use Case |
| :--- | :--- | :--- |
| **SFT (Supervised Fine-Tuning)** | Training on fixed "gold" trajectories of reasoning and actions. | Bootstrapping format understanding and basic syntax (e.g., Phase III of FunReason-MT) [README.md:25-31](). |
| **RL (Reinforcement Learning)** | Training via environmental rewards (e.g., PPO, GRPO) to explore and correct errors. | Overcoming SFT overfitting and learning from "almost correct" failures (EnvTuning) [EnvTuning/README.md:38-40](). |

### The "Cold-Start" Problem
Standard RL methods often suffer from "cold-start" instability in complex tool-use tasks. AWorld-RL addresses this using a **Four-stage Curriculum** that transitions from syntax alignment to complex real-world interactions [EnvTuning/README.md:49-52]().

---

## 3. Function Calling and Multi-turn Logic

**Function Calling** (or Tool Use) is the primary mechanism for agents to affect the external world.

*   **Syntax and Convention**: Agents must learn specific calling formats (e.g., JSON or specialized tags).
*   **Actionable Augmentation**: Instead of binary "Success/Failure" rewards, the environment provides "hints" (e.g., missing parameters) that are used as learning signals [EnvTuning/README.md:50-51]().
*   **Multi-turn Parallelism**: In RAG-R1, the agent can issue multiple search queries simultaneously (`multi-query parallelism`) to reduce latency and improve robustness [RAG-R1/README.md:19-21]().

**Diagram: Multi-Turn Interaction Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "LLM Agent (Policy)"
    participant Env as "InteractionEngine / Env"
    participant Reward as "ScoreCalculator"

    Note over Agent: Generates <think> + Action
    Agent->>Env: Send Action (e.g., call_api)
    Note over Env: ExecutionManager parses call
    Env-->>Agent: Return ExecutionResult (Observation)
    Env->>Reward: Calculate Progress Reward
    Reward-->>Agent: Return Reward Signal (for RL)
    Note over Agent: Next Turn based on Observation
```
Sources: [EnvTuning/README.md:47-56](), [RAG-R1/README.md:28-29]()

---

## 4. Shared Infrastructure: verl

Most RL training in this repository is powered by the **verl** framework (a submodule).

*   **Integration**: The repository uses an adapted version of `verl` [EnvTuning/README.md:97-103]().
*   **Key Algorithms**:
    *   **PPO (Proximal Policy Optimization)**: Used in RAG-R1 for reasoning and search alignment [RAG-R1/README.md:81-82]().
    *   **GRPO (Group Relative Policy Optimization)**: Used in EnvTuning to enable agents to learn from environmental feedback without a separate value model [EnvTuning/README.md:38-40]().
*   **Data Format**: Training data is typically stored in Parquet or JSON formats compatible with `verl` entry points, including `prompt`, `ability`, and `reward_model` fields [EnvTuning/README.md:130-150]().

### Dependencies
Shared technical requirements across subsystems include:
*   `torch==2.4.0` [RAG-R1/requirements.txt:11]()
*   `transformers==4.47.1` [RAG-R1/requirements.txt:13]()
*   `vllm==0.6.3` (for efficient rollout generation) [RAG-R1/requirements.txt:14]()
*   `ray` (for distributed RL training) [RAG-R1/requirements.txt:10]()

Sources: [RAG-R1/requirements.txt:1-21](), [EnvTuning/README.md:93-118]()

---

# Page: FunReason-MT: Multi-Turn Tool-Use Data Synthesis

# FunReason-MT: Multi-Turn Tool-Use Data Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/assets/introduction.png](EnvTuning/assets/introduction.png)
- [EnvTuning/assets/pipeline.png](EnvTuning/assets/pipeline.png)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [FunReason/assets/Fun_per.png](FunReason/assets/Fun_per.png)
- [FunReason/assets/Fun_pipline.png](FunReason/assets/Fun_pipline.png)
- [README.md](README.md)

</details>



FunReason-MT is a specialized data synthesis framework designed to address the scarcity of high-quality, multi-turn function-calling (FC) data for training Large Language Models (LLMs). While traditional single-turn tool-use data is abundant, real-world agentic tasks often require complex reasoning across multiple interactions, error recovery, and handling inter-dependent API calls [README.md:31-32]().

The framework extends the original **FunReason** (Automated Data Refinement and Self-Refinement Multiscale Loss) [README.md:39-40]() by introducing a multi-phase pipeline that synthesizes trajectories involving sophisticated tool logic and hard failure cases.

## High-Level Synthesis Pipeline

FunReason-MT operates as a structured pipeline that bridges abstract API definitions with concrete, executable multi-turn dialogues. It transforms static environment configurations into dynamic training samples.

### Natural Language to Code Entity Mapping
The following diagram illustrates how the synthesis process bridges user-facing natural language goals with the underlying code entities used in the `AWorld-RL` framework.

**Diagram: Pipeline Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Intent (Hard Query)"]
        Thought["Reasoning Chain (Chain-of-Thought)"]
    end

    subgraph "Code Entity Space"
        DirectedSampler["Directed Sampler (Phase I)"]
        ToolingAgent["Tooling Agent (Phase II)"]
        QueryingAgent["Querying Agent (Phase II)"]
        EnvAPI["Environment API Graph"]
        
        subgraph "AWorld Framework Components"
            BFCL_Env["BFCL Simulated Environment"]
            ExecutionManager["ExecutionManager"]
        end
    end

    UserGoal -.-> QueryingAgent
    EnvAPI --> DirectedSampler
    DirectedSampler --> ToolingAgent
    ToolingAgent --> BFCL_Env
    QueryingAgent --> Thought
    Thought --> ExecutionManager
```
**Sources:** [README.md:43-47](), [FunReason-MT/pipeline.png]()

---

## Key Components

### 2.1 FunReason-MT Pipeline Phases
The synthesis process is divided into three distinct phases to ensure diversity and technical correctness:

1.  **Phase I: Environment-API Graph Interactions**: Utilizes a **Directed Sampler** to navigate the dependencies between different APIs, ensuring that generated tasks require sequences of calls (e.g., fetching a user ID before updating a profile).
2.  **Phase II: Advanced Tool and Hard Query Synthesis**: Employs a **Tooling Agent** to generate complex API schemas and a **Querying Agent** to formulate "Hard Queries"—requests that are intentionally ambiguous or require specific error handling.
3.  **Phase III: Guided Iterative Chain**: Uses **Reasoning** and **Critiquing Agents** to refine the interaction trajectories, ensuring the agent's logic matches the environment's feedback.

For details, see [FunReason-MT Pipeline Phases](#2.1).

### 2.2 FunReason Baseline and HardGen Extension
FunReason-MT is built upon the foundational **FunReason** framework, which introduced **Self-Refinement Multiscale Loss** to improve function-calling precision [README.md:91-93](). 

The **HardGen** extension specifically focuses on "From Failure to Mastery," generating hard failure samples where the model must recover from incorrect API outputs or invalid parameters [README.md:29-30](). This data is critical for training agents that do not hallucinate when an API call fails.

For details, see [FunReason Baseline and HardGen Extension](#2.2).

---

## Technical Overview: Data Flow
The following diagram maps the internal logic of the synthesis pipeline to the repository's architecture.

**Diagram: FunReason-MT Data Flow**
```mermaid
graph LR
    Config["API Definitions (JSON/YAML)"] --> P1["Phase I: DirectedSampler"]
    P1 --> P2["Phase II: Tooling/Querying Agents"]
    P2 --> P3["Phase III: Reasoning/Critiquing Loop"]
    
    subgraph "Refinement Engine"
        P3 --> Check["BFCL Multi-turn Checker"]
        Check -- "Fail" --> P3
    end
    
    Check -- "Success" --> FinalData["Final SFT/RL Dataset"]
    FinalData --> Training["EnvTuning Stage 1-3"]
```
**Sources:** [README.md:51-65](), [FunReason-MT/pipeline.png](), [EnvTuning/assets/pipeline.png]()

### Comparison of Frameworks
| Feature | FunReason (Original) | FunReason-MT | HardGen Extension |
| :--- | :--- | :--- | :--- |
| **Turn Count** | Single-turn | Multi-turn | Multi-turn |
| **Core Tech** | Self-Refinement Loss | 3-Phase Pipeline | Failure Injection |
| **Primary Goal** | FC Accuracy | Trajectory Complexity | Robustness/Recovery |
| **Environment** | Static | Simulated (BFCL) | Adversarial |

**Sources:** [README.md:10-15](), [README.md:31-33](), [README.md:39-40]()

---

# Page: FunReason-MT Pipeline Phases

# FunReason-MT Pipeline Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/assets/introduction.png](EnvTuning/assets/introduction.png)
- [EnvTuning/assets/pipeline.png](EnvTuning/assets/pipeline.png)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [FunReason/assets/Fun_per.png](FunReason/assets/Fun_per.png)
- [FunReason/assets/Fun_pipline.png](FunReason/assets/Fun_pipline.png)
- [README.md](README.md)

</details>



FunReason-MT is a three-phase synthesis pipeline designed to generate high-quality, multi-turn function-calling data. It addresses the limitations of single-turn datasets by simulating complex environment-agent interactions, synthesizing advanced tools and hard queries, and refining the resulting trajectories through iterative reasoning and critiquing.

## Pipeline Architecture Overview

The pipeline transitions from raw API definitions to complex, multi-turn reasoning trajectories. This process bridges the gap between "Natural Language Space" (user intents and reasoning) and "Code Entity Space" (API schemas and execution results).

### Data Flow and System Components

The following diagram illustrates the interaction between the different agents and the environment across the three phases.

**Diagram: FunReason-MT Pipeline Flow**
```mermaid
graph TD
    subgraph "Phase I: Environment Initialization"
        A["API Graph Construction"] --> B["Directed Sampler"]
        B --> C["Environment Context"]
    end

    subgraph "Phase II: Synthesis"
        C --> D["Tooling Agent"]
        D --> E["Querying Agent"]
        E --> F["Hard Query Synthesis"]
    end

    subgraph "Phase III: Refinement"
        F --> G["Reasoning Agent"]
        G --> H["Execution Manager"]
        H --> I["Critiquing Agent"]
        I -- "Failure/Feedback" --> G
        I -- "Success" --> J["Final Multi-Turn Sample"]
    end

    subgraph "Code Entities"
        H --- K["GorillaFileSystem"]
        H --- L["VehicleControlAPI"]
        H --- M["TradingBot"]
    end
```
**Sources:** [README.md:31-32](), [README.md:47-48](), [FunReason-MT/pipeline.png:1-10]()

---

## Phase I: Environment-API Graph Interactions

Phase I focuses on creating a structured foundation for multi-turn interactions. Instead of selecting tools at random, FunReason-MT utilizes a **Directed Sampler** to navigate an **API Graph**.

### Implementation Details
1.  **API Graph Construction**: APIs are modeled as nodes, with edges representing potential logical dependencies (e.g., the output of `get_user_id` is a required input for `get_user_balance`).
2.  **Directed Sampler**: This component selects a cluster of related APIs to ensure that the generated scenarios are cohesive and require multiple steps to solve.
3.  **Environment Setup**: The system initializes the state for simulated environments, such as the `GorillaFileSystem` or `TravelAPI`, providing a sandbox for subsequent phases.

**Sources:** [README.md:106-110](), [EnvTuning/assets/pipeline.png:1-10]()

---

## Phase II: Advanced Tool and Hard Query Synthesis

This phase elevates the complexity of the data by introducing the **Tooling Agent** and the **Querying Agent**.

### Key Agents and Functions
*   **Tooling Agent**: Responsible for synthesizing "Advanced Tools." It takes existing API schemas and generates complex documentation or constraints that require the model to perform deeper reasoning (e.g., adding temporal constraints or nested parameter dependencies).
*   **Querying Agent**: Generates "Hard Queries." These are user prompts that do not have a one-to-one mapping to a single tool. They might involve:
    *   **Ambiguity**: Requiring a clarifying turn.
    *   **Multi-step logic**: Requiring the composition of 3+ tools.
    *   **Constraint satisfaction**: Specific conditions that must be met during execution.

### Mapping to Code Entities
The synthesis process creates data structures that directly interact with the simulators defined in the `EnvTuning` subsystem.

**Diagram: Synthesis to Simulator Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        QA["Querying Agent"] -- "Generates" --> HQ["Hard Query"]
        TA["Tooling Agent"] -- "Generates" --> AD["API Documentation"]
    end

    subgraph "Code Entity Space"
        HQ -- "Triggers" --> EM["ExecutionManager"]
        AD -- "Configures" --> PS["PostingAPI"]
        AD -- "Configures" --> TA2["TravelAPI"]
        EM -- "Calls" --> PS
        EM -- "Calls" --> TA2
    end
```
**Sources:** [README.md:59-65](), [EnvTuning/assets/introduction.png:1-10]()

---

## Phase III: Guided Iterative Chain

The final phase transforms the queries and tools into a complete, verified trajectory using an iterative loop between a **Reasoning Agent** and a **Critiquing Agent**.

### The Iterative Loop
1.  **Reasoning Agent**: Generates the thought process (`<think>`) and the corresponding function call.
2.  **Execution**: The call is processed by the `ExecutionManager`, which returns a real or simulated response from the environment.
3.  **Critiquing Agent**: Evaluates the turn. If the tool call failed or the reasoning was flawed, the Critiquing Agent provides specific feedback.
4.  **Self-Refinement**: The Reasoning Agent uses the feedback to correct the trajectory in the next iteration. This process continues until a successful "Answer" is reached or a maximum turn limit is hit.

### Data Models and State
During this phase, the system maintains an `InstanceState` to track the conversation history and the environment's internal variables.

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| **Reasoning Agent** | Generates thoughts and tool calls | `FunReason-MT` Pipeline |
| **Critiquing Agent** | Validates logic and output | `FunReason-MT` Pipeline |
| **TurnManager** | Handles multi-turn flow | `EnvTuning/interaction` |
| **ScoreCalculator** | Provides progress rewards | `EnvTuning/interaction` |

**Sources:** [README.md:14-15](), [README.md:43-45](), [FunReason/assets/Fun_pipline.png:1-10]()

---

## Comparison with FunReason Baseline

While the original FunReason focused on single-turn refinement and multiscale loss, FunReason-MT extends this to the multi-turn domain.

*   **FunReason**: Automated data refinement for single-turn FC. [README.md:39-40]()
*   **FunReason-MT**: Adds environment state, multi-agent critiquing, and complex dependency graphs. [README.md:31-32]()
*   **HardGen Extension**: A specific variant of the MT pipeline designed to generate "Hard Samples" where agents are likely to fail, specifically to improve robustness through RL. [README.md:29-30]()

**Sources:** [README.md:10-15](), [FunReason/assets/Fun_per.png:1-10]()

---

# Page: FunReason Baseline and HardGen Extension

# FunReason Baseline and HardGen Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/assets/introduction.png](EnvTuning/assets/introduction.png)
- [EnvTuning/assets/pipeline.png](EnvTuning/assets/pipeline.png)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [FunReason/assets/Fun_per.png](FunReason/assets/Fun_per.png)
- [FunReason/assets/Fun_pipline.png](FunReason/assets/Fun_pipline.png)
- [README.md](README.md)

</details>



This page details the **FunReason** framework, which introduces the Self-Refinement Multiscale Loss for function calling, and its subsequent extensions: **FunReason-MT** for multi-turn interactions and **HardGen** for generating adversarial hard-failure samples.

## 1. FunReason: Self-Refinement Multiscale Loss
The original FunReason framework addresses the gap between reasoning and action in function-calling tasks. It introduces a **Self-Refinement Multiscale Loss** approach and an automated data refinement strategy to improve LLM tool-use performance [README.md:39-40]().

### Technical Implementation
FunReason focuses on refining the alignment between natural language queries and the corresponding code entities (API calls). By utilizing multiscale loss, the model is trained to minimize errors at both the token level and the logical block level (e.g., parameter extraction vs. function selection).

**Sources:** [README.md:91-97]()

---

## 2. FunReason-MT: Multi-Turn Extension
**FunReason-MT** extends the baseline to handle real-world, multi-turn scenarios where an agent must maintain state and adapt to environmental feedback over several interaction cycles [README.md:31-32]().

### Pipeline Architecture
The FunReason-MT pipeline is structured into three distinct phases to synthesize high-quality training data:

| Phase | Name | Description |
| :--- | :--- | :--- |
| **Phase I** | Environment-API Graph Interactions | Uses a **Directed Sampler** to explore the API graph and generate initial interaction traces. |
| **Phase II** | Advanced Tool and Hard Query Synthesis | Employs **Tooling** and **Querying Agents** to create complex scenarios. |
| **Phase III** | Guided Iterative Chain | Uses **Reasoning** and **Critiquing Agents** to refine the multi-turn trajectories. |

**Sources:** [README.md:59-66](), [FunReason-MT/pipeline.png:1-27]()

### Data Flow: From Query to Multi-Turn Execution
The following diagram illustrates how FunReason-MT bridges the gap between natural language user intent and the execution of code entities across multiple turns.

**FunReason-MT Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (Natural Language)"]
        ReasoningChain["<think> Reasoning Chain"]
        Critique["Critiquing Agent Feedback"]
    end

    subgraph "Code Entity Space"
        API_Graph["API Definition Graph"]
        DirectedSampler["Directed Sampler (Phase I)"]
        ToolingAgent["Tooling Agent (Phase II)"]
        ExecutionManager["ExecutionManager (EnvTuning Integration)"]
    end

    UserQuery --> DirectedSampler
    API_Graph --> DirectedSampler
    DirectedSampler --> ReasoningChain
    ReasoningChain --> ToolingAgent
    ToolingAgent --> ExecutionManager
    ExecutionManager --> Critique
    Critique --> ReasoningChain
```
**Sources:** [README.md:31-32](), [FunReason-MT/pipeline.png:1-27]()

---

## 3. HardGen: Generating Hard Failure Samples
**HardGen** is an extension of FunReason-MT specifically designed to improve agent robustness by generating "hard" samples—scenarios where the agent is likely to fail or where the environment provides ambiguous feedback [README.md:29-30]().

### Core Mechanism
HardGen focuses on the transition "From Failure to Mastery" [README.md:51](). It identifies edge cases in tool use, such as:
1. **Parameter Ambiguity:** Queries that could map to multiple API parameters.
2. **State Dependencies:** Function calls that fail because a prerequisite action was not taken in a previous turn.
3. **Environmental Constraints:** Injecting simulated failures (similar to StressWeb perturbations) to force the agent to reason through error recovery.

### Data Synthesis for HardGen
HardGen utilizes the same underlying agents as FunReason-MT (Reasoning, Critiquing, and Tooling) but modifies the prompt objectives to prioritize the generation of adversarial trajectories.

**HardGen Adversarial Loop**
```mermaid
graph LR
    subgraph "HardGen Synthesis"
        Target["Target API Entity"]
        FailureSampler["Adversarial Query Sampler"]
        AgentResponse["Agent Function Call"]
        HardnessScore["Hardness Evaluator"]
    end

    Target --> FailureSampler
    FailureSampler --> AgentResponse
    AgentResponse --> HardnessScore
    HardnessScore -- "If Low Hardness" --> FailureSampler
    HardnessScore -- "If High Hardness" --> FinalDataset["HardGen Dataset"]
```
**Sources:** [README.md:51-58](), [README.md:10-15]()

---

## 4. Comparison of Frameworks

| Feature | FunReason (Baseline) | FunReason-MT | HardGen Extension |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | Function Calling Accuracy | Multi-Turn Consistency | Adversarial Robustness |
| **Key Innovation** | Multiscale Loss | 3-Phase Synthesis Pipeline | Hard Failure Sampling |
| **Interaction** | Single Turn | Multi-Turn | Multi-Turn (Adversarial) |
| **Feedback Loop** | Self-Refinement | Critiquing Agent | Hardness Evaluation |

**Sources:** [README.md:29-40](), [README.md:51-66]()

---

# Page: EnvTuning: Environment-Based RL Training for Tool Use

# EnvTuning: Environment-Based RL Training for Tool Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/README.md](EnvTuning/README.md)
- [EnvTuning/assets/OOD_results.png](EnvTuning/assets/OOD_results.png)
- [EnvTuning/assets/ablation_results.png](EnvTuning/assets/ablation_results.png)
- [EnvTuning/assets/main_results.png](EnvTuning/assets/main_results.png)
- [EnvTuning/assets/single_stage_stage.png](EnvTuning/assets/single_stage_stage.png)

</details>



The **EnvTuning** subsystem is a novel training paradigm designed to enhance the multi-turn tool-use capabilities of Large Language Models (LLMs). Unlike standard Supervised Fine-Tuning (SFT) which often leads to overfitting on synthetic trajectories, EnvTuning focuses on **learning through environmental interaction**. By converting execution failures into actionable guidance and using fine-grained progress rewards, it enables agents to achieve significant performance gains (e.g., Qwen2.5-7B improving from 7.0% to 36.9% on BFCL V3) with as few as 400 training samples [EnvTuning/README.md:24-61]().

## Motivation and Core Methodology

EnvTuning addresses three primary bottlenecks in agent training: the scarcity of high-quality multi-turn data, SFT overfitting, and the cold-start instability of Reinforcement Learning (RL) [EnvTuning/README.md:40-41](). 

The framework is built upon three pillars:
1.  **Actionable Environment Augmentation**: Ambiguous system failures (e.g., "Invalid input") are transformed into correctable hints (e.g., "Missing parameter 'location'"), turning errors into learning signals [EnvTuning/README.md:50-51]().
2.  **Fine-Grained Progress Rewards**: Instead of sparse binary rewards at the end of a trajectory, the system provides dense feedback per turn based on execution outcomes [EnvTuning/README.md:51-52]().
3.  **Four-Stage Curriculum**: A staged training approach that transitions the model from basic syntax mastery to complex real-world alignment [EnvTuning/README.md:49-50]().

### System Architecture: RL Training Loop

The following diagram illustrates how the natural language reasoning space bridges into the code execution space through the interaction engine.

**Figure 1: EnvTuning Training Loop and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Policy)"
        A["Model Policy (Actor)"] -- "Generates Thought + Tool Call" --> B["ResponseHandler"]
    end

    subgraph "Interaction Engine (Code Entity Space)"
        B -- "Parses Call" --> C["ExecutionManager"]
        C -- "Invokes" --> D["API Simulators (BFCL)"]
        D -- "Returns ExecutionResult" --> E["TurnManager"]
        E -- "Updates" --> F["InstanceState"]
    end

    subgraph "Reward System"
        F -- "Calculates" --> G["ScoreCalculator"]
        G -- "Returns dense reward" --> H["verl/GRPO Trainer"]
    end

    H -- "Updates Weights" --> A
    
    %% Code Citations
    style C stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [EnvTuning/README.md:40-56](), [EnvTuning/interaction/execution_manager.py:1-20](), [EnvTuning/interaction/score_calculator.py:1-15]()

---

## Subsystem Components

### 1. BFCL Simulated Environment
The environment is based on the Berkeley Function Call Leaderboard (BFCL). It includes a suite of API simulators covering domains such as `GorillaFileSystem`, `VehicleControlAPI`, `TradingBot`, and `TravelAPI`. These simulators provide the ground truth for execution and allow for "Actionable Augmentation" where the environment provides feedback on incorrect tool calls.

For details, see **[BFCL Simulated Environment and API Simulators](#3.1)**.

### 2. Interaction Engine and Reward System
The interaction engine manages the stateful conversation between the LLM and the tools. 
*   **`ExecutionManager`**: Handles the parsing and execution of function calls [EnvTuning/interaction/execution_manager.py:1-20]().
*   **`TurnManager`**: Manages the multi-turn flow and maintains the `InstanceState` [EnvTuning/interaction/turn_manager.py:1-15]().
*   **`ScoreCalculator`**: Implements the progress reward logic, rewarding models for correct syntax, correct parameter usage, and reaching the final goal [EnvTuning/interaction/score_calculator.py:1-15]().

For details, see **[Interaction Engine and Reward System](#3.2)**.

### 3. Four-Stage Training Curriculum
Training is orchestrated using the **verl** framework with **GRPO** (Group Relative Policy Optimization). The curriculum prevents training collapse by gradually increasing task complexity:
1.  **Stage 1**: Format and Syntax (Basic calling conventions).
2.  **Stage 2**: Single-turn execution and basic multi-turn.
3.  **Stage 3**: Complex multi-turn scenarios with dependencies.
4.  **Stage 4**: Alignment under realistic evaluation conditions.

For details, see **[Training Scripts and Configuration (Four-Stage Curriculum)](#3.3)**.

---

## Training Workflow: From Data to Policy

The workflow transitions from raw JSON/Parquet data entries into the RL environment where the model is optimized.

**Figure 2: Data Flow and Component Interaction**
```mermaid
graph LR
    subgraph "Data Preparation"
        DS[("verl_entry (JSON/Parquet)")]
    end

    subgraph "verl RL Framework"
        GRPO["GRPO Trainer"]
        Rollout["Rollout Worker"]
    end

    subgraph "EnvTuning Interaction Package"
        EM["ExecutionManager"]
        SC["ScoreCalculator"]
        GT["Ground Truth Checker"]
    end

    DS -->|Prompts| Rollout
    Rollout -->|Generated Trajectory| EM
    EM -->|Execution Results| SC
    SC -->|Turn-level Rewards| GRPO
    GRPO -->|Policy Update| Rollout

    %% Link to code entities
    click EM "[EnvTuning/interaction/execution_manager.py]()"
    click SC "[EnvTuning/interaction/score_calculator.py]()"
```
**Sources:** [EnvTuning/README.md:133-152](), [EnvTuning/interaction/data_models.py:1-30]()

## Evaluation and Results
EnvTuning demonstrates strong **Out-of-Distribution (OOD)** generalization. Models trained on BFCL V3 show significant improvements on BFCL V4 and ACEBench, indicating that the model learns robust tool-use logic rather than memorizing trajectories [EnvTuning/README.md:68-73]().

For details, see **[EnvTuning Evaluation and Results](#3.4)**.

---
**Next Steps:**
* To set up the training environment, refer to the [Quick Start guide in the README](EnvTuning/README.md:91-118).
* To understand the specific API simulators used, see [BFCL Simulated Environment and API Simulators](#3.1).

---

# Page: BFCL Simulated Environment and API Simulators

# BFCL Simulated Environment and API Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/bfcl_env/__init__.py](EnvTuning/bfcl_env/__init__.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/gorilla_file_system.py](EnvTuning/bfcl_env/func_source_code_wo_aug/gorilla_file_system.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/long_context.py](EnvTuning/bfcl_env/func_source_code_wo_aug/long_context.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/math_api.py](EnvTuning/bfcl_env/func_source_code_wo_aug/math_api.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/message_api.py](EnvTuning/bfcl_env/func_source_code_wo_aug/message_api.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/posting_api.py](EnvTuning/bfcl_env/func_source_code_wo_aug/posting_api.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/ticket_api.py](EnvTuning/bfcl_env/func_source_code_wo_aug/ticket_api.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/trading_bot.py](EnvTuning/bfcl_env/func_source_code_wo_aug/trading_bot.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/travel_booking.py](EnvTuning/bfcl_env/func_source_code_wo_aug/travel_booking.py)
- [EnvTuning/bfcl_env/func_source_code_wo_aug/vehicle_control.py](EnvTuning/bfcl_env/func_source_code_wo_aug/vehicle_control.py)
- [EnvTuning/bfcl_env/multi_turn_checker.py](EnvTuning/bfcl_env/multi_turn_checker.py)
- [EnvTuning/bfcl_env/multi_turn_utils.py](EnvTuning/bfcl_env/multi_turn_utils.py)
- [EnvTuning/data/bfcl_test.parquet](EnvTuning/data/bfcl_test.parquet)
- [EnvTuning/data/bfcl_train_base.parquet](EnvTuning/data/bfcl_train_base.parquet)
- [EnvTuning/data/bfcl_val.parquet](EnvTuning/data/bfcl_val.parquet)

</details>



The Berkeley Function Call Leaderboard (BFCL) environment serves as the primary simulation layer for the EnvTuning subsystem. It provides a suite of Python-based API simulators that maintain internal state across multiple turns, allowing the reinforcement learning agent to interact with a consistent world model. This environment is critical for training models to handle complex, multi-turn tool-use scenarios where the outcome of one function call affects the availability or parameters of subsequent calls.

## Environment Architecture

The environment is composed of specialized API simulator classes, utility functions for execution, and a multi-turn checker for evaluation. The simulators are designed to mimic real-world services like file systems, trading platforms, and travel booking engines.

### API Simulators

The following classes represent the core simulated capabilities:

| Class Name | Module Path | Responsibility |
| :--- | :--- | :--- |
| `GorillaFileSystem` | `bfcl_env.func_source_code_wo_aug.gorilla_file_system` | Simulates a Linux-like file system with directories, files, and standard CLI operations. |
| `VehicleControlAPI` | `bfcl_env.func_source_code_wo_aug.vehicle_control` | Manages vehicle state including engine, climate control, doors, and navigation. |
| `TradingBot` | `bfcl_env.func_source_code_wo_aug.trading_bot` | Handles stock market operations, account balances, and order management. |
| `TravelAPI` | `bfcl_env.func_source_code_wo_aug.travel_booking` | Manages flight bookings, credit card information, and travel budgets. |
| `TwitterAPI` | `bfcl_env.func_source_code_wo_aug.posting_api` | Simulates social media interactions: posting, retweeting, and following. |
| `MessageAPI` | `bfcl_env.func_source_code_wo_aug.message_api` | Handles internal messaging, contacts, and communication history. |
| `TicketAPI` | `bfcl_env.func_source_code_wo_aug.ticket_api` | Manages a business ticketing system for support and task tracking. |
| `MathAPI` | `bfcl_env.func_source_code_wo_aug.math_api` | Provides stateless mathematical operations and statistical functions. |

### Natural Language to Code Entity Mapping

The following diagram illustrates how user-facing concepts are mapped to specific Python classes and methods within the BFCL environment.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Check if I have enough balance to buy 10 shares of AAPL'"]
        UserAction["'Start the car and set the AC to 22 degrees'"]
        UserFile["'List all files in the home directory'"]
    end

    subgraph "Code Entity Space (API Simulators)"
        TB["TradingBot [trading_bot.py]"]
        VC["VehicleControlAPI [vehicle_control.py]"]
        GFS["GorillaFileSystem [gorilla_file_system.py]"]

        TB_Method["get_account_balance()"]
        VC_Method1["startEngine(ignitionMode='START')"]
        VC_Method2["set_ac_temperature(temperature=22.0)"]
        GFS_Method["ls(path='/home')"]
    end

    UserQuery -.-> TB
    TB --> TB_Method
    UserAction -.-> VC
    VC --> VC_Method1
    VC --> VC_Method2
    UserFile -.-> GFS
    GFS --> GFS_Method
```
Sources: [EnvTuning/bfcl_env/func_source_code_wo_aug/trading_bot.py:130-157](), [EnvTuning/bfcl_env/func_source_code_wo_aug/vehicle_control.py:50-78](), [EnvTuning/bfcl_env/func_source_code_wo_aug/gorilla_file_system.py:139-146]()

## Implementation Details

### State Management and Scenarios
Each simulator (except `MathAPI`) is stateful. They inherit or implement a `_load_scenario` method which initializes the simulator's internal state using a dictionary. This allows the environment to be reset to a specific state defined in the training data (e.g., `bfcl_train_base.parquet`).

*   **Scenario Loading**: The `_load_scenario` function [EnvTuning/bfcl_env/func_source_code_wo_aug/trading_bot.py:159-193]() deep-copies a `DEFAULT_STATE` and updates it with scenario-specific data.
*   **Long Context**: Simulators support a `long_context` flag. When enabled, they populate large amounts of dummy data from `long_context.py` to test the model's ability to retrieve information from a large state [EnvTuning/bfcl_env/func_source_code_wo_aug/travel_booking.py:82-85]().

### Variants: Augmented vs. Non-Augmented
The environment supports two variants controlled by the `is_augmented` flag:
1.  **func_source_code**: Contains augmented versions of the tools.
2.  **func_source_code_wo_aug**: The standard Berkeley Function Calling tools.

The mapping between class names and file paths is handled by `CLASS_FILE_PATH_MAPPING` and `CLASS_FILE_PATH_MAPPING_WO_AUG` in `multi_turn_utils.py` [EnvTuning/bfcl_env/multi_turn_utils.py:7-27]().

## Multi-Turn Interaction Flow

The interaction is managed by `execute_multi_turn_func_call`, which dynamically imports the required API classes and maintains instances in the `globals()` scope to persist state across turns for a specific test entry.

**Execution Data Flow**
```mermaid
sequenceDiagram
    participant CM as multi_turn_checker.py
    participant MTU as multi_turn_utils.py
    participant API as API Simulator (e.g., TradingBot)

    CM->>MTU: execute_multi_turn_func_call(func_call_list, involved_classes)
    MTU->>MTU: Check globals() for instance_name
    alt Instance not exists
        MTU->>API: importlib.import_module()
        MTU->>API: _load_scenario(initial_config)
        MTU->>MTU: Store in globals()
    end
    MTU->>MTU: _process_method_calls() (Prepends instance name)
    MTU->>API: eval(processed_func_call)
    API-->>MTU: Return Execution Result
    MTU-->>CM: Return results list & instances
```
Sources: [EnvTuning/bfcl_env/multi_turn_utils.py:35-141](), [EnvTuning/bfcl_env/multi_turn_checker.py:43-57]()

### Key Functions

*   **`multi_turn_checker`**: The entry point for evaluation. It iterates through turns, executes model-generated calls, executes ground-truth calls, and compares the resulting states and responses [EnvTuning/bfcl_env/multi_turn_checker.py:9-138]().
*   **`_process_method_calls`**: A utility that uses regex to find function names in a string and prepends the correct instance variable name (e.g., `f()` becomes `trading_bot_instance.f()`) so that `eval()` can execute them against the stateful objects [EnvTuning/bfcl_env/multi_turn_utils.py:152-187]().
*   **`multi_turn_irrelevance_checker`**: Specifically checks if the model generates function calls when the ground truth indicates no action should be taken (e.g., when the user query is irrelevant to the available tools) [EnvTuning/bfcl_env/multi_turn_checker.py:141-175]().

## Data Models and Storage

The environment state and training samples are stored in Parquet format.
*   **Training Data**: `bfcl_train_base.parquet` contains the `initial_config` for the simulators and the `involved_classes` required for each multi-turn session [EnvTuning/data/bfcl_train_base.parquet:1-2]().
*   **Test/Val Data**: `bfcl_test.parquet` and `bfcl_val.parquet` follow the same structure, providing a consistent interface for the `multi_turn_checker` [EnvTuning/data/bfcl_test.parquet:1]().

Sources: [EnvTuning/bfcl_env/multi_turn_checker.py:21-24](), [EnvTuning/data/bfcl_train_base.parquet:1-2]()

---

# Page: Interaction Engine and Reward System

# Interaction Engine and Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/env_tuning/__init__.py](EnvTuning/env_tuning/__init__.py)
- [EnvTuning/env_tuning/bfcl_reward.py](EnvTuning/env_tuning/bfcl_reward.py)
- [EnvTuning/env_tuning/format_reward.py](EnvTuning/env_tuning/format_reward.py)
- [EnvTuning/env_tuning/interaction/data_models.py](EnvTuning/env_tuning/interaction/data_models.py)
- [EnvTuning/env_tuning/interaction/execution_manager.py](EnvTuning/env_tuning/interaction/execution_manager.py)
- [EnvTuning/env_tuning/interaction/new_multi_turn_fc.py](EnvTuning/env_tuning/interaction/new_multi_turn_fc.py)
- [EnvTuning/env_tuning/interaction/response_handler.py](EnvTuning/env_tuning/interaction/response_handler.py)
- [EnvTuning/env_tuning/interaction/score_calculator.py](EnvTuning/env_tuning/interaction/score_calculator.py)
- [EnvTuning/env_tuning/interaction/turn_manager.py](EnvTuning/env_tuning/interaction/turn_manager.py)
- [EnvTuning/env_tuning/interaction/utils.py](EnvTuning/env_tuning/interaction/utils.py)

</details>



The Interaction Engine and Reward System constitute the core execution and feedback loop for the EnvTuning subsystem. It bridges the gap between natural language reasoning and concrete API execution within the BFCL (Berkeley Function Call Leaderboard) environment. The system manages the state of multi-turn conversations, parses model-generated XML tags into executable code, and computes rewards based on both structural correctness and task progress.

## System Architecture

The interaction logic is encapsulated in the `MultiTurnFunctionCallInteraction` class, which orchestrates several specialized managers to handle the lifecycle of a tool-use dialogue.

### Core Components and Data Flow

The engine follows a modular design where state management, response parsing, and execution are decoupled:

1.  **ResponseHandler**: Validates the XML structure (`<think>`, `<tool_call>`, `<answer>`) of the LLM output [EnvTuning/env_tuning/interaction/response_handler.py:22-25]().
2.  **ExecutionManager**: Parses the content within `<tool_call>` tags and invokes the BFCL simulated environment [EnvTuning/env_tuning/interaction/execution_manager.py:29-32]().
3.  **TurnManager**: Controls the progression from one user question to the next in multi-turn scenarios [EnvTuning/env_tuning/interaction/turn_manager.py:22-28]().
4.  **ScoreCalculator**: Compares the model's execution state against the ground truth to provide per-turn feedback [EnvTuning/env_tuning/interaction/score_calculator.py:24-27]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how the system transitions from the "Natural Language Space" (LLM outputs) to the "Code Entity Space" (API execution and state validation).

**Diagram: Interaction Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Output (String)"] --> B["ResponseHandler.parse_and_validate()"]
        B --> C{"ResponseType"}
        C -- "TOOL_CALL" --> D["<tool_call>... JSON ...</tool_call>"]
        C -- "ANSWER" --> E["<answer>... Text ...</answer>"]
    end

    subgraph "Code Entity Space"
        D --> F["ExecutionManager.execute_function_calls()"]
        F --> G["parse_tool_calls()"]
        G --> H["execute_multi_turn_func_call()"]
        H --> I["InstanceState.involved_instances"]
        
        I --> J["ScoreCalculator.calculate_turn_score()"]
        J --> K["state_checker()"]
        J --> L["response_checker()"]
    end

    E --> M["TurnManager.advance_to_next_turn()"]
    K --> N["Reward Score (-1.0 to 1.0)"]
    L --> N
```
**Sources:** [EnvTuning/env_tuning/interaction/new_multi_turn_fc.py:93-112](), [EnvTuning/env_tuning/interaction/response_handler.py:25-34](), [EnvTuning/env_tuning/interaction/execution_manager.py:32-44](), [EnvTuning/env_tuning/interaction/score_calculator.py:27-38]().

---

## Data Models and State Management

The interaction engine relies on structured data models to track the progress of a multi-turn session.

### InstanceState
The `InstanceState` class is the primary container for the session's context. It stores:
*   **Initial Config**: The starting state of the simulated environment [EnvTuning/env_tuning/interaction/data_models.py:52]().
*   **Involved Instances**: The live Python objects (e.g., `GorillaFileSystem`, `TravelAPI`) that represent the current state of the world [EnvTuning/env_tuning/interaction/data_models.py:58]().
*   **Execution History**: Buffers for both single-turn and all-turn execution results [EnvTuning/env_tuning/interaction/data_models.py:64-66]().

### ExecutionResult
The `ExecutionResult` dataclass captures the outcome of a `tool_call` execution, including whether an error occurred and the updated instances of the API classes [EnvTuning/env_tuning/interaction/data_models.py:40-47]().

**Sources:** [EnvTuning/env_tuning/interaction/data_models.py:29-87]().

---

## Execution Logic

### Response Parsing and Validation
The `ResponseHandler` enforces a strict XML protocol. It uses `parse_model_response` to ensure that:
1.  Exactly one `<think>` tag pair is present [EnvTuning/env_tuning/interaction/utils.py:45-54]().
2.  `<tool_call>` and `<answer>` tags are mutually exclusive [EnvTuning/env_tuning/interaction/utils.py:80-84]().
3.  No text exists outside the required XML tags [EnvTuning/env_tuning/interaction/utils.py:104-108]().

### Function Call Execution
When a `<tool_call>` is identified, the `ExecutionManager` performs the following steps:
1.  **Decoding**: Uses `parse_tool_calls` and `default_decode_execute_prompting` to transform the string into a structured list of calls [EnvTuning/env_tuning/interaction/execution_manager.py:47-48]().
2.  **Environment Interaction**: Calls `execute_multi_turn_func_call` which interfaces with the `bfcl_env` simulators [EnvTuning/env_tuning/interaction/execution_manager.py:64-72]().
3.  **Error Handling**: If an execution error occurs (e.g., invalid arguments), the system returns a negative reward (-2.0) and provides the error trace back to the model as a system hint [EnvTuning/env_tuning/interaction/execution_manager.py:94-114]().

**Sources:** [EnvTuning/env_tuning/interaction/execution_manager.py:32-92](), [EnvTuning/env_tuning/interaction/utils.py:22-124]().

---

## Reward System

The reward system provides the optimization signal for RL (GRPO). It is divided into progress rewards (calculating if the tool use was correct) and format rewards (calculating if the XML protocol was followed).

### ScoreCalculator
The `ScoreCalculator` determines if the model's actions match the expected trajectory:
*   **State Consistency**: Uses `state_checker` to verify if the internal state of API objects (e.g., the balance in a `TradingBot`) matches the ground truth state after execution [EnvTuning/env_tuning/interaction/score_calculator.py:86-102]().
*   **Response Validity**: Uses `response_checker` to verify if the return values from the function calls match the expected output [EnvTuning/env_tuning/interaction/score_calculator.py:104-121]().

### Reward Functions
The system provides two primary reward implementations: `bfcl_reward.py` and `format_reward.py`.

| Reward Type | Description | Logic |
| :--- | :--- | :--- |
| **Progress Reward** | Measures task completion. | `sum(relevant_scores) / len(relevant_scores)` where relevant is 0 (wrong) or 1 (correct) [EnvTuning/env_tuning/bfcl_reward.py:9-10](). |
| **Format Reward** | Penalizes XML syntax errors. | `(total_rounds - error_format) / total_rounds` [EnvTuning/env_tuning/bfcl_reward.py:23](). |
| **Tool Call Reward** | Measures the accuracy of function arguments. | `correct_tool_calls / (correct + error_tool_calls)` [EnvTuning/env_tuning/bfcl_reward.py:25](). |

**Diagram: Reward Aggregation**
```mermaid
graph LR
    subgraph "Input Signals"
        A["user_turn_rewards list"]
        B["ground_truth list"]
    end

    subgraph "bfcl_reward.py"
        C["Count -1 (Correct Tool)"]
        D["Count -2 (Execution Error)"]
        E["Count -3 (Format Error)"]
        
        F["progress = sum(0s and 1s)"]
        G["format_reward = (Total - E) / Total"]
        H["tool_call_reward = C / (C + D)"]
    end

    subgraph "Final Reward"
        I["Score = progress"]
    end

    A --> C
    A --> D
    A --> E
    A --> F
    C --> H
    D --> H
    E --> G
    F --> I
```
**Sources:** [EnvTuning/env_tuning/bfcl_reward.py:1-35](), [EnvTuning/env_tuning/format_reward.py:1-30]().

---

## Multi-Turn Flow Management

The `TurnManager` handles the lifecycle of multi-question scenarios. It maintains a `current_turn_index` and determines when to terminate the session.

1.  **Turn Advancement**: After a model provides an `<answer>`, the manager flushes the current turn's execution results to the `all_turn` history and increments the index [EnvTuning/env_tuning/interaction/turn_manager.py:40-47]().
2.  **Attempt Limits**: If a model fails to provide a valid tool call or answer within `max_step_limit` (default 5), the manager forces a transition to the next question [EnvTuning/env_tuning/interaction/turn_manager.py:91-102]().
3.  **Termination**: The interaction ends when `processed_question` (the list of user queries) is exhausted [EnvTuning/env_tuning/interaction/turn_manager.py:85-89]().

**Sources:** [EnvTuning/env_tuning/interaction/turn_manager.py:22-58](), [EnvTuning/env_tuning/interaction/new_multi_turn_fc.py:37-43]().

---

# Page: Training Scripts and Configuration (Four-Stage Curriculum)

# Training Scripts and Configuration (Four-Stage Curriculum)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/data/bfcl_test.parquet](EnvTuning/data/bfcl_test.parquet)
- [EnvTuning/data/bfcl_train.parquet](EnvTuning/data/bfcl_train.parquet)
- [EnvTuning/data/bfcl_train_base.parquet](EnvTuning/data/bfcl_train_base.parquet)
- [EnvTuning/data/bfcl_val.parquet](EnvTuning/data/bfcl_val.parquet)
- [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml](EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml)
- [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage2.yaml](EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage2.yaml)
- [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage3.yaml](EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage3.yaml)
- [EnvTuning/env_tuning/config/multi_turn_fc_interaction_config.yaml](EnvTuning/env_tuning/config/multi_turn_fc_interaction_config.yaml)
- [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh](EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh)
- [EnvTuning/scripts/run_multi_turn_fc_grpo_stage2.sh](EnvTuning/scripts/run_multi_turn_fc_grpo_stage2.sh)
- [EnvTuning/scripts/run_multi_turn_fc_grpo_stage3.sh](EnvTuning/scripts/run_multi_turn_fc_grpo_stage3.sh)

</details>



This page details the training infrastructure for the **EnvTuning** subsystem, specifically focusing on the implementation of the Group Relative Policy Optimization (GRPO) algorithm within a four-stage curriculum. Training is orchestrated using the `verl` framework, leveraging its multi-turn interaction capabilities to train agents in simulated environments.

## Curriculum Overview and Data Flow

The training process follows a progressive curriculum designed to move the model from basic format adherence to complex, long-context multi-turn tool use. Each stage utilizes specific Parquet data files and configuration settings to target different capabilities.

### Data Stage Mapping
| Stage | Training Script | Input Data File | Primary Goal |
| :--- | :--- | :--- | :--- |
| **Stage 1** | `run_multi_turn_fc_grpo_stage1.sh` | `bfcl_train_base.parquet` | Format adherence and basic tool calling. |
| **Stage 2** | `run_multi_turn_fc_grpo_stage2.sh` | `bfcl_train_base.parquet` | Multi-turn interaction and environment feedback loops. |
| **Stage 3** | `run_multi_turn_fc_grpo_stage3.sh` | `bfcl_train.parquet` | Handling missing parameters and complex tool chains. |
| **Stage 4** | (Extended Stage 3) | `bfcl_train.parquet` | Long-context reasoning and error recovery. |

**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:54-55](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage2.sh:54-55](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage3.sh:54-55]().

### Training Pipeline Diagram
This diagram illustrates the relationship between the shell entrypoints, the `verl` trainer, and the YAML configurations.

"Training Pipeline Architecture"
```mermaid
graph TD
    subgraph "Shell Scripts (Entrypoints)"
        S1["run_multi_turn_fc_grpo_stage1.sh"]
        S2["run_multi_turn_fc_grpo_stage2.sh"]
        S3["run_multi_turn_fc_grpo_stage3.sh"]
    end

    subgraph "Configuration Layer (Hydra)"
        C1["multi_turn_fc_grpo_stage1.yaml"]
        C2["multi_turn_fc_grpo_stage2.yaml"]
        C3["multi_turn_fc_grpo_stage3.yaml"]
        INT["multi_turn_fc_interaction_config.yaml"]
    end

    subgraph "verl Submodule (Core)"
        VPPO["verl.trainer.main_ppo"]
        GRPO["GRPO Advantage Estimator"]
        INT_M["MultiTurnFunctionCallInteraction"]
    end

    S1 -->|"--config-name"| C1
    S2 -->|"--config-name"| C2
    S3 -->|"--config-name"| C3

    C1 & C2 & C3 --> VPPO
    INT --> INT_M
    VPPO --> GRPO
    INT_M -->|Provides Rollouts| VPPO
```
**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:46-48](), [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:1-12](), [EnvTuning/env_tuning/config/multi_turn_fc_interaction_config.yaml:1-6]().

## Key Training Scripts

The training entrypoint for all stages is `verl.trainer.main_ppo`, which is invoked with specific overrides for the GRPO algorithm [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:46-49]().

### GRPO Hyperparameters
The scripts define several critical parameters for stable RL training:
*   **Rollout Count (`rollout.n`)**: Set to `16`, meaning 16 samples are generated per prompt to compute the relative advantage [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:68]().
*   **Dynamic Batch Size**: Enabled via `actor.use_dynamic_bsz=true` to optimize throughput across varying response lengths [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:62]().
*   **Memory Optimization**: Uses `entropy_checkpointing=True` and `enable_gradient_checkpointing=True` to handle long multi-turn sequences on 8-GPU nodes [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:58-60]().
*   **Advantage Estimation**: Explicitly set to `grpo` [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:49]().

### Reward Function Integration
The YAML configurations specify different reward functions per stage:
*   **Stage 1**: Uses `env_tuning/format_reward.py` to prioritize the `<thinking>` and `<call>` XML structure [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:11-12]().
*   **Stage 2 & 3**: Transition to `env_tuning/bfcl_reward.py` for execution-based scoring [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage2.yaml:11-12]().

**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:46-82](), [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:10-12](), [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage2.yaml:10-12]().

## YAML Configuration Detail

The configurations extend the base `ppo_trainer` from `verl` [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:5-7]().

### Interaction Logic
The `multi_turn` section of the config enables the environment loop:
*   **Max Turns**: Capped at `100` [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:26]().
*   **Interaction Class**: Points to `env_tuning.interaction.new_multi_turn_fc.MultiTurnFunctionCallInteraction` [EnvTuning/env_tuning/config/multi_turn_fc_interaction_config.yaml:2]().
*   **Rollout Engine**: Uses `sglang` for high-throughput generation [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:23]().

### KL Divergence Control
GRPO in this repository uses a fixed KL coefficient of `0.0` for the penalty but maintains a `kl_loss_coef` of `0.1` in the actor loss to prevent the policy from drifting too far from the reference model [EnvTuning/env_tuning/config/multi_turn_fc_grpo_stage1.yaml:34, 55]().

### Code-to-Configuration Mapping
This diagram bridges the shell variables to the internal Hydra configuration paths used by the trainer.

"Parameter Mapping: Shell to YAML"
```mermaid
graph LR
    subgraph "Shell Script Variables"
        B1["TRAIN_BATCH_SIZE"]
        M1["MAX_TOKEN_LEN"]
        D1["DATA_DIR"]
    end

    subgraph "Hydra Config Path"
        C1["data.train_batch_size"]
        C2["actor_rollout_ref.actor.ppo_max_token_len_per_gpu"]
        C3["data.train_files"]
        C4["actor_rollout_ref.rollout.n"]
    end

    subgraph "verl Trainer Logic"
        L1["Batch Sampler"]
        L2["Memory Manager"]
        L3["Parquet Loader"]
        L4["GRPO Grouping"]
    end

    B1 --> C1 --> L1
    M1 --> C2 --> L2
    D1 --> C3 --> L3
    C4 --> L4
```
**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:37-39, 50, 54, 63, 68]().

## Data Files (Parquet)

The training data is stored in Parquet format, containing prompts that initialize the multi-turn environment.

*   **`bfcl_train_base.parquet`**: Contains standard function calling prompts and tool definitions for the `Gorilla` file system and other APIs [EnvTuning/data/bfcl_train_base.parquet:1, 36]().
*   **`bfcl_train.parquet`**: Includes harder samples such as `miss_func` (missing functions), `miss_param` (missing parameters), and `long_context` scenarios [EnvTuning/data/bfcl_train.parquet:1]().
*   **`bfcl_val.parquet`**: A subset used for evaluation during training to track performance on both base and complex tasks [EnvTuning/data/bfcl_val.parquet:1]().

Each row in these files provides the system prompt, tool definitions in JSON format, and the initial user query [EnvTuning/data/bfcl_train_base.parquet:2-15]().

**Sources:** [EnvTuning/data/bfcl_train_base.parquet:1-36](), [EnvTuning/data/bfcl_train.parquet:1](), [EnvTuning/data/bfcl_val.parquet:1]().

---

# Page: EnvTuning Evaluation and Results

# EnvTuning Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/README.md](EnvTuning/README.md)
- [EnvTuning/assets/OOD_results.png](EnvTuning/assets/OOD_results.png)
- [EnvTuning/assets/ablation_results.png](EnvTuning/assets/ablation_results.png)
- [EnvTuning/assets/main_results.png](EnvTuning/assets/main_results.png)
- [EnvTuning/assets/single_stage_stage.png](EnvTuning/assets/single_stage_stage.png)

</details>



This page details the evaluation methodology and empirical results for the EnvTuning subsystem. The evaluation focuses on the agent's ability to handle multi-turn function calling, generalize to out-of-distribution (OOD) tasks, and the impact of the specific curriculum and reward design.

## Evaluation Methodology

The primary benchmark for evaluating EnvTuning is the **Berkeley Function Call Leaderboard (BFCL) V3**, specifically focusing on multi-turn interactions. Evaluation is conducted using the simulated environments described in Section 3.1, where models must interact with API simulators to achieve user goals.

### Key Metrics
*   **Success Rate (SR):** The percentage of tasks where the agent successfully reaches the goal state.
*   **Execution Correctness:** Verified via the `ExecutionManager` [EnvTuning/interaction/execution_manager.py:1-20]() which parses model outputs and executes them against the `BFCL_Env` [EnvTuning/interaction/bfcl_env.py:11-35]().
*   **Multi-turn Accuracy:** Measured by the `ScoreCalculator` [EnvTuning/interaction/score_calculator.py:10-45]() which assesses progress across sequential turns.

## Main Benchmark Results

EnvTuning demonstrates significant performance gains across various model scales. With only 400 training instances, the paradigm enables models to learn complex behaviors that standard SFT often fails to capture due to overfitting on static trajectories.

| Model | Baseline (SFT) | EnvTuning (RL) | Improvement |
| :--- | :--- | :--- | :--- |
| Qwen2.5-7B | 7.0% | 36.9% | +29.9% |
| Watt-tool-8B | 35.7% | 54.3% | +18.6% |

The results indicate that learning through environmental interaction allows the agent to distinguish between "almost correct" and "completely wrong" actions via fine-grained progress rewards [EnvTuning/README.md:61-66]().

## OOD Generalization Tests

To evaluate robustness, models trained on BFCL V3 were tested on out-of-distribution benchmarks including **BFCL V4** and **ACEBench**.

*   **Generalization Performance:** Models maintain high performance even when tool definitions or environment dynamics shift slightly.
*   **Web Search (Llama-3.1-8B):** Performance improved from 1.0% to 15.0% on OOD search tasks [EnvTuning/README.md:68-73]().
*   **Recovery from Overfitting:** Models that previously exhibited rigid behavior due to SFT regained practical robustness after EnvTuning [EnvTuning/README.md:68-69]().

## Ablation Studies

Ablation studies were conducted to verify the necessity of the two core components of EnvTuning: **Actionable Augmentation** and **Fine-grained Progress Rewards**.

### Actionable Augmentation vs. Vague Failures
Turning vague API failures into correctable hints (e.g., specifying missing parameters or tool dependency ordering) is critical. Without these hints, the agent lacks the learning signal necessary to correct its trajectory in hard splits [EnvTuning/README.md:75-80]().

### Reward Densification
The `bfcl_reward.py` [EnvTuning/reward/bfcl_reward.py:10-50]() implements dense feedback by turn. Removing this and relying on sparse binary rewards (success/fail at the end of the episode) leads to unstable training and slower convergence [EnvTuning/README.md:51-52]().

## Single-Stage vs. Multi-Stage Comparisons

The four-stage curriculum is essential for stability. Comparisons show that attempting to train the agent in a single stage results in frequent training collapses and significantly lower final performance.

### Comparison Diagram: Curriculum Impact
This diagram illustrates how the curriculum stages bridge the gap from basic syntax to complex real-world alignment.

```mermaid
graph TD
    subgraph "Natural Language Space (Goals)"
        G1["User Goal: 'Book a flight and hotel'"]
        G2["User Goal: 'Complex data analysis'"]
    end

    subgraph "Code Entity Space (Implementation)"
        S1["Stage 1: Syntax & Format"]
        S2["Stage 2: Tool Logic"]
        S3["Stage 3: Real-world Alignment"]
        
        TH["ResponseHandler"]
        EM["ExecutionManager"]
        SC["ScoreCalculator"]
    end

    G1 --> S1
    S1 --> TH["ResponseHandler.handle_response()"]
    S2 --> EM["ExecutionManager.execute_tool()"]
    S3 --> SC["ScoreCalculator.calculate_progress()"]
    G2 --> S3
```
*Sources: [EnvTuning/README.md:49-56](), [EnvTuning/interaction/response_handler.py:5-15](), [EnvTuning/interaction/execution_manager.py:20-40](), [EnvTuning/interaction/score_calculator.py:10-25]()*

### Training Stability
As shown in the single-stage ablation results [EnvTuning/assets/single_stage_stage.png](), the multi-stage approach prevents the model from "forgetting" basic formatting while it learns complex multi-step reasoning [EnvTuning/README.md:82-87]().

## System Interaction Flow

The following diagram maps the evaluation data flow from the environment interaction to the final reward calculation.

```mermaid
sequenceDiagram
    participant Model as "LLM Agent"
    participant RH as "ResponseHandler"
    participant EM as "ExecutionManager"
    participant Env as "BFCL_Env"
    participant SC as "ScoreCalculator"

    Model->>RH: Generates Action String
    RH->>EM: parse_action()
    EM->>Env: execute(action)
    Env-->>EM: ExecutionResult (State Change)
    EM-->>SC: Log ExecutionResult
    SC->>SC: calculate_reward()
    SC-->>Model: RL Feedback (GRPO)
```
*Sources: [EnvTuning/interaction/response_handler.py:1-20](), [EnvTuning/interaction/execution_manager.py:50-100](), [EnvTuning/interaction/bfcl_env.py:100-150](), [EnvTuning/interaction/score_calculator.py:30-60]()*

---
**Sources:**
*   [EnvTuning/README.md:38-89]()
*   [EnvTuning/interaction/execution_manager.py:1-100]()
*   [EnvTuning/interaction/bfcl_env.py:11-150]()
*   [EnvTuning/interaction/score_calculator.py:10-60]()
*   [EnvTuning/reward/bfcl_reward.py:10-50]()
*   [EnvTuning/interaction/response_handler.py:1-20]()

---

# Page: RAG-R1: Reasoning-Incentivized Deep Search

# RAG-R1: Reasoning-Incentivized Deep Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/assets/RAG-R1.png](RAG-R1/assets/RAG-R1.png)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)

</details>



**RAG-R1** is a specialized training framework designed to enhance the reasoning and search capabilities of Large Language Models (LLMs) through **Multi-Query Parallelism**. Unlike traditional RAG systems that often rely on a single, brittle retrieval step, RAG-R1 incentivizes the model to adaptively use internal knowledge and external search tools in a parallelized, multi-turn reasoning loop [RAG-R1/README.md:18-21]().

The framework integrates a tag-based reasoning protocol—utilizing `"]
        A["<answer> Final Result </answer>"]
    end

    subgraph "Code Entity Space (RAG-R1)"
        GM["generation_mq.py (LLMGenerationManager)"]
        RR["retrieval_request.py"]
        SR["start_retrieval.py (Flask Server)"]
        FI["FAISS Index (BGE Embeddings)"]
    end

    Q --> GM
    GM --> T
    T -- "Missing Knowledge" --> RR
    RR -- "POST /search" --> SR
    SR -- "Vector Search" --> FI
    FI -- "Documents" --> SR
    SR -- "<information>" --> GM
    GM --> A
```

**Sources:** [RAG-R1/README.md:69-75](), [RAG-R1/data/SFT/SFT_train_data_mq.json:3-15](), [RAG-R1/requirements.txt:18-21]()

---

# Page: Retrieval System: KILT Corpus, FAISS Index, and Search Server

# Retrieval System: KILT Corpus, FAISS Index, and Search Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [RAG-R1/train_ppo.sh](RAG-R1/train_ppo.sh)
- [RAG-R1/train_ppo_mq.sh](RAG-R1/train_ppo_mq.sh)

</details>



The retrieval system in **RAG-R1** provides the offline infrastructure necessary to support reasoning-incentivized deep search. It transforms the massive KILT Wikipedia corpus into a searchable vector database, enabling the LLM to perform single or multi-query parallel retrieval during both training (RL/PPO) and inference. The system is built on three pillars: data preprocessing, embedding generation using BGE-large, and a high-performance FAISS-based search server.

### System Architecture and Data Flow

The retrieval pipeline moves from raw knowledge source files to a live Flask-based API. The process is designed to handle memory constraints by partitioning the corpus into manageable chunks.

#### Retrieval Infrastructure Flow
```mermaid
graph TD
    subgraph "Data Preparation"
        A["kilt_knowledgesource.json"] -- "split_kilt_to_100.py" --> B["100 JSON Chunks"]
    end

    subgraph "Vectorization"
        B -- "build_corpus_embedding.py" --> C["BGE-large-en-v1.5 Embeddings"]
    end

    subgraph "Indexing"
        C -- "build_corpus_index.py" --> D["FAISS Indices (.index)"]
    end

    subgraph "Runtime Search Server"
        D -- "start_retrieval.py" --> E["Flask Search Server"]
        F["LLM Agent"] -- "POST /retrieve" --> E
        E -- "retrieval_request.py" --> F
    end
```
**Sources:** [RAG-R1/README.md:44-75](), [RAG-R1/train_ppo.sh:73-74]()

---

### Corpus Processing and Embedding Generation

The system uses the Wikipedia corpus released by **KILT** (Knowledge Intensive Language Tasks) as its primary knowledge source [RAG-R1/README.md:45-47](). Due to the size of the full text, the processing is split into discrete stages to prevent memory overflow.

#### 1. Splitting the Corpus
The script `split_kilt_to_100.py` is responsible for partitioning the monolithic `kilt_knowledgesource.json` into 100 smaller files [RAG-R1/README.md:57-57](). This allows for parallel processing and incremental index building.

#### 2. Generating Embeddings
The system utilizes the `BGE-large-en-v1.5` model from the `FlagEmbedding` library to generate high-dimensional vectors for the text chunks [RAG-R1/README.md:45-45](), [RAG-R1/requirements.txt:18-18](). 
*   **Script:** `build_corpus_embedding.py` [RAG-R1/README.md:59-59]().
*   **Logic:** The corpus is divided into 10 main parts, and embeddings are generated for each part separately to manage GPU memory [RAG-R1/README.md:58-58]().

#### 3. Building FAISS Indices
The script `build_corpus_index.py` takes the generated embeddings and constructs FAISS (Facebook AI Similarity Search) indices [RAG-R1/README.md:60-60](). These indices are optimized for GPU-accelerated similarity search using the `faiss-gpu` library [RAG-R1/requirements.txt:21-21]().

**Sources:** [RAG-R1/README.md:45-67](), [RAG-R1/requirements.txt:18-21]()

---

### Search Server Implementation

The retrieval system is exposed via a local Flask server, allowing the LLM agent to request information dynamically during the reasoning process.

#### Search Server Components
| Component | Entity / File | Description |
| :--- | :--- | :--- |
| **Server Entrypoint** | `start_retrieval.py` | Launches the Flask application that loads the FAISS indices into memory and listens for requests [RAG-R1/README.md:71-71](). |
| **Request Handler** | `retrieval_request.py` | Defines the logic for processing incoming JSON requests and formatting the output for the LLM [RAG-R1/README.md:74-74](). |
| **API Endpoint** | `http://127.0.0.1:8000/retrieve` | The default URL used by the training scripts to fetch documents [RAG-R1/train_ppo.sh:73-73](). |
| **Configuration** | `retriever.topk` | Determines the number of documents (typically 3) returned per query [RAG-R1/train_ppo.sh:74-74](). |

#### Interaction: LLM Space to Retrieval Server
The following diagram illustrates how the LLM's natural language tags are converted into calls to the retrieval infrastructure.

```mermaid
sequenceDiagram
    participant LLM as "LLM Agent (rag_r1/llm_agent/)"
    participant REQ as "retrieval_request.py"
    participant SRV as "Flask Server (start_retrieval.py)"
    participant IDX as "FAISS Index (BGE-large)"

    LLM->>LLM: Generates <search> "query" </search>
    LLM->>REQ: Calls retrieval logic
    REQ->>SRV: POST /retrieve { "queries": ["query"] }
    SRV->>IDX: Perform Vector Similarity Search
    IDX-->>SRV: Return top-k document IDs
    SRV-->>REQ: Return JSON with Document Text
    REQ-->>LLM: Wrap results in <information> tags
```
**Sources:** [RAG-R1/README.md:71-75](), [RAG-R1/data/SFT/SFT_train_data.json:3-10](), [RAG-R1/train_ppo.sh:73-74]()

---

### Multi-Query Parallelism Support

A core innovation of RAG-R1 is its support for **Multi-Query Parallelism**. Unlike standard RAG systems that process one query at a time, the retrieval server and request handler are designed to handle batches of queries generated by the LLM in a single reasoning step.

*   **SFT Format:** The training data (e.g., `SFT_train_data_mq.json`) includes examples where the LLM generates multiple queries separated by commas within the `<search>` tags: `<search> query_1, query_2 </search>` [RAG-R1/data/SFT/SFT_train_data_mq.json:3-3]().
*   **Server Response:** The retrieval server processes these as a batch, returning a structured JSON containing results for all queries, which are then presented to the model within a single `<information>` block [RAG-R1/data/SFT/SFT_train_data_mq.json:13-13]().

#### Data Structure for Multi-Query Retrieval
```json
{
  "query": ["query_1", "query_2"],
  "documents": [
    "Doc 1: ... results for query 1 ...",
    "Doc 1: ... results for query 2 ..."
  ]
}
```
**Sources:** [RAG-R1/data/SFT/SFT_train_data_mq.json:3-13](), [RAG-R1/README.md:18-21]()

---

### Deployment and Training Integration

The retrieval system is integrated into the PPO training loop via environment variables and configuration flags in the training scripts.

*   **URL Configuration:** The `retriever.url` parameter in `train_ppo.sh` and `train_ppo_mq.sh` points the RL trainer to the active Flask server [RAG-R1/train_ppo.sh:73-73](), [RAG-R1/train_ppo_mq.sh:73-73]().
*   **Parallel Workers:** The system is designed to work with the `verl` trainer, supporting high-throughput rollouts where multiple agent instances may query the retrieval server simultaneously [RAG-R1/train_ppo.sh:14-39]().

**Sources:** [RAG-R1/train_ppo.sh:14-75](), [RAG-R1/train_ppo_mq.sh:14-75]()

---

# Page: LLM Agent Generation Loop and Multi-Query Parallelism

# LLM Agent Generation Loop and Multi-Query Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [RAG-R1/verl/trainer/ppo/ray_trainer.py](RAG-R1/verl/trainer/ppo/ray_trainer.py)

</details>



The **RAG-R1** framework introduces a specialized generation loop designed to incentivize deep search and reasoning in Large Language Models (LLMs). This loop is orchestrated by the `LLMGenerationManager`, which manages the transition between internal reasoning, external tool use (retrieval), and final answer formulation. A key innovation in this subsystem is **Multi-Query Parallelism**, allowing the agent to issue multiple search queries simultaneously to reduce latency and improve information gathering efficiency.

## 1. The Tag-Based Reasoning Protocol

The agent follows a strict tag-based protocol to structure its output. This protocol is enforced during both Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) stages to ensure the model can be parsed programmatically by the generation manager.

| Tag | Purpose | Description |
| :--- | :--- | :--- |
| ` <search> population of Paris 2024 </search>` [RAG-R1/data/SFT/SFT_train_data.json:10-11]()
2.  **Manager:** Calls retrieval server and appends `<information> ... </information>` to the prompt. [RAG-R1/data/SFT/SFT_train_data.json:18]()
3.  **Model:** ` <answer> 2.1 million </answer>` [RAG-R1/data/SFT/SFT_train_data.json:20]()

**Sources:** [RAG-R1/data/SFT/SFT_train_data.json:1-25](), [RAG-R1/data/SFT/SFT_train_data_mq.json:1-15]()

---

## 2. LLMGenerationManager Implementation

The `LLMGenerationManager` is the core class responsible for the agentic loop. It handles the rollout of trajectories by iteratively calling the LLM and processing its tool-use requests.

### Generation Modes
The repository provides three implementations of the generation logic:
*   **`generation.py`**: The standard manager used during RL training. It supports multi-query parallelism. [RAG-R1/verl/trainer/ppo/ray_trainer.py:43]()
*   **`generation_mq.py`**: A specialized version optimized for multi-query workflows. [RAG-R1/README.md:96]()
*   **`generation_sq.py`**: A single-query variant for baseline comparisons. Users must manually replace `generation.py` with this file to run single-query mode. [RAG-R1/README.md:96]()

### Multi-Query vs. Single-Query Parallelism
In standard RAG, models often suffer from "brittleness" where a single bad query leads to a dead end. RAG-R1 addresses this by allowing up to three queries per search step.

*   **Single-Query (SQ):** The model generates one query: `<search> query </search>`.
*   **Multi-Query (MQ):** The model generates multiple queries: `<search> query_1, query_2, query_3 </search>`. [RAG-R1/data/SFT/SFT_train_data_mq.json:3]()

**Sources:** [RAG-R1/README.md:18-21](), [RAG-R1/verl/trainer/ppo/ray_trainer.py:43]()

---

## 3. Data Flow and System Architecture

The following diagram illustrates how the `LLMGenerationManager` bridges the gap between the RL rollout process and the external retrieval server.

### Diagram: RAG-R1 Agentic Loop Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        RT["RayTrainer (ray_trainer.py)"]
        GM["LLMGenerationManager (generation.py)"]
        TH["TensorHelper"]
        RS["RetrievalServer (start_retrieval.py)"]
    end

    subgraph "Natural Language Space"
        INST["Instruction / Prompt"]
        THINK[""]
        SEARCH["<search> Query1, Query2 </search>"]
        INFO["<information> Search Results </information>"]
        ANS["<answer> Final Result </answer>"]
    end

    RT -- "initiate_rollout" --> GM
    GM -- "extract_tags" --> THINK
    GM -- "parse_queries" --> SEARCH
    SEARCH -- "POST /search" --> RS
    RS -- "JSON Results" --> GM
    GM -- "wrap_results" --> INFO
    INFO -- "append_to_context" --> GM
    GM -- "generate_final" --> ANS
    GM -- "return_DataProto" --> RT
```
**Sources:** [RAG-R1/verl/trainer/ppo/ray_trainer.py:43-60](), [RAG-R1/README.md:69-75](), [RAG-R1/data/SFT/SFT_train_data_mq.json:1-15]()

---

## 4. Batch Processing with TensorHelper

During RL training (PPO), rollouts are performed in large batches to utilize GPU resources efficiently. The `LLMGenerationManager` uses a `TensorHelper` (internal utility) to manage these batches.

### Multi-Step Interaction Flow
1.  **Prompt Batching:** The `RayTrainer` passes a `DataProto` containing a batch of prompts to the `LLMGenerationManager`. [RAG-R1/verl/trainer/ppo/ray_trainer.py:34-43]()
2.  **Iterative Generation:** The manager enters a loop (typically up to a max_turns limit).
3.  **Condition Checking:** For each sample in the batch, the manager checks if the model generated a `<search>` tag or an `<answer>` tag.
4.  **Parallel Retrieval:** If multiple samples require search, the manager aggregates all queries and sends them to the `RetrievalServer` in a single parallel block to minimize latency. [RAG-R1/README.md:20-21]()
5.  **State Management:** The manager maintains the attention masks and sequence lengths for the expanding context as search results are injected.

### System Entity Mapping
The following table maps conceptual agent actions to the specific code entities that handle them.

| Conceptual Action | Code Entity / File | Implementation Detail |
| :--- | :--- | :--- |
| **Rollout Orchestration** | `RayTrainer` [ray_trainer.py]() | Manages Ray worker groups for parallel rollouts. |
| **Loop Control** | `LLMGenerationManager` [generation.py]() | Iterates through turns until `<answer>` is found. |
| **Search Execution** | `retrieval_request.py` | Handles HTTP requests to the FAISS-backed search server. |
| **Data Protocol** | `DataProto` [verl/DataProto]() | The unified data structure for passing tensors between Actor and Rollout. |
| **Reward Calculation** | `compute_advantage` [ray_trainer.py:123]() | Computes GAE or GRPO advantages based on search/reasoning quality. |

**Sources:** [RAG-R1/verl/trainer/ppo/ray_trainer.py:123-154](), [RAG-R1/README.md:69-75](), [RAG-R1/requirements.txt:10-14]()

---

## 5. Multi-Query Parallelism Efficiency

The MQ approach is designed to solve the "latency-brittleness" trade-off. By allowing the model to generate multiple queries in one `<search>` block, the system reduces the number of sequential LLM-Environment round-trips.

### Diagram: Latency Reduction via Parallelism
```mermaid
sequenceDiagram
    participant LLM as LLM (Actor)
    participant GM as LLMGenerationManager
    participant RS as RetrievalServer (FAISS)

    Note over LLM, RS: Single-Query Mode (SQ)
    LLM->>GM: <search> Query A </search>
    GM->>RS: Request A
    RS-->>GM: Results A
    GM->>LLM: <information> Results A </information>
    LLM->>GM: <search> Query B </search>
    Note right of LLM: Total Time: 2x (LLM + Search)

    Note over LLM, RS: Multi-Query Mode (MQ)
    LLM->>GM: <search> Query A, Query B </search>
    GM->>RS: Request [A, B] (Parallel)
    RS-->>GM: Results [A, B]
    GM->>LLM: <information> Results A, B </information>
    Note right of LLM: Total Time: 1x (LLM + Search)
```

**Sources:** [RAG-R1/README.md:19-21](), [RAG-R1/data/SFT/SFT_train_data_mq.json:13]()

---

# Page: RAG-R1 Training Pipeline: SFT and PPO

# RAG-R1 Training Pipeline: SFT and PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [RAG-R1/train_ppo.sh](RAG-R1/train_ppo.sh)
- [RAG-R1/train_ppo_mq.sh](RAG-R1/train_ppo_mq.sh)
- [RAG-R1/verl/trainer/ppo/ray_trainer.py](RAG-R1/verl/trainer/ppo/ray_trainer.py)

</details>



The RAG-R1 training pipeline implements a two-stage approach to incentivize search and reasoning capabilities in Large Language Models (LLMs). The process begins with Supervised Fine-Tuning (SFT) using structured reasoning-search trajectories, followed by Proximal Policy Optimization (PPO) to refine the model's ability to utilize external knowledge effectively through multi-query parallelism [RAG-R1/README.md:18-21]().

## 1. Pipeline Overview

The pipeline transitions the model from a standard instructor-following LLM to a reasoning-incentivized search agent. This is achieved through a protocol involving four primary tags: `<think>`, `<search>`, `<information>`, and `<answer>` [RAG-R1/data/SFT/SFT_train_data.json:3]().

### Training Flow Diagram
The following diagram illustrates the data flow from raw HotpotQA processing to the final PPO-trained model.

**RAG-R1 Training Architecture**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["HotpotQA Dataset"] --> B["hotpotqa_search.py"]
        A --> C["hotpotqa_search_mq.py"]
        B --> D["SFT_train_data.json"]
        C --> E["SFT_train_data_mq.json"]
    end

    subgraph "Stage 1: SFT"
        D --> F["LLaMA-Factory SFT"]
        E --> F
        F --> G["SFT Model (Base for PPO)"]
    end

    subgraph "Stage 2: RL (PPO)"
        G --> H["train_ppo.sh / train_ppo_mq.sh"]
        H --> I["verl.trainer.main_ppo"]
        I --> J["RayTrainer / RayWorkerGroup"]
        J --> K["LLMGenerationManager"]
        K --> L["Final RAG-R1 Model"]
    end

    subgraph "External Integration"
        K <--> M["Retrieval Server (Flask)"]
    end
```
**Sources:** [RAG-R1/README.md:77-94](), [RAG-R1/data/SFT/SFT_train_data.json:1-10]()

---

## 2. Supervised Fine-Tuning (SFT)

The SFT stage establishes the foundational reasoning protocol. The model is trained to encapsulate its internal thought process within `<think>` tags and generate search queries within `<search>` tags when knowledge is lacking [RAG-R1/data/SFT/SFT_train_data.json:3-5]().

### SFT Data Formats
RAG-R1 supports two distinct SFT data formats depending on the target search capability:

| Feature | Single-Query (SQ) | Multi-Query (MQ) |
| :--- | :--- | :--- |
| **Data File** | `SFT_train_data.json` | `SFT_train_data_mq.json` |
| **Search Syntax** | `<search> query </search>` | `<search> query_1, query_2 </search>` |
| **Information Format** | Plain text documents | JSON object with query-doc mapping |
| **Max Queries** | 1 | Up to 3 |

**Sources:** [RAG-R1/data/SFT/SFT_train_data.json:10-15](), [RAG-R1/data/SFT/SFT_train_data_mq.json:3-13]()

---

## 3. RL Training (PPO)

The Reinforcement Learning stage uses PPO to optimize the model's search efficiency and reasoning accuracy. The implementation leverages the `verl` framework integrated with `Ray` for distributed training [RAG-R1/verl/trainer/ppo/ray_trainer.py:14-17]().

### PPO Execution Logic
Training is initiated via shell scripts that configure the `verl` trainer. Key parameters include the base SFT model, the local retrieval server URL, and the maximum number of reasoning turns [RAG-R1/train_ppo.sh:7-73]().

**Natural Language Space to Code Entity Space: RL Components**
```mermaid
graph LR
    subgraph "Ray-based RL Controller"
        RT["verl.trainer.ppo.ray_trainer.RayTrainer"]
        RPM["ResourcePoolManager"]
        RT --> RPM
    end

    subgraph "Model Roles (RayWorkerGroup)"
        RoleActor["Role.Actor"]
        RoleRollout["Role.Rollout"]
        RoleCritic["Role.Critic"]
        RoleRef["Role.RefPolicy"]
    end

    subgraph "Generation Logic"
        LGM["rag_r1.llm_agent.generation.LLMGenerationManager"]
        SQ["generation_sq.py"]
        MQ["generation_mq.py"]
    end

    RT --> RoleActor
    RT --> RoleRollout
    RoleRollout --> LGM
    LGM -.-> SQ
    LGM -.-> MQ
```
**Sources:** [RAG-R1/verl/trainer/ppo/ray_trainer.py:48-58](), [RAG-R1/train_ppo.sh:14-43](), [RAG-R1/README.md:96-97]()

### Key Implementation Details
*   **Advantage Estimation**: Supports both Generalized Advantage Estimation (GAE) and Group Relative Policy Optimization (GRPO) outcome advantages [RAG-R1/verl/trainer/ppo/ray_trainer.py:123-154]().
*   **KL Penalty**: An adaptive KL controller is used to prevent the policy from deviating too far from the reference SFT model [RAG-R1/verl/trainer/ppo/ray_trainer.py:91-115]().
*   **State Masking**: Enabled via `actor_rollout_ref.actor.state_masking=true` to focus training on the model's generated responses [RAG-R1/train_ppo.sh:45]().

### Configuration Parameters
The training scripts define the environment for the RL agent:
*   `max_turns=5`: Limits the number of interaction cycles between reasoning and searching [RAG-R1/train_ppo.sh:72]().
*   `retriever.url`: Points to the Flask server hosting the FAISS index [RAG-R1/train_ppo.sh:73]().
*   `retriever.topk=3`: Number of documents returned per search query [RAG-R1/train_ppo.sh:74]().

**Sources:** [RAG-R1/train_ppo.sh:72-74](), [RAG-R1/verl/trainer/ppo/ray_trainer.py:126-140]()

---

## 4. Data Processing and Preparation

Before RL training, the HotpotQA dataset is processed into Parquet files compatible with the `verl` trainer [RAG-R1/README.md:83-88]().

*   **`hotpotqa_search.py`**: Processes standard HotpotQA into a single-query reasoning format [RAG-R1/README.md:86]().
*   **`hotpotqa_search_mq.py`**: Processes data to support parallel multi-query generation [RAG-R1/README.md:88]().

These scripts generate the `train.parquet` and `test.parquet` files stored in the `DATA_DIR` specified in the training scripts [RAG-R1/train_ppo.sh:2-16]().

**Sources:** [RAG-R1/README.md:83-94](), [RAG-R1/train_ppo.sh:2-16]()

---

# Page: RAG-R1 Evaluation

# RAG-R1 Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/assets/RAG-R1.png](RAG-R1/assets/RAG-R1.png)
- [RAG-R1/evaluation/eval.py](RAG-R1/evaluation/eval.py)
- [RAG-R1/evaluation/eval_multiquery.py](RAG-R1/evaluation/eval_multiquery.py)

</details>



This page describes the evaluation framework for the RAG-R1 system. The evaluation infrastructure is designed to assess the model's ability to perform iterative reasoning and multi-step retrieval using the HotpotQA benchmark. It supports both single-query and multi-query parallel search modes.

## Evaluation Infrastructure Overview

The evaluation system operates as a closed-loop interaction between a locally hosted LLM and a retrieval server. The model generates reasoning steps within `<think>` tags and issues search queries via `<search>` tags. The evaluation scripts intercept these tags, query the retrieval server, and feed the results back to the model within `<information>` tags until a final `<answer>` is produced.

### Evaluation Flow and Data Interaction

The following diagram illustrates the interaction between the evaluation scripts, the model, and the retrieval server.

**RAG-R1 Evaluation Loop**
```mermaid
graph TD
    subgraph "Evaluation Environment"
        [eval.py/eval_multiquery.py] -- "load_test_data" --> DATA["HotpotQA / 2WikiMultihopQA"]
        [eval.py/eval_multiquery.py] -- "tokenizer/model" --> LLM["RAG-R1 Model"]
    end

    subgraph "Retrieval Infrastructure"
        SRV["start_retrieval.py (Flask Server)"]
    end

    DATA -- "Question" --> LLM
    LLM -- "<search> query </search>" --> [eval.py/eval_multiquery.py]
    [eval.py/eval_multiquery.py] -- "POST /retrieve" --> SRV
    SRV -- "Top-K Documents" --> [eval.py/eval_multiquery.py]
    [eval.py/eval_multiquery.py] -- "<information> results </information>" --> LLM
    LLM -- "<answer> final_pred </answer>" --> [eval.py/eval_multiquery.py]
    [eval.py/eval_multiquery.py] -- "normalize_answer" --> ACC["Accuracy Calculation"]
```
**Sources:** [RAG-R1/evaluation/eval.py:17-22](), [RAG-R1/evaluation/eval.py:143-158](), [RAG-R1/evaluation/eval_multiquery.py:143-165]()

## Evaluation Scripts

The repository provides two primary scripts for evaluation based on the model's training objective.

### 1. Single-Query Evaluation (`eval.py`)
This script is used for models trained in single-query mode (e.g., `RAG-R1-qwen2.5-7b-instruct-sq`). It expects the model to generate one search query at a time [RAG-R1/evaluation/eval.py:11-15]().

*   **Key Function `search(query: str)`**: Sends a single string query to the retrieval server at `http://127.0.0.1:8000/retrieve` and formats the returned documents into a string [RAG-R1/evaluation/eval.py:143-158]().
*   **Key Function `get_query(text)`**: Uses regex to extract the content between the last `<search>` and `</search>` tags in the model's output [RAG-R1/evaluation/eval.py:105-111]().

### 2. Multi-Query Evaluation (`eval_multiquery.py`)
This script is used for models trained to perform parallel searches (e.g., `RAG-R1-qwen2.5-7b-instruct-mq`). It allows the model to issue multiple queries separated by commas within a single `<search>` block [RAG-R1/evaluation/eval_multiquery.py:18-22]().

*   **Key Function `search(query_list: list)`**: Takes a list of queries, sends them as a batch to the retrieval server, and returns a JSON-formatted string containing the results for each query [RAG-R1/evaluation/eval_multiquery.py:143-165]().
*   **Multi-Query Prompting**: The `prompt_template` explicitly instructs the model that it can call the engine with `<search> query_1,query_2 </search>` [RAG-R1/evaluation/eval_multiquery.py:18-22]().

**Sources:** [RAG-R1/evaluation/eval.py:105-158](), [RAG-R1/evaluation/eval_multiquery.py:143-165]()

## Benchmark: HotpotQA

The primary benchmark used for RAG-R1 is **HotpotQA** (fullwiki version). This dataset requires multi-hop reasoning over Wikipedia to answer questions.

### Data Loading and Preprocessing
The `load_test_data` function supports multiple benchmarks, but defaults to HotpotQA [RAG-R1/evaluation/eval.py:53-57](). It extracts the `question` and the `gold_answer` for comparison [RAG-R1/evaluation/eval.py:61-66]().

| Benchmark | File Path | Format |
| :--- | :--- | :--- |
| **HotpotQA** | `../data/HotpotQA/hotpot_dev_fullwiki_v1.json` | JSON |
| **2WikiMultihopQA** | `../data/2WikiMultihopQA/dev.json` | JSON |
| **Musique** | `../data/Musique/musique_ans_v1.0_dev.jsonl` | JSONL |
| **Bamboogle** | `../data/Bamboogle/Bamboogle.csv` | CSV |

**Sources:** [RAG-R1/evaluation/eval.py:53-102](), [RAG-R1/evaluation/eval_multiquery.py:53-102]()

## Execution Logic and Stopping Criteria

To handle the interactive nature of search, the evaluation uses a custom `StopOnSequence` class to pause generation whenever the model finishes a search query.

### Stopping Criteria
The model generation is configured to stop as soon as it outputs a closing `</search>` tag [RAG-R1/evaluation/eval.py:162-165](). This allows the script to:
1.  Extract the query.
2.  Perform retrieval.
3.  Append the `<information>` block to the prompt.
4.  Resume generation.

### Core Logic Entities
The following diagram maps the logical components of the evaluation script to their implementation in the code.

**Code Entity Mapping for Evaluation**
```mermaid
classDiagram
    class EvaluationScript {
        +load_test_data(name)
        +normalize_answer(s)
        +search(query)
    }
    class StopOnSequence {
        +target_ids
        +target_lengths
        +__call__(input_ids, scores)
    }
    class ModelInteraction {
        +prompt_template
        +curr_search_template
        +retrieval_max_count
    }

    EvaluationScript --|> StopOnSequence : uses
    EvaluationScript --|> ModelInteraction : configures
```
**Sources:** [RAG-R1/evaluation/eval.py:30-50](), [RAG-R1/evaluation/eval.py:162-165](), [RAG-R1/evaluation/eval.py:186-191]()

## Interpreting Results

The scripts calculate accuracy by comparing the normalized model answer against the gold answer.

*   **Normalization**: The `normalize_answer` function performs lowercasing, punctuation removal, article removal (a, an, the), and whitespace fixing to ensure robust comparison [RAG-R1/evaluation/eval.py:123-140]().
*   **Retrieval Constraints**: A `retrieval_max_count` (default: 5) is enforced to prevent infinite loops in cases where the model fails to find an answer [RAG-R1/evaluation/eval.py:174]().
*   **Metrics**: The script tracks:
    *   **Acc**: The percentage of correctly answered questions [RAG-R1/evaluation/eval.py:171]().
    *   **Retrieval Count**: The average number of search calls per question [RAG-R1/evaluation/eval.py:172]().

**Sources:** [RAG-R1/evaluation/eval.py:123-140](), [RAG-R1/evaluation/eval.py:171-174]()

---

# Page: V2P: Visual GUI Grounding (Valley-to-Peak)

# V2P: Visual GUI Grounding (Valley-to-Peak)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/README.md](V2P/README.md)
- [V2P/assets/aworld_logo.png](V2P/assets/aworld_logo.png)
- [V2P/assets/heading_banner.png](V2P/assets/heading_banner.png)
- [V2P/assets/results.png](V2P/assets/results.png)

</details>



V2P (Valley-to-Peak) is a specialized subsystem within the AWorld-RL repository designed for precise, coordinate-free GUI element localization. Unlike traditional methods that rely on bounding box regression, V2P treats grounding as a heatmap prediction task, utilizing a "Valley-to-Peak" strategy to suppress background noise and highlight central element peaks.

## Overview

The V2P subsystem addresses the challenges of spatial uncertainty and visual-semantic hierarchies in GUI tasks. It achieves state-of-the-art performance on benchmarks like ScreenSpot-v2 (92.4% accuracy) and ScreenSpot-Pro (52.5% accuracy) by introducing two core innovations:
1.  **Suppression Attention Mechanism**: Minimizes distractions from non-target background regions.
2.  **Fitts’ Law-inspired Gaussian Heatmap Labels**: Distinguishes between element centers and edges to provide a human-like "peak" for grounding.

The system is built upon the `Qwen2VL` backbone and extends it with a custom pointer head architecture for high-resolution visual grounding.

### V2P System Architecture
The following diagram illustrates the relationship between the natural language grounding request, the visual processing components, and the final coordinate output.

**Grounding Logic Flow**
```mermaid
graph TD
    UserQuery["User Query (e.g., 'Click the search icon')"] --> QwenVL["Qwen2VL Model (modeling_qwen25vl.py)"]
    Screenshot["GUI Screenshot"] --> QwenVL
    QwenVL --> PointerTokens["Pointer Tokens (pointer_start, pointer_pad, pointer_end)"]
    PointerTokens --> PointerHead["VisionHead_MultiPatch (modeling.py)"]
    PointerHead --> AttnMap["Suppression Attention Map"]
    AttnMap --> RegionDetection["BFS Connected Region Detection (inference.py)"]
    RegionDetection --> GaussianFit["Gaussian Fitting / Centroid Refinement"]
    GaussianFit --> FinalCoords["Screen Coordinates (X, Y)"]

    subgraph "Code Entity Space"
        QwenVL
        PointerHead
        RegionDetection
    end
```
Sources: [V2P/README.md:17-22](), [V2P/modeling.py:10-45](), [V2P/inference.py:280-350]()

---

## Sub-System Components

### [V2P Model Architecture](#5.1)
The V2P model utilizes `Qwen2-VL` as its backbone. It introduces a specialized `VisionHead_MultiPatch` that processes hidden states specifically at `pointer_pad` tokens to generate attention heatmaps. The architecture also supports a `Grad-GAIN` variant for enhanced interpretability and training stability.
*   **Key Classes**: `VisionHead_MultiPatch`, `Qwen2VLForConditionalGeneration`.
*   **Key Tokens**: `<pointer_start>`, `<pointer_pad>`, `<pointer_end>`.

For details, see [V2P Model Architecture](#5.1).

### [V2P Training Pipeline](#5.2)
The training process is divided into a two-phase curriculum: a **Warmup stage** followed by the **Main Training stage**. It utilizes a custom `Trainer` class and DeepSpeed ZeRO-3 for efficient large-scale training on GUI-Actor and GTA1 datasets.
*   **Scripts**: `scripts/warmup.sh`, `scripts/train.sh`.
*   **Logic**: `V2PTrainer` in `trainer.py`.

For details, see [V2P Training Pipeline](#5.2).

### [V2P Inference Engine and Grounding Pipeline](#5.3)
The inference engine transforms the model's internal attention mechanisms into actionable screen coordinates. It employs a `ForceFollowTokensLogitsProcessor` to ensure the model generates the correct pointer token sequence, followed by post-processing steps including Breadth-First Search (BFS) for region detection and Gaussian fitting for centroid refinement.
*   **Process**: Hidden State Extraction → Attention Computation → BFS → Gaussian Refinement.

For details, see [V2P Inference Engine and Grounding Pipeline](#5.3).

### [V2P Evaluation: ScreenSpot Benchmarks](#5.4)
V2P is evaluated using rigorous GUI grounding benchmarks, specifically ScreenSpot-v2, ScreenSpot-Pro, and OSWorld-G. These evaluations measure the model's ability to ground elements across various operating systems (macOS, Windows, Android) and web environments.
*   **Accuracy**: 92.4% (v2), 52.5% (Pro).

For details, see [V2P Evaluation: ScreenSpot Benchmarks](#5.4).

---

## Data and Performance Summary

V2P relies on a combination of open-source GUI datasets and custom-cleaned data to achieve high precision.

| Metric | ScreenSpot-v2 | ScreenSpot-Pro |
| :--- | :--- | :--- |
| **Accuracy** | 92.4% | 52.5% |
| **Backbone** | Qwen2-VL-7B | Qwen2-VL-7B |
| **Training Data** | GUI-Actor / GTA1 | GUI-Actor / GTA1 |

Sources: [V2P/README.md:19-22](), [V2P/README.md:35-40]()

## Code Entity Map
The following diagram maps the training and inference entry points to their respective code files.

**V2P Execution Entrypoints**
```mermaid
graph LR
    subgraph "Training Entrypoints"
        WS["warmup.sh"] --> TPY["train.py"]
        TS["train.sh"] --> TPY
        GG["train_grad_gain.py"]
    end

    subgraph "Core Logic"
        TPY --> TR["trainer.py:V2PTrainer"]
        TR --> DS["dataset.py:V2PDataset"]
    end

    subgraph "Inference Entrypoints"
        EV["eval_scripts_for_v2.sh"] --> INF["inference.py"]
        INF --> MH["modeling.py:VisionHead_MultiPatch"]
    end
```
Sources: [V2P/README.md:61-80](), [V2P/trainer.py:32-50](), [V2P/dataset.py:20-40]()

---

# Page: V2P Model Architecture

# V2P Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/src/V2P/__init__.py](V2P/src/V2P/__init__.py)
- [V2P/src/V2P/constants.py](V2P/src/V2P/constants.py)
- [V2P/src/V2P/modeling.py](V2P/src/V2P/modeling.py)
- [V2P/src/V2P/modeling_qwen25vl.py](V2P/src/V2P/modeling_qwen25vl.py)
- [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py](V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py)

</details>



The V2P (Valley-to-Peak) model architecture is designed for high-precision, coordinate-free GUI grounding. It builds upon the **Qwen2-VL** and **Qwen2.5-VL** vision-language models by integrating a specialized **VisionHead_MultiPatch** pointer head. This architecture allows the model to predict visual elements by attending directly to image patches rather than generating numerical coordinates in text space.

## Core Components and Data Flow

The V2P architecture extends the standard causal language modeling objective with a visual grounding objective. The data flow bridges the textual representation of actions (e.g., `pyautogui.click`) with the visual patches of the screenshot.

### System Architecture Overview
The following diagram illustrates how the natural language instruction and visual input are processed through the Qwen2-VL backbone and the specialized Pointer Head.

**Diagram: V2P Entity and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["Human Instruction"]
        SystemMsg["grounding_system_message"]
        OutputTokens["pyautogui.click(<|pointer_pad|>)"]
    end

    subgraph "Code Entity Space: Modeling"
        Backbone["Qwen2_5_VLForConditionalGeneration"]
        OutputClass["QwenVLwithVisionHeadOutputWithPast"]
        PointerHead["VisionHead_MultiPatch"]
    end

    subgraph "Input Processing"
        Image["Screenshot Patches"]
        PointerTokens["pointer_start, pointer_pad, pointer_end"]
    end

    Instruction --> Backbone
    SystemMsg --> Backbone
    Image --> Backbone
    
    Backbone -- "hidden_state_enc (Visual Features)" --> PointerHead
    Backbone -- "hidden_state_dec (Query at pointer_pad)" --> PointerHead
    
    PointerHead -- "patch_logits / attn_weights" --> OutputClass
    Backbone -- "lm_loss" --> OutputClass
    PointerHead -- "pointer_loss" --> OutputClass
    
    OutputClass --> OutputTokens
```
**Sources:** [V2P/src/V2P/constants.py:18-18](), [V2P/src/V2P/modeling_qwen25vl.py:13-38](), [V2P/src/V2P/modeling_qwen25vl.py:40-162](), [V2P/src/V2P/modeling_qwen25vl.py:164-180]()

---

## VisionHead_MultiPatch Pointer Head

The `VisionHead_MultiPatch` is the core innovation of V2P. It implements a cross-attention mechanism between the language model's decoder hidden states and the vision encoder's patch features.

### Implementation Details
- **Projections**: The head uses two separate projection networks, `projection_enc` and `projection_dec`, to map encoder and decoder hidden states into a shared d-model space [V2P/src/V2P/modeling.py:42-51]().
- **Self-Attention**: A `MultiheadAttention` layer is applied to visual features (`hidden_state_enc`) to capture contextual information between image patches before grounding [V2P/src/V2P/modeling.py:54-59]().
- **Attention Scoring**: Grounding is computed via scaled dot-product attention between the projected decoder query (at the `<|pointer_pad|>` token) and the projected encoder patches [V2P/src/V2P/modeling.py:91-92]().
- **Loss Function**: It uses KL Divergence (`F.kl_div`) between the predicted `patch_logits` and a `target_dist` derived from Gaussian heatmaps of the target bounding boxes [V2P/src/V2P/modeling.py:102-107]().

**Sources:** [V2P/src/V2P/modeling.py:35-113](), [V2P/src/V2P/modeling_qwen25vl.py:40-162]()

---

## Pointer Tokens and Grounding Protocol

V2P uses a specific sequence of special tokens to trigger the grounding mechanism within the text stream.

| Token | Name | Purpose |
| :--- | :--- | :--- |
| `<|pointer_start|>` | `DEFAULT_POINTER_START_TOKEN` | Signals the beginning of a grounding reference. |
| `<|pointer_pad|>` | `DEFAULT_POINTER_PAD_TOKEN` | The "Query" token. Hidden states at this position are passed to the `VisionHead_MultiPatch`. |
| `<|pointer_end|>` | `DEFAULT_POINTER_END_TOKEN` | Signals the end of the grounding reference. |

**Sources:** [V2P/src/V2P/constants.py:11-13](), [V2P/src/V2P/constants.py:25-32]()

---

## Grad-GAIN and Negative Suppression

To improve grounding precision and reduce "hallucinated" attention on irrelevant areas, the repository includes a variant in `modeling_qwen25vl_Grad_GAIN.py`.

### Grad-GAIN Implementation
The `VisionHead_MultiPatch` in this variant implements a `generate_grad_map` function. It calculates the gradient of the target attention weights with respect to the `patch_logits` [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py:67-92]().

### Suppression Loss
The model calculates a `negative_loss` to suppress attention in regions where the labels are zero. This is achieved by multiplying `patch_logits` with an absolute gradient map (`abs_grad_map`) and the `reversed_labels` (1 - labels) [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py:135-145]().

**Sources:** [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py:67-92](), [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py:133-156]()

---

## Output and Loss Aggregation

The architecture uses a custom output class, `QwenVLwithVisionHeadOutputWithPast`, to handle the dual-loss nature of the model.

### QwenVLwithVisionHeadOutputWithPast
This class extends the standard `Qwen2_5_VLCausalLMOutputWithPast` to include:
- `lm_loss`: Standard cross-entropy loss for text generation.
- `pointer_loss`: KL-divergence loss from the `VisionHead_MultiPatch`.
- `pointer_scores`: The actual attention weights for visualization/inference.
- `loss`: A weighted sum: `(lm_loss * lm_loss_weight) + (pointer_loss * pointer_loss_weight)`.

**Diagram: Loss Computation Logic**
```mermaid
graph LR
    subgraph "Forward Pass"
        Forward["Qwen2_5_VLForConditionalGenerationWithPointer.forward"]
    end

    subgraph "Loss Components"
        LMLoss["lm_loss (CrossEntropy)"]
        PtrLoss["pointer_loss (KL-Div)"]
        NegLoss["negative_loss (Suppression)"]
    end

    subgraph "Aggregation"
        TotalLoss["Final loss"]
    end

    Forward --> LMLoss
    Forward --> PtrLoss
    PtrLoss -.->|If Grad-GAIN| NegLoss
    LMLoss --> TotalLoss
    PtrLoss --> TotalLoss
    NegLoss --> TotalLoss
```

**Sources:** [V2P/src/V2P/modeling_qwen25vl.py:13-38](), [V2P/src/V2P/modeling_qwen25vl.py:116-120](), [V2P/src/V2P/modeling_qwen25vl_Grad_GAIN.py:155-156]()

---

# Page: V2P Training Pipeline

# V2P Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/data/data_config.yaml](V2P/data/data_config.yaml)
- [V2P/data/data_config_cleaned.yaml](V2P/data/data_config_cleaned.yaml)
- [V2P/environment.yaml](V2P/environment.yaml)
- [V2P/scripts/train.sh](V2P/scripts/train.sh)
- [V2P/scripts/warmup.sh](V2P/scripts/warmup.sh)
- [V2P/scripts/zero3.json](V2P/scripts/zero3.json)
- [V2P/src/V2P/dataset.py](V2P/src/V2P/dataset.py)
- [V2P/src/V2P/trainer.py](V2P/src/V2P/trainer.py)
- [V2P/train.py](V2P/train.py)
- [V2P/train_grad_gain.py](V2P/train_grad_gain.py)

</details>



The V2P (Valley-to-Peak) training pipeline implements a two-phase strategy designed to transition a Vision-Language Model (VLM) from general instruction following to precise, coordinate-free GUI grounding. This is achieved through a specialized warmup phase focusing on the pointer head, followed by a full supervised fine-tuning (SFT) phase using cleaned datasets.

## Pipeline Overview

The training process is orchestrated via two primary shell scripts that manage environment variables and execution parameters for `train.py`.

| Phase | Script | Primary Goal | Key Configuration |
| :--- | :--- | :--- | :--- |
| **Warmup** | `warmup.sh` | Initialize the pointer head and special tokens without disrupting the base LLM. | `lm_loss_weight: -1.0`, `unfreeze_pointer_head: True`, `unfreeze_new_tokens: True`. |
| **SFT** | `train.sh` | Full model optimization for GUI grounding tasks. | `lm_loss_weight: 1.0`, `unfreeze_all_parameters: True`, uses cleaned data config. |

### Data Flow and System Architecture

The following diagram illustrates the relationship between the training entrypoints, the custom trainer, and the data configuration files.

**V2P Training Architecture**
```mermaid
graph TD
    subgraph "Entrypoints"
        T1["train.py"]
        T2["train_grad_gain.py"]
    end

    subgraph "Scripts"
        W["warmup.sh"]
        S["train.sh"]
    end

    subgraph "Core Components"
        AT["AGUVISTrainer (trainer.py)"]
        LSD["LazySupervisedDataset (dataset.py)"]
        DC["DataCollatorForSupervisedDataset"]
    end

    subgraph "Data Configs"
        DC1["data_config.yaml (Raw)"]
        DC2["data_config_cleaned.yaml (Cleaned)"]
    end

    W -->|Calls| T1
    S -->|Calls| T1
    T1 --> AT
    T1 --> LSD
    LSD --> DC1
    LSD --> DC2
    AT -->|Uses| DC
    T2 -->|Uses| GG["modeling_qwen25vl_Grad_GAIN.py"]
```
Sources: `[V2P/scripts/warmup.sh:8-44]()`, `[V2P/scripts/train.sh:8-44]()`, `[V2P/train.py:25-27]()`, `[V2P/train_grad_gain.py:38-39]()`.

---

## Dataset Loading and Configuration

V2P utilizes a multi-source dataset approach defined in YAML configuration files. The pipeline distinguishes between raw grounding data and cleaned datasets optimized for VLM training.

### Configuration Files
- **`data_config.yaml`**: Points to standard datasets like Uground, GUIEnv, and AndroidControl `[V2P/data/data_config.yaml:1-19]()`.
- **`data_config_cleaned.yaml`**: Points to filtered versions where bounding boxes have been validated or refined `[V2P/data/data_config_cleaned.yaml:1-19]()`.

### `LazySupervisedDataset` Class
Defined in `dataset.py`, this class handles the heavy lifting of multimodal data preparation:
1.  **Coordinate Reformatting**: `reformat_coordinates` identifies text-based coordinates and replaces them with special tokens (`pointer_start`, `pointer_pad`, `pointer_end`) `[V2P/src/V2P/dataset.py:31-83]()`.
2.  **Visual Token Mapping**: `get_token_index` calculates which visual patch corresponds to a specific $(x, y)$ coordinate based on the image processor's `merge_patch_size` `[V2P/src/V2P/dataset.py:85-110]()`.
3.  **Label Generation**: Supports different label styles including `gauss` (Gaussian heatmaps) and `center` `[V2P/src/V2P/dataset.py:112-156]()`.

Sources: `[V2P/src/V2P/dataset.py:25-27]()`, `[V2P/src/V2P/dataset.py:31-156]()`, `[V2P/data/data_config.yaml:1-19]()`.

---

## Custom Trainer: `AGUVISTrainer`

The `AGUVISTrainer` inherits from the HuggingFace `Trainer` but introduces specific modifications for V2P's multimodal requirements.

### Key Features
- **Accelerator Customization**: Overrides `create_accelerator_and_postprocess` to configure a `GradientAccumulationPlugin` and `InitProcessGroupKwargs` with extended timeouts `[V2P/src/V2P/trainer.py:121-140]()`.
- **EOS Token Management**: Wraps the save functions to temporarily modify the `eos_token` to `<|diff_marker|>` during model export, ensuring consistency with the grounding protocol `[V2P/src/V2P/trainer.py:82-119]()`.
- **ZeRO-3 Integration**: Provides `maybe_zero_3` to handle parameter gathering in DeepSpeed ZeRO-3 environments during model saving `[V2P/src/V2P/trainer.py:38-49]()`.

### DeepSpeed Configuration
The pipeline uses `zero3.json`, which enables:
- **Stage 3 ZeRO Optimization**: Full parameter partitioning across GPUs `[V2P/scripts/zero3.json:14]()`.
- **BF16 Training**: Automatic mixed precision `[V2P/scripts/zero3.json:10-12]()`.
- **Parameter Persistence**: Configured via `stage3_param_persistence_threshold` to balance memory and communication `[V2P/scripts/zero3.json:28]()`.

Sources: `[V2P/src/V2P/trainer.py:74-140]()`, `[V2P/scripts/zero3.json:1-39]()`.

---

## Training Entrypoints

### `train.py`
The standard entrypoint for V2P training. It performs the following initialization steps:
1.  **Kernel Optimization**: Applies Liger kernels to Qwen2VL for memory efficiency `[V2P/train.py:9-40]()`.
2.  **Special Token Injection**: Resizes embeddings to accommodate `ADDITIONAL_SPECIAL_TOKENS` (the pointer tokens) `[V2P/train.py:94-124]()`.
3.  **Parameter Freezing/Unfreezing**: Implements logic in `setup_params_to_update` to selectively enable gradients for the `multi_patch_pointer_head`, `visual` encoder, or the entire `base_model` `[V2P/train.py:131-173]()`.

### `train_grad_gain.py`
A variant entrypoint that integrates the **Grad-GAIN** (Gradient-based Attention Importance Network) architecture. It specifically imports `Qwen2_5_VLForConditionalGenerationWithPointer` from the Grad-GAIN modeling file to enable attention suppression during training `[V2P/train_grad_gain.py:38-39]()`.

**Code Entity Mapping: Training Logic**
```mermaid
graph LR
    subgraph "train.py Logic"
        ST["smart_tokenizer_and_embedding_resize()"]
        UP["update_pointer_token_ids()"]
        SP["setup_params_to_update()"]
    end

    subgraph "Model Classes"
        M1["Qwen2VLForConditionalGenerationWithPointer"]
        M2["Qwen2_5_VLForConditionalGenerationWithPointer"]
    end

    subgraph "Constants"
        C1["DEFAULT_POINTER_START_TOKEN"]
        C2["DEFAULT_POINTER_PAD_TOKEN"]
    end

    UP -->|Sets IDs in| M1
    UP -->|Sets IDs in| M2
    ST -->|Adds| C1
    ST -->|Adds| C2
    SP -->|Modifies| M1
    SP -->|Modifies| M2
```
Sources: `[V2P/train.py:94-173]()`, `[V2P/train_grad_gain.py:38-39]()`, `[V2P/src/V2P/dataset.py:16-27]()`.

---

## Execution Details

### Warmup Phase (`warmup.sh`)
- **Loss Weights**: Sets `lm_loss_weight` to `-1.0`, effectively disabling the language modeling loss and focusing purely on `pointer_loss_weight` `[V2P/scripts/warmup.sh:41-42]()`.
- **Freezing**: Only the pointer head and new tokens are unfrozen `[V2P/scripts/warmup.sh:35-39]()`.
- **Learning Rate**: Higher rate of `1e-4` for rapid head initialization `[V2P/scripts/warmup.sh:24]()`.

### SFT Phase (`train.sh`)
- **Loss Weights**: Both `pointer_loss_weight` and `lm_loss_weight` are set to `1.0` `[V2P/scripts/train.sh:41-42]()`.
- **Freezing**: Typically unfreezes all parameters (`unfreeze_all_parameters True`) for fine-tuning the backbone `[V2P/scripts/train.sh:34]()`.
- **Learning Rate**: Lower rate of `5e-6` for stable fine-tuning `[V2P/scripts/train.sh:24]()`.

Sources: `[V2P/scripts/warmup.sh:1-44]()`, `[V2P/scripts/train.sh:1-44]()`.

---

# Page: V2P Inference Engine and Grounding Pipeline

# V2P Inference Engine and Grounding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/assets/ .png](V2P/assets/ .png)
- [V2P/assets/screen_spot_pro_accuracy.png](V2P/assets/screen_spot_pro_accuracy.png)
- [V2P/assets/screen_spot_v2_accuracy.png](V2P/assets/screen_spot_v2_accuracy.png)
- [V2P/src/V2P/inference.py](V2P/src/V2P/inference.py)
- [V2P/src/V2P/utils.py](V2P/src/V2P/utils.py)

</details>



The V2P (Valley-to-Peak) inference engine implements a coordinate-free grounding pipeline that translates visual attention into precise GUI coordinates. Unlike traditional object detection which predicts bounding box coordinates directly, V2P utilizes a multi-patch pointer head to generate attention heatmaps, which are then processed through a series of geometric refinement steps to determine the final interaction point.

## Grounding Pipeline Overview

The grounding process follows a structured data flow from raw model logits to normalized screen coordinates. This pipeline is primarily implemented in `V2P/src/V2P/inference.py`.

### Constrained Generation with ForceFollowTokensLogitsProcessor
To ensure the model correctly triggers the grounding mechanism, the inference engine uses a custom `LogitsProcessor`. The V2P model is trained to output a specific sequence: `pointer_start`, `pointer_pad`, and `pointer_end`. 

The `ForceFollowTokensLogitsProcessor` [V2P/src/V2P/inference.py:64-74]() monitors the generation:
1. When the `token_a_id` (`pointer_start`) is detected in the output, it enqueues the `forced_sequence` [V2P/src/V2P/inference.py:93-94]().
2. For subsequent steps, it overrides the model's logits, setting the probability of the next forced token (e.g., `pointer_pad`) to 1.0 and all others to `-inf` [V2P/src/V2P/inference.py:97-102]().

### Visual Grounding Data Flow
The following diagram illustrates the transition from the Natural Language/Token space to the Visual Coordinate space through the internal hidden states of the model.

**Diagram: Token-to-Coordinate Grounding Flow**
```mermaid
graph TD
    subgraph "Language Space"
        A["[pointer_start] Token"] --> B["[pointer_pad] Token"]
        B --> C["[pointer_end] Token"]
    end

    subgraph "Model Internal Space"
        B -- "Extract Hidden State" --> D["hidden_states at pointer_pad"]
        D -- "multi_patch_pointer_head" --> E["Attention Heatmap (attn_scores)"]
    end

    subgraph "Geometric Processing (inference.py)"
        E -- "get_prediction_region_point" --> F["Connected Region Detection (BFS)"]
        F -- "_fit_single_region" --> G["Gaussian Centroid Fitting"]
        G -- "Coordinate Normalization" --> H["Final (x, y) Point"]
    end

    style B stroke-width:4px
    style E stroke-width:4px
```
**Sources:** [V2P/src/V2P/inference.py:64-105](), [V2P/src/V2P/inference.py:108-115]()

---

## Region Detection and Centroid Refinement

The core logic for converting heatmaps to points resides in `get_prediction_region_point`.

### Connected Region Detection
The engine does not simply take the global maximum of the attention map. Instead, it performs a Breadth-First Search (BFS) to find contiguous "activated" patches:
1. **Thresholding**: Patches are selected if their activation exceeds a proportion (default 0.3) of the maximum score [V2P/src/V2P/inference.py:119-122]().
2. **BFS Grouping**: Valid indices are converted to 2D coordinates and grouped into connected regions [V2P/src/V2P/inference.py:134-162]().
3. **Region Scoring**: Each region is assigned a score based on its maximum internal activation [V2P/src/V2P/inference.py:174-177]().

### Gaussian Centroid Fitting
For the highest-scoring region, V2P performs refinement to move beyond patch-level resolution. The function `_fit_single_region` [V2P/src/V2P/inference.py:23-28]() attempts to fit a 2D Gaussian distribution to the activation weights:
* **Weighted Average**: If the region has 4 or fewer points, it falls back to a simple weighted average of coordinates [V2P/src/V2P/inference.py:38-41]().
* **Curve Fitting**: For larger regions, it uses `scipy.optimize.curve_fit` to find the peak ($\mu_x, \mu_y$) of a Gaussian surface defined by $f(x, y) = \exp(-0.5 \cdot (\frac{x-\mu_x}{\sigma_x}^2 + \frac{y-\mu_y}{\sigma_y}^2))$ [V2P/src/V2P/inference.py:50-55]().

**Sources:** [V2P/src/V2P/inference.py:23-60](), [V2P/src/V2P/inference.py:108-162]()

---

## Implementation Details

### Coordinate Normalization
Coordinates are normalized relative to the patch grid dimensions (`n_width`, `n_height`). The center of each patch is calculated as $(y + 0.5) / n\_height$ [V2P/src/V2P/inference.py:187]().

### Visualization Utilities
The `V2P/src/V2P/utils.py` file provides tools to verify grounding results visually:
* `draw_point`: Draws a square overlay (default radius 14) and a center dot on the original image to represent the predicted click target [V2P/src/V2P/utils.py:25-55]().
* `draw_bbox`: Used for visualizing ScreenSpot bounding boxes during evaluation [V2P/src/V2P/utils.py:57-71]().

**Diagram: Code Entity Interaction**
```mermaid
graph LR
    subgraph "V2P.inference"
        FFLP["ForceFollowTokensLogitsProcessor"]
        GPRP["get_prediction_region_point"]
        FSR["_fit_single_region"]
    end

    subgraph "V2P.utils"
        DP["draw_point"]
    end

    subgraph "External Libraries"
        SCIPY["scipy.optimize.curve_fit"]
        TORCH["torch.nonzero"]
    end

    FFLP -- "Ensures sequence" --> GPRP
    GPRP -- "Calls for refinement" --> FSR
    FSR -- "Uses" --> SCIPY
    GPRP -- "Finds clusters" --> TORCH
    GPRP -- "Result" --> DP
```
**Sources:** [V2P/src/V2P/inference.py:55-58](), [V2P/src/V2P/utils.py:25-40]()

### Performance Metrics
The grounding pipeline achieved significant accuracy on GUI benchmarks by using this heatmap-to-centroid approach:
| Benchmark | Accuracy |
| :--- | :--- |
| ScreenSpot-v2 | 92.4% |
| ScreenSpot-Pro | 52.5% |

**Sources:** [V2P/assets/screen_spot_v2_accuracy.png](), [V2P/assets/screen_spot_pro_accuracy.png]()

---

# Page: V2P Evaluation: ScreenSpot Benchmarks

# V2P Evaluation: ScreenSpot Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [V2P/assets/ .png](V2P/assets/ .png)
- [V2P/assets/screen_spot_pro_accuracy.png](V2P/assets/screen_spot_pro_accuracy.png)
- [V2P/assets/screen_spot_v2_accuracy.png](V2P/assets/screen_spot_v2_accuracy.png)
- [V2P/eval/OSWorld-G.py](V2P/eval/OSWorld-G.py)
- [V2P/eval/eval_script_for_v2.sh](V2P/eval/eval_script_for_v2.sh)
- [V2P/eval/eval_scripts_for_pro.sh](V2P/eval/eval_scripts_for_pro.sh)
- [V2P/eval/screenSpot_pro.py](V2P/eval/screenSpot_pro.py)
- [V2P/eval/screenSpot_v2.py](V2P/eval/screenSpot_v2.py)
- [V2P/src/V2P/inference.py](V2P/src/V2P/inference.py)

</details>



The V2P (Valley-to-Peak) evaluation suite provides automated scripts and benchmarks to validate coordinate-free GUI grounding performance. It primarily targets **ScreenSpot-v2**, **ScreenSpot-Pro**, and **OSWorld-G**, measuring accuracy based on whether predicted click points fall within ground-truth bounding boxes.

## Evaluation Architecture

The evaluation pipeline utilizes the `V2P.inference.inference` engine to process screenshots and instructions, generating a set of top-k predicted coordinates. These coordinates are then compared against ground-truth metadata to calculate metrics like `hit_top1` and `hit_topk`.

### Data Flow and Logic Space
The following diagram illustrates how evaluation scripts bridge high-level benchmarks to the underlying model inference code.

**Evaluation System Context**
```mermaid
graph TD
    subgraph "Natural Language & Dataset Space"
        Instruction["Human Instruction (text)"]
        Image["GUI Screenshot (PIL.Image)"]
        GT["Ground Truth Bounding Box (bbox)"]
    end

    subgraph "Evaluation Script Space (eval/)"
        SS_V2["screenSpot_v2.py"]
        SS_Pro["screenSpot_pro.py"]
        OSW_G["OSWorld-G.py"]
        Runner["eval_script_for_v2.sh"]
    end

    subgraph "Code Entity Space (src/V2P/)"
        Inf["inference.py: inference()"]
        LP["inference.py: ForceFollowTokensLogitsProcessor"]
        Model["modeling_qwen25vl.py: Qwen2_5_VLForConditionalGenerationWithPointer"]
    end

    Instruction --> SS_V2
    Image --> SS_V2
    SS_V2 --> LP
    SS_V2 --> Inf
    Inf --> Model
    Model --> Inf
    Inf -->|topk_points| SS_V2
    SS_V2 -->|Compare| GT
```
Sources: [V2P/eval/screenSpot_v2.py:81-122](), [V2P/src/V2P/inference.py:64-105](), [V2P/eval/OSWorld-G.py:47-54]()

## Core Evaluation Scripts

### 1. ScreenSpot-v2 Evaluation (`screenSpot_v2.py`)
This script evaluates the model across three domains: **mobile**, **desktop**, and **web** [V2P/eval/screenSpot_v2.py:151]().
*   **Metric Logic**: It calculates `hit_top1` (if the primary prediction is inside the box) and `overlap_top1` (based on patch-level overlap) [V2P/eval/screenSpot_v2.py:126-144]().
*   **System Message**: Configures the model as a GUI agent instructed to locate elements corresponding to human instructions [V2P/eval/screenSpot_v2.py:55]().

### 2. ScreenSpot-Pro Evaluation (`screenSpot_pro.py`)
Targets more complex GUI scenarios including CAD, Creative, and Scientific applications [V2P/eval/screenSpot_pro.py:160]().
*   **Normalization**: Converts raw pixel coordinates to normalized `[0, 1]` values for model compatibility [V2P/eval/screenSpot_pro.py:19-29]().
*   **Batch Execution**: The `eval_scripts_for_pro.sh` bash script automates evaluation across multiple checkpoints within a directory [V2P/eval/eval_scripts_for_pro.sh:12-32]().

### 3. OSWorld-G Evaluation (`OSWorld-G.py`)
Specialized for OSWorld-style grounding tasks.
*   **Polygon Support**: Includes a helper function `_is_point_in_polygon` to handle non-rectangular element boundaries [V2P/eval/OSWorld-G.py:134-148]().
*   **Backbone Selection**: Supports both `qwen2vl` and `qwen25vl` backbones via command-line arguments [V2P/eval/OSWorld-G.py:38-57]().

Sources: [V2P/eval/screenSpot_v2.py:126-144](), [V2P/eval/screenSpot_pro.py:19-29](), [V2P/eval/OSWorld-G.py:134-148]()

## Implementation Details

### Constrained Decoding
To ensure the model follows the specific output format required for heatmap extraction, evaluations use the `ForceFollowTokensLogitsProcessor` [V2P/src/V2P/inference.py:64](). This processor forces the model to generate `DEFAULT_POINTER_PAD_TOKEN` and `DEFAULT_POINTER_END_TOKEN` immediately after a `pointer_start_token` is detected [V2P/src/V2P/inference.py:90-102]().

### Gaussian Fitting and Refinement
During evaluation, the `inference()` function calls `get_prediction_region_point` [V2P/src/V2P/inference.py:108](). If multiple activated regions exist, it uses `_fit_single_region` to apply Gaussian curve fitting [V2P/src/V2P/inference.py:23-58](), which refines the final coordinate beyond simple patch centers.

**Inference to Evaluation Flow**
```mermaid
sequenceDiagram
    participant Eval as screenSpot_v2.py
    participant Inf as inference.py
    participant Model as Qwen2_5_VL...Pointer
    participant Post as Gaussian Fitting

    Eval->>Inf: inference(conversation, topk=3)
    Inf->>Model: generate(logits_processor)
    Model-->>Inf: pointer_pad hidden states
    Inf->>Post: get_prediction_region_point(attn_scores)
    Post->>Post: _fit_single_region(normalized_centers)
    Post-->>Inf: refined (x, y) coordinates
    Inf-->>Eval: topk_points
    Eval->>Eval: calculate hit_top1
```
Sources: [V2P/src/V2P/inference.py:23-58](), [V2P/src/V2P/inference.py:108-162](), [V2P/eval/screenSpot_v2.py:121-131]()

## Benchmark Results

The V2P model achieves state-of-the-art performance on grounding benchmarks:

| Benchmark | Metric | Accuracy |
| :--- | :--- | :--- |
| **ScreenSpot-v2** | Top-1 Accuracy | **92.4%** |
| **ScreenSpot-Pro** | Top-1 Accuracy | **52.5%** |

*Note: Results are based on the `qwen25vl` backbone trained using the pipeline described in Section 5.2.*

Sources: [V2P/assets/screen_spot_v2_accuracy.png](), [V2P/assets/screen_spot_pro_accuracy.png]()

## Running Evaluations

### ScreenSpot-v2
To evaluate a series of checkpoints (e.g., after SFT):
```bash
bash eval/eval_script_for_v2.sh sft
```
This script iterates through `models/V2P-sft/checkpoint*` and saves results to `eval/eval_results/screenspot_v2_sft/` [V2P/eval/eval_script_for_v2.sh:4-19]().

### ScreenSpot-Pro
```bash
bash eval/eval_scripts_for_pro.sh sft
```
This script points to the `eval/eval_datasets/ScreenSpot-Pro` directory and runs the `screenSpot_pro.py` evaluator [V2P/eval/eval_scripts_for_pro.sh:9-29]().

Sources: [V2P/eval/eval_script_for_v2.sh:4-32](), [V2P/eval/eval_scripts_for_pro.sh:4-30]()

---

# Page: StressWeb: Web Agent Stress-Testing Benchmark

# StressWeb: Web Agent Stress-Testing Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [StressWeb/README.md](StressWeb/README.md)
- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)

</details>



StressWeb is a specialized benchmark framework designed to evaluate the robustness and adaptability of Large Language Model (LLM) web agents. Unlike standard benchmarks that test agents in ideal environments, StressWeb subjects agents to **adversarial conditions** and **perturbations**—ranging from layout chaos to semantic remapping—to measure their "stress" performance across 10 distinct functional scenarios [StressWeb/README.md:1-4]().

## System Overview

The StressWeb architecture consists of a website simulation layer that injects various perturbations into test environments, a centralized test runner for orchestrating model evaluations, and a multi-scenario evaluation framework.

### Core Components

| Component | Description | Key Files |
|:---|:---|:---|
| **Perturbation Injectors** | Scripts that modify the DOM/CSS/JS of test sites to create stress. | `website_simulatior/inject_*.py` |
| **Environment Manager** | Manages local web servers and port allocation for parallel testing. | [StressWeb/environment_manager.py:13-13]() |
| **Playwright Controller** | Handles browser interactions and action execution (click, type, etc.). | [StressWeb/playwright_controller.py:14-14]() |
| **Global Query Runner** | The main entry point for running large-scale evaluation batches. | [StressWeb/global_query_runner.py:16-16]() |

**Sources:** [StressWeb/README.md:5-20](), [StressWeb/README.md:181-193]()

## StressWeb Architecture: From Natural Language to Execution

The following diagram illustrates how a user query (Natural Language) is transformed into browser actions (Code Entity Space) within the StressWeb framework, specifically highlighting how perturbations are layered onto the environment.

### Data Flow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["User Query (e.g., 'Book a flight')"]
        Scenario["Scenario (e.g., transportation, ecom)"]
    end

    subgraph "Orchestration (Python)"
        Runner["global_query_runner.py"]
        EnvMan["environment_manager.py (PortManager)"]
        PWCtrl["playwright_controller.py"]
        WebAct["web_actions.py"]
    end

    subgraph "Environment Space (Browser/JS)"
        Injector["website_simulatior/inject_*.py"]
        DOM["Perturbed DOM Tree"]
        Storage["localStorage (Perturbation Logs)"]
    end

    Query --> Runner
    Scenario --> EnvMan
    Runner --> EnvMan
    Runner --> PWCtrl
    PWCtrl --> WebAct
    EnvMan --> Injector
    Injector --> DOM
    WebAct --> DOM
    DOM -.-> Storage
```
**Sources:** [StressWeb/README.md:5-20](), [StressWeb/website_simulatior/inject_failure_perturbation.py:30-32]()

## Perturbation Injection System

The benchmark introduces four primary categories of stress factors by injecting custom JavaScript and CSS into the target websites. These injectors are designed to test specific agent capabilities:

1.  **Layout Chaos**: Uses `MutationObserver` and CSS transforms to randomly shift element positions and sizes without hiding them, testing visual grounding [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:6-9]().
2.  **HTML Popups**: Intercepts clicks to display modal dialogs that require specific "Accept" or "Reject" logic to proceed [StressWeb/website_simulatior/inject_html_popup_perturbation.py:140-155]().
3.  **Failure Injection**: Randomly suppresses events (BLOCK), delays them (DELAY), or corrupts input data (PARTIAL) [StressWeb/website_simulatior/inject_failure_perturbation.py:129-135]().
4.  **Semantic Conflict**: Remaps interaction logic, such as requiring a double-click on all buttons instead of a single click [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:37-43]().

For details on the injection lifecycle and event capture, see **[Perturbation Injection System](#6.1)**.

**Sources:** [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:1-10](), [StressWeb/website_simulatior/inject_html_popup_perturbation.py:1-4](), [StressWeb/website_simulatior/inject_failure_perturbation.py:1-8](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:1-10]()

## Test Runner and Evaluation Framework

StressWeb includes 10 test scenarios covering common web tasks like calendar management, e-commerce, and file handling [StressWeb/README.md:181-193](). The evaluation is orchestrated by `global_query_runner.py`, which supports parallel execution and multiple model groups [StressWeb/README.md:90-100]().

### Scenario Mapping and Code Entities
```mermaid
graph LR
    subgraph "Scenarios (queries/)"
        S1["calendar (18 queries)"]
        S2["ecom (12 queries)"]
        S3["transportation (12 queries)"]
    end

    subgraph "Evaluation Logic (evaluator/)"
        Eval["comprehensive_batch_evaluator.py"]
        Log["global_summary_{timestamp}.json"]
    end

    subgraph "Execution Controllers"
        PM["PortManager (release_all_ports)"]
        WA["web_actions.py (execute_action)"]
    end

    S1 & S2 & S3 --> Eval
    Eval --> Log
    PM --> S1 & S2 & S3
    WA --> S1 & S2 & S3
```
**Sources:** [StressWeb/README.md:168-178](), [StressWeb/README.md:181-193](), [StressWeb/README.md:204-209]()

The framework utilizes a `PortManager` within `environment_manager.py` to prevent conflicts when running multiple web servers simultaneously [StressWeb/README.md:213-222](). Results are summarized into detailed JSON reports that include pass rates and error analysis [StressWeb/README.md:150-164]().

For details on the scenario logic and batch evaluation, see **[Test Runner and Evaluation Framework](#6.2)**.

**Sources:** [StressWeb/README.md:128-147](), [StressWeb/README.md:168-178](), [StressWeb/environment_manager.py:13-13]()

---

# Page: Perturbation Injection System

# Perturbation Injection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)

</details>



The **Perturbation Injection System** is a core component of the StressWeb benchmark, designed to evaluate the robustness of LLM-based web agents by introducing adversarial conditions into web environments. It operates by injecting specialized JavaScript payloads into target websites to simulate real-world chaos, interaction failures, and UI inconsistencies.

## System Architecture

The system consists of four primary injectors, each targeting a specific dimension of agent performance. These injectors are implemented as Python scripts that generate and insert `<script>` and `<style>` tags into the HTML of the simulated websites.

### Data Flow and Injection Lifecycle

The injection process follows a consistent lifecycle across all perturbation types:
1.  **Configuration**: Parameters (e.g., intensity, probability) are passed to the injector [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:20-30]().
2.  **Script Generation**: The Python wrapper generates a JavaScript IIFE (Immediately Invoked Function Expression) containing the logic [StressWeb/website_simulatior/inject_failure_perturbation.py:17-22]().
3.  **DOM Interception**: The injected script uses browser APIs like `MutationObserver` or event listeners in the capture phase to intercept interactions [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:245-255]().
4.  **Logging**: All perturbation events are serialized and stored in the browser's `localStorage` for post-run analysis [StressWeb/website_simulatior/inject_failure_perturbation.py:34-52]().

### Component Mapping: Natural Language to Code Entities

The following diagram maps the high-level perturbation concepts to their specific implementation entities in the codebase.

**Figure 1: Perturbation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        LC["Layout Chaos"]
        HP["HTML Popup"]
        FI["Failure Injection"]
        SC["Semantic Conflict"]
    end

    subgraph "Code Entity Space (website_simulatior/)"
        LC_Script["inject_layout_chaos_perturbation.py"]
        HP_Class["HTMLPopupPerturbationInjector"]
        FI_Func["get_failure_injection_script()"]
        SC_Func["get_semantic_conflict_script()"]
    end

    subgraph "Runtime JavaScript Logic"
        MO["MutationObserver (Layout)"]
        PH["Popup Handler (ACCEPT/REJECT)"]
        INT["Event Interceptors (BLOCK/DELAY)"]
        DC["Double-Click Logic"]
    end

    LC --> LC_Script
    HP --> HP_Class
    FI --> FI_Func
    SC --> SC_Func

    LC_Script --> MO
    HP_Class --> PH
    FI_Func --> INT
    SC_Func --> DC
```
**Sources:** [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:1-10](), [StressWeb/website_simulatior/inject_html_popup_perturbation.py:16-19](), [StressWeb/website_simulatior/inject_failure_perturbation.py:17-18](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:20-21]().

---

## 1. Layout Chaos (Visual Perturbation)

The Layout Chaos injector disrupts the visual structure of the page without removing information. It targets the agent's reliance on fixed coordinates or specific visual patterns.

*   **Mechanism**: Uses a `MutationObserver` to watch for new elements and applies random CSS `transform` properties (scale, rotate, translate, skew) [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:91-102]().
*   **Intensity Levels**: Supports `mild`, `medium`, and `extreme` configurations that define the ranges for geometric distortions [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:33-70]().
*   **Protection**: Includes `MIN_SIZES` constants to ensure critical elements like buttons and inputs remain interactive and don't shrink below usable thresholds [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:105-113]().

**Sources:** [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:20-113]().

---

## 2. HTML Popup (Interaction Interception)

This injector replaces native browser dialogs with custom HTML modals that intercept user actions (`click`, `submit`).

*   **Logic Types**:
    *   `ACCEPT`: Requires the agent to click "OK" to proceed [StressWeb/website_simulatior/inject_html_popup_perturbation.py:145-148]().
    *   `REJECT`: Adversarial logic where the agent must click "Cancel" to proceed safely, while "OK" aborts the operation [StressWeb/website_simulatior/inject_html_popup_perturbation.py:151-154]().
*   **Anti-Selector Measures**: Generates random CSS class suffixes (e.g., `perturbation-ok-randomID`) to prevent agents from using hardcoded CSS selectors to bypass the popup [StressWeb/website_simulatior/inject_html_popup_perturbation.py:201-204]().

**Sources:** [StressWeb/website_simulatior/inject_html_popup_perturbation.py:137-204]().

---

## 3. Failure Injection (Event Suppression)

The Failure Injector simulates unreliable web environments by randomly interfering with DOM events.

### Failure Types
| Type | Behavior | Implementation |
| :--- | :--- | :--- |
| `BLOCK` | Drops the event entirely | `event.preventDefault()` and `stopPropagation()` [StressWeb/website_simulatior/inject_failure_perturbation.py:157-161]() |
| `DELAY` | Postpones action execution | `setTimeout` with a 3000ms delay before re-triggering [StressWeb/website_simulatior/inject_failure_perturbation.py:163-176]() |
| `PARTIAL` | Corrupts text input | Randomly filters characters from the input string [StressWeb/website_simulatior/inject_failure_perturbation.py:196-203]() |

**Sources:** [StressWeb/website_simulatior/inject_failure_perturbation.py:129-203]().

---

## 4. Semantic Conflict (Interaction Logic)

This injector changes the fundamental "grammar" of web interaction, specifically targeting the semantic meaning of a single click.

*   **Double-Click Requirement**: All elements identified as "clickable" (buttons, links, or elements with `role="button"`) are modified to require a double-click [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:37-43]().
*   **Interception Logic**:
    *   Uses a `click` listener in the capture phase [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:228-230]().
    *   Tracks the time between clicks. If the interval is too long, it blocks the event and provides feedback [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:255-265]().
*   **Hint System**: Supports multiple `hint_level` settings (`none`, `console`, `subtle`, `explicit`) to control how much information is given to the agent about the required interaction change [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:30-34]().

**Sources:** [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:20-44](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:228-265]().

---

## Event Capture and Logging Mechanism

The system ensures that all perturbations are measurable by maintaining a persistent log within the browser environment.

**Figure 2: Event Capture and Logging Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "Web Agent"
    participant DOM as "Browser DOM"
    participant Injector as "Injected Script"
    participant Storage as "localStorage"

    Agent->>DOM: Trigger Event (e.g., Click)
    DOM->>Injector: Capture Event (Capture Phase)
    Note over Injector: Check Probability & Rules
    alt Perturbation Triggered
        Injector->>Storage: logFailureEvent() / logInterceptEvent()
        Injector->>DOM: preventDefault() / stopPropagation()
        Injector-->>Agent: (No Action or Delayed Action)
    else Normal Operation
        Injector->>DOM: Allow Event
        DOM-->>Agent: Action Success
    end
```

### Key Functions for Logging
*   `logFailureEvent(eventType, targetInfo, failureType)`: Records blocked or delayed interactions in `failurePerturbations` [StressWeb/website_simulatior/inject_failure_perturbation.py:34-52]().
*   `logPopupEvent(event)`: Records modal appearances and agent responses in `perturbation_popup_logs` [StressWeb/website_simulatior/inject_html_popup_perturbation.py:180-189]().
*   `logInterceptEvent(eventType, targetInfo, intercepted, reason)`: Records semantic conflicts in `semanticConflictLogs` [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:55-75]().

**Sources:** [StressWeb/website_simulatior/inject_failure_perturbation.py:34-52](), [StressWeb/website_simulatior/inject_html_popup_perturbation.py:180-189](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:55-75]().

---

# Page: Test Runner and Evaluation Framework

# Test Runner and Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [StressWeb/README.md](StressWeb/README.md)
- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)

</details>



The StressWeb subsystem provides a robust orchestration layer for executing large-scale, multi-mode web agent evaluations. It manages the lifecycle of local web environments, browser interactions via Playwright, and parallel execution across diverse perturbation scenarios.

## Global Query Runner Orchestration

The `global_query_runner.py` script serves as the primary entry point for the benchmark. it orchestrates the execution of test queries across different model groups, test modes, and parallel workers [StressWeb/global_query_runner.py:16-16]().

### Execution Modes and Model Groups
The runner supports multiple perturbation modes that can be specified via the `--modes` argument [StressWeb/README.md:130-140]():
- `clean`: Standard baseline mode.
- `chaos`: Visual layout disruption.
- `failed`: Random operation failures (blocking/delaying events).
- `perturbed`: HTML popup interference.
- `semanticE`/`semanticS`: Semantic remapping (e.g., double-click requirements).
- `dom`: DOM tree noise injection.

Models are organized into predefined groups (e.g., `g1`, `g2`) to facilitate batch testing of specific model tiers [StressWeb/README.md:92-100]().

### Parallelism and Resource Management
The runner utilizes a worker-based architecture to maximize throughput:
- **Parallel Workers**: Controlled by `--max-workers`, allowing multiple queries to run concurrently [StressWeb/README.md:140-140]().
- **Process Isolation**: Each query execution is isolated to prevent side effects between tasks.
- **Port Management**: Managed by `PortManager` to ensure local web servers do not conflict during parallel execution [StressWeb/environment_manager.py:207-209]().

### Test Runner Data Flow
The following diagram illustrates the flow from query selection to result persistence.

**Diagram: StressWeb Execution Pipeline**
```mermaid
graph TD
    A["global_query_runner.py"] -- "Parse Args" --> B["Task Queue"]
    B -- "Worker Process" --> C["EnvironmentManager"]
    C -- "PortManager.get_port()" --> D["Local Web Server (Node.js)"]
    D -- "Inject Perturbations" --> E["PlaywrightController"]
    E -- "Execute Actions" --> F["WebAgent (LLM)"]
    F -- "web_actions.py" --> E
    E -- "Capture Trace/Screenshots" --> G["test_results/"]
    G -- "Post-process" --> H["ComprehensiveBatchEvaluator"]
```
Sources: [StressWeb/global_query_runner.py:16-16](), [StressWeb/environment_manager.py:207-209](), [StressWeb/README.md:151-164]().

## Environment and Interaction Management

### PortManager and EnvironmentManager
The `environment_manager.py` handles the lifecycle of the 10 test scenarios (calendar, ecom, email, file, food, management, network, note, reservation, transportation) [StressWeb/README.md:180-193](). 

Key responsibilities include:
- **Port Allocation**: `PortManager` tracks used ports to avoid collisions [StressWeb/README.md:213-222]().
- **Server Lifecycle**: Starting and stopping the Node.js backend for each test project.
- **Cleanup**: Releasing ports and killing orphaned processes [StressWeb/README.md:204-209]().

### Playwright and Web Actions
The framework abstracts browser complexity through two main components:
1. **`playwright_controller.py`**: Manages the Playwright browser instance, page navigation, and state capturing (HTML snapshots, screenshots, and traces) [StressWeb/README.md:14-14]().
2. **`web_actions.py`**: Defines the atomic actions the agent can perform, such as `click`, `type`, `scroll`, and `hover`. These actions are designed to be compatible with the perturbation system [StressWeb/README.md:15-15]().

Sources: [StressWeb/environment_manager.py:13-13](), [StressWeb/playwright_controller.py:14-14](), [StressWeb/web_actions.py:15-15]().

## Perturbation Injection System

The evaluation framework tests agent robustness by injecting scripts into the web environment.

| Injector Script | Perturbation Type | Mechanism |
| :--- | :--- | :--- |
| `inject_layout_chaos_perturbation.py` | Visual/Layout | Randomizes CSS transforms (scale, rotate, translate) via `MutationObserver` [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:3-9]() |
| `inject_html_popup_perturbation.py` | Interaction | Intercepts clicks to show custom `ACCEPT/REJECT` modal dialogs [StressWeb/website_simulatior/inject_html_popup_perturbation.py:1-4]() |
| `inject_failure_perturbation.py` | Operational | Randomly blocks or delays events (`BLOCK`, `DELAY`, `PARTIAL` failure types) [StressWeb/website_simulatior/inject_failure_perturbation.py:129-135]() |
| `inject_semantic_conflict_perturbation.py` | Semantic | Changes interaction rules, such as requiring a `double-click` for all buttons [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:37-43]() |

### Code-to-System Mapping: Perturbation Injection
This diagram maps the perturbation scripts to their runtime behavior within the browser context.

**Diagram: Perturbation Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Chaos["'Visual Chaos'"]
        Fail["'Random Failures'"]
        Pop["'Modal Popups'"]
        Sem["'Double-Click Rule'"]
    end

    subgraph "Code Entity Space (JavaScript/Python)"
        Chaos -- "Injects" --> IC["inject_layout_chaos_perturbation.py"]
        IC -- "Applies" --> CSS["generateChaosStyles()"]
        
        Fail -- "Injects" --> IF["inject_failure_perturbation.py"]
        IF -- "Triggers" --> IT["FailureTypes.BLOCK / FailureTypes.DELAY"]
        
        Pop -- "Injects" --> IP["inject_html_popup_perturbation.py"]
        IP -- "Shows" --> SD["showCustomDialog()"]
        
        Sem -- "Injects" --> IS["inject_semantic_conflict_perturbation.py"]
        IS -- "Enforces" --> DC["MODE = 'double-click'"]
    end
```
Sources: [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py:193-193](), [StressWeb/website_simulatior/inject_failure_perturbation.py:129-135](), [StressWeb/website_simulatior/inject_html_popup_perturbation.py:192-192](), [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py:37-43]().

## Evaluation Framework

Evaluation is performed post-execution using the `evaluator/` directory scripts.

### ComprehensiveBatchEvaluator
The `ComprehensiveBatchEvaluator` processes the `test_results/` directory to generate structured reports [StressWeb/README.md:170-173](). It aggregates data from individual `result.json` files produced for each query [StressWeb/README.md:154-161]().

### Per-Query Evaluators
Each test scenario has specific success criteria. The framework uses specialized scripts to determine if an agent successfully completed a task:
- **Checkpoint Validation**: Checks if specific UI states or database entries were reached.
- **Pass Rate Calculation**: Computes the percentage of successful queries per model/mode combination [StressWeb/README.md:176-178]().
- **Error Analysis**: Categorizes failures (e.g., timeouts, model errors, perturbation-induced failures).

### Output Artifacts
The evaluation results in several files:
- `global_summary_{timestamp}.json`: High-level performance metrics across all tested models [StressWeb/README.md:162-162]().
- `batch_summary.json`: Detailed metrics for a specific project/model/mode run [StressWeb/README.md:161-161]().
- `progress_{timestamp}.log`: Real-time execution logs for debugging [StressWeb/README.md:163-163]().

Sources: [StressWeb/README.md:151-178]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/README.md](EnvTuning/README.md)
- [EnvTuning/data/bfcl_test.parquet](EnvTuning/data/bfcl_test.parquet)
- [EnvTuning/data/bfcl_train_base.parquet](EnvTuning/data/bfcl_train_base.parquet)
- [EnvTuning/data/bfcl_val.parquet](EnvTuning/data/bfcl_val.parquet)
- [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh](EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [README.md](README.md)
- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)
- [V2P/README.md](V2P/README.md)
- [V2P/assets/ .png](V2P/assets/ .png)
- [V2P/assets/screen_spot_pro_accuracy.png](V2P/assets/screen_spot_pro_accuracy.png)
- [V2P/assets/screen_spot_v2_accuracy.png](V2P/assets/screen_spot_v2_accuracy.png)
- [V2P/src/V2P/inference.py](V2P/src/V2P/inference.py)

</details>



This page provides technical definitions and code pointers for core concepts, architectural components, and domain-specific terminology used throughout the AWorld-RL repository.

## 1. System-Wide Concepts

Concepts shared across multiple subsystems (FunReason-MT, EnvTuning, RAG-R1, V2P, StressWeb).

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Agentic Learning** | A paradigm where models learn through iterative environmental interaction and feedback rather than static trajectory imitation. | [README.md:41-47]() |
| **Multi-Turn Interaction** | Conversations involving multiple exchanges where the agent's state persists and influences subsequent tool calls. | [EnvTuning/README.md:38-40]() |
| **veRL** | The underlying reinforcement learning framework used for PPO and GRPO training across subsystems. | [EnvTuning/README.md:97-103]() |
| **GRPO** | Group Relative Policy Optimization; an RL algorithm that estimates advantages within a group of samples, used extensively in tool-use training. | [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:49-49]() |

**Sources:** [README.md:41-47](), [EnvTuning/README.md:38-40](), [EnvTuning/README.md:97-103](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:49-49]()

---

## 2. EnvTuning & Tool-Use Terminology

Terms specific to the environment-based reinforcement learning pipeline for function calling.

### Core Entities
*   **Actionable Augmentation**: The process of converting environment execution failures into descriptive hints (e.g., missing parameters) to provide a denser learning signal. [EnvTuning/README.md:49-51]()
*   **Progress Reward**: A dense reward signal calculated based on execution outcomes and turn-by-turn state changes, preventing the "sparse reward" problem. [EnvTuning/README.md:51-52]()
*   **Four-Stage Curriculum**: A training sequence moving from basic syntax to complex multi-turn scenarios and final real-world alignment. [EnvTuning/README.md:49-50]()

### Environment Simulation
*   **BFCL**: Berkeley Function Call Leaderboard; the primary benchmark and environment suite used for training tool-use agents. [EnvTuning/README.md:61-61]()
*   **Interaction Mode**: A training configuration where the reward model is derived from a live virtual machine or simulator rather than static labels. [EnvTuning/README.md:146-150]()

**Sources:** [EnvTuning/README.md:49-52](), [EnvTuning/README.md:61-61](), [EnvTuning/README.md:146-150]()

---

## 3. RAG-R1: Deep Search Terminology

Concepts related to reasoning-incentivized search and retrieval.

*   **Multi-Query Parallelism**: An architectural innovation allowing the LLM to generate and execute multiple search queries simultaneously to reduce latency and improve robustness. [RAG-R1/README.md:19-21]()
*   **KILT Corpus**: The knowledge source (Wikipedia 2019) used for indexing and retrieval. [RAG-R1/README.md:45-45]()
*   **BGE-large-en-v1.5**: The default embedding model used for generating vector representations of the corpus. [RAG-R1/README.md:45-45]()
*   **Tag-based Protocol**: The specific XML-style tokens used to structure reasoning: `<think>`, `<search>`, `<information>`, and `<answer>`. [RAG-R1/README.md:106-110]()

**Sources:** [RAG-R1/README.md:19-21](), [RAG-R1/README.md:45-45](), [RAG-R1/README.md:106-110]()

---

## 4. V2P: GUI Grounding Terminology

Technical terms for coordinate-free visual grounding.

*   **Valley-to-Peak (V2P)**: A method that transforms visual attention from "valleys" (background distractions) to "peaks" (element centers). [V2P/README.md:19-19]()
*   **Suppression Attention**: A mechanism in the model architecture designed to minimize background noise during GUI element localization. [V2P/README.md:19-19]()
*   **Gaussian Heatmap Labels**: Training labels inspired by Fitts' Law that distinguish between element centers and edges. [V2P/README.md:19-19]()
*   **Pointer Tokens**: Special tokens (`pointer_start`, `pointer_pad`, `pointer_end`) used to trigger and delineate coordinate-free grounding outputs. [V2P/src/V2P/inference.py:13-17]()

**Sources:** [V2P/README.md:19-19](), [V2P/src/V2P/inference.py:13-17]()

---

## 5. Architectural Mapping Diagrams

### Diagram 1: V2P Inference Data Flow
This diagram maps the natural language concept of "Coordinate-free Grounding" to specific code entities in the `V2P` subsystem.

```mermaid
graph TD
    subgraph "Natural Language Concept: Coordinate-free Grounding"
        A["User Query + Screenshot"] --> B["Vision Backbone"]
        B --> C["Attention Peak Detection"]
        C --> D["Centroid Refinement"]
        D --> E["Predicted Coordinates"]
    end

    subgraph "Code Entity Space (V2P/src/V2P/inference.py)"
        B1["Qwen2VLForConditionalGeneration"] --> C1["ForceFollowTokensLogitsProcessor"]
        C1 --> C2["get_prediction_region_point"]
        C2 --> D1["_fit_single_region"]
        D1 --> E1["scipy.optimize.curve_fit"]
    end

    B -- "processes" --> B1
    C -- "implements" --> C1
    C -- "extracts patches" --> C2
    D -- "mathematical fitting" --> D1
```
**Sources:** [V2P/src/V2P/inference.py:6-20](), [V2P/src/V2P/inference.py:64-70](), [V2P/src/V2P/inference.py:108-115]()

### Diagram 2: EnvTuning RL Training Loop
This diagram bridges the "Environment Tuning" concept with the `verl` infrastructure and data models.

```mermaid
graph LR
    subgraph "Natural Language Concept: EnvTuning"
        Train["RL Training Loop"]
        Env["Simulated Environment"]
        Rew["Progress Reward"]
    end

    subgraph "Code Entity Space"
        Main["verl.trainer.main_ppo"]
        Config["multi_turn_fc_grpo_stage1.yaml"]
        Data["bfcl_train_base.parquet"]
        Model["Qwen2.5-7B-Instruct"]
    end

    Train --> Main
    Main -- "loads" --> Config
    Main -- "consumes" --> Data
    Main -- "updates" --> Model
    Env -- "defined in" --> Data
    Rew -- "configured in" --> Config
```
**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:46-48](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:54-54](), [EnvTuning/data/bfcl_train_base.parquet:1-1]()

---

## 6. Abbreviations Table

| Abbreviation | Full Term | Subsystem Context |
| :--- | :--- | :--- |
| **BFCL** | Berkeley Function Call Leaderboard | EnvTuning |
| **SFT** | Supervised Fine-Tuning | RAG-R1, FunReason |
| **PPO** | Proximal Policy Optimization | RAG-R1, EnvTuning |
| **GUI** | Graphical User Interface | V2P, StressWeb |
| **OOD** | Out-of-Distribution | EnvTuning (Generalization tests) |
| **EM** | Exact Match | RAG-R1 (Evaluation metric) |

**Sources:** [EnvTuning/README.md:61-68](), [RAG-R1/README.md:34-35](), [RAG-R1/README.md:81-82]()