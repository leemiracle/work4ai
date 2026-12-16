<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_ppo_trainer.yml](.github/workflows/e2e_ppo_trainer.yml)
- [README.md](README.md)
- [docs/advance/dpo_extension.rst](docs/advance/dpo_extension.rst)
- [docs/advance/fsdp_extension.rst](docs/advance/fsdp_extension.rst)
- [docs/advance/megatron_extension.rst](docs/advance/megatron_extension.rst)
- [docs/examples/ppo_code_architecture.rst](docs/examples/ppo_code_architecture.rst)
- [docs/faq/faq.rst](docs/faq/faq.rst)
- [docs/hybrid_flow.rst](docs/hybrid_flow.rst)
- [docs/index.rst](docs/index.rst)
- [docs/perf/perf_tuning.rst](docs/perf/perf_tuning.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

verl (Volcano Engine Reinforcement Learning for LLMs) is a flexible, efficient, and production-ready framework for post-training large language models using reinforcement learning algorithms. It is the open-source implementation of the **HybridFlow** research paper presented at EuroSys [README.md:14-26]().

The framework addresses the complexities of Reinforcement Learning from Human Feedback (RLHF) by providing modular APIs, state-of-the-art training and inference throughput, and seamless integration with existing distributed LLM training frameworks [README.md:28-43](), [docs/index.rst:4-22]().

Sources: [README.md:1-49](), [docs/index.rst:1-23]()

## Architecture Principles

verl is built upon three foundational design principles that decouple control flow from computation engines:

### HybridFlow Programming Model
verl adopts a hybrid-controller programming model that combines single-controller logic with multi-controller execution. This allows developers to express complex RL algorithms (such as PPO and GRPO) with concise control code while delegating heavy tensor computations to distributed worker groups [README.md:30-31](), [docs/index.rst:8-9]().

### Training-Inference Separation
The framework completely decouples training execution backends from high-throughput inference engines. This modularity enables users to independently select, optimize, and scale training frameworks (`FSDPEngine`, `MegatronEngine`) and rollout servers (`vLLM`, `SGLang`, `TensorRT-LLM`) [README.md:32-33](), [docs/index.rst:10-11]().

### 3D-HybridEngine
To eliminate memory redundancy and minimize communication bottlenecks during phase transitions between text generation and policy optimization, verl utilizes the **3D-HybridEngine** for efficient actor model resharding [README.md:42-43]().

Sources: [README.md:24-46](), [docs/index.rst:6-22]()

## System Architecture

The following diagram bridges system logic to specific code entities within the codebase.

### Figure 1: Bridge between System Logic and Code Entities

```mermaid
graph TB
    subgraph "EntryAndConfiguration"
        Main["verl/trainer/main_ppo.py"]
        Hydra["Hydra/OmegaConf"]
    end
    
    subgraph "Orchestration"
        RayTrainer["RayPPOTrainer"]
        WorkerGroup["RayWorkerGroup"]
        PoolManager["ResourcePoolManager"]
    end
    
    subgraph "WorkerSystem"
        ActorWorker["ActorRolloutRefWorker"]
        CriticWorker["TrainingWorker"]
    end
    
    subgraph "ExecutionBackends"
        FSDP["FSDPEngine"]
        Mcore["MegatronEngine"]
        vLLM["vLLMReplica"]
        SGLang["SGLangReplica"]
    end

    Main --> Hydra
    Hydra --> RayTrainer
    RayTrainer --> PoolManager
    RayTrainer --> WorkerGroup
    WorkerGroup --> ActorWorker
    WorkerGroup --> CriticWorker
    ActorWorker --> FSDP
    ActorWorker --> vLLM
    ActorWorker --> SGLang
```

Sources: [docs/index.rst:90-99](), [verl/trainer/ppo/ray_trainer.py:1-50](), [docs/examples/ppo_code_architecture.rst:49-54]()

### Component Descriptions

| Component | Purpose | Key References |
|-----------|---------|-----------|
| **RayPPOTrainer** | Orchestrates the RL loop, coordinating rollouts, rewards, and updates. | [docs/index.rst:93](), [verl/trainer/ppo/ray_trainer.py:1-50]() |
| **ActorRolloutRefWorker** | Unified worker managing Actor training, Rollout inference, and Reference models. | [docs/examples/ppo_code_architecture.rst:49-54]() |
| **DataProto** | Standardized data structure built on `TensorDict` for passing tensors between workers. | [docs/api/data.rst:6-12]() |
| **Engine Abstraction** | Unified interface for different training backends like FSDP and Megatron. | [docs/index.rst:93-95]() |
| **Rollout System** | Decoupled inference system supporting vLLM and SGLang. | [docs/index.rst:98-99]() |

Sources: [docs/api/data.rst:6-12](), [docs/index.rst:93-99](), [docs/examples/ppo_code_architecture.rst:49-54]()

## Training Loop Data Flow

The PPO training iteration coordinates data exchange across distributed workers via `DataProto`.

### Figure 2: Data Flow through Code Entities

```mermaid
sequenceDiagram
    participant T as "RayPPOTrainer"
    participant DP as "DataProto"
    participant A as "ActorRolloutRefWorker"
    participant C as "TrainingWorker"
    participant RM as "RewardManager"

    T->>DP: "Initialize Batch"
    Note over T,A: "Rollout Phase"
    T->>A: "generate_sequences(DP)"
    A-->>T: "Update DP (responses, log_probs)"
    Note over T,RM: "Reward Phase"
    T->>RM: "get_rewards(DP)"
    RM-->>T: "Update DP (rewards)"
    Note over T,A: "Reference Phase"
    T->>A: "compute_ref_log_prob(DP)"
    A-->>T: "Update DP (ref_log_probs)"
    Note over T,C: "Advantage Phase"
    T->>C: "compute_values(DP)"
    C-->>T: "Update DP (values)"
    Note over T,A: "Actor & Critic Updates"
    T->>A: "update_actor(DP)"
    T->>C: "update_critic(DP)"
```

Sources: [docs/hybrid_flow.rst:1-100](), [docs/examples/ppo_code_architecture.rst:49-54]()

## Child Pages

For detailed deep-dives into specific subsystems, explore the child pages:
- [Repository Layout and Developer Scripts](#1.1) — Map repo directories (`verl/`, `experimental/`, `examples/`, `tests/`, `docs/`, `docker/`) and developer utility scripts. For details, see [Repository Layout and Developer Scripts](#1.1).
- [Key Concepts and End-to-End Dataflow](#1.2) — Walk through one RL iteration end-to-end and introduce core abstractions. For details, see [Key Concepts and End-to-End Dataflow](#1.2).

Sources: [README.md:1-68](), [docs/index.rst:27-36]()

---

