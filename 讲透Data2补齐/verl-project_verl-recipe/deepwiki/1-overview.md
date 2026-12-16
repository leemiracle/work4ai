<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 1 Overview · fetched 2026-11-22 -->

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

