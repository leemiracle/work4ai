<!-- source: DeepWiki mcp.deepwiki.com · repo xlang-ai/CUA-Gym · page 1 CUA-Gym Overview · fetched 2026-12-07 -->

# CUA-Gym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [README.md](README.md)
- [figures/env_grid.png](figures/env_grid.png)
- [figures/env_pipeline_t.png](figures/env_pipeline_t.png)
- [figures/main_figure.png](figures/main_figure.png)

</details>



CUA-Gym is a scalable pipeline designed to synthesize verifiable Reinforcement Learning from Verifiable Rewards (RLVR) training data for Computer-Use Agents (CUAs). It automates the creation of consistent triples consisting of **task instructions**, **executable environment states**, and **programmatic reward functions**.

By leveraging a multi-agent orchestration loop, CUA-Gym reduces the human effort required to build complex desktop and web-based agent benchmarks from hours per task to a fully automated engineering pipeline [.claude/settings.json:12-28]().

## Core Methodology: Adversarial Co-generation

The fundamental innovation of CUA-Gym is the adversarial loop between a **Generator** and a **Discriminator**. This "information barrier" design ensures that reward functions are robust and independent of the environment setup logic [README.md:37-42]().

### Process Flow
1.  **Task Synthesis**: The `task-gen` agent generates high-level task descriptions based on a domain prompt [.claude/settings.json:13-16]().
2.  **Environment Setup**: The `setup-gen` agent (Generator) creates `initial_setup.py` (to build the starting state) and `golden_patch.py` (to simulate the expert solution) [README.md:39]().
3.  **Reward Synthesis**: The `reward-gen` agent (Discriminator) writes a `reward.py` script based *only* on the task instruction, without seeing the Generator's code [README.md:40]().
4.  **Orchestration & Verification**: The `orchestrator` executes both scripts. It requires that `reward(golden) == 1.0` and `reward(initial) == 0.0`. If these conditions fail, it passes execution logs and screenshots back to the agents for iterative refinement [README.md:41]().

### CUA-Gym Pipeline Architecture
The following diagram illustrates the relationship between the primary agents and the environment execution layer.

**CUA-Gym System Components**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Domain Prompt"]
        TaskGen["task-gen Agent"]
        TaskJSON["task.json (Instruction)"]
    end

    subgraph "Code Entity Space"
        Orchestrator["orchestrator Agent"]
        SetupGen["setup-gen Agent"]
        RewardGen["reward-gen Agent"]
        
        InitialSetup["initial_setup.py"]
        GoldenPatch["golden_patch.py"]
        RewardScript["reward.py"]
        
        VM["Aliyun ECS / OSWorld VM"]
        EnvClass["env.py (Env Class)"]
    end

    UserPrompt --> TaskGen
    TaskGen --> TaskJSON
    TaskJSON --> Orchestrator
    
    Orchestrator <--> SetupGen
    Orchestrator <--> RewardGen
    
    SetupGen --> InitialSetup
    SetupGen --> GoldenPatch
    RewardGen --> RewardScript
    
    Orchestrator --> EnvClass
    EnvClass --> VM
    
    InitialSetup -.-> VM
    GoldenPatch -.-> VM
    RewardScript -.-> VM
```
**Sources:** [.claude/settings.json:12-28](), [README.md:37-42](), [scripts/batch_orchestrator.py:89-93]()

## Key Components

### 1. Pipeline Agents
CUA-Gym utilizes four specialized Claude Code agents defined in the agent registry.
*   **`task-gen`**: Brainstorms diverse, evaluable tasks from a user prompt.
*   **`orchestrator`**: Manages the lifecycle of dual VMs and coordinates the adversarial loop.
*   **`setup-gen`**: Engineering agent that constructs the file system and application states.
*   **`reward-gen`**: Verification agent that synthesizes programmatic reward scripts with progressive scoring.

For details, see [Pipeline Agents](#2).

### 2. Infrastructure (CUA-Gym-Hub)
The infrastructure layer provides the "Gym" where agents operate. It supports 110 distinct environments, including 16 desktop applications (e.g., LibreOffice, GIMP) and 94 mock web applications [README.md:45-46]().

**Environment Execution Layer**
```mermaid
graph LR
    subgraph "Infrastructure Layer"
        BatchRunner["batch_orchestrator.py"]
        EnvCLI["env_cli.py"]
        EnvConfig["EnvConfig (env.py)"]
    end

    subgraph "Execution Target"
        SSH["SSHGateway"]
        ECS["Aliyun ECS Instance"]
        MockWeb["CUA-Gym-Hub Mock Apps"]
    end

    BatchRunner --> EnvCLI
    EnvCLI --> EnvConfig
    EnvConfig --> SSH
    SSH --> ECS
    ECS --> MockWeb
```
**Sources:** [README.md:112-126](), [scripts/batch_orchestrator.py:89-93]()

For details, see [Infrastructure and Tooling](#3).

### 3. Quality Filtering
After a task triple is generated, it undergoes a two-stage filtering process:
*   **Majority-Vote LLM Filter**: Independent critics vote to keep, modify, or reject tasks based on reward fragility or instruction ambiguity [README.md:43]().
*   **Teacher Rollouts**: A secondary verification stage ensuring the task is solvable by a high-performing model.

For details, see [Quality Filtering Pipeline](#4).

## Getting Started & Architecture
To begin using CUA-Gym, you will need to configure environment variables for Aliyun ECS (or local VMs) and OpenAI/Anthropic API keys.

*   **[Getting Started](#1.1)**: Step-by-step setup guide including installation, `.env` configuration, and running your first task generation.
*   **[Architecture Overview](#1.2)**: A deep dive into the three-agent pipeline, the settings registry, and how verified triples flow into the final dataset.

## Dataset Format
The final output of the pipeline is a verified RLVR dataset. Each task is bundled with its instruction, initial state scripts, and reward logic.
*   **Hugging Face Dataset**: [xlangai/CUA-Gym](https://huggingface.co/datasets/xlangai/CUA-Gym)
*   **Task Count**: 32,112 verified tuples [README.md:47]().

For details, see [Dataset and Deployment](#6).

---
**Sources:**
*   [.claude/settings.json:1-30]()
*   [README.md:1-150]()
*   [scripts/batch_orchestrator.py:89-93]()

---

