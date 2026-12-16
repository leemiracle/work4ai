<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/source-en/rst_source/resources/index.rst](docs/source-en/rst_source/resources/index.rst)
- [docs/source-en/rst_source/resources/maintainer_policy.rst](docs/source-en/rst_source/resources/maintainer_policy.rst)
- [docs/source-en/rst_source/resources/release_v0.4.rst](docs/source-en/rst_source/resources/release_v0.4.rst)
- [docs/source-zh/rst_source/resources/index.rst](docs/source-zh/rst_source/resources/index.rst)
- [docs/source-zh/rst_source/resources/maintainer_policy.rst](docs/source-zh/rst_source/resources/maintainer_policy.rst)
- [docs/source-zh/rst_source/resources/release_v0.4.rst](docs/source-zh/rst_source/resources/release_v0.4.rst)

</details>



RLinf is a flexible and scalable open-source reinforcement learning infrastructure designed for **Embodied AI** and **Agentic AI** [README.md:24-25](). The name `RLinf` combines `Infrastructure`—symbolizing a robust backbone for next-generation training—and `Infinite`, representing support for open-ended learning and continuous generalization [README.md:28-29](). RLinf abstracts distributed computing complexity while providing high-performance scaling across heterogeneous GPU clusters without requiring code modifications.

A core architectural innovation of RLinf is its support for advanced dynamic scheduling and optimization paradigms such as **DynaRL** and **FUSCO**, which dynamically allocate compute, memory, and communication resources across heterogeneous RL components to maximize end-to-end training throughput [README.zh-CN.md:56-58]().

