<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/_static/image/arch.png](docs/_static/image/arch.png)
- [docs/_static/image/sglang_config.png](docs/_static/image/sglang_config.png)
- [docs/en/blogs/introducing_slime.md](docs/en/blogs/introducing_slime.md)
- [docs/en/developer_guide/ci.md](docs/en/developer_guide/ci.md)
- [docs/zh/blogs/introducing_slime.md](docs/zh/blogs/introducing_slime.md)
- [docs/zh/developer_guide/ci.md](docs/zh/developer_guide/ci.md)

</details>



**slime** is an LLM post-training framework designed for Reinforcement Learning (RL) scaling [README.md:9](). Its primary objective is to provide high-performance training by integrating **Megatron-LM** with **SGLang**, while simultaneously enabling flexible data generation workflows through server-based inference engines and extensible hooks [README.md:10-15]().

Sources: `[README.md:9-15]`

---

## Supported Model Families and Architecture Integration

The framework supports multiple frontier model families through native Megatron integration, the model bridge plugin system (`mbridge`), and Hugging Face model wrapping [README.md:27-28]().

| Model Family | Target Variants | Architecture Features & Integration Mechanism |
| :--- | :--- | :--- |
| **GLM** | GLM-5.3-Flash, GLM-5.3, GLM-5.2, GLM-5.1, GLM-5, GLM-4.7, GLM-4.6, GLM-4.5 | Sparse MLA attention; integrated via Megatron backend configurations [README.md:20](), [README_zh.md:20]() |
| **Qwen** | Qwen3.8, Qwen3.6, Qwen3.5, Qwen3-Next, Qwen3 MoE, Qwen3, Qwen2.5 | Hybrid architectures and MoE configurations handled via model bridges [README.md:27]() |
| **DeepSeek** | DeepSeek V3, V3.1, R1 | Large-scale Mixture-of-Experts (MoE) support with optimized forward alignment [README.md:27]() |
| **Llama** | Llama 3 | Dense model architectures [README.md:27]() |

Sources: `[README.md:20-28]`, `[README_zh.md:20]`

---

## System Architecture and Data Flow

The slime framework is partitioned into three principal runtime components that establish a continuous reinforcement learning loop: the training module, the rollout system, and the data buffer [README.md:62-72]().

The following diagram bridges natural language functional concepts to exact codebase entities (`MegatronTrainRayActor`, `RolloutDataSourceWithBuffer`, `RolloutManager`, `SGLangEngine`, `SlimeRouter`):

Title: "Module Architecture and Code Entity Mapping"
```mermaid
graph LR
    subgraph TrainingModule["Megatron Backend"]
        T["MegatronTrainRayActor<br/>(Actor + Critic)<br/>Distributed Training"]
    end

    subgraph DataBuffer["Buffer Layer"]
        DB["RolloutDataSourceWithBuffer<br/>Sample Storage<br/>Partial Rollout Support"]
    end

    subgraph RolloutSystem["SGLang Engine"]
        RM["RolloutManager<br/>Ray Actor"]
        SE["SGLangEngine<br/>Server-based Engine"]
        RT["SlimeRouter<br/>HTTP Load Balancer"]
        RM --> RT
        RT --> SE
    end

    DB -->|"get_samples()"| RM
    RM -->|"RolloutBatch<br/>(ray.put)"| DB
    DB -->|"DataIterator"| T
    T -->|"UpdateWeightFromDistributed / UpdateWeightFromTensor"| RM
```

- **`MegatronTrainRayActor`**: Manages distributed tensor, pipeline, expert, and context parallelism for policy optimization [README.md:68]().
- **`RolloutManager` & `SGLangEngine`**: Orchestrates high-throughput text generation, reward computation, and dynamic filtering [README.md:69]().
- **`RolloutDataSourceWithBuffer`**: Manages prompt initialization, sample recycling, and batch aggregation between rollout output and training consumption [README.md:70]().

Sources: `[README.md:62-72]`

---

## Orchestration and Distributed Execution

Execution is coordinated via **Ray** placement groups, supporting both **colocated** (sharing GPU pools) and **decoupled** (isolated GPU pools) execution topologies controlled by configuration flags [docs/en/blogs/introducing_slime.md:37-45]().

The following diagram details the orchestration hierarchy and inter-component communication channels, linking entry points to distributed actors:

Title: "Ray Orchestration and Execution Flow"
```mermaid
graph TB
    subgraph OrchestrationLayer["Orchestration Layer"]
        ORCH["train.py / train_async.py<br/>Main Entry Point"]
    end

    subgraph RayInfrastructure["Ray Infrastructure"]
        PG["PlacementGroupSchedulingStrategy<br/>GPU Resource Allocation"]

        subgraph TrainingActors["Training Actors"]
            TA0["MegatronTrainRayActor<br/>rank=0"]
            TAN["MegatronTrainRayActor<br/>rank=N"]
        end

        subgraph RolloutActors["Rollout Actors"]
            RM["RolloutManager<br/>Ray Actor"]
            SG["ServerGroup<br/>SGLang Topology"]
            RT["SlimeRouter<br/>HTTP Load Balancer"]
            SE["SGLangEngine<br/>Ray Actor"]
        end
    end

    ORCH --> PG
    PG --> TA0
    PG --> TAN

    PG --> RM
    RM --> SG
    SG --> RT
    SG --> SE

    TA0 -.NCCL.-> TAN
    RM -.HTTP POST /generate.-> RT
    RT -.routes.-> SE
```

- **`train.py` / `train_async.py`**: Entry point scripts initializing Ray runtimes and establishing placement group schedules [docs/en/blogs/introducing_slime.md:41-45]().

Sources: `[docs/en/blogs/introducing_slime.md:37-45]`

---

## Configuration System

slime implements a three-tier parameter parsing architecture to maintain direct compatibility with upstream frameworks:
1. **Megatron Arguments**: Direct pass-through for model architecture, optimizer states, parallelisms, and checkpoint directories [README.md:31]().
2. **SGLang Arguments**: Prefixed with `--sglang-` to expose all native inference configuration parameters (e.g., `--sglang-mem-fraction-static`) [README.md:31]().
3. **slime-specific Arguments**: Governs the RL loop, buffer behavior, Ray resource allocation, and algorithm hyperparameters [README.md:9-15]().

Sources: `[README.md:9-15]`, `[README.md:31]`

---

## Child Pages Overview

As a parent page, slime's repository organization and foundational engine pass-through mechanics are detailed in the designated child pages:

- **1.1 [Repository Structure and Code Map](#1.1)**: Maps the repository directory layout (`slime/`, `slime_plugins/`, `scripts/`, `examples/`, `docs/`, `tools/`, `tests/`, `docker/`) to principal subsystems. For details, see [Repository Structure and Code Map](#1.1).
- **1.2 [Design Principles and Engine Pass-Through](#1.2)**: Explains slime's native pass-through philosophy (direct Megatron arguments, `--sglang-` argument prefixing), strict separation of training, rollout, and data buffer modules, as well as contribution workflows. For details, see [Design Principles and Engine Pass-Through](#1.2).

Sources: `[README.md:9-45]`

---

