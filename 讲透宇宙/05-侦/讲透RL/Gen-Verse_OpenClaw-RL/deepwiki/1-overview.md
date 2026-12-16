<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Megatron-LM/README.md](Megatron-LM/README.md)

</details>



The OpenClaw-RL repository is a collection of agentic Reinforcement Learning (RL) training frameworks designed to train Large Language Models (LLMs) for complex, multi-turn tasks such as software engineering, GUI automation, and tool use. The repository leverages the `slime` training framework as its core engine, which integrates high-performance training via a **Megatron-LM** backbone with efficient inference rollouts.

For detailed information about specific subsystems:
- For licensing details and code ownership, see [Licensing and Team Ownership](#1.1)
- For code quality requirements, see [Code Quality Standards](#1.2)
- For the core RL engine, see [slime Training Framework](#2)
- For domain-specific agents, see [Agentic RL Sub-Projects](#4)
- For the high-performance training backend, see [Megatron-LM Integration](#5)

## Repository Architecture

The repository follows a modular architecture where specialized agentic environments (SWE, GUI, Terminal) plug into the `slime` framework, which in turn manages the lifecycle of training actors (Megatron-LM) and rollout engines (SGLang).

### System Component Relationship
The following diagram illustrates how the natural language goals of agentic RL are mapped to specific code entities and frameworks within the repository.

```mermaid
graph TD
    subgraph "Agentic_Environments_(Code_Space)"
        SWE["swe-rl/<br/>(Docker/ECS)"]
        GUI["gui-rl/<br/>(VM/VLM)"]
        TERM["terminal-rl/<br/>(CAMEL/Docker)"]
        TOOL["toolcall-rl/<br/>(PythonSandbox)"]
    end

    subgraph "slime_RL_Framework_(Core_Engine)"
        TRAIN_PY["slime/train.py<br/>(Main Entry)"]
        ROLLOUT["rollout_manager.py<br/>(SGLang Integration)"]
        BUFFER["rollout_buffer.py<br/>(Trajectory Storage)"]
        GRPO["advantage_estimation.py<br/>(GRPO/PPO Logic)"]
    end

    subgraph "Training_Backends"
        MLM["Megatron-LM/<br/>(Model Parallelism)"]
        SGL["SGLang<br/>(Inference/Rollout)"]
    end

    SWE & GUI & TERM & TOOL --> TRAIN_PY
    TRAIN_PY --> ROLLOUT
    TRAIN_PY --> MLM
    ROLLOUT --> SGL
    SGL --> BUFFER
    BUFFER --> GRPO
    GRPO --> MLM
```

**Sources**: [Megatron-LM/README.md:3-9](), [.gitignore:1-5]()

## Major Sub-Projects

The repository is divided into several major sub-projects, each targeting a specific domain of agentic behavior:

| Sub-Project | Purpose | Key Code Entities |
|-------------|---------|-------------------|
| **slime** | Core RL training framework | `train.py`, `megatron_bridge`, `rollout_manager` |
| **OpenClaw** | Online RL via API proxies | `openclaw-rl`, `openclaw-opd`, `openclaw-combine` |
| **GUI-RL** | Desktop automation training | `EnvPoolServer`, `Qwen3-VL`, `OSWorld` |
| **SWE-RL** | Software engineering agents | `mini-swe-agent`, `Docker-based env`, `ECS exec` |
| **Terminal-RL** | Shell/Command-line agents | `CAMEL agent`, `remote pool server` |
| **ToolCall-RL** | Math & Code execution | `PythonSandbox`, `generate_with_retool.py` |

**Sources**: [.gitignore:1-5](), [Megatron-LM/README.md:14-18]()

## Megatron-LM Backbone

A significant portion of the repository is dedicated to the **Megatron-LM** sub-project, which provides the industrial-scale training backend. It supports advanced parallelism strategies (Tensor, Pipeline, and Data Parallelism) necessary for training models like Qwen or Llama at scale. The `dev` branch is utilized for experimental features and fast iteration [Megatron-LM/README.md:14-18]().

```mermaid
graph LR
    subgraph "Megatron-LM_Backend"
        TP["Tensor Parallelism"]
        PP["Pipeline Parallelism"]
        CP["Context Parallelism"]
        MOE["Mixture of Experts"]
    end

    subgraph "OpenClaw_Integration"
        M_BRIDGE["megatron_bridge.py"]
        SYNC["Weight Sync"]
    end

    TP & PP & CP & MOE --> M_BRIDGE
    M_BRIDGE --> SYNC
```

**Sources**: [Megatron-LM/README.md:3-9](), [Megatron-LM/README.md:48-61]()

## Licensing and Governance

The repository is licensed under the **Apache License 2.0** [LICENSE:1-2](). Development is managed through a structured review process where specific teams own different parts of the infrastructure.

*   **Core Development**: Features a streamlined review process involving code owners and dev approvers [Megatron-LM/README.md:51-51]().
*   **Feature Lifecycle**: Experimental features in the `dev` branch follow a 6-month timeline to graduate to stable or face deprecation [Megatron-LM/README.md:53-55]().

For more details on the legal and organizational structure, see [Licensing and Team Ownership](#1.1).

**Sources**: [LICENSE:1-200](), [Megatron-LM/README.md:48-61]()

## Development Standards

To maintain the high performance and reliability required for large-scale RL, the repository enforces strict code quality standards, including:
*   **Linting**: Automated checks via Ruff and other linters.
*   **CI/CD**: Comprehensive pipelines for convergence and performance validation [Megatron-LM/README.md:59-59]().
*   **Exclusions**: Strict `.gitignore` rules to prevent large artifacts (like `swe-rl` logs or `.pyc` files) from entering the tree [$.gitignore:1-15]().

For more details, see [Code Quality Standards](#1.2).

**Sources**: [.gitignore:1-227](), [Megatron-LM/README.md:48-61]()

---

