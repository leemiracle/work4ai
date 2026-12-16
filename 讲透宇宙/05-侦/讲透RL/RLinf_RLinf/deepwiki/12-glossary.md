<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/source-en/rst_source/examples/embodied/gr00t.rst](docs/source-en/rst_source/examples/embodied/gr00t.rst)
- [docs/source-en/rst_source/resources/index.rst](docs/source-en/rst_source/resources/index.rst)
- [docs/source-en/rst_source/resources/maintainer_policy.rst](docs/source-en/rst_source/resources/maintainer_policy.rst)
- [docs/source-en/rst_source/resources/release_v0.4.rst](docs/source-en/rst_source/resources/release_v0.4.rst)
- [docs/source-zh/rst_source/examples/embodied/gr00t.rst](docs/source-zh/rst_source/examples/embodied/gr00t.rst)
- [docs/source-zh/rst_source/resources/index.rst](docs/source-zh/rst_source/resources/index.rst)
- [docs/source-zh/rst_source/resources/maintainer_policy.rst](docs/source-zh/rst_source/resources/maintainer_policy.rst)
- [docs/source-zh/rst_source/resources/release_v0.4.rst](docs/source-zh/rst_source/resources/release_v0.4.rst)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py)
- [tests/unit_tests/test_models.py](tests/unit_tests/test_models.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working with RLinf. It covers core reinforcement learning algorithms, distributed training concepts, embodied AI terms, infrastructure abstractions, and system-specific names, complete with code pointers to relevant files, classes, and functions.

Sources: [README.md:21-26]()

## RL Algorithms
- **PPO (Proximal Policy Optimization)**: On-policy RL algorithm using a clipped surrogate objective. Supported across reasoning and embodied actors [rlinf/workers/actor/fsdp_actor_worker.py:96-128]().
- **GRPO (Group Relative Policy Optimization)**: Computes advantages relative to group sampled responses without a separate value function [README.md:46]().
- **SAC (Soft Actor-Critic)**: Off-policy actor-critic algorithm balancing reward maximization and policy entropy [rlinf/config.py:95-96]().
- **DAgger (Dataset Aggregation)**: Imitation learning method trained on states visited by the current agent queried against an expert [README.zh-CN.md:51]().
- **IQL (Implicit Q-Learning)**: Offline RL algorithm preventing out-of-distribution actions via expectile regression [README.zh-CN.md:51]().
- **NFT (Neural Flow Transformation)**: Used in flow-based policies and diffusion models [README.md:44]().
- **RLT (Reinforcement Learning for Token-level guidance)**: Supports online RL fine-tuning for VLA policies [README.zh-CN.md:55]().
- **RECAP**: RL with Experience and Corrections via Advantage-conditioned Policies [README.zh-CN.md:51]().
- **STEAM**: Offline advantage estimation and policy optimization method [README.zh-CN.md:60]().
- **OPD (Online Policy Distillation)**: Used for online policy distillation of VLA models [README.zh-CN.md:53]().

Sources: [README.md:44-46](), [README.zh-CN.md:51-60](), [rlinf/workers/actor/fsdp_actor_worker.py:96-128](), [rlinf/config.py:95-96]()

## Distributed Training Concepts
- **FSDP (Fully Sharded Data Parallel)**: Shards parameters, gradients, and optimizer states across data ranks, managed via `FSDPModelManager` [rlinf/workers/actor/fsdp_actor_worker.py:31]().
- **Megatron**: Large-scale model parallelism framework supporting multi-dimensional parallelism [rlinf/config.py:129-132]().
- **TP / PP / EP / CP / DP**: Tensor, Pipeline, Expert, Context, and Data Parallelism dimensions configuring distributed training topologies.

Sources: [rlinf/workers/actor/fsdp_actor_worker.py:31](), [rlinf/config.py:129-132]()

## Embodied AI Terminology
- **VLA (Vision-Language-Action)**: Multimodal models ingesting vision and text to output robotic control actions [README.md:47]().
- **Action Chunking**: Predicting multi-step sequences of future actions in a single forward pass [rlinf/workers/rollout/hf/huggingface_worker.py:114]().
- **LeRobot Format**: Standardized dataset format used for robotic data ingestion and serialization [README.zh-CN.md:54]().
- **Environment Workers**: `EnvWorker` instances managing simulation or physical robot loops [rlinf/workers/env/env_worker.py:46-60]().

Sources: [README.md:47](), [README.zh-CN.md:54](), [rlinf/workers/env/env_worker.py:46-60](), [rlinf/workers/rollout/hf/huggingface_worker.py:114]()

## Infrastructure Concepts
- **Worker**: Base class for remote processes and workers in the cluster [rlinf/scheduler/worker/worker.py:111-114]().
- **Cluster**: Singleton class managing node discovery, resources, and Ray actor lifecycles [rlinf/scheduler/cluster/cluster.py:118-121]().
- **MultiStepRolloutWorker**: Worker handling rollout generation across multiple steps [rlinf/workers/rollout/hf/huggingface_worker.py:48-52]().
- **EmbodiedRunner**: Runner coordinating training loops, worker interactions, checkpointing, and metrics [rlinf/runners/embodied_runner.py:57-73]().

Sources: [rlinf/scheduler/worker/worker.py:111-114](), [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/runners/embodied_runner.py:57-73]()

## System-Specific Terms
- **FUSCO**: System optimizing MoE All-to-All communication via transformation-communication fusion [README.zh-CN.md:58]().
- **RLinf-USER**: Unified real-world online policy learning system treating robots as first-class resources [README.zh-CN.md:57]().
- **AgentLightning**: Single-agent reinforcement learning workflow framework integration [docs/source-en/rst_source/examples/index.rst:68-72]().
- **CEL (Collective Experience Learning)**: A method where robot fleets improve a shared policy from their own deployment experience [README.md:42]().
- **DynaRL**: Dynamically reallocates compute, memory, and communication resources among heterogeneous RL components to improve end-to-end training throughput [README.zh-CN.md:56]().

Sources: [README.zh-CN.md:58](), [README.zh-CN.md:57](), [docs/source-en/rst_source/examples/index.rst:68-72](), [README.md:42](), [README.zh-CN.md:56]()

## Code-to-System Mapping

### 1. Worker Hierarchy and Communication
Mapping worker roles to execution classes and cluster infrastructure, bridging natural language concepts to explicit python code entities.

Title: "Worker and Cluster Mapping"
```mermaid
graph TD
    subgraph "Cluster_Space"
        CL["Cluster"]
        WG["WorkerGroup"]
    end

    subgraph "Worker_Entities"
        W["Worker"]
        FA["FSDPActor"]
        EW["EnvWorker"]
        MR["MultiStepRolloutWorker"]
    end

    CL -- "manages" --> WG
    WG -- "contains" --> W
    W -- "subclasses" --> FA
    W -- "subclasses" --> EW
    W -- "subclasses" --> MR
```
Sources: [rlinf/scheduler/worker/worker.py:111-114](), [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/workers/actor/fsdp_actor_worker.py:96-100](), [rlinf/workers/env/env_worker.py:46-60](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52]()

### 2. Training Orchestration and Execution
Associating runners and workers to execution logic, connecting orchestration classes with distributed rollout and environment components.

Title: "Runner and Execution Flow"
```mermaid
graph LR
    subgraph "Orchestration_Space"
        ER["EmbodiedRunner"]
    end

    subgraph "Worker_Space"
        FA["FSDPActor"]
        MR["MultiStepRolloutWorker"]
        EW["EnvWorker"]
    end

    ER -- "coordinates" --> FA
    ER -- "coordinates" --> MR
    ER -- "coordinates" --> EW
    MR -- "generates_rollouts_for" --> EW
    FA -- "trains_on" --> MR
```
Sources: [rlinf/runners/embodied_runner.py:57-73](), [rlinf/workers/actor/fsdp_actor_worker.py:96-104](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/workers/env/env_worker.py:46-60]()

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Worker** | Base class for remote Ray processes | [rlinf/scheduler/worker/worker.py:111]() |
| **Cluster** | Singleton managing node resources and Ray lifecycle | [rlinf/scheduler/cluster/cluster.py:118]() |
| **FSDPActor** | Actor worker sharded via FSDP for policy training | [rlinf/workers/actor/fsdp_actor_worker.py:96]() |
| **EnvWorker** | Worker managing simulation or physical environments | [rlinf/workers/env/env_worker.py:46]() |
| **MultiStepRolloutWorker** | Worker generating rollout trajectories using policy models | [rlinf/workers/rollout/hf/huggingface_worker.py:48]() |
| **EmbodiedRunner** | Runner orchestrating embodied training loops and metrics | [rlinf/runners/embodied_runner.py:57]() |
| **SupportedModel** | Registry for supported model architectures | [rlinf/config.py:44]() |

Sources: [rlinf/scheduler/worker/worker.py:111](), [rlinf/scheduler/cluster/cluster.py:118](), [rlinf/workers/actor/fsdp_actor_worker.py:96](), [rlinf/workers/env/env_worker.py:46](), [rlinf/workers/rollout/hf/huggingface_worker.py:48](), [rlinf/runners/embodied_runner.py:57](), [rlinf/config.py:44]()