<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 4 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/dpo_extension.rst](docs/advance/dpo_extension.rst)
- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/examples/ppo_code_architecture.rst](docs/examples/ppo_code_architecture.rst)
- [docs/hybrid_flow.rst](docs/hybrid_flow.rst)
- [docs/perf/perf_tuning.rst](docs/perf/perf_tuning.rst)

</details>



## Purpose and Scope

This page provides a high-level overview of `verl`'s core architectural principles, design patterns, and system abstractions. `verl` is engineered as a flexible, efficient, and production-ready reinforcement learning (RL) framework for large language models, implementing the **HybridFlow** programming paradigm [README.md:24-26](). 

As a parent page, this document outlines the macro architecture and links to specialized child pages for deep technical details:
- [HybridFlow Programming Model](#4.1) — Explains the combined single-controller and multi-controller paradigms [docs/index.rst:8-9]().
- [Training-Inference Separation](#4.2) — Covers the `3D-HybridEngine` decoupling training backends from inference engines [README.md:42-43]().
- [Training Orchestration](#4.3) — Details `RayPPOTrainer` and main training loop coordination [verl/trainer/ppo/ray_trainer.py:17-19]().
- [Worker System and Ray Integration](#4.4) — Details worker architecture, `RayWorkerGroup`, and `ResourcePoolManager` [verl/single_controller/ray/base.py:113-164]().
- [DataProto and TensorDict](#4.5) — Explains the standardized data exchange container built on `TensorDict` [verl/utils/tensordict_utils.py:22-45]().

Sources: [README.md:24-26](), [docs/index.rst:8-9](), [README.md:42-43](), [verl/trainer/ppo/ray_trainer.py:17-19](), [verl/single_controller/ray/base.py:113-164](), [verl/utils/tensordict_utils.py:22-45]()

## Architectural Overview

`verl` adopts a layered architecture separating user interfaces, orchestration logic, distributed worker abstractions, and underlying compute engines [README.md:30-43](). 

The following diagrams bridge natural language system concepts to actual code entities within the repository.

### System Layer Mapping
```mermaid
graph TB
    subgraph "UserInterfaceAndConfigSpace"
        CLI["main_ppo.py"] --> HydraCfg["ppo_trainer.yaml"]
    end

    subgraph "OrchestrationSpace"
        HydraCfg --> Runner["TaskRunnerV1"]
        Runner --> Trainer["RayPPOTrainer"]
        Trainer --> ResMgr["RayResourcePool"]
    end

    subgraph "WorkerAbstractionSpace"
        Trainer --> WorkerGrp["RayWorkerGroup"]
        WorkerGrp --> ActorWorker["ActorRolloutRefWorker"]
        WorkerGrp --> CriticWorker["CriticWorker"]
    end

    subgraph "EngineSpace"
        ActorWorker --> FSDPEngine["FSDPEngine"]
        ActorWorker --> RolloutEngine["vLLMHttpServer"]
    end
```
Sources: [verl/trainer/main_ppo.py:102-142](), [verl/trainer/ppo/ray_trainer.py:17-40](), [verl/single_controller/ray/base.py:113-164](), [verl/single_controller/base/worker.py:76-82]()

### End-to-End RL Iteration Dataflow to Code Entities
```mermaid
graph LR
    subgraph "DataSpace"
        Dataset["RLHFDataset"] --> DataLoader["StatefulDataLoader"]
    end

    subgraph "RolloutSpace"
        DataLoader --> ActorRollout["ActorRolloutRefWorker"]
        ActorRollout --> Gen["vLLMHttpServer"]
    end

    subgraph "EvaluationSpace"
        Gen --> Reward["extract_reward"]
        Reward --> Adv["core_algos.get_adv_estimator_fn"]
    end

    subgraph "OptimizationSpace"
        Adv --> TrainerFit["RayPPOTrainer.fit"]
        TrainerFit --> Update["FSDPEngine"]
    end
```
Sources: [verl/trainer/ppo/ray_trainer.py:33-51](), [verl/single_controller/ray/base.py:38-164]()

---

## 4.1. HybridFlow Programming Model

The **HybridFlow** paradigm combines single-controller and multi-controller execution styles to express complex RL dataflows (such as PPO, GRPO, and multi-step agent rollouts) concisely [README.md:30-31](). In this model, training control flow runs entirely on a central driver process while heavy compute kernels execute asynchronously across distributed worker groups.

For detailed information on dataflow graphs, control flow management, and asynchronous execution patterns, see [HybridFlow Programming Model](#4.1).

Sources: [README.md:30-35](), [docs/index.rst:8-12]()

---

## 4.2. Training-Inference Separation

`verl` decouples training backends from inference backends via the **3D-HybridEngine** [README.md:42-43](). Training backends (such as PyTorch `FSDP` or `Megatron-LM`) handle gradient updates and backward passes, whereas inference backends (`vLLM` or `SGLang`) manage high-throughput prompt generation and KV-caching. The configuration controls whether actor and rollout models colocate on the same GPUs [README.md:42-43]().

For information on weight synchronization, memory sharing, and zero-redundancy deployment modes, see [Training-Inference Separation](#4.2).

Sources: [README.md:42-43](), [docs/index.rst:10-21]()

---

## 4.3. Training Orchestration

The training process is centrally orchestrated by `RayPPOTrainer` [verl/trainer/ppo/ray_trainer.py:17-19](). The trainer coordinates the end-to-end iteration loop: dispatching rollout prompts to actor-rollout workers, executing reward computation, computing advantages, and running policy/value updates. 

For a comprehensive walkthrough of `RayPPOTrainer.fit()` and phase coordination, see [Training Orchestration](#4.3).

Sources: [verl/trainer/ppo/ray_trainer.py:17-50]()

---

## 4.4. Worker System and Ray Integration

Workers are distributed execution units hosted on Ray actors [verl/single_controller/ray/base.py:38-39](). `RayWorkerGroup` manages collections of workers, while `RayResourcePool` handles GPU allocation and placement groups across nodes [verl/single_controller/ray/base.py:113-164](). Roles inherit core communication and dispatch primitives from `Worker` [verl/single_controller/base/worker.py:76-82]().

For deeper details on worker initialization, process placement, and Ray runtime configuration, see [Worker System and Ray Integration](#4.4).

Sources: [verl/single_controller/ray/base.py:38-164](), [verl/single_controller/base/worker.py:76-82]()

---

## 4.5. DataProto and TensorDict

`DataProto` serves as the standardized data exchange container across all system components, built on top of `TensorDict` [verl/utils/tensordict_utils.py:22-45](). It enforces a uniform schema for prompt inputs, response tokens, attention masks, and log probabilities, while supporting sequence packing and padding utilities [verl/utils/tensordict_utils.py:162-176](). 

For details on schema specifications, slicing, batching, and `TransferQueue` integration, see [DataProto and TensorDict](#4.5).

Sources: [verl/utils/tensordict_utils.py:22-107](), [verl/utils/tensordict_utils.py:162-176]()

---