- For installation methods, dependency management, and cluster setup, see [Installation and Setup](#1.1).
- For hands-on tutorials on running embodied RL experiments and agentic reasoning tasks, see [Quick Start Guide](#1.2).
- For continuous integration workflows, test categories, and agent skill configurations, see [CI/CD and Testing](#1.3).

Sources: [README.md:24-29](), [README.zh-CN.md:56-58]()

---

## Dual-Domain Architecture

RLinf is architected around a unified core distributed infrastructure that powers two primary application domains: Embodied AI and Agentic AI.

### Architecture Mapping: Code Entities to System Domains

```mermaid
graph TB
    subgraph Core["CoreInfrastructureLayer"]
        ClusterMgr["Cluster rlinf/scheduler/cluster.py"]
        WorkerBase["WorkerFramework rlinf/workers/"]
        DataStruct["DataStructures rlinf/data/"]
        Algos["RLAlgorithms rlinf/algorithms/"]
    end
    
    subgraph Embodied["EmbodiedAIDomain"]
        EnvWorkerCls["EnvWorker rlinf/workers/env/env_worker.py"]
        EnvRegistry["EnvRegistry rlinf/envs/"]
        VLAModels["VLAModels rlinf/models/embodiment/"]
        EmbodiedRunnerCls["EmbodiedRunner rlinf/runners/embodied_runner.py"]
        RolloutWorkerCls["MultiStepRolloutWorker rlinf/workers/rollout/"]
    end
    
    subgraph Agentic["AgenticAIDomain"]
        ReasoningRunnerCls["ReasoningRunner rlinf/runners/reasoning_runner.py"]
        AgentLightningRunner["AgentLightningIntegration rlinf/runners/agent_lightning_runner.py"]
        FSDPActorCls["FSDPActor rlinf/workers/actor/fsdp_actor_worker.py"]
    end
    
    Core --> Embodied
    Core --> Agentic
    
    ClusterMgr --> WorkerBase
    WorkerBase --> DataStruct
    WorkerBase --> Algos
    
    Embodied --> EnvWorkerCls
    Embodied --> EnvRegistry
    Embodied --> VLAModels
    Embodied --> EmbodiedRunnerCls
    Embodied --> RolloutWorkerCls
    Agentic --> ReasoningRunnerCls
    Agentic --> AgentLightningRunner
    Agentic --> FSDPActorCls
```
*Figure 1: Dual-domain architecture bridging natural language concepts to code entities.*

Sources: [README.md:31-54](), [rlinf/models/__init__.py:39-39](), [rlinf/scheduler/__init__.py:1-1]()

### Embodied AI Domain
The Embodied AI domain centers on Vision-Language-Action (VLA) models and robotic control tasks [README.md:31-54](). It integrates diverse simulation platforms, physical robot hardware abstractions, and world models [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:15-38]().

| Component Category | Code Entities & Implementations | Role & Description |
|---|---|---|
| Simulation Benchmarks | `LIBERO`, `ManiSkill`, `RoboTwin`, `IsaacLab`, `Genesis` | Vectorized environment wrappers handling simulation steps and observation processing [docs/source-en/rst_source/examples/index.rst:15-19]() |
| VLA & Policy Models | `π₀`, `OpenVLA`, `OpenVLA-OFT`, `GR00T`, `StarVLA`, `MolmoAct2` | Neural network architectures mapping multi-modal observations to robotic control actions [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:27-31]() |
| Training Algorithms | `PPO`, `GRPO`, `SAC`, `IQL`, `DAgger`, `RECAP`, `STEAM` | Optimization algorithms supporting on-policy, off-policy, and offline embodied learning [docs/source-en/rst_source/examples/index.rst:51-55]() |
| Real-World Integration | `RealWorldEnv`, `Franka`, `GimArm`, `Turtle2`, `DOS-W1` | First-class hardware management treating physical robots alongside GPU workers [README.md:44-45](), [docs/source-en/rst_source/examples/index.rst:21-25]() |

Sources: [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:15-55]()

### Agentic AI Domain
The Agentic AI domain focuses on large language model reasoning workflows, automated tool use, math problem solving, and multi-agent coordination [docs/source-en/rst_source/examples/index.rst:68-73]().

| Component Category | Code Entities & Implementations | Role & Description |
|---|---|---|
| Reasoning Workflows | `ReasoningRunner`, `SearchR1`, `rStar2`, `AgentLightning` | Orchestrates multi-turn agent execution, evaluation protocols, and reward computations [docs/source-en/rst_source/examples/index.rst:68-73]() |
| Multi-Agent Systems | `WideSeek-R1`, `MA Megatron actor` | Manages multi-agent communication, coordination, and distributed actor-critic rollouts [docs/source-en/rst_source/examples/index.rst:68-73]() |
| Fine-Tuning Backends | `Megatron-Bridge`, `SFT` Workers | Provides infrastructure for supervised fine-tuning and large-scale LLM alignment [docs/source-en/rst_source/examples/index.rst:45-49]() |

Sources: [docs/source-en/rst_source/examples/index.rst:45-73]()

---

## Key Features

RLinf provides structural features designed for high-throughput distributed reinforcement learning:

- **Backend Agnosticism**: Abstracts training model management through interchangeable backends. The **FSDP Backend** utilizes PyTorch FSDP/FSDP2 for fast prototyping and HuggingFace integration, while the **Megatron Backend** enables advanced model parallelism (TP/PP/EP/CP/DP) via `Megatron-Bridge` [docs/source-zh/index.rst:78-81]().
- **Multi-Accelerator Support**: Native execution support across NVIDIA (CUDA), Moore Threads (MUSA), Huawei Ascend (CANN), MetaX (MACA), Biren, and AMD (ROCm) hardware platforms [README.md:43-47](), [README.md:53-54]().
- **Hybrid Execution & System Optimizations**: Incorporates **FUSCO** for optimized MoE All-to-All communication [README.zh-CN.md:58-58](), **DynaRL** for dynamic resource reallocation [README.zh-CN.md:56-56](), and a **Training Pipeline Mode** that streams micro-batches through channels to overlap environment rollout generation with actor training [docs/source-zh/index.rst:75-77]().

Sources: [README.md:43-47](), [README.md:53-54](), [README.zh-CN.md:56-58](), [docs/source-zh/index.rst:75-81]()

---

## High-Level System Organization

RLinf's codebase is organized hierarchically from high-level orchestrators down to hardware-level communication primitives.

```mermaid
graph TB
    subgraph Application["ApplicationLayer"]
        Runners["EmbodiedRunner rlinf/runners/embodied_runner.py"]
        Configs["HydraConfigs rlinf/config.py"]
    end
    
    subgraph Algorithm["AlgorithmLayer"]
        RLAlgos["RLAlgorithms rlinf/algorithms/"]
    end
    
    subgraph Worker["WorkerGroupsLayer"]
        ActorGroup["ActorWorkers rlinf/workers/actor/"]
        RolloutGroup["MultiStepRolloutWorker rlinf/workers/rollout/"]
        EnvGroup["EnvWorker rlinf/workers/env/env_worker.py"]
    end
    
    subgraph Communication["CommunicationLayer"]
        Channels["Channel rlinf/scheduler/channel.py"]
        CommMapper["CommMapper rlinf/scheduler/comm_mapper.py"]
    end
    
    subgraph Scheduler["SchedulerLayer"]
        ClusterMgr["ClusterSingleton rlinf/scheduler/cluster.py"]
        Placement["PlacementStrategies rlinf/utils/placement.py"]
    end
    
    Runners --> RLAlgos
    Configs --> Runners
    RLAlgos --> ActorGroup
    RLAlgos --> RolloutGroup
    RLAlgos --> EnvGroup
    
    ActorGroup --> Channels
    RolloutGroup --> Channels
    EnvGroup --> Channels
    
    Channels --> ClusterMgr
    ClusterMgr --> Placement
```
*Figure 2: System layers and corresponding code entities in RLinf.*

Sources: [rlinf/config.py:1-1](), [rlinf/runners/__init__.py:1-1](), [rlinf/algorithms/__init__.py:1-1](), [rlinf/workers/__init__.py:1-1](), [rlinf/scheduler/__init__.py:1-1](), [rlinf/utils/placement.py:1-1]()

1. **Application Layer**: Coordinates training loops via `Runners` (e.g., `EmbodiedRunner`, `ReasoningRunner`) parameterized by Hydra configuration schemas (`rlinf/config.py`).
2. **Algorithm Layer**: Implements core policy updates, advantage estimators (GAE, GRPO), and loss formulations (`rlinf/algorithms/`).
3. **Worker Groups Layer**: Manages distributed Ray actors performing training (`ActorGroup`), policy inference rollouts (`MultiStepRolloutWorker`), and environment interactions (`EnvWorker`).
4. **Communication Layer**: Implements FIFO data pipes (`Channel`) and mapper primitives (`CommMapper`) for transferring trajectories across decoupled workers.
5. **Scheduler Layer**: Coordinates global cluster state (`Cluster`) and hardware placement constraints (`Placement Strategies`) [rlinf/scheduler/cluster.py:1-1](), [rlinf/utils/placement.py:1-1]().

Sources: [rlinf/config.py:1-1](), [rlinf/runners/__init__.py:1-1](), [rlinf/algorithms/__init__.py:1-1](), [rlinf/workers/__init__.py:1-1](), [rlinf/scheduler/__init__.py:1-1](), [rlinf/utils/placement.py:1-1]()

---

## Installation and Setup

RLinf provides streamlined installation paths depending on your workload target and execution platform:

- **UV Custom Setup**: Utilizes `requirements/install.sh` to configure isolated virtual environments for targets such as `embodied`, `agentic`, or `docs` [README.md:57-60]() (referring to installation instructions).
- **Docker Containers**: Supplies pre-built container images bundling ready-to-run software stacks with full GPU acceleration support [README.md:61-64]() (referring to Docker instructions).

For details, see [Installation and Setup](#1.1).

Sources: [README.md:57-64]()

---

## Quick Start Guide

Get started with RLinf by executing baseline experiments across both supported application domains:

- **Embodied RL Tutorial**: Run PPO or GRPO fine-tuning using VLA models (such as OpenVLA or OpenVLA-OFT) inside simulation benchmarks like ManiSkill3 or LIBERO [docs/source-en/index.rst:48-52]().
- **Agentic Reasoning Tutorial**: Execute multi-turn reasoning and math problem-solving tasks using LLM-based agent runners [docs/source-en/index.rst:54-58]().

For details, see [Quick Start Guide](#1.2).

Sources: [docs/source-en/index.rst:48-58]()

---

## CI/CD and Testing

RLinf maintains framework reliability through comprehensive automated testing suites:

- **Test Categories**: Covers unit tests, end-to-end integration tests (e.g., `embodied_filter`, `agent_reason_filter`), and scheduler validation scripts [tests/unit_tests/test_models.py:1-2535](), [.github/workflows/ci-tests.yml:81-149]().
- **Parity and Execution Modes**: Verifies numerical alignment across synchronous, asynchronous, and pipeline execution modes.
- **Agent Skill & Doc Tooling**: Includes automated linting rules, documentation build tooling, and agent configuration templates.

For details, see [CI/CD and Testing](#1.3).

Sources: [tests/unit_tests/test_models.py:1-2535](), [.github/workflows/ci-tests.yml:81-149]()

---

