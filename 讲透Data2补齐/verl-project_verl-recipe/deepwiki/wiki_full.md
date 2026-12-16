# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [char_count/README.md](char_count/README.md)
- [char_count/REQUIRED_VERL.txt](char_count/REQUIRED_VERL.txt)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [collabllm/README.md](collabllm/README.md)
- [collabllm/REQUIRED_VERL.txt](collabllm/REQUIRED_VERL.txt)
- [dapo/README.md](dapo/README.md)
- [dapo/REQUIRED_VERL.txt](dapo/REQUIRED_VERL.txt)
- [deepeyes/README.md](deepeyes/README.md)
- [deepeyes/REQUIRED_VERL.txt](deepeyes/REQUIRED_VERL.txt)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [entropy/README.md](entropy/README.md)
- [entropy/REQUIRED_VERL.txt](entropy/REQUIRED_VERL.txt)

</details>



The `verl-recipe` repository is a community-contributed extension to the [verl framework](https://github.com/verl-project/verl) that serves as a central hub for **RL training recipes** and advanced infrastructure components. It provides production-ready implementations of training algorithms (PPO, PRIME, DAPO, GRPO), specialized rollout backends, and hardware-specific optimizations for both NVIDIA GPUs and Huawei Ascend NPUs.

Unlike the core `verl` library which focuses on the engine and primitive actors, `verl-recipe` provides **end-to-end workflows** that integrate fault recovery, distributed rollout systems (vLLM, Dynamo), and complex agentic loops. The repository is designed for large-scale distributed training where automatic recovery from hardware failures and efficient resource utilization are critical.

This document provides a high-level introduction to the repository's architecture and navigation. For details on specific areas, see the child pages:
*   **[Repository Structure](#1.1)**: Submodule architecture, `REQUIRED_VERL.txt` versioning, and directory organization.
*   **[Core Architecture](#1.2)**: The three-layer stack of fault recovery, training algorithms, and rollout systems.
*   **[Development Workflow](#1.3)**: How to contribute, maintain version pins, and use the `install_verl.sh` tool.

**Sources:** [README.md:1-3](), [README.md:98-105]()

## Purpose and Scope

`verl-recipe` addresses the practical challenges of applying the `verl` framework to diverse research and production tasks:

1.  **Fault-Tolerant Training**: Infrastructure for automatic recovery from worker failures and chip utilization monitoring [recipe/fault_recover/REQUIRED_VERL.txt:1-5]().
2.  **Algorithm Diversity**: Implementations of advanced RL methods like **PRIME** (trainable reward models), **DAPO** (response filtering), and **GRPO** variants [README.md:68-88]().
3.  **Advanced Rollout Backends**: Integration of high-performance backends like **Dynamo** for asynchronous, KV-aware rollout [dynamo/dynamo_thunderagent.py:14-17]().
4.  **Agentic RL**: Recipes for multi-turn interactions using **LangGraph**, **NeMo Gym**, and sandbox-enabled tool use [README.md:80-82](), [README.md:100-101]().
5.  **Hardware Optimization**: Specialized support for Ascend NPUs (HCCL, Flash-RL) and NVFP4 quantization-aware training (QAT) [README.md:74-88](), [README.md:86-86]().

**Sources:** [README.md:1-3](), [README.md:98-105](), [dynamo/dynamo_thunderagent.py:14-17]()

## High-Level Architecture

The repository is organized into a modular hierarchy where shared infrastructure supports various algorithm implementations and research recipes.

### System Architecture Overview

```mermaid
graph TB
    subgraph SharedInfra["Shared Infrastructure Layer"]
        FaultMgr["FaultMgr Coordinator<br/>(fault_recover)"]
        VLLMRollout["vLLM Rollout System<br/>(AsyncFaultRecoverLLM)"]
        Dynamo["Dynamo Backend<br/>(ThunderAgent KV-Aware)"]
    end
    
    subgraph Algorithms["Training Algorithms"]
        PPO["PPO / GRPO"]
        PRIME["PRIME (RM Training)"]
        DAPO["DAPO (Filtering)"]
        SPO["SPO (Thompson Sampling)"]
    end
    
    subgraph ResearchRecipes["Research & Agent Recipes"]
        LangGraph["LangGraph Agent"]
        ReTool["ReTool (Sandbox)"]
        DanceGRPO["DanceGRPO (Diffusion)"]
        HistoSpec["HistoSpec (Speculative)"]
    end
    
    subgraph Backends["Hardware & Engine Backends"]
        FSDP["FSDP / FSDP2"]
        Megatron["Megatron-LM"]
        NPU["Ascend NPU (HCCL)"]
    end

    Algorithms --> SharedInfra
    ResearchRecipes --> Algorithms
    SharedInfra --> Backends
```

**Key Components:**
| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Fault Recovery** | Manages worker rebuilding and token checkpointing | `FaultMgr` [recipe/fault_recover/REQUIRED_VERL.txt:1-5]() |
| **Dynamo Rollout** | High-throughput async rollout with program-aware routing | `DynamoThunderAgentHttpServer` [dynamo/dynamo_thunderagent.py:42-43]() |
| **Tinker Server** | HTTP interface for colocated FSDP/vLLM workflows | `verl_tinker` [README.md:96-96]() |
| **Recipe Pins** | Canonical verl versioning for reproducibility | `REQUIRED_VERL.txt` [README.md:15-31]() |

**Sources:** [README.md:64-96](), [dynamo/dynamo_thunderagent.py:42-43](), [README.md:15-31]()

## Repository Navigation

`verl-recipe` is designed to be consumed as a Git submodule within a `verl` installation. This ensures that each recipe can pin the specific version of the core framework it was tested against.

### Integration Workspace

```mermaid
graph LR
    subgraph Workspace["Local Workspace"]
        direction TB
        VerlCore["verl/ (Core Framework)"]
        RecipeSub["verl/recipe/ (verl-recipe Submodule)"]
    end

    subgraph RecipeFolder["Example: recipe/char_count/"]
        ReqVerl["REQUIRED_VERL.txt"]
        Script["train_grpo.sh"]
        Dataset["create_dataset.py"]
    end

    RecipeSub --> RecipeFolder
    ReqVerl -- "pins" --> VerlCore
```

**Key Files for Navigation:**
*   **`REQUIRED_VERL.txt`**: Found in every recipe directory; contains the exact `VERL_COMMIT` and `pip install` command required [README.md:15-29]().
*   **`install_verl.sh`**: A one-shot utility to install the correct core `verl` version for a given recipe [README.md:33-36]().
*   **`train_*.sh`**: Entry point scripts (e.g., `train_grpo.sh`) that configure Hydra parameters and launch Ray/Torchrun [char_count/train_grpo.sh:4-5]().

For a deep dive into how these files coordinate, see **[Repository Structure](#1.1)**.

**Sources:** [README.md:7-13](), [README.md:15-31](), [README.md:33-36](), [char_count/train_grpo.sh:4-5]()

## Core Infrastructure

The repository's value lies in its shared infrastructure that provides fault tolerance and efficient generation across all training algorithms.

### Fault Recovery and Rollout
The **Fault Recovery System** provides automatic recovery from failures at the worker, manager, and cluster levels. It uses a `TokensDict` actor for persistent token state storage to avoid expensive regeneration after a crash. 
For details, see **[Core Architecture](#1.2)**.

### vLLM and Dynamo Rollout
Recipes utilize optimized rollout backends. The `AsyncFaultRecoverLLM` provides a robust wrapper for vLLM, while the **Dynamo** backend introduces `ThunderAgent` for program-aware scheduling and KV-aware routing, achieving significant throughput gains [dynamo/dynamo_thunderagent.py:14-17]().

**Sources:** [README.md:70-73](), [dynamo/dynamo_thunderagent.py:42-43](), [dynamo/dynamo_thunderagent.py:129-131]()

## Getting Started

To begin using the repository:
1.  **Clone as a Submodule**: Follow the standard `git submodule update --init` workflow [README.md:9-13]().
2.  **Install via Script**: Use `./install_verl.sh --recipe <name>` to set up the environment [README.md:46-47]().
3.  **Run a Tutorial**: Start with the `char_count` recipe to learn the GRPO pipeline on a small model [char_count/README.md:7-9]().

For the full setup guide, see the **Getting Started** section in the wiki.

**Sources:** [README.md:9-13](), [README.md:46-47](), [char_count/README.md:7-9]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [char_count/README.md](char_count/README.md)
- [char_count/REQUIRED_VERL.txt](char_count/REQUIRED_VERL.txt)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [collabllm/README.md](collabllm/README.md)
- [collabllm/REQUIRED_VERL.txt](collabllm/REQUIRED_VERL.txt)
- [dapo/README.md](dapo/README.md)
- [dapo/REQUIRED_VERL.txt](dapo/REQUIRED_VERL.txt)
- [deepeyes/README.md](deepeyes/README.md)
- [deepeyes/REQUIRED_VERL.txt](deepeyes/REQUIRED_VERL.txt)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [entropy/README.md](entropy/README.md)
- [entropy/REQUIRED_VERL.txt](entropy/REQUIRED_VERL.txt)

</details>



## Purpose and Scope

This document explains the organizational structure of the `verl-recipe` repository, including its Git submodule architecture, directory layout, the `REQUIRED_VERL.txt` versioning system, and the `install_verl.sh` one-shot installer. It details how community-contributed recipes integrate with the base `verl` framework.

## Git Submodule Architecture

The `verl-recipe` repository is designed to function as a Git submodule within the main [verl framework](https://github.com/verl-project/verl). This architecture provides backward compatibility with `verl`'s existing directory structure while allowing independent community contributions.

### Repository Mapping Diagram

```mermaid
graph TB
    subgraph "verl Repository (Main)"
        VerLRoot["verl/"]
        VerLCore["verl/verl/ (Core Framework)"]
        VerLRecipeMount["verl/recipe/ (Submodule Mount Point)"]
    end
    
    subgraph "verl-recipe Repository (Extension)"
        RecipeRoot["verl-recipe/"]
        RecipeChar["verl-recipe/char_count/"]
        RecipeDynamo["verl-recipe/dynamo/"]
        RecipeTinker["verl-recipe/verl_tinker/"]
    end
    
    VerLRoot -->|"git submodule"| VerLRecipeMount
    VerLRecipeMount -.->|"mounted as"| RecipeRoot
    
    RecipeChar -->|"imports"| VerLCore
    RecipeDynamo -->|"extends"| VerLCore
    RecipeTinker -->|"wraps"| VerLCore
```

**Installation as Submodule:**
Users install `verl-recipe` by cloning the `verl` repository and initializing the submodule: [README.md:9-13]()

```bash
git clone https://github.com/verl-project/verl.git
cd verl
git submodule update --init --recursive recipe
```

**Sources:** [README.md:1-13]()

## Versioning and Installer System

`verl-recipe` uses a decentralized versioning system where each recipe specifies its own compatibility requirements for the core `verl` framework.

### REQUIRED_VERL.txt System
Every recipe directory contains a `REQUIRED_VERL.txt` file. This file serves as the canonical source for dependency pinning: [README.md:17-22]()

*   **UPSTREAM**: The git URL of the core framework (e.g., `https://github.com/verl-project/verl.git`). [dynamo/REQUIRED_VERL.txt:2]()
*   **MODE**: Installation mode, such as `pinned_commit` or `rolling`. [dynamo/REQUIRED_VERL.txt:3]()
*   **COMMIT**: The specific Git SHA of `verl` tested with this recipe. [dynamo/REQUIRED_VERL.txt:4]()
*   **PIP_INSTALL**: A copy-pastable command to install the correct `verl` version. [dynamo/REQUIRED_VERL.txt:5]()

### One-shot Installer: install_verl.sh
The `install_verl.sh` script is a bash utility that automates the extraction and execution of these pins. [README.md:33-35]()

| Command | Action |
| :--- | :--- |
| `./install_verl.sh --list` | Lists all available recipes and their pins. [README.md:41]() |
| `./install_verl.sh --recipe <name> --show` | Dry-run to see the `pip` command. [README.md:44]() |
| `./install_verl.sh --recipe <name> --method git` | Clones `verl` at the pin for editable installs. [README.md:52]() |

**Sources:** [README.md:15-62](), [dynamo/REQUIRED_VERL.txt:1-5]()

## Top-Level Directory Organization

The repository follows a flat structure where each recipe occupies its own top-level directory.

| Directory | Description | Reference |
| :--- | :--- | :--- |
| `char_count/` | Tutorial for GRPO training on a character counting task. | [char_count/README.md:1-8]() |
| `dynamo/` | Async rollout backend integration (ThunderAgent). | [dynamo/dynamo_thunderagent.py:14]() |
| `verl_tinker/` | Tinker-compatible HTTP server for SFT/RL/Distillation. | [README.md:104]() |
| `qat/` | Quantization-Aware Training for NVFP4 precision. | [README.md:86]() |

**Sources:** [README.md:64-96](), [README.md:98-105]()

## Recipe Directory Anatomy

While recipes vary, they typically follow a standardized structure for entry points and configuration.

### Component Interaction Diagram

```mermaid
graph LR
    subgraph "Recipe Entry Points"
        ShellScript["train_*.sh"]
        DataGen["create_dataset.py"]
    end
    
    subgraph "Logic & Config"
        RewardFunc["reward_function.py"]
        ReqVerl["REQUIRED_VERL.txt"]
    end
    
    subgraph "verl Core Execution"
        MainPPO["verl.trainer.main_ppo"]
        SFTTrainer["verl.trainer.sft_trainer"]
    end

    ShellScript -->|"executes"| MainPPO
    ShellScript -->|"configures"| RewardFunc
    DataGen -->|"outputs"| Parquet[".parquet files"]
    MainPPO -->|"reads"| Parquet
    MainPPO -->|"validates"| ReqVerl
```

### Example: char_count Recipe
The `char_count` recipe demonstrates the standard layout:
*   **Data Generation**: `create_dataset.py` generates synthetic CoT data and saves it to Parquet format. [char_count/create_dataset.py:144-145]()
*   **SFT Training**: `train_sft.sh` uses `torchrun` to invoke `verl.trainer.sft_trainer`. [char_count/train_sft.sh:74-75]()
*   **RL Training**: `train_grpo.sh` invokes `verl.trainer.main_ppo` with `algorithm.adv_estimator=grpo`. [char_count/train_grpo.sh:4-5]()
*   **Custom Reward**: `reward_function.py` defines `char_count_reward_function` which is passed via Hydra config. [char_count/train_grpo.sh:44-45]()

**Sources:** [char_count/README.md:29-64](), [char_count/train_sft.sh:1-97](), [char_count/train_grpo.sh:1-45]()

## Integration with Base verl Framework

Recipes integrate with `verl` through three primary mechanisms:

1.  **Hydra Configuration Overrides**: Recipes use shell scripts to pass long lists of Hydra parameters (e.g., `actor_rollout_ref.actor.optim.lr=1e-6`) to the core trainers. [char_count/train_grpo.sh:14]()
2.  **Custom Reward Hooks**: The `custom_reward_function` config allows recipes to inject Python logic into the `verl` rollout loop without modifying core code. [char_count/train_grpo.sh:44-45]()
3.  **Extension Classes**: Advanced recipes like `dynamo` subclass core `verl` actors. For instance, `DynamoThunderAgentHttpServer` inherits from `DynamoHttpServer` to add program-aware routing. [dynamo/dynamo_thunderagent.py:42-46]()

### Data Flow for RL Training
The `create_dataset.py` script defines the expected schema for the `verl` `ParquetDataLoader`:
*   `prompt`: Message list for the LLM. [char_count/create_dataset.py:164]()
*   `reward_model`: Metadata containing `ground_truth`. [char_count/create_dataset.py:168]()
*   `extra_info`: Additional context for reward functions. [char_count/create_dataset.py:170]()

**Sources:** [char_count/create_dataset.py:147-191](), [dynamo/dynamo_thunderagent.py:42-46]()

## Development Infrastructure

The repository root contains configuration for maintaining code quality across diverse recipes.

*   **.gitignore**: Excludes training artifacts like `**/checkpoints`, `**/tensorboard_log`, and large data files `*.parquet`. [.gitignore:1-125]()
*   **Code Linting**: The repository enforces `ruff` formatting and linting via `pre-commit` hooks. [README.md:121-123]()
*   **Refresh Command**: Each `REQUIRED_VERL.txt` contains a `REFRESH=` field, which is the command used to update the commit pins when the core framework or submodule is bumped. [README.md:29]()

**Sources:** [.gitignore:1-132](), [README.md:23-31]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)

</details>



This document provides a high-level overview of the three-layer architecture: the fault recovery infrastructure, training algorithms, and rollout system. It explains how recipes extend verl's Ray-based distributed training to enable resilient, high-performance reinforcement learning.

For detailed information about specific subsystems, see:
- Fault recovery system implementation: [Fault Recovery System](#3)
- Training algorithms (PPO, PRIME, DAPO, GRPO): [Training Algorithms](#5)
- Distributed training infrastructure: [Training Infrastructure](#4)
- vLLM rollout system details: [vLLM Rollout System](#4.3)
- Dynamo High-Performance Rollout: [Dynamo Rollout Backend](#11)

---

## Architectural Overview

The system is organized into three distinct layers, each with well-defined responsibilities. Recipes extend these layers by providing specialized trainers (e.g., `RayDAPOTrainer`) and optimized rollout managers (e.g., `AsyncFlowAgentLoopManager`).

```mermaid
graph TB
    subgraph "Layer 1: Fault Recovery Infrastructure"
        FaultMgr["FaultMgr<br/>(fault_manager.py)"]
        TokensDict["TokensDict<br/>(Ray Actor)"]
        TokensQueue["tokens_queue<br/>(Ray Queue)"]
        NodeWorker["NodeWorker<br/>(Ray Actor)"]
    end
    
    subgraph "Layer 2: Training Algorithms"
        BaseTrainer["RayPPOTrainer<br/>(ray_trainer.py)"]
        DAPOTrainer["RayDAPOTrainer<br/>(dapo_ray_trainer.py)"]
        TaskRunner["DAPOTaskRunner<br/>(main_dapo.py)"]
        WorkerGroups["Worker Groups<br/>(Actor/Critic/Ref/RM)"]
    end
    
    subgraph "Layer 3: Rollout System"
        AgentLoopMgr["AsyncFlowAgentLoopManager<br/>(agent_loop.py)"]
        AsyncLLMMgr["AsyncFlowLLMServerManager<br/>(agent_loop.py)"]
        vLLMReplica["AsyncFlowReplica<br/>(vllm_async_server.py)"]
        vLLMServer["DynamoHttpServer<br/>(dynamo_thunderagent.py)"]
    end
    
    FaultMgr -->|"binds via<br/>bind_trainer()"| BaseTrainer
    FaultMgr -->|"initializes"| TokensDict
    FaultMgr -->|"initializes"| TokensQueue
    
    TaskRunner -->|"instantiates"| DAPOTrainer
    DAPOTrainer --|> BaseTrainer
    DAPOTrainer -->|"creates"| WorkerGroups
    
    AgentLoopMgr -->|"manages"| AsyncLLMMgr
    AgentLoopMgr -->|"initializes"| vLLMReplica
    vLLMReplica -->|"spawns"| vLLMServer
    
    vLLMServer -.->|"reports tokens to"| TokensQueue
```

**Three-Layer Architecture Overview**

**Sources:** [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:45-109](), [async_flow/agent_loop/agent_loop.py:163-182](), [dynamo/dynamo_thunderagent.py:42-51]()

---

## Layer 1: Fault Recovery Infrastructure

The fault recovery infrastructure provides automatic failure detection and recovery capabilities. This layer operates by monitoring the training loop and maintaining a persistent state of generated tokens.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `FaultMgr` | Singleton Class | Coordinates all fault recovery operations, including worker group rebuilding. |
| `TokensDict` | Ray Actor | Persists token generation state to disk, allowing recovery of partial rollouts. |
| `tokens_queue` | Ray Queue | Async channel for vLLM replicas to report generated tokens to the `TokensDict`. |

### Token Checkpointing System
The `TokensDict` actor maintains an `index_prompt_tokens` dictionary and performs atomic file writes every 5 seconds to ensure the training state can be recovered even after a full cluster failure.

**Sources:** [fault_recover/fault_manager.py:26-153](), [fault_recover/fault_manager.py:220-263]()

---

## Layer 2: Training Algorithms

The training algorithm layer implements the RL logic (PPO, DAPO, etc.). Recipes typically extend the `RayPPOTrainer` to modify the loss calculation or data flow.

### Trainer Hierarchy and Extension
Recipes like DAPO (Direct Alignment via Policy Optimization) extend the base trainer to incorporate specialized reward management and group filtering.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseTrainer["RayPPOTrainer<br/>(verl/trainer/ppo/ray_trainer.py)"]
        DAPOTrainer["RayDAPOTrainer<br/>(dapo/dapo_ray_trainer.py)"]
        TaskRunner["DAPOTaskRunner<br/>(dapo/main_dapo.py)"]
    end

    subgraph "System Roles"
        fit["fit()<br/>Main Training Loop"]
        compute_kl["compute_kl_related_metrics()"]
        init_workers["init_workers()"]
    end

    TaskRunner -->|"instantiates"| DAPOTrainer
    DAPOTrainer --"inherits from"--> BaseTrainer
    DAPOTrainer --> fit
    DAPOTrainer --> compute_kl
    DAPOTrainer --> init_workers
```

**Trainer Implementation Mapping**

The `DAPOTaskRunner` replaces the standard `RayPPOTrainer` with `RayDAPOTrainer` in the `run` method:
[dapo/main_dapo.py:95-109]()

The `RayDAPOTrainer.fit()` method orchestrates the interaction between the rollout manager and the worker groups:
[dapo/dapo_ray_trainer.py:81-160]()

**Sources:** [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:45-80]()

---

## Layer 3: Rollout System

The rollout system handles token generation. Modern recipes use asynchronous pipelines to decouple rollout from training, reclaiming GPU idle time.

### Asynchronous Flow and Resumption
The `AsyncFlowLLMServerManager` adds support for `model_version` tracking and resume capabilities. If a generation is aborted (e.g., due to preemption), it can resume from the last generated token.

```mermaid
sequenceDiagram
    participant Manager as "AsyncFlowLLMServerManager"
    participant Server as "DynamoHttpServer"
    participant vLLM as "vLLM Engine"

    Manager->>Server: generate.remote(prompt_ids)
    Note over Manager, Server: generate_with_version() [agent_loop.py:64]
    Server->>vLLM: execute_model()
    vLLM-->>Server: tokens
    Server-->>Manager: TokenOutput + model_version
    
    alt If stop_reason == "aborted"
        Manager->>Manager: Update partial_prompt_ids
        Note over Manager: rollout_max_resume_attempts [agent_loop.py:91]
        Manager->>Server: generate.remote(resumed_ids)
    end
```

**Rollout Resumption Flow**

### Dynamo and ThunderAgent
For high-performance scenarios, the `Dynamo` rollout backend integrates with `ThunderAgent` for program-aware scheduling and KV-aware routing. This reduces KV cache transfer overhead by routing related requests to the same replicas.

[dynamo/dynamo_thunderagent.py:42-127]()

**Sources:** [async_flow/agent_loop/agent_loop.py:57-134](), [dynamo/dynamo_thunderagent.py:147-166]()

---

## Component Integration Flow

The layers integrate through Ray-based orchestration. The `TaskRunner` serves as the entry point, configuring resource pools and worker groups before handing control to the `Trainer`.

### Initialization Sequence
1. **Resource Allocation**: `DAPOTaskRunner` adds actor, critic, ref, and reward workers to the `role_worker_mapping`. [dapo/main_dapo.py:52-55]()
2. **Dataset Creation**: The `create_rl_dataset` utility prepares data for the training loop. [dapo/main_dapo.py:77-92]()
3. **Trainer Binding**: The trainer initializes workers and starts the `fit()` loop. [dapo/main_dapo.py:110-111]()
4. **Rollout Execution**: The trainer calls `async_rollout_manager.generate_sequences()` to fetch new experience. [dapo/dapo_ray_trainer.py:165-167]()

**Sources:** [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:139-167]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



## Purpose and Scope

This document describes the development practices and quality standards enforced in the `verl-recipe` repository. It covers the contribution process for new recipes, the use of pre-commit hooks, version compatibility management via `REQUIRED_VERL.txt`, and the automated GitHub workflows that ensure consistent code quality. `verl-recipe` acts as a community-contributed extension to the core [verl](https://github.com/verl-project/verl) framework [README.md:1-3]().

---

## Version Compatibility and `REQUIRED_VERL.txt`

Maintaining compatibility between recipes and the core `verl` library is handled through a decentralized versioning system. Every recipe directory contains a `REQUIRED_VERL.txt` file, which serves as the canonical source for dependency pinning [README.md:15-17]().

### Versioning Modes

Recipes use different modes to specify their relationship with the upstream `verl` repository [README.md:17-29]():

| Mode | Description | Example Specification |
|:---|:---|:---|
| **Release** | Pins to a specific PyPI or tagged release. | `verl==0.6.0` |
| **Pinned Commit** | Pins to a specific Git SHA for stability. | `verl@git+https://.../verl.git@<SHA>` |
| **Rolling** | Tracks `main` but records the exact SHAs used during the last test. | `VERL_COMMIT`, `RECIPE_SUBMODULE_COMMIT` |

### The Refresh Process

For "rolling" recipes, the `REQUIRED_VERL.txt` file includes a `REFRESH=` command at the bottom [README.md:29-30](). This command is used to recompute the following fields after bumping the core library or the submodule:
*   **`VERL_COMMIT`**: The output of `git rev-parse HEAD` in the parent `verl` repository [README.md:25]().
*   **`RECIPE_SUBMODULE_COMMIT`**: The SHA inside the `recipe/` submodule checkout [README.md:26]().
*   **`RECIPE_FOLDER_LAST_COMMIT`**: The specific SHA for that recipe's subdirectory only [README.md:27]().

### One-shot Installer (`install_verl.sh`)

To simplify environment setup, the repository provides a Bash-based installer that parses `REQUIRED_VERL.txt` files [README.md:33-35]().

```bash
# Install pinned verl for a specific recipe
./install_verl.sh --recipe retool

# Dry-run to see the generated pip command
./install_verl.sh --recipe dapo --show
```

The script extracts values using `awk` to avoid `eval` security risks and supports both `pip` and `git` (editable) installation methods [README.md:60-63]().

**Sources:** [README.md:15-63](), [dynamo/REQUIRED_VERL.txt:1-5]()

---

## Pre-commit Hook System

The repository uses `pre-commit` to automatically enforce code quality standards before changes are committed [README.md:121-123]().

### Hook Configuration

Hooks are defined in `.pre-commit-config.yaml` and target Python 3.12 environments [.github/workflows/pre-commit.yml:25-31]().

| Hook ID | Repository | Purpose |
|:---|:---|:---|
| `ruff` | `astral-sh/ruff-pre-commit` | Linting and auto-fixing code issues. |
| `ruff-format` | `astral-sh/ruff-pre-commit` | Code formatting (120 character line limit). |
| `mypy` | `pre-commit/mirrors-mypy` | Static type checking for core logic. |

**Sources:** [.pre-commit-config.yaml:1-8](), [pyproject.toml:29-33](), [.github/workflows/pre-commit.yml:1-37]()

---

## Code Quality Standards

### Ruff Configuration

Ruff is configured in `pyproject.toml` to replace `flake8`, `isort`, and `black`. It uses a 120-character line limit [pyproject.toml:29-33]().

**Enabled Rules:**
*   **E/F**: Pycodestyle and Pyflakes [pyproject.toml:44]().
*   **UP**: Pyupgrade for modern Python syntax [pyproject.toml:45]().
*   **I**: Isort for import organization [pyproject.toml:48]().
*   **G**: Flake8-logging for logging validation [pyproject.toml:49]().

### MyPy Type Checking

MyPy is applied selectively. While general imports are ignored for flexibility, strict checking is enforced on critical training components [pyproject.toml:71-88]():
*   `verl.trainer.config.algorithm`
*   `verl.trainer.ppo.core_algos`
*   `verl.workers.reward_manager`

**Sources:** [pyproject.toml:29-88]()

---

## Recipe Contribution Workflow

### Step 1: Recipe Anatomy

A new recipe must include the following components (demonstrated by the `retool` recipe):
1.  **Logic (`retool.py`)**: Implements custom datasets (e.g., `CustomRLHFDataset`) and reward functions (e.g., `compute_score`) [retool/retool.py:62-96]().
2.  **Preprocessing**: Scripts like `retool_sft_preprocess.py` to prepare raw data [retool/README.md:34-37]().
3.  **Run Scripts**: Bash scripts (e.g., `run_qwen2-32b_ppo.sh`) that invoke `verl.trainer.main_ppo` with specific Hydra overrides [retool/run_qwen2-32b_ppo.sh:59-123]().
4.  **Version Pin**: A `REQUIRED_VERL.txt` at the recipe root [README.md:17]().

### Step 2: Hydra Integration

Recipes leverage Hydra for modular configuration. In `run_qwen2-32b_ppo.sh`, the recipe overrides the `data.custom_cls` to point to its own implementation [retool/run_qwen2-32b_ppo.sh:73-76]():

```bash
python3 -m verl.trainer.main_ppo \
    data.custom_cls.path=recipe/retool/retool.py \
    data.custom_cls.name=CustomRLHFDataset \
    custom_reward_function.path=recipe/retool/retool.py \
    custom_reward_function.name=compute_score
```

### Step 3: Local Validation and Linting

Developers should run hooks locally before pushing:
```bash
pre-commit run --all-files
```

**Sources:** [retool/retool.py:1-96](), [retool/run_qwen2-32b_ppo.sh:1-123](), [retool/README.md:1-67]()

---

## Data and Logic Flow Diagrams

### Recipe Registration and Execution

This diagram shows how a recipe (using `retool` as an example) integrates its custom logic into the `verl` training pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space (User Configuration)"
        UserScript["run_qwen2-32b_ppo.sh"]
        ToolYAML["sandbox_fusion_tool_config.yaml"]
    end

    subgraph "Code Entity Space (verl-recipe)"
        subgraph "retool/retool.py"
            CRDataset["class CustomRLHFDataset"]
            CScore["def compute_score"]
            CSandbox["class CustomSandboxFusionTool"]
        end
        subgraph "retool/retool_dataset_utils.py"
            MapFn["def map_fn"]
        end
    end

    subgraph "Code Entity Space (verl core)"
        MainPPO["verl.trainer.main_ppo"]
        RLHFDataset["verl.utils.dataset.RLHFDataset"]
        RewardMgr["verl.workers.reward_manager"]
        SFusion["verl.tools.sandbox_fusion_tools.SandboxFusionTool"]
    end

    UserScript -- "data.custom_cls.path" --> CRDataset
    UserScript -- "custom_reward_function.path" --> CScore
    UserScript -- "multi_turn.tool_config_path" --> ToolYAML
    
    CRDataset -- "inherits" --> RLHFDataset
    CRDataset -- "uses" --> MapFn
    CSandbox -- "inherits" --> SFusion
    
    MainPPO -- "instantiates" --> CRDataset
    MainPPO -- "calls" --> RewardMgr
    RewardMgr -- "executes" --> CScore
```

**Diagram: Recipe Logic Integration Flow**
**Sources:** [retool/retool.py:30-32](), [retool/retool.py:62](), [retool/retool.py:83](), [retool/run_qwen2-32b_ppo.sh:73-76](), [retool/retool_dataset_utils.py:18]()

---

### CI/CD Quality Gate

This diagram maps the GitHub Actions workflow to the specific code entities that perform validation.

```mermaid
graph LR
    subgraph "GitHub Actions Space"
        Trigger["Pull Request / Push"]
        PCAction["pre-commit/action@v3.0.1"]
    end

    subgraph "Tool Space"
        Ruff["Ruff Linter/Formatter"]
        MyPy["MyPy Static Checker"]
    end

    subgraph "Config Space"
        PCConfig[".pre-commit-config.yaml"]
        PyProj["pyproject.toml"]
    end

    Trigger --> PCAction
    PCAction -- "reads" --> PCConfig
    PCConfig -- "invokes" --> Ruff
    PCConfig -- "invokes" --> MyPy
    
    Ruff -- "settings from" --> PyProj
    MyPy -- "settings from" --> PyProj
    
    subgraph "Result"
        Pass["Merge Allowed"]
        Fail["PR Blocked"]
    end
    
    Ruff --> AllPass{All Pass?}
    MyPy --> AllPass
    AllPass -- "Yes" --> Pass
    AllPass -- "No" --> Fail
```

**Diagram: CI/CD Quality Gate Flow**
**Sources:** [.github/workflows/pre-commit.yml:1-37](), [.pre-commit-config.yaml:1-8](), [pyproject.toml:29-88]()

---

## GitHub Workflows

The repository uses GitHub Actions to enforce standards on every Pull Request and Push to `main` [.github/workflows/pre-commit.yml:8-12]().

*   **Environment**: Runs on `ubuntu-latest` with Python 3.12 [.github/workflows/pre-commit.yml:22-25]().
*   **Format Conversion**: The workflow dynamically converts Ruff's output format to `github` to enable inline PR annotations [.github/workflows/pre-commit.yml:32-35]().
*   **Schedule**: Runs weekly (Sunday at 00:00) to detect issues caused by upstream dependency changes [.github/workflows/pre-commit.yml:6-7]().

**Sources:** [.github/workflows/pre-commit.yml:1-37]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)

</details>



This page guides you through initial setup of `verl-recipe` and introduces the core concepts needed to understand and run training recipes. The repository provides community-contributed reinforcement learning training recipes built as extensions to the [verl](https://github.com/verl-project/verl) framework.

For detailed dependency installation steps, see [Installation and Dependencies](#2.1). For hardware-specific configuration, see [Hardware Requirements](#2.2). For recipe structure details, see [Recipe Anatomy](#2.3).

---

## Repository Architecture

The `verl-recipe` repository is designed as a **Git submodule** that extends the base `verl` framework. It maintains backward compatibility by being integrated as `verl/recipe` when used with the main `verl` repository [README.md:7-13]().

### Git Submodule Integration

The following diagram illustrates how the recipe repository bridges into the core framework entities.

**verl-recipe to verl Framework Mapping**
```mermaid
graph TB
    subgraph "verl Main Repository (Core Space)"
        VerlCore["verl/<br/>Base Framework"]
        MainPPO["verl.trainer.main_ppo"]
        SFTTrainer["verl.trainer.sft_trainer"]
        ModelMerger["verl.model_merger"]
    end
    
    subgraph "verl-recipe (Extension Space)"
        RecipeSubmodule["recipe/ (submodule)"]
        
        subgraph "Recipe Entities"
            CharCount["char_count/<br/>create_dataset.py<br/>train_sft.sh<br/>train_grpo.sh"]
            Retool["retool/<br/>Strategic Tool Use"]
            Dynamo["dynamo/<br/>dynamo_thunderagent.py"]
        end
    end
    
    RecipeSubmodule --> CharCount
    RecipeSubmodule --> Retool
    RecipeSubmodule --> Dynamo
    
    CharCount -- "calls" --> SFTTrainer
    CharCount -- "calls" --> MainPPO
    CharCount -- "uses" --> ModelMerger
    Dynamo -- "extends" --> VerlCore
```

**Sources:** [README.md:1-13](), [char_count/train_sft.sh:4](), [char_count/train_grpo.sh:4](), [dynamo/dynamo_thunderagent.py:14-42]()

---

## Core System Architecture

The `verl-recipe` system facilitates various RL training paradigms and high-performance rollout backends.

### Rollout and Training Interaction

This diagram associates system components with specific code classes and configuration parameters.

**System Component to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Training Entrypoints"
        PPO_Entry["verl.trainer.main_ppo"]
        SFT_Entry["verl.trainer.sft_trainer"]
    end

    subgraph "Rollout Backends (Infrastructure)"
        VLLM["vLLM Rollout<br/>rollout.name=vllm"]
        DynamoBE["Dynamo Backend<br/>DynamoHttpServer"]
        Thunder["ThunderAgent<br/>DynamoThunderAgentHttpServer"]
    end

    subgraph "Parallelism Engines"
        FSDP["FSDP Engine<br/>engine=fsdp"]
        Megatron["Megatron Engine<br/>engine=megatron"]
    end

    PPO_Entry --> VLLM
    PPO_Entry --> DynamoBE
    DynamoBE --> Thunder
    
    SFT_Entry --> FSDP
    SFT_Entry --> Megatron
```

**Sources:** [char_count/train_grpo.sh:5-27](), [char_count/train_sft.sh:30-45](), [dynamo/dynamo_thunderagent.py:42-46]()

---

## Prerequisites and Versioning

All recipes in `verl-recipe` depend on a specific version of the `verl` framework. This is managed via the `REQUIRED_VERL.txt` system.

### REQUIRED_VERL.txt Specification
Every recipe directory contains a `REQUIRED_VERL.txt` file which serves as the canonical source for [README.md:17-22]():
*   **Upstream URL**: The git repository for the core framework.
*   **Mode**: Whether the recipe tracks `main` (rolling) or a pinned commit/tag.
*   **Pins**: Exact `VERL_COMMIT` and `RECIPE_SUBMODULE_COMMIT` identifiers [README.md:23-29]().

### One-shot Installer
The repository provides a utility script, `install_verl.sh`, to automate environment setup based on these requirement files [README.md:33-36]().

```bash
# Example: Install pinned verl for the retool recipe
./install_verl.sh --recipe retool
```

**Sources:** [README.md:15-60](), [dynamo/REQUIRED_VERL.txt:1-5]()

---

## Basic Installation

### Standalone vs. Submodule Setup

| Setup Method | Command | Use Case |
|--------------|---------|----------|
| **Standalone Clone** | `git clone https://github.com/verl-project/verl-recipe.git` | Direct recipe development or research. |
| **Submodule Integration** | `git submodule update --init --recursive recipe` | Integration within an existing `verl` project [README.md:12](). |

**Sources:** [README.md:7-13]()

---

## Quick Start: The char_count Tutorial

The `char_count` recipe is the recommended starting point for beginners. It demonstrates a complete RLHF pipeline (Data -> SFT -> RL) using a small model (SmolLM2-135M) that can run on a single 8GB GPU [char_count/README.md:7-9]().

### Tutorial Workflow

1.  **Data Generation**: Run `python3 create_dataset.py` to generate random words and character counts in Chain-of-Thought (CoT) format [char_count/README.md:37-41]().
2.  **SFT Training**: Execute `train_sft.sh` to perform Supervised Fine-Tuning [char_count/README.md:43-47]().
3.  **Model Merging**: Use `verl.model_merger` to convert distributed checkpoints back to HuggingFace format [char_count/README.md:50-58]().
4.  **RL Training**: Run `train_grpo.sh` using the `grpo` advantage estimator and a custom reward function [char_count/README.md:60-64]().

**Sources:** [char_count/README.md:1-64](), [char_count/train_grpo.sh:4-45](), [char_count/train_sft.sh:74-97]()

---

## Next Steps

Explore the detailed child pages to dive deeper into specific setup and structure topics:

*   **[Installation and Dependencies](#2.1)**: Detailed steps for `install_verl.sh`, `pip` vs `git` methods, and mandatory dependencies like `Ray` and `vLLM`.
*   **[Hardware Requirements](#2.2)**: GPU/NPU specifications and memory optimization strategies for different model scales.
*   **[Recipe Anatomy](#2.3)**: Deep dive into the structure of shell scripts, Hydra YAML configurations, and Python reward modules.

**Sources:** [README.md:64-96](), [char_count/README.md:1-64]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [README.md](README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



This page details the installation requirements for `verl-recipe`, including the Git submodule architecture, required packages (vLLM, Ray, FSDP/Megatron), version pinning strategy via `REQUIRED_VERL.txt`, and the `install_verl.sh` one-shot installer.

## Repository Structure and Submodule Integration

The `verl-recipe` repository is designed to be used as a Git submodule of the base `verl` framework, maintaining the directory structure `verl/recipe` for backward compatibility [README.md:7-13]().

### Cloning as Submodule

```bash
git clone https://github.com/verl-project/verl.git
cd verl
git submodule update --init --recursive recipe
```

This approach ensures that `verl-recipe` integrates seamlessly with the `verl` framework's codebase while allowing independent versioning of community-contributed recipes [README.md:7-13]().

**Installation Workflow Diagram**

```mermaid
graph TB
    User["User"]
    
    subgraph "verl Repository"
        ["verl main repo"] -- "contains" --> ["verl core code"]
        ["verl core code"] -- "path" --> ["verl/__init__.py"]
    end
    
    subgraph "verl-recipe Submodule"
        ["recipe/ submodule"] -- "contains" --> ["Recipe Folders"]
        ["Recipe Folders"] -- "examples" --> ["spo/"]
        ["Recipe Folders"] -- "examples" --> ["verl_tinker/"]
    end
    
    User -->|"git clone"| ["verl main repo"]
    User -->|"git submodule update --init"| ["recipe/ submodule"]
    
    ["verl main repo"] -- ".gitmodules reference" --> ["recipe/ submodule"]
    ["Recipe Folders"] -. "imports" .-> ["verl core code"]
```

**Sources:** [README.md:7-13]()

## Version Pinning with REQUIRED_VERL.txt

Every recipe directory contains a `REQUIRED_VERL.txt` file, which serves as the canonical source for versioning requirements [README.md:15-17]().

### Metadata Fields
The `REQUIRED_VERL.txt` file includes the following key fields:
*   **UPSTREAM**: The git URL for the core `verl` project [README.md:19]().
*   **MODE**: Specifies if the recipe tracks `main` or a specific pin (`rolling` or `pinned_commit`) [README.md:20-23]().
*   **VERL_COMMIT**: The exact `git rev-parse HEAD` of the parent `verl` repository [README.md:25]().
*   **RECIPE_SUBMODULE_COMMIT**: The commit hash inside the `recipe/` submodule checkout [README.md:26]().
*   **PIP_INSTALL**: A copy-pastable command to install the required environment [README.md:21]().

**Sources:** [README.md:15-31](), [verl_tinker/REQUIRED_VERL.txt:1-12](), [dynamo/REQUIRED_VERL.txt:1-5]()

### One-shot Installer: install_verl.sh

The `install_verl.sh` script automates the setup by reading a recipe's `REQUIRED_VERL.txt` and executing the necessary installation commands [README.md:33-35]().

| Command | Action |
|---------|--------|
| `./install_verl.sh --list` | List every recipe and its pinned pip line [README.md:41](). |
| `./install_verl.sh --recipe <name> --show` | Dry-run to see the pip command [README.md:44](). |
| `./install_verl.sh --recipe <name> --method git` | Clone upstream verl at the pinned commit and install as editable [README.md:49-52](). |

**Sources:** [README.md:33-63]()

## Core Dependencies

The `verl-recipe` system requires several critical packages for distributed RL training and inference. Modern recipes, such as `verl_tinker`, leverage `uv` for high-performance dependency management [verl_tinker/REQUIRED_VERL.txt:6]().

### Dependency Stack for Advanced Recipes (e.g., verl_tinker)

```mermaid
graph TD
    subgraph "verl-recipe"
        [verl_tinker]
    end

    subgraph "Python Runtime (uv sync)"
        [verl_tinker] --> [torch==2.11.0+cu130]
        [verl_tinker] --> [vllm>=0.26.0]
        [verl_tinker] --> [ray-serve]
        [verl_tinker] --> [transformers==5.9.0]
        [verl_tinker] --> [flash-attn]
    end

    subgraph "Hardware Backends"
        [torch==2.11.0+cu130] --> [nvidia-nccl-cu13]
        [torch==2.11.0+cu130] --> [nvidia-cudnn-cu13]
        [vllm>=0.26.0] --> [triton==3.6.0]
    end

    subgraph "Communication & Kernels"
        [flash-attn] --> [quack-kernels==0.5.1]
        [flash-attn] --> [liger-kernel]
    end
```

**Sources:** [verl_tinker/pyproject.toml:12-41](), [verl_tinker/uv.lock:12-32]()

### Package Requirements Table

| Package | Version Range | Purpose |
|---------|---------------|---------|
| **verl** | Pinned Commit | Base RL training framework [verl_tinker/pyproject.toml:37]() |
| **torch** | 2.11.0+cu130 | Deep learning backend [verl_tinker/pyproject.toml:15]() |
| **ray[serve]** | Latest | Distributed orchestration and serving [verl_tinker/pyproject.toml:33]() |
| **vllm** | >=0.26.0 | LLM inference engine [verl_tinker/pyproject.toml:38]() |
| **transformers** | 5.9.0 | Model and tokenizer loading [verl_tinker/pyproject.toml:35]() |
| **fastapi** | >=0.125.0 | API surface for Tinker server [verl_tinker/pyproject.toml:13]() |
| **tinker** | 0.19.0 | Tinker protocol support [verl_tinker/pyproject.toml:34]() |

**Sources:** [verl_tinker/pyproject.toml:12-41](), [verl_tinker/uv.lock:34-108]()

## Hardware-Specific Dependencies

### GPU (NVIDIA) Stack
GPU-based recipes typically target specific CUDA versions (e.g., CU130) and require optimized kernels for performance.

*   **Communication**: `nvidia-nccl-cu13>=2.28.9` [verl_tinker/pyproject.toml:23]().
*   **Kernels**: `triton==3.6.0`, `flash-attn`, `quack-kernels==0.5.1`, and `liger-kernel` [verl_tinker/pyproject.toml:19, 14, 28, 29]().
*   **Linear Attention**: `flash-linear-attention==0.4.2` [verl_tinker/pyproject.toml:30]().

**Sources:** [verl_tinker/pyproject.toml:12-41]()

### NPU (Huawei Ascend) Stack
Recipes like `r1_ascend` or `flash_rl_ascend` require the Huawei CANN toolkit and specific NPU-compatible versions of PyTorch (`torch-npu`) and `vllm-ascend`.

*   **Communication**: HCCL (Huawei Collective Communication Library) [flash_rl_ascend/run.sh:5-15]().
*   **Quantization**: `flash-llm-rl` for online INT8 quantization [flash_rl_ascend/README.md:63-74]().

**Sources:** [README.md:74, 88]()

## Dynamo Rollout Backend Dependencies

The `dynamo` recipe introduces a high-performance async rollout backend with specific service discovery requirements.

*   **Service Discovery**: `etcd` or `NATS` for actor registration [dynamo/dynamo_thunderagent.py]().
*   **Control RPC**: `ZMQ` for weight synchronization and control signals [dynamo/dynamo_thunderagent.py]().
*   **Core verl**: Pinned to commit `d82d2777b5dc3e96a8a45168d02660312707ab98` [dynamo/REQUIRED_VERL.txt:4]().

**Sources:** [dynamo/REQUIRED_VERL.txt:1-5](), [README.md:70]()

## Installation Workflow (Example: verl_tinker)

For recipes using the `uv` package manager, the installation process is streamlined:

1.  **Clone verl and recipe**:
    ```bash
    git clone https://github.com/verl-project/verl.git
    cd verl
    git submodule update --init --recursive recipe
    ```
2.  **Sync environment**:
    ```bash
    cd recipe/verl_tinker
    uv sync --project . --python python3.12
    ```
    This command reads `pyproject.toml` and `uv.lock` to create a deterministic environment including the pinned `verl` core [verl_tinker/REQUIRED_VERL.txt:6]().

**Sources:** [verl_tinker/REQUIRED_VERL.txt:1-12](), [verl_tinker/pyproject.toml:1-83]()

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)

</details>



This page documents the hardware requirements and configurations for running `verl-recipe` training workloads. It covers supported hardware backends (NVIDIA GPUs and Huawei Ascend NPUs), resource requirements for different model sizes, and hardware-specific setup considerations including Quantization-Aware Training (QAT).

For installation instructions and software dependencies, see [Installation and Dependencies](2.1). For hardware-specific optimizations and features, see [Hardware-Specific Features](6).

---

## Supported Hardware Backends

`verl-recipe` supports two primary hardware backends with distinct configuration requirements:

**Hardware Backend Selection Logic**
```mermaid
graph TB
    subgraph "Hardware Backend Selection"
        Config["trainer.device configuration"]
        
        GPU["NVIDIA GPU Backend<br/>trainer.device=cuda"]
        NPU["Huawei Ascend NPU Backend<br/>trainer.device=npu"]
        
        Config --> GPU
        Config --> NPU
        
        GPU --> NCCL["NCCL Communication<br/>CUDA Graphs<br/>Flash Attention"]
        NPU --> HCCL["HCCL Communication<br/>Extended Timeouts<br/>Flash-RL Quantization"]
    end
    
    subgraph "GPU Ecosystem"
        CUDAReq["CUDA Toolkit"]
        NCCLReq["NCCL Library"]
        FlashAttn["Flash Attention 2"]
        NVFP4["NVFP4 Precision Support<br/>(B300 / H100+)"]
    end
    
    subgraph "NPU Ecosystem"
        CANN["CANN 8.5.0+"]
        TorchNPU["torch_npu 2.7.1+"]
        HCCLLib["HCCL Library"]
        vLLMAscend["vllm-ascend"]
    end
    
    GPU --> CUDAReq
    GPU --> NCCLReq
    GPU --> FlashAttn
    GPU --> NVFP4
    
    NPU --> CANN
    NPU --> TorchNPU
    NPU --> HCCLLib
    NPU --> vLLMAscend
```

| Backend | Device Parameter | Communication Library | Primary Use Cases |
|---------|-----------------|----------------------|-------------------|
| NVIDIA GPU | `trainer.device=cuda` | NCCL | General-purpose training, NVFP4 QAT training |
| Huawei Ascend NPU | `trainer.device=npu` | HCCL | NPU-optimized training, INT8 quantization with Flash-RL |

Sources: [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:149-150](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:149-150](), [qat/README.md:183-184]()

---

## Minimum Hardware Requirements by Model Size

The following table provides minimum hardware configurations for different model sizes based on the provided training scripts. Note that memory requirements vary based on sequence length (e.g., 20k tokens require more resources).

| Model Size | Minimum NPUs/GPUs | Recommended Nodes | Memory per Device | Tensor Parallel (`gen_tp`) | Sequence Parallel (`sp_size`) | FSDP Size | Example Configuration |
|------------|-------------------|-------------------|-------------------|-----------------|-------------------|-----------|----------------------|
| 3B (Qwen2.5-VL) | 8 | 1 | 32GB+ | 1 | 1 | -1 (auto) | Single node, no TP [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:62-67,145-146]() |
| 30B (Qwen3-VL) | 16 | 1 | 64GB+ | 4 | 1 | 16 | Single node, high FSDP [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:63-68,146-147]() |
| 30B (Qwen3 MoE) | 128 | 8 | 64GB+ | 2 | 16 | -1 (auto) | Multi-node, high SP [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh:7-9,53-60]() |
| 32B (Qwen2.5) | 16 | 1 | 64GB+ | 4 | 8 | -1 (auto) | 20k token length config [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-64,141-142]() |
| 30B (QAT NVFP4) | 8 | 1 | 80GB (B300/H100) | 1 | 1 | -1 (auto) | FSDP QAT [qat/run_qwen3_30b_w4a16.sh:67-72,162-163]() |

---

## NVFP4 QAT Hardware Requirements (GPU)

Quantization-Aware Training (QAT) for NVFP4 precision (W4A16) has specific hardware and software environment requirements.

**Hardware Support:**
* Requires **NVIDIA B300** or newer architectures supporting the NVFP4 data format for full hardware acceleration [qat/README.md:183-184]().

**Software Environment for QAT:**
* **FSDP Backend:** Requires `vllm/vllm-openai:v0.15.0` or newer [qat/README.md:29-30]().
* **Megatron Backend:** Requires `verlai/verl:vllm012.latest` and manual installation of `Megatron-Bridge` [qat/README.md:105-108]().

**QAT Implementation Flow:**
```mermaid
graph LR
    subgraph "Training (BF16 Weights)"
        Forward["Forward: Fake Quantize<br/>(Weight -> FP4 -> BF16)"]
        Backward["Backward: STE<br/>(Straight-Through Estimator)"]
        Optim["Optimizer.step() on BF16"]
    end
    
    subgraph "Rollout (NVFP4 Weights)"
        Gather["Gather Full Params"]
        Pack["Pack Weights to NVFP4"]
        vLLM["Load into vLLM Engine"]
        Inference["Inference (Marlin Kernel)"]
    end
    
    Optim -- "Sync Weights" --> Gather
    Gather --> Pack
    Pack --> vLLM
    vLLM --> Inference
```
Sources: [qat/README.md:158-171]()

---

## NPU-Specific Configuration (Huawei Ascend)

Ascend NPU training requires specific environment variables for communication stability and performance tuning.

**Required Environment Variables:**

| Variable | Recommended Value | Purpose |
|----------|-------------------|---------|
| `VLLM_USE_V1` | `1` | Enable vLLM v1 API [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4]() |
| `HCCL_CONNECT_TIMEOUT` | `5400` | HCCL connection timeout in seconds [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5]() |
| `HCCL_OP_EXPANSION_MODE` | `"AIV"` | HCCL operation expansion mode [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:5]() |
| `VLLM_ASCEND_ENABLE_FLASHCOMM` | `1` | Enable FlashComm optimization for Ascend [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:6]() |
| `LD_PRELOAD` | `/usr/local/lib/libjemalloc.so.2` | Use jemalloc for better memory management [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:7]() |
| `USE_OPTIMIZED_MODEL` | `0` | Disable optimized models for RLHF training stability [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:10]() |

---

## Memory Requirements and Optimization Strategies

Memory usage is controlled via several key parameters in the Hydra configuration.

**Parallelism and Offloading Strategies:**
* **Parameter/Optimizer Offload:** Enabled via `actor_rollout_ref.actor.fsdp_config.param_offload=True` and `optimizer_offload=True` to save VRAM at the cost of throughput [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh:104-105]().
* **Ulysses Sequence Parallel:** Configured via `ulysses_sequence_parallel_size`. For long-context models (e.g., 20k tokens), high `sp_size` (8-16) is mandatory to fit the KV cache and activations [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-61]().
* **GPU Memory Utilization:** The `rollout.gpu_memory_utilization` parameter (default `0.6` to `0.9`) controls how much memory vLLM reserves for KV cache [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh:111]().

**Token Budget Management:**
Recipes use a token-based budget to prevent OOM during the training phase:
```bash
# Example from Qwen3-30B script
actor_ppo_max_token_len=$(((max_prompt_length + max_response_length) * 2))
# Applied to actor configuration
actor_rollout_ref.actor.ppo_max_token_len_per_gpu=${actor_ppo_max_token_len}
```
Sources: [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:63,101]()

---

## Hardware-Specific Optimization Comparison

| Feature | NVIDIA GPU (CUDA) | Huawei Ascend (NPU) |
|---------|-------------------|----------------------|
| **Communication** | NCCL | HCCL |
| **Quantization** | NVFP4 (W4A16) via QAT | INT8 via Flash-RL |
| **Attention** | Flash Attention 2 | FlashComm / CANN Kernels |
| **Graph Mode** | CUDA Graphs (`enforce_eager=False`) | Eager Mode Recommended (`enforce_eager=True`) |
| **Compilation** | `torch.compile` supported | `use_torch_compile=False` typically [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:107]() |

**NPU-Specific Rollout Tuning:**
For Ascend NPUs, `actor_rollout_ref.rollout.enforce_eager=True` is often required to avoid compatibility issues with the vLLM Ascend backend [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:110]().

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:107-110](), [qat/README.md:173-178](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:5-8]()

---

# Page: Recipe Anatomy

# Recipe Anatomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)

</details>



This document describes the structure and integration of components in verl-recipe training recipes. Each recipe consists of four key elements: shell scripts for execution, Python entry points for orchestration, Hydra YAML configurations for parameters, and custom Python modules for task-specific logic. Understanding how these components integrate is essential for using and extending recipes.

For installation requirements, see [Installation and Dependencies](2.1). For hardware-specific setup, see [Hardware Requirements](2.2). For complete recipe examples, see [Recipe Examples](7).

## Core Components Overview

A recipe integrates four distinct components that work together to execute training:

```mermaid
graph TB
    subgraph User["User Invocation"]
        [ShellCmd]
    end
    
    subgraph ShellScript["1. Shell Script (run_*.sh, train_*.sh)"]
        [EnvVars]
        [PathVars]
        [TrainingVars]
        [PythonCall]
    end
    
    subgraph PyEntry["2. Python Entry Point (main_dapo.py, main_ppo.py)"]
        [ConfigLoad]
        [TaskRunner]
        [TrainerInit]
        [ImportCustom]
    end
    
    subgraph Config["3. Hydra YAML Configuration (*.yaml in config/)"]
        [DataConfig]
        [ModelConfig]
        [TrainerConfig]
        [AlgoConfig]
    end
    
    subgraph Custom["4. Custom Python Modules (.py files in recipe/)"]
        [RewardFn]
        [DatasetGen]
    end
    
    [ShellCmd] --> [ShellScript]
    [ShellScript] --> [PyEntry]
    [EnvVars] -. "set context" .-> [PyEntry]
    [PathVars] -. "override" .-> [Config]
    [TrainingVars] -. "override" .-> [Config]
    [PythonCall] --> [ConfigLoad]
    
    [ConfigLoad] --> [Config]
    [Config] --> [TrainerInit]
    [TaskRunner] --> [TrainerInit]
    [ImportCustom] --> [Custom]
    
    [TrainerInit] -. "uses" .-> [Custom]
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:1-152](), [char_count/train_grpo.sh:1-45](), [char_count/reward_function.py:1-34]()

## Component 1: Shell Scripts

Shell scripts serve as the primary entry point for training execution. They configure the environment, define paths, set training parameters, and invoke Python entry points with Hydra configuration overrides.

### Script Structure Pattern

All training shell scripts follow a consistent pattern:

| Section | Purpose | Example Code |
|---------|---------|--------------|
| Environment setup | Set system-level variables | `export VLLM_USE_V1=1` |
| Experiment metadata | Define project/experiment names | `project_name='DAPO'` |
| Path configuration | Specify model and data locations | `MODEL_PATH="${RAY_DATA_HOME}/models/..."` |
| Parallelism parameters | Configure model/data parallel | `sp_size=4`, `gen_tp=4` |
| Python invocation | Call entry point with config | `python3 -m recipe.dapo.main_dapo` |

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:1-71](), [char_count/train_sft.sh:1-97]()

### Environment Variables

Shell scripts set environment variables that control runtime behavior, especially for hardware backends like NPU (Ascend):

```bash
# vLLM API version selection
export VLLM_USE_V1=1

# NPU-specific communication timeouts
export HCCL_CONNECT_TIMEOUT=5400
export HCCL_EXEC_TIMEOUT=3600

# Performance optimizations
export LD_PRELOAD=/usr/local/lib/libjemalloc.so.2
export VLLM_ASCEND_ENABLE_FLASHCOMM=1
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-7](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

### Parameter Override Pattern

Shell scripts override Hydra configuration using dot-notation syntax passed to the Python entry point:

```bash
ray job submit --address "${RAY_ADDRESS}" \
    -- python3 -m recipe.dapo.main_dapo \
    data.train_files="${TRAIN_FILE}" \
    actor_rollout_ref.model.path="${MODEL_PATH}" \
    actor_rollout_ref.actor.strategy=fsdp2 \
    trainer.total_training_steps=100
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:68-152]()

## Component 2: Python Entry Points

Python entry points orchestrate the training process by loading configurations and initializing the Ray-based distributed infrastructure.

### Entry Point Responsibilities

```mermaid
graph TB
    [EntryPoint] --> [HydraLoad]
    [HydraLoad] --> [RaySubmit]
    [RaySubmit] --> [TaskRunnerCreate]
    
    subgraph Initialization["TaskRunner Phase"]
        [TaskRunnerCreate] --> [AddWorkers]
        [AddWorkers] --> [InitResourcePool]
    end
    
    subgraph TrainingLoop["Trainer Phase"]
        [InitResourcePool] --> [TrainerInit]
        [TrainerInit] --> [Fit]
    end
    
    [AddWorkers] -. "add_actor_rollout_worker" .-> [RayWorkerGroup]
    [TrainerInit] -. "RayDAPOTrainer" .-> [fit_method]
```

**Sources:** [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:81-112]()

### The TaskRunner Pattern

Entry points like `DAPOTaskRunner` inherit from `BaseTaskRunner` to manage the lifecycle of distributed workers. They are responsible for:
1. **Adding Workers:** Calling `add_actor_rollout_worker` and `add_critic_worker` to instantiate Ray actors [dapo/main_dapo.py:52-53]().
2. **Dataset Creation:** Initializing `train_dataset` and `val_dataset` using `create_rl_dataset` [dapo/main_dapo.py:77-92]().
3. **Trainer Instantiation:** Creating the algorithm-specific trainer (e.g., `RayDAPOTrainer`) and calling `trainer.fit()` [dapo/main_dapo.py:98-111]().

**Sources:** [dapo/main_dapo.py:38-112]()

## Component 3: Hydra Configuration Files

Hydra YAML files define all training parameters in a hierarchical, composable structure. Configuration is loaded via the `@hydra.main` decorator.

### Configuration Hierarchy

Recipes typically extend base configurations from `verl`. For example, `dapo_trainer.yaml` searches the verl path and defaults to `ppo_trainer`:

```yaml
hydra:
  searchpath:
    - file://verl/trainer/config

defaults:
  - ppo_trainer
  - _self_
```

**Sources:** [dapo/config/dapo_trainer.yaml:1-7]()

### Key Configuration Sections

#### Reward and Algorithm Configuration
Recipes define algorithm-specific logic, such as the `dapo` reward manager and group filtering for GRPO-style advantage estimation:

```yaml
reward:
  reward_manager:
    name: dapo
  reward_kwargs:
    overlong_buffer_cfg:
      enable: False
      len: 0

algorithm:
  filter_groups:
    _target_: verl.trainer.config.FilterGroupsConfig
    enable: False
```

**Sources:** [dapo/config/dapo_trainer.yaml:12-29]()

## Component 4: Custom Python Modules

Custom Python modules implement task-specific logic such as reward functions and dataset generators.

### Reward Functions
Reward functions evaluate generated responses. In the `char_count` recipe, the reward function extracts the boxed answer and compares it to the ground truth length:

[char_count/reward_function.py:22-34]()

**Sources:** [char_count/reward_function.py:1-34]()

### Dataset Generators
Dataset generation scripts like `create_dataset.py` prepare data in parquet format, distinguishing between SFT (prompt-response pairs) and RL (prompts with metadata) formats.

**Sources:** [char_count/create_dataset.py:116-198]()

## Recipe Anatomy Summary

| Component | Example File | Primary Role |
|-----------|--------------|--------------|
| **Shell Script** | `run_dapo_*.sh` | Environment setup, HW-specific flags, CLI overrides. |
| **Python Entry** | `main_dapo.py` | Ray orchestration, TaskRunner management, trainer loop. |
| **Hydra Config** | `dapo_trainer.yaml` | Hierarchical parameter defaults, search path management. |
| **Custom Logic** | `reward_function.py` | Task-specific evaluation (e.g., math accuracy, char count). |

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:1-152](), [dapo/main_dapo.py:1-122](), [dapo/config/dapo_trainer.yaml:1-31](), [char_count/reward_function.py:1-34]()

---

# Page: Fault Recovery System

# Fault Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



The Fault Recovery System provides automatic failure detection and recovery for distributed RL training workloads. It enables training to resume from failures without regenerating expensive rollout data by implementing a token checkpointing system that continuously saves generation progress. This system handles rollout worker failures, training infrastructure failures, and full cluster failures through a hierarchy of recovery strategies.

**Scope**: This document covers the fault recovery infrastructure's architecture, token checkpointing mechanism, failure detection, and recovery strategies. For information about training algorithms that use this infrastructure, see [Training Algorithms](#5). For rollout infrastructure details, see [vLLM Rollout System](#4.3). For configuration parameters, see [Configuration Options](#3.4).

---

## Architecture Overview

The fault recovery system operates as a coordinator that wraps existing training components with monitoring and recovery capabilities. It consists of persistent state management actors, background monitoring tasks, and wrapped training components.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Coordinator"
        FaultMgr["FaultMgr (Singleton Class)<br/>fault_manager.py:220"]
    end
    
    subgraph "Persistent State Management"
        TokensDict["TokensDict Ray Actor<br/>fault_manager.py:26<br/>- Thread-safe token storage<br/>- Auto-save to disk"]
        TokensQueue["tokens_queue Ray Queue<br/>fault_manager.py:232<br/>- Inter-process communication"]
    end
    
    subgraph "Monitoring Infrastructure"
        CatchTokensTask["catch_rollout_tokens<br/>fault_manager.py:332<br/>- Background Ray task<br/>- Consumes queue"]
        NodeWorkerActors["NodeWorker Ray Actors<br/>fault_manager.py:156<br/>- GPU/NPU monitoring"]
    end
    
    subgraph "Wrapped Training Components"
        FRAgentLoop["FaultRecoverAgentLoopManager<br/>fault_recover_agent_loop.py:106<br/>- Wrapped generate_sequences"]
        FRvLLMReplica["FaultRecovervLLMReplica<br/>- Token reporting to queue"]
        FRServerMgr["FaultRecoverAsyncLLMServerManager<br/>fault_recover_agent_loop.py:31<br/>- Injects global_id tracking"]
    end
    
    FaultMgr -->|"init_tokens_queue()"| TokensQueue
    FaultMgr -->|"Creates"| TokensDict
    FaultMgr -->|"Spawns"| CatchTokensTask
    FaultMgr -->|"Creates if enabled"| NodeWorkerActors
    
    FRAgentLoop -->|"Manages"| FRvLLMReplica
    FRAgentLoop -->|"Uses"| FRServerMgr
    
    FRServerMgr -->|"generate() puts ids"| TokensQueue
    FRvLLMReplica -->|"Completion puts data"| TokensQueue
    CatchTokensTask -->|"Consumes from"| TokensQueue
    CatchTokensTask -->|"update_datas()"| TokensDict
```

**Diagram: Fault Recovery Component Architecture and Data Flow**

For a deep dive into the coordination logic and individual actor roles, see [Architecture and Components](#3.1).

**Sources**: [fault_recover/fault_manager.py:26-346](), [fault_recover/agent_loop/fault_recover_agent_loop.py:31-138]()

---

## Token Checkpointing System

The token checkpointing system enables recovery from rollout failures by continuously saving generation progress to disk. This eliminates the need to regenerate tokens when failures occur during or after the rollout phase.

### TokensDict and Auto-Save

The `TokensDict` actor provides thread-safe persistent storage for token generation state. It maintains a dictionary mapping `global_id` (batch index) to token information [fault_recover/fault_manager.py:26-50]().

*   **Atomic Writes**: The system uses `torch.save()` to a temporary path followed by `os.replace()` to ensure atomic writes that cannot be corrupted by mid-write failures [fault_recover/fault_manager.py:139-140]().
*   **Daemon Thread**: An internal `_auto_save` thread runs every `save_interval` seconds to persist state [fault_recover/fault_manager.py:130-152]().
*   **Step Persistence**: When a batch completes, a `global_step_{iteration}.pt` file is created to provide a stable recovery point for that training step [fault_recover/fault_manager.py:146-151]().

For details on checkpoint file formats and recovery logic, see [Token Checkpointing](#3.2).

**Sources**: [fault_recover/fault_manager.py:26-153]()

---

## Failure Detection Mechanisms

The system implements multiple complementary detection mechanisms operating at different layers of the training pipeline.

### Monitoring Hierarchy

```mermaid
graph TB
    OriginalMethod["AgentLoopManager.generate_sequences"]
    
    TimeoutDecorator["timeout() decorator<br/>fault_manager.py:391<br/>- SIGALRM signal handler<br/>- Chip monitoring"]
    
    CatchFaultDecorator["catch_rollout_fault() decorator<br/>fault_manager.py:349<br/>- Exception catching<br/>- Rebuild triggering"]
    
    WrappedMethod["FaultRecoverAgentLoopManager.generate_sequences"]
    
    OriginalMethod -->|"Wrapped by"| CatchFaultDecorator
    CatchFaultDecorator -->|"Wrapped by"| TimeoutDecorator
    TimeoutDecorator --> WrappedMethod
```

**Diagram: Decorator Wrapping Hierarchy**

*   **Exception Detection**: The `catch_rollout_fault` decorator catches `RayActorError` or network failures during rollout and initiates recovery [fault_recover/fault_manager.py:349-388]().
*   **Silent Failure Detection**: The `timeout` decorator uses `SIGALRM` and hardware utilization checks via `NodeWorker` to detect hung processes [fault_recover/fault_manager.py:391-450]().
*   **Hardware Monitoring**: `NodeWorker` actors poll chip core utilization (GPU/NPU) to verify if a timeout is legitimate or a false positive [fault_recover/fault_manager.py:156-217]().

For details on detection thresholds and timeout logic, see [Failure Detection and Recovery](#3.3).

**Sources**: [fault_recover/fault_manager.py:156-450]()

---

## Recovery Strategies

The system implements a three-tier recovery hierarchy, progressing from lightweight to heavyweight approaches based on failure severity.

| Level | Strategy | Trigger | Action |
| :--- | :--- | :--- | :--- |
| **1** | `rebuild_wg` | Rollout exception / Timeout | Recreates worker groups and reinits models [fault_recover/fault_manager.py:296-329](). |
| **2** | `rebuild_manager` | Persistent wg failure | Kills old workers, recreates `AgentLoopManager`, and reloads model weights [fault_recover/fault_manager.py:556-589](). |
| **3** | `reschedule` | Initialization failure | Full `ray.shutdown()` and cluster restart [fault_recover/fault_manager.py:265-293](). |

Before any rebuild, the system performs safety checks to verify that model checkpoints exist and that the Ray cluster has sufficient available resources [fault_recover/fault_manager.py:604-631]().

For a detailed walkthrough of the rebuild process, see [Failure Detection and Recovery](#3.3).

**Sources**: [fault_recover/fault_manager.py:265-631]()

---

## Configuration and Usage

Fault recovery is integrated via Hydra configuration and specialized entry points.

### Configuration Overview
The system is controlled by the `fault_manager` block in the trainer configuration. Key parameters include `max_rebuild_times`, `timeout_chip_free`, and `tokens_save_interval` [fault_recover/README.md:48-67]().

For a full list of parameters and their effects, see [Configuration Options](#3.4).

### Basic Usage
To enable fault recovery in a recipe, the `fault_manager.enable=True` flag must be set, and the `fault_recover_single_turn_agent` must be specified as the default agent loop [fault_recover/run_qwen2_5_0.5b_megatron.sh:27-28]().

For step-by-step instructions and troubleshooting tips, see [Usage and Examples](#3.5).

**Sources**: [fault_recover/README.md:48-67](), [fault_recover/run_qwen2_5_0.5b_megatron.sh:27-59]()

---

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



This page documents the architecture and key components of the Fault Recovery System, a critical infrastructure layer in `verl-recipe`. The system enables resilient distributed training by detecting failures, preserving generation state via token-level checkpoints, and rebuilding failed components without losing iteration progress.

**Scope**: This page focuses on architectural design and component responsibilities. For details on checkpointing, see [Token Checkpointing](#3.2). For detection and recovery logic, see [Failure Detection and Recovery](#3.3).

---

## System Overview

The Fault Recovery System operates as a coordinator layer that wraps the base training infrastructure. It consists of four core infrastructure components and several wrapper classes that add fault recovery capabilities to existing actors.

### Core Design Principles

1.  **Non-invasive Integration**: The system wraps existing components rather than modifying their internals.
2.  **Persistent State**: Token generation progress is continuously saved to enable recovery without full regeneration.
3.  **Hierarchical Recovery**: Different failure types trigger different strategies (rebuild workers vs. restart cluster).
4.  **Hardware Monitoring**: Active monitoring of GPU/NPU utilization to detect hung processes or "zombie" workers.

---

## Architecture Diagram

```mermaid
graph TB
    subgraph "Initialization Phase"
        TaskRunner["FaultRecoverTaskRunner"]
        FMInit["FaultMgr.init_tokens_queue()"]
        FMBind["FaultMgr.bind_trainer(trainer)"]
    end
    
    subgraph "Core Infrastructure Components"
        FaultMgr["FaultMgr<br/>(Singleton Class)<br/>Static coordinator"]
        TokensDict["TokensDict<br/>(Ray Actor)<br/>Persistent token state"]
        TokensQueue["tokens_queue<br/>(Ray Queue)<br/>Inter-actor communication"]
        NodeWorkers["NodeWorker Actors<br/>Hardware monitoring"]
    end
    
    subgraph "Training Infrastructure"
        Trainer["FaultRecoverRayPPOTrainer"]
        AgentLoopMgr["FaultRecoverAgentLoopManager"]
        AgentLoopWorkers["FaultRecoverAgentLoopWorker"]
        ServerMgr["FaultRecoverAsyncLLMServerManager"]
    end
    
    subgraph "Rollout Infrastructure"
        VLLMReplicas["FaultRecovervLLMReplica"]
        AsyncLLM["AsyncFaultRecoverLLM"]
    end
    
    subgraph "Monitoring Tasks"
        CatchTokens["catch_rollout_tokens<br/>(Ray Task)<br/>Queue consumer"]
        CatchFault["catch_rollout_fault<br/>(Decorator)<br/>Exception handler"]
        TimeoutDec["timeout<br/>(Decorator)<br/>SIGALRM handler"]
    end
    
    TaskRunner --> FMInit
    FMInit --> TokensQueue
    TaskRunner --> FMBind
    FMBind --> TokensDict
    FMBind --> NodeWorkers
    FMBind --> CatchTokens
    
    FaultMgr -.manages.-> TokensDict
    FaultMgr -.manages.-> TokensQueue
    FaultMgr -.manages.-> NodeWorkers
    FaultMgr -.wraps.-> AgentLoopMgr
    
    Trainer --> AgentLoopMgr
    AgentLoopMgr --> AgentLoopWorkers
    AgentLoopWorkers --> ServerMgr
    ServerMgr --> VLLMReplicas
    VLLMReplicas --> AsyncLLM
    
    AsyncLLM -->|"put req_info"| TokensQueue
    TokensQueue -->|"get req_info"| CatchTokens
    CatchTokens -->|"update_datas"| TokensDict
    
    CatchFault -.wraps.-> AgentLoopMgr
    TimeoutDec -.wraps.-> AgentLoopMgr
    
    NodeWorkers -.checked by.-> TimeoutDec
```

**Figure 1**: Overall architecture showing core infrastructure, training components, and monitoring tasks.

**Sources**: `[fault_recover/fault_manager.py:220-639]()`, `[fault_recover/agent_loop/fault_recover_agent_loop.py:1-138]()`

---

## Core Infrastructure Components

### FaultMgr: The Singleton Coordinator

`FaultMgr` is a singleton class with class-level state that acts as the central coordinator for all fault recovery operations. It does not instantiate objects; instead, all methods are classmethods that operate on class-level attributes.

**Key Responsibilities**:
*   Initialize and manage Ray Queue and Ray Actors.
*   Bind to the trainer and wrap critical methods with fault recovery decorators.
*   Coordinate rebuild operations when failures occur.
*   Maintain the mapping between vLLM request IDs and global batch IDs.

**Class-Level State** `[fault_recover/fault_manager.py:220-229]()`:

| Attribute | Type | Purpose |
| :--- | :--- | :--- |
| `trainer` | `FaultRecoverRayPPOTrainer` | Reference to the bound trainer instance. |
| `tokens_queue` | Ray Queue | Queue for token generation progress updates. |
| `tokens_dict` | `TokensDict` actor handle | Handle to persistent token storage actor. |
| `request_global_id_map` | `dict` | Maps vLLM request IDs to batch global IDs. |
| `node_workers` | `list[NodeWorker]` | Handles to hardware monitoring actors. |
| `device_type` | `str` | Device type ("cpu", "gpu", or "npu"). |

**Sources**: `[fault_recover/fault_manager.py:230-639]()`

---

### TokensDict: Persistent State Actor

`TokensDict` is a Ray actor that maintains the persistent state of token generation progress. It runs on the Ray head node and stores token information for each request in the current batch.

**Core Data Structure** `[fault_recover/fault_manager.py:26-36]()`:
The actor maintains a dictionary mapping global IDs to token metadata, including `new_token_ids`, `finished` status, and `log_probs`.

**Thread-Safe Operations** `[fault_recover/fault_manager.py:44-87]()`:
All state updates (`update_data`, `update_datas`, `clear`) are protected by a `threading.Lock` to ensure consistency between the async queue consumer and the auto-save thread.

**Auto-Save Mechanism** `[fault_recover/fault_manager.py:130-152]()`:
The actor runs a background thread (`_auto_save`) that:
1.  Saves token state every `save_interval` seconds (default 5s).
2.  Uses atomic file replacement: writes to a temporary file, then calls `os.replace()`.
3.  Creates a "finished" checkpoint when all requests in an iteration complete.

**Sources**: `[fault_recover/fault_manager.py:25-153]()`

---

### tokens_queue: Inter-Process Communication

The `tokens_queue` is a Ray Queue named `"fault_manager_queue"` that enables asynchronous communication between vLLM replicas and the token monitoring task.

**Queue Lifecycle**:
1.  **Creation** `[fault_recover/fault_manager.py:231-238]`: Created by `FaultMgr.init_tokens_queue()` with a head-node scheduling strategy.
2.  **Population** `[fault_recover/agent_loop/fault_recover_agent_loop.py:61-88]`: `FaultRecoverAsyncLLMServerManager` puts `(request_id, global_id)` tuples and request completion info.
3.  **Consumption** `[fault_recover/fault_manager.py:332-346]`: The `catch_rollout_tokens` task continuously pulls from the queue and updates `TokensDict`.

**Sources**: `[fault_recover/fault_manager.py:231-238, 332-346, 641-646]()`, `[fault_recover/agent_loop/fault_recover_agent_loop.py:61-88]()`

---

### NodeWorker: Hardware Monitoring Actors

`NodeWorker` actors monitor GPU/NPU chip utilization on each node to detect hung processes. One actor is created per node, scheduled with node affinity to ensure local hardware access.

**Chip Utilization Detection** `[fault_recover/fault_manager.py:162-201]`:
*   **GPU**: Executes `nvidia-smi dmon -c 1 -i <gpu_id> -s u` to extract utilization percentages.
*   **NPU**: Executes `npu-smi info -i <npu_id> -c <chip_id> -t usages` to extract Aicore utilization.

The `is_chip_free()` method parses these outputs to find devices used by specific actor PIDs and returns `True` only if all chips show 0% utilization, indicating a successful process exit or a total hang.

**Sources**: `[fault_recover/fault_manager.py:155-218, 591-601]()`

---

## Wrapper Components

### FaultRecoverAgentLoopManager

Extends the base `AgentLoopManager` to inject fault-tolerant replica and worker classes.

**Component Substitution** `[fault_recover/agent_loop/fault_recover_agent_loop.py:130-134]`:
*   `rollout_replica_class` is set to `FaultRecovervLLMReplica`.
*   `agent_loop_workers_class` is set to `FaultRecoverAgentLoopWorker`.

**Sources**: `[fault_recover/agent_loop/fault_recover_agent_loop.py:106-138]()`

### AsyncFaultRecoverLLM

Extends vLLM's `AsyncLLM` to report token generation progress to the queue from within the vLLM engine core.

**Output Handler Modification** `[fault_recover/async_llm.py:13-84]`:
The `_run_output_handler` method is overridden to retrieve the `tokens_queue` and push token metadata (`new_token_ids`, `finished` status) as the engine generates them.

**Sources**: `[fault_recover/async_llm.py:12-85]()`

### AsyncFaultRecoverActorRolloutRefWorker

Extends `AsyncActorRolloutRefWorker` to add methods for retrieving device information and process IDs needed by the hardware monitoring system.

**Additional Methods** `[fault_recover/megatron_workers.py:10-22]`:
*   `get_device_name()`: Returns "cpu", "gpu", or "npu".
*   `get_pid()`: Returns the OS process ID.
*   `get_node_pids()`: Returns a tuple of `(node_id, pid)` for NodeWorker affinity.

**Sources**: `[fault_recover/megatron_workers.py:1-22]()`

---

## Component Initialization Flow

The fault recovery infrastructure is initialized in a specific sequence during trainer setup:

```mermaid
sequenceDiagram
    participant Main as main_ppo.py
    participant Runner as FaultRecoverTaskRunner
    participant FM as FaultMgr
    participant Queue as tokens_queue
    participant Trainer as FaultRecoverRayPPOTrainer
    participant TD as TokensDict
    participant NW as NodeWorkers
    participant ALM as AgentLoopManager
    
    Main->>Runner: Create TaskRunner
    Runner->>FM: FaultMgr.init_tokens_queue()
    FM->>Queue: Create Ray Queue on head node
    
    Runner->>Trainer: Create Trainer
    Trainer->>Trainer: Initialize worker groups
    Trainer->>FM: FaultMgr.bind_trainer(self)
    
    FM->>TD: Create TokensDict actor
    Note over TD: Auto-save thread starts
    
    FM->>FM: Start catch_rollout_tokens task
    Note over FM: Continuous queue monitoring
    
    FM->>Trainer: Get device_type and PIDs
    
    alt timeout_chip_check enabled
        FM->>NW: Create NodeWorker per node
    end
    
    FM->>ALM: Wrap generate_sequences with decorators
    Note over FM,ALM: catch_rollout_fault + timeout
    
    Trainer-->>Runner: Trainer ready
```

**Figure 2**: Component initialization sequence.

**Sources**: `[fault_recover/fault_manager.py:230-263]()`

---

## Summary of Communication Patterns

| Flow | Logic | Code Pointers |
| :--- | :--- | :--- |
| **Request Tracking** | `ServerManager` puts `(req_id, global_id)` into queue before generation. | `[fault_recover/agent_loop/fault_recover_agent_loop.py:61-68]()` |
| **Token Updates** | `AsyncFaultRecoverLLM` puts token chunks into queue during vLLM engine steps. | `[fault_recover/async_llm.py:32-38]()` |
| **State Persistence** | `catch_rollout_tokens` task consumes queue and calls `TokensDict.update_datas`. | `[fault_recover/fault_manager.py:332-346]()` |
| **Hardware Sync** | `NodeWorker` checks chip usage to confirm if a timeout is a real hang. | `[fault_recover/fault_manager.py:162-201]()` |

**Sources**: `[fault_recover/fault_manager.py:1-683]()`, `[fault_recover/agent_loop/fault_recover_agent_loop.py:1-138]()`, `[fault_recover/async_llm.py:1-85]()`, `[fault_recover/megatron_workers.py:1-22]()`

---

# Page: Token Checkpointing

# Token Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/utils/async_flow_checkpoint_engine_hccl.py](async_flow/utils/async_flow_checkpoint_engine_hccl.py)
- [async_flow/utils/checkpoint_engine/flexfetch_checkpoint_engine.py](async_flow/utils/checkpoint_engine/flexfetch_checkpoint_engine.py)

</details>



## Purpose and Scope

This document describes the token checkpointing system, a critical component of the fault recovery infrastructure that enables training to resume from failures without regenerating expensive rollout data. Token checkpointing saves generated token sequences, log probabilities, and associated metadata to disk during vLLM generation, allowing the system to recover and continue from the point of failure.

For information about the broader fault recovery architecture and failure detection mechanisms, see [Failure Detection and Recovery](#3.3). For configuration details, see [Configuration Options](#3.4).

## Overview

Token checkpointing solves a fundamental problem in reinforcement learning training: when a failure occurs during the rollout phase (e.g., vLLM server crash, network timeout), the system would normally need to regenerate all token sequences from scratch. Since generation is computationally expensive and time-consuming, the token checkpointing system continuously saves generation progress to persistent storage.

The system operates through three key mechanisms:

1.  **Incremental token reporting**: vLLM replicas report each generated token to a Ray queue in real-time.
2.  **Persistent storage**: A `TokensDict` Ray Actor aggregates and periodically saves tokens to disk using atomic file writes.
3.  **Checkpoint-based recovery**: On failure, the system loads the most recent checkpoint and resumes generation only for incomplete requests.

**Sources**: [fault_recover/fault_manager.py:26-153](), [fault_recover/README.md:1-70]()

## Architecture Components

### TokensDict Ray Actor

The `TokensDict` class is a Ray Actor defined in [fault_recover/fault_manager.py:26-153]() that serves as the central persistent storage for token generation state. It maintains an in-memory dictionary mapping global request IDs to token information and runs a background thread for automatic disk persistence.

```mermaid
graph TB
    subgraph "TokensDict Ray Actor [fault_recover/fault_manager.py]"
        InMemory["index_prompt_tokens<br/>(Dict[str, Dict])"]
        Lock["_lock<br/>(threading.Lock)"]
        SaveThread["saving_thread<br/>(Background Thread)"]
        Config["Configuration<br/>- auto_save_path<br/>- save_interval<br/>- batch_size"]
    end
    
    subgraph "Storage"
        TmpFile["tmp/tokens.pt<br/>(Temporary)"]
        MainFile["tokens.pt<br/>(Active Checkpoint)"]
        StepFile["global_step_N.pt<br/>(Finalized Checkpoint)"]
    end
    
    InMemory -->|periodic save| SaveThread
    SaveThread -->|1. write| TmpFile
    TmpFile -->|2. os.replace| MainFile
    MainFile -->|3. copy when complete| StepFile
    Lock -->|protects| InMemory
    
    Config --> SaveThread
```

**Diagram: TokensDict Internal Architecture**

The actor provides thread-safe operations for updating token data:

*   `update_data(global_id, new_token_info)`: Updates a single request's token information [fault_recover/fault_manager.py:44-58]().
*   `update_datas(global_id_map, req_info)`: Batch updates multiple requests [fault_recover/fault_manager.py:60-70]().
*   `get()`: Returns the complete token dictionary [fault_recover/fault_manager.py:85-87]().
*   `clear(latest_model_ckpt_step)`: Clears memory and removes expired checkpoints [fault_recover/fault_manager.py:89-108]().
*   `try_load()`: Attempts to load from disk checkpoint [fault_recover/fault_manager.py:110-126]().

**Sources**: [fault_recover/fault_manager.py:26-153]()

### Auto-Save Mechanism

The auto-save mechanism runs in a background daemon thread (`_auto_save` method [fault_recover/fault_manager.py:130-153]()) that periodically writes the in-memory token state to disk. The process ensures data integrity through atomic file operations:

```mermaid
sequenceDiagram
    participant SaveThread as "Saving Thread [_auto_save]"
    participant Lock as "Thread Lock [_lock]"
    participant Memory as "index_prompt_tokens"
    participant TmpFile as "tmp/tokens.pt"
    participant MainFile as "tokens.pt"
    participant StepFile as "global_step_N.pt"
    
    loop Every save_interval seconds
        SaveThread->>Lock: Acquire lock
        SaveThread->>Memory: Read current state
        SaveThread->>TmpFile: torch.save(data)
        SaveThread->>MainFile: os.replace(tmp, main)
        Note over SaveThread,MainFile: Atomic operation
        SaveThread->>Memory: Check if all finished
        
        alt All requests finished
            SaveThread->>StepFile: shutil.copy(main, step)
            Note over SaveThread,StepFile: Finalized checkpoint
        end
        
        SaveThread->>Lock: Release lock
    end
```

**Diagram: Auto-Save Sequence**

The atomic `os.replace()` operation ensures that even if the process crashes mid-save, the checkpoint file remains consistent (either fully updated or fully unchanged) [fault_recover/fault_manager.py:140-141]().

**Sources**: [fault_recover/fault_manager.py:130-153]()

## Token Flow Pipeline

The complete token flow from generation to persistent storage involves multiple components coordinating through a Ray queue:

```mermaid
graph LR
    subgraph "vLLM Generation [fault_recover/agent_loop]"
        FRAsyncLLM["FaultRecoverAsyncLLMServerManager.generate()"]
        VLLMReplica["FaultRecovervLLMReplica.generate()"]
    end
    
    subgraph "Queue Infrastructure"
        TokensQueue["tokens_queue<br/>(Ray Queue)<br/>QUEUE_NAME=fault_manager_queue"]
    end
    
    subgraph "Monitoring Task [fault_recover/fault_manager.py]"
        CatchTask["catch_rollout_tokens<br/>(Ray remote task)"]
        ReqMap["request_global_id_map<br/>(Dict)"]
    end
    
    subgraph "Persistent Storage [fault_recover/fault_manager.py]"
        TokensDict["TokensDict<br/>(Ray Actor)"]
        DiskFiles["Checkpoint Files<br/>*.pt"]
    end
    
    FRAsyncLLM -->|"1. put (req_id, global_id)"| TokensQueue
    VLLMReplica -->|"2. generate tokens"| VLLMReplica
    VLLMReplica -->|"3. put {req_id: token_info}"| TokensQueue
    
    TokensQueue -->|"4. get()"| CatchTask
    CatchTask -->|"5. map req_id → global_id"| ReqMap
    CatchTask -->|"6. update_datas()"| TokensDict
    
    TokensDict -->|"7. auto-save"| DiskFiles
```

**Diagram: End-to-End Token Flow**

The flow operates in two phases:

1.  **Request initiation** ([fault_recover/agent_loop/fault_recover_agent_loop.py:62-69]()): Before generation starts, the `FaultRecoverAsyncLLMServerManager.generate()` method puts a tuple `(new_request_id, global_id)` into the queue, establishing the mapping between vLLM's internal request ID and the global batch index.
2.  **Token reporting** ([fault_recover/agent_loop/fault_recover_agent_loop.py:79-88]()): After generation completes, the same method puts a dictionary containing the request's complete token information (log probabilities, routed experts, preemption count).

The `catch_rollout_tokens` task ([fault_recover/fault_manager.py:332-346]()) continuously consumes from the queue, maintaining the request ID mapping and calling `update_datas()` to persist tokens to the `TokensDict` actor.

**Sources**: [fault_recover/agent_loop/fault_recover_agent_loop.py:38-90](), [fault_recover/fault_manager.py:332-346]()

## Token Data Structure

Each request in the token checkpoint maintains a nested dictionary structure defined in `TokensDict.update_datas` [fault_recover/fault_manager.py:60-70]():

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `new_token_ids` | `List[int]` | Accumulated generated token IDs, extended incrementally. |
| `finished` | `bool` | Whether generation completed for this request. |
| `log_probs` | `List[float]` or `None` | Log probabilities for each generated token. |
| `routed_experts` | `List` or `None` | Expert routing decisions for MoE models. |
| `num_preempted` | `int` | Number of times this request was preempted by vLLM. |

The `global_id` serves as a stable identifier that persists across failure recovery, enabling the system to map loaded checkpoint data back to the correct batch positions [fault_recover/fault_manager.py:508-540]().

**Sources**: [fault_recover/fault_manager.py:44-70](), [fault_recover/fault_manager.py:508-540]()

## Checkpoint File Format

The system maintains three types of checkpoint files with different purposes:

### Active Checkpoint

**File**: `tokens.pt` (path configurable via `fault_manager.tokens_save_file`). This file is continuously updated every `save_interval` seconds and contains the latest in-progress generation state [fault_recover/fault_manager.py:134-141]().

### Finalized Step Checkpoint

**File**: `global_step_N.pt` (where N is the iteration number). It is only created when all requests in the batch have `finished=True` and the count matches `batch_size` [fault_recover/fault_manager.py:143-150]().

### Atomic Write Process

The save mechanism uses a temporary directory to ensure atomicity:

```mermaid
graph TB
    Start["Auto-save triggered"] --> Write["Write to tmp/tokens.pt"]
    Write --> Replace["os.replace(tmp, main)"]
    Replace --> CheckComplete["All requests finished?"]
    
    CheckComplete -->|Yes| CopyStep["shutil.copy(main, global_step_N.pt)"]
    CheckComplete -->|No| Wait["Wait save_interval"]
    CopyStep --> Wait
    Wait --> Write
    
    style Replace fill:#f9f9f9
    style CopyStep fill:#f9f9f9
```

**Diagram: Checkpoint Write Process**

The use of `os.replace()` ([fault_recover/fault_manager.py:140]()) ensures that a reader always sees either the old checkpoint or the new one—never a partially written file.

**Sources**: [fault_recover/fault_manager.py:130-153]()

## Recovery Process

When a failure occurs during rollout, the recovery process loads the checkpoint and reconstructs the generation state:

```mermaid
sequenceDiagram
    participant FM as "FaultMgr [fault_recover/fault_manager.py]"
    participant TD as "TokensDict [fault_recover/fault_manager.py]"
    participant Disk as "Checkpoint Files"
    participant GenBatch as "gen_batch_output"
    participant vLLM as "vLLM Replicas"
    
    Note over FM,vLLM: Failure detected during rollout
    
    FM->>TD: clear(latest_model_ckpt_step)
    TD->>Disk: Remove expired checkpoints
    
    FM->>TD: update_iter(global_steps)
    
    FM->>TD: try_load()
    TD->>Disk: Check global_step_N.pt exists
    alt Finalized checkpoint exists
        Disk-->>TD: Load tokens dict
        TD-->>FM: True (is_rollout_finished_step=True)
    else Only active checkpoint exists
        Disk-->>TD: Load partial tokens dict
        TD-->>FM: True (is_rollout_finished_step=False)
    else No checkpoint
        TD-->>FM: False
    end
    
    FM->>TD: get()
    TD-->>FM: tokens_dict
    
    FM->>GenBatch: _update_gen_batch(tokens_dict)
    Note over FM,GenBatch: Populate:<br/>- new_token_ids<br/>- finished flags<br/>- log_probs<br/>- routed_experts
    
    FM->>vLLM: generate_sequences(gen_batch)
    Note over vLLM: Skip finished requests,<br/>regenerate incomplete ones
```

**Diagram: Checkpoint Recovery Sequence**

### Loading Logic

The `try_load()` method ([fault_recover/fault_manager.py:110-126]()) implements a hierarchical loading strategy:

1.  **Check for finalized checkpoint**: If `global_step_N.pt` exists for the current iteration, load it and set `is_rollout_finished_step=True`.
2.  **Check for active checkpoint**: If only `tokens.pt` exists and its iteration matches the current one, load the partial state.
3.  **No checkpoint found**: Return `False`.

### Batch Update

The `_update_gen_batch()` method ([fault_recover/fault_manager.py:508-540]()) populates the `gen_batch_output` object with loaded tokens. The generation infrastructure then skips requests with `finished=True` and only regenerates incomplete ones.

**Sources**: [fault_recover/fault_manager.py:110-126](), [fault_recover/fault_manager.py:508-540](), [fault_recover/fault_manager.py:349-388]()

## Checkpoint Lifecycle Management

The system automatically manages checkpoint lifecycle to prevent disk space exhaustion:

### Initialization

At the start of each training iteration, `init_index_prompt_tokens()` ([fault_recover/fault_manager.py:453-461]()) performs cleanup by calling `TokensDict.clear()`.

### Expiration Policy

The `clear()` method ([fault_recover/fault_manager.py:89-108]()) removes token checkpoints that are no longer needed. When `clear()` is called with `latest_model_ckpt_step`, all checkpoints for iterations ≤ that step are deleted. This ensures that token checkpoints only exist for iterations where the model checkpoint hasn't been saved yet.

**Sources**: [fault_recover/fault_manager.py:89-108](), [fault_recover/fault_manager.py:453-461]()

## Configuration Options

Token checkpointing behavior is controlled through the `fault_manager` configuration section [fault_recover/README.md:48-67]():

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enable` | `bool` | `False` | Master switch for fault recovery system. |
| `tokens_save_file` | `str` | `./tokens_ckpt/tokens.pt` | Path to active checkpoint file. |
| `tokens_save_interval` | `int` | `5` (seconds) | Frequency of disk writes. |
| `max_rebuild_times` | `int` | `1` | Maximum rollout recovery attempts. |

**Sources**: [fault_recover/README.md:48-67](), [fault_recover/fault_manager.py:248-252]()

## Integration with Training Loop

The token checkpointing system integrates into the training loop through the `FaultMgr.bind_trainer()` initialization [fault_recover/fault_manager.py:241-263]():

```mermaid
graph TB
    subgraph "Trainer Initialization"
        CreateTrainer["FaultRecoverRayPPOTrainer<br/>created"]
    end
    
    subgraph "FaultMgr.bind_trainer() [fault_recover/fault_manager.py]"
        CreateDict["Create TokensDict<br/>Ray Actor"]
        StartCatch["Start catch_rollout_tokens<br/>Ray task"]
        WrapGenerate["Wrap generate_sequences<br/>with decorators"]
        InitNodeWorkers["Initialize NodeWorkers<br/>(if timeout_chip_check)"]
    end
    
    subgraph "Training Loop"
        LoopStart["Start iteration i"]
        InitTokens["init_index_prompt_tokens()"]
        Generate["generate_sequences()"]
        UpdatePolicy["Update actor/critic"]
        SaveModel["Save model checkpoint"]
    end
    
    CreateTrainer --> CreateDict
    CreateDict --> StartCatch
    StartCatch --> WrapGenerate
    WrapGenerate --> InitNodeWorkers
    
    InitNodeWorkers --> LoopStart
    LoopStart --> InitTokens
    InitTokens --> Generate
    Generate --> UpdatePolicy
    UpdatePolicy --> SaveModel
    SaveModel --> LoopStart
    
    Generate -.reports to.-> StartCatch
    StartCatch -.updates.-> CreateDict
```

**Diagram: Token Checkpointing Integration Points**

### Key Integration Points

1.  **Trainer binding** ([fault_recover/fault_manager.py:241-263]()): Sets up `TokensDict`, starts monitoring task, wraps generation methods with fault recovery decorators.
2.  **Iteration initialization** ([fault_recover/fault_manager.py:453-461]()): Clears old checkpoints, loads existing checkpoint if present, assigns global IDs to batch.
3.  **Generation wrapping** ([fault_recover/fault_manager.py:349-388]()): The `catch_rollout_fault` decorator intercepts exceptions, triggers recovery, and resumes with loaded token state.
4.  **Auto-save lifecycle**: The background thread in `TokensDict` runs continuously throughout training, automatically persisting state every `save_interval` seconds.

**Sources**: [fault_recover/fault_manager.py:241-263](), [fault_recover/fault_manager.py:453-461](), [fault_recover/fault_manager.py:543-553]()

---

# Page: Failure Detection and Recovery

# Failure Detection and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/workers/base_async_worker.py](async_flow/workers/base_async_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



This document describes the fault detection mechanisms and recovery strategies implemented in the fault recovery system. It covers how failures are detected during rollout and training, the hierarchical recovery actions taken based on failure type, and the hardware monitoring system that prevents false-positive timeouts.

For information about the overall fault recovery architecture and components, see [Architecture and Components](#3.1). For details on token checkpointing that enables recovery without regeneration, see [Token Checkpointing](#3.2). For configuration parameters, see [Configuration Options](#3.4).

## Overview of Detection and Recovery Strategy

The fault recovery system implements a three-tier detection and recovery strategy:

| Detection Mechanism | Failure Scope | Recovery Action | Code Location |
|---------------------|---------------|-----------------|---------------|
| Exception catching | Rollout phase errors | `rebuild_wg` + `rebuild_manager` | [fault_recover/fault_manager.py:349-388]() |
| Timeout monitoring | Hung rollout tasks | Kill workers, rebuild if chips free | [fault_recover/fault_manager.py:391-450]() |
| Resource validation | Initialization failures | Full cluster reschedule | [fault_recover/fault_manager.py:265-293]() |

The system wraps the `AgentLoopManager.generate_sequences` method with both decorators during trainer binding:

```python
# fault_recover/fault_manager.py:257-259
AgentLoopManager.generate_sequences = cls.catch_rollout_fault(
    cls.timeout(AgentLoopManager.generate_sequences), 
    roles=[Role.ActorRollout, Role.RefPolicy]
)
```

**Sources:** [fault_recover/fault_manager.py:220-450]()

## Exception-Based Fault Detection

### catch_rollout_fault Decorator

The primary detection mechanism is the `catch_rollout_fault` decorator that wraps the `generate_sequences` method. This decorator catches any exception during rollout and initiates the recovery sequence.

```mermaid
flowchart TB
    Start["generate_sequences called"]
    LoadTokens["Load tokens from TokensDict"]
    UpdateBatch["Update gen_batch with saved tokens"]
    CallFunc["Call wrapped generate_sequences"]
    ReturnSuccess["Return output"]
    
    CatchError["Exception caught"]
    CheckRebuild{"rebuild_times < max_rebuild_times?"}
    PreRebuild["_pre_rebuild validation"]
    PreRebuildOk{"Pre-rebuild checks pass?"}
    RebuildWG["rebuild_wg(roles)"]
    RebuildMgr["rebuild_manager()"]
    ReloadTokens["Reload tokens from TokensDict"]
    Retry["Retry generate_sequences"]
    RaiseError["Raise rebuild_error"]
    
    Start --> LoadTokens
    LoadTokens --> UpdateBatch
    UpdateBatch --> CallFunc
    CallFunc -->|Success| ReturnSuccess
    CallFunc -->|Exception| CatchError
    
    CatchError --> CheckRebuild
    CheckRebuild -->|Yes| PreRebuild
    CheckRebuild -->|No| RaiseError
    
    PreRebuild --> PreRebuildOk
    PreRebuildOk -->|Pass| RebuildWG
    PreRebuildOk -->|Fail| RaiseError
    
    RebuildWG --> RebuildMgr
    RebuildMgr --> ReloadTokens
    ReloadTokens --> Retry
    Retry -->|Success| ReturnSuccess
    Retry -->|Exception| CatchError
```

**Diagram: Exception-Based Detection and Recovery Flow**

The decorator performs these steps:

1. **Pre-execution**: Updates the batch with any previously saved tokens from `TokensDict` ([fault_recover/fault_manager.py:356]())
2. **Execution**: Calls the wrapped `generate_sequences` method
3. **Exception handling**: On exception, enters recovery loop with configurable retry limit
4. **Pre-rebuild validation**: Checks checkpoint availability and resource readiness ([fault_recover/fault_manager.py:365-368]())
5. **Rebuild sequence**: Executes `rebuild_wg` then `rebuild_manager` ([fault_recover/fault_manager.py:371-372]())
6. **Retry**: Attempts rollout again with new workers ([fault_recover/fault_manager.py:377]())

The rebuild loop continues until either success or `max_rebuild_times` is exhausted ([fault_recover/fault_manager.py:363]()):

```python
# fault_recover/fault_manager.py:361-386
max_rebuild_times = cls.trainer.config.fault_manager.max_rebuild_times
rebuild_times = 0
while (max_rebuild_times < 0) or (rebuild_times < max_rebuild_times):
    try:
        pre_rebuild_result = cls._pre_rebuild()
        if pre_rebuild_result is not True:
            rebuild_error = pre_rebuild_result
            break
        
        actor_rollout_resource_pool = cls.rebuild_wg(roles=roles)
        cls.rebuild_manager(actor_rollout_resource_pool)
        gen_batch_output = cls._update_gen_batch(
            gen_batch_output, ray.get(cls.tokens_dict.get.remote())
        )
        gen_batch_output = func(cls.trainer.async_rollout_manager, gen_batch_output)
        return gen_batch_output
    except Exception as e:
        rebuild_error = e
        rebuild_times += 1
```

**Sources:** [fault_recover/fault_manager.py:349-388](), [fault_recover/agent_loop/fault_recover_agent_loop.py:106-138]()

## Timeout-Based Fault Detection

### Timeout Decorator with Hardware Monitoring

The `timeout` decorator detects hung rollout tasks that don't raise exceptions. It uses Unix signal alarms (`SIGALRM`) to interrupt long-running operations:

```mermaid
flowchart TB
    Start["generate_sequences called"]
    CheckConfig{"fault_manager.enable &&<br/>timeout_task_check_interval >= 0?"}
    NoTimeout["Call function without timeout"]
    
    CheckChipMonitor{"timeout_chip_free > 0 &&<br/>device != cpu?"}
    StartMonitor["Start chip monitoring thread"]
    SetAlarm["signal.alarm(timeout_task_check_interval)"]
    CallFunc["Execute generate_sequences"]
    
    AlarmFired["SIGALRM received"]
    CheckChipFree{"Chips free for<br/>timeout_chip_free seconds?"}
    KillWorkers["Kill agent_loop_workers<br/>Clear vLLM engines<br/>Kill vLLM replicas"]
    ResetAlarm["Reset alarm"]
    RaiseTimeout["Raise TimeoutError"]
    
    ClearAlarm["Cancel alarm"]
    StopMonitor["Stop monitoring thread"]
    ReturnSuccess["Return output"]
    
    Start --> CheckConfig
    CheckConfig -->|No| NoTimeout
    CheckConfig -->|Yes| CheckChipMonitor
    
    CheckChipMonitor -->|Yes| StartMonitor
    CheckChipMonitor -->|No| SetAlarm
    StartMonitor --> SetAlarm
    
    SetAlarm --> CallFunc
    CallFunc -->|Alarm fires| AlarmFired
    CallFunc -->|Completes| ClearAlarm
    
    AlarmFired --> CheckChipFree
    CheckChipFree -->|Yes| KillWorkers
    CheckChipFree -->|No| ResetAlarm
    KillWorkers --> RaiseTimeout
    ResetAlarm --> CallFunc
    
    ClearAlarm --> StopMonitor
    StopMonitor --> ReturnSuccess
    
    NoTimeout --> ReturnSuccess
```

**Diagram: Timeout Detection with Chip Monitoring**

The timeout mechanism operates in two modes:

### Mode 1: Chip-Free Timeout (when `timeout_chip_free > 0`)

This mode prevents false positives by verifying that compute devices are actually idle before killing workers:

1. **Monitoring thread**: Spawns a background thread that polls `NodeWorker.is_chip_free()` every second ([fault_recover/fault_manager.py:406-419]())
2. **Free duration tracking**: Sets a flag (`free_flag`) only after chips are continuously free for `timeout_chip_free` seconds ([fault_recover/fault_manager.py:410-418]())
3. **Alarm handler**: When `SIGALRM` fires, checks if `free_flag` is set:
   - If set: kills workers and clears vLLM engines ([fault_recover/fault_manager.py:427-432]())
   - If not set: resets alarm to check again ([fault_recover/fault_manager.py:434]())

### Mode 2: Hard Timeout (when `timeout_chip_free <= 0`)

This mode immediately raises `TimeoutError` when the alarm fires, treating `timeout_task_check_interval` as an absolute time limit ([fault_recover/fault_manager.py:436]()).

The timeout decorator is configured via two parameters:
- `timeout_task_check_interval`: How often to check (seconds). Set to -1 to disable ([fault_recover/fault_manager.py:394]())
- `timeout_chip_free`: How long chips must be free before declaring timeout (seconds) ([fault_recover/fault_manager.py:395]())

**Sources:** [fault_recover/fault_manager.py:391-450]()

## Hardware Monitoring System

### NodeWorker Actors

The `NodeWorker` Ray actors monitor compute device utilization to distinguish genuine hangs from slow but progressing computations:

```mermaid
classDiagram
    class NodeWorker {
        +list actor_pids
        +str device_name
        +function get_usage_fn
        +list get_chip_info_cmd
        
        +is_chip_free() bool
        -_get_npu_usage(device_info) int
        -_get_gpu_usage(device_info) int
        -_exec_shell(cmd) str
        -_get_middle_str(left, text, right) str
    }
    
    class FaultMgr {
        +list~NodeWorker~ node_workers
        +dict node_pids
        +bool timeout_chip_check
        +str device_type
        
        +_init_node_workers()
    }
    
    FaultMgr --> NodeWorker : creates per node
    NodeWorker --> "nvidia-smi / npu-smi" : queries
```

**Diagram: NodeWorker Monitoring Architecture**

#### Initialization

`NodeWorker` actors are created per node with affinity scheduling to ensure they run on the same physical node as the actors they monitor ([fault_recover/fault_manager.py:598-601]()):

```python
# fault_recover/fault_manager.py:595-601
for node_id, actor_pid in cls.trainer.actor_rollout_wg.get_node_pids():
    cls.node_pids[node_id].append(actor_pid)
for node_id, actor_pids in cls.node_pids.items():
    node_worker = NodeWorker.options(
        scheduling_strategy=NodeAffinitySchedulingStrategy(node_id=node_id, soft=False)
    ).remote(actor_pids, device_name=cls.device_type)
    cls.node_workers.append(node_worker)
```

#### Chip Utilization Detection

The `is_chip_free()` method queries device utilization using hardware-specific tools:

**For NPUs (Ascend):**
- Executes `npu-smi info` to find device IDs for actor PIDs ([fault_recover/fault_manager.py:164-168]())
- Queries `npu-smi info -i <npu_id> -c <chip_id> -t usages` to get Aicore utilization ([fault_recover/fault_manager.py:180]())
- Parses utilization percentage from output ([fault_recover/fault_manager.py:183-184]())

**For GPUs (NVIDIA):**
- Executes `nvidia-smi` to find GPU IDs for actor PIDs ([fault_recover/fault_manager.py:164-168]())
- Queries `nvidia-smi dmon -c 1 -i <gpu_id> -s u` to get GPU utilization ([fault_recover/fault_manager.py:192-194]())
- Parses utilization percentage from output ([fault_recover/fault_manager.py:197]())

The method returns `True` only if all chips have 0% utilization ([fault_recover/fault_manager.py:175]()):

```python
# fault_recover/fault_manager.py:162-175
def is_chip_free(self):
    devices_info = set()
    chip_info = self._exec_shell(self.get_chip_info_cmd)
    for pid in self.actor_pids:
        device_info = self._get_middle_str("\n", chip_info, str(pid))
        if device_info:
            devices_info.add(tuple(device_info.split()))
    
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=len(devices_info)) as executor:
        usages = list(executor.map(self.get_usage_fn, devices_info))
    print(f"[fault_manager][{datetime.datetime.now()}] chips core utilization: {usages}")
    return all([usage == 0 for usage in usages])
```

**Sources:** [fault_recover/fault_manager.py:156-218]()

## Recovery Actions Hierarchy

### Worker Group Rebuild (rebuild_wg)

The `rebuild_wg` method recreates the actor worker groups while preserving the overall Ray cluster and trainer state:

```mermaid
flowchart TB
    Start["rebuild_wg(roles)"]
    CheckTrainer{"trainer bound?"}
    RaiseError["Raise ValueError"]
    
    CreateRoleCls["Create RayClassWithInitArgs<br/>for each role"]
    UpdatePoolCls["Update resource_pool_to_cls"]
    CreateWorkerCls["create_colocated_worker_cls(class_dict)"]
    SpawnWG["RayWorkerGroup.spawn()"]
    
    SetWG["setattr trainer with spawned worker group"]
    InitModel["worker_group.init_model()"]
    InitNodeWorkers{"timeout_chip_check?"}
    StartNodeWorkers["_init_node_workers()"]
    Return["Return actor_rollout_resource_pool"]
    
    Start --> CheckTrainer
    CheckTrainer -->|No| RaiseError
    CheckTrainer -->|Yes| CreateRoleCls
    
    CreateRoleCls --> UpdatePoolCls
    UpdatePoolCls --> CreateWorkerCls
    CreateWorkerCls --> SpawnWG
    SpawnWG --> SetWG
    SetWG --> InitModel
    InitModel --> InitNodeWorkers
    InitNodeWorkers -->|Yes| StartNodeWorkers
    InitNodeWorkers -->|No| Return
    StartNodeWorkers --> Return
```

**Diagram: Worker Group Rebuild Process**

The rebuild process ([fault_recover/fault_manager.py:296-329]()):

1. **Validate trainer binding**: Ensures `FaultMgr.trainer` is set ([fault_recover/fault_manager.py:297-298]())
2. **Create role workers**: For each role in `roles` list (typically `[Role.ActorRollout, Role.RefPolicy]`):
   - Creates `RayClassWithInitArgs` wrapper with role configuration ([fault_recover/fault_manager.py:308-312]())
   - Updates `resource_pool_to_cls` mapping ([fault_recover/fault_manager.py:313]())
3. **Spawn worker groups**: For each resource pool:
   - Creates colocated worker class from role classes ([fault_recover/fault_manager.py:317]())
   - Spawns new `RayWorkerGroup` ([fault_recover/fault_manager.py:318-320]())
   - Spawns individual role worker groups ([fault_recover/fault_manager.py:321]())
4. **Initialize workers**:
   - Sets worker group attributes on trainer ([fault_recover/fault_manager.py:325]())
   - Calls `init_model()` to load model weights ([fault_recover/fault_manager.py:326]())
5. **Reinitialize monitoring**: If chip monitoring is enabled, recreates `NodeWorker` actors ([fault_recover/fault_manager.py:327-328]())

**Sources:** [fault_recover/fault_manager.py:296-329]()

### Manager Rebuild (rebuild_manager)

The `rebuild_manager` method recreates the agent loop infrastructure after worker groups are rebuilt:

```python
# fault_recover/fault_manager.py:556-589
@classmethod
def rebuild_manager(cls, actor_rollout_resource_pool):
    from recipe.fault_recover.agent_loop.fault_recover_agent_loop import (
        FaultRecoverAgentLoopManager as AgentLoopManager,
    )
    from verl.checkpoint_engine import CheckpointEngineManager
    
    # Kill old workers
    [ray.kill(w) for w in cls.trainer.async_rollout_manager.agent_loop_workers]
    [ray.get(rr.server_handle.clear_engine.remote()) for rr in cls.trainer.async_rollout_manager.rollout_replicas]
    [ray.kill(rr.server_handle) for rr in cls.trainer.async_rollout_manager.rollout_replicas]
    
    # Create new manager
    cls.trainer.async_rollout_manager = AgentLoopManager(
        config=cls.trainer.config,
        worker_group=cls.trainer.actor_rollout_wg,
        rollout_resource_pool=actor_rollout_resource_pool,
        reward_loop_worker_handles=None,
    )
    
    # Recreate checkpoint manager
    cls.trainer.checkpoint_manager = CheckpointEngineManager(
        backend=cls.trainer.config.actor_rollout_ref.rollout.checkpoint_engine.backend,
        trainer=cls.trainer.actor_rollout_wg,
        replicas=cls.trainer.async_rollout_manager.rollout_replicas,
    )
    
    # Load checkpoint
    cls.trainer.checkpoint_manager.sleep_replicas()
    if cls.trainer._load_checkpoint() != 0:
        cls.trainer.global_steps += 1
    cls.trainer.checkpoint_manager.update_weights()
```

This method:
1. **Terminates old infrastructure**: Kills agent loop workers and vLLM replicas, clearing their engines ([fault_recover/fault_manager.py:566-568]())
2. **Creates new manager**: Instantiates `FaultRecoverAgentLoopManager` with new worker group ([fault_recover/fault_manager.py:570-575]())
3. **Recreates checkpoint manager**: Sets up new `CheckpointEngineManager` for the new replicas ([fault_recover/fault_manager.py:577-581]())
4. **Loads checkpoint**: Sleeps replicas, loads latest checkpoint, and syncs weights ([fault_recover/fault_manager.py:584-588]())

**Sources:** [fault_recover/fault_manager.py:556-589]()

### Full Cluster Reschedule

The `reschedule` decorator handles failures during trainer initialization by restarting the entire Ray cluster:

```mermaid
flowchart TB
    Start["Training function called"]
    Try["Try: func(config, task_runner_class)"]
    Success["Training completes"]
    
    CatchError["Exception caught"]
    CheckEnabled{"fault_manager.enable?"}
    RaiseImmediate["Raise exception"]
    
    CheckMax{"reschedule_times <<br/>max_reschedule_times?"}
    Shutdown["ray.shutdown()"]
    RetryInit["func(config, task_runner_class,<br/>is_rescheduling=True)"]
    RetrySuccess["Training continues"]
    RetryCatch["Exception in retry"]
    IncrementCount["reschedule_times++"]
    
    ExhaustedRetries["All retries exhausted"]
    RaiseError["Raise final error"]
    
    Start --> Try
    Try -->|Success| Success
    Try -->|Exception| CatchError
    
    CatchError --> CheckEnabled
    CheckEnabled -->|No| RaiseImmediate
    CheckEnabled -->|Yes| CheckMax
    
    CheckMax -->|Yes| Shutdown
    CheckMax -->|No| ExhaustedRetries
    
    Shutdown --> RetryInit
    RetryInit -->|Success| RetrySuccess
    RetryInit -->|Exception| RetryCatch
    
    RetryCatch --> IncrementCount
    IncrementCount --> CheckMax
    
    ExhaustedRetries --> RaiseError
```

**Diagram: Cluster Reschedule Recovery Flow**

The decorator wraps the main training function ([fault_recover/fault_manager.py:265-293]()):

```python
# fault_recover/fault_manager.py:268-291
try:
    func(config, task_runner_class)
except Exception as reschedule_error:
    if config.fault_manager.enable:
        max_reschedule_times = config.fault_manager.max_reschedule_times
        reschedule_times = 0
        while (max_reschedule_times > 0) and (reschedule_times < max_reschedule_times):
            try:
                ray.shutdown()
                func(config, task_runner_class, is_rescheduling=True)
            except Exception as e:
                reschedule_error = e
                reschedule_times += 1
            else:
                break
        else:
            raise reschedule_error
    else:
        raise reschedule_error
```

This is used for initialization failures that cannot be recovered by worker group rebuilds alone, such as:
- Ray cluster configuration errors
- Resource allocation failures
- Initial checkpoint loading errors

**Sources:** [fault_recover/fault_manager.py:265-293]()

## Pre-Rebuild Validation

The `_pre_rebuild` method performs critical validation before attempting worker group rebuild:

```mermaid
flowchart TB
    Start["_pre_rebuild()"]
    CheckCkpt{"global_steps ==<br/>latest_ckpt_step + 1?"}
    CkptMissing["Return Exception:<br/>checkpoint lost"]
    
    RemovePG["Remove placement groups<br/>from resource pools"]
    WaitQueue{"tokens_queue.empty()?"}
    Sleep1["Sleep 1 second"]
    
    StartTimer["rebuild_time = time.time()"]
    CheckResource{"Resource available?"}
    ReturnTrue["Return True"]
    
    CheckTimeout{"time.time() - rebuild_time <<br/>timeout_rebuild?"}
    Sleep5["Sleep 5 seconds"]
    TimeoutError["Return Exception:<br/>resource timeout"]
    
    Start --> CheckCkpt
    CheckCkpt -->|No| CkptMissing
    CheckCkpt -->|Yes| RemovePG
    
    RemovePG --> WaitQueue
    WaitQueue -->|No| Sleep1
    WaitQueue -->|Yes| StartTimer
    Sleep1 --> WaitQueue
    
    StartTimer --> CheckResource
    CheckResource -->|Yes| ReturnTrue
    CheckResource -->|No| CheckTimeout
    
    CheckTimeout -->|Yes| Sleep5
    CheckTimeout -->|No| TimeoutError
    Sleep5 --> CheckResource
```

**Diagram: Pre-Rebuild Validation Flow**

The validation steps ([fault_recover/fault_manager.py:604-631]()):

1. **Checkpoint availability**: Verifies that a checkpoint exists for the failed step ([fault_recover/fault_manager.py:605-608]()):
   ```python
   if cls.trainer.global_steps != cls._get_latest_global_steps() + 1:
       return Exception(f"ckpt of fault step {cls.trainer.global_steps - 1} lost")
   ```

2. **Cleanup placement groups**: Removes Ray placement groups from resource pools to allow reallocation ([fault_recover/fault_manager.py:610-613]())

3. **Queue drain**: Waits for `tokens_queue` to be empty to ensure all token updates are processed ([fault_recover/fault_manager.py:615-617]())

4. **Resource availability**: Polls Ray cluster for available resources with timeout ([fault_recover/fault_manager.py:619-631]()):
   ```python
   rebuild_time = time.time()
   timeout_rebuild = cls.trainer.config.fault_manager.timeout_rebuild
   while time.time() - rebuild_time < timeout_rebuild:
       try:
           check_resource_available(cls.trainer.resource_pool_manager.resource_pool_spec)
           return True
       except ValueError as e:
           time.sleep(5)
   return Exception(f"timeout waiting for resource to be ready for {timeout_rebuild}s")
   ```

The resource check validates that the Ray cluster has sufficient GPUs/NPUs to satisfy the resource pool specification ([fault_recover/fault_manager.py:649-666]()).

**Sources:** [fault_recover/fault_manager.py:604-666]()

## Integration Points

### Decorator Application

The fault recovery decorators are applied during trainer binding in `FaultMgr.bind_trainer`:

```python
# fault_recover/fault_manager.py:241-262
@classmethod
def bind_trainer(cls, trainer):
    cls.trainer = trainer
    cls.tokens_dict = TokensDict.options(...).remote(...)
    cls.catch_rollout_tokens()
    cls.device_type = cls.trainer.actor_rollout_wg.get_device_name()[0]
    cls.timeout_chip_check = (cls.trainer.config.fault_manager.timeout_chip_free > 0) and cls.device_type != "cpu"
    
    # Wrap generate_sequences with both decorators
    AgentLoopManager.generate_sequences = cls.catch_rollout_fault(
        cls.timeout(AgentLoopManager.generate_sequences), 
        roles=[Role.ActorRollout, Role.RefPolicy]
    )
    
    if cls.timeout_chip_check:
        cls._init_node_workers()
```

This wrapping order is important: `timeout` is the inner decorator (fires first), and `catch_rollout_fault` is the outer decorator (catches timeout exceptions).

### Configuration Example

Example configuration from a shell script ([fault_recover/run_qwen2_5_0.5b_megatron.sh:59]()):

```bash
python3 -m recipe.fault_recover.main_ppo \
    --config-name='fault_recover_ppo_megatron_trainer.yaml' \
    actor_rollout_ref.rollout.agent.default_agent_loop=fault_recover_single_turn_agent \
    # ... other configs ...
```

The `fault_recover_single_turn_agent` configuration enables the fault recovery wrappers, which are defined in `FaultRecoverAgentLoopManager` ([fault_recover/agent_loop/fault_recover_agent_loop.py:106-138]()).

**Sources:** [fault_recover/fault_manager.py:241-262](), [fault_recover/run_qwen2_5_0.5b_megatron.sh:59](), [fault_recover/agent_loop/fault_recover_agent_loop.py:106-138]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



This page documents all configuration parameters for the Fault Recovery System. These parameters control fault detection thresholds, recovery behavior, and token checkpoint management.

For the overall architecture and components, see [Architecture and Components](#3.1). For details on how these settings affect recovery behavior, see [Failure Detection and Recovery](#3.3). For practical usage examples, see [Usage and Examples](#3.5).

---

## Configuration Structure

The fault recovery system is configured through the `fault_manager` section of the Hydra configuration hierarchy. This section is typically defined in the top-level trainer configuration file and can be overridden via command-line arguments.

**Configuration Hierarchy Diagram**

```mermaid
graph TB
    TrainerConfig["trainer config YAML<br/>(e.g., fault_recover_ppo_megatron_trainer.yaml)"]
    FaultMgr["fault_manager:<br/>Top-level fault recovery config"]
    EnableFlag["enable: Boolean<br/>Master switch"]
    RetryConfig["Retry Configuration"]
    TimeoutConfig["Timeout Configuration"]
    CheckpointConfig["Checkpoint Configuration"]
    
    TrainerConfig --> FaultMgr
    FaultMgr --> EnableFlag
    FaultMgr --> RetryConfig
    FaultMgr --> TimeoutConfig
    FaultMgr --> CheckpointConfig
    
    RetryConfig --> MaxReschedule["max_reschedule_times"]
    RetryConfig --> MaxRebuild["max_rebuild_times"]
    
    TimeoutConfig --> TimeoutReschedule["timeout_reschedule"]
    TimeoutConfig --> TimeoutRebuild["timeout_rebuild"]
    TimeoutConfig --> TaskCheckInterval["timeout_task_check_interval"]
    TimeoutConfig --> ChipFree["timeout_chip_free"]
    
    CheckpointConfig --> SaveFile["tokens_save_file"]
    CheckpointConfig --> SaveInterval["tokens_save_interval"]
```

**Sources:** `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:246-266` (Note: This file path is referenced from the architectural design described in the project structure).

---

## Parameter Reference

The following table provides a complete reference of all `fault_manager` configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable` | `bool` | `False` | Master switch to enable/disable fault recovery system |
| `max_reschedule_times` | `int` | `1` | Maximum retry attempts for initialization failures (triggers full Ray cluster restart) |
| `max_rebuild_times` | `int` | `1` | Maximum retry attempts for rollout failures (triggers worker group rebuild) |
| `timeout_reschedule` | `int` | `300` | Timeout in seconds for cluster to become ready after reschedule |
| `timeout_rebuild` | `int` | `300` | Timeout in seconds for cluster to become ready after rebuild |
| `timeout_task_check_interval` | `int` | `10` | Interval in seconds between chip usage checks during rollout. Set to `-1` to disable timeout monitoring |
| `timeout_chip_free` | `int` | `30` | Maximum seconds chips can remain idle before triggering rebuild. Set to `-1` to disable chip usage checks |
| `tokens_save_file` | `str` | `"./tokens_ckpt/tokens.pt"` | File path for persistent token checkpoint storage |
| `tokens_save_interval` | `int` | `10` | Number of epochs between automatic token checkpoint saves |

**Configuration Parameter Mapping to Components**

```mermaid
graph LR
    subgraph "Configuration Parameters"
        EnableParam["enable"]
        MaxRebuild["max_rebuild_times"]
        MaxReschedule["max_reschedule_times"]
        TimeoutRebuild["timeout_rebuild"]
        TimeoutReschedule["timeout_reschedule"]
        TaskCheckInterval["timeout_task_check_interval"]
        ChipFreeTimeout["timeout_chip_free"]
        TokensSaveFile["tokens_save_file"]
        TokensSaveInterval["tokens_save_interval"]
    end
    
    subgraph "System Components"
        FaultMgrClass["FaultMgr singleton"]
        RescheduleDecorator["reschedule decorator"]
        RebuildWG["rebuild_wg function"]
        TimeoutDecorator["timeout decorator"]
        TokensDict["TokensDict actor"]
        CatchTokens["catch_rollout_tokens task"]
    end
    
    EnableParam -.controls.-> FaultMgrClass
    MaxReschedule -.limits.-> RescheduleDecorator
    MaxRebuild -.limits.-> RebuildWG
    TimeoutRebuild -.timeout for.-> RebuildWG
    TimeoutReschedule -.timeout for.-> RescheduleDecorator
    TaskCheckInterval -.check frequency.-> TimeoutDecorator
    ChipFreeTimeout -.idle threshold.-> TimeoutDecorator
    TokensSaveFile -.storage path.-> TokensDict
    TokensSaveInterval -.save frequency.-> CatchTokens
```

**Sources:** `fault_recover/README.md:48-67`, `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:246-266`.

---

## Complete Configuration Examples

### YAML Configuration

The fault recovery configuration block in a trainer YAML file:

```yaml
fault_manager:
  enable: False
  max_reschedule_times: 1
  max_rebuild_times: 1
  timeout_reschedule: 300
  timeout_rebuild: 300
  timeout_task_check_interval: 10
  timeout_chip_free: 30
  tokens_save_file: ./tokens_ckpt/tokens.pt
  tokens_save_interval: 10
```

**Sources:** `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:246-266`.

### Command-Line Overrides

Enable fault recovery and customize parameters via command-line arguments:

```bash
python3 -m recipe.fault_recover.main_ppo \
    --config-path=config \
    --config-name='fault_recover_ppo_megatron_trainer.yaml' \
    fault_manager.enable=True \
    fault_manager.max_rebuild_times=3 \
    fault_manager.timeout_rebuild=600 \
    fault_manager.tokens_save_interval=5 \
    actor_rollout_ref.rollout.agent.default_agent_loop=fault_recover_single_turn_agent
```

**Sources:** `fault_recover/README.md:36-44`, `fault_recover/run_qwen2_5_0.5b_megatron.sh:27-59`.

---

## Parameter Details and Behavior

### Enable Flag

**Parameter**: `enable`  
**Type**: `bool`  
**Default**: `False`

Master switch that controls whether the fault recovery infrastructure is initialized. When enabled, the `FaultMgr` singleton wraps the trainer with recovery decorators and creates the `TokensDict` actor for persistent state.

**Sources:** `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:247`.

### Retry Configuration

#### max_reschedule_times

**Parameter**: `max_reschedule_times`  
**Type**: `int`  
**Default**: `1`

Maximum number of full Ray cluster restarts allowed for initialization failures. Each reschedule performs a `ray.shutdown()` followed by full reinitialization.

**Sources:** `fault_recover/README.md:51-52`, `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:249`.

#### max_rebuild_times

**Parameter**: `max_rebuild_times`  
**Type**: `int`  
**Default**: `1`

Maximum number of worker group rebuilds allowed for rollout failures. Each rebuild kills existing workers and recreates them, loading the token checkpoint to resume.

**Sources:** `fault_recover/README.md:53-54`, `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:251`.

### Timeout Configuration

#### timeout_rebuild

**Parameter**: `timeout_rebuild`  
**Type**: `int`  
**Default**: `300` (5 minutes)

Maximum time in seconds to wait for worker groups to become ready after a rebuild. For large models (>32B), this should be increased to 600-900 seconds.

**Sources:** `fault_recover/README.md:55-56`, `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:255`.

#### timeout_chip_free

**Parameter**: `timeout_chip_free`  
**Type**: `int`  
**Default**: `30` (seconds)

Maximum time in seconds that chips can remain idle before triggering a worker rebuild. The system treats prolonged idleness as a potential hang.

**Parameter Interaction Diagram**

```mermaid
graph TB
    TimeoutDecorator["timeout decorator"]
    CheckInterval["timeout_task_check_interval"]
    ChipFree["timeout_chip_free"]
    
    TimeoutDecorator -->|"every N seconds"| CheckPoint["Check chip usage"]
    CheckPoint -->|"chips idle?"| IdleCheck{Idle duration check}
    
    IdleCheck -->|"idle > timeout_chip_free"| TriggerRebuild["Trigger rebuild_wg"]
    IdleCheck -->|"idle <= timeout_chip_free"| Continue["Continue monitoring"]
    
    CheckInterval -.defines interval.-> TimeoutDecorator
    ChipFree -.defines threshold.-> IdleCheck
```

**Sources:** `fault_recover/README.md:58-62`, `fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:258-261`.

---

## Algorithm Specific Configurations

While `fault_manager` handles infrastructure, specific recipes like **DAPO** or **RepExp** include additional algorithm-specific settings that interact with the rollout and reward systems.

### DAPO Configuration
DAPO extends PPO and introduces specific reward managers and group filtering.
*   `reward.reward_manager.name`: Set to `dapo` to use the `RayDAPOTrainer` logic [[dapo/config/dapo_trainer.yaml:13-14]]().
*   `reward.reward_kwargs.overlong_buffer_cfg`: Configures penalties for responses exceeding specific lengths [[dapo/config/dapo_trainer.yaml:16-19]]().
*   `algorithm.filter_groups`: Allows filtering generations based on metrics like accuracy or score [[dapo/config/dapo_trainer.yaml:24-28]]().

### Rollout Configuration (Common)
Configured in `rollout.yaml`, these affect how the `AsyncLLM` mode interacts with fault recovery:
*   `rollout.mode`: Typically set to `async` for fault-tolerant rollout [[rep_exp/config/rollout/rollout.yaml:8]]().
*   `rollout.n`: Number of responses per prompt, critical for GRPO/DAPO [[rep_exp/config/rollout/rollout.yaml:102]]().
*   `rollout.gpu_memory_utilization`: Fraction of GPU memory used by vLLM [[rep_exp/config/rollout/rollout.yaml:32]]().

**Sources:**
*   `dapo/config/dapo_trainer.yaml:1-32`
*   `rep_exp/config/rollout/rollout.yaml:1-115`
*   `dapo/main_dapo.py:38-112` (DAPOTaskRunner implementation)

---

# Page: Usage and Examples

# Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/docs/checkpoint_engine.md](async_flow/docs/checkpoint_engine.md)
- [async_flow/docs/images/ckpt_engine_arch.png](async_flow/docs/images/ckpt_engine_arch.png)
- [async_flow/docs/images/ckpt_engine_transfer_flow.png](async_flow/docs/images/ckpt_engine_transfer_flow.png)
- [async_flow/run_async_grpo_qwen3_30b_gsm8k_local.sh](async_flow/run_async_grpo_qwen3_30b_gsm8k_local.sh)
- [async_flow/run_async_grpo_qwen7b_gsm8k_weight_cache_h2d_staleness0.sh](async_flow/run_async_grpo_qwen7b_gsm8k_weight_cache_h2d_staleness0.sh)
- [async_flow/run_ray_cluster.sh](async_flow/run_ray_cluster.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)

</details>



## Purpose and Scope

This page provides practical guidance for enabling and using the Fault Recovery System in training scripts. It covers configuration, shell script setup, log interpretation, and troubleshooting. For architectural details about the fault recovery components, see [Architecture and Components](#3.1). For configuration parameter reference, see [Configuration Options](#3.4).

---

## Enabling Fault Recovery

The Fault Recovery System is enabled through two primary mechanisms: configuration parameters and component initialization. The system is disabled by default and must be explicitly activated.

### Configuration Setup

Fault recovery requires setting `fault_manager.enable=True` in the Hydra configuration along with the specialized agent loop implementation:

```yaml
fault_manager:
  enable: True
  max_reschedule_times: 1
  max_rebuild_times: 1
  timeout_rebuild: 300
  timeout_task_check_interval: 10
  timeout_chip_free: 30
  tokens_save_file: ./tokens_ckpt/tokens.pt
  tokens_save_interval: 10

actor_rollout_ref:
  rollout:
    agent:
      default_agent_loop: fault_recover_single_turn_agent
```

The `default_agent_loop` parameter must be set to `fault_recover_single_turn_agent` to use the fault-tolerant implementation registered in `verl`.

### Python Integration

The main training entry point integrates fault recovery through the `FaultMgr.reschedule` decorator and explicit initialization:

```python
@FaultMgr.reschedule
def run_ppo(config, task_runner_class=None, is_rescheduling=False):
    # Ray initialization
    ray.init(**ray_init_kwargs)
    
    # Initialize tokens queue if fault recovery is enabled
    if config.fault_manager.enable:
        FaultMgr.init_tokens_queue()
    
    # Create trainer with fault recovery support
    trainer = FaultRecoverRayPPOTrainer(...)
    trainer.init_workers()
    trainer.fit()
```

The key integration points are:
1. **Decorator Application**: The `@FaultMgr.reschedule` decorator wraps the entire training function to handle cluster-level restarts.
2. **Queue Initialization**: `FaultMgr.init_tokens_queue()` creates the Ray Queue for token tracking.
3. **Trainer Instantiation**: Uses `FaultRecoverRayPPOTrainer` instead of the base trainer to manage worker lifecycle.
4. **Worker Initialization**: `trainer.init_workers()` triggers `FaultMgr.bind_trainer()`.

---

## Shell Script Configuration

Shell scripts configure environment variables and submit Ray jobs with fault recovery enabled. The recipes in `verl-recipe` provide extensive examples of performance-oriented configurations for both NVIDIA GPUs and Huawei NPUs.

### Environment Variables for NPU Training

When training on NPU (Ascend), specific environment variables are required to ensure stability and performance:

```bash
# NPU-specific timeouts and communication settings
export HCCL_CONNECT_TIMEOUT=5400
export HCCL_EXEC_TIMEOUT=7200
export VLLM_ASCEND_ENABLE_NZ=0
export VLLM_ASCEND_ENABLE_FLASHCOMM=1
export LD_PRELOAD=/usr/local/lib/libjemalloc.so.2
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5-7](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

### Command-Line Invocation

The training script is typically invoked via `ray job submit`. The following example demonstrates how to enable fault recovery and resume modes:

```bash
ray job submit --no-wait --runtime-env="${RUNTIME_ENV}" \
    --working-dir "${WORKING_DIR}" \
    --address "${RAY_ADDRESS}" \
    -- python3 -m recipe.dapo.main_dapo \
    trainer.resume_mode=auto \
    trainer.device=npu \
    actor_rollout_ref.rollout.name=vllm \
    # ... additional parameters
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:68-152](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:67-151]()

### Critical Performance Parameters

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `sp_size` | Ulysses sequence parallel size | `8` |
| `gen_tp` | vLLM tensor parallel size | `4` |
| `offload` | Parameter/Optimizer offloading | `True` |
| `use_dynamic_bsz` | Dynamic batching for variable length | `True` |
| `enable_chunked_prefill` | vLLM chunked prefill optimization | `True` |

Sources: [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-65](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:63-68]()

---

## Training Execution Flow with Fault Recovery

The following diagram shows the execution sequence when fault recovery is enabled:

```mermaid
sequenceDiagram
    participant User
    participant Shell as "Shell Script"
    participant Main as "main_dapo.py"
    participant FaultMgr as "FaultMgr"
    participant Trainer as "FaultRecoverRayTrainer"
    
    User->>Shell: "Execute run_dapo_*.sh"
    Shell->>Shell: "Set HCCL_CONNECT_TIMEOUT=5400"
    Shell->>Main: "ray job submit"
    
    Main->>Main: "@FaultMgr.reschedule decorator"
    Main->>Main: "ray.init()"
    
    Main->>FaultMgr: "FaultMgr.init_tokens_queue()"
    FaultMgr-->>Main: "Ray Queue created"
    
    Main->>Trainer: "Create FaultRecoverRayTrainer"
    Trainer->>Trainer: "init_workers()"
    
    Trainer->>FaultMgr: "FaultMgr.bind_trainer(self)"
    FaultMgr->>FaultMgr: "Initialize TokensDict actor"
    FaultMgr->>FaultMgr: "Start monitoring NodeWorkers"
    FaultMgr-->>Trainer: "Fault monitoring active"
    
    Trainer->>Trainer: "fit() - Start training loop"
    
    Note over Trainer,FaultMgr: "Fault recovery now active"
```

**Execution Stages**:

1. **Environment Setup**: Shell scripts like `run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh` set `VLLM_USE_V1=1` and `HCCL` timeouts [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-5]().
2. **Ray Job Submission**: The job is submitted to the Ray cluster using the provided `RAY_ADDRESS` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:68-70]().
3. **Trainer Initialization**: The `main_dapo` module initializes the `FaultRecoverRayTrainer` which manages the distributed worker groups [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:71]().
4. **Rescheduling Support**: The `trainer.resume_mode=auto` flag ensures that if a cluster-level failure occurs, the trainer can resume from the last saved checkpoint [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:148]().

---

## DAPO Algorithm Configuration

DAPO (Direct Alignment Policy Optimization) introduces specific parameters that must be configured for stable training, especially regarding response length and filtering.

```mermaid
graph TB
    subgraph "DAPO Data Flow"
        Gen["Rollout Generation"]
        Filter{"Filter Groups?"}
        Buffer{"Overlong Buffer?"}
        Loss["Token-Mean Loss"]
        
        Gen-->Filter
        Filter-->|"Metric: acc"| Buffer
        Buffer-->|"Penalty Factor"| Loss
    end
```

### Key DAPO Parameters

| Parameter | Purpose | File Pointer |
|-----------|---------|--------------|
| `algorithm.filter_groups.enable` | Enable filtering of low-accuracy responses | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:89]() |
| `reward.reward_kwargs.overlong_buffer_cfg.enable` | Penalize responses exceeding specific length | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:136]() |
| `actor_rollout_ref.actor.loss_agg_mode` | Set to `token-mean` for stable gradients | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:111]() |
| `actor_rollout_ref.actor.ulysses_sequence_parallel_size` | Parallelism for long sequences | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:112]() |

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:89-138](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:87-136]()

---

## Log Interpretation and Monitoring

### Successful Initialization Logs

When fault recovery and distributed training are properly enabled, the logs will show the worker group initialization:

```
[ray] Job submitted successfully.
[trainer] Initializing worker groups...
[fault_manager] FaultMgr initialized with tokens_queue.
[trainer] Resuming from checkpoint: auto (looking for latest in CKPTS_DIR)
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:148-152]()

### Performance Monitoring

Users should monitor sequence length and memory utilization logs:
* `actor_ppo_max_token_len_per_gpu`: Ensures sequences fit within sequence parallel partitions [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:124]().
* `gpu_memory_utilization`: vLLM memory budget [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:113]().

---

## Common Issues and Troubleshooting

### Issue 1: HCCL Timeouts on NPU

**Symptom**: Training hangs during collective communication (AllReduce).

**Cause**: Default timeouts are too short for large models or long sequences.

**Solution**: Increase `HCCL_CONNECT_TIMEOUT` and `HCCL_EXEC_TIMEOUT` in the shell script.
```bash
export HCCL_CONNECT_TIMEOUT=5400
export HCCL_EXEC_TIMEOUT=7200
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:7-8]()

### Issue 2: vLLM Out of Memory (OOM)

**Symptom**: `RayTaskError(RuntimeError)` related to CUDA/NPU memory.

**Solution**: 
1. Reduce `actor_rollout_ref.rollout.gpu_memory_utilization` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:113]().
2. Enable `actor_rollout_ref.actor.fsdp_config.param_offload=True` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:105]().
3. Increase `sp_size` to distribute sequence memory [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:61]().

### Issue 3: Ray Cluster Connectivity

**Symptom**: Sub-nodes fail to join the cluster.

**Solution**: Use the `run_ray_cluster.sh` utility to automate node registration and resource allocation.
```bash
# On Master Node
ray start --head --port 6766 --dashboard-host=$MASTER_ADDR

# On Worker Node
ray start --address="$MASTER_ADDR:6766" --resources='{"NPU": 16}'
```
Sources: [async_flow/run_ray_cluster.sh:56-79]()

---

## Multi-Node Cluster Setup

For large-scale training (e.g., 30B+ models), use the `async_flow` cluster management scripts to handle multi-node Ray environments.

```bash
# Example cluster setup for 2 nodes with 16 NPUs each
NNODES=2
NPUS_PER_NODE=16
MASTER_ADDR="<master-ip>"
SOCKET_IFNAME="<network-interface>"

export HCCL_SOCKET_IFNAME=$SOCKET_IFNAME
bash recipe/async_flow/run_ray_cluster.sh
```
Sources: [async_flow/run_ray_cluster.sh:41-50]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



The Training Infrastructure manages distributed execution of RL training workloads across GPU/NPU clusters. This layer sits between the fault recovery system and the training algorithms, orchestrating worker groups, model parallelism strategies, and generation infrastructure.

**Scope**: This page covers Ray-based resource management, parallelism strategy configuration, vLLM rollout system integration, memory optimization, and asynchronous training pipelines. For fault tolerance mechanisms that wrap this infrastructure, see [Fault Recovery System](#3). For specific training algorithms that use this infrastructure, see [Training Algorithms](#5).

## Architecture Overview

The training infrastructure consists of four major subsystems:

| Subsystem | Primary Classes | Purpose |
|-----------|----------------|---------|
| **Ray Orchestration** | `RayPPOTrainer`, `ResourcePoolManager`, `RayWorkerGroup`, `BaseTaskRunner` | Manages distributed worker lifecycle, resource allocation, and RPC orchestration. |
| **Model Parallelism** | `FSDPEngineConfig`, `MegatronConfig`, Ulysses sequence parallel | Distributes model parameters and computation across devices during training. |
| **vLLM Rollout** | `vLLMReplica`, `AsyncLLMServerManager`, `AgentLoopManager` | Handles efficient generation with separate parallelism from training. |
| **Async Pipelines** | `AsyncFlowAgentLoopManager`, `TransferQueue`, `AsyncWorkerMixin` | Decouples rollout from training using queues to hide communication/computation bubbles. |

```mermaid
graph TB
    subgraph "Training Infrastructure Layer"
        Trainer["RayPPOTrainer / RayDAPOTrainer<br/>(Orchestrator)"]
        RPM["ResourcePoolManager<br/>(Resource allocation)"]
        
        subgraph "Worker Groups"
            ActorWG["actor_rollout_wg<br/>(ActorRolloutRef role)"]
            CriticWG["critic_wg<br/>(Critic role)"]
            RefWG["ref_policy_wg<br/>(RefPolicy role)"]
        end
        
        subgraph "Rollout Infrastructure"
            AgentLoop["AgentLoopManager / AsyncFlowAgentLoopManager"]
            VLLMReplicas["vLLMReplica[]<br/>(generation servers)"]
        end
        
        subgraph "Async Flow (Optional)"
            TQ["TransferQueue<br/>(Experience Buffer)"]
            TrainWorker["ActorTrainWorker<br/>(Async Consumer)"]
        end
    end
    
    Trainer --> RPM
    Trainer --> ActorWG
    Trainer --> AgentLoop
    AgentLoop --> VLLMReplicas
    
    %% Async connections
    VLLMReplicas -.-> TQ
    TQ -.-> TrainWorker
```

**Trainer Initialization Flow**: The `BaseTaskRunner` coordinates initialization by adding worker roles (actor, critic, reward model) and initializing the `ResourcePoolManager` [dapo/main_dapo.py:52-73](). The trainer then calls `init_workers()` to instantiate the Ray actors [dapo/main_dapo.py:110]().

Sources: [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:45-80]()

## Ray Orchestration and TaskRunners

The infrastructure uses a `TaskRunner` pattern to define the distributed topology. The `BaseTaskRunner` provides methods to add various worker roles to the Ray cluster.

- **DAPOTaskRunner**: Extends the base runner to swap the standard PPO trainer for `RayDAPOTrainer` [dapo/main_dapo.py:38-39]().
- **Resource Pools**: The `init_resource_pool_mgr` call sets up the hardware allocation for different roles [dapo/main_dapo.py:73]().
- **Worker Mapping**: The `role_worker_mapping` dictionary tracks which Ray actors belong to which RL role (Actor, Critic, etc.) [dapo/main_dapo.py:102]().

For details, see [Ray Orchestration](#4.1).

Sources: [dapo/main_dapo.py:52-112]()

## Model Parallelism Strategies

The framework supports multiple backends for distributing large models. These are configured via Hydra defaults and YAML files.

- **FSDP (Fully Sharded Data Parallel)**: The default for most recipes, providing sharded parameters and gradients. Used in the standard `dapo_trainer.yaml` [dapo/config/dapo_trainer.yaml:6]().
- **Megatron-LM**: Used for larger scale training with tensor and pipeline parallelism. Configured via `ppo_megatron_trainer` defaults [dapo/config/dapo_megatron_trainer.yaml:6]().
- **Hybrid Engine**: Allows the same worker group to switch between training (FSDP/Megatron) and rollout (vLLM) modes [async_flow/config/async_grpo.yaml:15]().

For details, see [Model Parallelism Strategies](#4.2).

Sources: [dapo/config/dapo_trainer.yaml:1-31](), [dapo/config/dapo_megatron_trainer.yaml:1-31](), [async_flow/config/async_grpo.yaml:14-20]()

## vLLM Rollout System

Rollouts are managed by an `AgentLoopManager` that interfaces with vLLM replicas. This system is designed to be highly concurrent and supports both single-turn and multi-turn interactions.

- **AsyncLLMServerManager**: Manages sticky sessions and request dispatching to vLLM servers [async_flow/agent_loop/agent_loop.py:57-62]().
- **Replica Management**: `vLLMReplica` instances wrap the vLLM engine, providing HTTP or RPC interfaces for generation [async_flow/vllm_rollout/vllm_async_server.py:100-110]().
- **Model Versioning**: In async flows, the rollout system tracks the `model_version` to handle staleness during training [async_flow/agent_loop/agent_loop.py:95-103]().

For details, see [vLLM Rollout System](#4.3).

Sources: [async_flow/agent_loop/agent_loop.py:57-135](), [async_flow/vllm_rollout/vllm_async_server.py:38-110]()

## Memory Optimizations

To handle large-scale RL training, several memory-saving techniques are integrated into the infrastructure:

- **Offloading**: Support for parameter and optimizer offloading to CPU in FSDP configurations [async_flow/config/async_grpo.yaml:23-24]().
- **Micro-batching**: Independent micro-batch sizes for training, rollout, and log-prob computation to maximize GPU utilization [async_flow/config/async_grpo.yaml:29-44]().
- **Activation Checkpointing**: Configurable to save memory during the backward pass.
- **Token Budgets**: `max_prompt_length` and `max_response_length` constraints to prevent OOM [async_flow/config/async_grpo.yaml:11-12]().

For details, see [Memory Optimizations](#4.4).

Sources: [async_flow/config/async_grpo.yaml:10-60]()

## Async Training Pipelines

The `async_flow` recipes introduce a decoupled architecture where generation and training happen concurrently, mediated by a `TransferQueue`.

```mermaid
graph LR
    subgraph "Rollout Phase"
        AgentLoop["AsyncFlowAgentLoopManager"]
        VLLM["vLLM Replicas"]
    end
    
    subgraph "Data Buffer"
        TQ["TransferQueue<br/>(experience_topic)"]
    end
    
    subgraph "Training Phase"
        TrainWorker["ActorTrainWorker"]
        Opt["Optimizer Step"]
    end
    
    AgentLoop --> VLLM
    VLLM -->|"Push Experience"| TQ
    TQ -->|"Fetch Mini-batch"| TrainWorker
    TrainWorker --> Opt
    Opt -->|"Update Version"| TrainWorker
```

- **Staleness Control**: The `staleness` parameter defines how many versions the rollout model can lag behind the training model [async_flow/config/async_grpo.yaml:89]().
- **TransferQueue (TQ)**: A high-performance queue that stores experience tuples (prompts, responses, rewards, log-probs) [async_flow/workers/actor_train_worker.py:52-66]().
- **ActorTrainWorker**: A specialized worker that inherits from `ActorRolloutRefWorker` and `AsyncWorkerMixin` to consume data from TQ and execute optimization steps [async_flow/workers/actor_train_worker.py:39-48]().

For details, see [Async Training Pipelines](#4.5).

Sources: [async_flow/workers/actor_train_worker.py:39-128](), [async_flow/config/async_grpo.yaml:86-94](), [async_flow/agent_loop/agent_loop.py:163-180]()

---

# Page: Ray Orchestration

# Ray Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [reward_queue/README.md](reward_queue/README.md)
- [reward_queue/REQUIRED_VERL.txt](reward_queue/REQUIRED_VERL.txt)
- [reward_queue/__init__.py](reward_queue/__init__.py)
- [reward_queue/agent_loop/agent_loop.py](reward_queue/agent_loop/agent_loop.py)
- [reward_queue/config/fully_async.yaml](reward_queue/config/fully_async.yaml)
- [reward_queue/images/reward_queue_architecture.png](reward_queue/images/reward_queue_architecture.png)
- [reward_queue/images/trainer_idle_ratio.png](reward_queue/images/trainer_idle_ratio.png)
- [reward_queue/main.py](reward_queue/main.py)
- [reward_queue/reward_queue.py](reward_queue/reward_queue.py)
- [reward_queue/rollouter.py](reward_queue/rollouter.py)
- [reward_queue/train_async.sh](reward_queue/train_async.sh)

</details>



This document describes how `verl-recipe` uses Ray for distributed orchestration of RL training workflows. Ray provides the foundation for managing distributed compute resources across multiple nodes and GPUs/NPUs, coordinating the execution of training tasks, and handling the lifecycle of worker actors.

For information about the parallelism strategies used within workers, see [Model Parallelism Strategies](#4.2). For details on the vLLM rollout system that runs as Ray actors, see [vLLM Rollout System](#4.3). For the fault recovery infrastructure that wraps Ray actors, see [Fault Recovery System](#3).

## System Overview

Ray orchestration in `verl-recipe` consists of several key components:

- **Ray Cluster Initialization**: Setup of the distributed runtime environment.
- **TaskRunner Pattern**: A Ray remote actor that coordinates the training workflow.
- **Resource Pool Management**: Allocation of GPUs/NPUs to different worker groups.
- **Worker Groups**: Collections of Ray actors serving different roles (actor, critic, reference, reward model).
- **Job Submission**: Shell script-based workflow for launching distributed training.
- **Async Reward Queuing**: Decoupling of inference and reward computation using Ray actors.

```mermaid
graph TB
    ShellScript["Shell Script<br/>(e.g., train_async.sh)"]
    RaySubmit["ray job submit"]
    RayCluster["Ray Cluster<br/>(ray.init)"]
    TaskRunner["TaskRunner<br/>(Ray Remote Actor)"]
    
    WorkerGroups["Worker Groups"]
    ActorWorker["Actor/Rollout Worker<br/>(Role.ActorRollout)"]
    CriticWorker["Critic Worker<br/>(Role.Critic)"]
    RefWorker["Reference Worker<br/>(Role.RefPolicy)"]
    RMWorker["Reward Model Worker<br/>(Role.RewardModel)"]
    
    ResourcePool["Resource Pool Manager<br/>(resource_pool_manager)"]
    RewardQueue["RewardQueue<br/>(Ray Actor)"]
    
    ShellScript --> RaySubmit
    RaySubmit --> RayCluster
    RayCluster --> TaskRunner
    TaskRunner --> ResourcePool
    TaskRunner --> WorkerGroups
    TaskRunner --> RewardQueue
    
    WorkerGroups --> ActorWorker
    WorkerGroups --> CriticWorker
    WorkerGroups --> RefWorker
    WorkerGroups --> RMWorker
    
    ResourcePool -.allocated to.-> ActorWorker
    ResourcePool -.allocated to.-> CriticWorker
    ResourcePool -.allocated to.-> RefWorker
    ResourcePool -.allocated to.-> RMWorker
```
**Sources**: [reward_queue/main.py:34-46](), [dapo/main_dapo.py:38-55]()

## Ray Cluster Initialization

Ray cluster initialization occurs in the `run_ppo` entry point. In recipes like DAPO and Reward Queue, this is triggered via `hydra.main` which calls the `main` function.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant main
    participant run_ppo
    participant Ray
    participant TaskRunner
    
    User->>main: Execute with Hydra config
    main->>run_ppo: run_ppo(config, task_runner_class)
    
    alt Ray not initialized
        run_ppo->>Ray: ray.init()
        Ray-->>run_ppo: Cluster ready
    end
    
    run_ppo->>TaskRunner: runner = task_runner_class.remote()
    run_ppo->>TaskRunner: runner.run.remote(config)
    TaskRunner-->>run_ppo: fit() loop execution
```
**Sources**: [dapo/main_dapo.py:114-118](), [reward_queue/main.py:108-129]()

## TaskRunner Pattern

The `TaskRunner` serves as the main coordinator. Recipes often extend a base class (e.g., `BaseTaskRunner` or `FullyAsyncTaskRunner`) to customize worker initialization.

### Implementation Examples

| Recipe | TaskRunner Class | Parent Class | Role |
|--------|-----------------|--------------|------|
| **DAPO** | `DAPOTaskRunner` | `BaseTaskRunner` | Uses `RayDAPOTrainer` instead of standard PPO trainer. [dapo/main_dapo.py:38-41]() |
| **Reward Queue** | `TaskRunner` | `OriginalTaskRunner` (FullyAsync) | Injects `RewardQueue` components for decoupled scoring. [reward_queue/main.py:34-46]() |

### Component Initialization in TaskRunner
The `TaskRunner.run` method orchestrates the setup of all distributed components:
1. **Worker Addition**: Calls `add_actor_rollout_worker`, `add_critic_worker`, etc., to define the `role_worker_mapping`. [dapo/main_dapo.py:52-55]()
2. **Resource Pool**: Initializes the `resource_pool_manager` to handle GPU mapping. [dapo/main_dapo.py:73]()
3. **Trainer Creation**: Instantiates the Ray-based trainer (e.g., `RayDAPOTrainer` or `Trainer` actor). [dapo/main_dapo.py:98-109]()
4. **Execution**: Calls `trainer.init_workers()` and `trainer.fit()`. [dapo/main_dapo.py:110-111]()

**Sources**: [dapo/main_dapo.py:41-111](), [reward_queue/main.py:40-47]()

## Resource Pool Management

Resource pools organize logical groups of accelerators. The `ResourcePoolManager` (often created via `create_resource_pool_manager`) ensures that workers are placed on the correct nodes and GPUs.

### Worker Role Mapping
The `role_worker_mapping` dictionary maps `Role` enums to Ray remote worker classes.

| Role | Description |
|------|-------------|
| `Role.ActorRollout` | Handles policy generation and training gradients. |
| `Role.Critic` | Handles value function estimation. |
| `Role.RefPolicy` | Provides reference log-probs for KL divergence. |
| `Role.RewardModel` | External or internal reward scoring. |

**Sources**: [reward_queue/main.py:88-101](), [dapo/main_dapo.py:52-55]()

## Async Reward Queue Orchestration

A specialized orchestration pattern in `verl-recipe` is the **Reward Queue**, which decouples inference from reward computation to maximize GPU utilization.

### Architecture and Data Flow

```mermaid
graph LR
    subgraph "Rollouter (Ray Actor)"
        Gen["generate_sequences"]
        Producer["Queue Producer"]
    end

    subgraph "Orchestration Layer"
        RQ["RewardQueue (Ray Actor)"]
    end

    subgraph "Reward Workers (Ray Actors)"
        RW["RewardLoopWorker"]
    end

    Gen --> Producer
    Producer -- "SubRewardDataItem" --> RQ
    RQ -- "Consumer Worker" --> RW
    RW -- "Scored Item" --> Aggregator["SampleAggregator"]
```

### Key Components
- **`RewardQueue`**: A Ray actor created with `MessageQueue.options(name="RewardQueue").remote()`. [reward_queue/reward_queue.py:24-26]()
- **`RewardQueueClient`**: A wrapper for producer/consumer interactions with the queue actor. [reward_queue/reward_queue.py:29-30]()
- **`Rollouter`**: Extends `FullyAsyncRollouter` to set the queue client and manage asynchronous data handoff. [reward_queue/rollouter.py:72-102]()

### Backpressure and Concurrency
The `Rollouter` manages the lifecycle of reward tasks, including:
- Initializing queue size based on `max_required_samples`. [reward_queue/rollouter.py:103-125]()
- Handling worker handles for the reward loop. [reward_queue/rollouter.py:168-170]()
- Using an `AsyncAgentLoopManager` to select the best workers for generation. [reward_queue/rollouter.py:52-65]()

**Sources**: [reward_queue/README.md:37-66](), [reward_queue/rollouter.py:72-157]()

## Ray Job Submission

Training jobs are typically launched via shell scripts that utilize `ray job submit`. This ensures the `runtime_env` is correctly distributed to all nodes in the cluster.

### Submission Configuration
The `train_async.sh` script demonstrates how Ray parameters are passed:
- `NNODES`: Number of nodes in the cluster.
- `NGPUS_PER_NODE`: Number of GPUs per node.
- `python -m recipe.reward_queue.main`: The entry point for the Ray TaskRunner.

**Sources**: [reward_queue/train_async.sh:5-63]()

### Hydra Config Integration
Ray orchestration parameters are often controlled via Hydra YAML files:
- `rollout.nnodes`: Sets the scale of the rollout worker group. [reward_queue/config/fully_async.yaml:37-38]()
- `rollout.n_gpus_per_node`: Defines GPU allocation per Ray node. [reward_queue/config/fully_async.yaml:41]()
- `async_training.enable_reward_queue`: Toggles the Ray-based async queue. [reward_queue/config/fully_async.yaml:29]()

**Sources**: [reward_queue/config/fully_async.yaml:9-47]()

---

# Page: Model Parallelism Strategies

# Model Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [qat/config/dapo_qat_megatron_trainer.yaml](qat/config/dapo_qat_megatron_trainer.yaml)
- [qat/config/nvfp4_w4a16_megatron.json](qat/config/nvfp4_w4a16_megatron.json)
- [qat/run_qwen3_30b_w4a16_megatron.sh](qat/run_qwen3_30b_w4a16_megatron.sh)
- [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh](qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh)

</details>



This document describes the model parallelism strategies available in verl-recipe for distributing large language model training and inference across multiple devices. It covers FSDP/FSDP2 for parameter sharding during training, Megatron-LM's tensor and pipeline parallelism, Ulysses sequence parallel for long sequences, and vLLM's parallelism strategies for rollout generation.

For information about Ray orchestration and worker group management, see [Ray Orchestration](#4.1). For memory optimization techniques that complement these parallelism strategies, see [Memory Optimizations](#4.4). For hardware-specific parallelism configurations, see [NPU Training (Ascend)](#6.1) and [GPU Optimizations](#6.3).

## Overview of Parallelism Layers

The system employs multiple levels of parallelism that operate at different stages of the training pipeline:

### Parallelism Architecture and Code Entities
This diagram maps the logical parallelism layers to the configuration fields and strategy identifiers used in the codebase.

```mermaid
graph TB
    subgraph "Training Phase Parallelism (Actor/Ref/Critic)"
        FSDP["FSDP / FSDP2<br/>(fsdp | fsdp2)"]
        Megatron["Megatron-LM<br/>(megatron)"]
        Ulysses["Ulysses Sequence Parallel<br/>(ulysses_sequence_parallel_size)"]
        QAT["Quantization-Aware Training<br/>(qat.enable)"]
    end
    
    subgraph "Rollout Phase Parallelism (vLLM)"
        VLLMTensor["vLLM Tensor Parallel<br/>(tensor_model_parallel_size)"]
        VLLMData["vLLM Data Parallel<br/>(data_parallel_size)"]
        VLLMExpert["vLLM Expert Parallel<br/>(expert_parallel_size)"]
    end
    
    subgraph "Hydra Configuration Entities"
        ActorStrategy["actor_rollout_ref.actor.strategy"]
        RefStrategy["actor_rollout_ref.ref.strategy"]
        CriticStrategy["critic.strategy"]
        RolloutName["actor_rollout_ref.rollout.name"]
        QatMode["actor_rollout_ref.actor.megatron.qat.mode"]
    end
    
    ActorStrategy --> FSDP
    ActorStrategy --> Megatron
    RefStrategy --> FSDP
    RefStrategy --> Megatron
    CriticStrategy --> FSDP
    CriticStrategy --> Megatron
    
    FSDP --> Ulysses
    Megatron --> Ulysses
    Megatron --> QAT
    QAT --> QatMode
    
    RolloutName --> VLLMTensor
    RolloutName --> VLLMData
    RolloutName --> VLLMExpert
```

**Training phase parallelism** distributes model parameters and gradients across devices during forward/backward passes, while **rollout phase parallelism** optimizes inference throughput for policy generation. These operate independently with separate configurations.

Sources: [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:131-133](), [qat/config/dapo_qat_megatron_trainer.yaml:49-67](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:114-126]()

## FSDP and FSDP2

Fully Sharded Data Parallel (FSDP) distributes model parameters, gradients, and optimizer states across all devices, reducing per-device memory requirements. FSDP2 is PyTorch's redesigned implementation with improved performance and API.

### Strategy Configuration

```mermaid
graph LR
    Config["Configuration Path<br/>actor_rollout_ref.actor.strategy"]
    
    FSDP1["strategy: fsdp<br/>Original FSDP implementation"]
    FSDP2["strategy: fsdp2<br/>Redesigned implementation"]
    
    Config --> FSDP1
    Config --> FSDP2
    
    FSDP1 --> FSDPConfig["fsdp_config:<br/>- fsdp_size<br/>- param_offload<br/>- optimizer_offload<br/>- model_dtype"]
    FSDP2 --> FSDPConfig
```

Both FSDP and FSDP2 share the same configuration structure under `fsdp_config`. The choice between them is made via the `strategy` field.

### Key Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `fsdp_size` | int | Number of devices for FSDP sharding. `-1` for auto (all devices) | - |
| `param_offload` | bool | Offload parameters to CPU when not in use | `False` |
| `optimizer_offload` | bool | Offload optimizer states to CPU | `False` |
| `model_dtype` | str | Model parameter dtype (`bfloat16`, `float16`, `float32`) | Model default |

Example configuration from a 3B model script:
[dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:107-108]()
```bash
actor_rollout_ref.actor.fsdp_config.param_offload=False \
actor_rollout_ref.actor.fsdp_config.optimizer_offload=False \
```

Example configuration from a 32B model script with offloading enabled:
[dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:105-106]()
```bash
actor_rollout_ref.actor.fsdp_config.param_offload=True \
actor_rollout_ref.actor.fsdp_config.optimizer_offload=False \
```

### FSDP Size Auto-Sharding

When `fsdp_size=-1`, the system automatically shards across all available devices in the worker group. For explicit control, set `fsdp_size` to the desired number of devices:
[dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:137]()
```bash
actor_rollout_ref.actor.fsdp_config.fsdp_size=${fsdp_size} # e.g., 16
```

Sources: [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:62-108](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:61-106](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:61-137]()

## Megatron-LM Parallelism

Megatron-LM provides tensor parallelism (splitting individual layers across devices) and pipeline parallelism (splitting layers into stages).

### Configuration Structure

The Megatron backend is configured for high-performance training of large models, including MoE (Mixture of Experts) support:
[qat/run_qwen3_30b_w4a16_megatron.sh:138-142]()
```bash
actor_rollout_ref.actor.megatron.tensor_model_parallel_size=1
actor_rollout_ref.actor.megatron.pipeline_model_parallel_size=1
actor_rollout_ref.actor.megatron.expert_model_parallel_size=32
actor_rollout_ref.actor.megatron.context_parallel_size=8
```

### Quantization-Aware Training (QAT)

Megatron supports NVFP4 QAT (Quantization-Aware Training) for significant memory savings (~70% weight reduction). This is configured via a JSON config path and specific ignore patterns to maintain accuracy:

[qat/config/dapo_qat_megatron_trainer.yaml:52-67]()
```yaml
qat:
  enable: true
  mode: "w4a16" # weight-only 4-bit quantization
  group_size: 16
  ignore_patterns:
    - "lm_head"
    - "*mlp.gate"
  quantization_config_path: null
```

The QAT configuration targets `Linear` layers specifically while ignoring sensitive components like the language model head:
[qat/config/nvfp4_w4a16_megatron.json:1-29]()

### Performance Optimizations for Megatron

Several performance flags can be toggled to optimize the transformer layers:
[qat/run_qwen3_30b_w4a16_megatron.sh:177-184]()
* `apply_rope_fusion`: Fuses Rotary Positional Embedding operations.
* `moe_enable_deepep`: Enables DeepEP for efficient MoE communication.
* `recompute_granularity`: Set to `full` to save memory during training.

Sources: [qat/config/dapo_qat_megatron_trainer.yaml:1-67](), [qat/run_qwen3_30b_w4a16_megatron.sh:138-184](), [qat/config/nvfp4_w4a16_megatron.json:1-29]()

## Ulysses Sequence Parallel

Ulysses sequence parallel distributes the sequence dimension across devices, enabling training with very long sequences (up to 20K tokens).

### Data Flow and Token Calculation
This diagram illustrates how `sp_size` affects the token distribution across GPUs.

```mermaid
graph LR
    Input["Full Sequence<br/>(Prompt + Response)"]
    SP["Ulysses Sequence Parallel<br/>(sp_size)"]
    GPU1["GPU 1 Tokens<br/>(Total / sp_size)"]
    GPU2["GPU 2 Tokens<br/>(Total / sp_size)"]
    GPUN["GPU N Tokens<br/>(Total / sp_size)"]

    Input --> SP
    SP --> GPU1
    SP --> GPU2
    SP --> GPUN

    subgraph "Token Limit Calculation"
        MaxLen["max_prompt_length + max_response_length"]
        Div["Divide by sp_size"]
        Result["ppo_max_token_len_per_gpu"]
        
        MaxLen --> Div
        Div --> Result
    end
```

The sequence parallel size (`sp_size`) determines how sequences are split. Each GPU processes `total_sequence_length / sp_size` tokens.

Example for 32B model with 20K response length:
[dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-61]()
```bash
sp_size=8
actor_ppo_max_token_len=$(((max_prompt_length + max_response_length) / sp_size))
```

Sources: [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:61-114](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:23-61]()

## vLLM Rollout Parallelism

The vLLM rollout system uses separate parallelism strategies optimized for inference throughput. These operate independently from training parallelism.

### Parallelism Dimensions

* **Tensor Parallel (`tensor_model_parallel_size`)**: Splits model layers.
* **Data Parallel (`data_parallel_size`)**: Replicates model for higher prompt throughput.
* **Expert Parallel (`expert_parallel_size`)**: Distributes MoE experts.

Example configuration for a 30B MoE model:
[dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:116-126]()
```bash
actor_rollout_ref.rollout.tensor_model_parallel_size=4
actor_rollout_ref.rollout.expert_parallel_size=4
```

### Memory and Performance Tuning

| Parameter | Description | Source |
|-----------|-------------|--------|
| `gpu_memory_utilization` | Fraction of memory for KV cache | [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:115]() |
| `enable_chunked_prefill` | Process prefill in chunks | [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:117]() |
| `max_num_batched_tokens` | Token budget for batching | [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:65]() |
| `enforce_eager` | Disable CUDA/NPU graphs | [dapo/run_dapo_qwen3_vl_32b_fsdp2_npu.sh:110]() |

Sources: [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:115-126](), [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:65-122]()

## Summary of Configuration Patterns

| Model Size | Training Strategy | Sequence Parallel (`sp_size`) | Rollout TP (`gen_tp`) |
|------------|-------------------|-------------------------------|-----------------------|
| 3B | `fsdp2` | 1 | 1 |
| 30B | `fsdp2` | 1 - 8 | 4 |
| 32B (20K) | `fsdp2` | 8 | 4 |
| 30B QAT | `megatron` | 8 (Context Parallel) | 1 |

Sources: [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:62-67](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:63-67](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-63](), [qat/run_qwen3_30b_w4a16_megatron.sh:138-142]()

---

# Page: vLLM Rollout System

# vLLM Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamo/README.md](dynamo/README.md)
- [dynamo/__init__.py](dynamo/__init__.py)
- [dynamo/_dynamo_vllm_with_control.py](dynamo/_dynamo_vllm_with_control.py)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_async_server.py](dynamo/dynamo_async_server.py)
- [dynamo/dynamo_rollout.py](dynamo/dynamo_rollout.py)
- [dynamo/dynamo_worker_extension.py](dynamo/dynamo_worker_extension.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/metrics_sidecar.py](dynamo/metrics_sidecar.py)
- [dynamo/register.py](dynamo/register.py)
- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)

</details>



## Purpose and Scope

This document describes the vLLM Rollout System, which provides fault-tolerant text generation infrastructure for RL training. The system wraps vLLM's asynchronous engine to enable:

- **Token-level progress tracking** for fault recovery.
- **Multi-replica generation** with data/tensor/expert parallelism.
- **Seamless integration** with the fault manager's checkpoint system.
- **Support for external backends** such as NVIDIA Dynamo for high-performance async rollouts.

For information about the overall fault recovery architecture, see [Fault Recovery System](#3). For training algorithm integration, see [Training Algorithms](#5). For Ray orchestration and worker group management, see [Ray Orchestration](#4.1).

## Architecture Overview

The vLLM Rollout System consists of two primary layers:

1. **Replica Management Layer**: `FaultRecovervLLMReplica` orchestrates multiple HTTP servers across nodes.
2. **Engine Layer**: `AsyncFaultRecoverLLM` wraps vLLM's v1 AsyncLLM to report token generation progress.

```mermaid
graph TB
    subgraph "AgentLoop Layer"
        AgentLoopMgr["FaultRecoverAgentLoopManager"]
        AgentLoopWorkers["AgentLoopWorkers"]
    end
    
    subgraph "Replica Management Layer"
        Replica["FaultRecovervLLMReplica<br/>replica_rank, config, model_config"]
        ReplicaInit["__init__()<br/>Sets server_class = FaultRecovervLLMHttpServer"]
    end
    
    subgraph "HTTP Server Layer (Per Node)"
        HTTPServer["FaultRecovervLLMHttpServer<br/>Ray Actor"]
        RunServer["run_server()<br/>Creates AsyncFaultRecoverLLM"]
        ClearEngine["clear_engine()<br/>Calls engine.shutdown()"]
    end
    
    subgraph "Async Engine Layer"
        AsyncEngine["AsyncFaultRecoverLLM<br/>Extends vllm.v1.engine.async_llm.AsyncLLM"]
        OutputHandler["_run_output_handler()<br/>Background output processing"]
        QueueIntegration["Queue Integration<br/>await q.put.remote(req_info)"]
    end
    
    subgraph "Fault Manager Infrastructure"
        TokensQueue["tokens_queue<br/>Ray Queue"]
        TokensDict["TokensDict<br/>Persistent state"]
    end
    
    AgentLoopMgr --> AgentLoopWorkers
    AgentLoopWorkers --> Replica
    Replica --> ReplicaInit
    ReplicaInit --> HTTPServer
    HTTPServer --> RunServer
    RunServer --> AsyncEngine
    AsyncEngine --> OutputHandler
    OutputHandler --> QueueIntegration
    QueueIntegration --> TokensQueue
    TokensQueue --> TokensDict
    HTTPServer --> ClearEngine
    
    style Replica fill:#f9f9f9
    style AsyncEngine fill:#f9f9f9
    style TokensQueue fill:#f9f9f9
```

**Diagram: vLLM Rollout System Component Hierarchy**

The system follows a hierarchical design where each replica spawns an HTTP server, which in turn creates an async engine that reports generation progress to the fault manager's token queue.

**Sources:** [fault_recover/vllm_rollout/vllm_async_server.py:1-105](), [fault_recover/async_llm.py:1-85]()

## AsyncFaultRecoverLLM

The `AsyncFaultRecoverLLM` class extends vLLM v1's `AsyncLLM` to enable token-level progress tracking. It modifies the output handler to report generation progress to the fault recovery system.

### Token Reporting Mechanism

The core modification is in the `_run_output_handler()` method, which adds token reporting logic to the background output processing loop:

```mermaid
sequenceDiagram
    participant EngineCore as "engine_core<br/>(vLLM EngineCore)"
    participant OutputHandler as "output_handler<br/>(async task)"
    participant TokensQueue as "tokens_queue<br/>(Ray Queue)"
    participant TokensDict as "TokensDict<br/>(Ray Actor)"
    
    loop "Continuous Generation Loop"
        EngineCore->>OutputHandler: "get_output_async()<br/>(EngineCoreOutputs)"
        OutputHandler->>OutputHandler: "Extract req_info:<br/>request_id, new_token_ids, finished"
        OutputHandler->>TokensQueue: "await q.put.remote(req_info)"
        Note over TokensQueue,TokensDict: "Consumed by catch_rollout_tokens"
        OutputHandler->>OutputHandler: "Split into chunks<br/>(VLLM_V1_OUTPUT_PROC_CHUNK_SIZE)"
        loop "For each chunk"
            OutputHandler->>OutputHandler: "output_processor.process_outputs()"
            OutputHandler->>EngineCore: "abort_requests_async()<br/>(if finished)"
        end
        OutputHandler->>OutputHandler: "Log stats (if enabled)"
    end
```

**Diagram: Token Reporting Flow in AsyncFaultRecoverLLM**

The key modification occurs at [fault_recover/async_llm.py:32-38](), where request information is extracted and sent to the queue:

| Field | Description | Purpose |
|-------|-------------|---------|
| `request_id` | Unique identifier for the generation request | Correlates tokens with original prompts |
| `new_token_ids` | List of newly generated token IDs | Tracks generation progress |
| `finished` | Boolean indicating request completion | Determines when to save checkpoint |

The output handler continues to perform standard vLLM v1 operations (processing outputs, aborting completed requests, logging statistics) while additionally reporting progress to the fault recovery infrastructure.

### Queue Integration

The queue is obtained from the fault manager singleton at [fault_recover/async_llm.py:80-82]():

```python
from recipe.fault_recover.fault_manager import get_tokens_queue
tokens_queue = get_tokens_queue()
self.output_handler = asyncio.create_task(output_handler(tokens_queue))
```

This design ensures that all vLLM replicas across the distributed system report to the same centralized queue, enabling comprehensive token checkpoint coverage.

**Sources:** [fault_recover/async_llm.py:12-85]()

## vLLM Replica Management

### FaultRecovervLLMReplica

The `FaultRecovervLLMReplica` class manages the lifecycle of vLLM HTTP servers across distributed nodes. It inherits from `verl.workers.rollout.vllm_rollout.vllm_async_server.vLLMReplica` and overrides the server class to use the fault-tolerant variant.

```mermaid
classDiagram
    class FaultRecovervLLMReplica {
        +int replica_rank
        +RolloutConfig config
        +HFModelConfig model_config
        +int gpus_per_node
        +bool is_reward_model
        +server_class
        +__init__(replica_rank, config, model_config, gpus_per_node, is_reward_model)
    }
    
    class vLLMReplica {
        <<base class from verl>>
    }
    
    class FaultRecovervLLMHttpServer {
        +Ray Remote Actor
        +run_server(args)
        +clear_engine()
    }
    
    class RolloutConfig {
        +int gen_tp
        +int gen_dp
        +int gen_ep
        +str tensor_model_parallel_size
        +str data_parallel_size
    }
    
    FaultRecovervLLMReplica --|> vLLMReplica
    FaultRecovervLLMReplica --> FaultRecovervLLMHttpServer : "uses as server_class"
    FaultRecovervLLMReplica --> RolloutConfig : "configured by"
```

**Diagram: FaultRecovervLLMReplica Class Structure**

The replica initialization occurs at [fault_recover/vllm_rollout/vllm_async_server.py:95-104](), where the server class is set to `ray.remote(FaultRecovervLLMHttpServer)`. This enables Ray to spawn the HTTP server as a distributed actor.

**Sources:** [fault_recover/vllm_rollout/vllm_async_server.py:94-104]()

### FaultRecovervLLMHttpServer

The `FaultRecovervLLMHttpServer` class manages a single vLLM HTTP server instance, equivalent to running `vllm serve --tensor-parallel-size=N` via command line.

#### Server Initialization

The `run_server()` method performs the following steps:

1. **Create AsyncEngineArgs** from CLI arguments [fault_recover/vllm_rollout/vllm_async_server.py:49]().
2. **Build vLLM config** with usage context `OPENAI_API_SERVER` [fault_recover/vllm_rollout/vllm_async_server.py:50-52]().
3. **Instantiate AsyncFaultRecoverLLM** with appropriate parameters [fault_recover/vllm_rollout/vllm_async_server.py:54-61]().
4. **Initialize multi-modal handling** by resetting cache and monkey-patching model [fault_recover/vllm_rollout/vllm_async_server.py:63-67]().
5. **Build OpenAI-compatible API app** with version-specific parameters [fault_recover/vllm_rollout/vllm_async_server.py:69-76]().
6. **Initialize app state** with engine client [fault_recover/vllm_rollout/vllm_async_server.py:77-83]().
7. **Launch uvicorn server** to handle HTTP requests [fault_recover/vllm_rollout/vllm_async_server.py:87-88]().

#### Version Compatibility

The server handles multiple vLLM v1 API versions through signature inspection:

| Check | Purpose | Code Location |
|-------|---------|---------------|
| `enable_log_requests` in signature | Support for request logging | [fault_recover/vllm_rollout/vllm_async_server.py:56-57]() |
| `disable_log_stats` in signature | Support for stats logging control | [fault_recover/vllm_rollout/vllm_async_server.py:58-59]() |
| `supported_tasks` in `build_app` | Multi-task model support | [fault_recover/vllm_rollout/vllm_async_server.py:71-75]() |
| `vllm_config` in `init_app_state` | Config-based initialization | [fault_recover/vllm_rollout/vllm_async_server.py:78-83]() |

This dynamic inspection ensures compatibility across different vLLM v1 versions without requiring code changes.

#### Engine Cleanup

The `clear_engine()` method at [fault_recover/vllm_rollout/vllm_async_server.py:90-91]() provides graceful shutdown by calling `self.engine.shutdown()`, ensuring proper cleanup of CUDA contexts and communication groups.

**Sources:** [fault_recover/vllm_rollout/vllm_async_server.py:39-92]()

## External Backend Integration: NVIDIA Dynamo

The `verl-recipe` repository supports plugging in [NVIDIA Dynamo](https://github.com/ai-dynamo/dynamo) as a high-performance **async rollout backend** [dynamo/README.md:1-8]().

### Dynamo Architecture

Dynamo replaces the standard vLLM rollout server with a disaggregated frontend/worker topology. A single Ray actor per node (`DynamoHttpServer`) supervises the Dynamo stack [dynamo/README.md:17-22]().

```mermaid
graph LR
    subgraph "verl trainer (colocated)"
        Adapter["ServerAdapter<br/>(per-rank)"]
    end

    subgraph "DynamoHttpServer (Ray Actor, 1/node)"
        Frontend["dynamo.frontend"]
        Router["KV-aware Router"]
        Workers["dynamo.vllm x N<br/>(one/DP shard)"]
        Discovery["etcd + nats-server"]
    end

    Adapter -- "HTTP Chat/Completions" --> Frontend
    Frontend --> Router
    Router --> Workers
    Discovery -. "Service Discovery" .-> Frontend
    Discovery -. "Messaging" .-> Workers
    Adapter -- "ZMQ Control RPC" --> Workers
```

**Diagram: NVIDIA Dynamo Rollout Architecture**

### Key Features of Dynamo Integration
- **KV-aware Routing**: The router increases prefix-cache hit rates across rollout steps [dynamo/README.md:10-12]().
- **Hybrid Engine Mode**: Trainer workers and `dynamo.vllm` workers share GPUs via colocated CUDA-IPC [dynamo/README.md:12-13]().
- **ThunderAgent**: Binds all turns in one agent-loop run to a single Dynamo program/session [dynamo/dynamo_agent_loop.py:59-70]().
- **Registration**: Dynamo is registered via `VERL_USE_EXTERNAL_MODULES` in `RolloutReplicaRegistry` [dynamo/register.py:1-19]().

**Sources:** [dynamo/README.md:1-58](), [dynamo/dynamo_agent_loop.py:40-105](), [dynamo/register.py:1-19]()

## Parallelism Strategies

The system supports three types of parallelism for generation workloads, configured through the `RolloutConfig`:

### Parallelism Configuration

| Parameter | Config Field | Description | Typical Values |
|-----------|--------------|-------------|----------------|
| **Tensor Parallel** | `gen_tp` | Number of GPUs to split model layers across | 1, 2, 4, 8 |
| **Data Parallel** | `gen_dp` | Number of independent replicas for throughput | 1, 2, 4, 8 |
| **Expert Parallel** | `gen_ep` | Number of GPUs to distribute MoE experts across | 1, 2, 4, 8 |

The total number of GPUs required is: `gen_dp × gen_tp × gen_ep`.

### Parallelism Trade-offs

- **Tensor Parallel (gen_tp)**: Enables large models (e.g., 70B+) that don't fit on a single GPU by sharding layers.
- **Data Parallel (gen_dp)**: Linear scaling of throughput by using independent replicas.
- **Expert Parallel (gen_ep)**: Efficiently scales MoE models (e.g., DeepSeekMoE) by sharding experts across GPUs.

The `data_parallel_master_port` is set at [fault_recover/vllm_rollout/vllm_async_server.py:52]() to coordinate communication across data parallel replicas.

**Sources:** [fault_recover/vllm_rollout/vllm_async_server.py:46-88](), [nemo_gym/submit_math.sh:128-135]()

## Integration with Fault Recovery

The vLLM Rollout System integrates tightly with the fault recovery infrastructure to enable resumption from token-level checkpoints.

### Recovery Capabilities

The token-level tracking enables:
1. **Resumption without regeneration**: Recovery resumes from the last tracked token point rather than starting over.
2. **Request-level granularity**: Individual requests are tracked independently.
3. **Checkpoint consistency**: The `finished` flag at [fault_recover/async_llm.py:37]() ensures complete requests are saved properly.

### Non-blocking Design
The queue integration uses `await q.put.remote()` [fault_recover/async_llm.py:38](), which is non-blocking, ensuring that token reporting does not slow down generation.

**Sources:** [fault_recover/async_llm.py:12-84](), [fault_recover/vllm_rollout/vllm_async_server.py:1-105]()

## Agentic and Multi-Turn Rollouts

For complex agentic tasks, the rollout system supports multi-turn loops.

### NeMo Gym Integration
`NeMoGymAgentLoopManager` standardizes generation behind an OpenAI-compatible API and tracks token IDs to prevent retokenization mismatches [nemo_gym/README.rst:161-163]().

- **Retokenization Patch**: `patch_serving_chat_for_nemo_gym` patches vLLM's `OpenAIServingChat` to ensure prompt prefixes are handled correctly during multi-turn trajectories [nemo_gym/server_patch.py:121-129]().
- **Thread Safety**: `patch_hermes_tool_parser_thread_safety` caches tokenizer results to prevent race conditions in concurrent tool-use parsing [nemo_gym/server_patch.py:131-138]().

**Sources:** [nemo_gym/README.rst:136-170](), [nemo_gym/server_patch.py:1-180]()

## Device Monitoring

The fault recovery system includes device monitoring capabilities through the `AsyncFaultRecoverActorRolloutRefWorker` class [fault_recover/megatron_workers.py:1-22]().

### Monitoring Methods

| Method | Return Value | Purpose |
|--------|--------------|---------|
| `get_device_name()` | Device type string | Identify hardware backend (CUDA/NPU) |
| `get_pid()` | Process ID | Track worker processes |
| `get_node_pids()` | Tuple (node_id, pid) | Map processes to Ray nodes |

These methods are broadcast to all workers using `@register(dispatch_mode=Dispatch.ONE_TO_ALL)` [fault_recover/megatron_workers.py:7-22]().

**Sources:** [fault_recover/megatron_workers.py:1-22]()

---

# Page: Memory Optimizations

# Memory Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)

</details>



This document details the memory optimization techniques available in `verl-recipe` for training large language models. These optimizations are critical for fitting models into limited GPU/NPU memory and achieving efficient training at scale. The techniques covered include gradient checkpointing, parameter/optimizer offloading, padding removal, dynamic batching, and token budget management.

For information about model parallelism strategies (FSDP, Megatron, sequence parallel), see [Model Parallelism Strategies](#4.2). For hardware-specific optimizations like Flash-RL quantization, see [Hardware-Specific Features](#6).

## Overview

Memory optimizations in `verl-recipe` address two primary constraints:

1.  **Training-time memory** for actor, critic, and reference models during gradient computation.
2.  **Generation-time memory** for vLLM rollout workers during sequence generation.

The system provides both automatic and manual memory management strategies that can be composed together. Memory optimizations are configured per-component (actor, critic, reference, rollout) through Hydra configuration files and can be overridden in shell scripts.

### Optimization Landscape

"Training Memory (Actor/Critic/Ref)"
- GradCkpt ["Gradient Checkpointing"]
- ParamOffload ["Parameter Offload"]
- OptimOffload ["Optimizer Offload"]
- RemovePad ["Remove Padding"]
- DynBatch ["Dynamic Batching"]
- TokenBudget ["Token Budgets"]

"Generation Memory (vLLM Rollout)"
- MemUtil ["GPU Memory Utilization"]
- ChunkedPrefill ["Chunked Prefill"]
- RolloutTokenBudget ["Rollout Token Budget"]

"Sequence Length Handling"
- SeqPar ["Ulysses Sequence Parallel"]

GradCkpt -- "reduces" --> ActivationMemory ["Activation Memory"]
ParamOffload -- "moves" --> CPUMemory ["CPU/Host Memory"]
OptimOffload -- "moves" --> CPUMemory
RemovePad -- "eliminates" --> WastedMemory ["Wasted Memory"]
DynBatch -- "optimizes" --> BatchMemory ["Batch Memory"]
TokenBudget -- "limits" --> BatchMemory

MemUtil -- "reserves" --> KVCache ["KV Cache Space"]
ChunkedPrefill -- "reduces" --> PrefillMemory ["Prefill Memory Spikes"]
RolloutTokenBudget -- "limits" --> BatchMemory

SeqPar -- "distributes" --> LongSequences ["Long Sequences Across GPUs"]

**Sources:** [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:62-136](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:61-137]()

## Gradient Checkpointing

Gradient checkpointing (activation checkpointing) trades computation for memory by discarding intermediate activations during the forward pass and recomputing them during the backward pass.

### Implementation
Gradient checkpointing is enabled through the `enable_gradient_checkpointing` parameter. In `verl-recipe`, this typically wraps transformer layers to avoid storing all intermediate activations [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:102]().

### Configuration
| Parameter | Location | Default | Description |
| :--- | :--- | :--- | :--- |
| `enable_gradient_checkpointing` | `actor_rollout_ref.model` | `False` | Enable activation checkpointing for model |

**Example Shell Override:**
```bash
actor_rollout_ref.model.enable_gradient_checkpointing=True
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:102](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:100](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:102]()

## Parameter and Optimizer Offloading

FSDP and FSDP2 backends support offloading parameters and optimizer states to CPU/host memory. This is critical when GPU memory is constrained by large model weights or optimizer states (e.g., Adam states).

### Offloading in Model Lifecycle
In the `verl-tinker` backend, the `ModelLifecycle` class manages a sleep/wake state machine to move weights between GPU and CPU when colocating training and rollout [verl_tinker/src/verl_tinker/backends/colocated.py:53-54](). The `to_actor` and `to_ref` methods are used to dispatch these memory movements [verl_tinker/src/verl_tinker/backends/colocated.py:59-67]().

### Configuration
| Parameter | Component | Description |
| :--- | :--- | :--- |
| `param_offload` | `fsdp_config` | Offload parameters to CPU |
| `optimizer_offload` | `fsdp_config` | Offload optimizer states to CPU |

**Example Strategy for 30B+ Models:**
```bash
# Aggressive offloading for large models
actor_rollout_ref.actor.fsdp_config.param_offload=False
actor_rollout_ref.actor.fsdp_config.optimizer_offload=True
actor_rollout_ref.ref.fsdp_config.param_offload=True
```

**Sources:** [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:105-108](), [verl_tinker/src/verl_tinker/backends/colocated.py:58-82](), [dapo/run_dapo_qwen2.5_32b_npu.sh:103-104]()

## Remove Padding

The `use_remove_padding` optimization eliminates wasted computation and memory on padding tokens by using packed sequences. This is particularly effective for RL workloads where response lengths vary significantly.

### Implementation
When `actor_rollout_ref.model.use_remove_padding=True` is set, the engine uses efficient kernels to process only non-padding tokens [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:94]().

### Natural Language to Code Entity Space: Padding Removal
"Padding Removal System"
- RemovePaddingConfig ["actor_rollout_ref.model.use_remove_padding"]
- TrainerScript ["recipe.dapo.main_dapo"]
- ShellConfig ["run_dapo_qwen2.5_32b_npu.sh"]

RemovePaddingConfig -- "configured in" --> ShellConfig
ShellConfig -- "passed to" --> TrainerScript
TrainerScript -- "enables kernels in" --> FSDPBackend ["FSDP/Megatron Backend"]

**Sources:** [dapo/run_dapo_qwen2.5_32b_npu.sh:86](), [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:94]()

## Dynamic Batching and Token Budgets

Dynamic batching (`use_dynamic_bsz`) adjusts micro-batch sizes based on total token count rather than sequence count. This prevents OOMs when a batch contains several long-tail sequences.

### Token Budgeting
The budget is typically calculated based on the maximum prompt and response lengths, distributed across the sequence parallel size [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:63-64]().

**Calculation Example:**
```bash
max_prompt_length=1024
max_response_length=2048
sp_size=4
# Token budget per GPU
actor_ppo_max_token_len=$(((max_prompt_length + max_response_length) / sp_size))
```

### Configuration
| Parameter | Component | Description |
| :--- | :--- | :--- |
| `use_dynamic_bsz` | `actor` | Enable token-based batching for actor |
| `ppo_max_token_len_per_gpu` | `actor` | Max tokens allowed per GPU micro-batch |
| `log_prob_use_dynamic_bsz` | `ref/rollout` | Enable for log-probability computation |

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:63-66](), [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh:54-56](), [dapo/run_dapo_qwen2.5_32b_npu.sh:53-55]()

## vLLM Rollout Optimizations

Rollout memory is managed by vLLM replicas, which share GPU resources with the training actors in colocated deployments [verl_tinker/src/verl_tinker/backends/colocated.py:15-21]().

### Key Optimizations
1.  **GPU Memory Utilization:** `gpu_memory_utilization` controls the fraction of GPU memory reserved for the KV cache [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:115]().
2.  **Chunked Prefill:** `enable_chunked_prefill` splits long prompt processing to avoid memory spikes [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:117]().
3.  **Expert Parallelism:** For MoE models, `expert_parallel_size` shards experts across GPUs to fit large weights [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:126]().

### Code Entity Space: vLLM Colocation
"vLLM Memory Management"
- ColocatedBackend ["verl_tinker.backends.colocated.ColocatedBackend"]
- ModelLifecycle ["verl_tinker.backends.model_lifecycle.ModelLifecycle"]
- RolloutReplica ["verl.workers.rollout.replica.RolloutReplica"]
- GPUMemoryUtil ["gpu_memory_utilization"]

ColocatedBackend -- "manages" --> ModelLifecycle
ModelLifecycle -- "triggers" --> GPUMemoryUtil
ColocatedBackend -- "initializes" --> RolloutReplica
RolloutReplica -- "configures" --> vLLMEngine ["vLLM Engine"]

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:91-108](), [verl_tinker/src/verl_tinker/backends/colocated.py:143-151](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:115-126]()

---

# Page: Async Training Pipelines

# Async Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/README.md](async_flow/README.md)
- [async_flow/REQUIRED_VERL.txt](async_flow/REQUIRED_VERL.txt)
- [async_flow/agent_loop/__init__.py](async_flow/agent_loop/__init__.py)
- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/docs/architecture.md](async_flow/docs/architecture.md)
- [async_flow/docs/checkpoint_engine.md](async_flow/docs/checkpoint_engine.md)
- [async_flow/docs/images/032570be-6ba3-4625-b23c-8477624b6e55.png](async_flow/docs/images/032570be-6ba3-4625-b23c-8477624b6e55.png)
- [async_flow/docs/images/13f18a70-1ed9-4a6b-9dbb-f760b57a3d99.png](async_flow/docs/images/13f18a70-1ed9-4a6b-9dbb-f760b57a3d99.png)
- [async_flow/docs/images/ckpt_engine_arch.png](async_flow/docs/images/ckpt_engine_arch.png)
- [async_flow/docs/images/ckpt_engine_transfer_flow.png](async_flow/docs/images/ckpt_engine_transfer_flow.png)
- [async_flow/run_async_grpo_qwen3_30b_gsm8k_local.sh](async_flow/run_async_grpo_qwen3_30b_gsm8k_local.sh)
- [async_flow/run_async_grpo_qwen7b_gsm8k_weight_cache_h2d_staleness0.sh](async_flow/run_async_grpo_qwen7b_gsm8k_weight_cache_h2d_staleness0.sh)
- [async_flow/run_ray_cluster.sh](async_flow/run_ray_cluster.sh)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [reward_queue/README.md](reward_queue/README.md)
- [reward_queue/REQUIRED_VERL.txt](reward_queue/REQUIRED_VERL.txt)
- [reward_queue/__init__.py](reward_queue/__init__.py)
- [reward_queue/agent_loop/agent_loop.py](reward_queue/agent_loop/agent_loop.py)
- [reward_queue/config/fully_async.yaml](reward_queue/config/fully_async.yaml)
- [reward_queue/images/reward_queue_architecture.png](reward_queue/images/reward_queue_architecture.png)
- [reward_queue/images/trainer_idle_ratio.png](reward_queue/images/trainer_idle_ratio.png)
- [reward_queue/main.py](reward_queue/main.py)
- [reward_queue/reward_queue.py](reward_queue/reward_queue.py)
- [reward_queue/rollouter.py](reward_queue/rollouter.py)
- [reward_queue/train_async.sh](reward_queue/train_async.sh)
- [reward_queue/trainer.py](reward_queue/trainer.py)

</details>



The `verl-recipe` repository provides advanced asynchronous training pipelines that decouple computational stages to maximize GPU utilization. In standard RLHF, inference (rollout) and training are often sequential, leading to "bubbles" where the trainer waits for samples or the rollouter waits for updated parameters. The async recipes in this repository address these bottlenecks through decoupled queues, concurrent reward computation, and fine-grained staleness control.

## Overview of Async Architectures

Two primary asynchronous approaches are implemented:
1.  **AsyncFlow**: Focuses on decoupling the rollout engine from the training engine using a `TransferQueue` and a `CheckpointEngine` for weight synchronization.
2.  **Reward Queue**: Focuses on decoupling response generation from reward computation, allowing expensive scoring (e.g., LLM-as-a-judge) to run concurrently with inference [reward_queue/README.md:24-33]().

### System Architecture: Code Entity Mapping

The following diagram maps the high-level asynchronous concepts to the specific Python classes and Ray actors implemented in the `reward_queue` recipe.

**Entity Mapping: Reward Queue Pipeline**
```mermaid
graph TD
    subgraph "Rollout Actor Space"
        R["Rollouter (rollouter.py)"]
        ALM["AsyncAgentLoopManager"]
        SA["SampleAggregator"]
    end

    subgraph "Queue Space (Ray Actors)"
        RQ["RewardQueue (reward_queue.py)"]
        MQ["MessageQueue (verl.experimental)"]
    end

    subgraph "Worker Space"
        RW["RewardLoopWorker"]
    end

    subgraph "Training Actor Space"
        T["Trainer (trainer.py)"]
    end

    R -->|dispatches| ALM
    ALM -->|produces SubRewardDataItem| RQ
    RQ -->|consumed by| R
    R -->|submits scoring| RW
    RW -->|returns scores| SA
    SA -->|finalizes RolloutSample| MQ
    MQ -->|consumed by| T
```
**Sources:** [reward_queue/rollouter.py:72-85](), [reward_queue/reward_queue.py:24-30](), [reward_queue/utils.py:26-26](), [reward_queue/README.md:51-57]().

---

## Reward Queue: Decoupling Scoring from Inference

The `reward_queue` recipe addresses the bottleneck where GPUs sit idle during slow reward computation (e.g., network latency from external APIs or complex local scoring) [reward_queue/README.md:22-22]().

### Core Implementation
*   **`RewardQueue`**: A Ray actor-based async queue (`MessageQueue.options(name="RewardQueue").remote(...)`) that acts as a buffer between generation and scoring [reward_queue/reward_queue.py:24-26]().
*   **`SubRewardDataItem`**: The data structure used to pass individual responses through the queue, containing inference timing metadata [reward_queue/README.md:54-54]().
*   **`SampleAggregator`**: A utility in `rollouter.py` that collects scored sub-items and reassembles them into a complete batch once all responses for a specific prompt are ready [reward_queue/rollouter.py:85-86](), [reward_queue/README.md:93-94]().

### Execution Flow
1.  **Inference**: The `Rollouter` launches async generations via `generate_single_for_reward_queue()` and immediately puts the result into the `RewardQueue` [reward_queue/README.md:78-81]().
2.  **Concurrent Scoring**: A dedicated `_reward_consumer_worker()` in the rollouter pulls from the queue and distributes tasks to a pool of `reward_loop_workers` [reward_queue/rollouter.py:143-144](), [reward_queue/README.md:85-89]().
3.  **Backpressure**: The system monitors `max_concurrent_rewards` to prevent resource exhaustion [reward_queue/README.md:89-89]().

**Sources:** [reward_queue/reward_queue.py:24-30](), [reward_queue/rollouter.py:52-64](), [reward_queue/README.md:68-103]().

---

## AsyncFlow and Staleness Control

The `async_flow` recipes implement a fully asynchronous policy where the Trainer and Rollouter run as independent loops. This introduces the concept of **Staleness**, where the rollouter may be generating samples using an older version of the model weights than the current training step.

### Key Mechanisms
*   **`trigger_parameter_sync_step`**: Controls how often the rollouter synchronizes its weights with the trainer. One "step" corresponds to the trainer consuming a batch of samples [reward_queue/config/fully_async.yaml:14-16]().
*   **`staleness_threshold`**: Defines the maximum allowed difference between the model version used for rollout and the version used for training. If the threshold is exceeded, the pipeline may pause to allow weights to catch up [reward_queue/config/fully_async.yaml:11-12]().
*   **`partial_rollout`**: A mechanism to resume generation when a rollout is interrupted by a parameter sync, making the interruption invisible to the `AgentLoop` [reward_queue/config/fully_async.yaml:21-23]().

### Data Flow: Weight Sync and Sample Transfer
The `CheckpointEngine` (often using the `nccl` backend) handles the high-speed transfer of weights from the Training workers to the Rollout workers [reward_queue/config/fully_async.yaml:59-60]().

**Entity Mapping: Async Weight & Data Flow**
```mermaid
sequenceDiagram
    participant T as Trainer (Trainer Actor)
    participant MQ as MessageQueue (Sample Buffer)
    participant R as Rollouter (Rollout Actor)
    participant CE as CheckpointEngine (NCCL/ZMQ)

    Note over R, T: Parallel Execution
    R->>MQ: push(RolloutSample)
    T->>MQ: get_sample()
    Note right of T: Training Step
    T->>CE: broadcast_weights(new_params)
    CE-->>R: update_weights()
    Note left of R: Rollout Step (Staleness N+1)
```
**Sources:** [reward_queue/trainer.py:56-73](), [reward_queue/rollouter.py:103-109](), [reward_queue/config/fully_async.yaml:9-27]().

---

## Configuration and Usage

Asynchronous pipelines are enabled via Hydra configurations. The `fully_async.yaml` file provides the baseline for these recipes.

### Configuration Parameters
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `async_training.enable_reward_queue` | `false` | Enables the decoupled scoring queue [reward_queue/config/fully_async.yaml:29](). |
| `async_training.staleness_threshold` | `0.1` | Max allowed sample staleness [reward_queue/config/fully_async.yaml:12](). |
| `async_training.require_batches` | `1` | Number of mini-batches the trainer pulls at once [reward_queue/config/fully_async.yaml:19](). |
| `actor_rollout_ref.rollout.n` | `4` | Number of responses per prompt (critical for GRPO) [reward_queue/config/fully_async.yaml:44](). |

### Example Execution
To run a GRPO training session with the reward queue enabled:
```bash
python -m recipe.reward_queue.main \
    --config-name='fully_async' \
    async_training.enable_reward_queue=true \
    async_training.staleness_threshold=0.3 \
    async_training.trigger_parameter_sync_step=2
```
**Sources:** [reward_queue/train_async.sh:32-63](), [reward_queue/config/fully_async.yaml:9-32]().

## Monitoring and Metrics

The async trainer tracks specific metrics to help tune the pipeline efficiency:
*   **`fully_async/total_wait_time`**: The time the trainer spent waiting for the `MessageQueue` to provide enough samples [reward_queue/trainer.py:120-120]().
*   **`reward_queue/total_produced/consumed`**: Counters for items moving through the reward queue [reward_queue/README.md:163-164]().
*   **`inference_duration`**: Precise timing for the generation phase, captured in `AgentLoopWorkerForRewardQueue` [reward_queue/agent_loop/agent_loop.py:85-85]().

**Sources:** [reward_queue/trainer.py:120-121](), [reward_queue/agent_loop/agent_loop.py:83-87](), [reward_queue/README.md:158-165]().

---

# Page: Training Algorithms

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)

</details>



This page provides an overview of the reinforcement learning training algorithms supported by `verl-recipe`. It compares their reward computation strategies, advantage estimation methods, and use cases. For implementation details of each algorithm, see the child pages: [PPO Training](#5.1), [PRIME Training](#5.2), [DAPO Training](#5.3), [GRPO and Variant Algorithms](#5.4), and [Algorithm Comparison](#5.5).

For information about the fault recovery infrastructure that wraps these algorithms, see [Fault Recovery System](#3). For details about the distributed training infrastructure (Ray, FSDP, Megatron), see [Training Infrastructure](#4).

## Supported Algorithms

`verl-recipe` implements a diverse set of RL training algorithms, primarily based on policy gradient methods but differing in reward modeling, advantage estimation, and filtering strategies:

| Algorithm | Full Name | Primary Use Case | Key Feature |
|-----------|-----------|------------------|-------------|
| **PPO** | Proximal Policy Optimization | General-purpose RLHF | Actor-critic framework with stable clipping |
| **PRIME** | Policy optimization with Reward model In the MiddlE | Reasoning tasks | Trainable reward model with token-level scoring |
| **DAPO** | Data-Augmented Policy Optimization | Visual reasoning | Response filtering and accuracy-based selection |
| **GRPO** | Group Relative Policy Optimization | Mathematical reasoning | Advantage estimation relative to group mean |

Sources: [dapo/main_dapo.py:14-17](), [prime/prime_ray_trainer.py:15-17](), [prime/config/prime_trainer.yaml:64-65]()

## Common Training Pipeline

All algorithms share a common training pipeline structure, differing primarily in the **reward computation** and **advantage estimation** phases. The following diagram illustrates this shared flow:

```mermaid
graph TB
    DataLoader["DataLoader<br/>create_rl_dataset()"]
    
    Generation["Sequence Generation<br/>async_rollout_manager.generate_sequences()"]
    
    RewardBranch{"Reward<br/>Computation<br/>(Algorithm-Specific)"}
    
    PPO_Reward["PPO Path<br/>extract_reward()<br/>- Fixed reward function"]
    
    PRIME_Reward["PRIME Path<br/>DataParallelPRIMERewardModel<br/>- Trainable RM<br/>- Token-level log-probs"]
    
    DAPO_Reward["DAPO Path<br/>DAPORewardManager<br/>- Accuracy filtering<br/>- Overlong buffer penalty"]
    
    RefLogProb["Reference Policy<br/>_compute_ref_log_prob()<br/>- KL divergence computation"]
    
    Advantage["Advantage Estimation<br/>compute_advantage()<br/>- GRPO/RLOO/GAE/ReMax"]
    
    ActorUpdate["Actor Update<br/>actor_rollout_wg.update_actor()<br/>- PPO clipping loss"]
    
    Checkpoint["Checkpoint & Validation<br/>_save_checkpoint()<br/>_validate()"]
    
    DataLoader --> Generation
    Generation --> RewardBranch
    
    RewardBranch -->|"PPO"| PPO_Reward
    RewardBranch -->|"PRIME"| PRIME_Reward
    RewardBranch -->|"DAPO"| DAPO_Reward
    
    PPO_Reward --> RefLogProb
    PRIME_Reward --> RefLogProb
    DAPO_Reward --> RefLogProb
    
    RefLogProb --> Advantage
    Advantage --> ActorUpdate
    ActorUpdate --> Checkpoint
    Checkpoint --> DataLoader
```

**Diagram: Shared Training Pipeline Across Algorithms**

The training loop executes the following phases:

1.  **Data Loading**: Prompts are loaded and batched using `create_rl_dataset` [dapo/main_dapo.py:77-84]().
2.  **Sequence Generation**: The `async_rollout_manager` generates responses, often with $N$ samples per prompt [dapo/dapo_ray_trainer.py:164-168]().
3.  **Reward Computation**: Algorithm-specific reward calculation (e.g., token-level for PRIME, filtered for DAPO).
4.  **Reference Policy**: `_compute_ref_log_prob` computes reference log probabilities for KL penalty [dapo/dapo_ray_trainer.py:75-78]().
5.  **Advantage Estimation**: `compute_advantage` calculates advantages using the configured estimator like RLOO [prime/prime_ray_trainer.py:43-57]().
6.  **Actor Update**: The actor model is updated using the computed advantages and PPO loss.
7.  **Checkpoint**: Periodic validation and model saving via `_save_checkpoint` [dapo/dapo_ray_trainer.py:104-105]().

Sources: [dapo/dapo_ray_trainer.py:81-175](), [prime/prime_ray_trainer.py:376-563]()

## Code Entry Points and Trainer Classes

The following diagram maps algorithm names to their concrete code implementations:

```mermaid
graph LR
    subgraph "Main Entry Points"
        PPO_Main["PPO<br/>verl.trainer.main_ppo<br/>run_ppo()"]
        PRIME_Main["PRIME<br/>prime.main_prime<br/>main()"]
        DAPO_Main["DAPO<br/>dapo.main_dapo<br/>main()"]
    end
    
    subgraph "Trainer Classes"
        PPO_Trainer["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer"]
        PRIME_Trainer["RayPRIMETrainer<br/>prime.prime_ray_trainer.RayPRIMETrainer"]
        DAPO_Trainer["RayDAPOTrainer<br/>dapo.dapo_ray_trainer.RayDAPOTrainer"]
    end
    
    subgraph "Reward Components"
        PPO_Reward["RewardManager<br/>verl.trainer.ppo.reward"]
        PRIME_Reward["PRIMERewardModelWorker<br/>prime.prime_fsdp_workers<br/>DataParallelPRIMERewardModel<br/>prime.prime_dp_rm"]
        DAPO_Reward["DAPORewardManager<br/>dapo.dapo_reward_function"]
    end
    
    subgraph "Configuration Files"
        PPO_Config["ppo_trainer.yaml"]
        PRIME_Config["prime_trainer.yaml<br/>prime/config/"]
        DAPO_Config["dapo_trainer.yaml<br/>dapo/config/"]
    end
    
    PPO_Main --> PPO_Trainer
    PRIME_Main --> PRIME_Trainer
    DAPO_Main --> DAPO_Trainer
    
    PPO_Trainer --> PPO_Reward
    PRIME_Trainer --> PRIME_Reward
    DAPO_Trainer --> DAPO_Reward
    
    PPO_Main -.uses.-> PPO_Config
    PRIME_Main -.uses.-> PRIME_Config
    DAPO_Main -.uses.-> DAPO_Config
```

**Diagram: Algorithm Implementation Mapping**

### Main Entry Points

All algorithms use Hydra for configuration management and Ray for distributed execution:

*   **DAPO**: `dapo/main_dapo.py` defines `DAPOTaskRunner` which uses `RayDAPOTrainer` [dapo/main_dapo.py:38-98]().
*   **PRIME**: `prime/main_prime.py` uses `RayPRIMETrainer` and supports a trainable reward model [prime/prime_ray_trainer.py:148-177]().

### Trainer Instantiation

The training logic is encapsulated in `TaskRunner` subclasses that initialize specific trainers:

*   **DAPO**: `DAPOTaskRunner` replaces the standard PPO trainer with `RayDAPOTrainer` [dapo/main_dapo.py:96-109]().
*   **PRIME**: `RayPRIMETrainer` extends `RayPPOTrainer` and typically sets `self.use_critic = False` [prime/prime_ray_trainer.py:179]().

Sources: [dapo/main_dapo.py:38-113](), [prime/prime_ray_trainer.py:148-180]()

## Advantage Estimators

Algorithms support multiple advantage estimation methods, configured via `algorithm.adv_estimator`:

| Estimator | Description | Primary Usage |
|-----------|-------------|---------------|
| **RLOO** | REINFORCE Leave-One-Out | PRIME, PPO |
| **GRPO** | Group Relative Policy Optimization | DAPO, GRPO Variants |
| **GAE** | Generalized Advantage Estimation | PPO (requires Critic) |
| **ReMax** | Response Maximization baseline | PRIME variant |

PRIME's RLOO implementation calculates advantages and returns using response masks and the number of samples $N$ [prime/prime_ray_trainer.py:43-57]().

Sources: [prime/prime_ray_trainer.py:43-57](), [dapo/dapo_ray_trainer.py:169-170]()

## Algorithm-Specific Reward Computation

The primary difference between algorithms lies in how rewards are computed and processed:

| Feature | PPO | PRIME | DAPO |
|-----------|-----|-------|------|
| **Reward Manager** | `default` | `prime` [prime/config/prime_trainer.yaml:62]() | `dapo` [dapo/config/dapo_trainer.yaml:14]() |
| **Granularity** | Sequence-level | Token-level [prime/config/prime_trainer.yaml:59]() | Sequence-level |
| **RM Training** | Fixed RM | Trainable RM (DPO loss) | Fixed RM |
| **Filtering** | None | Accuracy filter [prime/config/prime_trainer.yaml:12]() | Group filtering [dapo/config/dapo_trainer.yaml:24]() |

### PRIME Reward Modeling
PRIME utilizes a `DataParallelPRIMERewardModel` that can compute log-probabilities for both the reward model and a reference model to calculate DPO-style losses [prime/prime_dp_rm.py:38-43](). It supports both sequence-level and token-level granularity [prime/config/prime_trainer.yaml:59]().

### DAPO Reward Filtering
DAPO introduces `filter_groups` configuration to select responses based on metrics like accuracy or sequence reward [dapo/config/dapo_trainer.yaml:24-29](). It also supports an `overlong_buffer_cfg` to penalize responses exceeding a specific length [dapo/config/dapo_trainer.yaml:16-21]().

Sources: [prime/config/prime_trainer.yaml:57-65](), [dapo/config/dapo_trainer.yaml:12-29](), [prime/prime_dp_rm.py:38-50]()

## Configuration Hierarchy

All algorithm configurations extend the base PPO configuration using Hydra's `defaults` mechanism:

```yaml
# dapo/config/dapo_trainer.yaml
defaults:
  - ppo_trainer
  - _self_

reward:
  reward_manager:
    name: dapo
```

PRIME similarly overrides PPO defaults to enable its specific reward manager and advantage estimator [prime/config/prime_trainer.yaml:7-65]().

Sources: [dapo/config/dapo_trainer.yaml:5-14](), [prime/config/prime_trainer.yaml:7-10]()

## Detailed Algorithm Pages

For further technical details, please refer to the specific algorithm pages:

*   [PPO Training](#5.1) — Explain the base PPO implementation: actor/critic/ref models, advantage estimation, PPO clipping.
*   [PRIME Training](#5.2) — Detail PRIME algorithm with trainable reward model: DPO loss variants, token-level scoring, reward normalization.
*   [DAPO Training](#5.3) — Explain DAPO-specific features: response filtering, overlong buffer penalties, accuracy-based selection.
*   [GRPO and Variant Algorithms](#5.4) — Cover GRPO and its research variants (GVPO, FlowRL, FAPO, etc.).
*   [Algorithm Comparison](#5.5) — Compare PPO, PRIME, DAPO, and GRPO on key dimensions like computational cost and reward computation.

---

# Page: PPO Training

# PPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



## Purpose and Scope

This page documents the PPO (Proximal Policy Optimization) training implementation in `verl-recipe`, which serves as the base training algorithm for reinforcement learning from human feedback (RLHF). PPO training coordinates multiple distributed worker groups (actor, critic, reference policy, reward model) to optimize a language model policy through iterative generation, reward computation, advantage estimation, and gradient-based updates.

For fault recovery integration, see [Fault Recovery System](#3). For algorithm-specific variants like PRIME (with trainable reward models) and DAPO (with response filtering), see [PRIME Training](#5.2) and [DAPO Training](#5.3). For training infrastructure (Ray orchestration, parallelism), see [Training Infrastructure](#4).

---

## Architecture Overview

The PPO training system consists of five main components coordinated by a central trainer:

```mermaid
graph TB
    subgraph "RayPPOTrainer/RayDAPOTrainer"
        Trainer["RayPPOTrainer / RayDAPOTrainer<br/>(Central Controller)"]
        FitLoop["fit() method<br/>Main training loop"]
        InitWorkers["init_workers()<br/>Worker initialization"]
    end
    
    subgraph "Worker Groups"
        ActorRollout["Actor Rollout Worker Group<br/>Role.ActorRollout / ActorRolloutRef<br/>- Policy model (π_θ)<br/>- Generation engine<br/>- Log probability computation"]
        Critic["Critic Worker Group<br/>Role.Critic<br/>- Value model (V)<br/>- State value estimation"]
        RefPolicy["Reference Policy Worker Group<br/>Role.RefPolicy<br/>- Reference model (π_ref)<br/>- KL divergence anchor"]
        RewardModel["Reward Model Worker Group<br/>Role.RewardModel<br/>- Discriminative RM<br/>- Token-level scoring"]
    end
    
    subgraph "Rollout Infrastructure"
        AsyncRolloutMgr["AsyncRolloutManager<br/>(AsyncActorRolloutRefWorker)<br/>- Async generation orchestration"]
        RolloutReplicas["Rollout Replicas<br/>(vLLM / SGLang)<br/>- Generation engine instances"]
    end
    
    subgraph "Support Systems"
        ResourcePoolMgr["ResourcePoolManager<br/>- GPU allocation<br/>- Worker placement"]
        CheckpointMgr["CheckpointManager<br/>- Model checkpointing<br/>- Weight synchronization"]
    end
    
    Trainer --> InitWorkers
    Trainer --> FitLoop
    
    InitWorkers --> ActorRollout
    InitWorkers --> Critic
    InitWorkers --> RefPolicy
    InitWorkers --> RewardModel
    InitWorkers --> AsyncRolloutMgr
    
    AsyncRolloutMgr --> RolloutReplicas
    RolloutReplicas --> ActorRollout
    
    InitWorkers --> ResourcePoolMgr
    InitWorkers --> CheckpointMgr
    
    FitLoop --> ActorRollout
    FitLoop --> Critic
    FitLoop --> RefPolicy
    FitLoop --> RewardModel
    FitLoop --> CheckpointMgr
```

**Sources:** [dapo/dapo_ray_trainer.py:45-138](), [dapo/main_dapo.py:38-112]()

---

## Worker Roles and Initialization

### Worker Role Enumeration

PPO training uses multiple worker groups, each with a specific role defined in the `Role` enum. The `BaseTaskRunner` manages the creation of these workers.

| Role | Implementation | Purpose |
|------|----------------|---------|
| `Role.ActorRollout` | `ActorRolloutRefWorker` or `AsyncActorRolloutRefWorker` | Policy model for generation and gradient computation. |
| `Role.Critic` | `CriticWorker` | Value function estimator. |
| `Role.RefPolicy` | Reference policy worker | KL divergence anchor. |
| `Role.RewardModel` | Reward model worker | Token-level reward scoring. |

### Initialization Flow

The `DAPOTaskRunner` (extending `BaseTaskRunner`) manages the setup of distributed resources:

```mermaid
sequenceDiagram
    participant TR as DAPOTaskRunner
    participant Trainer as RayDAPOTrainer
    participant RPM as ResourcePoolManager
    participant WG as WorkerGroups
    
    TR->>TR: add_actor_rollout_worker(config)
    TR->>TR: add_critic_worker(config)
    TR->>TR: add_reward_model_resource_pool(config)
    TR->>TR: add_ref_policy_worker(config, actor_rollout_cls)
    
    TR->>TR: init_resource_pool_mgr(config)
    
    TR->>Trainer: RayDAPOTrainer(config, tokenizer, role_worker_mapping, ...)
    
    TR->>Trainer: init_workers()
    
    Trainer->>Trainer: Build resource_pool_to_cls mapping
    
    loop For each resource pool
        Trainer->>WG: create_colocated_worker_cls(class_dict)
        Trainer->>WG: RayWorkerGroup(resource_pool, ray_cls_with_init)
    end
    
    Trainer->>Trainer: Create CheckpointManager
    Trainer->>Trainer: fit()
```

**Sources:** [dapo/main_dapo.py:52-111](), [dapo/dapo_ray_trainer.py:104-110]()

---

## Training Loop

### Main Training Flow

The `fit()` method in `RayDAPOTrainer` (inheriting from `RayPPOTrainer`) orchestrates the iterative optimization process:

```mermaid
graph TB
    Start["fit() method starts"]
    
    LoadCkpt["Load checkpoint<br/>_load_checkpoint()<br/>checkpoint_manager.update_weights()"]
    
    InitVal["Initial validation<br/>_validate() if val_before_train"]
    
    LoopStart["For epoch in range(total_epochs)"]
    BatchLoop["For batch_dict in train_dataloader"]
    
    PrepBatch["Prepare batch<br/>- DataProto.from_single_dict()<br/>- Repeat n times for rollout.n"]
    
    Generate["Generate sequences<br/>async_rollout_manager.generate_sequences()"]
    
    AdvEst{"Advantage Estimator?"}
    
    RemaxBaseline["REMAX: Generate baseline batch<br/>(do_sample=False)"]
    
    ComputeReward["Compute or extract reward<br/>_compute_or_extract_reward()"]
    
    ComputeOldLogProb["Compute old log probs<br/>_compute_old_log_prob(batch)"]
    
    ComputeRefLogProb["Compute ref log probs<br/>_compute_ref_log_prob(batch)"]
    
    ComputeValues["Compute values<br/>_compute_values(batch)"]
    
    ApplyKL["Apply KL penalty<br/>apply_kl_penalty(batch, kl_ctrl)"]
    
    ComputeAdv["Compute advantages<br/>compute_advantage(batch)<br/>(GAE / GRPO / RLOO / REMAX)"]
    
    UpdateCritic["Update critic<br/>_update_critic(batch)"]
    
    UpdateActor["Update actor<br/>_update_actor(batch)<br/>(PPO clipping loss)"]
    
    SaveCkpt["Save checkpoint<br/>_save_checkpoint()"]
    
    UpdateWeights["Update weights<br/>checkpoint_manager.update_weights()"]
    
    LogMetrics["Log metrics via Tracking"]
    
    Start --> LoadCkpt
    LoadCkpt --> InitVal
    InitVal --> LoopStart
    LoopStart --> BatchLoop
    BatchLoop --> PrepBatch
    PrepBatch --> Generate
    
    Generate --> AdvEst
    AdvEst -->|REMAX| RemaxBaseline
    RemaxBaseline --> ComputeReward
    AdvEst -->|Other| ComputeReward
    
    ComputeReward --> ComputeOldLogProb
    ComputeOldLogProb --> ComputeRefLogProb
    ComputeRefLogProb --> ComputeValues
    ComputeValues --> ApplyKL
    ApplyKL --> ComputeAdv
    
    ComputeAdv --> UpdateCritic
    UpdateCritic --> UpdateActor
    UpdateActor --> SaveCkpt
    SaveCkpt --> UpdateWeights
    UpdateWeights --> LogMetrics
    LogMetrics --> BatchLoop
```

**Sources:** [dapo/dapo_ray_trainer.py:81-180](), [dapo/dapo_ray_trainer.py:50-79]()

### Key Training Loop Components

#### 1. Batch Preparation and Generation
The batch is prepared by repeating the prompt `n` times to support multi-sample algorithms like GRPO or RLOO. Generation is offloaded to the `async_rollout_manager`.

```python
# Lines 152-168 in dapo/dapo_ray_trainer.py
new_batch: DataProto = DataProto.from_single_dict(batch_dict)
new_batch.meta_info["temperature"] = self.config.actor_rollout_ref.rollout.temperature
num_gen_batches += 1
gen_batch = self._get_gen_batch(new_batch)
gen_batch_output = gen_batch.repeat(
    repeat_times=self.config.actor_rollout_ref.rollout.n, interleave=True
)
# ...
gen_batch_output = self.async_rollout_manager.generate_sequences(gen_batch_output)
```

**Sources:** [dapo/dapo_ray_trainer.py:152-168]()

#### 2. KL Related Metrics and Log Probs
The `compute_kl_related_metrics` function handles the computation of log probabilities from the actor and the reference policy, as well as entropy calculation.

```python
# Lines 50-79 in dapo/dapo_ray_trainer.py
def compute_kl_related_metrics(self, batch: DataProto, metrics: dict, timing_raw: dict):
    batch.batch["response_mask"] = compute_response_mask(batch)
    # recompute old_log_probs
    old_log_prob, old_log_prob_mfu = self._compute_old_log_prob(batch)
    # ... compute entropy ...
    batch = batch.union(old_log_prob)
    if self.use_reference_policy:
        ref_log_prob = self._compute_ref_log_prob(batch)
        batch = batch.union(ref_log_prob)
    return batch
```

**Sources:** [dapo/dapo_ray_trainer.py:50-79]()

---

## Advantage Estimation

Advantage estimation determines how much better an action was compared to the average. `verl-recipe` supports several estimators via `compute_advantage`.

| Estimator | Code Identifier | Description |
|-----------|-----------------|-------------|
| **GAE** | `AdvantageEstimator.GAE` | Generalized Advantage Estimation. Requires a critic. |
| **GRPO** | `AdvantageEstimator.GRPO` | Group Relative Policy Optimization. Uses group-mean baseline. |
| **RLOO** | `AdvantageEstimator.RLOO` | REINFORCE Leave-One-Out. |
| **REMAX** | `AdvantageEstimator.REMAX` | Relative Maximum. Uses a greedy baseline generation. |

**Sources:** [dapo/dapo_ray_trainer.py:169-173](), [rep_exp/rep_exp_trainer.py:39]()

---

## PPO Clipping and Loss

The actor update optimizes the PPO clipped objective. The implementation uses `agg_loss` to combine token-level losses into a scalar.

**PPO Clipping Logic:**
- **Policy Loss**: Uses a clip ratio (typically 0.2) to prevent the policy from changing too drastically in one step.
- **Entropy Regularization**: Encourages exploration by adding an entropy term to the loss.
- **KL Penalty**: Constrains the policy to stay near the reference model.

**Configuration Example:**
```yaml
# rep_exp/config/_generated_ppo_trainer.yaml
actor_rollout_ref:
  actor:
    clip_ratio: 0.2
    entropy_coeff: 0
    policy_loss:
      loss_mode: vanilla
      ppo_kl_coef: 0.1
```

**Sources:** [rep_exp/config/_generated_ppo_trainer.yaml:53-77](), [dapo/dapo_ray_trainer.py:59-64]()

---

## Rollout Configuration

The generation behavior is controlled by the `RolloutConfig`.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `temperature` | 1.0 | Sampling temperature. |
| `n` | 1 | Number of responses per prompt. Set > 1 for GRPO/RLOO. |
| `gpu_memory_utilization` | 0.5 | Fraction of GPU memory for vLLM/SGLang KV cache. |
| `tensor_model_parallel_size` | 2 | TP size for the rollout engine. |
| `enable_prefix_caching` | True | Optimization for redundant prompt computation. |

**Sources:** [rep_exp/config/rollout/rollout.yaml:11-74]()

---

## Validation and Metrics

Validation involves generating responses on a hold-out set and evaluating them using the reward function.

**Validation Metrics:**
- `reward/pass@k/mean`: Success rate for generating correct answers.
- `actor/entropy`: Measure of policy diversity.
- `perf/mfu`: Model Flops Utilization for performance monitoring.

```python
# Lines 88-173 in rep_exp/rep_exp_trainer.py
def _validate(self):
    # ... batch preparation ...
    test_output_gen_batch_padded = self.async_rollout_manager.generate_sequences(test_gen_batch_padded)
    # ... evaluate using reward_function ...
    result = self.val_reward_fn(test_batch, return_dict=True)
    # ... process and return metrics ...
```

**Sources:** [rep_exp/rep_exp_trainer.py:88-173](), [dapo/dapo_ray_trainer.py:65-68]()

---

# Page: PRIME Training

# PRIME Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)

</details>



PRIME (Policy Regularization with Intelligent Model Exploration) is a reinforcement learning training algorithm that uses a **trainable reward model** to provide token-level rewards. Unlike standard PPO which uses fixed reward functions, PRIME jointly trains the policy (actor) and a reward model that is optimized using DPO-style losses to better align with task accuracy.

**Scope**: This page covers the PRIME algorithm implementation, including reward model training, token-level scoring, and RLOO advantage estimation. For general PPO training without a trainable reward model, see [5.1](). For response filtering strategies used in DAPO, see [5.3]().

---

## Algorithm Overview

PRIME extends the PPO framework by introducing a **learnable reward model** that is updated during training. The key innovation is computing token-level Q-values (difference between reward model log-probs and reference log-probs) and using these to derive rewards through Generalized Advantage Estimation (GAE).

### Key Differences from PPO

| Aspect | PPO | PRIME |
|--------|-----|-------|
| Reward Source | Fixed reward function | Trainable reward model |
| Reward Granularity | Sequence-level | Token-level or sequence-level |
| Models | Actor, Critic, Reference | Actor, Reward Model, Reference (no critic) |
| Advantage Estimation | GAE with critic | RLOO with token-level rewards |
| Model Updates | Actor + Critic | Actor + Reward Model |
| Loss Types | PPO clipping | PPO clipping + DPO variants |

**Sources**: [prime/prime_ray_trainer.py:148-178](), [prime/config/prime_trainer.yaml:1-77]()

---

## Architecture and Components

### PRIME Component Interaction
The diagram below maps the system names to the code entities responsible for data flow and algorithm logic.

```mermaid
graph TB
    subgraph "RayPRIMETrainer [prime/prime_ray_trainer.py]"
        Trainer["RayPRIMETrainer"]
        ComputeAdv["compute_advantage()<br/>RLOO estimator"]
        FilterDS["filter_and_downsample()<br/>Accuracy-based filtering"]
        ComputeReward["compute_reward()<br/>Forward + optional update"]
    end
    
    subgraph "PRIMERewardModelWorker [prime/prime_fsdp_workers.py]"
        RMWorker["PRIMERewardModelWorker<br/>FSDP worker"]
        InitModel["_build_reward_ref_model_optimizer()<br/>Build RM + Ref + Optimizer"]
        ComputeRM["compute_rm_score()<br/>Forward pass only"]
        UpdateRM["update_rm()<br/>DPO loss backward"]
    end
    
    subgraph "DataParallelPRIMERewardModel [prime/prime_dp_rm.py]"
        DPRM["DataParallelPRIMERewardModel"]
        ForwardMB["_forward_micro_batch()<br/>RM and Ref forward<br/>Q-value computation"]
        ComputeScore["compute_rm_score()<br/>Inference mode"]
        UpdateRMDP["update_rm()<br/>Training mode"]
        PrimeNorm["prime_norm()<br/>Batch normalization"]
    end
    
    subgraph "Core Algorithms [prime/prime_core_algos.py]"
        RLOO["compute_rloo_advantage_return()<br/>RLOO advantage estimation"]
        DPOLoss["compute_ce_dpo_loss_rm()<br/>compute_detach_dpo_loss_rm()"]
        DPOAcc["compute_dpo_accuracy()<br/>compute_dpo_abs_accuracy()"]
    end
    
    Trainer --> ComputeAdv
    Trainer --> FilterDS
    Trainer --> ComputeReward
    
    ComputeReward --> RMWorker
    RMWorker --> ComputeRM
    RMWorker --> UpdateRM
    
    ComputeRM --> DPRM
    UpdateRM --> DPRM
    DPRM --> ForwardMB
    DPRM --> ComputeScore
    DPRM --> UpdateRMDP
    DPRM --> PrimeNorm
    
    ComputeAdv --> RLOO
    UpdateRMDP --> DPOLoss
    ComputeScore --> DPOAcc
    UpdateRMDP --> DPOAcc
```

### Core Classes

**`RayPRIMETrainer`** - Main trainer class that orchestrates the training loop.
- Inherits from `RayPPOTrainer` but disables critic by setting `self.use_critic = False` [prime/prime_ray_trainer.py:179]().
- Implements `compute_reward()` method with configurable update modes [prime/prime_ray_trainer.py:337-374]().
- Handles response filtering and downsampling based on accuracy in `filter_and_downsample()` [prime/prime_ray_trainer.py:565-597]().
- Location: [prime/prime_ray_trainer.py:148-597]()

**`PRIMERewardModelWorker`** - FSDP worker for distributed reward model training.
- Manages reward model, reference model, and optimizer in `_build_reward_ref_model_optimizer()` [prime/prime_fsdp_workers.py:89-216]().
- Supports parameter and optimizer offloading [prime/prime_fsdp_workers.py:79-80]().
- Implements checkpointing and loading via `FSDPCheckpointManager` [prime/prime_fsdp_workers.py:356-381]().
- Location: [prime/prime_fsdp_workers.py:53-381]()

**`DataParallelPRIMERewardModel`** - Core reward model computation logic.
- Computes Q-values as difference between RM and reference log-probs [prime/prime_dp_rm.py:186-194]().
- Converts Q-values to token-level rewards using GAE logic [prime/prime_dp_rm.py:196-229]().
- Supports various DPO loss types like `ce` and `dpo` [prime/prime_dp_rm.py:33-35]().
- Location: [prime/prime_dp_rm.py:38-402]()

**Sources**: [prime/prime_ray_trainer.py:148-179](), [prime/prime_fsdp_workers.py:53-89](), [prime/prime_dp_rm.py:38-48]()

---

## Reward Model Training

PRIME's reward model is trained jointly with the policy using DPO-style contrastive losses. The reward model outputs token-level Q-values that represent the advantage of each token.

### Q-Value Computation

The reward model computes Q-values at the token level by comparing the trainable Reward Model log-probs against a frozen Reference Model.

```mermaid
graph LR
    Input["Input IDs<br/>(micro_batch)"]
    RM["reward_module<br/>(Forward)"]
    Ref["ref_module<br/>(Forward, no grad)"]
    RMLogProb["rm_log_labels<br/>(token-level)"]
    RefLogProb["ref_log_labels<br/>(token-level)"]
    QValue["q = rm_log_labels - ref_log_labels"]
    
    Input --> RM
    Input --> Ref
    RM --> RMLogProb
    Ref --> RefLogProb
    RMLogProb --> QValue
    RefLogProb --> QValue
```

The computation happens in `_forward_micro_batch()`:
1. Forward pass through `self.reward_module` to get log probabilities [prime/prime_dp_rm.py:84-132]().
2. Forward pass through `self.ref_module` (no gradient) [prime/prime_dp_rm.py:133-184]().
3. Compute Q-values as difference: `q = rm_log_labels[:, -num_actions:] - ref_log_labels[:, -num_actions:]` [prime/prime_dp_rm.py:193-194]().
4. Mask out padding tokens based on actual response lengths.

**Sources**: [prime/prime_dp_rm.py:51-230]()

### Token-Level Reward Computation

Q-values are converted to rewards using Generalized Advantage Estimation (GAE) logic within `_forward_micro_batch()` [prime/prime_dp_rm.py:196-229]().

**Granularity Options**:
- **`token`**: Reward at each token position (dense signal) [prime/config/prime_trainer.yaml:59]().
- **`whole`**: Reward only at final token (sparse signal) [prime/prime_dp_rm.py:227]().

Configuration: `reward_model.prime_granularity` [prime/config/prime_trainer.yaml:59]().

**Sources**: [prime/prime_dp_rm.py:196-229]()

### DPO Loss Functions

PRIME supports multiple DPO loss variants controlled by `loss_type` [prime/config/prime_trainer.yaml:58]().

| Loss Type | Description | Function |
|-----------|-------------|----------|
| `ce` | Cross-entropy DPO loss | `compute_ce_dpo_loss_rm()` |
| `dpo` | Standard DPO with detached reference | `compute_detach_dpo_loss_rm()` |
| `bon_acc` | Best-of-N sampling based on accuracy | `compute_detach_dpo_loss_rm()` |
| `bon_rm` | Best-of-N sampling based on reward model | `compute_detach_dpo_loss_rm()` |

The loss is computed during `update_rm()` in `DataParallelPRIMERewardModel` [prime/prime_dp_rm.py:293-402]().

**Sources**: [prime/prime_dp_rm.py:293-402](), [prime/config/prime_trainer.yaml:58](), [prime/prime_core_algos.py:33-34]()

### Update Modes

The `reward_model.model.update` configuration parameter controls when the reward model is updated relative to reward computation [prime/config/prime_trainer.yaml:46]():

| Mode | Behavior | Use Case |
|------|----------|----------|
| `none` | Forward only, no training | Fixed reward model |
| `after` | Update and return updated rewards | Single forward pass |
| `before` | Update, then forward with updated model | Double forward (current Q-values) |
| `reverse` | Forward, then update using statistics | Statistics-based update |

Implementation in `compute_reward()` [prime/prime_ray_trainer.py:337-374]().

**Sources**: [prime/prime_ray_trainer.py:337-374](), [prime/config/prime_trainer.yaml:46]()

---

## Advantage Estimation

PRIME uses **RLOO (Reward Leave-One-Out)** for advantage estimation rather than a critic network. This estimator is particularly suited for scenarios with multiple responses per prompt.

### RLOO Algorithm

The RLOO advantage for response $i$ is computed as:
$$\text{Advantage}_i = R_i - \frac{1}{n-1}\sum_{j \neq i} R_j$$

This provides a per-response baseline without requiring a separate critic network.

**Implementation**: `compute_rloo_advantage_return()` in `prime_core_algos.py` [prime/prime_ray_trainer.py:49-51]().

**Sources**: [prime/prime_ray_trainer.py:43-57](), [prime/config/prime_trainer.yaml:65]()

### Reward Normalization

Token-level rewards are normalized using `prime_norm()` in `DataParallelPRIMERewardModel` [prime/prime_dp_rm.py:232-248]():

- **`batch_norm`**: Normalize by maximum cumulative future reward [prime/prime_dp_rm.py:244-248]().
- **`none`**: No normalization (controlled by `beta_train` only) [prime/prime_dp_rm.py:241]().

Configuration: `reward_model.prime_norm` [prime/config/prime_trainer.yaml:60]().

**Sources**: [prime/prime_dp_rm.py:232-248]()

---

## Response Filtering and Downsampling

PRIME generates multiple responses per prompt (configured by `n`) and applies filtering before training. This allows the model to focus on responses in the "Goldilocks zone" - not too easy, not too hard.

### Filtering Logic
The filtering logic is implemented in `filter_and_downsample()` [prime/prime_ray_trainer.py:565-597](). It prioritizes prompts where accuracy is in the target range, ensuring the model trains on appropriately challenging examples.

```mermaid
graph TB
    Generate["Generate n * oversample_factor<br/>responses"]
    Verify["Compute accuracy via<br/>reward_fn.verify()"]
    FilterAcc["Filter by Accuracy:<br/>accuracy_lower < acc < accuracy_upper"]
    FilterTrunc["Filter Truncation:<br/>Remove if length >= max - 1"]
    Sort["Sort: Filtered first"]
    Downsample["Keep top samples to match<br/>original batch size"]
    
    Generate --> Verify
    Verify --> FilterAcc
    FilterAcc --> FilterTrunc
    FilterTrunc --> Sort
    Sort --> Downsample
```

**Sources**: [prime/prime_ray_trainer.py:565-597](), [prime/config/prime_trainer.yaml:11-17]()

---

## Training Flow

The complete PRIME training loop integrates generation, verification, filtering, reward computation, and updates.

### Training Loop Interaction
This diagram maps the high-level training steps to the specific worker methods and core algorithm functions.

```mermaid
sequenceDiagram
    participant Trainer as RayPRIMETrainer
    participant Actor as Actor Worker Group
    participant RM as Reward Model Worker
    participant CoreAlgo as prime_core_algos
    
    Trainer->>Actor: generate_sequences()
    Actor-->>Trainer: Generated responses
    
    Trainer->>Trainer: verify() + filter_and_downsample()
    
    Trainer->>Actor: compute_log_prob()
    Actor-->>Trainer: old_log_probs
    
    alt use_rm
        Trainer->>RM: compute_reward()
        Note over RM: Calls DataParallelPRIMERewardModel
        RM->>RM: update_rm() [if update='before']
        RM->>RM: compute_rm_score()
        RM-->>Trainer: token_level_scores
    end
    
    Trainer->>CoreAlgo: compute_rloo_advantage_return()
    CoreAlgo-->>Trainer: advantages + returns
    
    Trainer->>Actor: update_actor()
    Actor-->>Trainer: training metrics
```

**Sources**: [prime/prime_ray_trainer.py:376-563]()

---

## Configuration Reference

### Reward Model Configuration [prime/config/prime_trainer.yaml:30-62]()

```yaml
reward_model:
  enable: True
  strategy: fsdp
  model:
    update: before  # Timing: before, after, reverse, none
    optim:
      lr: 1e-6
      grad_clip: 10.0
    beta_train: 0.05        # Temperature for Q-value scaling
    loss_type: ce           # Loss: ce, dpo, bon_acc, bon_rm
  prime_granularity: token  # token or whole
  prime_norm: batch_norm    # batch_norm or none
  reward_manager: prime
```

### Algorithm Configuration [prime/config/prime_trainer.yaml:64-71]()

```yaml
algorithm:
  adv_estimator: rloo
  reward_gt_coef: 5    # Weight for ground truth reward
  reward_dpo_coef: 5   # Weight for DPO reward
```

**Sources**: [prime/config/prime_trainer.yaml:1-77]()

---

## Key Design Decisions

- **FSDP Only**: PRIME only supports FSDP because reward model training requires frequent gradient updates and FSDP's parameter sharding is simpler for joint training [prime/prime_fsdp_workers.py:65-66]().
- **No Critic**: PRIME disables the critic network (`self.use_critic = False`) as RLOO provides the necessary baseline using multiple response samples [prime/prime_ray_trainer.py:179]().
- **Remove Padding**: Extensively used to eliminate wasted computation on padding tokens, especially critical for token-level scoring [prime/prime_dp_rm.py:60-109]().

**Sources**: [prime/prime_ray_trainer.py:179](), [prime/prime_fsdp_workers.py:65-66](), [prime/prime_dp_rm.py:60-109]()

---

## Checkpointing

PRIME saves separate checkpoints for the actor and reward model using the `FSDPCheckpointManager`.

- **Actor Checkpoint**: Saved via `self.actor_rollout_wg.save_checkpoint()` [prime/prime_ray_trainer.py:270-271]().
- **Reward Model Checkpoint**: Saved via `self.rm_wg.save_checkpoint()` [prime/prime_ray_trainer.py:273-274]().

**Sources**: [prime/prime_ray_trainer.py:237-336](), [prime/prime_fsdp_workers.py:356-381]()

---

# Page: DAPO Training

# DAPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py](dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh](dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh)
- [dapo/dapo_transfer_queue/README.md](dapo/dapo_transfer_queue/README.md)
- [dapo/dapo_transfer_queue/config/dapo_transfer_queue_trainer.yaml](dapo/dapo_transfer_queue/config/dapo_transfer_queue_trainer.yaml)
- [dapo/dapo_transfer_queue/dapo_ray_trainer.py](dapo/dapo_transfer_queue/dapo_ray_trainer.py)
- [dapo/dapo_transfer_queue/main_dapo.py](dapo/dapo_transfer_queue/main_dapo.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [partial_rollout/ray_trainer.py](partial_rollout/ray_trainer.py)
- [specRL/histoSpec/ray_trainer.py](specRL/histoSpec/ray_trainer.py)

</details>



DAPO (Data-Assisted Policy Optimization) is a reinforcement learning algorithm that extends the standard PPO framework with advanced response filtering, accuracy-based selection, and length-penalty mechanisms. This page documents the DAPO-specific implementation details, data flow using `TransferQueue`, and configuration parameters.

## Overview

DAPO enhances the standard PPO training pipeline by introducing selective data filtering and specific reward penalties. It is designed to improve model reasoning by generating a large number of responses per prompt and selectively training only on those that meet specific accuracy or quality criteria.

Key DAPO features include:
1.  **Response Filtering**: Group-based filtering using metrics like accuracy (`acc`) or reward scores.
2.  **Overlong Buffer Penalties**: Dynamic reward penalties for responses exceeding specific token lengths.
3.  **TransferQueue Integration**: An optimized data flow variant that uses `BatchMeta` to reduce Driver bottlenecks.
4.  **Accuracy-Based Selection**: The ability to accumulate generation batches until a sufficient number of high-quality samples are found.

**Sources:** [dapo/main_dapo.py:14-17](), [dapo/dapo_transfer_queue/README.md:1-7]()

## Implementation Architecture

DAPO is implemented by extending the base PPO trainer. The primary entry point is `DAPOTaskRunner`, which replaces the standard `RayPPOTrainer` with `RayDAPOTrainer`.

```mermaid
graph TD
    subgraph "DAPO Core Classes"
        TaskRunner["DAPOTaskRunner<br/>(dapo/main_dapo.py)"]
        Trainer["RayDAPOTrainer<br/>(dapo/dapo_ray_trainer.py)"]
        RewardMgr["DAPORewardManager<br/>(Implicit via config)"]
    end

    subgraph "Execution Flow"
        Main["main()<br/>dapo/main_dapo.py"]
        Fit["fit()<br/>dapo/dapo_ray_trainer.py"]
        KL["compute_kl_related_metrics()"]
    end

    Main --> TaskRunner
    TaskRunner --> Trainer
    Trainer --> Fit
    Fit --> KL
    Fit --> FilterGroups["FilterGroups Logic"]
```
**Sources:** [dapo/main_dapo.py:38-112](), [dapo/dapo_ray_trainer.py:45-80]()

### RayDAPOTrainer
The `RayDAPOTrainer` overrides the standard PPO `fit()` loop to implement DAPO's unique logic. Unlike standard PPO, which trains on every generated batch, DAPO can accumulate multiple generation batches and filter them before initiating a training step.

| Method | Role |
| :--- | :--- |
| `fit()` | Implements the DAPO loop: generation → filtering → accumulation → update. [dapo/dapo_ray_trainer.py:81-170]() |
| `compute_kl_related_metrics()` | Recomputes old log probs and reference log probs for the batch. [dapo/dapo_ray_trainer.py:50-79]() |

## Key Features

### Response Filtering (`filter_groups`)
The filtering system allows the trainer to discard low-quality responses before the optimization step. This is configured via `algorithm.filter_groups`.

*   **Metric-based Selection**: Responses are filtered based on a metric defined in the config (e.g., `acc` for accuracy). [dapo/config/dapo_trainer.yaml:27]()
*   **Batch Accumulation**: If `filter_groups` is enabled, the trainer will continue generating batches until the `max_num_gen_batches` limit is reached or sufficient samples are collected. [dapo/config/dapo_trainer.yaml:28]()

### Overlong Buffer Penalty
To prevent the model from becoming overly verbose, DAPO applies a penalty to responses exceeding a length threshold.

*   **Penalty Factor**: A multiplier applied to the reward for sequences longer than `overlong_buffer_cfg.len`. [dapo/config/dapo_trainer.yaml:16-21]()
*   **Integration**: This logic is managed by the `dapo` reward manager specified in `reward.reward_manager.name`. [dapo/config/dapo_trainer.yaml:13-14]()

## TransferQueue Variant

For large-scale training (e.g., 30B+ models), DAPO supports a `TransferQueue` variant. This replaces the `DataProto` objects (which are passed through the Ray Driver) with `BatchMeta` pointers and a distributed storage backend.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Prompt"]
        R["Response"]
    end

    subgraph "Code Entity Space"
        BM["BatchMeta<br/>(transfer_queue)"]
        TQC["tq_client<br/>(dapo/dapo_transfer_queue/dapo_ray_trainer.py)"]
        RD["RayDAPOTrainer<br/>(dapo_transfer_queue/dapo_ray_trainer.py)"]
        Storage["StorageBackend<br/>(SimpleStorageUnit)"]
    end

    P --> BM
    R --> BM
    BM -- "Metadata Only" --> RD
    TQC -- "Puts/Gets Data" --> Storage
    RD -- "Orchestrates" --> TQC
```
**Sources:** [dapo/dapo_transfer_queue/dapo_ray_trainer.py:54-111](), [dapo/dapo_transfer_queue/README.md:83-87]()

### TransferQueue Data Flow
1.  **Batch Ingestion**: The `fit()` loop converts the dataloader dictionary into a `TensorDict` and then a `BatchMeta`. [dapo/dapo_transfer_queue/dapo_ray_trainer.py:168-178]()
2.  **Remote Computation**: Operations like `compute_log_prob` are performed on worker groups, and only the updated `BatchMeta` (containing references to the new data) is returned to the trainer. [dapo/dapo_transfer_queue/dapo_ray_trainer.py:85-87]()
3.  **Driver Filtering**: When `filter_groups` is enabled, the Driver uses `tq_client.get_data()` to retrieve only the metrics needed for filtering, avoiding the transfer of full model activations or weights. [dapo/dapo_transfer_queue/dapo_ray_trainer.py:88-97]()

## Configuration

DAPO uses Hydra for configuration, inheriting from `ppo_trainer` or `ppo_megatron_trainer`.

### Example Configuration Snippet
```yaml
# dapo/config/dapo_trainer.yaml
reward:
  reward_manager:
    name: dapo
  reward_kwargs:
    overlong_buffer_cfg:
      enable: True
      len: 4096
      penalty_factor: 1.0
algorithm:
  filter_groups:
    enable: True
    metric: acc
    max_num_gen_batches: 30
```
**Sources:** [dapo/config/dapo_trainer.yaml:12-31](), [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh:24-32]()

### Parallelism and Scale
DAPO is frequently used with Megatron-LM backends for large models. The configuration allows setting Tensor Parallelism (`tp`), Pipeline Parallelism (`pp`), and Expert Parallelism (`ep`) for MoE models.

| Parameter | Purpose |
| :--- | :--- |
| `train_tp` | Tensor model parallel size for training. [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh:67]() |
| `train_pp` | Pipeline model parallel size for training. [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh:69]() |
| `gen_tp` | Tensor model parallel size for vLLM rollout. [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh:60]() |

**Sources:** [dapo/dapo_transfer_queue/30B_megatron_dapo_npu.sh:60-70]()

---

# Page: GRPO and Variant Algorithms

# GRPO and Variant Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [gvpo/README.md](gvpo/README.md)
- [gvpo/config/gvpo_trainer.yaml](gvpo/config/gvpo_trainer.yaml)
- [gvpo/gvpo_actor_config.py](gvpo/gvpo_actor_config.py)
- [gvpo/gvpo_core_algos.py](gvpo/gvpo_core_algos.py)
- [gvpo/gvpo_dp_actor.py](gvpo/gvpo_dp_actor.py)
- [gvpo/gvpo_fsdp_workers.py](gvpo/gvpo_fsdp_workers.py)
- [gvpo/gvpo_main_ppo.py](gvpo/gvpo_main_ppo.py)
- [gvpo/gvpo_ray_trainer.py](gvpo/gvpo_ray_trainer.py)
- [gvpo/run_qwen2-7b_math_gvpo.sh](gvpo/run_qwen2-7b_math_gvpo.sh)

</details>



This section covers **Group Relative Policy Optimization (GRPO)** and its community-contributed variants within the `verl-recipe` repository. These algorithms are designed to optimize Large Language Models (LLMs) by utilizing group-based statistics to estimate advantages or refine policy updates without the need for a separate critic model.

## Group Relative Policy Optimization (GRPO)

GRPO is the foundational algorithm for this category. Instead of training a value function (critic) to estimate a baseline, GRPO samples multiple responses for each prompt and uses the mean reward of the group as the baseline for advantage estimation.

### Data Flow and Configuration
In GRPO recipes, the advantage estimator is explicitly set to `grpo`.
*   **Advantage Estimation**: Configured via `algorithm.adv_estimator=grpo` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:15]().
*   **Group Size**: Controlled by `actor_rollout_ref.rollout.n`, which defines the number of responses generated per prompt [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:80]().
*   **Normalization**: Advantages are typically normalized by the standard deviation within the group [gvpo/run_qwen2-7b_math_gvpo.sh:52]().

**Sources:**
* [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:15-80]()
* [gvpo/run_qwen2-7b_math_gvpo.sh:52]()

---

## GVPO: Group Variance Policy Optimization

**GVPO** is an advancement that guarantees convergence to a unique optimal solution by reformulating the policy loss as a Mean Squared Error (MSE) objective [gvpo/README.md:20-27](). It eliminates the need for importance sampling, improving training stability.

### Core Implementation
The algorithm is implemented in `gvpo_core_algos.py`. The loss function computes the difference between the model's log-ratios and the actual reward advantages within a group.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Loss Function** | `compute_policy_loss_gvpo` | Calculates MSE loss between predicted and actual relative rewards [gvpo/gvpo_core_algos.py:87](). |
| **Group Statistics** | `allgather_dict_tensors` | Aggregates log-probs across the `device_mesh` to compute group means [gvpo/gvpo_core_algos.py:95](). |
| **Batch Balancing** | `_balance_batch` | Ensures all $N$ responses for a single prompt are in the same micro-batch [gvpo/gvpo_ray_trainer.py:61](). |

### Logic Flow: GVPO Loss Calculation
The following diagram illustrates how `gvpo_core_algos.py` processes tensors to compute the policy update.

**Diagram: GVPO Policy Loss Data Flow**
```mermaid
graph TD
    subgraph ["gvpo_core_algos.py"]
        A["log_prob"] --> B["rtheta Calculation"]
        C["old_log_prob"] --> B
        B --> D["allgather_dict_tensors"]
        D --> E["Group Mean Calculation (means[uid])"]
        E --> F["MSE Policy Loss"]
        G["advantages (R - avg_R)"] --> F
        B --> F
    end
    
    F --> H["pg_loss / (n-1)"]
    
    style A fill:none,stroke-width:2px
    style C fill:none,stroke-width:2px
    style G fill:none,stroke-width:2px
    style H fill:none,stroke-width:2px
```

**Sources:**
* [gvpo/gvpo_core_algos.py:87-109]()
* [gvpo/gvpo_ray_trainer.py:61]()
* [gvpo/README.md:80-109]()

---

## DAPO (Distribution-Aware Policy Optimization)

DAPO is a variant frequently used for Vision-Language Models (VLM) like Qwen2.5-VL and Qwen3-VL. It integrates GRPO-style advantage estimation with specific filtering and penalty mechanisms for long-tail responses.

### Key Features
1.  **Filter Groups**: A mechanism to filter responses based on accuracy metrics (`filter_groups_metric=acc`) before training [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:34]().
2.  **Overlong Buffer**: Penalizes responses exceeding a specific length to prevent "length hacking" [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:27-29]().
3.  **Dynamic Batching**: Uses `use_dynamic_bsz=True` to handle varying sequence lengths efficiently [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:62]().

### Configuration Mapping
The recipe maps high-level algorithm choices to specific code parameters:

| Strategy | Config Key | Code Entity |
| :--- | :--- | :--- |
| **GRPO Estimator** | `algorithm.adv_estimator` | `grpo` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:15]() |
| **Reward Manager** | `reward.reward_manager.name` | `dapo` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:135]() |
| **Filtering** | `algorithm.filter_groups.enable` | `enable_filter_groups` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:89]() |

**Sources:**
* [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:15-135]()
* [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh:22-33]()

---

## Variant Algorithm Comparison

The variants supported in `verl-recipe` differ primarily in their loss objectives and how they handle group statistics.

| Algorithm | Advantage / Loss Mechanism | Key Benefit |
| :--- | :--- | :--- |
| **GRPO** | Group-relative advantage (Reward - Mean Reward) | No Critic model needed; memory efficient. |
| **GVPO** | MSE Loss on log-ratios vs Reward-ratios [gvpo/gvpo_core_algos.py:106]() | Unique optimal solution; off-policy stability. |
| **DAPO** | GRPO + Response Filtering [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:89]() | Robustness for VLMs and long-context reasoning. |
| **SPIN/SPPO** | Self-play based objectives | Iterative self-improvement via generated pairs. |

### Implementation Components Diagram
This diagram bridges the conceptual algorithm names to the specific worker and trainer classes used in the codebase.

**Diagram: Code Entity Mapping for GRPO Variants**
```mermaid
graph LR
    subgraph ["Algorithm Interface"]
        GRPO["GRPO Strategy"]
        GVPO_Alg["GVPO Strategy"]
    end

    subgraph ["Code Entities (verl-recipe)"]
        GRPO --> D_Main["recipe.dapo.main_dapo"]
        GVPO_Alg --> G_Main["gvpo.gvpo_main_ppo"]
        
        D_Main --> D_Trainer["DAPORayTrainer"]
        G_Main --> G_Trainer["GVPORayTrainer (gvpo_ray_trainer.py)"]
        
        G_Trainer --> G_Worker["GVPOFSDPWorker (gvpo_fsdp_workers.py)"]
        G_Worker --> G_Loss["compute_policy_loss_gvpo (gvpo_core_algos.py)"]
    end
```

**Sources:**
* [gvpo/gvpo_main_ppo.py]()
* [gvpo/gvpo_ray_trainer.py:1-61]()
* [gvpo/gvpo_core_algos.py:87-109]()
* [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:71-71]()

---

# Page: Algorithm Comparison

# Algorithm Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [gvpo/README.md](gvpo/README.md)
- [gvpo/config/gvpo_trainer.yaml](gvpo/config/gvpo_trainer.yaml)
- [gvpo/gvpo_actor_config.py](gvpo/gvpo_actor_config.py)
- [gvpo/gvpo_core_algos.py](gvpo/gvpo_core_algos.py)
- [gvpo/gvpo_dp_actor.py](gvpo/gvpo_dp_actor.py)
- [gvpo/gvpo_fsdp_workers.py](gvpo/gvpo_fsdp_workers.py)
- [gvpo/gvpo_main_ppo.py](gvpo/gvpo_main_ppo.py)
- [gvpo/gvpo_ray_trainer.py](gvpo/gvpo_ray_trainer.py)
- [gvpo/run_qwen2-7b_math_gvpo.sh](gvpo/run_qwen2-7b_math_gvpo.sh)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)

</details>



## Purpose and Scope

This page provides a comprehensive comparison of the training algorithms implemented in the `verl-recipe` repository: **PPO** (Proximal Policy Optimization), **PRIME** (Process Reward Model with Trainable Reward Function), **DAPO** (Data-Augmented Policy Optimization), **GRPO** (Group Relative Policy Optimization), **GVPO** (Group Variance Policy Optimization), and **FlowRL**.

Each algorithm represents a different approach to RLHF training, with distinct reward computation mechanisms, advantage estimation strategies, and computational trade-offs. This comparison helps users select the appropriate algorithm based on their task requirements, available compute resources, and desired training characteristics.

## Algorithm Overview Matrix

The following table summarizes the key characteristics of each algorithm:

| Algorithm | Reward Model | Advantage Estimator | Loss Function | Primary Use Case | Complexity |
|-----------|--------------|---------------------|---------------|------------------|------------|
| **PPO** | External/Fixed | GAE/GRPO/RLOO | PPO clipping + entropy | General-purpose RLHF | Moderate |
| **PRIME** | Trainable RM | RLOO | DPO variants (CE/DPO) | Token-level process rewards | High |
| **DAPO** | External/Fixed | GRPO | PPO clipping + filtering | Multi-response filtering | Moderate |
| **GRPO** | External/Fixed | Group-Relative | PPO clipping (no critic) | Reasoning tasks (DeepSeek) | Low |
| **GVPO** | External/Fixed | Group-Relative | Variance-based MSE | Off-policy stability | Moderate |
| **FlowRL** | External/Fixed | Flow-Matching | Distributional matching | Diverse response generation | High |

**Sources:** [dapo/main_dapo.py:14-17](), [prime/prime_ray_trainer.py:43-57](), [gvpo/README.md:78-85](), [prime/config/prime_trainer.yaml:64-72]()

## Architectural Overview

The diagram below bridges the natural language concepts of these algorithms to the specific code entities responsible for their execution.

```mermaid
graph TB
    subgraph "Algorithm Entry Points"
        PPO_MAIN["verl.trainer.main_ppo.run_ppo"]
        DAPO_MAIN["recipe.dapo.main_dapo.DAPOTaskRunner"]
        PRIME_MAIN["recipe.prime.prime_ray_trainer.RayPRIMETrainer"]
        GVPO_MAIN["recipe.gvpo.gvpo_ray_trainer.RayGVPOTrainer"]
    end

    subgraph "Core Logic Entities"
        PPO_CORE["verl.trainer.ppo.core_algos"]
        PRIME_CORE["recipe.prime.prime_core_algos"]
        GVPO_CORE["recipe.gvpo.gvpo_core_algos"]
        DAPO_RM["recipe.dapo.dapo_reward_manager.DAPORewardManager"]
    end

    subgraph "Worker Implementations"
        FSDP_WORKER["verl.workers.fsdp_workers.ActorRolloutRefWorker"]
        PRIME_RM_WORKER["recipe.prime.prime_fsdp_workers.PRIMERewardModelWorker"]
        DAPO_DP_RM["recipe.prime.prime_dp_rm.DataParallelPRIMERewardModel"]
    end

    PPO_MAIN -.-> PPO_CORE
    DAPO_MAIN --> DAPO_RM
    PRIME_MAIN --> PRIME_CORE
    PRIME_MAIN --> PRIME_RM_WORKER
    GVPO_MAIN --> GVPO_CORE
    PRIME_RM_WORKER --> DAPO_DP_RM
```

**Diagram: Algorithm to Code Entity Mapping**

**Sources:** [dapo/main_dapo.py:38-41](), [prime/prime_ray_trainer.py:148-155](), [gvpo/gvpo_fsdp_workers.py:133-140](), [prime/prime_dp_rm.py:38-43]()

## Reward Computation Comparison

### PPO & GRPO: Outcome-Based
Uses a standard external reward function (e.g., `reward_fn.verify`) to provide a scalar score at the end of the sequence. KL divergence is often applied as a penalty against a reference policy.

### PRIME: Token-Level Process Rewards
PRIME introduces a trainable reward model (`PRIMERewardModelWorker`) that predicts token-level Q-values. It computes these by comparing log probabilities of the reward model against a frozen reference model.

```python
# From prime/prime_dp_rm.py
def _forward_micro_batch(self, micro_batch, prompt_length):
    # Computes logprobs for both Reward Model and Ref Model
    output = self.reward_module(input_ids=input_ids_rmpad, ...)
    ref_output = self.ref_module(input_ids=input_ids_rmpad, ...)
    # Token-level Q is derived from (RM_log - Ref_log)
```

**Sources:** [prime/prime_dp_rm.py:51-160](), [prime/config/prime_trainer.yaml:59-62]()

### DAPO: Multi-Response Filtering
DAPO generates a large pool of responses (e.g., `n=8`) and applies `filter_groups` to select responses based on accuracy metrics or length constraints (`overlong_buffer_cfg`).

**Sources:** [dapo/config/dapo_trainer.yaml:12-29](), [dapo/main_dapo.py:122]()

## Advantage Estimation Methods

### Standard Advantage Estimators (PPO/GRPO)
- **GAE**: Uses a learned value function (Critic) to reduce variance.
- **GRPO**: Uses group-relative rewards $A_i = r_i - \text{mean}(G)$ to eliminate the need for a Critic.

### PRIME: RLOO (Leave-One-Out)
PRIME uses RLOO advantage estimation specifically on the token-level Q-values generated by the reward model.

```python
# From prime/prime_ray_trainer.py
def compute_advantage(data: DataProto, adv_estimator, config):
    if adv_estimator == "rloo":
        # ... compute RLOO baseline across the 'n' responses
        advantages, returns = prime_core_algos.compute_rloo_advantage_return(...)
```

**Sources:** [prime/prime_ray_trainer.py:43-57](), [prime/config/prime_trainer.yaml:64-66]()

### GVPO: Group Variance
GVPO estimates advantages by calculating the variance of rewards within a group, aiming for a unique optimal solution that avoids importance sampling.

```python
# From gvpo/gvpo_core_algos.py (referenced in gvpo/README.md)
def compute_policy_loss_gvpo(old_log_prob, log_prob, advantages, ...):
    rtheta = (log_prob - old_log_prob) * beta
    # Uses group mean of rtheta to calculate MSE-based loss
    pg_loss = 0.5 * ((rtheta[i] - means[uid[i]]) - r_minus_avg[i])**2
```

**Sources:** [gvpo/README.md:87-109]()

## Computational Cost and Use Cases

| Algorithm | Training Infrastructure | Parallelism Strategy | Best For |
|-----------|-------------------------|----------------------|----------|
| **PPO** | Actor + Critic + Ref | FSDP / Megatron | General RLHF with high-quality value functions. |
| **PRIME** | Actor + Trainable RM + Ref | FSDP | Complex reasoning tasks where step-by-step feedback is available. |
| **DAPO** | Actor + Ref | FSDP2 / Megatron | Tasks where generating many samples and filtering is more efficient than a Critic. |
| **GRPO** | Actor + Ref | FSDP / Ulysses SP | Large-scale training where memory for a Critic is prohibitive (e.g., DeepSeek R1). |
| **GVPO** | Actor + Ref | FSDP + AllGather | Scenarios requiring high off-policy stability and unique convergence. |

### Data Flow and Batching
GVPO and GRPO require specific batch balancing to ensure all responses for a single prompt reside on the same worker group for group-mean calculation.

```mermaid
graph LR
    subgraph "GVPO Batching Logic"
        BALANCER["gvpo_ray_trainer._balance_batch"]
        DATAPROTO["DataProto"]
        GPUS["GPU Workers"]

        BALANCER -->|Group by UID| DATAPROTO
        DATAPROTO -->|Scatter| GPUS
    end
```

**Sources:** [gvpo/README.md:113-124](), [gvpo/gvpo_fsdp_workers.py:159-178]()

### PRIME Reward Training
PRIME requires a secondary training loop for the reward model itself, using DPO-style losses (`compute_ce_dpo_loss_rm`).

**Sources:** [prime/prime_dp_rm.py:33-35](), [prime/config/prime_trainer.yaml:47-56]()

### DAPO Asymmetric Clipping
DAPO configurations often use `clip_ratio_low` and `clip_ratio_high` to handle the distribution shift caused by filtering responses.

**Sources:** [gvpo/gvpo_actor_config.py:100-102](), [dapo/config/dapo_trainer.yaml:23-29]()

---

# Page: Hardware-Specific Features

# Hardware-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)

</details>



This document describes hardware backend support and platform-specific optimizations in `verl-recipe`. The system supports NVIDIA GPU and Huawei Ascend NPU hardware with specialized communication libraries, memory management strategies, and quantization techniques.

For general parallelism strategies that apply across hardware backends, see [Model Parallelism Strategies](#4.2). For training infrastructure that uses these hardware features, see [Training Infrastructure](#4).

---

## Overview of Hardware Backend Support

`verl-recipe` implements a hardware abstraction layer supporting two primary backends:

| Hardware | Communication Library | Primary Use Case | Key Features |
|----------|----------------------|------------------|--------------|
| **NVIDIA GPU** | NCCL | Production training, inference | CUDA graphs, Flash Attention, FP8/NVFP4 QAT |
| **Huawei Ascend NPU** | HCCL | Production training | Flash-RL INT8 quantization, FlashComm, CANN toolkit |

The hardware backend is configured via the `trainer.device` parameter, which accepts values `"cuda"` (GPU) or `"npu"` (Ascend NPU) [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:150]().

---

## NPU Training (Ascend)

### Communication and Environment Setup
Ascend NPU devices use **HCCL** (Huawei Collective Communication Library). This requires specific environment variables and extended timeout values to accommodate NPU communication patterns [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:5-8]().

#### Core Environment Variables
```bash
export HCCL_CONNECT_TIMEOUT=5400      # Connection timeout (seconds)
export HCCL_EXEC_TIMEOUT=3600         # Execution timeout (seconds)
export VLLM_ASCEND_ENABLE_NZ=0        # Disable non-zero optimization for RLHF stability
export VLLM_ASCEND_ENABLE_FLASHCOMM=1 # Enable FlashComm for faster communication
export LD_PRELOAD=/usr/local/lib/libjemalloc.so.2 # Use jemalloc for memory management
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-7](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

### NPU-Specific Training Configuration
NPU recipes typically utilize the **FSDP2** strategy [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:129-131]().

```yaml
trainer:
  device: npu
  n_gpus_per_node: 16    # NPUs per node
actor_rollout_ref:
  nccl_timeout: 7200    # Applies to HCCL when device=npu
  actor:
    strategy: fsdp2
```
Sources: [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:150, 160](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149, 129]()

For detailed NPU setup including FlashComm and CANN toolkit integration, see [NPU Training (Ascend)](#6.1).

---

## Flash-RL Quantization (NPU)

Flash-RL provides **online INT8 quantization** for NPU rollout inference while maintaining BF16 precision for training updates.

### System Architecture
The system uses a profiling-based approach to generate quantization configurations that minimize precision loss during RLHF [flash_rl_ascend/README.md:75-84]().

1.  **Profiling**: Compare BF16 and INT8 models to generate `profile.pt`.
2.  **Setup**: Generate `flashrl_config.yaml` for runtime patching.
3.  **Runtime**: Patch `vLLM` to perform online BF16 → INT8 conversion.

For configuration details and `lmhead` precision settings, see [Flash-RL Quantization](#6.2).
Sources: [flash_rl_ascend/README.md:1-122]()

---

## NVFP4 Quantization-Aware Training (GPU)

For NVIDIA Blackwell and Hopper architectures, `verl-recipe` supports **NVFP4 W4A16 QAT**. This injects fake quantization noise during the forward pass to let the model learn to tolerate quantization error [qat/README.md:158-160]().

### Implementation Overview
Training keeps weights in **BF16**, while the forward pass uses `Custom QATLinear` with Triton kernels (FSDP) or `NVIDIA ModelOpt` (Megatron) to simulate FP4 precision [qat/README.md:173-177]().

| Feature | FSDP Backend | Megatron Backend |
|---------|--------------|------------------|
| **Fake Quant** | Custom QATLinear + Triton | NVIDIA ModelOpt |
| **Weight Packing** | `compressed-tensors` | `modelopt` |
| **Ignore Patterns** | Regex (`re:.*mlp.gate$`) | Glob (`*mlp.gate`) |

Sources: [qat/README.md:59, 137, 173-177]()

### Bridging Training to Rollout
```mermaid
graph TD
    subgraph "Training (BF16)"
        A["Forward: Fake Quantize<br/>(Weight -> FP4 -> BF16)"]
        B["Backward: STE<br/>(Straight-Through Estimator)"]
        C["Optimizer Step on BF16"]
    end
    
    subgraph "Rollout (NVFP4)"
        D["Gather Full Params"]
        E["Pack Weights to NVFP4"]
        F["Load into vLLM"]
        G["Inference (Marlin kernel)"]
    end
    
    C --> D
    E --> F
```
Sources: [qat/README.md:162-171]()

For detailed QAT configuration and importance sampling, see [Flash-RL Quantization](#6.2) (covers both NPU and GPU quantization strategies).

---

## GPU Optimizations

### CUDA-Specific Features
GPU training leverages NVIDIA's mature ecosystem for performance:
*   **NCCL Communication**: High-performance collective communication.
*   **Flash Attention**: Memory-efficient attention mechanisms [qat/README.md:33]().
*   **Memory Management**: Parameter and optimizer offloading to CPU to handle large models [qat/run_qwen3_30b_w4a16.sh:127-128]().

### Configuration Example
```bash
export TORCH_NCCL_AVOID_RECORD_STREAMS=1
export TORCH_DIST_TIMEOUT=4000
```
Sources: [qat/run_qwen3_30b_w4a16.sh:79-80]()

For Nsight profiling and FP8 training details, see [GPU Optimizations](#6.3).

---

## Hardware Selection Guidelines

### NPU vs GPU Comparison

| Feature | NPU (Ascend) | GPU (NVIDIA) |
|---------|--------------|--------------|
| **Communication** | HCCL | NCCL |
| **RLHF Quantization** | Flash-RL (INT8) | NVFP4 QAT (FP4) |
| **Strategy Support** | FSDP, FSDP2 | FSDP, FSDP2, Megatron |
| **Vision Cache** | MM Processor Cache GB: 0 [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128]() | Standard vLLM Cache |

### System Entity Mapping
```mermaid
classDiagram
    class HardwareBackend {
        <<Interface>>
        +device: str
        +communication_lib: str
    }
    class NPU_Backend {
        +device: "npu"
        +lib: "HCCL"
        +optimization: "FlashComm"
    }
    class GPU_Backend {
        +device: "cuda"
        +lib: "NCCL"
        +optimization: "CUDA Graphs"
    }
    HardwareBackend <|-- NPU_Backend
    HardwareBackend <|-- GPU_Backend
    
    class QAT_Config {
        +enable: bool
        +mode: "w4a16"
        +ignore_patterns: list
    }
    GPU_Backend ..> QAT_Config : supports
```
Sources: [qat/README.md:52-60](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149-150]()

---

# Page: NPU Training (Ascend)

# NPU Training (Ascend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/utils/async_flow_checkpoint_engine_hccl.py](async_flow/utils/async_flow_checkpoint_engine_hccl.py)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_7b_npu.sh](dapo/run_dapo_qwen2.5_7b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_7b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_7b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)

</details>



This document describes the configuration and setup required for training on Huawei Ascend NPUs. It covers NPU-specific environment variables, HCCL communication settings, Ray cluster configuration, and timeout management necessary for stable distributed training on Ascend hardware.

For information about INT8 quantization on NPU using Flash-RL, see [Flash-RL Quantization](#6.2). For general distributed training infrastructure, see [Training Infrastructure](#4).

---

## Overview

Training on Huawei Ascend NPUs requires several platform-specific configurations that differ from NVIDIA GPU training:

**Key Differences:**
- **Communication Backend**: HCCL (Huawei Collective Communication Library) instead of NCCL.
- **Device Specification**: `trainer.device='npu'` in configuration [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149-149]().
- **Extended Timeouts**: NPU operations require longer timeout values, often up to 5400s or 7200s [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5-5]().
- **FlashComm**: Optional communication optimization for Ascend [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:6-6]().
- **vLLM Backend**: vLLM with Ascend extensions, typically requiring `VLLM_USE_V1=1` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-4]().

**Typical Use Cases:**
- Training large language models (30B+ parameters) on Ascend clusters [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:51-51]().
- Long sequence training (up to 20K tokens) with Ulysses sequence parallelism [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:24-24]().
- Multi-node distributed training with FSDP2 strategies [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:129-131]().

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-152](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:1-155]()

---

## Environment Variables

NPU training requires specific environment variables to be set before launching training scripts. These variables configure HCCL communication, timeouts, and device-specific optimizations.

### Core NPU and vLLM Configuration

```bash
# vLLM v1 API is generally required for NPU
export VLLM_USE_V1=1

# HCCL Connection Timeout (in seconds)
export HCCL_CONNECT_TIMEOUT=5400

# Memory allocator optimization
export LD_PRELOAD=/usr/local/lib/libjemalloc.so.2

# Disable NZ format for vLLM Ascend if necessary
export VLLM_ASCEND_ENABLE_NZ=0

# Control model optimization for RLHF stability
export USE_OPTIMIZED_MODEL=0
```

**Variable Descriptions:**

| Variable | Purpose | Typical Value |
|----------|---------|---------------|
| `VLLM_USE_V1` | Enables vLLM V1 engine for NPU | `1` |
| `HCCL_CONNECT_TIMEOUT` | Time to wait for HCCL connection | `3600` to `5400` |
| `VLLM_ASCEND_ENABLE_NZ` | Enable/Disable NZ memory format | `0` |
| `HCCL_OP_EXPANSION_MODE` | HCCL operator expansion mode | `AIV` |
| `VLLM_ASCEND_ENABLE_FLASHCOMM` | Enable FlashComm optimizations | `1` |

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-10](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:4-12](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

---

## HCCL Communication Settings

HCCL (Huawei Collective Communication Library) is the NPU equivalent of NVIDIA's NCCL. It requires explicit timeout configuration for stable training, especially in large-scale RLHF where communication patterns are complex.

### Timeout Management
NPU operations typically require significantly longer timeouts than GPU operations. In verl-recipe, these are set both via environment variables and Hydra configuration overrides.

- **Environment**: `HCCL_CONNECT_TIMEOUT` and `HCCL_EXEC_TIMEOUT` are set to `3600` or `5400` seconds [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:7-8]().
- **Hydra Override**: The `nccl_timeout` parameter (which maps to the communication backend timeout) is often overridden to `7200` seconds for stability [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160-160]().

### FlashComm and Op Expansion
For optimized performance on newer Ascend hardware (e.g., 910B), `VLLM_ASCEND_ENABLE_FLASHCOMM=1` enables high-performance communication kernels [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:6-6](). Additionally, `HCCL_OP_EXPANSION_MODE="AIV"` is used to optimize operator execution [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:6-6]().

Sources: [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160-160](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:5-8]()

---

## Training Infrastructure on NPU

The following diagram illustrates the relationship between NPU environment setup and the core training entities in the `recipe` scripts.

### NPU System Integration Diagram

```mermaid
graph TD
    subgraph "Environment Space (Shell)"
        ENV_VARS["Environment Variables<br/>(HCCL_CONNECT_TIMEOUT, VLLM_USE_V1)"]
        LD_PRELOAD["LD_PRELOAD<br/>(libjemalloc.so)"]
    end

    subgraph "Code Entity Space (Python/Hydra)"
        MainDAPO["recipe.dapo.main_dapo"]
        TrainerConfig["trainer.device='npu'"]
        FSDP2["actor_rollout_ref.actor.strategy='fsdp2'"]
        Ulysses["ulysses_sequence_parallel_size"]
        VLLM_Engine["actor_rollout_ref.rollout.name='vllm'"]
    end

    ENV_VARS -.->|Influences Backend| MainDAPO
    LD_PRELOAD -.->|Memory Management| MainDAPO
    MainDAPO --> TrainerConfig
    MainDAPO --> FSDP2
    MainDAPO --> Ulysses
    MainDAPO --> VLLM_Engine
```

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-7](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:71-71](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:129-129](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149-149]()

---

## Parallelism Strategies on NPU

NPU recipes extensively use FSDP2 and Ulysses Sequence Parallelism to handle large models and long contexts.

### Ulysses Sequence Parallelism
For models like Qwen2.5-32B with long responses (20K tokens), `ulysses_sequence_parallel_size` is typically set to `8` [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-58](). This splits the sequence across NPUs to manage memory.

### Data Flow: Sequence Parallelism Calculation
The token length per GPU is calculated based on the `sp_size`:
```bash
sp_size=8
actor_ppo_max_token_len=$(((max_prompt_length + max_response_length) / sp_size))
```
This value is then passed to `actor_ppo_max_token_len_per_gpu` in the Hydra configuration [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:60-60](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:94-94]().

### Memory Offloading
To fit 30B+ models on limited NPU HBM, parameter and optimizer offloading are frequently enabled:
- `actor_rollout_ref.actor.fsdp_config.param_offload=True` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:105-105]()
- `actor_rollout_ref.actor.fsdp_config.optimizer_offload=True` [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:108-108]()

Sources: [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58-60](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:105-106](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:108-108]()

---

## CANN Toolkit and vLLM Integration

Ascend training relies on the CANN (Compute Architecture for Neural Networks) toolkit. The integration is surfaced through specific vLLM engine arguments and trainer settings.

### vLLM Engine Configuration for NPU
When using the `vllm` rollout name on NPU, several `engine_kwargs` are relevant:
- `enforce_eager`: Often set to `True` for NPU stability [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:110-110]().
- `mm_processor_cache_gb`: Set to `0` for Vision-Language models to manage memory [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128-128]().
- `gpu_memory_utilization`: Typically tuned between `0.5` and `0.9` depending on model size and sequence length [dapo/run_dapo_qwen2.5_vl_7b_fsdp2_npu.sh:115-115](), [dapo/run_dapo_qwen2.5_32b_npu.sh:109-109]().

### Data Flow: Checkpoint Weight Sync
For NPU training, weight synchronization between the training backend and vLLM rollout is managed by the `checkpoint_engine`. The bucket size for updates is often configured:
`actor_rollout_ref.rollout.checkpoint_engine.update_weights_bucket_megabytes=4096` [dapo/run_dapo_qwen2.5_vl_7b_fsdp2_npu.sh:130-130]().

### Entity Interaction Diagram: Training to Rollout

```mermaid
sequenceDiagram
    participant Trainer as recipe.dapo.main_dapo
    participant Backend as FSDP2/Megatron (NPU)
    participant Rollout as vLLM Engine (Ascend)
    participant HCCL as HCCL Backend

    Trainer->>Backend: Initialize (trainer.device='npu')
    Trainer->>Rollout: Initialize (VLLM_USE_V1=1)
    Backend->>HCCL: Set Timeouts (HCCL_CONNECT_TIMEOUT)
    Loop Training Step
        Trainer->>Rollout: Generate Samples
        Rollout->>HCCL: Collective Comm (FlashComm)
        Trainer->>Backend: Forward/Backward
        Backend->>HCCL: Gradient All-Reduce
        Trainer->>Rollout: Sync Weights (update_weights_bucket_megabytes)
    End
```

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:110-128](), [dapo/run_dapo_qwen2.5_vl_7b_fsdp2_npu.sh:130-130](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

---

## NPU-Specific Feature Summary

| Feature | Configuration Key | File Context |
| :--- | :--- | :--- |
| **Device Type** | `trainer.device=npu` | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149]() |
| **Sequence Parallel** | `ulysses_sequence_parallel_size` | [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:58]() |
| **NPU Timeouts** | `++actor_rollout_ref.nccl_timeout=7200` | [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160]() |
| **FlashComm** | `VLLM_ASCEND_ENABLE_FLASHCOMM=1` | [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:6]() |
| **Vision Cache** | `mm_processor_cache_gb=0` | [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128]() |
| **CPU Affinity** | `export CPU_AFFINITY_CONF=2` | [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:5]() |

Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128-149](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:6-58](), [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160-160](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:5-5]()

---

# Page: Flash-RL Quantization

# Flash-RL Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_megatron_trainer.yaml](qat/config/dapo_qat_megatron_trainer.yaml)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/config/nvfp4_w4a16_megatron.json](qat/config/nvfp4_w4a16_megatron.json)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)
- [qat/run_qwen3_30b_w4a16_megatron.sh](qat/run_qwen3_30b_w4a16_megatron.sh)
- [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh](qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh)

</details>



Flash-RL is a specialized system for online INT8 quantization on Huawei Ascend NPU devices. It patches the vLLM rollout backend to perform weight and activation quantization during RL training, significantly reducing memory consumption and increasing throughput for large models.

**Scope**: This page covers Flash-RL setup, profiling, configuration, and integration. For general NPU training setup including HCCL communication, see [6.1 NPU Training (Ascend)](). For the vLLM rollout system that Flash-RL patches, see [4.3 vLLM Rollout System](). For NVIDIA-specific Quantization-Aware Training (QAT), see [12. Quantization-Aware Training (QAT)]().

## System Overview

Flash-RL enables online quantization for reinforcement learning training by:

1.  **Profiling**: Comparing BF16 and INT8 model weights to determine quantization parameters [qat/README.md:158-162]().
2.  **Patching**: Injecting quantization code into vLLM's model loading and inference paths [qat/README.md:160-162]().
3.  **Online Quantization**: Quantizing actor model weights on-the-fly during rollout generation [qat/README.md:162-171]().
4.  **Precision Control**: Supporting mixed-precision rollout, such as keeping the `lm_head` in FP32 [qat/README.md:59-61]().

The system targets NPU deployments where memory constraints make BF16 rollout infeasible for large models (e.g., 30B+ parameters).

**Sources**: [qat/README.md:1-178]()

## Flash-RL Architecture

The following diagram maps the logical components of Flash-RL to the entities and configuration patterns found in the codebase.

### Flash-RL Data and Control Flow
```mermaid
graph TB
    subgraph "Setup & Configuration"
        QAT_CFG["qat/config/dapo_qat_trainer.yaml"]
        NVFP4_JSON["qat/config/nvfp4_w4a16.json"]
        ACTOR_ROLLOUT["actor_rollout_ref.actor.fsdp_config.qat"]
    end
    
    subgraph "Training Engine (BF16)"
        FSDP_ACTOR["FSDP Actor<br/>(Weights in BF16)"]
        QAT_LINEAR["Custom QATLinear<br/>(verl/utils/qat/)"]
        TRITON["Triton Kernels<br/>(Fake Quantization)"]
    end
    
    subgraph "Rollout Engine (INT8/NVFP4)"
        VLLM_ROLLOUT["vLLM Rollout Engine"]
        WEIGHT_PACK["Weight Packing<br/>(compressed-tensors)"]
        MARLIN["Marlin Inference Kernel"]
    end

    QAT_CFG --> ACTOR_ROLLOUT
    NVFP4_JSON --> ACTOR_ROLLOUT
    ACTOR_ROLLOUT --> FSDP_ACTOR
    
    FSDP_ACTOR --> QAT_LINEAR
    QAT_LINEAR --> TRITON
    
    FSDP_ACTOR -- "Gather Params" --> WEIGHT_PACK
    WEIGHT_PACK -- "Pack to NVFP4" --> VLLM_ROLLOUT
    VLLM_ROLLOUT --> MARLIN
```
**Sources**: [qat/README.md:158-178](), [qat/config/dapo_qat_trainer.yaml:50-70](), [qat/run_qwen3_30b_w4a16.sh:133-136]()

## Configuration and Setup

### Quantization Modes
Flash-RL supports multiple quantization modes, primarily targeting the **NVFP4** format for high-performance inference.

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `enable` | Enable Quantization-Aware Training | `False` |
| `mode` | Quantization mode (e.g., `"w4a16"`) | `"w4a16"` |
| `group_size` | Quantization group size (NVFP4 requires 16) | `16` |
| `ignore_patterns` | Layers to skip (e.g., `lm_head`, `embed_tokens`) | `["lm_head", "embed_tokens"]` |
| `quantization_config_path` | Path to vLLM quantization JSON | `recipe/qat/config/nvfp4_w4a16.json` |

**Sources**: [qat/README.md:54-61](), [qat/config/dapo_qat_trainer.yaml:50-70]()

### FSDP vs Megatron Backend Configuration
Flash-RL supports both FSDP and Megatron backends, but the configuration syntax for layer skipping differs.

*   **FSDP**: Uses regex patterns prefixed with `re:` for `ignore_patterns` [qat/README.md:59-61]().
*   **Megatron**: Uses `fnmatch` glob syntax (e.g., `*mlp.gate`) and relies on `modelopt` for fake quantization [qat/README.md:127-139]().

**Sources**: [qat/README.md:127-139](), [qat/config/dapo_qat_megatron_trainer.yaml:61-63]()

## Setup Workflow

### Implementation Overview
Flash-RL implements **Quantization-Aware Training (QAT)** by keeping weights in BF16 during training while injecting fake quantization noise (quantize then dequantize) in the forward pass. Gradients pass through via a **Straight-Through Estimator (STE)** [qat/README.md:158-162]().

```mermaid
sequenceDiagram
    participant Training as Training (BF16)
    participant Rollout as Rollout (NVFP4)
    participant vLLM as vLLM Engine
    
    Note over Training: 1. Forward: Fake Quantize (Weight -> FP4 -> BF16)
    Note over Training: 2. Backward: STE
    Note over Training: 3. Optimizer Step on BF16
    
    Training->>Rollout: Gather full params
    Note over Rollout: 4. Pack weights to NVFP4
    Rollout->>vLLM: Load into vLLM
    Note over vLLM: 5. Inference (Marlin kernel)
```
**Sources**: [qat/README.md:163-171]()

### FFN-only Quantization
For stability, users can choose to quantize only the Feed-Forward Network (FFN) layers while keeping Attention layers in higher precision. This is configured by adding attention patterns to `ignore_patterns`.

*   **FSDP example**: `re:.*self_attn.*` [qat/README.md:93-93]().
*   **Megatron example**: `*self_attn*` [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh:154-154]().

**Sources**: [qat/README.md:79-95](), [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh:150-155]()

## Experimental Results and KL Divergence

A critical benefit of Flash-RL QAT is the stabilization of **KL Divergence**. Without QAT, directly quantizing weights for rollout leads to a "KL divergence explosion" where the `rollout_corr/kl` grows rapidly and eventually crashes the training [qat/README.md:195-197]().

### Experiment Conclusions:
*   **W4A16 (No QAT)**: KL divergence is two orders of magnitude higher than BF16 baseline [qat/README.md:196-196]().
*   **W4A16 + QAT**: KL divergence remains consistent with the BF16 baseline, allowing stable long-term training [qat/README.md:197-197]().

**Sources**: [qat/README.md:181-200]()

## Implementation Details

| Component | FSDP Implementation | Megatron Implementation |
| :--- | :--- | :--- |
| **Fake Quantization** | `Custom QATLinear` + Triton kernels | NVIDIA `ModelOpt` |
| **Weight Packing** | `compressed-tensors` | `modelopt` |
| **Code Location** | `verl/utils/qat/` | `verl/utils/modelopt/` |

**Sources**: [qat/README.md:173-177]()

### Precision for LM-Head
Maintaining `lm_head` in higher precision (FP32/BF16) is a common strategy to prevent generation quality degradation. This is achieved by adding `lm_head` to the `ignore_patterns` list in the YAML configuration [qat/config/dapo_qat_trainer.yaml:62-62]().

**Sources**: [qat/config/dapo_qat_trainer.yaml:60-64](), [qat/config/nvfp4_w4a16_megatron.json:22-24]()

---

# Page: GPU Optimizations

# GPU Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [low_precision/README.md](low_precision/README.md)
- [low_precision/run_dapo_asyncrl_qwen3_moe_30b_fp8rollout.sh](low_precision/run_dapo_asyncrl_qwen3_moe_30b_fp8rollout.sh)
- [low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh](low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh)
- [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh](low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh)
- [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh](low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh)
- [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml](verl_tinker/configs/advance/actor_rollout_with_profiler.yaml)

</details>



## Purpose and Scope

This page documents GPU-specific optimizations and features available in verl-recipe for NVIDIA GPU training. These optimizations include communication backend configuration (NCCL), profiling tools (Nsight Systems, PyTorch profiler), memory management, and CUDA-accelerated features like CUDA graphs, Flash Attention, and low-precision FP8 training.

For NPU-specific optimizations on Huawei Ascend hardware, see [NPU Training (Ascend)](#6.1). For quantization techniques applicable to NPUs, see [Flash-RL Quantization](#6.2). For general memory optimizations shared across backends, see [Memory Optimizations](#4.4).

---

## Low-Precision FP8 Training

The `low_precision` recipes leverage FP8 (8-bit floating point) computation to improve training efficiency and reduce memory footprints. These recipes are categorized into **FP8 End-to-End** (training and rollout) and **FP8 Rollout Only** (BF16 training with FP8 generation) [low_precision/README.md:3-6]().

### FP8 End-to-End (E2E)
In E2E mode, both the Transformer Engine (TE) training backend and the rollout engine (vLLM or TRT-LLM) operate in FP8.

**Key Implementation Details:**
- **Scaling Strategies**: H100 (Hopper) architectures typically use FP32 scales (`NVTE_FP8_BLOCK_SCALING_FP32_SCALES=1`), while Blackwell architectures require power-of-two scales (`NVTE_FP8_BLOCK_SCALING_FP32_SCALES=0`) [low_precision/README.md:31-40](), [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh:16]().
- **Transformer Engine Configuration**: The actor uses the `hybrid` FP8 recipe, which provides better stability than `e4m3` by using different FP8 formats for forward and backward passes [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:96-97]().
- **Rollout Engine**: vLLM or TRT-LLM is configured with `quantization: fp8` [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:100](). For TRT-LLM, the KV cache is also stored in FP8 format [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh:74]().

### FP8 Rollout Only
This mode keeps the actor training in BF16 to maintain full precision while quantizing the rollout model to FP8. This is particularly useful for reducing GPU memory usage during the generation phase of RL training [low_precision/README.md:75-76]().

**Sources:** [low_precision/README.md:1-91](), [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:9-117](), [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh:12-117]()

---

## NCCL Communication Configuration

NVIDIA Collective Communications Library (NCCL) provides optimized GPU-to-GPU communication primitives. The verl-recipe framework allows configuration of NCCL parameters to accommodate different model sizes and network latencies.

### Timeout Settings
The `nccl_timeout` parameter controls how long NCCL operations wait. Larger models (e.g., Qwen3-30B) using Megatron parallelism often require extended timeouts to avoid watchdog triggers during heavy collective operations [low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh:94]().

### Parallelism Constraints
In certain FP8-E2E configurations, `pipeline_model_parallel_size=1` (PP=1) is required to prevent deadlocks during the backward pass on `PIPELINE_MODEL_PARALLEL` NCCL collectives [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh:72-87]().

**Sources:** [low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh:94](), [low_precision/run_dapo_qwen3_moe_30b_megatron_trtllm_fp8e2e.sh:83-87]()

---

## CUDA Graphs

CUDA graphs capture sequences of GPU operations into a reusable execution graph, reducing kernel launch overhead.

### Configuration
In `verl-tinker`, CUDA graphs can be traced via the Nsight Systems integration:

```yaml
global_profiler:
  global_tool_config:
    nsys:
      controller_nsight_options:
        cuda-graph-trace: "graph"
      worker_nsight_options:
        cuda-graph-trace: "graph"
```
[fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:196-207]()

**Sources:** [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:196-207]()

---

## Profiling Infrastructure

verl-recipe supports multiple profiling backends to identify performance bottlenecks.

### Nsight Systems Profiling
Provides timeline visualization of CUDA kernels and memory transfers.

```yaml
global_profiler:
  tool: nsys
  steps: [5, 10, 15]
  global_tool_config:
    nsys:
      controller_nsight_options:
        trace: "cuda,nvtx,cublas,ucx"
        cuda-memory-usage: "true"
```
[fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:172-200]()

### PyTorch and Memory Profiler
The PyTorch profiler and memory profiler capture kernel execution times and allocation traces.

```yaml
actor_rollout_ref:
  actor:
    profiler:
      enable: true
      tool_config:
        torch:
          contents: [cuda, cpu]
```
[verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-28]()

**Sources:** [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:172-234](), [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-51]()

---

## GPU Memory Management

### Dynamic Batching and Token Budgets
To maximize throughput without OOMs, verl-recipe uses dynamic batching where the `micro_batch_size` is calculated based on a maximum token length per GPU (`ppo_max_token_len_per_gpu`) [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:74-76]().

### Parameter and Optimizer Offloading
For large models like Qwen3-30B, CPU offloading of parameters, gradients, and optimizer states is frequently enabled to fit training on limited GPU memory [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:156-158](), [low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh:126-127]().

### Implementation Mapping

The following diagram associates system optimization concepts with their specific configuration keys in the codebase.

**Optimization Mapping Diagram**
```mermaid
graph TD
    subgraph "Precision Optimizations"
        FP8_E2E["FP8 End-to-End"]
        FP8_ROLL["FP8 Rollout Only"]
        TE_CFG["Transformer Engine Config"]
    end

    subgraph "Code Entities"
        ACTOR_FP8["actor_rollout_ref.actor.megatron.override_transformer_config.fp8"]
        ROLLOUT_Q["actor_rollout_ref.rollout.quantization"]
        OPTIM_FP8["actor_rollout_ref.actor.optim.override_optimizer_config.fp8_recipe"]
    end

    FP8_E2E --> ACTOR_FP8
    FP8_E2E --> ROLLOUT_Q
    FP8_E2E --> OPTIM_FP8
    FP8_ROLL --> ROLLOUT_Q
    TE_CFG --> ACTOR_FP8

    subgraph "Memory Optimizations"
        OFFLOAD["CPU Offloading"]
        DYN_BSZ["Dynamic Batching"]
        REM_PAD["Remove Padding"]
    end

    subgraph "Code Configs"
        PARAM_OFF["actor_rollout_ref.actor.megatron.param_offload"]
        TOKEN_LEN["actor_rollout_ref.actor.ppo_max_token_len_per_gpu"]
        PAD_OPT["actor_rollout_ref.model.use_remove_padding"]
    end

    OFFLOAD --> PARAM_OFF
    DYN_BSZ --> TOKEN_LEN
    REM_PAD --> PAD_OPT
```
**Sources:** [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:95-100, 156-168](), [low_precision/run_dapo_qwen3_moe_30b_fsdp_fp8_rollout.sh:117, 121-127]()

---

## GPU Performance Features Summary

| Feature | Key Function/Config | Role |
| :--- | :--- | :--- |
| **FP8 Training** | `override_transformer_config.fp8` | Enables Transformer Engine FP8 kernels [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:97]() |
| **FP8 Rollout** | `rollout.quantization=fp8` | Uses vLLM/TRT-LLM FP8 inference [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:100]() |
| **Fused Kernels** | `apply_rope_fusion=True` | Fuses RoPE calculations into a single kernel [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:131]() |
| **Offload** | `optimizer_offload=True` | Moves optimizer states to CPU memory [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:157]() |
| **Profiling** | `global_profiler.tool=nsys` | Activates Nsight Systems at specific steps [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:173]() |

**Sources:** [low_precision/run_dapo_qwen3_moe_30b_megatron_fp8e2e.sh:97-157](), [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:172-173]()

---

# Page: Recipe Examples

# Recipe Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



This document provides detailed walkthroughs of complete recipe implementations in the `verl-recipe` repository. Each recipe demonstrates different training approaches and features, with end-to-end examples including data preparation, training scripts, and expected results.

For information about the underlying training algorithms (PPO, PRIME, DAPO), see [Training Algorithms](#5). For the general structure of recipes, see [Recipe Anatomy](#2.3). For configuration details, see [Configuration System](#8).

---

## Overview of Available Recipes

The repository contains diverse recipe categories ranging from educational tutorials to advanced research methods for strategic tool use and multi-turn interaction.

```mermaid
graph TB
    subgraph "Educational & Performance"
        CharCount["char_count<br/>Tutorial for beginners<br/>Simple verification task"]
        HistoSpec["histoSpec<br/>Speculative decoding<br/>Historical response cache"]
    end
    
    subgraph "Agentic & Tool-Use"
        ReTool["ReTool<br/>Strategic tool use<br/>Sandbox interaction"]
        LangGraph["LangGraph Agent<br/>Multi-turn ReactAgent<br/>MathExpression tools"]
    end
    
    subgraph "Advanced Research"
        SPO["spo<br/>Single-stream Policy Optimization<br/>Thompson Sampling"]
        DanceGRPO["DanceGRPO<br/>Diffusion RL<br/>Image/Video Generation"]
    end
    
    CharCount -->|"Learn basics"| ReTool
    CharCount -->|"Learn basics"| LangGraph
    ReTool -->|"Advanced RL"| SPO
```

Sources: [char_count/README.md:1-8](), [retool/README.md:9-25](), [spo/README.md:1-16]()

---

## 7.1 char_count Recipe (Tutorial)

The `char_count` recipe is a beginner-friendly tutorial demonstrating the complete RLVR pipeline using a simple character counting task. It can be trained on consumer hardware with only 8GB GPU memory using a tiny model like `SmolLM2-135M` [char_count/README.md:7-9]().

### 7.1.1 Task Overview and Dataset
The task requires counting occurrences of a specific character in a hyphenated word. The recipe uses Chain-of-Thought (CoT) format to teach the model step-by-step reasoning [char_count/README.md:10-21]().

### 7.1.2 Dataset Generation
The `create_dataset.py` script generates synthetic training data. It builds a hyphenated word by sampling characters uniformly and constructing a CoT response that lists each character with a comparison to the target [char_count/create_dataset.py:34-83]().

**Key Functions**:
- `generate_random_char()`: Samples `chr(97 + random.randint(0, 25))` [char_count/create_dataset.py:30-31]().
- `create_prompt_response()`: Constructs the prompt and CoT response with a `\boxed{}` answer [char_count/create_dataset.py:34-83]().

### 7.1.3 Supervised Fine-Tuning
The `train_sft.sh` script trains the base model. It supports both `fsdp` and `megatron` backends [char_count/train_sft.sh:9-10]().
- **Entrypoint**: `-m verl.trainer.sft_trainer` [char_count/train_sft.sh:4]().
- **Optimizations**: Uses `no_padding` mode and `use_remove_padding=True` for efficiency [char_count/train_sft.sh:25-27]().

### 7.1.4 GRPO Training
The `train_grpo.sh` script performs RL using `algorithm.adv_estimator=grpo` [char_count/train_grpo.sh:5]().
- **Group Sampling**: Uses `actor_rollout_ref.rollout.n=8` to generate 8 responses per prompt for relative advantage estimation [char_count/train_grpo.sh:29]().
- **Memory**: Enables `param_offload` and `optimizer_offload` to fit in small GPUs [char_count/train_grpo.sh:24-25]().

### 7.1.5 Reward Function
The `char_count_reward_function` in `reward_function.py` extracts the `\boxed{}` content using `math_reward.last_boxed_only_string` and returns a binary score (1 for correct, 0 for incorrect) [char_count/reward_function.py:22-31]().

Sources: [char_count/README.md:1-64](), [char_count/create_dataset.py:1-198](), [char_count/train_sft.sh:1-97](), [char_count/train_grpo.sh:1-45](), [char_count/reward_function.py:1-34]()

---

## 7.2 SPO Recipe
For details, see [SPO Recipe](#7.2). This recipe implements Single-stream Policy Optimization, which uses offline value estimates to improve sample efficiency by generating only one response per prompt during training.

---

## 7.3 HistoSpec Recipe
For details, see [HistoSpec Recipe](#7.3). This recipe implements model-free speculative decoding by caching historical responses in a suffix tree to accelerate the rollout phase.

---

## 7.4 Agentic and Multi-Turn Recipes
For details, see [Agentic and Multi-Turn Recipes](#7.4). This section covers recipes that implement complex agent loops:
- **LangGraph Agent**: Integration of ReactAgent loops with math tools.
- **NeMo Gym**: Retokenization drift handling for multi-environment training.
- **Atropos**: Environment-agnostic RL integration.
- **Partial Rollout**: Bubble reclamation for long-tail response generation.

---

## 7.5 Tool-Use and Code Execution Recipes
This category focuses on models interacting with external environments.

### 7.5.1 ReTool Recipe
`ReTool` focuses on strategic tool use via a "think-execute-feedback" cycle [retool/README.md:25]().
- **Custom Sandbox**: Implements `CustomSandboxFusionTool` which extracts Python code from markdown blocks and executes it asynchronously [retool/retool.py:30-59]().
- **Strategic Reward**: The `compute_score` function rewards correct answers but also provides a `tool_call_reward` to encourage the model to utilize the sandbox [retool/retool.py:83-96]().
- **Training**: Supports both GRPO (`run_qwen2-32b_dapo.sh`) and PPO (`run_qwen2-32b_ppo.sh`) [retool/README.md:50-62]().

For details, see [Tool-Use and Code Execution Recipes](#7.5).

Sources: [retool/retool.py:30-96](), [retool/README.md:1-67]()

---

## 7.6 Knowledge Distillation Recipes
For details, see [Knowledge Distillation Recipes](#7.6). Covers:
- **GKD Megatron**: Asynchronous on-policy distillation to eliminate pipeline bubbles.
- **DeepSeek R1 Reproduction**: Distillation and evaluation of reasoning models.

---

## 7.7 Diffusion Model Recipes (DanceGRPO)
For details, see [Diffusion Model Recipes (DanceGRPO)](#7.7). Explains RL for generative models:
- **DanceGRPO-FSDP**: Image generation scoring with HPSv3.
- **DanceGRPO-MindSpeed-MM**: Video generation RL on NPU backends.

---

## 7.8 Representation and Exploration Recipes
For details, see [Representation and Exploration Recipes](#7.8). Covers research-oriented topics:
- **rep_exp**: Representation-based exploration using elliptical projections.
- **CollabLLM**: Multi-turn collaboration training.

---

## Recipe Mapping: Natural Language to Code Space

The following diagrams map conceptual components to specific code entities within the recipes.

### Multi-Turn Tool Interaction Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        Thought["Thinking Step"]
        Action["Tool Call"]
        Observation["Sandbox Result"]
        Score["Reward Logic"]
    end

    subgraph "Code Entity Space"
        CustomTool["CustomSandboxFusionTool.execute<br/>(retool/retool.py:36)"]
        ToolConfig["sandbox_fusion_tool_config.yaml<br/>(retool/run_qwen2-32b_ppo.sh:17)"]
        ScoreFn["compute_score<br/>(retool/retool.py:83)"]
        MultiTurn["rollout.multi_turn.enable=True<br/>(retool/run_qwen2-32b_ppo.sh:95)"]
    end

    Thought --> MultiTurn
    Action --> CustomTool
    Action --> ToolConfig
    Observation --> CustomTool
    Score --> ScoreFn
```
Sources: [retool/retool.py:30-96](), [retool/run_qwen2-32b_ppo.sh:1-123]()

### Dataset Processing Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        RawData["Raw Parquet Files"]
        PromptFormat["Prompt Template"]
        AnswerExtraction["Answer Extraction"]
    end

    subgraph "Code Entity Space"
        DatasetClass["CustomRLHFDataset<br/>(retool/retool.py:62)"]
        MapFn["map_fn / map_fn2<br/>(retool/retool_dataset_utils.py:18-34)"]
        AnswerFmt["answer_format<br/>(retool/retool_dataset_utils.py:15)"]
        ExtractBox["math_reward.last_boxed_only_string<br/>(char_count/reward_function.py:24)"]
    end

    RawData --> DatasetClass
    PromptFormat --> MapFn
    PromptFormat --> AnswerFmt
    AnswerExtraction --> ExtractBox
```
Sources: [retool/retool.py:62-78](), [retool/retool_dataset_utils.py:15-38](), [char_count/reward_function.py:24]()

---

# Page: char_count Recipe (Tutorial)

# char_count Recipe (Tutorial)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



## Purpose and Scope

This page provides a complete beginner-friendly tutorial for training a reinforcement learning model using the `verl-recipe` framework. The `char_count` recipe demonstrates the full pipeline from dataset generation through supervised fine-tuning (SFT) to GRPO-based reinforcement learning training. This tutorial uses a simple character counting task that can be trained on consumer-grade hardware (8GB GPU) with a tiny model.

**Scope**: This page covers the end-to-end workflow for the `char_count` recipe, including dataset creation, SFT training, GRPO training, and custom reward function implementation. For detailed information, see the following child pages:
- [Task Overview and Dataset](#7.1.1) — Explain the char count task, Chain of Thought format, and dataset structure.
- [Dataset Generation](#7.1.2) — Detail `create_dataset.py`: prompt/response generation, SFT vs RL format, train/test split.
- [Supervised Fine-Tuning](#7.1.3) — Explain `train_sft.sh`: FSDP vs Megatron backends, optimization parameters, checkpoint merging.
- [GRPO Training](#7.1.4) — Detail `train_grpo.sh`: GRPO advantage estimator, rollout configuration, training parameters.
- [Reward Function](#7.1.5) — Explain `char_count_reward_function`: boxed answer extraction, binary reward logic.

**Target Audience**: Beginners to RL fine-tuning who want to understand the complete workflow with a minimal working example.

## Task Overview

The `char_count` task asks a language model: "How many {char} are there in word {word}?" The model must count character occurrences using a Chain-of-Thought (CoT) format that lists each character comparison before outputting the final answer in a `\boxed{N}` format [char_count/README.md:10-21]().

**Key Design Choices**:
- Words use dashes between characters (e.g., "n-i-n-e") to ensure consistent tokenization [char_count/README.md:24]().
- Ground truth labels are embedded in the dataset for verification [char_count/create_dataset.py:168]().
- Task is fully deterministic and verifiable [char_count/README.md:26]().
- Difficulty scales with word length, typically 5-20 characters [char_count/create_dataset.py:92]().

**Sources**: [char_count/README.md:1-23](), [char_count/create_dataset.py:27-83]()

## Complete Pipeline Architecture

The following diagram shows the end-to-end pipeline from dataset creation to trained model:

### Workflow Diagram

```mermaid
graph TB
    subgraph "Dataset Generation Phase"
        CreateScript["create_dataset.py"]
        RandomGen["generate_random_char()<br/>create_prompt_response()"]
        SFTData["SFT Dataset<br/>~/data/char_count/sft/<br/>train.parquet, test.parquet"]
        RLData["RL Dataset<br/>~/data/char_count/rl/<br/>train.parquet, test.parquet"]
        
        CreateScript --> RandomGen
        RandomGen --> SFTData
        RandomGen --> RLData
    end
    
    subgraph "Supervised Fine-Tuning Phase"
        TrainSFT["train_sft.sh<br/>verl.trainer.sft_trainer"]
        FSDPConfig["FSDP Config<br/>ulysses_sequence_parallel_size<br/>fsdp_size"]
        MegatronConfig["Megatron Config<br/>tensor_model_parallel_size<br/>pipeline_model_parallel_size"]
        SFTCheckpoint["SFT Checkpoint<br/>~/experiments/char_count/models/sft/<br/>global_step_140"]
        Merger["verl.model_merger<br/>merge --backend"]
        HFCheckpoint["HuggingFace Format<br/>global_step_140/huggingface/"]
        
        SFTData --> TrainSFT
        TrainSFT --> FSDPConfig
        TrainSFT --> MegatronConfig
        FSDPConfig --> SFTCheckpoint
        MegatronConfig --> SFTCheckpoint
        SFTCheckpoint --> Merger
        Merger --> HFCheckpoint
    end
    
    subgraph "GRPO Training Phase"
        TrainGRPO["train_grpo.sh<br/>verl.trainer.main_ppo"]
        GRPOAdv["algorithm.adv_estimator=grpo"]
        VLLMRollout["actor_rollout_ref.rollout<br/>name=vllm<br/>n=8 responses"]
        RewardFunc["custom_reward_function<br/>char_count_reward_function"]
        ActorUpdate["actor_rollout_ref.actor<br/>ppo_mini_batch_size=16<br/>lr=1e-6"]
        FinalCheckpoint["Final Model<br/>GRPO trained"]
        
        RLData --> TrainGRPO
        HFCheckpoint --> TrainGRPO
        TrainGRPO --> GRPOAdv
        TrainGRPO --> VLLMRollout
        TrainGRPO --> RewardFunc
        TrainGRPO --> ActorUpdate
        GRPOAdv --> FinalCheckpoint
        VLLMRollout --> FinalCheckpoint
        RewardFunc --> FinalCheckpoint
        ActorUpdate --> FinalCheckpoint
    end
    
    subgraph "Reward Computation"
        RewardModule["reward_function.py<br/>char_count_reward_function()"]
        MathReward["math_reward.last_boxed_only_string()<br/>math_reward.remove_boxed()"]
        BinaryReward["Binary Reward<br/>1 if correct<br/>0 otherwise"]
        
        RewardFunc --> RewardModule
        RewardModule --> MathReward
        MathReward --> BinaryReward
    end
```

**Sources**: [char_count/README.md:24-64](), [char_count/create_dataset.py:86-198](), [char_count/train_sft.sh:1-97](), [char_count/train_grpo.sh:1-45](), [char_count/reward_function.py:1-34]()

## Prerequisites and Setup

### Installation

Install `verl` with the specific version required by this recipe [char_count/README.md:32-34]():

```bash
pip install verl==0.6.1
```

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU Memory | 8GB | 16GB+ |
| Model Size | 135M parameters | 135M-1B parameters |
| Storage | 5GB | 10GB |

The task is designed for tiny models like `SmolLM2-135M` to run on consumer hardware [char_count/README.md:8]().

### Directory Structure

The recipe scripts default to the following directory layout:

```
~/data/char_count/
├── sft/
│   ├── train.parquet
│   └── test.parquet
└── rl/
    ├── train.parquet
    └── test.parquet

~/experiments/char_count/models/
├── sft/
│   ├── fsdp/
│   │   └── global_step_140/
│   │       └── huggingface/
│   └── megatron/
│       └── global_step_140/
│           └── huggingface/
```

**Sources**: [char_count/train_sft.sh:6-7,71](), [char_count/train_grpo.sh:6-7,13](), [char_count/create_dataset.py:93]()

## Dataset Generation

The `create_dataset.py` script generates synthetic data for both SFT and RL phases. For details, see [Dataset Generation](#7.1.2).

### Code Entity Mapping

```mermaid
graph LR
    MainScript["create_dataset.py<br/>__main__ block"]
    GenChar["generate_random_char()<br/>returns random char a-z"]
    CreatePR["create_prompt_response()<br/>generates word and CoT"]
    
    SFTFormat["SFT Format<br/>messages: [{role, content}]"]
    RLFormat["RL Format<br/>prompt, reward_model, extra_info"]
    
    ParquetSFT["sft/train.parquet"]
    ParquetRL["rl/train.parquet"]
    
    MainScript --> GenChar
    MainScript --> CreatePR
    CreatePR --> SFTFormat
    CreatePR --> RLFormat
    SFTFormat --> ParquetSFT
    RLFormat --> ParquetRL
```

**Sources**: [char_count/create_dataset.py:30-198]()

## Supervised Fine-Tuning (SFT)

The SFT phase teaches the model the basic Chain-of-Thought format. For details, see [Supervised Fine-Tuning](#7.1.3).

The `train_sft.sh` script supports `fsdp` and `megatron` backends [char_count/train_sft.sh:9](). After training, checkpoints must be merged into HuggingFace format using `verl.model_merger` before RL training [char_count/README.md:50-58]().

**Expected Results**: After 1 epoch, the validation score is typically around **0.435** [char_count/README.md:48]().

**Sources**: [char_count/train_sft.sh:1-97](), [char_count/README.md:43-58]()

## GRPO Training

GRPO (Group Relative Policy Optimization) is used to further improve the model's reasoning accuracy without a critic model. For details, see [GRPO Training](#7.1.4).

### Key Configuration

The `train_grpo.sh` script invokes `verl.trainer.main_ppo` with the following key settings [char_count/train_grpo.sh:4-5,29]():
- `algorithm.adv_estimator=grpo`: Enables the GRPO advantage estimator.
- `actor_rollout_ref.rollout.n=8`: Generates 8 responses per prompt for relative comparison.
- `custom_reward_function.path=./reward_function.py`: Links the verification logic.

**Expected Results**: After 2 epochs, the validation score typically improves to around **0.6** [char_count/README.md:64]().

**Sources**: [char_count/train_grpo.sh:1-45](), [char_count/README.md:60-64]()

## Reward Function

The reward function provides a binary signal (0 or 1) by verifying if the model's final boxed answer matches the ground truth. For details, see [Reward Function](#7.1.5).

The implementation in `reward_function.py` utilizes `verl.utils.reward_score.math_reward` utilities to parse the model output [char_count/reward_function.py:19-27]().

**Sources**: [char_count/reward_function.py:1-34]()

## Running the Recipe

To execute the full pipeline:

1. **Dataset Generation**: `python3 create_dataset.py` [char_count/README.md:39]()
2. **SFT Training**: `BACKEND=fsdp bash train_sft.sh` [char_count/README.md:45]()
3. **Merge Checkpoint**: `python3 -m verl.model_merger merge --backend fsdp ...` [char_count/README.md:54]()
4. **GRPO Training**: `bash train_grpo.sh` [char_count/README.md:62]()

**Sources**: [char_count/README.md:29-64]()

---

# Page: Task Overview and Dataset

# Task Overview and Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



## Purpose and Scope

This page introduces the character counting task used in the `char_count` recipe, explains the Chain-of-Thought (CoT) dataset format, and documents the dataset structure. This recipe serves as a beginner-friendly tutorial for Reinforcement Learning with Verifiable Rewards (RLVR) using the `verl` framework. For information about training with this dataset, see [Supervised Fine-Tuning](#7.1.3) and [GRPO Training](#7.1.4). For details about the reward function that evaluates model outputs, see [Reward Function](#7.1.5).

## Character Counting Task

The `char_count` recipe implements a simple NLP task designed for beginners to understand RLVR. The task asks a language model to count the occurrences of a specific character within a word.

**Task Definition**: Given a target character and a word, count how many times the character appears in the word.

**Prompt Format**: `"How many {char} are there in word {word}?"` [char_count/create_dataset.py:27]()

The task has several characteristics that make it ideal for learning:
- **Verifiable**: The answer can be programmatically checked using rule-based logic [char_count/reward_function.py:22-34]().
- **Minimal compute**: Can be trained on a consumer GPU with 8GB memory using small models like `SmolLM2-135M` [char_count/README.md:7-9]().
- **Controllable difficulty**: Word length and answer distribution can be configured via command-line arguments [char_count/create_dataset.py:89-93]().
- **Interpretable**: The reasoning process is transparent and easy to validate via CoT steps.

**Sources**: [char_count/README.md:1-28](), [char_count/create_dataset.py:16-27]()

### Design Decisions

The task implementation includes specific design choices to facilitate learning:

| Aspect | Implementation | Rationale |
|--------|---------------|-----------|
| Character separator | Dashes between chars (`n-i-n-e`) | Ensures consistent tokenization—each character typically becomes a single token [char_count/README.md:24-25](). |
| Word generation | Random sampling from `a-z` | Creates uniform distribution, not limited to dictionary words [char_count/create_dataset.py:30-31](). |
| Answer distribution | Uniform within configurable range | Prevents bias toward specific counts [char_count/create_dataset.py:37-38](). |
| Output format | `\boxed{answer}` | Standard format for verifiable rewards in math-like tasks [char_count/README.md:13-21](). |

**Sources**: [char_count/README.md:19-28](), [char_count/create_dataset.py:30-60]()

## Chain-of-Thought Format

The dataset uses a Chain-of-Thought (CoT) format that teaches the model to solve the problem step-by-step. Each step compares one character from the word against the target character.

### CoT Structure

```text
Question: How many n are there in word n-i-n-e?
Answer:
n = n
i != n
n = n
e != n
\boxed{2} n in n-i-n-e.
```

**CoT Components**:
1. **Character comparison steps**: Each character is compared using `=` (match) or `!=` (no match) [char_count/create_dataset.py:66-75]().
2. **Final answer**: Wrapped in `\boxed{count}` format, followed by a summary statement [char_count/create_dataset.py:77-79]().

**Sources**: [char_count/README.md:10-21](), [char_count/create_dataset.py:64-83]()

### CoT Generation Flow

```mermaid
graph TB
    subgraph "create_prompt_response [char_count/create_dataset.py:34-83]"
        A["generate_random_char()"] --> B["Generate target_char"]
        B --> C["Create target_count_number<br/>(random.randint)"]
        C --> D["Build char_lst:<br/>Add target_char × target_count_number"]
        D --> E["Add random non-target chars"]
        E --> F["random.shuffle(char_lst)"]
        F --> G["word = '-'.join(char_lst)"]
        
        G --> H["prompt_template.format()"]
        
        G --> I["Generate CoT steps"]
        I --> J["For each char:<br/>char != target_char OR<br/>char = target_char"]
        J --> K["conclusion = '\\boxed{number}'"]
        K --> L["final_answer = '\\n'.join(steps)"]
        
        H --> M["Return (prompt, final_answer)"]
        L --> M
    end
```

**Sources**: [char_count/create_dataset.py:34-83]()

## Dataset Structure

The generation process creates two formats: one for Supervised Fine-Tuning (SFT) and one for Reinforcement Learning (RL).

### SFT Dataset Format

The SFT dataset uses a message-based format compatible with `verl.trainer.sft_trainer` [char_count/train_sft.sh:4]():

```python
{
    "messages": [
        [
            {"role": "user", "content": "How many n are there in word n-i-n-e?"},
            {"role": "assistant", "content": "n = n\ni != n\nn = n\ne != n\n\\boxed{2} n in n-i-n-e."}
        ]
    ]
}
```

**Sources**: [char_count/create_dataset.py:116-133]()

### RL Dataset Format

The RL dataset includes metadata required by `verl.trainer.main_ppo` [char_count/train_grpo.sh:4]():

```python
{
    "prompt": [[{"role": "user", "content": "..."}]],
    "data_source": ["char_count"],
    "ability": ["other"],
    "reward_model": [{"style": "rule", "ground_truth": "2"}],
    "extra_info": [{"response": "n = n\ni != n\n..."}]
}
```

**RL Dataset Fields**:

| Field | Purpose |
|-------|---------|
| `prompt` | User message in chat format for rollouts [char_count/create_dataset.py:164](). |
| `data_source` | Dataset identifier used by reward managers [char_count/create_dataset.py:165](). |
| `reward_model` | Contains `ground_truth` extracted via `remove_boxed` [char_count/create_dataset.py:167-169](). |
| `extra_info` | Stores the original CoT response for reference [char_count/create_dataset.py:170](). |

**Sources**: [char_count/create_dataset.py:148-188]()

### Dataset Processing and Output

```mermaid
graph TB
    subgraph "Dataset Generation [char_count/create_dataset.py:86-198]"
        A["Generate full_output list"] --> B["random.shuffle()"]
        B --> C["Split 90% train / 10% test"]
        
        C --> D1["Build SFT DataFrame"]
        C --> D2["Build RL DataFrame"]
        
        D1 --> E1["messages key"]
        E1 --> F1["to_parquet('sft/train.parquet')"]
        
        D2 --> E2["prompt, reward_model keys"]
        E2 --> F2["to_parquet('rl/train.parquet')"]
    end
    
    subgraph "Training Scripts [char_count/]"
        F1 --> G1["train_sft.sh<br/>data.train_files"]
        F2 --> G2["train_grpo.sh<br/>data.train_files"]
    end
```

**Sources**: [char_count/create_dataset.py:103-198](), [char_count/train_sft.sh:6](), [char_count/train_grpo.sh:6]()

## Generating Training Data

### Running the Dataset Generator

The dataset is created using the `create_dataset.py` script [char_count/README.md:37-40]():

```bash
python3 create_dataset.py \
    --total_number 10000 \
    --min_length 5 \
    --max_length 20 \
    --data_path ~/data/char_count
```

**Command-line Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--total_number` | int | 10000 | Total examples to generate [char_count/create_dataset.py:90](). |
| `--min_length` | int | 5 | Minimum word length [char_count/create_dataset.py:91](). |
| `--max_length` | int | 20 | Maximum word length [char_count/create_dataset.py:92](). |
| `--data_path` | str | `~/data/char_count` | Output directory [char_count/create_dataset.py:93](). |

**Sources**: [char_count/create_dataset.py:86-101](), [char_count/README.md:37-41]()

### Code Entity Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `create_prompt_response()` | [char_count/create_dataset.py:34-83]() | Core logic for generating a single prompt and CoT response pair. |
| `generate_random_char()` | [char_count/create_dataset.py:30-31]() | Helper to sample characters from the lowercase alphabet. |
| `char_count_reward_function()` | [char_count/reward_function.py:22-34]() | Rule-based reward function that validates `solution_str` against `ground_truth`. |
| `math_reward.last_boxed_only_string()` | [char_count/reward_function.py:24]() | Utility to extract the final boxed answer from a model response. |

**Sources**: [char_count/create_dataset.py:30-83](), [char_count/reward_function.py:19-34]()

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



This page documents the dataset generation process for the `char_count` tutorial recipe. The `create_dataset.py` script generates synthetic training data in two formats: SFT (Supervised Fine-Tuning) format with conversational messages, and RL (Reinforcement Learning) format with structured prompt/reward fields. For the overall task description and problem formulation, see [7.1.1 Task Overview and Dataset]().

## Script Overview

The dataset generation script is located at [char_count/create_dataset.py:1-198]() and can be executed with:

```bash
python3 create_dataset.py \
    --total_number 10000 \
    --min_length 5 \
    --max_length 20 \
    --data_path ~/data/char_count
```

The script generates random word-character pairs with corresponding Chain-of-Thought (CoT) solutions, then splits them into train (90%) and test (10%) sets. It outputs four parquet files:
- `~/data/char_count/sft/train.parquet` - SFT training set
- `~/data/char_count/sft/test.parquet` - SFT test set
- `~/data/char_count/rl/train.parquet` - RL training set
- `~/data/char_count/rl/test.parquet` - RL test set

**Sources:** [char_count/create_dataset.py:86-198](), [char_count/README.md:32-41]()

## Prompt and Response Generation

### Random Sample Generation

The core generation logic is implemented in the `create_prompt_response()` function [char_count/create_dataset.py:34-83](). The function produces examples by sampling from uniform distributions for word length and target character counts.

**Natural Language Space to Code Entity Space: Generation Pipeline**

```mermaid
graph TB
    Start["create_prompt_response(min_length, max_length)"]
    RandLen["Generate random word_length<br/>random.randint(min_length, max_length)"]
    RandCount["Generate random target_count_number<br/>random.randint(1, word_length)"]
    PickChar["Pick random target_char<br/>generate_random_char()"]
    
    AddTarget["Add target_char to char_lst<br/>target_count_number times"]
    AddOthers["Add random chars != target_char<br/>(word_length - target_count_number) times"]
    Shuffle["random.shuffle(char_lst)"]
    Join["'-'.join(char_lst)"]
    
    BuildPrompt["Build prompt using prompt_template"]
    BuildCoT["Build Chain-of-Thought list"]
    BoxAnswer["Append \boxed{number} conclusion"]
    
    Return["Return (prompt, final_answer)"]
    
    Start --> RandLen
    RandLen --> RandCount
    RandCount --> PickChar
    PickChar --> AddTarget
    AddTarget --> AddOthers
    AddOthers --> Shuffle
    Shuffle --> Join
    Join --> BuildPrompt
    BuildPrompt --> BuildCoT
    BuildCoT --> BoxAnswer
    BoxAnswer --> Return
```

The algorithm ensures uniform distribution of both word lengths and answer counts by first determining the target count, then constructing a word that contains exactly that many occurrences [char_count/create_dataset.py:36-43]().

**Sources:** [char_count/create_dataset.py:30-83]()

### Chain-of-Thought Format

Each response follows a structured CoT format that lists each character and its comparison to the target [char_count/create_dataset.py:64-79]():

```text
n = n.
i != n.
n = n.
e != n.
\boxed{2} n in n-i-n-e.
```

The CoT construction logic [char_count/create_dataset.py:64-81]():
1. Iterates through each character in `char_lst`.
2. Compares to `target_char` using `!=` or `=`.
3. Increments a `number` counter for matches.
4. Appends a `\boxed{}` conclusion containing the final count and the full word.

This intermediate reasoning format helps the model learn the counting process rather than just memorizing answers.

**Sources:** [char_count/create_dataset.py:64-83](), [char_count/README.md:11-25]()

## Dataset Formats

### SFT Format

The SFT dataset uses a conversational message format compatible with the verl SFT trainer [char_count/create_dataset.py:116-133]().

**Natural Language Space to Code Entity Space: SFT Schema**

```mermaid
graph LR
    subgraph "SFT Parquet Schema"
        Root["pd.DataFrame(data=sft_train_dataset)"]
        Messages["'messages' column"]
        MsgList["List of message dicts"]
        User["{'role': 'user', 'content': o[0]}"]
        Assistant["{'role': 'assistant', 'content': o[1]}"]
        
        Root --> Messages
        Messages --> MsgList
        MsgList --> User
        MsgList --> Assistant
    end
```

Each row contains a `messages` field with two entries:
- **User message**: The prompt ("How many X are there in word Y?").
- **Assistant message**: The full CoT response with the boxed answer.

This format is used by `verl.trainer.sft_trainer` as configured in [char_count/train_sft.sh:75-84]().

**Sources:** [char_count/create_dataset.py:116-145](), [char_count/train_sft.sh:6-7](), [char_count/train_sft.sh:75-84]()

### RL Format

The RL dataset contains structured fields required by the PPO/GRPO trainer [char_count/create_dataset.py:147-198]().

| Field | Type | Purpose | Example Value |
|-------|------|---------|---------------|
| `prompt` | List[Dict] | User message in conversational format | `[{"role": "user", "content": "How many n..."}]` |
| `data_source` | String | Dataset identifier for reward routing | `"char_count"` |
| `ability` | String | Task category | `"other"` |
| `reward_model` | Dict | Reward computation metadata | `{"style": "rule", "ground_truth": "2"}` |
| `extra_info` | Dict | Additional metadata for debugging | `{"response": "n = n\ni != n\n..."}` |

The `reward_model` field specifies a rule-based reward with the ground truth extracted from the boxed answer [char_count/create_dataset.py:167-169](). The extraction utilizes `last_boxed_only_string` and `remove_boxed` from `verl.utils.reward_score.math_reward` [char_count/create_dataset.py:152-169]().

This ground truth is later used by `char_count_reward_function` [char_count/reward_function.py:22-31]() to verify correctness during RL training.

**Sources:** [char_count/create_dataset.py:147-198](), [char_count/reward_function.py:22-31](), [char_count/train_grpo.sh:6-7]()

## Data Flow and Usage

The generated datasets are consumed by two training stages:

1.  **SFT Stage**: [char_count/train_sft.sh:6-8]() reads from the `sft/` directory, training the model to produce CoT responses.
2.  **RL Stage**: [char_count/train_grpo.sh:6-7]() reads from the `rl/` directory, optimizing for reward using the GRPO algorithm [char_count/train_grpo.sh:4-5]().

The same train/test split (90/10) is maintained across both formats to ensure consistency between SFT and RL evaluation [char_count/create_dataset.py:111-114]().

**Sources:** [char_count/create_dataset.py:103-198](), [char_count/train_sft.sh:6-8](), [char_count/train_grpo.sh:4-7]()

## Implementation Details

### Character and Word Generation

The word construction ensures diversity and correctness:
1.  **Target character selection**: `generate_random_char()` returns `chr(97 + random.randint(0, 25))` for uniform sampling from 'a' to 'z' [char_count/create_dataset.py:30-31]().
2.  **Filler generation**: Adds remaining characters, explicitly checking `char != target_char` to avoid accidental duplicates [char_count/create_dataset.py:49-54]().
3.  **Dash separation**: `"-".join(char_lst)` creates consistent tokenization, making it easier for the model to distinguish individual characters [char_count/create_dataset.py:59](), [char_count/README.md:24-25]().

### File Output and Directory Structure

The script creates directories and writes parquet files using pandas [char_count/create_dataset.py:136-198](). The resulting directory structure is:
```text
~/data/char_count/
├── sft/
│   ├── train.parquet
│   └── test.parquet
└── rl/
    ├── train.parquet
    └── test.parquet
```
The `.parquet` extension is included in `.gitignore` [.gitignore:125]() to prevent accidental commits of large data files.

**Sources:** [char_count/create_dataset.py:136-198](), [.gitignore:125]()

## Command-Line Arguments

The script accepts four command-line arguments [char_count/create_dataset.py:89-93]():

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--total_number` | int | 10000 | Total number of examples to generate |
| `--min_length` | int | 5 | Minimum word length (in characters) |
| `--max_length` | int | 20 | Maximum word length (in characters) |
| `--data_path` | str | `~/data/char_count` | Output directory for parquet files |

The `data_path` is expanded using `os.path.expanduser()` [char_count/create_dataset.py:101]() to handle the `~` home directory notation.

**Sources:** [char_count/create_dataset.py:86-101]()

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



## Purpose and Scope

This page documents the Supervised Fine-Tuning (SFT) phase of the `char_count` recipe, which trains a base language model to solve character counting problems using Chain-of-Thought reasoning. The SFT phase prepares the model for subsequent reinforcement learning with GRPO (documented in section 7.1.4).

The SFT phase uses the dataset generated in `create_dataset.py` (documented in section 7.1.2) to teach the model the task format and reasoning structure. After SFT, the model achieves approximately 43.5% validation accuracy, providing a solid foundation for further improvement through RL.

**Sources:** [char_count/README.md:7-9](), [char_count/README.md:43-44](), [char_count/README.md:60-64]()

## Training Pipeline Overview

The SFT training pipeline processes the generated Chain-of-Thought dataset through the `verl.trainer.sft_trainer` module, supporting two backend options for distributed training: FSDP and Megatron.

### Data Flow and System Components
The following diagram bridges the logical training flow to the specific code entities used in the recipe.

```mermaid
graph TB
    subgraph "Input Data Space"
        TrainData["train.parquet<br/>(Generated SFT dataset)"]
        TestData["test.parquet<br/>(Validation dataset)"]
    end
    
    subgraph "Code Entity: train_sft.sh"
        TrainSFT["train_sft.sh<br/>(Orchestration script)"]
        Backend{BACKEND<br/>Selection}
        FSDPConfig["FSDP_ENGINE_CONFIG<br/>(SP_SIZE, FSDP_SIZE, fsdp2)"]
        MegatronConfig["MEGATRON_ENGINE_CONFIG<br/>(TP_SIZE, PP_SIZE, VPP_SIZE)"]
    end
    
    subgraph "Code Entity: verl.trainer.sft_trainer"
        SFTTrainer["sft_trainer.py<br/>(Core training logic)"]
        Model["SmolLM2-135M-Instruct<br/>(Base model via MODEL_ID)"]
    end
    
    subgraph "Output Space"
        Checkpoints["CKPT_HOME<br/>(Sharded checkpoints)"]
        MergedModel["verl.model_merger<br/>(Merged HF Model)"]
    end
    
    TrainData --> TrainSFT
    TestData --> TrainSFT
    TrainSFT --> Backend
    Backend -->|"BACKEND=fsdp"| FSDPConfig
    Backend -->|"BACKEND=megatron"| MegatronConfig
    FSDPConfig --> SFTTrainer
    MegatronConfig --> SFTTrainer
    Model --> SFTTrainer
    SFTTrainer --> Checkpoints
    Checkpoints --> MergedModel
```

**Sources:** [char_count/README.md:38-53](), [char_count/train_sft.sh:4-97]()

## Running SFT Training

The SFT training is invoked through the `train_sft.sh` script with backend selection via environment variable:

```bash
# Using FSDP backend (default)
BACKEND=fsdp bash train_sft.sh

# Using Megatron backend
BACKEND=megatron bash train_sft.sh
```

The script automatically selects the appropriate configuration based on the `BACKEND` environment variable [char_count/train_sft.sh:61-69]().

**Sources:** [char_count/README.md:45-46](), [char_count/train_sft.sh:9-10](), [char_count/train_sft.sh:61-69]()

## Script Architecture

The script uses `torchrun` to launch the distributed training job, passing Hydra-style configuration overrides to the `sft_trainer` module.

```mermaid
graph TB
    subgraph "Entry Point"
        Torchrun["torchrun<br/>(Distributed launcher)<br/>--nproc-per-node=${NUM_TRAINERS}"]
    end
    
    subgraph "Module Selection"
        Entrypoint["ENTRYPOINT<br/>-m verl.trainer.sft_trainer"]
    end
    
    subgraph "Configuration Overrides"
        DataConfig["data.*<br/>(Dataset paths, batch size, tokenization)"]
        ModelConfig["model.*<br/>(Model path, padding config)"]
        EngineConfig["engine.*, optim.*<br/>(Backend-specific parallelism)"]
        TrainerConfig["trainer.*<br/>(Epochs, checkpointing, logging)"]
    end
    
    Torchrun --> Entrypoint
    Entrypoint --> DataConfig
    Entrypoint --> ModelConfig
    Entrypoint --> EngineConfig
    Entrypoint --> TrainerConfig
```

**Sources:** [char_count/train_sft.sh:4-5](), [char_count/train_sft.sh:74-97]()

## Backend Configurations

### FSDP Backend
FSDP (Fully Sharded Data Parallel) is the default backend, suitable for single-node training. The configuration `FSDP_ENGINE_CONFIG` is defined in [char_count/train_sft.sh:29-41]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `engine` | `fsdp` | Backend selection |
| `optim` | `fsdp` | Optimizer backend |
| `optim.lr` | `2e-5` | Learning rate |
| `optim.lr_warmup_steps_ratio` | `0.01` | Warmup ratio |
| `optim.weight_decay` | `0.1` | Weight decay for regularization |
| `optim.betas` | `[0.9, 0.95]` | Adam beta parameters |
| `optim.clip_grad` | `1.0` | Gradient clipping threshold |
| `engine.ulysses_sequence_parallel_size` | `1` | Sequence parallelism degree |
| `engine.strategy` | `fsdp2` | FSDP strategy version |
| `engine.fsdp_size` | `1` | FSDP sharding degree |

### Megatron Backend
Megatron-LM provides advanced parallelism options. The configuration `MEGATRON_ENGINE_CONFIG` is defined in [char_count/train_sft.sh:44-59]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `engine` | `megatron` | Backend selection |
| `optim` | `megatron` | Optimizer backend |
| `optim.lr` | `2e-5` | Learning rate |
| `optim.lr_warmup_init` | `0` | Initial warmup learning rate |
| `optim.lr_decay_style` | `cosine` | LR decay schedule |
| `optim.min_lr` | `2e-6` | Absolute minimum learning rate |
| `engine.tensor_model_parallel_size` | `1` | Tensor parallelism degree |
| `engine.pipeline_model_parallel_size` | `1` | Pipeline parallelism degree |
| `engine.virtual_pipeline_model_parallel_size` | `null` | Virtual pipeline stages |

**Sources:** [char_count/train_sft.sh:29-59]()

## Data and Model Configuration

The training script configures data loading and model parameters passed to `verl.trainer.sft_trainer` [char_count/train_sft.sh:76-86]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `data.train_files` | `TRAIN_FILES` | Training dataset path |
| `data.val_files` | `TEST_FILES` | Validation dataset path |
| `data.train_batch_size` | `64` | Batch size for training |
| `data.max_length` | `256` | Maximum sequence length |
| `data.pad_mode` | `no_padding` | Padding strategy |
| `data.use_dynamic_bsz` | `True` | Enable dynamic batch sizing |
| `data.max_token_len_per_gpu` | `1792` | Max tokens per GPU for dynamic batching |
| `model.path` | `MODEL_ID` | Base model (SmolLM2-135M-Instruct) |
| `model.use_remove_padding` | `True` | Remove padding tokens for efficiency |

**Sources:** [char_count/train_sft.sh:6-7](), [char_count/train_sft.sh:14](), [char_count/train_sft.sh:76-86]()

## Checkpoint Management

### Checkpoint Storage
During training, checkpoints are saved to backend-specific directories defined by `CKPT_HOME` [char_count/train_sft.sh:71-72]():

```
$HOME/experiments/char_count/models/sft/
├── fsdp/
│   └── global_step_140/
└── megatron/
    └── global_step_140/
```
The checkpoint at `global_step_140` corresponds to completion of 1 epoch [char_count/README.md:48]().

### Checkpoint Merging
After training, sharded checkpoints must be merged into a standard HuggingFace format using the `verl.model_merger` utility [char_count/README.md:50-58]().

```bash
# Example for FSDP
python3 -m verl.model_merger merge \
    --backend fsdp \
    --local_dir $CKPT_PATH \
    --target_dir $CKPT_PATH/huggingface/
```

```mermaid
graph LR
    subgraph "Sharded Checkpoint"
        Shard0["global_step_140/<br/>(Sharded model state)"]
    end
    
    subgraph "Code Entity: verl.model_merger"
        Merger["model_merger.py<br/>(merge --backend)"]
    end
    
    subgraph "HuggingFace Format"
        HF["huggingface/<br/>(pytorch_model.bin, config.json)"]
    end
    
    Shard0 --> Merger
    Merger --> HF
```

**Sources:** [char_count/README.md:50-58](), [char_count/train_sft.sh:71-72]()

## Training Results

After training for 1 epoch, the SFT model achieves approximately **43.5% validation accuracy** [char_count/README.md:48](). This merged checkpoint is used as the starting point for GRPO training by setting `actor_rollout_ref.model.path` in `train_grpo.sh` [char_count/train_grpo.sh:13]().

**Sources:** [char_count/README.md:48-49](), [char_count/train_grpo.sh:13]()

---

# Page: GRPO Training

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



This page details the GRPO (Group Relative Policy Optimization) training phase of the `char_count` tutorial. GRPO is a simplified variant of PPO that eliminates the critic model by computing advantages through group-based comparison of multiple responses per prompt. This page covers the [char_count/train_grpo.sh]() script configuration, GRPO-specific parameters, rollout setup, and training execution.

For information about the SFT training that precedes this step, see [7.1.3](). For details about the custom reward function used during training, see [7.1.5](). For a comprehensive comparison of GRPO with other advantage estimation methods, see [5.4]().

**Sources:** [char_count/train_grpo.sh:1-45](), [char_count/README.md:60-64]()

---

## GRPO Advantage Estimation

GRPO (Group Relative Policy Optimization) differs from standard PPO by eliminating the value function (critic model) and instead computing advantages through group-based normalization. For each prompt, the algorithm generates multiple responses (controlled by the `n` parameter), computes their rewards, and normalizes advantages within the group.

### Algorithm Overview

```mermaid
graph TB
    Prompt["Single Prompt"]
    Generate["Generate n Responses<br/>(actor_rollout_ref.rollout.n=8)"]
    Rewards["Compute Rewards<br/>Using custom_reward_function"]
    GroupNorm["Group-Based<br/>Advantage Normalization<br/>(advantages = rewards - mean)"]
    PolicyUpdate["Update Actor Policy<br/>Using PPO Loss"]
    
    Prompt --> Generate
    Generate --> Rewards
    Rewards --> GroupNorm
    GroupNorm --> PolicyUpdate
    
    Note1["No Critic Model"]
    Note2["No Value Function"]
    Note3["Advantages computed<br/>within response group"]
    
    Note1 -.-> GroupNorm
    Note2 -.-> GroupNorm
    Note3 -.-> GroupNorm
```

**Diagram: GRPO Advantage Computation Flow**

The key distinction is setting `algorithm.adv_estimator=grpo` in [char_count/train_grpo.sh:5](), which triggers group-based advantage estimation instead of GAE (Generalized Advantage Estimation) used in standard PPO.

**Mathematical Formulation:**

For a prompt $p$ with $n$ responses $\{r_1, r_2, ..., r_n\}$ and corresponding rewards $\{R_1, R_2, ..., R_n\}$:

$$A_i = R_i - \frac{1}{n}\sum_{j=1}^{n}R_j$$

Where $A_i$ is the advantage for response $r_i$. This approach assumes the mean reward within the group approximates the value function, eliminating the need for a separate critic model.

**Sources:** [char_count/train_grpo.sh:5](), [char_count/README.md:60-64]()

---

## Training Script Configuration

The [char_count/train_grpo.sh]() script invokes the main PPO training entrypoint with GRPO-specific configuration. The script is organized into distinct configuration sections.

```mermaid
graph LR
    subgraph "train_grpo.sh Execution"
        Entrypoint["python3 -m verl.trainer.main_ppo"]
        AlgConfig["Algorithm Config<br/>algorithm.adv_estimator=grpo"]
        DataConfig["Data Config<br/>data.train_files, data.train_batch_size"]
        ModelConfig["Actor/Rollout/Ref Config<br/>actor_rollout_ref.model.path"]
        TrainerConfig["Trainer Config<br/>trainer.total_epochs, trainer.logger"]
        CustomReward["Custom Reward Function<br/>custom_reward_function.path"]
    end
    
    Entrypoint --> AlgConfig
    Entrypoint --> DataConfig
    Entrypoint --> ModelConfig
    Entrypoint --> TrainerConfig
    Entrypoint --> CustomReward
```

**Diagram: Configuration Sections in train_grpo.sh**

**Sources:** [char_count/train_grpo.sh:1-45]()

### Entrypoint and Algorithm Configuration

The script uses the standard PPO training entrypoint with GRPO advantage estimation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Entrypoint | `verl.trainer.main_ppo` | Main PPO training loop |
| `algorithm.adv_estimator` | `grpo` | Enables group-based advantage estimation |
| `algorithm.use_kl_in_reward` | `False` | KL divergence not added to reward signal |

**Sources:** [char_count/train_grpo.sh:4-5](), [char_count/train_grpo.sh:32]()

### Data Configuration

The data configuration specifies training and validation datasets from the RL-formatted parquet files created by [char_count/create_dataset.py]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `data.train_files` | `~/data/char_count/rl/train.parquet` | Training prompts and ground truth |
| `data.val_files` | `~/data/char_count/rl/test.parquet` | Validation prompts and ground truth |
| `data.train_batch_size` | `128` | Number of prompts per training batch |
| `data.max_prompt_length` | `128` | Maximum prompt tokens |
| `data.max_response_length` | `128` | Maximum response tokens |
| `data.filter_overlong_prompts` | `False` | Do not filter long prompts |
| `data.truncation` | `error` | Raise error on truncation |

The RL dataset format includes:
- `prompt`: User message in list format [char_count/create_dataset.py:164]().
- `data_source`: Data provenance identifier [char_count/create_dataset.py:165]().
- `ability`: Task category [char_count/create_dataset.py:166]().
- `reward_model`: Contains `style` and `ground_truth` fields [char_count/create_dataset.py:167-169]().
- `extra_info`: Additional metadata [char_count/create_dataset.py:170]().

**Sources:** [char_count/train_grpo.sh:6-12](), [char_count/create_dataset.py:148-198]()

---

## Actor, Rollout, and Reference Model Configuration

The `actor_rollout_ref` configuration section defines the three core components: the actor (policy) model, rollout (generation) infrastructure, and reference model for KL divergence computation.

```mermaid
graph TB
    subgraph "actor_rollout_ref Configuration"
        Model["actor_rollout_ref.model.path<br/>SFT checkpoint"]
        
        subgraph "Actor (Training)"
            ActorOptim["actor.optim.lr=1e-6<br/>Low learning rate"]
            ActorBatch["actor.ppo_mini_batch_size=16<br/>actor.use_dynamic_bsz=True<br/>actor.ppo_max_token_len_per_gpu=5000"]
            ActorKL["actor.use_kl_loss=False<br/>actor.kl_loss_coef=0.0<br/>actor.entropy_coeff=0"]
            ActorMem["actor.fsdp_config.param_offload=True<br/>actor.fsdp_config.optimizer_offload=True"]
            ActorGrad["model.enable_gradient_checkpointing=True"]
        end
        
        subgraph "Rollout (Generation)"
            RolloutEngine["rollout.name=vllm"]
            RolloutTP["rollout.tensor_model_parallel_size=1"]
            RolloutN["rollout.n=8<br/>Generate 8 responses per prompt"]
            RolloutMem["rollout.gpu_memory_utilization=0.7"]
            RolloutEager["rollout.enforce_eager=True<br/>Disable CUDA graphs"]
        end
        
        subgraph "Reference (KL Baseline)"
            RefOffload["ref.fsdp_config.param_offload=True<br/>Offload to CPU"]
        end
        
        Model --> ActorOptim
        Model --> RolloutEngine
    end
```

**Diagram: Actor, Rollout, and Reference Model Configuration Hierarchy**

**Sources:** [char_count/train_grpo.sh:13-31]()

### Actor Configuration Details

The actor model is the trainable policy being optimized. Key configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `actor.optim.lr` | `1e-6` | Learning rate (10x lower than SFT) |
| `actor.ppo_mini_batch_size` | `16` | PPO mini-batch size for gradient updates |
| `actor.use_dynamic_bsz` | `True` | Enable dynamic batching based on token budget |
| `actor.ppo_max_token_len_per_gpu` | `5000` | Maximum tokens per GPU for dynamic batching |
| `actor.use_kl_loss` | `False` | Disable KL loss in policy objective |
| `actor.kl_loss_coef` | `0.0` | KL loss coefficient (disabled) |
| `actor.kl_loss_type` | `low_var_kl` | KL loss variant (not used when disabled) |
| `actor.entropy_coeff` | `0` | Entropy regularization coefficient |
| `actor.fsdp_config.param_offload` | `True` | Offload parameters to CPU |
| `actor.fsdp_config.optimizer_offload` | `True` | Offload optimizer states to CPU |

The `use_dynamic_bsz=True` setting enables token-budget-based batching where the effective batch size varies to maintain approximately `ppo_max_token_len_per_gpu` tokens per GPU, maximizing memory utilization [char_count/train_grpo.sh:17-18]().

**Sources:** [char_count/train_grpo.sh:14-25]()

### Rollout Configuration Details

The rollout component handles response generation using vLLM:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `rollout.name` | `vllm` | Use vLLM for efficient generation |
| `rollout.tensor_model_parallel_size` | `1` | No tensor parallelism (single GPU) |
| `rollout.n` | `8` | Generate 8 responses per prompt for GRPO |
| `rollout.gpu_memory_utilization` | `0.7` | Reserve 70% GPU memory for vLLM |
| `rollout.enforce_eager` | `True` | Disable CUDA graph optimization |

The `rollout.n=8` parameter is critical for GRPO—it determines the group size for advantage normalization [char_count/train_grpo.sh:29](). Larger `n` provides more stable advantage estimates but increases computational cost.

**Sources:** [char_count/train_grpo.sh:26-30]()

### Reference Model Configuration

The reference model provides the baseline log probabilities for KL divergence computation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ref.fsdp_config.param_offload` | `True` | Offload reference model to CPU to save GPU memory |

The reference model is a frozen copy of the initial actor model (SFT checkpoint). It remains unchanged throughout training and is only used for computing log probabilities during advantage estimation [char_count/train_grpo.sh:31]().

**Sources:** [char_count/train_grpo.sh:31]()

### Model Initialization

All three components (actor, rollout, reference) are initialized from the same SFT checkpoint:

```bash
actor_rollout_ref.model.path=$HOME/experiments/char_count/models/sft/megatron/global_step_140/huggingface
```

This path should point to the merged HuggingFace checkpoint created after SFT training (see [7.1.3]() for checkpoint merging instructions).

**Sources:** [char_count/train_grpo.sh:13](), [char_count/README.md:50-58]()

---

## Trainer Configuration

The trainer configuration controls the overall training loop execution:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `trainer.critic_warmup` | `0` | No critic warmup (GRPO has no critic) |
| `trainer.logger` | `["console","tensorboard"]` | Enable console and TensorBoard logging |
| `trainer.project_name` | `verl_example` | Logging project name |
| `trainer.experiment_name` | `smol135m_grpo-1128a1` | Experiment identifier |
| `trainer.val_before_train` | `True` | Run validation before first training epoch |
| `trainer.n_gpus_per_node` | `1` | Single GPU training |
| `trainer.nnodes` | `1` | Single node training |
| `trainer.save_freq` | `-1` | Disable checkpoint saving during training |
| `trainer.test_freq` | `5` | Validate every 5 training steps |
| `trainer.total_epochs` | `5` | Train for 5 epochs |
| `trainer.use_legacy_worker_impl` | `disable` | Use new worker implementation |

The `trainer.critic_warmup=0` setting is important—GRPO does not use a critic model, so critic warmup is disabled [char_count/train_grpo.sh:33](). Standard PPO typically uses critic warmup to stabilize value function learning before policy updates.

**Sources:** [char_count/train_grpo.sh:33-43]()

---

## Custom Reward Function Integration

The GRPO training script integrates the custom char_count reward function defined in [char_count/reward_function.py]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `custom_reward_function.path` | `./reward_function.py` | Path to reward function module |
| `custom_reward_function.name` | `char_count_reward_function` | Function name to import |

```mermaid
graph LR
    PromptBatch["Batch of Prompts"]
    Generate["vLLM Rollout<br/>rollout.n=8 per prompt"]
    Responses["8 Responses per Prompt"]
    RewardFunc["char_count_reward_function<br/>Extract boxed answer<br/>Compare to ground truth"]
    Rewards["Binary Rewards<br/>0 or 1 per response"]
    GRPO["GRPO Advantage<br/>Group normalization"]
    
    PromptBatch --> Generate
    Generate --> Responses
    Responses --> RewardFunc
    RewardFunc --> Rewards
    Rewards --> GRPO
```

**Diagram: Reward Function Integration in GRPO Training Loop**

The reward function is called for each generated response with the signature defined in [char_count/reward_function.py:22]():

```python
def char_count_reward_function(data_source, solution_str, ground_truth, extra_info=None):
    # Extract boxed answer from solution_str using math_reward.last_boxed_only_string
    # Compare to ground_truth using math_reward.remove_boxed
    # Return 0 or 1
```

The `ground_truth` parameter comes from the `reward_model.ground_truth` field in the RL dataset created by [char_count/create_dataset.py:168-169](). For detailed reward function implementation, see [7.1.5]().

**Sources:** [char_count/train_grpo.sh:44-45](), [char_count/reward_function.py:22-34]()

---

## Running GRPO Training

### Prerequisites

Before running GRPO training, ensure:

1. **SFT checkpoint exists**: Run [char_count/train_sft.sh]() and merge the checkpoint as described in [char_count/README.md:50-58]().
2. **RL dataset exists**: Run [char_count/create_dataset.py]() to generate training and validation datasets [char_count/README.md:37-41]().
3. **Environment setup**: Install `verl` framework as specified in [char_count/README.md:30-34]().

**Sources:** [char_count/README.md:29-64]()

### Execution

Execute the training script:

```bash
bash train_grpo.sh
```

The script runs standalone (no Ray cluster required for single-node training) and uses the following execution flow:

```mermaid
sequenceDiagram
    participant Script as train_grpo.sh
    participant MainPPO as verl.trainer.main_ppo
    participant Actor as Actor Model
    participant vLLM as vLLM Rollout
    participant Reward as char_count_reward_function
    participant Ref as Reference Model
    
    Script->>MainPPO: Launch with algorithm.adv_estimator=grpo
    MainPPO->>Actor: Load actor_rollout_ref.model.path
    MainPPO->>vLLM: Initialize with actor_rollout_ref.model.path
    MainPPO->>Ref: Load actor_rollout_ref.model.path (frozen)
    
    loop Training Epochs (5 total)
        MainPPO->>MainPPO: Load prompt batch (128 prompts)
        MainPPO->>vLLM: Generate n=8 responses per prompt
        vLLM-->>MainPPO: 1024 responses (128 * 8)
        
        MainPPO->>Reward: Compute rewards for all responses
        Reward-->>MainPPO: Binary rewards (0 or 1)
        
        MainPPO->>MainPPO: GRPO advantage estimation<br/>(group normalize within n=8)
        
        MainPPO->>Actor: Compute log probs for responses
        Actor-->>MainPPO: Actor log probs
        
        MainPPO->>Ref: Compute log probs for responses
        Ref-->>MainPPO: Reference log probs (KL baseline)
        
        MainPPO->>Actor: PPO policy update<br/>(mini_batch_size=16)
        
        alt Every 5 steps
            MainPPO->>MainPPO: Run validation on test set
        end
    end
    
    MainPPO-->>Script: Training complete
```

**Diagram: GRPO Training Execution Sequence**

**Sources:** [char_count/train_grpo.sh:1-45]()

### Expected Performance

According to [char_count/README.md:60-64](), the expected training performance is:

| Metric | Value | Context |
|--------|-------|---------|
| Training Duration | 2-5 epochs | 2 epochs in README, 5 in script |
| Final Validation Score | ~0.6 | Accuracy on test set after 2 epochs |
| SFT Baseline | ~0.435 | Pre-GRPO validation score |
| Improvement | +0.165 | Absolute accuracy gain |

The validation score represents the percentage of test prompts where the model generates a correct answer (matching the ground truth character count).

**Sources:** [char_count/README.md:48-64](), [char_count/train_grpo.sh:42]()

---

## Memory Optimization Strategies

The char_count GRPO configuration employs several memory optimization techniques to enable training on consumer GPUs:

```mermaid
graph TB
    subgraph "Memory Optimizations"
        GradCkpt["Gradient Checkpointing<br/>enable_gradient_checkpointing=True"]
        ParamOffload["Parameter Offloading<br/>actor.fsdp_config.param_offload=True"]
        OptimOffload["Optimizer Offloading<br/>actor.fsdp_config.optimizer_offload=True"]
        RefOffload["Reference Offloading<br/>ref.fsdp_config.param_offload=True"]
        RemovePad["Remove Padding<br/>model.use_remove_padding=True"]
        DynamicBatch["Dynamic Batching<br/>actor.use_dynamic_bsz=True"]
        vLLMUtil["vLLM GPU Utilization<br/>rollout.gpu_memory_utilization=0.7"]
    end
    
    GPU["GPU Memory"]
    CPU["CPU Memory"]
    
    GradCkpt -.reduces.-> GPU
    ParamOffload -.moves to.-> CPU
    OptimOffload -.moves to.-> CPU
    RefOffload -.moves to.-> CPU
    RemovePad -.reduces.-> GPU
    DynamicBatch -.optimizes.-> GPU
    vLLMUtil -.reserves.-> GPU
```

**Diagram: Memory Optimization Strategies**

### Optimization Breakdown

| Optimization | Configuration | Impact |
|--------------|---------------|--------|
| Gradient Checkpointing | `model.enable_gradient_checkpointing=True` | Trades compute for memory by recomputing activations [char_count/train_grpo.sh:23]() |
| Actor Parameter Offload | `actor.fsdp_config.param_offload=True` | Moves inactive parameters to CPU [char_count/train_grpo.sh:24]() |
| Actor Optimizer Offload | `actor.fsdp_config.optimizer_offload=True` | Moves optimizer states to CPU [char_count/train_grpo.sh:25]() |
| Reference Offload | `ref.fsdp_config.param_offload=True` | Moves reference model to CPU [char_count/train_grpo.sh:31]() |
| Remove Padding | `model.use_remove_padding=True` | Removes padding tokens from attention computation [char_count/train_grpo.sh:15]() |
| Dynamic Batching | `actor.use_dynamic_bsz=True` | Adjusts batch size based on token count [char_count/train_grpo.sh:17]() |
| vLLM Memory Reservation | `rollout.gpu_memory_utilization=0.7` | Reserves portion of GPU for vLLM cache [char_count/train_grpo.sh:28]() |

These optimizations enable training the SmolLM2-135M model on a single 8GB GPU as stated in [char_count/README.md:8]().

**Sources:** [char_count/train_grpo.sh:15-31](), [char_count/README.md:8]()

---

## Comparison with Standard PPO

GRPO differs from standard PPO in several key aspects:

| Aspect | Standard PPO | GRPO (char_count) |
|--------|-------------|-------------------|
| **Advantage Estimator** | GAE with value function | Group-based normalization |
| **Critic Model** | Required | Not used |
| **Responses per Prompt** | Typically 1 | Multiple (`rollout.n=8`) |
| **Value Function** | Learned via MSE loss | Approximated by group mean |
| **Critic Warmup** | Often used | Disabled (`trainer.critic_warmup=0`) |
| **Memory Overhead** | Higher (actor + critic) | Lower (actor only) |
| **Advantage Variance** | Lower (GAE smoothing) | Higher (empirical mean) |

The GRPO approach trades some statistical efficiency (higher variance in advantage estimates) for reduced computational cost (no critic training) and simpler implementation. This makes it well-suited for tutorial purposes and scenarios where computational resources are limited.

For a detailed comparison of GRPO with other advantage estimators (GAE, RLOO), see [5.4](). For standard PPO implementation details, see [5.1]().

**Sources:** [char_count/train_grpo.sh:5](), [char_count/train_grpo.sh:33]()

---

# Page: Reward Function

# Reward Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



This page documents the custom reward function implementation for the `char_count` tutorial recipe. The reward function evaluates generated responses by extracting boxed answers and comparing them against ground truth values, providing binary feedback (0 or 1) for reinforcement learning.

For information about the overall GRPO training process that uses this reward function, see [GRPO Training](#7.1.4). For details on how ground truth values are generated and stored in the dataset, see [Dataset Generation](#7.1.2). For general information about implementing custom reward functions in other recipes, see [Custom Reward Functions](#9.1).

## Reward Function Interface

All custom reward functions in `verl-recipe` must implement a standardized interface with four parameters:

```python
def char_count_reward_function(data_source, solution_str, ground_truth, extra_info=None):
    # Implementation
```

**Parameter Definitions:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_source` | `str` | Dataset identifier (e.g., "char_count") from the parquet file's `data_source` column |
| `solution_str` | `str` | The model's generated response text, produced during rollout |
| `ground_truth` | Varies | The correct answer, extracted from the dataset's `reward_model.ground_truth` field |
| `extra_info` | `dict` or `None` | Optional additional context from the dataset's `extra_info` column |

**Return Value:**
- `float`: Reward score. For `char_count`, this is binary: `1` for correct answers, `0` for incorrect answers.

Sources: [char_count/reward_function.py:22-34]()

---

## Implementation Architecture

The reward function implementation consists of three main components: answer extraction, validation, and comparison logic.

### Answer Extraction Pipeline

```mermaid
graph LR
    ModelOutput["Model Generated Text<br/>(solution_str)"]
    ExtractBoxed["math_reward.last_boxed_only_string()<br/>Extract \\boxed{...} content"]
    RemoveBoxed["math_reward.remove_boxed()<br/>Strip formatting"]
    Compare["String Comparison<br/>with ground_truth"]
    Reward["Binary Reward<br/>0 or 1"]
    
    ModelOutput --> ExtractBoxed
    ExtractBoxed -->|None if no box| Reward
    ExtractBoxed -->|Found boxed string| RemoveBoxed
    RemoveBoxed --> Compare
    Compare -->|Match| Reward
    Compare -->|Mismatch| Reward
```

**Diagram: Answer Extraction and Reward Computation Flow**

Sources: [char_count/reward_function.py:22-34](), [char_count/create_dataset.py:152-152]()

---

### Core Implementation Logic

The reward function uses utility functions from the `verl` framework's math reward module:

**Step 1: Extract Boxed Answer**

[char_count/reward_function.py:24]() calls `math_reward.last_boxed_only_string(solution_str)` to locate the final `\boxed{...}` expression in the generated text. This handles Chain of Thought responses where the model may output intermediate reasoning steps before the final answer.

Example input:
```
n = n
i != n
n = n
e != n
\boxed{2}
```

The function extracts: `\boxed{2}`

**Step 2: Remove Box Formatting**

[char_count/reward_function.py:27]() calls `math_reward.remove_boxed(last_boxed_string)` to strip the LaTeX boxing and extract the raw answer string.

From `\boxed{2}` → `2`

**Step 3: String Comparison**

[char_count/reward_function.py:28-31]() performs exact string matching between the extracted answer and `ground_truth`:

```python
if solution == ground_truth:
    return 1
else:
    return 0
```

Sources: [char_count/reward_function.py:22-34]()

---

### Error Handling

The reward function implements defensive error handling to ensure robustness:

```mermaid
graph TB
    Start["char_count_reward_function()"]
    TryBlock["try: Execute extraction logic"]
    CheckNone["last_boxed_string is None?"]
    ReturnZero1["return 0"]
    RemoveBox["math_reward.remove_boxed()"]
    Compare["solution == ground_truth"]
    ReturnOne["return 1"]
    ReturnZero2["return 0"]
    Except["except Exception"]
    Print["print(ground_truth, solution_str)"]
    ReturnZero3["return 0"]
    
    Start --> TryBlock
    TryBlock --> CheckNone
    CheckNone -->|Yes| ReturnZero1
    CheckNone -->|No| RemoveBox
    RemoveBox --> Compare
    Compare -->|True| ReturnOne
    Compare -->|False| ReturnZero2
    TryBlock -->|Exception raised| Except
    Except --> Print
    Print --> ReturnZero3
```

**Diagram: Error Handling Flow**

**Failure Modes:**

1. **Missing Boxed Answer** ([char_count/reward_function.py:25-26]()): If `last_boxed_only_string()` returns `None` (no `\boxed{}` found), returns `0`.

2. **Parsing Exceptions** ([char_count/reward_function.py:32-34]()): Any exception during extraction is caught, the problematic input is printed for debugging, and `0` is returned.

3. **Incorrect Answers**: Normal case of wrong answers returns `0` ([char_count/reward_function.py:30-31]()).

This conservative error handling ensures that malformed or incomplete responses receive zero reward rather than causing training crashes.

Sources: [char_count/reward_function.py:22-34]()

---

## Configuration and Usage

### Training Script Configuration

The reward function is specified in the training configuration using Hydra parameters:

```bash
custom_reward_function.path=./reward_function.py
custom_reward_function.name=char_count_reward_function
```

[char_count/train_grpo.sh:44-45]() shows the configuration in the GRPO training script.

**Configuration Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `custom_reward_function.path` | `./reward_function.py` | Relative or absolute path to the Python file containing the reward function |
| `custom_reward_function.name` | `char_count_reward_function` | Function name to import and call |

Sources: [char_count/train_grpo.sh:44-45]()

---

### Dataset Structure Requirements

The reward function expects specific fields in the parquet dataset:

```mermaid
graph LR
    Dataset["RL Dataset Parquet"]
    PromptCol["prompt column<br/>List of message dicts"]
    DataSourceCol["data_source column<br/>'char_count'"]
    RewardModelCol["reward_model column<br/>Dict with ground_truth"]
    ExtraInfoCol["extra_info column<br/>Optional metadata"]
    
    Dataset --> PromptCol
    Dataset --> DataSourceCol
    Dataset --> RewardModelCol
    Dataset --> ExtraInfoCol
    
    RewardModelCol --> GroundTruth["ground_truth field<br/>e.g., '2'"]
    ExtraInfoCol --> Response["response field<br/>Reference CoT solution"]
```

**Diagram: Dataset Structure for Reward Computation**

The dataset structure is created by `create_dataset.py`. Key fields:

- **`prompt`**: List of message dictionaries in chat format ([char_count/create_dataset.py:157-163]())
- **`data_source`**: Always set to `"char_count"` ([char_count/create_dataset.py:165]())
- **`reward_model`**: Dictionary containing:
  - `style`: `"rule"` (indicates rule-based reward)
  - `ground_truth`: The correct answer extracted from the reference solution using `remove_boxed(last_boxed_only_string(response))` ([char_count/create_dataset.py:168]())
- **`extra_info`**: Contains the reference response for debugging ([char_count/create_dataset.py:170]())

Sources: [char_count/create_dataset.py:148-198]()

---

## Integration with Training Pipeline

### Reward Computation in PPO/GRPO

The custom reward function is invoked during the rollout phase of training:

```mermaid
sequenceDiagram
    participant Trainer as verl.trainer.main_ppo
    participant Rollout as vLLM Rollout
    participant RewardFn as char_count_reward_function
    participant Dataset as Parquet Dataset
    
    Trainer->>Dataset: Load batch of prompts
    Dataset-->>Trainer: prompts + ground_truth
    Trainer->>Rollout: generate_sequences(prompts)
    Note over Rollout: Generate n=8 responses<br/>per prompt
    Rollout-->>Trainer: Generated responses
    
    loop For each response
        Trainer->>RewardFn: Call with (data_source,<br/>solution_str, ground_truth)
        RewardFn->>RewardFn: Extract boxed answer
        RewardFn->>RewardFn: Compare with ground_truth
        RewardFn-->>Trainer: reward (0 or 1)
    end
    
    Trainer->>Trainer: Compute advantages<br/>using rewards
    Trainer->>Trainer: Update actor policy<br/>with GRPO
```

**Diagram: Reward Function in Training Loop**

**Key Integration Points:**

1. **Rollout Configuration** ([char_count/train_grpo.sh:26-30]()): vLLM is configured to generate `n=8` responses per prompt, providing multiple samples for GRPO advantage estimation.

2. **Advantage Estimator** ([char_count/train_grpo.sh:5]()): With `algorithm.adv_estimator=grpo`, the trainer uses Group Relative Policy Optimization, which requires comparing rewards across the 8 generated responses.

3. **KL Divergence** ([char_count/train_grpo.sh:32]()): The configuration disables KL divergence in the reward with `algorithm.use_kl_in_reward=False`, meaning the reward is purely based on task performance.

4. **Reward Processing**: The binary rewards (0 or 1) from `char_count_reward_function` are used directly in the advantage computation without additional scaling or normalization.

Sources: [char_count/train_grpo.sh:4-32](), [char_count/reward_function.py:22-34]()

---

## Binary Reward Design

The `char_count` task uses a simple binary reward scheme optimized for verifiable mathematical tasks:

**Reward Values:**

| Condition | Reward | Description |
|-----------|--------|-------------|
| Correct answer extracted and matches ground truth | `1` | Model successfully solved the problem |
| Wrong answer extracted | `0` | Model produced incorrect result |
| No boxed answer found | `0` | Model failed to format answer properly |
| Extraction error or exception | `0` | Malformed or unparseable response |

**Design Rationale:**

1. **Sparse Rewards**: The binary scheme provides clear learning signals—either the model succeeds or fails, with no partial credit. This is appropriate for the `char_count` task because the task has a single correct answer and the task is verifiable and deterministic ([char_count/README.md:26-28]()).

2. **Formatting Requirements**: By requiring `\boxed{}` formatting, the reward function encourages the model to provide explicit final answers and maintain the CoT format learned during SFT ([char_count/README.md:11-25]()).

Sources: [char_count/reward_function.py:22-34](), [char_count/README.md:1-64]()

---

## Extension Points

The `char_count` reward function serves as a template for implementing custom reward functions in other tasks:

**Reusable Patterns:**

1. **Mathematical Answer Extraction**: The `math_reward.last_boxed_only_string()` and `math_reward.remove_boxed()` utilities ([char_count/reward_function.py:24-27]()) can be used for any math-based task that requires extracting boxed answers.

2. **Error-Tolerant Design**: The try-except wrapper with zero-reward fallback ([char_count/reward_function.py:32-34]()) ensures training robustness.

3. **Ground Truth Comparison**: The simple string comparison logic ([char_count/reward_function.py:28-31]()) can be adapted for other verification-based tasks.

**Customization for Other Tasks:**

To adapt this reward function for different tasks:

1. **Replace Answer Extraction**: Modify [char_count/reward_function.py:24-27]() to extract answers in your task's format (e.g., JSON parsing, regex matching).

2. **Change Comparison Logic**: Update [char_count/reward_function.py:28-31]() for task-specific validation (e.g., numerical tolerance, set membership, fuzzy matching).

3. **Add Reward Shaping**: Extend beyond binary rewards by incorporating partial credit, length penalties, or style preferences.

Sources: [char_count/reward_function.py:22-34]()

---

# Page: SPO Recipe

# SPO Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [spo/spo_ray_trainer.py](spo/spo_ray_trainer.py)

</details>



## Overview

The SPO (Single-stream Policy Optimization) recipe implements a sample-efficient RL training approach that generates only 1 response per prompt instead of the typical 8 responses used in GRPO. The recipe achieves comparable performance to multi-response methods by leveraging offline value estimates and Thompson sampling for prompt selection.

**Core Components:**
- Offline value estimation pipeline ([spo/estimate_offline_values/]())
- Thompson sampling-based trainer ([spo/spo_ray_trainer.py:72-79]())
- Multi-turn agent loop with code execution ([spo/agent_loop/spo_agent_loop.py]())
- Custom dataset and reward computation ([spo/estimate_offline_values/eval.sh:77-80]())

**Key Distinction from GRPO:** SPO uses pre-computed offline values to initialize the value function, enabling single-response training with higher throughput via larger batch sizes [spo/spo_ray_trainer.py:72-79]().

For details, see [Algorithm Overview](#7.2.1).

**Sources:** [spo/README.md:1-16](), [spo/spo_ray_trainer.py:72-79](), [spo/README.md:68-71]()

## Repository Structure

The SPO recipe follows the standardized recipe structure described in [Repository Structure](#1.1), with specialized components for offline value estimation and agentic loops:

```
spo/
├── README.md                           # Complete recipe documentation
├── environment.yml                     # Conda environment specification [spo/environment.yml]()
├── spo_ray_trainer.py                  # RayPPOTrainer with SPO extensions [spo/spo_ray_trainer.py]()
├── spo_main_ppo.py                     # Training entry point [spo/estimate_offline_values/eval.sh:64]()
├── agent_loop/                         # Implementation of SPO agent loops
│   ├── spo_agent_loop.py               # SPOAgentLoopManager [spo/agent_loop/spo_agent_loop.py]()
│   └── spo_tool_agent_loop.py          # SPOToolAgentLoop for code execution [spo/agent_loop/spo_tool_agent_loop.py]()
├── config/                             # YAML configurations
│   ├── spo_agent.yaml                  # Agent loop configuration [spo/config/spo_agent.yaml]()
│   └── spo_trainer.yaml                # Trainer configuration [spo/config/spo_trainer.yaml]()
└── estimate_offline_values/            # Offline value estimation pipeline
    ├── split_dapo_into_subsets.py      # Dataset splitting [spo/estimate_offline_values/split_dapo_into_subsets.py]()
    ├── eval.sh                         # Value estimation per subset [spo/estimate_offline_values/eval.sh]()
    └── merge_offline_values.py         # Value aggregation [spo/estimate_offline_values/merge_offline_values.py]()
```

**Sources:** [spo/README.md:1-207](), [spo/agent_loop/spo_agent_loop.py:36-40](), [spo/config/spo_trainer.yaml:1-20]()

## Three-Phase Pipeline Architecture

The SPO workflow is divided into three distinct phases: data preparation, offline estimation, and policy optimization. For details, see [Data Preparation Pipeline](#7.2.2).

### Natural Language to Code Entity Mapping: Pipeline

```mermaid
graph TB
    subgraph "Phase1[Phase 1: Data Splitting]"
        RawDataset["DAPO-Math-17k<br/>HuggingFace dataset"]
        SplitScript["split_dapo_into_subsets.py"]
        SubsetFiles["subset_N.parquet"]
        
        RawDataset --> SplitScript
        SplitScript --> SubsetFiles
    end
    
    subgraph "Phase2[Phase 2: Offline Value Estimation]"
        EvalShell["eval.sh"]
        SPOMainPPOEval["spo_main_ppo.py<br/>(val_only=True)"]
        ValidationJSONL["0.jsonl<br/>(Raw Scores)"]
        MergeScript["merge_offline_values.py"]
        OfflineValuesJSON["offline_values.json"]
        
        SubsetFiles --> EvalShell
        EvalShell --> SPOMainPPOEval
        SPOMainPPOEval --> ValidationJSONL
        ValidationJSONL --> MergeScript
        MergeScript --> OfflineValuesJSON
    end
    
    subgraph "Phase3[Phase 3: SPO Training]"
        RayTrainer["RayPPOTrainer<br/>(spo_ray_trainer.py)"]
        SPOToolAgent["SPOToolAgentLoop<br/>(spo_tool_agent_loop.py)"]
        
        OfflineValuesJSON -.-> RayTrainer
        RayTrainer --> SPOToolAgent
    end
```

**Sources:** [spo/README.md:72-164](), [spo/estimate_offline_values/eval.sh:116](), [spo/spo_ray_trainer.py:72-79]()

## Training Configuration and Execution

SPO training utilizes specialized parameters for single-stream optimization, including Bayesian prior updates and specific stop tokens for code execution. For details, see [Training Configuration](#7.2.3).

### Natural Language to Code Entity Mapping: Training Loop

```mermaid
sequenceDiagram
    participant T as spo_ray_trainer.py<br/>(RayPPOTrainer)
    participant A as spo_agent_loop.py<br/>(SPOAgentLoopWorker)
    participant L as spo_tool_agent_loop.py<br/>(SPOToolAgentLoop)
    
    Note over T: Load offline_values.json
    T->>A: generate_sequences(batch)
    Note over A: Add stop="&lt;/code&gt;"
    A->>L: run(sampling_params)
    loop Multi-turn
        L->>L: _handle_generating_state()
        L->>L: _handle_processing_tools_state()
    end
    L-->>A: AgentLoopOutput
    A-->>T: DataProto (Rollout)
    Note over T: Bayesian Update (alpha/beta)<br/>KL-based rho smoothing
```

**Sources:** [spo/spo_ray_trainer.py:72-79](), [spo/agent_loop/spo_agent_loop.py:79-87](), [spo/agent_loop/spo_tool_agent_loop.py:111-158](), [spo/config/spo_trainer.yaml:17-20]()

## Installation Requirements

The SPO recipe requires a specific environment setup to support vLLM V1 and CUDA 12.8:

| Requirement | Specification |
|-------------|----------------------|
| **Python** | 3.12 [spo/environment.yml:22]() |
| **CUDA** | 12.8 [spo/README.md:27]() |
| **verl commit** | `d7944c01e63e9eb639c8357648b7958550591158` [spo/README.md:37]() |
| **vLLM** | 0.11.0 [spo/environment.yml:221]() |
| **Flash Attention** | 2.7.4.post1 [spo/environment.yml:72]() |

**Sources:** [spo/README.md:18-58](), [spo/environment.yml:1-232]()

## Child Pages
- [Algorithm Overview](#7.2.1) — Explain SPO vs GRPO: single-response generation, offline value estimates, Thompson Sampling.
- [Data Preparation Pipeline](#7.2.2) — Detail the three-phase pipeline: splitting, offline value estimation, merging.
- [Training Configuration](#7.2.3) — Explain SPO-specific training parameters: batch sizes, generation settings, value initialization.

---

# Page: Algorithm Overview

# Algorithm Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [spo/spo_ray_trainer.py](spo/spo_ray_trainer.py)

</details>



## Purpose and Scope

This page explains the **Single-stream Policy Optimization (SPO)** algorithm as implemented in the `spo` recipe. SPO is an advanced policy optimization method that improves training efficiency by generating only one response per prompt instead of multiple responses, using Bayesian methods and Thompson sampling to guide exploration.

For details on the data preparation pipeline that creates offline value estimates, see [Data Preparation Pipeline](7.2.2). For implementation details of the training system, see [Training Configuration](7.2.3).

**Sources:** [spo/README.md:1-20](), [spo/spo_ray_trainer.py:17-20]()

---

## Core Concept

SPO reduces the computational cost of reinforcement learning from human feedback (RLHF) by generating a **single response per prompt** during training, in contrast to methods like GRPO (Group Relative Policy Optimization) that generate multiple responses per prompt. To compensate for the reduced sampling, SPO uses:

1. **Offline Value Estimation**: Pre-computed quality scores for responses that initialize a value function.
2. **Thompson Sampling**: Bayesian exploration strategy that selects prompts based on uncertainty.
3. **Alpha/Beta Tracking**: Maintains a Beta distribution for each prompt's expected reward.
4. **KL-based Rho Smoothing**: Discounts old samples based on policy drift.

The key insight is that by intelligently selecting which prompts to sample from, SPO can achieve similar or better performance than GRPO while using significantly fewer generations per training step.

**Sources:** [spo/README.md:68-70](), [spo/spo_ray_trainer.py:73-79]()

---

## SPO vs GRPO Comparison

### SPO vs GRPO: Training Configuration Comparison

```mermaid
graph TB
    subgraph GRPO["GRPO (Group Relative Policy Optimization)"]
        G_PROMPT["Prompt"]
        G_GEN["Generate<br/>8 responses<br/>per prompt"]
        G_BATCH["Training Batch<br/>Size: 96"]
        G_MINI["PPO Mini-batch<br/>Size: 12"]
        G_ADV["Group-based<br/>Advantage<br/>Estimation"]
        
        G_PROMPT --> G_GEN
        G_GEN --> G_BATCH
        G_BATCH --> G_MINI
        G_MINI --> G_ADV
    end
    
    subgraph SPO["SPO (Single-stream Policy Optimization)"]
        S_OFFLINE["Offline Values<br/>offline_values.json"]
        S_THOMPSON["Thompson Sampling<br/>Weighted Prompt<br/>Selection"]
        S_PROMPT["Selected Prompt"]
        S_GEN["Generate<br/>1 response<br/>per prompt"]
        S_BATCH["Training Batch<br/>Size: 768<br/>(8x larger)"]
        S_MINI["PPO Mini-batch<br/>Size: 96<br/>(8x larger)"]
        S_ADV["Bayesian<br/>Advantage:<br/>r - p_hat"]
        S_UPDATE["Alpha/Beta<br/>Update with<br/>rho smoothing"]
        
        S_OFFLINE --> S_THOMPSON
        S_THOMPSON --> S_PROMPT
        S_PROMPT --> S_GEN
        S_GEN --> S_BATCH
        S_BATCH --> S_MINI
        S_MINI --> S_ADV
        S_ADV --> S_UPDATE
        S_UPDATE -.feeds back.-> S_THOMPSON
    end
```

### Configuration Parameters

| Aspect | GRPO | SPO | Ratio |
|--------|------|-----|-------|
| Responses per prompt | 8 | 1 | 1:8 |
| Training batch size | 96 | 768 | 1:8 |
| PPO mini-batch size | 12 | 96 | 1:8 |
| Generation batch size | 96 | 14,000 | 1:146 |
| Requires offline values | No | Yes | - |
| Prompt selection | Random | Thompson Sampling | - |
| Advantage estimation | Group-relative | Bayesian (r - p_hat) | - |

The 8x increase in batch sizes for SPO compensates for generating only 1 response per prompt, maintaining similar total samples per training step. The very large generation batch size (14,000) enables efficient batched generation across multiple prompts.

**Sources:** [spo/estimate_offline_values/eval.sh:45-53](), [spo/spo_ray_trainer.py:73-79]()

---

## Thompson Sampling for Prompt Selection

### Algorithm Flow

```mermaid
graph TB
    subgraph State["Per-Prompt State"]
        ALPHA["alpha[prompt]<br/>Success count<br/>(Bayesian)"]
        BETA["beta[prompt]<br/>Failure count<br/>(Bayesian)"]
    end
    
    subgraph Sampling["Thompson Sampling Process"]
        PHAT["Calculate p_hat<br/>p_hat = alpha / (alpha + beta)"]
        WEIGHT["Calculate weight<br/>w = sqrt(p_hat * (1 - p_hat)) + ε"]
        NORMALIZE["Normalize weights<br/>to probabilities"]
        SAMPLE["Sample prompts<br/>using np.random.choice<br/>with computed probs"]
    end
    
    subgraph Training["Training Step"]
        GENERATE["Generate 1 response<br/>per sampled prompt"]
        REWARD["Compute reward r<br/>(0 or 1 for correctness)"]
        RHO["Calculate rho<br/>(KL-based discount)"]
        UPDATE["Update parameters<br/>alpha = rho*alpha + r<br/>beta = rho*beta + (1-r)"]
    end
    
    ALPHA --> PHAT
    BETA --> PHAT
    PHAT --> WEIGHT
    WEIGHT --> NORMALIZE
    NORMALIZE --> SAMPLE
    SAMPLE --> GENERATE
    GENERATE --> REWARD
    REWARD --> RHO
    RHO --> UPDATE
    UPDATE -.next iteration.-> ALPHA
    UPDATE -.next iteration.-> BETA
```

### Implementation Details

The Thompson sampling implementation selects prompts based on uncertainty in their expected rewards:

1. **Compute Expected Success Rate** (`p_hat`):
   - `p_hat = alpha / (alpha + beta)` for each prompt.
   - Represents current estimate of prompt's success probability.

2. **Calculate Exploration Weight**:
   - `weight = sqrt(p_hat * (1 - p_hat)) + EXPLORATION_EPSILON`.
   - Maximum weight occurs at `p_hat = 0.5` (maximum uncertainty).
   - `EXPLORATION_EPSILON = 0.05` ensures minimum exploration.

3. **Weighted Sampling**:
   - Normalize weights to probabilities.
   - Use `np.random.choice()` with computed probabilities.

This approach balances **exploitation** (sampling prompts with high expected reward) and **exploration** (sampling prompts with high uncertainty).

**Sources:** [spo/spo_ray_trainer.py:385-437]()

---

## Offline Value Estimation

### Role and Purpose

Offline value estimation is a crucial preprocessing step in SPO that estimates the quality of responses in your training dataset using a pretrained model. This provides:

1. **Better Initial Estimates**: Instead of starting with uniform priors, SPO begins with informed estimates.
2. **Faster Convergence**: Good initial alpha/beta values reduce exploration needed.
3. **Stable Training**: Reduces variance in early training steps.

### Integration with Alpha/Beta

The offline values are loaded from a JSON file and used to initialize the Bayesian parameters:

```mermaid
graph LR
    subgraph Preprocessing["Offline Value Estimation (Preprocessing)"]
        EVAL["Evaluate responses<br/>with pre-trained model"]
        SCORES["Compute scores<br/>for each response"]
        JSON["offline_values.json<br/>{prompt: [scores]}"]
    end
    
    subgraph Initialization["Training Initialization"]
        LOAD["Load offline_values.json"]
        NEFF["Select N_eff samples<br/>per prompt"]
        CALC["Calculate initial<br/>alpha and beta"]
        INIT["alpha = N_init * (sum + 0.5) / (N_eff + 1)<br/>beta = N_init * (N_eff - sum + 0.5) / (N_eff + 1)"]
    end
    
    subgraph Training["During Training"]
        SAMPLE["Thompson Sampling<br/>uses alpha/beta"]
        UPDATE["Update alpha/beta<br/>based on new rewards"]
    end
    
    EVAL --> SCORES
    SCORES --> JSON
    JSON --> LOAD
    LOAD --> NEFF
    NEFF --> CALC
    CALC --> INIT
    INIT --> SAMPLE
    SAMPLE --> UPDATE
    UPDATE -.next step.-> SAMPLE
```

### Initialization Formula

Given offline scores for a prompt, the initialization is:

- `N_init = 1 / (1 - rho_clip_lower)` - Effective sample count based on rho clipping.
- `alpha[prompt] = N_init * (sum(offline_scores) + 0.5) / (N_eff + 1)`
- `beta[prompt] = N_init * (N_eff - sum(offline_scores) + 0.5) / (N_eff + 1)`

Where:
- `N_eff` is the number of offline samples to use (default: 8).
- `sum(offline_scores)` counts successes (scores > 0).

**Sources:** [spo/README.md:68-70](), [spo/spo_ray_trainer.py:361-381]()

---

## Bayesian Update Framework

### Alpha and Beta Parameters

SPO maintains a **Beta distribution** for each prompt's expected reward, parameterized by `alpha` (successes) and `beta` (failures).

- The expected success rate is: `p_hat = alpha / (alpha + beta)`
- The effective sample count is: `N_eff = alpha + beta`

### Update Mechanism

```mermaid
graph TB
    subgraph BeforeUpdate["Before Update"]
        OLD_ALPHA["alpha_old"]
        OLD_BETA["beta_old"]
        RHO["rho<br/>(discount factor)"]
    end
    
    subgraph Observation["New Observation"]
        REWARD["reward r<br/>r ∈ {0, 1}"]
    end
    
    subgraph AfterUpdate["After Update"]
        NEW_ALPHA["alpha_new = rho * alpha_old + r"]
        NEW_BETA["beta_new = rho * beta_old + (1 - r)"]
        NEW_NEFF["N_eff_new = alpha_new + beta_new<br/>= rho * N_eff_old + 1"]
    end
    
    OLD_ALPHA --> NEW_ALPHA
    OLD_BETA --> NEW_BETA
    RHO --> NEW_ALPHA
    RHO --> NEW_BETA
    REWARD --> NEW_ALPHA
    REWARD --> NEW_BETA
```

### Mathematical Properties

1. **New Sample Weight**: Each new observation adds exactly 1.0 to the effective sample count.
2. **Old Sample Discount**: Previous observations are discounted by factor `rho ∈ [0, 1]`.
3. **Forgetting Rate**: When `rho < 1`, old samples exponentially decay, allowing adaptation to policy changes.

**Sources:** [spo/spo_ray_trainer.py:662-677]()

---

## KL-Based Rho Smoothing

### Motivation

The discount factor `rho` controls how much to trust old samples. When the policy changes significantly, old samples become less representative. SPO uses **KL divergence** between old and current log probabilities to measure this drift.

### Rho Calculation Types

| Type | Formula | Use Case |
|------|---------|----------|
| `constant` | `rho = fixed_value` | Debugging, baseline comparison. |
| `kl` | `rho = 2^(-D / D_half)` | Adaptive discounting based on policy drift. |

Where `D_half = 0.06` is the half-life parameter.

### KL-Based Rho Flow

```mermaid
graph TB
    subgraph PastData["Past Generated Data"]
        PAST_PROTO["past_dataprotos<br/>(from prompt2protodata)"]
        PAST_LOG["past_log_probs<br/>(from prompt2log_probs)"]
    end
    
    subgraph CurrentPolicy["Current Policy"]
        COMPUTE["actor_rollout_wg<br/>.compute_log_prob()"]
        CURR_LOG["current_log_probs"]
    end
    
    subgraph KLCalculation["KL Calculation"]
        DIFF["kl = |old_log_probs - cur_log_probs|"]
        MASK["Apply response_mask"]
        D["D = masked_mean(kl)<br/>(mean per sample)"]
    end
    
    subgraph RhoCalculation["Rho Calculation"]
        D_HALF["D_half = 0.06"]
        RHO_CALC["rho = 2^(-D / D_half)"]
        CLIP["rho_clipped = clamp(rho,<br/>min=clip_lower,<br/>max=0.96)"]
    end
    
    PAST_PROTO --> COMPUTE
    COMPUTE --> CURR_LOG
    PAST_LOG --> DIFF
    CURR_LOG --> DIFF
    DIFF --> MASK
    MASK --> D
    D --> RHO_CALC
    D_HALF --> RHO_CALC
    RHO_CALC --> CLIP
```

**Sources:** [spo/spo_ray_trainer.py:241-306]()

---

## Advantage Calculation

### SPO Advantage Formula

SPO computes advantages using the Bayesian framework: **Advantage = r - p_hat**.

### Advantage Computation Flow

```mermaid
graph TB
    subgraph Inputs["Inputs"]
        REWARD["reward tensor r<br/>(sum over tokens)"]
        ALPHA["alpha[prompt]"]
        BETA["beta[prompt]"]
    end
    
    subgraph Calculation["Advantage Calculation"]
        NEFF["N_eff = alpha + beta"]
        PHAT["p_hat = alpha / N_eff"]
        RAW_ADV["raw_adv = r - p_hat"]
        NORM["Normalize:<br/>adv = (raw_adv - mean) / (std + 1e-8)"]
        EXPAND["Expand to token-level:<br/>adv = adv.unsqueeze(-1) * response_mask"]
    end
    
    subgraph Output["Output"]
        BATCH_ADV["batch['advantages']<br/>(token-level)"]
        BATCH_RET["batch['returns']<br/>(same as advantages)"]
    end
    
    REWARD --> RAW_ADV
    ALPHA --> NEFF
    BETA --> NEFF
    NEFF --> PHAT
    PHAT --> RAW_ADV
    RAW_ADV --> NORM
    NORM --> EXPAND
    EXPAND --> BATCH_ADV
    EXPAND --> BATCH_RET
```

**Sources:** [spo/spo_ray_trainer.py:534-566]()

---

## Complete Training Loop Integration

### End-to-End SPO Training Flow

```mermaid
graph TB
    subgraph Init["Initialization (Once)"]
        LOAD_OFF["Load offline_values.json"]
        INIT_AB["Initialize alpha/beta<br/>from offline values"]
        INIT_DICT["Initialize empty dicts:<br/>prompt2protodata<br/>prompt2log_probs<br/>prompt2D"]
    end
    
    subgraph StepN["Training Step N"]
        THOMPSON["Thompson Sampling:<br/>Select prompts<br/>based on uncertainty"]
        GENERATE["Generate 1 response<br/>per selected prompt"]
        REWARD["Compute reward r"]
        LOGPROB["Compute log_probs<br/>for generated responses"]
        ADV["Calculate advantages:<br/>adv = r - p_hat"]
        UPDATE_POLICY["Update policy<br/>using PPO"]
        RHO["Calculate rho<br/>from KL divergence"]
        UPDATE_AB["Update alpha/beta:<br/>alpha = rho*alpha + r<br/>beta = rho*beta + (1-r)"]
        STORE["Store proto/log_probs<br/>for future rho calc"]
    end
    
    LOAD_OFF --> INIT_AB
    INIT_AB --> INIT_DICT
    INIT_DICT --> THOMPSON
    
    THOMPSON --> GENERATE
    GENERATE --> REWARD
    REWARD --> LOGPROB
    LOGPROB --> ADV
    ADV --> UPDATE_POLICY
    UPDATE_POLICY --> RHO
    RHO --> UPDATE_AB
    UPDATE_AB --> STORE
    STORE -.next step.-> THOMPSON
```

### Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `RayPPOTrainer` | [spo/spo_ray_trainer.py:72-79]() | Main SPO trainer class, extends base PPO trainer. |
| `fit()` | [spo/spo_ray_trainer.py:308-309]() | Main training loop entry point. |
| `_get_spo_rho()` | [spo/spo_ray_trainer.py:241-242]() | Calculates rho discount factor from KL divergence. |
| `SPOAgentLoopWorker` | [spo/agent_loop/spo_agent_loop.py:118-119]() | Ray remote actor for distributed execution. |

**Sources:** [spo/spo_ray_trainer.py:72-79](), [spo/spo_ray_trainer.py:241-306](), [spo/agent_loop/spo_agent_loop.py:118-125]()

---

# Page: Data Preparation Pipeline

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)

</details>



This document details the three-phase data preparation pipeline used in the SPO recipe to preprocess training data and generate offline value estimates. The pipeline consists of dataset splitting, offline value estimation using a pretrained model, and merging of results. For information about the SPO algorithm itself, see [Algorithm Overview](#7.2.1). For training configuration details, see [Training Configuration](#7.2.3).

The pipeline is required before SPO training and generates a JSON file mapping prompts to their estimated value scores, which enables Thompson Sampling-based prompt selection during training.

## Pipeline Overview

The SPO data preparation pipeline transforms a raw training dataset into offline value estimates through three sequential phases:

```mermaid
graph LR
    RawDataset["Raw Training Dataset<br/>(HuggingFace or local)"]
    
    Phase1["Phase 1: Split<br/>split_dapo_into_subsets.py"]
    Subsets["Subset Parquet Files<br/>subset_0.parquet<br/>subset_1.parquet<br/>..."]
    
    Phase2["Phase 2: Estimate Values<br/>eval.sh"]
    SubsetResults["Subset Results<br/>validation_data/0.jsonl<br/>per subset"]
    
    Phase3["Phase 3: Merge<br/>merge_offline_values.py"]
    FinalOutput["offline_values.json<br/>{prompt: [scores]}"]
    
    Training["SPO Training<br/>Thompson Sampling"]
    
    RawDataset --> Phase1
    Phase1 --> Subsets
    Subsets --> Phase2
    Phase2 --> SubsetResults
    SubsetResults --> Phase3
    Phase3 --> FinalOutput
    FinalOutput --> Training
```

**Sources:** [spo/README.md:68-181]()

## Phase 1: Dataset Splitting

The first phase splits the training dataset into manageable subsets to enable parallel processing in Phase 2. This is handled by the `split_dapo_into_subsets.py` script.

### Script Interface

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--dataset` | string | No | `open-r1/DAPO-Math-17k-Processed` | HuggingFace dataset ID or local path |
| `--output_dir` | string | Yes | - | Directory for output parquet files |
| `--num_subsets` | int | No | 5 | Number of subsets to create |

**Sources:** [spo/estimate_offline_values/split_dapo_into_subsets.py:21-29]()

### Execution

```bash
python recipe/spo/estimate_offline_values/split_dapo_into_subsets.py \
    --dataset open-r1/DAPO-Math-17k-Processed \
    --output_dir DAPO-Math-17k-Processed_Splits \
    --num_subsets 5
```

### Implementation Detail

The script uses `datasets.load_dataset` to fetch the data and `dataset.shard` to partition the data into the requested number of subsets before saving them as Parquet files. [spo/estimate_offline_values/split_dapo_into_subsets.py:43-52]()

### Output Structure

The script generates multiple parquet files in the specified output directory:

```
DAPO-Math-17k-Processed_Splits/
├── subset_0.parquet
├── subset_1.parquet
├── subset_2.parquet
├── subset_3.parquet
└── subset_4.parquet
```

**Sources:** [spo/README.md:88-93]()

## Phase 2: Offline Value Estimation

The second phase generates offline value estimates for each subset using a pretrained model. This phase can be parallelized by processing multiple subsets concurrently.

### Script Execution Flow

```mermaid
graph TB
    EnvVars["Environment Variables<br/>OUTPUT_DIR, DATA_FILE<br/>MODEL_PATH, EXP_NAME"]
    
    EvalScript["eval.sh<br/>Shell wrapper"]
    
    MainPPO["recipe.spo.spo_main_ppo<br/>(called by eval.sh)"]
    
    DatasetCls["CustomRLHFDataset<br/>recipe/spo/spo_retool.py"]
    RewardFn["compute_score<br/>recipe/spo/spo_retool.py"]
    
    LoadModel["Load Pretrained Model<br/>actor_rollout_ref.model.path"]
    
    GenerateResponses["Generate Responses<br/>vLLM Async Rollout"]
    ComputeRewards["Compute Rewards<br/>custom_reward_function"]
    
    SaveResults["Save Results<br/>validation_data/0.jsonl"]
    
    EnvVars --> EvalScript
    EvalScript --> MainPPO
    MainPPO --> DatasetCls
    MainPPO --> RewardFn
    MainPPO --> LoadModel
    LoadModel --> GenerateResponses
    GenerateResponses --> ComputeRewards
    ComputeRewards --> SaveResults
```

**Sources:** [spo/estimate_offline_values/eval.sh:64-124]()

### Batch Processing

Process each subset individually by overriding environment variables:

```bash
OUTPUT_DIR=spo_verl_pr \
DATA_FILE=DAPO-Math-17k-Processed_Splits/subset_0.parquet \
MODEL_PATH=Qwen/Qwen3-8B \
EXP_NAME=offline_value_estimation_subset_0 \
sh recipe/spo/estimate_offline_values/eval.sh
```

### Environment Variables in `eval.sh`

| Variable | Description | Default |
|----------|-------------|---------|
| `OUTPUT_DIR` | Root directory for all outputs | `.` |
| `DATA_FILE` | Path to subset parquet file | `""` |
| `MODEL_PATH` | HuggingFace model ID or path | `""` |
| `EXP_NAME` | Unique experiment identifier | `offline_value_estimation` |
| `N_VAL` | Number of responses per prompt for validation | `8` |

**Sources:** [spo/estimate_offline_values/eval.sh:8-13]()

### Output Directory Structure

Results are saved in the `trainer.validation_data_dir` directory. The structure is determined by the `EXP_NAME` passed to the script:

```
offline_value_estimation/
├── offline_value_estimation_subset_0/
│   └── validation_data/
│       └── 0.jsonl
├── offline_value_estimation_subset_1/
│   └── validation_data/
│       └── 0.jsonl
...
```

**Sources:** [spo/README.md:131-150]()

## Phase 3: Merging Offline Value Estimates

The final phase merges all subset results into a single JSON file that maps prompts to their corresponding value score arrays.

### Data Flow Diagram

```mermaid
graph TB
    InputFiles["*.jsonl subset files"]
    
    Discover["Discover All Subset Files<br/>glob.glob(pattern)"]
    
    ConcurrentLoad["Concurrent Loading<br/>ThreadPoolExecutor"]
    
    ParseJSONL["load_and_parse<br/>json.loads per line"]
    
    Merge["Merge by Prompt<br/>Group item['score'] by item['input']"]
    
    Subsample["Subsample Scores<br/>random.sample(scores, max)"]
    
    Output["offline_values.json<br/>{prompt: [scores]}"]
    
    InputFiles --> Discover
    Discover --> ConcurrentLoad
    ConcurrentLoad --> ParseJSONL
    ParseJSONL --> Merge
    Merge --> Subsample
    Subsample --> Output
```

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:44-117]()

### Script Interface

The `merge_offline_values.py` script accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--input_dir` | string | Yes | - | Directory containing subset outputs |
| `--output_file` | string | Yes | - | Path for merged JSON output |
| `--pattern` | string | No | `offline_value_estimation_subset_*/validation_data/0.jsonl` | Glob pattern for subset files |
| `--max_scores_per_prompt` | int | No | 8 | Max scores to keep per prompt |

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:141-161]()

### Output Format

The merged `offline_values.json` file contains a dictionary mapping prompts to their offline value score arrays:

```json
{
  "prompt_1": [score_1, score_2, score_3, ...],
  "prompt_2": [score_1, score_2, ...],
  "prompt_N": [score_1, score_2, score_3, score_4, ...]
}
```

The script extracts the prompt by splitting the `input` field in the JSONL: `item["input"].split("user\n")[-1].split("\nassistant")[0].strip()`. [spo/estimate_offline_values/merge_offline_values.py:89]()

## File Path Reference

| Component | File Path | Description |
|-----------|-----------|-------------|
| Dataset Splitting | `recipe/spo/estimate_offline_values/split_dapo_into_subsets.py` | Logic for sharding HF datasets |
| Value Estimation | `recipe/spo/estimate_offline_values/eval.sh` | Orchestration script for running PPO in `val_only` mode |
| Result Merging | `recipe/spo/estimate_offline_values/merge_offline_values.py` | Multi-threaded parser and aggregator for value scores |
| SPO Main Entry | `recipe/spo/spo_main_ppo.py` | Modified PPO entry point used for both estimation and training |

**Sources:** [spo/README.md:1-207]()

## Pipeline Configuration

### Parallelization Strategy

Phase 2 (offline value estimation) is computationally expensive as it requires model inference and reward calculation. The `eval.sh` script configures vLLM with `actor_rollout_ref.rollout.tensor_model_parallel_size` (default 4) and training with `actor_rollout_ref.actor.ulysses_sequence_parallel_size` (default 8). [spo/estimate_offline_values/eval.sh:56-57]()

### Score Sampling

The `--max_scores_per_prompt` parameter in Phase 3 controls the number of scores kept per prompt. This corresponds to the `trainer.spo.offline_N` parameter in the SPO trainer configuration. [spo/config/spo_trainer.yaml:16]()

**Sources:** [spo/estimate_offline_values/merge_offline_values.py:98-104](), [spo/config/spo_trainer.yaml:13-16]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [spo/spo_main_ppo.py](spo/spo_main_ppo.py)

</details>



## Purpose and Scope

This document explains the training configuration specific to the SPO (Single-stream Policy Optimization) recipe. It details the implementation of SPO-specific parameters including batch sizes, generation settings, and value initialization via offline estimates. The SPO recipe extends the base `verl` PPO infrastructure to support code generation tasks and offline value-guided optimization.

**Sources:** [spo/README.md:1-20](), [spo/spo_main_ppo.py:15-18]()

---

## Code Entity Space: SPO Configuration Architecture

The SPO recipe integrates with the `verl` framework by overriding the standard PPO task runner and agent loop.

```mermaid
graph TD
    subgraph "Entry Point"
        Main["spo_main_ppo.py"]
        TaskRunner["TaskRunner (SPO-specific)"]
    end

    subgraph "Configuration Layer"
        ConfigYAML["spo_trainer.yaml"]
        PPOConfig["ppo_trainer.yaml (Base)"]
        AgentYAML["spo_agent.yaml"]
    end

    subgraph "Execution Layer"
        RayTrainer["RayPPOTrainer (SPO-specific)"]
        AgentLoop["SPOAgentLoopManager"]
        Worker["SPOAgentLoopWorker"]
    end

    Main -->|"hydra.main"| ConfigYAML
    ConfigYAML -->|"defaults"| PPOConfig
    Main --> TaskRunner
    TaskRunner -->|"imports Role from"| RayTrainer
    TaskRunner -->|"uses"| AgentLoop
    AgentLoop -->|"spawns"| Worker
    Worker -->|"sampling_params"| StopTokens["stop='</code>'"]
```

**Sources:** [spo/spo_main_ppo.py:37-44](), [spo/spo_main_ppo.py:110-122](), [spo/agent_loop/spo_agent_loop.py:137-155](), [spo/config/spo_trainer.yaml:1-9]()

---

## SPO-Specific Training Parameters

SPO introduces a specific configuration block within the `trainer` namespace to control the algorithm's unique behaviors, such as offline value integration and KL divergence clipping.

### Hydra Configuration Structure
The SPO configuration overrides the default `ppo_trainer.yaml` with specific defaults for the SPO algorithm.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `trainer.spo.enable` | Boolean | `False` | Enables SPO-specific logic in the trainer. |
| `trainer.spo.offline_values` | String | `null` | Path to the merged offline values JSON file. |
| `trainer.spo.offline_N` | Integer | `8` | Number of offline samples to consider per prompt. |
| `trainer.spo.rho.type` | String | `"kl"` | Type of regularization used (default: KL). |
| `trainer.spo.rho.value` | Float | `0.875` | The coefficient value for the rho regularization. |
| `trainer.spo.rho.clip_lower` | Float | `0.875` | Lower bound for rho clipping. |

**Sources:** [spo/config/spo_trainer.yaml:11-20]()

---

## Generation and Batch Settings

SPO modifies the generation phase, particularly for code-related tasks, by injecting specific stop tokens and handling multi-turn interactions through the `SPOToolAgentLoop`.

### Generation Stop Tokens
The `AgentLoopWorkerBase` in the SPO recipe is customized to handle code blocks by terminating generation when a closing code tag is encountered.

```python
# spo/agent_loop/spo_agent_loop.py:79-87
sampling_params = dict(
    temperature=config.temperature,
    top_p=config.top_p,
    repetition_penalty=1.0,
    logprobs=config.calculate_log_probs,
    stop="</code>",  # SPO-SPECIFIC
    include_stop_str_in_output=True,  # SPO-SPECIFIC
)
```

### Batch Size and Token Limits
Training scripts (e.g., `eval.sh`) define the relationship between batch sizes and GPU memory limits.

| Parameter | Implementation | Calculation / Value |
|-----------|----------------|---------------------|
| `train_batch_size` | `eval.sh:45` | `64` (Standard) or `16` (Debug) |
| `ppo_mini_batch_size` | `eval.sh:51` | `16` |
| `max_prompt_length` | `eval.sh:41` | `2048` |
| `max_response_length` | `eval.sh:42` | `RESPONSE_LENGTH` (default 8192) |
| `actor_max_token_len` | `eval.sh:60` | `(prompt + response) * 1` |

**Sources:** [spo/agent_loop/spo_agent_loop.py:79-87](), [spo/estimate_offline_values/eval.sh:41-62]()

---

## Offline Value Estimation Pipeline

SPO relies on a three-phase data flow to initialize the value function and guide Thompson Sampling.

```mermaid
graph LR
    subgraph "Phase 1: Splitting"
        DAPO["DAPO Dataset"]
        Splitter["split_dapo_into_subsets.py"]
        Subsets["subset_N.parquet"]
        DAPO --> Splitter --> Subsets
    end

    subgraph "Phase 2: Estimation"
        EvalScript["eval.sh"]
        MainPPO["spo_main_ppo.py"]
        JSONL["0.jsonl (per subset)"]
        Subsets --> EvalScript --> MainPPO --> JSONL
    end

    subgraph "Phase 3: Merging"
        Merger["merge_offline_values.py"]
        FinalJSON["offline_values.json"]
        JSONL --> Merger --> FinalJSON
    end
    
    FinalJSON -->|"trainer.spo.offline_values"| SPO_Train["SPO Training Loop"]
```

### Key Data Processing Functions
*   **`split_dapo_into_subsets.py`**: Uses `datasets.load_dataset` and `dataset.shard` to break large training files into manageable chunks for parallel processing. [spo/estimate_offline_values/split_dapo_into_subsets.py:43-52]()
*   **`merge_offline_values.py`**: Aggregates JSONL outputs. It uses `concurrent.futures.ThreadPoolExecutor` for fast loading and `random.sample` to cap scores per prompt to the `max_scores_per_prompt` limit (default 8). [spo/estimate_offline_values/merge_offline_values.py:68-104]()

**Sources:** [spo/estimate_offline_values/split_dapo_into_subsets.py:21-52](), [spo/estimate_offline_values/merge_offline_values.py:44-55](), [spo/estimate_offline_values/eval.sh:121-124]()

---

## Tool and Multi-Turn Configuration

SPO supports agentic workflows where the model interacts with tools (e.g., code interpreters). This is configured via `spo_agent.yaml` and implemented in `SPOToolAgentLoop`.

### Multi-Turn Parameters
The `SPOToolAgentLoop` class initializes limits for interactions:
*   `max_user_turns`: Maximum number of user inputs. [spo/agent_loop/spo_tool_agent_loop.py:88]()
*   `max_assistant_turns`: Maximum number of model responses. [spo/agent_loop/spo_tool_agent_loop.py:89]()
*   `max_parallel_calls`: Number of tool calls allowed in one turn. [spo/agent_loop/spo_tool_agent_loop.py:90]()

### Tool Integration
Tools are registered via a YAML configuration (default: `recipe/spo/spo_tool_config.yaml`). The `SPOToolAgentLoop` uses `initialize_tools_from_config` to instantiate tool classes and `initialize_interactions_from_config` for environment interactions.

**Sources:** [spo/agent_loop/spo_tool_agent_loop.py:79-109](), [spo/config/spo_agent.yaml:20-21](), [spo/estimate_offline_values/eval.sh:21]()

---

## Execution Environment

The training environment is strictly defined to ensure compatibility with specific CUDA and `vLLM` versions.

| Requirement | Specification |
|-------------|---------------|
| Python Version | 3.12 |
| CUDA Version | 12.8 |
| vLLM Version | 0.11.0 |
| Flash Attention | 2.7.4.post1 |
| Verl Commit | `d7944c01e63e9eb639c8357648b7958550591158` |

**Sources:** [spo/README.md:26-58](), [spo/environment.yml:22](), [spo/environment.yml:221]()

---

# Page: HistoSpec Recipe

# HistoSpec Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py](dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py)
- [dapo/dapo_transfer_queue/dapo_ray_trainer.py](dapo/dapo_transfer_queue/dapo_ray_trainer.py)
- [partial_rollout/ray_trainer.py](partial_rollout/ray_trainer.py)
- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/ray_trainer.py](specRL/histoSpec/ray_trainer.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)

</details>



**Purpose**: This document describes the HistoSpec recipe, a model-free speculative decoding system that accelerates RL rollout by using historical response cache. HistoSpec exploits the observation that responses to the same prompts across training epochs often exhibit high similarity, particularly in structured tasks like mathematics and code generation.

For general vLLM rollout infrastructure, see [vLLM Rollout System](#4.3). For other training recipes, see [char_count Recipe (Tutorial)](#7.1) (char_count) and [SPO Recipe](#7.2) (SPO).

**Scope**: This page covers the HistoSpec algorithm, its integration with verl-recipe training loops, the Suffix-Tree-based Distributed Draft Server architecture, configuration options, and performance characteristics. The implementation is based on verl commit `ccd7d93` and uses vLLM patches from Snowflake's ArcticInference project.

---

## Core Concept

HistoSpec implements **speculative decoding** for RL rollout acceleration without requiring a separate draft model. Instead of using a smaller LLM to generate draft sequences, HistoSpec retrieves token segments from historically generated responses to the same or similar prompts. This approach achieves up to **2.1× speedup** while avoiding the computational and training complexity of maintaining a draft model [specRL/histoSpec/README.md:7-13]().

### Key Advantages

The model-free approach provides three main benefits:

1. **Low Drafting Cost**: No GPU inference required for draft generation, making it effective even with large rollout batch sizes [specRL/histoSpec/README.md:16]().
2. **Training Stability**: No need to train or fine-tune draft models during RL training [specRL/histoSpec/README.md:17]().
3. **High Flexibility**: Compatible with synchronous RL, multi-turn RL, and asynchronous RL workflows [specRL/histoSpec/README.md:18]().

### When to Use HistoSpec

HistoSpec is most effective when:
- Training datasets are recycled across multiple epochs [specRL/histoSpec/README.md:9]().
- Responses exhibit structural similarity between epochs (e.g., math problems, code generation) [specRL/histoSpec/README.md:10-11]().
- Large rollout batch sizes are used (where draft model inference would be expensive).
- Maximum response length is substantial (up to 8K tokens in tested configurations) [specRL/histoSpec/README.md:26]().

**Sources**: [specRL/histoSpec/README.md:1-68]()

---

## Architecture

### System Components

```mermaid
graph TB
    subgraph "Training Loop (Python Space)"
        Trainer["SpecRLRayPPOTrainer<br/>(specRL/histoSpec/ray_trainer.py)"]
        CacheMgr["CacheManager<br/>(specRL/histoSpec/cache_manager.py)"]
        CacheWorker["CacheWorker Actor<br/>(specRL/histoSpec/cache_manager.py)"]
    end
    
    subgraph "HistoSpec vLLM Integration"
        MainPPO["histoSpec.main_ppo<br/>(specRL/histoSpec/main_ppo.py)"]
        vLLMPatch["vLLM Plugin Patch<br/>(specRL/histoSpec/vllm_plugin/patch.py)"]
        WorkerBasePatch["WorkerBasePatch<br/>(specRL/histoSpec/vllm_plugin/patch.py)"]
    end
    
    subgraph "Suffix-Tree Draft Server (C++ Entity)"
        DraftServer["RolloutCacheServer<br/>(specrl.suffix_cache)"]
        SuffixTree["Suffix Tree Index"]
    end
    
    MainPPO --> Trainer
    Trainer --> CacheMgr
    CacheMgr -->|"spawns"| CacheWorker
    CacheWorker -->|"starts process"| DraftServer
    DraftServer --> SuffixTree
    
    Trainer --> vLLMPatch
    vLLMPatch --> WorkerBasePatch
```

**Diagram: HistoSpec Architecture and Data Flow**

**Sources**: [specRL/histoSpec/ray_trainer.py:62-105](), [specRL/histoSpec/cache_manager.py:29-62](), [specRL/histoSpec/cache_manager.py:118-159](), [specRL/histoSpec/vllm_plugin/patch.py:25-58]()

### Speculative Decoding Process

```mermaid
sequenceDiagram
    participant Trainer as SpecRLRayPPOTrainer
    participant CM as CacheManager
    participant CW as CacheWorker (Ray)
    participant DS as RolloutCacheServer (C++)
    
    Note over Trainer,DS: Initialization Phase
    Trainer->>CM: __init__(config)
    CM->>CW: spawn per GPU node
    CW->>DS: server.initialize()
    CW->>DS: start() in separate process
    
    Note over Trainer,DS: Rollout Phase
    Trainer->>Trainer: generate_sequences()
    Note right of Trainer: vLLM patch intercepts call
    DS-->>Trainer: provide draft tokens via gRPC
    
    Note over Trainer,DS: Post-Rollout Update
    Trainer->>CM: update_cache(responses)
    CM->>CW: async update
```

**Diagram: Speculative Decoding Workflow with Historical Drafts**

The process operates as follows:

1. **Initialization**: The `CacheManager` initializes `CacheWorker` actors on each GPU node [specRL/histoSpec/cache_manager.py:182-186](). Each worker starts a C++ `RolloutCacheServer` [specRL/histoSpec/cache_manager.py:47-56]().
2. **Draft Retrieval**: The `SpecRLRayPPOTrainer` manages the `cache_manager` which coordinates the distributed suffix cache [specRL/histoSpec/ray_trainer.py:105]().
3. **vLLM Patching**: The system applies patches to vLLM (specifically version 0.10.0) to enable the speculative plugin [specRL/histoSpec/vllm_plugin/patch.py:49-58]().
4. **Verification**: Draft tokens from the suffix tree are verified against the target model's output.
5. **Cache Update**: New responses are periodically pushed back to the `RolloutCacheServer` to improve future draft quality.

**Sources**: [specRL/histoSpec/cache_manager.py:29-159](), [specRL/histoSpec/ray_trainer.py:62-105](), [specRL/histoSpec/vllm_plugin/patch.py:25-58]()

---

## Integration with verl-recipe

### Code Entry Point Replacement

HistoSpec integrates with verl-recipe by providing a replacement for the standard PPO training entry point. The `SpecRLTaskRunner` handles the orchestration of specialized workers [specRL/histoSpec/main_ppo.py:107-163]().

| Component | Standard verl | HistoSpec |
|-----------|---------------|-----------|
| Entry point module | `verl.trainer.main_ppo` | `recipe.specRL.histoSpec.main_ppo` |
| Trainer Class | `RayPPOTrainer` | `SpecRLRayPPOTrainer` [specRL/histoSpec/ray_trainer.py:62]() |
| Worker Class (FSDP) | `AsyncActorRolloutRefWorker` | `SpecRLAsyncActorRolloutRefWorker` [specRL/histoSpec/main_ppo.py:153-159]() |

The `histoSpec.main_ppo` module wraps the standard training loop with speculative decoding capabilities while maintaining full compatibility with the existing verl infrastructure [specRL/histoSpec/main_ppo.py:36-42]().

**Sources**: [specRL/histoSpec/main_ppo.py:25-163](), [specRL/histoSpec/ray_trainer.py:62]()

### Configuration Parameters

HistoSpec uses Hydra for configuration, defaulting to the base `ppo_trainer` settings while allowing specialized overrides [specRL/histoSpec/config/specRL_trainer.yaml:1-7]().

| Parameter | Location | Purpose | Default |
|-----------|----------|---------|---------|
| `enable_spec_decoding` | `actor_rollout_ref.rollout` | Enable/disable speculative decoding | `True` [specRL/histoSpec/cache_manager.py:175]() |
| `port` | `CacheManager` | gRPC port for the draft server | `6378` [specRL/histoSpec/cache_manager.py:38]() |
| `strategy` | `actor_rollout_ref.actor` | Parallelism strategy (e.g., fsdp) | [specRL/histoSpec/main_ppo.py:152]() |

**Sources**: [specRL/histoSpec/config/specRL_trainer.yaml:1-7](), [specRL/histoSpec/cache_manager.py:174-177](), [specRL/histoSpec/main_ppo.py:152-163]()

---

## Installation and Dependencies

### System Dependencies

HistoSpec requires C++ libraries for the Distributed Draft Server:

```bash
sudo apt install -y libprotobuf-dev protobuf-compiler libprotoc-dev \
    libgrpc-dev libgrpc++-dev protobuf-compiler-grpc \
    libxxhash-dev libboost-all-dev cmake
```

### Python Dependencies

The recipe is pinned to a specific verl commit and requires the `specRL` package:

```bash
# Install verl at the pinned commit
pip install verl@git+https://github.com/verl-project/verl.git@ccd7d934f91be98bb3732c78bd1870fa39c399ad

# Install HistoSpec with draft server
pip install git+https://github.com/He-Jingkai/specRL.git --no-build-isolation -v
```

**Version Compatibility**: The plugin currently targets `vllm==0.10.0` [specRL/histoSpec/vllm_plugin/patch.py:49-55]().

**Sources**: [specRL/histoSpec/README.md:36-44](), [specRL/histoSpec/vllm_plugin/patch.py:49-55]()

---

## Performance Characteristics

### Benchmark Results

HistoSpec has been evaluated on Qwen2.5 and Qwen3 models with DAPO training [specRL/histoSpec/README.md:24-28]():

| Configuration | Model | Backend | GPUs | Batch Size | rollout.n | Speedup |
|---------------|-------|---------|------|------------|-----------|---------|
| Qwen3-14B-Base | Qwen3-14B | FSDP | 32 H100 | 256 | 16 | Up to 2.1× |

### Speedup Factors

1. **Zero Drafting Cost**: No GPU inference required for draft generation [specRL/histoSpec/README.md:16]().
2. **CPU Affinity**: The `CacheWorker` sets CPU affinity (cores 0-20) to avoid interference with GPU-heavy rollout tasks [specRL/histoSpec/cache_manager.py:58-63]().
3. **Distributed Caching**: One gRPC server is deployed per GPU node to minimize latency [specRL/histoSpec/cache_manager.py:31-35]().

**Sources**: [specRL/histoSpec/README.md:24-28](), [specRL/histoSpec/cache_manager.py:58-63]()

---

## Usage Example

### Training Script Modification

To use HistoSpec, replace the entry point in your launch command:

```bash
# Replace verl.trainer.main_ppo with recipe.specRL.histoSpec.main_ppo
python3 -m recipe.specRL.histoSpec.main_ppo \
    data.train_files=... \
    actor_rollout_ref.actor.strategy=fsdp
```

### Disabling Speculative Decoding

If needed, the feature can be toggled via Hydra overrides:

```bash
+actor_rollout_ref.rollout.enable_spec_decoding=False
```

**Sources**: [specRL/histoSpec/README.md:48-49](), [specRL/histoSpec/main_ppo.py:36-42]()

---

## Acknowledgments and References

HistoSpec is based on research presented in:

**Paper**: "History Doesn't Repeat Itself but Rollouts Rhyme: Accelerating Reinforcement Learning with HistoRL"  
**Venue**: ASPLOS'26  
**ArXiv**: https://arxiv.org/abs/2508.18588

The implementation leverages vLLM patches from Snowflake's **ArcticInference** project [specRL/histoSpec/README.md:71]().

**Sources**: [specRL/histoSpec/README.md:58-71]()

---

# Page: Speculative Decoding Overview

# Speculative Decoding Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)

</details>



## Purpose and Scope

This page explains the HistoSpec speculative decoding system used in `verl-recipe` to accelerate RL rollout generation. It covers the model-free drafting approach, suffix tree caching, and distributed draft server architecture. HistoSpec leverages token segments from historical responses as draft sequences, achieving up to **2.1× speedup** without requiring GPU inference for drafting [specRL/histoSpec/README.md:1-12]().

## Speculative Decoding Fundamentals

Speculative decoding accelerates token generation by predicting multiple tokens at once using a "draft" sequence, then verifying these predictions with the target model in parallel. Traditional approaches use smaller draft models (e.g., distilled LLMs or EAGLE models) that require GPU inference.

HistoSpec introduces a **model-free** approach that eliminates GPU inference for drafting by leveraging an observation: in RL training, datasets are recycled across multiple epochs, and responses to the same prompts exhibit high similarity, especially in structured tasks like mathematics and code generation [specRL/histoSpec/README.md:9-11](). Instead of generating drafts with a model, HistoSpec retrieves token segments from historical responses cached in previous epochs.

### Key Advantages

| Advantage | Description | Traditional Approach |
|-----------|-------------|---------------------|
| **Low Drafting Cost** | No GPU inference required for drafting [specRL/histoSpec/README.md:16]() | Requires small model inference |
| **Training Stability** | No draft model training during RL [specRL/histoSpec/README.md:17]() | Draft model may need updates |
| **High Flexibility** | Compatible with sync/multi-turn/async RL [specRL/histoSpec/README.md:18]() | May require architecture changes |
| **Large Batch Efficiency** | Effective even with large rollout batches [specRL/histoSpec/README.md:16]() | Draft overhead increases with batch size |

Sources: [specRL/histoSpec/README.md:1-19]()

## HistoSpec Architecture

### System Components

HistoSpec consists of three primary components that work together to enable model-free speculative decoding:

```mermaid
graph TB
    subgraph "HistoSpec System Architecture"
        HistoricalResponses["Historical Responses<br/>(from previous epochs)"]
        DraftServer["RolloutCacheServer<br/>(gRPC-based)"]
        SuffixTree["SuffixCache<br/>(C++ Suffix Tree)"]
        Workers["SpecRLAsyncActorRolloutRefWorker<br/>(Ray actors)"]
        TargetModel["Target Model<br/>(verification)"]
    end
    
    subgraph "Draft Generation Phase"
        Prompt["Current Prompt"]
        ContextMatch["Context Matching<br/>(prefix search)"]
        DraftSequence["Draft Token Sequence<br/>(from historical suffix)"]
    end
    
    subgraph "Verification Phase"
        ParallelVerify["Parallel Verification<br/>(target model forward)"]
        Accept["Accept/Reject Tokens"]
        Output["Final Output"]
    end
    
    HistoricalResponses -->|"indexed by"| SuffixTree
    SuffixTree -->|"stored in"| DraftServer
    
    Prompt -->|"request"| Workers
    Workers -->|"query"| DraftServer
    DraftServer -->|"prefix search"| ContextMatch
    SuffixTree -->|"retrieve"| ContextMatch
    ContextMatch -->|"return"| DraftSequence
    
    DraftSequence -->|"draft tokens"| Workers
    Workers -->|"verify with"| TargetModel
    TargetModel -->|"forward pass"| ParallelVerify
    ParallelVerify -->|"validate"| Accept
    Accept -->|"accepted tokens"| Output
    Output -->|"store for next epoch"| HistoricalResponses
```

**Diagram: HistoSpec System Architecture**

The system operates in a closed loop where historical responses from epoch N are cached and used to accelerate generation in epoch N+1. The suffix tree enables fast retrieval of relevant historical segments [specRL/histoSpec/README.md:9-12]().

Sources: [specRL/histoSpec/README.md:10-20](), [specRL/histoSpec/cache_manager.py:30-56]()

### Suffix Tree Structure

The suffix tree indexes historical responses to enable efficient prefix matching. When a prompt is encountered, the system searches for the longest matching prefix in the tree and retrieves the corresponding suffix as a draft sequence.

```mermaid
graph TD
    subgraph "Suffix Tree Indexing"
        Root["Root Node"]
        
        subgraph "Example: 'The answer is 42'"
            N1["T"]
            N2["h"]
            N3["e"]
            N4["[space]"]
            N5["a"]
            N6["n"]
            N7["s"]
            N8["w"]
            N9["e"]
            N10["r"]
            Leaf1["Leaf: [token_ids, response_id]"]
        end
        
        subgraph "Another Branch"
            B1["T"]
            B2["h"]
            B3["e"]
            B4["[space]"]
            B5["s"]
            B6["o"]
            B7["l"]
            Leaf2["Leaf: [different_tokens]"]
        end
    end
    
    subgraph "Lookup Process"
        Query["Query: 'The answer...'"]
        PrefixMatch["Find Longest<br/>Matching Prefix"]
        RetrieveSuffix["Retrieve Suffix<br/>from Leaf"]
        DraftTokens["Draft: 'is 42'"]
    end
    
    Root --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> Leaf1
    
    Root --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B7
    B7 --> Leaf2
    
    Query --> PrefixMatch
    PrefixMatch -->|"matches"| N10
    N10 --> RetrieveSuffix
    RetrieveSuffix --> DraftTokens
```

**Diagram: Suffix Tree Structure and Lookup**

The suffix tree enables fast lookup, making draft retrieval extremely efficient compared to model inference [specRL/histoSpec/README.md:20]().

Sources: [specRL/histoSpec/README.md:20]()

### Distributed Draft Server

The draft server is implemented as a separate process managed by `CacheWorker` that communicates with vLLM workers using gRPC [specRL/histoSpec/cache_manager.py:30-38](). It manages the `SuffixCache` index and serves draft sequences on demand.

```mermaid
graph LR
    subgraph "Training Process Space"
        Trainer["SpecRLRayPPOTrainer"]
        TaskRunner["SpecRLTaskRunner"]
        CacheMgr["CacheManager"]
    end
    
    subgraph "Ray Actor Nodes"
        WorkerGroup["RayWorkerGroup"]
        SpecWorker["SpecRLAsyncActorRolloutRefWorker"]
        vLLMEngine["vLLM Engine<br/>(patched by specRL_plugin)"]
    end
    
    subgraph "Draft Server Process (gRPC)"
        CacheWorker["CacheWorker (Ray Actor)"]
        RolloutCacheServer["RolloutCacheServer (C++)"]
        SuffixCache["SuffixCache"]
    end
    
    subgraph "Persistent Storage"
        HistoryFiles["Historical Response Files"]
    end
    
    Trainer --> TaskRunner
    TaskRunner --> CacheMgr
    CacheMgr -->|"starts"| CacheWorker
    CacheWorker -->|"spawns"| RolloutCacheServer
    
    SpecWorker -->|"calls"| vLLMEngine
    vLLMEngine -->|"gRPC GetDraft"| RolloutCacheServer
    RolloutCacheServer -->|"lookup"| SuffixCache
    
    HistoryFiles -->|"load"| SuffixCache
```

**Diagram: Distributed Draft Server Architecture**

The `CacheManager` orchestrates `CacheWorker` instances (one per GPU node) [specRL/histoSpec/cache_manager.py:185-186](). Each worker spawns a `RolloutCacheServer` in a separate process with specific CPU affinity to avoid interfering with GPU compute [specRL/histoSpec/cache_manager.py:53-62]().

Sources: [specRL/histoSpec/cache_manager.py:30-62](), [specRL/histoSpec/cache_manager.py:118-186](), [specRL/histoSpec/main_ppo.py:107-163]()

## How HistoSpec Works

### vLLM Patching and Plugin

HistoSpec requires runtime patching of vLLM to support the historical draft retrieval mechanism. This is handled by the `specRL_plugin` [specRL/histoSpec/vllm_plugin/patch.py:25-30]().

- **Patching Mechanism**: The `specRLPatch` class provides a utility for replacing or adding methods to existing vLLM classes or modules [specRL/histoSpec/vllm_plugin/patch_utils.py:25-33]().
- **Activation**: The plugin is activated within the `SpecRLActorRolloutRefWorker` during initialization if the worker is assigned a rollout role [specRL/histoSpec/fsdp_workers.py:28-35]().
- **Version Check**: The plugin currently targets `vllm==0.10.0` and requires the V1 engine (`VLLM_USE_V1=1`) [specRL/histoSpec/vllm_plugin/patch.py:40-55]().

Sources: [specRL/histoSpec/vllm_plugin/patch.py:25-58](), [specRL/histoSpec/vllm_plugin/patch_utils.py:25-141](), [specRL/histoSpec/fsdp_workers.py:25-36]()

### Request Flow

1. **Initialization**: `SpecRLTaskRunner` initializes the `SpecRLRayPPOTrainer` [specRL/histoSpec/main_ppo.py:107-163]().
2. **Cache Setup**: `CacheManager` starts `RolloutCacheServer` instances on each node [specRL/histoSpec/cache_manager.py:185-186]().
3. **Generation**: When a rollout worker (e.g., `SpecRLAsyncActorRolloutRefWorker`) calls `generate`, the patched vLLM engine intercepts the call [specRL/histoSpec/fsdp_workers.py:63-71]().
4. **Draft Retrieval**: The engine sends a gRPC request to the local `RolloutCacheServer` [specRL/histoSpec/cache_manager.py:50]().
5. **Verification**: The target model verifies the historical draft in a single forward pass.

Sources: [specRL/histoSpec/main_ppo.py:107-163](), [specRL/histoSpec/cache_manager.py:30-62](), [specRL/histoSpec/fsdp_workers.py:63-71]()

## Performance Characteristics

### Speedup Analysis

HistoSpec achieves speedup through two mechanisms:
1. **Amortized Generation**: Multiple tokens verified in a single forward pass instead of N separate passes.
2. **Zero Draft Cost**: No GPU inference required for drafting (only memory lookup via gRPC) [specRL/histoSpec/README.md:16]().

### Empirical Results

Our evaluations on Qwen2.5 and Qwen3 models demonstrate up to **2.1× speedup** in rollout and validation phases [specRL/histoSpec/README.md:24]().

**Experiment results**: Qwen3-14B-Base trained with DAPO, temperature = 1, max response length = 8K, FSDP backend, 32 H100 GPU, batch size = 256, rollout.n = 16 [specRL/histoSpec/README.md:26]().

Sources: [specRL/histoSpec/README.md:12-28]()

## Technical Components

### Code Integration Points

The HistoSpec implementation integrates with `verl-recipe` through several key components:

- **Main Entry Point**: `recipe.specRL.histoSpec.main_ppo` replaces the standard PPO entry point [specRL/histoSpec/main_ppo.py:36-42]().
- **Trainer**: `SpecRLRayPPOTrainer` manages the lifecycle of the training and cache infrastructure [specRL/histoSpec/main_ppo.py:25]().
- **Workers**: `SpecRLActorRolloutRefWorker` and `SpecRLAsyncActorRolloutRefWorker` apply the vLLM patches [specRL/histoSpec/fsdp_workers.py:25-38]().
- **Cache Infrastructure**: `CacheManager` and `CacheWorker` handle the distributed C++ draft servers [specRL/histoSpec/cache_manager.py:30-129]().

Sources: [specRL/histoSpec/main_ppo.py:25-42](), [specRL/histoSpec/fsdp_workers.py:25-38](), [specRL/histoSpec/cache_manager.py:30-129]()

### Dependencies

HistoSpec requires additional system dependencies for the C++ draft server:
- `libprotobuf-dev`, `protobuf-compiler`, `libprotoc-dev`
- `libgrpc-dev`, `libgrpc++-dev`, `protobuf-compiler-grpc`
- `libxxhash-dev`, `libboost-all-dev`, `cmake` [specRL/histoSpec/README.md:37-40]().

Sources: [specRL/histoSpec/README.md:37-40]()

---

# Page: Integration and Configuration

# Integration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py](specRL/histoSpec/vllm_plugin/v0_10_0/patch.py)

</details>



## Purpose and Scope

This document explains how to integrate the HistoSpec speculative decoding system into existing verl-recipe training workflows. It covers the installation of required dependencies, replacement of the main training entry point with `recipe.specRL.histoSpec.main_ppo`, and the configuration of the distributed cache infrastructure.

HistoSpec provides a model-free speculative decoding approach that achieves up to **2.1x speedup** in RL rollouts by leveraging historical response segments stored in a suffix-tree-based cache.

---

## Installation Requirements

HistoSpec requires additional C++ dependencies to support the **Suffix-Tree-based Distributed Draft Server**, which manages historical response caching and indexing.

### System Dependencies

The following packages must be installed to support gRPC communication and the high-performance suffix tree implementation:

| Package | Purpose |
|---------|---------|
| `libprotobuf-dev`, `protobuf-compiler` | Protocol buffer serialization |
| `libgrpc-dev`, `libgrpc++-dev` | gRPC communication framework |
| `libxxhash-dev` | Fast hashing for suffix tree nodes |
| `libboost-all-dev` | Boost C++ libraries for data structures |
| `cmake` | Build system for C++ extensions |

```bash
sudo apt install -y libprotobuf-dev protobuf-compiler libprotoc-dev \
    libgrpc-dev libgrpc++-dev protobuf-compiler-grpc \
    libxxhash-dev libboost-all-dev cmake
```

### Python Package Installation

After system dependencies are installed, the `specRL` package and a specific version of `verl` must be installed:

```bash
pip install verl@git+https://github.com/verl-project/verl.git@ccd7d934f91be98bb3732c78bd1870fa39c399ad
pip install git+https://github.com/He-Jingkai/specRL.git --no-build-isolation -v
```

**Sources**: [specRL/histoSpec/README.md:32-44]()

---

## Entry Point Replacement

To enable HistoSpec, the standard `verl.trainer.main_ppo` entry point is replaced with `recipe.specRL.histoSpec.main_ppo`. This module initializes the `SpecRLTaskRunner` and `SpecRLRayPPOTrainer` which orchestrate the cache infrastructure.

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Standard verl"
        BaseMain["verl.trainer.main_ppo"]
        BaseRunner["PPOTaskRunner"]
    end

    subgraph "HistoSpec Recipe"
        HistoMain["recipe.specRL.histoSpec.main_ppo"]
        HistoRunner["SpecRLTaskRunner"]
        HistoTrainer["SpecRLRayPPOTrainer"]
        CacheMgr["CacheManager"]
        CacheWrk["CacheWorker"]
    end

    HistoMain -- "calls" --> HistoRunner
    HistoRunner -- "initializes" --> HistoTrainer
    HistoTrainer -- "manages" --> CacheMgr
    CacheMgr -- "spawns (Ray remote)" --> CacheWrk
    CacheWrk -- "runs" --> Srv["RolloutCacheServer (gRPC)"]
```

**Diagram: Integration Component Mapping**

### Script Modifications

Update your training scripts to point to the recipe's main module:

**Before**:
```bash
python3 -m verl.trainer.main_ppo --config-name=ppo_trainer ...
```

**After**:
```bash
python3 -m recipe.specRL.histoSpec.main_ppo --config-name=specRL_trainer ...
```

The `specRL_trainer.yaml` configuration inherits from `ppo_trainer` but adds necessary hooks for speculative decoding.

**Sources**: [specRL/histoSpec/main_ppo.py:35-42](), [specRL/histoSpec/config/specRL_trainer.yaml:5-7]()

---

## Configuration and Cache Management

The `CacheManager` class handles the lifecycle of the distributed suffix cache. It determines whether to enable caching based on the `actor_rollout_ref.rollout.enable_spec_decoding` configuration.

### Core Components

1.  **CacheWorker**: A Ray remote actor (`@ray.remote(num_cpus=1)`) that runs a gRPC-based `RolloutCacheServer` on each compute node [specRL/histoSpec/cache_manager.py:29-36]().
2.  **CPU Affinity**: To prevent interference with GPU training, the cache server process is pinned to specific CPU cores (default cores 0-20) [specRL/histoSpec/cache_manager.py:58-63]().
3.  **vLLM Patching**: The `SpecRLActorRolloutRefWorker` applies runtime patches to vLLM (specifically targeting v1 engine and version 0.10.0) to support speculative decoding via the `specRL_plugin` [specRL/histoSpec/fsdp_workers.py:25-36](), [specRL/histoSpec/vllm_plugin/patch.py:25-58]().

### Configuration Overrides

Speculative decoding is enabled by default. It can be disabled via Hydra overrides:

```bash
python3 -m recipe.specRL.histoSpec.main_ppo \
    +actor_rollout_ref.rollout.enable_spec_decoding=False
```

**Sources**: [specRL/histoSpec/README.md:46-49](), [specRL/histoSpec/cache_manager.py:161-177]()

---

## Data Flow and Speculative Execution

HistoSpec modifies the vLLM execution path to include a rejection sampling step based on draft tokens retrieved from the suffix cache.

### Execution Flow

```mermaid
sequenceDiagram
    participant Worker as SpecRLActorRolloutRefWorker
    participant vLLM as vLLM Engine (Patched)
    participant Cache as RolloutCacheServer (gRPC)
    
    Worker->>vLLM: generate(prompt_ids)
    vLLM->>Cache: GetDraft(prefix)
    Cache-->>vLLM: draft_token_ids
    vLLM->>vLLM: Target Model Forward (Draft + 1)
    vLLM->>vLLM: rejection_sample_bugfix()
    vLLM-->>Worker: accepted_tokens
    Worker->>Cache: UpdateCache(prompt, response)
```

**Diagram: HistoSpec Rollout Data Flow**

### vLLM Patching Mechanism
The integration uses a `specRLPatch` utility to perform in-place modification of vLLM classes like `WorkerBase` [specRL/histoSpec/vllm_plugin/patch_utils.py:25-76](). This allows HistoSpec to inject logic into the `GPUModelRunner` and `RejectionSampler` without modifying the upstream vLLM source code directly.

Key bugfixes are applied to the rejection sampling kernels (e.g., `sample_recovered_tokens_kernel_bugfix`) to ensure stability during RL training [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py:63-110]().

**Sources**: [specRL/histoSpec/vllm_plugin/patch.py:25-58](), [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py:156-171](), [specRL/histoSpec/cache_manager.py:180-195]()

---

## Troubleshooting

| Issue | Potential Cause | File Reference |
|-------|-----------------|----------------|
| `specRL requires vllm==0.10.0` | Incompatible vLLM version | [specRL/histoSpec/vllm_plugin/patch.py:54]() |
| Cache server port conflict | Port 6378 already in use | [specRL/histoSpec/cache_manager.py:38]() |
| Plugin ignored | `VLLM_USE_V1` not set to 1 | [specRL/histoSpec/vllm_plugin/patch.py:40-47]() |
| Build failure | Missing `libxxhash-dev` or `libgrpc-dev` | [specRL/histoSpec/README.md:37-40]() |

**Sources**: [specRL/histoSpec/README.md:47-56](), [specRL/histoSpec/vllm_plugin/patch.py:40-55]()

---

# Page: Agentic and Multi-Turn Recipes

# 7.4 Agentic and Multi-Turn Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atropos/README.md](atropos/README.md)
- [atropos/__init__.py](atropos/__init__.py)
- [atropos/atropos_client.py](atropos/atropos_client.py)
- [atropos/atropos_data.py](atropos/atropos_data.py)
- [atropos/atropos_ray_trainer.py](atropos/atropos_ray_trainer.py)
- [atropos/config/atropos_trainer.yaml](atropos/config/atropos_trainer.yaml)
- [atropos/generate_proxy.py](atropos/generate_proxy.py)
- [atropos/main_atropos.py](atropos/main_atropos.py)
- [atropos/run_atropos.sh](atropos/run_atropos.sh)
- [atropos/tests/__init__.py](atropos/tests/__init__.py)
- [atropos/tests/test_atropos_client.py](atropos/tests/test_atropos_client.py)
- [deepeyes/deepeyes.py](deepeyes/deepeyes.py)
- [langgraph_agent/__init__.py](langgraph_agent/__init__.py)
- [langgraph_agent/chat_model.py](langgraph_agent/chat_model.py)
- [langgraph_agent/example/README.md](langgraph_agent/example/README.md)
- [langgraph_agent/example/agent.yaml](langgraph_agent/example/agent.yaml)
- [langgraph_agent/example/create_dataset.py](langgraph_agent/example/create_dataset.py)
- [langgraph_agent/example/math_expression.py](langgraph_agent/example/math_expression.py)
- [langgraph_agent/example/run_gpt_oss_20b_bf16.sh](langgraph_agent/example/run_gpt_oss_20b_bf16.sh)
- [langgraph_agent/example/run_qwen2.5_3b.sh](langgraph_agent/example/run_qwen2.5_3b.sh)
- [langgraph_agent/react_agent_loop.py](langgraph_agent/react_agent_loop.py)
- [langgraph_agent/test_react_agent_loop.py](langgraph_agent/test_react_agent_loop.py)
- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)
- [partial_rollout/README.md](partial_rollout/README.md)
- [partial_rollout/README_zh.md](partial_rollout/README_zh.md)
- [partial_rollout/REQUIRED_VERL.txt](partial_rollout/REQUIRED_VERL.txt)
- [partial_rollout/__init__.py](partial_rollout/__init__.py)
- [partial_rollout/agent_loop/__init__.py](partial_rollout/agent_loop/__init__.py)
- [partial_rollout/agent_loop/agent_loop.py](partial_rollout/agent_loop/agent_loop.py)
- [partial_rollout/llm_server.py](partial_rollout/llm_server.py)
- [partial_rollout/main_ppo.py](partial_rollout/main_ppo.py)
- [partial_rollout/prompt_manager.py](partial_rollout/prompt_manager.py)

</details>



This section provides an overview of recipes within `verl-recipe` that implement multi-turn interactions, agentic loops, and complex rollout strategies. Unlike standard RLHF which often focuses on single-turn prompt-response pairs, these recipes allow the model to interact with environments, call tools, or refine responses over multiple steps.

## Agent Loop Architecture

Most agentic recipes in this repository extend the `AgentLoopManager` [recipe/nemo_gym/agent_loop.py:63-68]() and `AgentLoopBase` [recipe/langgraph_agent/react_agent_loop.py:85-91]() abstractions. The common pattern involves a loop where the LLM generates a response, a parser identifies tool calls or environment actions, an executor (sandbox or API) provides feedback, and the loop continues until a termination condition is met.

### Agent Loop Entity Mapping
The following diagram bridges the high-level agentic concepts to the specific classes and files implementing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        ModelThought["Model Reasoning/Thought"]
        ToolOutput["Tool/Environment Output"]
    end

    subgraph "Code Entity Space (verl-recipe)"
        ALM["AgentLoopManager<br/>(verl.experimental.agent_loop.agent_loop)"]
        RLP["ReactAgentLoop<br/>(recipe.langgraph_agent.react_agent_loop)"]
        CM["ChatModel<br/>(recipe.langgraph_agent.chat_model)"]
        Replica["NeMoGymvLLMReplica<br/>(recipe.nemo_gym.replica)"]
        Dataset["NeMoGymJSONLDataset<br/>(recipe.nemo_gym.dataset)"]
    end

    UserPrompt --> ALM
    ALM --> RLP
    RLP --> CM
    CM --> ModelThought
    ModelThought --> ToolOutput
    ToolOutput --> RLP
    Dataset -- "Provides agent_ref" --> ALM
    Replica -- "Rollout Engine" --> CM
```
**Sources:** [recipe/nemo_gym/agent_loop.py:63-91](), [recipe/langgraph_agent/react_agent_loop.py:85-113](), [recipe/nemo_gym/dataset.py:21-78](), [recipe/nemo_gym/replica.py:30-34]().

---

## LangGraph Agent Recipe
The LangGraph integration enables building ReAct (Reasoning and Acting) agents using the LangGraph framework. It features a `ChatModel` [recipe/langgraph_agent/chat_model.py:122-129]() that wraps the `verl` rollout server to allow standard LangChain tool definitions.

*   **Core Logic**: Implements `call_model` and `should_continue` [recipe/langgraph_agent/react_agent_loop.py:40-82]() functions to manage the state machine.
*   **Recursion Control**: Dynamically calculates `recursion_limit` based on `max_assistant_turns` [recipe/langgraph_agent/react_agent_loop.py:133-145]().
*   **Example**: Includes a `MathExpression` tool example for multi-turn reasoning.

For details, see [LangGraph Agent Recipe](#7.4.1).

**Sources:** [recipe/langgraph_agent/react_agent_loop.py:1-181]().

---

## NeMo Gym Integration
This recipe integrates NVIDIA NeMo Gym to provide a unified interface for agentic workplace tasks and math environments.

*   **Retokenization Patching**: Includes a `server_patch.py` [recipe/nemo_gym/server_patch.py:20-42]() to handle retokenization drift in multi-turn trajectories, ensuring token IDs remain consistent across turns.
*   **Multi-Environment Training**: Supports training on multiple different environments simultaneously by routing samples via the `agent_ref` field in the `NeMoGymJSONLDataset` [recipe/nemo_gym/dataset.py:56-75]().
*   **Architecture**: Uses `NeMoGymAgentLoopManager` [recipe/nemo_gym/agent_loop.py:63-91]() to orchestrate the connection between `verl` and NeMo Gym resource servers.

For details, see [NeMo Gym Integration](#7.4.2).

**Sources:** [recipe/nemo_gym/README.rst:1-173](), [recipe/nemo_gym/agent_loop.py:63-176]().

---

## Atropos Integration
Atropos provides a framework for RL environment integration that is environment-agnostic.

*   **Proxy Generation**: Uses `generate_proxy` to interface between the RL algorithm and the external environment.
*   **Polling Mechanism**: Implements `ScoredData` polling to retrieve rewards from long-running environment simulations.
*   **Training Loop**: Integrated with the GRPO training loop for efficient group-based optimization.

For details, see [Atropos Integration](#7.4.3).

**Sources:** [recipe/atropos/main_atropos.py](), [recipe/atropos/generate_proxy.py]().

---

## Partial Rollout Recipe
The Partial Rollout recipe addresses the "long-tail" problem in RL rollouts, where a few long responses create GPU bubbles while shorter responses wait.

*   **Pipeline Efficiency**: Implements sample supplementation and mid-generation interruption to reclaim idle GPU resources.
*   **Resume Capability**: Supports cross-step resume, allowing the model to continue a partial generation in a subsequent iteration.
*   **Algorithm**: Based on the APRIL paper approach for optimized RL training pipelines.

For details, see [Partial Rollout Recipe](#7.4.4).

**Sources:** [recipe/partial_rollout/README.md](), [recipe/partial_rollout/main_ppo.py]().

---

## DeepEyes Visual Tool-Use
DeepEyes extends the agentic framework to multi-modal tasks, specifically visual tool-use. It allows the model to interact with visual environments (e.g., UI navigation or image analysis) by generating tool calls based on visual and textual prompts.

**Sources:** [recipe/deepeyes/deepeyes.py]().

---

## Summary of Agentic Capabilities

| Recipe | Multi-Turn Framework | Environment Interaction | Key Feature |
| :--- | :--- | :--- | :--- |
| **LangGraph** | LangGraph / ReAct | Python Tools | Flexible tool-use definition |
| **NeMo Gym** | NeMo Gym | Resource Servers | Retokenization drift protection |
| **Atropos** | Custom Proxy | Agnostic RL Env | Async reward polling |
| **Partial Rollout** | Sequential | vLLM | GPU bubble reclamation |

### Interaction Flow Entity Space
This diagram shows how the system components interact during a single turn of an agentic loop.

```mermaid
sequenceDiagram
    participant D as NeMoGymJSONLDataset
    participant M as NeMoGymAgentLoopManager
    participant R as NeMoGymvLLMReplica
    participant P as server_patch.py

    D->>M: Provides raw_prompt + agent_ref
    M->>P: Apply retokenization patches
    M->>R: Request Generation
    R->>P: _replace_prefix_tokens()
    P-->>R: Consistent Token IDs
    R-->>M: Response + Tool Calls
    M->>M: Execute Tools / Env Actions
    M->>R: Resume with Tool Output
```
**Sources:** [recipe/nemo_gym/agent_loop.py:87-90](), [recipe/nemo_gym/server_patch.py:20-42](), [recipe/nemo_gym/dataset.py:69-78]().

---

# Page: LangGraph Agent Recipe

# LangGraph Agent Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langgraph_agent/__init__.py](langgraph_agent/__init__.py)
- [langgraph_agent/chat_model.py](langgraph_agent/chat_model.py)
- [langgraph_agent/example/README.md](langgraph_agent/example/README.md)
- [langgraph_agent/example/agent.yaml](langgraph_agent/example/agent.yaml)
- [langgraph_agent/example/create_dataset.py](langgraph_agent/example/create_dataset.py)
- [langgraph_agent/example/math_expression.py](langgraph_agent/example/math_expression.py)
- [langgraph_agent/example/run_gpt_oss_20b_bf16.sh](langgraph_agent/example/run_gpt_oss_20b_bf16.sh)
- [langgraph_agent/example/run_qwen2.5_3b.sh](langgraph_agent/example/run_qwen2.5_3b.sh)
- [langgraph_agent/react_agent_loop.py](langgraph_agent/react_agent_loop.py)
- [langgraph_agent/test_react_agent_loop.py](langgraph_agent/test_react_agent_loop.py)

</details>



The LangGraph Agent recipe provides an integration between the **LangGraph** framework and **verl**'s Reinforcement Learning (RL) training pipeline. It enables training Large Language Models (LLMs) to perform multi-turn reasoning and tool-use by wrapping a LangGraph `StateGraph` within a verl-compatible `AgentLoop`. This recipe is particularly useful for tasks requiring iterative problem-solving, such as complex mathematical reasoning using external calculators.

### Architecture Overview

The integration bridges the gap between LangGraph's message-based state management and verl's token-based distributed rollout system. The architecture consists of a custom `ChatModel` that communicates with verl's `AsyncLLMServerManager`, and a `ReactAgentLoop` that orchestrates the multi-turn interaction logic.

#### Natural Language Space to Code Entity Space Mapping

The following diagram illustrates how conceptual agentic components map to specific implementation classes and files in the recipe.

**Agent Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["Agent Reasoning Loop"]
        B["Tool Execution"]
        C["Conversation History"]
    end

    subgraph "Code Entity Space (verl-recipe)"
        A --> D["ReactAgentLoop (react_agent_loop.py)"]
        B --> E["ToolNode (langgraph.prebuilt)"]
        C --> F["MessagesState (langgraph.graph)"]
        
        D --> G["ChatModel (chat_model.py)"]
        G --> H["AsyncLLMServerManager (verl.experimental)"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [langgraph_agent/react_agent_loop.py:85-95](), [langgraph_agent/chat_model.py:53-60]()

### Core Components

#### ChatModel Integration
The `ChatModel` class in `chat_model.py` inherits from LangChain's `BaseChatModel` [langgraph_agent/chat_model.py:53](). Its primary responsibility is to translate LangGraph's `BaseMessage` objects into tokenized prompts suitable for verl's rollout engines (vLLM or SGLang).

*   **Preprocessing**: It converts conversation history into tokens using the model's tokenizer chat template [langgraph_agent/chat_model.py:155-193](). To maintain consistency during multi-turn rollouts, it stores trajectory metadata (prompt IDs and response masks) within the `AIMessage.response_metadata` [langgraph_agent/chat_model.py:161-166]().
*   **Tool Binding**: The `bind_tools` method formats tools into OpenAI-compatible schemas for the LLM [langgraph_agent/chat_model.py:81-96]().
*   **Token Management**: If the combined history and tool responses exceed the model's context window, it raises a `MaxTokenExceededError` [langgraph_agent/chat_model.py:47-50]().

#### React Agent Loop
The `ReactAgentLoop` implements the standard "Reasoning and Acting" (ReAct) pattern using a LangGraph `StateGraph` [langgraph_agent/react_agent_loop.py:96-113]().

**Rollout Data Flow**
```mermaid
sequenceDiagram
    participant RL as verl PPO/GRPO Trainer
    participant ALM as AgentLoopManager
    participant RAL as ReactAgentLoop
    participant CM as ChatModel
    participant VLLM as vLLM Rollout Server

    RL->>ALM: generate_sequences(batch)
    ALM->>RAL: run(raw_prompt)
    loop Until END or Max Turns
        RAL->>CM: ainvoke(messages)
        CM->>VLLM: generate(prompt_ids)
        VLLM-->>CM: token_ids
        CM-->>RAL: AIMessage (with tool_calls)
        RAL->>RAL: ToolNode (execute tools)
    end
    RAL->>ALM: AgentLoopOutput
    ALM-->>RL: DataProto (concatenated turns)
```
**Sources:** [langgraph_agent/react_agent_loop.py:115-181](), [langgraph_agent/test_react_agent_loop.py:157-158]()

### Implementation Details

#### StateGraph Definition
The graph consists of two primary nodes: `agent` (LLM call) and `tools` (execution) [langgraph_agent/react_agent_loop.py:99-100](). The `should_continue` function determines the next step based on whether the LLM generated tool calls or reached the `max_assistant_turns` limit [langgraph_agent/react_agent_loop.py:51-82]().

#### Recursion Limits
To prevent infinite loops in agentic behavior, the loop calculates a dynamic `recursion_limit` based on the configured `max_assistant_turns` [langgraph_agent/react_agent_loop.py:133-145](). The formula includes a safety factor to account for both agent and tool execution nodes [langgraph_agent/react_agent_loop.py:89-90]().

### MathExpression Example

The `MathExpression` example demonstrates training a model to solve equations using a custom operator `@` (defined as $3a - 2b$) [langgraph_agent/example/math_expression.py:19-31]().

| Component | Implementation | Source |
| :--- | :--- | :--- |
| **Tool Definition** | `calculate(a, b, operand)` | [langgraph_agent/example/math_expression.py:19-31]() |
| **Agent Class** | `MathExpressionReactAgentLoop` | [langgraph_agent/example/math_expression.py:34-38]() |
| **Config** | `agent.yaml` mapping `math_expression` name | [langgraph_agent/example/agent.yaml:1-2]() |
| **Dataset** | `create_dataset.py` generating nested expressions | [langgraph_agent/example/create_dataset.py:25-77]() |

#### Training Workflow
1.  **Dataset Generation**: The script `create_dataset.py` creates training data where the `agent_name` column is set to `math_expression` [langgraph_agent/example/README.md:60-65]().
2.  **Configuration**: The training script (e.g., `run_qwen2.5_3b.sh`) specifies the `agent_loop_config_path` which points to the YAML mapping the agent name to the `MathExpressionReactAgentLoop` class [langgraph_agent/example/run_qwen2.5_3b.sh:45, 129]().
3.  **Rollout**: During training, the `AgentLoopWorker` dynamically loads the agent class. The model learns to call the `calculate` tool iteratively to solve sub-expressions inside parentheses [langgraph_agent/example/README.md:103-142]().

### Configuration Parameters

Key Hydra overrides for LangGraph agents in `ppo_trainer` or `grpo_trainer`:

*   `actor_rollout_ref.rollout.multi_turn.max_assistant_turns`: Limits the number of AI responses in a single trajectory [langgraph_agent/example/run_qwen2.5_3b.sh:127]().
*   `actor_rollout_ref.rollout.multi_turn.max_parallel_calls`: Number of tool calls the agent can make in one turn [langgraph_agent/chat_model.py:69]().
*   `actor_rollout_ref.rollout.agent.agent_loop_config_path`: Path to the YAML file defining agent class mappings [langgraph_agent/example/run_qwen2.5_3b.sh:129]().

**Sources:** [langgraph_agent/react_agent_loop.py:147-155](), [langgraph_agent/example/run_qwen2.5_3b.sh:123-129]()

---

# Page: NeMo Gym Integration

# NeMo Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/__init__.py](nemo_gym/__init__.py)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/configs/math.yaml](nemo_gym/configs/math.yaml)
- [nemo_gym/configs/multienv.yaml](nemo_gym/configs/multienv.yaml)
- [nemo_gym/configs/workplace.yaml](nemo_gym/configs/workplace.yaml)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)

</details>



The NeMo Gym integration allows `verl` to train agentic and multi-modal models using the [NVIDIA NeMo Gym](https://github.com/NVIDIA-NeMo/Gym) framework. This recipe enables offline rollout collection and on-policy training (e.g., DAPO, PPO) across complex environments, including math reasoning and workplace assistant tasks `[nemo_gym/README.rst:1-12]()`.

## Architecture Overview

The integration bridges the `verl` RL training loop with NeMo Gym's environment orchestration. It utilizes a custom `AgentLoopManager` to handle multi-turn interactions and a patched vLLM server to ensure token consistency during the rollout process.

### Code-to-System Mapping
The following diagram illustrates how `verl` components interact with NeMo Gym entities.

**System Component Interaction**
```mermaid
graph TD
    subgraph "verl (Natural Language & Code Space)"
        A["NeMoGymJSONLDataset"] -- "provides agent_ref" --> B["NeMoGymAgentLoopManager"]
        B -- "spawns" --> C["NeMoGymvLLMReplica"]
        C -- "manages" --> D["NeMoGymvLLMHttpServer"]
    end

    subgraph "NeMo Gym (Environment Space)"
        E["RunHelper"] -- "orchestrates" --> F["Agent Server"]
        F -- "interacts with" --> G["Resources Server (Tools/Rewards)"]
        D -- "OpenAI API" --> F
    end

    B -- "initializes" --> E
```
**Sources:** `[nemo_gym/agent_loop.py:63-91]()`, `[nemo_gym/replica.py:19-33]()`, `[nemo_gym/dataset.py:21-78]()`.

## Key Components

### 1. NeMoGymAgentLoopManager
Defined in `[nemo_gym/agent_loop.py:63]()`, this class extends `AgentLoopManager` to coordinate the interaction between the policy model (running in vLLM) and the NeMo Gym environments.

*   **Initialization**: During `create`, it initializes LLM servers, applies critical vLLM patches, and starts the NeMo Gym `RunHelper` `[nemo_gym/agent_loop.py:72-91]()`.
*   **Environment Orchestration**: It uses NeMo Gym's `RunHelper` to manage environment lifecycle and `RolloutCollectionHelper` for gathering trajectories `[nemo_gym/agent_loop.py:166-175]()`.
*   **Configuration**: It resolves environment paths using the `$NEMO_GYM_ROOT` environment variable and processes the `agent_loop_config_path` YAML `[nemo_gym/agent_loop.py:97-126]()`.

### 2. NeMoGymJSONLDataset
The `NeMoGymJSONLDataset` class handles the ingestion of training data containing environment-specific metadata `[nemo_gym/dataset.py:21]()`.

*   **agent_ref**: Each row in the dataset must contain an `agent_ref` field, which NeMo Gym uses to route the prompt to the correct environment server `[nemo_gym/dataset.py:56-75]()`.
*   **Extra Info**: It preserves environment-specific fields (like `tools`) in `extra_env_info` to be passed through to the NeMo Gym request `[nemo_gym/dataset.py:58-68]()`.

### 3. vLLM Server Patching
To ensure stability in agentic workflows, `NeMoGymvLLMHttpServer` applies two specific patches via `[nemo_gym/replica.py:20-27]()`:

*   **Retokenization Drift**: `patch_serving_chat_for_nemo_gym` (in `[nemo_gym/server_patch.py:121]()`) addresses mismatches between chat-templated IDs and raw model IDs. It uses `_replace_prefix_tokens` to ensure the assistant's generation prefix is consistent with the model's expected token sequence `[nemo_gym/server_patch.py:20-43]()`.
*   **Thread Safety**: `patch_hermes_tool_parser_thread_safety` (in `[nemo_gym/server_patch.py:131]()`) caches tokenizer results for the Hermes tool parser to prevent `RuntimeError: Already borrowed` during concurrent vLLM requests `[nemo_gym/server_patch.py:147-173]()`.

## Multi-Environment Training

Multi-environment training is achieved by blending datasets from different tasks. The `agent_ref` field in each data row acts as a router.

**Multi-Environment Data Flow**
```mermaid
sequenceDiagram
    participant D as NeMoGymJSONLDataset
    participant ALM as NeMoGymAgentLoopManager
    participant V as vLLM Server (Patched)
    participant NG as NeMo Gym Environment

    D->>ALM: Row with agent_ref="math_task"
    ALM->>V: Request Generation
    V->>ALM: Tokenized Response
    ALM->>NG: Route to Math Resource Server
    NG->>ALM: Reward & Next State
    
    D->>ALM: Row with agent_ref="workplace_task"
    ALM->>NG: Route to Workplace Assistant
```
**Sources:** `[nemo_gym/README.rst:145-170]()`, `[nemo_gym/dataset.py:56-78]()`.

### Configuration
Training requires a configuration YAML that specifies the `nemo_gym_root` and the list of `config_paths` for all involved environments (e.g., `vllm_model`, `math_with_judge`, `workplace_assistant`) `[nemo_gym/README.rst:151-160]()`.

Example `nemo_gym` config block:
```yaml
nemo_gym:
  nemo_gym_root: $NEMO_GYM_ROOT
  config_paths:
    - $NEMO_GYM_ROOT/responses_api_models/vllm_model/configs/vllm_model_for_training.yaml
    - $NEMO_GYM_ROOT/resources_servers/math_with_judge/configs/math_with_judge.yaml
```
**Sources:** `[nemo_gym/configs/math.yaml:1-6]()`.

## Usage and Launching

Training is typically launched via Slurm scripts that set up a Ray cluster and install the necessary `nemo-gym` dependencies inside the container.

### Slurm Submission
The submission scripts (e.g., `submit_math.sh`, `submit_workplace.sh`) perform the following:
1.  **Environment Setup**: Export `VERL_ROOT` and `NEMO_GYM_ROOT` `[nemo_gym/submit_math.sh:17-22]()`.
2.  **Ray Cluster**: Start a Ray head and worker nodes `[nemo_gym/submit_math.sh:40-59]()`.
3.  **Dependency Injection**: Install `nemo-gym` on the head node at runtime `[nemo_gym/submit_math.sh:75-79]()`.
4.  **Trainer Invocation**: Run `verl.trainer.main_ppo` with the custom dataset and agent loop manager `[nemo_gym/submit_math.sh:99-105]()`.

### Primary CLI Arguments
To enable the integration, the following overrides are required in the training command:
*   `+data.custom_cls.path=recipe/nemo_gym/dataset.py`
*   `+data.custom_cls.name=NeMoGymJSONLDataset`
*   `+actor_rollout_ref.rollout.agent.agent_loop_manager_class=recipe.nemo_gym.agent_loop.NeMoGymAgentLoopManager`
*   `+actor_rollout_ref.rollout.agent.agent_loop_config_path=/path/to/configs/task.yaml`

**Sources:** `[nemo_gym/README.rst:136-144]()`, `[nemo_gym/submit_math.sh:104-105]()`.

---

# Page: Atropos Integration

# Atropos Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atropos/README.md](atropos/README.md)
- [atropos/__init__.py](atropos/__init__.py)
- [atropos/atropos_client.py](atropos/atropos_client.py)
- [atropos/atropos_data.py](atropos/atropos_data.py)
- [atropos/atropos_ray_trainer.py](atropos/atropos_ray_trainer.py)
- [atropos/config/atropos_trainer.yaml](atropos/config/atropos_trainer.yaml)
- [atropos/generate_proxy.py](atropos/generate_proxy.py)
- [atropos/main_atropos.py](atropos/main_atropos.py)
- [atropos/run_atropos.sh](atropos/run_atropos.sh)
- [atropos/tests/__init__.py](atropos/tests/__init__.py)
- [atropos/tests/test_atropos_client.py](atropos/tests/test_atropos_client.py)
- [atropos/tests/test_atropos_data.py](atropos/tests/test_atropos_data.py)
- [atropos/tests/test_generate_proxy.py](atropos/tests/test_generate_proxy.py)

</details>



The Atropos integration allows the `verl` framework to train models using the **Atropos** reinforcement learning environment ecosystem. In this architecture, rollout generation and reward scoring are decoupled from the core training loop and managed by external Atropos environments. The `verl` trainer acts as a consumer that polls pre-scored batches via a Trajectory API and performs updates using Group Relative Policy Optimization (GRPO).

### Overview and Scope

The Atropos integration provides an environment-agnostic design where any Atropos-compatible environment (e.g., MATH, GSM8K, Tool-Calling) can be used without modifying the trainer code [atropos/README.md:3-5](). The system utilizes a proxy mechanism to bridge the communication between Atropos environments (which expect OpenAI-compatible or legacy Atropos API formats) and `verl`'s internal vLLM rollout engines [atropos/generate_proxy.py:1-6]().

---

### System Architecture

The integration consists of four primary components working in a coordinated loop:
1.  **Atropos Trajectory API**: A buffer that stores `ScoredData` pushed by the environment [atropos/README.md:13-14]().
2.  **verl Trainer (`RayAtroposTrainer`)**: A specialized GRPO trainer that polls the API and executes FSDP-based updates [atropos/atropos_ray_trainer.py:32-39]().
3.  **Generate Proxy**: A CPU-only service that translates requests and manages the "drain" state during training transitions [atropos/generate_proxy.py:8-15]().
4.  **Atropos Environment**: The logic that defines the task, interacts with the proxy for rollouts, and scores responses [atropos/README.md:23-24]().

#### Data Flow and Component Interaction

The following diagram illustrates the interaction between the Natural Language Space (Environment/User tasks) and the Code Entity Space.

**Diagram: Atropos Integration Data Flow**
```mermaid
sequenceDiagram
    participant Env as "Atropos Environment (e.g. gsm8k_server.py)"
    participant Proxy as "generate_proxy.py (FastAPI)"
    participant Trainer as "RayAtroposTrainer (verl)"
    participant API as "Atropos Trajectory API (run-api)"
    participant vLLM as "verl vLLM Replicas"

    Note over Env, vLLM: Generation Phase
    Env->>Proxy: POST /v1/chat/completions
    Proxy->>vLLM: Forward to internal vLLM address
    vLLM-->>Proxy: Return Tokens + Logprobs
    Proxy-->>Env: Return Translated Response
    Env->>Env: Score Trajectory
    Env->>API: Push ScoredData

    Note over Trainer, API: Training Phase
    Trainer->>API: poll_batch() via AtroposClient
    API-->>Trainer: Return ScoredData list
    Trainer->>Proxy: POST /pause (Drain in-flight)
    Trainer->>vLLM: sleep_replicas()
    Trainer->>Trainer: FSDP Actor Update (GRPO)
    Trainer->>vLLM: wake_replicas() & update_weights()
    Trainer->>Proxy: POST /resume
```
**Sources:** [atropos/README.md:9-26](), [atropos/generate_proxy.py:8-15](), [atropos/atropos_ray_trainer.py:140-180](), [atropos/atropos_client.py:76-93]()

---

### Implementation Details

#### 1. Generate Proxy (`generate_proxy.py`)
The proxy acts as an intermediary to handle three request formats: legacy Atropos `/generate`, OpenAI `/v1/completions`, and OpenAI `/v1/chat/completions` [atropos/generate_proxy.py:1-6](). 

Key features include:
*   **Drain Support**: The trainer calls `/pause` before sleeping vLLM replicas to prevent CUDA errors from freed GPU memory during active generation [atropos/generate_proxy.py:8-10]().
*   **Round-Robin Backend**: In multi-GPU setups, the proxy distributes requests across all internal vLLM server addresses [atropos/generate_proxy.py:14-15]().
*   **Lifespan Management**: Uses `asynccontextmanager` to manage `httpx.AsyncClient` and `asyncio.Event` for pausing [atropos/generate_proxy.py:54-61]().

**Sources:** [atropos/generate_proxy.py:8-21](), [atropos/generate_proxy.py:46-52]()

#### 2. Atropos Data Conversion (`atropos_data.py`)
The `scored_data_to_dataproto` function converts the raw dictionary format from the Atropos API into `verl.DataProto` objects required by the trainer [atropos/atropos_data.py:28-33]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Padding** | Prompts are left-padded; responses are right-padded [atropos/atropos_data.py:71-75](). |
| **Masking** | `-100` is used for prompt tokens in the mask to identify response start [atropos/atropos_data.py:20-25](). |
| **UIDs** | All sequences in a GRPO group share the same `group_uid` for advantage calculation [atropos/atropos_data.py:51-52](). |
| **Advantages** | Supports optional per-token advantages provided by the environment [atropos/atropos_data.py:101-108](). |

**Sources:** [atropos/atropos_data.py:1-9](), [atropos/atropos_data.py:83-94]()

#### 3. Training Loop (`RayAtroposTrainer`)
The `RayAtroposTrainer` subclasses `RayPPOTrainer` and overrides the `fit()` method to replace the internal rollout generation with API polling [atropos/atropos_ray_trainer.py:32-39]().

**Diagram: RayAtroposTrainer Fit Logic**
```mermaid
graph TD
    subgraph "fit() Loop [atropos_ray_trainer.py]"
        A["poll_batch() from Atropos API"] --> B["scored_data_to_dataproto()"]
        B --> C["proxy.pause() & sleep_replicas()"]
        C --> D["Compute LogProbs (Actor Forward)"]
        D --> E["compute_advantage() (GRPO)"]
        E --> F["actor.update() (FSDP)"]
        F --> G["wake_replicas() & update_weights()"]
        G --> H["proxy.resume()"]
        H --> A
    end
    
    subgraph "Data Entities"
        B1["ScoredData (Dict)"]
        B2["DataProto (Tensors)"]
    end
    
    B1 -.-> B
    B -.-> B2
```
**Sources:** [atropos/atropos_ray_trainer.py:140-190](), [atropos/atropos_ray_trainer.py:200-220]()

---

### Configuration and Launch

Training is orchestrated via `run_atropos.sh`, which manages the lifecycle of the API, the trainer, the proxy, and the environment [atropos/run_atropos.sh:6-11]().

#### Key Configuration Parameters
Parameters are managed via Hydra, extending the base `ppo_trainer` [atropos/config/atropos_trainer.yaml:17-19]().

*   `atropos.api_url`: Connection string for the trajectory API [atropos/config/atropos_trainer.yaml:23]().
*   `trainer.total_training_steps`: Required because there is no static dataset to infer step count [atropos/config/atropos_trainer.yaml:40]().
*   `algorithm.adv_estimator`: Set to `grpo` by default [atropos/config/atropos_trainer.yaml:31]().
*   `reward_model.enable`: Set to `false` as rewards are external [atropos/config/atropos_trainer.yaml:35]().

#### Environment Variables
The launch script uses several environment variables to control the training session:
*   `ATROPOS_ENV`: The Atropos environment module (e.g., `gsm8k_server`) [atropos/run_atropos.sh:30]().
*   `READY_FILE`: A temporary file used to communicate internal vLLM addresses from the trainer to the proxy [atropos/run_atropos.sh:39]().
*   `GROUP_SIZE`: The number of responses per prompt for GRPO [atropos/run_atropos.sh:36]().

**Sources:** [atropos/run_atropos.sh:25-52](), [atropos/main_atropos.py:16-19](), [atropos/atropos_ray_trainer.py:114-130]()

---

# Page: Partial Rollout Recipe

# Partial Rollout Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py](dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py)
- [dapo/dapo_transfer_queue/dapo_ray_trainer.py](dapo/dapo_transfer_queue/dapo_ray_trainer.py)
- [partial_rollout/README.md](partial_rollout/README.md)
- [partial_rollout/README_zh.md](partial_rollout/README_zh.md)
- [partial_rollout/REQUIRED_VERL.txt](partial_rollout/REQUIRED_VERL.txt)
- [partial_rollout/__init__.py](partial_rollout/__init__.py)
- [partial_rollout/agent_loop/__init__.py](partial_rollout/agent_loop/__init__.py)
- [partial_rollout/agent_loop/agent_loop.py](partial_rollout/agent_loop/agent_loop.py)
- [partial_rollout/llm_server.py](partial_rollout/llm_server.py)
- [partial_rollout/main_ppo.py](partial_rollout/main_ppo.py)
- [partial_rollout/prompt_manager.py](partial_rollout/prompt_manager.py)
- [partial_rollout/ray_trainer.py](partial_rollout/ray_trainer.py)
- [specRL/histoSpec/ray_trainer.py](specRL/histoSpec/ray_trainer.py)

</details>



The **Partial Rollout Recipe** provides a specialized reinforcement learning pipeline for synchronous RL training (PPO/GRPO) designed to reclaim GPU bubbles caused by **long-tail response lengths**. In standard synchronous training, the entire GPU cluster idles while waiting for a small fraction (~3%) of extremely long responses to finish. This recipe implements **sample supplementation** and **mid-generation interruption with cross-step resume** to convert these bubbles into useful computation on subsequent prompts [partial_rollout/README.md:1-24]().

## Overview and Background

RL training datasets often exhibit a right-skewed distribution in response length. Long-tail samples are frequently the most informative but stall the training loop. This recipe addresses this by:
1.  **Sample Supplementation**: Feeding new prompts to faster workers as soon as they finish, rather than waiting for the batch to complete [partial_rollout/README.md:19-20]().
2.  **Mid-generation Interruption**: Pausing long-tail samples at the training step boundary, caching their state, and resuming them in the next step with the updated model weights [partial_rollout/README.md:20-21]().
3.  **Off-policy Correction**: Using token-level importance sampling (IS) to correct for the weight-version drift incurred by resumed samples [partial_rollout/README.md:20-21]().

### When to Use
*   **Long-tailed distributions**: When a few samples drag down the step time significantly [partial_rollout/README.md:32-33]().
*   **Synchronous Loops**: This is intended for synchronous `rollout -> train` loops, not fully asynchronous frameworks [partial_rollout/README.md:7-8]().
*   **Multi-turn/Tool-use**: Highly effective for agentic workloads where response lengths vary wildly [partial_rollout/README.md:35-36]().

Sources: [partial_rollout/README.md:1-42]()

## Core Architecture

The architecture bridges the synchronous trainer with a continuous-flow rollout system using a central coordinator, the `RolloutPromptManager`.

### System Data Flow
The diagram below illustrates the transition of prompts from the trainer through the scheduling and execution layers.

**Partial Rollout Data Flow**
```mermaid
graph TD
    subgraph "Trainer Space"
        Trainer["PartialRolloutRayPPOTrainer"]
    end

    subgraph "Coordination Layer"
        RPM["RolloutPromptManager (Ray Actor)"]
        Pending["pending_queue"]
        Ongoing["ongoing_set"]
        Done["done_queue"]
    end

    subgraph "Execution Layer"
        Worker["PartialRolloutAgentLoopWorker"]
        Client["FullyAsyncLLMServerClient"]
        vLLM["PartialRolloutvLLMReplica"]
    end

    Trainer -- "push_batch()" --> RPM
    RPM -- "Internal Move" --> Pending
    Worker -- "pull_prompts()" --> RPM
    RPM -- "pending -> ongoing" --> Ongoing
    Worker -- "generate_for_prompt()" --> Client
    Client -- "HTTP generate" --> vLLM
    vLLM -- "Result" --> Worker
    Worker -- "push_prompts()" --> RPM
    RPM -- "ongoing -> done" --> Done
    Trainer -- "pull_batch()" --> RPM
    RPM -- "assemble_batch" --> Trainer
```
Sources: [partial_rollout/README.md:47-79](), [partial_rollout/prompt_manager.py:52-73]()

### Key Components

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Trainer** | `PartialRolloutRayPPOTrainer` | Orchestrates the `fit` loop, pushes prompts, and pulls completed batches [partial_rollout/ray_trainer.py:35-36](). |
| **Coordinator** | `RolloutPromptManager` | A single-threaded Ray actor managing three queues: `pending`, `ongoing`, and `done` [partial_rollout/prompt_manager.py:52-73](). |
| **Worker** | `PartialRolloutAgentLoopWorker` | Runs a `run_continuous` loop to pull prompts and execute rollouts [partial_rollout/README.md:77-77](). |
| **LLM Server** | `PartialRolloutLLMServerManager` | Manages vLLM replicas and forces the use of `FullyAsyncLLMServerClient` [partial_rollout/llm_server.py:26-42](). |
| **Client** | `FullyAsyncLLMServerClient` | Handles the transparent retry logic when a generation is aborted due to a step boundary [partial_rollout/llm_server.py:53-56](). |

Sources: [partial_rollout/README.md:73-79](), [partial_rollout/ray_trainer.py:35-113](), [partial_rollout/prompt_manager.py:52-101](), [partial_rollout/llm_server.py:26-74]()

## Implementation Details

### PartialRolloutRayPPOTrainer
The trainer overrides the standard PPO generation flow to interact with the `RolloutPromptManager`.

*   **Initialization**: It monkey-patches `LLMServerManager` with `PartialRolloutLLMServerManager` to ensure the correct server and client classes are used [partial_rollout/ray_trainer.py:102-107]().
*   **Generation Loop (`_fit_generate`)**: Instead of generating a batch directly, it pushes prompts into the `RolloutPromptManager` and then calls `pull_batch` which blocks until a full batch of size `gen_batch_size` is ready [partial_rollout/ray_trainer.py:114-150]().
*   **Weight Updates**: It wraps weight updates with `cancel()` and `resume()` calls to the `llm_server_manager` to safely pause rollouts during the parameter sync [partial_rollout/README.md:84-85]().

Sources: [partial_rollout/ray_trainer.py:35-150](), [partial_rollout/llm_server.py:58-62]()

### RolloutPromptManager
The manager acts as the source of truth for prompt states.

*   **Atomic Transitions**: Ray actors are single-threaded, ensuring transitions like `pending -> ongoing` are atomic without explicit locks [partial_rollout/prompt_manager.py:71-72]().
*   **Backpressure**: `push_batch` returns a boolean indicating if the manager can accept more prompts, calculated using a `_PREFETCH_FACTOR` (default 2x batch size) [partial_rollout/prompt_manager.py:27-31](), [partial_rollout/prompt_manager.py:108-115]().
*   **Event-based Synchronization**: Uses `asyncio.Event` (`_batch_ready` and `_prompts_pending`) to avoid busy polling during `pull_batch` and `pull_prompts` [partial_rollout/prompt_manager.py:90-101]().

Sources: [partial_rollout/prompt_manager.py:52-145]()

### Mid-Generation Interruption (APRIL Approach)
The recipe implements the interruption logic via a Python-side gate in the vLLM server wrapper.

**Interruption and Resume Mechanism**
```mermaid
sequenceDiagram
    participant T as Trainer
    participant LSM as PartialRolloutLLMServerManager
    participant C as FullyAsyncLLMServerClient
    participant R as PartialRolloutvLLMReplica

    T->>LSM: cancel()
    LSM->>R: replica.cancel()
    Note over R: Set _resume_event = False<br/>Call abort_all_requests()
    R-->>C: HTTP 499 / Aborted
    Note over C: Caught by retry loop<br/>Wait for resume
    T->>T: update_weights()
    T->>LSM: resume()
    LSM->>R: replica.resume()
    Note over R: Set _resume_event = True
    C->>R: retry generate()
    R-->>C: Success (New Weight Version)
```
Sources: [partial_rollout/README.md:17-24](), [partial_rollout/llm_server.py:58-62](), [partial_rollout/README_zh.md:76-77]()

### Continuous Worker Loop
The `PartialRolloutAgentLoopWorker` runs a persistent loop `run_continuous`. It paces pulls based on **trajectories** rather than prompts.

*   **Trajectory-grained Pacing**: A worker can pull a new prompt as soon as `inflight_traj + n <= max_inflight_prompts * n`. This means a long-tail trajectory from a previous prompt does not block new prompts from entering the pipeline [partial_rollout/README.md:77-77](), [partial_rollout/README_zh.md:86-86]().
*   **Weight Versioning**: The trainer writes the current `global_steps` into `gen_batch.meta_info`. The `FullyAsyncLLMServerClient` records the actual weight version active when the generation successfully completes, enabling precise Importance Sampling correction [partial_rollout/README_zh.md:85-85]().

Sources: [partial_rollout/README_zh.md:81-90](), [partial_rollout/prompt_manager.py:82-89]()

## Configuration

Key Hydra overrides required for this recipe:

| Parameter | Value / Role |
| :--- | :--- |
| `+async_training.partial_rollout` | `True` (Enables retry logic in `FullyAsyncLLMServerClient`) [partial_rollout/llm_server.py:36-38](). |
| `actor_rollout_ref.rollout.mode` | `async` (Required for the manager to use async clients) [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml:189-189](). |
| `trainer.total_epochs` | Configures the number of passes over the dataset [partial_rollout/ray_trainer.py:155-155](). |

Sources: [partial_rollout/llm_server.py:26-42](), [partial_rollout/README_zh.md:113-115]()

---

# Page: Tool-Use and Code Execution Recipes

# Tool-Use and Code Execution Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/daytona_sandbox_tool.py](retool/daytona_sandbox_tool.py)
- [retool/daytona_tool_config.yaml](retool/daytona_tool_config.yaml)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



This section provides an overview of recipes within the `verl-recipe` repository that enable Large Language Models (LLMs) to interact with external environments, specifically through code execution and remote reward APIs. These recipes focus on strategic tool use—where the model decides when and how to use a tool to solve complex reasoning tasks—and generative reward modeling, where external LLMs or sandboxed code provide feedback during the RL loop.

## Overview of Tool-Use and Code Execution

The `verl-recipe` extension provides infrastructure for "think-execute-feedback" cycles. Instead of simple single-turn responses, these recipes support multi-turn trajectories where models can emit code blocks, receive execution results from a sandbox, and continue reasoning based on those results [retool/README.md:23-25]().

### ReTool: Strategic Tool Use
ReTool (Reinforcement Learning for Strategic Tool Use) focuses on math reasoning by allowing models to use a Python interpreter to verify or calculate intermediate steps. It utilizes a two-phase workflow:
1.  **Cold Start SFT**: Supervised fine-tuning using code-enhanced trajectories [retool/README.md:19-21]().
2.  **Policy Optimization (RL)**: Training via PPO or GRPO where the model interacts with a sandbox (e.g., `Daytona` or `SandboxFusion`) in real-time [retool/README.md:23-25]().

For details, see [ReTool Recipe](#7.5.1).

### Remote Reward APIs
For tasks where binary success/failure is insufficient, `verl-recipe` supports integrating Generative Reward Models (GenRM). This is achieved by offloading reward computation to remote inference servers (like vLLM or SGLang) that host a judge model. This architecture allows the RL training loop to remain efficient while utilizing heavy-weight reward models.

For details, see [GenRM Remote and Reward APIs](#7.5.2).

## System Architecture: Tool-Execution Workflow

The following diagram illustrates how the `verl` framework bridges natural language reasoning with the code execution space during a multi-turn rollout.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (verl.trainer)"
        A["main_ppo.py"] -- "configures" --> B["CustomRLHFDataset"]
        B -- "provides" --> C["Prompt (User Question)"]
        C -- "generates" --> D["Assistant Thought + <code>"]
    end

    subgraph "Code Entity Space (verl.tools)"
        D -- "triggers" --> E["CustomDaytonaSandboxTool::execute"]
        E -- "calls" --> F["_normalize_code"]
        F -- "sends to" --> G["Daytona Sandbox / SandboxFusion"]
        G -- "returns" --> H["ToolResponse (stdout/stderr)"]
    end

    H -- "fed back to" --> D
    D -- "final answer" --> I["compute_score (Reward Function)"]
```
**Sources:** [retool/retool.py:30-59](), [retool/daytona_sandbox_tool.py:170-182](), [retool/run_qwen2-32b_ppo.sh:59-76]()

## Tool Integration Components

Tool-use recipes rely on specific classes to bridge the gap between model generation and environment execution.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Dataset Loader** | `CustomRLHFDataset` | Processes multi-turn datasets (e.g., AIME) and injects tool schemas [retool/retool.py:62-78](). |
| **Tool Schema** | `OpenAIFunctionToolSchema` | Defines the `code_interpreter` function interface for the model [retool/daytona_sandbox_tool.py:26-44](). |
| **Sandbox Interface** | `CustomDaytonaSandboxTool` | Manages Daytona sandbox lifecycles (create, execute, delete) [retool/daytona_sandbox_tool.py:93-167](). |
| **Reward Logic** | `compute_score` | Combines ground-truth accuracy with tool-call incentives [retool/retool.py:83-96](). |

### Tool-to-Execution Mapping
This diagram shows the relationship between the tool configuration and the internal execution logic.

```mermaid
graph LR
    subgraph "Configuration (YAML)"
        TC["daytona_tool_config.yaml"] -- "class_name" --> CI["CustomDaytonaSandboxTool"]
    end

    subgraph "Internal Logic"
        CI -- "uses" --> AS["AsyncDaytona SDK"]
        CI -- "implements" --> EX["execute()"]
        EX -- "regex" --> CP["code_pattern"]
    end

    subgraph "Execution"
        CP -- "extracts" --> PY["Python Script"]
        PY -- "runs in" --> SB["Sandbox Instance"]
    end
```
**Sources:** [retool/daytona_tool_config.yaml:1-2](), [retool/daytona_sandbox_tool.py:93-111](), [retool/daytona_sandbox_tool.py:170-182]()

## Key Files and Citations

- **Retool Implementation**: `retool/retool.py` defines the custom dataset and reward logic [retool/retool.py:1-96]().
- **Daytona Sandbox**: `retool/daytona_sandbox_tool.py` implements the async tool for Daytona-based code execution [retool/daytona_sandbox_tool.py:1-200]().
- **Training Scripts**: `retool/run_qwen2-32b_ppo.sh` and `retool/run_qwen2-32b_dapo.sh` demonstrate how to launch tool-use RL with `vLLM` rollout and `FSDP` training [retool/run_qwen2-32b_ppo.sh:59-123](), [retool/run_qwen2-32b_dapo.sh:52-107]().
- **Data Preprocessing**: `retool/retool_sft_preprocess.py` converts raw trajectories into standard OpenAI-style tool calling messages [retool/retool_sft_preprocess.py:18-124]().

---
**Child Pages:**
- [ReTool Recipe](#7.5.1)
- [GenRM Remote and Reward APIs](#7.5.2)

---

# Page: ReTool Recipe

# ReTool Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/daytona_sandbox_tool.py](retool/daytona_sandbox_tool.py)
- [retool/daytona_tool_config.yaml](retool/daytona_tool_config.yaml)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)
- [retool/run_qwen2_7b_sft_npu.sh](retool/run_qwen2_7b_sft_npu.sh)

</details>



ReTool (Reinforcement Learning for Strategic Tool Use) is a two-phase workflow designed to enable LLMs to master strategic tool use, particularly for complex reasoning tasks like mathematics. The recipe transitions a model from a supervised "cold start" using high-quality code-enhanced trajectories to an autonomous RL phase where the model interacts with a sandbox environment to optimize its own reasoning and tool-calling strategies [retool/README.md:15-26]().

## Workflow Overview

The ReTool recipe implements a "think-execute-feedback" cycle. During RL, the model dynamically inserts code blocks, sends them to a sandbox for execution, and receives results or errors to guide subsequent reasoning steps [retool/README.md:25-26]().

| Phase | Purpose | Dataset | Key Script |
| :--- | :--- | :--- | :--- |
| **SFT Cold Start** | Master basic tool calling and result analysis. | `JoeYing/ReTool-SFT` | `retool/run_qwen2_7b_sft_npu.sh` |
| **RL Optimization** | Optimize tool-use strategy via environment feedback. | `BytedTsinghua-SIA/DAPO-Math-17k` | `retool/run_qwen2-32b_dapo.sh` |

**Sources:** [retool/README.md:9-26](), [retool/run_qwen2_7b_sft_npu.sh:1-10](), [retool/run_qwen2-32b_dapo.sh:1-12]()

---

## Data Preparation and SFT

The SFT phase utilizes a specialized dataset containing multi-turn tool calling messages. The preprocessing script `retool_sft_preprocess.py` converts raw data into a standard format compatible with the `verl` SFT trainer.

### SFT Preprocessing Logic
The script `retool/retool_sft_preprocess.py` extracts specific tags to structure the conversation:
*   `extract_code_message`: Identifies `<code>` tags to generate `tool_calls` for the `code_interpreter` [retool/retool_sft_preprocess.py:29-56]().
*   `extract_answer_message`: Identifies `<answer>` tags for final assistant responses [retool/retool_sft_preprocess.py:58-72]().
*   `extract_interpreter_message`: Identifies `<interpreter>` tags to represent the environment's `tool` role output [retool/retool_sft_preprocess.py:74-88]().

### NPU Training Configuration
The recipe provides specific scripts for Ascend NPU hardware, utilizing `torchrun` with FSDP and Ulysses sequence parallelism [retool/run_qwen2_7b_sft_npu.sh:15-34]().

**Sources:** [retool/retool_sft_preprocess.py:1-136](), [retool/run_qwen2_7b_sft_npu.sh:1-34]()

---

## Sandbox and Tool Integration

ReTool supports two primary sandbox backends for executing Python code: **SandboxFusion** (local/distributed execution) and **Daytona** (isolated containerized sandboxes).

### Code Execution Data Flow
The following diagram illustrates how the `CustomSandboxFusionTool` and `CustomDaytonaSandboxTool` interface between the model's natural language output and the code execution environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["Assistant Message"] -- "Regex: code_pattern" --> B["Python Code Block"]
    end

    subgraph "Code Entity Space (Execution Infrastructure)"
        B -- "parameters['code']" --> C["_normalize_code()"]
        C -- "append print()" --> D["execute()"]
        
        subgraph "Backend: Daytona"
            D -- "AsyncDaytona.create()" --> E["Daytona Sandbox"]
            E -- "sandbox.run_code()" --> F["Execution Result"]
        end

        subgraph "Backend: SandboxFusion"
            D -- "execution_pool.execute.remote()" --> G["verl.tools.sandbox_fusion_tools"]
            G --> F
        end
    end

    F -- "ToolResponse" --> H["LLM Context (Next Turn)"]
```
**Sources:** [retool/retool.py:30-60](), [retool/daytona_sandbox_tool.py:76-90](), [retool/daytona_sandbox_tool.py:170-185]()

### Sandbox Configurations
*   **Daytona:** Configured via `daytona_tool_config.yaml`, supporting rate limits, auto-stop intervals, and snapshots [retool/daytona_tool_config.yaml:1-13]().
*   **Normalization:** Both tools use `_normalize_code` or similar logic to ensure the final line of a script is wrapped in a `print()` statement if it isn't already, ensuring the model can "see" the result [retool/retool.py:42-50](), [retool/daytona_sandbox_tool.py:82-90]().

---

## Reinforcement Learning Phase

The RL phase supports both PPO and GRPO (DAPO variant). It leverages the `CustomRLHFDataset` and a specialized `compute_score` function to handle multi-turn tool trajectories.

### Reward Function Logic
The `compute_score` function in `retool/retool.py` implements a hybrid reward:
1.  **Accuracy Reward:** Uses `math_dapo.compute_score` to verify the `\boxed{...}` answer against the ground truth [retool/retool.py:83-86]().
2.  **Strategic Tool-Use Incentive:** If the final answer is incorrect (score < 0), the model receives a small penalty reduction (bonus) based on the number of turns, encouraging it to explore longer, tool-assisted reasoning paths [retool/retool.py:88-91]().

### Distributed Training Architecture
The RL scripts (e.g., `run_qwen2-32b_ppo.sh`) utilize verl's distributed components:
*   **Actor/Rollout:** vLLM or SGLang in `async` mode for generation [retool/run_qwen2-32b_ppo.sh:92-94](), [retool/run_gpt_oss_ppo.sh:93-94]().
*   **Multi-turn Rollout:** Enabled via `actor_rollout_ref.rollout.multi_turn.enable=True`, with a specified `tool_config_path` [retool/run_qwen2-32b_ppo.sh:95-98]().
*   **Parallelism:** Combines Tensor Model Parallelism (`infer_tp`) for rollout and Ulysses Sequence Parallelism (`train_sp`) for training [retool/run_qwen2-32b_ppo.sh:50-51]().

**RL System Entity Mapping**
```mermaid
graph LR
    subgraph "Trainer Logic (verl.trainer.main_ppo)"
        T["main_ppo"] --> D["CustomRLHFDataset"]
        T --> R["compute_score"]
    end

    subgraph "Rollout Infrastructure"
        D -- "agent_name: tool_agent" --> V["vLLM Rollout"]
        V -- "multi_turn: True" --> S["Sandbox Tool"]
        S -- "tool_config_path" --> C["daytona_tool_config.yaml"]
    end

    subgraph "Algorithm Configuration"
        T -- "adv_estimator: grpo" --> G["GRPO Advantage"]
        T -- "adv_estimator: gae" --> P["PPO/Critic"]
    end
```
**Sources:** [retool/retool.py:62-96](), [retool/run_qwen2-32b_ppo.sh:59-123](), [retool/run_qwen2-32b_dapo.sh:52-107]()

---

# Page: GenRM Remote and Reward APIs

# GenRM Remote and Reward APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



This page explains the integration of Generative Reward Models (GenRM) and external reward APIs within the `verl-recipe` framework. It details how to leverage remote inference servers (such as vLLM or SGLang) for reward computation, the implementation of custom reward functions for multi-turn tool-use trajectories, and the configuration of these components for Reinforcement Learning (RL) training.

## Overview of Remote Reward Integration

In complex RL tasks, such as strategic tool-use or mathematical reasoning, reward computation often requires more than simple string matching. `verl-recipe` supports offloading these computations to external services or custom Python logic that can interact with sandboxes and remote LLM judges.

The system relies on the `custom_reward_function` configuration to point the trainer to specific logic that processes generated responses, extracts answers, and assigns scores based on ground truth or environment feedback [retool/run_qwen2-32b_ppo.sh:75-76]().

### Data Flow for Remote Rewards

The following diagram illustrates the data flow from the RL trainer to the reward computation logic and back.

**Reward Computation Data Flow**
```mermaid
graph TD
    subgraph "Training Loop Space"
        Trainer["verl.trainer.main_ppo"]
        Rollout["actor_rollout_ref (vLLM/SGLang)"]
    end

    subgraph "Code Entity Space"
        RewardFunc["retool.py: compute_score"]
        Sandbox["CustomSandboxFusionTool"]
        Dataset["CustomRLHFDataset"]
    end

    Trainer -->|Initiate Rollout| Rollout
    Rollout -->|Generated Trajectory| RewardFunc
    RewardFunc -->|Extract Code| Sandbox
    Sandbox -->|Execute| ExecutionResult["Sandbox Execution"]
    ExecutionResult -->|Feedback| RewardFunc
    RewardFunc -->|Final Score| Trainer
```
**Sources:** [retool/retool.py:30-59](), [retool/run_qwen2-32b_ppo.sh:59-76](), [retool/retool.py:83-96]()

## Custom Reward Function Pattern

The core of the generative reward integration is the `compute_score` function. In the `retool` recipe, this function is responsible for parsing mathematical answers and providing strategic incentives for tool usage [retool/retool.py:83-96]().

### Key Components of `compute_score`
1.  **Answer Extraction:** Uses `math_dapo.compute_score` with `strict_box_verify=True` to extract the final answer from the `\boxed{...}` LaTeX environment [retool/retool.py:85]().
2.  **Strategic Incentives:** Implements a reward shaping mechanism where models are encouraged to call tools. If the final answer is incorrect (score < 0), a small positive bias is added based on the number of turns taken, calculated as `(num_turns - 2) / 2 * 0.1` [retool/retool.py:88-91]().
3.  **Metadata Handling:** The function receives `extra_info`, which contains rollout metadata such as `num_turns`, allowing for complex, state-dependent reward logic [retool/retool.py:88]().

**Sources:** [retool/retool.py:83-96](), [retool/run_qwen2-32b_ppo.sh:75-76]()

## Remote API and Sandbox Integration

For recipes like `retool`, the reward is not just based on the final string but on the validity of the intermediate code execution.

### Sandbox Fusion Tool
The `CustomSandboxFusionTool` extends `SandboxFusionTool` to handle Python code execution within a secure environment [retool/retool.py:30-33]().
*   **Pattern Matching:** It uses `re.compile(r"```python(.*?)```", re.DOTALL)` to identify executable blocks in the assistant's response [retool/retool.py:33]().
*   **Automatic Printing:** To ensure the model's intent is captured, the tool automatically wraps the last line of a code block in a `print()` statement if it isn't already there [retool/retool.py:43-50]().
*   **Asynchronous Execution:** Code is sent to a remote execution pool via `self.execution_pool.execute.remote(...)` to maintain high throughput during RL training [retool/retool.py:57]().

### Remote Rollout Engines
`verl-recipe` supports multiple backends for generating the trajectories that GenRMs evaluate:
*   **vLLM:** Configured via `actor_rollout_ref.rollout.name=vllm` [retool/run_qwen2-32b_ppo.sh:92]().
*   **SGLang:** Configured via `actor_rollout_ref.rollout.name=sglang`, often used with specific backends like `triton` for optimized attention [retool/run_gpt_oss_ppo.sh:93-101]().

**Sources:** [retool/retool.py:30-61](), [retool/run_qwen2-32b_ppo.sh:92-94](), [retool/run_gpt_oss_ppo.sh:93-101]()

## Configuration and Deployment

Integrating these APIs requires specific Hydra overrides in the training shell scripts.

| Parameter | Description | Example Value |
| :--- | :--- | :--- |
| `data.custom_cls.path` | Path to the custom dataset class | `recipe/retool/retool.py` |
| `data.custom_cls.name` | Name of the dataset class | `CustomRLHFDataset` |
| `custom_reward_function.path` | Path to the reward logic file | `recipe/retool/retool.py` |
| `custom_reward_function.name` | Function name for scoring | `compute_score` |
| `actor_rollout_ref.rollout.multi_turn.enable` | Enables multi-turn tool interaction | `True` |
| `actor_rollout_ref.rollout.multi_turn.tool_config_path` | Path to YAML defining tool schemas | `recipe/retool/sandbox_fusion_tool_config.yaml` |

**Sources:** [retool/run_qwen2-32b_ppo.sh:73-76](), [retool/run_qwen2-32b_ppo.sh:95-98]()

### System Architecture: Trainer to Remote API

The following diagram bridges the high-level configuration to the specific code entities that manage remote reward and rollout interactions.

**Remote API Integration Architecture**
```mermaid
graph LR
    subgraph "Hydra Config (YAML/SH)"
        C1["custom_reward_function.path"]
        C2["actor_rollout_ref.rollout.name"]
    end

    subgraph "verl Framework"
        Trainer["verl.trainer.main_ppo"]
        RM["RewardManager"]
    end

    subgraph "Recipe Implementation"
        CRF["retool.py: compute_score"]
        DS["retool.py: CustomRLHFDataset"]
    end

    subgraph "Remote Services"
        VLLM["vLLM / SGLang Server"]
        SB["Sandbox / Execution Pool"]
    end

    C1 -.-> CRF
    C2 -.-> VLLM
    Trainer --> RM
    RM --> CRF
    CRF --> SB
    Trainer --> DS
    Trainer --> VLLM
```
**Sources:** [retool/retool.py:62-96](), [retool/run_qwen2-32b_ppo.sh:59-98](), [retool/run_gpt_oss_ppo.sh:59-101]()

---

# Page: Knowledge Distillation Recipes

# Knowledge Distillation Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gkd/megatron/README.md](gkd/megatron/README.md)
- [gkd/megatron/config/on_policy_distill_trainer.yaml](gkd/megatron/config/on_policy_distill_trainer.yaml)
- [gkd/megatron/config/runtime_env.yaml](gkd/megatron/config/runtime_env.yaml)
- [gkd/megatron/main_gkd.py](gkd/megatron/main_gkd.py)
- [gkd/megatron/megatron_distill_losses.py](gkd/megatron/megatron_distill_losses.py)
- [gkd/megatron/megatron_kl_loss.py](gkd/megatron/megatron_kl_loss.py)
- [gkd/megatron/megatron_utils.py](gkd/megatron/megatron_utils.py)
- [gkd/megatron/megatron_workers.py](gkd/megatron/megatron_workers.py)
- [gkd/megatron/ray_trainer.py](gkd/megatron/ray_trainer.py)
- [gkd/megatron/run_moonlight_dsv3_training.sh](gkd/megatron/run_moonlight_dsv3_training.sh)
- [gkd/megatron/teacher/__init__.py](gkd/megatron/teacher/__init__.py)

</details>



Knowledge Distillation (KD) in `verl-recipe` focuses on on-policy methods where a student model learns to imitate a high-performance teacher model using samples generated by the student's current policy. This approach reduces distributional mismatch compared to standard Supervised Fine-Tuning (SFT) and provides dense, per-token learning signals that often converge faster than pure reinforcement learning.

## Overview of KD Recipes

The repository provides specialized recipes for high-throughput distillation and reproduction of state-of-the-art reasoning models:

*   **GKD Megatron Async Distillation**: A high-performance pipeline utilizing Megatron-LM and vLLM. It features asynchronous scheduling to overlap rollout, teacher inference, and student updates, effectively eliminating hardware idle time. For details, see [GKD Megatron Async Distillation](#7.6.1).
*   **DeepSeek R1 Reproduction**: A set of recipes designed to reproduce the distillation phase of the DeepSeek R1 series, focusing on open math reasoning tasks. For details, see [DeepSeek R1 Reproduction and Open Math Reasoning](#7.6.2).

### Code Entity Mapping

The following diagram illustrates how the distillation logic bridges the gap between high-level Ray orchestration and low-level Megatron/vLLM execution.

**Distillation System Architecture**
```mermaid
graph TD
    subgraph "Ray Control Plane"
        DRV["OnPolicyDistillTrainer (ray_trainer.py)"]
        TR["TaskRunner (main_gkd.py)"]
    end

    subgraph "Worker Groups (Code Entity Space)"
        AW["MegatronOnPolicyDistillActorWorker"]
        RW["MegatronOnPolicyDistillRolloutWorker"]
        TC["TeacherClient (teacher/client.py)"]
    end

    subgraph "Computational Kernels"
        KL["vocab_parallel_kl_divergence (megatron_kl_loss.py)"]
        VLLM["vLLM Rollout Engine"]
    end

    TR -- "init" --> DRV
    DRV -- "manage" --> AW
    DRV -- "manage" --> RW
    DRV -- "request top-k" --> TC
    AW -- "compute loss" --> KL
    RW -- "generate" --> VLLM
```
Sources: [gkd/megatron/main_gkd.py:97-102](), [gkd/megatron/ray_trainer.py:110-116](), [gkd/megatron/megatron_kl_loss.py:148-161]()

---

## GKD Megatron Async Distillation

The Generalized Knowledge Distillation (GKD) recipe is optimized for large-scale training using the Megatron backend. The core objective is to minimize the KL divergence between the student's logits and the teacher's top-k distribution [gkd/megatron/README.md:19-26]().

### Key Features
*   **Asynchronous Schedulers**: Implements `one_step_off` and `two_step_off` schedulers in `OnPolicyDistillTrainer` to overlap rollout generation with model updates [gkd/megatron/README.md:38-54]().
*   **Efficient Weight Sync**: Replaces standard Ray collective broadcasts with a "gather-to-root" and "bulk-load" strategy, achieving significant speedups in actor-to-rollout weight synchronization [gkd/megatron/README.md:72-77]().
*   **Sparse KL Objective**: Uses a custom `_VocabParallelKLDivergence` function to compute losses efficiently across tensor-parallel ranks without materializing full vocab distributions [gkd/megatron/megatron_kl_loss.py:38-40]().

For a deep dive into the async pipeline and Megatron integration, see [GKD Megatron Async Distillation](#7.6.1).

**Sources:** [gkd/megatron/README.md:1-78](), [gkd/megatron/megatron_kl_loss.py:38-161]()

---

## DeepSeek R1 Reproduction and Open Math Reasoning

This recipe provides the infrastructure to replicate the distillation performance of models like DeepSeek R1. It focuses on supervised and reinforcement-learning-based distillation for math reasoning tasks using datasets like GSM8K [gkd/megatron/run_moonlight_dsv3_training.sh:23-24]().

### Configuration and Execution
The training is managed via Hydra configurations and shell scripts that define the teacher-student relationship and hardware sharding.

| Component | Entity / Configuration |
| :--- | :--- |
| **Trainer Class** | `OnPolicyDistillTrainer` [gkd/megatron/ray_trainer.py:110]() |
| **Loss Function** | `kl`, `rkl`, `jsd` [gkd/megatron/megatron_distill_losses.py:2-6]() |
| **Config File** | `on_policy_distill_trainer.yaml` [gkd/megatron/config/on_policy_distill_trainer.yaml:1]() |
| **Execution Script** | `run_moonlight_dsv3_training.sh` [gkd/megatron/run_moonlight_dsv3_training.sh:1]() |

For details on dataset preprocessing and reproduction steps, see [DeepSeek R1 Reproduction and Open Math Reasoning](#7.6.2).

**Sources:** [gkd/megatron/ray_trainer.py:110-120](), [gkd/megatron/megatron_distill_losses.py:1-11](), [gkd/megatron/run_moonlight_dsv3_training.sh:71-123]()

---

## Data and Control Flow

The distillation process follows a structured loop managed by the `TaskRunner` and `OnPolicyDistillTrainer`.

**Distillation Control Flow**
```mermaid
sequenceDiagram
    participant D as Driver (TaskRunner)
    participant S as Schedulers (One/Two-Step)
    participant R as Rollout Workers (vLLM)
    participant T as Teacher Service (ZMQ)
    participant A as Actor Workers (Megatron)

    D->>S: fit()
    S->>R: async_generate_sequences
    R-->>S: gen_output
    S->>T: get_teacher_knowledge (top-k logps)
    T-->>S: teacher_output
    S->>A: update_policy (DataProto)
    Note over A: vocab_parallel_kl_divergence
    A->>A: optimizer_step
    S->>R: sync_rollout_weights (Bulk Broadcast)
```
Sources: [gkd/megatron/README.md:80-97](), [gkd/megatron/ray_trainer.py:54-108](), [gkd/megatron/megatron_workers.py:105-118]()

---

# Page: GKD Megatron Async Distillation

# GKD Megatron Async Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gkd/megatron/README.md](gkd/megatron/README.md)
- [gkd/megatron/config/on_policy_distill_trainer.yaml](gkd/megatron/config/on_policy_distill_trainer.yaml)
- [gkd/megatron/config/runtime_env.yaml](gkd/megatron/config/runtime_env.yaml)
- [gkd/megatron/main_gkd.py](gkd/megatron/main_gkd.py)
- [gkd/megatron/megatron_distill_losses.py](gkd/megatron/megatron_distill_losses.py)
- [gkd/megatron/megatron_kl_loss.py](gkd/megatron/megatron_kl_loss.py)
- [gkd/megatron/megatron_utils.py](gkd/megatron/megatron_utils.py)
- [gkd/megatron/megatron_workers.py](gkd/megatron/megatron_workers.py)
- [gkd/megatron/ray_trainer.py](gkd/megatron/ray_trainer.py)
- [gkd/megatron/run_moonlight_dsv3_training.sh](gkd/megatron/run_moonlight_dsv3_training.sh)
- [gkd/megatron/teacher/__init__.py](gkd/megatron/teacher/__init__.py)

</details>



This recipe implements an **Async On-Policy Knowledge Distillation (GKD)** pipeline using the Megatron-LM backend. It trains a student policy to imitate a stronger teacher model by generating on-policy rollouts and optimizing against the teacher's soft token distributions using a sparse KL objective [gkd/megatron/README.md:1-15]().

## Overview and Objective

The core objective is to encourage the student probability distribution $Q$ to match the teacher's modes $P$ using a token-wise KL divergence $\mathrm{KL}(P \| Q)$ computed over the teacher's top-k support [gkd/megatron/README.md:17-27]().

Key components include:
*   **Teacher Signal**: Top-k log-probabilities and token indices provided for every valid token position [gkd/megatron/README.md:23-23]().
*   **Student Objective**: Sparse KL divergence loss implemented to handle vocab-parallel logits in Megatron [gkd/megatron/megatron_distill_losses.py:47-133]().
*   **Async Scheduling**: Overlapping of rollout generation, teacher querying, and model updates to eliminate GPU bubbles [gkd/megatron/README.md:30-55]().

Sources: [gkd/megatron/README.md:1-27](), [gkd/megatron/megatron_distill_losses.py:47-133]()

## System Architecture

The pipeline is orchestrated by the `OnPolicyDistillTrainer`, which manages Ray worker groups for the Actor (Megatron training) and Rollout (vLLM inference) [gkd/megatron/ray_trainer.py:110-151]().

### Data and Control Flow

The `TaskRunner` driver initializes the Ray cluster and starts the training loop [gkd/megatron/main_gkd.py:97-113]().

**Control Flow Diagram**
```mermaid
graph TD
    subgraph Driver ["TaskRunner (Ray Actor)"]
        A["Trainer.fit()"] --> B["init_workers()"]
        B --> C["continuous_iterator()"]
        C --> D["Scheduler Loop"]
    end

    subgraph Workers ["Worker Groups"]
        D --> E["Actor Workers (Megatron)"]
        D --> F["Rollout Workers (vLLM)"]
    end

    subgraph Teacher ["Teacher Service"]
        G["Teacher Server (ZMQ)"]
    end

    F -- "Generate Sequences" --> D
    D -- "Query Top-K" --> G
    G -- "Return Soft Targets" --> D
    D -- "Train (Forward/Backward)" --> E
```
Sources: [gkd/megatron/README.md:78-97](), [gkd/megatron/ray_trainer.py:110-151]()

### Code Entity Mapping
This diagram maps the conceptual distillation steps to the specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph Logic ["Distillation Logic"]
        Gen["Rollout Generation"]
        Teach["Teacher Knowledge"]
        Loss["KL Optimization"]
    end

    subgraph Code ["Code Entities"]
        Gen --> RolloutWorker["MegatronOnPolicyDistillRolloutWorker"]
        Teach --> TClient["TeacherClient"]
        Loss --> LossFn["build_vocab_parallel_distill_loss"]
    end

    subgraph Files ["Source Files"]
        RolloutWorker --- F1["megatron_workers.py"]
        TClient --- F2["teacher/client.py"]
        LossFn --- F3["megatron_distill_losses.py"]
    end
```
Sources: [gkd/megatron/megatron_workers.py:105-108](), [gkd/megatron/teacher/__init__.py:15-17](), [gkd/megatron/megatron_distill_losses.py:2-10]()

## Async Schedulers

To maximize throughput, the trainer supports different scheduling modes to overlap computation and communication [gkd/megatron/README.md:30-55]().

| Scheduler | Description | Overlap Pattern |
| :--- | :--- | :--- |
| **Zero-Step (Sync)** | Serial execution. | Generation → Teacher Query → Actor Update. |
| **One-Step-Off** | Overlaps rollout with actor update. | `sync_rollout_weights` while `wait_prev_teacher`. |
| **Two-Step-Off** | Maximum overlap. | Rollout and Actor update occur while Teacher retrieves. |

The `Two-Step-Off` scheduler is recommended when teacher inference time is significantly higher than weight synchronization time [gkd/megatron/README.md:53-54]().

Sources: [gkd/megatron/README.md:30-55](), [gkd/megatron/run_moonlight_dsv3_training.sh:119-119]()

## Megatron Integration and KL Loss

The distillation loss is computed in a vocab-parallel manner to support large-scale models across tensor-parallel (TP) ranks [gkd/megatron/megatron_distill_losses.py:47-50]().

### KL Loss Implementation
The `_VocabParallelKLDivergence` class (a `torch.autograd.Function`) implements the sparse KL divergence [gkd/megatron/megatron_distill_losses.py:47-130]():
1.  **Forward**:
    *   Computes `calculate_logits_max` and performs `all_reduce` to get global max [gkd/megatron/megatron_distill_losses.py:53-58]().
    *   Calculates local student probabilities `Q_full` [gkd/megatron/megatron_distill_losses.py:69-70]().
    *   Maps global teacher top-k indices to local partition indices using `VocabUtility` [gkd/megatron/megatron_distill_losses.py:72-81]().
    *   Computes $\sum P_k (\log P_k - \log Q_k)$ locally and `all_reduce` the result [gkd/megatron/megatron_distill_losses.py:105-110]().
2.  **Backward**:
    *   The gradient with respect to student logits $z$ is simplified to $\frac{\partial KL}{\partial z} = Q - P_{sparse}$ [gkd/megatron/megatron_distill_losses.py:120-126]().

Sources: [gkd/megatron/megatron_distill_losses.py:47-130](), [gkd/megatron/megatron_kl_loss.py:38-145]()

### Weight Synchronization
The recipe optimizes weight sync between the Actor (training) and Rollout (inference) workers [gkd/megatron/README.md:70-77]():
*   **Batch-and-Bulk**: Parameter tensors are bundled and issued in a single batched load to the rollout engine, providing a ~3x speedup [gkd/megatron/README.md:73-74]().
*   **Gather-to-Root**: Instead of an all-gather, parameter shards are gathered to actor rank 0, which then broadcasts to rollout ranks, yielding an additional ~4x speedup [gkd/megatron/README.md:75-76]().

Sources: [gkd/megatron/README.md:70-77](), [gkd/megatron/megatron_utils.py:119-128]()

## Configuration and Usage

Training is configured via Hydra YAML files. Key parameters include the distillation loss type and the scheduler mode [gkd/megatron/config/on_policy_distill_trainer.yaml:98-119]().

### Example Execution
The following shell command demonstrates running the recipe for DeepSeek-V3 distillation using the `two_step_off` scheduler [gkd/megatron/run_moonlight_dsv3_training.sh:71-123]():

```bash
python3 -m main_gkd --config-name on_policy_distill_trainer \
    actor_rollout_ref.model.path=$HF_MODEL_PATH \
    +actor_rollout_ref.actor.distill_loss.name=kl \
    actor_rollout_ref.teacher.server_ip=$TEACHER_SERVER_HOST \
    actor_rollout_ref.teacher.server_port=$TEACHER_SERVER_PORT \
    trainer.scheduler="two_step_off" \
    trainer.total_epochs=10
```

Sources: [gkd/megatron/run_moonlight_dsv3_training.sh:71-123](), [gkd/megatron/config/on_policy_distill_trainer.yaml:1-123]()

---

# Page: DeepSeek R1 Reproduction and Open Math Reasoning

# DeepSeek R1 Reproduction and Open Math Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [char_count/REQUIRED_VERL.txt](char_count/REQUIRED_VERL.txt)
- [collabllm/README.md](collabllm/README.md)
- [collabllm/REQUIRED_VERL.txt](collabllm/REQUIRED_VERL.txt)
- [dapo/README.md](dapo/README.md)
- [dapo/REQUIRED_VERL.txt](dapo/REQUIRED_VERL.txt)
- [deepeyes/README.md](deepeyes/README.md)
- [deepeyes/REQUIRED_VERL.txt](deepeyes/REQUIRED_VERL.txt)
- [entropy/README.md](entropy/README.md)
- [entropy/REQUIRED_VERL.txt](entropy/REQUIRED_VERL.txt)

</details>



This page details the implementation and workflows for reproducing the DeepSeek R1 distillation process and the Open Math Reasoning (OMR) supervised fine-tuning (SFT) recipe. These recipes leverage the `verl` framework's distributed training capabilities to scale mathematical reasoning capabilities in large language models.

## DeepSeek R1 Distillation and Evaluation

The DeepSeek R1 reproduction recipe focuses on distilling reasoning capabilities from high-quality reasoning trajectories (Chain-of-Thought) into student models. The workflow encompasses data preparation, reinforcement learning (RL) training using GRPO, and a robust evaluation pipeline.

### Task Configuration and Evaluation
The reproduction effort includes specific configurations for various mathematical and reasoning benchmarks. For instance, the recipe supports evaluation on AIME24, AIME25, AMC, and OMNI-MATH [entropy/README.md:77-88]().

The evaluation pipeline typically involves:
1.  **Response Generation**: Using the `vLLM` rollout system to generate long-form reasoning traces.
2.  **Answer Extraction**: Extracting the final answer, often enclosed in `\boxed{}` tags.
3.  **Reward Calculation**: Comparing the extracted answer against ground truth labels using task-specific reward functions.

### R1 Training Workflow
The R1 recipe utilizes the Group Relative Policy Optimization (GRPO) algorithm to optimize the model based on these reasoning rewards. The training process is designed to prevent "entropy collapse," a common issue where models become overconfident and stop exploring [entropy/README.md:61-62]().

#### Natural Language to Code Entity Mapping: R1 Reproduction
The following diagram illustrates how high-level R1 training concepts map to specific code entities within the recipe structure.

**DeepSeek R1 Training Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Reasoning Trajectory"
        "Entropy Control"
        "Math Evaluation"
    end

    subgraph "Code Entity Space"
        "run_grpo.sh"["run_grpo.sh"]
        "KL_Cov"["KL-Cov / Clip-Cov"]
        "RewardFunc"["reward_functions.py"]
        "DAPO_Config"["dapo/run_dapo_qwen2.5_32b.sh"]
    end

    "Reasoning Trajectory" --> "run_grpo.sh"
    "Entropy Control" --> "KL_Cov"
    "Math Evaluation" --> "RewardFunc"
    "DAPO_Config" -- "Reproduces R1-Zero Performance" --> "run_grpo.sh"
```
**Sources:** [entropy/README.md:39-53](), [dapo/README.md:18-20]()

## Open Math Reasoning (OMR) SFT Recipe

The Open Math Reasoning recipe provides a comprehensive pipeline for Supervised Fine-Tuning (SFT) on large-scale mathematical datasets. It supports both FSDP and Megatron backends for maximum hardware flexibility.

### Dataset Preprocessing
Before training, datasets must be preprocessed into a format compatible with `verl`. This typically involves:
*   **Format Conversion**: Converting raw Hugging Face datasets into `.parquet` or `.jsonl` formats.
*   **Role Mapping**: Ensuring conversation roles (e.g., `user`, `assistant`) are correctly mapped for SFT objectives.
*   **Tokenization**: Pre-calculating token lengths to optimize batching and prevent OOM errors during training.

For example, the `collabllm` variant of this reasoning recipe uses a dedicated `process_dataset.py` script to handle multi-turn math data [collabllm/README.md:19-23]().

### Distributed Backends
The OMR recipe is designed to run across diverse hardware setups:
*   **FSDP (Fully Sharded Data Parallel)**: Ideal for single-node or smaller multi-node setups where simplicity is preferred.
*   **Megatron-LM**: Used for large-scale multi-node training (e.g., 32B+ models) requiring Tensor Parallelism (TP) and Pipeline Parallelism (PP) [entropy/README.md:47-53]().

### Training Execution
The recipe provides standardized shell scripts for launching SFT. These scripts handle the environment setup and Hydra configuration overrides.

| Feature | FSDP Backend | Megatron Backend |
| :--- | :--- | :--- |
| **Scaling** | Good for < 7B models | Excellent for 32B - 671B |
| **Memory** | Shards parameters/gradients | TP/PP/Optimizer Sharding |
| **Config** | `fsdp_sft.yaml` | `megatron_sft.yaml` |

#### Data Flow: OMR SFT Pipeline
The diagram below traces the data flow from raw mathematical datasets through the distributed training backend.

**OMR SFT Data Flow**
```mermaid
graph LR
    subgraph "Data Preparation"
        "Raw_HF_Data"["HuggingFace Dataset"]
        "Process_Script"["process_dataset.py"]
        "Parquet_File"["train.parquet"]
    end

    subgraph "Distributed Training"
        "FSDP_Actor"["FSDP Strategy"]
        "Megatron_Actor"["Megatron Strategy"]
        "SFT_Trainer"["verl.trainer.sft.trainer"]
    end

    "Raw_HF_Data" --> "Process_Script"
    "Process_Script" --> "Parquet_File"
    "Parquet_File" --> "SFT_Trainer"
    "SFT_Trainer" --> "FSDP_Actor"
    "SFT_Trainer" --> "Megatron_Actor"
```
**Sources:** [collabllm/README.md:19-38](), [entropy/README.md:39-53]()

## Key Implementation Details

### Entropy Mechanism for Reasoning
A critical component of the R1 reproduction is the implementation of strategies to alleviate entropy collapse. The recipe implements two primary methods:
*   **Clip-Cov**: Restricts updates for high-covariance tokens to maintain exploration [entropy/README.md:67-68]().
*   **KL-Cov**: A KL-divergence based constraint that effectively prevents the policy from becoming too narrow during RL [entropy/README.md:83-88]().

### Configuration Parameters
Key configuration overrides for these recipes include:
*   `actor_rollout_ref.actor.clip_ratio_low`: Sets the lower bound for PPO/DAPO clipping [dapo/README.md:64-65]().
*   `actor_rollout_ref.actor.clip_ratio_high`: Sets the upper bound, crucial for the "Decoupled Clip" strategy [dapo/README.md:65-68]().
*   `algorithm.filter_groups.enable`: Enables dynamic sampling to filter out non-informative groups (e.g., groups where all samples are correct or all are wrong) [dapo/README.md:87-93]().

**Sources:**
*   [entropy/README.md:61-68]()
*   [dapo/README.md:55-76]()
*   [dapo/README.md:80-97]()
*   [collabllm/README.md:40-62]()

---

# Page: Diffusion Model Recipes (DanceGRPO)

# Diffusion Model Recipes (DanceGRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [change.md](change.md)
- [dance_grpo/dance_grpo_fsdp/README.md](dance_grpo/dance_grpo_fsdp/README.md)
- [dance_grpo/dance_grpo_fsdp/algorithms/__init__.py](dance_grpo/dance_grpo_fsdp/algorithms/__init__.py)
- [dance_grpo/dance_grpo_fsdp/algorithms/grpo_diffusion.py](dance_grpo/dance_grpo_fsdp/algorithms/grpo_diffusion.py)
- [dance_grpo/dance_grpo_fsdp/config/actor.py](dance_grpo/dance_grpo_fsdp/config/actor.py)
- [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_fsdp/config/optimizer.py](dance_grpo/dance_grpo_fsdp/config/optimizer.py)
- [dance_grpo/dance_grpo_fsdp/config/runtime_env.yaml](dance_grpo/dance_grpo_fsdp/config/runtime_env.yaml)
- [dance_grpo/dance_grpo_fsdp/data/pickapic_single.json](dance_grpo/dance_grpo_fsdp/data/pickapic_single.json)
- [dance_grpo/dance_grpo_fsdp/dataset/__init__.py](dance_grpo/dance_grpo_fsdp/dataset/__init__.py)
- [dance_grpo/dance_grpo_fsdp/dataset/pickapic_dataset.py](dance_grpo/dance_grpo_fsdp/dataset/pickapic_dataset.py)
- [dance_grpo/dance_grpo_mindspeed_mm/DESIGN_CN.md](dance_grpo/dance_grpo_mindspeed_mm/DESIGN_CN.md)
- [dance_grpo/dance_grpo_mindspeed_mm/README.md](dance_grpo/dance_grpo_mindspeed_mm/README.md)
- [dance_grpo/dance_grpo_mindspeed_mm/actor.py](dance_grpo/dance_grpo_mindspeed_mm/actor.py)
- [dance_grpo/dance_grpo_mindspeed_mm/config/actor.py](dance_grpo/dance_grpo_mindspeed_mm/config/actor.py)
- [dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml](dance_grpo/dance_grpo_mindspeed_mm/config/dance_ppo_trainer.yaml)
- [dance_grpo/dance_grpo_mindspeed_mm/config/optimizer.py](dance_grpo/dance_grpo_mindspeed_mm/config/optimizer.py)
- [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py](dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py)
- [dance_grpo/dance_grpo_mindspeed_mm/data/prompt.txt](dance_grpo/dance_grpo_mindspeed_mm/data/prompt.txt)
- [dance_grpo/dance_grpo_mindspeed_mm/dataset/data_process.py](dance_grpo/dance_grpo_mindspeed_mm/dataset/data_process.py)
- [dance_grpo/dance_grpo_mindspeed_mm/diffusion_workers.py](dance_grpo/dance_grpo_mindspeed_mm/diffusion_workers.py)
- [dance_grpo/dance_grpo_mindspeed_mm/examples/wan2.2/5B/fsdp2_config.yaml](dance_grpo/dance_grpo_mindspeed_mm/examples/wan2.2/5B/fsdp2_config.yaml)
- [dapo/dapo_transfer_queue/dapo_ray_trainer.py](dapo/dapo_transfer_queue/dapo_ray_trainer.py)
- [partial_rollout/ray_trainer.py](partial_rollout/ray_trainer.py)
- [specRL/histoSpec/ray_trainer.py](specRL/histoSpec/ray_trainer.py)

</details>



The `verl-recipe` repository provides specialized implementations for applying Reinforcement Learning (RL) to generative diffusion models. These recipes, collectively known as **DanceGRPO**, adapt the Group Relative Policy Optimization (GRPO) algorithm to the specific requirements of image and video generation, supporting distributed backends like FSDP and MindSpeed-MM on Ascend NPU hardware.

## Overview of DanceGRPO Recipes

DanceGRPO extends the base `verl` PPO/GRPO framework to handle the continuous and multi-step nature of diffusion sampling. Unlike standard LLM RL, which operates on discrete token sequences, DanceGRPO treats the diffusion denoising process as the policy action space.

| Recipe | Target Modality | Backend | Key Feature |
| :--- | :--- | :--- | :--- |
| **DanceGRPO-FSDP** | Image Generation | FSDP (Ascend NPU) | HPSv3 Human Preference Scoring integration. |
| **DanceGRPO-MindSpeed-MM** | Video Generation | MindSpeed-MM | Large-scale multi-modal video training. |

Sources: `dance_grpo/dance_grpo_fsdp/README.md:1-4`, `dance_grpo/dance_grpo_mindspeed_mm/README.md:1-5`

---

## DanceGRPO-FSDP: Image Generation RL

The DanceGRPO-FSDP recipe focuses on optimizing image diffusion models (e.g., MammothModa2) using human preference rewards. It utilizes Fully Sharded Data Parallel (FSDP) to manage model parameters across NPUs.

### Architecture and Data Flow

The training loop involves sampling multiple images per prompt to estimate the group relative advantage, a hallmark of the GRPO algorithm.

#### System-to-Code Mapping: Image RL Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt Input"]
        IMG["Generated Images (Group)"]
        REW["Preference Scores"]
        ADV["Relative Advantage"]
    end

    subgraph "Code Entity Space"
        DS["PickAPicDataset"]
        TRAIN["RayDANCETrainer"]
        GEN["generate_sequences"]
        RM["HPSv3 Reward Model"]
        ACT["DiffusionFSDPActorConfig"]
    end

    P --> DS
    DS --> TRAIN
    TRAIN --> GEN
    GEN --> IMG
    IMG --> RM
    RM --> REW
    REW --> ADV
    ADV --> ACT
```
Sources: `dance_grpo/dance_grpo_fsdp/dataset/pickapic_dataset.py:90-117`, `dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py:68-154`, `dance_grpo/dance_grpo_fsdp/config/actor.py:22-46`

### Key Implementation Details

1.  **Dataset Handling**: The `PickAPicDataset` class specifically loads the `prompt` field from JSON files, which is then used as the initial state for the diffusion rollout [dance_grpo/dance_grpo_fsdp/dataset/pickapic_dataset.py:90-129]().
2.  **Reward Integration**: Training uses the **HPSv3 (Human Preference Score v3)** model. The reward is calculated based on how well the generated image matches the prompt and human aesthetic preferences [dance_grpo/dance_grpo_fsdp/README.md:72-85]().
3.  **Configurable Diffusion Steps**: The `DiffusionFSDPActorConfig` allows control over the `sampling_steps` and `timestep_fraction` during the RL rollout, enabling trade-offs between generation quality and training speed [dance_grpo/dance_grpo_fsdp/config/actor.py:38-46]().

### Configuration Parameters (FSDP)
The `dance_ppo_trainer.yaml` for FSDP defines the specific PPO/GRPO hyperparameters for diffusion:
*   `rollout_n`: Number of images generated per prompt (default 8) to calculate GRPO advantage [dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml:124]().
*   `ppo_adv_clip_max`: Limits the influence of extreme advantage values (default 10.0) [dance_grpo/dance_grpo_fsdp/config/actor.py:38]().
*   `train_cfg_scale`: The Classifier-Free Guidance scale used during the training rollout [dance_grpo/dance_grpo_fsdp/config/actor.py:43]().

Sources: `dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml:48-76`, `dance_grpo/dance_grpo_fsdp/config/actor.py:38-46`

---

## DanceGRPO-MindSpeed-MM: Video Generation RL

For video generation, `verl-recipe` integrates with **MindSpeed-MM**, a high-performance multi-modal training framework optimized for Ascend NPUs.

### Video RL Training Components

The `RayDANCETrainer` coordinates the distributed workers, ensuring that the heavy compute requirements of video diffusion are met through hybrid engine support.

#### System-to-Code Mapping: Video RL Infrastructure
```mermaid
graph LR
    subgraph "MindSpeed-MM Backend"
        MS["MindSpeed-MM Engine"]
        NPU["Ascend NPU Cluster"]
    end

    subgraph "verl Orchestration"
        RT["RayDANCETrainer"]
        WG["RayWorkerGroup"]
        DP["DataProto"]
    end

    subgraph "Diffusion Components"
        DW["DiffusionWorkers"]
        VGEN["Video Rollout"]
    end

    RT --> WG
    WG --> MS
    MS --> NPU
    RT --> DW
    DW --> VGEN
    VGEN --> DP
```
Sources: `dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py:68-135`, `dance_grpo/dance_grpo_mindspeed_mm/diffusion_workers.py`

### Technical Features
*   **Hybrid Engine**: Only supports hybrid engine mode, where the actor and rollout share resources for maximum throughput [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py:121-127]().
*   **Stateful Dataloading**: Uses `StatefulDataLoader` to ensure training can be resumed accurately from checkpoints without data duplication [dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py:31-38]().
*   **Ascend Optimizations**: Leverages `PYTORCH_NPU_ALLOC_CONF="expandable_segments:True"` and specific HCCL port ranges for stable multi-node NPU communication [dance_grpo/dance_grpo_fsdp/config/runtime_env.yaml:3-11]().

Sources: `dance_grpo/dance_grpo_mindspeed_mm/dance_ray_trainer.py:121-154`, `dance_grpo/dance_grpo_fsdp/config/runtime_env.yaml:3-11`

---

## Execution and Setup

### NPU Environment Setup
The recipes require a specific stack for Ascend hardware, including CANN 8.5.0 and `torch_npu`.

```bash
# Environment variables for NPU stability
export PYTORCH_NPU_ALLOC_CONF=expandable_segments:True
export HCCL_HOST_SOCKET_PORT_RANGE=auto
```
Sources: `dance_grpo/dance_grpo_fsdp/README.md:8-12`, `dance_grpo/dance_grpo_fsdp/config/runtime_env.yaml:3-11`

### Training Script Example
Training is typically launched via a shell script that overrides Hydra configurations. Key parameters include `TRAIN_BATCH_SIZE`, `ROLLOUT_N` (samples per group), and the reward model path.

| Variable | Role |
| :--- | :--- |
| `ROLLOUT_N` | Number of samples per prompt for GRPO variance reduction. |
| `REWARD_MODEL_PATH` | Path to the safetensors file for HPSv3 or other judges. |
| `PPO_BATCH_SIZE` | Mini-batch size for the policy update. |

Sources: `dance_grpo/dance_grpo_fsdp/README.md:118-136`, `dance_grpo/dance_grpo_fsdp/config/dance_ppo_trainer.yaml:48-52`

---

# Page: Representation and Exploration Recipes

# Representation and Exploration Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rep_exp/README.md](rep_exp/README.md)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



This section covers research-oriented recipes focused on advanced exploration strategies and multi-agent collaboration. These recipes extend the base `verl` framework to support representation-based exploration (elliptical projections), entropy-driven reinforcement learning, and multi-turn collaborative training.

## 1. Representation-Based Exploration (`rep_exp`)

The `rep_exp` recipe implements representation-based exploration for Large Language Models (LLMs) based on the paper *"Representation-Based Exploration for Language Models: From Test-Time to Post-Training"*. It utilizes elliptical projections of hidden representations to drive exploration during the RL post-training phase.

### 1.1 Implementation Architecture
The core of this recipe is the `RayRepExpTrainer`, which inherits from `RayPPOTrainer` [rep_exp/rep_exp_trainer.py:55-59](). It specializes the training loop to track validation metrics such as `pass@k` and manage checkpoints based on these specific performance indicators [rep_exp/rep_exp_trainer.py:71-86]().

The implementation relies on `scikit-learn` for applying sparse projections to the model's representations [rep_exp/README.md:20-23]().

### 1.2 Data Flow and Validation
The validation logic in `RayRepExpTrainer` performs multi-sample generation (`n` samples per prompt) to calculate pass@k metrics.

**Validation Data Flow:**
1. **Batch Preparation:** Data is loaded and repeated `n` times to support `pass@k` calculation [rep_exp/rep_exp_trainer.py:100-111]().
2. **Sequence Generation:** The trainer uses either a synchronous worker group (`actor_rollout_wg`) or an `async_rollout_manager` depending on the configuration [rep_exp/rep_exp_trainer.py:141-153]().
3. **Reward Evaluation:** A custom `val_reward_fn` is invoked to score the generated responses [rep_exp/rep_exp_trainer.py:165-171]().
4. **Metric Aggregation:** Metrics are reduced across distributed workers and logged to track the best performing global steps [rep_exp/rep_exp_trainer.py:61-70]().

### 1.3 Configuration
The recipe uses a modular Hydra configuration. Key rollout parameters include:
* **Mode:** Defaults to `async` for high-throughput generation [rep_exp/config/rollout/rollout.yaml:8]().
* **Parallelism:** Supports Tensor Parallelism (`tensor_model_parallel_size`) and Data Parallelism for the rollout engine [rep_exp/config/rollout/rollout.yaml:50-53]().
* **Optimizations:** Enables `chunked_prefill` and `prefix_caching` by default to reduce KV cache overhead [rep_exp/config/rollout/rollout.yaml:71-74]().

**Entity Mapping: Exploration Logic to Code**

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Trainer Controller** | `RayRepExpTrainer` | [rep_exp/rep_exp_trainer.py:55]() |
| **Rollout Config** | `RolloutConfig` | [rep_exp/config/rollout/rollout.yaml:2]() |
| **Metric Processing** | `process_validation_metrics` | [rep_exp/metric_utils.py]() |
| **Checkpoint Logic** | `_update_best_pass_at` | [rep_exp/rep_exp_trainer.py:71]() |

**Sources:** [rep_exp/rep_exp_trainer.py:1-171](), [rep_exp/config/rollout/rollout.yaml:1-74](), [rep_exp/README.md:1-41]()

## 2. Training Infrastructure for Exploration

The exploration recipes leverage `verl`'s distributed actor-critic architecture. The configuration system allows for fine-grained control over FSDP (Fully Sharded Data Parallel) and Megatron-Core backends.

### 2.1 FSDP vs. Megatron-Core Strategies
The recipes provide reference configurations for both major distributed backends:
* **FSDP Backend:** Configured via `FSDPActorConfig` and `FSDPOptimizerConfig` [rep_exp/config/_generated_ppo_trainer.yaml:9,45](). It supports `ulysses_sequence_parallel_size` for long-context exploration [rep_exp/config/_generated_ppo_trainer.yaml:38]().
* **Megatron Backend:** Configured via `McoreActorConfig` and `McoreEngineConfig` [rep_exp/config/_generated_ppo_megatron_trainer.yaml:30,58](). It utilizes `tensor_model_parallel_size` and `pipeline_model_parallel_size` for large-scale model exploration [rep_exp/config/_generated_ppo_megatron_trainer.yaml:34-37]().

### 2.2 Rollout Engine Integration
The exploration recipes use an asynchronous rollout mechanism to decouple generation from model updates.

**Rollout to Training Synchronization:**
```mermaid
graph TD
    subgraph "Rollout Phase"
        A["Rollout Workers (vLLM/SGLang)"] -- "Generate Sequences" --> B["DataProto (Responses + LogProbs)"]
    end
    
    subgraph "Training Phase"
        B -- "Pad to DP Size" --> C["Actor WorkerGroup"]
        C -- "Compute Policy Loss" --> D["Optimizer Step"]
        D -- "Update Weights" --> E["Sync Weights to Rollout"]
    end
    
    E -.-> A
```
*Sources: [rep_exp/rep_exp_trainer.py:140-153](), [rep_exp/config/rollout/rollout.yaml:8-50]()*

## 3. Entropy and Multi-Turn Collaboration

While `rep_exp` focuses on representation space, other recipes in this category address action-space exploration and multi-agent interaction.

### 3.1 Entropy Mechanism
The trainer configurations include `entropy_coeff` to control the exploration-exploitation trade-off in the policy loss [rep_exp/config/_generated_ppo_trainer.yaml:67](). For memory efficiency during entropy calculation, the recipes support `entropy_from_logits_with_chunking` and `entropy_checkpointing` [rep_exp/config/_generated_ppo_trainer.yaml:110-111]().

### 3.2 CollabLLM Multi-Turn Training
The `multi_turn` configuration block enables complex agentic workflows, such as tool use and collaborative dialogue.
* **Turn Management:** Configurable `max_assistant_turns` and `max_user_turns` [rep_exp/config/rollout/rollout.yaml:154-160]().
* **Tool Interaction:** Support for `tool_config_path` and `max_parallel_calls` for agentic exploration [rep_exp/config/rollout/rollout.yaml:157-163]().
* **Consistency:** The `tokenization_sanity_check_mode` ensures that turn-by-turn tokenization matches the full conversation tokenization, preventing drift during long-context collaborative training [rep_exp/config/rollout/rollout.yaml:179-187]().

**Sources:** [rep_exp/config/_generated_ppo_trainer.yaml:60-111](), [rep_exp/config/rollout/rollout.yaml:144-190]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



## Purpose and Scope

This page documents the configuration system used throughout `verl-recipe`. The system is built on [Hydra](https://hydra.cc/), a framework for composing and overriding configurations from YAML files. This page covers configuration file structure, composition mechanisms, parameter definitions, and override patterns used to customize training runs.

For specific algorithm parameters and their effects on training behavior, see [Algorithm Parameters](#8.3). For training-specific parameters like epochs and batch sizes, see [Training Parameters](#8.2). For profiling tool configuration, see [Profiling and Monitoring](#8.4).

---

## Configuration Architecture

The `verl-recipe` configuration system uses Hydra's composition mechanism to build training configurations from modular components. Each component (actor, critic, reward model, rollout, algorithm, etc.) has its own configuration file that can be independently selected and overridden.

### Configuration Composition Flow

```mermaid
graph TB
    UserScript["User Shell Script<br/>(e.g., train_grpo.sh)"]
    HydraEntry["Hydra Entry Point<br/>main_dapo.py or main_ppo.py"]
    BaseConfig["Base Configuration<br/>dapo_trainer.yaml"]
    
    subgraph "Component Configs (defaults:)"
        ActorConfig["actor@actor_rollout_ref.actor:<br/>fsdp_actor.yaml"]
        RefConfig["ref@actor_rollout_ref.ref:<br/>fsdp_ref.yaml"]
        RolloutConfig["rollout@actor_rollout_ref.rollout:<br/>rollout.yaml"]
        DataConfig["data@data:<br/>rl_data.yaml"]
    end
    
    subgraph "Runtime Composition"
        MergedConfig["Merged Configuration<br/>OmegaConf DictConfig"]
        DataclassConfig["Dataclass Instances<br/>RolloutConfig, FSDPActorConfig, etc."]
    end
    
    subgraph "Training Components"
        Trainer["RayDAPOTrainer / RayPPOTrainer"]
        TaskRunner["DAPOTaskRunner / BaseTaskRunner"]
        ResourcePool["ResourcePoolManager"]
    end
    
    UserScript -->|"CLI overrides:<br/>+data.train_files=[...]<br/>trainer.total_epochs=5"| HydraEntry
    HydraEntry --> BaseConfig
    BaseConfig --> ActorConfig
    BaseConfig --> RefConfig
    BaseConfig --> RolloutConfig
    BaseConfig --> DataConfig
    
    ActorConfig --> MergedConfig
    RefConfig --> MergedConfig
    RolloutConfig --> MergedConfig
    DataConfig --> MergedConfig
    BaseConfig --> MergedConfig
    
    MergedConfig --> DataclassConfig
    DataclassConfig --> Trainer
    DataclassConfig --> TaskRunner
    DataclassConfig --> ResourcePool
```

**Diagram: Configuration Composition and Flow** - Shows how Hydra composes configurations from multiple YAML files. The `defaults:` section in the base configuration specifies which component configs to load, and CLI overrides modify parameters at runtime before they are passed to classes like `DAPOTaskRunner` [dapo/main_dapo.py:38-41]().

Sources: [dapo/config/dapo_trainer.yaml:1-7](), [dapo/main_dapo.py:41-50]()

---

## Hydra Configuration Structure

### Search Paths and Defaults Mechanism

The configuration system uses Hydra's search path feature to locate component configurations from the base `verl` framework. This allows recipes to inherit core logic while overriding specific behaviors.

```yaml
hydra:
  searchpath:
    - file://verl/trainer/config
```

The `defaults:` section specifies which component configurations to load and where to mount them. For example, the DAPO recipe inherits from the standard PPO trainer:

```yaml
defaults:
  - ppo_trainer
  - _self_
```

Sources: [dapo/config/dapo_trainer.yaml:1-7](), [dapo/config/dapo_megatron_trainer.yaml:1-7]()

### Configuration File Naming Convention

| Pattern | Description | Example |
|---------|-------------|---------|
| `<backend>_<component>.yaml` | Backend-specific component config | `megatron_actor.yaml`, `fsdp_actor.yaml` |
| `<recipe>_trainer.yaml` | Recipe-specific base configuration | `dapo_trainer.yaml` [dapo/config/dapo_trainer.yaml:1-31]() |
| `_generated_<algo>_trainer.yaml` | Flattened reference configuration | `_generated_ppo_trainer.yaml` [rep_exp/config/_generated_ppo_trainer.yaml:1-5]() |

---

## Configuration Section Hierarchy

### Top-Level Configuration Sections

```mermaid
graph TB
    Root["Configuration Root"]
    
    subgraph "Model Infrastructure"
        ActorRolloutRef["actor_rollout_ref:<br/>- actor (FSDPActorConfig)<br/>- rollout (RolloutConfig)<br/>- ref (FSDPActorConfig)<br/>- model"]
    end
    
    subgraph "Training Configuration"
        Trainer["trainer:<br/>- total_epochs<br/>- project_name<br/>- experiment_name<br/>- logger"]
        Algorithm["algorithm:<br/>- adv_estimator<br/>- kl_ctrl<br/>- filter_groups"]
        Data["data:<br/>- train_files<br/>- val_files<br/>- train_batch_size"]
        Reward["reward:<br/>- reward_manager<br/>- reward_kwargs"]
    end
    
    subgraph "Infrastructure Configuration"
        Profiler["global_profiler:<br/>- tool<br/>- steps<br/>- global_tool_config"]
    end
    
    Root --> ActorRolloutRef
    Root --> Trainer
    Root --> Algorithm
    Root --> Data
    Root --> Reward
    Root --> Profiler
```

**Diagram: Top-Level Configuration Hierarchy** - Shows the major configuration sections. For example, `actor_rollout_ref.rollout` maps to `verl.workers.config.RolloutConfig` [rep_exp/config/rollout/rollout.yaml:1-2]().

Sources: [rep_exp/config/_generated_ppo_trainer.yaml:6-200](), [dapo/config/dapo_trainer.yaml:9-31]()

---

## Training and Algorithm Parameters

For high-level overviews of these sections, please refer to the child pages:

*   **Training Parameters**: Covers epochs, batch sizes, and device settings. For details, see [Training Parameters](#8.2).
*   **Algorithm Parameters**: Covers advantage estimation (e.g., GAE, REMAX), KL control, and PPO clipping. For details, see [Algorithm Parameters](#8.3).

### Example: DAPO Specific Algorithm Config
Recipes often extend the base algorithm configuration with specific features like response filtering:
```yaml
algorithm:
  filter_groups:
    _target_: verl.trainer.config.FilterGroupsConfig
    enable: False
    metric: null # acc / score / seq_reward
```
Sources: [dapo/config/dapo_trainer.yaml:23-29]()

---

## Rollout Configuration

The `rollout` section (mounted under `actor_rollout_ref.rollout`) configures the generation engine, typically vLLM or SGLang.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `???` | Rollout engine (e.g., `vllm`, `hf`) [rep_exp/config/rollout/rollout.yaml:5]() |
| `temperature` | float | `1.0` | Sampling temperature [rep_exp/config/rollout/rollout.yaml:11]() |
| `n` | int | `1` | Number of responses per prompt (multi-sample for GRPO) [rep_exp/config/rollout/rollout.yaml:102]() |
| `gpu_memory_utilization`| float | `0.5` | KV cache memory fraction [rep_exp/config/rollout/rollout.yaml:32]() |
| `enforce_eager` | bool | `False` | Whether to disable CUDA graphs [rep_exp/config/rollout/rollout.yaml:38]() |

Sources: [rep_exp/config/rollout/rollout.yaml:1-111]()

---

## Profiling and Monitoring

The configuration system includes extensive support for performance profiling across distributed workers.

*   **Tools**: Supports `nsys` (Nsight Systems), `torch` profiler, and `torch_memory` [rep_exp/config/_generated_ppo_trainer.yaml:83-107]().
*   **Logging**: Configurable backends including `console` and `wandb` [dapo/dapo_ray_trainer.py:91-97]().

For details on configuring these tools, see [Profiling and Monitoring](#8.4).

---

## Configuration Override Patterns

### Command-Line Overrides
Hydra allows overriding any parameter at runtime via the CLI:
```bash
python3 dapo/main_dapo.py \
    trainer.total_epochs=5 \
    actor_rollout_ref.rollout.n=4 \
    data.train_batch_size=1024
```

### Variable Interpolation
The configuration uses OmegaConf interpolation to link related parameters:
```yaml
data:
  gen_batch_size: ${data.train_batch_size}
```
Sources: [dapo/config/dapo_trainer.yaml:9-10]()

---

## Configuration Validation

Before training starts, the system validates the composed configuration to ensure compatibility between selected components (e.g., ensuring a reference policy is present if the algorithm requires KL penalty).

*   **Validation Entry**: `verl.utils.config.validate_config` is called within the `TaskRunner` [dapo/main_dapo.py:57-61]().
*   **Device Auto-selection**: `verl.utils.device.auto_set_device` ensures the configuration aligns with available hardware [dapo/main_dapo.py:116]().

Sources: [dapo/main_dapo.py:57-116]()

---

# Page: Hydra Configuration Structure

# Hydra Configuration Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [rep_exp/config/_generated_ppo_megatron_trainer.yaml](rep_exp/config/_generated_ppo_megatron_trainer.yaml)
- [rep_exp/config/_generated_ppo_trainer.yaml](rep_exp/config/_generated_ppo_trainer.yaml)
- [rep_exp/config/actor/actor.yaml](rep_exp/config/actor/actor.yaml)
- [rep_exp/config/actor/dp_actor.yaml](rep_exp/config/actor/dp_actor.yaml)
- [rep_exp/config/actor/megatron_actor.yaml](rep_exp/config/actor/megatron_actor.yaml)
- [rep_exp/config/algorithm/rollout_correction.yaml](rep_exp/config/algorithm/rollout_correction.yaml)
- [rep_exp/config/critic/critic.yaml](rep_exp/config/critic/critic.yaml)
- [rep_exp/config/critic/dp_critic.yaml](rep_exp/config/critic/dp_critic.yaml)
- [rep_exp/config/critic/megatron_critic.yaml](rep_exp/config/critic/megatron_critic.yaml)
- [rep_exp/config/data/legacy_data.yaml](rep_exp/config/data/legacy_data.yaml)
- [rep_exp/config/rollout/rollout.yaml](rep_exp/config/rollout/rollout.yaml)
- [rep_exp/rep_exp_trainer.py](rep_exp/rep_exp_trainer.py)

</details>



**Purpose**: This page explains the Hydra configuration system used throughout verl-recipe. It covers the search path mechanism, defaults composition, config groups, and override syntax that enable modular, reusable configuration files.

**Scope**: This page focuses on the structural aspects of Hydra configuration—how files are discovered, composed, and overridden. For details on specific configuration parameters, see [Training Parameters](#8.2) and [Algorithm Parameters](#8.3). For how configuration files integrate into complete recipes, see [Recipe Anatomy](#2.3).

---

## Configuration System Overview

The verl-recipe repository uses **Hydra** for configuration management, enabling modular composition of training configurations. Each recipe defines a base configuration YAML file that specifies default component configs, which can be selectively overridden via command-line arguments or environment-specific config files.

The configuration system is organized around **config groups**—logical categories like `actor`, `critic`, `data`, `algorithm`—each containing multiple alternative implementations that can be swapped at runtime.

### Configuration File Hierarchy

```mermaid
graph TB
    subgraph "verl-recipe Repository"
        RecipeConfig["Recipe Config File<br/>(e.g., dapo_trainer.yaml)"]
        
        subgraph "Recipe-Specific Configs"
            DAPOConfigs["dapo/config/<br/>- dapo_trainer.yaml<br/>- dapo_megatron_trainer.yaml"]
            RepExpConfigs["rep_exp/config/<br/>- actor/dp_actor.yaml<br/>- critic/dp_critic.yaml<br/>- rollout/rollout.yaml"]
        end
    end
    
    subgraph "verl Framework (via searchpath)"
        VerlConfigs["verl/trainer/config/"]
        
        subgraph "Config Groups in verl"
            ActorConfigs["actor/<br/>- megatron_actor.yaml<br/>- fsdp_actor.yaml"]
            CriticConfigs["critic/<br/>- megatron_critic.yaml<br/>- fsdp_critic.yaml"]
            DataConfigs["data/<br/>- legacy_data.yaml"]
            PPOConfigs["ppo_trainer.yaml<br/>ppo_megatron_trainer.yaml"]
        end
    end
    
    RecipeConfig -->|"hydra.searchpath"| VerlConfigs
    RecipeConfig -->|"defaults: - ppo_trainer"| PPOConfigs
    RepExpConfigs -->|"defaults: - actor"| ActorConfigs
    
    DAPOConfigs -.example.-> RecipeConfig
    RepExpConfigs -.example.-> RecipeConfig
```

**Sources**: [dapo/config/dapo_trainer.yaml:1-7](), [rep_exp/config/actor/dp_actor.yaml:7-20]()

---

## Hydra Search Paths

The `hydra.searchpath` directive tells Hydra where to find config groups. This enables recipes to reference config files from the base verl framework without duplicating them.

### Search Path Configuration

```yaml
hydra:
  searchpath:
    - file://verl/trainer/config
```

**Key Points**:
- **file://** prefix indicates a file system path [dapo/config/dapo_trainer.yaml:3]().
- Paths are relative to the directory where the Hydra application is launched.
- Multiple search paths can be specified; Hydra searches them in order.
- Recipe-specific configs are automatically available in the current directory.

### Search Resolution Order

When Hydra looks for a config group named `ppo_trainer`, it searches:
1. Current recipe config directory (e.g., `dapo/config/`).
2. Paths in `hydra.searchpath` (e.g., `verl/trainer/config/`).
3. Hydra's built-in search paths.

This allows recipes to **extend** verl framework configs by placing a file with the same name in the recipe's config directory or by using the `defaults` mechanism to inherit from base configs.

**Sources**: [dapo/config/dapo_trainer.yaml:1-3](), [dapo/config/dapo_megatron_trainer.yaml:1-3]()

---

## Defaults Mechanism

The `defaults` list specifies which configs to compose into the final configuration. It uses a special syntax to map config groups to target paths in the configuration tree.

### Basic Defaults Syntax (DAPO Example)

```yaml
defaults:
  - ppo_trainer
  - _self_
```

In this case, `dapo_trainer.yaml` inherits all fields from the base `ppo_trainer.yaml` found in the search path [dapo/config/dapo_trainer.yaml:5-7]().

### Complex Composition (RepExp Example)

For more complex recipes like `rep_exp`, defaults are used to map specific files to nested paths:

```yaml
defaults:
  - ../optim@optim: fsdp
  - ../engine@fsdp_config: fsdp
  - actor
  - _self_
```

**Sources**: [rep_exp/config/actor/dp_actor.yaml:8-20](), [rep_exp/config/critic/dp_critic.yaml:8-20]()

### Syntax Breakdown

| Syntax Element | Meaning | Example |
|----------------|---------|---------|
| `<group>` | Config group name (directory) | `actor`, `critic`, `data` |
| `@<target_path>` | Where to place the config in the output | `@optim`, `@model.fsdp_config` |
| `: <config_name>` | Which config file to use | `: fsdp`, `: megatron` |
| `- _self_` | Include current file's config fields | Always at the end |

### The `_self_` Directive

The `- _self_` entry controls when the current file's config fields are applied. By placing it at the end, the recipe-specific YAML overrides the loaded base configs.

For example, `dapo_trainer.yaml` overrides the project name after loading `ppo_trainer`:
```yaml
trainer:
  project_name: verl-dapo
```

**Sources**: [dapo/config/dapo_trainer.yaml:30-31](), [rep_exp/config/actor/dp_actor.yaml:20]()

---

## Config Group Composition

Config groups enable modular, swappable components. Each group represents a logical unit that has multiple implementations (e.g., FSDP vs Megatron).

### Parallelism Strategy Swapping

Recipes often provide separate entry points for different backends by changing the defaults list.

**FSDP Variant**:
```yaml
defaults:
  - ppo_trainer
  - _self_
```
**Megatron Variant**:
```yaml
defaults:
  - ppo_megatron_trainer
  - _self_
```

**Sources**: [dapo/config/dapo_trainer.yaml:5-7](), [dapo/config/dapo_megatron_trainer.yaml:5-7]()

---

## Configuration Override Syntax

Hydra supports runtime overrides via command-line arguments. This allows adjusting configuration without editing YAML files.

### Common Override Patterns

| Override Type | Syntax | Example |
|---------------|--------|---------|
| **Simple field** | `key=value` | `trainer.total_epochs=50` |
| **Nested field** | `parent.child=value` | `algorithm.kl_ctrl.kl_coef=0.01` |
| **Interpolation** | `${path.to.val}` | `gen_batch_size: ${data.train_batch_size}` |
| **Optional Select** | `${oc.select:path,default}`| `prompt_length: ${oc.select:data.max_prompt_length,512}` |

### Variable Interpolation in Recipes

Recipes extensively use `oc.select` to provide sensible defaults that can be overridden by other parts of the config:

```yaml
# In rep_exp/config/rollout/rollout.yaml
prompt_length: ${oc.select:data.max_prompt_length,512}
log_prob_use_dynamic_bsz: ${oc.select:actor_rollout_ref.actor.use_dynamic_bsz,false}
```

**Sources**: [rep_exp/config/rollout/rollout.yaml:21](), [rep_exp/config/rollout/rollout.yaml:88](), [dapo/config/dapo_trainer.yaml:10]()

---

## Configuration to Code Integration

The configuration system integrates with code through the `@hydra.main` decorator and dataclass conversion.

### Code Integration Flow

```mermaid
graph LR
    subgraph "Configuration Entry"
        Main["main_dapo.py<br/>@hydra.main(config_path='config', ...)"]
        ConfigObj["OmegaConf DictConfig"]
    end
    
    subgraph "Validation & Processing"
        Validate["verl.utils.config.validate_config"]
        Migrate["migrate_legacy_reward_impl"]
    end
    
    subgraph "Execution"
        TaskRunner["DAPOTaskRunner.run(config)"]
        Dataclass["verl.utils.omega_conf_to_dataclass"]
        Trainer["RayDAPOTrainer(config=config, ...)"]
    end
    
    Main --> ConfigObj
    ConfigObj --> Migrate
    Migrate --> TaskRunner
    TaskRunner --> Validate
    TaskRunner --> Trainer
    Trainer --> Dataclass
```

### Key Code Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `@hydra.main` | [dapo/main_dapo.py:114]() | Entry point that loads and parses YAML configs. |
| `OmegaConf.resolve` | [dapo/main_dapo.py:50]() | Resolves all `${...}` interpolations in the config. |
| `omega_conf_to_dataclass` | [rep_exp/rep_exp_trainer.py:48]() | Converts raw dict-like configs into typed Python dataclasses. |
| `validate_config` | [dapo/main_dapo.py:57]() | Checks config consistency (e.g., if critic is needed). |

### Example: Dataclass Target Specification

Configs often include a `_target_` field to facilitate automatic instantiation of configuration classes:

```yaml
# In rep_exp/config/rollout/rollout.yaml
_target_: verl.workers.config.RolloutConfig
```

**Sources**: [rep_exp/config/rollout/rollout.yaml:2](), [rep_exp/config/actor/dp_actor.yaml:23](), [rep_exp/config/critic/dp_critic.yaml:23]()

---

## Configuration Flattening (Reference Configs)

For complex distributed setups, `verl-recipe` includes scripts to generate "flattened" reference configurations. These files (e.g., `_generated_ppo_trainer.yaml`) show the final resolved state of all nested defaults and interpolations.

These are generated via `scripts/generate_trainer_config.sh` and serve as a comprehensive reference for all available parameters across actor, critic, ref, and rollout components.

**Sources**: [rep_exp/config/_generated_ppo_trainer.yaml:1-6](), [rep_exp/config/_generated_ppo_megatron_trainer.yaml:1-6]()

---

## Summary

The Hydra configuration system in verl-recipe provides:

1.  **Modular composition** via the defaults mechanism, allowing recipes to inherit from base PPO configurations while overriding specific logic (e.g., DAPO's `filter_groups` [dapo/config/dapo_trainer.yaml:23-29]()).
2.  **Search path flexibility** to reference both recipe-specific and core framework configs without duplication.
3.  **Dynamic Interpolation** using `oc.select` to link related parameters across different components (e.g., linking rollout batch sizes to training batch sizes [dapo/config/dapo_trainer.yaml:10]()).
4.  **Type-safe integration** by mapping YAML structures to Python dataclasses using the `_target_` attribute.

For specific configuration parameters, see [Training Parameters](#8.2) for trainer settings and [Algorithm Parameters](#8.3) for RL algorithm configurations.

---

# Page: Training Parameters

# Training Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)

</details>



## Purpose and Scope

This page documents the configuration parameters under the `trainer` configuration group that control the core training loop behavior, checkpointing, validation, and resource allocation. These parameters are distinct from algorithm-specific settings (see [Algorithm Parameters](#8.3)) and profiling configuration (see [Profiling and Monitoring](#8.4)).

Training parameters control:
- Training duration (epochs vs. training steps)
- Batch size configuration across generation and training phases
- Checkpoint saving and resumption behavior
- Validation and testing frequency
- Hardware device selection (GPU/NPU)
- Logging backends and experiment tracking
- Ray cluster resource allocation

**Sources:** [dapo/config/dapo_trainer.yaml:30-31](), [dapo/dapo_ray_trainer.py:81-115]()

---

## Configuration Structure

The `trainer` configuration group is defined at the top level and typically inherits from base PPO configurations using Hydra's defaults mechanism.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Config["Configuration Root"]
        NL_Trainer["Training Orchestrator"]
        NL_Data["Data Handling"]
        NL_Resources["Hardware Resources"]
    end

    subgraph "Code Entity Space"
        CE_Config["dapo_trainer.yaml"]
        CE_Trainer["RayDAPOTrainer"]
        CE_Data["create_rl_dataset"]
        CE_Fit["RayDAPOTrainer.fit()"]
        CE_RP["ResourcePoolManager"]
    end

    NL_Config -.-> CE_Config
    NL_Trainer -.-> CE_Trainer
    NL_Data -.-> CE_Data
    NL_Trainer -.-> CE_Fit
    NL_Resources -.-> CE_RP
```

**Sources:** [dapo/config/dapo_trainer.yaml:1-7](), [dapo/main_dapo.py:96-112](), [dapo/dapo_ray_trainer.py:45-48]()

---

## Training Duration Parameters

Training duration is managed within the `fit` method of the trainer. It can be controlled by either the number of epochs or a specific number of training steps.

### Parameter Definitions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `trainer.total_epochs` | int | 30 | Total number of passes through the training dataset [dapo/dapo_ray_trainer.py:139](). |
| `trainer.total_training_steps` | int | 100 | Maximum number of training update steps. Often used for early stopping [dapo/dapo_ray_trainer.py:160](). |
| `trainer.balance_batch` | bool | True | Ensures equal computational load across workers. |

### Usage Patterns

In DAPO recipes, the loop iterates through epochs and checks against `total_training_steps` to terminate:

```python
for epoch in range(current_epoch, self.config.trainer.total_epochs):
    for batch_dict in self.train_dataloader:
        # ... training logic ...
        is_last_step = self.global_steps >= self.total_training_steps
```

**Sources:** [dapo/dapo_ray_trainer.py:139-160](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:150-151]()

---

## Batch Size Configuration

Batch sizes are split between the generation (rollout) phase and the optimization (training) phase.

```mermaid
graph LR
    subgraph "Rollout Phase"
        GEN["data.gen_batch_size"]
        RESP["actor_rollout_ref.rollout.n"]
    end

    subgraph "Optimization Phase"
        TRAIN["data.train_batch_size"]
        MINI["actor.ppo_mini_batch_size"]
        MICRO["actor.ppo_micro_batch_size_per_gpu"]
    end

    GEN -->|"Produces n responses"| RESP
    RESP -->|"Filtered into"| TRAIN
    TRAIN -->|"Split into"| MINI
    MINI -->|"Accumulated via"| MICRO
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data.gen_batch_size` | int | Number of prompts for generation. Often set to `${data.train_batch_size}` or a multiple [dapo/config/dapo_trainer.yaml:10](). |
| `data.train_batch_size` | int | Prompts used for training updates [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:79](). |
| `actor_rollout_ref.actor.ppo_mini_batch_size` | int | Size of mini-batches for gradient updates [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:104](). |
| `actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu` | int | Micro-batch size for gradient accumulation [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:96](). |

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:36-40, 78-82, 96-98, 104](), [dapo/config/dapo_trainer.yaml:9-10]()

---

## Checkpointing and Resumption

The `RayDAPOTrainer` handles checkpointing through the `_load_checkpoint` and `checkpoint_manager` calls.

| Parameter | Type | Description |
|-----------|------|-------------|
| `trainer.save_freq` | int | Frequency (in steps/epochs) to save model weights [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:147](). |
| `trainer.resume_mode` | str | Resumption strategy, typically "auto" to find the latest checkpoint [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:148](). |
| `trainer.default_local_dir` | str | Local path for storing checkpoints [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:152](). |

### Implementation Details
The trainer updates weights after loading via `self.checkpoint_manager.update_weights()` [dapo/dapo_ray_trainer.py:105]().

**Sources:** [dapo/dapo_ray_trainer.py:104-105](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:147-152]()

---

## Validation and Testing

Validation is performed using the `_validate()` method before training begins or at specific frequencies.

| Parameter | Type | Description |
|-----------|------|-------------|
| `trainer.val_before_train` | bool | If True, runs validation on the initial model [dapo/dapo_ray_trainer.py:109](). |
| `trainer.val_only` | bool | If True, terminates after the initial validation [dapo/dapo_ray_trainer.py:114](). |
| `trainer.test_freq` | int | Frequency of running test sets [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:146](). |

**Sources:** [dapo/dapo_ray_trainer.py:109-115](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:145-146]()

---

## Hardware and Resource Configuration

These parameters define the distributed environment, particularly for NPU (Ascend) backends.

### NPU/GPU Selection
The `trainer.device` parameter switches the backend. For Ascend NPUs, this is set to `'npu'` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149]().

### Resource Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `trainer.nnodes` | int | Total number of physical nodes [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:144](). |
| `trainer.n_gpus_per_node` | int | Accelerators per node [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:143](). |

### Communication Timeouts
For large models (e.g., Qwen2.5-32B), communication timeouts are often extended:
- `HCCL_CONNECT_TIMEOUT=5400` [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5]()
- `actor_rollout_ref.nccl_timeout=7200` [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160]()

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:5, 143-144, 149](), [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:160]()

---

## Logging and Tracking

Verl uses a `Tracking` utility to handle multiple logging backends.

| Parameter | Type | Description |
|-----------|------|-------------|
| `trainer.logger` | list/str | Logging backends (e.g., `['console', 'wandb']`) [dapo/run_dapo_qwen2.5_32b_npu.sh:130](). |
| `trainer.project_name` | str | W&B/Logging project name [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:141](). |
| `trainer.experiment_name` | str | Unique identifier for the run [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:142](). |

### Data Flow for Metrics
Metrics are aggregated via `agg_loss` and reduced across the cluster before being passed to the logger [dapo/dapo_ray_trainer.py:59-64, 92-97]().

**Sources:** [dapo/dapo_ray_trainer.py:92-97](), [dapo/run_dapo_qwen2.5_32b_npu.sh:130-132]()

---

# Page: Algorithm Parameters

# Algorithm Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)

</details>



This page documents the algorithm-level configuration parameters that control the behavior of reinforcement learning training algorithms in verl-recipe. These parameters define the mathematical and optimization properties of the RL algorithm itself, such as advantage estimation, KL divergence control, PPO clipping ratios, and entropy regularization.

**Scope:** This page covers parameters in the `algorithm` section of Hydra configs and algorithm-specific actor parameters (PPO clipping, entropy coefficients). For training infrastructure parameters (batch sizes, epochs, device settings), see [Training Parameters](#8.2). For overall Hydra configuration structure, see [Hydra Configuration Structure](#8.1). For algorithm comparisons and detailed explanations of PPO, PRIME, and DAPO, see [Training Algorithms](#5).

---

## Configuration Location in Hydra Structure

Algorithm parameters are organized into three primary locations in the configuration hierarchy: `algorithm`, `actor_rollout_ref.actor`, and `reward_model`.

```mermaid
graph TB
    Config["Hydra Configuration Root"]
    
    Algorithm["algorithm:<br/>AlgoConfig"]
    ActorRolloutRef["actor_rollout_ref"]
    Actor["actor:<br/>Actor-level algorithm params"]
    RewardModel["reward_model:<br/>PRIME/DAPO Specific"]
    
    AdvParams["Advantage Estimation<br/>- gamma<br/>- lam<br/>- adv_estimator<br/>- norm_adv_by_std_in_grpo"]
    KLParams["KL Divergence Control<br/>- use_kl_in_reward<br/>- kl_penalty<br/>- kl_ctrl"]
    PFParams["Policy Filtering<br/>- use_pf_ppo<br/>- pf_ppo"]
    FilterGroups["filter_groups<br/>DAPO-specific"]
    
    PPOParams["PPO Clipping<br/>- clip_ratio_low<br/>- clip_ratio_high<br/>- clip_ratio_c"]
    EntropyParams["Entropy Regularization<br/>- entropy_coeff"]
    KLLossParams["KL Loss<br/>- use_kl_loss<br/>- kl_loss_coef"]
    
    PRIMEParams["PRIME Params<br/>- beta_train<br/>- prime_granularity<br/>- prime_norm<br/>- reward_gt_coef"]
    
    Config --> Algorithm
    Config --> ActorRolloutRef
    Config --> RewardModel
    ActorRolloutRef --> Actor
    
    Algorithm --> AdvParams
    Algorithm --> KLParams
    Algorithm --> PFParams
    Algorithm --> FilterGroups
    
    Actor --> PPOParams
    Actor --> EntropyParams
    Actor --> KLLossParams
    
    RewardModel --> PRIMEParams
```

**Sources:** [dapo/config/dapo_trainer.yaml:23-29](), [prime/config/prime_trainer.yaml:64-71](), [prime/config/prime_trainer.yaml:30-62]()

---

## Core Algorithm Configuration

The `algorithm` section defines the fundamental algorithmic behavior. In `verl-recipe`, this configuration is often extended by specific algorithms like PRIME or DAPO.

### Algorithm Configuration Structure

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gamma` | float | `1.0` | Discount factor for future rewards |
| `lam` | float | `1.0` | Lambda parameter for GAE |
| `adv_estimator` | str | `gae` | Advantage estimator type: `gae`, `grpo`, `rloo`, or `remax` |
| `kl_ctrl.type` | str | `fixed` | KL control strategy: `fixed` or `adaptive` |
| `kl_ctrl.kl_coef` | float | `0.001` | KL penalty coefficient |
| `reward_gt_coef` | float | `5.0` | Coefficient for ground-truth rewards (PRIME) |
| `reward_dpo_coef` | float | `5.0` | Coefficient for DPO-based rewards (PRIME) |

**Sources:** [prime/config/prime_trainer.yaml:64-71](), [dapo/dapo_ray_trainer.py:169-170]()

---

## Advantage Estimation Parameters

Advantage estimation is central to policy gradient algorithms. The advantage function $A(s,a)$ estimates the relative quality of an action.

### Advantage Estimator Selection

The `adv_estimator` parameter selects the mathematical implementation:

| Estimator | Implementation | Description |
|-----------|----------------|-------------|
| `gae` | `verl.trainer.ppo.ray_trainer.compute_advantage` | Generalized Advantage Estimation using a critic. |
| `rloo` | `prime.prime_ray_trainer.compute_advantage` | Reinforce Leave-One-Out. Computes per-response baselines without a critic [prime/prime_ray_trainer.py:43-57](). |
| `remax` | `dapo.dapo_ray_trainer.RayDAPOTrainer.fit` | Uses a greedy baseline for variance reduction [dapo/dapo_ray_trainer.py:169-173](). |

### RLOO Advantage (PRIME)
In the PRIME recipe, RLOO is the default estimator. It treats different sources of reward separately and computes advantages by comparing a response's reward to the mean of other responses in the same group.

**Sources:** [prime/config/prime_trainer.yaml:64-66](), [prime/prime_ray_trainer.py:44-54]()

---

## KL Divergence Control

KL divergence prevents the policy from deviating too far from the reference policy.

### Fixed vs Adaptive KL
- **Fixed:** The `kl_coef` remains constant [prime/config/prime_trainer.yaml:67-69]().
- **Adaptive:** The coefficient adjusts to maintain a `target_kl`.

### KL Application
In `RayDAPOTrainer`, KL metrics are computed by comparing the current actor's log probs against a reference policy:
- `_compute_old_log_prob` [dapo/dapo_ray_trainer.py:55]()
- `_compute_ref_log_prob` [dapo/dapo_ray_trainer.py:76]()

---

## PPO Clipping and Entropy

These parameters control the stability and exploration of the actor.

### PPO Clipping
PPO uses clipping to limit the change in policy ratio. In `verl-recipe`, these are typically defined under `actor_rollout_ref.actor`.
- `clip_ratio`: Limits how much the new policy can deviate from the old one.

### Entropy Regularization
Entropy regularization encourages exploration by penalizing deterministic policies.
- `entropy_coeff`: Multiplier for the entropy loss term. In PRIME, this is typically set to a small value like `0.001` [prime/config/prime_trainer.yaml:28]().

**Sources:** [prime/config/prime_trainer.yaml:27-28](), [dapo/dapo_ray_trainer.py:56-62]()

---

## PRIME-Specific Parameters

PRIME introduces parameters for its trainable reward model and token-level scoring.

### Reward Model Optimization
PRIME trains a reward model alongside the policy. Key parameters include:
- `beta_train`: The KL coefficient used in the DPO-like reward loss [prime/config/prime_trainer.yaml:57]().
- `prime_granularity`: Set to `token` for token-level reward modeling [prime/config/prime_trainer.yaml:59]().
- `prime_norm`: Reward normalization method, typically `batch_norm` [prime/config/prime_trainer.yaml:60]().

### Reward Combination
PRIME combines ground-truth (GT) rewards with learned DPO rewards:
- `reward_gt_coef`: Weight for the binary/scalar GT reward [prime/config/prime_trainer.yaml:70]().
- `reward_dpo_coef`: Weight for the learned token-level reward [prime/config/prime_trainer.yaml:71]().

**Sources:** [prime/config/prime_trainer.yaml:57-60](), [prime/config/prime_trainer.yaml:70-71]()

---

## DAPO-Specific Parameters

DAPO (Discriminator-Augmented Policy Optimization) extends PPO with response filtering and length control.

### Response Filtering (Filter Groups)
DAPO can filter out low-quality responses before training updates.
- `filter_groups.enable`: Enables the filtering logic [dapo/config/dapo_trainer.yaml:26]().
- `filter_groups.metric`: The metric used for selection (e.g., `acc` for accuracy) [dapo/config/dapo_trainer.yaml:27]().
- `filter_groups.max_num_gen_batches`: Controls how many batches are used to build the selection pool [dapo/config/dapo_trainer.yaml:28]().

### Overlong Buffer Penalty
To prevent the model from generating excessively long sequences, DAPO applies a penalty:
- `overlong_buffer_cfg.len`: The threshold length [dapo/config/dapo_trainer.yaml:18]().
- `overlong_buffer_cfg.penalty_factor`: The magnitude of the penalty applied to overlong responses [dapo/config/dapo_trainer.yaml:19]().

**Sources:** [dapo/config/dapo_trainer.yaml:24-29](), [dapo/config/dapo_trainer.yaml:16-21]()

---

## Data Flow: From Parameters to Loss

The following diagram illustrates how algorithm parameters are consumed by the trainer classes to compute the final optimization objectives.

```mermaid
graph LR
    subgraph ConfigSpace ["Configuration Space"]
        AdvEst["algorithm.adv_estimator"]
        KL["algorithm.kl_ctrl.kl_coef"]
        PPOClip["actor.clip_ratio"]
        Beta["reward_model.beta_train"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Trainer["RayPPOTrainer / RayPRIMETrainer"]
        AdvFunc["compute_advantage()"]
        LossFunc["agg_loss()"]
        DPOFunc["compute_detach_dpo_loss_rm()"]
    end

    AdvEst --> AdvFunc
    KL --> AdvFunc
    PPOClip --> LossFunc
    Beta --> DPOFunc
    
    AdvFunc --> Trainer
    LossFunc --> Trainer
    DPOFunc --> Trainer
```

**Sources:** [prime/prime_ray_trainer.py:43-57](), [dapo/dapo_ray_trainer.py:59-64](), [prime/prime_dp_rm.py:33]()

---

# Page: Profiling and Monitoring

# Profiling and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [async_flow/utils/metrics_util.py](async_flow/utils/metrics_util.py)
- [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml](verl_tinker/configs/advance/actor_rollout_with_profiler.yaml)

</details>



This document describes the profiling and monitoring infrastructure available in verl-recipe for performance analysis and debugging. The system provides integrated support for multiple profiling tools including Nvidia Nsight Systems, PyTorch profilers, and Ray timeline visualization. These tools enable developers to analyze distributed training performance, memory usage, GPU utilization, and communication patterns.

For general configuration structure and parameter overrides, see [Hydra Configuration Structure](#8.1). For debugging techniques and troubleshooting, see [Debugging and Troubleshooting](#9.4).

## Overview

The profiling system in verl-recipe is designed around a centralized `ProfilerConfig` that integrates with the distributed training infrastructure. The configuration is embedded in trainer YAML files and supports selective profiling of specific training steps across Ray workers. Recent additions like `verl_tinker` extend this by allowing profiler configuration at the actor level, specifically for PPO actor-rollout colocated workloads [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-28]().

Sources: [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:172-234](), [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-28]()

## Configuration Architecture

```mermaid
graph TB
    TrainerConfig["Trainer YAML Config<br/>actor_rollout_with_profiler.yaml"]
    
    subgraph GlobalConfig ["Global Profiling"]
        GlobalProfiler["global_profiler<br/>ProfilerConfig"]
        GToolSelector["tool: 'torch' | 'nsys'"]
        GStepConfig["steps: [3]<br/>profile_continuous_steps: bool"]
        GSavePath["save_path: outputs/profile"]
    end
    
    subgraph ActorConfig ["Actor-Level Profiling"]
        ActorProfiler["actor_rollout_ref.actor.profiler"]
        ActorEnable["enable: true"]
        ActorRanks["all_ranks: true"]
        ActorTool["tool_config.torch.contents: [cuda, cpu]"]
    end
    
    TrainerConfig --> GlobalProfiler
    TrainerConfig --> ActorProfiler
    
    GlobalProfiler --> GToolSelector
    GlobalProfiler --> GStepConfig
    GlobalProfiler --> GSavePath
    
    ActorProfiler --> ActorEnable
    ActorProfiler --> ActorRanks
    ActorProfiler --> ActorTool
```

**Configuration Flow Diagram**: This diagram illustrates the dual-layer profiling configuration available in advanced recipes like `verl_tinker`. While `global_profiler` manages the overall training step triggers [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:46-51](), the `actor_rollout_ref` allows fine-grained control over specific Ray actors, such as enabling CPU/CUDA tracing for the actor's ranks [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-28]().

Sources: [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:23-28](), [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:46-51]()

## ProfilerConfig Structure

The `ProfilerConfig` dataclass defines the top-level profiling configuration with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `_target_` | str | `verl.utils.profiler.ProfilerConfig` | Dataclass instantiation target for Hydra |
| `tool` | str | `null` | Profiling tool: `"nsys"`, `"npu"`, `"torch"`, `"torch_memory"`, or `null` to disable |
| `steps` | list | `null` | List of training step indices to profile (e.g., `[0, 1, 5]`) |
| `profile_continuous_steps` | bool | `False` | Whether to profile steps continuously or individually |
| `save_path` | str | `"outputs/profile"` | Directory for profiling output files |
| `all_ranks` | bool | `true` | Whether to profile all distributed ranks [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:51-51]() |

Sources: [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:172-178](), [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:46-51]()

## Metrics and Monitoring

For asynchronous training flows, verl-recipe provides utility functions to aggregate and reduce performance metrics across distributed workers.

### Metric Aggregation
The `aggregate_metrics_before_reduce` function processes nested metric data from different ranks, grouping them by model version to ensure consistency during asynchronous updates [async_flow/utils/metrics_util.py:17-46]().

### Performance Throughput
The system calculates specific performance metrics to monitor the efficiency of the training pipeline:
- **E2E Throughput**: Total tokens divided by end-to-end time [async_flow/utils/metrics_util.py:60-62]().
- **Compute Throughput**: Total tokens divided by pure computation time [async_flow/utils/metrics_util.py:61-63]().

Sources: [async_flow/utils/metrics_util.py:17-46](), [async_flow/utils/metrics_util.py:49-64]()

## Nvidia Nsight Systems Profiling

Nsight Systems (`tool: "nsys"`) provides comprehensive GPU profiling with CUDA kernel traces, memory usage tracking, and communication profiling.

### Discrete vs Shared Database Mode
The `discrete` parameter controls how profiling data is organized:
- **`discrete: True`**: Each Ray task generates its own database file.
- **`discrete: False`**: All tasks within a training step share one database.

Sources: [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:181-183]()

## PyTorch Memory Profiling

PyTorch memory profiling (`tool: "torch_memory"`) enables detailed tracking of memory allocations, useful for debugging OOM errors.

```yaml
global_profiler:
  tool: torch_memory
  steps: [0, 1]
  global_tool_config:
    torch_memory:
      trace_alloc_max_entries: 100_000
      stack_depth: 32
      context: "all"
```

Sources: [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:223-234]()

## PyTorch Standard Profiler

The `tool: "torch"` option enables PyTorch's standard profiler. In the `verl_tinker` actor configuration, this can be configured to capture specific contents like `cuda` and `cpu` [verl_tinker/configs/advance/actor_rollout_with_profiler.yaml:27-28]().

```mermaid
graph LR
    subgraph MetricsUtil ["async_flow.utils.metrics_util"]
        AggFunc["aggregate_metrics_before_reduce"]
        RedFunc["reduce_timing_metrics"]
    end
    
    DataInput["Nested Data<br/>(from Workers)"]
    DataInput --> AggFunc
    AggFunc -->|"Group by Version"| RedFunc
    RedFunc -->|"Calculate"| TP["perf/throughtput"]
    RedFunc -->|"Calculate"| CTP["compute/throughtput"]
```

**Metrics Reduction Flow**: This diagram maps the natural language concept of "Throughput Monitoring" to the code entities in `async_flow/utils/metrics_util.py`. The `aggregate_metrics_before_reduce` function handles the raw data collection [async_flow/utils/metrics_util.py:17-46](), while `reduce_timing_metrics` computes the final throughput values [async_flow/utils/metrics_util.py:49-64]().

Sources: [async_flow/utils/metrics_util.py:17-64]()

## Ray Timeline Profiling

Ray timeline profiling provides a high-level view of distributed task execution. This is configured via `ray_kwargs`:

```yaml
ray_kwargs:
  timeline_json_file: "outputs/timeline.json"
```

Sources: [fault_recover/config/fault_recover_ppo_megatron_trainer.yaml:241-244]()

## Performance Monitoring Metrics

The following metrics are commonly monitored via the logging backends:

| Metric Name | Description | Source |
|-------------|-------------|--------|
| `perf/throughtput` | End-to-end tokens per second | [async_flow/utils/metrics_util.py:62]() |
| `compute/throughtput` | Computation-only tokens per second | [async_flow/utils/metrics_util.py:63]() |
| `total_num_tokens` | Aggregated token count across workers | [async_flow/utils/metrics_util.py:56]() |
| `e2e_max_{consumer}` | Maximum end-to-end time for a consumer | [async_flow/utils/metrics_util.py:52]() |

Sources: [async_flow/utils/metrics_util.py:49-64]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



This page covers advanced features for extending and customizing verl-recipe training pipelines. Topics include implementing custom reward functions, training vision-language models, configuring LoRA adapters, and debugging techniques.

For training infrastructure details, see [Training Infrastructure](#4). For specific algorithm implementations, see [Training Algorithms](#5).

---

## 9.1 Custom Reward Functions

Custom reward functions allow task-specific evaluation of model responses during RL training. The reward function interface is standardized across all training algorithms (PPO, PRIME, DAPO).

### 9.1.1 Reward Function Interface

The reward function must accept a `DataProto` batch and return token-level scores with optional metadata.

**Reward Function Signature**

```python
def compute_score(batch: DataProto) -> tuple[torch.Tensor, dict]:
    """
    Args:
        batch: DataProto containing:
            - batch['input_ids']: (batch_size, seq_len) full sequences
            - batch['responses']: (batch_size, response_len) generated tokens
            - batch['attention_mask']: (batch_size, seq_len) padding mask
            - non_tensor_batch['raw_prompt']: List of original prompt strings
            - non_tensor_batch['ground_truth']: Optional list of correct answers
    
    Returns:
        scores: (batch_size,) or (batch_size, response_len) token-level rewards
        info: Dict with metrics like {'accuracy': float, 'success_rate': float}
    """
    pass
```

### 9.1.2 Integration via GenRM and Remote APIs

In addition to local Python functions, verl-recipe supports remote Generative Reward Models (GenRM) via HTTP APIs. This is particularly useful for using larger models as judges or offloading reward computation to dedicated inference servers like vLLM or SGLang.

For details, see [Custom Reward Functions](#9.1).

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:114-115](), [verl_tinker/src/verl_tinker/backends/_loss.py:159-160]()

---

## 9.2 Multi-modal Training

verl-recipe supports training vision-language models (VLMs) with specialized LoRA configurations that allow selective freezing of vision and language components.

### 9.2.1 VLM Component Structure

VLMs consist of three main components:

```mermaid
graph TB
    subgraph "Vision Encoder"
        VISION_MODEL["Vision Model<br/>freeze_vision_model"]
        VISION_PROJ["Vision Projection<br/>freeze_vision_projection"]
    end
    
    subgraph "Language Decoder"
        LANGUAGE_MODEL["Language Model<br/>freeze_language_model"]
        LM_HEAD["LM Head<br/>Output projection"]
    end
    
    subgraph "Training Configuration"
        VLM_LORA["lora.type: vlm_lora"]
        FREEZE_CONFIG["Selective freezing flags"]
    end
    
    VISION_MODEL --> VISION_PROJ
    VISION_PROJ --> LANGUAGE_MODEL
    LANGUAGE_MODEL --> LM_HEAD
    
    VLM_LORA --> FREEZE_CONFIG
    FREEZE_CONFIG --> VISION_MODEL
    FREEZE_CONFIG --> VISION_PROJ
    FREEZE_CONFIG --> LANGUAGE_MODEL
```

For details, see [Multi-modal Training](#9.2).

---

## 9.3 LoRA Integration

Low-Rank Adaptation (LoRA) enables parameter-efficient fine-tuning by inserting trainable low-rank matrices into model layers. verl-recipe supports multiple LoRA variants, including `vlm_lora` for multi-modal tasks.

### 9.3.1 LoRA Type Comparison

```mermaid
graph TB
    subgraph "Standard LoRA"
        FUSED["lora (Fused QKV)<br/>Megatron-style"]
        FUSED_DESC["Single LoRA for fused linear_qkv<br/>Memory efficient"]
    end
    
    subgraph "Canonical LoRA"
        CANONICAL["canonical_lora<br/>Separate Q/K/V"]
        CANONICAL_DESC["Individual LoRA per Q, K, V<br/>More flexible"]
    end
    
    subgraph "VLM LoRA"
        VLM["vlm_lora<br/>Vision-Language Models"]
        VLM_DESC["Selective component freezing<br/>Vision + Language"]
    end
    
    subgraph "DoRA"
        DORA["dora<br/>Weight Decomposition"]
        DORA_DESC["LoRA + magnitude vector<br/>Better convergence"]
    end
    
    FUSED --> FUSED_DESC
    CANONICAL --> CANONICAL_DESC
    VLM --> VLM_DESC
    DORA --> DORA_DESC
```

### 9.3.2 FSDP LoRA Weight Synchronization

When using FSDP1 with LoRA, verl-recipe provides specialized handling to synchronize LoRA weights between the actor and the rollout replicas. The `prepare_actor_for_weight_sync` method in `TinkerServerActorRolloutRefWorker` ensures that training-only memory is released before waking rollout weights.

For details, see [LoRA Integration](#9.3).

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:70-82](), [verl_tinker/tests/test_colocated_backend.py:102-130]()

---

## 9.4 Debugging and Troubleshooting

Training distributed RL models involves complex interactions between Ray actors, vLLM engines, and FSDP/Megatron backends. verl-recipe provides several tools for diagnostics.

### 9.4.1 Tinker Server Diagnostics

The `TinkerServer` tracks the status of all asynchronous requests and provides health endpoints.

| Endpoint | Purpose |
|----------|---------|
| `/healthz` | Returns current `ServerStatus` (INITIALIZING, INITIALIZED, ERROR, SHUTDOWN_COMPLETE) |
| `/api/v1/get_info` | Returns model names, supported features, and server version |
| `/api/v1/list_sessions` | Lists active training sessions |

### 9.4.2 Concurrency Control

The `FifoReadWriteGate` manages concurrent operations to prevent race conditions on GPU resources. It allows multiple `SAMPLE` operations to run concurrently but treats `EXCLUSIVE` operations (like `forward_backward` or `optim_step`) as barriers.

```mermaid
graph LR
    subgraph "FifoReadWriteGate Logic"
        OP_QUEUE["Request Queue<br/>(FIFO)"]
        SAMPLE_CONC["SAMPLE prefix<br/>(Concurrent)"]
        BARRIER["EXCLUSIVE Op<br/>(Barrier)"]
    end

    OP_QUEUE --> SAMPLE_CONC
    SAMPLE_CONC --> BARRIER
    BARRIER --> OP_QUEUE
```

For details, see [Debugging and Troubleshooting](#9.4).

**Sources:** [verl_tinker/src/verl_tinker/tinker_router.py:88-105](), [verl_tinker/src/verl_tinker/tinker_router.py:107-164](), [verl_tinker/tests/test_tinker_router.py:92-121]()

---

## 9.5 Representation and Exploration Recipes

Research-oriented recipes like `rep_exp` explore advanced RL techniques such as representation-based exploration with elliptical projections. These recipes often modify the advantage estimation or reward normalization logic to encourage the model to visit novel states in the action space.

For details, see [Training Algorithms](#5).

**Sources:** [verl_tinker/src/verl_tinker/backends/_loss.py:100-142]()

---

# Page: Custom Reward Functions

# Custom Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



## Purpose and Scope

This document explains how to implement and integrate custom reward functions for reinforcement learning training in `verl-recipe`. Custom reward functions enable task-specific reward computation based on generated responses and ground truth data. This is essential for training on verifiable tasks where rewards can be computed deterministically (e.g., math problems, code generation, question answering) or for integrating external tool-use feedback.

For information about trainable reward models (as used in PRIME), see [PRIME Training](#5.2). For general advantage estimation methods, see [PPO Training](#5.1).

---

## Reward Function Interface

### Function Signature

Custom reward functions must follow a standardized interface that the trainer expects:

```python
def custom_reward_function(data_source: str, 
                           solution_str: str, 
                           ground_truth: Any,
                           extra_info: dict = None,
                           **kwargs) -> float | dict
```

**Parameters:**
- `data_source`: String identifier for the data source/task type (e.g., "char_count", "math", "aime_2025").
- `solution_str`: The generated response text from the model.
- `ground_truth`: The expected correct answer, extracted from the dataset's `reward_model` field.
- `extra_info`: Optional dictionary containing additional metadata from the dataset (e.g., turn count, tool outputs).
- `**kwargs`: Additional arguments passed by the reward manager.

**Return Value:**
- A float representing the reward (typically 0.0 for incorrect, 1.0 for correct).
- Alternatively, a dictionary containing a `"score"` key and other metadata (e.g., `{"score": 1.0, "pred": "42"}`).

**Sources:** [retool/retool.py:83-96](), [retool/retool_dataset_utils.py:18-31]()

### Data Flow in Training Pipeline

```mermaid
graph TB
    Dataset["Dataset<br/>(Parquet/JSONL)"]
    DataProto["DataProto Batch<br/>batch + meta_info"]
    Rollout["Rollout Worker<br/>(vLLM/SGLang)"]
    RewardMgr["DAPO Reward Manager<br/>(RayDAPOTrainer)"]
    RewardFn["Custom Reward Function<br/>compute_score()"]
    AdvEst["Advantage Estimation<br/>compute_advantage()"]
    
    Dataset -->|"Load prompts,<br/>ground_truth,<br/>extra_info"| DataProto
    DataProto -->|"Prompts"| Rollout
    Rollout -->|"Generated responses"| RewardMgr
    DataProto -->|"Ground truth,<br/>extra_info"| RewardMgr
    RewardMgr -->|"Calls"| RewardFn
    RewardFn -->|"Reward scores<br/>(float or dict)"| RewardMgr
    RewardMgr -->|"Aggregated rewards"| AdvEst
    
    subgraph "Verification Logic (e.g. retool.py)"
        RewardFn
        Extract["math_dapo.compute_score<br/>(Boxed answer extraction)"]
        ToolReward["Tool Call Bonus<br/>(extra_info['num_turns'])"]
        
        RewardFn --> Extract
        Extract --> ToolReward
        ToolReward --> RewardFn
    end
```

**Sources:** [dapo/dapo_ray_trainer.py:164-180](), [retool/retool.py:83-96](), [retool/run_qwen2-32b_ppo.sh:73-76]()

---

## Implementation Guide

### Basic Structure

A custom reward function typically follows this structure:

1. **Parse the generated response** to extract the solution (often using `\boxed{}` patterns).
2. **Compare with ground truth** using task-specific logic (e.g., math equivalence).
3. **Apply additional heuristics** (e.g., rewarding tool usage or penalizing length).
4. **Return a score** (commonly binary: 0 or 1, or shaped for specific behaviors).

### Example: ReTool Reward Function

The ReTool example demonstrates how to combine accuracy with behavioral rewards (encouraging tool calls):

```python
from verl.utils.reward_score import math_dapo

def compute_score(data_source, solution_str, ground_truth, extra_info, **kwargs):
    # Step 1 & 2: Use math utility to verify boxed answer against ground truth
    result = math_dapo.compute_score(solution_str, ground_truth, strict_box_verify=True)

    # Step 3: Behavioral Shaping
    # Encourage model to call tools if it hasn't found the right answer yet
    num_turns = extra_info["num_turns"]
    if result["score"] < 0:
        # Provide a small bonus based on number of interaction turns
        tool_call_reward = (num_turns - 2) / 2 * 0.1
        result["score"] = min(-0.6, result["score"] + tool_call_reward)

    if result["pred"] is None:
        result["pred"] = ""

    return result
```

**Key Implementation Patterns:**

| Pattern | Purpose | Example |
|---------|---------|---------|
| **Strict Box Verification** | Ensure answers are in standard LaTeX format | `strict_box_verify=True` |
| **Turn-based Rewards** | Incentivize multi-turn reasoning/tool use | `(num_turns - 2) / 2 * 0.1` |
| **Metadata Return** | Pass prediction strings back to logger | `result["pred"] = ""` |
| **Task Routing** | Use `data_source` to handle different datasets | `if data_source == "aime_2025": ...` |

**Sources:** [retool/retool.py:83-96](), [retool/retool_dataset_utils.py:18-31]()

---

## Configuration and Usage

### Dataset Structure

Custom reward functions expect datasets where the `reward_model` dictionary contains `ground_truth`:

```python
# From retool_dataset_utils.py
data = {
    "data_source": "aime_2024",
    "prompt": [{"role": "user", "content": problem + answer_format}],
    "ability": "MATH",
    "reward_model": {"ground_truth": str(answer)},
    "agent_name": "tool_agent",
}
```

**Sources:** [retool/retool_dataset_utils.py:18-31]()

### Training Configuration

Specify custom reward functions in the training script (e.g., `run_qwen2-32b_ppo.sh`) using command-line overrides:

```bash
python3 -m verl.trainer.main_ppo \
    # ... other config ...
    data.custom_cls.path=recipe/retool/retool.py \
    data.custom_cls.name=CustomRLHFDataset \
    custom_reward_function.path=recipe/retool/retool.py \
    custom_reward_function.name=compute_score
```

**Configuration Parameters:**

| Parameter | Description | Example |
|-----------|-------------|---------|
| `custom_reward_function.path` | Path to the Python file containing the function | `recipe/retool/retool.py` |
| `custom_reward_function.name` | Name of the function within that file | `compute_score` |
| `data.custom_cls.path` | (Optional) Path to a custom dataset processor | `recipe/retool/retool.py` |

**Sources:** [retool/run_qwen2-32b_ppo.sh:73-76]()

---

## DAPO Reward Manager

When using the DAPO algorithm, reward computation is managed by the `RayDAPOTrainer`, which inherits from `RayPPOTrainer`.

### DAPO Specific Features

DAPO introduces additional reward-related configurations via Hydra:

```yaml
# dapo_trainer.yaml
reward:
  reward_manager:
    name: dapo
  reward_kwargs:
    overlong_buffer_cfg:
      enable: False 
      len: 0
      penalty_factor: 0.0
    max_resp_len: null
```

- **Overlong Penalty:** DAPO can penalize responses exceeding a specific length to prevent "reward hacking" through verbosity.
- **Group Filtering:** The `algorithm.filter_groups` config allows selecting responses based on metrics like `acc` or `score` before advantage estimation.

**Sources:** [dapo/config/dapo_trainer.yaml:12-29](), [dapo/dapo_ray_trainer.py:45-50]()

### Multi-turn Tool Rewards (ReTool)

In multi-turn scenarios like ReTool, the reward function is typically called after the final turn. The `extra_info` parameter is crucial here, as it carries the history of the interaction, including tool outputs and the number of turns taken.

```python
# retool.py
async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs):
    # Tool execution logic
    result = await self.execution_pool.execute.remote(...)
    return result, None, None # returns result to be stored in trajectory
```

**Sources:** [retool/retool.py:30-60](), [retool/run_qwen2-32b_ppo.sh:95-99]()

---

## Summary of Integration

| Component | Role | Code Reference |
|-----------|------|----------------|
| **Dataset Utility** | Prepares `ground_truth` and `data_source` | [retool/retool_dataset_utils.py:18-31]() |
| **Reward Function** | Implements the logic to compare `solution_str` vs `ground_truth` | [retool/retool.py:83-96]() |
| **Trainer** | Orchestrates the call to the reward function via Ray workers | [dapo/dapo_ray_trainer.py:164-180]() |
| **Shell Script** | Points the trainer to the correct `.py` file and function name | [retool/run_qwen2-32b_ppo.sh:73-76]() |

**Sources:** [dapo/main_dapo.py:98-112](), [retool/retool.py:83-96](), [retool/run_qwen2-32b_ppo.sh:73-76]()

---

# Page: Multi-modal Training

# Multi-modal Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [char_count/REQUIRED_VERL.txt](char_count/REQUIRED_VERL.txt)
- [collabllm/README.md](collabllm/README.md)
- [collabllm/REQUIRED_VERL.txt](collabllm/REQUIRED_VERL.txt)
- [dapo/README.md](dapo/README.md)
- [dapo/REQUIRED_VERL.txt](dapo/REQUIRED_VERL.txt)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [deepeyes/README.md](deepeyes/README.md)
- [deepeyes/REQUIRED_VERL.txt](deepeyes/REQUIRED_VERL.txt)
- [deepeyes/deepeyes.py](deepeyes/deepeyes.py)
- [entropy/README.md](entropy/README.md)
- [entropy/REQUIRED_VERL.txt](entropy/REQUIRED_VERL.txt)

</details>



## Purpose and Scope

This document explains how to train Vision-Language Models (VLMs) using verl-recipe's infrastructure. Multi-modal training extends the standard RL training pipeline to handle prompts containing images or videos. The system supports models with vision encoders (e.g., Qwen2.5-VL, Qwen3-VL) that process visual inputs through projection layers before the language model backbone.

This page covers image and video data handling in prompts, vision model freezing strategies, projection layers, and specific agentic implementations like **DeepEyes** (visual tool-use) and **InfiGUI-G1** (GUI grounding).

---

## Multi-modal Architecture in RL Training

Vision-Language Models consist of three main components that require different handling during RL training:

Title: Vision-Language Model Training Architecture
```mermaid
graph TB
    subgraph "Input_Processing"
        ["Image/Video Input"]
        ["Text Input"]
    end
    
    subgraph "Vision_Encoder_(Typically_Frozen)"
        ["VisionEncoder (ViT/CLIP)"]
    end
    
    subgraph "Projection_Layer_(Trainable)"
        ["ProjectionLayer"]
    end
    
    subgraph "Language_Model_(Trainable)"
        ["LLMBackbone"]
        ["LMHead"]
    end
    
    subgraph "RL_Training_Components"
        ["Actor (Policy)"]
        ["Critic (Value)"]
        ["Ref Model"]
    end
    
    ["Image/Video Input"] --> ["VisionEncoder (ViT/CLIP)"]
    ["Text Input"] --> ["LLMBackbone"]
    ["VisionEncoder (ViT/CLIP)"] --> ["ProjectionLayer"]
    ["ProjectionLayer"] --> ["LLMBackbone"]
    ["LLMBackbone"] --> ["LMHead"]
    
    ["LMHead"] -.-> ["Actor (Policy)"]
    ["LMHead"] -.-> ["Critic (Value)"]
    ["LMHead"] -.-> ["Ref Model"]
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:12-25](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:13-25]()

The key architectural consideration is that the **vision encoder** is typically frozen during RL training to preserve pre-trained visual understanding, while the **projection layer** and **language model** are updated by the RL algorithm.

---

## vLLM Multi-modal Integration

The verl-recipe system uses a fault-tolerant vLLM integration. The `FaultRecovervLLMHttpServer` handles multi-modal model initialization through several key steps:

### Memory and Cache Management
Multi-modal models often allocate substantial GPU memory for dummy data during engine setup. The system calls `await engine_client.reset_mm_cache()` to clear this dummy data.

### Configuration for RL
In multi-modal RL training, the `mm_processor_cache_gb` is often set to `0` to prevent excessive memory consumption from caching preprocessed visual inputs that change every rollout.

[dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128-128]() shows:
```bash
+actor_rollout_ref.rollout.engine_kwargs.vllm.mm_processor_cache_gb=0
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128-128](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:131-131]()

---

## Data Handling and Prompting

Multi-modal training requires properly formatted data where images or videos are embedded within prompts.

### Dataset Implementation
The `CustomRLHFDataset` in the DeepEyes recipe demonstrates how multi-modal data is processed. It handles image loading from bytes and applies chat templates that include visual placeholders.

[deepeyes/deepeyes.py:52-82]() defines the `__getitem__` logic:
1. It opens images using `PIL.Image.open(io.BytesIO(image["bytes"]))`.
2. It uses a `processor` (e.g., `Qwen2VLProcessor`) to apply chat templates and convert images/text into tensors.
3. It handles special multi-modal indexing, such as `image_grid_thw` for Qwen2-VL models.

### RoPE Indexing for Vision
For models like Qwen2-VL, standard 1D position IDs are insufficient. The implementation uses `get_rope_index` to compute 3D RoPE indices based on image grid dimensions.

[deepeyes/deepeyes.py:105-117]() implementation:
```python
if self.processor is not None and "Qwen2VLImageProcessor" in self.processor.image_processor.__class__.__name__:
    from verl.models.transformers.qwen2_vl import get_rope_index
    position_ids = [
        get_rope_index(
            self.processor,
            input_ids=input_ids[0],
            image_grid_thw=model_inputs.get("image_grid_thw"),
            # ... other grid params
        )
    ]
```

**Sources:** [deepeyes/deepeyes.py:52-124]()

---

## DeepEyes: Visual Tool-Use

DeepEyes implements an agentic loop where the model can use visual tools, such as zooming into specific parts of an image to answer queries.

### Reward Function Components
DeepEyes uses a multi-faceted reward function that combines accuracy, format, and tool-use behavior.

[deepeyes/deepeyes.py:164-173]() defines the scoring logic:
- **Accuracy Reward (0.8 weight):** Semantic correctness of the final answer.
- **Format Reward (0.2 weight):** Adherence to expected output tags (e.g., `<think>`, `<answer>`).
- **Tool Reward (1.2 weight):** Bonus for correctly using tools when they are necessary for the answer.

### Tool Integration
The dataset prepares tool-specific metadata, such as `image_zoom_in_tool`, which is passed to the agent during the rollout.

[deepeyes/deepeyes.py:149-160]() shows the `tools_kwargs` injection:
```python
tools_kwargs = {
    "image_zoom_in_tool": {
        "create_kwargs": {"image": images[0]},
    }
}
row_dict["tools_kwargs"] = tools_kwargs
```

**Sources:** [deepeyes/deepeyes.py:149-173]()

---

## Performance and Parallelism Strategies

Training large VLMs (e.g., 30B+) requires sophisticated parallelism strategies.

### Sequence Parallel (Ulysses)
Visual tokens significantly increase sequence length. Ulysses sequence parallel is used to split these long sequences across devices.

[dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:61-64]() configures:
```bash
sp_size=4
actor_ppo_max_token_len=$(((max_prompt_length + max_response_length) / sp_size))
```

### Expert Parallelism (EP)
For MoE-based VLMs like Qwen3-VL-30B, expert parallelism is applied to both the rollout and actor models.

[dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:126-126]() shows:
```bash
actor_rollout_ref.rollout.expert_parallel_size=4
```

### FSDP2 and Offloading
FSDP2 is the preferred strategy for large VLM training on NPUs, often combined with parameter or optimizer offloading to handle the large vision encoder weights.

[dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:107-108]() shows:
```bash
actor_rollout_ref.actor.fsdp_config.param_offload=False
actor_rollout_ref.actor.fsdp_config.optimizer_offload=True
```

**Sources:** [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:61-66](), [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh:107-126]()

---

## Multi-modal Configuration Summary

Title: Multi-modal Data Flow and Code Entities
```mermaid
graph LR
    subgraph "Data_Layer"
        ["RLHFDataset"]
        ["CustomRLHFDataset"]
    end
    
    subgraph "Processor_Layer"
        ["Qwen2VLProcessor"]
        ["get_rope_index"]
    end
    
    subgraph "Rollout_Layer"
        ["vLLM Rollout"]
        ["mm_processor_cache_gb"]
    end
    
    subgraph "Algorithm_Layer"
        ["main_dapo.py"]
        ["compute_score"]
    end
    
    ["RLHFDataset"] -- extends --> ["CustomRLHFDataset"]
    ["CustomRLHFDataset"] -- uses --> ["Qwen2VLProcessor"]
    ["Qwen2VLProcessor"] -- calls --> ["get_rope_index"]
    ["vLLM Rollout"] -- configures --> ["mm_processor_cache_gb"]
    ["CustomRLHFDataset"] -- provides data to --> ["main_dapo.py"]
    ["main_dapo.py"] -- evaluates via --> ["compute_score"]
```

**Sources:** [deepeyes/deepeyes.py:52-164](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:71-135]()

---

# Page: LoRA Integration

# LoRA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml](verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml)
- [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml](verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml)
- [verl_tinker/img/diagram.png](verl_tinker/img/diagram.png)
- [verl_tinker/img/verl_tinker_logo.png](verl_tinker/img/verl_tinker_logo.png)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/backends/teacher.py](verl_tinker/src/verl_tinker/backends/teacher.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_teacher_backend.py](verl_tinker/tests/test_teacher_backend.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)

</details>



## Purpose and Scope

This document explains how LoRA (Low-Rank Adaptation) is integrated into the `verl-recipe` codebase, specifically focusing on the `verl-tinker` extension and the underlying configuration system. It covers configuration schemas, rank/alpha settings, target module specification, and technical details regarding FSDP1 weight synchronization for vLLM rollout workers.

For general training configuration, see [Configuration System](#8). For multi-modal training specifics beyond LoRA, see [Multi-modal Training](#9.2). For model parallelism strategies that LoRA integrates with, see [Model Parallelism Strategies](#4.2).

---

## LoRA Configuration Architecture

LoRA in `verl-recipe` is configured through the Hydra configuration system and applied during model initialization. In the `verl-tinker` recipes, the configuration is typically nested under `actor_rollout_ref.model` [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:72-81]().

### Configuration Flow in verl-tinker

The following diagram bridges the "Natural Language Space" of user configuration to the "Code Entity Space" of `verl-tinker` and `verl` backend logic.

```mermaid
flowchart TD
    YAML["qwen3_8b_actor_rollout_lora.yaml<br/>actor_rollout_ref.model.lora_rank"]
    
    subgraph "verl_tinker Backend"
        ColocatedBackend["ColocatedBackend<br/>(verl_tinker.backends.colocated)"]
        IsRefInActor["is_ref_in_actor()<br/>(verl_tinker.backends._loss)"]
        ModelLifecycle["ModelLifecycle<br/>(verl_tinker.backends.model_lifecycle)"]
    end

    subgraph "verl Core Workers"
        TinkerWorker["TinkerActorRolloutRefWorker<br/>(verl.workers.engine_workers_tinker)"]
        FSDPConfig["FSDPActorConfig<br/>(verl.workers.config.actor)"]
        WeightSync["CheckpointEngineManager<br/>(verl.checkpoint_engine.base)"]
    end

    subgraph "External Integrations"
        PEFT["PEFT Library<br/>(get_peft_model_state_dict)"]
        vLLM["vLLM Rollout Replica<br/>(verl.workers.rollout.replica)"]
    end

    YAML --> ColocatedBackend
    ColocatedBackend --> IsRefInActor
    IsRefInActor -- "Detects lora_rank > 0" --> ColocatedBackend
    ColocatedBackend --> TinkerWorker
    TinkerWorker --> FSDPConfig
    
    TinkerWorker -- "Training updates adapters" --> PEFT
    PEFT -- "Synchronize weights" --> WeightSync
    WeightSync -- "Update adapter weights" --> vLLM
```
**Diagram: LoRA Configuration and Data Flow in verl-tinker**

Sources: [verl_tinker/src/verl_tinker/backends/colocated.py:116-120](), [verl_tinker/tests/test_colocated_backend.py:102-115](), [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:77-81]()

---

## Core Configuration Parameters

In `verl-tinker`, LoRA settings are simplified compared to full Megatron-based recipes, focusing on high-level `lora_rank` and `target_modules`.

### Basic LoRA Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_rank` | int | `0` | Dimension of low-rank projection. Set to 0 to disable LoRA. [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:78]() |
| `lora_alpha` | int | `32` | Weighting factor for the low-rank projection. [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:79]() |
| `target_modules` | string/list | `"all-linear"` | Target modules for LoRA application. [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:80]() |
| `lora_adapter_path` | string | `null` | Path to load a pre-trained LoRA adapter. [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:81]() |

### Detection Logic
The `is_ref_in_actor` function in `verl_tinker` detects if LoRA is active by checking for non-zero `lora_rank` or the presence of a `lora_adapter_path` [verl_tinker/tests/test_colocated_backend.py:102-115](). If LoRA is detected, the `ColocatedBackend` assumes the capability to serve reference log-probabilities by simply disabling the adapter [verl_tinker/src/verl_tinker/backends/colocated.py:116-120]().

Sources: [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:72-81](), [verl_tinker/tests/test_colocated_backend.py:110-115]()

---

## Integration with FSDP and vLLM

LoRA training within `verl-tinker` relies on **FSDP (Fully Sharded Data Parallel)** for the actor and **vLLM** for rollouts.

### FSDP1 Weight Synchronization
A critical technical requirement for LoRA with FSDP1 is the preservation of original parameter views. In the configuration, `use_orig_params: true` must be set [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:36](). Without this, PEFT's adapter export might expose FSDP `FlatParameter` shards as 1-D tensors during synchronization, causing matrix shape mismatches in the vLLM rollout engine [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:33-36]().

### Synchronization Bucket Configuration
The `checkpoint_engine` manages the transfer of updated adapter weights from the training actor to the rollout replicas.
- `update_weights_bucket_megabytes`: For models like Qwen3-8B with a rank-64 adapter, this is often set to a large value (e.g., `2048`) to keep the adapter in a single transfer bucket [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:66-69]().

```mermaid
sequenceDiagram
    participant Actor as "FSDP Actor (Training)"
    participant Sync as "CheckpointEngineManager"
    participant vLLM as "vLLM Replica (Rollout)"
    
    Actor->>Actor: "Forward/Backward Pass"
    Actor->>Actor: "Optimizer Step (Updates LoRA A/B)"
    
    Note over Actor, Sync: "Exclusive Gate: save_weights_for_sampler"
    
    Actor->>Sync: "Summon Full LoRA Params (use_orig_params=true)"
    Sync->>Sync: "Pack into 2048MB Buckets"
    Sync->>vLLM: "Transfer via ZMQ/Shared Memory"
    
    vLLM->>vLLM: "Apply Adapter Weights to Frozen Base"
    
    Note over vLLM: "Rollout with Updated Policy"
```
**Diagram: Synchronizing LoRA Adapters between FSDP Actor and vLLM**

Sources: [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:29-36](), [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:66-69]()

---

## Model Lifecycle and Reference Policy

In `verl-tinker`, a LoRA-enabled actor can serve as its own reference model.

1. **Reference Capability**: Even if a dedicated reference worker is not configured (`ref.enable: false`), a LoRA actor exposes reference log-prob capabilities [verl_tinker/tests/test_colocated_backend.py:163-178]().
2. **Implementation**: When log-probabilities for the reference policy are requested, the `ColocatedBackend` disables the LoRA adapter to evaluate the base frozen model [verl_tinker/src/verl_tinker/backends/colocated.py:116-120]().
3. **Memory Management**: Before rollout synchronization, the `TinkerServerActorRolloutRefWorker` calls `prepare_actor_for_weight_sync()` to release training-only memory (moving optimizer states to CPU) so vLLM can map its weight allocations without OOM [verl_tinker/src/verl_tinker/backends/colocated.py:70-81]().

Sources: [verl_tinker/src/verl_tinker/backends/colocated.py:116-120](), [verl_tinker/src/verl_tinker/backends/colocated.py:70-81](), [verl_tinker/tests/test_colocated_backend.py:173-178]()

---

## Configuration Example: Qwen3-8B LoRA

This configuration demonstrates a standard LoRA setup for `verl-tinker` using FSDP.

```yaml
# verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml

actor_rollout_ref:
  actor:
    strategy: fsdp
    fsdp_config:
      use_orig_params: true  # Required for PEFT + FSDP synchronization
  rollout:
    name: vllm
    checkpoint_engine:
      update_weights_bucket_megabytes: 2048
  model:
    path: ${oc.env:TINKER_SERVER_MODEL_PATH,Qwen/Qwen3-8B}
    lora_rank: 64
    lora_alpha: 32
    target_modules: all-linear
```

**Key Behaviors**:
- **Frozen Base**: The base model weights remain frozen throughout training [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:3-5]().
- **Dynamic Adapter**: Rollout requests use the latest synchronized adapter weights [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:3-5]().
- **Reference Evaluation**: Prompt log-prob requests for the initial model (reference) are evaluated with the adapter disabled [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:3-5]().

Sources: [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml:1-81]()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)

</details>



This page provides practical guidance for diagnosing and resolving issues when running verl-recipe training jobs. It covers common failure scenarios, log interpretation, debugging techniques specific to the fault recovery system, and systematic approaches to troubleshooting distributed training issues.

For information about configuring the fault recovery system, see [3.4](). For understanding the fault recovery architecture, see [3.1]().

## Overview

Debugging distributed RL training involves multiple layers of complexity:
- **Ray cluster orchestration** - worker initialization, resource allocation, placement groups.
- **Fault recovery system** - token checkpointing, worker rebuilding, timeout monitoring.
- **Model parallelism** - FSDP/Megatron communication, tensor/pipeline parallel coordination.
- **vLLM rollout** - generation failures, GPU memory issues, multi-modal processing.
- **Hardware specifics** - GPU vs NPU differences, NCCL/HCCL communication errors.

This page focuses on systematic approaches to identify root causes and resolve issues efficiently.

## Log Analysis and Interpretation

### Fault Manager Log Format

The fault recovery system emits structured logs with timestamps in the format `[fault_manager][{timestamp}]`:

```
[fault_manager][2024-01-15 14:23:45.123456] start bind trainer
[fault_manager][2024-01-15 14:23:50.234567] start catch rollout tokens
[fault_manager][2024-01-15 14:24:10.345678] finished requests num: 32
[fault_manager][2024-01-15 14:25:15.456789] catch rollout fault: RayActorError...
[fault_manager][2024-01-15 14:25:20.567890] start rebuild wg
```

**Sources:** [fault_recover/fault_manager.py:246-260](), [fault_recover/fault_manager.py:360-386]()

### Log Categories

| Log Pattern | Component | Meaning |
|------------|-----------|---------|
| `start bind trainer` | `FaultMgr` | Trainer binding initiated, fault recovery activating |
| `start catch rollout tokens` | `TokensDict` | Background token checkpointing started |
| `finished requests num: X` | `TokensDict` | Number of completed generation requests |
| `catch rollout fault` | `catch_rollout_fault` | Rollout phase failure detected |
| `catch reschedule fault` | `reschedule` | Initialization failure, full Ray restart needed |
| `start rebuild wg` | `rebuild_wg` | Worker group reconstruction started |
| `start rebuild` | `rebuild_manager` | Agent loop manager reconstruction started |
| `chips core utilization: [...]` | `NodeWorker` | GPU/NPU usage monitoring |
| `waiting for tokens queue to be empty` | `_pre_rebuild` | Waiting for in-flight requests before rebuild |

**Sources:** [fault_recover/fault_manager.py:174-175](), [fault_recover/fault_manager.py:332-346](), [fault_recover/fault_manager.py:360-386]()

## Common Issues and Solutions

### Issue 1: Token Checkpoint Corruption or Loss

**Symptom:**
```
[fault_manager][...] ckpt of fault step N lost
Exception: ckpt of fault step {global_steps - 1} lost
```

**Root Cause:** The fault occurred at a step for which no model checkpoint exists. This can happen if training crashes between checkpoint saves, the token checkpoint was corrupted, or disk space ran out.

**Solution:**
1. Check model checkpoint directory for latest saved step.
2. Verify token checkpoint integrity using `torch.load` on the `tokens_save_file`.
3. If checkpoint is corrupt, restart training from the last valid checkpoint by clearing the `tokens_ckpt/` directory and adjusting `trainer.resume_mode`.

**Sources:** [fault_recover/fault_manager.py:604-608](), [fault_recover/fault_manager.py:543-553]()

### Issue 2: Timeout Without Recovery

**Symptom:**
```
TimeoutError: [fault_manager][...] <function generate_sequences> timeout
```
The system times out but does not recover because chips are still in use.

**Root Cause:** The `timeout_chip_free` mechanism prevents recovery when GPUs/NPUs show utilization, indicating the job may still be progressing (e.g., in a long generation pass).

**Diagnosis:**

Title: Fault Recovery Timeout Logic
```mermaid
graph TB
    Timeout["Timeout Triggered<br/>(timeout_task_check_interval)"]
    ChipCheck{"timeout_chip_free > 0<br/>AND device != cpu"}
    MonitorChips["Monitor Chip Usage<br/>(NodeWorker.is_chip_free)"]
    ChipsFree{"Chips free for<br/>timeout_chip_free seconds?"}
    KillWorkers["Kill Workers<br/>Clear vLLM Engines"]
    ExtendTimeout["Reset Alarm<br/>(Continue waiting)"]
    RaiseTimeout["Raise TimeoutError"]
    
    Timeout --> ChipCheck
    ChipCheck -->|Yes| MonitorChips
    ChipCheck -->|No| RaiseTimeout
    MonitorChips --> ChipsFree
    ChipsFree -->|Yes| KillWorkers
    ChipsFree -->|No| ExtendTimeout
    ExtendTimeout --> MonitorChips
```
**Sources:** [fault_recover/fault_manager.py:391-450]()

### Issue 3: Training Loop Performance and Profiling

**Symptom:** Training steps are significantly slower than expected or stalling.

**Root Cause:** Computational bottlenecks in generation (`gen`), advantage estimation, or reference policy (`ref`) computation.

**Solution:**
Use the `marked_timer` and `global_profiler` to identify bottlenecks.
1. Enable profiling in config: `global_profiler.steps=[10, 11]`.
2. Inspect `timing_raw` logs for `old_log_prob`, `ref`, and `gen` durations.
3. For DAPO, check `actor/entropy` and `perf/mfu/actor_infer` metrics.

**Sources:** [dapo/dapo_ray_trainer.py:54-79](), [dapo/dapo_ray_trainer.py:126-130](), [dapo/dapo_ray_trainer.py:164-167]()

## Diagnostic Procedures

### Procedure 1: Tracing Request Through Fault Recovery System

When debugging generation failures, trace a single request through the system:

Title: Request Lifecycle in Fault Recovery
```mermaid
sequenceDiagram
    participant Config as "Training Config"
    participant GenBatch as "gen_batch_output"
    participant AsyncLLM as "AsyncFaultRecoverLLM"
    participant Queue as "tokens_queue"
    participant TokensDict as "TokensDict Actor"
    participant CatchTokens as "catch_rollout_tokens"
    participant FaultHandler as "catch_rollout_fault"
    
    Config->>GenBatch: "Assign global_id to each prompt"
    Note over GenBatch: "non_tensor_batch['global_id'] = ['0', '1', ...]"
    
    GenBatch->>AsyncLLM: "generate(request_id, global_id, ...)"
    AsyncLLM->>Queue: "put((new_request_id, global_id))"
    
    AsyncLLM->>AsyncLLM: "await vLLM generation"
    AsyncLLM->>Queue: "put({new_request_id: {log_probs, ...}})"
    
    loop "Background Consumer"
        CatchTokens->>Queue: "get() request mapping or tokens"
        CatchTokens->>TokensDict: "update_datas(request_global_id_map, tokens)"
        TokensDict->>TokensDict: "Auto-save to disk every 10s"
    end
    
    alt "Normal Completion"
        AsyncLLM-->>GenBatch: "Return TokenOutput"
    else "Fault Detected"
        FaultHandler->>TokensDict: "get() saved tokens"
        FaultHandler->>GenBatch: "_update_gen_batch(saved_tokens)"
    end
```
**Sources:** [fault_recover/agent_loop/fault_recover_agent_loop.py:39-90](), [fault_recover/fault_manager.py:332-346](), [fault_recover/fault_manager.py:453-461]()

### Procedure 2: Validating DAPO Algorithm State

If DAPO training is unstable, check the following configuration parameters in `dapo_trainer.yaml`:

| Parameter | Recommended Setting | Purpose |
|-----------|---------------------|---------|
| `reward.reward_manager.name` | `dapo` | Ensures DAPO-specific reward logic |
| `reward.reward_kwargs.overlong_buffer_cfg.enable` | `False` (default) | Prevents premature response filtering |
| `algorithm.filter_groups.enable` | `False` (default) | Disables sequence filtering during initial debugging |

**Sources:** [dapo/config/dapo_trainer.yaml:12-31](), [dapo/dapo_ray_trainer.py:45-79]()

## Configuration Troubleshooting

### DAPO Task Runner Initialization

The `DAPOTaskRunner` extends `BaseTaskRunner` and is the entry point for DAPO training. If workers fail to initialize, verify the following sequence in `dapo/main_dapo.py`:

1. **Actor/Rollout Worker Addition:** `self.add_actor_rollout_worker(config)` [dapo/main_dapo.py:52]()
2. **Critic Worker Addition:** `self.add_critic_worker(config)` [dapo/main_dapo.py:53]()
3. **Reference Policy Worker:** `self.add_ref_policy_worker(config, actor_rollout_cls)` [dapo/main_dapo.py:55]()
4. **Trainer Initialization:** `RayDAPOTrainer` is instantiated with the `resource_pool_manager` and `role_worker_mapping`. [dapo/main_dapo.py:98-109]()

### Parallelism and Resource Mapping

Ensure that `n_gpus_per_node` and `nnodes` in the trainer config match the actual Ray cluster resources. For Megatron-based DAPO, verify `tensor_model_parallel_size` and `pipeline_model_parallel_size` are consistent between actor and reference models.

**Sources:** [dapo/config/dapo_megatron_trainer.yaml:5-7](), [dapo/main_dapo.py:73-74]()

### Advanced Debugging: Timing and MFU

Monitor `perf/mfu/actor_infer` in your logs. A low MFU (Model Flops Utilization) usually indicates that the `old_log_prob` computation is bottlenecked by data transfer or small micro-batch sizes.

**Sources:** [dapo/dapo_ray_trainer.py:67-69]()

---

# Page: verl-tinker Integration

# verl-tinker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



`verl-tinker` is a FastAPI and Ray Serve gateway that exposes Tinker-compatible HTTP endpoints backed by distributed verl actors. It allows existing Tinker SDK and Tinker Cookbook code to maintain their high-level experiment loops while delegating heavy-duty SFT, RL, and distillation execution to verl-managed GPU infrastructure [verl_tinker/README.md:22-27]().

The system operates as a translation layer, converting Tinker `Datum` payloads into verl `TensorDict` batches [verl_tinker/README.md:54-56](). It is designed for single-client tenancy, where one server instance manages one global model, optimizer, and sampler state [verl_tinker/README.md:31-33]().

### System Architecture Overview

The integration consists of three primary layers:
1.  **Client:** Vanilla Tinker SDK code running in a lightweight environment [verl_tinker/README.md:51-53]().
2.  **Gateway:** A `TinkerServer` Ray Serve deployment that handles request routing, state tracking, and concurrency control [verl_tinker/src/verl_tinker/tinker_router.py:203-225]().
3.  **Backend:** verl-managed `RayWorkerGroups` for actors, rollout replicas, and reference models [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]().

#### Code Entity Mapping: Request Flow
The following diagram bridges the Tinker API space to the verl execution entities.

**Tinker-to-verl Entity Mapping**
```mermaid
graph TD
    subgraph "Tinker Client Space"
        A["Tinker SDK Client"]
    end

    subgraph "Gateway (verl-tinker)"
        B["TinkerServer (FastAPI/Ray Serve)"]
        C["FifoReadWriteGate"]
        D["ModelResourceManager"]
    end

    subgraph "Backend (verl Actors)"
        E["ColocatedBackend"]
        F["TinkerServerActorRolloutRefWorker"]
        G["vLLM Rollout Replicas"]
    end

    A -- "HTTP POST /api/v1/sample" --> B
    B -- "acquire lock" --> C
    B -- "lookup model_id" --> D
    B -- "dispatch to" --> E
    E -- "Ray RPC" --> F
    F -- "weight sync" --> G
```
Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-225](), [verl_tinker/src/verl_tinker/backends/colocated.py:91-108](), [verl_tinker/README.md:43-59]()

---

### ColocatedBackend and TinkerServer
The `ColocatedBackend` is the core engine that manages FSDP actors and vLLM rollout replicas on the same GPU pool [verl_tinker/src/verl_tinker/backends/colocated.py:15-25](). It uses a `ModelLifecycle` state machine to manage memory, allowing FSDP and vLLM to share GPUs by putting one to "sleep" (offloading to CPU) while the other is "awake" [verl_tinker/src/verl_tinker/backends/colocated.py:129-148]().

Concurrency is managed by the `FifoReadWriteGate`, which allows multiple concurrent sampling operations but treats training operations (like `forward_backward`) as exclusive barriers [verl_tinker/src/verl_tinker/tinker_router.py:107-115]().

For details, see [ColocatedBackend and TinkerServer](#10.1).

### Branching Loss and Training Operations
The `branching_loss` mechanism allows the server to switch between different training objectives (PPO, SFT/Cross-Entropy, or Distillation) at runtime without re-initializing the verl actors [verl_tinker/src/verl_tinker/backends/_loss.py:15-21](). The `tinker_ops` module provides the implementation for standard Tinker operations like `sample`, `forward_backward`, and `optim_step` [verl_tinker/src/verl_tinker/tinker_ops.py:53-78]().

For details, see [Branching Loss and Training Operations](#10.2).

### Teacher Inference and Distillation
For On-Policy Distillation (OPD) workflows, verl-tinker supports dedicated `TeacherInferenceBackend` instances [verl_tinker/src/verl_tinker/tinker_router.py:44-44](). These can be configured to run large MoE models as frozen teachers, with the server managing multi-teacher topologies across multiple nodes [verl_tinker/README.md:117-119]().

For details, see [Teacher Inference and Distillation](#10.3).

### Client Examples and Configuration
The integration is configured via Hydra/YAML files, ranging from `quick_start` actor-only setups to `advance` multi-node configurations for 100B+ parameter models [verl_tinker/README.md:100-119](). A suite of `client_examples` demonstrates how to connect a standard Tinker script to the running server [verl_tinker/README.md:19-19]().

For details, see [Client Examples and Configuration](#10.4).

---

### Key Components and Classes

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Gateway** | `TinkerServer` | Ray Serve deployment exposing FastAPI endpoints [verl_tinker/src/verl_tinker/tinker_router.py:203]() |
| **Engine** | `ColocatedBackend` | Manages worker groups and GPU resource sharing [verl_tinker/src/verl_tinker/backends/colocated.py:91]() |
| **Concurrency** | `FifoReadWriteGate` | FIFO gate for concurrent samples vs exclusive training [verl_tinker/src/verl_tinker/tinker_router.py:107]() |
| **Lifecycle** | `ModelLifecycle` | Sleep/Wake state machine for GPU memory management [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]() |
| **Worker** | `TinkerServerActorRolloutRefWorker` | Specialized verl worker for Tinker-compatible ops [verl_tinker/src/verl_tinker/backends/colocated.py:58]() |

**Architecture Class Relationships**
```mermaid
classDiagram
    class TinkerServer {
        -_engine: ColocatedBackend
        -_op_gate: FifoReadWriteGate
        -_model_resource_manager: ModelResourceManager
        +sample()
        +forward_backward()
    }
    class ColocatedBackend {
        -actor_rollout_wg: RayWorkerGroup
        -rollout_replicas: List
        -_lifecycle: ModelLifecycle
        +generate()
        +forward_backward()
    }
    class TinkerServerActorRolloutRefWorker {
        +to_actor()
        +to_ref()
        +prepare_actor_for_weight_sync()
    }
    TinkerServer *-- ColocatedBackend
    ColocatedBackend *-- TinkerServerActorRolloutRefWorker
```
Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-225](), [verl_tinker/src/verl_tinker/backends/colocated.py:58-91](), [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]()

---

# Page: ColocatedBackend and TinkerServer

# ColocatedBackend and TinkerServer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/start.py](verl_tinker/src/verl_tinker/start.py)
- [verl_tinker/src/verl_tinker/tinker_ops.py](verl_tinker/src/verl_tinker/tinker_ops.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)

</details>



The `verl-tinker` extension provides a FastAPI/Ray Serve gateway that exposes Tinker-compatible endpoints backed by `verl` actors. The core of this integration is the **ColocatedBackend**, which enables high-performance RL workflows by colocating FSDP training actors and vLLM rollout replicas on the same set of GPUs.

## 1. ColocatedBackend Architecture

The `ColocatedBackend` manages `verl` RayWorkerGroups on a single GPU pool. It mirrors the worker-init logic found in `verl`'s standard `RayPPOTrainer` but is adapted for the Tinker server's request-response lifecycle [verl_tinker/src/verl_tinker/backends/colocated.py:15-25]().

### Initialization Lifecycle
The backend follows a strict initialization sequence to ensure all distributed components are correctly mapped to the Ray placement group:
1.  **`_build_role_cls`**: Maps model roles (Actor, Rollout, Reference) to specific worker classes [verl_tinker/src/verl_tinker/backends/colocated.py:95]().
2.  **`_spawn_worker_groups`**: Creates the `RayResourcePool` and spawns the colocated worker groups [verl_tinker/src/verl_tinker/backends/colocated.py:96]().
3.  **`_init_worker_groups`**: Initializes the underlying actor and reference models [verl_tinker/src/verl_tinker/backends/colocated.py:97]().
4.  **`_init_rollout_replicas`**: Sets up vLLM replicas and the `CheckpointEngineManager` for weight synchronization [verl_tinker/src/verl_tinker/backends/colocated.py:98]().

### Component Mapping
| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `TinkerServerActorRolloutRefWorker` | Base worker class for colocated actor/rollout/ref roles. | [verl_tinker/src/verl_tinker/backends/colocated.py:58]() |
| `NoRolloutWorker` | Specialized worker for SFT-only deployments that skips vLLM init. | [verl_tinker/src/verl_tinker/backends/colocated.py:84]() |
| `ColocatedBackend` | Coordinator managing the `RayWorkerGroup` and state machine. | [verl_tinker/src/verl_tinker/backends/colocated.py:91]() |

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:91-154](), [verl_tinker/src/verl_tinker/backends/colocated.py:58-90]()

## 2. ModelLifecycle State Machine

Since the FSDP Actor and vLLM Rollout share the same GPUs, they cannot both occupy GPU memory simultaneously during active computation. The `ModelLifecycle` class manages a sleep/wake state machine to orchestrate this sharing [verl_tinker/src/verl_tinker/backends/colocated.py:21-25]().

### State Transitions
- **To Rollout**: The actor optimizer states are moved to CPU, and the `CheckpointEngine` synchronizes weights from the FSDP actor to the vLLM replicas.
- **To Actor**: vLLM resources are released (or put to "sleep"), and the actor parameters/optimizer states are ensured to be on the GPU for training steps.

The `prepare_actor_for_weight_sync` function specifically handles releasing training-only memory (optimizer states) to CPU before vLLM attempts to remap weight allocations [verl_tinker/src/verl_tinker/backends/colocated.py:70-82]().

### Concurrency Control: FifoReadWriteGate
To prevent race conditions on the shared replica state, the `TinkerServer` uses a `FifoReadWriteGate` [verl_tinker/src/verl_tinker/tinker_router.py:107]().
- **SAMPLE Operations**: Multiple sampling requests can run concurrently if they form a continuous prefix in the queue [verl_tinker/src/verl_tinker/tinker_router.py:156-163]().
- **EXCLUSIVE Operations**: Operations like `forward_backward` or `optim_step` act as barriers. They wait for all active samples to finish and block subsequent requests until complete [verl_tinker/src/verl_tinker/tinker_router.py:144-154]().

**Sources:** [verl_tinker/src/verl_tinker/tinker_router.py:107-195](), [verl_tinker/src/verl_tinker/backends/colocated.py:70-82]()

## 3. TinkerServer HTTP Surface

The `TinkerServer` is a `serve.deployment` that exposes a FastAPI `app` [verl_tinker/src/verl_tinker/tinker_router.py:196-203](). It translates Tinker SDK requests into internal `verl` operations.

### System Architecture Diagram
The following diagram bridges the Tinker API concepts to the internal `verl-tinker` implementation entities.

```mermaid
graph TD
    subgraph "FastAPI / Ray Serve Layer"
        TS["TinkerServer (tinker_router.py)"]
        APP["app (FastAPI)"]
    end

    subgraph "Concurrency Control"
        GATE["FifoReadWriteGate"]
        LOCK["_engine_lock (threading.Lock)"]
    end

    subgraph "Backend Engine"
        CB["ColocatedBackend (colocated.py)"]
        ML["ModelLifecycle"]
    end

    subgraph "Worker Groups (Ray)"
        AWG["actor_rollout_wg (RayWorkerGroup)"]
        RWG["ref_policy_wg (RayWorkerGroup)"]
        VLLM["vLLM Rollout Replicas"]
    end

    APP -- "routes to" --> TS
    TS -- "ScheduledOpKind" --> GATE
    GATE -- "yields to" --> CB
    CB -- "serializes sync ops" --> LOCK
    CB -- "manages" --> ML
    ML -- "offload/sync" --> AWG
    CB -- "dispatches to" --> AWG
    CB -- "dispatches to" --> RWG
    CB -- "calls" --> VLLM
```
**Sources:** [verl_tinker/src/verl_tinker/tinker_router.py:196-215](), [verl_tinker/src/verl_tinker/backends/colocated.py:108-112]()

### Key API Endpoints
| Endpoint | Implementation Function | Description |
| :--- | :--- | :--- |
| `/api/v1/sample` | `tinker_sample` | Triggers vLLM generation. |
| `/api/v1/forward_backward` | `tinker_forward_backward` | Computes loss and gradients. |
| `/api/v1/optim_step` | `tinker_optim_step` | Advances the optimizer. |
| `/api/v1/save_weights` | `tinker_save_weights_for_sampler` | Triggers Actor -> Rollout weight sync. |

**Sources:** [verl_tinker/src/verl_tinker/tinker_router.py:53-78]()

## 4. Data Flow: Tinker to verl
The `tinker_ops.py` module contains helper functions that bridge Tinker's `Datum` objects to verl's `TensorDict` protocol.

### Operation Data Flow Diagram
```mermaid
sequenceDiagram
    participant Client as Tinker SDK Client
    participant Router as TinkerServer (tinker_router.py)
    participant Ops as tinker_ops.py
    participant Backend as ColocatedBackend

    Client->>Router: POST /forward_backward (TinkerForwardBackwardRequest)
    Router->>Router: _op_gate.hold(ScheduledOpKind.EXCLUSIVE)
    Router->>Ops: normalize_tinker_loss_spec(loss_fn)
    Ops-->>Router: Validated Loss Config
    Router->>Ops: _datums_to_update_actor_td(datums)
    Ops-->>Router: verl.TensorDict
    Router->>Backend: forward_backward(tensor_dict)
    Backend->>Backend: _engine_lock.acquire()
    Backend->>Backend: ModelLifecycle.wake(ModelRole.ACTOR)
    Backend-->>Router: Metrics (Dict)
    Router-->>Client: Tinker-compatible Response
```
**Sources:** [verl_tinker/src/verl_tinker/tinker_ops.py:46-95](), [verl_tinker/src/verl_tinker/tinker_router.py:212-215](), [verl_tinker/src/verl_tinker/backends/colocated.py:104-108]()

### Loss Normalization
The server supports multiple loss functions including `ppo`, `cispo`, `cross_entropy`, and `dro`. The `normalize_tinker_loss_spec` function ensures that wire-format configurations (like `clip_low_threshold`) are correctly mapped to internal verl parameters (like `clip_ratio_low`) [verl_tinker/src/verl_tinker/tinker_ops.py:46-95]().

---

# Page: Branching Loss and Training Operations

# Branching Loss and Training Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/src/verl_tinker/config_utils.py](verl_tinker/src/verl_tinker/config_utils.py)
- [verl_tinker/src/verl_tinker/tinker_ops.py](verl_tinker/src/verl_tinker/tinker_ops.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



The `verl-tinker` extension provides a runtime-flexible training system that allows switching between PPO, SFT (Supervised Fine-Tuning), and Distillation losses without restarting the Ray actor cluster. This is achieved through a `branching_loss` mechanism and a standardized set of training operations (`tinker_ops`) that interface between the Tinker HTTP surface and the underlying `verl` worker groups.

## Branching Loss Mechanism

The core of the runtime flexibility is the `make_branching_loss` function [verl_tinker/src/verl_tinker/backends/_loss.py:53-76](). Instead of a static loss function, `verl-tinker` binds a single dispatcher to the actor worker group during initialization.

### Loss Dispatch Logic
The dispatcher reads a special `__loss_mode__` field from the incoming `TensorDict` to decide which loss logic to execute. This allows a single deployment to handle multiple training objectives [verl_tinker/src/verl_tinker/backends/_loss.py:15-21]().

| Loss Mode | Implementation Details | Target Workflow |
| :--- | :--- | :--- |
| `ppo` | Uses `verl.workers.utils.losses.ppo_loss` with a dual-clip bypass [verl_tinker/src/verl_tinker/backends/_loss.py:140-142](). | Reinforcement Learning |
| `cross_entropy` | Implements weighted cross-entropy with `token-sum` reduction [verl_tinker/src/verl_tinker/backends/_loss.py:144-160](). | SFT / Fine-tuning |
| `importance_sampling` | Configures `ppo_loss` in `bypass_mode` with token-level importance sampling [verl_tinker/src/verl_tinker/backends/_loss.py:113-123](). | Off-policy Correction |
| `topk_distill` | A specialized logit processor for distillation that stashes KL divergence into `model_output` [verl_tinker/src/verl_tinker/backends/_loss.py:162-176](). | Knowledge Distillation |

### Data Flow: Request to Loss Execution

The following diagram illustrates how a wire-side loss request is translated into a `verl` execution:

**Loss Dispatch Architecture**
```mermaid
graph TD
    subgraph "Tinker HTTP Surface"
        A["/forward_backward Request"] -- "loss_fn='ppo'" --> B["normalize_tinker_loss_spec"]
    end

    subgraph "ColocatedBackend (Ray Driver)"
        B --> C["_datums_to_sft_td / _datums_to_update_actor_td"]
        C -- "Sets __loss_mode__" --> D["actor_rollout_wg.forward_backward(td)"]
    end

    subgraph "ActorRolloutRefWorker (Ray Workers)"
        D --> E["branching_loss_fn(td)"]
        E -- "Dispatch" --> F["ppo_loss"]
        E -- "Dispatch" --> G["sft_final_loss"]
        E -- "Dispatch" --> H["topk_logit_processor"]
    end
```
**Sources:** [verl_tinker/src/verl_tinker/tinker_ops.py:46-96](), [verl_tinker/src/verl_tinker/backends/_loss.py:53-76](), [verl_tinker/src/verl_tinker/backends/_loss.py:97-142]()

## Training Operations (tinker_ops)

The `tinker_ops` module defines the functional interface between the HTTP server and the `verl` backends. These operations are typically executed within a `FifoReadWriteGate` to ensure thread-safe access to model weights.

### Key Operations

*   **`sample`**: Orchestrates the rollout process. It handles multiple sequence generation, seed offsetting for diversity, and formats vLLM/SGLang logprobs into the Tinker-compliant `SampleResponse` schema [verl_tinker/src/verl_tinker/tinker_ops.py:191-212]().
*   **`forward_backward`**: The primary training step. It converts Tinker `Datum` objects into `verl` `TensorDicts`, executes the forward/backward pass on the worker group, and aggregates metrics across the DP (Data Parallel) group [verl_tinker/src/verl_tinker/tinker_ops.py:149-156]().
*   **`optim_step`**: Triggers the optimizer update. It collects gradient norms and learning rate metrics from the workers, filtering out empty results from inactive ranks [verl_tinker/src/verl_tinker/tinker_ops.py:167-186]().
*   **`save_state` / `load_state`**: Manages model checkpoints. `verl-tinker` extends the standard `verl` checkpointing to support specific contents like `hf_model` (HuggingFace format) and `optimizer` states [verl_tinker/src/verl_tinker/config_utils.py:12-19]().

**Sources:** [verl_tinker/src/verl_tinker/tinker_ops.py:15-37](), [verl_tinker/tests/test_tinker_ops_sample.py:22-29]()

## Configuration Lifecycle

The configuration system bridges `verl`'s Hydra-based defaults with Tinker's runtime requirements.

### Automatic Default Merging
By default, the system merges strategy-specific `verl` configurations (e.g., `_generated_ppo_veomni_trainer.yaml`) into the user-provided Tinker config [verl_tinker/src/verl_tinker/config_utils.py:13-19](). This ensures that critical distributed settings (FSDP, Megatron) are populated even if the user only provides high-level model paths.

### Checkpoint and Memory Management
The configuration lifecycle strictly controls memory offloading and checkpoint contents:
1.  **Offload Disabling**: When running in the colocated server, standard `verl` offloading flags are often forced to `False` to prevent conflicts with the `ModelLifecycle` state machine [verl_tinker/src/verl_tinker/config_utils.py:47-76]().
2.  **Checkpoint Contents**: Users can override which components are saved (e.g., just the `model` or the full `optimizer` state) via environment variables like `TINKER_ACTOR_CHECKPOINT_SAVE_CONTENTS` [verl_tinker/tests/test_config_utils.py:170-188]().

**Entity Mapping: Config to Code**
```mermaid
classDiagram
    class TinkerConfig {
        +server: DictConfig
        +actor_rollout_ref: DictConfig
        +trainer: DictConfig
    }
    class ConfigProcessor {
        +process_config(config)
        +apply_tinker_server_overrides(config)
        +_load_verl_section_defaults(strategy)
    }
    class verl_ActorConfig {
        +ppo_micro_batch_size
        +use_kl_loss
        +clip_ratio
    }
    TinkerConfig --> ConfigProcessor : Input
    ConfigProcessor --> verl_ActorConfig : Generates via omega_conf_to_dataclass
```
**Sources:** [verl_tinker/src/verl_tinker/config_utils.py:117-150](), [verl_tinker/src/verl_tinker/config_utils.py:164-176](), [verl_tinker/tests/test_config_utils.py:34-64]()

---

# Page: Teacher Inference and Distillation

# Teacher Inference and Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl_tinker/client_examples/tasks/distillation/__init__.py](verl_tinker/client_examples/tasks/distillation/__init__.py)
- [verl_tinker/client_examples/tasks/distillation/topk.py](verl_tinker/client_examples/tasks/distillation/topk.py)
- [verl_tinker/client_examples/tasks/opd/deepmath.py](verl_tinker/client_examples/tasks/opd/deepmath.py)
- [verl_tinker/client_examples/tasks/opd/multi_teacher.py](verl_tinker/client_examples/tasks/opd/multi_teacher.py)
- [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml](verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml)
- [verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml](verl_tinker/configs/advance/qwen3_8b_actor_rollout_lora.yaml)
- [verl_tinker/img/diagram.png](verl_tinker/img/diagram.png)
- [verl_tinker/img/verl_tinker_logo.png](verl_tinker/img/verl_tinker_logo.png)
- [verl_tinker/src/verl_tinker/backends/teacher.py](verl_tinker/src/verl_tinker/backends/teacher.py)
- [verl_tinker/tests/test_teacher_backend.py](verl_tinker/tests/test_teacher_backend.py)

</details>



The `verl-tinker` subsystem provides a specialized infrastructure for knowledge distillation, enabling students to learn from larger, frozen "teacher" models. This is achieved through the `TeacherInferenceBackend`, which manages dedicated Ray resource pools for inference-only models, and the `TeacherClient`, which provides a standardized interface for requesting completions or log-probabilities from these teachers during RL or SFT workflows.

## Teacher Backend Architecture

The `TeacherInferenceBackend` is responsible for the lifecycle and resource management of teacher models. It initializes one `TeacherModelManager` per configured teacher, each backed by a dedicated or shared Ray resource pool [verl_tinker/src/verl_tinker/backends/teacher.py:54-68]().

### Resource Allocation Strategies

The backend supports two primary modes for GPU allocation:

1.  **Shared Pool**: All teachers are packed into a single aggregate Ray resource pool and then logically partitioned [verl_tinker/src/verl_tinker/backends/teacher.py:129-137]().
2.  **Dedicated Resource Pools**: When `dedicated_resource_pools` is enabled, the backend allocates separate Ray pools for each teacher. To optimize bin-packing on multi-node clusters, it initializes the largest teachers first [verl_tinker/src/verl_tinker/backends/teacher.py:104-118](). This ensures that large models (e.g., TP8) can claim entire nodes before smaller models or the student actor consume fragments of those nodes [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:7-9]().

### Teacher Initialization Flow

The following diagram illustrates the relationship between the Tinker server, the backend, and the underlying VeRL actors.

**Teacher Infrastructure Entity Map**
```mermaid
graph TD
    subgraph "Tinker Server Space"
        TS["TinkerServer"]
        TIB["TeacherInferenceBackend"]
    end

    subgraph "Ray Actor Space"
        TC["TeacherClient"]
        TMM["TeacherModelManager"]
        LSC["LLMServerClient"]
        RR["Rollout Replica (vLLM)"]
    end

    TS -- "owns" --> TIB
    TIB -- "instantiates" --> TMM
    TIB -- "wraps" --> TC
    TC -- "calls" --> LSC
    LSC -- "requests to" --> TMM
    TMM -- "manages" --> RR
```
Sources: [verl_tinker/src/verl_tinker/backends/teacher.py:54-68](), [verl_tinker/src/verl_tinker/backends/teacher.py:142-157]()

## TeacherClient and Request Handling

The `TeacherClient` acts as a guard around the `LLMServerClient`. Its primary role is to enforce engine-specific limits, such as the maximum number of prompt log-probabilities allowed by the underlying vLLM engine [verl_tinker/src/verl_tinker/backends/teacher.py:31-38]().

*   **Log-probability Guard**: If a request asks for more `prompt_logprobs` than the teacher was initialized with (configured via `engine_kwargs.vllm.max_logprobs`), the client raises a `ValueError` immediately to prevent engine-side crashes [verl_tinker/src/verl_tinker/backends/teacher.py:39-45]().
*   **Sampling Targets**: The backend exposes `sampling_targets`, which are tuples of `(public_identifier, model_path)`. This allows the Tinker server to route requests to the correct teacher based on the model name requested by the client [verl_tinker/src/verl_tinker/backends/teacher.py:88-99]().

Sources: [verl_tinker/src/verl_tinker/backends/teacher.py:31-51](), [verl_tinker/tests/test_teacher_backend.py:137-145]()

## On-Policy Distillation (OPD) Workflows

On-Policy Distillation (OPD) involves generating responses from the student model and using a teacher to provide target distributions or scores for those specific responses.

### Multi-Teacher Distillation
Tinker supports distillation from multiple teachers simultaneously. This is useful for "model merging" via distillation or learning different capabilities (e.g., reasoning vs. safety) from specialized models.

*   **Configuration**: The `distillation.teacher_models` dictionary defines the teachers. Each entry specifies the `world_size` (TP/PP) and inference engine settings [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:57-107]().
*   **Execution**: The client-side task (e.g., `run_opd_multi_teacher_test`) constructs `DistillationDatasetConfig` objects for each teacher, which the server uses to route requests to the appropriate `TeacherClient` [verl_tinker/client_examples/tasks/opd/multi_teacher.py:32-57]().

### Data Flow for OPD
**OPD Data Flow Diagram**
```mermaid
sequenceDiagram
    participant C as Distillation Client
    participant S as Tinker Server
    participant A as Student Actor (FSDP)
    participant T as Teacher Backend (vLLM)

    C->>S: tinker_ops.sample (Student)
    S->>A: Generate Rollout
    A-->>S: Return Responses
    S-->>C: Return Samples
    
    C->>S: tinker_ops.forward_backward (Teacher Targets)
    S->>T: generate (prompt_logprobs)
    T-->>S: Teacher Logits/Distributions
    S->>A: Compute Distillation Loss (KL/DRO)
    A->>A: Optimizer Step
    S-->>C: Return Metrics
```
Sources: [verl_tinker/client_examples/tasks/opd/deepmath.py:47-73](), [verl_tinker/client_examples/tasks/opd/multi_teacher.py:59-89]()

## Configuration Examples

### Dedicated Resource Pool for Large MoE Teachers
When distilling from extremely large models like Qwen-235B (MoE), specific optimizations are required to prevent OOM during startup.

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `dedicated_resource_pools` | Strictly packs each teacher into its own Ray pool. | [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:56]() |
| `enable_sleep_mode: false` | Disables vLLM CuMem sleep allocator for large teachers. | [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:93]() |
| `gpu_memory_utilization` | Set lower (e.g., 0.8) to allow for FP32 prompt-logprob buffers. | [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:96]() |

### Top-K Distillation (Off-Policy)
In off-policy distillation, the teacher is used to generate targets for a fixed dataset (e.g., OpenThoughts). The `run_topk_distillation_test` example demonstrates requesting a specific number of teacher targets (e.g., `n_teacher_targets: 20`) to build a target distribution [verl_tinker/client_examples/tasks/distillation/topk.py:47-65]().

Sources: [verl_tinker/configs/advance/qwen3_8b_actor_qwen3_32b_qwen3_235b_teachers.yaml:1-116](), [verl_tinker/client_examples/tasks/distillation/topk.py:12-68]()

---

# Page: Client Examples and Configuration

# Client Examples and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl_tinker/client_examples/README.md](verl_tinker/client_examples/README.md)
- [verl_tinker/client_examples/run_single_test.py](verl_tinker/client_examples/run_single_test.py)
- [verl_tinker/client_examples/tasks/math_rl/gsm8k.py](verl_tinker/client_examples/tasks/math_rl/gsm8k.py)
- [verl_tinker/client_examples/tasks/math_sft_rl/gsm8k.py](verl_tinker/client_examples/tasks/math_sft_rl/gsm8k.py)
- [verl_tinker/client_examples/tasks/sdft/single_task.py](verl_tinker/client_examples/tasks/sdft/single_task.py)
- [verl_tinker/client_examples/tasks/sft/no_robots.py](verl_tinker/client_examples/tasks/sft/no_robots.py)
- [verl_tinker/client_examples/tasks/sft/tulu3.py](verl_tinker/client_examples/tasks/sft/tulu3.py)
- [verl_tinker/client_examples/tasks/utils.py](verl_tinker/client_examples/tasks/utils.py)
- [verl_tinker/configs/advance/gpt_oss_20b_actor_rollout.yaml](verl_tinker/configs/advance/gpt_oss_20b_actor_rollout.yaml)
- [verl_tinker/configs/advance/qwen3_1b7_actor_rollout_vexact.yaml](verl_tinker/configs/advance/qwen3_1b7_actor_rollout_vexact.yaml)
- [verl_tinker/configs/quick_start/actor.yaml](verl_tinker/configs/quick_start/actor.yaml)
- [verl_tinker/configs/quick_start/actor_rollout.yaml](verl_tinker/configs/quick_start/actor_rollout.yaml)
- [verl_tinker/configs/quick_start/actor_rollout_ref.yaml](verl_tinker/configs/quick_start/actor_rollout_ref.yaml)

</details>



The `verl-tinker` integration provides a suite of client-side examples and a robust configuration system to orchestrate training tasks such as Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and On-Policy Distillation (OPD). This page documents the client workloads, the command-line interface (CLI) for running tests, and the server-side configuration structure.

## Client Examples and Task Suite

The `client_examples` directory contains smoke workloads designed to run against a `verl_tinker` server. These examples utilize the `tinker-cookbook` to define high-level training recipes that communicate with the server via HTTP [verl_tinker/client_examples/README.md:3-5]().

### Task Implementations
The following table summarizes the primary tasks available in the suite:

| Task Name | Description | Key Code Reference |
|:---|:---|:---|
| `sft_tulu3` | Standard SFT using the Tulu3 dataset and `LAST_ASSISTANT_MESSAGE` training. | [verl_tinker/client_examples/tasks/sft/tulu3.py:10-38]() |
| `sft_norobot` | SFT on the No Robots dataset, training on all assistant messages. | [verl_tinker/client_examples/tasks/sft/no_robots.py:20-48]() |
| `rl_gsm8k` | PPO-based reinforcement learning for math reasoning on GSM8K. | [verl_tinker/client_examples/tasks/math_rl/gsm8k.py:8-62]() |
| `sdft_single_task` | Step-level On-policy Distillation (SDFT) for domain-specific tasks like Chemistry. | [verl_tinker/client_examples/tasks/sdft/single_task.py:10-69]() |
| `topk_distillation` | Off-policy distillation where a teacher provides soft token targets. | [verl_tinker/client_examples/tasks/distillation/topk.py:1-10]() |
| `opd_multi_teacher` | Complex On-Policy Distillation involving multiple teacher models. | [verl_tinker/client_examples/tasks/opd/multi_teacher.py:1-10]() |

### Workflow Execution Flow
The `run_single_test.py` script serves as the entry point for all client workloads. It manages the lifecycle of a test, including environment setup, health checks, and server shutdown.

**Task Execution Sequence**
1. **Initialization**: Parses CLI arguments and sets `TINKER_BASE_URL` [verl_tinker/client_examples/run_single_test.py:79-111]().
2. **Health Check**: Calls `wait_for_healthz_ready` to ensure the server is responsive [verl_tinker/client_examples/run_single_test.py:54]().
3. **Task Run**: Executes the selected task (e.g., `run_tulu3_test`) [verl_tinker/client_examples/run_single_test.py:59-64]().
4. **Teardown**: Triggers `shutdown_server` to terminate the remote server process [verl_tinker/client_examples/run_single_test.py:70]().

Sources: [verl_tinker/client_examples/run_single_test.py:33-75](), [verl_tinker/client_examples/README.md:61-76](), [verl_tinker/client_examples/tasks/utils.py:35-76]()

## Server Configuration

The `verl_tinker` server is configured using Hydra-based YAML files. These files are categorized into `quick_start` for basic setups and `advance` for complex distributed scenarios.

### Configuration Categories

| Category | File Path | Purpose |
|:---|:---|:---|
| **Actor Only** | `configs/quick_start/actor.yaml` | SFT-only workloads without rollout deployment [verl_tinker/configs/quick_start/actor.yaml:1-33](). |
| **Actor + Rollout** | `configs/quick_start/actor_rollout.yaml` | Standard RL/SFT with sampling enabled [verl_tinker/configs/quick_start/actor_rollout.yaml:1-36](). |
| **Large Model** | `configs/advance/gpt_oss_20b_actor_rollout.yaml` | Optimized for models like GPT-OSS 20B using FSDP [verl_tinker/configs/advance/gpt_oss_20b_actor_rollout.yaml:1-62](). |
| **Hopper/Vexact** | `configs/advance/qwen3_1b7_actor_rollout_vexact.yaml` | Specialized for Hopper GPUs using the `vexact` rollout engine [verl_tinker/configs/advance/qwen3_1b7_actor_rollout_vexact.yaml:1-72](). |

### Key Configuration Sections
*   **`server`**: Defines network settings (`host`, `port`), Ray address, and runtime limits like `server_max_runtime` [verl_tinker/configs/quick_start/actor_rollout.yaml:1-10]().
*   **`actor_rollout_ref`**: Inherits the standard `verl` structure. It configures the `actor` strategy (e.g., `veomni`, `fsdp`), `rollout` engine (e.g., `vllm`, `vexact`), and `model` paths [verl_tinker/configs/quick_start/actor_rollout.yaml:12-29]().
*   **`trainer`**: Configures logging (e.g., `console`), experiment names, and hardware allocation (`nnodes`, `n_gpus_per_node`) [verl_tinker/configs/quick_start/actor_rollout.yaml:30-36]().

Sources: [verl_tinker/configs/quick_start/actor_rollout.yaml:1-36](), [verl_tinker/configs/advance/gpt_oss_20b_actor_rollout.yaml:6-54](), [verl_tinker/configs/advance/qwen3_1b7_actor_rollout_vexact.yaml:3-62]()

## Lifecycle Management: Healthz and Shutdown

The `verl_tinker` client interacts with two critical management endpoints to ensure robust operation in CI/CD environments.

### Health Check (`/api/v1/healthz`)
The `wait_for_healthz_ready` function polls the server's health endpoint. It waits for the server to transition to a `ready` state before allowing the client to send training requests [verl_tinker/client_examples/tasks/utils.py:35-67]().

### Shutdown (`/api/v1/shutdown`)
To release GPU resources in shared environments, the `shutdown_server` function sends a POST request to the server, triggering a graceful exit of the Ray cluster and FastAPI server [verl_tinker/client_examples/tasks/utils.py:69-76]().

**Client-Server Lifecycle**
```mermaid
sequenceDiagram
    participant C as "run_single_test.py"
    participant S as "TinkerServer"
    participant R as "Ray Cluster"

    C->>S: GET /api/v1/healthz
    Note over S: Check Actor/Rollout Readiness
    S-->>C: {"status": "ready"}
    
    rect rgb(240, 240, 240)
        Note right of C: Run Task (e.g., run_tulu3_test)
        C->>S: POST /api/v1/train/forward_backward
        S->>R: Execute FSDP/vLLM Tasks
        R-->>S: Return Gradients/Loss
        S-->>C: 200 OK
    end

    C->>S: POST /api/v1/shutdown
    S->>R: ray.shutdown()
    S-->>C: 200 OK
    Note over S: Process Exit
```
Sources: [verl_tinker/client_examples/tasks/utils.py:35-76](), [verl_tinker/client_examples/run_single_test.py:54-70]()

## Implementation Detail: Direct SFT vs. Cookbook

The client examples support two modes of interaction:
1.  **Cookbook Wrapper**: High-level recipes like `run_tulu3_test` that use the `tinker_cookbook.supervised.train` abstraction [verl_tinker/client_examples/tasks/sft/tulu3.py:38]().
2.  **Direct API Access**: Lower-level implementations like `run_no_robot_direct_sft_test` that manually call `forward_backward_async` and `optim_step_async` on the `ServiceClient` [verl_tinker/client_examples/tasks/sft/no_robots.py:85-113]().

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SFT_Task["SFT Training Task"]
        RL_Task["RL Math Task"]
        Client_CLI["Test Runner CLI"]
        Server_Config["Server YAML Config"]
    end

    subgraph "Code Entity Space"
        Tulu3["tasks.sft.tulu3.run_tulu3_test"]
        GSM8K["tasks.math_rl.gsm8k.run_math_rl_gsm8k_test"]
        SingleTest["run_single_test.py"]
        QuickStart["configs/quick_start/actor_rollout.yaml"]
        Healthz["tasks.utils.wait_for_healthz_ready"]
        Shutdown["tasks.utils.shutdown_server"]
    end

    SFT_Task --> Tulu3
    RL_Task --> GSM8K
    Client_CLI --> SingleTest
    Server_Config --> QuickStart
    SingleTest --> Healthz
    SingleTest --> Shutdown
```
Sources: [verl_tinker/client_examples/run_single_test.py:6-30](), [verl_tinker/client_examples/tasks/sft/tulu3.py:10](), [verl_tinker/client_examples/tasks/sft/no_robots.py:56](), [verl_tinker/configs/quick_start/actor_rollout.yaml:1-12]()

---

# Page: Dynamo Rollout Backend

# Dynamo Rollout Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dynamo/README.md](dynamo/README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/register.py](dynamo/register.py)

</details>



The Dynamo Rollout Backend is a high-performance, community-contributed integration for NVIDIA Dynamo within the `verl` framework. It provides a first-class asynchronous rollout backend alongside `vllm`, `sglang`, and `trtllm`, specifically optimized for disaggregated frontend/worker topologies and KV-cache-aware routing.

## Overview

Dynamo operates as a logical rollout endpoint through a master `dynamo.frontend`. Unlike the standard `vllm` backend which relies on `verl`'s `GlobalRequestLoadBalancer`, Dynamo manages its own internal request routing via a specialized KV router. This architecture is designed to significantly improve prefix-cache hit rates during RL rollout steps.

### System Architecture

The integration utilizes a single Ray actor per node, the `DynamoHttpServer`, which manages the Dynamo stack as subprocesses. Notably, this actor does not reserve its own GPUs; instead, it forwards `CUDA_VISIBLE_DEVICES` to `dynamo.vllm` shards, which share GPUs with the colocated trainer workers via CUDA-IPC.

**Dynamo Component Interaction**
```mermaid
graph TD
    subgraph "verl Trainer Node"
        [Trainer_Rank_N] -- "HTTP chat/completions" --> [ServerAdapter]
        [Trainer_Rank_N] -- "Control RPC (ZMQ)" --> [DynamoHttpServer]
    end

    subgraph "Dynamo Stack (Subprocesses)"
        [ServerAdapter] -- "HTTP" --> [Dynamo_Frontend]
        [Dynamo_Frontend] -- "KV-aware Routing" --> [Dynamo_vLLM_Workers]
        [DynamoHttpServer] -- "Watchdog/Lifecycle" --> [Dynamo_Frontend]
        [DynamoHttpServer] -- "Watchdog/Lifecycle" --> [Dynamo_vLLM_Workers]
        [Service_Discovery] -- "etcd/NATS" --> [Dynamo_Frontend]
        [Service_Discovery] -- "etcd/NATS" --> [Dynamo_vLLM_Workers]
    end

    [Dynamo_vLLM_Workers] -- "CUDA IPC / ZMQ Weights" --> [Trainer_Rank_N]
```
Sources: `[dynamo/README.md:24-39]()`, `[dynamo/dynamo_async_server.py:31-31]()`

### Key Components

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `DynamoHttpServer` | `[dynamo/dynamo_async_server.py:31-31]()` | Ray actor (1 per node) that spawns and monitors the Dynamo stack. |
| `ServerAdapter` | `[dynamo/dynamo_rollout.py:53-53]()` | Per-rank client facilitating generation and weight sync control. |
| `DynamoLLMServerManager` | `[dynamo/dynamo_agent_loop.py:107-107]()` | Manages the shared worker pool and bypasses standard load balancing. |
| `DynamoThunderAgentReplica` | `[dynamo/dynamo_thunderagent.py:114-114]()` | Extension providing program-aware routing and session management. |
| `_ROLLOUT_REGISTRY` | `[dynamo/register.py:7-18]()` | Entry point for registering "dynamo" as a valid rollout backend. |

Sources: `[dynamo/README.md:47-57]()`, `[dynamo/register.py:1-39]()`

## Architecture and Components
The Dynamo backend utilizes a hybrid engine mode where `verl`'s `AgentLoop` execution model is maintained while the rollout server is replaced by a Dynamo deployment. Communication is split between HTTP for generation requests and ZMQ for control operations (e.g., `update_weights`, `sleep`, `wake`).

For details, see [Architecture and Components](#11.1).

## ThunderAgent and KV-Aware Routing
ThunderAgent is a specialized extension that introduces program-aware scheduling. It uses a `program_scope` context manager to bind multiple turns of an agent loop to a single Dynamo session. This enables the KV-aware router to optimize cache locality across turns, resulting in significant performance gains (up to 2.40x speedup at high concurrency).

**Request Routing Flow**
```mermaid
sequenceDiagram
    participant AL as DynamoAgentLoopWorker
    participant DM as DynamoServerManager
    participant DF as Dynamo_Frontend
    participant KV as KV_Aware_Router
    participant W as Dynamo_vLLM_Worker

    AL->>DM: program_scope(session_id)
    DM->>DF: generate(prompt_ids, session_id)
    DF->>KV: Route by Session/Prefix
    KV->>W: Assign to Worker with KV-Cache
    W-->>AL: TokenOutput
```
Sources: `[dynamo/dynamo_agent_loop.py:59-104]()`, `[dynamo/dynamo_thunderagent.py:158-166]()`

For details, see [ThunderAgent and KV-Aware Routing](#11.2).

## Configuration and Deployment
Configuration is handled via Hydra, primarily through `dynamo_trainer.yaml`. Users enable the backend by setting `actor_rollout_ref.rollout.name=dynamo`. Advanced settings like `router_mode`, `kv_offload_backend` (Mooncake/FlexKV), and `frontend_http_port` are defined under `engine_kwargs.dynamo`.

For details, see [Configuration and Deployment](#11.3).

## Performance Benchmarks
The Dynamo backend is designed for high-concurrency RL training. Internal benchmarks demonstrate a throughput increase as concurrency grows, leveraging disaggregated KV-cache management.

| Metric | vLLM (Native) | Dynamo (KV-Aware) | Speedup |
| :--- | :--- | :--- | :--- |
| Throughput (Concurrency 512) | 1.0x | 2.40x | 2.40x |

Sources: `[dynamo/README.md:11-14]()`, `[dynamo/assets/thunderagent_speedup.png:1-1]()`

---

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamo/README.md](dynamo/README.md)
- [dynamo/__init__.py](dynamo/__init__.py)
- [dynamo/_dynamo_vllm_with_control.py](dynamo/_dynamo_vllm_with_control.py)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_async_server.py](dynamo/dynamo_async_server.py)
- [dynamo/dynamo_rollout.py](dynamo/dynamo_rollout.py)
- [dynamo/dynamo_worker_extension.py](dynamo/dynamo_worker_extension.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/metrics_sidecar.py](dynamo/metrics_sidecar.py)
- [dynamo/register.py](dynamo/register.py)

</details>



The Dynamo rollout backend is a high-performance, asynchronous inference integration for the `verl` framework. It replaces the default rollout mechanisms with [NVIDIA Dynamo](https://github.com/ai-dynamo/dynamo), enabling features like KV-cache-aware routing, disaggregated frontend/worker topologies, and specialized KV-cache offloading (e.g., Mooncake, FlexKV).

## System Architecture

The Dynamo backend operates in a **hybrid engine mode** where the training workers (FSDP/Megatron) and the inference workers (`dynamo.vllm`) are colocated on the same physical GPUs to minimize weight transfer overhead via CUDA IPC.

### Core Entities and Data Flow

The following diagram illustrates the relationship between `verl` trainer components and the Dynamo infrastructure:

**Diagram: Dynamo Rollout Infrastructure**
```mermaid
graph TD
    subgraph "Ray Node (Node 0 - Master)"
        [DynamoHttpServer_Actor] --> |"Supervises"| [etcd_Process]
        [DynamoHttpServer_Actor] --> |"Supervises"| [nats-server_Process]
        [DynamoHttpServer_Actor] --> |"Supervises"| [dynamo.frontend_Process]
        [DynamoHttpServer_Actor] --> |"Supervises"| [dynamo.vllm_Workers]
        
        [ServerAdapter_Rank0] --> |"Control RPC (ZMQ)"| [DynamoHttpServer_Actor]
        [ServerAdapter_Rank0] --> |"HTTP Chat/Completions"| [dynamo.frontend_Process]
    end

    subgraph "Ray Node (Node N - Slave)"
        [DynamoHttpServer_Actor_N] --> |"Supervises"| [dynamo.vllm_Workers_N]
        [dynamo.vllm_Workers_N] -.-> |"Service Discovery"| [etcd_Process]
    end

    [verl.trainer.main_ppo] --> [DynamoLLMServerManager]
    [DynamoLLMServerManager] --> [DynamoHttpServer_Actor]
```
**Sources:** [dynamo/README.md:24-39](), [dynamo/dynamo_async_server.py:107-121]()

## Key Components

### 1. DynamoHttpServer
Defined in `dynamo_async_server.py`, this is a Ray actor that acts as a node-level supervisor. It does not reserve GPUs itself; instead, it forwards `CUDA_VISIBLE_DEVICES` to its managed subprocesses.
*   **Responsibilities:** Spawns and watchdogs `etcd`, `nats-server`, `dynamo.vllm` workers, and the `dynamo.frontend` [dynamo/dynamo_async_server.py:107-121]().
*   **Service Discovery:** Uses `etcd` and `NATS` to coordinate the distributed inference stack [dynamo/README.md:35-35]().

### 2. DynamoLLMServerManager
This class extends `LLMServerManager` to handle the specific lifecycle of a Dynamo deployment.
*   **Initialization:** Instead of launching standard vLLM actors, it initializes the `DynamoThunderAgentReplica` which in turn creates the `DynamoHttpServer` actors across the cluster [dynamo/dynamo_agent_loop.py:110-127]().
*   **Routing:** Unlike standard verl load balancers, it directs all traffic to the single logical `dynamo.frontend` address, as Dynamo handles internal worker routing [dynamo/dynamo_agent_loop.py:135-144]().

### 3. ServerAdapter
The `ServerAdapter` is a per-rank client that resides within the trainer process.
*   **HTTP Path:** Inherits from the vLLM adapter to send completion requests to the Dynamo frontend [dynamo/dynamo_rollout.py:34-40]().
*   **Control Path:** Directs lifecycle commands (`sleep`, `wake_up`, `update_weights`) to the shared `DynamoHttpServer` actor on its local node [dynamo/dynamo_rollout.py:70-87]().

### 4. ZMQ Control RPCs and Sidecar
Because `dynamo.vllm` runs as a subprocess, `verl` cannot call methods on the engine directly.
*   **`_dynamo_vllm_with_control.py`**: A wrapper that patches the engine to start a ZMQ REP listener. This listener bridges `collective_rpc` calls from the trainer into the running `AsyncLLM` instance [dynamo/_dynamo_vllm_with_control.py:14-38]().
*   **Weight Synchronization**: The `update_weights` call triggers an `update_weights_from_ipc` RPC via ZMQ, which then uses `BucketedWeightSender` to push parameters over a dedicated IPC socket [dynamo/dynamo_rollout.py:103-138]().

## Code Entity Mapping

The following table and diagram map logical system roles to specific classes and files in the repository.

| System Role | Code Entity | File Path |
| :--- | :--- | :--- |
| **Rollout Entry Point** | `DynamoThunderAgentReplica` | [dynamo/dynamo_thunderagent.py]() |
| **Node Supervisor** | `DynamoHttpServer` | [dynamo/dynamo_async_server.py:107]() |
| **Trainer-side Client** | `ServerAdapter` | [dynamo/dynamo_rollout.py:34]() |
| **Subprocess Sidecar** | `_handle_request` | [dynamo/_dynamo_vllm_with_control.py:110]() |
| **Worker Extension** | `vLLMDynamoColocateWorkerExtension` | [dynamo/dynamo_worker_extension.py:39]() |

**Diagram: Code Entity Interaction**
```mermaid
sequenceDiagram
    participant T as verl.trainer.main_ppo
    participant SM as DynamoLLMServerManager
    participant SA as ServerAdapter
    participant DHS as DynamoHttpServer (Ray Actor)
    participant SC as ZMQ Sidecar (Subprocess)

    T->>SM: _initialize_llm_servers()
    SM->>DHS: launch_server()
    DHS->>SC: spawn dynamo.vllm + sidecar
    
    Note over T, SC: Training Loop Starts
    
    SA->>DHS: collective_rpc("update_weights_from_ipc")
    DHS->>SC: ZMQ Request {"kind": "collective_rpc", "method": "update_weights_from_ipc"}
    SC->>SC: vLLMColocateWorkerExtension.update_weights_from_ipc()
```
**Sources:** [dynamo/dynamo_agent_loop.py:107-146](), [dynamo/dynamo_rollout.py:91-101](), [dynamo/_dynamo_vllm_with_control.py:123-133]()

## Hybrid Engine Mode and Colocation

In this mode, the `dynamo.vllm` workers must agree with the trainer on the CUDA IPC socket paths.
*   **`VERL_DYNAMO_RANK_OFFSET`**: This environment variable is passed to each `dynamo.vllm` shard by the `DynamoHttpServer` to ensure that the worker's local rank correctly maps to the node-global rank used by the trainer [dynamo/dynamo_worker_extension.py:22-28]().
*   **`vLLMDynamoColocateWorkerExtension`**: Overrides `_get_zmq_handle` to use the node-global rank, allowing the `BucketedWeightSender` and `BucketedWeightReceiver` to rendezvous at the correct `/tmp/rl-colocate-zmq-...` socket [dynamo/dynamo_worker_extension.py:39-52]().

## Configuration

The backend is activated by setting `actor_rollout_ref.rollout.name=dynamo` in the Hydra configuration. Specific engine settings are nested under `engine_kwargs.dynamo`.

| Key | Description |
| :--- | :--- |
| `router_mode` | Request routing policy (e.g., `kv` for cache-aware, `round-robin`) [dynamo/README.md:77-77](). |
| `thunderagent.enabled` | Enables the ThunderAgent program-aware scheduling [dynamo/config/dynamo_trainer.yaml:30-31](). |
| `free_engine_on_train` | If true, puts the inference engine to sleep during the training phase to save resources [dynamo/README.md:85-85](). |

**Sources:** [dynamo/config/dynamo_trainer.yaml:22-32](), [dynamo/README.md:75-85]()

---

# Page: ThunderAgent and KV-Aware Routing

# ThunderAgent and KV-Aware Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [dynamo/tests/test_dynamo_thunderagent.py](dynamo/tests/test_dynamo_thunderagent.py)
- [dynamo/tests/test_thunderagent.py](dynamo/tests/test_thunderagent.py)
- [dynamo/thunderagent.py](dynamo/thunderagent.py)

</details>



ThunderAgent is a high-performance extension for the NVIDIA Dynamo rollout backend designed to optimize multi-turn agentic workflows. By introducing program-aware scheduling and KV-aware routing, it enables efficient prefix caching across multiple generation steps, resulting in significant throughput improvements for agentic RL training.

### Purpose and Scope
The primary goal of ThunderAgent is to minimize redundant KV-cache computation during multi-turn rollouts. In standard LLM serving, subsequent turns in a conversation often recompute the entire history. ThunderAgent tracks the "program" (trajectory) context and ensures that requests belonging to the same session are routed to the same backend replica where their KV cache resides.

## Architecture and Data Flow

ThunderAgent operates as an orchestration layer between the `DynamoServerManager` (client-side) and the `DynamoHttpServer` (server-side). It manages the lifecycle of "programs"—sequences of related LLM calls—and ensures state consistency across distributed replicas.

### Component Relationship Diagram
The following diagram illustrates how the natural language concept of a "Multi-turn Session" maps to specific code entities within the `dynamo` recipe.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Trajectory"]
        B["Multi-turn Context"]
        C["Session Cleanup"]
    end

    subgraph "Code Entity Space (dynamo/)"
        A1["program_scope()"]
        A2["ProgramScope class"]
        B1["X-Dynamo-Session-ID (Header)"]
        B2["_REQUEST_PROGRAM (ContextVar)"]
        C1["finalize_program()"]
        C2["Finalize Callable"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
```
Sources: [dynamo/thunderagent.py:27-33](), [dynamo/dynamo_thunderagent.py:35-38](), [dynamo/dynamo_thunderagent.py:158-166]()

### Program-Aware Scheduling
ThunderAgent uses a `program_scope` context manager to wrap agent loops. This scope binds a unique `session_id` to the current asynchronous task using `ContextVar` [dynamo/thunderagent.py:71-82]().

1.  **Session Binding**: When `program_scope` is entered, a `ProgramScope` object is initialized [dynamo/thunderagent.py:81]().
2.  **Request Tracking**: The `request()` async context manager tracks in-flight requests within the session, preventing the scope from closing until all active generations complete [dynamo/thunderagent.py:41-54]().
3.  **Deterministic Finalization**: Upon exiting the scope (via success, failure, or cancellation), the system drains admitted requests and executes a `finalize` callback exactly once to release backend resources [dynamo/thunderagent.py:58-68]().

## KV-Aware Router Implementation

The `DynamoThunderAgentHttpServer` extends the base `DynamoHttpServer` to support program-aware routing [dynamo/dynamo_thunderagent.py:42-43]().

### Request Lifecycle and Headers
When a request is initiated within a `program_scope`, the client attaches specific metadata to the HTTP headers which the router uses to make scheduling decisions.

| Header | Role | Source |
| :--- | :--- | :--- |
| `X-Dynamo-Session-ID` | Unique identifier for the agent trajectory. | [dynamo/dynamo_thunderagent.py:163]() |
| `X-Dynamo-Session-Final` | Flag indicating the last turn of the session. | [dynamo/dynamo_thunderagent.py:165]() |
| `X-Request-Id` | Unique identifier for the individual generation call. | [dynamo/dynamo_thunderagent.py:159]() |

### Implementation Logic
The router logic is encapsulated in the `dynamo.thunderagent_router` module (launched via subprocess) [dynamo/dynamo_thunderagent.py:80-81](). It maintains a mapping of `session_id` to specific vLLM replicas.

**Diagram: Request Routing Flow**
```mermaid
sequenceDiagram
    participant C as DynamoServerManager
    participant R as ThunderAgent Router
    participant V as vLLM Replica (Worker)

    Note over C: Entered program_scope("session-123")
    C->>R: POST /generate (Header: X-Dynamo-Session-ID=session-123)
    R->>R: Lookup session-123
    Note right of R: First request: Round-robin assign to Replica 1
    R->>V: Forward Request to Replica 1
    V-->>R: Response (KV-cache stored)
    R-->>C: Response

    Note over C: Next Turn in same scope
    C->>R: POST /generate (Header: X-Dynamo-Session-ID=session-123)
    R->>V: Route to Replica 1 (KV-Aware)
    V-->>C: Fast Response (KV-cache hit)

    Note over C: Exit program_scope
    C->>R: finalize_program("session-123")
    R->>V: Evict KV-cache for session-123
```
Sources: [dynamo/dynamo_thunderagent.py:49-50](), [dynamo/dynamo_thunderagent.py:76-92](), [dynamo/thunderagent.py:58-68]()

## Session Management

The `ProgramScope` class [dynamo/thunderagent.py:27-69]() is the core entity managing the session state.

*   **Concurrency Control**: It uses an internal counter `_inflight` and an `asyncio.Event` named `_idle` to ensure that a session is not finalized while requests are still being processed [dynamo/thunderagent.py:35-37]().
*   **Idempotent Closure**: The `close()` method uses an `asyncio.Lock` (`_finalize_lock`) to ensure that even if multiple tasks attempt to close the scope, the backend finalization happens only once [dynamo/thunderagent.py:62-68]().
*   **Cancellation Safety**: The `program_scope` utility uses `asyncio.shield()` to protect the finalization process from being interrupted by task cancellation, ensuring that backend KV caches are always cleaned up [dynamo/thunderagent.py:88-93]().

## Performance Benchmarks

ThunderAgent demonstrates significant scalability and throughput gains, particularly at high concurrency levels where KV cache recomputation becomes the primary bottleneck.

### Throughput and Speedup
At a concurrency of 512, ThunderAgent achieves a **2.40x speedup** compared to standard routing mechanisms.

| Concurrency | Speedup (vs Base) | Throughput Improvement |
| :--- | :--- | :--- |
| 128 | ~1.5x | Moderate |
| 256 | ~1.9x | High |
| 512 | 2.40x | Maximum |

### Visualizations
The following assets (provided in the repository) document the performance characteristics:
*   **Speedup Curve**: `dynamo/assets/thunderagent_speedup.png` shows the linear-to-superlinear scaling as concurrency increases.
*   **Rollout Throughput**: `dynamo/assets/thunderagent_rollout_throughput.png` compares tokens/sec across different routing strategies.
*   **KV-Aware Interval**: `dynamo/assets/kv_aware_router_interval100.png` visualizes the cache hit rates over time.

Sources: [dynamo/assets/thunderagent_speedup.png](), [dynamo/assets/thunderagent_rollout_throughput.png](), [dynamo/assets/kv_aware_router_interval100.png]()

## Configuration

ThunderAgent is configured via the `dynamo` section of the rollout engine arguments.

```yaml
rollout:
  engine_kwargs:
    dynamo:
      thunderagent:
        enabled: true
        router_block_size: 16
        extra_args: ["--router-reset-states"]
```

*   **`enabled`**: Activates the ThunderAgent subprocess and program-aware headers [dynamo/dynamo_thunderagent.py:58-62]().
*   **`router_block_size`**: Must match the vLLM `--block-size` to ensure KV cache alignment [dynamo/dynamo_thunderagent.py:108-121]().
*   **`extra_args`**: Allows passing additional flags to the `thunderagent_router` process [dynamo/dynamo_thunderagent.py:70-74]().

Sources: [dynamo/dynamo_thunderagent.py:52-75](), [dynamo/dynamo_thunderagent.py:108-121]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamo/README.md](dynamo/README.md)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/register.py](dynamo/register.py)
- [dynamo/run_uniagent_variant.sh](dynamo/run_uniagent_variant.sh)
- [dynamo/smoke_dynamo_v1.sh](dynamo/smoke_dynamo_v1.sh)
- [dynamo/train_30b_rl_dynamo_kv_metrics.sh](dynamo/train_30b_rl_dynamo_kv_metrics.sh)

</details>



This page documents the configuration, deployment, and operational infrastructure for the NVIDIA Dynamo rollout backend within the `verl-recipe` repository. It covers the Hydra-based configuration system, the registration mechanism for external modules, execution scripts for various training variants, and the telemetry/synchronization sidecars that support distributed RL workflows.

### Overview of Deployment Architecture

The Dynamo backend is deployed as a collection of supervised subprocesses managed by a node-local Ray actor. The deployment follows a hybrid engine model where the trainer and the inference engine (vLLM via Dynamo) share the same physical GPUs using CUDA IPC for weight synchronization.

#### System Deployment Diagram

```mermaid
graph TD
    subgraph "Node N"
        A["verl Trainer (Ray Worker)"] -- "ZMQ Control / CUDA IPC" --> B["DynamoHttpServer (Ray Actor)"]
        B -- "Supervises" --> C["dynamo.frontend (Subprocess)"]
        B -- "Supervises" --> D["dynamo.vllm Worker (Subprocess)"]
        B -- "Supervises" --> E["ZMQ Control Sidecar"]
        B -- "Supervises" --> F["Metrics Sidecar"]
        C -- "KV-Aware Routing" --> D
        E -- "Weight Update" --> D
    end
    
    subgraph "Global Infrastructure"
        G["etcd / NATS"] -- "Service Discovery" --> C
        G -- "Service Discovery" --> D
    end

    style A stroke-dasharray: 5 5
```
**Sources:** `dynamo/README.md:24-39`[], `dynamo/dynamo_async_server.py`[]

---

### Configuration System

The Dynamo backend utilizes Hydra for hierarchical configuration management. It extends the base `ppo_trainer` configuration while injecting Dynamo-specific parameters under the `actor_rollout_ref.rollout` namespace.

#### dynamo_trainer.yaml
The primary configuration file `dynamo/config/dynamo_trainer.yaml` sets the default rollout name to `dynamo` and mode to `async`.

| Key | Path | Description |
|:---|:---|:---|
| `name` | `actor_rollout_ref.rollout.name` | Set to `dynamo` to trigger the recipe-side registry `[dynamo/config/dynamo_trainer.yaml:24]()`. |
| `mode` | `actor_rollout_ref.rollout.mode` | Set to `async` as Dynamo only supports asynchronous server adapters `[dynamo/config/dynamo_trainer.yaml:25]()`. |
| `agent_loop_manager_class` | `actor_rollout_ref.rollout.agent.agent_loop_manager_class` | Points to `recipe.dynamo.dynamo_agent_loop.DynamoAgentLoopManager` `[dynamo/config/dynamo_trainer.yaml:27]()`. |

#### Engine Keywords (`engine_kwargs.dynamo`)
Specific Dynamo behaviors are controlled via `engine_kwargs.dynamo`:
*   **ThunderAgent:** `enabled: true` activates program-aware scheduling `[dynamo/config/dynamo_trainer.yaml:31]()`.
*   **Router Mode:** Options include `kv` (KV-cache-aware), `round-robin`, `random`, and `least-loaded` `[dynamo/README.md:77]()`.
*   **Resource Management:** `free_engine_on_train: true` allows the engine to enter a sleep state during the training phase to maximize GPU resources for the actor `[dynamo/README.md:85]()`.

**Sources:** `dynamo/config/dynamo_trainer.yaml:1-43`[], `dynamo/README.md:70-91`[]

---

### Module Registration

The `register.py` module is the entry point for verl's external module loading system. It populates the framework's internal registries so that the `dynamo` string in the configuration resolves to the recipe's classes.

#### Code Entity Mapping

```mermaid
graph LR
    subgraph "verl Framework Space"
        R1["_ROLLOUT_REGISTRY"]
        R2["RolloutReplicaRegistry"]
        R3["LLMServerManager"]
    end

    subgraph "verl-recipe Code Space"
        C1["recipe.dynamo.dynamo_rollout.ServerAdapter"]
        C2["recipe.dynamo.dynamo_thunderagent.DynamoThunderAgentReplica"]
        C3["recipe.dynamo.dynamo_agent_loop.DynamoLLMServerManager"]
    end

    C1 -- "Registered as ('dynamo', 'async')" --> R1
    C2 -- "Registered as 'dynamo'" --> R2
    C3 -- "Monkey-patches" --> R3
```

**Key Registration Steps:**
1.  **Replica Registration:** `RolloutReplicaRegistry.register("dynamo", _load_dynamo)` maps the backend to the `DynamoThunderAgentReplica` `[dynamo/register.py:17]()`.
2.  **Adapter Registration:** `_ROLLOUT_REGISTRY[("dynamo", "async")]` points to the `ServerAdapter` for HTTP-based generation `[dynamo/register.py:18]()`.
3.  **Manager Patching:** `_patch_dynamo_llm_server_manager()` overrides the default `LLMServerManager` with `DynamoLLMServerManager` to ensure the trainer communicates with the shared Dynamo frontend instead of individual replicas `[dynamo/register.py:21-39]()`.

**Sources:** `dynamo/register.py:1-40`[]

---

### Deployment and Run Scripts

The repository provides several shell scripts to deploy Dynamo across different scales and task types.

#### Training Entry Point
The `main_dynamo.py` script serves as the specialized entry point. It uses the `dynamo_trainer` Hydra config and invokes `run_ppo` with a `TaskRunner` compatible with the Dynamo execution model `[dynamo/main_dynamo.py:33-40]()`.

#### Execution Variants
1.  **Smoke Test (`smoke_dynamo_v1.sh`):** A single-GPU validation-only script used to verify the Dynamo rollout path. It sets `trainer.val_only=True` and `actor_rollout_ref.rollout.name=dynamo` `[dynamo/smoke_dynamo_v1.sh:20-51]()`.
2.  **UniAgent Variant (`run_uniagent_variant.sh`):** A multi-node script supporting `global` (standard vLLM), `dynamo`, and `ta` (ThunderAgent) variants. It exports `VERL_USE_EXTERNAL_MODULES=recipe.dynamo.register` to enable the backend `[dynamo/run_uniagent_variant.sh:35-49]()`.
3.  **Metrics-Enabled Training (`train_30b_rl_dynamo_kv_metrics.sh`):** A 30B model training script that deploys a metrics sidecar alongside the trainer `[dynamo/train_30b_rl_dynamo_kv_metrics.sh:28-34]()`.

**Sources:** `dynamo/main_dynamo.py:1-44`[], `dynamo/run_uniagent_variant.sh:1-104`[], `dynamo/smoke_dynamo_v1.sh:1-54`[]

---

### Sidecar Infrastructure

Dynamo deployment relies on two critical sidecar processes to manage telemetry and control signals.

#### Weight Synchronization via ZMQ Control
Because Dynamo runs as a supervised subprocess, it cannot directly access the Ray actor's memory for weight updates. The `_dynamo_vllm_with_control.py` module implements a ZMQ-based control sidecar.
*   **Role:** Bridges verl's `collective_rpc` (used for weight updates and sleep/wake signals) into the `dynamo.vllm` subprocess `[dynamo/README.md:56]()`.
*   **Data Flow:** The trainer sends a `update_weights` signal -> `DynamoHttpServer` receives via Ray -> Signal forwarded via ZMQ to the `dynamo.vllm` worker.

#### Metrics Sidecar
The `metrics_sidecar.py` script is used for monitoring KV-cache performance and system status.
*   **Implementation:** It scrapes endpoints defined in `.endpoints` files and aggregates them into a `.jsonl` file for analysis `[dynamo/train_30b_rl_dynamo_kv_metrics.sh:28-32]()`.
*   **Configuration:** Enabled via `++actor_rollout_ref.rollout.engine_kwargs.dynamo.enable_worker_system_metrics=true` `[dynamo/train_30b_rl_dynamo_kv_metrics.sh:86]()`.

**Sources:** `dynamo/README.md:52-57`[], `dynamo/train_30b_rl_dynamo_kv_metrics.sh:24-34`[]

---

# Page: Quantization-Aware Training (QAT)

# Quantization-Aware Training (QAT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_megatron_trainer.yaml](qat/config/dapo_qat_megatron_trainer.yaml)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/config/nvfp4_w4a16_megatron.json](qat/config/nvfp4_w4a16_megatron.json)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)
- [qat/run_qwen3_30b_w4a16_megatron.sh](qat/run_qwen3_30b_w4a16_megatron.sh)
- [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh](qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh)

</details>



Quantization-Aware Training (QAT) in the `verl-recipe` repository provides a specialized workflow for training Large Language Models (LLMs) to be resilient to **NVFP4** (4-bit floating point) precision. By simulating quantization noise during the training process, the framework enables significant memory savings and high-performance inference via vLLM without the catastrophic KL divergence explosion typically seen in post-training quantization (PTQ) for reinforcement learning.

### Purpose and Scope
The QAT module is designed to bridge the gap between high-precision training (BF16) and low-precision deployment (NVFP4). It supports two primary distributed training backends: **PyTorch FSDP** and **NVIDIA Megatron-LM**. This page serves as a high-level entry point to the QAT infrastructure, linking to specific implementation details for each backend and the underlying mathematical concepts.

### Implementation Overview
QAT maintains weights in **BF16** precision during the optimization steps but injects "fake quantization" noise during the forward pass. This process involves quantizing weights to FP4 and immediately dequantizing them back to BF16 before the actual linear operation. Gradients are propagated through the non-differentiable quantization step using the **Straight-Through Estimator (STE)**.

#### QAT Lifecycle
The workflow follows a training-to-rollout cycle to ensure consistency between the training objective and the experience gathered by the rollout engine:

1.  **Training (BF16/STE):** The model performs forward passes with fake quantization and updates BF16 weights.
2.  **Packing:** Weights are gathered and packed into the actual NVFP4 hardware format.
3.  **Rollout (NVFP4):** The packed weights are loaded into **vLLM** using specialized kernels (e.g., Marlin) for low-precision inference.

#### QAT Workflow Diagram
"NVFP4 Training to Rollout Flow"
```mermaid
graph LR
    subgraph "Training Phase (Actor)"
        A["BF16 Weights"] --> B["FakeQuant Layer"]
        B --> C["Forward Pass (Quantized Noise)"]
        C --> D["Loss Computation"]
        D --> E["Backward Pass (STE)"]
        E --> A
    end

    subgraph "Transition"
        A -- "Gather & Pack" --> F["NVFP4 Compressed Weights"]
    end

    subgraph "Rollout Phase (vLLM)"
        F --> G["vLLM Engine"]
        G --> H["NVFP4 Inference"]
        H -- "Experience" --> D
    end
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```
Sources: [qat/README.md:158-171](), [qat/README.md:7-9]()

### Supported Precision Modes
The recipe currently focuses on **W4A16** (4-bit weight, 16-bit activation) quantization, which provides a balance between memory efficiency and numerical stability. 

| Mode | Weight Precision | Activation Precision | Hardware Target |
| :--- | :--- | :--- | :--- |
| **W4A16** | NVFP4 (4-bit) | BF16 (16-bit) | NVIDIA Blackwell / Hopper |
| **W4A4** | NVFP4 (4-bit) | NVFP4 (4-bit) | Experimental |

Sources: [qat/config/dapo_qat_trainer.yaml:4-6](), [qat/README.md:57-58]()

### Backend Integration
The `verl-recipe` QAT implementation is split into two distinct backends to support different scaling requirements.

#### FSDP Backend
The FSDP implementation utilizes custom `QATLinear` layers and Triton-based kernels. It uses the `compressed-tensors` format for weight packing before sending models to vLLM.
*   **Key Feature:** Support for `ignore_patterns` using regex to exclude sensitive layers (like `lm_head` or `embed_tokens`) from quantization.
*   **For details, see [FSDP QAT Backend](#12.2).**

#### Megatron Backend
The Megatron implementation integrates with **NVIDIA ModelOpt**. It is designed for extreme scale, supporting models up to 235B+ parameters.
*   **Key Feature:** Uses `fnmatch` glob patterns for layer exclusion and integrates with the `Megatron-Bridge`.
*   **For details, see [Megatron QAT Backend](#12.3).**

### Configuration and Usage
QAT is enabled via Hydra configurations under the `actor_rollout_ref.actor` block. Both backends share a similar configuration structure for ease of use.

"QAT Code Entity Mapping"
```mermaid
classDiagram
    class ActorConfig {
        +fsdp_config
        +megatron
    }
    class QATConfig {
        +bool enable
        +str mode
        +int group_size
        +list ignore_patterns
        +str quantization_config_path
    }
    ActorConfig *-- QATConfig : "contained in fsdp_config.qat or megatron.qat"
    
    class QATLinear {
        <<verl.utils.qat>>
        +forward(input)
    }
    
    class ModelOptIntegration {
        <<verl.utils.modelopt>>
        +apply_qat(model)
    }
```
Sources: [qat/config/dapo_qat_trainer.yaml:50-70](), [qat/config/dapo_qat_megatron_trainer.yaml:49-67](), [qat/README.md:173-178]()

#### Basic Configuration Example
To enable QAT in a training run, the following parameters are typically overridden in the run script:
```bash
python3 -m recipe.dapo.main_dapo \
    --config-path recipe/qat/config \
    --config-name dapo_qat_trainer \
    actor_rollout_ref.actor.fsdp_config.qat.enable=True \
    actor_rollout_ref.actor.fsdp_config.qat.mode="w4a16" \
    actor_rollout_ref.actor.fsdp_config.qat.quantization_config_path="recipe/qat/config/nvfp4_w4a16.json"
```
Sources: [qat/run_qwen3_30b_w4a16.sh:133-135](), [qat/config/dapo_qat_megatron_trainer.yaml:8-12]()

### Child Pages
For deeper technical dives, refer to the following sub-pages:
*   **[QAT Concepts and Lifecycle](#12.1):** Detailed explanation of NVFP4 math, STE, and memory savings (up to 70% weight reduction).
*   **[FSDP QAT Backend](#12.2):** Technical details on Triton kernels, `QATLinear` implementation, and FSDP-specific rollout correction.
*   **[Megatron QAT Backend](#12.3):** Guide to NVIDIA ModelOpt integration and scaling QAT for massive models.

---

# Page: QAT Concepts and Lifecycle

# QAT Concepts and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/config/nvfp4_w4a16.json](qat/config/nvfp4_w4a16.json)
- [qat/config/nvfp4_w4a4.json](qat/config/nvfp4_w4a4.json)
- [qat/img/image1.png](qat/img/image1.png)
- [qat/img/image2.png](qat/img/image2.png)
- [qat/img/image3.png](qat/img/image3.png)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)

</details>



Quantization-Aware Training (QAT) in the `verl-recipe` extension enables high-performance RL training with low-precision inference backends (specifically NVFP4) while maintaining the stability and accuracy of full-precision training. This module bridges the gap between high-precision training (BF16) and efficient rollout inference (W4A16/W4A4) by simulating quantization noise during the training phase.

## Purpose and Scope

The primary objective of the QAT recipe is to enable **NVFP4 W4A16** (4-bit weight, 16-bit activation) or **W4A4** (4-bit weight, 4-bit activation) quantization during RL training [qat/README.md:7-8](). This approach provides significant memory savings—approximately **70% weight reduction** for 30B models—while preventing the KL divergence explosion typically seen when naive post-training quantization is applied to RL rollout models [qat/README.md:158-160, 196-198]().

## QAT Technical Concepts

### Fake Quantization and STE
During the training forward pass, weights are kept in **BF16** but are subjected to **Fake Quantization**. This process involves quantizing the weights to FP4 and immediately dequantizing them back to BF16 [qat/README.md:162-170](). This injects the exact noise the model will encounter during inference.
*   **Straight-Through Estimator (STE):** Since the quantization step is non-differentiable, the gradient is passed through unchanged during the backward pass, allowing the optimizer to update the BF16 weights based on the performance of their quantized counterparts [qat/README.md:160-161]().

### Precision Lifecycle
The QAT lifecycle manages the transition between training and rollout states:

| Phase | Weight Precision | Activation Precision | Mechanism |
| :--- | :--- | :--- | :--- |
| **Training** | BF16 (with noise) | BF16 | Fake Quantization (Weight -> FP4 -> BF16) |
| **Rollout** | NVFP4 (Packed) | BF16 or FP4 | Real Quantization + Marlin/vLLM kernels |

## System Architecture and Data Flow

The following diagram illustrates the lifecycle from a high-level training loop to the specific code entities responsible for quantization.

### QAT Training to Rollout Lifecycle
```mermaid
graph TD
    subgraph "Training Phase (BF16 + Fake Quant)"
        A["main_dapo.py"] --> B["FSDP/Megatron Actor"]
        B --> C["QATLinear / ModelOpt"]
        C --> D["FakeQuant(W)"]
        D --> E["Forward/Backward (STE)"]
    end

    subgraph "Transition"
        E --> F["Weight Packing"]
        F --> G["compressed-tensors / modelopt"]
    end

    subgraph "Rollout Phase (NVFP4)"
        G --> H["vLLM Rollout Worker"]
        H --> I["NVFP4 Marlin Kernel"]
        I --> J["Low-Precision Inference"]
    end

    style D stroke-dasharray: 5 5
```
**Sources:** [qat/README.md:162-170](), [qat/config/dapo_qat_trainer.yaml:50-70]()

### Code Entity Space: Quantization Components
This diagram maps the functional requirements to the specific implementation backends in `verl-recipe`.

```mermaid
graph LR
    subgraph "verl/utils/qat/"
        FSDP_QAT["Custom QATLinear"]
        Triton_K["Triton Kernels"]
    end

    subgraph "verl/utils/modelopt/"
        MT_QAT["NVIDIA ModelOpt Wrapper"]
    end

    subgraph "vLLM Integration"
        VLLM_CFG["nvfp4_w4a16.json"]
    end

    FSDP_QAT -->|"used by"| FSDP_Backend["FSDP QAT Backend"]
    MT_QAT -->|"used by"| MT_Backend["Megatron QAT Backend"]
    VLLM_CFG -->|"configures"| VLLM_Engine["vLLM Inference"]

    FSDP_Backend -.->|"Rollout IS"| IS["Importance Sampling"]
```
**Sources:** [qat/README.md:173-177](), [qat/run_qwen3_30b_w4a16.sh:104-105]()

## Implementation Details

### Backends
The recipe supports two distinct distributed backends:
1.  **FSDP Backend:** Utilizes a custom `QATLinear` implementation combined with Triton kernels for fake quantization [qat/README.md:175-177]().
2.  **Megatron Backend:** Leverages the **NVIDIA ModelOpt** library for injecting quantization noise and managing weight packing [qat/README.md:175-177]().

### Rollout Correction
To handle the remaining precision gap, the recipe implements **Rollout Correction** parameters in the training scripts [qat/run_qwen3_30b_w4a16.sh:16-20]():
*   **`rollout_is` (Importance Sampling):** Adjusts for the distribution shift between the quantized rollout and the BF16 actor using token-level importance sampling [qat/run_qwen3_30b_w4a16.sh:17]().
*   **`rollout_is_threshold`:** Clips the importance sampling weights to maintain training stability [qat/run_qwen3_30b_w4a16.sh:18]().

### Configuration and Selective Quantization
QAT can be applied selectively using `ignore_patterns`. This is crucial for maintaining accuracy in sensitive layers like the `lm_head` or embedding tokens.

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `qat.enable` | Boolean | Toggles the QAT logic [qat/config/dapo_qat_trainer.yaml:55]() |
| `qat.mode` | String | Defines `w4a16` or `w4a4` precision [qat/config/dapo_qat_trainer.yaml:57]() |
| `ignore_patterns` | List | Regex (FSDP) or Glob (Megatron) to skip layers [qat/README.md:59, 137]() |

**Example FFN-only configuration:**
```yaml
actor_rollout_ref:
  actor:
    fsdp_config:
      qat:
        ignore_patterns:
          - "lm_head"
          - "embed_tokens"
          - "re:.*mlp.gate$"
          - "re:.*self_attn.*" # Skips all attention layers
```
**Sources:** [qat/README.md:89-93](), [qat/run_qwen3_30b_w4a16_FFN_only.sh:136]()

## Performance and Memory
The primary benefit of NVFP4 QAT is the reduction in GPU memory footprint during RL training, where multiple model copies (Actor, Reference, Critic) are typically required.
*   **Memory Savings:** For a 30B model, weight packing results in ~70% reduction in weight memory [qat/README.md:158-160]().
*   **Stability:** Experiments show that without QAT, KL divergence between the actor and the quantized rollout grows uncontrollably. With QAT enabled, KL remains stable and consistent with BF16 baselines [qat/README.md:196-198]().

**Sources:**
*   `qat/README.md`
*   `qat/run_qwen3_30b_w4a16.sh`
*   `qat/run_qwen3_30b_w4a16_FFN_only.sh`
*   `qat/config/dapo_qat_trainer.yaml`
*   `qat/config/nvfp4_w4a16.json`

---

# Page: FSDP QAT Backend

# FSDP QAT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)

</details>



The FSDP QAT Backend provides a robust implementation of **NVFP4 W4A16 Quantization-Aware Training (QAT)** within the `verl-recipe` framework. This backend enables models to learn to tolerate quantization noise during training, effectively closing the precision gap between high-precision training and low-precision vLLM inference [qat/README.md:7-9]().

## Overview and Purpose
The primary goal of the FSDP QAT backend is to prevent KL divergence explosion when transitioning from BF16 training to NVFP4 inference [qat/README.md:160-161](). By injecting fake quantization noise (quantize-dequantize cycle) in the forward pass while maintaining weights in BF16, the model adapts to the specific error characteristics of the NVFP4 format [qat/README.md:160-161]().

### Implementation Highlights
*   **Precision**: W4A16 (4-bit Weights, 16-bit Activations) [qat/README.md:7-7]().
*   **Fake Quantization**: Utilizes custom `QATLinear` layers and specialized Triton kernels for efficiency [qat/README.md:175-177]().
*   **Weight Packing**: Uses the `compressed-tensors` library to pack BF16 weights into real NVFP4 format for vLLM rollout [qat/README.md:176-177]().
*   **Gradients**: Implemented via the **Straight-Through Estimator (STE)** to bypass non-differentiable quantization operations [qat/README.md:160-161]().

---

## Data Flow: Training to Rollout
The FSDP QAT lifecycle ensures that the model used for generation (rollout) matches the quantization noise seen during optimization.

### Training vs. Rollout Mechanism
| Phase | Representation | Logic |
| :--- | :--- | :--- |
| **Training (BF16)** | Master weights in BF16 | Forward pass: `weight` → `FP4` → `BF16`. Backward pass: STE [qat/README.md:163-171](). |
| **Rollout (NVFP4)** | Packed NVFP4 weights | Gather FSDP shards → Pack to NVFP4 → Load into vLLM Marlin kernels [qat/README.md:163-171](). |

### System Entity Mapping
The following diagram illustrates how high-level QAT concepts map to specific code entities and configuration blocks.

**Diagram: QAT Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        "Fake Quantization"["Fake Quantization (STE)"]
        "Weight Packing"["Weight Packing (NVFP4)"]
        "Layer Skipping"["Layer Skipping"]
    end

    subgraph "Code Entity Space"
        "QATLinear"["verl/utils/qat/QATLinear"]
        "TritonKernels"["verl/utils/qat/triton_kernels"]
        "CompTensors"["compressed-tensors (Library)"]
        "IgnorePatterns"["fsdp_config.qat.ignore_patterns"]
    end

    "Fake Quantization" --> "QATLinear"
    "Fake Quantization" --> "TritonKernels"
    "Weight Packing" --> "CompTensors"
    "Layer Skipping" --> "IgnorePatterns"
```
Sources: [qat/README.md:59-60](), [qat/README.md:175-177]().

---

## Configuration
QAT is configured under the `actor_rollout_ref.actor.fsdp_config.qat` block in the Hydra YAML files [qat/README.md:52-53]().

### Key Parameters
| Parameter | Description | Default / Example |
| :--- | :--- | :--- |
| `enable` | Activates the QAT backend | `true` [qat/config/dapo_qat_trainer.yaml:55-55]() |
| `mode` | Quantization precision mode | `"w4a16"` or `"w4a4"` [qat/config/dapo_qat_trainer.yaml:57-57]() |
| `group_size` | Block size for NVFP4 quantization | `16` (required for NVFP4) [qat/config/dapo_qat_trainer.yaml:59-59]() |
| `ignore_patterns` | Regex or substring matches for layers to skip | `["lm_head", "embed_tokens", "re:.*mlp.gate$"]` [qat/config/dapo_qat_trainer.yaml:61-64]() |
| `quantization_config_path` | Path to vLLM-compatible JSON config | `recipe/qat/config/nvfp4_w4a16.json` [qat/config/dapo_qat_trainer.yaml:70-70]() |

### FFN-only Quantization
For improved stability or performance, users can restrict quantization to Feed-Forward Network (FFN) layers by extending the `ignore_patterns`. This is achieved by adding a regex to ignore self-attention modules:
`"re:.*self_attn.*"` [qat/README.md:89-93]().

---

## Rollout Correction (Importance Sampling)
When using quantized rollouts, the `verl-recipe` implementation includes **Rollout Correction** to handle the distribution shift between the actor's BF16 weights and the vLLM's NVFP4 weights [qat/run_qwen3_30b_w4a16.sh:16-20]().

*   **Token-level Importance Sampling (`rollout_is`)**: Adjusts weights based on individual token probabilities [qat/run_qwen3_30b_w4a16.sh:17-17]().
*   **Thresholding**: A `rollout_is_threshold` (e.g., `2.0`) is used to clip extreme importance weights, ensuring training stability [qat/run_qwen3_30b_w4a16.sh:18-18]().

**Diagram: Training and Rollout Interaction**
```mermaid
sequenceDiagram
    participant FSDP_Actor as FSDP Actor (BF16)
    participant Weight_Packer as Weight Packer (compressed-tensors)
    participant vLLM as vLLM Rollout (NVFP4)

    Note over FSDP_Actor: optimizer.step() updates master BF16 weights
    FSDP_Actor->>Weight_Packer: Gather full BF16 params
    Weight_Packer->>Weight_Packer: Pack to NVFP4 format
    Weight_Packer->>vLLM: Load packed weights
    vLLM->>vLLM: Generate responses (Marlin kernels)
    vLLM->>FSDP_Actor: Return responses + log_probs
    Note over FSDP_Actor: Calculate Importance Sampling Correction
```
Sources: [qat/README.md:163-171](), [qat/run_qwen3_30b_w4a16.sh:104-107]().

---

## Experimental Insights
Experiments conducted on B300 hardware demonstrate the necessity of QAT for low-precision RL training [qat/README.md:183-184]():

1.  **KL Divergence Stability**: Without QAT, `rollout_corr/kl` grows rapidly and causes training to crash. With QAT, KL remains stable and consistent with BF16 baselines [qat/README.md:196-197]().
2.  **Performance**: QAT enables ~70% weight reduction for large models (e.g., 30B+) while maintaining convergence properties similar to full-precision training [qat/README.md:160-161]().

Sources:
* `qat/README.md`
* `qat/config/dapo_qat_trainer.yaml`
* `qat/run_qwen3_30b_w4a16.sh`
* `qat/run_qwen3_30b_w4a16_FFN_only.sh`

---

# Page: Megatron QAT Backend

# Megatron QAT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qat/config/dapo_qat_megatron_trainer.yaml](qat/config/dapo_qat_megatron_trainer.yaml)
- [qat/config/nvfp4_w4a16_megatron.json](qat/config/nvfp4_w4a16_megatron.json)
- [qat/run_qwen3_30b_w4a16_megatron.sh](qat/run_qwen3_30b_w4a16_megatron.sh)
- [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh](qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh)

</details>



The Megatron Quantization-Aware Training (QAT) backend provides a scalable infrastructure for training large-scale models (e.g., Qwen3-30B, 235B+ models) using high-precision 4-bit quantization (NVFP4). It leverages **NVIDIA ModelOpt** integration within the Megatron-LM framework to perform fake quantization during the RL training loop, enabling models to maintain accuracy while preparing for efficient 4-bit deployment.

### Architecture and Integration

The Megatron QAT backend is integrated into the `verl` framework as a specialized configuration of the `Megatron` engine. It utilizes the `Megatron-Bridge` to interface between standard PyTorch models and Megatron's distributed primitives.

#### Data and Control Flow
The training process follows a specific lifecycle:
1.  **Configuration**: Hydra loads `dapo_qat_megatron_trainer.yaml` which overrides default Megatron settings to enable QAT [qat/config/dapo_qat_megatron_trainer.yaml:1-21]().
2.  **Model Transformation**: NVIDIA ModelOpt is invoked to replace standard linear layers with QAT-enabled counterparts based on the provided JSON configuration [qat/config/nvfp4_w4a16_megatron.json:1-29]().
3.  **Training**: The `main_dapo` entry point executes the RL loop, where the actor model performs forward/backward passes using fake-quantized weights [qat/run_qwen3_30b_w4a16_megatron.sh:80-82]().

#### System Entity Mapping
The following diagram illustrates the relationship between configuration entities and the underlying execution components.

**Megatron QAT System Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        YAML["dapo_qat_megatron_trainer.yaml"]
        JSON["nvfp4_w4a16_megatron.json"]
    end

    subgraph "Code Entity Space"
        Trainer["recipe.dapo.main_dapo"]
        MBridge["Megatron-Bridge (MBridge)"]
        ModelOpt["NVIDIA ModelOpt"]
        Actor["actor_rollout_ref.actor"]
    end

    YAML -->|Configures| Actor
    JSON -->|Defines Quant Algo| ModelOpt
    Trainer -->|Invokes| Actor
    Actor -->|Uses| MBridge
    MBridge -->|Wraps| ModelOpt
```
**Sources:** [qat/config/dapo_qat_megatron_trainer.yaml:7-12](), [qat/run_qwen3_30b_w4a16_megatron.sh:9-10]()

---

### Configuration and Modes

The backend primarily supports the `w4a16` mode, which implements weight-only 4-bit quantization using the NVFP4 format.

#### Key Parameters in `dapo_qat_megatron_trainer.yaml`
| Parameter | Description | Default/Example |
| :--- | :--- | :--- |
| `actor.megatron.qat.enable` | Global toggle for QAT features | `true` [qat/config/dapo_qat_megatron_trainer.yaml:54]() |
| `actor.megatron.qat.mode` | Quantization precision mode | `w4a16` [qat/config/dapo_qat_megatron_trainer.yaml:56]() |
| `actor.megatron.qat.group_size` | Size of quantization groups (Required: 16 for NVFP4) | `16` [qat/config/dapo_qat_megatron_trainer.yaml:58]() |
| `actor.megatron.qat.ignore_patterns` | Fnmatch patterns for layers to exclude from quantization | `["lm_head", "*mlp.gate"]` [qat/config/dapo_qat_megatron_trainer.yaml:61-63]() |

#### Quantization Configuration (JSON)
The backend requires a ModelOpt-compatible JSON file to define the hardware-specific quantization algorithm. The `nvfp4_w4a16_megatron.json` file specifies `NVFP4` as the `quant_algo` and targets `Linear` layers for 4-bit weight transformation [qat/config/nvfp4_w4a16_megatron.json:17-25]().

**Sources:** [qat/config/dapo_qat_megatron_trainer.yaml:49-67](), [qat/config/nvfp4_w4a16_megatron.json:1-29]()

---

### Selective Quantization (FFN-only vs Full)

The backend allows for fine-grained control over which layers are quantized. This is critical for maintaining stability in large models where attention mechanisms might be sensitive to 4-bit noise.

*   **Full QAT**: All compatible linear layers are quantized, excluding the `lm_head` [qat/run_qwen3_30b_w4a16_megatron.sh:150-154]().
*   **FFN-only QAT**: Only Feed-Forward Network layers are quantized. This is achieved by adding `*self_attn*` to the `ignore_patterns` list in the execution script [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh:150-155]().

**Quantization Scope Selection**
```mermaid
graph LR
    subgraph "Quantization Engine"
        PatternMatcher["fnmatch.filter"]
        LayerList["Model Layers"]
    end

    subgraph "Selection Logic"
        Full["Full QAT"]
        FFN["FFN-only QAT"]
    end

    Full -->|ignore_patterns| PatternMatcher
    FFN -->|ignore_patterns: +*self_attn*| PatternMatcher
    PatternMatcher -->|Filters| LayerList
    LayerList -->|Quantized| Q["QAT Linear"]
    LayerList -->|Skipped| FP["FP16/BF16 Linear"]
```
**Sources:** [qat/run_qwen3_30b_w4a16_megatron_FFN_only.sh:154](), [qat/config/dapo_qat_megatron_trainer.yaml:60-63]()

---

### Scalability and Performance

The Megatron QAT backend is designed for extreme scale, supporting models with hundreds of billions of parameters. It achieves this by combining QAT with Megatron's native parallelism and memory optimization features:

1.  **Parallelism Strategies**: Supports Tensor Parallelism (TP), Pipeline Parallelism (PP), and Expert Parallelism (EP) for MoE models [qat/run_qwen3_30b_w4a16_megatron.sh:138-141]().
2.  **Memory Offloading**: Parameters, optimizers, and gradients can be offloaded to CPU memory to fit large QAT models on limited VRAM [qat/run_qwen3_30b_w4a16_megatron.sh:135-137]().
3.  **Rollout Correction**: To mitigate the distribution shift caused by quantization during rollout, the backend supports Importance Sampling (`rollout_is`) [qat/run_qwen3_30b_w4a16_megatron.sh:73-75]().
4.  **DeepEP and Flex Dispatcher**: For MoE models like Qwen3, it utilizes `moe_enable_deepep` and `flex` token dispatchers to optimize communication overhead [qat/run_qwen3_30b_w4a16_megatron.sh:179-181]().

**Sources:** [qat/run_qwen3_30b_w4a16_megatron.sh:67-77](), [qat/run_qwen3_30b_w4a16_megatron.sh:135-147](), [qat/run_qwen3_30b_w4a16_megatron.sh:177-185]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [async_flow/agent_loop/agent_loop.py](async_flow/agent_loop/agent_loop.py)
- [async_flow/agent_loop/single_turn_agent_loop.py](async_flow/agent_loop/single_turn_agent_loop.py)
- [async_flow/async_flow_trainer.py](async_flow/async_flow_trainer.py)
- [async_flow/config.py](async_flow/config.py)
- [async_flow/config/async_grpo.yaml](async_flow/config/async_grpo.yaml)
- [async_flow/utils/cluster_trace/log_parser.py](async_flow/utils/cluster_trace/log_parser.py)
- [async_flow/utils/cluster_trace/trace_logger.py](async_flow/utils/cluster_trace/trace_logger.py)
- [async_flow/vllm_rollout/vllm_async_server.py](async_flow/vllm_rollout/vllm_async_server.py)
- [async_flow/workers/actor_fwd_worker.py](async_flow/workers/actor_fwd_worker.py)
- [async_flow/workers/actor_train_worker.py](async_flow/workers/actor_train_worker.py)
- [dapo/config/dapo_megatron_trainer.yaml](dapo/config/dapo_megatron_trainer.yaml)
- [dapo/config/dapo_trainer.yaml](dapo/config/dapo_trainer.yaml)
- [dapo/dapo_ray_trainer.py](dapo/dapo_ray_trainer.py)
- [dapo/main_dapo.py](dapo/main_dapo.py)
- [dynamo/README.md](dynamo/README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/register.py](dynamo/register.py)
- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)
- [prime/config/prime_trainer.yaml](prime/config/prime_trainer.yaml)
- [prime/prime_dp_rm.py](prime/prime_dp_rm.py)
- [prime/prime_fsdp_workers.py](prime/prime_fsdp_workers.py)
- [prime/prime_ray_trainer.py](prime/prime_ray_trainer.py)
- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)
- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)
- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used throughout the `verl-recipe` repository. It serves as a reference for engineers to map high-level concepts to specific code entities.

## Core System Entities

### TaskRunner
The top-level orchestrator responsible for defining the resource requirements and initializing the training components. It bridges the gap between Hydra configurations and the distributed Ray environment.
*   **Implementation**: `BaseTaskRunner` provides the foundational logic for adding actor, critic, and reward model workers [dapo/main_dapo.py:38-40]().
*   **Data Flow**: It initializes the `ResourcePoolManager` and passes it to the `Trainer` class [dapo/main_dapo.py:73-111]().

### RayWorkerGroup (WG)
A verl abstraction for a group of Ray actors that share a common role (e.g., Actor, Rollout, or Reference) and are placed within a specific `RayResourcePool`.
*   **Implementation**: Defined in `verl.single_controller.ray.RayWorkerGroup`.
*   **Usage**: Used in `ColocatedBackend` to manage the lifecycle of colocated training and inference workers [verl_tinker/src/verl_tinker/backends/colocated.py:123-124]().

### DataProto
The unified data container used for passing batches between different stages of the RL pipeline (Rollout -> Reward -> Training).
*   **Implementation**: `verl.protocol.DataProto`.
*   **Usage**: Used in trainers to wrap `TensorDict` objects and metadata like `temperature` [dapo/dapo_ray_trainer.py:152-153]().

---

## verl-tinker Subsystem

`verl-tinker` is a compatibility layer that allows Tinker-based clients to use verl's distributed backends.

### ColocatedBackend
A specialized backend where the training Actor (FSDP/VeOmni) and the Rollout engine (vLLM) reside on the same set of GPUs to minimize communication overhead and maximize resource utilization.
*   **Implementation**: `ColocatedBackend` [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]().
*   **Key Function**: `_prepare_model_roles` manages the sleep/wake transitions between training and rollout states [verl_tinker/src/verl_tinker/backends/colocated.py:150]().

### FifoReadWriteGate
A concurrency controller that allows multiple `SAMPLE` operations to run in parallel while treating all other operations (like `optim_step` or `forward_backward`) as exclusive barriers.
*   **Implementation**: `FifoReadWriteGate` [verl_tinker/src/verl_tinker/tinker_router.py:107-132]().
*   **Logic**: Uses an `asyncio.Event` queue to manage FIFO ordering [verl_tinker/src/verl_tinker/tinker_router.py:128]().

### ModelLifecycle
A state machine that tracks whether the Actor, Reference, or Rollout models are currently "awake" (on GPU) or "asleep" (offloaded).
*   **Implementation**: `ModelLifecycle` [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]().
*   **Usage**: Initialized during `ColocatedBackend` setup to manage offloading [verl_tinker/src/verl_tinker/backends/colocated.py:143-148]().

### Tinker-to-Code Mapping
The following diagram illustrates how external Tinker API requests are routed to internal code entities within the `verl-tinker` recipe.

**Tinker Request Routing**
```mermaid
graph TD
    subgraph "External API (FastAPI)"
        A["/api/v1/sample"]
        B["/api/v1/forward_backward"]
        C["/api/v1/optim_step"]
    end

    subgraph "TinkerServer (tinker_router.py)"
        D["TinkerServer.sample"]
        E["TinkerServer.forward_backward"]
        F["TinkerServer.optim_step"]
        G["FifoReadWriteGate"]
    end

    subgraph "Backend (ColocatedBackend)"
        H["tinker_ops.sample"]
        I["tinker_ops.forward_backward"]
        J["tinker_ops.optim_step"]
        K["ModelLifecycle (Sleep/Wake)"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
    H & I & J --> K
```
*Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-214](), [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]()*

---

## Dynamo Rollout Terms

### ThunderAgent
A high-performance program-aware scheduler used in the Dynamo rollout backend to optimize throughput and manage KV-cache routing.
*   **Implementation**: `DynamoThunderAgentReplica` [dynamo/register.py:12]().
*   **Configuration**: Enabled via `actor_rollout_ref.rollout.engine_kwargs.dynamo.thunderagent.enabled` [dynamo/config/dynamo_trainer.yaml:30-31]().

### KV-Aware Router
A routing strategy in Dynamo that sends requests to specific rollout replicas based on the prefix of the prompt to maximize KV-cache hits.
*   **Configuration**: Set via `router_mode: kv` in the Hydra config [dynamo/config/dynamo_trainer.yaml:35]().

---

## Algorithm & Training Terms

### DAPO (Direct Alignment with Preference Optimization)
A training recipe that extends PPO with specific preference-based optimizations and response filtering.
*   **Implementation**: `RayDAPOTrainer` [dapo/dapo_ray_trainer.py:45]().
*   **Key Function**: `compute_kl_related_metrics` calculates entropy and reference log-probabilities [dapo/dapo_ray_trainer.py:50-79]().

### Agent Loop Manager
A component that manages the multi-turn interaction between the LLM and an environment (e.g., a sandbox or a math judge).
*   **Implementation**: `NeMoGymAgentLoopManager` for NeMo Gym integration [nemo_gym/README.rst:142]().
*   **Usage**: Configured in the `actor_rollout_ref.rollout.agent` section of the YAML [dynamo/config/dynamo_trainer.yaml:26-27]().

### Model-Code Association
This diagram maps high-level RL roles to the specific classes and workers implemented in the codebase.

**RL Role to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Role"
        RoleActor["Actor (Learner)"]
        RoleRollout["Rollout (Generator)"]
        RoleRef["Reference Policy"]
    end

    subgraph "Code Entity (verl-recipe)"
        WorkerTinker["TinkerActorRolloutRefWorker"]
        TrainerDAPO["RayDAPOTrainer"]
        ReplicaVLLM["vLLM Rollout Replica"]
    end

    RoleActor --- WorkerTinker
    RoleActor --- TrainerDAPO
    RoleRollout --- ReplicaVLLM
    RoleRef --- WorkerTinker
    
    WorkerTinker -.-> |"implements"| to_actor["to_actor()"]
    WorkerTinker -.-> |"implements"| to_ref["to_ref()"]
    TrainerDAPO -.-> |"calls"| fit["fit()"]
```
*Sources: [verl_tinker/src/verl_tinker/backends/colocated.py:58-68](), [dapo/dapo_ray_trainer.py:45-81]()*

---

## Infrastructure & Configuration

### REQUIRED_VERL.txt
A version pinning file found in every recipe directory. It ensures compatibility between the recipe and a specific version/commit of the core `verl` framework.
*   **Structure**: Contains `VERL_COMMIT`, `RECIPE_SUBMODULE_COMMIT`, and the `pip install` command [README.md:23-27]().
*   **Usage**: Read by `install_verl.sh` to set up the environment [README.md:33-35]().

### External Libs
A configuration mechanism to import custom Python modules (like custom kernels or model registrations) into the Ray workers before they start.
*   **Usage**: Defined in `config.external_libs` and processed by `import_external_libs` [verl_tinker/src/verl_tinker/backends/colocated.py:136-138]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **MFU** | `old_log_prob_mfu` [dapo/dapo_ray_trainer.py:55]() | Model Flops Utilization; a performance metric for actor inference. |
| **Offload** | `_enable_offload` [verl_tinker/src/verl_tinker/backends/colocated.py:121]() | The process of moving model weights/optimizer states to CPU to save GPU memory. |
| **Ingress** | `@serve.ingress(app)` [verl_tinker/src/verl_tinker/tinker_router.py:202]() | The entry point for FastAPI routes within a Ray Serve deployment. |
| **DataProtoFuture** | `DataProtoFuture` [verl_tinker/src/verl_tinker/backends/colocated.py:37]() | An awaitable object representing a future `DataProto` result from an async operation. |

`Sources: [verl_tinker/src/verl_tinker/tinker_router.py](), [verl_tinker/src/verl_tinker/backends/colocated.py](), [dapo/dapo_ray_trainer.py](), [README.md](), [dynamo/config/dynamo_trainer.yaml]()`