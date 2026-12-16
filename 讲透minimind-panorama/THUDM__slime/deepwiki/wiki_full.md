# Page: Overview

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

# Page: Repository Structure and Code Map

# Repository Structure and Code Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/developer_guide/ci.md](docs/en/developer_guide/ci.md)
- [docs/zh/developer_guide/ci.md](docs/zh/developer_guide/ci.md)
- [examples/README.md](examples/README.md)
- [examples/strands_sglang/README.md](examples/strands_sglang/README.md)
- [examples/strands_sglang/__init__.py](examples/strands_sglang/__init__.py)
- [examples/strands_sglang/generate_with_strands.py](examples/strands_sglang/generate_with_strands.py)
- [examples/strands_sglang/subprocess_interpreter.py](examples/strands_sglang/subprocess_interpreter.py)

</details>



## Purpose and Scope

This document provides a comprehensive structural map of the `slime` codebase. It correlates the repository's top-level directory layout (`slime/`, `slime_plugins/`, `scripts/`, `examples/`, `docs/`, `tools/`, `tests/`, and `docker/`) with the corresponding architectural subsystems and points to the relevant wiki sections. Additionally, it details key classes, functions, and data flow pathways across execution boundaries, such as Ray actor management in `slime/ray/placement_group.py` [slime/ray/placement_group.py:1-155]() and actor grouping in `slime/ray/actor_group.py` [slime/ray/actor_group.py:16-159]().

Sources: [README.md:1-83]()

---

## Top-Level Directory Layout

The `slime` repository is organized into modular directories separating core training logic, Ray actor orchestration, SGLang rollout integration, configuration schemas, documentation, and operational examples.

| Directory | Subsystem / Role | Key Contents & Code Mapping | Relevant Wiki Section |
| :--- | :--- | :--- | :--- |
| `slime/` | Core Framework | Ray actor management, Megatron backends, SGLang integration, data pipelines, utilities like `slime/utils/arguments.py` [slime/utils/arguments.py:36-162]() for argument parsing, `slime/ray/rollout.py` [slime/ray/rollout.py:35-151]() for rollout management, and `slime/backends/megatron_utils/actor.py` [slime/backends/megatron_utils/actor.py:62-170]() for Megatron training actors. | Sections 3, 5, 6, 7, 8, 13 |
| `slime_plugins/` | Extension Plugins | External rollout buffers, custom reward integrations, specialized data plugins. | Section 13 |
| `scripts/` | Execution Scripts | Cluster launchers, conversion tools (`hf_to_megatron`), benchmark utilities. | Sections 2.3, 10 |
| `examples/` | Workflows & Demos | Configs and run scripts for dense models, MoE models, and agentic RL (`search-r1`, `fully_async`). | Sections 11, 14 |
| `docs/` | Documentation | Sphinx and Markdown documentation (English and Chinese) [README.md:1-5](). | All sections |
| `tools/` | Utility Scripts | Profiling tools, memory check scripts, evaluation harnesses. | Sections 12, 13.7 |
| `tests/` | Test Suite | CPU unit tests, GPU end-to-end integration tests, customization contract tests [docs/en/get_started/quick_start.md:1-21](). | Section 12.5 |
| `docker/` | Infrastructure | Dockerfiles, container setup scripts, AMD ROCm and multi-node environment configs [README.md:1-83](). | Sections 2.1, 12.1, 12.6 |

Sources: [README.md:1-83](), [docs/en/get_started/quick_start.md:1-21](), [slime/utils/arguments.py:36-162](), [slime/ray/rollout.py:35-151](), [slime/backends/megatron_utils/actor.py:62-170]()

---

## Subsystem to Code Entity Mapping

The following diagrams bridge the high-level subsystems of `slime` to their concrete Python module and class implementations in the repository, mapping natural language subsystem concepts directly to code entities.

### Diagram 1: Training and Orchestration Subsystems

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TrainingBackendSubsystem"]
        B["RolloutManagement"]
        C["ArgumentParsingAndValidation"]
    end

    subgraph "CodeEntitySpace"
        E["slime/backends/megatron_utils/actor.py::MegatronTrainRayActor"]
        F["slime/ray/rollout.py::RolloutManager"]
        G["slime/utils/arguments.py::get_slime_extra_args_provider"]
    end

    A --> E
    B --> F
    C --> G
```
Sources: [slime/backends/megatron_utils/actor.py:62-170](), [slime/ray/rollout.py:35-151](), [slime/utils/arguments.py:36-37]()

### Diagram 2: Execution Loop and Infrastructure Subsystems

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["ExecutionLoopSubsystem"]
        K["PlacementGroupManagement"]
        L["ConfigurationSystem"]
    end

    subgraph "CodeEntitySpace"
        M["train.py"]
        N["slime/ray/placement_group.py"]
        O["slime/utils/arguments.py"]
    end

    J --> M
    K --> N
    L --> O
```
Sources: [train.py:1-132](), [slime/ray/placement_group.py:1-155](), [slime/utils/arguments.py:36-162]()

---

## Core Execution and Ray Orchestration Flow

Execution relies on Ray placement groups, actor allocation, and environment bootstrapping managed via utilities in `slime/ray/placement_group.py` and actor grouping in `slime/ray/actor_group.py` [slime/ray/placement_group.py:1-155](), [slime/ray/actor_group.py:16-159]().

```mermaid
graph TD
    Start["train(args)"] --> ConfigureLogger["configure_logger()"]
    ConfigureLogger --> InitTracking["init_tracking()"]
    InitTracking --> CreatePG["create_placement_groups(args)"]
    CreatePG --> CreateRolloutManager["RolloutManager.remote(args, pg)"]
    CreateRolloutManager --> CreateTrainActors["MegatronTrainRayActor.remote(args, role)"]
    
    subgraph "OrchestrationAndExecution"
        CreateTrainActors --> UpdateWeights["actor_model.update_weights()"]
        UpdateWeights --> RolloutLoop["rollout_manager.generate.remote()"]
        RolloutLoop --> TrainStep["actor_model.async_train()"]
    end

    TrainStep --> End["CheckpointAndCleanup"]
```
Sources: [train.py:1-132](), [slime/ray/rollout.py:35-151](), [slime/backends/megatron_utils/actor.py:62-170]()

### Key Orchestration Classes and Functions

- **`train(args)`**: Main orchestration entry point that configures logging, allocates Ray placement groups, initializes tracking, sets up the rollout manager and training models, and executes the primary training-rollout loop [train.py:13-102]().
- **`RolloutManager`**: A Ray actor responsible for running rollout, converting rollout data to training data, managing SGLang servers, and handling health monitoring [slime/ray/rollout.py:35-151](). It uses `start_rollout_servers` to deploy SGLang engines [slime/ray/rollout.py:82-85]() and `load_function` to load custom rollout and evaluation functions [slime/ray/rollout.py:127-128]().
- **`MegatronTrainRayActor`**: A Ray actor that encapsulates the Megatron training process. It handles initialization of the Megatron environment, model and optimizer setup, weight management via `TensorBackuper`, and the training loop [slime/backends/megatron_utils/actor.py:62-170](). It uses `create_weight_updater` for weight synchronization [slime/backends/megatron_utils/actor.py:152-158]().
- **`get_slime_extra_args_provider`**: A function that provides a mechanism to add `slime`-specific arguments to the argument parser, including Ray cluster configuration, training parameters, and weight update strategies [slime/utils/arguments.py:36-37](). It defines arguments like `--actor-num-nodes`, `--rollout-num-gpus`, `--colocate`, and `--update-weight-mode` [slime/utils/arguments.py:40-154]().

Sources: [train.py:13-102](), [slime/ray/rollout.py:35-151](), [slime/backends/megatron_utils/actor.py:62-170](), [slime/utils/arguments.py:36-154]()

---

# Page: Design Principles and Engine Pass-Through

# Design Principles and Engine Pass-Through

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/developer_guide/ci.md](docs/en/developer_guide/ci.md)
- [docs/zh/developer_guide/ci.md](docs/zh/developer_guide/ci.md)

</details>



## Purpose and Scope

This page details `slime`'s core architectural philosophy: leveraging native upstream engines (`Megatron-LM` and `SGLang`) via direct argument pass-through, maintaining strict logical and physical separation between training, rollout, and data buffer components, and adhering to structured open-source contribution boundaries `[README.md:9-16]()`.

Sources: `[README.md:9-16]`, `[README_zh.md:9-16]`

---

## Native Engine Pass-Through Philosophy

`slime` avoids heavy abstraction layers that wrap upstream training or inference engines `[README.md:21-22]()`. Instead, it implements a native pass-through design:

1.  **Megatron Argument Pass-Through**: `slime` reads Megatron-LM arguments directly, ensuring that parallelism strategies, optimizers, and checkpointing options are exposed without intermediate wrapper code `[README.md:21]()`.
2.  **SGLang Prefix Mapping**: Every parameter supported by the installed SGLang version is exposed via the `--sglang-` prefix (e.g., `--mem-fraction-static` becomes `--sglang-mem-fraction-static`) `[README.md:21]()`.
3.  **Role-Based Overrides**: Advanced configurations allow role-specific overrides on top of the shared CLI baseline without altering upstream core logic `[README.md:29-39]()`.

### Diagram: Engine Pass-Through Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Megatron Training Backend"]
        N2["SGLang Inference Backend"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CLI["CLIArguments"] -->|"DirectParser"| MegatronEngine["MegatronTrainRayActor"]
        CLI -->|"PrefixSglang"| SglangEngine["SglangEngine"]
        ConfigYAML["MegatronConfigYaml"] -->|"RoleOverrides"| MegatronEngine
        MegatronEngine --> C["Megatron-LM Engine"]
        SglangEngine --> D["SGLang Server Group"]
    end
```

Sources: `[README.md:21-39]`, `[README_zh.md:21-39]`

---

## Separation of Training, Rollout, and Data Buffer

`slime` decouples the reinforcement learning workflow into three distinct architectural pillars that communicate through explicit dataflows rather than monolithic integration `[README.md:9-15]`, `[README_zh.md:68-72]()`:

1.  **Training Subsystem (`MegatronTrainRayActor`)**: Responsible for the main training process, reading data from the Data Buffer, and synchronizing parameters to the rollout module after training `[README_zh.md:68]()`.
2.  **Rollout Subsystem (`SGLang + router`)**: Generates new data (including reward/verifier feedback) and stores it in the Data Buffer. Custom generation functions (`--custom-generate-function-path`) can be used to implement multi-turn loops, tool calls, environment/sandbox interactions, and verifier-based rewards `[README.md:69]`, `[README_zh.md:69]()`.
3.  **Data Buffer Subsystem (`DataBuffer`)**: Serves as a bridge module, managing prompt initialization, custom data, and rollout generation methods, including agentic workflows that produce samples via a unified interface `[README.md:70]`, `[README_zh.md:70]()`.

### Diagram: Subsystem Separation and Data Flow

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Training Module"]
        N2["Rollout Module"]
        N3["Data Buffer Bridge"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Buffer["DataBuffer"] -->|"PromptQueue"| Rollout["RolloutManager"]
        Rollout -->|"GeneratedSamples"| Buffer
        Buffer -->|"TrainBatches"| Trainer["MegatronTrainRayActor"]
        Trainer -->|"WeightSync"| Rollout
        Trainer --> E1["slime.trainer"]
        Rollout --> E2["slime.rollout"]
        Buffer --> E3["slime.buffer"]
    end
```

Sources: `[README.md:9-15]`, `[README_zh.md:68-72]`

---

## Contribution Workflow and Open-Scope

To maintain long-term reliability and synchronize internal production releases (such as the GLM model series) with the open-source repository, `slime` enforces strict guidelines on community contributions `[CONTRIBUTING.md:7-11]()`.

-   **In-Scope Contributions**:
    -   Bug reports and verified bug fixes accompanied by clear reproduction steps or tests `[CONTRIBUTING.md:17-24]()`.
    -   General-purpose large-scale RL performance optimizations (e.g., speculative decoding, low-precision training, and deterministic reproducibility features) `[CONTRIBUTING.md:11-16]()`.
-   **Out-of-Scope Items**:
    -   Large-scale architectural refactoring that complicates internal version synchronization `[CONTRIBUTING.md:27-29]()`.
    -   Unverified feature proposals or major modifications/forks of Megatron-LM `[CONTRIBUTING.md:31-33]()`.

Sources: `[CONTRIBUTING.md:7-41]`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/quick_start.md](docs/en/get_started/quick_start.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/get_started/quick_start.md](docs/zh/get_started/quick_start.md)
- [docs/zh/index.rst](docs/zh/index.rst)

</details>



This page serves as the entry point for the `slime` LLM post-training framework [docs/en/index.rst:4-7](). It provides a high-level overview of initial setup, basic training execution, and checkpoint management. For detailed technical guides, implementation instructions, and troubleshooting, please refer to the respective child pages:
- [Installation and Environment Setup](#2.1) — Docker-based installation, dependencies, build system, environment config including patches
- [Quick Start Tutorial](#2.2) — Walk through a complete training example from data prep to training
- [Checkpoint Management and Conversion](#2.3) — Checkpoint formats, HF<->Megatron conversion pipeline, model weight management

---

## 2.1. Installation and Environment Setup

Setting up `slime` requires configuring a specialized environment that integrates Megatron-LM for high-performance training with SGLang for flexible data generation [docs/en/index.rst:4-7](). Because `slime` relies on precise kernel versions, custom patches, and deep integration frameworks (such as FlashAttention, DeepGEMM, and DeepEP), using the official Docker release (`slimerl/slime:latest` or `slimerl/slime:latest-cu130`) is strongly recommended over manual compilation [docs/en/get_started/quick_start.md:6-16](). 

The Docker environment pre-packs the correct versions of PyTorch, SGLang, and Megatron-LM, alongside versioned patch stacks [docs/en/get_started/quick_start.md:6-9](). Supported hardware configurations include NVIDIA H100/H200 and Blackwell B200/B300 using CUDA 13.0 images with forward-compatibility libraries [docs/en/get_started/quick_start.md:9-16](). For non-Docker or offline development workflows, an automated build script `build_conda.sh` is provided to construct a compatible conda environment from source [docs/en/get_started/quick_start.md:50-62](). Package installation is finalized via `pip install -e . --no-deps` within the `slime` directory [docs/en/get_started/quick_start.md:38-45]().

For full details on container startup commands (`docker run --rm --gpus all --ipc=host --shm-size=16g`), hardware platform support, dependency management, and patch application, see [Installation and Environment Setup](#2.1).

### Setup and Environment Architecture
Title: "Setup and Environment Architecture"
```mermaid
graph TB
    subgraph "EnvironmentSources"
        DockerImage["slimerl/slime:latest-cu130"]
        CondaScript["build_conda.sh"]
    end
    
    subgraph "CoreDependencies"
        MegatronLM["megatron.core"]
        SGLangEngine["sglang"]
        FlashAttention["flash_attn"]
        DeepGEMM["deep_gemm"]
    end
    
    subgraph "InstallationActions"
        SetupPy["pip install -e . --no-deps"]
    end
    
    DockerImage --> SetupPy
    CondaScript --> CoreDependencies
    CoreDependencies --> SetupPy
```
Sources: [docs/en/get_started/quick_start.md:6-45](), [docs/en/get_started/quick_start.md:50-62]()

---

## 2.2. Quick Start Tutorial

Once the environment is active, training a model follows an integrated rollout-train loop where data generation, reward calculation, and policy updates flow through a unified data buffer [docs/en/index.rst:4-7](), [docs/en/get_started/quick_start.md:75-79](). The quick start workflow guides users through downloading model weights, mounting experiment paths (`-v /shared/data:/data`), structuring configuration scripts, and executing training entry points [docs/en/get_started/quick_start.md:75-79]().

To maintain on-policy correctness, `slime` enforces strict batch sizing and path mounting constraints between data sampling and model parameter updates [docs/en/get_started/quick_start.md:75-79]().

For a complete walkthrough of data preparation, execution arguments, and monitoring, see [Quick Start Tutorial](#2.2).

### Training Loop Execution Flow
Title: "Training Loop Execution Flow"
```mermaid
graph LR
    subgraph "DataGeneration"
        PromptDataset["PromptDataset"] --> RolloutManager["RolloutManager"]
        RolloutManager --> SGLangEngine["SglangEngine"]
    end
    
    subgraph "TrainingBackend"
        SGLangEngine -->|"GeneratedSamples"| DataBuffer["DataBuffer"]
        DataBuffer --> MegatronTrainRayActor["MegatronTrainRayActor"]
        MegatronTrainRayActor -->|"WeightSync"| SGLangEngine
    end
```
Sources: [docs/en/index.rst:4-7](), [docs/en/get_started/quick_start.md:75-79]()

---

## 2.3. Checkpoint Management and Conversion

Because Megatron-LM manages weights using a parallel sharded layout (`torch_dist` format), standard Hugging Face checkpoints cannot be loaded directly by the Megatron training backend [docs/en/get_started/quick_start.md:75-79](). `slime` provides dedicated conversion utilities to bridge Hugging Face and Megatron formats in both directions [docs/en/get_started/quick_start.md:75-79]().

The conversion pipeline utilizes conversion scripts such as `tools/convert_hf_to_torch_dist.py` for transforming Hugging Face inputs into sharded actor and reference checkpoints, and `tools/convert_torch_dist_to_hf.py` for exporting trained Megatron iterations back into standard Hugging Face weights [docs/en/get_started/quick_start.md:75-79](). Proper vocabulary sizing and model configuration scripts must be supplied during conversion to prevent shape mismatches caused by Megatron embedding padding [docs/en/get_started/quick_start.md:75-79]().

For detailed instructions on bidirectional checkpoint conversion, format specifications, and weight management, see [Checkpoint Management and Conversion](#2.3).

### Checkpoint Conversion Pipeline
Title: "Checkpoint Conversion Pipeline"
```mermaid
graph LR
    subgraph "HuggingFaceSpace"
        HFCheckpoint["HF_Checkpoint"]
    end
    
    subgraph "ConversionUtilities"
        ScriptToTorchDist["tools/convert_hf_to_torch_dist.py"]
        ScriptToHF["tools/convert_torch_dist_to_hf.py"]
    end
    
    subgraph "MegatronSpace"
        TorchDistCheckpoint["torch_dist_Checkpoint"]
    end
    
    HFCheckpoint --> ScriptToTorchDist
    ScriptToTorchDist --> TorchDistCheckpoint
    TorchDistCheckpoint --> ScriptToHF
    ScriptToHF --> HFCheckpoint
```
Sources: [docs/en/get_started/quick_start.md:75-79]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.claude/skills/release/scripts/check_release.py](.claude/skills/release/scripts/check_release.py)
- [build_conda.sh](build_conda.sh)
- [docker/README.md](docker/README.md)
- [docker/justfile](docker/justfile)
- [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch](docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch)
- [docker/patch/v0.5.15.post1/sglang-deterministic.patch](docker/patch/v0.5.15.post1/sglang-deterministic.patch)
- [docs/en/developer_guide/install_flashqla.md](docs/en/developer_guide/install_flashqla.md)
- [docs/en/get_started/quick_start.md](docs/en/get_started/quick_start.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/get_started/quick_start.md](docs/zh/get_started/quick_start.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## 1. Overview and Scope

This document details the installation, dependency management, build system, and patch configurations required to set up the `slime` framework environment [docs/en/get_started/quick_start.md:1-21](). `slime` bridges distributed inference (via SGLang) and distributed training (via Megatron-LM) for RL post-training scaling. Because `slime` relies on tight kernel and runtime synchronization between these two heavy engines, a precise installation flow using either Docker containers or Conda environments is required [docs/en/get_started/quick_start.md:5-16]().

Sources: [docs/en/get_started/quick_start.md:1-21]()

---

## 2. Hardware Platform Support

`slime` targets high-performance NVIDIA GPU clusters, with specific support levels across hardware generations:

| Platform | Support Level | Hardware / Driver Target | Notes |
|----------|--------------|-------------------------|-------|
| **NVIDIA H-series** (H100/H200) | Official | Hopper architecture | Fully covered by GPU CI; production-ready [docs/en/get_started/quick_start.md:13-18](). |
| **NVIDIA B-series** (B200/B300) | Stable | Blackwell architecture (x86) | Uses CUDA 13.0 with automatic forward-compatibility for older host drivers (e.g., 535, 570) [docs/en/get_started/quick_start.md:14-17](). |
| **AMD ROCm** | Experimental | Instinct accelerators | Requires specialized platform Dockerfiles and patches [docs/en/get_started/quick_start.md:20-20](). |

Sources: [docs/en/get_started/quick_start.md:9-20]()

---

## 3. Docker Installation (Recommended)

Docker is the primary and recommended installation method. Pre-built images bundle SGLang, Megatron-LM, and all necessary binary patches, avoiding compilation conflicts.

### Pulling and Running the Container

On an x86_64 host with NVIDIA Container Toolkit installed, pull the official CUDA 13 image and start an interactive container [docs/en/get_started/quick_start.md:24-36]():

```shell
SLIME_IMAGE=slimerl/slime:latest-cu130
docker pull "$SLIME_IMAGE"
git clone https://github.com/THUDM/slime.git
cd slime
mkdir -p ../slime-data
docker run --rm -it --gpus all --ipc=host \
  --shm-size=16g --ulimit memlock=-1 --ulimit stack=67108864 \
  -v "$PWD:/root/slime" -v "$PWD/../slime-data:/data" \
  -w /root/slime "$SLIME_IMAGE" /bin/bash
```

### Editable Installation Inside the Container

Once inside the container, install the mounted repository in editable mode without overwriting pinned dependencies [docs/en/get_started/quick_start.md:38-45]():

```bash
pip install -e . --no-deps
python -c "import slime, sglang, megatron.core; import torch; print('GPUs:', torch.cuda.device_count())"
```

Sources: [docs/en/get_started/quick_start.md:22-48](), [setup.py:32-50]()

---

## 4. Alternative: Conda / Micromamba Installation

When Docker is unavailable, the `build_conda.sh` script sets up a complete Conda environment using `micromamba` with Python 3.12 and CUDA 13.0 [build_conda.sh:21-23]().

To build from source using Conda [docs/en/get_started/quick_start.md:50-62]():

```bash
git clone https://github.com/THUDM/slime.git
cd slime
BASE_DIR=/root SHELL=/bin/bash bash build_conda.sh
```

The script compiles specialized packages, configures constraints in `CONDA_PREFIX/slime-constraints.txt` [build_conda.sh:83-99](), and establishes symbolic links for cuDNN and NCCL runtime libraries [build_conda.sh:130-142](). To activate the environment in subsequent sessions [docs/en/get_started/quick_start.md:64-71]():

```bash
source ~/.bashrc
micromamba activate slime
export CUDA_HOME="$CONDA_PREFIX"
```

Sources: [docs/en/get_started/quick_start.md:50-74](), [build_conda.sh:1-151]()

---

## 5. Build Architecture and Component Dependencies

The framework relies on a multi-layered dependency stack defined in `requirements.txt` [requirements.txt:1-27]() and initialized through compilation scripts [build_conda.sh:1-151](). 

### Diagram 1: Component Mapping (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        SGLangRuntime["SGLang Serving Engine"]
        MegatronCore["Megatron-LM Training Core"]
        MemorySaver["Torch Memory Saver"]
        DeepEPKernel["DeepEP Low-Latency Engine"]
        DeepGEMMKernel["DeepGEMM FP8 Kernel"]
    end

    subgraph CodeEntitySpace
        SGLangPkg["sglang/python/pyproject.toml"]
        MegatronLayer["megatron/core/transformer/transformer_layer.py"]
        TMSPkg["git+https://github.com/zhuzilin/torch_memory_saver.git"]
        DeepEPRepo["git+https://github.com/zhuzilin/DeepEP.git"]
        DeepGEMMPkg["sgl-deep-gemm==0.2.0"]
    end

    SGLangRuntime --> SGLangPkg
    MegatronCore --> MegatronLayer
    MemorySaver --> TMSPkg
    DeepEPKernel --> DeepEPRepo
    DeepGEMMKernel --> DeepGEMMPkg
```

Sources: [requirements.txt:1-27](), [build_conda.sh:34-40](), [build_conda.sh:109-110]()

### Diagram 2: Build Pipeline Execution Flow

```mermaid
graph TB
    subgraph BuildStages
        BASE["FROM lmsysorg/sglang:v0.5.21"]
        APT["apt update && apt install git curl patch"]
        FA["pip install flash-attn-3==3.0.0"]
        FLA["pip install flash-linear-attention==0.5.2"]
        TILELANG["pip install tilelang==0.1.12"]
        TMS["pip install torch_memory_saver"]
        DEEPGEMM["pip install sgl-deep-gemm==0.2.0"]
        DEEPEP["pip install DeepEP"]
        REQS["pip install -r requirements.txt"]
        SGLPATCH["Apply SGLang Patches"]
        MEGPATCH["Apply Megatron Patches"]
        SLIME["pip install -e . --no-deps"]
    end

    BASE --> APT --> FA --> FLA --> TILELANG --> TMS --> DEEPGEMM --> DEEPEP --> REQS
    REQS --> SGLPATCH --> MEGPATCH --> SLIME
```

Sources: [requirements.txt:1-27](), [build_conda.sh:1-151](), [setup.py:32-50]()

---

## 6. Patch System and Numerical Alignment

`slime` patches both SGLang and Megatron-LM to support advanced reinforcement learning workflows, disaggregated serving, and numerical alignment between inference and training.

### SGLang Patches
SGLang is modified for disaggregated prefill/decode pipelines (`decode.py`) and deterministic MoE execution. Specifically, `sglang-deterministic.patch` adjusts `per_token_group_quant_8bit_v2.cuh` to align `silu_and_mul` rounding boundaries and Blackwell power-of-2 scaling (`SCALE_UE8M0`) [docker/patch/v0.5.15.post1/sglang-deterministic.patch:1-48]().

### Megatron Patches
Megatron-LM is patched to handle flexible checkpoint loading, optimizer state restoration, and RMSNorm consistency. The `megatron-sglang-aligned.patch` file introduces `_use_sglang_fused_residual_rmsnorm` and `_sglang_native_rmsnorm_from_fp32_sum` in `megatron/core/transformer/transformer_layer.py` [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-30](). This ensures that Megatron's residual addition and RMSNorm calculations match SGLang's FP32 unrounded reduction boundaries when `MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS=1` [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-20]().

### Diagram 3: Patch Integration Map (Natural Language to Code Entity Space)

```mermaid
graph LR
    subgraph SGLangCodeEntities
        DecodeQueue["python/sglang/srt/disaggregation/decode.py"]
        QuantKernel["python/sglang/jit_kernel/csrc/gemm/per_token_group_quant_8bit_v2.cuh"]
    end

    subgraph MegatronCodeEntities
        TransLayer["megatron/core/transformer/transformer_layer.py"]
    end

    DecodeQueue -- "Disagg Bootstrap" --> SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT["SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT"]
    QuantKernel -- "Blackwell Scaling" --> SCALE_UE8M0["SCALE_UE8M0"]
    TransLayer -- "RMSNorm Alignment" --> MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS["MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS"]
```

Sources: [docker/patch/v0.5.15.post1/sglang-deterministic.patch:1-48](), [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:1-119]()

---

## 7. Environment Configuration

The runtime environment is configured via standard environment variables that dictate timeout thresholds, CUDA compatibility behavior, and kernel fusion flags:

| Variable | Purpose | Default |
|----------|---------|---------|
| `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` | Timeout in seconds for KV cache bootstrap and transfer queues | `600` |
| `TMS_CUDA_MAJOR` | CUDA major version for compiling `torch_memory_saver` hooks [build_conda.sh:105-106]() | Auto-detected from PyTorch |
| `SLIME_CUDA_COMPAT_PATH` | Path to user-space NVIDIA CUDA compatibility libraries [build_conda.sh:74-75]() | `$CONDA_PREFIX/cuda-compat` |
| `MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS` | Enables SGLang-compatible FP32 residual addition and RMSNorm in Megatron [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-20]() | `0` |

Sources: [build_conda.sh:74-106](), [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-20]()

---

## 8. Post-Installation Verification

To verify that `slime`, its dependencies, and its alignment patches are correctly installed, execute the following commands [docs/en/get_started/quick_start.md:43-45]():

```bash
python3 -c "import slime, sglang, megatron.core; import torch; print('slime version:', slime.__version__, '| GPUs:', torch.cuda.device_count())"

python3 -c "import os; os.environ['MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS'] = '1'; from megatron.core.transformer.transformer_layer import _use_sglang_fused_residual_rmsnorm; assert _use_sglang_fused_residual_rmsnorm() == True; print('Megatron SGLang alignment verified.')"
```

Sources: [setup.py:32-35](), [docs/en/get_started/quick_start.md:43-45](), [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-20]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/quick_start.md](docs/en/get_started/quick_start.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/get_started/quick_start.md](docs/zh/get_started/quick_start.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [tests/test_moonlight_16B_A3B_r3.py](tests/test_moonlight_16B_A3B_r3.py)
- [tests/test_quick_start_glm4_9B.py](tests/test_quick_start_glm4_9B.py)
- [tests/test_qwen3_30B_A3B.py](tests/test_qwen3_30B_A3B.py)
- [tests/test_qwen3_30B_A3B_r3.py](tests/test_qwen3_30B_A3B_r3.py)
- [tests/test_qwen3_4B_ppo.py](tests/test_qwen3_4B_ppo.py)
- [tests/test_qwen3_4B_ppo_disaggregate.py](tests/test_qwen3_4B_ppo_disaggregate.py)
- [tests/test_qwen3_4B_ppo_train_critic_only.py](tests/test_qwen3_4B_ppo_train_critic_only.py)

</details>



## Purpose and Scope

The purpose of this document is to provide a complete, technical walkthrough of the end-to-end training pipeline in `slime`. It covers environment setup, hardware and image selection, checkpoint path configuration, argument grouping across configuration subsystems, and execution of the core synchronous rollout-train loop driven by `train.py` using launcher scripts like `tests/test_qwen3_4B_ppo.py` [tests/test_qwen3_4B_ppo.py:1-153]() and `tests/test_quick_start_glm4_9B.py` [tests/test_quick_start_glm4_9B.py:1-125]().

Sources: [docs/en/get_started/quick_start.md:1-5](), [docs/zh/get_started/quick_start.md:1-4]()

---

## Basic Environment Setup and Hardware Support

`slime` provides primary support for NVIDIA H-series (H100/H200) and Blackwell (B200/B300) GPU hardware platforms [docs/en/get_started/quick_start.md:10-21](). Because `slime` patches SGLang and Megatron-LM components, users must use the official Docker image (e.g., `slimerl/slime:latest` or `slimerl/slime:latest-cu130`) to prevent dependency version conflicts [docs/en/get_started/quick_start.md:6-17]().

Title: "Environment Setup to Code Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    DockerEnvironment["DockerEnvironment"]
    PackageInstallation["PackageInstallation"]
    ClusterOrchestration["ClusterOrchestration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    ContainerImage["slimerl/slime:latest"]:::CodeNode
    PipInstall["pip_install_slime"]:::CodeNode
    TrainScript["train.py"]:::CodeNode
    end

    DockerEnvironment --> ContainerImage
    PackageInstallation --> PipInstall
    ClusterOrchestration --> TrainScript

    classDef CodeNode font-family:monospace,font-size:12px;
```
Sources: [docs/en/get_started/quick_start.md:6-38](), [docs/zh/get_started/quick_start.md:5-37]()

---

## Model and Dataset Acquisition

Model weights and datasets are retrieved using standard hubs or local paths. For instance, test setup scripts download local checkpoints such as `/root/models/Qwen3-4B` and evaluation datasets like `/root/datasets/aime-2024/aime-2024.jsonl` [tests/test_qwen3_4B_ppo.py:14-19]().

Sources: [tests/test_qwen3_4B_ppo.py:14-19](), [docs/en/get_started/quick_start.md:51]()

---

## Checkpoint Format Conversion Pipeline

When utilizing Megatron as the training backend, HuggingFace weights must be translated into Megatron's distributed checkpoint format or loaded via reference structures (`--ref-load`, `--load`, `--save`) [tests/test_qwen3_4B_ppo.py:40]().

1. **Prepare Dependencies & Data**: Invoke `prepare()` functions inside test scripts or build scripts to download assets and datasets [tests/test_qwen3_4B_ppo.py:14-21]().
2. **Execute Conversion**: Translate HuggingFace checkpoints into Megatron distributed formats using `U.convert_checkpoint()` [tests/test_qwen3_4B_ppo.py:20]().
3. **Configure Checkpoint Arguments**: Set `--hf-checkpoint`, `--ref-load`, `--load`, and `--save` parameters inside checkpoint argument blocks [tests/test_qwen3_4B_ppo.py:40]().

Title: "Checkpoint Conversion to Code Entity Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
    HFCheckpointFormat["HFCheckpointFormat"]
    MegatronTorchDistFormat["MegatronTorchDistFormat"]
    ExportedHFCheckpoint["ExportedHFCheckpoint"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    ConvertHfToDist["tools/convert_hf_to_torch_dist.py"]:::CodeNode
    ConvertDistToHf["tools/convert_torch_dist_to_hf.py"]:::CodeNode
    BridgeMod["tools/convert_torch_dist_to_hf.py"]:::CodeNode
    end

    HFCheckpointFormat --> ConvertHfToDist
    ConvertHfToDist --> MegatronTorchDistFormat
    MegatronTorchDistFormat --> ConvertDistToHf
    ConvertDistToHf --> ExportedHFCheckpoint
    ConvertDistToHf --> BridgeMod

    classDef CodeNode font-family:monospace,font-size:12px;
```
Sources: [tests/test_qwen3_4B_ppo.py:14-21](), [tools/convert_torch_dist_to_hf.py:1-17]()

---

## Training Script and Parameter Structure

Training entry points aggregate runtime options into structured argument lists [tests/test_qwen3_4B_ppo.py:40-107]().

| Argument Group | Key Parameters | Description |
| --- | --- | --- |
| `CKPT_ARGS` | `--hf-checkpoint`, `--ref-load`, `--load`, `--save`, `--save-interval` | Model weights, reference model paths, and checkpoint directories [tests/test_qwen3_4B_ppo.py:40]() |
| `ROLLOUT_ARGS` | `--prompt-data`, `--rm-type`, `--num-rollout`, `--rollout-batch-size`, `--n-samples-per-prompt` | Rollout generation and data balancing parameters [tests/test_qwen3_4B_ppo.py:42-57]() |
| `EVAL_ARGS` | `--eval-interval`, `--eval-prompt-data`, `--n-samples-per-eval-prompt` | Evaluation interval and validation prompt configurations [tests/test_qwen3_4B_ppo.py:59-65]() |
| `PERF_ARGS` | `--tensor-model-parallel-size`, `--sequence-parallel`, `--use-dynamic-batch-size`, `--max-tokens-per-gpu` | Parallelism, activation recomputation, and dynamic token batching [tests/test_qwen3_4B_ppo.py:67-77]() |
| `PPO_ARGS` / `GRPO_ARGS` | `--advantage-estimator`, `--use-kl-loss`, `--kl-loss-coef`, `--eps-clip` | Reinforcement learning algorithm hyperparameters [tests/test_qwen3_4B_ppo.py:79-89]() |
| `OPTIMIZER_ARGS` | `--optimizer`, `--lr`, `--weight-decay`, `--adam-beta1`, `--adam-beta2` | Optimizer settings and learning rate schedules [tests/test_qwen3_4B_ppo.py:91-98]() |
| `SGLANG_ARGS` | `--rollout-num-gpus-per-engine`, `--sglang-mem-fraction-static` | SGLang inference engine allocation and static memory fraction [tests/test_qwen3_4B_ppo.py:100-107]() |

Sources: [tests/test_qwen3_4B_ppo.py:40-107](), [tests/test_quick_start_glm4_9B.py:21-110]()

---

## The Basic Rollout-Train Execution Loop

Execution is driven by `train.py`, invoked via `U.execute_train` inside test scripts [tests/test_qwen3_4B_ppo.py:141-145](). It instantiates Ray actors, sets up the `RolloutManager` for data generation, and executes the closed-loop training cycle. Sample production and consumption satisfy the global batch and rollout constraints [tests/test_qwen3_4B_ppo.py:42-57]().

Title: "Rollout-Train Execution Flow"
```mermaid
sequenceDiagram
    participant Script as "tests/test_qwen3_4B_ppo.py"
    participant Train as "train.py"
    participant RM as "RolloutManager"
    participant Actor as "MegatronTrainRayActor"
    
    Script->>Train: "execute_train()"
    Note over Train: "create_rollout_manager()"
    Note over Train: "create_training_models()"
    
    loop "for rollout_id in range(num_rollout)"
        Train->>RM: "generate.remote(rollout_id)"
        RM-->>Train: "rollout_data_ref"
        
        Train->>Actor: "async_train(rollout_id, rollout_data_ref)"
        Actor-->>Train: "Gradients computed"
        
        Train->>Actor: "update_weights()"
        Note over Actor,RM: "Sync weights to SGLang Engines"
        
        opt "Every eval_interval"
            Train->>RM: "eval.remote(rollout_id)"
        end
    end
```
Sources: [tests/test_qwen3_4B_ppo.py:139-146](), [docs/en/get_started/quick_start.md:51]()

---
Sources: [docs/en/get_started/quick_start.md:1-79](), [tests/test_qwen3_4B_ppo.py:1-153]()

---

# Page: Checkpoint Management and Conversion

# Checkpoint Management and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [slime/backends/megatron_utils/__init__.py](slime/backends/megatron_utils/__init__.py)
- [slime/backends/megatron_utils/arguments.py](slime/backends/megatron_utils/arguments.py)
- [slime/backends/megatron_utils/checkpoint.py](slime/backends/megatron_utils/checkpoint.py)
- [slime/backends/megatron_utils/model_provider.py](slime/backends/megatron_utils/model_provider.py)
- [slime/rollout/rm_hub/math_utils.py](slime/rollout/rm_hub/math_utils.py)
- [slime_plugins/models/glm4.py](slime_plugins/models/glm4.py)
- [tests/test_deep_ep_tms_patch.py](tests/test_deep_ep_tms_patch.py)
- [tools/convert_hf_to_torch_dist.py](tools/convert_hf_to_torch_dist.py)
- [tools/convert_torch_dist_to_hf.py](tools/convert_torch_dist_to_hf.py)

</details>



## Purpose and Scope

Slime's Megatron training backend requires checkpoints in distributed `torch_dist` format with embedded parallelism metadata (tensor, pipeline, expert, and context parallelism), while SGLang inference engines and standard evaluation tools load from standard HuggingFace format. This section details the bidirectional conversion pipelines, runtime checkpoint dispatching, model parameter mapping, and metadata unpickling mechanisms used across the framework.

This document covers:
1. Converting HuggingFace checkpoints to Megatron `torch_dist` format using `tools/convert_hf_to_torch_dist.py` [tools/convert_hf_to_torch_dist.py:1-149]().
2. Converting trained Megatron checkpoints back to HuggingFace format using `tools/convert_torch_dist_to_hf.py` [tools/convert_torch_dist_to_hf.py:1-179]().
3. Runtime checkpoint dispatching, saving, and metadata patching via `slime/backends/megatron_utils/checkpoint.py` [slime/backends/megatron_utils/checkpoint.py:1-159]().
4. Argument validation and default configurations via `slime/backends/megatron_utils/arguments.py` [slime/backends/megatron_utils/arguments.py:1-175]().

Sources: [tools/convert_hf_to_torch_dist.py:1-149](), [tools/convert_torch_dist_to_hf.py:1-179](), [slime/backends/megatron_utils/checkpoint.py:1-159](), [slime/backends/megatron_utils/arguments.py:1-175]().

---

## Checkpoint Format Overview

Slime manages two primary checkpoint formats for the Megatron training pipeline and SGLang rollout engines.

### Checkpoint Formats and Conversion Pipeline

Title: "Checkpoint Conversion and Loading Data Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        HFFiles["HFFiles(model.safetensors,config.json)"]
    end
    
    subgraph MegatronDistributedSpace
        DistFiles["DISTFiles(common.pt,.metadata,iter_XXXXXXX)"]
    end
    
    subgraph CodeEntitySpaceConversionTools
        HF2Dist["tools/convert_hf_to_torch_dist.py:main()"]
        Dist2HF["tools/convert_torch_dist_to_hf.py:save_tensors()"]
        LoadHfWeights["slime/backends/megatron_utils/hf_to_megatron:load_hf_weights()"]
        ConvertToHf["slime/backends/megatron_utils/megatron_to_hf:convert_to_hf()"]
    end
    
    subgraph CodeEntitySpaceRuntimeDispatch
        LoadCkpt["slime/backends/megatron_utils/checkpoint.py:load_checkpoint()"]
        SaveCkpt["slime/backends/megatron_utils/checkpoint.py:save_checkpoint()"]
    end
    
    HFFiles -->|"Initialization"| HF2Dist
    HF2Dist --> LoadHfWeights
    LoadHfWeights --> DistFiles
    
    DistFiles -->|"Training Load"| LoadCkpt
    LoadCkpt -->|"Megatron Checkpoint"| DistFiles
    
    DistFiles --> Dist2HF
    Dist2HF --> ConvertToHf
    ConvertToHf --> HFFiles
    SaveCkpt --> DistFiles
```
Sources: [tools/convert_hf_to_torch_dist.py:121-144](), [tools/convert_torch_dist_to_hf.py:106-118](), [slime/backends/megatron_utils/checkpoint.py:120-156]().

### Format Characteristics

| Format | Structure | Key Files | Parallelism Metadata |
|--------|-----------|-----------|----------------------|
| **HuggingFace** | Safetensors sharding with index | `model.safetensors.index.json`, `config.json` | None (portable single model state) |
| **Megatron torch_dist** | Distributed checkpoint with rank-specific shards | `common.pt`, `.metadata`, `iter_XXXXXXX` | TP/PP/EP/CP rank information embedded |

Sources: [tools/convert_torch_dist_to_hf.py:146-154](), [slime/backends/megatron_utils/checkpoint.py:128-133]().

Sources: [tools/convert_torch_dist_to_hf.py:146-154](), [slime/backends/megatron_utils/checkpoint.py:128-133]().

---

## Converting HuggingFace to Megatron Format (`convert_hf_to_torch_dist.py`)

The script `tools/convert_hf_to_torch_dist.py` loads a HuggingFace checkpoint into a Megatron model topology across a distributed process group and exports it in `torch_dist` release format [tools/convert_hf_to_torch_dist.py:84-145]().

### Pipeline Architecture

Title: "HuggingFace to Megatron Conversion Pipeline"
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        HFSrc["HuggingFaceDirectory(--hf-checkpoint)"]
    end

    subgraph MegatronDistributedSpace
        MegaDist["MegatronTorchDistDirectory(--save)"]
    end

    subgraph CodeEntitySpaceExecutionFlow
        Start["tools/convert_hf_to_torch_dist.py:main()"] 
        InitEnv["torch.distributed.init_process_group()"]
        ParseArgs["tools/convert_hf_to_torch_dist.py:get_args()"]
        InitMegatron["slime/backends/megatron_utils/initialize:init()"]
        GetModel["megatron.training.training:get_model()"]
        LoadWeights["slime/backends/megatron_utils/hf_to_megatron:load_hf_weights()"]
        SaveCkpt["megatron.training.checkpointing:save_checkpoint()"]
        MoveRelease["shutil.move() to release/"]
    end
    
    subgraph CodeEntitySpaceArgumentValidation
        ValidateArgs["slime/backends/megatron_utils/arguments.py:validate_args()"]
        SetDefault["slime/backends/megatron_utils/arguments.py:_set_default_megatron_args()"]
    end
    
    HFSrc --> LoadWeights
    Start --> InitEnv --> ParseArgs --> InitMegatron --> GetModel --> LoadWeights --> SaveCkpt --> MoveRelease --> MegaDist
    ParseArgs -.-> ValidateArgs
    ParseArgs -.-> SetDefault
```
Sources: [tools/convert_hf_to_torch_dist.py:84-145](), [slime/backends/megatron_utils/arguments.py:79-99]().

Sources: [tools/convert_hf_to_torch_dist.py:84-145](), [slime/backends/megatron_utils/arguments.py:79-99]().

---

## Converting Megatron to HuggingFace Format (`convert_torch_dist_to_hf.py`)

The script `tools/convert_torch_dist_to_hf.py` reads Megatron `torch_dist` shards without instantiating a full distributed model, reconstructs the state dict, maps parameters to HuggingFace nomenclature, and outputs standard safetensors [tools/convert_torch_dist_to_hf.py:1-179]().

### Conversion Subsystems

1. **`UnpicklerWrapper`**: Intercepts unpickling of metadata and model states, substituting missing Megatron or GLM classes with a `DummyClass` to prevent deserialization errors [tools/convert_torch_dist_to_hf.py:19-31]().
2. **`WrappedStorageReader`**: Subclasses `dist_cp.FileSystemReader` to safely read `.metadata` streams using the `UnpicklerWrapper` and assign `storage_meta` [tools/convert_torch_dist_to_hf.py:34-46]().
3. **`EmptyStateDictLoadPlanner`**: Inherits from `dist_cp.default_planner.DefaultLoadPlanner` to populate an empty state dict with uninitialized `torch.empty` tensors matching checkpoint metadata shapes, skipping optimizer states [tools/convert_torch_dist_to_hf.py:48-64]().
4. **Parameter Mapping & Expert Expansion**: `get_expert_param` and `get_layer_param` unpack MoE expert weight tensors and transformer layer hierarchies into individual HuggingFace tensor names via `convert_to_hf` [tools/convert_torch_dist_to_hf.py:66-118]().
5. **Asset Copying**: `copy_assets` copies non-tensor metadata files (e.g., `config.json`, tokenizers) from the original HF directory to the output directory [tools/convert_torch_dist_to_hf.py:165-176]().

Sources: [tools/convert_torch_dist_to_hf.py:19-176]().

---

## Runtime Checkpoint Loading, Saving, and Dispatch (`checkpoint.py`)

During training startup and execution, checkpoint save and load operations are managed by `slime/backends/megatron_utils/checkpoint.py` [slime/backends/megatron_utils/checkpoint.py:1-159]().

- **`save_checkpoint`**: Wraps Megatron's native `_save_checkpoint_megatron` [slime/backends/megatron_utils/checkpoint.py:10-124](). When asynchronous saving is enabled with CPU offload (`args.async_save and args.offload_train`), it stages asynchronous saves on CPU using `_stage_async_save_on_cpu()` [slime/backends/megatron_utils/checkpoint.py:99-124](). If `use_stateless_adam` is active, it separately saves the scheduler state dict to `opt_param_scheduler.pt` on rank 0 [slime/backends/megatron_utils/checkpoint.py:125-134]().
- **`load_checkpoint`**: Validates that the checkpoint directory exists and is non-empty, checks if it is a Megatron checkpoint, and invokes `_load_checkpoint_megatron` [slime/backends/megatron_utils/checkpoint.py:136-156](). If `use_stateless_adam` is enabled, `args.no_load_optim` is set to true [slime/backends/megatron_utils/checkpoint.py:146-149](). It also enforces checkpoint step alignment if `ckpt_step` is specified [slime/backends/megatron_utils/checkpoint.py:157-159]().
- **ShardedTensor Patching**: To optimize startup overhead for large models with numerous shards, `slime/backends/megatron_utils/checkpoint.py` overrides `ShardedTensor._init_from_local_shards_and_global_metadata` to bypass slow cross-rank validations (`validate_non_overlapping_shards_metadata`) [slime/backends/megatron_utils/checkpoint.py:12-88]().

Sources: [slime/backends/megatron_utils/checkpoint.py:1-159]().

---

## Argument Validation and Distributed Defaults

Model parameter alignment, checkpoint configuration, and optimization flags are governed by configuration handlers in `slime/backends/megatron_utils/arguments.py` [slime/backends/megatron_utils/arguments.py:1-175]().

- **`validate_args`**: Enforces variable sequence length configurations and switches MoE token dispatchers to `alltoall` when necessary [slime/backends/megatron_utils/arguments.py:79-99]().
- **`_hf_validate_args`**: Compares HuggingFace configuration parameters against Megatron arguments (e.g., hidden size, attention heads, number of layers, intermediate size, and rope theta) to prevent topology mismatches [slime/backends/megatron_utils/arguments.py:100-152]().
- **`_set_default_megatron_args`**: Establishes robust checkpoint I/O defaults (`use_persistent_ckpt_worker`, `ckpt_assume_constant_structure`, and `ckpt_fully_parallel_load`) to minimize repeated validation overhead during distributed runs [slime/backends/megatron_utils/arguments.py:154-175]().

Sources: [slime/backends/megatron_utils/arguments.py:79-175]().

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the `slime` framework's system architecture, describing the major components, resource management strategies, and training loop orchestration. This is a parent page focusing on the big picture. For detailed technical information, refer to the child pages:
- For module breakdown and data movement, see [Core Components and Data Flow](#3.1) [train.py:13-101]().
- For Ray placement groups, GPU scheduling, and actor allocation, see [Ray Orchestration and Resource Management](#3.2) [slime/ray/placement_group.py:123-154]().
- For synchronous/asynchronous execution and weight synchronization, see [Training Loop Execution](#3.3) [train.py:47-101]().

Sources: [train.py:13-101](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:16-147]()

## Overview

Slime orchestrates distributed reinforcement learning training through three primary subsystems coordinated by Ray [train.py:3-8](), [slime/ray/placement_group.py:123-154]():

1. **Training Backend (Megatron)**: Responsible for the main training process encapsulated in `RayTrainGroup` and `MegatronTrainRayActor`, which reads data from the Data Buffer and synchronizes parameters to the rollout module after training [train.py:16-25](), [slime/ray/actor_group.py:16-134](), [slime/backends/megatron_utils/actor.py:63-71]().
2. **Rollout Backend (SGLang + Router)**: Generates new data via `RolloutManager` and `SGLangEngine` instances and stores it in the data buffer [train.py:51](), [slime/ray/rollout.py:36-86](), [slime/backends/sglang_utils/sglang_engine.py:113-182]().
3. **Data Buffer**: A bridge module that manages prompt initialization, custom data, and rollout generation methods [train.py:51]().

Sources: [train.py:13-71](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:16-134](), [slime/ray/rollout.py:36-86]()

## Core Components and Data Flow

The slime framework couples Megatron training actors and SGLang rollout engines through an explicit dataflow managed by the orchestration logic in `train()` [train.py:13-101](). The system initializes placement groups, sets up rollout managers, and coordinates asynchronous training steps [train.py:103-128]().

Title: System Component Map
```mermaid
graph TB
    subgraph "Orchestration"
        TRAIN["\"train(args, pgs, rollout_manager) (train.py:13)\""]
    end
    
    subgraph "Ray Infrastructure"
        PG["\"create_placement_groups(args) (slime/ray/placement_group.py:123)\""]
        ROLLMGR["\"RolloutManager (slime/ray/rollout.py:36)\""]
        TRAINGROUP["\"RayTrainGroup (slime/ray/actor_group.py:16)\""]
    end
    
    subgraph "Training Backend"
        TRAINACTOR["\"MegatronTrainRayActor (slime/backends/megatron_utils/actor.py:63)\""]
        BASEACTOR["\"TrainRayActor (slime/ray/train_actor.py:25)\""]
        ACTORGROUP["\"create_training_models(args, pgs, rollout_manager) (slime/ray/placement_group.py:180)\""]
    end
    
    subgraph "Rollout Backend"
        ENGINE["\"SGLangEngine (slime/backends/sglang_utils/sglang_engine.py:113)\""]
    end
    
    TRAIN --> PG
    PG --> ROLLMGR
    PG --> TRAINGROUP
    TRAINGROUP --> ACTORGROUP
    ACTORGROUP --> TRAINACTOR
    TRAINACTOR --|> BASEACTOR
    
    ROLLMGR --> ENGINE
```
Sources: [train.py:13-128](), [slime/ray/placement_group.py:110-180](), [slime/ray/actor_group.py:16-134](), [slime/ray/train_actor.py:25-72](), [slime/ray/rollout.py:36-86](), [slime/backends/sglang_utils/sglang_engine.py:113-182]()

For detailed descriptions of the training, rollout, and data buffer modules, see [Core Components and Data Flow](#3.1).

## Ray Orchestration and Resource Management

Slime relies on Ray placement groups (`create_placement_groups`) to reserve and isolate GPU hardware bundles across nodes [slime/ray/placement_group.py:45-100](). Depending on configuration flags like `--colocate` or `--rollout-external`, the placement group layout accommodates either shared GPU pools or segregated actor/rollout pools [slime/ray/placement_group.py:103-121](). The `RayTrainGroup` class manages the allocation and lifecycle of Ray actors, ensuring proper GPU assignment and environment variable setup for distributed training [slime/ray/actor_group.py:35-147]().

Title: Placement Group Layout and Actor Allocation
```mermaid
sequenceDiagram
    participant Main as "\"train() (train.py:13)\""
    participant PG as "\"_get_placement_group_layout (slime/ray/placement_group.py:103)\""
    participant RM as "\"create_rollout_manager (slime/ray/placement_group.py:110)\""
    participant AG as "\"RayTrainGroup (slime/ray/actor_group.py:16)\""
    participant Actor as "\"MegatronTrainRayActor (slime/backends/megatron_utils/actor.py:63)\""
    
    Main->>PG: "_get_placement_group_layout(args)"
    PG-->>Main: "num_gpus, rollout_offset"
    Main->>PG: "create_placement_groups(args)"
    PG-->>Main: "pgs dict"
    Main->>RM: "create_rollout_manager(args)"
    Main->>AG: "create_training_models(args, pgs, rollout_manager)"
    AG->>Actor: "init(args, role)"
```
Sources: [train.py:13-16](), [slime/ray/placement_group.py:103-154](), [slime/ray/actor_group.py:16-147](), [slime/backends/megatron_utils/actor.py:63-71]()

For deep dives into actor allocation, GPU memory management, and placement strategies, see [Ray Orchestration and Resource Management](#3.2).

## Training Loop Execution

The training orchestrator executes a rollout-train cycle within `train()` [train.py:47-101](). In synchronous mode, generation and training alternate strictly [train.py:51-67](). The `rollout_manager.generate.remote(rollout_id)` call initiates data generation, and the resulting `rollout_data_ref` is passed to `actor_model.async_train()` for training [train.py:51-63](). After training, `actor_model.update_weights()` synchronizes updated parameters back to the rollout workers [train.py:90]().

Title: Rollout-Train Cycle
```mermaid
graph LR
    GEN["\"rollout_manager.generate.remote() (train.py:51)\""]
    BUF["\"rollout_data_ref (train.py:51)\""]
    TRAIN["\"actor_model.async_train() (train.py:63)\""]
    SYNC["\"actor_model.update_weights() (train.py:90)\""]
    ACTOR["\"MegatronTrainRayActor.train() (slime/backends/megatron_utils/actor.py)\""]
    
    GEN --> BUF
    BUF --> TRAIN
    TRAIN --> ACTOR
    ACTOR --> SYNC
    SYNC -.-> GEN
```
Sources: [train.py:47-101](), [slime/ray/actor_group.py:148-156](), [slime/backends/megatron_utils/actor.py:63-71]()

For complete details on synchronous and asynchronous loops, rollout-train cycles, and weight synchronization mechanisms, see [Training Loop Execution](#3.3).

---

# Page: Core Components and Data Flow

# Core Components and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/developer_guide/ci.md](docs/en/developer_guide/ci.md)
- [docs/zh/developer_guide/ci.md](docs/zh/developer_guide/ci.md)
- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)

</details>



This page details the three-module architecture of the `slime` framework (training, rollout, and data buffer) and explains the bidirectional data flow between them during reinforcement learning post-training. It covers core Ray actors, initialization sequences, sample lifecycle management, data transport modes (Ray object store and straw), and weight synchronization configurations [slime/utils/arguments.py:151-164](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-133]().

---

## Three-Module Architecture

`slime` organizes its distributed architecture into three primary subsystems that communicate via Ray remote procedure calls and shared data transports [README.md:63-74](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-133]():

*   **Training Module (Megatron Backend)**: Manages the core model training loop via `MegatronTrainRayActor` [slime/backends/megatron_utils/actor.py:63-133](), consumes processed batch data, computes loss and advantages, updates model weights, and synchronizes parameters to rollout engines.
*   **Rollout Module (SGLang + Router)**: Handles high-throughput trajectory generation, reward computation, and sample processing via `RolloutManager` [slime/ray/rollout.py:35-129]() and distributed serving engines (`SGLangEngine`) [slime/backends/sglang_utils/sglang_engine.py:132-150]().
*   **Data Buffer Module**: Coordinates sample structures (`Sample`), task queues, data sources, and batch building via `BatchBuilder` [slime/ray/rollout.py:129]().

Sources: [README.md:63-74](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-133](), [slime/backends/sglang_utils/sglang_engine.py:132-150]()

### System Architecture and Code Entities

The diagram below bridges high-level system components to their concrete class definitions and file paths in the codebase, mapping architectural concepts to code entities [README.md:63-74](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-133]().

Title: "Architecture to Code Entity Mapping"
```mermaid
graph TB
    subgraph "TrainingModule"
        TRA["MegatronTrainRayActor<br/>(slime/backends/megatron_utils/actor.py)"]
        TB["TensorBackuper<br/>(slime/utils/tensor_backper.py)"]
        TRA -->|"manages weights"| TB
    end
    
    subgraph "RolloutModule"
        RM["RolloutManager<br/>(slime/ray/rollout.py)"]
        SGE["SGLangEngine<br/>(slime/backends/sglang_utils/sglang_engine.py)"]
        RM -->|"orchestrates"| SGE
    end
    
    subgraph "DataBufferModule"
        BB["BatchBuilder<br/>(slime/data/batch_builder.py)"]
        DS["DataSource<br/>(slime/ray/rollout.py)"]
        RM -->|"reads prompts"| DS
        RM -->|"builds batches"| BB
    end
    
    BB -->|"provides data"| TRA
```
Sources: [README.md:63-74](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-133](), [slime/backends/sglang_utils/sglang_engine.py:132-150]()

---

## Training Module: Megatron Actors and Initialization

The training subsystem instantiates distributed workers managed through `MegatronTrainRayActor` [slime/backends/megatron_utils/actor.py:63-133]().

### Key Classes and Initialization Workflow

During initialization, `MegatronTrainRayActor.init()` sets up torch distributed environments, configures process groups, loads Hugging Face configurations and tokenizers, and initializes the Megatron model and optimizer [slime/backends/megatron_utils/actor.py:63-105](). It also instantiates a `TensorBackuper` to snapshot actor weights for versioned updates and weight management [slime/backends/megatron_utils/actor.py:128-132]().

### Training Group and Actor Entity Mapping

Title: "Training Actor Group Code Entity Mapping"
```mermaid
graph TB
    subgraph "Initialization"
        INIT["init<br/>(slime/backends/megatron_utils/actor.py)"]
        IMO["initialize_model_and_optimizer<br/>(slime/backends/megatron_utils/model.py)"]
        INIT -->|"invokes"| IMO
    end

    subgraph "WeightManagement"
        TBK["TensorBackuper<br/>(slime/utils/tensor_backper.py)"]
        WU["create_weight_updater<br/>(slime/backends/megatron_utils/update_weight/__init__.py)"]
        INIT -->|"creates"| TBK
        INIT -->|"creates"| WU
    end

    IMO -->|"returns model/optimizer"| INIT
```
Sources: [slime/backends/megatron_utils/actor.py:63-159]()

Sources: [slime/backends/megatron_utils/actor.py:63-159]()

---

## Rollout Orchestration and Data Buffer

The framework handles prompt data loading, sample generation, and filtering through typed data structures and verification utilities [slime/ray/rollout.py:35-129](), [slime/utils/types.py:106-154]().

*   **`RolloutManager`**: Ray actor responsible for generating and converting batches, managing data sources, and coordinating generation tasks across SGLang serving workers [slime/ray/rollout.py:35-129]().
*   **`BatchBuilder`**: Constructs training batches from raw rollout samples and trajectories [slime/ray/rollout.py:129]().
*   **Data Transport**: Supports Ray `object-store` or persistent JuiceFS storage via `--rollout-data-transport straw` for prompt tasks, rollout continuations, and training batches [README.md:73]().

Sources: [README.md:73](), [slime/ray/rollout.py:35-129]()

---

## Bidirectional Data Flow and Weight Synchronization

The execution loop coordinates state transitions, rollout execution, model training steps, and weight updates between the training backend and rollout managers [train.py:13-102](), [slime/ray/rollout.py:35-129]().

Title: "Main Training Loop Data Flow"
```mermaid
sequenceDiagram
    participant TM as "MegatronTrainRayActor<br/>(actor.py)"
    participant RM as "RolloutManager<br/>(rollout.py)"
    
    Note over TM,RM: "Initial Weight Synchronization"
    TM->>RM: "update_weights()"
    
    loop For each rollout iteration
        RM->>RM: "generate_rollout() / generate tasks"
        RM-->>TM: "rollout_data / payload ref"
        
        Note over TM: "Training Step & Loss Computation"
        TM->>TM: "Forward/Backward & Optimizer Step"
        
        Note over TM: "Weight Update & Synchronization"
        TM->>RM: "update_weights (full or delta via nccl/disk)"
    end
```
Sources: [slime/utils/arguments.py:151-164](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-159]()

1.  **Iterative Generation and Training**: The rollout manager (`RolloutManager`) samples prompts from the data source, invokes generation functions, and produces rollout batches [slime/ray/rollout.py:87-129]().
2.  **Training Consumption**: The Megatron training actor consumes the batch data, computes log probabilities, advantages, and policy/value losses, and executes optimizer steps [slime/backends/megatron_utils/actor.py:63-159]().
3.  **Weight Push**: Following model updates, weights are synchronized back to the rollout engines using either full or delta update modes over NCCL or disk transport [slime/utils/arguments.py:151-164]().

Sources: [slime/utils/arguments.py:151-164](), [slime/ray/rollout.py:35-129](), [slime/backends/megatron_utils/actor.py:63-159]()

---

# Page: Ray Orchestration and Resource Management

# Ray Orchestration and Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [slime/ray/utils.py](slime/ray/utils.py)
- [slime/utils/accelerator/__init__.py](slime/utils/accelerator/__init__.py)
- [slime/utils/accelerator/npu.py](slime/utils/accelerator/npu.py)
- [slime/utils/accelerator/supa.py](slime/utils/accelerator/supa.py)
- [tests/test_accelerator.py](tests/test_accelerator.py)
- [train.py](train.py)

</details>





## Purpose and Scope

This page documents slime's Ray-based distributed resource orchestration system, which manages GPU allocation, placement groups, and actor scheduling across training and rollout workloads. The orchestration layer acts as a bridge between high-level RL training loops (`[train.py:13-102]().`) and low-level distributed backends (`Megatron-LM` and `SGLang`), utilizing Ray `PlacementGroups` (`[slime/ray/placement_group.py:45-101]().`) to reserve and assign GPUs, and configuring worker actors (`[slime/ray/actor_group.py:16-147]()`, `[slime/ray/train_actor.py:25-126]().`) for execution.

Sources: `[train.py:1-133]`, `[slime/ray/placement_group.py:1-154]`, `[slime/ray/actor_group.py:1-147]`, `[slime/ray/train_actor.py:1-127]`, `[slime/ray/utils.py:1-76]()`

---

## Placement Group Architecture and GPU Discovery

The slime framework creates a centralized Ray `PlacementGroup` with a `PACK` strategy to reserve all required GPUs upfront. This ensures physical colocation on the same nodes when possible, minimizing cross-node communication overhead.

### Placement Group Creation and Bundle Discovery Flow

Title: "Placement Group Creation and Bundle Discovery Flow"

```mermaid
graph TB
    subgraph "Driver_Initialization"
        ParseArgs["slime.utils.arguments.parse_args"] --> CreatePG["slime.ray.placement_group.create_placement_groups"]
        CreatePG --> CalcLayout["slime.ray.placement_group._get_placement_group_layout"]
        CalcLayout --> PackPG["slime.ray.placement_group._create_placement_group"]
    end
    
    subgraph "GPU_Discovery_Phase"
        PackPG --> InfoActorNode["slime.ray.placement_group.InfoActor"]
        InfoActorNode --> GetIPs["InfoActor.get_ip_and_gpu_id"]
        GetIPs --> SortBundles["slime.ray.placement_group.sort_key"]
        SortBundles --> ReorderBundles["pg_reordered_bundle_indices"]
    end
    
    subgraph "Resource_Partitioning"
        ReorderBundles --> ActorPG["actor placement group"]
        ReorderBundles --> CriticPG["critic placement group"]
        ReorderBundles --> RolloutPG["rollout placement group"]
    end
```

**Sources**: `[slime/ray/placement_group.py:18-154]`, `[train.py:130-132]()`

The placement group creation process in `_create_placement_group` consists of:
1.  **Total GPU Calculation**: Computes the sum of training (actor + critic) and rollout GPUs using `_get_placement_group_layout` based on flags like `--colocate`, `--use-critic`, and `--rollout-num-gpus` `[slime/ray/placement_group.py:103-121]()`.
2.  **Bundle Creation**: Allocates bundles containing `{"GPU": 1, "CPU": 1}` with strategy `"PACK"` `[slime/ray/placement_group.py:45-51]()`.
3.  **Discovery via `InfoActor`**: Spawns temporary `InfoActor` instances on each bundle to query physical node IPs and GPU IDs via `get_ip_and_gpu_id()` `[slime/ray/placement_group.py:18-22]`, `[slime/ray/placement_group.py:73-86]()`.
4.  **Deterministic Sorting**: Uses `sort_key` to sort bundles by IP address/hostname and GPU ID to guarantee stable rank assignments `[slime/ray/placement_group.py:24-42]`, `[slime/ray/placement_group.py:87-91]()`.

Sources: `[slime/ray/placement_group.py:18-101]()`

---

## Resource Calculation and Allocation Modes

The total number of GPUs allocated and the partitioning strategy depend on the execution mode flags:

| Mode | Formula / Logic (`_get_placement_group_layout`) | Description |
| :--- | :--- | :--- |
| **Normal (Separated)** | `actor_num_gpus + rollout_num_gpus` | Training and rollout occupy separate GPU allocations (`[slime/ray/placement_group.py:120]()`). |
| **Colocate** | `max(actor_num_gpus, args.rollout_num_gpus)` | Rollout engines and training actors share the same physical GPUs (`[slime/ray/placement_group.py:117-118]()`). |
| **Debug Train Only** | `actor_num_gpus` | Excludes rollout resources entirely (`[slime/ray/placement_group.py:106-107]()`). |
| **Debug Rollout Only** | `rollout_num_gpus` | Allocates only rollout resources (`[slime/ray/placement_group.py:114-115]()`). |
| **Rollout External** | `actor_num_gpus` | Uses pre-launched external rollout endpoints (`[slime/ray/placement_group.py:109-112]()`). |

Sources: `[slime/ray/placement_group.py:103-154]()`

---

## Training Actor Group Allocation and Initialization

The `RayTrainGroup` class (`[slime/ray/actor_group.py:16-147]().`) manages training worker actors (such as `MegatronTrainRayActor`), handling environment variable injection, distributed master discovery, and worker instantiation.

### Training Group and Worker Execution Flow

Title: "Training Group and Worker Execution Flow"

```mermaid
graph TB
    subgraph "Group_Management"
        InitGroup["RayTrainGroup.__init__"] --> AllocGPUs["RayTrainGroup._allocate_gpus_for_actor"]
        AllocGPUs --> CreateMaster["TrainRayActor (rank 0)"]
    end
    
    subgraph "Master_Discovery"
        CreateMaster --> GetAddr["TrainRayActor.get_master_addr_and_port"]
        GetAddr --> CreateWorkers["TrainRayActor (ranks 1..N-1)"]
    end
    
    subgraph "Actor_Lifecycle"
        CreateWorkers --> ActorInit["TrainRayActor.init"]
        ActorInit --> TrainLoop["RayTrainGroup.async_train"]
    end
```

**Sources**: `[slime/ray/actor_group.py:35-147]`, `[slime/ray/train_actor.py:25-73]()`

### Distributed Master Discovery and Environment Variables

1.  **Rank 0 Bootstrap**: `RayTrainGroup._allocate_gpus_for_actor` instantiates Rank 0 first `[slime/ray/actor_group.py:123-131]()`. Rank 0 establishes a master address and port (falling back to a random port between 20,000 and 21,000 via `_get_current_node_ip_and_free_port`) `[slime/ray/train_actor.py:34-36]()`.
2.  **Peer Connection**: Subsequent ranks retrieve master credentials via `ray.get(actor.get_master_addr_and_port.remote())` and bind using standard PyTorch distributed environment variables (`MASTER_ADDR`, `MASTER_PORT`, `WORLD_SIZE`, `RANK`, `LOCAL_RANK`) `[slime/ray/actor_group.py:132-134]`, `[slime/ray/train_actor.py:38-45]()`.
3.  **Environment Config**: `add_default_ray_env_vars` injects default environment variables like `RAY_USE_UVLOOP=0` and `SGLANG_JIT_KERNEL_EXTRA_PATH` for custom JIT kernels `[slime/ray/utils.py:29-45]()`. If `--offload-train` is specified, `torch_memory_saver` dynamic libraries are preloaded via `LD_PRELOAD` `[slime/ray/actor_group.py:78-99]()`.

Sources: `[slime/ray/actor_group.py:35-147]`, `[slime/ray/train_actor.py:25-46]`, `[slime/ray/utils.py:29-46]()`

---

## Accelerator Backend and Hardware Environment

The `TrainRayActor.init` method (`[slime/ray/train_actor.py:47-73]().`) sets up the backend device and process group:
*   **Device Binding**: Resolves local device IDs via `accelerator.set_device` based on `LOCAL_RANK` `[slime/ray/train_actor.py:55-56]()`. The `accelerator` abstraction layer supports CUDA, MUSA (`mccl`), NPU (`hccl`), and SUPA (`bccl`) uniformly `[slime/utils/accelerator/__init__.py:1-6]`, `[slime/utils/accelerator/npu.py:26-30]`, `[slime/utils/accelerator/supa.py:32-36]()`.
*   **Process Group Initialization**: Invokes `dist.init_process_group` with the selected backend and timeout settings `[slime/ray/train_actor.py:63-68]()`.
*   **NUMA Affinity**: Configures CPU affinity using `pynvml` on NVIDIA platforms (skipped on ROCm/HIP) to optimize host-device memory bandwidth `[slime/ray/train_actor.py:74-90]()`.

Sources: `[slime/ray/train_actor.py:47-95]`, `[slime/utils/accelerator/__init__.py:1-6]()`

---

## Colocation and Asynchronous Execution Modes

The training driver loop (`[train.py:13-102]().`) coordinates execution between rollout generation and gradient updates.

### Colocation Execution Flow

When `--colocate` is enabled, training and inference engines share the same physical GPUs:
1.  **Generation**: `rollout_manager.generate.remote()` executes inference `[train.py:51]()`.
2.  **Rollout Offload**: If configured, KV caches or weights are offloaded or onloaded (`rollout_manager.offload.remote()`, `onload_weights.remote()`, `onload_kv.remote()`) `[train.py:30-31]`, `[train.py:53-54]`, `[train.py:87-88]`, `[train.py:96-97]()`.
3.  **Training Step**: Actor and critic models execute `async_train()` `[train.py:61]`, `[train.py:63]`, `[train.py:67]()`.
4.  **Memory Clearing**: Non-offload runs invoke `actor_model.clear_memory()` or `critic_model.clear_memory()` to free VRAM for the alternate workload `[train.py:37-45]()`.
5.  **Weight Synchronization**: Weights are updated via `actor_model.update_weights()` before resuming rollout admission `[train.py:90-94]()`.

Sources: `[train.py:13-102]()`

---

## Resource Management Summary

| Component | Class / Module | Resource Allocation & Strategy |
| :--- | :--- | :--- |
| **Training Worker** | `TrainRayActor` (`[slime/ray/train_actor.py:25]()`) | 1 GPU, 1 CPU per rank via placement group bundle `[slime/ray/actor_group.py:124-131]()` |
| **Training Group** | `RayTrainGroup` (`[slime/ray/actor_group.py:16]()`) | Manages world size processes, allocating `0.4` CPU per actor for scheduling `[slime/ray/placement_group.py:172]()` |
| **Discovery Actor** | `InfoActor` (`[slime/ray/placement_group.py:18]()`) | Transient Ray actor occupying 1 GPU to query node IP and device ID `[slime/ray/placement_group.py:18-21]()` |
| **Rollout Engine** | `SGLangEngine` / `RolloutManager` | Configured via TP/PP dimensions and rollout placement group bundles `[slime/ray/placement_group.py:143-149]()` |

Sources: `[slime/ray/placement_group.py:18-177]`, `[slime/ray/actor_group.py:16-134]`, `[slime/ray/train_actor.py:25-73]()`

---

# Page: Training Loop Execution

# Training Loop Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/straw.md](docs/en/advanced/straw.md)
- [docs/zh/advanced/straw.md](docs/zh/advanced/straw.md)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [slime/rollout/fully_async_distributed.py](slime/rollout/fully_async_distributed.py)
- [slime/rollout/fully_async_rollout.py](slime/rollout/fully_async_rollout.py)
- [tests/test_distributed_rollout.py](tests/test_distributed_rollout.py)
- [tests/test_fully_async_rollout.py](tests/test_fully_async_rollout.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This document describes the execution flow of training loops in `slime`, detailing how rollout generation, model training, weight synchronization, and evaluation are orchestrated across distributed Ray actors. It covers synchronous, standard asynchronous, and fully asynchronous execution patterns.

For details on specific subsystems referenced here, see:
- Training backend implementation: [5. Training System (Megatron Backend)]()
- Rollout generation mechanics: [6. Rollout System]()
- Weight synchronization details: [7. Weight Synchronization System]()
- Configuration system: [4. Configuration System]()

Sources: [train.py:10-104](), [slime/ray/actor_group.py:33-56]()

---

## Core Training Loop Components

The training loop coordinates three primary Ray actor groups:

| Component | Class | File | Responsibility |
|-----------|-------|------|----------------|
| **Rollout Manager** | `RolloutManager` | [slime/ray/rollout.py:35-151]() | Orchestrates data generation via SGLang engines and manages the generation lifecycle. |
| **Actor Model** | `RayTrainGroup` | [slime/ray/actor_group.py:16-159]() | Executes policy model training across distributed workers using Megatron-LM. |
| **Critic Model** | `RayTrainGroup` | [slime/ray/actor_group.py:16-159]() | Executes value model training for RL algorithms (optional). |

The training loop entry points are:
- **Synchronous**: [train.py:13-102]() - `train()` function.
- **Asynchronous**: [train_async.py:10-76]() - `train()` function.
- **Fully Asynchronous Rollout**: [slime/rollout/fully_async_rollout.py:78-101]() - `AsyncRolloutWorker` background thread loop.

Sources: [train.py:13-102](), [slime/ray/actor_group.py:16-159](), [slime/ray/rollout.py:35-151](), [slime/rollout/fully_async_rollout.py:78-101]()

---

## Training Loop Initialization

Before entering the main training loop, the system performs resource allocation and model setup.

### Initialization Flow (Natural Language to Code Entity Space)

```mermaid
graph TB
    ParseArgs["parse_args()\ntrain.py:131"]
    CreatePG["create_placement_groups(args)\nslime/ray/placement_group.py:123-154"]
    CreateRM["create_rollout_manager(args, restore_plan)\ntrain.py:110"]
    CreateModels["create_training_models(args, pgs, rollout_manager)\ntrain.py:16"]
    
    InitActors["RayTrainGroup._allocate_gpus_for_actor()\nslime/ray/actor_group.py:62-146"]
    InitBackend["TrainRayActor.init()\nslime/ray/train_actor.py:47-73"]
    MegatronInit["MegatronTrainRayActor.init()\nslime/backends/megatron_utils/actor.py:62-125"]
    
    UpdateWeights["actor_model.update_weights()\ntrain.py:22"]
    
    StartLoop["Enter Training Loop\ntrain.py:47"]
    
    ParseArgs --> CreatePG
    CreatePG --> CreateRM
    CreateRM --> CreateModels
    
    CreateModels --> InitActors
    InitActors --> InitBackend
    InitBackend --> MegatronInit
    
    MegatronInit --> UpdateWeights
    UpdateWeights --> StartLoop
```

Sources: [train.py:16-131](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:62-146](), [slime/ray/train_actor.py:47-73](), [slime/backends/megatron_utils/actor.py:62-125]()

**Key initialization steps:**

1. **Placement Groups**: Allocate GPU bundles for actors and rollout engines via `create_placement_groups` [slime/ray/placement_group.py:123-154](). This handles logic for colocation vs. separate GPU pools based on `--colocate` [slime/ray/placement_group.py:117-119]().
2. **Rollout Manager**: Initialize `RolloutManager` Ray actor and calculate rollouts per epoch [slime/ray/rollout.py:44-151]().
3. **Training Models**: Create `RayTrainGroup` for actor/critic via `create_training_models` [slime/ray/actor_group.py:35-159]().
4. **Backend Initialization**: `TrainRayActor.init` initializes the distributed process group [slime/ray/train_actor.py:47-73](). The specialized `MegatronTrainRayActor.init` further initializes the model, optimizer, and weight backup systems [slime/backends/megatron_utils/actor.py:62-125]().
5. **Initial Weight Sync**: Synchronize initial model weights to SGLang engines via `actor_model.update_weights()` [train.py:22]().

Sources: [train.py:16-131](), [slime/ray/placement_group.py:123-154](), [slime/ray/actor_group.py:35-159](), [slime/ray/train_actor.py:47-73](), [slime/backends/megatron_utils/actor.py:62-125]()

---

## Synchronous Training Loop Structure

The synchronous training loop executes operations sequentially with explicit blocking via `ray.get()`:

```mermaid
sequenceDiagram
    participant Main as "train.py\nMain Process"
    participant RM as "RolloutManager"
    participant AM as "Actor Model\nRayTrainGroup"
    participant CM as "Critic Model\nRayTrainGroup"
    
    Note over Main: "For rollout_id in range(start, num_rollout)"
    
    opt Evaluation Before Train
        Main->>RM: "eval.remote(rollout_id)"
        RM-->>Main: "ray.get() blocks"
    end
    
    Main->>RM: "generate.remote(rollout_id)"
    Note over RM: "Sample, Generate, Reward, Post-process"
    RM-->>Main: "rollout_data_ref (ObjectRef)"
    
    opt Offload Rollout
        Main->>RM: "offload.remote()"
        RM-->>Main: "ray.get() blocks"
    end
    
    opt Use Critic
        Main->>CM: "async_train(rollout_id, rollout_data_ref)"
        CM-->>Main: "ray.get() blocks"
    end
    
    Main->>AM: "async_train(rollout_id, rollout_data_ref)"
    AM-->>Main: "ray.get() blocks"
    
    opt Save
        Main->>AM: "save_model(rollout_id)"
        Main->>CM: "save_model(rollout_id)"
    end
    
    Main->>Main: "offload_train(actor_trains)"
    
    opt Onload Rollout
        Main->>RM: "onload_weights.remote()"
        Main->>AM: "update_weights()"
        Main->>RM: "onload_kv.remote()"
    end
```

Sources: [train.py:47-97]()

**Synchronous loop characteristics:**
- Phases complete sequentially [train.py:47-97]().
- `ray.get()` calls block until remote operations finish [train.py:49-71]().
- Memory offloading via `offload_train` prevents OOM when using `--colocate` mode by calling `clear_memory()` on models [train.py:37-45]().
- Weight updates occur every iteration by default via `actor_model.update_weights()` [train.py:22]().

Sources: [train.py:37-97]()

---

## Asynchronous Training

Slime provides optimized loops to overlap generation and training, maximizing GPU utilization.

### Standard Asynchronous Loop
In `train_async.py`, the next rollout generation is triggered before the current training step begins.

```mermaid
sequenceDiagram
    participant Main as "train_async.py\nMain Process"
    participant RM as "RolloutManager"
    participant AM as "Actor Model\nRayTrainGroup"
    
    Note over Main: "Start first rollout: rollout_data_next_future"
    
    Note over Main: "For rollout_id in range(start, num_rollout)"
    
    Main->>Main: "rollout_data_curr_ref = ray.get(rollout_data_next_future)"
    
    opt Not Last
        Main->>RM: "generate.remote(rollout_id + 1)"
        Note over RM: "Async: Start NEXT rollout"
    end
    
    Main->>AM: "async_train(rollout_id, rollout_data_curr_ref)"
    Note over AM: "Overlaps with next generation"
    AM-->>Main: "ray.get() blocks"
    
    opt Update Weights Interval
        Main->>Main: "Sync next rollout before update"
        Main->>AM: "update_weights()"
    end
```

Sources: [train_async.py:11-75]()

**Asynchronous loop characteristics:**
- Next rollout generation starts while current training executes [train_async.py:39-40]().
- Weight updates require synchronization: the system waits for the next rollout generation to finish before updating weights to prevent inconsistent parameters during generation [train_async.py:66-70]().
- This mode is incompatible with `--colocate` mode as it requires separate GPU pools for training and inference [train_async.py:11]().

Sources: [train_async.py:11-75]()

### Fully Asynchronous Rollout Pattern
To further decouple generation constraints from rollout batch boundaries, `slime` supports a fully asynchronous rollout mode via `AsyncRolloutWorker` [slime/rollout/fully_async_rollout.py:78-101](). A background thread and asyncio loop maintain a fixed pool of in-flight trajectories across rollout boundaries, ensuring training never blocks on the slowest in-flight sample [slime/rollout/fully_async_rollout.py:1-24](). Completed groups accumulate in an output queue while backpressure management halts prompt pulling when the queue reaches concurrency limits [slime/rollout/fully_async_rollout.py:142-159]().

Sources: [slime/rollout/fully_async_rollout.py:1-170](), [tests/test_fully_async_rollout.py:1-175]()

---

## Training Iteration Phases

### Phase 1: Rollout Generation
**Entry point:** `RolloutManager.generate(rollout_id)` called via Ray remote [train.py:51]().

The generation phase involves sampling from the data source, sending requests to SGLang engines, and reward computation. 

**Rollout Execution Details:**
- Rollout data is returned as a `RolloutBatch` object ref [train.py:51]().
- Tensors are prepared for training; `MegatronTrainRayActor.train` receives a `rollout_data_ref` which is processed locally via `process_rollout_data` [slime/utils/data.py]() / [slime/backends/megatron_utils/actor.py]().
- For CP (Context Parallelism) awareness, log probabilities are sliced or gathered according to the configured strategy [slime/backends/megatron_utils/cp_utils.py:42-42]().

Sources: [train.py:51](), [slime/backends/megatron_utils/actor.py:62-200]()

### Phase 2: Model Training
**Entry point:** `RayTrainGroup.async_train(rollout_id, rollout_data_ref)` [slime/ray/actor_group.py:148-158]().

### Training Execution (Code Entity Space)

```mermaid
graph TB
    TrainGroup["RayTrainGroup.async_train()\nslime/ray/actor_group.py:148-158"]
    ActorTrain["MegatronTrainRayActor.train()\nslime/backends/megatron_utils/actor.py"]
    Wake["MegatronTrainRayActor.wake_up()\nslime/backends/megatron_utils/actor.py"]
    TrainFunc["train()\nslime/backends/megatron_utils/model.py:53"]
    
    TrainGroup --> ActorTrain
    ActorTrain --> Wake
    ActorTrain --> TrainFunc
```

Sources: [slime/ray/actor_group.py:148-158](), [slime/backends/megatron_utils/actor.py:62-200](), [slime/backends/megatron_utils/model.py:53-53]()

**Key operations:**
- **Offloading Management**: If `--offload-train` is enabled, the actor uses `torch_memory_saver` via `LD_PRELOAD` to handle CPU backup [slime/ray/actor_group.py:78-99](). `wake_up()` and `sleep()` manage the active state of the training actor by reloading process groups and clearing memory [slime/backends/megatron_utils/actor.py:62-170]().
- **Training Step**: The `train` function in the Megatron backend executes the actual training iterations, iterating over micro-batches and computing losses [slime/backends/megatron_utils/model.py:53-53]().
- **Data Iteration**: The training step utilizes `DataIterator` to generate CP-ready micro-batches with packed sequence parameters [slime/backends/megatron_utils/data.py:43-43]().
- **Loss Computation**: The system dispatches to various RL loss functions (PPO, GRPO, REINFORCE++, etc.) in `slime/backends/megatron_utils/loss.py`. It calculates advantages and returns using utilities like `compute_advantages_and_returns` [slime/backends/megatron_utils/loss.py:47-47]().

Sources: [slime/ray/actor_group.py:78-158](), [slime/backends/megatron_utils/actor.py:62-170](), [slime/backends/megatron_utils/model.py:53-53](), [slime/backends/megatron_utils/data.py:43-43](), [slime/backends/megatron_utils/loss.py:47-47]()

---

### Phase 3: Weight Synchronization
**Entry point:** `RayTrainGroup.update_weights()` or actor direct update calls [train.py:22]().

Weight synchronization ensures SGLang engines use the latest trained parameters:
- **Local Update**: Weights are synchronized within the training group [train.py:22]().
- **Updater Dispatch**: Depending on configuration, the system uses `create_weight_updater` to push weights to SGLang engines [slime/backends/megatron_utils/actor.py:152-158]().
- **Interval Control**: In asynchronous mode, updates are governed by update intervals [train_async.py]().
- **Delta Sync**: If `--update-weight-mode=delta` is set, only changed bytes are shipped via disk transport [slime/utils/arguments.py:145-153]().

Sources: [train.py:22](), [slime/backends/megatron_utils/actor.py:152-158](), [slime/utils/arguments.py:145-153]()

---

## Memory Management and Offloading

Slime manages memory by offloading models when not in use, especially in `--colocate` mode where training and inference share GPUs.

| Method | Role | File | Action |
|--------|------|------|--------|
| `sleep()` | Megatron Actor | [slime/backends/megatron_utils/actor.py]() | Pauses `torch_memory_saver` and destroys process groups to free memory. |
| `wake_up()` | Megatron Actor | [slime/backends/megatron_utils/actor.py]() | Resumes `torch_memory_saver` and reloads process groups. |
| `offload()` | RayTrainGroup | [slime/ray/actor_group.py]() | Triggers the `sleep` command across all actors in the group. |
| `onload()` | RayTrainGroup | [slime/ray/actor_group.py]() | Triggers the `wake_up` command across all actors in the group. |
| `clear_memory()` | Megatron Actor | [slime/ray/train_actor.py:96-102]() | Performs explicit cache clearing and garbage collection. |

Sources: [slime/backends/megatron_utils/actor.py:62-200](), [slime/ray/actor_group.py:16-159](), [train.py:37-45](), [slime/ray/train_actor.py:96-102]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)

</details>



The Configuration System consolidates configuration options from three distinct sources: Megatron-LM training arguments, SGLang inference engine arguments, and SLIME-specific RL training parameters. This system serves as cyclical truth for runtime configuration across training orchestration, rollout generation, and data management subsystems.

---

## 4.1 Argument System Overview

The argument parsing architecture follows a three-tier design: base Megatron-LM arguments, SGLang arguments prefixed for namespacing, and SLIME-specific cluster, algorithm, and data arguments. These are unified through `get_slime_extra_args_provider()` [slime/utils/arguments.py:36](), which returns a builder function appending all custom argument groups to the parser.

```mermaid
graph TB
    subgraph ConfigSources["Configuration Sources"]
        MegatronArgs["Megatron Args<br/>--tensor-model-parallel-size<br/>--pipeline-model-parallel-size"]
        SGLangArgs["SGLang Args<br/>sglang_parse_args() [slime/backends/sglang_utils/arguments.py:11]"]
        SlimeArgs["Slime Args<br/>--colocate, --offload<br/>--rollout-batch-size"]
    end
    
    subgraph Provider["Argument Provider Layer"]
        GetProvider["get_slime_extra_args_provider() [slime/utils/arguments.py:36]"]
        AddSlime["add_slime_arguments() [slime/utils/arguments.py:37]"]
        ResetArg["reset_arg() [slime/utils/arguments.py:20]"]
    end
    
    subgraph Components["Runtime Actors"]
        TrainActor["MegatronTrainRayActor.init() [slime/backends/megatron_utils/actor.py:64]"]
        RolloutMgr["RolloutManager Ray Actor [slime/ray/rollout.py:36]"]
    end
    
    MegatronArgs --> ResetArg
    SGLangArgs --> AddSlime
    SlimeArgs --> AddSlime
    ResetArg --> GetProvider
    AddSlime --> GetProvider
    GetProvider --> TrainActor
    GetProvider --> RolloutMgr
```
*Figure 4.1: Three-tier argument parsing and flow into system actors.*

For details on the three-tier argument parsing system, validation logic, and argument merging, see [Argument System Overview](#4.1).

Sources: [slime/utils/arguments.py:1-106](), [slime/backends/sglang_utils/arguments.py:1](), [slime/backends/megatron_utils/actor.py:64](), [slime/ray/rollout.py:36]()

---

## 4.2 Cluster and Resource Configuration

Resource allocation for distributed actors, critics, and rollout engines is managed via Ray placement groups and command-line flags such as `--actor-num-nodes`, `--actor-num-gpus-per-node`, and `--rollout-num-gpus` [slime/utils/arguments.py:40-44](). Colocated mode (`--colocate`) allows training actors and inference engines to share physical GPUs by automatically enabling CPU offloading (`--offload-train`, `--offload-rollout`) during alternating execution phases [slime/utils/arguments.py:72-100]().

```mermaid
graph LR
    subgraph CLI["Cluster Parameters"]
        ActorNodes["--actor-num-nodes [slime/utils/arguments.py:40]"]
        RolloutGPUs["--rollout-num-gpus [slime/utils/arguments.py:46]"]
        Colocate["--colocate [slime/utils/arguments.py:72]"]
    end
    
    subgraph Allocation["Resource Management"]
        RayPG["Ray PlacementGroup"]
        TrainActor["MegatronTrainRayActor [slime/backends/megatron_utils/actor.py:62]"]
        SGLActor["SGLangEngine [slime/backends/sglang_utils/sglang_engine.py:132]"]
    end
    
    ActorNodes --> RayPG
    RolloutGPUs --> RayPG
    Colocate --> TrainActor
    Colocate --> SGLActor
```
*Figure 4.2: Cluster resource allocation and colocation mapping.*

For details on resource allocation, colocated mode execution, and multi-node deployment topologies, see [Cluster and Resource Configuration](#4.2).

Sources: [slime/utils/arguments.py:38-105](), [slime/backends/megatron_utils/actor.py:62](), [slime/backends/sglang_utils/sglang_engine.py:132]()

---

## 4.3 Training Backend Configuration

The training backend configuration wraps Megatron-LM parameters, controlling tensor, pipeline, and context parallelism, activation recomputation, and checkpoint management. Role-based overrides for actors and critics are supported via configuration paths which inject specific parameter updates into the training backend.

| Parameter Category | Key Arguments | Target Code Entity |
|---|---|---|
| Parallelism | `--tensor-model-parallel-size`, `--pipeline-model-parallel-size` | `mpu` [slime/backends/megatron_utils/actor.py:11]() |
| Weight Sync | `--update-weight-mode`, `--update-weight-transport` | `TensorBackuper` [slime/backends/megatron_utils/actor.py:41]() |
| Checkpointing | `--load`, `--save`, `--ckpt-step` | `load_checkpoint` [slime/backends/megatron_utils/actor.py:42]() |

For details on Megatron-specific parameters, parallelism strategies, and role-based overrides, see [Training Backend Configuration](#4.3).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:11](), [slime/backends/megatron_utils/actor.py:41](), [slime/backends/megatron_utils/actor.py:42]()

---

## 4.4 Rollout and SGLang Configuration

Rollout generation relies on SGLang integration, configured via command-line arguments and multi-model deployments. Sampling controls such as `--rollout-temperature` and `--rollout-top-p` dictate generation behaviors, while top-p token tracking handles custom sampling parameter requirements [slime/rollout/sglang_rollout.py:99-112]().

```mermaid
graph TB
    subgraph SGLangConfig["Rollout Configuration"]
        GenArgs["--rollout-temperature<br/>--rollout-top-p"]
    end
    
    subgraph Execution["Rollout Subsystem"]
        RM["RolloutManager [slime/ray/rollout.py:36]"]
        Engine["SGLangEngine [slime/backends/sglang_utils/sglang_engine.py:132]"]
        State["GenerateState [slime/rollout/sglang_rollout.py:84]"]
    end
    
    GenArgs --> State
    State --> Engine
    RM --> Engine
```
*Figure 4.3: SGLang rollout configuration and generation state integration.*

For details on SGLang configuration, server groups, router settings, and external rollout engines, see [Rollout and SGLang Configuration](#4.4).

Sources: [slime/utils/arguments.py:1-165](), [slime/ray/rollout.py:36-151](), [slime/rollout/sglang_rollout.py:84-112](), [slime/backends/sglang_utils/sglang_engine.py:132]()

---

## 4.5 RL Algorithm Configuration

The RL algorithm configuration governs policy optimization strategies including GRPO, PPO, and REINFORCE++. Parameters such as advantage estimation configurations and clipping thresholds define objective function properties handled by policy utilities and loss computation modules [slime/backends/megatron_utils/actor.py:47-53]().

| Argument Category | Key Parameters | Target Code Entity |
|---|---|---|
| Advantage Estimation | `--advantage-estimator` | `compute_advantages_and_returns` [slime/backends/megatron_utils/actor.py:48]() |
| Policy Loss & KL | `--kl-coef`, `--eps-clip` | `get_log_probs_and_entropy` [slime/backends/megatron_utils/actor.py:51]() |

For details on algorithm selection, hyperparameters, and advantage estimation methods, see [RL Algorithm Configuration](#4.5).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:47-53]()

---

## 4.6 Data and Generation Configuration

Data management arguments specify dataset paths, prompt schema key mappings, and dynamic batching controls. The data iterators and processing routines consume these parameters to format batches for sequence packing and context parallel processing.

```mermaid
graph LR
    subgraph DataArgs["Data Arguments"]
        PromptData["Dataset Paths"]
        InputKey["Input/Label Keys"]
    end
    
    subgraph Pipeline["Data Processing"]
        State["GenerateState [slime/rollout/sglang_rollout.py:84]"]
        Iterator["DataIterator [slime/backends/megatron_utils/actor.py:44]"]
        BatchBuilder["BatchBuilder [slime/ray/rollout.py:129]"]
    end
    
    PromptData --> Iterator
    InputKey --> Iterator
    State --> BatchBuilder
```
*Figure 4.4: Data configuration and micro-batch construction pipeline.*

For details on data format settings, sampling parameters, dynamic batching, and generation control arguments, see [Data and Generation Configuration](#4.6).

Sources: [slime/utils/arguments.py:1-165](), [slime/backends/megatron_utils/actor.py:44](), [slime/ray/rollout.py:129](), [slime/rollout/sglang_rollout.py:84]()

---

# Page: Argument System Overview

# Argument System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/usage.md](docs/en/get_started/usage.md)
- [docs/zh/get_started/usage.md](docs/zh/get_started/usage.md)
- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [tests/test_megatron_argument_validation.py](tests/test_megatron_argument_validation.py)

</details>



## Purpose and Scope

This document details slime's three-tier argument parsing architecture, which coordinates configuration parameters across the Megatron training backend, SGLang rollout engine, and slime Ray orchestration runtime. It covers the multi-phase parsing flow, argument merging strategies, backend extension hooks, and runtime validation.

Sources: `[slime/utils/arguments.py:1-183]`, `[slime/backends/sglang_utils/arguments.py:11-13]`

## Three-Tier Argument Architecture

slime unifies distinct argument systems into a single configuration namespace:

| Tier | Source Namespace | Prefix / Integration Pattern | Core Examples |
|------|-----------------|-----------------------------|----------------|
| **Megatron Arguments** | Megatron-LM training framework | Native / Unprefixed | `--micro-batch-size`, `--global-batch-size`, `--tensor-model-parallel-size` |
| **SGLang Arguments** | SGLang inference engine | `--sglang-` prefix wrapper | `--sglang-tp-size`, `--sglang-mem-fraction-static`, `--sglang-context-length` |
| **Slime Arguments** | RL orchestration & algorithms | Custom `extra_args_provider` | `--rollout-batch-size`, `--actor-num-nodes`, `--colocate`, `--update-weight-mode` |

Sources: `[slime/utils/arguments.py:35-106]`, `[slime/backends/sglang_utils/arguments.py:11-13]`

## Multi-Phase Parsing Flow

The parsing engine handles argument registration and dependency resolution in sequential phases to avoid circular dependencies between framework components.

Title: "Argument Parsing Flow"
```mermaid
graph TB
    Start["parse_args"] --> Phase1["_pre_parse_mode"]
    Phase1 --> Phase1Desc["ExtractModeControllingArgs"]
    Phase1Desc --> Backend{"TrainBackendSelection"}
    
    Backend -->|"train_backend == 'megatron'"| MegatronPath["megatron_parse_args"]
    MegatronPath --> Merge["MergePreParsedArguments"]
    Merge --> Phase3["sglang_parse_args"]
    Phase3 --> Phase4["slime_validate_args"]
    Phase4 --> Return["NamespaceReturn"]
```
Sources: `[slime/utils/arguments.py:1-183]`, `[slime/backends/sglang_utils/arguments.py:11-13]`

## Phase 1: Pre-Parse Mode Detection

The pre-parse phase isolates critical operational flags via a lightweight temporary parser before full subsystem initialization.

- **`--train-backend`**: Selects the training framework backend (`megatron`) `[slime/utils/arguments.py:108-110]`.
- **`--debug-rollout-only`**: Disables training actor startup and runs rollout components exclusively `[slime/backends/megatron_utils/actor.py:72-74]`.

Sources: `[slime/utils/arguments.py:108-110]`, `[slime/backends/megatron_utils/actor.py:72-74]`

## Phase 2: Backend-Specific Argument Parsing

Megatron argument parsing is augmented using the `extra_args_provider` pattern implemented in `get_slime_extra_args_provider()` `[slime/utils/arguments.py:35-37]`.

### Cluster and Training Extensions
- **Cluster Allocation**: Registers parameters such as `--actor-num-nodes` `[slime/utils/arguments.py:40]`, `--rollout-num-gpus` `[slime/utils/arguments.py:46]`, and `--colocate` `[slime/utils/arguments.py:72]`.
- **Weight Synchronization**: Adds arguments for weight update mechanisms including `--update-weight-mode` and `--update-weight-transport` `[slime/utils/arguments.py:151-163]`.
- **Argument Defaults**: Overrides standard Megatron defaults via `reset_arg()` `[slime/utils/arguments.py:20-33]`, configuring distributed backends and timeouts `[slime/utils/arguments.py:103-104]`.

Sources: `[slime/utils/arguments.py:20-106]`, `[slime/utils/arguments.py:151-163]`

## Phase 3: SGLang Argument Integration

SGLang arguments are injected into the shared parser via `sglang_parse_args()` using a prefixing wrapper `[slime/backends/sglang_utils/arguments.py:11-12]`.

- **Namespace Isolation**: Automatically maps CLI arguments to the `--sglang-` prefix while filtering redundant parameters like `tp_size` and `port`.
- **Router Configuration**: Exposes sglang-router flags prefixed with `--router-` (e.g., `--router-balance-abs-threshold`).

Sources: `[slime/backends/sglang_utils/arguments.py:11-12]`

## Phase 4: Validation and Post-Processing

Post-processing validates parameter coherence across engines and populates derived attributes.

- **Parallelism Mapping**: Computes SGLang TP size from `rollout_num_gpus_per_engine` and SGLang PP size.
- **External Engine Discovery**: Applies external rollout configurations via `apply_external_engine_info_to_args()` `[slime/backends/sglang_utils/external.py:13-13]`.

Sources: `[slime/utils/arguments.py:11-13]`, `[slime/backends/sglang_utils/external.py:13-13]`

## Argument Flow: Natural Language to Code Entity Space

Title: "Argument Flow to System Components"
```mermaid
graph TB
    SlimeArgs["get_slime_extra_args_provider"] -.->|"args.role"| MegatronActor["MegatronTrainRayActor.init"]
    MegatronYAML["MegatronRoleConfig"] -.->|"role-specific overrides"| MegatronModel["initialize_model_and_optimizer"]
    SlimeArgs -.->|"args.allgather_cp"| MegatronArgsValidate["_validate_allgather_cp_supported"]
    SlimeArgs -.->|"args.rollout_function_path"| RolloutManager["RolloutManager.__init__"]
    SlimeArgs -.->|"args.eval_function_path"| RolloutManager
    SlimeArgs -.->|"args.data_source_path"| RolloutManager
    SlimeArgs -.->|"args.update_weight_mode"| WeightUpdater["create_weight_updater"]
    SlimeArgs -.->|"args.update_weight_transport"| WeightUpdater
    SlimeArgs -.->|"args.offload_train"| MegatronActorSleep["MegatronTrainRayActor.sleep"]
    SlimeArgs -.->|"args.use_fault_tolerance"| RolloutHealthMonitor["RolloutHealthMonitor"]
```
Sources: `[slime/backends/megatron_utils/actor.py:63-126]`, `[slime/backends/megatron_utils/actor.py:153-159]`, `[slime/ray/rollout.py:36-150]`, `[slime/utils/arguments.py:36-163]`

## Argument Structure Transformation: Runtime Objects

Title: "Argument Transformation to Runtime Objects"
```mermaid
graph LR
    CLI["CLIArguments"] --> MegatronInit["init"]
    CLI --> ModelProv["get_model_provider_func"]
    CLI --> OptSched["OptimizerParamScheduler"]
    ModelProv --> McoreConfig["TransformerConfig"]
    OptSched --> OptConfig["OptimizerConfig"]
    CLI --> DataIterObj["DataIterator"]
    CLI --> RolloutManagerObj["RolloutManager"]
    CLI --> BatchBuilderObj["BatchBuilder"]
    CLI --> DataSourceObj["DataSource"]
    CLI --> GenerateStateObj["GenerateState"]
    CLI --> WeightUpdaterObj["WeightUpdater"]
```
Sources: `[slime/backends/megatron_utils/actor.py:63-126]`, `[slime/ray/rollout.py:36-150]`, `[slime/rollout/sglang_rollout.py:84-122]`, `[slime/backends/megatron_utils/update_weight.py:55-55]`

---

# Page: Cluster and Resource Configuration

# Cluster and Resource Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/usage.md](docs/en/get_started/usage.md)
- [docs/zh/get_started/usage.md](docs/zh/get_started/usage.md)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [tests/test_megatron_argument_validation.py](tests/test_megatron_argument_validation.py)
- [train.py](train.py)

</details>



## Purpose and Scope

The cluster and resource configuration system determines how compute resources are divided, scheduled, and managed across training actors, critics, and rollout inference engines in `slime`. Specifically, it controls:
- Node and GPU counts for training actors, critics, and SGLang rollout engines [slime/utils/arguments.py:39-61]().
- Colocation versus separation execution modes for sharing or isolating GPU hardware [slime/ray/placement_group.py:117-121]().
- Ray placement group scheduling, contiguous bundle allocation, and topology awareness [slime/ray/placement_group.py:45-100]().
- Environment configuration, NUMA affinity, accelerator selection, and memory offloading mechanisms via `torch_memory_saver` [slime/ray/actor_group.py:69-100](), [slime/ray/train_actor.py:47-95]().

Sources: [slime/utils/arguments.py:39-61](), [slime/ray/placement_group.py:45-121](), [slime/ray/actor_group.py:69-100](), [slime/ray/train_actor.py:47-95]()

---

## Core Resource Arguments

Training and rollout resource allocation parameters are defined in `slime/utils/arguments.py` under `get_slime_extra_args_provider` [slime/utils/arguments.py:36-61](). 

### Training and Critic Resource Allocation
- `--actor-num-nodes`: Number of nodes allocated for the training actor group [slime/utils/arguments.py:40]().
- `--actor-num-gpus-per-node`: Number of GPUs per node for training actors [slime/utils/arguments.py:41-43]().
- `--use-critic`: Enables a separate value network (critic), which shares the actor's placement group configuration or runs concurrently depending on colocation and resource settings [slime/ray/placement_group.py:152]().

These parameters dictate the total training world size (`world_size = actor_num_nodes * actor_num_gpus_per_node`) [slime/ray/actor_group.py:63]().

### Rollout Resource Allocation
- `--rollout-num-gpus`: Total number of GPUs required for inference. When using `--colocate`, defaults to `actor_num_gpus_per_node * actor_num_nodes` unless explicitly specified. Set to `0` to launch routers without local SGLang engines [slime/utils/arguments.py:46-55]().
- `--rollout-num-gpus-per-engine`: Number of GPUs per inference engine, corresponding to the tensor parallel size (`tp_size`) in SGLang [slime/utils/arguments.py:56-61]().
- `--num-gpus-per-node`: Number of GPUs per node for rollout, particularly useful when running fewer than 8 GPUs per node under colocated mode [slime/utils/arguments.py:63-70]().

Sources: [slime/utils/arguments.py:36-70](), [slime/ray/placement_group.py:152](), [slime/ray/actor_group.py:63]()

---

## Colocation vs. Separation Modes

### Colocation Mode (`--colocate`)
In colocation mode, training actors and rollout engines share the exact same physical GPUs sequentially [slime/ray/placement_group.py:117-118]().
- Enabled via `--colocate`, which automatically sets `--offload` to true [slime/utils/arguments.py:72-79]().
- The placement group layout computes the required GPU count as `max(actor_num_gpus, rollout_num_gpus)` [slime/ray/placement_group.py:118]().
- Execution alternates between generation and training steps, managed by `train.py` where weights are synchronized before rollout admission resumes [train.py:47-94]().

### Separation Mode (Default)
In separation mode, training actors and rollout engines occupy disjoint GPU pools on the cluster [slime/ray/placement_group.py:120]().
- The placement group layout allocates `actor_num_gpus + rollout_num_gpus` total GPUs, with rollout engines offset by `actor_num_gpus` [slime/ray/placement_group.py:120]().
- This mode permits concurrent or fully asynchronous execution pipelines where generation for subsequent rollout IDs can overlap with training steps.

Sources: [slime/utils/arguments.py:72-79](), [slime/ray/placement_group.py:117-120](), [train.py:47-94]()

---

## Ray Orchestration and Placement Groups

Ray placement groups are established via `create_placement_groups` [slime/ray/placement_group.py:123-154]() to enforce strict packing strategies and deterministic physical GPU assignments. The helper function `_create_placement_group` constructs bundles of `{"GPU": 1, "CPU": 1}` [slime/ray/placement_group.py:50]() with a `"PACK"` strategy [slime/ray/placement_group.py:51](). To ensure topological locality, `InfoActor` queries node IPs and GPU IDs [slime/ray/placement_group.py:18-21](), which are then sorted via `sort_key` [slime/ray/placement_group.py:24-42]().

### Placement Group Allocation and Layout Mapping

```mermaid
graph TD
    PlacementGroupAllocation["PlacementGroupAllocation"] --> create_placement_groups["create_placement_groups"]
    GPUResourceBundles["GPUResourceBundles"] --> _create_placement_group["_create_placement_group"]
    _create_placement_group --> InfoActor["InfoActor"]
    TopologyAwareSorting["TopologyAwareSorting"] --> sort_Key["sort_key"]
    _create_placement_group --> sort_Key
    _get_placement_group_layout["_get_placement_group_layout"] --> create_placement_groups
```
Sources: [slime/ray/placement_group.py:18-154]()

---

## Actor Group and Engine Allocation

Training actors are managed through `RayTrainGroup` in `slime/ray/actor_group.py` [slime/ray/actor_group.py:16](). `allocate_train_group` instantiates the actor group [slime/ray/placement_group.py:157-177](), where `_allocate_gpus_for_actor` sets up environment variables (`NCCL_CUMEM_ENABLE`, `LD_PRELOAD` for `torch_memory_saver`) [slime/ray/actor_group.py:69-100]() and schedules individual `MegatronTrainRayActor` instances using `PlacementGroupSchedulingStrategy` [slime/ray/actor_group.py:124-131]().

The `RolloutManager` class manages the rollout and generation lifecycle, interacting with training actors via `register_training_actors` [slime/ray/actor_group.py:138-140]().

### Actor Group Allocation and Scheduling

```mermaid
graph TD
    TrainingActorGroup["TrainingActorGroup"] --> RayTrainGroup["RayTrainGroup"]
    ActorGPUAllocation["ActorGPUAllocation"] --> _allocate_gpus_for_actor["_allocate_gpus_for_actor"]
    _allocate_gpus_for_actor --> MegatronTrainRayActor["MegatronTrainRayActor"]
    DistributedProcessInit["DistributedProcessInit"] --> TrainRayActor_init["TrainRayActor.init"]
    RolloutEngineManagement["RolloutEngineManagement"] --> RolloutManager["RolloutManager"]
    RolloutManager --> register_training_actors["register_training_actors"]
```
Sources: [slime/ray/actor_group.py:16-140](), [slime/ray/train_actor.py:47-69](), [slime/ray/placement_group.py:157-177]()

---

## Memory Management and Offloading

To handle memory constraints in large-scale RL runs, `TrainRayActor` and `RayTrainGroup` integrate memory-saving features:
- When `--offload-train` is active, `_allocate_gpus_for_actor` injects dynamic libraries via `LD_PRELOAD` (`torch_memory_saver`) to page out weights and optimizer states during rollout phases [slime/ray/actor_group.py:78-99]().
- `TrainRayActor.init()` initializes PyTorch distributed groups with configurable timeouts (`args.distributed_timeout_minutes`) and sets NUMA affinity via `pynvml` when available [slime/ray/train_actor.py:47-95]().
- `TrainRayActor.clear_memory()` invokes garbage collection and empty cache routines to reclaim VRAM between execution phases [slime/ray/train_actor.py:96-102]().

Sources: [slime/ray/actor_group.py:78-99](), [slime/ray/train_actor.py:47-102]()

---

## Cluster Configuration Reference Table

| Configuration Parameter | Default / Type | Code Reference | Description |
| :--- | :--- | :--- | :--- |
| `--actor-num-nodes` | int (`1`) | [slime/utils/arguments.py:40]() | Number of compute nodes for training actors |
| `--actor-num-gpus-per-node` | int (`8`) | [slime/utils/arguments.py:41-43]() | Number of GPUs per node for training actors |
| `--rollout-num-gpus` | int (`None`) | [slime/utils/arguments.py:46-55]() | Total GPUs allocated for rollout inference engines. Set to `0` to launch routers without local SGLang engines. |
| `--rollout-num-gpus-per-engine` | int (`1`) | [slime/utils/arguments.py:57-61]() | Number of GPUs per inference engine (SGLang `tp_size`). |
| `--num-gpus-per-node` | int (`8`) | [slime/utils/arguments.py:63-70]() | Number of GPUs per node for rollout engines. |
| `--colocate` | bool (`False`) | [slime/utils/arguments.py:72-79]() | Shares physical GPUs sequentially between training and rollout. |
| `--offload-train` | bool | [slime/utils/arguments.py:87-93]() | Whether to offload the training actor to CPU during rollout using `torch_memory_saver`. |
| `--distributed-timeout-minutes` | int (`10`) | [slime/utils/arguments.py:104]() | Timeout threshold for `torch.distributed` process groups. |

Sources: [slime/utils/arguments.py:40-104]()

---

# Page: Training Backend Configuration

# Training Backend Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/megatron-config.md](docs/en/advanced/megatron-config.md)
- [docs/zh/advanced/megatron-config.md](docs/zh/advanced/megatron-config.md)
- [tests/utils/test_megatron_role_config.py](tests/utils/test_megatron_role_config.py)

</details>



This page details the Megatron-LM training backend configuration within SLIME. The Megatron backend powers high-performance reinforcement learning training for large-scale models, providing multi-dimensional parallelism (Tensor, Pipeline, Context, Expert, and Expert Tensor Parallelism), fine-grained memory recomputation, optimized checkpointing, and role-based hyperparameter overrides via a YAML configuration system.

## Overview and Backend Initialization

The Megatron backend integrates NVIDIA Megatron-LM into SLIME's RL infrastructure. Unlike inference engines, Megatron requires explicit model architecture declarations, parallel topological parameters, and specialized checkpoint loading workflows.

| Aspect | Description | Code Entity / Reference |
|--------|-------------|-------------------------|
| **Backend Initialization** | Ray actor and process initialization | `init` [tools/convert_hf_to_torch_dist.py:14-14]() |
| **Model Provider** | Instantiates Transformer GPT models or custom variants | `get_model_provider_func` [tools/convert_hf_to_torch_dist.py:15-15]() |
| **Parallelism Strategies** | 5D Parallelism: TP, PP, CP, DP, EP | `validate_args` [slime/backends/megatron_utils/arguments.py:79-82]() |
| **Checkpoint Formats** | `torch_dist` (recommended) or legacy `torch` | `save_checkpoint` [tools/convert_hf_to_torch_dist.py:9-9]() |
| **Optimizer** | Distributed Zero Redundancy Optimizer | `use_distributed_optimizer` [slime/backends/megatron_utils/arguments.py:157-160]() |

Title: "Megatron Initialization and Parallelism Sequence"
```mermaid
graph TB
    subgraph "Natural Language Space"
        ActorStart["Start Actor Initialization"]
        ParallelConfig["Configure Parallelism TP PP CP EP"]
        ModelSetup["Model Architecture and Checkpoint Load"]
    end

    subgraph "Code Entity Space"
        InitFn["slime.backends.megatron_utils.initialize.init(args)"]
        ValArgs["slime.backends.megatron_utils.arguments.validate_args()"]
        ModelProv["get_model_provider_func(args)"]
        ModelBuild["get_model()"]
    end

    ActorStart --> InitFn
    InitFn --> ValArgs
    ValArgs --> ModelProv
    ModelProv --> ModelBuild
    ModelBuild --> ParallelConfig
    ParallelConfig --> ModelSetup
```

Sources: [tools/convert_hf_to_torch_dist.py:9-15](), [tools/convert_hf_to_torch_dist.py:109-116](), [slime/backends/megatron_utils/arguments.py:79-160]()

---

## Role-Based Configuration System (`--megatron-config-path`)

SLIME supports a YAML-based configuration mechanism via `--megatron-config-path` to allow actor and critic models to share a baseline command-line interface (CLI) configuration while diverging on role-specific parameters (such as learning rates or structural overrides) [docs/en/advanced/megatron-config.md:3-5](). This system is primarily intended for PPO scenarios where actor and critic models might require different hyperparameters [docs/en/advanced/megatron-config.md:4-5]().

### Configuration Layering Rules
1. **Shared CLI Baseline**: Common Megatron arguments (e.g., tensor parallel size, hidden size) are provided via standard CLI flags [docs/en/advanced/megatron-config.md:15-15]().
2. **Role YAML Overrides**: The YAML file specifies a top-level `megatron` key containing a list of role entries (`actor` and `critic`) [docs/en/advanced/megatron-config.md:28-42](). Each entry defines a `role` and an `overrides` dictionary [docs/en/advanced/megatron-config.md:49-50]().
3. **Inheritance**: If a role is not present in the YAML file, it automatically inherits all parameters from the global CLI arguments [docs/en/advanced/megatron-config.md:21-22](). If a parameter is not specified within a role's `overrides`, it also inherits from the CLI.
4. **Parameter Key Mapping**: Keys within YAML `overrides` must use `argparse` attribute names (e.g., `tensor_model_parallel_size`) rather than CLI flag names (e.g., `tensor-model-parallel-size`) [docs/en/advanced/megatron-config.md:53-53]().
5. **Resource Allocation**: Resource-related parameters like `num_nodes` and `num_gpus_per_node` specified in the YAML are ignored. Resource allocation is solely controlled by CLI arguments such as `--actor-num-nodes` and `--actor-num-gpus-per-node` [docs/en/advanced/megatron-config.md:23-23]().

### Configuration Format
The YAML file structure is as follows:
```yaml
megatron:
  - name: default
    role: actor
    overrides:
      lr: 1e-6
      save: /path/to/actor_ckpt
  - name: default
    role: critic
    overrides:
      lr: 1e-5
      save: /path/to/critic_ckpt
```
[docs/en/advanced/megatron-config.md:30-42]()

The `name` field is optional and currently not used by the runtime, but `default` is recommended for future compatibility [docs/en/advanced/megatron-config.md:48-48](). The `args` field is a backward-compatible alias for `overrides` [docs/en/advanced/megatron-config.md:51-51]().

Title: "Role-Based Configuration Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLIArgs["CLI Command Arguments"]
        YAMLFile["YAML Config File (--megatron-config-path)"]
    end

    subgraph "Code Entity Space"
        ParseCLIArgs["parse_args()"]
        LoadYAML["yaml.safe_load(megatron_config_path)"]
        ParseMegatronRoleArgs["slime.utils.arguments.parse_megatron_role_args(base_args, config_path, role)"]
        ActorArgs["Actor Megatron Arguments (Namespace)"]
        CriticArgs["Critic Megatron Arguments (Namespace)"]
    end

    CLIArgs --> ParseCLIArgs
    YAMLFile --> LoadYAML
    ParseCLIArgs -- "Base Namespace" --> ParseMegatronRoleArgs
    LoadYAML -- "YAML Dict" --> ParseMegatronRoleArgs
    ParseMegatronRoleArgs -- "role='actor'" --> ActorArgs
    ParseMegatronRoleArgs -- "role='critic'" --> CriticArgs
```

Sources: [docs/en/advanced/megatron-config.md:3-130](), [tests/utils/test_megatron_role_config.py:65-116]()

### Current Limitations
- **PPO Only**: This configuration system is primarily designed for PPO workflows involving actor and critic models. It is not recommended for critic-free algorithms like GRPO or REINFORCE++ [docs/en/advanced/megatron-config.md:113-114]().
- **Consistent Parallelism**: Actor and critic models must use the same Megatron parallel topology (e.g., `tensor_model_parallel_size`, `pipeline_model_parallel_size`). Configuring different parallel topologies for actor and critic is unsupported and may lead to errors [docs/en/advanced/megatron-config.md:115-119]().
- **Shared Placement Group**: In PPO, actor and critic share the same training placement group. The critic's node and GPU count are derived from the actor's configuration and cannot be independently scaled [docs/en/advanced/megatron-config.md:120-121]().
- **CLI for Topology**: It is recommended to define parallelism and resource arguments in the shared CLI, and only use YAML for role-specific differences like learning rates, checkpoint paths, or optimizer settings [docs/en/advanced/megatron-config.md:122-123]().

Sources: [docs/en/advanced/megatron-config.md:3-130]()

---

## Model Architecture, Parallelism, and Validation

Megatron configuration arguments control the structural layout of models and distributed execution boundaries.

### Argument Validation and Safeguards
SLIME performs strict validation on Megatron parameters to guarantee stability during RL execution:
- **Variable Sequence Lengths (`varlen`/`thd`)**: Enforced by setting `args.variable_seq_lengths = True` to accommodate dynamic rollout lengths [slime/backends/megatron_utils/arguments.py:84-85]().
- **MoE Dispatcher Fallback**: If `--moe-token-dispatcher-type allgather` is specified, it is automatically switched to `alltoall` because `allgather` does not support variable sequence lengths [slime/backends/megatron_utils/arguments.py:86-91]().
- **DSA Attention Constraints**: `--allgather-cp` is restricted to Decoupled Softmax Attention (DSA) architectures like `DeepseekV32ForCausalLM` or `GlmMoeDsaForCausalLM` to prevent silent token scrambling [slime/backends/megatron_utils/arguments.py:35-47]().
- **HuggingFace Config Alignment**: `_hf_validate_args` verifies that Megatron architectural flags (hidden size, attention heads, number of layers, FFN intermediate sizes, and rotary embedding bases) match the source HuggingFace configuration [slime/backends/megatron_utils/arguments.py:100-151]().

Sources: [slime/backends/megatron_utils/arguments.py:35-151]()

---

## Checkpoint Settings and Optimization Defaults

Megatron supports multiple checkpoint formats. SLIME mandates specific default behaviors for checkpoint loading, saving, and performance optimization.

- **Checkpoint Formats**: Managed via Megatron checkpointing hooks (`save_checkpoint`, `load_checkpoint`) [tools/convert_hf_to_torch_dist.py:9-9](), [slime/backends/megatron_utils/checkpoint.py:120-135]().
- **Distributed Checkpoint Saving**: Supports parallel sharding and integration with asynchronous writers (such as ROCm checkpoint writers for HIP compatibility) [tools/convert_hf_to_torch_dist.py:82-89]().

### Performance Optimization Defaults
SLIME automatically injects performance defaults in `_set_default_megatron_args` to streamline distributed checkpoint I/O and optimizer behavior:
- `args.use_persistent_ckpt_worker = True` [slime/backends/megatron_utils/arguments.py:171-171]()
- `args.ckpt_assume_constant_structure = True` [slime/backends/megatron_utils/arguments.py:172-172]()
- `args.ckpt_fully_parallel_load = True` [slime/backends/megatron_utils/arguments.py:173-173]()
- `args.use_distributed_optimizer = True` [slime/backends/megatron_utils/arguments.py:160-160]()

Sources: [slime/backends/megatron_utils/arguments.py:154-175](), [slime/backends/megatron_utils/checkpoint.py:120-135](), [tools/convert_hf_to_torch_dist.py:9-9](), [tools/convert_hf_to_torch_dist.py:82-89]()

---

# Page: Rollout and SGLang Configuration

# Rollout and SGLang Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/external-rollout-engines.md](docs/en/advanced/external-rollout-engines.md)
- [docs/en/advanced/sglang-config.md](docs/en/advanced/sglang-config.md)
- [docs/zh/advanced/external-rollout-engines.md](docs/zh/advanced/external-rollout-engines.md)
- [docs/zh/advanced/sglang-config.md](docs/zh/advanced/sglang-config.md)
- [slime/backends/sglang_utils/arguments.py](slime/backends/sglang_utils/arguments.py)
- [slime/backends/sglang_utils/deployment.py](slime/backends/sglang_utils/deployment.py)
- [slime/backends/sglang_utils/disaggregation.py](slime/backends/sglang_utils/disaggregation.py)
- [slime/backends/sglang_utils/engine_group.py](slime/backends/sglang_utils/engine_group.py)
- [slime/backends/sglang_utils/external.py](slime/backends/sglang_utils/external.py)
- [slime/backends/sglang_utils/runtime.py](slime/backends/sglang_utils/runtime.py)
- [slime/backends/sglang_utils/sglang_config.py](slime/backends/sglang_utils/sglang_config.py)
- [tests/test_external_sglang_engines.py](tests/test_external_sglang_engines.py)
- [tests/test_server_control.py](tests/test_server_control.py)
- [tests/utils/test_sglang_config.py](tests/utils/test_sglang_config.py)

</details>



## Purpose and Scope

This document covers the configuration and deployment of SGLang inference engines for rollout generation in `slime`. Topics include basic engine parameters, YAML-based multi-model deployments via `SglangConfig` [slime/backends/sglang_utils/sglang_config.py:116-153](), server groups (`ServerGroup`) [slime/backends/sglang_utils/engine_group.py:64-90](), router settings (`sglang-router`) [slime/backends/sglang_utils/deployment.py:18-63](), prefill/decode (PD) and encoder-prefill-decode (EPD) disaggregation [slime/backends/sglang_utils/disaggregation.py](), and integration with external rollout engines and weight synchronization.

Sources: [slime/backends/sglang_utils/sglang_config.py:116-153](), [slime/backends/sglang_utils/engine_group.py:64-90](), [slime/backends/sglang_utils/deployment.py:18-63](), [slime/backends/sglang_utils/disaggregation.py]()

---

## SGLang Configuration Architecture and Classes

The SGLang rollout subsystem is initialized through `start_rollout_servers()` [slime/backends/sglang_utils/deployment.py:79-146](), which parses configuration artifacts and allocates Ray-backed engine instances using argument parsers defined in `add_sglang_arguments()` [slime/backends/sglang_utils/arguments.py:41-157]().

### Code-Entity Architecture: Configuration to Runtime

```mermaid
graph TB
    subgraph "Code Entity Space: Config Parsing"
        YAML["YAML File"] -->|SglangConfig.from_yaml<br/>[slime/backends/sglang_utils/sglang_config.py:158]()| SGLCFG["SglangConfig<br/>[slime/backends/sglang_utils/sglang_config.py:116]()"]
        SGLCFG --> MCFG["ModelConfig<br/>[slime/backends/sglang_utils/sglang_config.py:45]()"]
        MCFG --> SGCFG["ServerGroupConfig<br/>[slime/backends/sglang_utils/sglang_config.py:12]()"]
    end

    subgraph "Code Entity Space: Deployment & Routing"
        MCFG --> PLACEMENT["ServerGroupPlacement<br/>[slime/backends/sglang_utils/engine_group.py]()"]
        PLACEMENT --> SG["ServerGroup<br/>[slime/backends/sglang_utils/engine_group.py:64]()"]
        SG --> ENG["SGLangEngine<br/>[slime/backends/sglang_utils/sglang_engine.py]()"]
        SG --> ROUTER["_start_router()<br/>[slime/backends/sglang_utils/deployment.py:18]()"]
        ROUTER --> SRV["RolloutServer<br/>[slime/backends/sglang_utils/engine_group.py]()"]
    end
```

Sources: [slime/backends/sglang_utils/sglang_config.py:12-165](), [slime/backends/sglang_utils/deployment.py:18-146](), [slime/backends/sglang_utils/engine_group.py:64-90]()

### Core Configuration Classes

- `SglangConfig`: Top-level container loaded from an external YAML file via `SglangConfig.from_yaml()` [slime/backends/sglang_utils/sglang_config.py:157-165](). Holds a list of `ModelConfig` instances.
- `ModelConfig`: Defines an individual model's namespace (e.g., `"actor"`, `"ref"`, `"reward"`), its checkpoint path, weight update policy (`update_weights`), and associated `ServerGroupConfig` entries [slime/backends/sglang_utils/sglang_config.py:45-66]().
- `ServerGroupConfig`: Specifies homogeneous groups of workers within a model, categorizing them by `worker_type` (`regular`, `prefill`, `decode`, `placeholder`, `encoder`) [slime/backends/sglang_utils/sglang_config.py:12-35]().

Sources: [slime/backends/sglang_utils/sglang_config.py:12-165]()

---

## YAML-Based Multi-Model Deployments and Server Groups

Complex training workflows (such as reinforcement learning with reference models or reward models) require multi-model serving. Using `--sglang-config`, multiple models run concurrently under independent routers managed by `add_sglang_arguments` [slime/backends/sglang_utils/arguments.py:41-157]().

### Multi-Model Resolution and Weight Policies

When `ModelConfig.resolve(args)` [slime/backends/sglang_utils/sglang_config.py:68-101]() runs:
1. `num_gpus_per_engine` defaults to the model-level setting or falls back to `args.rollout_num_gpus_per_engine` [slime/backends/sglang_utils/sglang_config.py:70-74]().
2. `model_path` defaults to `args.hf_checkpoint` [slime/backends/sglang_utils/sglang_config.py:71-71]().
3. `update_weights` is automatically inferred: set to `True` if `effective_model_path == args.hf_checkpoint`, and `False` otherwise (with a warning if mismatched) [slime/backends/sglang_utils/sglang_config.py:90-101]().

### Example Multi-Model Configuration File

```yaml
sglang:
  - name: actor
    update_weights: true
    server_groups:
      - worker_type: regular
        num_gpus: 8
        num_gpus_per_engine: 4
  - name: ref
    model_path: /path/to/ref_model
    update_weights: false
    server_groups:
      - worker_type: regular
        num_gpus: 4
        num_gpus_per_engine: 2
```

Sources: [slime/backends/sglang_utils/sglang_config.py:45-113](), [tests/utils/test_sglang_config.py:47-74](), [slime/backends/sglang_utils/arguments.py:41-157]()

---

## Router Configuration and Load Balancing

Each `RolloutServer` instantiates a dedicated `sglang-router` instance via `_start_router()` [slime/backends/sglang_utils/deployment.py:18-63](). Router arguments are prefixed and initialized using `add_sglang_router_arguments()` [slime/backends/sglang_utils/arguments.py:12-38]().

### Router Initialization and Parameters

`_start_router` invokes `RouterArgs.from_cli_args(args, use_router_prefix=True)` and configures circuit breakers and health monitoring [slime/backends/sglang_utils/deployment.py:35-49]():

| CLI Argument | RouterArgs Field | Default | Description |
|-------------|-----------------|---------|-------------|
| `--sglang-router-ip` | `host` | auto | Binding IP address for the SGLang router [slime/backends/sglang_utils/deployment.py:36-36]() |
| `--sglang-router-port` | `port` | auto | Port for the SGLang router [slime/backends/sglang_utils/deployment.py:37-37]() |
| `--sglang-router-request-timeout-secs` | `request_timeout_secs` | 14400 | Request timeout limit for router endpoints [slime/backends/sglang_utils/deployment.py:39-39]() |

Sources: [slime/backends/sglang_utils/deployment.py:18-63](), [slime/backends/sglang_utils/arguments.py:12-38]()

---

## Prefill-Decode (PD) and Encoder-Prefill-Decode (EPD) Disaggregation

To optimize throughput in multi-turn and multimodal training, `slime` supports SGLang disaggregation topologies through specialized sequencing modules.

### Disaggregation Code-Entity Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: Disaggregation Orchestration"
        START["start_rollout_servers()<br/>[slime/backends/sglang_utils/deployment.py:79]()"] --> CHECK{Has Disaggregation?}
        CHECK -->|has_encoder_disaggregation<br/>[slime/backends/sglang_utils/sglang_config.py:107]()| EPD["start_epd_server_groups()<br/>[slime/backends/sglang_utils/disaggregation.py]()"]
        CHECK -->|has_pd_disaggregation<br/>[slime/backends/sglang_utils/sglang_config.py:103]()| PD["start_pd_server_groups()<br/>[slime/backends/sglang_utils/disaggregation.py]()"]
        CHECK -->|standard| REG["ServerGroup.start_engines()<br/>[slime/backends/sglang_utils/engine_group.py:137]()"]
    end

    subgraph "Code Entity Space: Execution Steps"
        EPD --> ENC["Start encoder engines & collect URLs"]
        ENC --> INJECT["Inject encoder_urls into LLM group overrides"]
        INJECT --> LLM["Start prefill/decode/regular server groups"]
        PD --> PDSG["Iterate server_groups & call ServerGroup.create()"]
    end
```

Sources: [slime/backends/sglang_utils/deployment.py:79-146](), [slime/backends/sglang_utils/disaggregation.py](), [slime/backends/sglang_utils/engine_group.py:137-150](), [slime/backends/sglang_utils/sglang_config.py:103-108]()

- **PD Disaggregation (`start_pd_server_groups`)**: Iterates through model server groups containing `worker_type` values of `"prefill"` and `"decode"`, allocating compute slots without waiting for full cross-group synchronization until router registration [slime/backends/sglang_utils/disaggregation.py]().
- **EPD Disaggregation (`start_epd_server_groups`)**: Starts encoder-only engines first (`worker_type == "encoder"`), retrieves their HTTP URLs via `.get_url.remote()`, and injects `encoder_urls` and `language_only=True` into downstream prefill or regular group overrides [slime/backends/sglang_utils/disaggregation.py]().

Sources: [slime/backends/sglang_utils/disaggregation.py]()

---

## External Rollout Engines and Delta Weight Sync Integration

When SGLang instances are managed externally (outside the `slime` training orchestrator), `--rollout-external` and related flags connect training to running engines [slime/backends/sglang_utils/external.py]() via `start_external_rollout_servers` [slime/backends/sglang_utils/external.py]().

### External Engine and Delta Sync Options

- **External Address Discovery**: `slime` queries each external engine's endpoints to infer TP/PP dimensions and worker types [slime/backends/sglang_utils/external.py:95-120](). The `ExternalEngineInfo` dataclass stores this discovered information, including parallel configurations [slime/backends/sglang_utils/external.py:14-42]().
- **Weight Update Transports**:
  - `--update-weight-transport nccl`: Forms direct NCCL communication groups between the trainer and engines.
  - `--update-weight-transport disk`: Uses shared filesystems to persist checkpoints.
- **Delta Weight Mode**: `--update-weight-mode delta` transmits only changed bytes between sync steps using compression and delta encodings, reducing transfer overhead across clusters or datacenters.

Sources: [slime/backends/sglang_utils/external.py](), [slime/backends/sglang_utils/deployment.py:79-82]()

---

# Page: RL Algorithm Configuration

# RL Algorithm Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/observability/rollout_data_utils.py](slime/observability/rollout_data_utils.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/score_centering.py](slime/utils/score_centering.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)
- [tests/test_score_centering.py](tests/test_score_centering.py)
- [tests/test_score_centering_transport.py](tests/test_score_centering_transport.py)

</details>



This page documents the configuration of reinforcement learning algorithms in slime. It covers algorithm selection, advantage estimation methods (GRPO, PPO, REINFORCE++, CISPO, GSPO), clipping ratios, KL divergence coefficients, off-policy correction mechanisms, and score centering.

---

## Advantage Estimator Selection

The core RL algorithm is selected via the `--advantage-estimator` argument, which determines how advantages and returns are computed from rewards and value predictions.

**Supported Estimators:**

| Estimator | Description | Requires Critic | Key Characteristics |
|-----------|-------------|-----------------|---------------------|
| `grpo` | Group Relative Policy Optimization | No | Group-wise normalization of rewards; no value network needed. |
| `gspo` | Group-wise Sequential Policy Optimization | No | Per-sequence KL computation with group normalization. [slime/utils/ppo_utils.py:20-20]() |
| `reinforce_plus_plus` | REINFORCE++ with discounted returns | No | Token-level KL penalty with $\gamma$-discounted returns. [slime/utils/ppo_utils.py:26-27]() |
| `reinforce_plus_plus_baseline` | REINFORCE++ with baseline subtraction | No | Group-wise baseline subtraction from rewards. [slime/utils/ppo_utils.py:26-26]() |
| `ppo` | Proximal Policy Optimization | Yes | GAE-based advantage estimation with value network. |
| `cispo` | Clipped Importance Sampling Policy Optimization | No | MiniMax-M1 style loss with clipped IS ratio under stop-gradient. [slime/utils/ppo_utils.py:19-19]() |
| `on_policy_distillation` | On-policy knowledge distillation | No | Teacher log-probs used as advantages for distillation. |

The estimator logic is resolved via `get_pg_loss_type` and implemented primarily in the Megatron backend loss functions within `slime/backends/megatron_utils/loss.py` and utility functions in `slime/utils/ppo_utils.py` [slime/utils/ppo_utils.py:11-23]().

Sources: [slime/backends/megatron_utils/loss.py:1-38](), [slime/utils/ppo_utils.py:11-23]()

---

## Algorithm Configuration Flow

The following diagram bridges the high-level configuration space to the specific code entities responsible for RL logic, mapping configuration arguments to execution paths.

Title: "Configuration to Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Args["CLIArguments"]
    end

    subgraph "CodeEntitySpace"
        LossDispatch["loss_function<br/>(slime/backends/megatron_utils/loss.py)"]
        PPO_Adv["get_advantages_and_returns_batch<br/>(slime/utils/ppo_utils.py)"]
        GRPO_Ret["get_grpo_returns<br/>(slime/utils/ppo_utils.py)"]
        REINFORCE_Ret["get_reinforce_plus_plus_returns<br/>(slime/utils/ppo_utils.py)"]
        PPO_Loss["compute_policy_loss<br/>(slime/utils/ppo_utils.py)"]
        CISPO_Loss["compute_cispo_loss<br/>(slime/utils/ppo_utils.py)"]
        KL_Util["compute_approx_kl<br/>(slime/utils/ppo_utils.py)"]
    end

    Args -->|"Configures"| LossDispatch
    LossDispatch -->|"Regularization"| KL_Util
    LossDispatch -->|"Optimization"| PPO_Loss
    LossDispatch -->|"Optimization"| CISPO_Loss
    PPO_Loss -.->|"Uses"| PPO_Adv
    PPO_Loss -.->|"Uses"| GRPO_Ret
    PPO_Loss -.->|"Uses"| REINFORCE_Ret
```

Sources: [slime/backends/megatron_utils/loss.py:1-38](), [slime/utils/ppo_utils.py:1-28](), [slime/backends/megatron_utils/model.py:36-37]()

---

## PPO and CISPO Configuration

When using policy gradient methods, several clipping and regularization parameters control the policy update.

### Clipping Ratios

- `--eps-clip` (default: `0.2`): Standard clipping range for importance ratios $[1-\epsilon, 1+\epsilon]$.
- `--eps-clip-high` (default: `None`): Asymmetric upper clipping bound.
- `--eps-clip-c` (default: `None`): Lower bound for dual-clip PPO. Only applied when advantages are negative. Must be $> 1.0$.

The clipping logic is implemented in `compute_policy_loss` and `compute_cispo_loss` [slime/utils/ppo_utils.py:19-21](). In CISPO, the IS ratio is clipped under a stop-gradient, allowing gradients to flow through the `log_probs` for all tokens.

### Value Function Clipping

- `--value-clip` (default: `0.2`): Clipping range for value function updates to prevent large value shifts.

### GAE Parameters

- `--gamma` (default: `1.0`): Discount factor for future rewards.
- `--lambd` (default: `1.0`): GAE lambda parameter for bias-variance tradeoff.

Sources: [slime/utils/ppo_utils.py:11-23]()

---

## KL Divergence Configuration

KL divergence serves two purposes: reward shaping (penalizing divergence from a reference model) and loss regularization.

### KL Approximation Types

The system supports multiple KL estimators, configured via `--kl-loss-type`.

| Type | Implementation | Characteristics |
|------|----------------|-----------------|
| `k1` | `log_ratio` | Standard log ratio. |
| `k2` | `log_ratio**2 / 2.0` | Quadratic approximation. |
| `k3` / `low_var_kl` | `exp(-log_ratio) - 1 - (-log_ratio)` | Non-negative and unbiased (Schulman). |

The implementation in `compute_approx_kl` also supports an `importance_ratio` multiplier for unbiased estimation in off-policy scenarios [slime/utils/ppo_utils.py:18-18]().

### KL Parameters

- `--kl-coef` (default: `0.0`): Coefficient for KL reward shaping.
- `--kl-loss-coef` (default: `0.0`): Coefficient for direct KL loss term.

Sources: [slime/utils/ppo_utils.py:11-23]()

---

## Entropy and Advantage Normalization

### Entropy Regularization

- `--entropy-coef` (default: `0.0`): Encourages exploration by penalizing deterministic policies.

Entropy is computed alongside log probabilities using specialized calculation utilities [slime/utils/ppo_utils.py:14-16]().

### Advantage Normalization

- `--normalize-advantages` (flag): Normalizes advantages across the data-parallel (DP) group.

In the Megatron backend, this uses `distributed_masked_whiten` to compute mean and standard deviation across distributed ranks while respecting sequence masks [slime/backends/megatron_utils/loss.py:12-12]().

Sources: [slime/backends/megatron_utils/loss.py:11-12](), [slime/utils/ppo_utils.py:11-23]()

---

## Reference Model Management

The reference model (`ref`) is used to calculate the KL penalty.

- `--ref-load`: Path to the reference model checkpoint.
- `--ref-update-interval`: Interval (in rollouts) to update the reference model with the current actor's weights.

Sources: [slime/backends/megatron_utils/actor.py:133-135]()

---

## Score Centering Configuration

Slime supports Score Centering [slime/utils/score_centering.py:1-138]() (arXiv:2609.20807) to correct token-level and sequence-level score offsets under REINFORCE objectives.

### Key Arguments and Checks
- `--use-score-centering`: Enables the score centering correction mechanism. Requires `--pg-loss-type reinforce` [slime/utils/ppo_utils.py:11-23]().
- `--score-centering-top-k`: Number of top-k token logits to track for head distribution corrections [slime/utils/score_centering.py:90-95]().
- `--use-tis`: Optional token-level importance sampling configuration for score centering (`tis` or `mis` modes via `get_score_centering_is_config`) [slime/utils/score_centering.py:17-38]().

Score centering validates that the rollout temperature and top-p settings match exactly [slime/utils/score_centering.py:58-94](), and ensures incompatible estimators (like GSPO or CISPO) or streaming rollouts are rejected [slime/utils/score_centering.py:96-126]().

The `score_centering_correction` function computes the differentiable head-only correction and detached head masses. It uses `importance_weights` to apply TIS/MIS modes [slime/utils/score_centering.py:39-54](). The `score_centering_request` function modifies SGLang generation parameters to request the necessary `top_logprobs_num` or `return_top_p_token_ids` from the rollout server [slime/utils/score_centering.py:56-92]().

Sources: [slime/utils/score_centering.py:1-138](), [slime/utils/ppo_utils.py:11-23](), [tests/test_score_centering_transport.py:59-60]()

---

## Off-Policy Correction and Rollout Correction

Slime supports correction for mismatches between the rollout policy (SGLang) and the training policy (Megatron).

### Off-Policy Sequence Masking (OPSM)

OPSM stabilizes training by masking sequences that diverged too far from the rollout policy, especially when advantages are negative.

- `--use-opsm` (flag): Enable Off-Policy Sequence Masking.
- `--opsm-delta` (default: `None`): The KL threshold for masking.

The implementation in `compute_opsm_mask` calculates sequence-level KL and creates a mask if `advantage < 0` and `seq_kl > opsm_delta` [slime/utils/ppo_utils.py:22-22]().

### Train-Inference Mismatch (TIS/MIS)

When training and inference engines mismatch, Slime uses importance sampling via `importance_weights` [slime/utils/ppo_utils.py:28-35]() to correct the gradient. The following diagram maps the data sources to the rollout correction code entities.

Title: "Rollout Correction Code Entity Mapping"
```mermaid
graph LR
    subgraph "DataSources"
        T_LP["train_log_probs"]
        R_LP["rollout_log_probs"]
    end

    subgraph "CodeEntitySpace"
        OPSM["compute_opsm_mask<br/>(slime/utils/ppo_utils.py)"]
        MIS["importance_weights<br/>(slime/utils/ppo_utils.py)"]
        FinalLoss["AdjustedLoss"]
    end

    T_LP --> OPSM
    R_LP --> OPSM
    T_LP --> MIS
    R_LP --> MIS
    OPSM -->|"opsm_mask"| FinalLoss
    MIS -->|"tis_weights"| FinalLoss
```

Sources: [slime/utils/ppo_utils.py:28-35]()

---

## Context Parallelism (CP) and Advantage Computation

When training with long sequences, Slime utilizes Context Parallelism (CP). Advantage computation must be aware of the split token streams across ranks.

Title: "CP-Aware Advantage Data Flow"
```mermaid
graph TD
    subgraph "DataPipeline"
        GetBatch["get_batch<br/>(slime/backends/megatron_utils/data.py)"]
        SliceCP["slice_log_prob_with_cp<br/>(slime/backends/megatron_utils/cp_utils.py)"]
    end

    subgraph "LossComputation"
        GetResp["get_responses<br/>(slime/backends/megatron_utils/loss.py)"]
        Whiten["distributed_masked_whiten<br/>(slime/utils/distributed_utils.py)"]
    end

    GetBatch -->|"Slices tokens"| SliceCP
    SliceCP -->|"Micro-batch"| GetResp
    GetResp -->|"Gathers response tokens"| Whiten
```

The function `get_responses` yields response-aligned logits and tokens per sample [slime/backends/megatron_utils/loss.py:103-133](). If `allgather_cp` is enabled, it handles global sequence concatenation and contiguous CP splitting [slime/backends/megatron_utils/loss.py:151-170]().

For CP layouts, `get_logits_and_tokens_offset_with_cp` computes the exact slices for each rank based on the CP world size and current rank [slime/backends/megatron_utils/cp_utils.py:13-51](). The `get_sum_of_sample_mean` utility also handles CP-aware summation of losses, ensuring correct normalization across distributed samples [slime/backends/megatron_utils/cp_utils.py:60-139]().

Sources: [slime/backends/megatron_utils/loss.py:33-170](), [slime/backends/megatron_utils/data.py:24-85](), [slime/utils/distributed_utils.py:12-12](), [slime/backends/megatron_utils/cp_utils.py:13-51](), [slime/backends/megatron_utils/cp_utils.py:60-139]()

---

# Page: Data and Generation Configuration

# Data and Generation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/dp_schedule.py](slime/utils/dp_schedule.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)
- [slime/utils/seqlen_balancing.py](slime/utils/seqlen_balancing.py)
- [tests/test_cp_utils.py](tests/test_cp_utils.py)
- [tests/test_dp_schedule.py](tests/test_dp_schedule.py)
- [tests/test_loss_cp_invariance.py](tests/test_loss_cp_invariance.py)
- [tests/test_metric_report.py](tests/test_metric_report.py)
- [tests/test_metric_report_dist.py](tests/test_metric_report_dist.py)

</details>



This page documents SLIME's data loading, sampling, dynamic batching, and generation configuration. These settings control how training prompts are prepared, how responses are generated during rollout, and how batch sizes and micro-batch schedules are managed across the training and inference backends.

**Scope**: This page covers data format settings, sampling parameters, dynamic batching algorithms, dynamic micro-batch scheduling (`build_dp_schedule`), token packing (`first_fit_pack`), generation control arguments, streaming rollout handlers (`generate_streaming`), and sample state serialization (`Sample`).

---

## 1. Overview of Data and Generation Pipeline

SLIME uses a two-phase workflow where prompts are loaded from datasets and responses are generated via SGLang engines, followed by dynamic batching and parallel scheduling for training.

### Data Loading and Generation Pipeline

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_DataSource["Dataset Loading"]
        NL_Prep["Prompt Filtering & Chat Templates"]
        NL_Schedule["Dynamic Batching & DP Scheduling"]
        NL_Gen["SGLang Inference & Generation"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        CE_ReadFile["read_file() / _parse_generalized_path()<br/>slime/utils/data.py:24-84"]
        CE_Filter["filter_long_prompt() / _build_messages()<br/>slime/utils/data.py:87-175"]
        CE_Schedule["build_dp_schedule() / first_fit_pack()<br/>slime/utils/dp_schedule.py:82-152"]
        CE_Rollout["generate_rollout()<br/>slime/ray/rollout.py:76"]
    end
    
    NL_DataSource --> CE_ReadFile
    NL_Prep --> CE_Filter
    NL_Schedule --> CE_Schedule
    NL_Gen --> CE_Rollout
```
*Figure 1: Bridge diagram mapping high-level data and generation concepts to their underlying code implementations.*

Sources: [slime/utils/dp_schedule.py:82-152](), [slime/utils/data.py:24-175](), [slime/ray/rollout.py:76]()

### Key Configuration Components

```mermaid
graph TB
    subgraph ConfigArgs["Argument Groups"]
        DataArgs["add_data_arguments()<br/>slime/utils/arguments.py:167"]
        RolloutArgs["add_rollout_arguments()<br/>slime/utils/arguments.py:201"]
        EvalArgs["add_eval_arguments()<br/>slime/utils/arguments.py:235"]
    end
    
    subgraph DataSourceCls["Data Source Class"]
        RolloutDataSource["RolloutManager.data_source<br/>slime/ray/rollout.py:74"]
        GetSamples["get_samples(num_samples)<br/>Fetch prompts"]
        AddSamples["add_samples(samples)<br/>Partial rollout support"]
    end
    
    subgraph GenerateStateCls["GenerateState (Singleton)"]
        Tokenizer["self.tokenizer<br/>load_tokenizer()"]
        Processor["self.processor<br/>load_processor()"]
        SamplingParams["self.sampling_params<br/>Dict of generation params"]
    end
    
    DataArgs --> RolloutDataSource
    RolloutArgs --> GenerateStateCls
    RolloutDataSource --> GetSamples
    GenerateStateCls --> SamplingParams
```
*Figure 2: Relationship between configuration argument parsers, data sources, and generation state management.*

Sources: [slime/utils/arguments.py:167-235](), [slime/ray/rollout.py:74]()

---

## 2. Data Format and Loading

SLIME supports loading prompts from JSONL and Parquet files, featuring generalized path slicing, chat template formatting, and multimodal keys processing implemented in `slime/utils/data.py` [slime/utils/data.py:24-175]().

- **JSONL and Parquet Support**: Files are parsed line-by-line via `jsonl_reader` or columnar chunks via `pyarrow.parquet` in `read_file(path)` [slime/utils/data.py:24-61]().
- **Generalized Path Slicing**: Datasets support `@[start:end]` slicing syntax parsed via `_parse_generalized_path(s)` [slime/utils/data.py:77-84]() using `itertools.islice()` or index materialization for negative bounds [slime/utils/data.py:62-74]().
- **Prompt Length Filtering**: `filter_long_prompt()` drops samples exceeding `--max-length` constraints, handling both text-only tokenization and multimodal vision processing via `process_vision_info()` [slime/utils/data.py:87-139]().
- **Conversation and Multimodal Formatting**: `_build_messages()` constructs chat turns and embeds multimodal placeholders based on configured `--multimodal-keys` [slime/utils/data.py:142-175]().

Sources: [slime/utils/data.py:24-175]()

---

## 3. Data Sampling, Dynamic Batching, and DP Scheduling

SLIME uses a pack-first-distribute-second strategy implemented in `slime/utils/dp_schedule.py` to organize rollout samples into micro-batches across data-parallel ranks [slime/utils/dp_schedule.py:1-38]().

### Dynamic Micro-Batch Scheduling Pipeline

```mermaid
graph TB
    subgraph InputData["Rollout Data"]
        Samples["Sample objects with total_lengths"]
        RolloutIndices["rollout_indices per sample"]
    end
    
    subgraph DP_Schedule["DP Schedule Computation"]
        GroupRollouts["Group by Rollout ID<br/>build_dp_schedule()<br/>slime/utils/dp_schedule.py:82-111"]
        PackMbs["Pack into Bins<br/>_pack_step_into_mbs()<br/>slime/utils/dp_schedule.py:55-80"]
        BinPack["First-Fit Bin Packing<br/>first_fit_pack()<br/>slime/utils/seqlen_balancing.py:159-170"]
        KarmarkarKarp["FLOPs Balancing (Optional)<br/>get_seqlen_balanced_partitions()<br/>slime/utils/seqlen_balancing.py:125-157"]
    end
    
    subgraph OutputSchedule["Scheduled Output"]
        Partitions["Per-Rank Partitions<br/>partitions[dp_size]"]
        MicroBatches["Micro-Batch Indices<br/>micro_batch_indices[dp_size]"]
    end
    
    Samples --> GroupRollouts
    RolloutIndices --> GroupRollouts
    GroupRollouts --> PackMbs
    PackMbs --> BinPack
    KarmarkarKarp --> PackMbs
    BinPack --> Partitions
    KarmarkarKarp --> Partitions
    Partitions --> MicroBatches
```
*Figure 3: Data-parallel scheduling pipeline organizing variable-length rollouts into balanced micro-batches.*

Sources: [slime/utils/dp_schedule.py:55-152](), [slime/utils/seqlen_balancing.py:125-170]()

### Key Scheduling Invariants

The `build_dp_schedule()` function guarantees several critical invariants [slime/utils/dp_schedule.py:25-38]():
1. **Uniform Micro-Batches**: Every DP rank runs the exact same `num_microbatches` per training step to satisfy pipeline parallelism (PP) synchronization requirements [slime/utils/dp_schedule.py:26-27]().
2. **Token Caps**: Every dynamic micro-batch satisfies $\text{sum(tokens)} \le \text{max\_tokens\_per\_gpu} \times \text{cp\_size}$, with the sole exception of an oversized individual sample that lands alone in its own micro-batch [slime/utils/dp_schedule.py:28-31]().
3. **Complete Coverage**: The union of per-rank sample indices covers every kept sample exactly once after dropping trailing un-fillable rollouts [slime/utils/dp_schedule.py:32-37]().

Sources: [slime/utils/dp_schedule.py:82-152](), [slime/utils/seqlen_balancing.py:125-170]()

---

## 4. Generation Parameters and SGLang Integration

Generation parameters are managed globally via the `GenerateState` singleton class in `slime/rollout/sglang_rollout.py`, configuring sampling behaviors such as:
- `--rollout-temperature`: Controls sampling randomness [slime/utils/arguments.py:201-203]().
- `--rollout-top-p`: Nucleus sampling cutoff, triggering custom return parameters for token ID replaying when not equal to `1.0` [slime/utils/arguments.py:204-206]().
- `--rollout-top-k`: Limits vocabulary selection [slime/utils/arguments.py:207-209]().
- `--rollout-max-response-len`: Maximum newly generated tokens (`max_new_tokens`) [slime/utils/arguments.py:210-212]().
- **Prompt Token Preparation**: `_prepare_prompt_ids()` handles multimodal processor embedding via `processor` or tokenizer encoding based on sample state.
- **Model URL Routing**: `get_model_url()` resolves router endpoints for multi-model configurations specified via `--sglang-config`.

Sources: [slime/utils/arguments.py:201-212]()

---

## 5. Streaming Generation and Partial Rollout Handling

To support robust mid-generation aborts (such as during partial-rollout recycling or weight-update synchronization), SLIME provides a streaming rollout alternative in `slime/rollout/sglang_streaming_rollout.py` [slime/rollout/sglang_streaming_rollout.py:1-29]().

- **Incremental SSE Consumption**: `generate_streaming()` consumes Server-Sent Events (SSE) incrementally, applying token chunks directly onto the `Sample` object [slime/rollout/sglang_streaming_rollout.py:48-158]().
- **Request Cancellation**: Instead of relying on server-wide global aborts, active HTTP streaming requests are cancelled directly, preserving tokens and response text received up to the disconnect point [slime/rollout/sglang_streaming_rollout.py:11-17]().
- **Sample Representation & Serialization**: The `Sample` dataclass (`slime/utils/types.py`) manages status enums (`PENDING`, `COMPLETED`, `TRUNCATED`, `ABORTED`, `FAILED`), token buffers, rollout log probabilities, and top-p token offset structures, supporting clean JSON/dict round-tripping across Ray actor boundaries [slime/utils/types.py:96-158]().

Sources: [slime/rollout/sglang_streaming_rollout.py:1-158](), [slime/utils/types.py:96-158]()

---

## 6. Training Data Pipeline & Token Packing (Megatron)

The Megatron training backend receives structured tensors through sequence packing and dynamic binning.

- **THD Format**: Sequences are flattened and packed into THD layout tensors to minimize padding overhead [tests/test_loss_cp_invariance.py:1-53]().
- **Context Parallel Slicing**: Loss masks and tokens are sliced across Context Parallel (CP) ranks using dedicated utility functions to ensure mathematical invariance regardless of `cp_size` [tests/test_loss_cp_invariance.py:1-53](), [tests/test_metric_report_dist.py:1-45](), [tests/test_cp_utils.py:1-14]().

Sources: [tests/test_loss_cp_invariance.py:1-53](), [tests/test_metric_report_dist.py:1-45](), [tests/test_cp_utils.py:1-14]()

---

# Page: Training System (Megatron Backend)

# Training System (Megatron Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



## Purpose and Scope

The Training System manages model weight updates during reinforcement learning (RL) and supervised fine-tuning (SFT). This page provides a high-level overview of the **Megatron-LM** backend implementation, which delivers high-performance 3D parallelism (Tensor, Pipeline, Data) and Context Parallelism for scaling LLM post-training.

Core responsibilities of the Megatron training backend include:
- **Distributed Orchestration**: Managing `MegatronTrainRayActor` instances within a Ray cluster.
- **Parallelism Strategies**: Implementing TP, PP, DP, CP, and EP (Expert Parallelism) via Megatron Core (`mcore`).
- **Loss Computation**: Dispatching to policy (PPO/GRPO/REINFORCE++/CISPO/GSPO), value, or SFT loss functions via `loss_function`.
- **Advantage Estimation**: Computing training signals using GAE, GRPO, or REINFORCE++ baseline methods.
- **Weight Management**: Handling multi-model snapshots (Actor, Reference, Critic, Teacher, Old Actor) and synchronizing updates to rollout engines.
- **Multi-Model Support**: Bridging HuggingFace configurations to Megatron via model bridge plugins.

Sources: [slime/backends/megatron_utils/actor.py:63-171](), [slime/backends/megatron_utils/model.py:37-38](), [slime/backends/megatron_utils/loss.py:39-60]()

---

## Training Actor Architecture

The system uses `MegatronTrainRayActor` to wrap Megatron-specific initialization and execution logic, inheriting from `TrainRayActor` to maintain compatibility with the broader Slime framework.

### Actor Hierarchy and Code Mapping
The following diagram bridges the high-level training concepts to the specific classes and functions in the codebase.

Title: "Training System Code Entities"
```mermaid
graph TB
    subgraph "Actor_Layer"
        Actor["MegatronTrainRayActor"]
    end
    
    subgraph "Initialization_and_Setup"
        Init["init"]
        ModelSetup["initialize_model_and_optimizer"]
        GroupInit["init"]
    end
    
    subgraph "Execution_Core"
        TrainLoop["train"]
        Step["train_one_step"]
        FwdStep["forward_step"]
        LossDisp["loss_function"]
    end
    
    subgraph "Weight_Management"
        Backup["TensorBackuper"]
        UpdateT["create_weight_updater"]
        BackupFunc["backup"]
    end

    Actor --> Init
    Init --> ModelSetup
    Init --> GroupInit
    
    Actor --> TrainLoop
    TrainLoop --> Step
    Step --> FwdStep
    FwdStep --> LossDisp
    
    Actor --> Backup
    Actor --> UpdateT
    Actor --> BackupFunc
```
Sources: [slime/backends/megatron_utils/actor.py:63-171](), [slime/backends/megatron_utils/actor.py:87-87](), [slime/backends/megatron_utils/model.py:54-54](), [slime/backends/megatron_utils/loss.py:39-60]()

---

## Sub-System Overviews

### 5.1 Megatron Actor Initialization and Model Setup
The initialization process configures the distributed environment, setting up NCCL process groups and monkey-patching `torch.distributed` via `monkey_patch_torch_dist` [slime/backends/megatron_utils/actor.py:76-78](). It uses `initialize_model_and_optimizer` [slime/backends/megatron_utils/actor.py:103-105]() to build model chunks (wrapped in Megatron `DDP`), configure the `MegatronOptimizer` [slime/backends/megatron_utils/model.py:18-19](), and set up the `OptimizerParamScheduler` [slime/backends/megatron_utils/model.py:20-20]().

For details, see [Megatron Actor Initialization and Model Setup](#5.1).

Sources: [slime/backends/megatron_utils/actor.py:63-118](), [slime/backends/megatron_utils/model.py:18-20]()

### 5.2 Megatron Parallelism Strategies
Slime leverages Megatron Core's advanced parallelism strategies, including **Context Parallelism (CP)** for long sequences, **Expert Parallelism (EP)** for MoE models, and standard **Tensor (TP)** and **Pipeline (PP)** parallelism [slime/backends/megatron_utils/actor.py:114-118](). The backend handles complex communication patterns, such as slicing tokens for CP-ready micro-batches in `get_batch` [slime/backends/megatron_utils/data.py:28-53](). It supports layout formats like **THD** to optimize attention kernels [slime/backends/megatron_utils/data.py:107-115]() and **DSA** style attention via `--allgather-cp` [slime/backends/megatron_utils/data.py:69-87]().

For details, see [Megatron Parallelism Strategies](#5.2).

Sources: [slime/backends/megatron_utils/data.py:28-164](), [slime/backends/megatron_utils/cp_utils.py:33-38](), [slime/backends/megatron_utils/actor.py:114-118]()

### 5.3 Training Loop and Loss Computation
The training loop executes training micro-batches, invoking Megatron's `get_forward_backward_func` [slime/backends/megatron_utils/model.py:21-21](). The `loss_function` [slime/backends/megatron_utils/model.py:37-37]() dispatches requests to policy, value, or SFT loss logic, supporting advanced RL algorithms like **CISPO** [slime/utils/ppo_utils.py:11-22]() while ensuring gradient finalization across distributed groups via `finalize_model_grads` [slime/backends/megatron_utils/model.py:15-15](). The `_maybe_capture_log_probs` function [slime/backends/megatron_utils/loss.py:69-87]() can optionally capture per-sample policy log-probabilities during the forward pass for debugging.

For details, see [Training Loop and Loss Computation](#5.3).

Sources: [slime/backends/megatron_utils/model.py:15-21](), [slime/backends/megatron_utils/loss.py:37-87](), [slime/utils/ppo_utils.py:11-22]()

### 5.4 Data Pipeline and Iterators
Training data is managed by `DataIterator` [slime/backends/megatron_utils/data.py:167-174](), supporting sequence packing into **THD** format and performing CP-aware slicing of tokens and loss masks [slime/backends/megatron_utils/data.py:28-53](). Multimodal data inputs are processed via `multimodal_train_inputs` [slime/backends/megatron_utils/data.py:152-162](). The `get_batch` function [slime/backends/megatron_utils/data.py:28-53]() handles the transformation of raw data into a CP-ready micro-batch with packed sequence parameters.

For details, see [Data Pipeline and Iterators](#5.4).

Sources: [slime/backends/megatron_utils/data.py:28-174](), [slime/backends/megatron_utils/actor.py:20-21]()

### 5.5 Advantage Computation and RL Algorithms
Advantage estimation is handled by `compute_advantages_and_returns` [slime/backends/megatron_utils/actor.py:48-48](). The implementation is CP-aware, reassembling sequences across ranks via communication hooks like `slice_log_prob_with_cp` [slime/backends/megatron_utils/actor.py:43-43](), and supports multiple RL variants including **GRPO** [slime/utils/ppo_utils.py:11-22](), **REINFORCE++** [slime/utils/ppo_utils.py:25-27](), and **GSPO** [slime/utils/ppo_utils.py:19-20](). The `importance_weights` function [slime/utils/ppo_utils.py:25-35]() provides token-wise importance sampling weights.

For details, see [Advantage Computation and RL Algorithms](#5.5).

Sources: [slime/backends/megatron_utils/actor.py:43-48](), [slime/utils/ppo_utils.py:11-35]()

### 5.6 Multi-Model Weight Management
The training backend manages multiple model versions concurrently. The `TensorBackuper` [slime/backends/megatron_utils/actor.py:128-130]() system creates snapshots of actor weights to serve as reference, teacher, or old actor models [slime/backends/megatron_utils/actor.py:134-140](), while weight updates are pushed to rollout engines via `create_weight_updater` [slime/backends/megatron_utils/actor.py:153-159]().

For details, see [Multi-Model Weight Management](#5.6).

Sources: [slime/backends/megatron_utils/actor.py:128-159]()

### 5.7 Train-Rollout Numerical Alignment
For large-scale architectures, Slime includes a specialized layerwise alignment subsystem to ensure numerical consistency between the Megatron training backend and SGLang rollout engine. This includes support for forward alignment and deterministic routing kernels. The `_critic_output_layer_needs_reinit` function [slime/backends/megatron_utils/model.py:139-167]() handles reinitialization of critic output layers when loading checkpoints with shape mismatches.

For details, see [Train-Rollout Numerical Alignment](#5.7).

Sources: [slime/backends/megatron_utils/actor.py:21-25](), [slime/backends/megatron_utils/model.py:139-167]()

---

## Data Flow: From Rollout to Loss
This diagram illustrates how data retrieved from the rollout system is processed through the Megatron training backend to produce gradients.

Title: "Training Data Flow"
```mermaid
graph LR
    subgraph "Input"
        RB["RolloutBatch"]
    end

    subgraph "Data_Preparation"
        DIter["DataIterator"]
        GetBatch["get_batch"]
    end

    subgraph "Model_Execution"
        Fwd["GPTModel.forward"]
        LogP["calculate_log_probs_and_entropy"]
    end

    subgraph "Optimization"
        Adv["compute_advantages_and_returns"]
        Loss["loss_function"]
        Grad["optimizer_step"]
    end

    RB --> DIter
    DIter --> GetBatch
    GetBatch --> Fwd
    Fwd --> LogP
    LogP --> Adv
    Adv --> Loss
    Loss --> Grad
```
Sources: [slime/backends/megatron_utils/data.py:28-164](), [slime/backends/megatron_utils/model.py:17-17](), [slime/backends/megatron_utils/actor.py:48-48](), [slime/utils/ppo_utils.py:11-29]()

---

# Page: Megatron Actor Initialization and Model Setup

# Megatron Actor Initialization and Model Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/__init__.py](slime/backends/megatron_utils/__init__.py)
- [slime/backends/megatron_utils/arguments.py](slime/backends/megatron_utils/arguments.py)
- [slime/backends/megatron_utils/checkpoint.py](slime/backends/megatron_utils/checkpoint.py)
- [slime/backends/megatron_utils/initialize.py](slime/backends/megatron_utils/initialize.py)
- [slime/backends/megatron_utils/model_provider.py](slime/backends/megatron_utils/model_provider.py)
- [slime_plugins/models/glm4.py](slime_plugins/models/glm4.py)
- [tests/test_deep_ep_tms_patch.py](tests/test_deep_ep_tms_patch.py)
- [tools/convert_hf_to_torch_dist.py](tools/convert_hf_to_torch_dist.py)

</details>



## Purpose and Scope

This page documents the initialization sequence for Megatron-based training actors in `slime`, specifically covering the initialization routines in `slime/backends/megatron_utils/initialize.py`, argument validation in `slime/backends/megatron_utils/arguments.py`, model provider setup in `slime/backends/megatron_utils/model_provider.py`, checkpoint conversion tools in `tools/convert_hf_to_torch_dist.py`, and memory/patch management in `slime/backends/megatron_utils/__init__.py`. It explains distributed process group setup, argument validation, model construction, optimizer initialization, multi-model weight backups, and memory saver integrations.

For details on Megatron parallelism dimensions, see [Megatron Parallelism Strategies](5.2). For training loop execution, see [Training Loop and Loss Computation](5.3).

Sources: `[slime/backends/megatron_utils/initialize.py:56-117]()`, `[slime/backends/megatron_utils/model_provider.py:115-165]()`, `[slime/backends/megatron_utils/__init__.py:1-47]()`, `[slime/backends/megatron_utils/arguments.py:79-110]()`, `[tools/convert_hf_to_torch_dist.py:95-120]()`

---

## MegatronTrainRayActor Initialization Sequence

The `MegatronTrainRayActor` class orchestrates the setup of the training worker on Ray nodes. Its initialization routine handles process group offloading, tracking, tokenizer loading, model and optimizer creation, parallel configuration extraction, weight backuping, and weight updater registration.

### Diagram: MegatronTrainRayActor Initialization Flow (Code Entity Bridge)
```mermaid
sequenceDiagram
    participant RayActor as "MegatronTrainRayActor"
    participant InitMod as "slime.backends.megatron_utils.initialize.init"
    participant ModelInit as "slime.backends.megatron_utils.model.initialize_model_and_optimizer"
    participant Backuper as "slime.utils.tensor_backper.TensorBackuper"
    participant Updater as "slime.backends.megatron_utils.update_weight.create_weight_updater"

    RayActor->>RayActor: "init(args, role, with_ref, with_opd_teacher)"
    opt "args.offload_train"
        RayActor->>RayActor: "monkey_patch_torch_dist()"
        alt "SLIME_DESTROY_WORLD_PROCESS_GROUP is enabled"
            RayActor->>RayActor: "register_default_process_group()"
        else
            RayActor->>RayActor: "Log 'Default WORLD process-group destruction is disabled'"
        end
    end
    RayActor->>InitMod: "init(args)"
    Note over InitMod: "Builds distributed world, seeds, and tokenizer"
    RayActor->>RayActor: "Load AutoConfig and AutoTokenizer (barrier sync)"
    RayActor->>ModelInit: "initialize_model_and_optimizer(args, role)"
    ModelInit-->>RayActor: "model, optimizer, opt_param_scheduler, loaded_rollout_id"
    RayActor->>RayActor: "Extract train_parallel_config (dp, cp, vpp)"
    opt "role != 'critic'"
        RayActor->>Backuper: "TensorBackuper(source_getter=...)"
        RayActor->>Backuper: "backup('actor')"
        opt "with_ref"
            RayActor->>RayActor: "load_other_checkpoint('ref', args.ref_load)"
        end
        opt "with_opd_teacher"
            RayActor->>RayActor: "load_other_checkpoint('teacher', args.opd_teacher_load)"
        end
        RayActor->>Updater: "create_weight_updater(...)"
    end
    RayActor-->>RayActor: "Clear memory & finalize init"
    opt "args.offload_train"
        RayActor->>RayActor: "_switch_model('actor')"
        RayActor->>RayActor: "sleep()"
    end
```
Sources: `[slime/backends/megatron_utils/actor.py:62-170]()`, `[slime/backends/megatron_utils/initialize.py:60-117]()`

---

## Distributed Environment, Argument Validation, and Megatron Core Initialization

The Megatron backend initialization relies on `init(args)` located in `slime/backends/megatron_utils/initialize.py` combined with strict argument validation routines in `slime/backends/megatron_utils/arguments.py`. These functions register the argument namespace, validate tensor and context parallelism compatibility (such as restricting `--allgather-cp` to supported DSA architectures like DeepSeek-V3.2 and GLM-5), set up experiment flags, invoke distributed process group initialization via `_initialize_distributed`, establish deterministic random seeds across model parallel ranks, build the tokenizer, and initialize the microbatch calculator.

### Key Initialization Tasks

| Function / Component | Role & Operation | Source |
| :--- | :--- | :--- |
| `_initialize_distributed(args)` | Initializes Megatron model parallel groups (`tp`, `pp`, `cp`, `ep`, `dp`) using `mpu.initialize_model_parallel` with ordered layouts. | `[slime/backends/megatron_utils/initialize.py:37-57]()` |
| `validate_args(args)` | Enforces variable sequence length (`args.variable_seq_lengths = True`) and validates pipeline parallelism and token dispatchers. | `[slime/backends/megatron_utils/arguments.py:79-99]()` |
| `_set_random_seed(...)` | Sets random seeds per pipeline stage and data parallel rank to guarantee reproducible weight initialization and rollout distributions. | `[slime/backends/megatron_utils/initialize.py:18-35]()` |
| `_build_tokenizer(args)` | Constructs the Megatron tokenizer instance from training arguments under a file lock for `HF_MODULES_CACHE`. | `[slime/backends/megatron_utils/initialize.py:81-88]()` |
| `init_num_microbatches_calculator` | Configures microbatch size and gradient accumulation parameters for Megatron training loops. | `[slime/backends/megatron_utils/initialize.py:90-97]()` |
| Deterministic Mode | When `args.deterministic_mode` is active, configures `torch.backends.cudnn.deterministic = True` and enables strict deterministic algorithms. | `[slime/backends/megatron_utils/initialize.py:99-105]()` |
| `custom_megatron_init_path` | If specified, loads and executes a custom initialization function via `load_function`. | `[slime/backends/megatron_utils/initialize.py:111-116]()` |

Sources: `[slime/backends/megatron_utils/initialize.py:1-121]()`, `[slime/backends/megatron_utils/arguments.py:1-154]()`

---

## Model Creation and Customization

The core model creation logic is encapsulated in `_get_model_provider_func` `[slime/backends/megatron_utils/model_provider.py:115-137]()`. This function returns a callable (`model_provider`) that, when invoked, constructs the `GPTModel` instance.

### Diagram: Model Provider Resolution and Critic Head Assignment (Code Entity Bridge)
```mermaid
graph TD
    A["_get_model_provider_func(args,role)"] --> B{"args.custom_model_provider_path?"}
    B -->|Yes| C["load_function(args.custom_model_provider_path)"]
    C --> D["wrapped_model_provider(pre_process,post_process,vp_stage)"]
    B -->|No| E["model_provider(pre_process,post_process,vp_stage)"]
    E --> F["core_transformer_config_from_args(args)"]
    F --> G["import_module(args.spec) if args.spec else default_spec"]
    G --> H["GPTModel(...)"]
    D --> I{"post_process and role == 'critic'?"}
    H --> I
    I -->|Yes| J["_set_critic_output_layer(model,config)"]
    J --> K["LinearForLastLayer"]
    I -->|No| L["Return GPTModel"]
    K --> L
```
Sources: `[slime/backends/megatron_utils/model_provider.py:103-137]()`, `[slime/backends/megatron_utils/model_provider.py:139-165]()`

### Custom Model Providers

Users can specify a custom model provider function via `args.custom_model_provider_path` `[slime/backends/megatron_utils/model_provider.py:120]()`. The custom provider function is expected to accept `pre_process`, `post_process`, and optionally `vp_stage` arguments `[slime/backends/megatron_utils/model_provider.py:122-131]()`.

### Default Model Provider

If no custom provider is specified, the default `model_provider` function is used `[slime/backends/megatron_utils/model_provider.py:139]()`. This function:
1. Determines whether to use Transformer Engine based on `args.transformer_impl` `[slime/backends/megatron_utils/model_provider.py:152]()`.
2. Creates a `TransformerConfig` from `args` using `core_transformer_config_from_args` `[slime/backends/megatron_utils/model_provider.py:155]()`.
3. Preserves config flags such as `freeze_indexer` for MLA/DSA models `[slime/backends/megatron_utils/model_provider.py:159]()`.
4. If `args.spec` is provided, imports and evaluates the custom transformer layer specification `[slime/backends/megatron_utils/model_provider.py:161-165]()`.

### Critic Output Layer

When the `role` is "critic" and `post_process` is enabled, `_set_critic_output_layer` replaces the language model head with a `LinearForLastLayer` (producing a 1-output value head) `[slime/backends/megatron_utils/model_provider.py:103-113]`, `[slime/backends/megatron_utils/model_provider.py:133-135]()`. VLM wrappers (such as `Qwen3_5VLModel`) delegate `forward()` to an inner `language_model` that owns the LM head, which is handled automatically by checking for `language_model` `[slime/backends/megatron_utils/model_provider.py:106-113]()`. This custom linear layer correctly configures sequence parallelism `[slime/backends/megatron_utils/model_provider.py:67-82]()` and un-gathers or casts logits as needed `[slime/backends/megatron_utils/model_provider.py:90-100]()`.

Sources: `[slime/backends/megatron_utils/model_provider.py:35-165]()`

---

## Checkpoint Conversion and Initialization Utilities

Utilities like `tools/convert_hf_to_torch_dist.py` implement direct HuggingFace-to-Megatron checkpoint initialization and conversion. They establish a temporary torch distributed process group, initialize Megatron arguments via `set_default_megatron_args` and `validate_args`, instantiate the model via `get_model_provider_func`, load HuggingFace weights using `load_hf_weights`, and persist the result using Megatron's `save_checkpoint` format `[tools/convert_hf_to_torch_dist.py:95-144]()`. Additionally, `slime/backends/megatron_utils/checkpoint.py` patches sharded tensor initialization metadata checks to optimize distributed load performance for large checkpoints `[slime/backends/megatron_utils/checkpoint.py:14-91]()`.

Sources: `[tools/convert_hf_to_torch_dist.py:1-149]()`, `[slime/backends/megatron_utils/checkpoint.py:1-159]()`

---

## Memory Management, Offloading, and DeepEP Integration

### DeepEP and Torch Memory Saver Patching
`slime` integrates with `deep_ep` and `torch_memory_saver` by patching `deep_ep.Buffer.__init__` `[slime/backends/megatron_utils/__init__.py:13-43]()`. This patch temporarily disables `torch_memory_saver`'s "interesting region" tracking during the initialization of `deep_ep` buffers to prevent internal streams from conflicting with allocation tracking `[slime/backends/megatron_utils/__init__.py:15-41]()`.

### Diagram: DeepEP Buffer Initialization Patch Flow
```mermaid
graph TD
    A["deep_ep.Buffer.__init__ called"] --> B["Retrieve torch_memory_saver._impl"]
    B --> C{"Impl exists?"}
    C -->|No| D["Call original old_init"]
    C -->|Yes| E["Get current interesting region state"]
    E --> F["Set interesting region to False via cdll"]
    F --> G["Call old_init(*args,**kwargs)"]
    G --> H["Synchronize accelerator / CUDA streams"]
    H --> I["Restore original interesting region state in finally block"]
    I --> J["Return"]
```
Sources: `[slime/backends/megatron_utils/__init__.py:13-43]()`, `[tests/test_deep_ep_tms_patch.py:34-101]()`

Sources: `[slime/backends/megatron_utils/__init__.py:1-47]()`, `[tests/test_deep_ep_tms_patch.py:1-104]()`

---

# Page: Megatron Parallelism Strategies

# Megatron Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/parallelism-memory.md](docs/en/advanced/parallelism-memory.md)
- [docs/zh/advanced/parallelism-memory.md](docs/zh/advanced/parallelism-memory.md)
- [examples/fully_async/README.md](examples/fully_async/README.md)
- [examples/fully_async/run-qwen3.5-9B-fully_async.sh](examples/fully_async/run-qwen3.5-9B-fully_async.sh)
- [scripts/models/qwen3.5-9B.sh](scripts/models/qwen3.5-9B.sh)
- [scripts/run-qwen3.5-35B-A3B-sft.sh](scripts/run-qwen3.5-35B-A3B-sft.sh)
- [slime/backends/megatron_utils/cp_utils.py](slime/backends/megatron_utils/cp_utils.py)

</details>



## Purpose and Scope

This page documents the five parallelism dimensions implemented in the Megatron-LM training backend of the slime framework (`slime/backends/megatron_utils/`). It explains **Tensor Parallelism (TP)**, **Pipeline Parallelism (PP)**, **Context Parallelism (CP)**, **Expert Parallelism (EP)**, and **Data Parallelism (DP)**. It details how process groups are initialized, how data flows through parallel computations, and how these dimensions compose to enable distributed RL scaling, including dynamic batch scheduling and context-parallel sequence handling.

For backend initialization, see page 5.1. For training loop execution, see page 5.3.

Sources: [slime/backends/megatron_utils/cp_utils.py:6-21]()

---

## Overview: Five Parallelism Dimensions

slime utilizes Megatron-LM's orthogonal parallelism strategy where each dimension partitions computation across a different axis. The total GPU count is defined by: `world_size = TP × PP × CP × EP × DP`.

| Dimension | Abbreviation | Partitions | Primary Use Case |
|-----------|--------------|------------|------------------|
| **Tensor Parallelism** | TP | Weights within layers | Large hidden dimensions / attention heads |
| **Pipeline Parallelism** | PP | Layers across stages | Deep models (high layer count) |
| **Context Parallelism** | CP | Input sequences across chunks | Long contexts (e.g., 32K+ tokens) |
| **Expert Parallelism** | EP | MoE experts across GPUs | Mixture-of-Experts models |
| **Data Parallelism** | DP | Samples (gradients) | Scaling batch size across nodes |

**Initialization Flow**:
1. Actor initialization calls `monkey_patch_torch_dist()` which applies hooks to `torch.distributed` to manage `ReloadableProcessGroup` instances [slime/utils/reloadable_process_group.py:146-156]().
2. The initialization function invokes Megatron's internal initialization via `init(args)` to create NCCL process groups via `megatron.core.mpu`.
3. Parallel configuration is captured in process group states and parallel world size queries [slime/utils/reloadable_process_group.py:47-53]().

Sources: [slime/utils/reloadable_process_group.py:47-156](), [slime/backends/megatron_utils/cp_utils.py:20-21]()

---

## Process Group Topology and MPU API

The training actor queries the established topology to configure data handling and model partitioning. This configuration is essential for aligning the training backend with the rollout system.

Title: "Parallelism Group Initialization and Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Init["Reloadable Process Groups"]
        NL_MPU["Megatron MPU Topology Queries"]
    end
    subgraph "CodeEntitySpace"
        RPG["slime/utils/reloadable_process_group.py:34-107"]
        MP["slime/utils/reloadable_process_group.py:146-156"]
        CP_Utils["slime/backends/megatron_utils/cp_utils.py:20-21"]
        Dist_Utils["slime/utils/distributed_utils.py:147-148"]
    end
    NL_Init --> RPG
    NL_Init --> MP
    NL_MPU --> CP_Utils
    NL_MPU --> Dist_Utils
```

Sources: [slime/utils/reloadable_process_group.py:34-156](), [slime/utils/distributed_utils.py:147-148](), [slime/backends/megatron_utils/cp_utils.py:20-21]()

**Key MPU Queries in slime**:
*   **TP**: `mpu.get_tensor_model_parallel_world_size()` is used to calculate tensor sharding boundaries.
*   **CP**: `mpu.get_context_parallel_world_size()` and `mpu.get_context_parallel_rank()` determine sequence splitting and chunk offsets in `get_logits_and_tokens_offset_with_cp` [slime/backends/megatron_utils/cp_utils.py:20-21]().
*   **DP**: `distributed_masked_whiten` uses group-level `dist.all_reduce` across data parallel ranks [slime/utils/distributed_utils.py:147-148]().

Sources: [slime/utils/reloadable_process_group.py:34-156](), [slime/utils/distributed_utils.py:147-148](), [slime/backends/megatron_utils/cp_utils.py:20-21]()

---

## Tensor Parallelism (TP)

TP partitions individual weight matrices. In slime, TP is primarily handled by the Megatron Core model layers and custom model plugins.

*   **Sequence Parallelism Integration**: When sequence parallelism is enabled, activations are gathered and scattered across the tensor parallel group using sequence parallel region APIs [examples/fully_async/run-qwen3.5-9B-fully_async.sh:61-62](), [scripts/run-qwen3.5-35B-A3B-sft.sh:66-67]().
*   **Hybrid Architectures**: For hybrid models like Qwen3.5 and Qwen3Next, TP is managed through custom linear layers and gated attention configurations [scripts/models/qwen3.5-9B.sh:1-28]().

Sources: [examples/fully_async/run-qwen3.5-9B-fully_async.sh:61-62](), [scripts/run-qwen3.5-35B-A3B-sft.sh:66-67](), [scripts/models/qwen3.5-9B.sh:1-28]()

---

## Pipeline Parallelism (PP)

PP splits model layers into sequential stages. slime supports deep models by managing execution across PP stages and virtual pipeline stages.

*   **Process Group Teardown and Reload**: Pipeline ranks own overlapping subsets of embedding, singleton, and pipeline groups. slime handles teardown ordering via `_destroy_default_accelerator_process_group` to prevent deadlocks during group re-initialization [slime/utils/reloadable_process_group.py:79-107]().
*   **Group Invalidation**: `ReloadableProcessGroup.invalidate_process_groups()` ensures stale Python wrappers are cleared when native backends are destroyed [slime/utils/reloadable_process_group.py:95-96]().

Sources: [slime/utils/reloadable_process_group.py:79-107]()

---

## Context Parallelism (CP)

CP handles long sequences by splitting the sequence dimension across GPUs. slime supports zigzag CP and attention-based context parallel splitting.

### Ring-Attention CP (Zigzag Layout)
Each rank handles two non-contiguous chunks (Chunk 0 and Chunk 1) to support causal attention. The `get_logits_and_tokens_offset_with_cp` function calculates these offsets based on `total_length` and `response_length` [slime/backends/megatron_utils/cp_utils.py:13-51]().

### Allgather CP Mode & CP Utilities
*   **`get_logits_and_tokens_offset_with_cp`**: Computes token and logit boundaries per CP rank [slime/backends/megatron_utils/cp_utils.py:13-51]().
*   **`get_sum_of_sample_mean`**: Calculates the correct sample mean for CP by mapping the `loss_mask` to specific CP chunks [slime/backends/megatron_utils/cp_utils.py:54-139]().
*   **`all_gather_with_cp`**: Gathers tensors across all ranks in the context parallel group, ensuring the first dimension matches the full `response_length` [slime/backends/megatron_utils/cp_utils.py:142-178]().

Title: "Context Parallelism Data Flow and Code Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_CP["Context Parallel Chunking and Offsets"]
        NL_Mean["Sample Mean Calculation"]
    end
    subgraph "CodeEntitySpace"
        GLT["slime/backends/megatron_utils/cp_utils.py:13-51"]
        GSM["slime/backends/megatron_utils/cp_utils.py:54-139"]
        AGC["slime/backends/megatron_utils/cp_utils.py:142-178"]
    end
    NL_CP --> GLT
    NL_CP --> AGC
    NL_Mean --> GSM
```

Sources: [slime/backends/megatron_utils/cp_utils.py:13-178]()

---

## Expert Parallelism (EP)

For Mixture-of-Experts (MoE) models, EP distributes experts across GPUs.

*   **Expert Parallelism Configuration**: EP world size and expert tensor parallel size are configured via expert arguments [examples/fully_async/run-qwen3.5-9B-fully_async.sh:65-66](), [scripts/run-qwen3.5-35B-A3B-sft.sh:70-71]().
*   **Dispatcher Types**: MoE layers support flexible token dispatchers like DeepEP integration [scripts/run-qwen3.5-35B-A3B-sft.sh:115-116]().

Sources: [examples/fully_async/run-qwen3.5-9B-fully_async.sh:65-66](), [scripts/run-qwen3.5-35B-A3B-sft.sh:70-71](), [scripts/run-qwen3.5-35B-A3B-sft.sh:115-116]()

---

## Data Parallelism (DP) and Dynamic Scheduling

DP replicates the parallel model. slime integrates custom memory management with DP groups and reloadable process groups.

*   **ReloadableProcessGroup**: slime uses a wrapper around `torch.distributed.ProcessGroup` to manage memory-aware NCCL groups, allowing for group destruction and reloading during offload cycles [slime/utils/reloadable_process_group.py:34-107]().
*   **Distributed Whitening**: Advantage whitening is performed across the DP group via `dist.all_reduce` in `distributed_masked_whiten` to ensure stable RL training statistics [slime/utils/distributed_utils.py:111-148]().

Sources: [slime/utils/reloadable_process_group.py:34-107](), [slime/utils/distributed_utils.py:111-148]()

---

## Summary of Parallelism Interaction

The training backend orchestrates these dimensions during data preparation and loss computation.

| Operation | Implementation Point | Key Code Symbol |
|-----------|----------------------|-----------------|
| **CP Offset Logic** | `cp_utils.py` | `get_logits_and_tokens_offset_with_cp` [slime/backends/megatron_utils/cp_utils.py:13-16]() |
| **Process Group Reload** | `reloadable_process_group.py` | `_destroy_default_accelerator_process_group` [slime/utils/reloadable_process_group.py:79-85]() |
| **Distributed Whitening** | `distributed_utils.py` | `distributed_masked_whiten` [slime/utils/distributed_utils.py:111-118]() |
| **Sample Mean Accumulation**| `cp_utils.py` | `get_sum_of_sample_mean` [slime/backends/megatron_utils/cp_utils.py:54-60]() |

Sources: [slime/backends/megatron_utils/cp_utils.py:13-60](), [slime/utils/reloadable_process_group.py:79-85](), [slime/utils/distributed_utils.py:111-118]()

---

# Page: Training Loop and Loss Computation

# Training Loop and Loss Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/backends/megatron_utils/server/logprob_utils.py](slime/backends/megatron_utils/server/logprob_utils.py)
- [slime/backends/megatron_utils/server/megatron_server.py](slime/backends/megatron_utils/server/megatron_server.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



This page documents the training loop execution and loss computation mechanisms in `slime`'s Megatron-based training backend. It covers the multi-step training cycle, forward/backward pass orchestration, loss function dispatch for different RL algorithms (PPO, GRPO, REINFORCE++, SFT), log-prob capture mechanisms, and advantage/return computation. It also details the Megatron teacher server for serving log-probabilities in on-policy distillation (OPD) workflows.

For model initialization and optimizer setup, see `[slime/backends/megatron_utils/actor.py:63-171]()` (referencing [5.1 Megatron Actor Initialization and Model Setup]()). For data pipeline details, see `[slime/backends/megatron_utils/data.py:28-164]()` (referencing [5.4 Data Pipeline and Iterators]()). For advantage computation algorithms in detail, see `[slime/utils/ppo_utils.py:11-143]()` (referencing [5.5 Advantage Computation and RL Algorithms]()).

Sources: `[slime/backends/megatron_utils/loss.py:1-88]`, `[slime/backends/megatron_utils/server/megatron_server.py:83-201]()`, `[slime/backends/megatron_utils/model.py:1-40]()`

---

## Training Loop Architecture

The training loop spans three main layers: the Ray actor orchestration layer (`MegatronTrainRayActor`), the rollout-level training function (`train`), and the step-level training function. The orchestrator calls `MegatronTrainRayActor.init()` and dispatches asynchronous or synchronous training cycles based on the role (`actor` or `critic`).

### Training Execution Flow & Code Mapping

Diagram: Training Execution Flow & Code Mapping
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        ORCH[""OrchestrationScript<br/>train.py or train_async.py""]
    end
    
    subgraph CodeEntitySpace
        TRAIN[""MegatronTrainRayActor<br/>slime/backends/megatron_utils/actor.py""]
        TRAIN_FUNC[""train()<br/>slime/backends/megatron_utils/model.py""]
        FWD_STEP[""forward_step()<br/>slime/backends/megatron_utils/model.py""]
        GET_BATCH_FUNC[""get_batch()<br/>slime/backends/megatron_utils/data.py""]
        LOSS_FN[""loss_function()<br/>slime/backends/megatron_utils/loss.py""]
        OPTIMIZER[""MegatronOptimizer.step()<br/>megatron.core.optimizer""]
    end
    
    ORCH -->|"async_train(rollout_data_ref)"| TRAIN
    TRAIN -->|"role == 'actor'"| TRAIN_FUNC
    TRAIN -->|"role == 'critic'"| TRAIN_FUNC
    
    TRAIN_FUNC -->|"for step_id in range(num_steps_per_rollout)"| FWD_STEP
    FWD_STEP --> GET_BATCH_FUNC
    FWD_STEP --> LOSS_FN
    TRAIN_FUNC --> OPTIMIZER
```
Sources: `[slime/backends/megatron_utils/actor.py:63-171]()`, `[slime/backends/megatron_utils/model.py:1-40]()`, `[slime/backends/megatron_utils/data.py:28-164]()`

---

## Actor Training Flow

The actor training cycle orchestrates reference model evaluation, advantage computation, and multi-step policy updates.

### Actor Cycle Detail

Diagram: Actor Training Cycle
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        INIT[""ActorInitialization""]
    end

    subgraph CodeEntitySpace
        START[""MegatronTrainRayActor.init()""]
        ITERATOR[""get_data_iterator()<br/>slime/backends/megatron_utils/actor.py""]
        REF[""_switch_model('ref')<br/>get_log_probs_and_entropy()""]
        TEACHER[""_switch_model('teacher')<br/>get_log_probs_and_entropy()""]
        OLD_ACTOR[""_switch_model('old_actor')<br/>get_log_probs_and_entropy()""]
        ADV[""compute_advantages_and_returns()<br/>slime/backends/megatron_utils/loss.py""]
        TRAIN_LOOP[""train()<br/>slime/backends/megatron_utils/model.py""]
        BACKUP[""TensorBackuper.backup('actor')<br/>slime/utils/tensor_backper.py""]
    end
    
    INIT --> START
    START --> ITERATOR
    ITERATOR --> REF
    REF -->|"if with_opd_teacher"| TEACHER
    TEACHER --> OLD_ACTOR
    REF -->|"else"| OLD_ACTOR
    OLD_ACTOR --> ADV
    ADV --> TRAIN_LOOP
    TRAIN_LOOP --> BACKUP
```
Sources: `[slime/backends/megatron_utils/actor.py:123-160]()`, `[slime/backends/megatron_utils/loss.py:46-53]()`, `[slime/backends/megatron_utils/model.py:53-100]()`

**Key Operations:**
1. **Data Iterator Creation**: Creates iterators with micro-batch scheduling via `get_data_iterator()` `[slime/backends/megatron_utils/actor.py:44]()`.
2. **Reference Model Forward**: Computes `ref_log_probs` for KL divergence penalty by switching the model state `[slime/backends/megatron_utils/actor.py:134-136]()`.
3. **Teacher Model Forward**: Computes `teacher_log_probs` for on-policy distillation `[slime/backends/megatron_utils/actor.py:138-140]()`.
4. **Advantage Computation**: Dispatches to `compute_advantages_and_returns()` (GAE, GRPO, REINFORCE++) `[slime/backends/megatron_utils/loss.py:48]()`.
5. **Training Loop**: Executes gradient steps using `train()` `[slime/backends/megatron_utils/model.py:53]()`.
6. **Weight Backup**: Updates CPU-side weight cache via `TensorBackuper` `[slime/backends/megatron_utils/actor.py:128-132]()`.

Sources: `[slime/backends/megatron_utils/actor.py:63-171]()`, `[slime/backends/megatron_utils/loss.py:46-53]()`

---

## Forward Step and Batch Processing

Within each training step, `forward_step()` is passed to Megatron's pipeline-parallel forward-backward engine to fetch batches and compute loss.

### Batch Processing Pipeline

Diagram: Batch Processing Pipeline
```mermaid
graph TB
    subgraph CodeEntitySpace
        GET_BATCH_CALL[""get_batch()<br/>slime/backends/megatron_utils/data.py""]
        ITER_NEXT[""DataIterator.get_next()<br/>slime/backends/megatron_utils/data.py""]
        CP_SLICE_FUNC[""slice_with_cp()<br/>slime/backends/megatron_utils/cp_utils.py""]
        PACKED_FUNC[""PackedSeqParamsWithCPUOffsets<br/>slime/backends/megatron_utils/data.py""]
    end
    
    GET_BATCH_CALL -.uses.-> ITER_NEXT
    ITER_NEXT --> CP_SLICE_FUNC
    CP_SLICE_FUNC --> PACKED_FUNC
```
Sources: `[slime/backends/megatron_utils/data.py:15-164]()`, `[slime/backends/megatron_utils/cp_utils.py:1-43]()`

**Batch Processing Details:**
1. **Micro-Batch Fetching**: `DataIterator.get_next()` returns subsets of samples based on micro-batch definitions `[slime/backends/megatron_utils/data.py:167-242]()`.
2. **Context Parallel Slicing**: For CP>1, tokens are split into chunks per rank using `slice_with_cp()` or concatenated globally in allgather CP mode `[slime/backends/megatron_utils/data.py:55-89]()`.
3. **Padding**: Tokens are padded to multiples of `pad_size` to reduce memory fragmentation `[slime/backends/megatron_utils/data.py:96-101]()`.
4. **Packed Sequence Parameters**: Creates `PackedSeqParamsWithCPUOffsets` with `qkv_format="thd"` for varlen attention kernels alongside CPU sequence boundaries `[slime/backends/megatron_utils/data.py:15-115]()`.

Sources: `[slime/backends/megatron_utils/data.py:28-164]`, `[slime/backends/megatron_utils/cp_utils.py:1-43]()`

---

## Loss Function Dispatch and Algorithm Mapping

The loss module serves as a dispatcher that routes to the appropriate loss computation based on configuration parameters.

### Dispatcher Code Mapping

Diagram: Loss Function Dispatcher
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        ALG[""LossRoutingPolicy""]
    end

    subgraph CodeEntitySpace
        ENTRY[""loss_function()<br/>slime/backends/megatron_utils/loss.py""]
        REDUCER[""get_sum_of_sample_mean()<br/>slime/backends/megatron_utils/cp_utils.py""]
        COMP_POLICY[""compute_policy_loss()<br/>slime/utils/ppo_utils.py""]
        COMP_CISPO[""compute_cispo_loss()<br/>slime/utils/ppo_utils.py""]
    end
    
    ALG --> ENTRY
    ENTRY --> REDUCER
    REDUCER --> COMP_POLICY
    COMP_POLICY --> COMP_CISPO
```
Sources: `[slime/backends/megatron_utils/loss.py:35-53]()`, `[slime/backends/megatron_utils/cp_utils.py:33-38]()`, `[slime/utils/ppo_utils.py:11-22]()`

**Key Components:**
- **Sum-of-Sample-Mean Reducer**: `get_sum_of_sample_mean()` correctly averages per-token losses while handling Context Parallel splits and token-weighted rollouts `[slime/backends/megatron_utils/cp_utils.py:36]()`.
- **Policy Loss**: Computes RL policy gradient loss with optional KL penalties.
- **Value Loss**: Computes MSE between predicted values and returns.
- **SFT Loss**: Implements standard supervised fine-tuning cross-entropy loss.

Sources: `[slime/backends/megatron_utils/loss.py:35-53]()`, `[slime/backends/megatron_utils/cp_utils.py:33-38]()`

---

## Policy Loss and Log-Probability Capture

Policy loss implements algorithms like PPO, GRPO, and REINFORCE++ with support for GSPO (sequence-level KL) and CISPO (MiniMax-M1 clipped IS).

### Log-Probability Capture Mechanics
Slime supports optional capture of per-sample policy log-probabilities computed during the training forward pass via `enable_log_prob_capture()` `[slime/backends/megatron_utils/loss.py:55-58]()`, `_maybe_capture_log_probs()` `[slime/backends/megatron_utils/loss.py:69-87]()`, and `drain_captured_log_probs()` `[slime/backends/megatron_utils/loss.py:61-66]()`. This avoids redundant recomputation passes when debug data dumping is enabled, utilizing `get_responses()` to parse response-aligned chunks across context-parallel ranks `[slime/backends/megatron_utils/loss.py:103-133]()`.

For `rollout_top_p` sampling, `get_rollout_top_p_logprob_kwargs()` `[slime/backends/megatron_utils/loss.py:89-100]()` prepares arguments for `calculate_topk_log_probs()` `[slime/utils/ppo_utils.py:114-134]()` or `calculate_ragged_log_probs()` `[slime/utils/ppo_utils.py:137-143]()` to compute log-probabilities for the top-p tokens. These functions handle vocab-parallel logits efficiently without requiring a full vocabulary gather.

Sources: `[slime/backends/megatron_utils/loss.py:46-100]()`, `[slime/utils/ppo_utils.py:11-36]()`, `[slime/utils/ppo_utils.py:114-143]()`

---

## Advantage and Return Computation

Advantage estimation is dispatched via `compute_advantages_and_returns()` depending on the configured estimator `[slime/backends/megatron_utils/loss.py:48]()`.

| Estimator | Function | Characteristics |
| :-------- | :------- | :-------------- |
| **GRPO** | `get_grpo_returns()` | Group Relative Policy Optimization returns `[slime/utils/ppo_utils.py:24]()`. |
| **PPO (GAE)** | `get_advantages_and_returns_batch()` | Generalized Advantage Estimation `[slime/utils/ppo_utils.py:22]()`. |
| **REINFORCE++** | `get_reinforce_plus_plus_returns()` | Discounted returns with per-token KL penalty `[slime/utils/ppo_utils.py:27]()`. |

Sources: `[slime/backends/megatron_utils/loss.py:47-48]()`, `[slime/utils/ppo_utils.py:11-27]()`

---

## Megatron Teacher Server (OPD)

The Megatron backend includes a teacher server for On-Policy Distillation (OPD), providing an HTTP interface for rollout engines to query log-probabilities from a teacher model.

### Teacher Server Architecture

Diagram: Teacher Server Architecture
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        ROUT[""RolloutManager<br/>slime/rollout/rollout_manager.py""]
    end
    
    subgraph CodeEntitySpace
        HTTP[""AIOHTTP Server<br/>slime/agent/aiohttp_threaded.py""]
        SM[""SampleManager<br/>slime/backends/megatron_utils/server/megatron_server.py""]
        WORKER[""MegatronTrainRayActor<br/>slime/backends/megatron_utils/actor.py""]
    end
    
    ROUT -->|"HTTP POST /logprob"| HTTP
    HTTP --> SM
    WORKER -->|"get_input_data()"| SM
    WORKER -->|"forward_only()"| WORKER
    WORKER -->|"set_output_data()"| SM
    SM -->|"HTTP Response"| HTTP
```
Sources: `[slime/backends/megatron_utils/server/megatron_server.py:83-201]()`, `[slime/backends/megatron_utils/server/logprob_utils.py:20-48]()`, `[slime/backends/megatron_utils/actor.py:63-71]()`

**Key Components:**
- **SampleManager**: A Ray actor maintaining a request queue and tracking inflight log-prob requests from rollout engines `[slime/backends/megatron_utils/server/megatron_server.py:83-98]()`. It handles submission of requests `[slime/backends/megatron_utils/server/megatron_server.py:102-145]()` and provides methods to retrieve input data for workers `[slime/backends/megatron_utils/server/megatron_server.py:193-201]()`.
- **Distributed Sampling**: `sample_from_vocab_parallel_logits_without_full_gather()` samples token IDs and log-probs from TP-sharded logits without full vocabulary gathers `[slime/backends/megatron_utils/server/logprob_utils.py:20-48]()`. This function efficiently handles sampling from a distributed vocabulary by performing a two-stage sampling process: first, determining which TP rank owns each sample slot, and then each rank sampling local vocab IDs for its assigned slots `[slime/backends/megatron_utils/server/logprob_utils.py:29-35]()`.

Sources: `[slime/backends/megatron_utils/server/megatron_server.py:83-201]()`, `[slime/backends/megatron_utils/server/logprob_utils.py:20-48]()`

---

# Page: Data Pipeline and Iterators

# Data Pipeline and Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/dp_schedule.py](slime/utils/dp_schedule.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/seqlen_balancing.py](slime/utils/seqlen_balancing.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_cp_utils.py](tests/test_cp_utils.py)
- [tests/test_dp_schedule.py](tests/test_dp_schedule.py)
- [tests/test_loss_cp_invariance.py](tests/test_loss_cp_invariance.py)
- [tests/test_metric_report.py](tests/test_metric_report.py)
- [tests/test_metric_report_dist.py](tests/test_metric_report_dist.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



## Purpose and Scope

This document describes how rollout data flows through the Megatron training backend, covering the transformation from `RolloutBatch` and `Sample` objects into micro-batches suitable for pipeline-parallel training. Key topics include the `DataIterator` class `[slime/backends/megatron_utils/data.py:167-243]`, dynamic batching strategies, sequence packing (`thd` format), context-parallel (CP) data slicing `[slime/backends/megatron_utils/cp_utils.py:1-125]`, and response extraction for reinforcement learning loss computation `[slime/backends/megatron_utils/loss.py:103-170]`.

Sources: `[slime/backends/megatron_utils/data.py:15-243]`, `[slime/backends/megatron_utils/model.py:35-36]`, `[slime/utils/types.py:107-154]`

---

## Data Flow Overview

The data pipeline transforms rollout results into training-ready batches through several stages, ensuring synchronization across data-parallel (DP) ranks and alignment with model parallelism.

### Training Data Transformation Pipeline
Title: "From Rollout Samples to Megatron Micro-batches"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Rollout["Rollout Phase Samples"]
        NL_Prep["Data Preparation and Preprocessing"]
        NL_Iter["Iterator Generation"]
        NL_Batch["Micro-batch Packing"]
        NL_Train["Training Forward and Loss"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RB["RolloutBatch / Sample<br/>slime.utils.types"]
        GDI["get_data_iterator<br/>slime.backends.megatron_utils.model"]
        DI["DataIterator<br/>slime.backends.megatron_utils.data.DataIterator"]
        GB["get_batch<br/>slime.backends.megatron_utils.data.get_batch"]
        PSP["PackedSeqParams<br/>megatron.core.packed_seq_params"]
        FS["forward_step<br/>megatron.core.pipeline_parallel"]
        GR["get_responses<br/>slime.backends.megatron_utils.loss"]
        LOSS["loss_function<br/>slime.backends.megatron_utils.loss"]
    end

    NL_Rollout --> RB
    RB --> GDI
    GDI --> DI
    DI --> GB
    GB --> PSP
    PSP --> FS
    FS --> GR
    GR --> LOSS

    NL_Prep --> RB
    NL_Iter --> GDI
    NL_Batch --> GB
    NL_Train --> FS
```
Sources: `[slime/backends/megatron_utils/model.py:21-36]`, `[slime/backends/megatron_utils/data.py:15-243]`, `[slime/backends/megatron_utils/loss.py:103-170]`, `[slime/utils/dp_schedule.py:82-111]`

**Key Stages:**

1.  **Rollout Ingestion**: Rollout samples are collected into `RolloutBatch` and `Sample` structures `[slime/utils/types.py:107-154]`.
2.  **`DataIterator` Creation**: Computes micro-batch schedules using `build_dp_schedule` `[slime/utils/dp_schedule.py:82-111]` and creates iterator instances `[slime/backends/megatron_utils/data.py:167-243]`.
3.  **`get_batch`**: Prepares model inputs by slicing for context parallelism, concatenating sequences into packed formats, and building `PackedSeqParams` `[slime/backends/megatron_utils/data.py:28-164]`.
4.  **`get_responses`**: A generator that yields response-aligned logits and tokens during forward passes, handling both standard ring-attention and allgather CP formats `[slime/backends/megatron_utils/loss.py:103-170]`.

Sources: `[slime/backends/megatron_utils/model.py:21-36]`, `[slime/backends/megatron_utils/data.py:15-243]`, `[slime/backends/megatron_utils/loss.py:103-170]`, `[slime/utils/dp_schedule.py:82-111]`

---

## DataIterator Class

The `DataIterator` class provides micro-batch iteration over a `RolloutBatch` dictionary `[slime/backends/megatron_utils/data.py:167-243]`. It supports both fixed-size batching and dynamic scheduling where indices are pre-computed to balance load.

### Data Entity Relationship
Title: "DataIterator and RolloutBatch Code Mapping"
```mermaid
classDiagram
    subgraph NaturalLanguageSpace["Natural Language Space"]
        direction TB
        ConceptIterable["Micro-batch Iterable Schedule"]
        ConceptPayload["Rollout Sample Fields"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        direction TB
        DataIterator["DataIterator<br/>slime.backends.megatron_utils.data.DataIterator"]
        RolloutBatch["RolloutBatch<br/>slime.utils.types"]
        GetNext["get_next()<br/>slime.backends.megatron_utils.data.DataIterator"]
    end

    ConceptIterable --> DataIterator : "instantiates"
    ConceptPayload --> RolloutBatch : "contains"
    DataIterator --> RolloutBatch : "iterates via micro_batch_indices"
    DataIterator --> GetNext : "exposes"
```
Sources: `[slime/backends/megatron_utils/data.py:167-243]`, `[slime/utils/types.py:107-154]`

### Batching Strategies

*   **Dynamic Scheduling**: When `micro_batch_indices` is provided, the iterator selects specific samples for each micro-batch based on pre-computed indices to balance workload `[slime/backends/megatron_utils/data.py:167-243]`.
*   **Virtual Pipeline Parallelism (VPP)**: If `vpp_size > 1`, the actor aligns micro-batch groups based on `microbatch_group_size_per_vp_stage` `[slime/utils/dp_schedule.py:112-125]`.
*   **Context Parallelism (CP)**: Data is sliced to accommodate the CP world size, ensuring each rank receives its designated segment of the sequence `[slime/backends/megatron_utils/data.py:55-90]`.

Sources: `[slime/backends/megatron_utils/data.py:167-243]`, `[slime/utils/dp_schedule.py:112-125]`

---

## Dynamic Batching and Sequence Length Balancing

To maximize GPU utilization and prevent out-of-memory errors, the system can dynamically determine micro-batch sizes based on actual sequence lengths in the rollout. This logic is handled by `build_dp_schedule` `[slime/utils/dp_schedule.py:82-210]`.

### Schedule Computation Algorithm
Title: "Dynamic DP Schedule Computation Flow"
```mermaid
graph TB
    Start["Start: build_dp_schedule"]
    
    Check{"use_dynamic_batch_size?"}
    
    Fixed["Fixed_Schedule:<br/>Static chunking by micro_batch_size"]
    
    Dynamic["Dynamic_Schedule"]
    CalcMB["For_each_step:_pack_step_into_mbs<br/>slime.utils.dp_schedule"]
    VPPRound["Round_up_to_align_to_threshold<br/>dp_size * mb_group"]
    Balance["expand_bins_by_splitting<br/>slime.utils.seqlen_balancing"]
    
    End["Return_(partitions, micro_batch_indices, num_microbatches)"]
    
    Start --> Check
    Check -->|False| Fixed
    Check -->|True| Dynamic
    Dynamic --> CalcMB
    CalcMB --> VPPRound
    VPPRound --> Balance
    Fixed --> End
    Balance --> End
```
Sources: `[slime/utils/dp_schedule.py:82-210]`, `[slime/utils/seqlen_balancing.py:1-170]`

### Implementation Details

1.  **Step-based Grouping**: Samples are grouped by rollout ID (using `rollout_indices`) so that multiple training segments from the same rollout stay in the same training step `[slime/utils/dp_schedule.py:130-133]`.
2.  **Packing**: `_pack_step_into_mbs` `[slime/utils/dp_schedule.py:55-80]` groups samples into micro-batches. If `use_dynamic_batch_size` is enabled, it uses `first_fit_pack` `[slime/utils/seqlen_balancing.py:159-170]` to keep total tokens per bin within `max_tokens_per_gpu * cp_size` `[slime/utils/dp_schedule.py:118-120]`.
3.  **DP Synchronization**: All DP ranks agree on the global number of micro-batches per step (aligned to `dp_size * mb_group`) to maintain pipeline parallelism synchronization `[slime/utils/dp_schedule.py:125-143]`.
4.  **Token Balancing**: If the number of bins is less than the target, bin splitting utility `[slime/utils/seqlen_balancing.py:1-170]` is used to split the largest multi-sample bins until the alignment threshold is met `[slime/utils/dp_schedule.py:182-192]`.
5.  **FLOPs Balancing**: If `balance_by_flops` is enabled, `get_seqlen_balanced_partitions` `[slime/utils/seqlen_balancing.py:125-156]` uses Karmarkar-Karp `[slime/utils/seqlen_balancing.py:19-122]` to balance estimated FLOPs across ranks `[slime/utils/dp_schedule.py:72-75]`.

Sources: `[slime/utils/dp_schedule.py:1-210]`, `[slime/utils/seqlen_balancing.py:1-170]`, `[slime/backends/megatron_utils/data.py:28-164]`

---

## Context Parallelism Data Slicing

Context Parallelism (CP) allows training on sequences longer than a single GPU's memory by splitting the sequence dimension across GPUs in a CP group.

### CP Slicing Patterns

*   **Standard CP (Ring-Attention)**: Splits each sequence into `cp_size` chunks using `slice_with_cp` `[slime/backends/megatron_utils/cp_utils.py:1-125]` to distribute sequence segments based on rank `[slime/backends/megatron_utils/data.py:88]`.
*   **DSA Allgather**: If `allgather_cp` is enabled, the system concatenates all sequences first, pads the global stream, and then slices contiguous chunks for each CP rank `[slime/backends/megatron_utils/data.py:69-86]`.

### Implementation of CP Slicing
The `get_batch` function handles these transitions. For non-DSA CP, it applies `slice_with_cp` to each token tensor `[slime/backends/megatron_utils/data.py:88]`. For DSA mode, it performs a global concatenation and chunking `[slime/backends/megatron_utils/data.py:69-86]`. Loss masks are similarly sliced or chunked to maintain alignment `[slime/backends/megatron_utils/data.py:122-149]`.

Sources: `[slime/backends/megatron_utils/data.py:28-149]`, `[slime/backends/megatron_utils/cp_utils.py:1-125]`

---

## Batch Preparation with Packed Sequences

The `get_batch` function `[slime/backends/megatron_utils/data.py:28-164]` transforms raw token lists into the `thd` (Total-length, Heads, Dimension) format required by Megatron core.

### THD Packing Logic

1.  **Slicing**: Tokens are sliced according to the CP configuration (standard or DSA) `[slime/backends/megatron_utils/data.py:69-89]`.
2.  **Cumulative Lengths**: `cu_seqlens` are constructed to track the boundaries of individual sequences within the packed 1D tensor `[slime/backends/megatron_utils/data.py:90-94]`.
3.  **Padding**: The packed tensor is padded to a multiple of `pad_size` (which is `tp_size * pad_multiplier`) to optimize kernel execution and reduce memory fragmentation `[slime/backends/megatron_utils/data.py:61]`.
4.  **PackedSeqParams**: Megatron's `PackedSeqParams` (wrapped by `PackedSeqParamsWithCPUOffsets`) is initialized with the computed `cu_seqlens` and `max_seqlen` using `qkv_format="thd"` `[slime/backends/megatron_utils/data.py:107-115]`.

### Multimodal Data
If `multimodal_train_inputs` are present in the batch, `get_batch` concatenates the multimodal tensors across the micro-batch `[slime/backends/megatron_utils/data.py:151-164]`. This handles visual inputs by joining tensors from different samples into a single training input dictionary.

Sources: `[slime/backends/megatron_utils/data.py:15-164]`

---

## Summary of Data Pipeline Components

| Component | Responsibility | File Reference |
|-----------|---------------|----------------|
| **`DataIterator`** | Manages micro-batch indexing and iteration | `[slime/backends/megatron_utils/data.py:167-243]` |
| **`get_batch`** | Prepares packed tensors and `PackedSeqParams` | `[slime/backends/megatron_utils/data.py:28-164]` |
| **`build_dp_schedule`** | Orchestrates DP-synchronized micro-batch scheduling | `[slime/utils/dp_schedule.py:82-210]` |
| **`get_seqlen_balanced_partitions`** | Balances workload across DP ranks | `[slime/utils/seqlen_balancing.py:125-156]` |
| **`karmarkar_karp`** | Largest differencing method for partition balancing | `[slime/utils/seqlen_balancing.py:19-122]` |

Sources: `[slime/backends/megatron_utils/data.py:15-243]`, `[slime/utils/dp_schedule.py:1-210]`, `[slime/utils/seqlen_balancing.py:19-170]`

---

# Page: Advantage Computation and RL Algorithms

# Advantage Computation and RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/observability/rollout_data_utils.py](slime/observability/rollout_data_utils.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/score_centering.py](slime/utils/score_centering.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_ppo_logprob_entropy.py](tests/test_ppo_logprob_entropy.py)
- [tests/test_ppo_logprob_entropy_gpu.py](tests/test_ppo_logprob_entropy_gpu.py)
- [tests/test_qwen3_0.6B_parallel_check.py](tests/test_qwen3_0.6B_parallel_check.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)
- [tests/test_score_centering.py](tests/test_score_centering.py)
- [tests/test_score_centering_transport.py](tests/test_score_centering_transport.py)

</details>



This page documents the advantage computation system and the reinforcement learning (RL) algorithm implementations in `slime`. These components convert raw rewards into training signals (advantages and returns) that guide policy optimization. For details on the loss computation and training step consuming these advantages, see [5.3 Training Loop and Loss Computation]().

Sources: [slime/backends/megatron_utils/loss.py:1-29](), [slime/utils/ppo_utils.py:11-29]()

## Overview

The advantage computation system supports multiple RL algorithms through a unified interface centered around advantage estimation routines implemented across `slime/backends/megatron_utils/loss.py` [slime/backends/megatron_utils/loss.py:1-29]() and `slime/utils/ppo_utils.py` [slime/utils/ppo_utils.py:11-29](). This system performs the following primary stages:

1. Extracts rewards, log-probabilities, values, and masks from rollout batch buffers (`RolloutBatch`) [slime/backends/megatron_utils/loss.py:31-31]().
2. Computes KL divergences between current policies and reference/base policies via `compute_approx_kl` [slime/utils/ppo_utils.py:18-18]().
3. Dispatches and applies the selected advantage estimator based on runtime arguments (`args.advantage_estimator`) [slime/utils/ppo_utils.py:11-29]().
4. Optionally normalizes advantages across the data-parallel (DP) group using `distributed_masked_whiten` [slime/utils/distributed_utils.py:11-11]().

Supported algorithms include GRPO (Group Relative Policy Optimization), PPO (Proximal Policy Optimization) with Generalized Advantage Estimation (GAE), GSPO (Group-wise Sequence Policy Optimization), CISPO, REINFORCE++, and score-centering corrections.

Sources: [slime/backends/megatron_utils/loss.py:1-29](), [slime/utils/ppo_utils.py:11-29](), [slime/utils/distributed_utils.py:11-11]()

## Advantage Computation Pipeline

The following diagram illustrates the mapping between conceptual data processing stages and the underlying code entities for advantage computation, bridging natural language spaces to code entity spaces.

### Advantage Computation Flow and Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["RawRewardsAndLogProbs"]
        N2["KLDivergenceComputation"]
        N3["AdvantageEstimatorSelection"]
        N4["DistributedAdvantageWhitening"]
    end
    
    subgraph "CodeEntitySpace"
        C1["RolloutBatch<br/>[slime/backends/megatron_utils/loss.py:31-31]()"]
        C2["compute_approx_kl<br/>[slime/utils/ppo_utils.py:18-18]()"]
        C3["get_advantages_and_returns_batch<br/>[slime/utils/ppo_utils.py:23-23]()"]
        C4["distributed_masked_whiten<br/>[slime/utils/distributed_utils.py:11-11]()"]
    end
    
    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    C1 --> C2 --> C3 --> C4
```

Sources: [slime/backends/megatron_utils/loss.py:1-31](), [slime/utils/ppo_utils.py:18-23](), [slime/utils/distributed_utils.py:11-11]()

## Advantage Estimator Implementations

### GRPO (Group Relative Policy Optimization)

GRPO computes advantages by subtracting the group-mean reward and scaling by the standard deviation within a prompt group. In the Megatron backend, scalar rewards are expanded to per-token dimensions. The advantage for each token incorporates KL penalties: $A_t = R - \beta \cdot KL_t$, where $R$ is the group-relative sequence reward and $\beta$ is the KL penalty coefficient [slime/utils/ppo_utils.py:24-24](). The implementation invokes `get_grpo_returns` to handle group expansion and normalization [slime/utils/ppo_utils.py:24-24]().

Sources: [slime/utils/ppo_utils.py:24-24](), [slime/backends/megatron_utils/loss.py:1-29]()

### PPO with Generalized Advantage Estimation (GAE)

PPO uses GAE to balance bias and variance in value-based updates. The system provides batch-oriented advantage and return calculation routines via `get_advantages_and_returns_batch` [slime/utils/ppo_utils.py:23-23]().

| Parameter | Code Variable | Default | Description |
|-----------|---------------|---------|-------------|
| Discount Factor ($\gamma$) | `args.gamma` | 1.0 | Temporal discount factor |
| GAE Parameter ($\lambda$) | `args.lambd` | 0.95 | Bias-variance tradeoff parameter |

Sources: [slime/utils/ppo_utils.py:23-23](), [slime/backends/megatron_utils/loss.py:1-29]()

### GSPO (Group-wise Sequence Policy Optimization)

GSPO calculates advantages using sequence-level KL divergence instead of per-token KL granularity, yielding a constant advantage value across all tokens within a given sequence. Sequence-level KL is computed via `compute_gspo_kl`, which averages mask-weighted KL across the sequence length and broadcasts it back to individual tokens [slime/utils/ppo_utils.py:20-20]().

Sources: [slime/utils/ppo_utils.py:20-20](), [slime/utils/ppo_utils.py:22-29]()

### REINFORCE++

REINFORCE++ implements discounted returns with per-token KL penalties and baseline subtraction for variance reduction. Returns are calculated as $G_t = r_t + \gamma \cdot G_{t+1}$ where $r_t$ integrates the KL penalty [slime/utils/ppo_utils.py:27-27](). Baseline advantages are derived using `get_reinforce_plus_plus_baseline_advantages` [slime/utils/ppo_utils.py:26-26](), and sequence returns are computed via `get_reinforce_plus_plus_returns` [slime/utils/ppo_utils.py:27-27]().

Sources: [slime/utils/ppo_utils.py:22-27](), [slime/backends/megatron_utils/loss.py:1-29]()

## Score Centering and Importance Sampling

To correct for off-policy drift and stabilize training objectives, `slime` incorporates score-centering utilities (`score_centering_correction`) [slime/utils/score_centering.py:40-54]() alongside importance sampling modes (`importance_weights`) [slime/utils/ppo_utils.py:28-35](). 

The importance weights function supports modes like truncation importance sampling (`tis`) and modified importance sampling (`mis`), handling clipping bounds (`low`, `high`) to regulate off-policy action ratios [slime/utils/ppo_utils.py:28-35](). Score centering adjusts the policy gradient target using top-k log-probabilities and truncated distribution corrections [tests/test_score_centering.py:58-81]().

The configuration for score centering's importance sampling is determined by `get_score_centering_is_config` [slime/utils/score_centering.py:15-37](), which checks `args.use_tis`, `args.custom_tis_function_path`, and clipping bounds (`args.tis_clip_low`, `args.tis_clip`). Validation is handled by `validate_score_centering_args` [slime/utils/score_centering.py:94-124]().

### Score Centering Pipeline and Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        S1["ScoreCenteringConfigValidation"]
        S2["ImportanceSamplingWeights"]
        S3["HeadCorrectionComputation"]
    end
    
    subgraph "CodeEntitySpace"
        SC1["validate_score_centering_args<br/>[slime/utils/score_centering.py:94-124]()"]
        SC2["importance_weights<br/>[slime/utils/ppo_utils.py:28-35]()"]
        SC3["score_centering_correction<br/>[slime/utils/score_centering.py:40-54]()"]
    end
    
    S1 --> SC1
    S2 --> SC2
    S3 --> SC3
    SC1 --> SC2 --> SC3
```

Sources: [slime/utils/score_centering.py:15-54](), [slime/utils/ppo_utils.py:28-35](), [tests/test_score_centering.py:58-81](), [slime/utils/score_centering.py:94-124]()

## Context Parallelism (CP) Support

Training large LLMs often requires Context Parallelism (CP), splitting sequence tokens across multiple ranks. Advantage estimation and return calculations must account for this distributed layout.

### CP Implementation Details

The function `get_logits_and_tokens_offset_with_cp` determines token and logit offsets for zigzag CP layouts [slime/backends/megatron_utils/cp_utils.py:13-51](). When using all-gather context parallelism (DSA mode), sequences are reconstructed using `all_gather_with_cp` prior to advantage computation and subsequently redistributed [slime/backends/megatron_utils/cp_utils.py:142-178]().

The utility function `get_sum_of_sample_mean` ensures correct reduction across CP ranks when computing per-sample means and token-weighted averages [slime/backends/megatron_utils/cp_utils.py:60-139]().

### Context Parallel Slicing and Reduction

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_CP["ContextParallelSplit"]
        NL_GATHER["FullSequenceReconstruction"]
        NL_REDUCE["SampleMeanReduction"]
    end
    
    subgraph "CodeEntitySpace"
        CE_OFFSET["get_logits_and_tokens_offset_with_cp<br/>[slime/backends/megatron_utils/cp_utils.py:13-51]()"]
        CE_GATHER["all_gather_with_cp<br/>[slime/backends/megatron_utils/cp_utils.py:142-178]()"]
        CE_REDUCE["get_sum_of_sample_mean<br/>[slime/backends/megatron_utils/cp_utils.py:60-139]()"]
    end
    
    NL_CP --> CE_OFFSET
    NL_GATHER --> CE_GATHER
    NL_REDUCE --> CE_REDUCE
    CE_OFFSET --> CE_GATHER --> CE_REDUCE
```

Sources: [slime/backends/megatron_utils/cp_utils.py:13-51](), [slime/backends/megatron_utils/cp_utils.py:142-178](), [slime/backends/megatron_utils/cp_utils.py:60-139]()

## Advantage Normalization

When advantages are finalized, they undergo distributed whitening if enabled, ensuring zero mean and unit variance across the entire data-parallel group [slime/utils/distributed_utils.py:11-11](). 

The `distributed_masked_whiten` function aggregates advantages using distributed reduction operations and normalizes only valid tokens where `loss_mask == 1` [slime/utils/distributed_utils.py:11-11]().

Sources: [slime/utils/distributed_utils.py:11-11](), [slime/backends/megatron_utils/loss.py:1-29]()

## Off-Policy Sequence Masking (OPSM) and Loss Functions

To preserve stability during off-policy training, `compute_opsm_mask` evaluates sequence-level divergence and masks out samples where advantages are negative and KL divergence exceeds threshold limits [slime/utils/ppo_utils.py:21-21]().

Policy optimization consumes computed advantages through specialized loss functions located in `slime/utils/ppo_utils.py`:
- **PPO Loss**: Standard clipped surrogate objective implemented via `compute_policy_loss` [slime/utils/ppo_utils.py:22-22]().
- **CISPO Loss**: Clipped IS Policy Optimization implemented via `compute_cispo_loss` [slime/utils/ppo_utils.py:19-19]().

Sources: [slime/utils/ppo_utils.py:19-22]()

## Log-Probability Computation

The system provides several methods for calculating log-probabilities, crucial for KL divergence and policy gradient calculations.

### `calculate_log_probs_and_entropy`

This function computes log-probabilities and entropy for a given set of logits and tokens [slime/utils/ppo_utils.py:14-16](). It is a general utility used across various RL algorithms.

### `calculate_ragged_log_probs`

For scenarios where the vocabulary support is not dense (e.g., when using `top_p` sampling), `calculate_ragged_log_probs` [slime/utils/ppo_utils.py:16-17]() is used via `_VocabParallelRaggedLogProbs` [slime/utils/ppo_utils.py:137-143](). This function normalizes only over the recorded support, avoiding the need to gather the entire vocabulary.

### `calculate_topk_log_probs`

When `top_k` sampling is used, `calculate_topk_log_probs` [slime/utils/ppo_utils.py:114-135]() computes full-vocab-normalized log-probabilities for arbitrary token IDs. This is implemented via `_VocabParallelTopKLogProbs` [slime/utils/ppo_utils.py:38-113](), which manages FP32 workspace efficiently during forward and backward passes, especially under vocabulary parallelism.

### Log-Probability Capture

For debugging and analysis, the system can capture per-sample policy log-probabilities computed during the training forward pass.
- `enable_log_prob_capture()` [slime/backends/megatron_utils/loss.py:55-58]() starts the capture.
- `_maybe_capture_log_probs()` [slime/backends/megatron_utils/loss.py:69-87]() snapshots the log-probabilities.
- `drain_captured_log_probs()` [slime/backends/megatron_utils/loss.py:61-66]() retrieves the captured data and stops capturing.

Sources: [slime/utils/ppo_utils.py:14-17](), [slime/utils/ppo_utils.py:38-135](), [slime/utils/ppo_utils.py:137-143](), [slime/backends/megatron_utils/loss.py:55-87]()

## Summary of Key Functions

| Function | File Path | Purpose |
|----------|-----------|---------|
| `get_advantages_and_returns_batch` | `slime/utils/ppo_utils.py` | Batch advantage and return calculation [slime/utils/ppo_utils.py:23-23](). |
| `compute_approx_kl` | `slime/utils/ppo_utils.py` | Computes approximate KL divergence variants [slime/utils/ppo_utils.py:18-18](). |
| `score_centering_correction` | `slime/utils/score_centering.py` | Computes score centering adjustments for distribution shifts [slime/utils/score_centering.py:40-54](). |
| `get_sum_of_sample_mean` | `slime/backends/megatron_utils/cp_utils.py` | Calculates sample-averaged reductions under context parallelism [slime/backends/megatron_utils/cp_utils.py:60-139](). |
| `distributed_masked_whiten` | `slime/utils/distributed_utils.py` | Performs distributed masked whitening across DP ranks [slime/utils/distributed_utils.py:11-11](). |
| `compute_opsm_mask` | `slime/utils/ppo_utils.py` | Computes Off-Policy Sequence Masking filters [slime/utils/ppo_utils.py:21-21](). |
| `compute_policy_loss` | `slime/utils/ppo_utils.py` | Standard clipped PPO policy loss [slime/utils/ppo_utils.py:22-22](). |
| `compute_cispo_loss` | `slime/utils/ppo_utils.py` | CISPO loss with stop-gradient ratio clipping [slime/utils/ppo_utils.py:19-19](). |
| `calculate_log_probs_and_entropy` | `slime/utils/ppo_utils.py` | Computes log-probabilities and entropy [slime/utils/ppo_utils.py:14-16](). |
| `calculate_ragged_log_probs` | `slime/utils/ppo_utils.py` | Computes log-probabilities for ragged (e.g., top-p) distributions [slime/utils/ppo_utils.py:16-17](). |
| `calculate_topk_log_probs` | `slime/utils/ppo_utils.py` | Computes log-probabilities for top-k sampled tokens [slime/utils/ppo_utils.py:114-135](). |

Sources: [slime/utils/ppo_utils.py:14-27](), [slime/utils/score_centering.py:40-54](), [slime/backends/megatron_utils/cp_utils.py:60-139](), [slime/utils/distributed_utils.py:11-11]()

---

# Page: Multi-Model Weight Management

# Multi-Model Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [slime/utils/memory_utils.py](slime/utils/memory_utils.py)

</details>



The multi-model weight management system enables slime to maintain, switch, and synchronize multiple versions of model weights during reinforcement learning training. This encompasses handling training-side weight variants (such as actors, reference policies, critics, teachers, and old actors) as well as updating distributed rollout engines via tensor-based IPC, NCCL device process groups, or filesystem deltas.

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42](), [slime/backends/megatron_utils/actor.py:128-136]()

---

## Overview and Core Architecture

RL training architectures require managing different frozen, lagged, or active weight versions concurrently. slime coordinates these versions within the Megatron backend using `TensorBackuper` (defined in `slime/utils/tensor_backper.py`) and propagates updates to rollout engines through primary synchronization mechanisms [slime/backends/megatron_utils/actor.py:128-132]():
1. **Tensor-based Updates (`UpdateWeightFromTensor`)**: Handles colocated and distributed rollout engines by loading weights, broadcasting across PP/EP groups, gathering TP ranks, converting to HuggingFace format, and transferring via Ray IPC or Gloo/NCCL [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]().
2. **Distributed Process Group Updates (`UpdateWeightFromDistributed`)**: Updates remote rollout engines through dedicated device process groups (`slime-pp_{pp_rank}`) where only `DP=TP=0` ranks execute transfers, separating non-expert (TP) and expert (EP) parameters [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]().
3. **Disk Delta Synchronization (`UpdateWeightFromDiskDelta`)**: Computes incremental diffs of gathered HF tensors over a shared filesystem, publishes canonical checkpoints, and signals rollout engines to reload patched local checkpoints [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]().

### Weight Management and Synchronization Architecture

```mermaid
graph TB
    subgraph "Training_Space"
        GPTModel["GPTModel / Megatron Model (slime/backends/megatron_utils/model.py)"]
        TensorBackuper["TensorBackuper (slime/utils/tensor_backper.py)"]
    end
    
    subgraph "Sync_Strategies"
        TensorSync["UpdateWeightFromTensor (slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)"]
        DistSync["UpdateWeightFromDistributed (slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)"]
        DiskSync["UpdateWeightFromDiskDelta (slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)"]
    end
    
    subgraph "Rollout_Space"
        Colocated["Colocated SGLangEngine (slime/backends/sglang_utils/sglang_engine.py)"]
        Distributed["Distributed SGLangEngine (slime/backends/sglang_utils/sglang_engine.py)"]
        DiskEngines["File-backed Rollout Servers (slime/ray/rollout.py)"]
    end
    
    GPTModel --> TensorBackuper
    TensorBackuper --> TensorSync
    TensorBackuper --> DistSync
    TensorBackuper --> DiskSync
    
    TensorSync --> Colocated
    DistSync --> Distributed
    DiskSync --> DiskEngines
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42](), [slime/backends/megatron_utils/actor.py:128-132](), [slime/backends/megatron_utils/model.py:1-54](), [slime/backends/sglang_utils/sglang_engine.py:132-197](), [slime/ray/rollout.py:35-151]()

---

## Weight Version Types and Roles

Within `MegatronTrainRayActor`, weights are tracked across different functional roles [slime/backends/megatron_utils/actor.py:123-140]():

| Tag / Role | Purpose | When Created | When Used | Code Reference |
|------------|---------|--------------|-----------|----------------|
| `actor` | Current training policy | Initialization / Training | Training steps (forward/backward) | [slime/backends/megatron_utils/actor.py:131-132]() |
| `ref` | Reference policy for KL penalties | Loaded from checkpoint | Computing reference log probabilities | [slime/backends/megatron_utils/actor.py:134-135]() |
| `teacher` | Teacher policy for distillation | Loaded from teacher path | Computing distillation losses (On-Policy Distillation) | [slime/backends/megatron_utils/actor.py:138-139]() |
| `old_actor` | Previous policy checkpoint | Saved during rollout / iterations | Importance sampling corrections (TIS/MIS) | [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]() |
| `rollout_actor` | Policy snapshot for generation | Synced periodically | Weight synchronization to rollout engines | [slime/backends/megatron_utils/actor.py:153-159]() |

Sources: [slime/backends/megatron_utils/actor.py:123-140](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]()

---

## Parameter Bucketing and HF Conversion Iterators

To manage memory footprint and bandwidth during weight synchronization, parameters are partitioned into fixed-size buckets using `HfWeightIteratorDirect` and `pack_param_info_buckets` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:137-143]().

- **Parameter Info Bucketing**: Sharded parameters are grouped into buckets up to `--update-weight-buffer-size` bytes, taking tensor parallelism (TP) and expert parallelism (EP) sharding into account [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-171]().
- **Async All-Gather**: `all_gather_params_async` performs parallel TP all-gathers across parameters, overlapping communication handles before merging sharded partitions (including GLU chunking and MoE dimension fixes) [slime/backends/megatron_utils/update_weight/common.py:71-133]().
- **HF Conversion**: `convert_to_hf` maps Megatron parameter naming and layout to HuggingFace format per chunk [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-70]().

### Weight Iteration and Conversion Pipeline

```mermaid
sequenceDiagram
    participant Iterator as "HfWeightIteratorDirect (hf_weight_iterator_direct.py)"
    participant Megatron as "MegatronModelWeights (model.py)"
    participant AsyncGather as "all_gather_params_async (common.py)"
    participant HFConv as "convert_to_hf (hf_weight_iterator_direct.py)"
    
    Iterator->>Megatron: "Retrieve local param info buckets"
    loop For each parameter bucket
        Iterator->>AsyncGather: "Gather sharded parameters across TP/EP"
        AsyncGather-->>Iterator: "Reconstructed full parameters"
        Iterator->>HFConv: "Convert Megatron tensors to HF format"
        HFConv-->>Iterator: "Yield hf_named_tensors chunk"
    end
```

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-70](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:137-171](), [slime/backends/megatron_utils/update_weight/common.py:71-133](), [slime/backends/megatron_utils/model.py:1-54]()

---

## Memory Efficiency and Resource Management

Weight management and synchronization operations interact closely with GPU memory limits and host caching. slime provides utilities to clean memory and reset stack limits:

- **Memory Clearing**: `clear_memory(clear_host_memory: bool = False)` synchronizes devices, runs garbage collection, and clears CUDA/host caches [slime/utils/memory_utils.py:43-49]().
- **Memory Inspection**: `available_memory()` and `print_memory(msg, clear_before_print)` inspect and log allocated, reserved, and free memory metrics across ranks [slime/utils/memory_utils.py:51-82]().
- **CUDA Stack Limits**: `reset_cuda_stack_size()` restores enlarged per-thread CUDA stack limits back to default values following heavy offloading or weight serialization operations [slime/utils/memory_utils.py:25-41]().

Sources: [slime/utils/memory_utils.py:25-82]()

---

# Page: Train-Rollout Numerical Alignment

# Train-Rollout Numerical Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/patch/latest/sglang-deterministic.patch](docker/patch/latest/sglang-deterministic.patch)
- [docker/patch/v0.5.21/sglang-deterministic.patch](docker/patch/v0.5.21/sglang-deterministic.patch)
- [docs/zh/developer_guide/install_flashqla.md](docs/zh/developer_guide/install_flashqla.md)
- [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py](slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py)
- [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh](slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh)
- [tests/glm52_layerwise_comparator.py](tests/glm52_layerwise_comparator.py)
- [tests/test_glm52_6layer_deterministic_e2e.py](tests/test_glm52_6layer_deterministic_e2e.py)
- [tests/test_glm52_layerwise_comparison.py](tests/test_glm52_layerwise_comparison.py)

</details>



This page documents the layerwise alignment subsystem in `slime`, which ensures numerical consistency between the Megatron-LM training backend and the SGLang rollout engine. This consistency is critical for RL scaling, particularly for complex model architectures like GLM-5 and models utilizing DeepSeek-style Sparse Multi-latent Attention (DSA), where small numerical drifts in forward passes or expert routing can lead to significant divergence in RL training stability [docs/en/advanced/reproducibility.md:54-78](). Furthermore, when training-inference divergence is unavoidable, `slime` provides robust rollout correction mechanisms (TIS, MIS, CIS) via `examples/train_infer_mismatch_helper/mis.py` to adjust importance weights and maintain stable gradients [examples/train_infer_mismatch_helper/mis.py:1-163]().

## Purpose and Scope

Numerical alignment guarantees that log-probabilities, entropy values, and hidden states computed during training (`MegatronTrainRayActor`) exactly match those produced during inference (`SGLangEngine`). The subsystem covers:
1. **Fused PPO Log-Probability and Entropy Parity**: Enforcing strict numerical parity for cross-entropy and entropy calculations via `calculate_log_probs_and_entropy` [tests/test_ppo_logprob_entropy_gpu.py:11-11]().
2. **Deterministic MoE Routing & Replay**: Recording expert routing decisions in `RoutingReplay` and replaying them during training to prevent floating-point divergence [slime/utils/routing_replay.py:81-139]().
3. **DeepGEMM MoE Forward Alignment**: Aligning Megatron's `TEGroupedMLP` with SGLang's DeepGEMM MoE path via custom chunked operations and FP32 probability scaling [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:1-115]().
4. **JIT Router Kernels**: Utilizing specialized CUDA kernels like `glm5_router_gemm` for SGLang/Megatron router parity [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh:1-90]().
5. **Rollout Correction & Importance Sampling**: Handling training-inference mismatches via Token Importance Sampling (TIS), Masked Importance Sampling (MIS), and Clipped Importance Sampling (CIS) implemented in `examples/train_infer_mismatch_helper/mis.py` [examples/train_infer_mismatch_helper/mis.py:1-163]().
6. **Layerwise Output Dumps & Comparator**: Comparing intermediate activations layer-by-layer between backends using `compare_layer_outputs` and `TrainSequence` [tests/glm52_layerwise_comparator.py:20-124]().

Sources: [tests/test_ppo_logprob_entropy_gpu.py:1-12](), [slime/utils/routing_replay.py:81-139](), [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:1-115](), [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh:1-90](), [tests/glm52_layerwise_comparator.py:20-124](), [examples/train_infer_mismatch_helper/mis.py:1-163](), [docs/en/advanced/reproducibility.md:54-78]()

---

## Architecture: Natural Language Space to Code Entity Space

The following diagrams bridge conceptual system components to their concrete implementation classes, functions, and test fixtures in the codebase.

### Diagram 1: Rollout-to-Training Alignment and Validation Pipeline

```mermaid
graph TD
    subgraph ConceptualRolloutSpace["Conceptual Rollout Space"]
        R1["SGLangRolloutGeneration"] --> R2["FP8QuantizationAndMoERouter"]
    end

    subgraph CodeEntitySpaceSGLang["Code Entity Space: SGLang Integration"]
        R2 --> P1["sgl_deep_gemm: set_batch_invariant"]
        R2 --> P2["sglang_deterministic_patch: per_token_group_quant_8bit_v2_kernel"]
        R2 --> P3["DeepEPBuffer: low_latency_dispatch"]
        R2 --> P4["glm5_router_gemm: device_glm5_router_gemm_kernel"]
    end

    subgraph ConceptualTrainingSpace["Conceptual Training Space"]
        T1["MegatronTrainingStep"] --> T2["ExpertRoutingAndPPOParity"]
        T2 --> T3["LayerwiseComparisonAndGradientNormGate"]
    end

    subgraph CodeEntitySpaceTraining["Code Entity Space: Training and PPO Utilities"]
        T1 --> C1["TransformerLayer: _use_sglang_fused_residual_rmsnorm"]
        T1 --> C2["TEGroupedMLP: slime_backends_megatron_utils_alignment_deepgemm_moe_forward"]
        T2 --> C3["slime_utils_routing_replay: RoutingReplay"]
        T2 --> C4["slime_utils_ppo_utils: calculate_log_probs_and_entropy"]
        T3 --> C5["tests_glm52_layerwise_comparator: compare_layer_outputs"]
    end

    P3 --> C3
    C3 --> C1
    C4 --> C5
```
Sources: [tests/test_ppo_logprob_entropy_gpu.py:1-12](), [slime/utils/routing_replay.py:81-139](), [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:1-12](), [tests/glm52_layerwise_comparator.py:20-124](), [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh:1-30]()

### Diagram 2: Rollout Correction and Deterministic Execution Stack

```mermaid
graph TD
    subgraph NaturalLanguageStack["Natural Language Stack"]
        NL1["Mismatch Correction & Deterministic Gate"] --> NL2["TIS/MIS/CIS Weight Computation & FP8 Batch Invariance"]
    end

    subgraph CodeEntityStack["Code Entity Stack"]
        NL2 --> CE1["examples_train_infer_mismatch_helper_mis: compute_mis_weights"]
        NL2 --> CE2["examples_train_infer_mismatch_helper_mis_yaml: tis_mode"]
        NL2 --> CE3["tests_test_glm52_6layer_deterministic_e2e: _deterministic_env"]
        CE1 --> CE4["examples_train_infer_mismatch_helper_mis: calculate_veto_mask"]
    end
```
Sources: [tests/test_glm52_6layer_deterministic_e2e.py:92-125](), [examples/train_infer_mismatch_helper/mis.py:82-163](), [examples/train_infer_mismatch_helper/mis.yaml:1-39]()

---

## Fused PPO Log-Probability and Entropy Numerical Parity

To ensure that the training loss gradient precisely reflects the rollout log-probabilities without numerical drift, `slime` implements a fused PPO log-probability and entropy calculation module (`slime/utils/ppo_utils.py`) backed by rigorous CUDA and CPU parity tests [tests/test_ppo_logprob_entropy_gpu.py:1-11]().

```mermaid
graph TD
    subgraph PPOLogProbAndEntropyParity["PPO Log-Probability and Entropy Parity"]
        L1["LogitsAndTokensInput"] --> L2["calculate_log_probs_and_entropy"]
        L2 --> L3["VocabParallelCrossEntropy"]
        L2 --> L4["MemorySavingEntropyReduction"]
        L3 --> L5["LogProbOutput"]
        L4 --> L6["EntropyOutput"]
        L5 --> L7["ComparisonAgainstLegacy_tests_test_ppo_logprob_entropy_gpu_py"]
        L6 --> L7
    end
```
Sources: [tests/test_ppo_logprob_entropy_gpu.py:11-27](), [tests/test_ppo_logprob_entropy.py:1-15]()

### Key Parity Validation Functions
- `calculate_log_probs_and_entropy`: Core function defined in `slime/utils/ppo_utils.py` that computes token log-probabilities and entropy under vocabulary parallelism [tests/test_ppo_logprob_entropy_gpu.py:11-11]().
- `_legacy_compute_log_probs`: Legacy reference utilizing Megatron's fused vocab-parallel cross-entropy for numerical verification [tests/test_ppo_logprob_entropy_gpu.py:89-108]().
- `_LegacyVocabParallelEntropy`: Autograd function implementing distributed vocab-parallel entropy reduction for parity assertions [tests/test_ppo_logprob_entropy_gpu.py:111-136]().

Sources: [tests/test_ppo_logprob_entropy_gpu.py:11-136](), [tests/test_ppo_logprob_entropy.py:28-49]()

---

## Deterministic MoE Routing (`RoutingReplay`)

In Mixture-of-Experts (MoE) models, floating-point non-determinism in top-$k$ selection can route tokens to different experts during training versus rollout. `slime` addresses this through the `RoutingReplay` class in `slime/utils/routing_replay.py` [slime/utils/routing_replay.py:81-139]().

```mermaid
graph TD
    subgraph RoutingReplayLifecycle["RoutingReplay Lifecycle"]
        S1["RolloutForwardPass"] -->|"Record top_indices"| S2["RoutingReplay.record"]
        S2 -->|"Store pinned CPU tensor"| S3["RoutingReplay.top_indices_list"]
        S3 -->|"Pop during Training Forward"| S4["RoutingReplay.pop_forward"]
        S3 -->|"Pop during Training Backward"| S5["RoutingReplay.pop_backward"]
        S4 --> S6["MegatronMoERouterWithReplayedIndices"]
        S5 --> S6
        S6 --> S7["RoutingReplay.assert_all_consumed"]
    end
```
Sources: [slime/utils/routing_replay.py:81-139]()

### Key Functions and Classes

- `RoutingReplay`: Dataclass managing recording and replaying expert top-$k$ indices across forward and backward passes [slime/utils/routing_replay.py:81-139]().
  - `record(top_indices)`: Captures non-contiguous layer views into pinned CPU memory buffers [slime/utils/routing_replay.py:91-104]().
  - `pop_forward()` / `pop_backward()`: Retrieves replayed indices and transfers them to the accelerator device [slime/utils/routing_replay.py:118-138]().
  - `assert_all_consumed()`: Validates that all recorded routing decisions were consumed exactly once per pass [slime/utils/routing_replay.py:106-116]().
- `register_ordered_topk_capture(module)` & `_compute_topk_for_current_router`: Enforces SGLang-compatible `sorted=False` behavior in `torch.topk` for non-grouped Megatron MoE routers [slime/utils/routing_replay.py:33-79]().

Sources: [slime/utils/routing_replay.py:33-139]()

---

## DeepGEMM MoE Forward Alignment and JIT Router Kernels

To match SGLang's execution flow, `slime` provides alignment utilities in `slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py` that sequence block-FP8 `fc1`, SwiGLU activation, block-FP8 `fc2`, and FP32 router probability multiplication [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:1-12]().

```mermaid
graph TD
    subgraph DeepGEMMMoEAlignment["DeepGEMM MoE Alignment Flow"]
        M1["BlockFP8FC1"] --> M2["SwiGLUActivation"]
        M2 --> M3["BlockFP8FC2"]
        M3 --> M4["_apply_router_probability_fp32_inplace"]
        M4 --> M5["ChunkedRouterProbabilityGrad"]
    end
```
Sources: [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:1-115]()

### Key Alignment Functions
- `_apply_router_probability_fp32_inplace`: Applies post-fc2 router probabilities chunk-by-chunk in FP32 precision to keep memory overhead bounded while matching SGLang's exact calculation [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:86-115]().
- `_router_probability_grad_fp32_chunked`: Computes per-row router-probability gradients with bounded scratch space [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:117-151]().
- `_compact_valid_rows_inplace`: Removes expert padding without allocating full-sized duplicate activation tensors [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:153-174]().
- `glm5_router_gemm`: Custom JIT CUDA kernel defined in `slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh` ensuring precise token-to-expert router GEMM execution in SGLang for architectures like GLM-5 [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh:94-136]().

Sources: [slime/backends/megatron_utils/alignment/deepgemm_moe_forward.py:86-174](), [slime/backends/sglang_utils/jit_kernels/csrc/gemm/glm5_router_gemm.cuh:94-167]()

---

## Rollout Correction and Importance Sampling (`mis.py`)

When minor training-inference mismatches persist despite deterministic configurations, `examples/train_infer_mismatch_helper/mis.py` provides algorithmic corrections such as Token Importance Sampling (TIS), Masked Importance Sampling (MIS), and Clipped Importance Sampling (CIS) [examples/train_infer_mismatch_helper/mis.py:1-163]().

```mermaid
graph TD
    subgraph RolloutCorrectionPipeline["Rollout Correction Pipeline"]
        C1["TrainLogProbsAndRolloutLogProbs"] --> C2["compute_mis_weights"]
        C2 --> C3["calculate_veto_mask"]
        C2 --> C4["truncate / clip / mask"]
        C3 --> C5["MetricsAndAdjustedLossWeights"]
        C4 --> C5
    end
```
Sources: [examples/train_infer_mismatch_helper/mis.py:82-163]()

### Key Functions in `mis.py`
- `masked_sum` / `masked_mean`: Helper functions computing token-level reductions respecting `loss_mask` [examples/train_infer_mismatch_helper/mis.py:12-20]().
- `calculate_veto_mask`: Computes sequence-level veto flags when token log-ratios fall below `veto_threshold`, preventing catastrophic mismatch gradient corruption [examples/train_infer_mismatch_helper/mis.py:82-100]().
- `truncate`: Caps importance weights to an `upper_bound` for TIS [examples/train_infer_mismatch_helper/mis.py:103-113]().
- `clip`: Clips importance weights to `[lower_bound, upper_bound]` for CIS [examples/train_infer_mismatch_helper/mis.py:116-128]().
- `mask`: Zeroes out invalid positions outside bounds for MIS [examples/train_infer_mismatch_helper/mis.py:131-147]().
- `compute_mis_weights`: Main entry point computing importance sampling weights, clip fractions, and metrics across training and rollout log probabilities [examples/train_infer_mismatch_helper/mis.py:150-163]().

Configuration parameters for these methods are governed by YAML specifications such as `examples/train_infer_mismatch_helper/mis.yaml` [examples/train_infer_mismatch_helper/mis.yaml:1-39]().

Sources: [examples/train_infer_mismatch_helper/mis.py:12-163](), [examples/train_infer_mismatch_helper/mis.yaml:1-39]()

---

## Layerwise Output Dumps and Comparator Subsystem

To debug and verify alignment, `slime` provides layerwise comparison utilities (`tests/glm52_layerwise_comparator.py`) that load intermediate activation dumps from both Megatron training ranks and SGLang rollout worker chunks [tests/glm52_layerwise_comparator.py:20-124]().

### Data Structures and Verification Flow

```mermaid
graph TD
    subgraph DataLoadingAndRepresentation["Data Loading and Representation"]
        D1["MegatronDumps"] --> D2["load_train_sequences"]
        D2 --> D3["TrainSequenceDataStructure"]
        D4["SGLangDumps"] --> D5["map_requests_to_train_sequences"]
    end

    subgraph ReconstructionAndComparison["Reconstruction and Comparison"]
        D3 --> D6["compare_layer_outputs"]
        D5 --> D6
        D6 --> D7["_sglang_layer_token_rows"]
        D7 --> D8["ResidualSum"]
        D8 --> D9["AbsoluteDifferenceAndMaxStats"]
    end
```
Sources: [tests/glm52_layerwise_comparator.py:20-124]()

### Core Comparator Functions

- `TrainSequence`: Dataclass holding token sequences and layer-specific activation tensors (`dict[int, torch.Tensor]`) [tests/glm52_layerwise_comparator.py:20-25]().
- `_sglang_layer_token_rows(value, num_tokens, context)`: Reconstructs visible residual sums by summing SGLang delta and residual tensors in FP32 precision (`(delta.float() + residual.float()).to(delta.dtype)`) [tests/glm52_layerwise_comparator.py:67-78]().
- `map_requests_to_train_sequences(...)`: Maps SGLang chunk records to corresponding Megatron training sequences while filtering out non-rollout probes such as `HEALTH_CHECK_` [tests/glm52_layerwise_comparator.py:127-170]().

Sources: [tests/glm52_layerwise_comparator.py:20-170]()

---

## Environment Configuration and Kernel Alignment

Numerical alignment requires strict standardization of environment variables and JIT compiler settings. The `_deterministic_env` helper configures these parameters [tests/test_glm52_6layer_deterministic_e2e.py:92-118]().

| Configuration Element | Target / Function | Source Code |
| :--- | :--- | :--- |
| `alignment_env()` | Sets up global environment variables for FP8 quantization and network interfaces | [tests/test_glm52_6layer_deterministic_e2e.py:92-118]() |
| `DeepGEMM` Batch Invariance | Forces deterministic kernel selection independent of batch size via `set_batch_invariant` | [tests/test_glm52_6layer_deterministic_e2e.py:63-63]() |
| DeepEP Low-Latency Dispatch | Aligns FP8 quantization across dispatch boundaries using `align_fp8_quantization` | [tests/test_glm52_6layer_deterministic_e2e.py:64-65]() |
| SGLang FP32 MoE Router | Forces SGLang router computations to FP32 to match Megatron precision | [tests/test_glm52_6layer_deterministic_e2e.py:67-67]() |

Sources: [tests/test_glm52_6layer_deterministic_e2e.py:57-118]()

---

# Page: Rollout System

# Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)

</details>



The Rollout System is responsible for generating training data by executing inference on policy models through SGLang engines [slime/ray/rollout.py:36-42](). It coordinates prompt management, batched generation requests via `GenerateState` [slime/rollout/sglang_rollout.py:84-122](), reward computation, dynamic sample filtering, and conversion of generated samples into training-ready formats. This system operates independently fromtraining backends, communicating via Ray ObjectRefs and HTTP endpoints for zero-copy or distributed data transfer.

For information about training with generated rollout data, see [Training System (Megatron Backend)](#5). For weight synchronization from training back to inference engines, see [Weight Synchronization System](#7). For data source configuration and prompt management, see [Data Pipeline](#8).

---

## Architecture Overview

The Rollout System consists of several cooperating components orchestrated by `RolloutManager` [slime/ray/rollout.py:36-44]().

Title: Rollout System Architecture (Code Entity Space)
```mermaid
graph TB
    subgraph "OrchestrationLayer"
        RM["RolloutManager"]
        DS["DataSource"]
    end
    
    subgraph "RouterLayer"
        Router["SlimeRouter"]
    end
    
    subgraph "InferenceEnginePool"
        E1["SGLangEngine0"]
        E2["SGLangEngine1"]
        EN["SGLangEngineN"]
    end
    
    subgraph "GenerationLogic"
        GenRollout["generate_rollout"]
        GenState["GenerateState"]
        GenFn["generate"]
        RMHub["RewardModels"]
    end
    
    subgraph "HealthAndRecovery"
        Monitor["RolloutHealthMonitor"]
        Recovery["recover_rollout_engines"]
    end
    
    RM -->|"get_samples"| DS
    RM -->|"calls"| GenRollout
    GenRollout -->|"manages"| GenState
    GenState -->|"HTTP POST /generate"| Router
    Router -->|"load balance"| E1
    Router -->|"load balance"| E2
    Router -->|"load balance"| EN
    GenFn -->|"async_rm"| RMHub
    
    Monitor -->|"periodic /health_generate"| E1
    Monitor -->|"periodic /health_generate"| E2
    Monitor -->|"periodic /health_generate"| EN
    Monitor -->|"on failure"| Recovery
    Recovery -->|"restart & sync weights"| E1
    
    GenRollout -->|"converts"| RM
    RM -->|"split by DP rank"| TrainActors["MegatronTrainRayActor"]
```
Sources: [slime/ray/rollout.py:36-126](), [slime/rollout/sglang_rollout.py:84-122](), [slime/backends/sglang_utils/sglang_engine.py:33-112]()

**Key Responsibilities:**

- `RolloutManager`: The central Ray actor that coordinates generation, manages engine lifecycle, and converts `Sample` objects into training format [slime/ray/rollout.py:36-44]().
- `SGLangEngine`: A Ray actor that launches and manages individual SGLang HTTP server processes [slime/backends/sglang_utils/sglang_engine.py:33-75](), [slime/backends/sglang_utils/sglang_engine.py:113-182]().
- `ServerGroup`: Organizes engines into logical groups (e.g., regular, prefill, or decode) with placement group constraints [slime/ray/rollout.py:73-86]().
- `GenerateState`: A singleton managed via `SingletonMeta` [slime/utils/misc.py:25-25]() that tracks global generation parameters, tokenizers, processors, and concurrency semaphores [slime/rollout/sglang_rollout.py:84-122]().
- `RolloutHealthMonitor`: Detects engine failures via health endpoints and triggers recovery workflows.

Sources: [slime/ray/rollout.py:36-126](), [slime/rollout/sglang_rollout.py:84-122](), [slime/backends/sglang_utils/sglang_engine.py:33-182](), [slime/utils/misc.py:25-25]()

---

## 6.1. RolloutManager and Generation Pipeline

The `RolloutManager` is the central Ray actor that orchestrates the data generation cycle [slime/ray/rollout.py:36-44](). It manages a pool of `SGLangEngine` actors and handles the high-level generation loop, including weight update triggers, streaming pipelines, and sample collection via `DataSource` [slime/ray/rollout.py:87-126](). 

For details, see [RolloutManager and Generation Pipeline](#6.1).

Title: RolloutManager Initialization Flow (Code Entity Space)
```mermaid
graph LR
    Init["RolloutManager.__init__"]
    LoadDS["Load DataSource"]
    LoadRollout["Load generate_rollout"]
    StartServers["start_rollout_servers"]
    InitEngines["SGLangEngine.init"]
    
    Init --> LoadDS
    Init --> LoadRollout
    Init --> StartServers
    StartServers --> InitEngines
```
Sources: [slime/ray/rollout.py:44-135]()

---

## 6.2. SGLang Engine Integration

Slime integrates with SGLang by launching dedicated `SGLangEngine` Ray actors [slime/backends/sglang_utils/sglang_engine.py:113-140](). These actors wrap SGLang HTTP servers, providing endpoints for generation and advanced features like prefill-decode disaggregation. The integration maps GPU assignments via `get_base_gpu_id` [slime/backends/sglang_utils/sglang_engine.py:23-30]() and supports external pre-launched engines [slime/backends/sglang_utils/sglang_engine.py:178-185]().

For details, see [SGLang Engine Integration](#6.2).

Sources: [slime/backends/sglang_utils/sglang_engine.py:23-30](), [slime/backends/sglang_utils/sglang_engine.py:113-185]()

---

## 6.3. Router Architecture and Load Balancing

The system uses a router (`SlimeRouter` and `sglang-router`) to distribute generation requests across available engines, supporting consistent hashing and session-based routing. The `get_model_url` utility returns specific model router endpoints configured via `--sglang-config` [slime/rollout/sglang_rollout.py:65-81]().

For details, see [Router Architecture and Load Balancing](#6.3).

Sources: [slime/rollout/sglang_rollout.py:65-81]()

---

## 6.4. Generation and Sampling

Generation requests are executed via asynchronous HTTP calls. The `GenerateState` singleton handles sampling configurations (`temperature`, `top_p`, `top_k`, `max_new_tokens`) and request semaphores [slime/rollout/sglang_rollout.py:84-122](). The `generate` function prepares payloads using `_prepare_prompt_ids` [slime/rollout/sglang_rollout.py:43-62]().

For details, see [Generation and Sampling](#6.4).

Sources: [slime/rollout/sglang_rollout.py:43-122]()

---

## 6.5. Reward Models and Evaluation

Generated responses are evaluated and scored using reward models via `async_rm` and `batched_async_rm` [slime/rollout/sglang_rollout.py:34-34](). Reward integration occurs within generation tasks to provide immediate feedback, complemented by custom reward post-processing hooks.

For details, see [Reward Models and Evaluation](#6.5).

Sources: [slime/rollout/sglang_rollout.py:34-34]()

---

## 6.6. Sample Processing and Dynamic Filtering

Generated data is structured using the `Sample` dataclass, which tracks status transitions, token sequences, and log probabilities. The pipeline applies dynamic sampling filters and custom conversion functions to prepare high-quality batches for training.

For details, see [Sample Processing and Dynamic Filtering](#6.6).

Sources: [slime/rollout/sglang_rollout.py:19-20]()

---

## 6.7. Multimodal and Multi-Turn Support

Multimodal inputs (images and videos) are processed via the `processor` loaded in `GenerateState` [slime/rollout/sglang_rollout.py:89-93]() and helper functions like `encode_image_for_rollout_engine` [slime/rollout/sglang_rollout.py:28-28](). The `_prepare_prompt_ids` function handles multimodal prompt expansion and input ID reuse [slime/rollout/sglang_rollout.py:43-62]().

For details, see [Multimodal and Multi-Turn Support](#6.7).

Sources: [slime/rollout/sglang_rollout.py:28-28](), [slime/rollout/sglang_rollout.py:43-62](), [slime/rollout/sglang_rollout.py:89-93]()

---

# Page: RolloutManager and Generation Pipeline

# RolloutManager and Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/rollout/sglang_streaming_rollout.py](slime/rollout/sglang_streaming_rollout.py)
- [slime/rollout/streaming_utils.py](slime/rollout/streaming_utils.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [slime/utils/misc.py](slime/utils/misc.py)
- [tests/plugin_contracts/test_plugin_generate_contracts.py](tests/plugin_contracts/test_plugin_generate_contracts.py)
- [tests/test_sample.py](tests/test_sample.py)
- [tests/test_streaming_rollout.py](tests/test_streaming_rollout.py)

</details>



## Purpose and Scope

The `RolloutManager` is a Ray actor responsible for orchestrating the inference and data generation phase in `slime` [slime/ray/rollout.py:34-36](). Its scope covers engine lifecycle management, generation orchestration, reward computation, sample post-processing, and multi-GPU memory management (such as offload/onload cycles during colocated training).

The generation pipeline handles asynchronous dispatch, semaphore-controlled concurrency via `GenerateState`, streaming accumulation via server-sent events (SSE) through `SGLangStreamAccumulator`, multi-turn agentic workflows, and memory-testing bypasses via disk dumps (`forge_load`).

Sources: [slime/ray/rollout.py:34-36](), [slime/ray/rollout.py:86-92]()

---

## Architecture Overview

### Natural Language Space to Code Entity Space: Orchestration Flow

This diagram maps the logical generation process to the specific code entities and file locations responsible for each step.

```mermaid
graph TB
    subgraph TrainingLoop["slime/backends/megatron_utils/actor.py"]
        MegatronTrainRayActor["MegatronTrainRayActor"]
    end
    
    subgraph RayActorSpace["slime/ray/rollout.py"]
        RolloutManager["RolloutManager"]
        SGLangEngine["SGLangEngine"]
    end
    
    subgraph GenerationOrchestration["slime/rollout/sglang_rollout.py"]
        generate_rollout["generate_rollout"]
        GenerateState["GenerateState"]
        generate["generate"]
    end

    subgraph AdvancedGeneration["slime/rollout/sglang_streaming_rollout.py"]
        generate_streaming["generate_streaming"]
    end
    
    subgraph DataStructures["slime/utils/types.py"]
        Sample["Sample"]
    end

    MegatronTrainRayActor -->|"rollout_manager.generate.remote"| RolloutManager
    RolloutManager -->|"call_rollout_fn"| generate_rollout
    generate_rollout -->|"generate"| generate
    generate_rollout -.->|"optional"| generate_streaming
    generate -->|"POST /generate"| SGLangEngine
    generate -.->|"singleton access"| GenerateState
    generate -->|"updates"| Sample
    RolloutManager -->|"_split_train_data_by_dp"| MegatronTrainRayActor
```

Sources: [slime/ray/rollout.py:34-36](), [slime/ray/rollout.py:127-128](), [slime/rollout/sglang_rollout.py:84-88](), [slime/rollout/sglang_streaming_rollout.py:48-53]()

---

## RolloutManager Ray Actor

### Initialization and Components

The `RolloutManager` class initializes its environment by parsing configuration arguments, establishing HTTP clients, and spawning or connecting to rollout servers [slime/ray/rollout.py:34-85](). It dynamically loads Python modules specified via CLI flags using `load_function` [slime/ray/rollout.py:87-128]().

**Key Attributes**:
- `servers`: Dictionary mapping model identifiers to server instances [slime/ray/rollout.py:75-79]().
- `data_source`: Instance of the loaded `DataSource` class supplying raw text prompts [slime/ray/rollout.py:87-126]().
- `generate_rollout`: Primary rollout orchestration function loaded from `args.rollout_function_path` [slime/ray/rollout.py:127]().

Sources: [slime/ray/rollout.py:34-128](), [slime/utils/misc.py:50-60]()

### Core Methods and Admission Control

- `pause_rollout_admission()`: Temporarily halts intake of new prompt batches during synchronization or weight updates [slime/ray/rollout.py:151]().
- `generate()`: Coordinates sample generation across active SGLang engines, invoking reward models and streaming handlers.

Sources: [slime/ray/rollout.py:151-176]()

---

## Server Organization Hierarchy

### Natural Language Space to Code Entity Space: Server Topology

This diagram bridges the conceptual deployment topology with the hierarchical classes used to implement it in code.

```mermaid
graph TD
    subgraph DeploymentLogic["slime/ray/rollout.py"]
        RolloutManagerServers["RolloutManager"]
    end

    subgraph ModelInstance["slime/backends/sglang_utils/deployment.py"]
        RolloutServer["RolloutServer"]
    end

    subgraph EngineCluster["slime/backends/sglang_utils/deployment.py"]
        ServerGroup["ServerGroup"]
    end

    subgraph WorkerProcess["slime/backends/sglang_utils/sglang_engine.py"]
        SGLangEngineActor["SGLangEngine"]
        launch_server_process["launch_server_process"]
    end

    RolloutManagerServers -->|"manages"| RolloutServer
    RolloutServer -->|"contains"| ServerGroup
    ServerGroup -->|"allocates"| SGLangEngineActor
    SGLangEngineActor -->|"spawns"| launch_server_process
```

Sources: [slime/ray/rollout.py:75-85](), [slime/backends/sglang_utils/sglang_engine.py:38-73](), [slime/backends/sglang_utils/sglang_engine.py:132-148]()

---

## Generation Pipeline, Streaming, and Forge Load

### Streaming Accumulation

The streaming mechanism accumulates incremental token outputs via Server-Sent Events (SSE) [slime/rollout/sglang_streaming_rollout.py:125-139](). The `SGLangStreamAccumulator` class validates and accumulates stream chunks, tracking `tokens`, `log_probs`, and response text [slime/rollout/streaming_utils.py:43-120](). It supports both `incremental` and `cumulative` output modes [slime/rollout/streaming_utils.py:51]().

```mermaid
graph TD
    subgraph StreamingEngine["slime/rollout/streaming_utils.py"]
        SGLangStreamAccumulator["SGLangStreamAccumulator"]
        add["add"]
        response_text["response_text"]
    end

    subgraph ClientState["slime/rollout/sglang_streaming_rollout.py"]
        generate_streaming["generate_streaming"]
    end

    generate_streaming -->|"stream SSE chunk"| add
    add -->|"accumulate tokens"| SGLangStreamAccumulator
    SGLangStreamAccumulator --> response_text
```

Sources: [slime/rollout/sglang_streaming_rollout.py:125-140](), [slime/rollout/streaming_utils.py:43-129]()

### Forge Load Integration

`forge_load` bypasses live LLM generation by loading pre-generated rollout dumps from disk. Unlike dummy debug flags that bypass SGLang entirely, `forge_load` keeps SGLang servers, routers, and weight synchronization loops alive, permitting accurate profiling of GPU memory usage during offload and onload cycles.

Sources: [slime/ray/rollout.py:70-71]()

---

## Sample Processing and Data Conversion

The `RolloutManager` finalizes training payloads by transforming `Sample` sequences into structured batch formats.

- **Data Partitioning (`_split_train_data_by_dp`)**: Distributes generated samples across Data Parallel (DP) ranks.
- **Sequence Length Balancing**: Utilizes length-aware DP scheduling via `build_dp_schedule` to balance token counts across ranks and minimize training bubble overhead.
- **Tensorization**: Prepares token IDs, log probabilities, and loss masks into CPU tensor structures before transferring them to training actors using `tensorize_rollout_data_for_training`.

Sources: [slime/utils/arguments.py:1-165](), [slime/observability/rollout_data_utils.py:13-19]()

---

# Page: SGLang Engine Integration

# SGLang Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/external-rollout-engines.md](docs/en/advanced/external-rollout-engines.md)
- [docs/en/advanced/sglang-config.md](docs/en/advanced/sglang-config.md)
- [docs/zh/advanced/external-rollout-engines.md](docs/zh/advanced/external-rollout-engines.md)
- [docs/zh/advanced/sglang-config.md](docs/zh/advanced/sglang-config.md)
- [slime/backends/sglang_utils/arguments.py](slime/backends/sglang_utils/arguments.py)
- [slime/backends/sglang_utils/engine_group.py](slime/backends/sglang_utils/engine_group.py)
- [slime/backends/sglang_utils/runtime.py](slime/backends/sglang_utils/runtime.py)
- [slime/utils/health_monitor.py](slime/utils/health_monitor.py)
- [tests/test_server_control.py](tests/test_server_control.py)
- [tests/utils/test_sglang_config.py](tests/utils/test_sglang_config.py)

</details>



## Purpose and Scope

This page provides full technical details on how `slime` integrates with SGLang for high-throughput distributed LLM inference during rollout. It covers the core Ray actor abstractions (`SGLangEngine`, `ServerGroup`, `RolloutServer`), argument parsing and multi-model YAML configurations (`SglangConfig`, `ModelConfig`, `ServerGroupConfig`), engine lifecycle management, external engine discovery (`ExternalEngineInfo`, `discover_external_engines`), disaggregation sequencing (`start_pd_server_groups`, `start_epd_server_groups`), router health monitoring and server control (`get_live_router_workers`, `abort_server_until_idle`, `num_requests_from_load`), background health monitoring via `RolloutHealthMonitor`, runtime process controls in `runtime.py`, and weight synchronization wiring.

For higher-level rollout orchestration and generation pipelines, see [6.1 RolloutManager and Generation Pipeline](). For weight synchronization mechanics between training actors and rollout engines, see [7. Weight Synchronization System]().

Sources: [slime/backends/sglang_utils/sglang_engine.py:1-184](), [slime/backends/sglang_utils/sglang_config.py:1-168](), [slime/backends/sglang_utils/deployment.py:1-146](), [slime/backends/sglang_utils/external.py:1-194](), [slime/backends/sglang_utils/server_control.py:1-170](), [slime/backends/sglang_utils/arguments.py:1-169](), [slime/utils/health_monitor.py:1-154](), [slime/backends/sglang_utils/runtime.py:1-119]()

## Core Abstractions and Engine Hierarchy

`slime` builds a hierarchical abstraction mapping high-level serving topologies down to Ray actors and physical SGLang inference processes.

### Diagram: SGLang Engine Hierarchy (Natural Language to Code Entity Space)
```mermaid
classDiagram
    class RolloutManager {
        +dict~str,RolloutServer~ servers
        +generate(rollout_id)
    }
    class RolloutServer {
        +list~ServerGroup~ server_groups
        +str model_name
        +bool update_weights
        +str router_ip
        +int router_port
    }
    class ServerGroup {
        +list all_engines
        +int num_gpus_per_engine
        +str worker_type
        +start_engines(port_cursors)
        +parallel_config()
    }
    class SGLangEngine {
        +int rank
        +str worker_type
        +int base_gpu_id
        +init(...)
        +update_weights_from_tensor(...)
        +update_weights_from_distributed(...)
        +health_generate(timeout)
    }
    RolloutManager o-- "1..*" RolloutServer : "slime/ray/rollout.py"
    RolloutServer o-- "1..*" ServerGroup : "slime/backends/sglang_utils/engine_group.py"
    ServerGroup o-- "1..*" SGLangEngine : "slime/backends/sglang_utils/sglang_engine.py"
```
Sources: [slime/ray/rollout.py:35-151](), [slime/backends/sglang_utils/engine_group.py:64-117](), [slime/backends/sglang_utils/sglang_engine.py:98-184]()

### Key Classes and Roles

- `SGLangEngine` (`slime/backends/sglang_utils/sglang_engine.py`): A Ray actor subclassing `RayActor` [slime/backends/sglang_utils/sglang_engine.py:15-98]() that wraps an SGLang HTTP inference instance [slime/backends/sglang_utils/sglang_engine.py:98-115](). It handles actor-level initialization (`init`), weight updating, memory pinning (`release_memory_occupation`, `resume_memory_occupation`), and health checks [slime/backends/sglang_utils/sglang_engine.py:116-184]().
- `ServerGroup` (`slime/backends/sglang_utils/engine_group.py`): Manages a homogeneous collection of SGLang engines sharing the same tensor parallel size (`tp_size`), pipeline parallel size (`pp_size`), and worker role (`worker_type` such as `"regular"`, `"prefill"`, `"decode"`, `"encoder"`, or `"placeholder"`) [slime/backends/sglang_utils/engine_group.py:64-90]().
- `RolloutServer` (`slime/backends/sglang_utils/deployment.py`): Aggregates multiple `ServerGroup` instances and an associated `sglang_router` under a single model name and routing endpoint [slime/backends/sglang_utils/deployment.py:137-143]().

Sources: [slime/backends/sglang_utils/sglang_engine.py:98-184](), [slime/backends/sglang_utils/engine_group.py:64-128](), [slime/backends/sglang_utils/deployment.py:137-146]()

## Configuration System and Argument Parsing

Engine deployment parameters are defined via CLI arguments and multi-model YAML configuration files parsed through `slime/backends/sglang_utils/sglang_config.py` and `slime/backends/sglang_utils/arguments.py`.

### Diagram: Configuration Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph YAMLConfig["YAML Parsing Classes"]
        SGLANG_CONFIG["SglangConfig<br/>slime/backends/sglang_utils/sglang_config.py"]
        MODEL_CONFIG["ModelConfig<br/>slime/backends/sglang_utils/sglang_config.py"]
        SERVER_GROUP_CONFIG["ServerGroupConfig<br/>slime/backends/sglang_utils/sglang_config.py"]
        RESOLVE["resolve<br/>slime/backends/sglang_utils/sglang_config.py"]
    end
    subgraph CLIArgs["Argument System"]
        ADD_ARGS["add_sglang_arguments<br/>slime/backends/sglang_utils/arguments.py"]
        ADD_ROUTER["add_sglang_router_arguments<br/>slime/backends/sglang_utils/arguments.py"]
        VALIDATE["validate_args<br/>slime/backends/sglang_utils/arguments.py"]
    end
    CLIArgs --> SGLANG_ENGINE["SGLangEngine<br/>slime/backends/sglang_utils/sglang_engine.py"]
    YAMLConfig --> SGLANG_ENGINE
```
Sources: [slime/backends/sglang_utils/sglang_config.py:1-168](), [slime/backends/sglang_utils/arguments.py:1-169]()

- `add_sglang_arguments` (`slime/backends/sglang_utils/arguments.py`): Injects router arguments, sets concurrency defaults, wraps argument prefixing with `--sglang-` for SGLang's `ServerArgs`, and handles skipped parameter exclusions (`model_path`, `tp_size`, `port`, etc.) [slime/backends/sglang_utils/arguments.py:41-135]().
- `add_sglang_router_arguments` (`slime/backends/sglang_utils/arguments.py`): Sets up SGLang router IP, port, and request timeout specifications [slime/backends/sglang_utils/arguments.py:12-38]().
- `validate_args` (`slime/backends/sglang_utils/arguments.py`): Maps legacy parallel size aliases (e.g., `sglang_data_parallel_size` to `sglang_dp_size`) [slime/backends/sglang_utils/arguments.py:160-169]().
- `ServerGroupConfig` (`slime/backends/sglang_utils/sglang_config.py`): Defines parameters for an individual server group, including `worker_type`, `num_gpus`, `num_gpus_per_engine`, and `overrides` for SGLang `ServerArgs` [slime/backends/sglang_utils/sglang_config.py:11-42]().
- `ModelConfig` (`slime/backends/sglang_utils/sglang_config.py`): Represents a named model deployment (e.g. `"actor"`, `"ref"`, `"reward"`) with its model path, `server_groups`, and `update_weights` flag [slime/backends/sglang_utils/sglang_config.py:44-114]().
- `SglangConfig` (`slime/backends/sglang_utils/sglang_config.py`): Loaded from `--sglang-config` YAML files via `from_yaml`, containing a list of `ModelConfig` definitions [slime/backends/sglang_utils/sglang_config.py:116-168]().

Sources: [slime/backends/sglang_utils/sglang_config.py:1-168](), [slime/backends/sglang_utils/arguments.py:1-169]()

## Engine Initialization Flow and Process Management

When `RolloutManager` initializes, it invokes `start_rollout_servers` (`slime/backends/sglang_utils/deployment.py`) to spin up routers and backend engines across Ray placement groups [slime/ray/rollout.py:85](), [slime/backends/sglang_utils/deployment.py:79-146](). For disaggregated setups, `start_pd_server_groups` or `start_epd_server_groups` (`slime/backends/sglang_utils/disaggregation.py`) orchestrates prefix and encoder-prefill-decode workflows.

### Diagram: Engine Initialization Sequence
```mermaid
sequenceDiagram
    participant RM as "RolloutManager"
    participant Dep as "deployment.py"
    participant Config as "sglang_config.py"
    participant Runtime as "runtime.py"
    participant SG as "engine_group.py"
    participant Engine as "SGLangEngine"
    
    RM->>Dep: "start_rollout_servers(args, pg)"
    Dep->>Config: "resolve_sglang_config(args)"
    Config-->>Dep: "SglangConfig"
    loop For each ModelConfig
        Dep->>Dep: "_start_router(...)"
        alt standard / pd / epd
            Dep->>SG: "ServerGroup.start_engines(...)"
            SG->>Runtime: "launch_server_subprocess(...)"
            Runtime->>Engine: "Spawn SGLang server"
        end
    end
    Dep-->>RM: "servers, pending_init_handles"
```
Sources: [slime/backends/sglang_utils/deployment.py:79-146](), [slime/backends/sglang_utils/runtime.py:33-51](), [slime/backends/sglang_utils/engine_group.py:137-150]()

- `_start_router` (`slime/backends/sglang_utils/deployment.py`): Launches `sglang_router` as a background daemon process via `multiprocessing.Process` with appropriate timeout and PD disaggregation flags [slime/backends/sglang_utils/deployment.py:18-62]().
- `start_epd_server_groups` (`slime/backends/sglang_utils/disaggregation.py`): Starts encoder-only engines first, collects their URLs, and injects them into downstream prefill/regular groups [slime/backends/sglang_utils/disaggregation.py:32-74]().
- `launch_server_subprocess` and `prepare_server_environment` (`slime/backends/sglang_utils/runtime.py`): Prepares clean server environment variables by stripping conflicting allocator settings (such as PyTorch `expandable_segments`) and setting Moonlight/PRC RPC port ranges before spawning the server subprocess via `subprocess.Popen` [slime/backends/sglang_utils/runtime.py:13-51]().
- `terminate_server_process` (`slime/backends/sglang_utils/runtime.py`): Recursively cleans up child processes and zombie tasks using `psutil` with configurable timeouts during engine shutdowns [slime/backends/sglang_utils/runtime.py:54-93]().

Sources: [slime/backends/sglang_utils/deployment.py:18-62](), [slime/backends/sglang_utils/disaggregation.py:32-74](), [slime/backends/sglang_utils/runtime.py:13-93]()

## External Engine Integration

When `--rollout-external` is specified, `slime` bypasses local process launching and connects to pre-existing SGLang inference endpoints using utilities in `slime/backends/sglang_utils/external.py` [slime/backends/sglang_utils/external.py:1-194]().

- `ExternalEngineInfo` (`slime/backends/sglang_utils/external.py`): Dataclass holding metadata for an external SGLang engine, including URL, host, port, worker type (`prefill`, `decode`, or `regular`), GPU count, disaggregation bootstrap port, and server info [slime/backends/sglang_utils/external.py:14-46]().
- `discover_external_engines` (`slime/backends/sglang_utils/external.py`): Queries `/server_info` or `/get_server_info` on provided engine addresses to determine parallel configs (`tp_size`, `pp_size`, `ep_size`, `moe_dp_size`) and infer worker types [slime/backends/sglang_utils/external.py:95-120]().
- `apply_external_engine_info_to_args` (`slime/backends/sglang_utils/external.py`): Populates `--rollout-external-engine-infos`, total engine counts, and GPU totals onto runtime arguments [slime/backends/sglang_utils/external.py:123-148]().
- `ExternalRolloutServer` (`slime/backends/sglang_utils/external.py`): Rollout server implementation backed by pre-launched external SGLang engines that bypasses local recovery and process management [slime/backends/sglang_utils/external.py:150-184]().

Sources: [slime/backends/sglang_utils/external.py:1-194](), [tests/test_external_sglang_engines.py:1-152]()

## Health Monitoring and Server Control

Runtime health monitoring, worker unregistration, and graceful request draining are controlled via `slime/backends/sglang_utils/server_control.py` and `slime/utils/health_monitor.py`.

- `RolloutHealthMonitor` (`slime/utils/health_monitor.py`): A background thread managed component that periodically verifies rollout engine responsiveness via `health_generate.remote()` RPC checks [slime/utils/health_monitor.py:10-41](). Supports thread-safe `pause()` and `resume()` phases during engine memory offloading/onload cycles [slime/utils/health_monitor.py:79-93](), with initial warmup grace periods (`_check_first_wait`) and automatic unresponsive engine retirement (`retire_engine`) [slime/utils/health_monitor.py:103-154]().
- `unregister_worker` (`slime/backends/sglang_utils/server_control.py`): Removes an unresponsive or dead worker from the `sglang-router` via DELETE requests on `/workers/{id}` even when its engine actor can no longer answer RPCs [slime/backends/sglang_utils/server_control.py:17-29]().
- `get_live_router_workers` (`slime/backends/sglang_utils/server_control.py`): Concurrently probes active router workers via `/health_generate` and automatically prunes failed worker instances before rollout drains requests through the router [slime/backends/sglang_utils/server_control.py:31-59]().
- `abort_server_until_idle` (`slime/backends/sglang_utils/server_control.py`): Issues `/abort_request` calls and inspects load metrics via `/v1/loads?include=core,disagg,queues` to ensure inflight generation and disaggregated prefill transfers complete before cleanup or weight updates [slime/backends/sglang_utils/server_control.py:152-170]().
- `num_requests_from_load` (`slime/backends/sglang_utils/server_control.py`): Computes total active request counts across core queues, grammar constraints, and disaggregated prefill transfer queues [slime/backends/sglang_utils/server_control.py:61-104]().
- `non_idle_request_details` (`slime/backends/sglang_utils/server_control.py`): Collects a compact view of non-empty SGLang queues for debugging and monitoring [slime/backends/sglang_utils/server_control.py:106-149]().

Sources: [slime/backends/sglang_utils/server_control.py:1-254](), [slime/utils/health_monitor.py:1-154](), [tests/test_server_control.py:1-180]()

## Weight Synchronization Integration

`SGLangEngine` implements several RPC methods to accept weights from training actors:
- `update_weights_from_tensor`: Accepts flattened tensors through Ray's object store (colocated mode) [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-58]().
- `update_weights_from_distributed`: Coordinates weight broadcasting across PyTorch NCCL process groups (distributed mode) [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-101]().
- `update_weights_from_disk`: Reloads weights from shared filesystem delta checkpoints [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-101](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

---

# Page: Router Architecture and Load Balancing

# Router Architecture and Load Balancing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/sglang_utils/deployment.py](slime/backends/sglang_utils/deployment.py)
- [slime/backends/sglang_utils/disaggregation.py](slime/backends/sglang_utils/disaggregation.py)
- [slime/backends/sglang_utils/sglang_config.py](slime/backends/sglang_utils/sglang_config.py)
- [slime/utils/http_utils.py](slime/utils/http_utils.py)

</details>



This page details the `SlimeRouter` architecture, worker fleet management, load balancing mechanisms, EPD/PD disaggregation strategies, and health-checking systems used to distribute generation requests across SGLang inference engines within the slime framework.

---

## Router Architecture Overview

The `SlimeRouter` functions as a high-performance FastAPI-based HTTP proxy built on top of the `sglang-router` package. It sits between the rollout manager and the fleet of SGLang workers, dynamically managing worker state, tracking active request counts, and routing generation requests. In slime, routers are initialized via `_start_router` in `deployment.py`, which configures `RouterArgs`, disables circuit breakers for transient transport timeouts, and delegates to `run_router` wrapping `sglang_router.launch_router` [slime/backends/sglang_utils/deployment.py:18-62](), [slime/utils/http_utils.py:116-127]().

**Diagram: Router Launch and Fleet Code Mapping**
```mermaid
graph TD
    Start["start_rollout_servers in slime/backends/sglang_utils/deployment.py"] --> LaunchRouter["_start_router in slime/backends/sglang_utils/deployment.py"]
    LaunchRouter --> RunRouter["run_router in slime/utils/http_utils.py"]
    RunRouter --> SglangRouter["launch_router in sglang_router.launch_router"]
    
    subgraph "ServerGroupFleet"
        SG1["ServerGroup 1"]
        SG2["ServerGroup 2"]
    end
    
    SglangRouter -->|"Proxies Requests"| SG1
    SglangRouter -->|"Proxies Requests"| SG2
```
Sources: [slime/backends/sglang_utils/deployment.py:18-62](), [slime/utils/http_utils.py:116-127]()

---

## Multi-Model Routing and Configuration

Slime supports multi-model deployments (such as simultaneous actor, reference, and reward model serving) where each model configured via `--sglang-config` YAML operates its own router instance [slime/backends/sglang_utils/sglang_config.py:116-155](). The configuration hierarchy is managed through `SglangConfig`, `ModelConfig`, and `ServerGroupConfig` dataclasses [slime/backends/sglang_utils/sglang_config.py:12-155]().

| Entity | Code Entity | Purpose |
|--------|-------------|---------|
| `SglangConfig` | [slime/backends/sglang_utils/sglang_config.py:116-155]() | Top-level configuration loaded from YAML specifying multi-model rollout servers |
| `ModelConfig` | [slime/backends/sglang_utils/sglang_config.py:45-114]() | Configuration for an individual model, mapping server groups and weight update flags |
| `ServerGroupConfig` | [slime/backends/sglang_utils/sglang_config.py:12-43]() | Defines worker pools (`regular`, `prefill`, `decode`, `encoder`, `placeholder`) and GPU sizing |
| `_start_router` | [slime/backends/sglang_utils/deployment.py:18-62]() | Instantiates and launches the underlying `sglang-router` instance per model |

Sources: [slime/backends/sglang_utils/sglang_config.py:12-155](), [slime/backends/sglang_utils/deployment.py:18-62]()

---

## Load Balancing and Routing Strategies

### Least-Inflight Selection
The router relies primarily on a **least-inflight** selection strategy. It tracks active request counts per worker and forwards incoming requests to the worker bearing the minimal active load. 

### Prefill-Decode (PD) and Encoder-Prefill-Decode (EPD) Disaggregation
When running in disaggregation modes, the system coordinates across separate encoder, prefill, and decode worker pools. Under EPD disaggregation (`start_epd_server_groups`), encoder engines are started first, their URLs are collected via `get_url.remote()`, and the resolved `encoder_urls` are automatically injected into prefill and regular worker group overrides [slime/backends/sglang_utils/disaggregation.py:32-74]().

**Diagram: EPD Disaggregation and Routing Strategy Flow**
```mermaid
flowchart TD
    Start["start_rollout_servers in slime/backends/sglang_utils/deployment.py"] --> CheckModel["ModelConfig.resolve()"]
    CheckModel --> HasEPD{"has_encoder_disaggregation"}
    
    subgraph "EncoderPrefillDecode"
        HasEPD -->|Yes| StartEnc["start_epd_server_groups in slime/backends/sglang_utils/disaggregation.py"]
        StartEnc --> CollectURLs["Collect encoder_urls via get_url.remote()"]
        CollectURLs --> InjectURLs["Inject encoder_urls into overrides"]
        InjectURLs --> StartLLM["Start Prefill/Decode/Regular ServerGroups"]
    end
    
    subgraph "StandardPD"
        HasEPD -->|No| CheckPD{"has_pd_disaggregation"}
        CheckPD -->|Yes| StartPD["start_pd_server_groups in slime/backends/sglang_utils/disaggregation.py"]
        CheckPD -->|No| StartStandard["Start Regular ServerGroups"]
    end
```
Sources: [slime/backends/sglang_utils/disaggregation.py:32-74](), [slime/backends/sglang_utils/sglang_config.py:103-110]()

---

## Worker Management and Health Checks

### Health Monitoring and Recovery
Background health checks across the rollout engine fleet are managed via dedicated monitoring utilities [slime/backends/sglang_utils/deployment.py:47-50](). To prevent transient RDMA transfer or cluster noise timeouts from prematurely marking workers dead, router circuit breakers and default health checks are managed explicitly via `RouterArgs` parameters (`disable_circuit_breaker = True`, `disable_health_check = True`) [slime/backends/sglang_utils/deployment.py:41-50]().

**Diagram: Worker Lifecycle and Health Monitoring Sequence**
```mermaid
sequenceDiagram
    participant RM as RolloutManager
    participant DE as deployment.py
    participant SR as sglang-router
    participant SE as SGLangEngine

    RM->>DE: start_rollout_servers() [slime/backends/sglang_utils/deployment.py:79-146]
    DE->>SR: _start_router() [slime/backends/sglang_utils/deployment.py:18-62]
    Note over SR,SE: Router routes generation and manages worker fleet status
    SR->>SE: ProxyRequest /generate
    SE-->>SR: Response / Stream
```
Sources: [slime/backends/sglang_utils/deployment.py:18-146]()

---

## Concurrency and HTTP Transport Utilities

To prevent performance degradation under high generation throughput, slime utilizes specialized HTTP transport and networking utilities implemented in `slime/utils/http_utils.py`:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| `_ShardedHTTPTransport` | [slime/utils/http_utils.py:148-187]() | Shards connection pools across multiple sub-transports to mitigate asyncio CPU stalls in `httpx`. |
| `_post` | [slime/utils/http_utils.py:189-197]() | Asynchronous HTTP dispatcher featuring configurable retries and timeout handling. |
| `find_available_port` | [slime/utils/http_utils.py:16-25]() | Scans and identifies open TCP ports for server binding. |
| `get_host_info` | [slime/utils/http_utils.py:42-105]() | Resolves local host IPs and hostnames with IPv4/IPv6 preference support. |

Sources: [slime/utils/http_utils.py:16-197]()

---

# Page: Generation and Sampling

# Generation and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/patch/latest/sglang-top_p.patch](docker/patch/latest/sglang-top_p.patch)
- [slime/utils/http_utils.py](slime/utils/http_utils.py)

</details>



This page details the generation and sampling mechanics within the rollout system, focusing on how the `slime` framework interfaces with `SGLang` engines to produce model responses. Key topics include the `GenerateState` singleton implementation, sampling parameter mapping, asynchronous HTTP request flows, streaming rollout mechanics for mid-generation aborts, and sample metadata tracking.

---

## GenerateState Management and Singleton Pattern

The `GenerateState` class manages persistent state across the generation process for a rollout worker using the `SingletonMeta` metaclass [slime/utils/misc.py:62-77](). It initializes tokenizers, multimodal processors, concurrency semaphores, and data-parallel rank tracking.

### GenerateState Structure and Code Entities

| Code Entity / Field | Type | Role in Generation |
|---------------------|------|--------------------|
| `GenerateState` `[slime/rollout/sglang_rollout.py:84-122]()` | Class | Singleton container for global tokenizer, processor, and sampling configuration. |
| `load_tokenizer` `[slime/rollout/sglang_rollout.py:92]()` | Function | Loads the HuggingFace tokenizer via helper utilities `[slime/rollout/sglang_rollout.py:30]()`. |
| `load_processor` `[slime/rollout/sglang_rollout.py:93]()` | Function | Loads multimodal processors for vision/video inputs via helper utilities `[slime/rollout/sglang_rollout.py:29]()`. |
| `semaphore` `[slime/rollout/sglang_rollout.py:95-97]()` | `asyncio.Semaphore` | Bounds concurrency based on `sglang_server_concurrency` and rollout engine count `[slime/rollout/sglang_rollout.py:96]()`. |
| `sampling_params` `[slime/rollout/sglang_rollout.py:99-109]()` | `dict` | Dictionary holding default hyperparameters (temperature, top-p, max tokens). |
| `dp_rank_context` `[slime/rollout/sglang_rollout.py:123-134]()` | Context Manager | Balances request dispatch across SGLang data-parallel ranks `[slime/rollout/sglang_rollout.py:117-119]()`. |

Title: GenerateState Singleton and Code Entities
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        GS["GenerateState"]
        LT["load_tokenizer"]
        LP["load_processor"]
        DRC["dp_rank_context"]
        SGT["submit_generate_tasks"]
    end

    subgraph "NaturalLanguageSpace"
        SingletonInit["Singleton Initialization"]
        TokenizerLoad["Model Tokenizer Binding"]
        ProcessorLoad["Multimodal Processor Binding"]
        LoadBalancing["DP Rank Load Balancing"]
        TaskDispatch["Batch Task Creation"]
    end

    GS --- SingletonInit
    LT --- TokenizerLoad
    LP --- ProcessorLoad
    DRC --- LoadBalancing
    SGT --- TaskDispatch

    SingletonInit --> TokenizerLoad
    SingletonInit --> ProcessorLoad
    LoadBalancing --> TaskDispatch
```
Sources: `[slime/rollout/sglang_rollout.py:83-155]`, `[slime/utils/misc.py:62-77]`

---

## Sampling Parameters Configuration

Sampling parameters are translated from CLI arguments and configured in `GenerateState` `[slime/rollout/sglang_rollout.py:99-112]()`. When `rollout_top_p` differs from `1.0`, `custom_params` are automatically injected to enable top-p token ID replay [docker/patch/latest/sglang-top_p.patch:1-144](), which is required for training alignment and score centering.

### Parameter Mapping Table

| CLI Argument | `sampling_params` Key | Default / Behavior | Source |
|--------------|---------------------|--------------------|--------|
| `--rollout-temperature` | `temperature` | Controls sampling randomness | `[slime/rollout/sglang_rollout.py:100]()` |
| `--rollout-top-p` | `top_p` | Nucleus sampling threshold | `[slime/rollout/sglang_rollout.py:101]()` |
| `--rollout-top-k` | `top_k` | Top-k filtering limit | `[slime/rollout/sglang_rollout.py:102]()` |
| `--rollout-max-response-len` | `max_new_tokens` | Maximum generated response tokens | `[slime/rollout/sglang_rollout.py:103]()` |
| `--rollout-stop` | `stop` | Stopping strings | `[slime/rollout/sglang_rollout.py:104]()` |
| `--rollout-stop-token-ids` | `stop_token_ids` | Stopping token IDs | `[slime/rollout/sglang_rollout.py:105]()` |

Sources: `[slime/rollout/sglang_rollout.py:99-112]`, `[docker/patch/latest/sglang-top_p.patch:1-144]`

---

## HTTP Request Flow and Token-Based Generation

The standard generation path is handled by `generate()` in `slime/rollout/sglang_rollout.py`, which submits asynchronous HTTP requests to the SGLang router endpoint using underlying utilities in `[slime/utils/http_utils.py:189-197]()`.

### Request Execution Flow

1. **Prompt Preparation**: `_prepare_prompt_ids()` encodes text prompts or processes multimodal inputs using the tokenizer and processor `[slime/rollout/sglang_rollout.py:43-63]()`.
2. **Token Budget Verification**: The response length is subtracted from `max_new_tokens`. If the remaining budget is zero, the sample status is marked as `TRUNCATED` `[slime/rollout/sglang_rollout.py:172-175]()`.
3. **Payload Dispatch**: An HTTP POST request is sent via the shared client to `http://{args.sglang_router_ip}:{args.sglang_router_port}/generate` `[slime/rollout/sglang_rollout.py:164]()` with log probabilities and optional expert routing enabled `[slime/utils/http_utils.py:189-197]()`.

Title: HTTP Request Flow and Code Entities
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        Gen["generate"]
        Prep["_prepare_prompt_ids"]
        PostFn["_post"]
    end

    subgraph "NaturalLanguageSpace"
        InputSample["Input Sample"] --> Prep
        Prep --> PromptIDs["Prompt Token IDs / Multimodal Inputs"]
        PromptIDs --> Payload["JSON Payload Formulation"]
        Payload --> PostReq["_post HTTP POST Request"]
        PostReq --> Router["SGLang Router /generate"]
        Router --> Response["Engine Response & Logprobs"]
    end

    Gen --- InputSample
    PostFn --- PostReq
```
Sources: `[slime/rollout/sglang_rollout.py:43-82]`, `[slime/utils/http_utils.py:189-197]`

---

## Streaming Rollout and Mid-Generation Aborts

For scenarios involving partial rollout recycling or weight-update interruptions, `slime.rollout.sglang_streaming_rollout.generate_streaming` provides an SSE (Server-Sent Events) streaming alternative [slime/rollout/sglang_streaming_rollout.py:1-29]().

### Streaming Accumulation Mechanics

- **Incremental vs Cumulative Streams**: The `SGLangStreamAccumulator` validates and processes both incremental and cumulative stream chunks based on `args.sglang_incremental_streaming_output` [slime/rollout/sglang_streaming_rollout.py:114-116]().
- **State Preservation on Abort**: Chunks are processed incrementally and appended directly to the `Sample` object (`tokens`, `response`, `rollout_log_probs`) [slime/rollout/sglang_streaming_rollout.py:139-158](). If generation is aborted mid-stream, partial state is retained without depending on terminal server replies [slime/rollout/sglang_streaming_rollout.py:1-9]().

Sources: `[slime/rollout/sglang_streaming_rollout.py:1-158]`

---

## Sample Data Structure and Metadata Tracking

Generated outputs and intermediate state are encapsulated within the `Sample` dataclass [slime/utils/types.py:106-154](). It tracks sequence identifiers, log probabilities, loss masks, and specialized metadata like top-p token IDs and routed experts for mixture-of-experts (MoE) replay.

### Sample Lifecycle Status Enum

- `PENDING`: Initial state before generation [slime/utils/types.py:149]().
- `COMPLETED`: Successfully finished generation [slime/utils/types.py:150]().
- `TRUNCATED`: Reached maximum token limit [slime/utils/types.py:151]().
- `ABORTED`: Explicitly cancelled [slime/utils/types.py:152]().
- `FAILED`: Recoverable or non-critical failure during generation (e.g., tool call or parsing error) [slime/utils/types.py:153-154]().

Sources: `[slime/utils/types.py:106-154]`, `[tests/test_sample.py:1-189]`

---

# Page: Reward Models and Evaluation

# Reward Models and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/rollout/rm_hub/__init__.py](slime/rollout/rm_hub/__init__.py)
- [slime/utils/eval_config.py](slime/utils/eval_config.py)
- [tests/test_advantage_whiten_cp.py](tests/test_advantage_whiten_cp.py)
- [tests/test_block_fp8_zero_block.py](tests/test_block_fp8_zero_block.py)
- [tests/test_eval_config.py](tests/test_eval_config.py)
- [tests/test_filter_long_prompt.py](tests/test_filter_long_prompt.py)
- [tools/convert_hf_to_fp8.py](tools/convert_hf_to_fp8.py)
- [tools/fp8_cast_bf16.py](tools/fp8_cast_bf16.py)
- [tools/trace_timeline_viewer.py](tools/trace_timeline_viewer.py)

</details>



## Purpose and Scope

This document explains how reward models are integrated into the rollout system to score generated samples and how periodic evaluation is performed. Reward models compute scalar scores for generated responses during rollout, which become training signals for RL algorithms. The evaluation system runs separate rollouts on held-out datasets to track model performance.

For rollout generation mechanics, see [6.4 Generation and Sampling](). For data filtering and sample processing after reward computation, see [6.6 Sample Processing and Dynamic Filtering]().

Sources: [slime/rollout/rm_hub/__init__.py:1-110]()

---

## Reward Model Architecture

The reward model system provides flexible integration points for scoring generated samples. Rewards can be computed inline during generation or in batches after generation completes via asynchronous routines.

### Reward Model Integration Architecture

Title: "Reward Model Integration Architecture bridging Natural Language Space to Code Entity Space"

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GenPhase["Generation Phase"]
        RewComp["Reward Computation"]
        SampStat["Sample Status"]
        PostProc["Post Processing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Generate["GenerateFunction"]
        GenRM["GenRMFunction"]
        GenRMGroup["GenRMGroupFunction"]
        AsyncRM["async_rm\n slime/rollout/rm_hub/__init__.py:55-97"]
        BatchedRM["batched_async_rm\n slime/rollout/rm_hub/__init__.py:99-110"]
        CustomRM["CustomRMFunction\n --custom-rm-path"]
        SampleObj["Sample\n slime/utils/types.py"]
        RewardField["reward\n float_or_dict"]
        StatusField["status\n COMPLETED_OR_TRUNCATED"]
        PostProcess["PostProcessRewards"]
        CustomPost["CustomRewardPostProcess\n --custom-reward-post-process-path"]
    end

    Generate --> GenRM
    GenRM --> GenRMGroup
    GenRM --> AsyncRM
    GenRM --> BatchedRM
    GenRMGroup --> BatchedRM
    AsyncRM --> CustomRM
    BatchedRM --> CustomRM
    CustomRM --> SampleObj
    SampleObj --> RewardField
    SampleObj --> StatusField
    RewardField --> PostProcess
    PostProcess --> CustomPost
```

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

---

## Reward Computation Flow

Rewards are computed asynchronously after generation completes. The system supports both individual sample rewards and group-based rewards.

### Single vs Group Reward Models

| Configuration | Reward Timing | Use Case | Implementation |
|---------------|---------------|----------|----------------|
| **Individual** (`args.group_rm=False`) | After each sample generates | Sample-independent scoring (e.g., rule-based, math) | `async_rm` called per sample [slime/rollout/rm_hub/__init__.py:55-97]() |
| **Group** (`args.group_rm=True`) | After all samples in group generate | Comparative scoring (e.g., best-of-N, group ranking) | `batched_async_rm` called on groups [slime/rollout/rm_hub/__init__.py:99-110]() |

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

### Reward Computation Sequence

Title: "Reward Computation Execution Flow"

```mermaid
sequenceDiagram
    participant GS as "GenerateState"
    participant RMH as "rm_hub\n slime/rollout/rm_hub/__init__.py"
    participant Math as "math_utils\n slime/rollout/rm_hub/math_utils.py"
    participant Sample as "Sample\n slime/utils/types.py"
    
    Note over GS: "For each sample in rollout"
    GS->>RMH: "async_rm(args, sample)"
    
    alt "rm_type == math"
        RMH->>Math: "grade_answer_verl(response, label)"
        Math-->>RMH: "bool"
        RMH-->>Sample: "reward = 1 or 0"
    else "rm_type == deepscaler"
        RMH->>RMH: "get_deepscaler_rule_based_reward(response, label)"
        RMH-->>Sample: "reward = 1.0 or 0.0"
    else "rm_type == gpqa"
        RMH->>RMH: "compute_gpqa_reward(response, label, metadata)"
        RMH-->>Sample: "reward = float"
    else "rm_type == dapo"
        RMH->>RMH: "compute_score_dapo(response, label)"
        RMH-->>Sample: "reward = float"
    end
    
    Note over RMH: "Custom Path Logic"
    alt "args.custom_rm_path is not None"
        RMH->>RMH: "load_function(args.custom_rm_path)"
        RMH-->>Sample: "reward = custom_score"
    end
```

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

### Built-in Reward Utilities

The `rm_hub` provides several built-in reward functions and mathematical answer grading utilities:

- **Mathematical Grading**: `grade_answer_verl` [slime/rollout/rm_hub/__init__.py:17]() and `extract_boxed_answer` [slime/rollout/rm_hub/__init__.py:16]() handle LaTeX-style math verification.
- **DeepScaler**: Rule-based rewards for reasoning models via `get_deepscaler_rule_based_reward` [slime/rollout/rm_hub/__init__.py:12]().
- **GPQA**: Scorer for multiple-choice evaluation via `compute_gpqa_reward` [slime/rollout/rm_hub/__init__.py:14]().
- **IFBench**: Official instruction-following evaluation via `compute_ifbench_reward` [slime/rollout/rm_hub/__init__.py:87-90]().
- **DAPO**: Specialized math scoring for the DAPO dataset via `compute_score_dapo` [slime/rollout/rm_hub/__init__.py:15]().
- **Token-F1**: Pure Python F1-score computation via `f1_score` [slime/rollout/rm_hub/__init__.py:13]().
- **Remote RM**: Support for calling external reward APIs via HTTP POST with exponential backoff and retries [slime/rollout/rm_hub/__init__.py:34-54](). It uses a shared `aiohttp.ClientSession` [slime/rollout/rm_hub/__init__.py:22-31]().

Sources: [slime/rollout/rm_hub/__init__.py:12-97]()

---

## Evaluation System

The evaluation system runs separate rollouts on held-out datasets to measure model performance at regular intervals.

### Evaluation Configuration and Overrides

Evaluation is configured via `EvalDatasetConfig` [slime/utils/eval_config.py:135-190](), which allows per-dataset overrides for sampling parameters (temperature, top_p) and reward logic.

- **Config Resolution**: The system resolves parameters by checking the dataset entry, then `eval.defaults`, and finally global arguments [slime/utils/eval_config.py:10-56](). This resolution order is tested in `tests/test_eval_config.py` [tests/test_eval_config.py:1-114]().
- **Custom RM Priority**: During evaluation, a per-sample `custom_rm_path` takes priority over the global `args.custom_rm_path` [slime/rollout/rm_hub/__init__.py:57-63]().
- **Mathematical Extraction**: The `boxed_` prefix in `rm_type` triggers `extract_boxed_answer` before passing the response to the underlying scorer [slime/rollout/rm_hub/__init__.py:69-72]().

Sources: [slime/rollout/rm_hub/__init__.py:57-72](), [slime/utils/eval_config.py:10-190](), [tests/test_eval_config.py:1-114]()

### Evaluation Workflow Mapping

Title: "Evaluation Workflow Mapping bridging Natural Language Space to Code Entity Space"

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ConfigRes["Configuration Resolution"]
        RolloutExec["Rollout Execution"]
        GradUtils["Grading Utilities"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EvalCfg["EvalDatasetConfig\n slime/utils/eval_config.py:135"]
        RMType["rm_type\n math/gpqa/deepscaler"]
        SampleObj["Sample\n slime/utils/types.py"]
        RM["async_rm\n slime/rollout/rm_hub/__init__.py:55"]
        MathUtils["math_utils\n slime/rollout/rm_hub/math_utils.py"]
        GPQAScorer["compute_gpqa_reward\n slime/rollout/rm_hub/gpqa.py"]
        DAPOScorer["compute_score_dapo\n slime/rollout/rm_hub/math_dapo_utils.py"]
    end

    EvalCfg --> SampleObj
    RMType --> RM
    SampleObj --> RM
    RM --> MathUtils
    RM --> GPQAScorer
    RM --> DAPOScorer
```

Sources: [slime/rollout/rm_hub/__init__.py:55-97](), [slime/utils/eval_config.py:135-190]()

---

## Trace and Performance Analysis

For debugging rollout and reward computation performance, the system provides a timeline viewer.

- **Trace Timeline Viewer**: `tools/trace_timeline_viewer.py` [tools/trace_timeline_viewer.py:1-7]() serves an interactive HTML viewer for rollout trace dumps. It extracts per-sample trace events and rebuilds spans [tools/trace_timeline_viewer.py:168-205]().
- **Event Normalization**: The viewer handles `span_start`, `span_end`, and `point_event` types to visualize the lifecycle of a rollout sample [tools/trace_timeline_viewer.py:195-218]().

Sources: [tools/trace_timeline_viewer.py:1-218]()

---

# Page: Sample Processing and Dynamic Filtering

# Sample Processing and Dynamic Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/rollout/base_types.py](slime/rollout/base_types.py)
- [slime/rollout/filter_hub/dynamic_sampling_filters.py](slime/rollout/filter_hub/dynamic_sampling_filters.py)

</details>



## Purpose and Scope

This document describes how samples are processed and filtered after generation but before entering the training pipeline. It covers the `Sample` data structure, the sample status lifecycle, dynamic filtering mechanisms for quality control (`slime/rollout/filter_hub/`), sample batch finalization (`slime/rollout/base_types.py`), sample post-processing hooks, and metric tracking for filtered-out samples.

The processing pipeline ensures that only high-quality data reaches the training buffer, optimizing the efficiency of the RL post-training loop by filtering uninformative samples (e.g., groups with zero reward variance) and maintaining token/log-prob alignment for training.

Sources: [slime/rollout/filter_hub/base_types.py:1-53](), [slime/rollout/filter_hub/dynamic_sampling_filters.py:1-25](), [slime/rollout/base_types.py:52-96]()

---

## Sample Data Structure and Processing Hooks

The `Sample` class is the core data unit throughout the rollout and training pipeline. Each sample represents a single prompt-response pair with associated metadata, rewards, and status. Once generated, samples can be transformed via configurable rollout sample hooks.

### The `Sample` Dataclass

The `Sample` dataclass encapsulates all information related to a single generated sample [slime/utils/types.py:107-147](). Key fields include:

- `group_index`, `index`, `rollout_id`: Identifiers for tracking samples within batches and rollouts [slime/utils/types.py:110-119]().
- `prompt`, `tokens`, `multimodal_inputs`, `multimodal_train_inputs`: Input data, including raw prompt text, tokenized prompt IDs, and multimodal data [slime/utils/types.py:121-124]().
- `response`, `response_length`, `label`: Generated response text, its length, and an optional ground truth label [slime/utils/types.py:128-130]().
- `reward`: The reward value, which can be a float or a dictionary for multi-objective rewards [slime/utils/types.py:131]().
- `loss_mask`: A mask indicating which tokens contribute to the loss [slime/utils/types.py:132]().
- `weight_versions`: List of model weight versions used for generation [slime/utils/types.py:133]().
- `rollout_log_probs`, `rollout_topk_token_ids`, `rollout_topk_log_probs`: Log probabilities and top-k token information from the rollout engine [slime/utils/types.py:134-136]().
- `rollout_top_p_token_ids`, `rollout_top_p_token_offsets`, `rollout_top_p_log_probs`: Data for replaying top-p nucleus sampling, stored as ragged tensors [slime/utils/types.py:137-141]().
- `rollout_routed_experts`: Information about routed experts from MoE models [slime/utils/types.py:142-144]().
- `remove_sample`: A flag to mark a sample for removal [slime/utils/types.py:145]().
- `teacher_log_probs`: Log probabilities from a teacher model for On-Policy Distillation (OPD) [slime/utils/types.py:146]().
- `status`: An `Enum` (`PENDING`, `COMPLETED`, `TRUNCATED`, `ABORTED`, `FAILED`) indicating the sample's current state [slime/utils/types.py:148-154]().

### Sample Finalization and Batch Filtering

The function `finalize_rollout_groups` orders selected groups, executes batch-level sample hooks if `rollout_sample_filter_path` is configured, and packages or records payload dispositions (such as straw transport manifests or dropped positions) [slime/rollout/base_types.py:52-96](). It relies on `iter_samples` to traverse nested sample structures without flattening custom generation hierarchies [slime/rollout/base_types.py:98-105]().

Sources: [slime/utils/types.py:107-154](), [slime/rollout/base_types.py:52-105]()

Title: "Mapping Natural Language Concepts to Code Entities for Sample Processing"
```mermaid
graph TD
    NLP1[""User Post-Processing Hook Path""] --> Code1[""finalize_rollout_groups()""]
    NLP2[""Nested Sample Leaf Iterator""] --> Code2[""iter_samples()""]
    NLP3[""Active Rollout Context""] --> Code3[""Sample""]
    NLP4[""Individual Sample Status""] --> Code4[""Sample.Status""]

    Code1 --> Code2
    Code1 --> Code3
    Code3 --> Code4
```
Sources: [slime/rollout/base_types.py:52-105](), [slime/utils/types.py:107-154]()

---

## Dynamic Sampling and Buffer Filtering

The framework provides filter mechanisms to evaluate generated sample groups immediately after generation and before buffer insertion.

### Dynamic Sampling Filter Interface

Custom filters are evaluated using `call_dynamic_filter`, which wraps filter execution and handles legacy boolean return values by casting them into `DynamicFilterOutput` instances [slime/rollout/filter_hub/base_types.py:27-46]().

The `DynamicFilterOutput` dataclass encapsulates:
- `keep`: Boolean flag indicating whether to retain the sample group [slime/rollout/filter_hub/base_types.py:7]().
- `reason`: Optional string detailing why a group was dropped [slime/rollout/filter_hub/base_types.py:8]().
- `keep_when_insufficient`: Boolean flag to retain a rejected group when dropping it would leave too few candidates to fill the rollout batch, preventing infinite oversampling loops [slime/rollout/filter_hub/base_types.py:9-11]().
- `raw_reward_stats`: Sum and count of trajectory rewards before any mutation occurs [slime/rollout/filter_hub/base_types.py:12-14]().

The decision logic is codified in `should_drop_dynamic_filter_output`:
```python
def should_drop_dynamic_filter_output(
    output: DynamicFilterOutput,
    *,
    remaining_batch_size: int,
    target_data_size: int,
) -> bool:
    if output.keep:
        return False
    if output.keep_when_insufficient and remaining_batch_size <= target_data_size:
        return False
    return True
```
[slime/rollout/filter_hub/base_types.py:17-27]()

#### Built-in Filters

The framework provides standard filters in `slime/rollout/filter_hub/dynamic_sampling_filters.py`:
- **`check_reward_nonzero_std`**: Ensures reward diversity within a group. It computes the standard deviation of rewards across samples using `torch.tensor(rewards, dtype=torch.float64).std() > 1e-6` [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-17](). If the standard deviation is near zero, it marks `keep=False` with a reason string `zero_std_{reward}` [slime/rollout/filter_hub/dynamic_sampling_filters.py:16]().
- **`check_reward_nonzero_std_with_fallback`**: Wraps `check_reward_nonzero_std` and sets `keep_when_insufficient = True` to prefer non-zero-std groups without triggering another sampling round when batch sizes are constrained [slime/rollout/filter_hub/dynamic_sampling_filters.py:20-25]().

Sources: [slime/rollout/filter_hub/base_types.py:1-47](), [slime/rollout/filter_hub/dynamic_sampling_filters.py:1-25]()

### Status Tracking and Metric Gathering

The `MetricGatherer` class tracks dynamic filter rejections across rollouts, aggregating drop reasons into counters and recording raw reward statistics before filters execute [slime/rollout/filter_hub/base_types.py:49-78]().
- **`on_group_completed`**: Accumulates raw reward sums and counts from `DynamicFilterOutput.raw_reward_stats` [slime/rollout/filter_hub/base_types.py:56-64]().
- **`on_dynamic_filter_drop`**: Increments the internal counter for a given rejection reason [slime/rollout/filter_hub/base_types.py:66-69]().
- **`collect`**: Exports aggregated drop counts under the `rollout/dynamic_filter/drop_{reason}` namespace and pre-filter reward statistics [slime/rollout/filter_hub/base_types.py:71-78]().

Sources: [slime/rollout/filter_hub/base_types.py:49-78]()

Title: "Mapping Dynamic Filtering Concepts to Filter Hub Code Entities"
```mermaid
graph TD
    NLF1[""Dynamic Filter Evaluation Wrapper""] --> CodeF1[""call_dynamic_filter()""]
    NLF2[""Filter Output Structure""] --> CodeF2[""DynamicFilterOutput""]
    NLF3[""Drop Decision Policy""] --> CodeF3[""should_drop_dynamic_filter_output()""]
    NLF4[""Variance Quality Control""] --> CodeF4[""check_reward_nonzero_std()""]
    NLF5[""Fallback Quality Control""] --> CodeF5[""check_reward_nonzero_std_with_fallback()""]
    NLF6[""Rejection Metric Aggregator""] --> CodeF6[""MetricGatherer""]

    CodeF1 --> CodeF2
    CodeF3 --> CodeF2
    CodeF5 --> CodeF4
    CodeF6 --> CodeF3
```
Sources: [slime/rollout/filter_hub/base_types.py:1-78](), [slime/rollout/filter_hub/dynamic_sampling_filters.py:1-25]()

---

## Code Entity Mapping

| System Concept | Code Entity | File Location |
|----------------|-------------|---------------|
| Dynamic Filter Output | `class DynamicFilterOutput` | [slime/rollout/filter_hub/base_types.py:6-15]() |
| Drop Evaluation Logic | `should_drop_dynamic_filter_output` | [slime/rollout/filter_hub/base_types.py:17-27]() |
| Filter Wrapper | `call_dynamic_filter` | [slime/rollout/filter_hub/base_types.py:30-46]() |
| Filter Metric Tracker | `class MetricGatherer` | [slime/rollout/filter_hub/base_types.py:49-78]() |
| Non-Zero Reward Std Filter | `check_reward_nonzero_std` | [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-17]() |
| Non-Zero Std with Fallback | `check_reward_nonzero_std_with_fallback` | [slime/rollout/filter_hub/dynamic_sampling_filters.py:20-25]() |
| Sample Dataclass | `class Sample` | [slime/utils/types.py:107-147]() |
| Finalize Rollout Groups | `finalize_rollout_groups` | [slime/rollout/base_types.py:52-95]() |
| Sample Leaf Iterator | `iter_samples` | [slime/rollout/base_types.py:98-105]() |

Title: "Dynamic Filtering and Sample Processing Flow"
```mermaid
sequenceDiagram
    participant RolloutBase as RB
    participant FilterHub as FH
    participant MetricGatherer as MG

    Note over RB, MG: "Post-Generation Processing Lifecycle"
    RB->>RB: "finalize_rollout_groups(args, rollout_id, groups)"
    RB->>FH: "call_dynamic_filter(fn, args, samples)"
    FH->>FH: "check_reward_nonzero_std(args, samples)"
    FH-->>FH: "DynamicFilterOutput(keep, reason, keep_when_insufficient)"
    alt "Drop Sample Group"
        FH->>MG: "on_dynamic_filter_drop(reason)"
        Note over MG: "Increment drop counter for rollout metrics"
    else "Keep Sample Group"
        Note over FH: "Retain sample group for training buffer"
    end
```
Sources: [slime/rollout/filter_hub/base_types.py:6-78](), [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-25](), [slime/rollout/base_types.py:52-95]()

---

# Page: Multimodal and Multi-Turn Support

# Multimodal and Multi-Turn Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/geo3k_vlm_multi_turn/README.md](examples/geo3k_vlm_multi_turn/README.md)
- [examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png](examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png)
- [examples/geo3k_vlm_multi_turn/rollout.py](examples/geo3k_vlm_multi_turn/rollout.py)
- [examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png](examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png)
- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)

</details>



This page describes how the slime framework handles multimodal inputs (images, videos) and multi-turn interactive workflows during the rollout and training phases. It covers the data transformation pipeline for Vision-Language Models (VLMs), multi-turn agentic loops with environment feedback, loss masking, and the orchestration of complex generation patterns.

## Overview

Slime extends the standard RL post-training loop to support complex data modalities and interaction patterns:

1. **Multimodal Data Processing**: Support for VLMs (e.g., Qwen3.5-VL, GLM-4V) by processing image and video tensors alongside text [slime/utils/processing_utils.py:133-152](), handling processor fallbacks [slime/utils/processing_utils.py:43-82](), and managing rollout encoding [slime/utils/processing_utils.py:155-162]().
2. **Multi-Turn Agentic Workflows**: Support for interactive environments where a model generates a response, receives environment feedback (e.g., tool outputs, search results), and continues the conversation for multiple turns [examples/geo3k_vlm_multi_turn/README.md:1-19]().
3. **Loss Masking for Multi-Turn**: Specialized logic across architectures to generate correct training masks across interleaved user, assistant, and tool turns [slime/utils/mask_utils.py:9-164]().

Sources: [slime/utils/processing_utils.py:43-152](), [slime/utils/mask_utils.py:9-164](), [examples/geo3k_vlm_multi_turn/README.md:1-19]()

## Multimodal Data Pipeline

Slime handles the complexity of VLMs by bridging HuggingFace processors with Megatron training requirements and SGLang inference servers.

### Vision Information Processing

The framework provides utilities to prepare vision data:
* **Processor Loading**: `load_processor` attempts to load the appropriate `AutoProcessor` [slime/utils/processing_utils.py:85-97](). It includes specific fallback mechanisms for models like GLM-4.6V/4.5V via `_try_load_glm4v_processor` [slime/utils/processing_utils.py:43-82]().
* **Vision Extraction**: `process_vision_info` extracts PIL images and videos from message lists [slime/utils/processing_utils.py:133-152](). For Qwen-VL models, it leverages `qwen_vl_utils` with `DEFAULT_PATCH_SIZE`; otherwise, it falls back to generic extraction via `_extract_images_from_messages` [slime/utils/processing_utils.py:12-15](), [slime/utils/processing_utils.py:100-130]().
* **Rollout Encoding**: `encode_image_for_rollout_engine` ensures images are converted to RGB mode and encoded as base64 PNG strings for transmission to SGLang via HTTP [slime/utils/processing_utils.py:155-162]().
* **Prompt Preparation**: During rollout initialization, `_prepare_initial_inputs` uses the processor to generate `input_ids` and populates `multimodal_train_inputs` [examples/geo3k_vlm_multi_turn/rollout.py:154-167]().

Sources: [slime/utils/processing_utils.py:12-162](), [examples/geo3k_vlm_multi_turn/rollout.py:154-167]()

### Configuration for VLMs

Training VLMs requires specific configuration for both the training backend and the rollout engine:
* **Multimodal Keys**: The dataset schema maps specific JSON keys to multimodal types (e.g., images) [examples/geo3k_vlm_multi_turn/README.md:2]().
* **Processor Kwargs**: `build_processor_kwargs` ensures correct `return_tensors="pt"` formatting for audio, image, and video kwargs while keeping text tokenization streaming-compatible [slime/utils/processing_utils.py:22-40]().

Sources: [slime/utils/processing_utils.py:22-40](), [examples/geo3k_vlm_multi_turn/README.md:2]()

### Natural Language Space to Code Entity Space: VLM Bridge

This diagram maps natural language space inputs to code entities in slime for multimodal pipelines, bridging conceptual modalities to specific functions.

Title: "Multimodal Input Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Img["Image: PIL.Image"]
        Txt["Text Prompt"]
    end

    subgraph ProcessingSpace["Processing Space"]
        PVI["process_vision_info"]
        EIE["encode_image_for_rollout_engine"]
        LP["load_processor"]
        BPK["build_processor_kwargs"]
    end

    subgraph RolloutStateSpace["Rollout State Space"]
        PPI["_prepare_initial_inputs"]
        S["Sample"]
    end

    Img --> PVI
    PVI --> EIE
    Txt --> LP
    LP --> BPK
    BPK --> PPI
    EIE --> S
    PPI --> S
```
Sources: [slime/utils/processing_utils.py:22-162](), [examples/geo3k_vlm_multi_turn/rollout.py:154-167]()

## Multi-Turn and Agentic Workflows

Multi-turn support tracks history and applies precise loss masks so that the model only learns from assistant responses, ignoring user prompts or tool observations.

### Multi-Turn Loss Masking

The `MultiTurnLossMaskGenerator` handles the complexities of interleaved turns across different model families [slime/utils/mask_utils.py:9]():
* **Qwen/Qwen3**: Uses `apply_chat_template` to identify assistant turn boundaries [slime/utils/mask_utils.py:55-138]().
* **Qwen3.5**: Handles the `<think>` reasoning block [slime/utils/mask_utils.py:140-230](). The generator utilizes `offset_mapping` from a fast tokenizer to align character-level masks with token IDs [slime/utils/mask_utils.py:144-151]().
* **SFT Rollout**: `generate_rollout` in `sft_rollout.py` uses the mask generator to calculate `loss_mask` and `response_length` [slime/rollout/sft_rollout.py:17-67]().

Sources: [slime/utils/mask_utils.py:9-164](), [slime/rollout/sft_rollout.py:17-67]()

### Custom Multi-Turn Generation

The `examples/geo3k_vlm_multi_turn` directory provides a multi-turn agentic workflow implementation [examples/geo3k_vlm_multi_turn/README.md:1-45]().
* **Custom Generate Function**: Overrides default generation logic to manage multi-turn interaction via `--custom-generate-function-path` [examples/geo3k_vlm_multi_turn/README.md:9](). The custom `generate` function orchestrates the multi-turn process [examples/geo3k_vlm_multi_turn/rollout.py:1-387]().
* **Interaction Environment**: `BaseInteractionEnv` and `Geo3kEnv` handle tool calls, score math answers, and provide feedback [examples/geo3k_vlm_multi_turn/base_env.py:1-25](), [examples/geo3k_vlm_multi_turn/env_geo3k.py:27-273]().
    * `build_env`: Constructs the environment [examples/geo3k_vlm_multi_turn/rollout.py:42-52]().
    * `reset()`: Clears internal state [examples/geo3k_vlm_multi_turn/env_geo3k.py:44-51]().
    * `step(response_text)`: Parses the actor's response and updates state [examples/geo3k_vlm_multi_turn/env_geo3k.py:200-273]().

Sources: [examples/geo3k_vlm_multi_turn/README.md:1-45](), [examples/geo3k_vlm_multi_turn/rollout.py:28-52](), [examples/geo3k_vlm_multi_turn/base_env.py:1-25](), [examples/geo3k_vlm_multi_turn/env_geo3k.py:27-273]()

### Natural Language Space to Code Entity Space: Multi-Turn Rollout Flow

This diagram associates natural language multi-turn prompts and environment observations with code symbols in slime.

Title: "Multi-Turn Rollout Flow"
```mermaid
graph TD
    subgraph NaturalLanguageInteraction["Natural Language Interaction"]
        Prompt["User Prompt"]
        Obs["Tool Observation"]
    end

    subgraph RolloutLogic["Rollout Logic"]
        SFT_GEN["generate_rollout"]
    end

    subgraph InteractionEnvironment["Interaction Environment"]
        BUILD_ENV["_build_env"]
        LOAD_ENV["_load_env_module"]
    end

    subgraph MaskingLogic["Masking Logic"]
        MTLMG["MultiTurnLossMaskGenerator"]
    end

    subgraph DataStructure["Data Structure"]
        S["Sample"]
    end

    Prompt --> SFT_GEN
    Obs --> SFT_GEN
    SFT_GEN --> MTLMG
    MTLMG --> S
    SFT_GEN --> LOAD_ENV
    LOAD_ENV --> BUILD_ENV
    BUILD_ENV --> S
```
Sources: [slime/rollout/sft_rollout.py:17-67](), [slime/utils/mask_utils.py:9-230](), [examples/geo3k_vlm_multi_turn/rollout.py:28-52](), [examples/geo3k_vlm_multi_turn/base_env.py:1-25](), [examples/geo3k_vlm_multi_turn/env_geo3k.py:27-273]()

## External Engine Integration

For large-scale multimodal or agentic tasks, external SGLang engines can be integrated.

* **Discovery**: `discover_external_engines` queries endpoints like `/server_info` to detect GPU counts and parallel configurations [slime/backends/sglang_utils/external.py:95-120]().
* **Topology Mapping**: `apply_external_engine_info_to_args` updates global `args` with external fleet topology [slime/backends/sglang_utils/external.py:123-147]().
* **Initialization**: `SGLangEngine._init_external` validates server arguments before router registration [slime/backends/sglang_utils/sglang_engine.py:157-170]().

Sources: [slime/backends/sglang_utils/external.py:95-147](), [slime/backends/sglang_utils/sglang_engine.py:157-170]()

### External Engine Discovery and Setup

This diagram illustrates external engine registration via slime backends.

Title: "External Engine Registration"
```mermaid
graph TD
    subgraph DiscoveryLogic["Discovery Logic"]
        DEE["discover_external_engines"]
        AEIIA["apply_external_engine_info_to_args"]
    end

    subgraph EngineActor["Engine Actor"]
        SGE["SGLangEngine"]
        INE["_init_external"]
        RTR["_register_to_router"]
    end

    DEE --> AEIIA
    AEIIA --> SGE
    SGE --> INE
    INE --> RTR
```
Sources: [slime/backends/sglang_utils/external.py:95-147](), [slime/backends/sglang_utils/sglang_engine.py:88-177]()

---

# Page: Weight Synchronization System

# Weight Synchronization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/hf_checkpoint_saver.py](slime/backends/megatron_utils/hf_checkpoint_saver.py)
- [slime/backends/megatron_utils/update_weight/common.py](slime/backends/megatron_utils/update_weight/common.py)
- [slime/backends/megatron_utils/update_weight/expert_routing.py](slime/backends/megatron_utils/update_weight/expert_routing.py)
- [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py](slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py](slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py](slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)
- [tests/test_empty_colocated_weight_bucket.py](tests/test_empty_colocated_weight_bucket.py)
- [tests/test_expert_routing.py](tests/test_expert_routing.py)
- [tests/utils/test_hf_checkpoint_saver.py](tests/utils/test_hf_checkpoint_saver.py)

</details>



This page serves as a high-level overview of the weight synchronization system that transfers updated model parameters from the Megatron training backend to SGLang rollout engines. This ensures that inference engines always use the most recent policy weights for data generation. For training-specific operations, see [Training System (Megatron Backend)](#5). For rollout engine management, see [Rollout System](#6).

As a parent page, this section introduces core concepts and links to detailed child pages for each sub-mechanism.

## Overview and Purpose

The weight synchronization system coordinates three primary phases across training and inference nodes:
1. **Weight Extraction**: Retrieving trained parameters from Megatron's distributed model using parameter iterators and utility functions like `HfWeightIteratorDirect` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27]() and `named_params_and_buffers` [slime/backends/megatron_utils/update_weight/common.py:136-159]().
2. **Format Conversion**: Transforming Megatron tensor-parallel weights into HuggingFace format using specialized iterators and direct conversion routines via `convert_to_hf` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]().
3. **Weight Distribution**: Broadcasting or transferring converted weights to all SGLang rollout engines using Ray IPC, NCCL, disk transport, or delta-sync variants [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]().

For details on the overall architecture, versioning, and update intervals, see [Weight Update Architecture](#7.1).

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27](), [slime/backends/megatron_utils/update_weight/common.py:136-159](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]()

## System Architecture

The following diagram illustrates the relationship between training actors, weight management utilities, and the rollout backend.

Title: "Weight Synchronization Component Flow"
```mermaid
graph TB
    subgraph "TrainingBackendMegatron"
        TRAIN["MegatronTrainRayActor"]
        UPDATER_T["UpdateWeightFromTensor"]
        UPDATER_D["UpdateWeightFromDistributed"]
        UPDATER_DELTA["UpdateWeightFromDiskDelta"]
    end
    
    subgraph "WeightManagementLogic"
        ITER["HfWeightIteratorDirect"]
        ASYNC_GATHER["all_gather_params_async"]
    end
    
    subgraph "RolloutBackendSGLang"
        ENGINES["SGLangEngine actors"]
        PAUSE["pause_generation"]
        FLUSH["flush_cache"]
    end
    
    subgraph "CommunicationLayer"
        RAY["Ray Object Store"]
        NCCL["NCCL Process Group"]
        DISK["File System"]
    end
    
    TRAIN --> UPDATER_T
    TRAIN --> UPDATER_D
    TRAIN --> UPDATER_DELTA
    
    UPDATER_T --> ITER
    UPDATER_D --> ITER
    UPDATER_DELTA --> ITER
    ITER --> ASYNC_GATHER
    
    UPDATER_T --> RAY
    UPDATER_D --> NCCL
    UPDATER_DELTA --> DISK
    
    RAY --> ENGINES
    NCCL --> ENGINES
    DISK --> ENGINES
    
    ENGINES --- PAUSE
    ENGINES --- FLUSH
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-34]()

## Code Entity and Class Mapping

To bridge natural language concepts to concrete code entities, the following diagrams map functional subsystem requirements directly to class implementations and methods in the codebase.

Title: "Code Entity Space Mapping for Weight Sync Subsystems"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS_EXTRACT["Weight Extraction"]
        NS_CONVERT["Format Conversion"]
        NS_DIST["Weight Distribution"]
    end

    subgraph "CodeEntitySpace"
        CE_NAMED_PARAMS["named_params_and_buffers"]
        CE_ITER["HfWeightIteratorDirect"]
        CE_CONVERT_HF["convert_to_hf"]
        CE_TENSOR["UpdateWeightFromTensor"]
        CE_DIST["UpdateWeightFromDistributed"]
        CE_DISK_DELTA["UpdateWeightFromDiskDelta"]
    end

    NS_EXTRACT --> CE_NAMED_PARAMS
    NS_CONVERT --> CE_ITER
    NS_CONVERT --> CE_CONVERT_HF
    NS_DIST --> CE_TENSOR
    NS_DIST --> CE_DIST
    NS_DIST --> CE_DISK_DELTA
```

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27](), [slime/backends/megatron_utils/update_weight/common.py:136-159](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

Title: "Code Entity Space Mapping for SGLang and Saving API"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS_SGLANG_API["SGLang Weight API"]
        NS_CHECKPOINT["Checkpoint Saving"]
    end

    subgraph "CodeEntitySpace"
        CE_CONNECT_DIST["connect_rollout_engines_from_distributed"]
        CE_DISCONNECT_DIST["disconnect_rollout_engines_from_distributed"]
        CE_WRITER["_SafetensorShardWriter"]
    end

    NS_SGLANG_API --> CE_CONNECT_DIST
    NS_SGLANG_API --> CE_DISCONNECT_DIST
    NS_CHECKPOINT --> CE_WRITER
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:147-152](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:86-89](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:125-135]()

## Update Modes

Slime supports multiple update mechanisms depending on configuration flags (`update_weight_mode`, `update_weight_transport`, and `colocate`) as handled by the weight synchronization infrastructure:

| Mode | Update Class | Communication | Description |
| :--- | :--- | :--- | :--- |
| **Colocated Mode** | `UpdateWeightFromTensor` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]() | Ray object store | Training and rollout share GPUs; weights are transferred via CPU memory and Ray IPC. This mode is selected when `args.colocate` is true. For details, see [Colocated Mode Updates (UpdateWeightFromTensor)](#7.2). |
| **Distributed Mode** | `UpdateWeightFromDistributed` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]() | NCCL | Separate GPU pools; broadcasts converted HF chunks via device process groups. This is the default mode when not colocated. For details, see [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3). |
| **Delta Mode** | `UpdateWeightFromDiskDelta` [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]() | File System / REST | Only weight deltas are synchronized via disk, and engines apply these deltas. This mode requires `update_weight_mode` to be "delta" and `update_weight_transport` to be "disk". For details, see [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3). |
| **SGLang API** | HTTP Endpoints / Rollout Engine APIs | REST / JSON | Dynamic memory control and weight ingestion via HTTP. SGLang engines expose endpoints for health checks and weight updates. For details, see [SGLang Weight Management API](#7.4). |

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

## Megatron-to-HuggingFace Conversion

To make trained weights compatible with SGLang, Megatron's distributed representations must be converted into standard HuggingFace formats:
* **TP All-Gather**: Tensor parallel partitions are reassembled using asynchronous gathering primitives like `all_gather_param` and `all_gather_params_async` [slime/backends/megatron_utils/update_weight/common.py:33-38](), [slime/backends/megatron_utils/update_weight/common.py:71-79]().
* **Buffer Management**: Parameters are chunked into buckets based on buffer size configurations via `pack_param_info_buckets` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-148]() to prevent out-of-memory errors during transfer.
* **Checkpoint Saving**: `convert_to_hf` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]() provides safetensors writing for delta-sync and checkpoint persistence.

For a full explanation of the conversion pipeline, see [Megatron-to-HuggingFace Conversion](#7.5).

Sources: [slime/backends/megatron_utils/update_weight/common.py:33-38](), [slime/backends/megatron_utils/update_weight/common.py:71-79](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-148](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:19]()

## Sub-pages

- [Weight Update Architecture](#7.1) — Overview of weight update flow, versioning system, update intervals, and queue-style update patterns
- [Colocated Mode Updates (UpdateWeightFromTensor)](#7.2) — Explain tensor-based weight updates via Ray object store for colocated training and rollout
- [Distributed Mode Updates (UpdateWeightFromDistributed)](#7.3) — Document NCCL-based weight updates for distributed training and rollout with separate GPU pools, plus disk and delta-sync variants
- [SGLang Weight Management API](#7.4) — Cover SGLang HTTP endpoints for weight updates, post-processing, quantization, and memory occupation control
- [Megatron-to-HuggingFace Conversion](#7.5) — Explain the conversion pipeline, model bridges, parameter mapping, and bidirectional conversion across model families

---

# Page: Weight Update Architecture

# Weight Update Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/hf_checkpoint_saver.py](slime/backends/megatron_utils/hf_checkpoint_saver.py)
- [slime/backends/megatron_utils/update_weight/__init__.py](slime/backends/megatron_utils/update_weight/__init__.py)
- [slime/backends/megatron_utils/update_weight/common.py](slime/backends/megatron_utils/update_weight/common.py)
- [slime/backends/megatron_utils/update_weight/expert_routing.py](slime/backends/megatron_utils/update_weight/expert_routing.py)
- [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py](slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py](slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py](slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)
- [tests/test_empty_colocated_weight_bucket.py](tests/test_empty_colocated_weight_bucket.py)
- [tests/test_expert_routing.py](tests/test_expert_routing.py)
- [tests/test_update_weight_factory.py](tests/test_update_weight_factory.py)
- [tests/utils/test_hf_checkpoint_saver.py](tests/utils/test_hf_checkpoint_saver.py)

</details>



## Purpose and Scope

This document describes the weight synchronization system that transfers trained model parameters from training actors to SGLang inference engines. After each training step, updated weights must be propagated to the inference engines to maintain on-policy data generation in reinforcement learning workflows. This page covers the weight update flow, the versioning system, update intervals, and the primary synchronization strategies: `UpdateWeightFromTensor` (colocated) `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]`, `UpdateWeightFromDistributed` (distributed) `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]`, `UpdateWeightFromDisk` (disk-based) `[slime/backends/megatron_utils/update_weight/__init__.py:31-34]`, and `UpdateWeightFromDiskDelta` (delta disk-based) `[slime/backends/megatron_utils/update_weight/__init__.py:22-30]`.

For details on the underlying model conversion, see [7.5 Megatron-to-HuggingFace Conversion]().

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]`

---

## System Architecture Overview

Weight updates occur after each training iteration to synchronize the trained actor model with the inference engines. The system uses a strategy pattern to support different update mechanisms based on deployment configuration.

### High-Level Update Flow

The following diagram illustrates the interaction between the Megatron training actor, the weight backuper, and the rollout engines.

Title: Weight Synchronization Sequence
```mermaid
sequenceDiagram
    participant Actor as "MegatronTrainRayActor"
    participant Backuper as "TensorBackuper"
    participant Updater as "UpdateWeightFromTensor / UpdateWeightFromDistributed / UpdateWeightFromDisk / UpdateWeightFromDiskDelta"
    participant RM as "RolloutManager"
    participant SGL as "SGLangEngine"

    Note over Actor: "Training Step Complete"
    Actor->>Backuper: "backup('actor')"
    Note over Backuper: "Store local shards in CPU memory"
    
    Actor->>RM: "recover_rollout_engines()"
    RM-->>Actor: "rollout_engines, lock, num_new_engines"
    
    alt New Engines Detected
        Actor->>Updater: "connect_rollout_engines(engines, lock)"
        Note over Updater: "Setup IPC/NCCL groups or prepare disk paths"
    end
    
    Actor->>Updater: "update_weights()"
    activate Updater
    Updater->>SGL: "pause_generation()"
    Updater->>SGL: "flush_cache()"
    
    alt Colocated (Tensor)
        loop For each Weight Chunk
            Updater->>Updater: "all_gather_param (TP/EP shards)"
            Updater->>Updater: "_convert_to_hf_named_tensors"
            Updater->>SGL: "update_weights_from_tensor (Ray IPC)"
        end
    else Distributed (NCCL)
        loop For each Weight Chunk
            Updater->>Updater: "all_gather_param (TP/EP shards)"
            Updater->>Updater: "_convert_to_hf_named_tensors"
            Updater->>SGL: "NCCL Broadcast"
        end
    else Disk (Full)
        Updater->>Updater: "save_hf_model_to_path"
        Updater->>SGL: "update_weights_from_disk (HTTP)"
    else Disk (Delta)
        Updater->>Updater: "_capture_baseline (first sync)"
        Updater->>Updater: "_publish (subsequent syncs)"
        Updater->>SGL: "pull_weights (HTTP)"
        Updater->>SGL: "update_weights_from_disk (HTTP)"
    end
    
    Updater->>SGL: "continue_generation()"
    deactivate Updater
    Note over Actor: "Ready for next Rollout"
```

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:161-175]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-144]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:90-118]`

---

## Strategy Selection and Initialization

The weight update strategy is determined during initialization in `create_weight_updater` based on the `colocate` flag, `update_weight_mode`, and `update_weight_transport`.

| Strategy Class | Deployment Mode | Communication Protocol |
| :--- | :--- | :--- |
| `UpdateWeightFromTensor` `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]()` | Colocated (`--colocate`) | Gloo (CPU) + Ray IPC + Shared Memory |
| `UpdateWeightFromDistributed` `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]()` | Distributed (Full) | NCCL (GPU) Broadcast |
| `UpdateWeightFromDisk` `[slime/backends/megatron_utils/update_weight/__init__.py:31-34]()` | Distributed (Disk) | Filesystem (HF Checkpoints) |
| `UpdateWeightFromDiskDelta` `[slime/backends/megatron_utils/update_weight/__init__.py:22-30]()` | Distributed (Delta) | Filesystem (Delta Tensors) |

### Implementation Detail
The `create_weight_updater` factory function selects the implementation class dynamically `[slime/backends/megatron_utils/update_weight/__init__.py:10-56]`.
- If `update_weight_mode` is `"delta"`, it requires `disk` transport and uses `UpdateWeightFromDiskDelta` `[slime/backends/megatron_utils/update_weight/__init__.py:22-30]`. This mode is not supported with `--colocate` `[slime/backends/megatron_utils/update_weight/__init__.py:26]`.
- If `update_weight_transport` is `"disk"` (and not `delta` mode), it uses `UpdateWeightFromDisk` `[slime/backends/megatron_utils/update_weight/__init__.py:31-34]`.
- If `colocate` is set, it defaults to `UpdateWeightFromTensor` `[slime/backends/megatron_utils/update_weight/__init__.py:35-38]`.
- Otherwise, for distributed setups without disk persistence, `UpdateWeightFromDistributed` provides NCCL-based updates `[slime/backends/megatron_utils/update_weight/__init__.py:39-46]`.

Sources: `[slime/backends/megatron_utils/update_weight/__init__.py:10-56]`, `[tests/test_update_weight_factory.py:22-71]`

---

## Weight Versioning and Intervals

The system tracks synchronization using a `weight_version` counter to ensure rollout engines are using the correct model iteration.

### Versioning Flow
1. The `weight_version` is incremented at the start of `update_weights()` in all strategies `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:107]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:107]`.
2. The `weights_getter` callback provides access to the backed-up tensors, ensuring the training process can continue modifying its local weights without corrupting the update data `[slime/backends/megatron_utils/update_weight/__init__.py:10-17]`.
3. The initial version can be set via `--update-weight-start-version` `[slime/backends/megatron_utils/update_weight/__init__.py:55]`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:107]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:107]`, `[slime/backends/megatron_utils/update_weight/__init__.py:10-56]`

---

## Colocated Updates (UpdateWeightFromTensor)

When training and inference share the same GPU pool (`--colocate`), the system minimizes data movement by using Ray's object store and local IPC.

### Implementation Detail
1. **Gloo Gather:** Ranks within a training node use a Gloo process group to gather serialized tensor metadata to a "source" rank `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:161-163]`.
2. **Ray IPC:** The source rank sends the weight chunks to the SGLang engine actor via Ray RPC `update_weights_from_tensor` `[tests/test_empty_colocated_weight_bucket.py:54]`.
3. **Memory Management:** After the update, `accelerator.ipc_collect()` is called to allow the caching allocator to reuse memory `[tests/test_empty_colocated_weight_bucket.py:73]`.
4. **Bucket Iteration:** The system uses `HfWeightIteratorDirect` `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-27]` to handle the conversion of Megatron weights to HF format in chunks `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-52]`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]`, `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-52]`, `[tests/test_empty_colocated_weight_bucket.py:54-73]`

---

## Distributed Updates (UpdateWeightFromDistributed)

For large-scale deployments where training and rollout happen on separate GPU clusters, the system uses high-performance NCCL broadcasts.

### Group Management
- **Temporary Groups:** The system creates temporary process groups named `slime-pp_{pp_rank}` to bridge the training cluster and the inference cluster `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:82]`.
- **Source Rank:** Only the Pipeline Parallel (PP) source rank (where Data Parallel and Tensor Parallel ranks are 0) acts as the broadcast master `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:77-80]`.

### The Broadcast Loop
1. **Non-Expert Parameters:** Iterates through model parameters, performs `all_gather_param` `[slime/backends/megatron_utils/update_weight/common.py:33-38]` to reconstruct full TP tensors, converts to HF format, and buffers them `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:151-168]`.
2. **Expert Parameters (MoE):** Handles Mixture-of-Experts parameters separately, skipping them in the non-expert pass `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:151]`.
3. **Queue-style Pattern:** Tensors are buffered until the `update_weight_buffer_size` is reached, then yielded as a "chunk" to be broadcasted via `_update_bucket_weights_from_distributed` `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:151-155]`.
4. **Quantization Support:** For models using `compressed-tensors`, `post_process_weights` is called to handle quantization specific logic before and after the transfer `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:123-141]`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:77-94]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-143]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:151-168]`, `[slime/backends/megatron_utils/update_weight/common.py:33-68]`

---

## Disk-Based Updates (UpdateWeightFromDisk)

This strategy uses a shared filesystem to transfer full HuggingFace checkpoints. It is suitable when NCCL groups cannot be formed between training and rollout, but a shared filesystem is available.

### Implementation Detail
1. **Directory Management:** The `UpdateWeightFromDisk` class manages a version directory under `args.update_weight_disk_dir` for each weight version `[slime/backends/megatron_utils/update_weight/__init__.py:31-34]`.
2. **Checkpoint Saving:** Rank 0 removes the old version directory, then all ranks create the new version directory and save the HF model to it using checkpoint saving utilities `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:121-125]`.
3. **Post-Write Hook:** An optional `_post_write_hook` can be configured via `args.custom_update_weight_post_write_path` to handle object-store-backed shared filesystems that require explicit steps for cross-host read-after-write consistency `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:64-68]`.
4. **SGLang Reload:** SGLang engines are instructed to reload the checkpoint from disk via their `update_weights_from_disk` HTTP endpoint.

Sources: `[slime/backends/megatron_utils/update_weight/__init__.py:31-34]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:64-68]`

---

## Delta Disk-Based Updates (UpdateWeightFromDiskDelta)

This advanced strategy optimizes disk-based updates by only transferring changed bytes between weight versions. It is designed for large models and cross-cluster/datacenter deployments where full checkpoint transfers are too costly.

### Implementation Detail
1. **Baseline Capture:** The first `update_weights` call captures a CPU snapshot of all parameters from `--hf-checkpoint` as a baseline. This snapshot is used for subsequent diffs `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:119-136]`.
2. **Delta Publishing:** For subsequent updates, the trainer diffs each gathered HF tensor against the snapshot, encodes and compresses the changes, and writes them to a new version directory `weight_v{N:06d}/` under `--update-weight-disk-dir` `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:108-118]`.
3. **Delta Encoding:** Supports `xor` and `overwrite` encodings, compressed via zstandard `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:18]`.
4. **Shared Filesystem Hooks:** Similar to `UpdateWeightFromDisk`, `_post_write_hook` can be used for object-store-backed filesystems `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:64-68]`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-68]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:90-137]`

---

## Key Components Mapping

The following diagram maps the logical weight update concepts to specific code entities in the `slime` codebase.

Title: Weight Update Code Entities
```mermaid
graph TD
    subgraph "TrainingActor"
        Actor["MegatronTrainRayActor"]
        Factory["create_weight_updater"]
    end

    subgraph "UpdateStrategies"
        Colocated["UpdateWeightFromTensor"]
        Distributed["UpdateWeightFromDistributed"]
        DiskFull["UpdateWeightFromDisk"]
        DiskDelta["UpdateWeightFromDiskDelta"]
    end

    subgraph "UtilityLayer"
        AG["all_gather_params_async"]
        NPB["named_params_and_buffers"]
        Conv["convert_to_hf"]
        HFIter["HfWeightIteratorDirect"]
    end

    Actor -->|calls| Factory
    Factory -->|instantiates| Colocated
    Factory -->|instantiates| Distributed
    Factory -->|instantiates| DiskFull
    Factory -->|instantiates| DiskDelta

    Colocated -->|uses| HFIter
    HFIter -->|uses| AG
    HFIter -->|uses| Conv

    Distributed -->|uses| NPB
    Distributed -->|uses| AG
    Distributed -->|uses| Conv

    DiskDelta -->|uses| NPB
    DiskDelta -->|uses| AG
    DiskDelta -->|uses| Conv
```

Sources: `[slime/backends/megatron_utils/update_weight/__init__.py:10-56]`, `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-52]`, `[slime/backends/megatron_utils/update_weight/common.py:71-133]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-68]`

---

## Configuration Reference

The following parameters influence weight update behavior.

| Parameter | Description |
| :--- | :--- |
| `update_weight_buffer_size` | Threshold in bytes before flushing a weight bucket to rollout engines. Used in `pack_param_info_buckets` `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-171]`. |
| `update_weight_mode` | Synchronization strategy: `full` or `delta` `[slime/backends/megatron_utils/update_weight/__init__.py:19-22]`. |
| `update_weight_transport` | Communication carrier: `nccl`, `disk`, or `tensor` (inferred) `[slime/backends/megatron_utils/update_weight/__init__.py:20-46]`. |
| `update_weight_disk_dir` | Shared filesystem directory for disk-based updates (full or delta) `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:54]`. |
| `update_weight_delta_encoding` | On-disk delta encoding: `xor` (default) or `overwrite` `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:56]`. |
| `update_weight_delta_checksum` | Per-tensor integrity checksum algorithm `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:57]`. |
| `custom_update_weight_post_write_path` | Path to a custom hook function executed after writing weights to disk `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:64-67]`. |
| `update_weight_metrics` | Dictionary tracking timing and throughput of weight updates, cleared via `pop_metrics` `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:52-57]`. |

Sources: `[slime/backends/megatron_utils/update_weight/__init__.py:10-56]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:52-57]`, `[slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:145-171]`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:54-67]`

---

# Page: Colocated Mode Updates (UpdateWeightFromTensor)

# Colocated Mode Updates (UpdateWeightFromTensor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/hf_checkpoint_saver.py](slime/backends/megatron_utils/hf_checkpoint_saver.py)
- [slime/backends/megatron_utils/update_weight/common.py](slime/backends/megatron_utils/update_weight/common.py)
- [slime/backends/megatron_utils/update_weight/expert_routing.py](slime/backends/megatron_utils/update_weight/expert_routing.py)
- [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py](slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py](slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py](slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)
- [tests/test_empty_colocated_weight_bucket.py](tests/test_empty_colocated_weight_bucket.py)
- [tests/test_expert_routing.py](tests/test_expert_routing.py)
- [tests/utils/test_hf_checkpoint_saver.py](tests/utils/test_hf_checkpoint_saver.py)

</details>



## Purpose and Scope

This document details the tensor-based weight update mechanism utilized when training and rollout processes share the same physical GPU resources (**colocated mode**). The `UpdateWeightFromTensor` class manages parameter synchronization by transferring weights through the Ray object store and specialized inter-process communication (IPC) primitives, enabling efficient memory-sharing between the Megatron training backend and SGLang inference engines [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]().

For weight updates in distributed separate GPU pools, refer to [7.3 Distributed Mode Updates (UpdateWeightFromDistributed)](). For the broader weight synchronization architecture, see [7.1 Weight Update Architecture]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]()

## Colocated Mode Overview

**Colocated mode** refers to a deployment configuration where Megatron training actors and SGLang rollout engines occupy the same physical nodes and GPUs to maximize hardware utilization during reinforcement learning training loops [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:121-127](). When the `--colocate` flag is active, memory management coordinates offloading between training and inference phases.

### Key Characteristics

| Aspect | Colocated Mode (`UpdateWeightFromTensor`) | Distributed Mode (`UpdateWeightFromDistributed`) |
|--------|----------------------------------------|-----------------------------------------------|
| **GPU Allocation** | Shared GPUs on training and rollout actors | Disjoint GPU pools across nodes |
| **Weight Transfer** | Ray Object Store + Gloo IPC gather [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-56]() | NCCL collective broadcast groups [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-29]() |
| **Data Flow** | load(dict→GPU) → broadcast PP/EP → gather TP → convert HF → Ray IPC send [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-57]() | GPU NCCL broadcast to remote engine ranks [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-29]() |
| **Latency Profile** | Low latency via local Ray object store and IPC buffers | Higher network latency across remote nodes |

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]()

## UpdateWeightFromTensor Architecture

The `UpdateWeightFromTensor` class coordinates weight extraction from Megatron, Shard/TP/PP/EP transformations, HuggingFace (HF) format conversion, and dispatch to SGLang rollout engines [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58](). It instantiates `HfWeightIteratorDirect` for parameter iteration and layout conversion [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:82-84]().

### Data Flow and Code Entities

The following diagram bridges natural language concepts to concrete code symbols across the weight update pipeline.

Title: "Code Entity Space Mapping: UpdateWeightFromTensor Pipeline"

```mermaid
graph TB
    subgraph "slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py"
        A["UpdateWeightFromTensor.__init__"] --> B["HfWeightIteratorDirect"]
        B --> C["_build_flattened_tensor_data"]
        C --> D["FlattenedTensorBucket"]
    end

    subgraph "slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py"
        E["UpdateWeightFromDistributed.update_weights"] --> F["should_flush_cache"]
    end

    subgraph "RayAndGloo["Ray & Gloo IPC Layer"]"
        C -- "ray.put" --> G["RayObjectStore"]
        C -- "dist.gather_object" --> H["_ipc_gather_group"]
    end

    subgraph "slime/backends/sglang_utils/sglang_engine.py"
        I["SGLangEngine"] --> J["update_weights_from_tensor"]
        J --> G
    end
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-94](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-121]()

### Initialization and Connection

During `connect_rollout_engines`, the system inspects `engine_gpu_counts` and `engine_gpu_offsets` to distinguish between colocated engines (whose GPU ranges fall within the local actor GPU allocation) and distributed engines [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:97-128]().

For colocated engines, Gloo gather groups (`_ipc_gather_group`) are established to collect tensor shards across ranks before serialization [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:161-168]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:97-128](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:161-168]()

## Weight Update Implementation

The update execution follows a controlled sequence coordinated by `update_weights` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-144]().

### Step 1: Preparation and Flushing
Rank 0 issues RPC commands to `pause_generation` across all rollout engines and evaluates `should_flush_cache` to determine if KV caches should be cleared [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:107-121](). For quantized models (e.g. `compressed-tensors`), `post_process_weights` restores weight layouts prior to loading [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:122-128]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-128]()

### Step 2: Iterative Chunking and Conversion
Weights are processed in chunks to bound peak host and device memory usage via `HfWeightIteratorDirect` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:82-84](). Tensors are gathered across TP/PP/EP dimensions, converted to HuggingFace format using `convert_to_hf`, and packed into parameter info buckets [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-69]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:82-84](), [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:28-69]()

### Step 3: Parameter Transmission and Ray IPC

To avoid race conditions where SGLang consumes buffers before CUDA copies complete, `_build_flattened_tensor_data` instantiates a fresh `FlattenedTensorBucket` for each chunk [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-49]().

Title: "Sequence: Colocated IPC Update Execution"

```mermaid
sequenceDiagram
    participant TrainRank as "TrainingRank"
    participant Gloo as "_ipc_gather_group"
    participant RayStore as "RayObjectStore"
    participant Engine as "SGLangEngine"

    TrainRank->>TrainRank: "_build_flattened_tensor_data"
    TrainRank->>Gloo: "dist.gather_object"
    Gloo->>RayStore: "ray.put(flattened_tensor_data)"
    RayStore-->>TrainRank: "ObjectRef"
    TrainRank->>Engine: "update_weights_from_tensor.remote(ObjectRef)"
    Engine->>RayStore: "ray.get(ObjectRef)"
    Engine->>Engine: "Load weights into model"
```

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-49](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]()

### Step 4: Cleanup
Following transmission, `accelerator.ipc_collect()` releases CUDA IPC cache entries to reclaim GPU memory [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:221]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:221]()

## Expert Routing (MoE Optimization)

For Mixture-of-Experts (MoE) models, `UpdateWeightFromTensor` integrates `configure_expert_routing` to streamline expert parameter transfers [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:21](). When `pp_size == 1` and `ep_size > 1`, specialized transfer plans route expert shards directly from owner ranks to target SGLang ranks without redundant global all-gathers [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:178-201]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:21](), [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:178-201]()

## Comparison: Colocated vs. Distributed Updates

`UpdateWeightFromTensor` seamlessly handles hybrid topologies combining colocated and distributed rollout engines [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:128-134]().

| Feature | Colocated Mode (`UpdateWeightFromTensor`) | Distributed Mode (`UpdateWeightFromDistributed`) |
| :--- | :--- | :--- |
| **Condition** | `gpu_offset + gpu_count <= total_actor_gpus` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:124-127]() | `gpu_offset + gpu_count > total_actor_gpus` [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:128-134]() |
| **Mechanism** | `ray.put()` + Gloo Gather [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]() | NCCL Broadcast via `slime-pp_{pp_rank}` groups [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]() |
| **Source Rank** | Engine-local rank 0 (`_ipc_gather_src`) [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:166-168]() | Pipeline parallel source rank (DP=TP=0) [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:77-80]() |

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:121-152](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:77-80]()

---

# Page: Distributed Mode Updates (UpdateWeightFromDistributed)

# Distributed Mode Updates (UpdateWeightFromDistributed)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/delta-weight-sync.md](docs/en/advanced/delta-weight-sync.md)
- [docs/zh/advanced/delta-weight-sync.md](docs/zh/advanced/delta-weight-sync.md)
- [examples/delta_weight_sync/README.md](examples/delta_weight_sync/README.md)
- [slime/backends/megatron_utils/hf_checkpoint_saver.py](slime/backends/megatron_utils/hf_checkpoint_saver.py)
- [slime/backends/megatron_utils/update_weight/common.py](slime/backends/megatron_utils/update_weight/common.py)
- [slime/backends/megatron_utils/update_weight/expert_routing.py](slime/backends/megatron_utils/update_weight/expert_routing.py)
- [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py](slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py](slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py](slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py)
- [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py](slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py)
- [tests/test_empty_colocated_weight_bucket.py](tests/test_empty_colocated_weight_bucket.py)
- [tests/test_expert_routing.py](tests/test_expert_routing.py)
- [tests/utils/test_hf_checkpoint_saver.py](tests/utils/test_hf_checkpoint_saver.py)

</details>



## Purpose and Scope

This page documents the `UpdateWeightFromDistributed` class [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]() and its disk and delta-sync variants (`UpdateWeightFromDisk` [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:17-19](), `UpdateWeightFromDiskDelta` [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()), which handle weight synchronization from Megatron training actors to SGLang rollout engines when operating in **distributed mode** (non-colocated deployment). In this configuration, training and rollout use separate GPU pools, requiring NCCL-based inter-process communication or filesystem-backed transports to propagate updated model weights across Ray actor groups [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-30](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:17-19](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]()

---

## Architecture and Data Flow

In distributed mode, the system establishes NCCL process groups or utilizes shared filesystem mounts that bridge the training and rollout GPU pools. The update process follows a structured pipeline:

1. **Gather**: Tensor Parallel (TP) shards are gathered into full tensors via `all_gather_params_async` [slime/backends/megatron_utils/update_weight/common.py:71-79]().
2. **Convert**: Megatron-formatted tensors are converted to HuggingFace (HF) format via `convert_to_hf` [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:53-70]().
3. **Transport/Broadcast**: The converted HF weights are transferred either via NCCL broadcast buckets (`_update_bucket_weights_from_distributed`) [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:154]() or written to disk as full checkpoints or delta packages [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:119-136]().

### Diagram: Natural Language to Code Entity Mapping: Distributed Update Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL1["Model Parameters Getter"]
        NL2["TP All-Gather & HF Mapping"]
        NL3["NCCL Broadcast Transport"]
        NL4["Rollout Engine Reload"]
    end
    subgraph CodeEntitySpace
        CE1["UpdateWeightFromDistributed"]
        CE2["convert_to_hf"]
        CE3["_update_bucket_weights_from_distributed"]
        CE4["post_process_weights"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-155]()

---

## Implementation Details

### Engine Connection and Group Management
The `connect_rollout_engines` method identifies Pipeline Parallel (PP) source ranks where data parallel and tensor parallel indices equal zero (`DP=TP=0`). Only these ranks participate in NCCL groups (e.g., `slime-pp_{pp_rank}`) created to communicate with SGLang engines [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:59-95](). This design prevents redundant broadcasts from every rank in a Data Parallel (DP) group.

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:59-95]()

### Quantization Post-Processing
If `quantization_config` specifies methods such as `compressed-tensors`, the system executes a coordinated lifecycle during `update_weights` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-143]():
1. **Pre-Update**: Rollout engines restore base weights via `post_process_weights(restore_weights_before_load=True)` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:123-128]().
2. **Post-Update**: Rollout engines trigger quantization routines after weights are loaded into memory via `post_process_weights(post_process_quantization=True)` [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:136-141]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:103-143]()

---

## Disk-Based and Delta Sync Variations

Slime supports filesystem-backed updates when direct NCCL connectivity between training and rollout actor pools is impractical (e.g., cross-cluster or cross-datacenter topologies).

### Disk-Based Sync (`UpdateWeightFromDisk`)
`UpdateWeightFromDisk` performs a full-weight synchronization through a shared filesystem [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:17-19](). Training ranks save the model as a canonical HuggingFace checkpoint directory under `update_weight_disk_dir` using `save_hf_model_to_path` [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:67-84](). SGLang engines then reload these files via their disk endpoint [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:17-19]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_disk.py:17-91]()

### Delta Sync (`UpdateWeightFromDiskDelta`)
`UpdateWeightFromDiskDelta` inherits from `UpdateWeightFromDistributed` and optimizes disk-based updates by transmitting only changed bytes (deltas) between synchronization steps [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-42]().

1. **Seed and Snapshot**: On the first sync, a CPU snapshot of parameters is captured from `--hf-checkpoint`, establishing the baseline [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:119-136]().
2. **Publish**: Subsequent updates diff gathered tensors against the CPU snapshot, compress them with zstd (level 1), and write canonical safetensors (`model-NNNNN.safetensors`) along with index metadata to `delta_dir` [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:138-152](), [docs/en/advanced/delta-weight-sync.md:33-48]().
3. **Encodings and Integrity**: Supports `--update-weight-delta-encoding` (`xor` or `overwrite`) and `--update-weight-delta-checksum` (`xxh3-128`, `blake3`, or `adler32`) to guarantee tensor-level integrity during apply [docs/en/advanced/delta-weight-sync.md:67-92]().
4. **Visibility Hooks**: Object-store-backed volumes can integrate custom hooks via `--custom-update-weight-post-write-path` (trainer side) and `--sglang-custom-pull-weights-pre-read-hook` (engine side) [docs/en/advanced/delta-weight-sync.md:93-104]().

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-152](), [docs/en/advanced/delta-weight-sync.md:1-104]()

---

## Comparison: Distributed vs Disk/Delta Logic

### Diagram: Code Entity Space: Update Strategy Selection

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_Init["Initialization Check"]
        NL_Check["Transport Configuration"]
        NL_Path["Path Selection"]
    end
    subgraph CodeEntitySpace
        CE_Init["UpdateWeightFromTensor.__init__"]
        CE_Conn["UpdateWeightFromTensor.connect_rollout_engines"]
        CE_Cond{"use_distribute?"}
        CE_Dist["UpdateWeightFromDistributed"]
        CE_Disk["UpdateWeightFromDiskDelta"]
    end
    NL_Init --> CE_Init
    NL_Check --> CE_Conn
    CE_Conn --> CE_Cond
    CE_Cond -- "True (Distributed)" --> CE_Dist
    CE_Cond -- "False (Colocated/Disk)" --> CE_Disk
```
Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-132]()

| Feature | `UpdateWeightFromDistributed` | `UpdateWeightFromDiskDelta` |
| :--- | :--- | :--- |
| **Primary Transport** | NCCL Broadcast (GPU-to-GPU) | Shared Filesystem (Disk) |
| **Source Ranks** | PP Source (`DP=TP=0`) | PP Source / Rank 0 |
| **Payload Size** | Full Model Weights | Compressed Parameter Deltas (Zstd) |
| **Integrity Checks** | NCCL Error Propagation | Checksum (`xxh3-128`, `blake3`, `adler32`) |

Sources: [slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-100](), [slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:33-152](), [docs/en/advanced/delta-weight-sync.md:1-104]()

---

# Page: SGLang Weight Management API

# SGLang Weight Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang-pull_weights.patch](docker/patch/latest/sglang-pull_weights.patch)
- [docker/patch/latest/sglang-release_hicache.patch](docker/patch/latest/sglang-release_hicache.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/patch/v0.5.15.post1/sglang-pull_weights.patch](docker/patch/v0.5.15.post1/sglang-pull_weights.patch)
- [docker/patch/v0.5.15.post1/sglang-release_hicache.patch](docker/patch/v0.5.15.post1/sglang-release_hicache.patch)
- [docker/patch/v0.5.15.post1/sglang.patch](docker/patch/v0.5.15.post1/sglang.patch)
- [docker/version.txt](docker/version.txt)
- [tests/test_disk_delta_checkpoint_index.py](tests/test_disk_delta_checkpoint_index.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of the SGLang HTTP endpoints and internal code mechanisms for managing model weights, post-processing, quantization, and GPU memory occupation within the slime framework. It covers the APIs facilitating:

- Weight updates via tensor IPC or distributed NCCL broadcasts
- Post-processing operations including quantization restoration and re-quantization
- Memory occupation release and resumption for colocated training and inference (including HiCache integration and disaggregation queue cleanup)
- Checkpoint pulling (`/pull_weights`) for external rollout fleets

These APIs are crucial for seamless weight synchronization between Megatron training processes and SGLang rollout/inference engines. The implementation relies heavily on patches applied to SGLang `docker/patch/latest/sglang-release_hicache.patch` [1-149]() and `docker/patch/latest/sglang-pull_weights.patch` [1-156]().

Sources: `docker/patch/latest/sglang-release_hicache.patch` [1-149](), `docker/patch/latest/sglang-pull_weights.patch` [1-156]()

---

## API Overview

### Weight Management HTTP Endpoints

SGLang exposes multiple HTTP endpoints for weight management with authorization control (`AuthLevel.ADMIN_OPTIONAL`). The key endpoints implemented in SGLang's entrypoint and scheduler components include:

| Endpoint | Request / Response Types | Description |
| :--- | :--- | :--- |
| `/update_weights_from_tensor` | `UpdateWeightsFromTensorReqInput` / `UpdateWeightsFromTensorReqOutput` | Handles colocated mode weight updates using Ray IPC and flattened tensor buckets |
| `/update_weights_from_ipc` | `UpdateWeightsFromIPCReqInput` / `UpdateWeightsFromIPCReqOutput` | IPC-based weight synchronization across processes |
| `/post_process_weights` | `PostProcessWeightsReqInput` / `PostProcessWeightsReqOutput` | Triggers weight post-processing such as quantization restoration and re-quantization |
| `/release_memory_occupation` | `ReleaseMemoryOccupationReqInput` / `ReleaseMemoryOccupationReqOutput` | Releases GPU memory occupation by clearing KV cache, weights buffers, and disaggregation queues |
| `/resume_memory_occupation` | `ResumeMemoryOccupationReqInput` / `ResumeMemoryOccupationReqOutput` | Resumes GPU memory occupation by re-registering buffers and reloading static state |
| `/pull_weights` | `PullWeightsReqInput` / `PullWeightsReqOutput` | Pulls published weight deltas into the host-local checkpoint directory |

These endpoints are registered within SGLang HTTP server adapters and dispatched through scheduler components like `SchedulerWeightUpdaterManager` (`python/sglang/srt/managers/scheduler_components/weight_updater.py`) [1-460]().

Sources: `docker/patch/latest/sglang-pull_weights.patch` [1-156](), `docker/patch/latest/sglang-release_hicache.patch` [1-149]()

### Code Entity Mapping: Weight Management Architecture

The following diagram bridges natural language weight management concepts to concrete code classes and HTTP handlers in the codebase.

#### Diagram: Natural Language to Code Entity Space: Weight Sync Endpoints & Handlers
```mermaid
graph TB
    subgraph "HTTP_Endpoints_Space"
        EP_Pull[""/pull_weights""]
        EP_Post[""/post_process_weights""]
        EP_Tensor[""/update_weights_from_tensor""]
        EP_Mem[""/release_memory_occupation""]
    end

    subgraph "Scheduler_Weight_Updater_Space"
        SWUM["SchedulerWeightUpdaterManager"]
        FN_Pull["SchedulerWeightUpdaterManager.pull_weights"]
        FN_Mem["SchedulerWeightUpdaterManager.release_memory_occupation"]
    end

    subgraph "Execution_Backend_Space"
        LC["local_checkpoint.pull"]
        FTB["FlattenedTensorBucket"]
        MS["memory_saver_adapter"]
    end

    EP_Pull --> FN_Pull
    FN_Pull --> LC

    EP_Tensor --> SWUM
    SWUM --> FTB

    EP_Mem --> FN_Mem
    FN_Mem --> MS
```
Sources: `docker/patch/latest/sglang-pull_weights.patch` [1-156](), `docker/patch/latest/sglang-release_hicache.patch` [1-149]()

---

## Memory Occupation Control and Disaggregation Integration

To support large-scale models within colocated training/inference pipelines and prefill-decode disaggregation settings, SGLang rollout engines support releasing and resuming GPU/host memory occupation.

### Release and Resume Mechanisms

- The `release_memory_occupation` method in `SchedulerWeightUpdaterManager` (`python/sglang/srt/managers/scheduler_components/weight_updater.py`) handles releasing memory for KV cache, weights, and CUDA graphs `docker/patch/latest/sglang-release_hicache.patch` [37-81](). It also integrates with HiCache to release host memory occupation if `release_hicache` is enabled `docker/patch/latest/sglang-release_hicache.patch` [61-66]().
- `resume_memory_occupation` reverses these operations, resuming memory for CUDA graphs, weights, and KV cache, and also resuming HiCache host memory if enabled `docker/patch/latest/sglang-release_hicache.patch` [82-120]().
- Colocated memory managers coordinate with SGLang schedulers and memory saver adapters to free up GPU allocations during the training phase.

#### Diagram: Natural Language to Code Entity Space: Memory Occupation & Queue Release Flow
```mermaid
graph TB
    subgraph "API_Layer"
        ReqMem["ReleaseMemoryOccupationReqInput"]
    end

    subgraph "Scheduler_Component"
        SWUM_Rel["SchedulerWeightUpdaterManager.release_memory_occupation"]
        SWUM_Res["SchedulerWeightUpdaterManager.resume_memory_occupation"]
    end

    subgraph "Memory_Controllers"
        MSA_Pause["memory_saver_adapter.pause"]
        HiCache_Release["HiMambaRadixCache.release_memory_occupation"]
        HiCache_Resume["HiMambaRadixCache.resume_memory_occupation"]
        MSA_Resume["memory_saver_adapter.resume"]
    end

    ReqMem --> SWUM_Rel
    SWUM_Rel --> MSA_Pause
    SWUM_Rel --> HiCache_Release

    SWUM_Res --> MSA_Resume
    SWUM_Res --> HiCache_Resume
```
Sources: `docker/patch/latest/sglang-release_hicache.patch` [37-120]()

---

## External Fleet Checkpoint Pulling (`/pull_weights`)

For decoupled or external SGLang rollout fleets where direct NCCL groups between the trainer and inference engines are unavailable, weight synchronization relies on disk-based safetensors and the `/pull_weights` HTTP endpoint.

### Request Structure and Execution Flow

- The client issues a request payload defined by `PullWeightsReqInput` containing `local_checkpoint_dir`, `source_dir`, and `target_version` `docker/patch/latest/sglang-pull_weights.patch` [67-76]().
- The server-side handler (`pull_weights` in `python/sglang/srt/entrypoints/http_server.py`) invokes `_global_state.tokenizer_manager.pull_weights` `docker/patch/latest/sglang-pull_weights.patch` [48](), which in turn calls `SchedulerWeightUpdaterManager.pull_weights` `docker/patch/latest/sglang-pull_weights.patch` [104]().
- `SchedulerWeightUpdaterManager.pull_weights` then calls `sglang.srt.weight_sync.local_checkpoint.pull` `docker/patch/latest/sglang-pull_weights.patch` [137-143]() across ranks with appropriate file locking and synchronization.
- Success status and error messages are gathered across the tensor-parallel CPU group (`self.tp_cpu_group`) using distributed primitives `docker/patch/latest/sglang-pull_weights.patch` [149-156]().

#### Diagram: Pull Weights Sequence Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SGLangAPI as "HttpServer"
    participant TokenizerMgr as "TokenizerManager"
    participant SWUM as "SchedulerWeightUpdaterManager"
    participant LocalCheck as "local_checkpoint.pull"

    Client->>SGLangAPI: "POST /pull_weights (PullWeightsReqInput)"
    SGLangAPI->>TokenizerMgr: "pull_weights(obj, request)"
    TokenizerMgr->>SWUM: "pull_weights(recv_req: PullWeightsReqInput)"
    SWUM->>LocalCheck: "pull(local_checkpoint_dir, base_dir, source_dir, target_version)"
    LocalCheck-->>SWUM: "success_or_exception"
    SWUM-->>SWUM: "all_gather_object (tp_cpu_group)"
    SWUM-->>TokenizerMgr: "PullWeightsReqOutput(success, message)"
    TokenizerMgr-->>SGLangAPI: "PullWeightsReqOutput(success, message)"
    SGLangAPI-->>Client: "HTTP_200_or_400"
```
Sources: `docker/patch/latest/sglang-pull_weights.patch` [1-156]()

---

## Summary Table of Key Weight Management API Classes

| Class / Function | Main Role | Relevant Files / Functions |
| :--- | :--- | :--- |
| `SchedulerWeightUpdaterManager` | Orchestrates weight updates, memory occupation, and checkpoint pulling | `docker/patch/latest/sglang-release_hicache.patch` [1-149](), `docker/patch/latest/sglang-pull_weights.patch` [89-135]() |
| `HiMambaRadixCache` / `HiRadixCache` | Manages HiCache memory, including `release_memory_occupation` and `resume_memory_occupation` | `docker/patch/latest/sglang-release_hicache.patch` [96-139]() |
| `FlattenedTensorBucket` | Supports efficient IPC serialization of parameter buckets for tensor updates | `docker/patch/latest/sglang-pull_weights.patch` [1-156]() |
| `SchedulerWeightUpdaterManager.pull_weights` | Core server logic for pulling and validating remote weight deltas via disk | `docker/patch/latest/sglang-pull_weights.patch` [126-157]() |

Sources: `docker/patch/latest/sglang-release_hicache.patch` [1-149](), `docker/patch/latest/sglang-pull_weights.patch` [1-156]()

---

# Page: Megatron-to-HuggingFace Conversion

# Megatron-to-HuggingFace Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/megatron_to_hf/__init__.py](slime/backends/megatron_utils/megatron_to_hf/__init__.py)
- [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py](slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py)
- [slime/backends/megatron_utils/megatron_to_hf/glm4.py](slime/backends/megatron_utils/megatron_to_hf/glm4.py)
- [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py](slime/backends/megatron_utils/megatron_to_hf/glm4moe.py)
- [slime/backends/megatron_utils/megatron_to_hf/llama.py](slime/backends/megatron_utils/megatron_to_hf/llama.py)
- [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py](slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py)
- [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py](slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py)
- [slime/backends/megatron_utils/megatron_to_hf/qwen2.py](slime/backends/megatron_utils/megatron_to_hf/qwen2.py)
- [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py](slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py)

</details>



This page documents the weight conversion system that translates model parameters between Megatron-LM's native distributed format (`torch_dist`) and HuggingFace format (`safetensors`). This conversion is critical for the weight synchronization pipeline, enabling trained Megatron weights to be loaded into SGLang's HuggingFace-based inference engines, as well as for saving checkpoints.

**Scope**: This page covers the conversion pipeline, model bridge architecture, parameter mapping strategies across model families (including DeepSeekV3, GLM-4, Qwen, Llama, and MiMo MTP layers), direct weight iterators, Q-LoRA tensor pairing, and quantization post-processors. For checkpoint format details and management, see [Checkpoint Management and Conversion](2.3). For how converted weights are loaded into SGLang engines, see [SGLang Weight Management API](7.4).

Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:1-16]()

## 1. Conversion Architecture and Weight Iteration

The conversion system coordinates between parallel training layouts (Tensor Parallelism, Pipeline Parallelism, Expert Parallelism) and HuggingFace's unified tensor layout. The subsystem relies on iterator classes and all-gather utilities to reconstruct full parameters before mapping them.

Title: "Natural Language to Code Entity Space: Weight Iteration and Conversion Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DistributedWeightReconstruction["DistributedWeightReconstruction"]
        ParameterBucketing["ParameterBucketing"]
        ModelBridgeConversion["ModelBridgeConversion"]
        SafetensorExport["SafetensorExport"]
    end

    subgraph "CodeEntitySpace"
        HfWeightIteratorDirect["HfWeightIteratorDirect"]
        GetMegatronFullParams["_get_megatron_full_params"]
        AllGatherParamsAsync["all_gather_params_async"]
        ConvertToHf["convert_to_hf"]
        ConvertressoHfCore["_convert_to_hf_core"]
    end

    DistributedWeightReconstruction -.-> HfWeightIteratorDirect
    ParameterBucketing -.-> HfWeightIteratorDirect
    ModelBridgeConversion -.-> ConvertToHf
    SafetensorExport -.-> ConvertToHf

    HfWeightIteratorDirect --> GetMegatronFullParams
    GetMegatronFullParams --> AllGatherParamsAsync
    AllGatherParamsAsync --> ConvertToHf
    ConvertToHf --> ConvertressoHfCore
```
Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-70](), [slime/backends/megatron_utils/update_weight/common.py:59-126]()

The `HfWeightIteratorDirect` class initializes local parameter info buckets and streams converted chunks. Parameters sharded across Tensor Parallel (TP), Pipeline Parallel (PP), or Expert Parallel (EP) groups are gathered into full tensors using `_get_megatron_full_params`. Async all-gather operations (`all_gather_params_async`) maximize communication-computation overlap across distributed ranks.

Sources: [slime/backends/megatron_utils/update_weight/hf_weight_iterator_direct.py:19-143](), [slime/backends/megatron_utils/update_weight/common.py:59-126]()

## 2. Core Conversion Functions and Dispatcher

The core conversion entry point is `convert_to_hf`, which handles MCore live MTP module mapping (`.mtp_model_layer.` to `.transformer_layer.`), cleans up module prefixes, removes vocabulary padding, dispatches to model-specific bridges, and applies quantization [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-30]().

Title: "Conversion System Flow"
```mermaid
graph LR
    InputTensor["InputTensor"] --> RemovePadding["remove_padding"]
    RemovePadding --> ConvertCore["_convert_to_hf_core"]
    ConvertCore --> ModelSpecificBridge["ModelSpecificBridge"]
    ModelSpecificBridge --> QuantizeParams["quantize_params"]
    QuantizeParams --> HuggingFaceTensor["HuggingFaceTensor"]
```
Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-30]()

The `convert_to_hf` function processes parameter names by stripping `module.` prefixes, adjusting padding via `remove_padding`, delegating conversion to `_convert_to_hf_core`, and applying quantization configs via `quantize_params` [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-30]().

The `_convert_to_hf_core` function routes conversion based on string pattern matching against `model_name` [slime/backends/megatron_utils/megatron_to_hf/__init__.py:37-62](). Supported model families include DeepSeekV3, GLM4/GLM4-MoE, Qwen2/Qwen3, Qwen-MoE, Llama, and MiMo [slime/backends/megatron_utils/megatron_to_hf/__init__.py:39-60](). Additionally, for models with Q-LoRA (`args.q_lora_rank`), tensor caching pairs up `q_a_proj` and `kv_a_proj_with_mqa` parameters in `_cached_tensors` [slime/backends/megatron_utils/megatron_to_hf/__init__.py:64-91]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-91]()

## 3. Checkpoint Saving and Safetensor Serialization

To persist Megatron training states as HuggingFace-compatible checkpoints, `save_hf_model_to_path` orchestrates rank-distributed safetensor writing [slime/backends/megatron_utils/hf_checkpoint_saver.py:24-132]().

Title: "Natural Language to Code Entity Space: Checkpoint Saving Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GlobalInitialization["GlobalInitialization"]
        ShardWriterAllocation["ShardWriterAllocation"]
        DistributedSafetensorExport["DistributedSafetensorExport"]
        IndexFinalization["IndexFinalization"]
    end

    subgraph "CodeEntitySpace"
        SaveHfModelToPath["save_hf_model_to_path"]
        SafetensorShardWriter["_SafetensorShardWriter"]
        SaveFile["safetensors.torch.save_file"]
        FinalizeDistributedShards["_finalize_distributed_shards"]
    end

    GlobalInitialization -.-> SaveHfModelToPath
    ShardWriterAllocation -.-> SafetensorShardWriter
    DistributedSafetensorExport -.-> SaveFile
    IndexFinalization -.-> FinalizeDistributedShards

    SaveHfModelToPath --> SafetensorShardWriter
    SafetensorShardWriter --> SaveFile
    SaveHfModelToPath --> FinalizeDistributedShards
```
Sources: [slime/backends/megatron_utils/hf_checkpoint_saver.py:24-177]()

The `_SafetensorShardWriter` class handles individual safetensor file generation, accumulating tensor sizes and creating weight maps (`model.safetensors.index.json`). Multi-node sharding is distributed across writer ranks, and local shards are merged upon completion.

Sources: [slime/backends/megatron_utils/hf_checkpoint_saver.py:24-187]()

## 4. Model-Specific Parameter Mapping

Different model architectures require distinct parameter reshaping and key remapping strategies. The `_convert_to_hf_core` function dispatches to model-specific conversion functions based on the `model_name` [slime/backends/megatron_utils/megatron_to_hf/__init__.py:37-62]().

- **DeepSeekV3**: Managed by `convert_deepseekv3_to_hf`.
    - Embedding layer: `module.module.embedding.word_embeddings.weight` to `model.embed_tokens.weight` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:7-8]().
    - Output layer: `module.module.output_layer.weight` to `lm_head.weight` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:9-10]().
    - Final layernorm: `module.module.decoder.final_layernorm.weight` to `model.norm.weight` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:11-12]().
    - MLA parameters: `linear_q_down_proj` maps to `q_a_proj` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:65-66](), `linear_kv_down_proj` to `kv_a_proj_with_mqa` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:120-121]().
    - Indexer parameter adjustments for `wq_b` and `wk` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:71-79]().
    - Expert weights (`linear_fc1`) are chunked into `gate_proj` and `up_proj` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:30-36]().
    - Shared expert weights are also handled, e.g., `mlp.shared_experts.linear_fc1.weight` to `mlp.shared_experts.gate_proj.weight` and `mlp.shared_experts.up_proj.weight` [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:50-56]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:1-135]()

- **GLM-4 / GLM-4-MoE**: Managed by `convert_glm4_to_hf` and `convert_glm4moe_to_hf`.
    - Fused QKV weights (`linear_qkv`) are split into `q_proj`, `k_proj`, and `v_proj` using `torch.split` based on query groups and head dimensions [slime/backends/megatron_utils/megatron_to_hf/glm4.py:25-36](), [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:65-76]().
    - Router bias and expert correction biases are mapped to `e_score_correction_bias` [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:110-113]().
    - MoE specific mappings for experts and shared experts are present [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:26-61]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/glm4.py:1-75](), [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:1-139]()

- **MiMo (MTP-enabled Qwen2 extension)**: Managed by `convert_mimo_to_hf` and `convert_mimo_mtp_param` [slime/backends/megatron_utils/megatron_to_hf/mimo.py:6-74]().
    - Handles MTP-specific components such as `enorm.weight` (`token_layernorm.weight`), `hnorm.weight` (`hidden_layernorm.weight`), `eh_proj.weight` (`input_proj.weight`, with chunking and reordering), and `final_layernorm.weight` [slime/backends/megatron_utils/megatron_to_hf/mimo.py:39-48]().
    - Reuses `convert_qwen2_to_hf` for transformer layer components within MTP blocks [slime/backends/megatron_utils/megatron_to_hf/mimo.py:55-72]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/mimo.py:1-74]()

- **Qwen3-MoE / Qwen2 / Llama**: Managed by `convert_qwen3moe_to_hf`, `convert_qwen2_to_hf`, and `convert_llama_to_hf`.
    - SwiGLU projection weights in `mlp.linear_fc1` are chunked along dimension 0 into `gate_proj` and `up_proj` [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:92-97](), [slime/backends/megatron_utils/megatron_to_hf/llama.py:37-43](), [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:52-57]().
    - Similar QKV splitting logic as GLM-4 is applied [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:65-76](), [slime/backends/megatron_utils/megatron_to_hf/llama.py:25-36](), [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:25-36]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:1-117](), [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:1-71](), [slime/backends/megatron_utils/megatron_to_hf/llama.py:1-53]()

## 5. Quantization and Post-Processing

Post-processing utilities modify converted parameters for inference engines supporting low-precision quantization. The `quantize_params` function acts as a dispatcher for different quantization methods [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:6-22]().

- **FP8 Quantization**: Managed by `quantize_params_fp8` [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:10-13](), supporting blockwise quantization via `blockwise_cast_to_fp8_triton` or `quant_weight_ue8m0` with Blackwell-specific UE8M0 scale transformations (`transform_scale_ue8m0`) [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:10-149](). It identifies specific weight patterns (e.g., `self_attention.linear_proj.weight`, `mlp.linear_fc1.weight`, MLA proj, and indexer weights) for quantization [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:82-100](). The `_quantize_param` helper function performs the actual FP8 conversion, calculating scales and clamping values [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:119-149]().
- **Compressed Tensors (INT4)**: Handled by `quantize_params_compressed_tensors` [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:15-19](), which packs low-bit integer weights (`qweight`, `qzeros`, `scales`) for efficient loading.
- **Vocabulary Padding Removal**: `remove_padding` trims padded vocabulary rows added by Megatron for hardware alignment, ensuring exact dimensionality matching with HuggingFace config files [slime/backends/megatron_utils/megatron_to_hf/__init__.py:26]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:1-22](), [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:1-149]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)

</details>



## Purpose and Scope

The Data Pipeline encompasses all data loading, processing, and batch construction mechanisms throughout slime's training workflow. This includes dataset loading from files, sample creation and lifecycle management, multimodal data processing, chat template application, and the conversion of samples into packed sequences for both rollout generation and training.

This is a high-level overview of the data flow. For deep technical details, refer to the following child pages:
- [Dataset Loading and Schema](#8.1) — Document JSONL/Parquet loading, input-key/label-key mapping, and dataset filtering.
- [Multimodal Data Processing](#8.2) — Explain `process_vision_info`, image/video tensor processing, and multimodal-keys configuration.
- [Chat Templates and Tokenization](#8.3) — Cover `apply-chat-template`, message formatting, and tokenizer integration.
- [Sample and RolloutBatch Data Structures](#8.4) — Define `Sample` and `RolloutBatch` types, field descriptions, and usage in training/rollout.
- [Data Source and Buffer Management](#8.5) — Explain `DataSource` interface, buffer operations, partial rollout support, and sample recycling; also covers the external rollout buffer server plugin (`slime_plugins/rollout_buffer`) for decoupled data generation.

---

## Dataset Loading and File Formats

The `read_file` function [slime/utils/data.py:24-75]() provides unified loading of prompt data from JSONL and Parquet files. It abstracts the underlying file formats and provides a consistent interface for the rest of the pipeline, supporting generalized row slicing [slime/utils/data.py:77-84]() and length filtering to exclude sequences exceeding maximum token thresholds [slime/utils/data.py:87-140]().

For details, see [Dataset Loading and Schema](#8.1).

Sources: [slime/utils/data.py:24-140]()

---

## Sample Data Structure

The `Sample` dataclass [slime/utils/types.py:94-182]() is the central unit of data in slime. It tracks a prompt through its entire lifecycle: from initial loading to generation, reward assignment, and finally gradient computation. It includes metadata for advanced RL features like speculative decoding (`SpecInfo` [slime/utils/types.py:154]()) and log probability collection.

Title: "SampleLifecycleSystemToCodeMapping"
```mermaid
graph LR
    subgraph Natural_Language_Space
        PromptText[""Prompt Text""] --> S_PROMPT[""Sample.prompt""]
        ModelResponse[""Model Response""] --> S_RESP[""Sample.response""]
        RewardValue[""Human/Model Reward""] --> S_REWARD[""Sample.reward""]
    end

    subgraph Code_Entity_Space
        S_OBJ[""Sample slime/utils/types.py:94""]
        S_PROMPT
        S_TOKENS[""Sample.tokens slime/utils/types.py:109""]
        S_RESP
        S_REWARD
        S_STATUS[""Sample.status slime/utils/types.py:140""]
        S_TOPP[""rollout_top_p_token_ids slime/utils/types.py:124""]
    end

    S_PROMPT --> S_TOKENS
    S_TOKENS --> S_RESP
    S_STATUS --> S_OBJ
    S_RESP --> S_TOPP
```

For details, see [Sample and RolloutBatch Data Structures](#8.4).

Sources: [slime/utils/types.py:94-182]()

---

## Multimodal Data Processing

Slime supports vision-language models (VLM) by processing images and videos into tensors. The `_build_messages` function [slime/utils/data.py:142-175]() handles the extraction of visual inputs and placeholder identification, integrating with specialized utilities like `process_vision_info` [slime/utils/processing_utils.py:133-152]() for extracting visual data across multimodal configurations.

For details, see [Multimodal Data Processing](#8.2).

Sources: [slime/utils/data.py:87-175](), [slime/utils/processing_utils.py:133-152]()

---

## Chat Templates and Tokenization

To ensure compatibility between training and inference, slime integrates with standard HuggingFace tokenizers and processors via `load_tokenizer` [slime/utils/processing_utils.py:18-19]() and `load_processor` [slime/utils/processing_utils.py:85-97](). Message formatting converts flat text into conversation lists, while incremental appending and top-p replay handle log probabilities and rollout metadata [slime/utils/types.py:13-196]().

For details, see [Chat Templates and Tokenization](#8.3).

Sources: [slime/utils/data.py:142-175](), [slime/utils/processing_utils.py:18-97](), [slime/utils/types.py:13-196]()

---

## Data Source and Buffer Management

The data pipeline manages the flow of prompts and generated samples through specialized actors and buffers, such as `DataSource` [slime/rollout/data_source.py:17-48](), `RolloutDataSource` [slime/rollout/data_source.py:50-166](), and `RolloutDataSourceWithBuffer` [slime/rollout/data_source.py:168-191](). Background workers maintain asynchronous prompt generation pipelines [slime/rollout/fully_async_rollout.py:82-100]().

For details, see [Data Source and Buffer Management](#8.5).

Sources: [slime/rollout/data_source.py:17-191](), [slime/rollout/fully_async_rollout.py:82-100]()

---

## Data Flow: From File to Training Batch

The following diagram bridges the high-level data flow with specific code entities responsible for each stage.

Title: "DataPipelineFlowMapping"
```mermaid
graph TB
    subgraph Natural_Language_Space
        NL_Prompt[""Raw Prompt Text""] --> NL_Filtered[""Filtered Prompt Dataset""]
    end

    subgraph Code_Entity_Space
        D_LOAD["read_file slime/utils/data.py:24"]
        D_PROC["_build_messages slime/utils/data.py:142"]
        D_FILT["filter_long_prompt slime/utils/data.py:87"]
        S_TYPE["Sample slime/utils/types.py:94"]
        S_APPEND["append_response_tokens slime/utils/types.py:196"]
        DS_CLASS["RolloutDataSource slime/rollout/data_source.py:50"]
    end

    NL_Prompt --> D_LOAD
    D_LOAD --> D_PROC
    D_PROC --> D_FILT
    D_FILT --> DS_CLASS
    DS_CLASS --> S_TYPE
    S_TYPE --> S_APPEND
```

Sources: [slime/utils/data.py:24-142](), [slime/utils/types.py:13-196](), [slime/rollout/data_source.py:50-166]()

---

# Page: Dataset Loading and Schema

# Dataset Loading and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)

</details>



## Purpose and Scope

This page documents how `slime` loads training and evaluation datasets from disk via `read_file`, maps raw input and label keys to internal data structures through `_build_messages`, applies preprocessing filters such as sequence length truncation via `filter_long_prompt`, and manages rollout data fetching through `RolloutDataSource` and `RolloutDataSourceWithBuffer`. For multimodal data processing specifics, see [8.2](). For chat template application and tokenization, see [8.3](). For sample structures, see [8.4](). For the broader data source and buffer management layer, see [8.5]().

Sources: [slime/utils/data.py:1-175]()

---

## Overview

The dataset loading subsystem in `slime` transforms raw disk datasets (stored in JSONL or Parquet format) into structured `Sample` objects consumed during rollout and training. Key responsibilities include:

- **File Format Support**: Streaming and batch-reading JSONL and Parquet files with generalized path slicing via `read_file` [slime/utils/data.py:24-76]().
- **Schema Mapping**: Extracting prompts, labels, metadata, and multimodal inputs from JSON records using configurable keys via `_build_messages` [slime/utils/data.py:142-175]().
- **Length Filtering**: Removing prompts exceeding maximum token length limits via `filter_long_prompt` [slime/utils/data.py:87-140]().
- **Runtime Data Provisioning**: Managing epoch rotation, sample indexing, and buffering via `RolloutDataSource` and `RolloutDataSourceWithBuffer`.

Sources: [slime/utils/data.py:1-175]()

---

## Supported File Formats

### JSONL Format

The primary dataset format is JSONL (JSON Lines), where each line contains a single JSON object. The `read_file` function handles opening and parsing these lines line-by-line, incorporating robust error handling for malformed JSON records [slime/utils/data.py:31-46]().

- Encoding defaults to `utf-8` [slime/utils/data.py:34]().
- Malformed lines are caught, logged with their line number, and skipped to ensure fault-tolerant loading [slime/utils/data.py:41-43]().

Sources: [slime/utils/data.py:31-46]()

### Parquet Format

Parquet files are supported via `pyarrow`. The file format is detected via the `.parquet` extension, and `pf.iter_batches()` is used to yield records efficiently [slime/utils/data.py:47-58](). If `pyarrow` is not installed, an `ImportError` is raised [slime/utils/data.py:48-50]().

Sources: [slime/utils/data.py:47-58]()

### Generalized Path Syntax

Both JSONL and Parquet file paths support slice notation to load subsets of data directly from disk. The `_parse_generalized_path` function parses slice ranges using regular expressions on the `@` symbol [slime/utils/data.py:77-85](). This syntax supports both positive and negative slicing bounds.

```bash
# Example configuration usage with row slicing
--prompt-data "/path/to/data.jsonl@[100:200]"
```

For negative indices (e.g., `@[-100:]` representing the last $N$ rows), the reader materializes the dataset to resolve negative bounds [slime/utils/data.py:65-70](). For non-negative slice ranges, it uses `itertools.islice` for streaming performance [slime/utils/data.py:72]().

Sources: [slime/utils/data.py:24-85]()

---

## Schema Mapping System

The schema mapping subsystem extracts structured data fields from raw JSON records and constructs standardized `Sample` objects.

Title: "Schema Mapping Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        JSON["JSONRecord"]
        KEYS["ConfigKeys"]
    end

    subgraph "CodeEntitySpace"
        BUILD["_build_messages"]
        TEMPLATE["apply_chat_template"]
        SAMPLE["Sample"]
        V_INFO["process_vision_info"]
    end

    JSON --> BUILD
    KEYS --> BUILD
    BUILD --> TEMPLATE
    TEMPLATE --> SAMPLE
    BUILD -.multimodal.-> V_INFO
    V_INFO --> SAMPLE
```
Sources: [slime/utils/data.py:142-175]()

### Prompt Construction Logic

The `_build_messages` function processes different prompt structures and multimodal references [slime/utils/data.py:142-175]():

1. **String Prompts**: If `as_conversation` is disabled, raw string prompts are returned directly [slime/utils/data.py:147-148](). If enabled, they are wrapped into conversation message dictionaries: `[{"role": "user", "content": prompt}]` [slime/utils/data.py:149-151]().
2. **Multimodal Placeholders**: When `multimodal_keys` are specified, text is split by placeholder tokens and mapped to structured content blocks using `MultimodalTypes` [slime/utils/data.py:152-175]().

Sources: [slime/utils/data.py:142-175]()

---

## Dataset Class and RolloutDataSource Architecture

The `Dataset` class encapsulates file ingestion, schema extraction, length filtering, and epoch shuffling. At runtime, `RolloutDataSource` wraps `Dataset` to manage batch fetching and checkpoint state persistence (`save` / `load`), while `RolloutDataSourceWithBuffer` adds buffer-based sample recycling.

Title: "Dataset Class Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RAW["RawDiskFiles"]
        BUFFER["ReplayBuffer"]
    end

    subgraph "CodeEntitySpace"
        INIT["Dataset.__init__"]
        READ["read_file"]
        BM["_build_messages"]
        FL["filter_long_prompt"]
        RDS["RolloutDataSource"]
        RDSW["RolloutDataSourceWithBuffer"]
        GETS["get_samples"]
    end

    RAW --> READ
    INIT --> READ
    READ --> BM
    BM --> FL
    FL --> RDS
    RDS --> RDSW
    BUFFER --> RDSW
    RDSW --> GETS
```
Sources: [slime/utils/data.py:87-140]()

---

## Length Filtering

Length filtering prevents out-of-memory (OOM) errors and execution hangs during rollout by pruning prompts that exceed `max_length`.

### Filtering Logic

The `filter_long_prompt` function handles text-only and multimodal samples separately [slime/utils/data.py:87-140]():
- **Text-Only Prompts**: Uses the tokenizer in batch mode to encode prompt strings and filters out samples where `len(input_ids) > max_length` [slime/utils/data.py:107-112]().
- **Multimodal Prompts**: Isolates multimodal samples, invokes `process_vision_info` (from `slime.utils.processing_utils`) and the visual processor to determine token counts, and preserves dataset ordering after filtering [slime/utils/data.py:97-127](). Order preservation is critical because `Dataset.samples` is consumed in the order returned by this function, and grouping survivors by modality would alter the training sequence.

Sources: [slime/utils/data.py:87-140]()

---

## Code Reference Summary

### Key Files

| File Path | Description |
|-----------|-------------|
| `slime/utils/data.py` | Core `Dataset` class, file reader (`read_file`), and schema mapping utilities. [slime/utils/data.py:1-175]() |
| `slime/rollout/data_source.py` | `DataSource`, `RolloutDataSource`, and `RolloutDataSourceWithBuffer` implementations. []() |
| `slime/utils/types.py` | Definition of the `Sample` data structure and multimodal types. []() |
| `slime/utils/processing_utils.py` | Multimodal processor integration and vision info extraction. []() |
| `tests/test_read_file_slicing.py` | Unit tests for generalized dataset path slicing syntax. []() |
| `tests/test_filter_long_prompt.py` | Unit tests for `filter_long_prompt` ensuring order preservation. []() |

### Key Functions and Classes

| Name | Location | Description |
|------|----------|-------------|
| `read_file` | [slime/utils/data.py:24-76]() | Streams JSONL and Parquet files with row slice parsing. |
| `_parse_generalized_path` | [slime/utils/data.py:77-85]() | Parses `@[start:end]` generalized file paths into Python slices. |
| `_build_messages` | [slime/utils/data.py:142-175]() | Maps raw record fields into conversation and multimodal schemas. |
| `filter_long_prompt` | [slime/utils/data.py:87-140]() | Filters out prompts exceeding `max_length` token thresholds. |
| `Dataset` | []() | Core dataset container managing samples, indexing, and shuffling. |
| `RolloutDataSource` | []() | Runtime provider managing prompt iteration, batching, and state persistence. |
| `RolloutDataSourceWithBuffer` | []() | Extends rollout data source with sample replay buffering. |

Sources: [slime/utils/data.py:1-175]()

---

# Page: Multimodal Data Processing

# Multimodal Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/geo3k_vlm_multi_turn/README.md](examples/geo3k_vlm_multi_turn/README.md)
- [examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png](examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png)
- [examples/geo3k_vlm_multi_turn/rollout.py](examples/geo3k_vlm_multi_turn/rollout.py)
- [examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png](examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png)
- [slime/utils/data.py](slime/utils/data.py)
- [slime/utils/processing_utils.py](slime/utils/processing_utils.py)

</details>



## Purpose and Scope

This document details how `slime` handles multimodal data ingestion, processor configuration, vision feature extraction, prompt length filtering, and tensor encoding across the pipeline. It covers processor loading routines in `slime/utils/processing_utils.py`, vision payload extraction and filtering in `slime/utils/data.py`, multi-turn observation encoding in `examples/geo3k_vlm_multi_turn/rollout.py`, rollout base64 serialization, and multimodal tensor preparation for downstream Megatron training and SGLang rollout servers.

Sources: [slime/utils/processing_utils.py:1-162](), [slime/utils/data.py:87-175](), [examples/geo3k_vlm_multi_turn/rollout.py:54-138]()

---

## Processor Loading and Configuration

`slime` provides helper utilities to initialize tokenizers and multi-modal processors dynamically, handling model-specific peculiarities (such as GLM-4.6V/4.5V fallbacks where standard auto-registration is absent).

### Key Functions

- `load_tokenizer(name_or_path, **kwargs)`: Initializes a HuggingFace tokenizer via `AutoTokenizer.from_pretrained` [slime/utils/processing_utils.py:18-19]().
- `build_processor_kwargs(multimodal_inputs)`: Normalizes modality-specific keyword arguments, enforcing `return_tensors="pt"` for images, videos, and audio while disabling text tensor auto-padding (`return_tensors=None`) [slime/utils/processing_utils.py:22-40]().
- `load_processor(name_or_path, **kwargs)`: Loads a multimodal processor using `AutoProcessor`. If the path points to a model with unregistered custom processors (e.g., GLM-4.6V), it falls back to manual instantiation via `_try_load_glm4v_processor` [slime/utils/processing_utils.py:85-97]().

Title: "Processor Loading Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ModelPath["Model Checkpoint Path"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LP["load_processor slime/utils/processing_utils.py"]
        AP["AutoProcessor.from_pretrained"]
        Check["isinstance PreTrainedTokenizerBase"]
        GLM["_try_load_glm4v_processor slime/utils/processing_utils.py"]
    end

    ModelPath --> LP
    LP --> AP
    AP --> Check
    Check -->|"True or Exception"| GLM
    GLM -->|"Manual Glm4vProcessor"| LP
```
Sources: [slime/utils/processing_utils.py:43-97]()

---

## Vision Payload Extraction and Prompt Filtering

Multimodal prompts contain placeholder tokens (such as `<image>` or `<video>`) mapped to raw file paths, base64 strings, or `PIL.Image.Image` instances. `slime/utils/data.py` implements dataset-level filtering and placeholder resolution.

### Key Data Pipeline Functions

- `_build_messages(data, prompt_key, as_conversation, multimodal_keys)`: Maps external multimodal dictionary keys to conversation placeholders like `<image>` within chat prompts [slime/utils/data.py:142-175]().
- `filter_long_prompt(origin_samples, tokenizer, processor, max_length)`: Filters out prompts exceeding `max_length`. For multimodal samples, it invokes `process_vision_info` and feeds them through the processor to determine exact token lengths [slime/utils/data.py:87-139]().
- `process_vision_info(prompt, processor)`: Extracts visual inputs from conversation prompt payloads, attempting `qwen_vl_utils.process_vision_info` first and falling back to `_extract_images_from_messages` [slime/utils/processing_utils.py:133-152]().

Title: "Vision Payload and Filtering Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RawDataset["Raw JSONL/Parquet Dataset"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BM["_build_messages slime/utils/data.py"]
        FLM["filter_long_prompt slime/utils/data.py"]
        PVI["process_vision_info slime/utils/processing_utils.py"]
        Tokenizer["AutoTokenizer / Processor"]
    end

    RawDataset --> BM
    BM --> FLM
    FLM -->|"Multimodal Branch"| PVI
    FLM -->|"Text-Only Branch"| Tokenizer
    PVI --> Tokenizer
```
Sources: [slime/utils/data.py:87-175](), [slime/utils/processing_utils.py:133-152]()

---

## Multi-Turn Rollout and Observation Encoding

In multi-turn interactive environments (such as geometry reasoning agents in `examples/geo3k_vlm_multi_turn`), observation turns containing images or videos must be dynamically formatted and encoded.

### Key Multi-Turn Rollout Functions

- `_encode_observation_for_generation(...)`: Formats a single observation turn using chat templates, strips system/tool preambles via trim length calculation, and processes embedded images/videos [examples/geo3k_vlm_multi_turn/rollout.py:54-112]().
- `_merge_multimodal_train_inputs(...)`: Concatenates per-turn multimodal training tensors along dimension 0 for batched training consumption [examples/geo3k_vlm_multi_turn/rollout.py:115-138]().

Sources: [examples/geo3k_vlm_multi_turn/rollout.py:54-138]()

---

## Rollout Engine Encoding

Before sending image payloads to distributed rollout inference servers (such as SGLang), images must be serialized into a transportable format.

### `encode_image_for_rollout_engine`

The `encode_image_for_rollout_engine` function serializes `PIL.Image.Image` objects into base64 data URIs [slime/utils/processing_utils.py:155-162]().

1. **Color Space Normalization**: Converts non-RGB images to RGB mode [slime/utils/processing_utils.py:158-159]().
2. **PNG Serialization**: Saves the image into an in-memory byte buffer (`io.BytesIO`) using PNG format [slime/utils/processing_utils.py:160]().
3. **Base64 Encoding**: Encodes the byte buffer to a UTF-8 string and formats it as a data URI (`data:image/png;base64,...`) [slime/utils/processing_utils.py:161-162]().

Sources: [slime/utils/processing_utils.py:155-162]()

---

## Summary of Key Utility Functions

| Function Name | File Path | Role |
|---------------|-----------|------|
| `load_tokenizer` | `slime/utils/processing_utils.py` | Instantiates `AutoTokenizer` |
| `build_processor_kwargs` | `slime/utils/processing_utils.py` | Configures tensor return flags for multimodal keys |
| `load_processor` | `slime/utils/processing_utils.py` | Loads `AutoProcessor` with GLM-4 fallback handling |
| `_build_messages` | `slime/utils/data.py` | Resolves dataset multimodal keys into prompt placeholders |
| `filter_long_prompt` | `slime/utils/data.py` | Filters text and multimodal samples exceeding token limits |
| `_extract_images_from_messages` | `slime/utils/processing_utils.py` | Extracts PIL images from raw message dicts |
| `process_vision_info` | `slime/utils/processing_utils.py` | Extracts image and video tensors using Qwen-VL or fallback logic |
| `encode_image_for_rollout_engine` | `slime/utils/processing_utils.py` | Encodes PIL images into base64 PNG data URIs |
| `_encode_observation_for_generation` | `examples/geo3k_vlm_multi_turn/rollout.py` | Formats and encodes multi-turn multimodal observation turns |
| `_merge_multimodal_train_inputs` | `examples/geo3k_vlm_multi_turn/rollout.py` | Concatenates turn-wise multimodal tensors for training |

Sources: [slime/utils/processing_utils.py:1-162](), [slime/utils/data.py:87-175](), [examples/geo3k_vlm_multi_turn/rollout.py:54-138]()

---

# Page: Chat Templates and Tokenization

# Chat Templates and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/geo3k_vlm/README.md](examples/geo3k_vlm/README.md)
- [examples/geo3k_vlm/run_geo3k_qwen35.sh](examples/geo3k_vlm/run_geo3k_qwen35.sh)
- [slime/rollout/sft_rollout.py](slime/rollout/sft_rollout.py)
- [slime/utils/mask_utils.py](slime/utils/mask_utils.py)
- [tests/utils/test_loss_mask_type_qwen35.py](tests/utils/test_loss_mask_type_qwen35.py)

</details>



## Purpose and Scope

This document explains how the `slime` framework formats prompts and tokenizes text throughout its distributed RL training pipeline. It covers the dual prompt format system (raw strings vs. conversation-format messages), the application of Jinja-based chat templates, tokenizer and processor integration, and complex multi-turn tokenization and loss masking strategies used in both standard RL and agentic workflows.

For details on dataset schema and loading, see `slime/utils/data.py` `[slime/utils/data.py:1-350]`. For specification of internal data containers and rollout integration, see `slime/rollout/sft_rollout.py` `[slime/rollout/sft_rollout.py:1-68]`.

Sources: `[slime/rollout/sft_rollout.py:1-68]`, `[slime/utils/data.py:1-350]`

---

## Prompt Format Types and Chat Template System

### Dual Format Support

The slime system supports two distinct prompt formats to accommodate different model architectures and training stages. The formatting logic is primarily handled in `slime/utils/data.py` via `_build_messages` and associated data utilities `[slime/utils/data.py:142-200]`.

Title: Prompt Processing: Natural Language Space to Code Entity Space
```mermaid
graph TB
    DatasetInput["DatasetRowDict"] --> SlimeUtilsDataBuildMessages["slime/utils/data.py:_build_messages"]
    
    subgraph "CodeEntitySpace"
        SlimeUtilsDataBuildMessages --> CheckAsConversation{"as_conversation"}
        CheckAsConversation -->|False| RawStringPrompt["StringPrompt"]
        CheckAsConversation -->|True| ConversationListPrompt["ListDictPrompt"]
        
        ConversationListPrompt --> TokenizerApplyChatTemplate["transformers.PreTrainedTokenizer.apply_chat_template"]
        RawStringPrompt --> DirectUse["RawPromptString"]
    end

    subgraph "NaturalLanguageSpace"
        TokenizerApplyChatTemplate --> FormattedNaturalLanguage["RenderedTemplateString"]
        DirectUse --> FormattedNaturalLanguage
    end
```
Sources: `[slime/utils/data.py:142-200]`

### Message Format Construction

The message building logic converts raw data into a structured format based on the `as_conversation` flag `[slime/utils/data.py:142-180]`.

| Input Type | `as_conversation` | Resulting Structure |
|------------|-------------------|---------------------|
| `str`      | `False`           | Returns the string unchanged |
| `str`      | `True`            | Wraps in `[{"role": "user", "content": str}]` |
| `list[dict]`| (Any)            | Returns the list (processes multimodal placeholders if present) |

The `as_conversation` state is determined by whether chat templates are enabled (`--apply-chat-template`) or if multimodal keys are defined in the configuration `[slime/utils/data.py:142-180]`.

Sources: `[slime/utils/data.py:142-180]`

---

## Chat Template Application Flow

### Dataset Initialization

When a dataset is initialized, it processes prompts through the `apply_chat_template` logic if enabled `[slime/utils/data.py:142-180]`, `[slime/utils/mask_utils.py:36-50]`.

Title: Chat Template Sequence
```mermaid
sequenceDiagram
    participant D as "Dataset.__init__"
    participant B as "slime/utils/data.py:_build_messages"
    participant T as "tokenizer.apply_chat_template"
    participant S as "Sample"

    D->>B: "_build_messages(data, prompt_key, as_conversation, multimodal_keys)"
    B-->>D: "list[dict] (Conversation)"

    alt "apply_chat_template is True"
        D->>T: "apply_chat_template(prompt, tokenize=False, add_generation_prompt=True)"
        T-->>D: "Formatted String"
        D->>S: "Initialize Sample(prompt=formatted_string)"
    else "apply_chat_template is False"
        D->>S: "Initialize Sample(prompt=original_format)"
    end
```
Sources: `[slime/utils/data.py:142-180]`, `[slime/utils/mask_utils.py:36-50]`

---

## Tokenization and Length Filtering

### Token Length Filtering

The prompt filtering utility prevents out-of-memory (OOM) errors by calculating token lengths before samples enter the rollout buffer `[slime/utils/data.py:87-139]`, `[slime/utils/processing_utils.py:133-152]`.

Title: Filtering Logic Flow
```mermaid
graph TB
    Samples["origin_samples<br/>list[Sample]"]
    CheckMax["max_length<br/>is not None?"]
    CheckProc["processor<br/>exists?"]

    Samples --> CheckMax
    CheckMax -->|No| ReturnAll["Return all samples"]
    CheckMax -->|Yes| CheckProc

    CheckProc -->|No| TextOnly["Batch tokenize with tokenizer"]
    CheckProc -->|Yes| Split["Split: text_only vs multimodal"]

    Split --> BatchText["Batch tokenize text_only"]
    Split --> ProcVision["slime/utils/processing_utils.py:process_vision_info + processor"]

    TextOnly --> Filter["Filter where len(input_ids) <= max_length"]
    BatchText --> Filter
    ProcVision --> Filter

    Filter --> Final["filtered_samples"]
```
Sources: `[slime/utils/data.py:87-139]`, `[slime/utils/processing_utils.py:133-152]`

### Tokenization Strategy Details

- **Text-only samples**: Uses batched tokenization via `tokenizer(prompts, add_special_tokens=False)` for efficiency `[slime/utils/data.py:109-109]`.
- **Multimodal samples**: Uses the processor via `process_vision_info` to handle both text and vision inputs simultaneously `[slime/utils/data.py:114-121]`, `[slime/utils/processing_utils.py:133-152]`.
- **Special Tokens**: `add_special_tokens=False` is typically used during length checks to avoid double-counting BOS/EOS tokens if they are already part of the chat template `[slime/utils/data.py:109-109]`.

Sources: `[slime/utils/data.py:87-139]`, `[slime/utils/processing_utils.py:133-152]`

---

## Multi-Turn Loss Mask Generation

For multi-turn conversations, especially in Supervised Fine-Tuning (SFT) or Reinforcement Learning (RL) settings, it is crucial to apply loss only to the model's generated responses, not the user prompts or system messages. The `MultiTurnLossMaskGenerator` class in `slime/utils/mask_utils.py` handles this `[slime/utils/mask_utils.py:9-163]`.

### `MultiTurnLossMaskGenerator` Overview

This class is initialized with a tokenizer and a `tokenizer_type` (e.g., `"qwen"`, `"qwen3"`, `"qwen3_5"`) to adapt to model-specific chat template behaviors `[slime/utils/mask_utils.py:9-16]`. It calculates `system_message_length` and `gen_token_length` to correctly identify non-loss-contributing tokens `[slime/utils/mask_utils.py:16-16]`, `[slime/utils/mask_utils.py:29-53]`.

Title: Multi-Turn Loss Mask Generation: Natural Language Space to Code Entity Space
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConvMessages["MultiTurnConversationMessages"]
    end

    subgraph "CodeEntitySpace"
        ConvMessages --> InitGen["slime/utils/mask_utils.py:MultiTurnLossMaskGenerator.__init__"]
        InitGen --> GetSysLen["slime/utils/mask_utils.py:MultiTurnLossMaskGenerator.get_system_message_length"]
        
        GetSysLen --> DispatchMask{"tokenizer_type"}
        DispatchMask -->|qwen| QwenMask["slime/utils/mask_utils.py:MultiTurnLossMaskGenerator.gen_multi_turn_loss_mask_qwen"]
        DispatchMask -->|qwen3| Qwen3Mask["slime/utils/mask_utils.py:MultiTurnLossMaskGenerator.gen_multi_turn_loss_mask_qwen3"]
        DispatchMask -->|qwen3_5| Qwen35Mask["slime/utils/mask_utils.py:MultiTurnLossMaskGenerator.gen_multi_turn_loss_mask_qwen3_5"]
        
        QwenMask --> OutputTokens["Tuple[list[int], list[int]] (TokenIDs, LossMask)"]
        Qwen3Mask --> OutputTokens
        Qwen35Mask --> OutputTokens
    end
```
Sources: `[slime/utils/mask_utils.py:9-163]`

### Loss Masking Logic for Different Tokenizer Types

The `MultiTurnLossMaskGenerator` provides specialized methods for different tokenizer types, reflecting variations in how chat templates are applied and how roles are delimited `[slime/utils/mask_utils.py:55-163]`.

- **`gen_multi_turn_loss_mask_qwen`**: Handles Qwen-specific templating. It applies `tokenizer.apply_chat_template` to individual messages or the first message with tools, then adjusts for system message length and marks assistant responses for loss calculation `[slime/utils/mask_utils.py:55-83]`.
- **`gen_multi_turn_loss_mask_qwen3`**: Similar to Qwen, but accounts for how Qwen3 templates might group consecutive tool responses within a single user turn `[slime/utils/mask_utils.py:85-138]`. It uses a `prefix_message` to isolate the token IDs corresponding to the actual message content `[slime/utils/mask_utils.py:91-122]`.
- **`gen_multi_turn_loss_mask_qwen3_5`**: This method relies on `return_offsets_mapping` from the tokenizer to precisely identify character spans of different message parts within the rendered text `[slime/utils/mask_utils.py:140-163]`. The test suite provides verification via `FakeQwen35Tokenizer` `[tests/utils/test_loss_mask_type_qwen35.py:8-176]`.

Sources: `[slime/utils/mask_utils.py:55-163]`, `[tests/utils/test_loss_mask_type_qwen35.py:8-176]`

### Integration in SFT Rollout

In SFT training, the `slime/rollout/sft_rollout.py` module uses `MultiTurnLossMaskGenerator` to prepare samples `[slime/rollout/sft_rollout.py:3-40]`. The `generate_rollout` function initializes the tokenizer, processor, and mask generator `[slime/rollout/sft_rollout.py:33-41]`. It calls `MASK_GENERATOR.get_loss_mask` (or equivalent mask generation workflow) for each sample's messages to obtain token IDs and loss masks `[slime/rollout/sft_rollout.py:48-60]`.

The `get_response_lengths` utility function `[slime/utils/mask_utils.py:4-6]` is used to determine the length of the generated response based on the loss mask, which is crucial for subsequent processing and reward calculation `[slime/rollout/sft_rollout.py:55-55]`.

Sources: `[slime/rollout/sft_rollout.py:33-61]`, `[slime/utils/mask_utils.py:4-6]`, `[slime/utils/mask_utils.py:9-19]`

---

## Response Token Appending and Streaming

During rollout, generated tokens are appended to the `Sample` object using response-handling primitives.

### Status Mapping and Token Merging
The rollout engine maps finish reasons to internal sample statuses, maintaining proper alignment with token arrays and loss masks `[slime/rollout/sft_rollout.py:43-67]`.

### Streaming Rollout Integration
Streaming rollout implementations consume SSE chunks and update sample states incrementally, ensuring that if a generation is aborted, partial tokens and log probabilities are preserved `[slime/rollout/sft_rollout.py:43-67]`.

Sources: `[slime/rollout/sft_rollout.py:43-67]`

---

## Top-P Replay and Nucleus Token Data

Slime supports replaying the nucleus (top-p) token distributions from the rollout engine to ensure numerical consistency during RL training `[slime/utils/mask_utils.py:1-163]`.

- **Data Extraction**: Decodes metadata from the rollout response into token ID and offset tensors `[slime/utils/mask_utils.py:1-163]`.
- **Merging**: Concatenates new nucleus spans with existing ones during streaming token appends `[slime/utils/mask_utils.py:1-163]`.
- **Training Integration**: Prepares top-p token IDs and offsets for loss computation when top-p sampling parameters are active `[slime/utils/mask_utils.py:1-163]`.

Sources: `[slime/utils/mask_utils.py:1-163]`

---

# Page: Sample and RolloutBatch Data Structures

# Sample and RolloutBatch Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/rollout/base_types.py](slime/rollout/base_types.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



This page details the core data structures used to represent individual generated instances and collective training batches within the `slime` framework: the `Sample` dataclass, disk-backed tensor references (`TensorRef`), codec serialization (`SampleCodec`), and downstream batch construction via `BatchBuilder` and `RolloutBatch` types. These structures encapsulate all information about a prompt-response pair from dataset loading through generation, reward computation, and training execution.

Sources: `[slime/utils/types.py:107-154]()`, `[slime/data/codec.py:30-90]()`, `[slime/data/batch_builder.py:31-143]()`

## Sample Dataclass Overview

The `Sample` class [slime/utils/types.py:107-154]() acts as the primary container for a single prompt-response trajectory. It records indexing (`group_index`, `index`, `rollout_id`) [slime/utils/types.py:110-119](), prompt text or message lists [slime/utils/types.py:121](), token sequences [slime/utils/types.py:122](), multimodal inputs and training payloads [slime/utils/types.py:123-125](), response strings [slime/utils/types.py:128](), response lengths [slime/utils/types.py:129](), rewards [slime/utils/types.py:131](), loss masks [slime/utils/types.py:132](), and advanced training telemetry such as rollout log probabilities (`rollout_log_probs`), top-k token/log-prob records, top-p nucleus token IDs/offsets [slime/utils/types.py:134-141](), and MoE router expert selections [slime/utils/types.py:142-144]().

Title: "SampleDataclassFieldCategories"
```mermaid
graph TB
    SampleNode["Sample"]
    
    subgraph Indexing["Indexing & Identity"]
        GroupIdx["group_index: int | None"]
        Idx["index: int | None"]
        RolloutID["rollout_id: int | None"]
    end
    
    subgraph PromptData["Prompt & Tokenization"]
        Prompt["prompt: str | list[dict]"]
        Tokens["tokens: list[int]"]
        MMInput["multimodal_inputs: dict | None"]
        MMTrain["multimodal_train_inputs: dict | None"]
    end
    
    subgraph ResponseData["Response & Generation"]
        Response["response: str"]
        RespLen["response_length: int"]
        Status["status: Status enum"]
        RolloutLogProbs["rollout_log_probs: list[float] | None"]
        RolloutTopP["rollout_top_p_token_ids: TensorRef | None"]
        RolloutExperts["rollout_routed_experts: TensorRef | None"]
    end
    
    subgraph RewardData["Reward & Training"]
        Label["label: str | None"]
        Reward["reward: float | dict | None"]
        LossMask["loss_mask: list[int] | None"]
        WeightVer["weight_versions: list[str]"]
    end
    
    SampleNode --> Indexing
    SampleNode --> PromptData
    SampleNode --> ResponseData
    SampleNode --> RewardData
```
Sources: `[slime/utils/types.py:107-154]()`

## Sample Status Lifecycle

The `Sample.Status` enum [slime/utils/types.py:148-154]() governs the execution state of generation. Samples transition across specific lifecycle stages as they traverse rollout workers, reward functions, and buffering queues.

**Status Enum Values**

| Status | Description |
|--------|-------------|
| `PENDING` | Initial state before generation begins [slime/utils/types.py:149](). |
| `COMPLETED` | Generation finished successfully with a terminal stop token [slime/utils/types.py:150](). |
| `TRUNCATED` | Generation reached maximum sequence length limits [slime/utils/types.py:151](). |
| `ABORTED` | Generation was aborted explicitly by the system [slime/utils/types.py:152](). |
| `FAILED` | Indicates a recoverable or non-critical generation failure (e.g., tool call error), retaining partial output [slime/utils/types.py:153-154](). |

Title: "StatusLifecycleStateDiagram"
```mermaid
stateDiagram-v2
    state "PENDING" as PENDING
    state "COMPLETED" as COMPLETED
    state "TRUNCATED" as TRUNCATED
    state "ABORTED" as ABORTED
    state "FAILED" as FAILED
    state "RewardComputation" as RewardComputation
    state "TrainingBuffer" as TrainingBuffer

    [*] --> PENDING: "Initialization"
    
    PENDING --> COMPLETED: "finish_reason=stop"
    PENDING --> TRUNCATED: "finish_reason=length"
    PENDING --> ABORTED: "finish_reason=abort"
    PENDING --> FAILED: "RecoverableError"
    
    COMPLETED --> RewardComputation: "RewardModelHub"
    TRUNCATED --> RewardComputation
    
    RewardComputation --> TrainingBuffer: "RolloutManagerBuffer"
```
Sources: `[slime/utils/types.py:148-154]()`

## Disk-Backed Tensor References and Codec (`TensorRef`, `SampleCodec`)

To minimize memory overhead and Ray object-store congestion when handling large MoE expert routing decisions or token log-probabilities, `slime` uses `TensorRef` [slime/data/tensor.py:10-22]() and `SampleCodec` [slime/data/codec.py:30-36]().

- **Storage & Codec**: `SampleCodec` provides explicit serialization using tagged JSON plus immutable typed byte records (`slime.v1`, `tensor.v1`) without relying on unsafe pickling operations [slime/data/codec.py:1-7]().
- **Serialization**: `Sample` instances pass across Ray actor boundaries carrying lightweight references rather than multi-gigabyte dense tensor payloads [slime/data/codec.py:30-90]().
- **Row Slicing**: Context-parallel (CP) ranks or specific training steps can read only required slices via lazy loading without materializing full tensors in host RAM [slime/data/codec.py:54-90]().

Sources: `[slime/data/codec.py:30-90]()`, `[slime/data/tensor.py:10-26]()`

## Top-P Replay Data Handling

For exact log-probability reconstruction during reinforcement learning updates, top-p nucleus data is parsed and merged via dedicated helper functions in `[slime/utils/types.py:16-81]`:
- **`_extract_rollout_top_p_token_data`**: Decodes `top_p_token_ids` and `top_p_token_offsets` from metadata [slime/utils/types.py:20-39]().
- **`_merge_rollout_top_p_token_data`**: Concatenates new top-p token data to existing base data [slime/utils/types.py:42-59]().
- **`_pad_rollout_top_p_offsets`**: Adjusts offset indices when appending non-trainable tokens [slime/utils/types.py:62-81]().

Sources: `[slime/utils/types.py:16-81]()`

## RolloutBatch and BatchBuilder Data Structures

`RolloutBatch` [slime/backends/megatron_utils/loss.py:31]() represents collections of rollout samples consumed by training steps. `BatchBuilder` [slime/data/batch_builder.py:31-143]() manages batch planning, persistence (`BatchBuilder.begin`), and global conversion publishing (`BatchBuilder.publish_converted`) to share underlying immutable tensor records across data-parallel ranks.

Title: "RolloutBatchAndBatchBuilderDataFlow"
```mermaid
graph TD
    A["RolloutManager"] --> B["generate_rollout"]
    B --> C["list[list[Sample]]"]
    C --> D["BatchBuilder.begin"]
    D --> E["DiskPayloadRef"]
    E --> F["BatchBuilder.publish_converted"]
    F --> G["Megatron Training System"]

    subgraph BatchBuilderLifecycle
        D1["Persist Selection Config"]
        D2["Tensorize Rollout Data"]
        D3["Publish Converted Batch"]
    end

    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> F
```
Sources: `[slime/data/batch_builder.py:31-143]()`, `[slime/backends/megatron_utils/loss.py:31]()`

## Natural Language Space to Code Entity Space Mappings

Title: "NaturalLanguageToCodeMappingForSamplesAndTelemetry"
```mermaid
graph TD
    subgraph NaturalSpace["NaturalLanguageConcepts"]
        Prompt["InputPromptOrQuery"]
        Trajectory["ResponseTrajectory"]
        NucleusSampling["Top-P / Nucleus Sampling Metadata"]
        MoERouting["ExpertRoutingDecisions"]
        BatchOfSamples["CollectionOfGeneratedSamples"]
    end

    subgraph CodeSpace["CodeEntitySpace"]
        S["Sample"]
        ART["Sample.append_response_tokens"]
        RT["_extract_rollout_top_p_token_data"]
        GS["generate_streaming"]
        TR["TensorRef"]
        RFTO["RolloutFnTrainOutput"]
        FRG["finalize_rollout_groups"]
    end

    Prompt -->|PromptField| S
    Trajectory -->|TokensAndResponse| S
    NucleusSampling -->|TopPTokenIds| S
    MoERouting -->|RoutedExperts| TR
    TR -->|StoredIn| S
    
    GS -->|Updates| S
    S -->|CollectedInto| RFTO
    RFTO -->|ProcessedBy| FRG
    FRG -->|OutputTo| Training["Megatron Training Step"]
```
Sources: `[slime/utils/types.py:107-134]()`, `[slime/rollout/sglang_streaming_rollout.py:48-158]()`, `[slime/data/tensor.py:10-22]()`, `[slime/rollout/base_types.py:14-20]()`, `[slime/rollout/base_types.py:52-95]()`

Title: "DatasetStorageAndCodecMapping"
```mermaid
graph TD
    subgraph DataSpace["Persistent Data Storage"]
        RawStore["Raw Rollout Store"]
        CodecStore["SampleCodec Serialization"]
        BatchStore["BatchBuilder Partitioning"]
    end

    subgraph CodeEntitySpace["Storage Codec Entities"]
        SC["SampleCodec"]
        BB["BatchBuilder"]
        RQC["RolloutQueueController"]
        DPR["DiskPayloadRef"]
    end

    RawStore -->|ManagedBy| RQC
    CodecStore -->|Invokes| SC
    BatchStore -->|Constructs| BB
    BB -->|Produces| DPR
```
Sources: `[slime/data/codec.py:30-133]()`, `[slime/data/batch_builder.py:31-143]()`, `[slime/data/queue_data_source.py:49-143]()`

---

# Page: Data Source and Buffer Management

# Data Source and Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/data/batch_builder.py](slime/data/batch_builder.py)
- [slime/data/codec.py](slime/data/codec.py)
- [slime/data/queue_data_source.py](slime/data/queue_data_source.py)
- [slime/data/transport.py](slime/data/transport.py)
- [slime_plugins/rollout_buffer/buffer.py](slime_plugins/rollout_buffer/buffer.py)
- [slime_plugins/rollout_buffer/generator/base_generator.py](slime_plugins/rollout_buffer/generator/base_generator.py)
- [slime_plugins/rollout_buffer/rollout_buffer_example.py](slime_plugins/rollout_buffer/rollout_buffer_example.py)
- [tests/test_moonlight_16B_A3B.py](tests/test_moonlight_16B_A3B.py)
- [tests/test_rollout_straw_transport.py](tests/test_rollout_straw_transport.py)

</details>



## Purpose and Scope

Data source and buffer management decouple generation (rollout) from optimization (training) in `slime`. The framework handles `Sample` objects, manages partial rollouts, and provides transport mechanisms including local memory buffers, external HTTP buffer servers (`slime_plugins/rollout_buffer`), and persistent queue stores (`straw`).

Sources: `[slime_plugins/rollout_buffer/buffer.py:14-123]()`, `[slime/data/queue_data_source.py:1-45]()`

---

## Buffer Server Architecture and External Plugin

The external rollout buffer plugin (`slime_plugins/rollout_buffer`) provides a decoupled FastAPI application that aggregates generated samples by `instance_id`. This ensures group-based reinforcement learning algorithms (e.g., GRPO, PPO) receive complete sample groups.

Title: "Rollout and Training Data Synchronization Pipeline"
```mermaid
graph TD
    subgraph "RolloutWorkersSGLang"
        Gen["BaseGenerator.run"]
        Worker["worker_process"]
    end

    subgraph "BufferServerFastAPI"
        Write["/buffer/write"]
        BQueue["BufferQueue"]
        Read["/get_rollout_data"]
    end

    subgraph "TrainingLoopMegatron"
        RBEx["get_rollout_data"]
        Select["select_rollout_data"]
    end

    Gen --> Worker
    Worker -->|"HTTP POST"| Write
    Write -->|"append"| BQueue
    RBEx -->|"HTTP POST"| Read
    Read -->|"get"| BQueue
    RBEx --> Select
```
Sources: `[slime_plugins/rollout_buffer/buffer.py:125-207]()`, `[slime_plugins/rollout_buffer/generator/base_generator.py:108-141]()`, `[slime_plugins/rollout_buffer/generator/base_generator.py:177-191]()`, `[slime_plugins/rollout_buffer/rollout_buffer_example.py:22-171]()`

---

## Buffer Operations and Group Management

The `BufferQueue` class maintains two dictionaries: `self.data` for serving valid groups and `self.temp_data` for tracking statistics `[slime_plugins/rollout_buffer/buffer.py:125-161]()`.

1. **Writing**: Workers append items via `BufferQueue.append`, which indexes samples by `instance_id` and records timestamps `[slime_plugins/rollout_buffer/buffer.py:145-161]()`.
2. **Validation**: Groups are checked via `is_valid_group_func` to ensure they meet minimum size requirements (`min_valid_group_size`) `[slime_plugins/rollout_buffer/buffer.py:17-19]()`.
3. **Retrieval**: The `BufferQueue.get` method extracts valid groups, updates metadata using `get_group_data_meta_info_func`, and clears retrieved groups from the active queue `[slime_plugins/rollout_buffer/buffer.py:184-207]()`.

Sources: `[slime_plugins/rollout_buffer/buffer.py:17-51]()`, `[slime_plugins/rollout_buffer/buffer.py:125-207]()`

---

## Partial Rollout Support and Resumption

Slime supports partial rollouts to handle long-reasoning tasks or timeouts. When a query is aborted (`finish_reason == "abort"`), generation state is preserved.

- **State Capture**: `query_single_turn` tracks accumulated completion tokens and partial text content `[slime_plugins/rollout_buffer/generator/base_generator.py:73-87]()`.
- **Resumption**: Subsequent requests supply `extra_body: {"continue_final_message": True}` to the SGLang engine to resume generation `[slime_plugins/rollout_buffer/generator/base_generator.py:66-67]()`.
- **Token Budget**: `max_tokens` is dynamically scaled down by `accumulated_tokens` `[slime_plugins/rollout_buffer/generator/base_generator.py:62-64]()`.

Sources: `[slime_plugins/rollout_buffer/generator/base_generator.py:37-105]()`

---

## Sample Recycling and Selection Strategies

When rollout generation outpaces training, `select_rollout_data` prioritizes recent samples using a newest-first strategy:
1. **Grouping**: Samples are aggregated by `instance_id` `[slime_plugins/rollout_buffer/rollout_buffer_example.py:38-44]()`.
2. **Timestamping**: The latest timestamp in each group determines its recency `[slime_plugins/rollout_buffer/rollout_buffer_example.py:52-59]()`.
3. **Sorting and Slicing**: Groups are sorted descending by timestamp, selecting the top `need_length` groups `[slime_plugins/rollout_buffer/rollout_buffer_example.py:67-70]()`.

Sources: `[slime_plugins/rollout_buffer/rollout_buffer_example.py:22-87]()`

---

## Straw Transport and Persistent Queue Integration

When using `--rollout-data-transport straw`, slime leverages `QueueDataSource` and `RolloutQueueController` to manage durable, crash-recoverable queues on shared storage `[slime/data/queue_data_source.py:49-142]()`.

- **Immutable Serialization**: `SampleCodec` serializes samples and lazy tensor references into immutable byte records via `straw` without pickle `[slime/data/codec.py:1-38]()`.
- **Batch Building**: `BatchBuilder` coordinates conversion of accepted rollouts once, allowing multiple DP ranks to share tensor views efficiently `[slime/data/batch_builder.py:1-47]()`.

Sources: `[slime/data/queue_data_source.py:49-142]()`, `[slime/data/transport.py:20-108]()`, `[slime/data/codec.py:1-38]()`, `[slime/data/batch_builder.py:1-47]()`

---

## Code Entity Maps

Title: "Data Management Class Hierarchy and Entities"
```mermaid
classDiagram
    class RolloutBufferServer {
        +FastAPI app
        +BufferQueue buffer
        +write_data()
        +get_rollout_data()
    }
    class BufferQueue {
        +dict data
        +dict temp_data
        +append(item)
        +get()
    }
    class BaseGenerator {
        +OpenAI client
        +run(input_file)
        +send_data_to_buffer(data)
    }
    class DataSource {
        <<interface>>
        +get_samples(num_samples)
        +add_samples(samples)
    }
    class RolloutDataSource {
        +Dataset dataset
        +get_samples(num_samples)
    }
    class QueueDataSource {
        +RolloutQueueController controller
        +get_samples(num_samples)
        +add_samples(samples)
    }
    class RolloutQueueController {
        +Coordinator queue
        +SampleCodec codec
        +take(worker_id, count)
        +add_samples(samples)
    }
    class DiskPayloadRef {
        +RecordSetRef manifest
        +str root
        +load()
    }
    class SampleCodec {
        +SharedFilesystemStore store
        +publish(value)
        +prepare(value)
    }

    RolloutBufferServer *-- BufferQueue : "manages"
    BaseGenerator ..> RolloutBufferServer : "HTTP POST"
    DataSource <|-- RolloutDataSource
    DataSource <|-- QueueDataSource
    QueueDataSource *-- RolloutQueueController : "uses"
    RolloutQueueController "1" *-- "1" SampleCodec : "uses"
    DiskPayloadRef ..> SampleCodec : "loads data via"
```
Sources: `[slime/data/data_source.py:17-212]()`, `[slime_plugins/rollout_buffer/buffer.py:14-207]()`, `[slime_plugins/rollout_buffer/generator/base_generator.py:143-228]()`, `[slime/data/queue_data_source.py:49-142]()`, `[slime/data/codec.py:30-38]()`

Title: "Straw Transport and Codec Pipeline Code Entities"
```mermaid
graph TD
    subgraph "TransportSpace"
        RStore["rollout_store"]
        Transport["use_straw"]
    end
    subgraph "CodecSpace"
        Codec["SampleCodec"]
        Publish["publish"]
        Load["load"]
    end
    subgraph "QueueSpace"
        Controller["RolloutQueueController"]
        Coordinator["Coordinator"]
    end

    Transport --> RStore
    RStore --> Codec
    Codec --> Publish
    Codec --> Load
    Controller --> Coordinator
```
Sources: `[slime/data/transport.py:20-108]()`, `[slime/data/codec.py:30-108]()`, `[slime/data/queue_data_source.py:49-142]()`

---

# Page: Advanced SGLang Features

# Advanced SGLang Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)

</details>



This page provides a high-level overview of advanced SGLang capabilities enabled by slime's extensive patches to the SGLang inference engine (`docker/patch/latest/sglang.patch`). These enhancements are critical for efficient distributed RL training, supporting prefill-decode disaggregation, non-sequential attention (NSA) with context parallelism, multi-model deployments, fault tolerance, and speculative decoding.

As this is a parent page, it introduces these topics at a high level. For detailed implementation and technical deep dives, refer to the respective child pages linked below.

For related SGLang configuration details, see [Rollout and SGLang Configuration](#4.4). For the overall rollout system architecture, see [Rollout System](#6).

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:1-125]()

## SGLang Integration Architecture

Slime applies targeted patches to SGLang via `docker/patch/latest/sglang.patch` and integrates specialized runtimes like `sgl-router` [docker/Dockerfile:96-97]() and `MooncakeKVManager` [docker/patch/latest/sglang.patch:1-141]() to coordinate training actors with rollout engine groups.

Title: "SGLang Integration and Actor Hierarchy"
```mermaid
graph TB
    subgraph SlimeTrainingLayer["SlimeTrainingLayer"]
        TRAIN["MegatronTrainRayActor"]
    end
    
    subgraph RolloutManagement["RolloutManagement"]
        RM["RolloutManager"]
    end

    subgraph SGLangServingInfrastructure["SGLangServingInfrastructure"]
        ROUTER["sglang_router"]
        
        subgraph ServerGroup["ServerGroup"]
            ENGINE_R0["SGLangEngineRank0"]
            ENGINE_R1["SGLangEngineRank1"]
        end
        
        subgraph PatchedSGLangProcess["PatchedSGLangProcess"]
            SRV["HttpServer"]
            KVMGR["MooncakeKVManager"]
            SCHED["SchedulerDisaggregationDecodeMixin"]
            DPQ["DecodePreallocQueue"]
            DTQ["DecodeTransferQueue"]
        end
    end

    TRAIN -->|"WeightUpdates"| ENGINE_R0
    RM --> ROUTER
    ROUTER -->|"HTTPRequest"| SRV
    SRV --> SCHED
    SCHED --> KVMGR
    KVMGR --> DPQ
    DPQ --> DTQ
    ENGINE_R0 -->|"Spawn"| SRV
```

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:96-97]()

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **SGLangEngine** | `SGLangEngine` | Ray actor wrapping SGLang server instances and managing lifecycle. |
| **DecodePreallocQueue** | `DecodePreallocQueue` [docker/patch/latest/sglang.patch:110-141]() | Handles metadata reception, memory management hooks, and pre-allocation for decode ranks. |
| **MooncakeKVManager** | `MooncakeKVManager` [docker/patch/latest/sglang.patch:1-141]() | Manages KV cache transfer and buffer registration/deregistration for disaggregated setups. |
| **SGLang Router** | `sglang_router` [docker/Dockerfile:96-97]() | Load balancer used to route requests to appropriate engine groups. |

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/Dockerfile:96-97]()

---

## Overview of Advanced Capabilities

### 9.1. Prefill-Decode Disaggregation
Prefill-Decode (PD) disaggregation separates the prefill and decode execution phases across distinct GPU pools. Slime patches SGLang's `DecodePreallocQueue`, `DecodeTransferQueue`, and `MooncakeKVManager` to streamline KV cache transfers and manage bootstrap/transfer timeouts via environment variables like `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` [docker/patch/latest/sglang.patch:114-141](). For details, see [Prefill-Decode Disaggregation](#9.1).

Sources: [docker/patch/latest/sglang.patch:114-141]()

### 9.2. NSA and Context Parallelism
Non-Sequential Attention (NSA) and context parallelism integrations allow SGLang to handle long-context workloads efficiently during RL rollouts, utilizing dynamic sparse attention mechanisms (`--nsa-prefill-backend` and `--nsa-decode-backend`) [docker/patch/latest/sglang.patch:21-37](). For details, see [NSA and Context Parallelism](#9.2).

Sources: [docker/patch/latest/sglang.patch:21-37]()

### 9.3. Multi-Model Deployment
Slime supports complex deployments running multiple model variants or server roles configured via YAML files and SGLang multi-model server group specifications [docker/patch/latest/sglang.patch:1-141](). For details, see [Multi-Model Deployment](#9.3).

Sources: [docker/patch/latest/sglang.patch:1-141]()

### 9.4. Fault Tolerance and Health Monitoring
To ensure stability during prolonged training runs, SGLang patches introduce robust timeout detection, engine recovery routines, and memory occupation release/resume hooks in queues to prevent dead worker hangs [docker/patch/latest/sglang.patch:114-141](). For details, see [Fault Tolerance and Health Monitoring](#9.4).

Sources: [docker/patch/latest/sglang.patch:114-141]()

### 9.5. Speculative Decoding
Advanced speculative decoding pipelines leverage draft models and multi-token prediction (MTP) architectures within SGLang to accelerate rollout generation throughput during on-policy data collection [docker/patch/latest/sglang.patch:1-44](). For details, see [Speculative Decoding](#9.5).

Sources: [docker/patch/latest/sglang.patch:1-44]()

---

## Configuration and Request Flow Mapping

To bridge natural language descriptions of SGLang advanced features to concrete code entities, the following diagram maps argument parsers, server argument structures, and router routing paths during initialization and execution.

Title: "Advanced Feature Request and Argument Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        CLI["CLIArguments"]
        CONFIG["YAMLConfig"]
        ROUTING["LoadBalancing"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        PARSER["ExecKernel"]
        SERVERARGS["ServerArgs"]
        ROUTERARGS["RouterArgs"]
        LAUNCH["sglang_router"]
    end

    CLI -->|"ParsedBy"| PARSER
    PARSER --> SERVERARGS
    PARSER --> ROUTERARGS
    CONFIG -->|"DefinesServerGroups"| SERVERARGS
    ROUTING -->|"DispatchedVia"| LAUNCH
```

Sources: [docker/patch/latest/sglang.patch:1-44](), [docker/Dockerfile:96-97]()

---

# Page: Prefill-Decode Disaggregation

# Prefill-Decode Disaggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/pd-disaggregation.md](docs/en/advanced/pd-disaggregation.md)
- [docs/zh/advanced/pd-disaggregation.md](docs/zh/advanced/pd-disaggregation.md)
- [tests/test_glm4.7_30B_A3B_pd_mooncake.py](tests/test_glm4.7_30B_A3B_pd_mooncake.py)
- [tests/test_qwen3.5_0.8B_gsm8k_short.py](tests/test_qwen3.5_0.8B_gsm8k_short.py)

</details>



This page details the Prefill-Decode (PD) Disaggregation architecture implemented via SGLang patches and integration utilities in `slime`. Prefill-Decode Disaggregation separates the prefill phase (initial token generation from prompts) from the decode phase (auto-regressive token generation) into distinct worker groups. This architecture is critical for scaling RL workloads like agentic loops and long-context reasoning, where prompt processing and token generation have highly divergent compute and memory profiles [docs/en/advanced/pd-disaggregation.md:3-13]().

Sources: [docs/en/advanced/pd-disaggregation.md:3-13]()

## When to Use and Architecture Overview

Use PD Disaggregation when rollout contexts are long or grow across turns, decode dominates rollout time, prefix-cache locality matters for multi-turn sessions, or prefill and decode require different Tensor Parallelism (TP), memory, or runtime settings [docs/en/advanced/pd-disaggregation.md:7-13]().

In a disaggregated rollout, inference is split across specialized server groups:
*   **Prefill Servers**: Optimized for high-throughput prompt processing and KV cache computation. They compute the initial cache and transfer it to decode servers [docs/en/advanced/pd-disaggregation.md:3-4]().
*   **Decode Servers**: Optimized for low-latency auto-regressive generation. They receive KV cache shards and manage the active generation state [docs/en/advanced/pd-disaggregation.md:3-4]().
*   **Encoder Servers (EPD)**: In Encoder-Prefill-Decode layouts, a specialized group handles encoder components. Their metadata is discovered via server group configuration where `worker_type` is set to `"encoder"` [docs/zh/advanced/pd-disaggregation.md:31-52]().

Sources: [docs/en/advanced/pd-disaggregation.md:3-13](), [docs/zh/advanced/pd-disaggregation.md:31-52]()

## Configuration Paths

`slime` supports two primary ways to configure PD:

1.  **Simple Path (`--prefill-num-servers`)**: For a single actor model with a simple PD layout, setting `--prefill-num-servers 1` provides a lightweight path when you only need to split prefill/decode without tuning each group separately [docs/en/advanced/pd-disaggregation.md:21-29]().
2.  **Advanced Path (`--sglang-config`)**: For production rollout topologies, YAML-based configuration lets you configure prefill and decode groups independently, express EPD-style layouts, heterogeneous server groups, multi-model serving, and per-group SGLang overrides [docs/en/advanced/pd-disaggregation.md:31-34]() such as setting `disaggregation_transfer_backend` to `"mooncake"` [tests/test_glm4.7_30B_A3B_pd_mooncake.py:40]().

Sources: [docs/en/advanced/pd-disaggregation.md:17-61](), [tests/test_glm4.7_30B_A3B_pd_mooncake.py:30-55]()

## System Component Mapping

The following diagrams map the logical disaggregation components and execution flow to their implementation entities in the SGLang codebase, bridging the natural language space to code entity space.

Title: "Prefill-Decode Code Entity Mapping"
```mermaid
graph TB
    subgraph Prefill_Server_[SGLangEngine]
        PrefillScheduler["SchedulerDisaggregationPrefillMixin"]
        PrefillBootstrap["PrefillBootstrapQueue"]
        PrefillKVSender["CommonKVSender"]
        PrefillKVMgr["CommonKVManager"]
    end
    
    subgraph Decode_Server_[SGLangEngine]
        DecodeScheduler["SchedulerDisaggregationDecodeMixin"]
        DecodePrealloc["DecodePreallocQueue"]
        DecodeTransfer["DecodeTransferQueue"]
        DecodeKVReceiver["CommonKVReceiver"]
        DecodeKVMgr["MooncakeKVManager"]
    end
    
    subgraph Coordination_Layer
        BootstrapServer["CommonKVBootstrapServer"]
        Router["SlimeRouter"]
    end
    
    Client["RolloutManager"]
    
    Client -->|"POST /generate"| Router
    Router -->|"Route to Prefill"| PrefillScheduler
    PrefillScheduler --> PrefillBootstrap
    PrefillBootstrap -->|"bootstrap()"| PrefillKVSender
    
    DecodeKVReceiver -.->|"Fetch metadata"| BootstrapServer
    DecodePrealloc -->|"poll_and_all_reduce"| DecodeKVReceiver
    DecodeKVReceiver -.->|"KV transfer"| PrefillKVSender
    
    PrefillKVMgr -.->|"Manage buffers"| PrefillKVSender
    DecodeKVMgr -.->|"Manage buffers"| DecodeKVReceiver
```
Sources: [docs/en/advanced/pd-disaggregation.md:3-52](), [docs/zh/advanced/pd-disaggregation.md:31-52]()

Title: "Execution Data Flow Mapping"
```mermaid
graph LR
    subgraph Request_Lifecycle
        A["RolloutBatch"] --> B["SlimeRouter"]
        B --> C["PrefillScheduler"]
        C --> D["CommonKVSender"]
        D --> E["MooncakeKVManager"]
        E --> F["DecodeKVReceiver"]
        F --> G["DecodeScheduler"]
    end
```
Sources: [docs/en/advanced/pd-disaggregation.md:3-52](), [tests/test_glm4.7_30B_A3B_pd_mooncake.py:30-55]()

## Bootstrap and KV Transfer Protocol

The bootstrap protocol synchronizes metadata between the prefill and decode groups before data movement.

### Bootstrap Coordination
1.  **Registration**: Prefill servers register their TP/DP rank and port information with the `CommonKVBootstrapServer`.
2.  **Discovery**: Decode servers query the bootstrap server for a specific `bootstrap_room` to retrieve the source prefill engine's configuration.
3.  **Buffer Setup**: The `DecodePreallocQueue` allocates memory for the incoming KV cache and registers it with the engine.

### Request State Machine
Requests move through statuses tracked via `KVPoll`:

| State | Entity | Description |
| :--- | :--- | :--- |
| `Bootstrapping` | Both | Metadata exchange via `CommonKVBootstrapServer`. |
| `WaitingForInput` | Decode | Memory is ready; waiting for prefill to initiate the push. |
| `Transferring` | Both | Active RDMA/RPC data movement. |
| `Success` | Both | KV cache integrated; request moved to decode `waiting_queue`. |

The sequence below illustrates the interaction between code classes during bootstrap and transfer.

Title: "PD Disaggregation Bootstrap Sequence"
```mermaid
sequenceDiagram
    participant P as "CommonKVSender"
    participant B as "CommonKVBootstrapServer"
    participant D as "CommonKVReceiver"
    
    Note over P: "Prefill phase complete"
    P->>B: "POST /route (metadata)"
    
    Note over D: "Request in DecodePreallocQueue"
    D->>B: "GET /bootstrap_info"
    B-->>D: "Return prefill rank & config"
    
    D->>D: "_register_kv_args()"
    Note right of D: "Status = WaitingForInput"
    
    P->>D: "Data Transfer (RDMA/RPC)"
    Note right of D: "Status = Transferring"
    
    D->>D: "set_bootstrap_done_time()"
```
Sources: [docs/en/advanced/pd-disaggregation.md:3-52](), [tests/test_glm4.7_30B_A3B_pd_mooncake.py:30-55]()

## Lifecycle Management, Backends, and Operational Notes

slime configurations support specific mechanisms to handle alternate transfer backends and multi-turn agent optimization in disaggregated environments [docs/en/advanced/pd-disaggregation.md:75-82]().

### Mooncake KV Manager and Backends
The `MooncakeKVManager` handles the underlying transfer blocks when `disaggregation_transfer_backend` is configured as `"mooncake"` [tests/test_glm4.7_30B_A3B_pd_mooncake.py:40](). When setting up SGLang configs via YAML, parameters such as `chunked_prefill_size` or `mem_fraction_static` can be overridden per server group [docs/en/advanced/pd-disaggregation.md:37-52]().

### EPD Disaggregation and Server Groups
The `ServerGroupConfig` class defines `worker_type` as one of `"regular"`, `"prefill"`, `"decode"`, `"placeholder"`, or `"encoder"` [docs/zh/advanced/pd-disaggregation.md:31-52](). Encoder engines can be configured to manage specialized encoder workloads prior to prefill processing [docs/zh/advanced/pd-disaggregation.md:31-52]().

### Operational Best Practices for RL
- For new complex deployments, prefer `--sglang-config` over `--prefill-num-servers` [docs/en/advanced/pd-disaggregation.md:77]()
- Use router session affinity for multi-turn agents so turns from the same sample can reuse prefix cache [docs/en/advanced/pd-disaggregation.md:78]().
- Keep `--rollout-num-gpus` equal to the total GPUs described by the SGLang config [docs/en/advanced/pd-disaggregation.md:79]().
- Do not mix `regular` workers with `prefill`/`decode` workers inside the same model entry [docs/en/advanced/pd-disaggregation.md:80]().
- Tune prefill and decode TP separately when prompt processing and token generation have different bottlenecks [docs/en/advanced/pd-disaggregation.md:81]().

Sources: [docs/en/advanced/pd-disaggregation.md:31-82](), [docs/zh/advanced/pd-disaggregation.md:31-52](), [tests/test_glm4.7_30B_A3B_pd_mooncake.py:30-55]()

---

# Page: NSA and Context Parallelism

# NSA and Context Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/cp_utils.py](slime/backends/megatron_utils/cp_utils.py)
- [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py)
- [slime/utils/reloadable_process_group.py](slime/utils/reloadable_process_group.py)
- [slime_plugins/models/glm5/glm5.py](slime_plugins/models/glm5/glm5.py)
- [slime_plugins/models/glm5/ops/indexer.py](slime_plugins/models/glm5/ops/indexer.py)
- [slime_plugins/models/hf_attention.py](slime_plugins/models/hf_attention.py)
- [slime_plugins/models/qwen3_5.py](slime_plugins/models/qwen3_5.py)
- [slime_plugins/models/qwen3_next.py](slime_plugins/models/qwen3_next.py)
- [tests/test_qwen3_linear_attention_cu_seqlens.py](tests/test_qwen3_linear_attention_cu_seqlens.py)
- [tests/test_reloadable_process_group_megatron_bindings.py](tests/test_reloadable_process_group_megatron_bindings.py)
- [tests/test_reloadable_process_group_world.py](tests/test_reloadable_process_group_world.py)

</details>



This page details the implementation of **Non-Sequential Attention (NSA)**, **Context Parallelism (CP)**, and dynamic sequence scheduling within the slime framework. These mechanisms enable efficient training and inference for long-context models through sparse attention indexers `[slime/backends/megatron_utils/cp_utils.py:13-51]`, sequence chunking, CP-aware loss reduction `[slime/backends/megatron_utils/cp_utils.py:54-140]`, and specialized indexer operations `[slime_plugins/models/glm5/ops/indexer.py:22-125]`.

Sources: `[slime/backends/megatron_utils/cp_utils.py:13-140]`, `[slime_plugins/models/glm5/ops/indexer.py:22-125]`

## Overview

Non-Sequential Attention (NSA) and Dynamic Sparse Attention (DSA) utilize learned indexing projections and quantization wrappers to select and weigh key-value pairs selectively. In slime, NSA parameters are structurally identified and integrated with SGLang FP8 acceleration kernels `[slime_plugins/models/glm5/glm5.py:53-104]`. Context Parallelism (CP) distributes a sequence across multiple devices within a process group, managed via chunk offset calculations, all-gather reconstructions, and exact loss-invariance reductions `[slime/backends/megatron_utils/cp_utils.py:13-178]`.

Sources: `[slime/backends/megatron_utils/cp_utils.py:13-178]`, `[slime_plugins/models/glm5/glm5.py:53-104]`

## NSA Indexer Implementation and Parameter Identification

The indexer infrastructure computes DSA/NSA routing scores using custom autograd functions and backend-specific fused kernels `[slime_plugins/models/glm5/ops/indexer.py:22-177]`.

### Indexer Functions and FP8 Alignment
- **`IndexerFunction`**: A PyTorch `torch.autograd.Function` defined in `slime_plugins/models/glm5/ops/indexer.py` that executes the forward pass via `_sglang_fp8_indexer_logits` or `indexer_fwd_interface`, applies invalid padding via `pytorch_topk_with_invalid_padding`, extracts scores, and runs `indexer_bwd_interface` during backpropagation `[slime_plugins/models/glm5/ops/indexer.py:84-177]`.
- **`_get_sglang_indexer_head_weights` and `_SGLangIndexerHeadWeights`**: Handle FP8-aligned indexer head weights and DeepGEMM matrix multiplications when `MEGATRON_USE_SGLANG_FP8_INDEXER=1` is active `[slime_plugins/models/glm5/glm5.py:53-104]`.

Title: "Indexer Implementation Code Entity Space"
```mermaid
graph TD
    subgraph "IndexerSpace [slime_plugins/models/glm5/ops/indexer.py]"
        A["IndexerFunction.forward"] --> B["_sglang_fp8_indexer_logits"]
        A --> C["indexer_fwd_interface"]
        A --> D["pytorch_topk_with_invalid_padding"]
        A --> E["pytorch_extract_topk_scores"]
        F["IndexerFunction.backward"] --> G["indexer_bwd_interface"]
    end
    subgraph "Glm5ModelSpace [slime_plugins/models/glm5/glm5.py]"
        H["_get_sglang_indexer_head_weights"] --> I["_SGLangIndexerHeadWeights.apply"]
        I --> J["deep_gemm_wrapper.gemm_nt_bf16bf16f32"]
    end
```
Sources: `[slime_plugins/models/glm5/glm5.py:53-104]`, `[slime_plugins/models/glm5/ops/indexer.py:84-177]`

## Context Parallelism Slicing and Sequence Offsets

The `slime.backends.megatron_utils.cp_utils` module handles sequence chunking and tensor reconstruction across context-parallel ranks `[slime/backends/megatron_utils/cp_utils.py:13-178]`.

### Chunk Offsets and All-Gather Reconstruction
- **`get_logits_and_tokens_offset_with_cp`**: Computes prompt length, chunk size, and boundaries for two chunks per CP rank given `total_length` and `response_length` `[slime/backends/megatron_utils/cp_utils.py:13-51]`.
- **`all_gather_with_cp`**: Gathers sharded tensors across all ranks in the context parallel group and reconstructs the full response sequence using token offset calculations `[slime/backends/megatron_utils/cp_utils.py:142-178]`.

Title: "Context Parallel Utilities Code Entity Space"
```mermaid
graph TD
    subgraph "CpUtilsSpace [slime/backends/megatron_utils/cp_utils.py]"
        A["get_logits_and_tokens_offset_with_cp"] --> B["mpu.get_context_parallel_rank"]
        A --> C["mpu.get_context_parallel_world_size"]
        D["all_gather_with_cp"] --> E["mpu.get_context_parallel_group"]
        D --> F["get_logits_and_tokens_offset_with_cp"]
        G["get_sum_of_sample_mean"] --> H["get_logits_and_tokens_offset_with_cp"]
    end
```
Sources: `[slime/backends/megatron_utils/cp_utils.py:13-178]`

## CP-Aware Loss Reduction and Numerical Invariance

When Context Parallelism (`cp_size > 1`) is active, sequence tensors are sharded across CP ranks. Slime maintains numerical invariance through specialized loss reducers and pre-computed denominators `[slime/backends/megatron_utils/cp_utils.py:54-140]`.

### Per-Rollout Mean Reducer and Sibling Aggregation
- **`get_sum_of_sample_mean`**: Calculates token-weighted sample means or raw token sums for context parallelism `[slime/backends/megatron_utils/cp_utils.py:54-140]`. When `cp_size > 1`, it adjusts loss masks according to `get_logits_and_tokens_offset_with_cp` for both sequence chunks before splitting and aggregating tensor outputs `[slime/backends/megatron_utils/cp_utils.py:101-138]`.

Title: "CP-Aware Loss Reduction Flow"
```mermaid
graph TD
    subgraph "CpUtilsLossSpace [slime/backends/megatron_utils/cp_utils.py]"
        A["get_sum_of_sample_mean"] --> B{"cp_size == 1?"}
        B -- Yes --> C["ComputeStandardSampleMean"]
        B -- No --> D["get_logits_and_tokens_offset_with_cp"]
        D --> E["ExtractChunkedLossMasks"]
        E --> F["SplitTensorsByChunkLengths"]
        F --> G["ReturnSumOfSampleMeanOrTokens"]
    end
```
Sources: `[slime/backends/megatron_utils/cp_utils.py:54-140]`

---

# Page: Multi-Model Deployment

# Multi-Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/sglang_utils/deployment.py](slime/backends/sglang_utils/deployment.py)
- [slime/backends/sglang_utils/disaggregation.py](slime/backends/sglang_utils/disaggregation.py)
- [slime/backends/sglang_utils/sglang_config.py](slime/backends/sglang_utils/sglang_config.py)
- [tests/test_qwen2.5_0.5B_sglang_config.py](tests/test_qwen2.5_0.5B_sglang_config.py)
- [tests/test_qwen2.5_0.5B_sglang_config_distributed.py](tests/test_qwen2.5_0.5B_sglang_config_distributed.py)
- [tests/test_sglang_config_mixed_offload.py](tests/test_sglang_config_mixed_offload.py)
- [tests/test_sglang_config_mixed_offload_ft.py](tests/test_sglang_config_mixed_offload_ft.py)

</details>



This page documents the SGLang multi-model deployment system in `slime`, which allows serving multiple models simultaneously (e.g., actor, reference, reward) with independent configurations, routing layers, and granular weight update controls. 

Sources: [slime/backends/sglang_utils/sglang_config.py:1-168](), [slime/backends/sglang_utils/deployment.py:79-146]()

## Overview

The multi-model deployment system enables running multiple distinct models in parallel via `--sglang-config <path.yaml>`, each equipped with its own:
- **Dedicated router**: Models are isolated at the routing layer (`sglang_router`), allowing independent load balancing and fault tolerance [slime/backends/sglang_utils/sglang_config.py:142-144](), [slime/backends/sglang_utils/deployment.py:18-62]().
- **Independent server groups**: Different groups within a model can have distinct tensor parallelism (TP) sizes, worker types (`prefill`, `decode`, `regular`, `encoder`, `placeholder`), and SGLang server argument overrides [slime/backends/sglang_utils/sglang_config.py:31-34]().
- **Selective weight update control**: Only models with `update_weights: true` receive weight updates from training. Frozen models (reference, reward, etc.) are served as-is or loaded from disk via `update_weights_from_disk` [slime/backends/sglang_utils/sglang_config.py:54-59](), [tests/test_sglang_config_mixed_offload.py:1-14]().
- **Per-model or per-group overrides**: Support for specific SGLang `ServerArgs` field overrides applied on top of base CLI arguments [slime/backends/sglang_utils/sglang_config.py:26-28]().

Sources: [slime/backends/sglang_utils/sglang_config.py:11-153](), [tests/test_qwen2.5_0.5B_sglang_config.py:105](), [tests/test_sglang_config_mixed_offload.py:28-40]()

## Configuration Format and YAML Schema

Multi-model deployments are defined in a YAML file containing a top-level `sglang` list. Each entry configures a distinct model instance.

```yaml
sglang:
  - name: actor
    model_path: /path/to/actor_checkpoint  # Optional, defaults to --hf-checkpoint
    update_weights: true                    # Receives training weight updates
    num_gpus_per_engine: 4                  # Default TP for this model's groups
    server_groups:
      - worker_type: regular
        num_gpus: 8
        num_gpus_per_engine: 4              # Can override model-level default
      
  - name: ref
    model_path: /path/to/ref_checkpoint
    update_weights: false                   # Frozen, no weight updates
    server_groups:
      - worker_type: regular
        num_gpus: 4
        num_gpus_per_engine: 2
        overrides:
          mem_fraction_static: 0.85         # SGLang ServerArgs overrides
```

### Field Reference Table

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `name` | Unique identifier for the model. Used as the key in `args.sglang_model_routers`. | [slime/backends/sglang_utils/deployment.py:145]() |
| `model_path` | HF checkpoint path. All server groups within a model must share the same path. | [slime/backends/sglang_utils/sglang_config.py:79-85]() |
| `update_weights` | Whether to sync weights from training. Auto-infers to `True` if `model_path` matches `args.hf_checkpoint`, otherwise `False`. | [slime/backends/sglang_utils/sglang_config.py:91-100]() |
| `worker_type` | Specifies engine role: `regular`, `prefill`, `decode`, `placeholder`, or `encoder`. | [slime/backends/sglang_utils/sglang_config.py:37-40]() |
| `num_gpus` | Total GPUs allocated to the specific server group. | [slime/backends/sglang_utils/sglang_config.py:32]() |
| `num_gpus_per_engine` | GPUs per engine instance, overriding model-level or global `--rollout-num-gpus-per-engine`. | [slime/backends/sglang_utils/sglang_config.py:24-25]() |
| `overrides` | Dictionary of `ServerArgs` applied on top of `--sglang-*` CLI args. | [slime/backends/sglang_utils/sglang_config.py:26-28]() |

Sources: [slime/backends/sglang_utils/sglang_config.py:11-42](), [slime/backends/sglang_utils/sglang_config.py:45-113](), [slime/backends/sglang_utils/deployment.py:145]()

## Configuration Data Structures and Hierarchy

The configuration system relies on three primary dataclasses defined in `slime/backends/sglang_utils/sglang_config.py`: `SglangConfig`, `ModelConfig`, and `ServerGroupConfig`.

### SglangConfig Hierarchy and Code Mapping
```mermaid
graph TD
    SglangConfig["SglangConfig.from_yaml(path)"] --> ModelConfigActor["ModelConfig(name='actor')"]
    SglangConfig --> ModelConfigRef["ModelConfig(name='ref')"]
    
    ModelConfigActor --> ServerGroupConfigPrefill["ServerGroupConfig(worker_type='prefill')"]
    ModelConfigActor --> ServerGroupConfigDecode["ServerGroupConfig(worker_type='decode')"]
    ModelConfigRef --> ServerGroupConfigRegular["ServerGroupConfig(worker_type='regular')"]
```
Sources: [slime/backends/sglang_utils/sglang_config.py:11-168]()

### Class Implementations
- `SglangConfig`: Top-level container loaded via `SglangConfig.from_yaml(path)`. Validates the presence of the `sglang` key and accepts `engine_groups` as a backward-compatible alias for `server_groups` [slime/backends/sglang_utils/sglang_config.py:116-168](). It provides the `total_num_gpus` property summing GPUs across all models [slime/backends/sglang_utils/sglang_config.py:111-112]().
- `ModelConfig`: Represents a single model configuration. Its `resolve(args)` method propagates model-level defaults to group-level attributes, injects `model_path` into overrides, validates that all server groups within the model share a single `model_path`, and auto-infers `update_weights` [slime/backends/sglang_utils/sglang_config.py:45-101]().
- `ServerGroupConfig`: Validates `worker_type` (`regular`, `prefill`, `decode`, `placeholder`, `encoder`) and ensures `num_gpus > 0` [slime/backends/sglang_utils/sglang_config.py:12-42]().

Sources: [slime/backends/sglang_utils/sglang_config.py:11-168]()

## Runtime Architecture and Data Flow

When `start_rollout_servers` initializes, it resolves the configuration, provisions placement groups, launches routers, and spawns server groups across models.

### Multi-Model Deployment Entity and Code Mapping
```mermaid
graph TD
    subgraph "OrchestrationLayer"
        deployment_start_rollout_servers["deployment.start_rollout_servers"]
        resolve_cfg["sglang_config.resolve_sglang_config"]
        model_resolve["ModelConfig.resolve"]
        deployment_start_rollout_servers --> resolve_cfg
        resolve_cfg --> model_resolve
    end

    subgraph "PlacementAndEngineLayer"
        placement["ServerGroupPlacement"]
        group["ServerGroup"]
        engine["SGLangEngine Ray Actor"]
        model_resolve --> placement
        placement --> group
        group --> engine
    end

    subgraph "RouterLayer"
        start_router["deployment._start_router"]
        router_args["sglang_router.RouterArgs"]
        model_resolve --> start_router
        start_router --> router_args
    end
```
Sources: [slime/backends/sglang_utils/deployment.py:79-146](), [slime/backends/sglang_utils/disaggregation.py:1-74]()

### End-to-End Data Flow
1. **Config Resolution**: `start_rollout_servers(args, pg)` invokes `resolve_sglang_config(args)` to parse the YAML file [slime/backends/sglang_utils/deployment.py:79-84]().
2. **Placement Setup**: A `ServerGroupPlacement` instance manages GPU assignment across placement group bundles, taking into account colocated Megatron training ranks [slime/backends/sglang_utils/deployment.py:85-90]().
3. **Model Iteration**: For each `ModelConfig`:
   - `model_config.resolve(args)` normalizes paths and defaults [slime/backends/sglang_utils/deployment.py:96]().
   - `_start_router()` launches an independent `sglang-router` process with unique host/port bindings [slime/backends/sglang_utils/deployment.py:101-105]().
   - Depending on disaggregation flags (`has_encoder_disaggregation` or `has_pd_disaggregation`), `start_epd_server_groups` or `start_pd_server_groups` coordinates multi-stage engine startup (e.g. injecting `encoder_urls` into prefill groups) [slime/backends/sglang_utils/deployment.py:111-126](), [slime/backends/sglang_utils/disaggregation.py:14-74]().
4. **Registry Populating**: The resulting routers and servers are mapped into `args.sglang_model_routers` [slime/backends/sglang_utils/deployment.py:145]().

Sources: [slime/backends/sglang_utils/deployment.py:79-146](), [slime/backends/sglang_utils/disaggregation.py:1-74]()

## Common Deployment Patterns

### Pattern 1: Actor + Frozen Reference
Deploys an updatable actor model and a frozen reference model sharing the GPU cluster in colocated mode [tests/test_sglang_config_mixed_offload.py:1-40]().

```yaml
sglang:
  - name: actor
    update_weights: true
    server_groups:
      - worker_type: regular
        num_gpus: 4
        num_gpus_per_engine: 1
  - name: ref
    update_weights: false
    server_groups:
      - worker_type: regular
        num_gpus: 4
        num_gpus_per_engine: 1
```
Sources: [tests/test_sglang_config_mixed_offload.py:24-38]()

### Pattern 2: Prefill-Decode (PD) Disaggregation
Separates prefill and decode phases into dedicated server groups with differing TP sizes to handle compute-bound prefill and memory-bandwidth-bound decode independently [slime/backends/sglang_utils/sglang_config.py:129-134](), [slime/backends/sglang_utils/disaggregation.py:14-29]().

```yaml
sglang:
  - name: actor
    server_groups:
      - worker_type: prefill
        num_gpus: 4
        num_gpus_per_engine: 2
      - worker_type: decode
        num_gpus: 12
        num_gpus_per_engine: 4
```
Sources: [slime/backends/sglang_utils/sglang_config.py:129-134]()

### Pattern 3: EPD (Encoder-Prefill-Decode) Disaggregation
For multimodal workloads (e.g., Vision-Language Models), `encoder` engines are started first, and their HTTP endpoints are injected into prefill groups as `encoder_urls` [slime/backends/sglang_utils/sglang_config.py:16-22](), [slime/backends/sglang_utils/disaggregation.py:32-74]().

```yaml
sglang:
  - name: actor
    server_groups:
      - worker_type: encoder
        num_gpus: 2
      - worker_type: prefill
        num_gpus: 4
      - worker_type: decode
        num_gpus: 8
```
Sources: [slime/backends/sglang_utils/sglang_config.py:16-22](), [slime/backends/sglang_utils/disaggregation.py:32-74]()

### Pattern 4: Placeholder Groups
`placeholder` worker types reserve GPU slots in the placement group without spawning Ray actors or engines, allowing precise resource partitioning for training backends [slime/backends/sglang_utils/sglang_config.py:18-19](), [slime/backends/sglang_utils/engine_group.py:139-145]().

```yaml
sglang:
  - name: actor
    server_groups:
      - worker_type: regular
        num_gpus: 6
        num_gpus_per_engine: 2
      - worker_type: placeholder
        num_gpus: 2
```
Sources: [slime/backends/sglang_utils/sglang_config.py:16-19](), [tests/test_qwen2.5_0.5B_sglang_config.py:14-26]()

---

# Page: Fault Tolerance and Health Monitoring

# Fault Tolerance and Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/fault-tolerance.md](docs/en/advanced/fault-tolerance.md)
- [docs/zh/advanced/fault-tolerance.md](docs/zh/advanced/fault-tolerance.md)
- [examples/coding_agent_rl/run_qwen38_27b_fully_async.sh](examples/coding_agent_rl/run_qwen38_27b_fully_async.sh)
- [examples/coding_agent_rl/sunabako_sandbox.py](examples/coding_agent_rl/sunabako_sandbox.py)
- [slime/ray/training_recovery.py](slime/ray/training_recovery.py)
- [tests/agent_e2e_helpers.py](tests/agent_e2e_helpers.py)
- [tests/test_agent/test_sunabako_provider.py](tests/test_agent/test_sunabako_provider.py)
- [tests/test_agent/test_swe_workspace_diff.py](tests/test_agent/test_swe_workspace_diff.py)
- [tests/test_rollout_manager_recovery.py](tests/test_rollout_manager_recovery.py)
- [tests/test_training_recovery.py](tests/test_training_recovery.py)

</details>



## Purpose and Scope

This page documents SLIME's fault tolerance and health monitoring system, which enables robust distributed training by automatically detecting and recovering from SGLang engine failures during rollout generation. This system is essential for long-running RL training jobs where individual inference engines may crash, hang, or become unresponsive due to hardware errors or memory pressure. 

The system provides background health polling, actor lifecycle management via `RolloutHealthMonitor` [slime/utils/health_monitor.py:10-154](), cluster persistence through detached Ray actors (`ServingCluster`), and seamless weight synchronization for recovered engines [docs/en/advanced/fault-tolerance.md:57-75](), [docs/zh/advanced/fault-tolerance.md:57-77](), as well as trainer state preservation via `TrainingRecovery` [slime/ray/training_recovery.py:1-180]().

Sources: [slime/utils/health_monitor.py:10-154](), [slime/ray/training_recovery.py:1-180](), [docs/en/advanced/fault-tolerance.md:57-75](), [docs/zh/advanced/fault-tolerance.md:57-77]()

---

## System Overview

The fault tolerance system provides automatic detection and recovery of failed SGLang engines and crashed training processes through several architectural layers:

- **Background Health Monitoring**: The `RolloutHealthMonitor` thread periodically polls engine health endpoints using asynchronous Ray calls [slime/utils/health_monitor.py:130-154]().
- **Dead Worker Quarantine**: Failed engines are quarantined via `retire_engine` to prevent the system from sending them further rollout generation tasks [slime/utils/health_monitor.py:153-154]().
- **Cluster Persistence**: The `ServingCluster` acts as a detached Ray actor that outlives individual training jobs, allowing new training jobs to reattach to existing SGLang engines after a Megatron crash or OOM [docs/en/advanced/fault-tolerance.md:57-77](), [docs/zh/advanced/fault-tolerance.md:57-77]().
- **State Recovery**: `TrainingRecovery` [slime/ray/training_recovery.py:175-180]() and `RolloutManager` coordinate checkpoint boundaries, retry queues, and sample repartitioning [docs/en/advanced/fault-tolerance.md:70-75](), [docs/zh/advanced/fault-tolerance.md:70-75]().

**Key Components & Code Entities**:
- `RolloutHealthMonitor` (`slime/utils/health_monitor.py`): Manages the background health polling thread, pause/resume states, and check intervals [slime/utils/health_monitor.py:10-34]().
- `ServingCluster`: A detached Ray actor managing routers, SGLang engines, GPU allocations, and update locks [docs/en/advanced/fault-tolerance.md:70-72](), [docs/zh/advanced/fault-tolerance.md:70-72]().
- `TrainingRecovery` (`slime/ray/training_recovery.py`): Tracks model checkpoint boundaries, validates resumed configurations via `retained_rollout_configuration`, and manages session naming via `training_session_name` [slime/ray/training_recovery.py:60-173]().
- `RolloutManager` (`slime/ray/rollout.py`): Orchestrates generation, data reading, and sample conversions [docs/en/advanced/fault-tolerance.md:73](), [docs/zh/advanced/fault-tolerance.md:73]().

Sources: [slime/utils/health_monitor.py:10-34](), [slime/ray/training_recovery.py:60-180](), [docs/en/advanced/fault-tolerance.md:57-77](), [docs/zh/advanced/fault-tolerance.md:57-77]()

---

## Fault Tolerance Architecture

Title: "Fault Detection and Serving Persistence Architecture"

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        HealthMonitor["Health Monitor Thread"]
        ServingClusterSys["Serving Cluster Actor"]
        EngineWorker["SGLang Engine Worker"]
        RecoveryManager["Training Recovery State"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        RolloutHealthMonitorClass["RolloutHealthMonitor<br>(slime/utils/health_monitor.py)"]
        ServerGroupClass["ServerGroup<br>(slime/ray/rollout.py)"]
        HealthGenerateMethod["health_generate()<br>(Engine RPC)"]
        RetireEngineMethod["retire_engine()<br>(ServerGroup)"]
        TrainingRecoveryClass["TrainingRecovery<br>(slime/ray/training_recovery.py)"]
    end

    HealthMonitor --> RolloutHealthMonitorClass
    ServingClusterSys --> ServerGroupClass
    EngineWorker --> HealthGenerateMethod
    RecoveryManager --> TrainingRecoveryClass

    RolloutHealthMonitorClass -- "invokes" --> HealthGenerateMethod
    RolloutHealthMonitorClass -- "triggers on failure" --> RetireEngineMethod
    RetireEngineMethod -- "updates" --> ServerGroupClass
    TrainingRecoveryClass -- "manages" --> SessionNameFunc["training_session_name()<br>(slime/ray/training_recovery.py)"]
```

**Diagram: Mapping Natural Language Concepts to Code Entities**

Sources: [slime/utils/health_monitor.py:10-154](), [slime/ray/training_recovery.py:60-180](), [docs/en/advanced/fault-tolerance.md:57-77](), [docs/zh/advanced/fault-tolerance.md:57-77]()

---

## RolloutHealthMonitor Implementation

The `RolloutHealthMonitor` is a stateful thread that manages the lifecycle of health checks for a specific `ServerGroup` [slime/utils/health_monitor.py:23-35]().

### Lifecycle Management
The monitor supports pausing and resuming, which is critical because health checks cannot be performed when engines are offloaded from GPU memory during the training phase [slime/utils/health_monitor.py:12-19]().

- `start()`: Initializes the `threading.Thread` and starts it in a paused state [slime/utils/health_monitor.py:36-60]().
- `pause()`: Sets `_pause_event` and waits for in-flight health checks to finish [slime/utils/health_monitor.py:79-87]().
- `resume()`: Clears `_pause_event` and resets the first-wait grace period [slime/utils/health_monitor.py:88-93]().
- `stop()`: Terminates the thread cleanly during system disposal [slime/utils/health_monitor.py:62-78]().

### Health Check Execution
The background loop (`_health_monitor_loop`) coordinates polling intervals, warmup delays (`_check_first_wait`), and concurrent probes across all active engines [slime/utils/health_monitor.py:94-154]().

| Feature | Description | Code Attribute / Argument |
| :--- | :--- | :--- |
| **Check Interval** | Time between background polling rounds [slime/utils/health_monitor.py:30]() | `--rollout-health-check-interval` |
| **Timeout** | Max time to wait for a health response [slime/utils/health_monitor.py:31]() | `--rollout-health-check-timeout` |
| **First Wait** | Initial delay after resume for MoE/JIT warmup [slime/utils/health_monitor.py:32]() | `--rollout-health-check-first-wait` |

Sources: [slime/utils/health_monitor.py:23-154]()

---

## Data Flow: Health Polling to Engine Retirement

Title: "Health Check Execution and Retirement Sequence"

```mermaid
sequenceDiagram
    participant RolloutHealthMonitor as RolloutHealthMonitor<br>(slime/utils/health_monitor.py)
    participant SGLangEngine as SGLangEngine
    participant ServerGroup as ServerGroup

    Note over RolloutHealthMonitor: "_health_monitor_loop()"
    RolloutHealthMonitor->>SGLangEngine: "engine.health_generate.remote(timeout)"
    activate SGLangEngine
    
    alt Success Path
        SGLangEngine-->>RolloutHealthMonitor: "Return OK"
        Note over RolloutHealthMonitor: "Health check passed"
    else Timeout or Error Path
        SGLangEngine-->>RolloutHealthMonitor: "Ray / HTTP Exception"
        deactivate SGLangEngine
        Note over RolloutHealthMonitor: "_run_health_checks catches error"
        RolloutHealthMonitor->>ServerGroup: "retire_engine(rollout_engine_id, timeout)"
        Note over ServerGroup: "Quarantine dead worker"
    end
```

**Diagram: Health Check and Retirement Sequence**

Sources: [slime/utils/health_monitor.py:130-154]()

---

## Megatron Failure Recovery and Cluster Persistence

When a training-side failure occurs (such as a Megatron OOM), the Ray cluster and serving infrastructure can be preserved [docs/en/advanced/fault-tolerance.md:7-9](), [docs/zh/advanced/fault-tolerance.md:7-9](). 

### Recovery Mechanics and Session Identification
- **Session Identification**: `training_session_name` in `slime/ray/training_recovery.py` derives a stable actor name from storage paths, explicit arguments (`--rollout-session-id`), or serialized configurations (`retained_rollout_configuration`) [slime/ray/training_recovery.py:60-173]().
- **Checkpoint & Recovery Configuration**: `configure_recovery_checkpoint` ensures `torch_dist` checkpoint formats are enabled with fully parallel save and reshardable optimizer options when recovery is active [slime/ray/training_recovery.py:47-58]().
- **State Replay**: `TrainingRecovery` restores the last successfully saved model checkpoint, RNG state, and scheduler progress, replaying batches that completed generation but whose updates were not saved [docs/en/advanced/fault-tolerance.md:50-54](), [docs/zh/advanced/fault-tolerance.md:50-54]().
- **Worker Reattachment**: Retained SGLang engines maintain their state and weights, and serving version numbers continue to increment across restarts [docs/en/advanced/fault-tolerance.md:45-53](), [docs/zh/advanced/fault-tolerance.md:45-53]().

Sources: [slime/ray/training_recovery.py:29-180](), [docs/en/advanced/fault-tolerance.md:7-68](), [docs/zh/advanced/fault-tolerance.md:7-68]()

---

## Debug and Replay Path

To isolate training issues from rollout failures during recovery or debugging, slime provides standalone operational flags:

- `--debug-rollout-only`: Initializes only the rollout serving cluster and generates data without running training [docs/en/advanced/fault-tolerance.md:116](), [docs/zh/advanced/fault-tolerance.md:116]()
- `--save-debug-rollout-data`: Persists rollout samples to disk for offline inspection or testing [docs/en/advanced/fault-tolerance.md:117](), [docs/zh/advanced/fault-tolerance.md:117]()
- `--load-debug-rollout-data`: Replays previously saved rollout data, bypassing SGLang initialization [docs/en/advanced/fault-tolerance.md:118](), [docs/zh/advanced/fault-tolerance.md:118]()
- `--debug-train-only`: Initializes training-side execution logic without launching rollout engines [docs/en/advanced/fault-tolerance.md:119](), [docs/zh/advanced/fault-tolerance.md:119]()

Sources: [docs/en/advanced/fault-tolerance.md:114-121](), [docs/zh/advanced/fault-tolerance.md:114-121]()

---

# Page: Speculative Decoding

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/speculative-decoding.md](docs/en/advanced/speculative-decoding.md)
- [docs/zh/advanced/speculative-decoding.md](docs/zh/advanced/speculative-decoding.md)

</details>



Speculative decoding is a performance optimization designed to accelerate the rollout (inference) phase of Reinforcement Learning within the `slime` framework [docs/en/advanced/speculative-decoding.md:1-4](). By leveraging a lightweight draft model or built-in multi-token prediction (MTP) heads to predict multiple future tokens, which are subsequently verified in parallel by the larger target model, the system reduces the number of expensive target model forward passes [docs/en/advanced/speculative-decoding.md:1-4](). Slime supports **EAGLE-based** speculative decoding for models with MTP layers and provides an **Online SFT** mechanism to keep draft models synchronized with the evolving policy during RL training [docs/en/advanced/speculative-decoding.md:60-68]().

Sources: `[docs/en/advanced/speculative-decoding.md:1-4]`, `[docs/en/advanced/speculative-decoding.md:60-68]`

---

## Acceleration with EAGLE and MTP

For model families featuring MTP architectures (such as GLM-4.7, DeepSeek-V3/R1, and MiMo), speculative decoding can be enabled by configuring SGLang rollout engine parameters via command-line arguments [docs/en/advanced/speculative-decoding.md:5-14]().

### Configuration Parameters

| Parameter | Description | Example Value |
| :--- | :--- | :--- |
| `--sglang-speculative-algorithm` | The speculative decoding algorithm to use (e.g., EAGLE). | `EAGLE` [docs/en/advanced/speculative-decoding.md:10]() |
| `--sglang-speculative-num-steps` | Number of look-ahead steps for the draft model. | `3` [docs/en/advanced/speculative-decoding.md:11]() |
| `--sglang-speculative-eagle-topk` | Top-k sampling for the EAGLE draft head. | `1` [docs/en/advanced/speculative-decoding.md:12]() |
| `--sglang-speculative-num-draft-tokens` | Total number of tokens generated by the draft model per step. | `4` [docs/en/advanced/speculative-decoding.md:13]() |
| `--sglang-speculative-draft-model-path` | Path to an external draft model (if not using built-in MTP layers). | `/your/draft/model/path` [docs/en/advanced/speculative-decoding.md:19]() |

### Verification Mechanics

[EAGLE](https://arxiv.org/abs/2401.15077) uses a lightweight head to propose candidates using target-model features, which are then verified by the target model [docs/en/advanced/speculative-decoding.md:38](). Given a target distribution $p(a)$ and draft distribution $q(a)$, the acceptance probability for a proposed token $a \sim q$ is defined via single-path rejection sampling [docs/en/advanced/speculative-decoding.md:38-42]():

$$\alpha(a)=\min\left(1,\frac{p(a)}{q(a)}\right)$$

Sources: `[docs/en/advanced/speculative-decoding.md:5-22]`, `[docs/en/advanced/speculative-decoding.md:38-42]`

---

## Online SFT for the Draft Model

A primary challenge in RL rollout acceleration via speculative decoding is distribution drift: as the target policy improves through training, the fixed draft model becomes less accurate at predicting policy outputs, leading to reduced verification acceptance rates [docs/en/advanced/speculative-decoding.md:60-62]().

Slime supports online training of MTP layers during RL, updating the draft model in sync with training steps to consistently improve sampling speed [docs/en/advanced/speculative-decoding.md:63-68]().

### Implementation Requirements
1. **Architecture Definition**: Specify MTP layer configuration using `--mtp-num-layers 1` [docs/en/advanced/speculative-decoding.md:67]() during model setup and checkpoint conversion.
2. **Training Activation**: Enable online training flags in the training script:
   - `--enable-mtp-training` [docs/en/advanced/speculative-decoding.md:68]()
   - `--mtp-loss-scaling-factor 0.2` [docs/en/advanced/speculative-decoding.md:69]()
3. **Checkpoint Alignment**: Ensure `torch_dist` conversion scripts include MTP weights [docs/en/advanced/speculative-decoding.md:70-72]().

Sources: `[docs/en/advanced/speculative-decoding.md:60-72]`

---

## Speculative Decoding System Flow

The following diagram illustrates how the training backend (`MegatronTrainRayActor`) and inference engine (`SGLangEngine`) interact to maintain high acceptance rates for speculative decoding through online updates.

### Data Flow for Speculative Training and Inference
```mermaid
graph TD
    subgraph "MegatronTrainBackend"
        MTRA["MegatronTrainRayActor"] -->|"MTPGradients"| MTPL["MTPLayers"]
        MTPL -->|"UpdateWeightFromTensor"| SGL["SGLangEngine"]
        SPEC_ARGS["CLIArgs"] -->|"--enable-mtp-training"| MTRA
    end

    subgraph "SGLangRolloutBackend"
        SGL -->|"DraftStep"| DM["DraftModelMTP"]
        DM -->|"ProposedTokens"| TM["TargetModelVerification"]
        TM -->|"AcceptReject"| STATS["SpecMetrics"]
        SGL_ARGS["CLIArgs"] -->|"--sglang-speculative-algorithm"| SGL
    end

    subgraph "DataPipeline"
        ROLLOUT["RolloutSamples"] -->|"STFLoss"| MTRA
        STATS -->|"Monitoring"| LOGS["WandBLogging"]
    end
```
Sources: `[docs/en/advanced/speculative-decoding.md:5-34]`, `[docs/en/advanced/speculative-decoding.md:60-72]`

---

## Code Entity Mapping

The following diagram bridges natural language concepts of speculative decoding to the specific code entities, classes, and CLI arguments used within the slime framework.

### Speculative Decoding Code Entities
```mermaid
erDiagram
    CLIArguments {
        string enable_mtp "--enable-mtp-training"
        string spec_algo "--sglang-speculative-algorithm"
    }
    MTPConfiguration {
        int mtp_num_layers "--mtp-num-layers"
        float mtp_loss_scaling "--mtp-loss-scaling-factor"
    }
    MegatronTrainRayActor {
        string update_weights "UpdateWeightFromTensor"
        string train_step "MegatronTrainLoop"
    }
    SGLangEngine {
        string speculative_decoding "EAGLEAlgorithm"
        string verification_buffer "TargetVerification"
    }

    CLIArguments ||--|| MTPConfiguration : "configures"
    MTPConfiguration ||--o| MegatronTrainRayActor : "activates_online_sft"
    MegatronTrainRayActor ||--|| SGLangEngine : "syncs_weights"
```
Sources: `[docs/en/advanced/speculative-decoding.md:60-72]`

---

## Usage Example: MiMo-7B

An example configuration utilizing EAGLE speculative decoding and online MTP training can be found in `scripts/run-mimo-7B-rl-eagle.sh` [docs/en/advanced/speculative-decoding.md:5-20]() and `docs/en/advanced/speculative-decoding.md:65-72]().

### Configuration Snippet
```bash
# SGLang Rollout setup
--sglang-speculative-algorithm EAGLE \
--sglang-speculative-num-steps 3 \
--sglang-speculative-eagle-topk 1 \
--sglang-speculative-num-draft-tokens 4 \
--sglang-attention-backend fa3

# Online MTP Training setup
--enable-mtp-training \
--mtp-loss-scaling-factor 0.2
```

Sources: `[docs/en/advanced/speculative-decoding.md:5-22]`, `[docs/en/advanced/speculative-decoding.md:60-72]`

---

# Page: Usage Workflows

# Usage Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/usage.md](docs/en/get_started/usage.md)
- [docs/zh/get_started/usage.md](docs/zh/get_started/usage.md)
- [tests/test_megatron_argument_validation.py](tests/test_megatron_argument_validation.py)

</details>



This page documents common operational workflows for running slime training jobs. It covers the execution flow of the main entry points (`train.py` and `train_async.py`), cluster resource allocation, memory management strategies, evaluation patterns, and distributed resource orchestration. For configuration details, see [Configuration System](#4). For customization hooks, see [Customization and Extension](#13).

Sources: [docs/en/get_started/usage.md:1-25](), [train.py:1-10]()

## Synchronous Training Workflow

The standard synchronous training workflow is implemented in `train.py` [train.py:9-99](). This workflow follows a strict sequential pattern: rollout generation → training → weight update → evaluation, with explicit synchronization points using `ray.get()`.

For deep technical details on `train.py` execution, the rollout-train loop, and checkpoint management, see [Synchronous Training Workflow](#10.1).

### Execution Flow

The `train` function [train.py:9-99]() orchestrates the entire lifecycle:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserScript["Synchronous Training Script"]
        PlacementGroupMgr["Placement Group Manager"]
        RolloutManager["Rollout Engine"]
        ActorGroup["Actor Training Group"]
    end

    subgraph "Code Entity Space"
        TrainFunc["train.py:train"]
        PG["slime/ray/placement_group.py:create_placement_groups"]
        RM["slime/ray/actor_group.py:RolloutManager"]
        Actor["slime/ray/actor_group.py:RayTrainGroup"]
    end

    UserScript --> TrainFunc
    PlacementGroupMgr --> PG
    RolloutManager --> RM
    ActorGroup --> Actor

    TrainFunc --> PG
    PG --> RM
    PG --> Actor
```
Title: "Synchronous Execution Mapping"

Sources: [train.py:9-99](), [slime/ray/placement_group.py:120-137](), [slime/ray/placement_group.py:186-215]()

## Asynchronous Training Workflow

The asynchronous workflow in `train_async.py` overlaps the next rollout's generation with the current training step to maximize GPU utilization. This is achieved by using a background worker pattern, specifically the `AsyncRolloutWorker` [slime/rollout/fully_async_rollout.py:83-100]() which continuously consumes samples from the data buffer and runs generation tasks. This worker keeps a fixed pool of in-flight trajectories across rollout boundaries, preventing the next training step from waiting for the slowest sample [slime/rollout/fully_async_rollout.py:1-27]().

For details on `train_async.py` pipelining, fully async rollouts, and background worker patterns, see [Asynchronous Training Workflow](#10.2).

### Execution Pipeline

The script manages a pipeline of future references to ensure that the Megatron training backend remains saturated while inference generation occurs in parallel [train_async.py:10-81](). Asynchronous training requires separate GPU pools (`args.colocate` set to false) [train_async.py:11]() to avoid memory contention between training and rollout engines.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DataBuffer["Data Buffer"]
        Worker["Async Rollout Worker"]
        InferenceEngine["SGLang Inference Engine"]
        TrainingLoop["Megatron Training Loop"]
    end

    subgraph "Code Entity Space"
        DB["slime.data.transport"]
        AW["slime.rollout.fully_async_rollout:AsyncRolloutWorker"]
        SGL["slime.backends.sglang_utils.sglang_engine:SGLangEngine"]
        Train["train_async.py"]
    end

    DataBuffer --> DB
    Worker --> AW
    InferenceEngine --> SGL
    TrainingLoop --> Train

    DB -->|"get_samples()"| AW
    AW -->|"generate_and_rm_group()"| SGL
    AW -->|"output_queue"| Train
```
Title: "Async Rollout Pipeline Mapping"

Sources: [train_async.py:10-81](), [train_async.py:11](), [slime/rollout/fully_async_rollout.py:1-27](), [slime/rollout/fully_async_rollout.py:41](), [slime/rollout/fully_async_rollout.py:66-67](), [slime/rollout/fully_async_rollout.py:83-100](), [slime/rollout/fully_async_rollout.py:97](), [slime/rollout/fully_async_rollout.py:106](), [slime/rollout/fully_async_rollout.py:164-165]()

## Multi-Node Distributed Deployment

Multi-node deployments use Ray's cluster mode and placement groups to partition compute resources across machines. Cluster resource allocation is governed by CLI parameters such as `--actor-num-nodes`, `--actor-num-gpus-per-node`, `--rollout-num-gpus`, and `--rollout-num-gpus-per-engine` [docs/en/get_started/usage.md:17-24](). The `--colocate` flag can be used to enable co-located training and inference, where training and inference share GPUs, or extra GPUs can be allocated for rollout-only resources [docs/en/get_started/usage.md:28-32]().

For comprehensive guides on Ray cluster setup, multi-node job submission, and hardware topologies, see [Multi-Node Distributed Deployment](#10.3).

### Ray Resource Allocation and Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Driver["Training Driver and Controller"]
        TrainingNode["Training Node Megatron"]
        RolloutNode["Rollout Node SGLang"]
    end

    subgraph "Code Entity Space"
        DriverCode["train.py:train"]
        PG["slime/ray/placement_group.py:create_placement_groups"]
        A0["slime/ray/train_actor.py:MegatronTrainRayActor"]
        RM["slime/ray/actor_group.py:RolloutManager"]
        SGL["slime/backends/sglang_utils/sglang_engine.py:SGLangEngine"]
    end

    Driver --> DriverCode
    TrainingNode --> A0
    RolloutNode --> RM
    RolloutNode --> SGL

    DriverCode --> PG
    PG --> A0
    PG --> RM
```
Title: "Distributed Resource Allocation Bridge"

Sources: [docs/en/get_started/usage.md:16-25](), [docs/en/get_started/usage.md:28-32](), [slime/ray/placement_group.py:120-137](), [slime/ray/actor_group.py:107-129](), [train.py:9-15]()

## Memory Management and Offloading

slime provides memory offloading mechanisms to support colocated training and inference on constrained hardware. Control logic such as `offload_train` handles swapping weights to CPU memory using `torch_memory_saver` hooks [slime/ray/actor_group.py:73-94]() and releasing GPU cache fragmentation [slime/ray/train_actor.py:96-102](). This is particularly relevant when using the `--colocate` flag, which allows training and inference to share GPUs [docs/en/get_started/usage.md:28-32]().

For details on offload/onload cycles, colocated optimizations, and `ReloadableProcessGroup`, see [Memory Management and Offloading](#10.4).

Sources: [train.py:39-47](), [slime/ray/actor_group.py:73-94](), [slime/ray/train_actor.py:96-102](), [docs/en/get_started/usage.md:28-32]()

## Evaluation Workflows

Evaluation tasks can be executed periodically based on `eval_interval` steps or run standalone when rollout counts are set to zero [train.py:36-91](). The evaluation process can be customized by providing a path to a custom evaluation function via `--eval-function-path`.

For configuration details regarding `eval-interval`, custom `eval-function-path`, and multi-task evaluation setups, see [Evaluation Workflows](#10.5).

Sources: [train.py:36-91](), [slime/utils/misc.py:6]()

## WandB Integration and Logging

Metrics tracking combines training loss from Megatron actors with inference-side generation stats, initialized via driver logging and rank-specific process groups [train.py:15](), [slime/ray/train_actor.py:47-73](). This integration provides comprehensive observability into the training process.

For details on WandB initialization, metric namespaces, OpenMetrics, and performance observability, see [WandB Integration and Logging](#10.6).

Sources: [train.py:15](), [slime/ray/train_actor.py:47-73]()

---

# Page: Synchronous Training Workflow

# Synchronous Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This page details the synchronous training workflow implemented in `train.py`, which coordinates rollout generation, actor/critic training, weight synchronization, and checkpoint management in a strictly sequential manner [train.py:13-96](). Each iteration completes rollout collection via `RolloutManager`, trains the model using `RayTrainGroup` and `MegatronTrainRayActor`, updates inference weights, and optionally runs periodic evaluations or checkpoint saves before advancing [train.py:47-101](). This design eliminates concurrency race conditions, making it the robust reference workflow for RL scaling in `slime`.

For overlapped generation and training, see Asynchronous Training Workflow. For distributed GPU memory strategies, see Memory Management and Offloading.

Sources: [train.py:1-132](), [slime/ray/actor_group.py:16-159]()

## Workflow Overview

The synchronous loop coordinates three primary subsystems sequentially per rollout iteration (`rollout_id`):
1. **Rollout Generation**: Invokes `rollout_manager.generate.remote()` to produce a `rollout_data_ref` object store reference [train.py:51]().
2. **Model Training**: Dispatches `async_train()` to `RayTrainGroup` for actors and critics [slime/ray/actor_group.py:148-159]().
3. **Weight Synchronization & Offloading**: Broadcasts updated parameters from rank 0 of `RayTrainGroup` to the rollout inference engines via `actor_model.update_weights()` [train.py:90](), [slime/ray/actor_group.py:148-159]().

### Execution Flow Diagram

Title: "train.py Synchronous Training Execution Flow"
```mermaid
graph TB
    subgraph Initialization ["Initialization Phase"]
        A["parse_args() <br/> slime/utils/arguments.py"] --> B["create_placement_groups(args) <br/> slime/ray/placement_group.py:123"]
        B --> C["create_rollout_manager(args, restore_plan) <br/> slime/ray/placement_group.py"]
        C --> D["create_training_models(args, pgs, rollout_manager) <br/> slime/ray/placement_group.py:180"]
        D --> E["actor_model.update_weights() <br/> slime/ray/actor_group.py"]
    end

    E --> LoopStart{{"for rollout_id in range() <br/> train.py:47"}}

    subgraph RolloutPhase ["Rollout Phase"]
        LoopStart --> F["rollout_manager.eval.remote() <br/> train.py:49"]
        LoopStart --> G["rollout_manager.generate.remote(rollout_id) <br/> train.py:51"]
        G --> H{"args.offload_rollout"}
        H -->|True| I["rollout_manager.offload.remote() <br/> train.py:54"]
    end

    I --> TrainPhase
    H -->|False| TrainPhase

    subgraph TrainingPhase ["Training & Optimization Phase"]
        TrainPhase["critic_model.async_train() / actor_model.async_train() <br/> slime/ray/actor_group.py:148"] --> J["rollout_manager.training_completed.remote() <br/> train.py:71"]
        J --> K{"should_run_periodic_action() (save) <br/> train.py:73"}
        K -->|True| L["save_checkpoint() <br/> slime/data/checkpoint.py"]
        K -->|False| M["offload_train() <br/> train.py:37"]
        L --> M
    end

    M --> SyncPhase

    subgraph SynchronizationPhase ["Synchronization & Cleanup Phase"]
        SyncPhase["was_paused = rollout_manager.pause_rollout_admission.remote() <br/> train.py:89"] --> N{"args.offload_rollout"}
        N -->|True| O["rollout_manager.onload_weights.remote() <br/> train.py:88"]
        N -->|False| P["actor_model.update_weights() <br/> slime/ray/actor_group.py"]
        O --> P
        P --> Q{"rollout_id + 1 < args.num_rollout"}
        Q -->|True| R["rollout_manager.resume_rollout_admission.remote(was_paused) <br/> train.py:94"]
        Q -->|False| S["startup.close() <br/> train.py:124"]
        R --> T{"args.offload_rollout"}
        T -->|True| U["rollout_manager.onload_kv.remote() <br/> train.py:97"]
        T -->|False| V{"should_run_periodic_action() (eval) <br/> train.py:99"}
        U --> V
    end

    V -->|Continue| LoopStart
    S --> End["finish_tracking() <br/> train.py:127"]
```
Sources: [train.py:1-132](), [slime/ray/actor_group.py:16-159](), [slime/ray/placement_group.py:123-180]()

## Initialization Phase

The entry point `train()` in `train.py` establishes the global training topology, configures tracking via `init_tracking(args)`, and invokes placement group allocation [train.py:6-16](), [train.py:103-128]().

### Component Creation Sequence and Code Mapping

Title: "System Initialization Code-Entity Mapping"
```mermaid
sequenceDiagram
    participant Main as "train.py:main()"
    participant PG as "slime.ray.placement_group:_create_placement_group()"
    participant RM as "slime.ray.placement_group:create_rollout_manager()"
    participant ATG as "slime.ray.actor_group:RayTrainGroup"

    Main->>PG: "create_placement_groups(args)"
    PG-->>Main: "pgs dictionary (actor, rollout, critic)"
    Main->>RM: "create_rollout_manager(args, restore_plan)"
    RM-->>Main: "startup (manager, pgs, args)"
    Main->>PG: "create_training_models(args, pgs, rollout_manager)"
    PG->>ATG: "RayTrainGroup(role='actor', ...)"
    ATG-->>Main: "actor_model, critic_model"
    Main->>ATG: "update_weights()"
    Note over ATG,RM: "Initial weight synchronization"
```
Sources: [train.py:103-132](), [slime/ray/placement_group.py:45-184](), [slime/ray/actor_group.py:16-119]()

**Initialization Mapping**:
- **GPU Allocation**: `create_placement_groups()` builds Ray placement bundles with `PACK` strategy and discovers physical device layout via `InfoActor` [slime/ray/placement_group.py:45-101]().
- **Rollout Engines**: `create_rollout_manager()` instantiates SGLang rollout servers wrapped inside `RolloutManager` [slime/ray/placement_group.py:110]().
- **Training Workers**: `create_training_models()` allocates `RayTrainGroup` instances for both policy actors and value critics [slime/ray/actor_group.py:16-46](), [slime/ray/placement_group.py:180-184](). Each actor in the group is an instance of `TrainRayActor` or its Megatron subclass `MegatronTrainRayActor` [slime/ray/actor_group.py:105-119](), [slime/backends/megatron_utils/actor.py:62](). These actors initialize their distributed environment using `torch.distributed` [slime/ray/train_actor.py:25-69]().

Sources: [train.py:103-132](), [slime/ray/placement_group.py:45-184](), [slime/ray/actor_group.py:16-119](), [slime/backends/megatron_utils/actor.py:62](), [slime/ray/train_actor.py:25-69]()

## Main Training Loop and Execution

Inside the main loop (`for rollout_id in range(args.start_rollout_id, args.num_rollout)`), each iteration advances through well-defined execution boundaries [train.py:47]().

### Rollout Generation and Transport
The rollout manager executes generation tasks asynchronously and returns an object reference `rollout_data_ref` [train.py:51]():
```python
rollout_data_ref = ray.get(rollout_manager.generate.remote(rollout_id))
```
Sources: [train.py:51]()

### Actor and Critic Training
Depending on whether a value critic is enabled (`args.use_critic`), training execution diverges:
- **PPO Mode**: The critic trains first via `critic_model.async_train(rollout_id, rollout_data_ref)` [train.py:61](). Once critic training completes and warm-up steps (`num_critic_only_steps`) pass (`actor_trains` is True), `actor_model.async_train()` is invoked with `external_data=value_refs` [train.py:59-65](). The `async_train` method of `RayTrainGroup` dispatches the `train` method to each individual actor in the group [slime/ray/actor_group.py:148-159]().
- **GRPO / REINFORCE++ Mode**: `actor_model.async_train(rollout_id, rollout_data_ref)` runs directly without a critic backend [train.py:66-67]().

Sources: [train.py:47-68](), [slime/ray/actor_group.py:148-159]()

## Checkpoint Management and Periodic Actions

Periodic actions (saving checkpoints, running evaluations) are regulated using `should_run_periodic_action()` [train.py:10](), [train.py:73](), [train.py:99]().

- **Model Saving**: When saving is triggered, `save_checkpoint()` is called, which internally orchestrates checkpoint persistence across distributed ranks [train.py:5](), [train.py:73-84]().
- **Evaluation**: Periodic evaluation invokes `rollout_manager.eval.remote(rollout_id)` [train.py:49](), [train.py:99-100](). If `args.num_rollout == 0`, the workflow skips training entirely and operates in evaluation-only mode [train.py:34-35]().

Sources: [train.py:5](), [train.py:10](), [train.py:34-35](), [train.py:49](), [train.py:73-84](), [train.py:99-100]()

## Memory Management and Offloading

To fit massive models within limited VRAM during synchronous execution, slime supports explicit memory offloading configurations:

| Parameter / Function | Code Entity | Role |
|----------------------|-------------|------|
| `args.offload_train` | `train.py:37` | Clears or offloads training actor memory via `actor_model.clear_memory()` after each step [train.py:41](). This method on `RayTrainGroup` calls `clear_memory()` on each actor handler [slime/ray/actor_group.py](). The `TrainRayActor.clear_memory()` method uses `slime.utils.memory_utils.clear_memory()` to free GPU memory [slime/ray/train_actor.py:96-102](). Integrates with `torch_memory_saver` and `LD_PRELOAD` hooks for more aggressive memory management [slime/ray/actor_group.py:78-99](). |
| `args.offload_rollout` | `train.py:18` | Offloads rollout weights and KV caches (`rollout_manager.offload.remote()`, `onload_weights.remote()`, `onload_kv.remote()`) to free VRAM for training [train.py:18-32](), [train.py:53-54](), [train.py:87-88](), [train.py:96-97](). |

Sources: [train.py:18-45](), [train.py:53-54](), [train.py:87-88](), [train.py:96-97](), [slime/ray/actor_group.py:16-159](), [slime/ray/train_actor.py:96-102]()

---

# Page: Asynchronous Training Workflow

# Asynchronous Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/parallelism-memory.md](docs/en/advanced/parallelism-memory.md)
- [docs/en/advanced/straw.md](docs/en/advanced/straw.md)
- [docs/zh/advanced/parallelism-memory.md](docs/zh/advanced/parallelism-memory.md)
- [docs/zh/advanced/straw.md](docs/zh/advanced/straw.md)
- [examples/fully_async/README.md](examples/fully_async/README.md)
- [examples/fully_async/run-qwen3.5-9B-fully_async.sh](examples/fully_async/run-qwen3.5-9B-fully_async.sh)
- [scripts/models/qwen3.5-9B.sh](scripts/models/qwen3.5-9B.sh)
- [scripts/run-qwen3.5-35B-A3B-sft.sh](scripts/run-qwen3.5-35B-A3B-sft.sh)
- [slime/rollout/fully_async_distributed.py](slime/rollout/fully_async_distributed.py)
- [slime/rollout/fully_async_rollout.py](slime/rollout/fully_async_rollout.py)
- [tests/test_distributed_rollout.py](tests/test_distributed_rollout.py)
- [tests/test_fully_async_rollout.py](tests/test_fully_async_rollout.py)

</details>



## Purpose and Scope

The asynchronous training workflow overlaps rollout generation with model training by starting the next batch of data generation before the current training iteration completes. This pipelining approach reduces idle time and increases throughput compared to the synchronous workflow, particularly in scenarios with separate GPU pools for training and rollout.

**Key characteristics:**
- **Pipeline parallelism**: generation of iteration `N+1` overlaps with training on iteration `N` [slime/train_async.py:38-53]().
- **Batched weight updates**: weights synchronize every `update_weights_interval` iterations instead of every iteration [slime/train_async.py:66-70]().
- **Separate GPU pools required**: does not support colocated mode and asserts `assert not args.colocate` [slime/train_async.py:11]().
- **Reduced synchronization overhead**: fewer Ray `ray.get()` calls on the critical path compared to `train.py`.
- **Fully Async Support**: Support for continuous background rollout generation via `AsyncRolloutWorker` in `slime.rollout.fully_async_rollout` [slime/rollout/fully_async_rollout.py:82-100]().

Sources: [slime/train_async.py:11-75](), [slime/rollout/fully_async_rollout.py:82-100]()

## Asynchronous vs Synchronous Workflow

The fundamental difference between asynchronous and synchronous training lies in when operations are synchronized across the cluster:

| Aspect | Synchronous (`train.py`) | Asynchronous (`train_async.py`) |
|--------|--------------------------|-----------------------------------|
| **Generation Timing** | Generate → wait → train [slime/train.py:53-69]() | Generate `N+1` while training on `N` [slime/train_async.py:38-53]() |
| **Weight Updates** | Every iteration [slime/train.py:27,85]() | Every `update_weights_interval` iterations [slime/train_async.py:66-70]() |
| **Colocation Support** | Yes (with offload/onload) [slime/train.py:23-24,32-33]() | No — requires separate GPU pools [slime/train_async.py:11]() |
| **Memory Management** | Explicit offload/onload cycles [slime/train.py:39-46]() | No offload needed in standard async loop |
| **Synchronization Points** | `ray.get()` after every generate/train | `ray.get()` only when necessary for pipeline flow |

Sources: [slime/train.py:9-99](), [slime/train_async.py:10-80]()

## Pipeline Parallelism Architecture

The asynchronous workflow achieves pipeline parallelism through early submission of the next rollout generation task via Ray futures.

### Sequence Diagram: Async Pipeline and Code Entities

Title: "Asynchronous Pipelined Generation and Training (Code Space Mapped)"
```mermaid
sequenceDiagram
    participant Loop as "train_async.py"
    participant RM as "RolloutManager.generate"
    participant Actor as "RayTrainGroup.async_train"
    participant Update as "RayTrainGroup.update_weights"
    
    Note over Loop: "Bootstrap Iteration (N=0)"
    Loop->>RM: "rollout_manager.generate.remote()"
    Note over RM: "Returns ObjectRef immediately"
    
    Note over Loop,Actor: "Steady State Pipeline (Iteration N)"
    Loop->>Loop: "ray.get(rollout_data_next_future)"
    Note over Loop: "Wait for rollout data"
    
    par Background Generation
        Loop->>RM: "rollout_manager.generate.remote(rollout_id + 1)"
    and Active Training
        Loop->>Actor: "actor_model.async_train(N, data_ref)"
    end
    
    opt Weight Update Interval Reached
        Loop->>Loop: "ray.get(rollout_data_next_future)"
        Note over Loop: "Sync generation before weight update"
        Loop->>Update: "actor_model.update_weights()"
    end
```

**Key Pipeline Stages:**

1. **Bootstrap (iteration 0)**: Submit first generation task using `rollout_manager.generate.remote()` [slime/train_async.py:32](). This returns an `ObjectRef` immediately, allowing the main loop to proceed without blocking.
2. **Steady state**: For each iteration `N`:
   - Synchronize completion of generation `N` via `ray.get(rollout_data_next_future)` [slime/train_async.py:36]().
   - Submit generation `N+1` (non-blocking) [slime/train_async.py:40]().
   - Train on data from `N` (while `N+1` generates) using `actor_model.async_train()` [slime/train_async.py:47-53]().
3. **Weight update boundaries**: Synchronize pending generation before updating weights [slime/train_async.py:68-70]().

Sources: [slime/train_async.py:31-75](), [slime/ray/actor_group.py:130-149](), [slime/ray/actor_group.py:162-171]()

## Async Loop Implementation

### Loop Logic Flow

The main training loop in `train_async.py` implements the pipeline pattern:

Title: "train_async.py Execution Flow and Code Symbols"
```mermaid
graph TB
    Start["StartLoop"]
    Bootstrap["train_async.py:rollout_manager.generate.remote()"]
    SyncPrev["train_async.py:ray.get(rollout_data_next_future)"]
    StartNext["train_async.py:rollout_manager.generate.remote(rollout_id+1)"]
    Train["RayTrainGroup.async_train()"]
    CheckUpdate{"WeightUpdateInterval?"}
    SyncGen["train_async.py:ray.get(rollout_data_next_future)"]
    UpdateWeights["RayTrainGroup.update_weights()"]
    CheckSave{"SaveInterval?"}
    Save["RayTrainGroup.save_model()"]
    CheckEval{"EvalInterval?"}
    Eval["RolloutManager.eval()"]
    IncLoop["Incrementrollout_id"]
    CheckDone{"rollout_id<num_rollout?"}
    Dispose["RolloutManager.dispose()"]
    End["End"]
    
    Start --> Bootstrap
    Bootstrap --> SyncPrev
    SyncPrev --> StartNext
    StartNext --> Train
    Train --> CheckUpdate
    CheckUpdate -->|Yes| SyncGen
    SyncGen --> UpdateWeights
    UpdateWeights --> CheckSave
    CheckUpdate -->|No| CheckSave
    CheckSave -->|Yes| Save
    Save --> CheckEval
    CheckSave -->|No| CheckEval
    CheckEval -->|Yes| Eval
    CheckEval -->|No| IncLoop
    Eval --> IncLoop
    IncLoop --> CheckDone
    CheckDone -->|Yes| SyncPrev
    CheckDone -->|No| Dispose
    Dispose --> End
```

### Code Walkthrough

**Initialization Phase:**

The async workflow starts by allocating resources and asserting no colocation [slime/train_async.py:11-30]().
- `create_placement_groups(args)` allocates GPUs for separate pools [slime/ray/placement_group.py:120-137]().
- `create_rollout_manager(args, pgs["rollout"])` initializes the `RolloutManager` [slime/train_async.py:20]().
- `create_training_models(args, pgs, rollout_manager)` initializes `RayTrainGroup` for actor/critic [slime/ray/placement_group.py:186-200]().

**Bootstrap Phase:**

[slime/train_async.py:32]()
```python
rollout_data_next_future = rollout_manager.generate.remote(args.start_rollout_id)
```
This submits the first generation task **without waiting** (`remote()` returns immediately).

**Main Loop Phase:**

[slime/train_async.py:33-74]()

1. **Sync current generation** (lines 35-36): `rollout_data_curr_ref = ray.get(rollout_data_next_future)`.
2. **Start next generation early** (lines 39-40): `rollout_data_next_future = rollout_manager.generate.remote(rollout_id + 1)`.
3. **Train on current data** (lines 46-53): Calls `critic_model.async_train()` or `actor_model.async_train()`. The `RayTrainGroup.async_train()` method [slime/ray/actor_group.py:130-149]() dispatches the training task to all actors in the group.
4. **Batched weight updates** (lines 66-70):
   ```python
   if release_train or (rollout_id + 1) % args.update_weights_interval == 0:
       # sync generate before update weights to prevent update weight in the middle of generation
       rollout_data_curr_ref = ray.get(x) if (x := rollout_data_next_future) is not None else None
       rollout_data_next_future = None
       actor_model.update_weights()
   ```
   **Critical synchronization point**: Must wait for pending generation before updating weights to prevent the rollout engine from receiving weight updates mid-generation [slime/train_async.py:68](). The `actor_model.update_weights()` call [slime/ray/actor_group.py:162-171]() triggers weight broadcasting.

Sources: [slime/train_async.py:31-75](), [slime/ray/actor_group.py:130-149](), [slime/ray/actor_group.py:162-171](), [slime/ray/placement_group.py:120-137](), [slime/ray/placement_group.py:186-200]()

## Fully Async Rollout Pattern

The framework supports a "fully async" mode where rollout generation is completely decoupled from the training loop, running continuously in the background via `AsyncRolloutWorker` [slime/rollout/fully_async_rollout.py:82-100](). This is enabled by specifying `--rollout-function-path slime.rollout.fully_async_rollout.generate_rollout_fully_async` [examples/fully_async/README.md:44-50]().

### AsyncRolloutWorker Architecture

The fully async pattern utilizes a background worker (implemented as a thread with an asyncio loop) to keep a fixed pool of in-flight generations across rollout boundaries [slime/rollout/fully_async_rollout.py:82-100](). It interacts with data sources and buffers via `RolloutDataSourceWithBuffer` [slime/data/data_source.py:162-170]() or `QueueDataSource` when using `straw` [slime/data/queue_data_source.py:118-120]().

Title: "Fully Async Rollout Worker Code Entities and Data Flow"
```mermaid
graph TD
    subgraph CodeSpace ["Code Entity Space"]
        Worker["AsyncRolloutWorker._loop"]
        Queue["AsyncRolloutWorker.output_queue"]
        DB["RolloutDataSourceWithBuffer.get_samples"]
        Gen["generate_and_rm_group"]
    end
    
    subgraph TrainingSpace ["Training Space"]
        TrainLoop["train_async.py"]
        GetGroups["AsyncRolloutWorker.get_completed_groups"]
    end
    
    Worker -->|"PullsPrompts"| DB
    Worker -->|"ExecutesGeneration"| Gen
    Gen -->|"PutsCompletedGroups"| Queue
    TrainLoop -->|"ConsumesVia"| GetGroups
    GetGroups --> Queue
```

**Key Implementation Details:**
- **Persistent Worker**: A process-wide `AsyncRolloutWorker` is created on the first call via `_get_worker` and shared across subsequent calls to keep the queue warm [slime/rollout/fully_async_rollout.py:58-79]().
- **Concurrency Management**: Concurrency is sourced from `args.sglang_server_concurrency` and scaled by the number of SGLang engines [slime/rollout/fully_async_rollout.py:70-72](). The `concurrency` is also scaled by `n_samples_per_prompt` [slime/rollout/fully_async_rollout.py:86-90]().
- **Output Handling**: Completed groups land on an unbounded `output_queue` [slime/rollout/fully_async_rollout.py:96-100](). The `get_completed_groups()` method retrieves up to `limit` completed groups [slime/rollout/fully_async_rollout.py:147-154]().
- **Error Recovery & ABORTED Handling**: Groups containing an `ABORTED` sample are redirected back to `data_buffer.add_samples` instead of being shipped to training [examples/fully_async/README.md:76-77](), allowing subsequent rollouts to retry with updated weights [examples/fully_async/README.md:71-73]().
- **Backpressure**: The worker loop halts pulling new prompts from the data buffer when a full pool of completed groups is already waiting to be consumed [slime/rollout/fully_async_rollout.py:96-100]().
- **Dynamic Filtering**: `--dynamic-sampling-filter-path` is honoured DAPO-style, and rejected groups do not count towards `rollout_batch_size` and are replaced from the warm queue [slime/rollout/fully_async_rollout.py:28-29]().

Sources: [slime/rollout/fully_async_rollout.py:34-157](), [examples/fully_async/README.md:3-82](), [tests/test_fully_async_rollout.py:1-177]()

## Resource Requirements and Constraints

### No Colocation Support

The asynchronous workflow requires separate GPU pools for training and rollout.
- **Rationale**: Colocation mode shares GPUs between training and rollout using offload/onload cycles. Async training requires rollout to run concurrently with training, which is impossible if they share the same physical device at the same time. This is why `train_async.py` explicitly asserts `assert not args.colocate` [slime/train_async.py:11]().

### Training Backend (Megatron)

When using the Megatron backend with async training, the system can utilize `torch_memory_saver` to manage memory via `LD_PRELOAD` hooks [slime/ray/actor_group.py:73-94](). This is configured automatically in `RayTrainGroup` if `args.offload_train` is enabled. The `TrainRayActor` [slime/ray/train_actor.py:25-49]() sets up environment variables for distributed training, including `MASTER_ADDR`, `MASTER_PORT`, `WORLD_SIZE`, `RANK`, and `LOCAL_RANK`.

Sources: [slime/train_async.py:11](), [slime/ray/actor_group.py:73-94](), [slime/ray/train_actor.py:25-49]()

## Performance Considerations

### Execution Flow Comparison

Title: "Execution Timeline Comparison"
```mermaid
gantt
    title "Sync vs Async Workflow Timeline"
    dateFormat X
    axisFormat %L
    
    section "Sync (train.py)"
    "Generate0"     :s_g0, 0, 100
    "Train0"        :s_t0, 100, 150
    "Generate1"     :s_g1, 250, 100
    "Train1"        :s_t1, 350, 150
    
    section "Async (train_async.py)"
    "Generate0"     :a_g0, 0, 100
    "Generate1"     :a_g1, 100, 100
    "Train0"        :a_t0, 100, 150
    "Generate2"     :a_g2, 200, 100
    "Train1"        :a_t1, 250, 150
```

**Steady state throughput**:
- **Synchronous**: 1 iteration per `(G + T)` time.
- **Asynchronous**: 1 iteration per `max(G, T)` time [slime/train_async.py:32-53]().

### Configuration Parameters

| Argument | Purpose | Default/Notes |
|----------|---------|---------------|
| `--update-weights-interval` | Rollout iterations between weight syncs | [slime/train_async.py:66]() |
| `--rollout-function-path` | Path to custom rollout function | Used for fully async mode [examples/fully_async/README.md:49]() |
| `--colocate` | Enable GPU sharing | Must be False for async |
| `--num-rollout` | Total training iterations | [slime/train_async.py:33]() |
| `--rollout-data-transport straw` | Enables persistent rollout with `straw` | [slime/data/transport.py:20-21]() |
| `--rollout-data-dir` | Directory for `straw` data | [slime/data/transport.py:63-67]() |
| `--rollout-queue-run-id` | Unique ID for `straw` run | [slime/data/transport.py:84-85]() |
| `--rollout-storage-profile` | `straw` storage profile | [slime/data/transport.py:85-86]() |
| `--rollout-storage-declaration` | `straw` deployment declaration | [slime/data/transport.py:86-87]() |
| `--rollout-queue-online-gc` | Enable online garbage collection for `straw` | [slime/data/transport.py:88-89]() |

Sources: [slime/train_async.py:11-75](), [examples/fully_async/README.md:44-50](), [slime/data/transport.py:20-108]()

---

# Page: Multi-Node Distributed Deployment

# Multi-Node Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/models/deepseek-v3.sh](scripts/models/deepseek-v3.sh)
- [scripts/models/kimi-k2-thinking.sh](scripts/models/kimi-k2-thinking.sh)
- [scripts/models/kimi-k2.sh](scripts/models/kimi-k2.sh)
- [scripts/models/moonlight.sh](scripts/models/moonlight.sh)
- [scripts/models/qwen3-235B-A22B.sh](scripts/models/qwen3-235B-A22B.sh)
- [scripts/models/qwen3-30B-A3B.sh](scripts/models/qwen3-30B-A3B.sh)
- [scripts/models/qwen3.5-27B.sh](scripts/models/qwen3.5-27B.sh)
- [scripts/models/qwen3.5-35B-A3B.sh](scripts/models/qwen3.5-35B-A3B.sh)
- [slime/ray/actor_group.py](slime/ray/actor_group.py)
- [slime/ray/placement_group.py](slime/ray/placement_group.py)
- [slime/ray/train_actor.py](slime/ray/train_actor.py)
- [train.py](train.py)

</details>



## Purpose and Scope

This page provides technical guidance for deploying the SLIME framework across multiple nodes in a distributed cluster. It details the orchestration of Ray placement groups, the allocation of network resources and environment variables via `slime/ray/actor_group.py` and `slime/ray/placement_group.py`, and the initialization of distributed process groups for training and rollout components via `slime/ray/train_actor.py` [slime/ray/actor_group.py:1-159](), [slime/ray/placement_group.py:1-155](), [slime/ray/train_actor.py:1-126](). It also covers multi-node job submission, cluster resource waiting mechanics in `_create_placement_group`, and environment configuration for heterogeneous hardware clusters [slime/ray/placement_group.py:45-101](), [train.py:1-132]().

Sources: [slime/ray/actor_group.py:1-159](), [slime/ray/placement_group.py:1-155](), [slime/ray/train_actor.py:1-126](), [train.py:1-132]()

---

## Overview of Distributed Deployment Modes

Multi-node deployment in SLIME distributes compute-intensive workloads across a Ray cluster:
1. **Training Actors**: Distributed training processes (e.g., `MegatronTrainRayActor`) managed via `RayTrainGroup` performing gradient updates [slime/ray/actor_group.py:16-46]().
2. **Rollout Engines**: Ray actors managing inference servers coordinated by `RolloutManager` [train.py:7-19]().
3. **Deployment Modes**: 
   - **Separated Mode**: Training and rollout workloads occupy distinct, non-overlapping GPU pools [slime/ray/placement_group.py:127-138]().
   - **Colocated Mode**: Training and rollout share the same GPUs, relying on memory offloading or cache clearing [slime/ray/placement_group.py:140-155]().
   - **External Mode**: Rollout is handled by pre-existing server fleets external to the primary training Ray job [slime/ray/placement_group.py:109-113]().

Sources: [slime/ray/actor_group.py:16-46](), [slime/ray/placement_group.py:109-155](), [train.py:7-19]()

---

## Ray Orchestration and Placement Group Management

To allocate resources across a multi-node cluster, SLIME uses `create_placement_groups` and `_create_placement_group` within `slime/ray/placement_group.py` [slime/ray/placement_group.py:45-155](). Placement groups ensure that actor bundles are packed and sorted deterministically across nodes via `sort_key` [slime/ray/placement_group.py:24-43]() before launching remote actors via `RayTrainGroup` [slime/ray/actor_group.py:16-46]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Cluster Resource Reservation"] --> B["Placement Group Creation"]
    B --> C["Node Bundle Sorting"]
    C --> D["Actor Group Initialization"]
    end

    subgraph "CodeEntitySpace"
    A --> E["slime/ray/placement_group.py:_create_placement_group"]
    B --> F["slime/ray/placement_group.py:create_placement_groups"]
    C --> G["slime/ray/placement_group.py:sort_key"]
    D --> H["slime/ray/actor_group.py:RayTrainGroup"]
    end
```
Title: "Ray Placement Group and Actor Allocation Architecture"

Sources: [slime/ray/placement_group.py:24-155](), [slime/ray/actor_group.py:16-46]()

---

## Distributed Process Group Initialization

Inside each worker node, training actors subclassing `TrainRayActor` [slime/ray/train_actor.py:25-46]() initialize PyTorch distributed process groups and configure device-level memory allocators and NUMA affinity [slime/ray/train_actor.py:47-95]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Ray Actor Startup"] --> B["Environment Setup & Master Address"]
    B --> C["PyTorch Process Group Init"]
    C --> D["NUMA Affinity & Device Setting"]
    end

    subgraph "CodeEntitySpace"
    A --> E["slime/ray/train_actor.py:TrainRayActor.__init__"]
    B --> F["slime/ray/train_actor.py:TrainRayActor.init"]
    C --> G["slime/ray/train_actor.py:dist.init_process_group"]
    D --> H["slime/ray/train_actor.py:accelerator.set_device"]
    end
```
Title: "TrainRayActor Initialization Pipeline"

Sources: [slime/ray/train_actor.py:25-95]()

---

## Multi-Node Job Submission and Cluster Orchestration

Multi-node training jobs are orchestrated through driver scripts like `train.py`, which coordinates placement groups, rollout managers, and model training loops [train.py:102-132](). 

When initializing multi-node runs, `_create_placement_group` polls cluster availability until all required GPUs register with GCS, preventing premature failures in autoscaling clusters [slime/ray/placement_group.py:53-71]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Driver Entry Point"] --> B["Cleanup and Tracking Init"]
    B --> C["Rollout Manager Setup"]
    C --> D["Training Loop Execution"]
    end

    subgraph "CodeEntitySpace"
    A --> E["train.py:main"]
    B --> F["train.py:init_tracking"]
    C --> G["train.py:create_rollout_manager"]
    D --> H["train.py:train"]
    end
```
Title: "Driver Execution Flow in train.py"

Sources: [train.py:102-132]()

---

## Troubleshooting Multi-Node Deployments

| Symptom | Probable Cause | Verification / Fix |
| :--- | :--- | :--- |
| NCCL Timeout at Init | Firewalls, proxy interference, or incorrect `MASTER_ADDR` | Verify `MASTER_ADDR` and ensure `no_proxy` contains worker IPs [slime/ray/train_actor.py:31-41]() |
| Ray Placement Group Hang | Insufficient GPU registration across worker nodes | Inspect cluster resources via `ray status` and monitor `_create_placement_group` logs [slime/ray/placement_group.py:53-71]() |
| Process Group Mismatch | Incorrect world size or rank initialization across nodes | Check `TrainRayActor.__init__` environment variables and `dist.init_process_group` timeouts [slime/ray/train_actor.py:25-68]() |

Sources: [slime/ray/placement_group.py:53-71](), [slime/ray/train_actor.py:25-68]()

---

# Page: Memory Management and Offloading

# Memory Management and Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py)
- [slime/utils/memory_utils.py](slime/utils/memory_utils.py)
- [slime/utils/reloadable_process_group.py](slime/utils/reloadable_process_group.py)
- [slime_plugins/models/glm5/glm5.py](slime_plugins/models/glm5/glm5.py)
- [slime_plugins/models/glm5/ops/indexer.py](slime_plugins/models/glm5/ops/indexer.py)
- [slime_plugins/models/hf_attention.py](slime_plugins/models/hf_attention.py)
- [slime_plugins/models/qwen3_5.py](slime_plugins/models/qwen3_5.py)
- [slime_plugins/models/qwen3_next.py](slime_plugins/models/qwen3_next.py)
- [tests/test_qwen3_linear_attention_cu_seqlens.py](tests/test_qwen3_linear_attention_cu_seqlens.py)
- [tests/test_reloadable_process_group_megatron_bindings.py](tests/test_reloadable_process_group_megatron_bindings.py)
- [tests/test_reloadable_process_group_world.py](tests/test_reloadable_process_group_world.py)

</details>



This document describes SLIME's memory management and offloading mechanisms that enable training and inference to coexist on the same GPUs. These features are critical for maximizing GPU utilization, especially when training large models with limited hardware resources.

**Scope**: This page covers colocated deployment mode (`--colocate`), CPU offloading strategies (`--offload-train`, `--offload-rollout`), the sleep/wake cycle for model state management, CUDA stack limits reset [slime/utils/memory_utils.py:25-41](), and memory pressure handling using specialized patches and the `ReloadableProcessGroup` for memory-aware distributed training [slime/utils/reloadable_process_group.py:1-128]().

Sources: [slime/utils/memory_utils.py:25-41](), [slime/utils/reloadable_process_group.py:1-128]()

---

## System Architecture: Colocated vs. Separated Modes

SLIME supports two fundamental deployment architectures that determine how training and inference resources are allocated.

### Deployment Mode Comparison

Title: "Resource Allocation Strategies"
```mermaid
graph TB
    subgraph SeparatedMode["Separated_Mode"]
        ActorGPUs["ActorGPUs"] -->|"Always Active"| TrainOps["TrainOps"]
        RolloutGPUs["RolloutGPUs"] -->|"Always Active"| InferOps["InferOps"]
    end
    
    subgraph ColocatedMode["Colocated_Mode"]
        SharedGPUs["SharedGPUs"] -->|"Time-Multiplexed"| TimeSlice["TimeSlice"]
        TimeSlice -->|"Rollout Phase"| InferActive["RayTrainGroup / SglangEngine"]
        TimeSlice -->|"Training Phase"| TrainActive["MegatronTrainRayActor"]
    end

    ActorGPUs -- "actor_num_nodes × actor_num_gpus_per_node" --> SharedGPUs
```

**Separated Mode**: Training actors and rollout engines occupy distinct GPU sets. Both subsystems run concurrently without memory contention. This is the default configuration.

**Colocated Mode**: Training and inference share the same GPU pool. Turning this on changes the placement group logic in `_get_placement_group_layout` to map rollout resources onto the same physical bundles as the actor [slime/ray/placement_group.py:114-117](). In this mode, the training actor is offloaded to CPU during generation, and the rollout engines are offloaded during training to avoid Out-of-Memory (OOM) errors. Note that colocation is explicitly unsupported for asynchronous training [train_async.py:11]().

Sources: [slime/ray/placement_group.py:114-117](), [slime/ray/placement_group.py:120-137](), [train_async.py:11]()

---

## Offload Configuration and Control Flow

The configuration system allows fine-grained control over which components are offloaded to host memory.

| Argument | Description | Code Usage |
|----------|-------------|------------|
| `--offload-train` | Whether to offload the training actor to CPU during rollout. | [slime/ray/actor_group.py:73-94]() |
| `--offload-rollout` | Whether to offload the rollout generator to CPU during training. | [train.py:23-34](), [train.py:55-57]() |

Title: "Memory Lifecycle and Offload State"
```mermaid
graph LR
    Phase_Rollout["Phase_Rollout"] -->|offload_train| CPU_Actor["RayTrainGroup / CPU_Actor"]
    Phase_Rollout -->|onload_weights| GPU_SGL["RolloutManager / GPU_SGL"]
    
    Phase_Train["Phase_Train"] -->|wake_up| GPU_Actor["MegatronTrainRayActor / GPU_Actor"]
    Phase_Train -->|offload| GPU_SGL_Offload["SglangEngine / SGL_Offload"]

    subgraph "Execution Phase in train.py"
        Phase_Rollout_Exec["Rollout Phase (generate)"]
        Phase_Train_Exec["Training Phase (async_train)"]
    end
    
    CPU_Actor --> ActorSleep["Actor Sleep (RAM)"]
    GPU_SGL --> SGLActive["SGLang Active (VRAM)"]
    GPU_Actor --> ActorActive["Actor Active (VRAM)"]
    GPU_SGL_Offload --> SGLSleep["SGLang Sleep (RAM)"]
```

In the synchronous training loop, if `offload_rollout` is enabled, the `RolloutManager` is instructed to offload immediately after generation [train.py:55-57](). Before the next rollout starts, weights and KV caches are re-onloaded via `onload_weights` and `onload_kv` calls [train.py:83-89]().

For training actors, the `offload_train` helper in the main loop manages memory by calling `clear_memory()` on the actor or critic models if explicit offloading is not enabled [train.py:39-47]().

Sources: [train.py:23-34](), [train.py:39-47](), [train.py:55-57](), [train.py:83-89](), [slime/ray/actor_group.py:73-94]()

---

## Sleep and Wake Cycle

The `TrainRayActor` base class defines the interface for memory management via `sleep()`, `wake_up()`, and `clear_memory()` [slime/ray/train_actor.py:96-125](). The `RayTrainGroup` provides high-level wrappers to manage these transitions across all workers in a distributed group.

### Memory Cleanup and CUDA Stack Reset
The system performs a strict cleanup sequence during transitions:
1. `accelerator.synchronize()`: Ensures all kernels are finished [slime/utils/memory_utils.py:44]().
2. `gc.collect()`: Runs Python garbage collection [slime/utils/memory_utils.py:45]().
3. `accelerator.empty_cache()`: Releases the allocator's memory back to the GPU [slime/utils/memory_utils.py:46]().
4. `reset_cuda_stack_size()`: Releases an enlarged CUDA per-thread stack after model offload by invoking `cuCtxSetLimit(0, 1024)` via ctypes [slime/utils/memory_utils.py:25-41]().

Memory usage monitoring is handled by `available_memory()` which reports GPU (total, free, used, allocated, reserved) and Host (total, available, used, free) statistics [slime/utils/memory_utils.py:51-66]().

Sources: [slime/ray/train_actor.py:96-125](), [slime/utils/memory_utils.py:13-82](), [train.py:39-47]()

---

## Memory Pressure Handling

SLIME provides utilities to monitor and mitigate memory pressure, particularly when using `torch_memory_saver` for transparent CPU offloading and `ReloadableProcessGroup` for NCCL group management.

### `torch_memory_saver` Integration
When `offload_train` is enabled for the Megatron backend, the system sets up an `LD_PRELOAD` hook for `torch_memory_saver` in the Ray actor's runtime environment [slime/ray/actor_group.py:73-94](). This involves:
- Searching for the dynamic library `torch_memory_saver_hook_mode_preload_cu13.abi3.so`, `torch_memory_saver_hook_mode_preload_cu12.abi3.so`, or `torch_memory_saver_hook_mode_preload.abi3.so` [slime/ray/actor_group.py:76-85]().
- Setting environment variables `LD_PRELOAD` to the library path [slime/ray/actor_group.py:92]().
- Enabling the library via `TMS_INIT_ENABLE=1` and `TMS_INIT_ENABLE_CPU_BACKUP=1` [slime/ray/actor_group.py:93-94]().

Additionally, `deep_ep` (Deep Expert Parallelism) buffers are patched to temporarily disable `torch_memory_saver`'s "interesting region" tracking during their initialization [slime/backends/megatron_utils/__init__.py:13-41](). This prevents `torch_memory_saver` from attempting to offload these persistent buffers, which are managed by `deep_ep` itself.

Sources: [slime/ray/actor_group.py:73-94](), [slime/backends/megatron_utils/__init__.py:13-41]()

### `ReloadableProcessGroup`
To handle NCCL memory overhead and potential group corruption during offload cycles, SLIME implements `ReloadableProcessGroup` [slime/utils/reloadable_process_group.py:1-128](). This system monkey-patches `torch.distributed` to wrap NCCL groups, allowing them to be destroyed and reloaded safely [slime/utils/reloadable_process_group.py:146-195]().

Key functions and classes include:
- **`_DefaultProcessGroupState`**: A dataclass defined in [slime/utils/reloadable_process_group.py:23-32]() to store the state of the default process group, including backend, timeout, store, rank, world size, and generation count.
- **`register_default_process_group(timeout)`**: Registers the accelerator WORLD group, caching its store, rank, and world_size [slime/utils/reloadable_process_group.py:34-61]().
- **`monkey_patch_torch_dist()`**: Intercepts `dist.new_group` to ensure custom and accelerator backends are properly normalized and wrapped [slime/utils/reloadable_process_group.py:146-195]().
- **`_destroy_default_accelerator_process_group()` / `_reload_default_process_group()`**: Tear down NCCL communicators to free VRAM, temporarily falling back to Gloo WORLD for coordination before restoring NCCL [slime/utils/reloadable_process_group.py:79-128]().
- **`_should_check_memory_for_comm(op_name)`**: Determines whether collective operations require memory checking, skipping lightweight or synchronization-only ops like `all_gather_into_tensor` or `barrier` [slime/utils/reloadable_process_group.py:130-144]().

Title: "Reloadable Process Group Lifecycle"
```mermaid
sequenceDiagram
    participant A as MegatronTrainRayActor
    participant RPG as ReloadableProcessGroup
    participant TD as torch.distributed
    
    A->>RPG: register_default_process_group()
    Note over RPG: "Caches store, rank, world_size"
    A->>RPG: _destroy_default_accelerator_process_group()
    RPG->>TD: barrier(get_gloo_group())
    RPG->>TD: destroy_process_group()
    RPG->>RPG: invalidate_process_groups()
    RPG->>TD: set_gloo_group(None)
    RPG->>TD: _new_default_process_group(state, backend="gloo")
    RPG->>TD: set_gloo_group(_get_default_group())
    Note over RPG: "NCCL VRAM Released, Gloo WORLD active"
    A->>RPG: _reload_default_process_group()
    RPG->>TD: barrier()
    RPG->>TD: destroy_process_group()
    RPG->>TD: set_gloo_group(None)
    RPG->>TD: _new_default_process_group(state, backend=state.backend)
    RPG->>TD: init_gloo_group()
    Note over RPG: "NCCL WORLD restored"
```

Sources: [slime/utils/reloadable_process_group.py:1-195]()

---

## Implementation Entity Mapping

This diagram bridges the high-level offloading concepts to the specific code entities responsible for execution.

Title: "Offloading Implementation Bridge"
```mermaid
classDiagram
    class TrainRayActor {
        +clear_memory()
        +sleep()*
        +wake_up()*
    }
    class RayTrainGroup {
        +save_model()
        +update_weights()
        +async_train()
        -_allocate_gpus_for_actor()
    }
    class ReloadableProcessGroup {
        +register_default_process_group()
        +monkey_patch_torch_dist()
        +invalidate_process_groups()
        +destroy_process_groups()
        +reload_process_groups()
    }
    class MegatronTrainRayActor {
        +train()
        +save_model()
    }
    class memory_utils {
        +clear_memory()
        +available_memory()
        +print_memory()
        +reset_cuda_stack_size()
    }

    TrainRayActor <|-- MegatronTrainRayActor : "implements hooks"
    RayTrainGroup "1" *-- "n" TrainRayActor : "manages lifecycle"
    RayTrainGroup ..> ReloadableProcessGroup : "initializes distributed context"
    TrainRayActor ..> memory_utils : "uses for cleanup"
    ReloadableProcessGroup ..> memory_utils : "uses for logging"
```

Sources: [slime/ray/train_actor.py:25-126](), [slime/ray/actor_group.py:13-160](), [slime/utils/reloadable_process_group.py:1-195](), [slime/utils/memory_utils.py:1-82]()

---

## Configuration Summary

### Key Arguments for Memory Optimization

| Argument | Context | Description |
|----------|---------|-------------|
| `offload_train` | `RayTrainGroup` | Enables CPU offloading for training actors via `torch_memory_saver` [slime/ray/actor_group.py:73-94](). |
| `offload_rollout` | `train.py` | Orchestrates CPU offloading for rollout engines between phases [train.py:23-89](). |
| `colocate` | `placement_group.py` | Shares GPUs between training and rollout by overlapping bundles [slime/ray/placement_group.py:114-117](). |

Sources: [slime/ray/actor_group.py:73-94](), [train.py:23-89](), [slime/ray/placement_group.py:114-117]()

---

# Page: Evaluation Workflows

# Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_multi_task/multi_task.sh](examples/eval_multi_task/multi_task.sh)
- [examples/eval_multi_task/multi_task.yaml](examples/eval_multi_task/multi_task.yaml)
- [examples/tau-bench/run_qwen3_4B.sh](examples/tau-bench/run_qwen3_4B.sh)
- [examples/train_infer_mismatch_helper/run-qwen3-4b-mis.sh](examples/train_infer_mismatch_helper/run-qwen3-4b-mis.sh)
- [slime/utils/eval_config.py](slime/utils/eval_config.py)
- [tests/test_advantage_whiten_cp.py](tests/test_advantage_whiten_cp.py)
- [tests/test_block_fp8_zero_block.py](tests/test_block_fp8_zero_block.py)
- [tests/test_eval_config.py](tests/test_eval_config.py)
- [tests/test_filter_long_prompt.py](tests/test_filter_long_prompt.py)
- [tools/convert_hf_to_fp8.py](tools/convert_hf_to_fp8.py)
- [tools/fp8_cast_bf16.py](tools/fp8_cast_bf16.py)
- [tools/trace_timeline_viewer.py](tools/trace_timeline_viewer.py)

</details>



## Purpose and Scope

This page documents the evaluation workflows in `slime`, which enable periodic assessment of model performance during training on held-out test datasets. Evaluation uses the same distributed inference infrastructure as training rollouts but operates on separate datasets with configurable sampling parameters, generation logic, and reward backends.

Sources: [slime/utils/eval_config.py:135-190]()

---

## Overview

Evaluation in `slime` is a periodic process that runs alongside training to monitor model performance on test benchmarks. Unlike training rollouts which generate data for policy optimization, evaluation rollouts assess the current model checkpoint against fixed ground-truth or reference datasets.

### Evaluation Flow Diagram

```mermaid
graph TB
    subgraph Execution["Evaluation Execution"]
        Main["MainTrainingLoop"]
        Check["CheckEvalInterval"]
        RM["RolloutManagerEval"]
        EvalFn["EvaluateFunc"]
    end

    subgraph Processing["Per-Dataset Processing"]
        LoadDS["LoadEvalDatasetConfig"]
        GenSamples["GenerateRollout"]
        ComputeRM["ComputeRewards"]
    end

    Log["LogEvalMetrics"]
    Continue["ContinueTraining"]

    Main --> Check
    Check -->|"rollout_id % eval_interval == 0"| RM
    Check -->|"else"| Continue
    RM --> EvalFn
    EvalFn --> LoadDS
    LoadDS --> GenSamples
    GenSamples --> ComputeRM
    ComputeRM --> Log
    Log --> Continue
```

Sources: [slime/utils/eval_config.py:135-190]()

---

## Configuration

### Evaluation Interval and Timing

The primary control for evaluation timing is `--eval-interval`, which specifies how many training rollout cycles occur between evaluations.

| Argument | Description | File Reference |
|----------|-------------|----------------|
| `--eval-interval` | Interval (in rollout counts) to trigger evaluation. | [examples/eval_multi_task/multi_task.sh:58]() |
| `--eval-config` | Path to the YAML configuration for multi-task evaluation. | [examples/eval_multi_task/multi_task.sh:59]() |

When `--eval-interval` is set, the training loop checks the current rollout ID to determine when to trigger the evaluation call. Metrics are logged to monitoring backends (like WandB) under the `eval/` namespace.

Sources: [examples/eval_multi_task/multi_task.sh:57-60]()

---

### Dataset Configuration

Evaluation datasets are configured through structured YAML files parsed into `EvalDatasetConfig` objects [slime/utils/eval_config.py:135-190](). This allows per-dataset overrides for reward models, sampling parameters, timeouts, and early stopping rules.

#### Structured Mode: `--eval-config`
The YAML file defines an `eval` root with a `defaults` block and a `datasets` list [examples/eval_multi_task/multi_task.yaml:1-5]().

```yaml
eval:
  defaults:
    max_response_len: 131072
    top_p: 0.7
  datasets:
    - name: aime
      path: /root/aime-2024/aime-2024.jsonl
      rm_type: deepscaler
      n_samples_per_eval_prompt: 16
```

The `EvalDatasetConfig` class manages these settings, including metadata overrides, custom reward model paths, and server-mode generation endpoints (`app_service`) [slime/utils/eval_config.py:135-190]().

The system resolves these settings via `build_eval_dataset_configs` by prioritizing dataset-specific overrides, then default configuration keys, and finally global command-line arguments [slime/utils/eval_config.py:10-56](), [tests/test_eval_config.py:40-53]().

Sources: [slime/utils/eval_config.py:135-190](), [slime/utils/eval_config.py:10-56](), [examples/eval_multi_task/multi_task.yaml:1-17](), [tests/test_eval_config.py:40-53]()

---

### Sampling Parameters Override

Evaluation can override training rollout parameters to use different sampling strategies. These are mapped via `DATASET_RUNTIME_SPECS` and `DATASET_SAMPLE_SPECS` in `slime/utils/eval_config.py` [slime/utils/eval_config.py:10-99]().

| Argument | Mapping in `DATASET_RUNTIME_SPECS` | Purpose |
|----------|------------------------------------|---------|
| `eval_temperature` | `temperature` | Sampling temperature [slime/utils/eval_config.py:19]() |
| `eval_top_p` | `top_p` | Nucleus sampling threshold [slime/utils/eval_config.py:24]() |
| `eval_max_response_len`| `max_response_len` | Maximum generation length [slime/utils/eval_config.py:34]() |
| `eval_min_new_tokens` | `min_new_tokens` | Minimum generation length [slime/utils/eval_config.py:54]() |

| Argument | Mapping in `DATASET_SAMPLE_SPECS` | Purpose |
|----------|------------------------------------|---------|
| `eval_input_key` | `input_key` | Dataset input column name [slime/utils/eval_config.py:62]() |
| `eval_label_key` | `label_key` | Dataset label column name [slime/utils/eval_config.py:67]() |
| `eval_custom_rm_path` | `custom_rm_path` | Path to custom RM code [slime/utils/eval_config.py:97]() |

Sources: [slime/utils/eval_config.py:10-99](), [slime/utils/eval_config.py:135-190]()

---

## Execution Flow

### Code Entity Space: Evaluation Data Generation

The following diagram bridges natural language concepts of evaluation generation to specific code entities and function calls within the `slime` framework.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLGen[""Evaluation Generation Pipeline""]
        NLSamp[""Dataset Configuration & Samples""]
        NLScore[""Reward Scoring & Verification""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SGL_Rollout["generate_rollout"]
        EvalCfg["EvalDatasetConfig"]
        SampleObj["Sample"]
        AsyncRM["async_rm"]
        BatchedAsyncRM["batched_async_rm"]
        SGL_Router["SGLangRouter"]
    end

    NLGen --> SGL_Rollout
    NLSamp --> EvalCfg
    NLSamp --> SampleObj
    NLScore --> AsyncRM
    NLScore --> BatchedAsyncRM
    SGL_Rollout --> SGL_Router
    EvalCfg --> SGL_Rollout
    SampleObj --> SGL_Rollout
    AsyncRM --> SGL_Rollout
    BatchedAsyncRM --> SGL_Rollout
```

Sources: [slime/utils/eval_config.py:135-190](), [slime/utils/eval_config.py:10-99]()

### Code Entity Space: Evaluation Configuration Resolution

The following diagram bridges the natural language concept of configuration merging to the concrete functions and classes responsible for evaluating specifications.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLConf[""Multi-Task YAML & CLI Arguments""]
        NLResolve[""Resolution Priority (Dataset > Defaults > Args)""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BuildCfg["build_eval_dataset_configs"]
        DatasetClass["EvalDatasetConfig"]
        PickFunc["pick_from_args"]
        SpecsDict["DATASET_RUNTIME_SPECS"]
        LoadFunc["load_function"]
    end

    NLConf --> BuildCfg
    NLResolve --> BuildCfg
    BuildCfg --> DatasetClass
    BuildCfg --> PickFunc
    BuildCfg --> SpecsDict
    DatasetClass --> LoadFunc
```

Sources: [slime/utils/eval_config.py:10-99](), [slime/utils/eval_config.py:135-190](), [tests/test_eval_config.py:40-53]()

---

## Multi-Task Evaluation and Reward Hub

The evaluation system leverages a reward hub to score model responses against reference labels across multiple tasks.

### Multi-Task Configuration
Multi-task evaluations allow running distinct datasets (e.g., AIME, GPQA, IFBench) with separate reward types (`rm_type`) and sample counts per prompt [examples/eval_multi_task/multi_task.yaml:1-17]().

### Reward Metrics and Observability
Metrics are aggregated per evaluation dataset and reported under the `eval/` namespace in training dashboards.

| Metric Category | Description |
|------------------|-------------|
| `eval/*` | Task-specific scores (e.g., pass rate, accuracy) for benchmarks like AIME, GPQA, and IFBench [examples/eval_multi_task/multi_task.yaml:6-17](). |

Sources: [examples/eval_multi_task/multi_task.yaml:1-17]()

---

## Advanced Customization

### Per-Dataset Custom Generation and Server Mode
Individual datasets in `EvalDatasetConfig` can specify a `custom_generate_function_path` or an `app_service` URL [slime/utils/eval_config.py:166-170](). Setting `app_service` routes evaluation requests through an external `AppServer` via `ServerGenerationProxy`.

The `custom_generate_function_path` argument allows users to specify a custom Python function to handle the generation logic for a particular evaluation dataset. This function is loaded dynamically using `load_function` and replaces default generation pipelines. This is particularly useful for tasks requiring specialized generation, such as tool-calling or agentic workflows [slime/utils/eval_config.py:166-170]().

Sources: [slime/utils/eval_config.py:166-170]()

### Trace Timeline Viewer
For deep-dive performance analysis, `tools/trace_timeline_viewer.py` parses rollout trace dumps (`.pt` files) to render interactive execution timelines [tools/trace_timeline_viewer.py:1-7](). It normalizes trace timestamps, spans, and metadata attributes to diagnose bottlenecks in generation or evaluation tasks [tools/trace_timeline_viewer.py:121-205]().

Sources: [slime/utils/eval_config.py:166-170](), [tools/trace_timeline_viewer.py:1-205]()

---

# Page: WandB Integration and Logging

# WandB Integration and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/developer_guide/trace.md](docs/en/developer_guide/trace.md)
- [docs/zh/developer_guide/trace.md](docs/zh/developer_guide/trace.md)
- [slime/observability/rollout_data_utils.py](slime/observability/rollout_data_utils.py)
- [slime/utils/score_centering.py](slime/utils/score_centering.py)
- [tests/test_score_centering.py](tests/test_score_centering.py)
- [tests/test_score_centering_transport.py](tests/test_score_centering_transport.py)

</details>



This document describes the Weights & Biases (WandB) integration in `slime`, covering initialization patterns for distributed training, configuration options, metric organization, and observability tools including Prometheus metrics, the trace timeline viewer, and performance profilers.

## Purpose and Scope

The observability subsystem in `slime` is designed to provide comprehensive telemetry across distributed actor/critic training actors and rollout engines. It unifies experiment tracking via WandB, tracks detailed token and request-level performance from SGLang engines, and records execution traces for request life-cycle inspection.

Sources: [slime/observability/logging_utils.py:1-51]()

## WandB Initialization Architecture

The WandB integration uses a two-stage distributed initialization flow to synchronize all processes to a single run ID, facilitating centralized logging in distributed scenarios (e.g., multi-GPU training with separate rollout actors).

Title: WandB Distributed Initialization Flow and Code Bridge
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        MainTrainingOrchestrator["Main Training Orchestrator"] --> PrimaryInit["Primary Init"]
        PrimaryInit --> WorkerProcessesAndRayActors["Worker Processes and Ray Actors"]
    end

    subgraph CodeEntitySpace
        train_py["train.py / train_async.py"] --> init_tracking["logging_utils.init_tracking()"]
        init_tracking --> init_wandb_primary["logging_utils.init_wandb_primary()"]
        init_wandb_primary --> WANDB_RUN_ID["args.wandb_run_id"]
        WANDB_RUN_ID --> init_wandb_secondary["logging_utils.init_wandb_secondary()"]
        init_wandb_secondary --> WANDB_INIT["wandb.init()"]
    end

    MainTrainingOrchestrator -.-> train_py
    WorkerProcessesAndRayActors -.-> init_wandb_secondary
```
Sources: [slime/observability/logging_utils.py:27-51]()

### Primary-Secondary Initialization Pattern
- **Primary Initialization**: Performed in the main entry point by calling `init_wandb_primary(args)`. This initializes the WandB run, sets `x_primary=True`, and provisions a shared `wandb_run_id` [slime/observability/logging_utils.py:27-40]().
- **Secondary Initialization**: Performed by distributed rollout managers and training actors. They invoke `init_wandb_secondary(args)`, attaching to the existing run by resuming with the shared `wandb_run_id` and setting `x_primary=False` [slime/observability/logging_utils.py:41-51]().

Sources: [slime/observability/logging_utils.py:27-51]()

## Metric Namespaces and Observability

The system organizes metrics into distinct namespaces associated with specific step counters to facilitate logical grouping in dashboards.

### Namespace Definitions and Mappings

| Namespace | Step Metric | Description |
| :--- | :--- | :--- |
| `train/*` | `train/step` | Training loss, KL divergence, and learning rates |
| `rollout/*` | `rollout/step` | Reward statistics and sequence lengths |
| `multi_turn/*` | `rollout/step` | Metrics for multi-turn agentic workflows |
| `passrate/*` | `rollout/step` | Success rates (e.g., pass@1) |
| `eval/*` | `eval/step` | Validation/Evaluation metrics |
| `perf/*` | `rollout/step` | Latency, throughput, and disaggregation metrics |

Sources: [slime/observability/train_metric_utils.py:117-140]()

### Rollout Metrics Aggregation
The system computes detailed metrics from `Sample` objects generated during rollouts:
- **Top-p Kept Vocab**: `_compute_top_p_kept_vocab_metrics` calculates the average number of vocabulary items kept during nucleus sampling, respecting the `loss_mask` and excluding removed samples [tests/test_rollout_metrics.py:20-51]().
- **Performance Metrics**: Aggregates `rollout_time`, `non_generation_time`, and throughput (tokens/sec) via helper routines like `compute_perf_metrics_from_samples` [slime/observability/rollout_metrics.py:61-92]().
- **SGLang Perf**: Prefill and decode durations (e.g., `pd_prefill_forward_duration`, `pd_decode_transfer_duration`) are extracted from sample traces and aggregated by `_compute_sglang_request_perf_metrics` [slime/observability/rollout_metrics.py:95-130](). The fields are defined in `_SGLANG_REQUEST_PERF_FIELDS`, `_SGLANG_PREFILL_PERF_FIELDS`, and `_SGLANG_DECODE_PERF_FIELDS` [slime/observability/rollout_metrics.py:22-43]().
- **Rollout Data Tensorization**: The `tensorize_rollout_data_for_training` function converts various rollout data fields (e.g., `tokens`, `loss_masks`, `rollout_log_probs`, `rollout_topk_token_ids`, `rollout_topk_log_probs`) into CPU tensors with appropriate dtypes for training consumption [slime/observability/rollout_data_utils.py:35-61]().

Sources: [tests/test_rollout_metrics.py:20-51](), [slime/observability/rollout_metrics.py:22-43](), [slime/observability/rollout_metrics.py:61-92](), [slime/observability/rollout_metrics.py:95-130](), [slime/observability/rollout_data_utils.py:35-61]()

## Profiling and Memory Snapshots

`slime` provides integrated profiling capabilities to identify bottlenecks and memory leaks in the training and rollout pipeline.

### Train Profiler
The `TrainProfiler` class manages lifecycle events for PyTorch profiling and memory history tracking [slime/observability/profile_utils.py:14-41]().
- **PyTorch Profiler**: Captures CPU and accelerator activities, including shapes, stacks, and FLOPS via `_create_torch_profiler` [slime/observability/profile_utils.py:43-66]().
- **Memory Snapshots**: Supports `torch` and `memray` recorders through `_BaseMemoryProfiler` implementations [slime/observability/profile_utils.py:69-76]().
- **OOM Observer**: The `_TorchMemoryProfiler` attaches an observer that automatically dumps a memory snapshot to disk when an Out-of-Memory error occurs [slime/observability/profile_utils.py:116-129]().

Sources: [slime/observability/profile_utils.py:14-160]()

### Performance Data Flow

Title: Performance and Trace Data Flow Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        GenerationAndExecution["Generation and Execution"] --> SampleTraceDataCollection["Sample Trace Data Collection"]
        SampleTraceDataCollection --> PerformanceMetricCalculation["Performance Metric Calculation"]
    end

    subgraph CodeEntitySpace
        generate_streaming["generate_streaming()"] --> trace_span["trace_span()"]
        trace_span --> build_sglang_meta_trace_attrs["build_sglang_meta_trace_attrs()"]
        build_sglang_meta_trace_attrs --> Sample["Sample.trace"]
        Sample --> compute_perf_metrics_from_samples["compute_perf_metrics_from_samples()"]
        compute_perf_metrics_from_samples --> WANDB_LOG["logging_utils.log()"]
    end

    GenerationAndExecution -.-> generate_streaming
    SampleTraceDataCollection -.-> Sample
    PerformanceMetricCalculation -.-> compute_perf_metrics_from_samples
```
Sources: [slime/observability/profile_utils.py:14-160](), [slime/observability/trace_utils.py:140-158](), [slime/observability/rollout_metrics.py:61-92]()

## Trace Analysis and Visualization

`slime` allows attaching lightweight execution traces to each rollout sample, capturing span-style events for generation and reward-model calls.

### Trace Utilities
- **`trace_span`**: Records a duration span for a specific target (`Sample` or `TraceHandle`) [docs/en/developer_guide/trace.md:46]().
- **`trace_event`**: Records an instant event [docs/en/developer_guide/trace.md:47]().
- **`trace_function`**: Wraps an entire synchronous or asynchronous function in a span [docs/en/developer_guide/trace.md:48]().
- **`bind_trace`**: Ensures a sample has a trace carrier before passing it across helpers or tasks [docs/en/developer_guide/trace.md:49]().
- **SGLang PD Disaggregation**: The system automatically breaks out Prefill and Decode lanes when SGLang returns disaggregation timings [docs/en/developer_guide/trace.md:39]().

Sources: [docs/en/developer_guide/trace.md:39](), [docs/en/developer_guide/trace.md:46-49]()

### Trace Timeline Viewer
Traces can be inspected offline using dedicated visualization utilities:
- **Data Capture**: Traces are saved within rollout debug `.pt` files using the `--save-debug-rollout-data` argument [docs/en/developer_guide/trace.md:10-15](). The `save_debug_rollout_data` function handles saving to `.pt` or `.straw.json` formats, materializing `TensorRef` objects before saving [slime/observability/rollout_data_utils.py:136-161]().
- **Viewer Script**: The `tools/trace_timeline_viewer.py` script generates an HTML file for visualization [docs/en/developer_guide/trace.md:23-24]().
- **Offline Analysis**: The viewer is built from the saved `.pt` dump, allowing offline inspection on any machine [docs/en/developer_guide/trace.md:116-117]().

Sources: [docs/en/developer_guide/trace.md:10-15](), [docs/en/developer_guide/trace.md:23-24](), [docs/en/developer_guide/trace.md:116-117](), [slime/observability/rollout_data_utils.py:136-161]()

---

# Page: Model Support

# Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py)
- [slime/utils/reloadable_process_group.py](slime/utils/reloadable_process_group.py)
- [slime_plugins/models/glm5/glm5.py](slime_plugins/models/glm5/glm5.py)
- [slime_plugins/models/glm5/ops/indexer.py](slime_plugins/models/glm5/ops/indexer.py)
- [slime_plugins/models/hf_attention.py](slime_plugins/models/hf_attention.py)
- [slime_plugins/models/qwen3_5.py](slime_plugins/models/qwen3_5.py)
- [slime_plugins/models/qwen3_next.py](slime_plugins/models/qwen3_next.py)
- [tests/test_qwen3_linear_attention_cu_seqlens.py](tests/test_qwen3_linear_attention_cu_seqlens.py)
- [tests/test_reloadable_process_group_megatron_bindings.py](tests/test_reloadable_process_group_megatron_bindings.py)
- [tests/test_reloadable_process_group_world.py](tests/test_reloadable_process_group_world.py)

</details>



This wiki page serves as a high-level guide to supported model architectures, weight conversion bridges, and training examples within the `slime` framework. `slime` supports a wide range of state-of-the-art dense and Mixture of Experts (MoE) model families, providing robust integration with the Megatron training backend and SGLang rollout engines.

As a parent page, this section provides an architectural overview of model support. For detailed technical specifications, refer to the following child pages:
- **[Supported Model Architectures](#11.1)** — List supported model families and architecture features including GLM5 sparse MLA attention, Qwen3Next HF-wrapped hybrid attention, Qwen3.5 VLM, and the HF-wrapping approach for novel architectures
- **[Model Bridges (mbridge)](#11.2)** — Explain mbridge plugin system, AutoBridge, and model-specific bridge implementations; also covers the hf_to_megatron direct weight loading system
- **[Dense Model Examples](#11.3)** — Training examples for dense models with configuration scripts; also covers SFT cold-start training with base models and multi-node setups
- **[MoE Model Examples](#11.4)** — Training examples for Mixture of Experts models with EP configuration, including GLM-4.5/4.7/5 ultra-large models, Kimi-K2 and MiniMax-M2

---

## 11.1 Supported Model Architectures

The framework provides native and wrapped support for major open-source and specialized model families. Advanced architectural components such as Multi-Latent Attention (MLA), hybrid attention, and custom routing configurations are handled via custom Megatron specifications and HuggingFace wrapping techniques. For instance, hybrid attention specifications and state-space layers like `Qwen3NextGatedDeltaNet` [slime_plugins/models/qwen3_next.py:27-30]() and `Qwen3_5GatedDeltaNet` [slime_plugins/models/qwen3_5.py:31-36]() integrate linear attention backends with variable-length sequence support. Furthermore, custom attention modules inherit from `HuggingfaceAttention` to interface cleanly with Megatron's context parallelism and tensor parallelism frameworks [slime_plugins/models/hf_attention.py:40-45]().

For detailed architecture breakdowns, custom attention specifications, and novel model integration guides, see [Supported Model Architectures](#11.1).

Sources: [slime_plugins/models/qwen3_next.py:27-30](), [slime_plugins/models/qwen3_5.py:31-36](), [slime_plugins/models/hf_attention.py:40-45]()

---

## 11.2 Model Bridges (mbridge)

To bridge the gap between HuggingFace models used in rollout/inference and Megatron tensors used in training, `slime` implements a flexible model bridge (`mbridge`) plugin system. This system handles parameter remapping, custom specifications, and direct weight loading pipelines, such as converting `Qwen3.5` parameter blocks (including linear attention projections like `in_proj_qkv` and `in_proj_z`) between Megatron and HuggingFace formats [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39]().

For complete details on `AutoBridge`, model-specific bridge implementations, and bidirectional weight conversion pipelines, see [Model Bridges (mbridge)](#11.2).

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39]()

---

## 11.3 Dense Model Examples

`slime` provides pre-configured training scripts and setup guides for various dense model scales. These scripts configure parallel strategies, sequence length, and optimization hyperparameters for standard transformer architectures, while leveraging robust distributed process management utilities like `register_default_process_group` [slime/utils/reloadable_process_group.py:34-41]() and `init_gloo_group` [slime/utils/distributed_utils.py:14-14]() to handle re-loadable actor world topologies.

For specific configuration scripts, SFT cold-start workflows, and multi-node dense training examples, see [Dense Model Examples](#11.3).

Sources: [slime/utils/reloadable_process_group.py:34-41](), [slime/utils/distributed_utils.py:14-14]()

---

## 11.4 MoE Model Examples

Mixture of Experts (MoE) models require specialized configuration parameters such as expert parallelism (EP), routed token dispatcher types, and layer-wise mixture frequencies. Advanced MoE and sparse architectures (such as `GLM5` sparse MLA with indexer functions [slime_plugins/models/glm5/glm5.py:39-50](), [slime_plugins/models/glm5/ops/indexer.py:127-138]()) rely on dedicated custom CUDA/Triton integration kernels to manage sparse activation, routing weights, and block-wise FP8 scaling.

For comprehensive MoE training examples, expert parallelism tuning, and ultra-large scale deployments (such as GLM-5 and Kimi-K2), see [MoE Model Examples](#11.4).

Sources: [slime_plugins/models/glm5/glm5.py:39-50](), [slime_plugins/models/glm5/ops/indexer.py:127-138]()

---

## Architecture and Code Mappings

The diagrams below bridge natural language architecture concepts to specific code entities across the model support subsystem.

Title: Model Architecture to Code Entity Space
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_MLA["Sparse Multi-Latent Attention"]
        NL_HYBRID["Hybrid Gated Delta Net"]
        NL_INDEXER["Indexer Top-K Function"]
        NL_RELOAD["Process Group Re-init"]
    end

    subgraph "Code_Entity_Space"
        CE_MLA_CLS["SparseMLA"]
        CE_GDN_CLS["Qwen3NextGatedDeltaNet"]
        CE_INDEXER_FN["IndexerFunction"]
        CE_RELOAD_REG["register_default_process_group"]
    end

    NL_MLA --> CE_MLA_CLS
    NL_HYBRID --> CE_GDN_CLS
    NL_INDEXER --> CE_INDEXER_FN
    NL_RELOAD --> CE_RELOAD_REG
```
Sources: [slime_plugins/models/glm5/glm5.py:31](), [slime_plugins/models/qwen3_next.py:27](), [slime_plugins/models/glm5/ops/indexer.py:127](), [slime/utils/reloadable_process_group.py:34]()

Title: Configuration and Specification to Code Entities
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_ATTN["HuggingFace Attention Base"]
        NL_CONV["Qwen3.5 HF Conversion"]
        NL_DIST["Gloo Group Initialization"]
    end

    subgraph "Code_Entity_Space"
        CE_ATTN_CLS["HuggingfaceAttention"]
        CE_CONV_FN["convert_qwen3_5_to_hf"]
        CE_GLOO_FN["init_gloo_group"]
    end

    NL_ATTN --> CE_ATTN_CLS
    NL_CONV --> CE_CONV_FN
    NL_DIST --> CE_GLOO_FN
```
Sources: [slime_plugins/models/hf_attention.py:40](), [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34](), [slime/utils/distributed_utils.py:14]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/arch-support-beyond-megatron.md](docs/en/advanced/arch-support-beyond-megatron.md)
- [docs/zh/advanced/arch-support-beyond-megatron.md](docs/zh/advanced/arch-support-beyond-megatron.md)
- [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py)
- [slime/utils/reloadable_process_group.py](slime/utils/reloadable_process_group.py)
- [slime_plugins/models/glm5/glm5.py](slime_plugins/models/glm5/glm5.py)
- [slime_plugins/models/glm5/ops/indexer.py](slime_plugins/models/glm5/ops/indexer.py)
- [slime_plugins/models/hf_attention.py](slime_plugins/models/hf_attention.py)
- [slime_plugins/models/qwen3_5.py](slime_plugins/models/qwen3_5.py)
- [slime_plugins/models/qwen3_next.py](slime_plugins/models/qwen3_next.py)
- [tests/test_qwen3_linear_attention_cu_seqlens.py](tests/test_qwen3_linear_attention_cu_seqlens.py)
- [tests/test_reloadable_process_group_megatron_bindings.py](tests/test_reloadable_process_group_megatron_bindings.py)
- [tests/test_reloadable_process_group_world.py](tests/test_reloadable_process_group_world.py)

</details>



This page documents all model architectures officially supported by SLIME for reinforcement learning post-training. It covers dense transformer models, Mixture of Experts (MoE) models, and specialized linear/hybrid attention architectures. SLIME supports modern model families including GLM, Qwen, DeepSeek, Llama, Kimi, and MiniMax.

## Purpose and Scope

The purpose of this page is to catalog supported model families and architectural features, detailing how SLIME bridges Megatron-LM training with SGLang rollout for complex and novel architectures. This includes the implementation of GLM-5 sparse MLA attention, Qwen3Next and Qwen3.5 HF-wrapped hybrid attention layers, MTP next-token prediction, and the HuggingFace-wrapping approach used for novel architectures.

Sources: [slime_plugins/models/qwen3_next.py:6-8](), [slime_plugins/models/hf_attention.py:63-87]()

## Overview

SLIME provides high-performance RL training by connecting Megatron-LM with SGLang. Architecture support is achieved through three primary mechanisms:
1. **Megatron Spec System**: Custom model specifications (e.g., for Qwen3.5, MiniMax-M2, or GLM-5) that define transformer layer structures [slime_plugins/models/qwen3_next.py:6-8]().
2. **Model Bridges (mbridge)**: Plugins handling weight conversion and architectural mapping between Megatron training and SGLang rollout.
3. **Conversion Pipeline**: Specialized conversion functions in `megatron_to_hf` to translate sharded Megatron tensors into HuggingFace formats [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39]().

### Architecture Mapping and Data Flow

The following diagram illustrates how model families map from the Natural Language Space to the Code Entity Space.

Title: Model Architecture Mapping Flow
```mermaid
graph TB
    subgraph Natural_Language_Space
        GLM5["GLM-5 Sparse MLA"]
        Qwen3N["Qwen3-Next Hybrid"]
        Qwen35["Qwen3.5 VLM"]
    end
    
    subgraph Code_Entity_Space
        SpecQ3N["get_qwen3_next_spec"]
        ConvQ35["convert_qwen3_5_to_hf"]
        GDN_Net["Qwen3NextGatedDeltaNet"]
        GLM5_MLA["SGLangSparseMLA"]
    end

    GLM5 --> GLM5_MLA
    Qwen3N --> SpecQ3N
    Qwen3N --> GDN_Net
    Qwen35 --> ConvQ35
    
    subgraph Source_Files
        FileQ3N_Spec["slime_plugins/models/qwen3_next.py"]
        FileConvQ35["slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py"]
        FileGLM5["slime_plugins/models/glm5/glm5.py"]
    end

    SpecQ3N -.-> FileQ3N_Spec
    ConvQ35 -.-> FileConvQ35
    GLM5_MLA -.-> FileGLM5
```

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-39](), [slime_plugins/models/qwen3_next.py:6-8](), [slime_plugins/models/glm5/glm5.py:31-31]()

## Supported Model Families

### GLM-5 Series
GLM-5 introduces advanced sparse Multi-Head Latent Attention (MLA) and cross-layer index sharing.
* **Sparse MLA**: Implemented via `SGLangSparseMLA` and `SparseMLA` [slime_plugins/models/glm5/glm5.py:31-31](). It uses specialized `lighting_indexer` and `generate_varlen_mask_params` for efficient attention computation [slime_plugins/models/glm5/glm5.py:30-30]().
* **Indexer Alignment**: For FP8 training alignment with SGLang rollouts, SLIME uses `_SGLangAbsorbWeightSTE` and `_SGLangIndexerHeadWeights` to ensure bit-matching dequantization across Blackwell (`sm100`) and Hopper (`sm90`) architectures [slime_plugins/models/glm5/glm5.py:39-102]().
* **Weight Quantization**: The `_get_fp8_aligned_absorb_weight` function handles blockwise quantization (`128x128`) and dequantization to align Megatron training with SGLang UE8M0 or Triton FP8 kernels [slime_plugins/models/glm5/glm5.py:105-164]().

Sources: [slime_plugins/models/glm5/glm5.py:30-164]()

### Qwen Series (Qwen2.5, Qwen3, Qwen3.5)
SLIME supports modern Qwen releases featuring hybrid attention architectures. To support Gated-Delta-Net structures without invasive Megatron core modifications, SLIME wraps official HuggingFace implementations via the `HuggingfaceAttention` abstraction [slime_plugins/models/hf_attention.py:40-48]().

* **Qwen3 Next**: Features a hybrid architecture with variable length support. `Qwen3NextGatedDeltaNet` implements linear attention rules using either `fla` or `flashqla` backends [slime_plugins/models/qwen3_next.py:27-35](). It handles complex tensor reordering for Q, K, V, Z, B, and A parameters [slime_plugins/models/qwen3_next.py:81-108]().
* **Qwen3.5 VLM**: Includes hybrid attention support via `Qwen3_5GatedDeltaNet`. Unlike Qwen3Next which uses combined `in_proj_qkvz`, Qwen3.5 uses separate projections for `in_proj_qkv` and `in_proj_z` [slime_plugins/models/qwen3_5.py:31-36](). It extracts text configuration from the VLM config using `_get_text_config` [slime_plugins/models/qwen3_5.py:23-27]().
* **HuggingfaceAttention Wrapper**: Handles data alignment for sequence parallelism and context parallelism before calling `hf_forward` [slime_plugins/models/hf_attention.py:65-127](). It utilizes all-gather operations across context parallel groups to ensure correct gradient flow when computation is duplicated in context parallel regions [slime_plugins/models/hf_attention.py:94-124]().

Sources: [slime_plugins/models/hf_attention.py:40-151](), [slime_plugins/models/qwen3_next.py:27-164](), [slime_plugins/models/qwen3_5.py:23-153]()

### Multi-Token Prediction (MTP) and Next-N
SLIME supports Multi-Token Prediction layers through specialized bridges and conversion logic.
* **MTP Layers**: MTP layers contain specialized norms (`enorm`, `hnorm`, `final_layernorm`) and projections (`eh_proj`) [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:6-16]().
* **Transformer Components**: Inner transformer layers within MTP blocks are mapped to proxy names for reuse of standard decoder conversion functions [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:17-30]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:6-32]()

## Architecture Features

### Mixture of Experts (MoE)
SLIME supports advanced MoE configurations with specialized routing and expert organization.

| Feature | Description | Code Entity / Reference |
| :--- | :--- | :--- |
| **Shared Experts** | Non-routed MLP layers for stable knowledge retention | `shared_expert_pattern` [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:120-136]() |
| **Routed Experts** | Top-K selected expert blocks | `mlp.experts` [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:99-102]() |
| **Expert Mapping** | Conversion from `linear_fc1/2` to `gate/up/down_proj` | `convert_qwen3_5_to_hf` [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-116]() |

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_5.py:34-136]()

### Hybrid Attention Mechanisms
SLIME integrates `HuggingfaceAttention` as a base class to support non-standard attention layers in Megatron.

Title: Attention Implementation Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        LangQ3N["Qwen3-Next Attention"]
        LangQ35["Qwen3.5 VLM Attention"]
        LangGLM5["GLM-5 Sparse MLA Attention"]
    end

    subgraph Code_Entity_Space
        HF_Attn["HuggingfaceAttention"]
        Q3_Attn["Qwen3NextGatedDeltaNet"]
        Q35_Attn["Qwen3_5GatedDeltaNet"]
        GLM5_Attn["SparseMLA"]
    end

    LangQ3N --> Q3_Attn
    LangQ35 --> Q35_Attn
    LangGLM5 --> GLM5_Attn
    Q3_Attn --> HF_Attn
    Q35_Attn --> HF_Attn
    
    subgraph Kernels_and_Ops
        GatedRule["get_chunk_gated_delta_rule"]
        DeepGEMM["deep_gemm_wrapper"]
    end

    Q3_Attn --> GatedRule
    Q35_Attn --> GatedRule
    GLM5_Attn --> DeepGEMM
```

Sources: [slime_plugins/models/hf_attention.py:40-151](), [slime_plugins/models/qwen3_next.py:27-164](), [slime_plugins/models/qwen3_5.py:31-153](), [slime_plugins/models/glm5/glm5.py:31-68]()

### Distributed Training Utilities
SLIME provides infrastructure to manage complex architectures in distributed environments.
* **ReloadableProcessGroup**: Manages NCCL communicators, allowing teardown and rebuilding of process groups to optimize memory usage [slime/utils/reloadable_process_group.py:79-127](). This is crucial for memory-intensive operations and dynamic resource allocation. The `monkey_patch_torch_dist` function ensures that `dist.new_group` is correctly wrapped to handle backend normalization and group registration, especially for accelerator backends like NCCL [slime/utils/reloadable_process_group.py:146-187](). This patching also rebinds Megatron's import-time collective functions to the patched `torch.distributed` functions, ensuring consistency [tests/test_reloadable_process_group_megatron_bindings.py:16-41]().
* **Process Group Registration**: The `register_default_process_group` function registers the accelerator WORLD group so it can be destroyed and rebuilt [slime/utils/reloadable_process_group.py:34-60]().

Sources: [slime/utils/reloadable_process_group.py:34-187](), [tests/test_reloadable_process_group_megatron_bindings.py:16-41]()

---

# Page: Model Bridges (mbridge)

# Model Bridges (mbridge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/models/mimo-7B-rl.sh](scripts/models/mimo-7B-rl.sh)
- [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py](slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py)
- [slime/backends/megatron_utils/megatron_to_hf/glm4.py](slime/backends/megatron_utils/megatron_to_hf/glm4.py)
- [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py](slime/backends/megatron_utils/megatron_to_hf/glm4moe.py)
- [slime/backends/megatron_utils/megatron_to_hf/llama.py](slime/backends/megatron_utils/megatron_to_hf/llama.py)
- [slime/backends/megatron_utils/megatron_to_hf/mimo.py](slime/backends/megatron_utils/megatron_to_hf/mimo.py)
- [slime/backends/megatron_utils/megatron_to_hf/qwen2.py](slime/backends/megatron_utils/megatron_to_hf/qwen2.py)
- [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py](slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py)

</details>



The `mbridge` subsystem provides bidirectional weight conversion utilities between HuggingFace (HF) model checkpoints and Megatron-Core distributed formats (`torch_dist`). It manages model-specific parameter renaming, shape reshaping, QKV splitting/concatenation, MTP (Multi-Token Prediction) remappings, and post-processing quantization (such as FP8 blockwise and per-tensor calibration) via the entry point function `convert_to_hf` [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-27]().

---

## Core Conversion Architecture and Data Flow

The conversion framework routes incoming parameters through padding removal, model-specific core conversion functions, and quantization processors. The central orchestrator `convert_to_hf` strips `module.` prefixes, removes vocabulary padding via `remove_padding`, delegates to `_convert_to_hf_core`, and applies target quantization configuration [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-26]().

### Diagram: Conversion Pipeline Data Flow from Megatron Tensors to HuggingFace Weights
```mermaid
graph TB
    subgraph "MegatronSpace"
        InputParam["param"]
        InputName["name"]
    end
    
    subgraph "slime/backends/megatron_utils/megatron_to_hf"
        ConvertToHf["convert_to_hf"]
        RemovePadding["remove_padding"]
        CoreConvert["_convert_to_hf_core"]
        QuantizeParams["quantize_params"]
    end
    
    subgraph "Processors"
        QuantizerFP8["quantizer_fp8.py"]
        QuantizerCT["quantizer_compressed_tensors.py"]
    end

    InputParam --> ConvertToHf
    InputName --> ConvertToHf
    ConvertToHf --> RemovePadding
    RemovePadding --> CoreConvert
    CoreConvert --> QuantizeParams
    QuantizeParams --> QuantizerFP8
    QuantizeParams --> QuantizerCT
```
Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:16-26](), [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:6-22]()

---

## Model Dispatch and Bridge Families

The `_convert_to_hf_core` function normalizes the target model name and dispatches tensor mapping logic to model-specific bridge modules [slime/backends/megatron_utils/megatron_to_hf/__init__.py:34-59](). 

| Model Family Identifier | Target Bridge Function | Implementation File Path |
| :--- | :--- | :--- |
| `minimaxm2` | `convert_minimax_m2_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:36-37]() |
| `deepseekv3`, `glm4moelite`, `kimi` | `convert_deepseekv3_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:38-39]() |
| `glm4moe` | `convert_glm4moe_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:40-41]() |
| `glm4` | `convert_glm4_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:42-43]() |
| `qwen3next` | `convert_qwen3_next_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:44-45]() |
| `qwen35` | `convert_qwen3_5_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:46-47]() |
| `qwen3vl` | `convert_qwen3vl_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:48-49]() |
| `qwen3moe`, `qwen2moe` | `convert_qwen3moe_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:50-51]() |
| `qwen2`, `qwen3` | `convert_qwen2_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:52-53]() |
| `llama` | `convert_llama_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:54-55]() |
| `mimo` | `convert_mimo_to_hf` | [slime/backends/megatron_utils/megatron_to_hf/__init__.py:56-57]() |

Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:34-59]()

### Diagram: Model Family Dispatch and Code Entity Mapping
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        _convert_to_hf_core["_convert_to_hf_core"]
        convert_deepseekv3_to_hf["convert_deepseekv3_to_hf"]
        convert_glm4moe_to_hf["convert_glm4moe_to_hf"]
        convert_glm4_to_hf["convert_glm4_to_hf"]
        convert_qwen3moe_to_hf["convert_qwen3moe_to_hf"]
        convert_qwen2_to_hf["convert_qwen2_to_hf"]
        convert_llama_to_hf["convert_llama_to_hf"]
        convert_mimo_to_hf["convert_mimo_to_hf"]
    end

    _convert_to_hf_core -->|"deepseekv3 / kimi"| convert_deepseekv3_to_hf
    _convert_to_hf_core -->|"glm4moe"| convert_glm4moe_to_hf
    _convert_to_hf_core -->|"glm4"| convert_glm4_to_hf
    _convert_to_hf_core -->|"qwen3moe"| convert_qwen3moe_to_hf
    _convert_to_hf_core -->|"qwen2 / qwen3"| convert_qwen2_to_hf
    _convert_to_hf_core -->|"llama"| convert_llama_to_hf
    _convert_to_hf_core -->|"mimo"| convert_mimo_to_hf
```
Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:34-59]()

---

## Quantization Processors

Quantization configuration is evaluated via `quantize_params`, which delegates to specific quantization handlers [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:6-22]().

* **FP8 Quantization (`quantize_params_fp8`)**: Supports `e4m3` format with dynamic activation schemes [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:10-14](). Handles block-wise scaling (`weight_block_size`), Blackwell DeepGEMM UE8M0 packing (`transform_scale_ue8m0`), and Triton block-wise casting (`blockwise_cast_to_fp8_triton`) [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:129-141]().
* **Compressed Tensors (`quantize_params_compressed_tensors`)**: Manages low-bit integer compression formats (e.g., INT4) [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:15-19]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/processors/__init__.py:6-22](), [slime/backends/megatron_utils/megatron_to_hf/processors/quantizer_fp8.py:10-149]()

---

## Specialized Architecture Mappings

### DeepSeek-V3 and MLA Structures
In `convert_deepseekv3_to_hf`, Multi-head Latent Attention (MLA) and indexer parameters require precise chunking and tensor reordering [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:6-107](). For instance, indexer projection tensors (`wq_b`, `wk`, `k_norm`) undergo 64-element chunk splitting and swapping to match SGLang runtime expectations [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:71-89](). Expert FFN layers split `linear_fc1` weights into gate and up projections (`gate_proj`, `up_proj`) [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:30-36]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/deepseekv3.py:6-107]()

### GLM-4 and GLM-4-MoE
The `convert_glm4_to_hf` function handles the specific parameter mapping for GLM-4 models [slime/backends/megatron_utils/megatron_to_hf/glm4.py:5-74](). It manages the splitting of QKV weights and biases, and the mapping of MLP linear layers (`linear_fc1`, `linear_fc2`) to HuggingFace's `gate_up_proj` and `down_proj` [slime/backends/megatron_utils/megatron_to_hf/glm4.py:26-57](). It also includes mappings for QK normalization layers and sandwich norms [slime/backends/megatron_utils/megatron_to_hf/glm4.py:64-73]().

For GLM-4-MoE models, `convert_glm4moe_to_hf` extends this by handling expert and shared expert parameters. It maps `mlp.experts.linear_fc1` to `gate_proj` and `up_proj`, and `mlp.experts.linear_fc2` to `down_proj` for individual experts [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:26-41](). Similar mappings are applied for shared experts [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:46-61](). MTP layers are also handled by recursively calling the conversion function with adjusted layer indices [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:121-137]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/glm4.py:5-74](), [slime/backends/megatron_utils/megatron_to_hf/glm4moe.py:26-137]()

### Qwen2, Qwen3, and Qwen3-Next
The `convert_qwen2_to_hf` function provides the mapping for Qwen2 and Qwen3 models [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:5-71](). It splits QKV weights and biases, and maps MLP layers (`linear_fc1`, `linear_fc2`) to `gate_proj`, `up_proj`, and `down_proj` respectively [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:25-59]().

For Qwen3 Next and MiMo models incorporating Multi-Token Prediction (MTP), `convert_qwen3_next_to_hf` and `convert_mimo_to_hf` manage custom projections (`eh_proj.weight`, `enorm.weight`, `hnorm.weight`, `final_layernorm.weight`) and recursive inner transformer layer routing [slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:6-41](), [slime/backends/megatron_utils/megatron_to_hf/mimo.py:6-74]().

For Qwen3-MoE models, `convert_qwen3moe_to_hf` handles the expert and shared expert structures. It maps expert `linear_fc1` and `linear_fc2` to their respective HuggingFace counterparts [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:26-43](). Shared expert parameters are also mapped, including `gate_weight` for shared expert gates [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:46-60]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen2.py:5-71](), [slime/backends/megatron_utils/megatron_to_hf/qwen3moe.py:26-60](), [slime/backends/megatron_utils/megatron_to_hf/mimo.py:6-74](), [slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:6-41]()

### Llama
The `convert_llama_to_hf` function handles the specific parameter mapping for Llama models [slime/backends/megatron_utils/megatron_to_hf/llama.py:5-53](). It manages the splitting of QKV weights and the mapping of MLP linear layers (`linear_fc1`, `linear_fc2`) to HuggingFace's `gate_proj`, `up_proj`, and `down_proj` [slime/backends/megatron_utils/megatron_to_hf/llama.py:26-45]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/llama.py:5-53]()

### Q-LoRA and MQA Pairing Caching
When `args.q_lora_rank` is specified, `_convert_to_hf_core` caches paired tensors such as `q_a_proj` and `kv_a_proj_with_mqa` to ensure atomic serialization order compatible with inference backends [slime/backends/megatron_utils/megatron_to_hf/__init__.py:62-87]().

Sources: [slime/backends/megatron_utils/megatron_to_hf/__init__.py:62-87]()

---

## `hf_to_megatron` Loading

The `slime` framework provides a utility `tools/convert_hf_to_torch_dist.py` to convert HuggingFace checkpoints into Megatron-Core's distributed format. This script initializes a Megatron model and then uses `load_hf_weights` [slime/backends/megatron_utils/hf_to_megatron.py]() to populate it with weights from a HuggingFace checkpoint.

The conversion process involves:
1. **Argument Parsing**: `add_convertion_args` adds specific arguments for HF conversion, such as `--hf-checkpoint` and `--custom-model-provider-path` [tools/convert_hf_to_torch_dist.py:21-38](). `set_default_megatron_args` applies common Megatron configurations [slime/backends/megatron_utils/arguments.py:151-173]().
2. **Distributed Initialization**: Sets up the distributed environment using `torch.distributed` [tools/convert_hf_to_torch_dist.py:95-111]().
3. **Megatron Model Creation**: `get_model` is called with `get_model_provider_func(args)` to instantiate the Megatron model [tools/convert_hf_to_torch_dist.py:119]().
   - `get_model_provider_func` [slime/backends/megatron_utils/model_provider.py:115-165]() is responsible for building the Megatron model. It can use a custom model provider specified by `--custom-model-provider-path` [slime/backends/megatron_utils/model_provider.py:120-137]().
   - For critic models, it replaces the LM head with a single-output value head using `_set_critic_output_layer` [slime/backends/megatron_utils/model_provider.py:103-112]().
   - It also handles specific model configurations like `freeze_indexer` for DSA models [slime/backends/megatron_utils/model_provider.py:159-161]().
4. **HF Weight Loading**: `load_hf_weights(args, model, hf_model_path)` is the core function that maps and loads the HF weights into the Megatron model [tools/convert_hf_to_torch_dist.py:123]().
5. **Checkpoint Saving**: The converted model is saved as a Megatron checkpoint [tools/convert_hf_to_torch_dist.py:134]().

### Custom Model Provider
The `--custom-model-provider-path` argument allows users to provide a custom function to build the Megatron model. This function is loaded using `slime.utils.misc.load_function` [slime/backends/megatron_utils/model_provider.py:125](). This enables support for highly customized model architectures not directly covered by the default Megatron `GPTModel` [slime/backends/megatron_utils/model_provider.py:120-137]().

### MLA Self-Attention Customization
The `MLASelfAttention` class in `slime.backends.megatron_utils.model_provider` [slime/backends/megatron_utils/model_provider.py:35-44]() overrides Megatron's default `_resolve_qk_norm_config` to prevent the introduction of a Q norm for HF MLA models (e.g., Moonlight) when Q-LoRA is not used. This ensures compatibility with HF models that do not have a Q norm [slime/backends/megatron_utils/model_provider.py:35-44]().

### GLM Transformer Layer Customization
The `GLMTransformerLayer` in `slime_plugins/models/glm4.py` [slime_plugins/models/glm4.py:8-31]() extends Megatron's `TransformerLayer` to support `post_self_attn_layernorm` and `post_mlp_layernorm`. These are added as `TENorm` modules and registered as forward hooks to the self-attention and MLP submodules, respectively [slime_plugins/models/glm4.py:15-31](). The `add_post_layernorms` function recursively applies this customization to the transformer layer specifications [slime_plugins/models/glm4.py:34-44](). The `get_glm_spec` function then uses these arguments when constructing the `gpt_layer_with_transformer_engine_spec` [slime_plugins/models/glm4.py:47-57]().

### DeepEP and Torch Memory Saver Patch
The `slime.backends.megatron_utils.__init__.py` file includes a patch for `deep_ep.Buffer.__init__` when `deep_ep` and `torch_memory_saver` are installed [slime/backends/megatron_utils/__init__.py:9-44](). This patch temporarily disables `torch_memory_saver`'s "interesting region" tracking during the initialization of `deep_ep.Buffer` objects. This is crucial because `deep_ep` owns persistent buffers and may initialize them on its internal streams, which could interfere with `torch_memory_saver`'s allocation tracking. The original "interesting region" state is restored after initialization, ensuring correct memory tracking behavior [slime/backends/megatron_utils/__init__.py:20-41](). This behavior is tested in `tests/test_deep_ep_tms_patch.py` [tests/test_deep_ep_tms_patch.py:34-69]().

### Diagram: HF to Megatron Conversion Flow
```mermaid
graph TD
    A["HuggingFaceCheckpoint"] --> B["tools/convert_hf_to_torch_dist.py"]
    B --> C["ParseArguments"]
    C --> D["InitializeDistributed"]
    D --> E["get_model_provider_func"]
    E --> F{"CustomPath?"}
    F -- "Yes" --> G["load_function"]
    F -- "No" --> H["GPTModel"]
    G --> I["BuildMegatronModel"]
    H --> I
    I --> J["_set_critic_output_layer"]
    J --> K["load_hf_weights"]
    K --> L["save_checkpoint"]
    L --> M["MegatronTorchDistCheckpoint"]

    subgraph "ModelProviderDetails"
        E --> E1["MLASelfAttention"]
        E --> E2["GLMTransformerLayer"]
    end

    subgraph "MemoryManagement"
        D --> D1["DeepEPTMSPatch"]
    end
```
Sources: [tools/convert_hf_to_torch_dist.py:21-143](), [slime/backends/megatron_utils/arguments.py:151-173](), [slime/backends/megatron_utils/model_provider.py:115-165](), [slime/backends/megatron_utils/model_provider.py:103-112](), [slime/backends/megatron_utils/model_provider.py:35-44](), [slime_plugins/models/glm4.py:8-57](), [slime/backends/megatron_utils/__init__.py:9-44](), [tests/test_deep_ep_tms_patch.py:34-69]()

---

# Page: Dense Model Examples

# Dense Model Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.rocm](docker/Dockerfile.rocm)
- [docs/en/examples/qwen3-4b-base-openhermes.md](docs/en/examples/qwen3-4b-base-openhermes.md)
- [docs/zh/examples/qwen3-4b-base-openhermes.md](docs/zh/examples/qwen3-4b-base-openhermes.md)
- [examples/multi_agent/run-qwen3-30B-A3B-multi-agent.sh](examples/multi_agent/run-qwen3-30B-A3B-multi-agent.sh)
- [examples/retool/retool_qwen3_4b_rl.sh](examples/retool/retool_qwen3_4b_rl.sh)
- [examples/retool/retool_qwen3_4b_sft.sh](examples/retool/retool_qwen3_4b_sft.sh)
- [scripts/run-qwen3-30B-A3B.sh](scripts/run-qwen3-30B-A3B.sh)
- [scripts/run-qwen3-4B-amd.sh](scripts/run-qwen3-4B-amd.sh)
- [scripts/run-qwen3-4B-base-sft.sh](scripts/run-qwen3-4B-base-sft.sh)
- [scripts/run-qwen3-4B.sh](scripts/run-qwen3-4B.sh)

</details>



This page provides practical configuration examples and workflows for training dense (non-MoE) language models with `slime`. Dense models are characterized by uniform feedforward layers across all transformer blocks, in contrast to Mixture-of-Experts (MoE) models that employ sparse expert routing.

For MoE model training examples, see [MoE Model Examples](#11.4). For general model support and architecture details, see [Supported Model Architectures](#11.1). For checkpoint conversion procedures, see [Quick Start Tutorial](#2.2).

Sources: `[scripts/run-qwen3-4B.sh:37-47]`, `[scripts/run-qwen3-4B-base-sft.sh:27-51]()`

## Supported Dense Model Families

`slime` supports several dense model architectures through dedicated model bridges. These bridges handle the mapping between HuggingFace and Megatron parameter naming conventions.

| Model Family | Parameter Sizes | Bridge Script | Key Features |
|-------------|----------------|--------------|--------------|
| GLM4 | 9B | `scripts/run-glm4-9B.sh` `[scripts/run-glm4-9B.sh:27]()` | QK LayerNorm, Multi-Latent Attention |
| Qwen3 | 4B, 27B, 32B, 235B | `scripts/run-qwen3-4B.sh` `[scripts/run-qwen3-4B.sh:38]()`, `scripts/run-qwen3-30B-A3B.sh` `[scripts/run-qwen3-30B-A3B.sh:28]()` | GQA, RoPE, SwiGLU, rotary-base support |
| DeepSeek-R1 | 671B (Dense Logic) | `scripts/run-deepseek-r1.sh` `[scripts/run-deepseek-r1.sh:27]()` | MLA attention, DeepEP communication, MTP support |

Sources: `[scripts/run-qwen3-30B-A3B.sh:28]`, `[scripts/run-qwen3-4B.sh:38]`, `[scripts/run-glm4-9B.sh:27]`, `[scripts/run-deepseek-r1.sh:27]()`

## Dense Model Configuration Overview

The configuration for dense models involves defining the transformer architecture and selecting appropriate parallelism strategies based on model size.

Title: "Dense Model Configuration Flow"
```mermaid
graph TB
subgraph "Model_Architecture_Selection"
FAMILY["FAMILY"] --> FAMILY_NAME["Model Family<br/>(GLM4/Qwen3)"]
SIZE["SIZE"] --> PARAM_SIZE["Parameter Size<br/>(4B/9B/30B/235B)"]
end

subgraph "Configuration_Files"
SCRIPT["SCRIPT"] --> SCRIPT_PATH["scripts/models/*.sh<br/>Architecture parameters"]
FAMILY_NAME --> SCRIPT
PARAM_SIZE --> SCRIPT
end

subgraph "Model_Parameters_Megatron"
LAYERS["LAYERS"] --> NUM_LAYERS["--num-layers"]
HIDDEN["HIDDEN"] --> HIDDEN_SIZE["--hidden-size"]
FFN["FFN"] --> FFN_HIDDEN_SIZE["--ffn-hidden-size"]
HEADS["HEADS"] --> NUM_ATTN_HEADS["--num-attention-heads"]
GQA["GQA"] --> NUM_QUERY_GROUPS["--num-query-groups"]
ROPE["ROPE"] --> ROTARY_BASE["--rotary-base"]
VOCAB["VOCAB"] --> VOCAB_SIZE["--vocab-size"]

SCRIPT --> LAYERS
SCRIPT --> HIDDEN
SCRIPT --> FFN
SCRIPT --> HEADS
SCRIPT --> GQA
SCRIPT --> ROPE
SCRIPT --> VOCAB
end

subgraph "Parallelism_Strategy"
TP["TP"] --> TP_SIZE["--tensor-model-parallel-size"]
PP["PP"] --> PP_SIZE["--pipeline-model-parallel-size"]
CP["CP"] --> CP_SIZE["--context-parallel-size"]

PARAM_SIZE --> TP
PARAM_SIZE --> PP
PARAM_SIZE --> CP
end
```

Sources: `[scripts/run-qwen3-4B.sh:65-89]`, `[scripts/run-qwen3-30B-A3B.sh:65-81]()`

**Typical Configuration Patterns for Dense Models**

| Model | TP | PP | CP | Recompute | Dynamic Batch (Tokens) |
|---------------|----|----|----|-----------|-------------------------|
| Qwen3-4B | 2 | 1 | 1 | 1 Layer | 9216 `[scripts/run-qwen3-4B.sh:90]()` |
| GLM4-9B | 2 | 1 | 2 | 1 Layer | 4608 `[scripts/run-glm4-9B.sh:78]()` |
| Qwen3-30B-A3B | 4 | 1 | 1 | 1 Layer | 20480 `[scripts/run-qwen3-30B-A3B.sh:80]()` |
| Qwen3-235B-A22B | 4 | 4 | 2 | 1 Layer | 16384 `[scripts/run-deepseek-r1.sh:80]()` |
| DeepSeek-R1 | 8 | 4 | 4 | 1 Layer | 16384 `[scripts/run-deepseek-r1.sh:80]()` |

Sources: `[scripts/run-qwen3-4B.sh:65-90]`, `[scripts/run-glm4-9B.sh:64-78]`, `[scripts/run-qwen3-30B-A3B.sh:65-81]`, `[scripts/run-deepseek-r1.sh:66-81]()`

## Training Workflow Execution

Training dense models follows a standard pipeline: converting HuggingFace weights to a distributed Megatron format, followed by RL (GRPO) or SFT training loops.

Title: "Training Execution Sequence bridging Natural Language Space to Code Entity Space"
```mermaid
sequenceDiagram
participant USER as "User Script <br/>scripts/run-*.sh"
participant RAY as "Ray Job Submitter <br/>ray job submit"
participant TRAIN as "Training Entry Point <br/>train.py"
participant ACTOR as "MegatronTrainRayActor <br/>slime.training.megatron_actor"
participant SGL as "SGLangEngine <br/>slime.rollout.sglang_actor"

USER->>RAY: "ray job submit"
RAY->>TRAIN: "Initialize train.py"
TRAIN->>ACTOR: "Init Megatron Backend (TP/PP/CP)"
TRAIN->>SGL: "Spawn Rollout Engines"

loop Rollout-Train Cycle
    TRAIN->>SGL: "Request Generation (Prompts)"
    SGL-->>TRAIN: "Return Samples (Tokens + Logprobs)"
    TRAIN->>ACTOR: "Compute RL Loss (GRPO) or SFT Loss"
    ACTOR-->>TRAIN: "Update Weights"
    TRAIN->>SGL: "UpdateWeightFromTensor / Distributed"
end
```

Sources: `[scripts/run-qwen3-30B-A3B.sh:150-165]`, `[scripts/run-qwen3-4B.sh:157-172]()`

## Example 1: Qwen3-4B Cold-Start SFT

For base models that require initial instruction tuning before RL, `slime` provides SFT cold-start examples.

- **SFT Configuration**: Enabled by setting `--loss-type sft_loss` and `--rollout-function-path slime.rollout.sft_rollout.generate_rollout` `[scripts/run-qwen3-4B-base-sft.sh:37-48]()`.
- **Async Execution**: Uses `train.py` with `--debug-train-only` to focus on training without rollout, which is typical for SFT `[scripts/run-qwen3-4B-base-sft.sh:50]()`.
- **Optimization**: SFT training typically uses `--calculate-per-token-loss` and `--disable-compute-advantages-and-returns` to match standard supervised learning objectives `[scripts/run-qwen3-4B-base-sft.sh:48-49]()`.

Sources: `[scripts/run-qwen3-4B-base-sft.sh:37-51]`, `[examples/retool/retool_qwen3_4b_sft.sh:38-51]()`

## Example 2: Qwen3-4B GRPO Training

The Qwen3-4B example demonstrates a standard RL training setup using the GRPO advantage estimator on a single node with 8 GPUs `[scripts/run-qwen3-4B.sh:31-151]()`.

- **Checkpoint Configuration**: Loads reference weights from a distributed format (`--ref-load`) and saves actor weights to a slime-specific directory `[scripts/run-qwen3-4B.sh:40-47]()`.
- **Rollout Parameters**: Uses the `deepscaler` reward model type `[scripts/run-qwen3-4B.sh:56]()` and generates 8 samples per prompt `[scripts/run-qwen3-4B.sh:59]()`.
- **Dynamic Sampling**: Supports complex sampling schemes via rollout configurations and balance data flags `[scripts/run-qwen3-4B.sh:50-64]()`.

Sources: `[scripts/run-qwen3-4B.sh:39-64]()`

## Example 3: Multi-Node Setup (Qwen3-30B-A3B)

Large-scale models require multi-node Ray orchestration. The Qwen3-30B-A3B script provides a comprehensive multi-node setup with expert parallelism and tensor parallelism `[scripts/run-qwen3-30B-A3B.sh:115-165]()`.

- **Ray Cluster Initialization**: The master node starts with `ray start --head` `[scripts/run-qwen3-30B-A3B.sh:138-139]()`.
- **Resource Scaling**: The job is submitted with `--actor-num-nodes 1` (or multi-node equivalents) and 8 GPUs per node `[scripts/run-qwen3-30B-A3B.sh:153-154]()`.
- **Parallelism**: Uses TP4, PP1, CP2, EP8 to manage parameter distribution `[scripts/run-qwen3-30B-A3B.sh:66-71]()`.
- **Optimizer Offload**: `--optimizer-cpu-offload` and `--overlap-cpu-optimizer-d2h-h2d` are used to save GPU memory for large models `[scripts/run-qwen3-30B-A3B.sh:108-109]()`.

Sources: `[scripts/run-qwen3-30B-A3B.sh:137-165]()`

## Dynamic Batching and Data Packing

All dense model examples utilize `--use-dynamic-batch-size`. This allows the system to pack multiple sequences into a single training step based on a token count budget (`--max-tokens-per-gpu`), rather than a fixed number of sequences.

- **Qwen3-4B**: 9216 tokens `[scripts/run-qwen3-4B.sh:90]()`
- **GLM4-9B**: 4608 tokens `[scripts/run-glm4-9B.sh:78]()`
- **Qwen3-30B-A3B**: 20480 tokens `[scripts/run-qwen3-30B-A3B.sh:80]()`
- **DeepSeek-R1**: 16384 tokens `[scripts/run-deepseek-r1.sh:80]()`

Sources: `[scripts/run-qwen3-4B.sh:88-90]`, `[scripts/run-glm4-9B.sh:77-78]`, `[scripts/run-qwen3-30B-A3B.sh:79-80]`, `[scripts/run-deepseek-r1.sh:79-80]()`

## Model Bridge Association

Title: "Dense Model Bridge Mapping"
```mermaid
graph TD
subgraph "Natural_Language_Space"
    QWEN3_FAMILY["Qwen3 Family"]
    GLM4_FAMILY["GLM4 Family"]
    DEEPSEEK_R1["DeepSeek R1"]
end

subgraph "Code_Entity_Space"
    QWEN3_SH["scripts/models/qwen3-4B.sh"]
    QWEN3_30B_SH["scripts/models/qwen3-30B-A3B.sh"]
    GLM4_SH["scripts/models/glm4-9B.sh"]
    DEEPSEEK_SH["scripts/models/deepseek-v3.sh"]
    CONVERT_SCRIPT["tools/convert_hf_to_torch_dist.py"]
end

QWEN3_FAMILY --> QWEN3_SH
QWEN3_FAMILY --> QWEN3_30B_SH
GLM4_FAMILY --> GLM4_SH
DEEPSEEK_R1 --> DEEPSEEK_SH

QWEN3_SH --> CONVERT_SCRIPT
QWEN3_30B_SH --> CONVERT_SCRIPT
GLM4_SH --> CONVERT_SCRIPT
DEEPSEEK_SH --> CONVERT_SCRIPT
```

Sources: `[scripts/run-qwen3-30B-A3B.sh:28]`, `[scripts/run-qwen3-4B.sh:38]`, `[scripts/run-glm4-9B.sh:27]`, `[scripts/run-deepseek-r1.sh:27]()`

---

# Page: MoE Model Examples

# MoE Model Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/models/qwen3-next-80B-A3B.sh](scripts/models/qwen3-next-80B-A3B.sh)
- [scripts/run-glm4.7-30B-A3B.sh](scripts/run-glm4.7-30B-A3B.sh)
- [scripts/run-glm4.7-355B-A32B.sh](scripts/run-glm4.7-355B-A32B.sh)
- [scripts/run-kimi-k2-Thinking.sh](scripts/run-kimi-k2-Thinking.sh)
- [scripts/run-qwen3.5-27B.sh](scripts/run-qwen3.5-27B.sh)
- [slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py](slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py)

</details>



## Purpose and Scope

This page documents training examples for Mixture of Experts (MoE) models in `slime`, including configuration strategies for expert parallelism (EP), distributed inference optimization via Data Parallel (DP) Attention, and memory management for large-scale MoE deployments. MoE models require specialized parallelism configurations beyond standard dense models to efficiently distribute expert computations across GPUs.

This section covers high-performance MoE architectures including **GLM-4.5/4.7/5 ultra-large models**, **Qwen3-30B-A3B**, **Qwen3-Next-80B-A3B**, **Moonlight-16B-A3B**, and **Kimi-K2 / DeepSeek-V3**, highlighting their unique requirements such as Multi-Token Prediction (MTP) training, DeepEP kernel integration, and custom weight conversion routines like `[slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:44-153]()`.

Sources: [scripts/models/qwen3-next-80B-A3B.sh:16-58](), [scripts/run-glm4.7-30B-A3B.sh:65-79]()

---

## MoE Architecture and Parallelism

MoE models in `slime` utilize a combination of standard Megatron-LM parallelism and MoE-specific dimensions to balance compute and memory across nodes.

### Parallelism Configuration Space

The following diagram bridges natural language configuration arguments to the underlying model components and code entity structures:

**Configuration to Architecture Mapping**
```mermaid
graph TB
    subgraph "Model_Components_Code_Entity_Space"
        DENSE["SelfAttention & LayerNorm (MegatronModel)"]
        ROUTER["MoE_Router (mlp.router.weight)"]
        EXPERTS["MoE_Experts (mlp.experts.linear_fc1/fc2)"]
        SHARED["Shared_Experts (mlp.shared_experts)"]
    end

    subgraph "Parallelism_Config_Natural_Language_Space"
        TP["--tensor-model-parallel-size"]
        EP["--expert-model-parallel-size"]
        ETP["--expert-tensor-parallel-size"]
        CP["--context-parallel-size"]
    end

    TP -.-> DENSE
    TP -.-> SHARED
    EP -.-> EXPERTS
    ETP -.-> EXPERTS
    CP -.-> DENSE
    TP -.-> ROUTER
```
Sources: [scripts/models/qwen3-next-80B-A3B.sh:16-58](), [scripts/run-glm4.7-30B-A3B.sh:65-70]()

### Key Performance Arguments

For large MoE models, the following performance arguments are standard in training launch scripts:

| Argument | Description | Example (Qwen3-Next / GLM) |
| :--- | :--- | :--- |
| `--expert-model-parallel-size` | Number of GPUs to distribute experts across. | `8` [scripts/run-glm4.7-30B-A3B.sh:69-69]() |
| `--moe-token-dispatcher-type` | Dispatcher algorithm (`alltoall`, `flex`). | `flex` [scripts/run-glm4.7-30B-A3B.sh:153-153]() |
| `--moe-enable-deepep` | Enables high-performance DeepEP kernels for MoE. | `True` [scripts/run-glm4.7-30B-A3B.sh:154-154]() |
| `--use-dynamic-batch-size` | Adjusts batching based on sequence length. | `True` [scripts/run-glm4.7-30B-A3B.sh:76-76]() |

Sources: [scripts/run-glm4.7-30B-A3B.sh:65-79](), [scripts/run-glm4.7-30B-A3B.sh:153-154]()

---

## Example: Qwen3-30B-A3B & Qwen3-Next-80B-A3B

Qwen3-30B-A3B and Qwen3-Next models utilize high-performance configurations for large-scale mathematical reasoning tasks using specialized token dispatching and MTP bridges (`[slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:6-41]()`).

### Training Configuration & Weight Conversion
- **Parallelism**: TP=2 to 4, PP=1, CP=4, EP=8 [scripts/run-glm4.7-30B-A3B.sh:65-70]().
- **Token Dispatcher**: Utilizes `--moe-token-dispatcher-type alltoall` or `flex` with grouped GEMM (`--moe-grouped-gemm`) [scripts/models/qwen3-next-80B-A3B.sh:45-49]().
- **MTP Layer Conversion**: `_convert_mtp_layer` in `[slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:6-41]()` translates Megatron MTP wrapper layers (`enorm`, `hnorm`, `eh_proj`) into HuggingFace format parameters (`mtp.pre_fc_norm_embedding.weight`, `mtp.fc.weight`).

Sources: [slime/backends/megatron_utils/megatron_to_hf/qwen3_next.py:6-41](), [scripts/models/qwen3-next-80B-A3B.sh:16-58]()

---

## Example: GLM-4.5 / 4.7 / 5 (Flash)

GLM-4.7-Flash is a Mixture-of-Experts model with routed experts and shared expert structures, defined in `[scripts/run-glm4.7-30B-A3B.sh]()`.

### MTP Training and Speculative Decoding
- **MTP Layers**: Configured with `--mtp-num-layers 1` to load Multi-Token Prediction weights [scripts/run-glm4.7-30B-A3B.sh:82-82]().
- **Joint Training**: Enabled via `--enable-mtp-training` with a loss scaling factor of 0.2 [scripts/run-glm4.7-30B-A3B.sh:83-84]().
- **Inference Acceleration**: SGLang uses speculative decoding with `EAGLE` and draft tokens (`--sglang-speculative-algorithm EAGLE`) [scripts/run-glm4.7-30B-A3B.sh:133-136]().

Sources: [scripts/run-glm4.7-30B-A3B.sh:81-85](), [scripts/run-glm4.7-30B-A3B.sh:133-136]()

---

## Example: Kimi-K2 and DeepSeek-V3

The Kimi-K2 and DeepSeek-V3 architectures operate at massive expert scales, requiring extreme memory management strategies, Multi-Latent Attention (MLA), and specialized synchronization buffers.

### Massive Scale Configuration
- **Parallelism**: TP=8, PP=4/8, CP=2/4, EP=32 for distributed expert scaling [scripts/run-glm4.7-355B-A32B.sh:66-70]().
- **Model Arguments**: Employs expert tensor parallel configurations and router score scaling functions [scripts/run-kimi-k2-Thinking.sh:71-76]().
- **Inference**: SGLang runs with EP=16 and DP=8 (`--sglang-ep-size 16`, `--sglang-dp-size 8`) to balance the throughput of large-scale MoE models [scripts/run-kimi-k2-Thinking.sh:131-135]().

Sources: [scripts/run-kimi-k2-Thinking.sh:71-143](), [scripts/run-glm4.7-355B-A32B.sh:65-132]()

---

## Example: Moonlight-16B-A3B

Moonlight-16B-A3B provides a compact yet high-performance MoE implementation with Multi-Latent Attention and shared experts.

### Configuration Details
- **Architecture**: `--num-layers`, `--hidden-size`, `--num-experts`, and `--moe-shared-expert-intermediate-size` settings.
- **Router Settings**: Uses pre-softmax, sigmoid or softmax score functions, and expert bias options.

Sources: [scripts/run-glm4.7-30B-A3B.sh:1-187]()

---

## Rollout Configuration for MoE

MoE models require specific SGLang configurations to handle distributed experts during inference.

### Distributed Execution Flow

The following diagram bridges rollout configuration arguments to runtime code entities in the `RolloutManager`, `SlimeRouter`, and `SGLangEngine` components:

**MoE Rollout Orchestration and Code Map**
```mermaid
graph LR
    subgraph "Training_Process_Code_Entity_Space"
        TRAIN["MegatronTrainRayActor (\"TrainStep\")"]
        WEIGHTS["TensorBackuper (\"WeightBuffer\")"]
    end

    subgraph "Rollout_System_Code_Entity_Space"
        RM["RolloutManager"]
        ROUTER["SlimeRouter"]
    end

    subgraph "SGLang_Engine_Code_Entity_Space"
        SGL1["SGLangEngine (\"EP_Rank_0\")"]
        SGL2["SGLangEngine (\"EP_Rank_N\")"]
    end

    TRAIN --> WEIGHTS
    WEIGHTS -- "UpdateWeightFromTensor" --> SGL1
    WEIGHTS -- "UpdateWeightFromTensor" --> SGL2
    RM --> ROUTER
    ROUTER -- "HTTP_Generate" --> SGL1
    SGL1 <--> SGL2 -- "NCCL_AlltoAll (\"DeepEP\")" --> SGL1
```
Sources: [scripts/run-glm4.7-355B-A32B.sh:117-125](), [scripts/run-glm4.7-30B-A3B.sh:124-141]()

### DP Attention and EP Size

| Parameter | Purpose | Example (GLM-4.7-355B-A32B) |
| :--- | :--- | :--- |
| `--sglang-enable-dp-attention` | Enables distributing expert computation across DP ranks. | `True` [scripts/run-glm4.7-355B-A32B.sh:120-120]() |
| `--sglang-dp-size` | Sets the data parallel size for the SGLang engine. | `4` [scripts/run-glm4.7-355B-A32B.sh:121-121]() |
| `--sglang-ep-size` | Sets the expert parallel size for the inference engine. | `32` [scripts/run-glm4.7-355B-A32B.sh:122-122]() |
| `--sglang-moe-dense-tp-size` | Tensor parallelism size for dense layers in SGLang. | `1` [scripts/run-glm4.7-355B-A32B.sh:124-124]() |

Sources: [scripts/run-glm4.7-355B-A32B.sh:117-146]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)

</details>



This page documents the deployment environment, containerization, build systems, core patching infrastructure, and hardware integration for the **slime** reinforcement learning framework. slime requires a highly synchronized stack combining SGLang rollout servers and Megatron-LM distributed training actors.

For detailed technical guides on specific subsystems, see the following child pages:
- [Docker Environment](#12.1) — Covers `docker/Dockerfile`, dependency installations, build automation, conda builds, and runtime volume mounts.
- [SGLang Patches](#12.2) — Details SGLang enhancements including disaggregation queues, NSA, weight management APIs, and deterministic quantization kernels.
- [Megatron Patches](#12.3) — Details Megatron modifications for checkpoint loading, INT4 QAT, MTP, rotary embeddings, and hybrid optimizer state backups.
- [Memory Optimization Tools](#12.4) — Explains `deep_ep` buffer patching, `torch_memory_saver` `LD_PRELOAD` hooks, and memory offloading strategies.
- [CI/CD System](#12.5) — Outlines GitHub Actions workflows, test matrix generation, release check scripts, and self-hosted runners.
- [AMD ROCm and NPU Support](#12.6) — Documents AMD ROCm platform containers, patches, compatibility notes, and Ascend NPU integration.

---

## Deployment Architecture and Code Map

The deployment architecture bridges high-throughput LLM rollout inference with distributed tensor-parallel training across multi-node Ray clusters. The build and configuration pipelines are centralized around container definitions (`docker/Dockerfile`) [docker/Dockerfile:1-125]() and version tracking (`docker/version.txt`) [docker/version.txt:1]().

Title: "Deployment Architecture to Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space" ["System Deployment Domain"]
        DockerBuild["Container Build Pipeline"]
        VersionTracking["Version Tracking & Releases"]
        OptionalBackends["Optional Hardware Backends"]
    end

    subgraph "Code_Entity_Space" ["Code Modules and Scripts"]
        DockerfileEntity["docker/Dockerfile"]
        VersionFile["docker/version.txt"]
        FlashQlaGuide["docs/en/developer_guide/install_flashqla.md"]
    end

    DockerBuild --> DockerfileEntity
    VersionTracking --> VersionFile
    OptionalBackends --> FlashQlaGuide
```

Sources: [docker/Dockerfile:1-125](), [docker/version.txt:1](), [docs/en/developer_guide/install_flashqla.md:1-44]()

---

## Containerization, Dependencies, and Build Systems

slime provides robust containerized build mechanisms via `docker/Dockerfile` [docker/Dockerfile:1-125]() supporting stable and nightly CUDA builds. The Dockerfile pins exact versions of PyTorch, SGLang, Megatron Core, and performance libraries such as DeepEP and DeepGEMM.

For complete details on container build stages, dependency freezing, and runtime volume configurations, see [Docker Environment](#12.1).

Title: "Container and Environment Build Workflow"
```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Environment Configuration"]
        BaseRuntime["CUDA Runtime & Compat"]
        PinVersions["Component Version Pinning"]
    end

    subgraph "Code_Entity_Space" ["Build Artifacts"]
        DockerBuildFile["docker/Dockerfile"]
        VersionData["docker/version.txt"]
    end

    BaseRuntime --> DockerBuildFile
    PinVersions --> VersionData
```

Sources: [docker/Dockerfile:1-125](), [docker/version.txt:1]()

---

## Core Patching Infrastructure

To achieve strict numerical alignment between SGLang rollouts and Megatron training steps, slime maintains targeted patch stacks applied during container builds. These patches modify residual-add and RMSNorm boundaries, deterministic quantization routines, and distributed checkpoint loaders (`docker/patch/latest/megatron.patch` [docker/patch/latest/megatron.patch:1-47]() and `docker/patch/latest/sglang.patch` [docker/patch/latest/sglang.patch:1-141]()).

For comprehensive details on all version-specific patches, see [SGLang Patches](#12.2) and [Megatron Patches](#12.3).

Sources: [docker/patch/latest/megatron.patch:1-47](), [docker/patch/latest/sglang.patch:1-141]()

---

## Memory Management and Hardware Support

High-performance LLM training under reinforcement learning requires aggressive memory reduction techniques and hardware-specific optimizations. slime integrates custom memory saver hooks, Mooncake transfer engine configurations, and DeepEP buffer allocations to sustain large context lengths and model scales [docker/Dockerfile:1-125](). Optional backends such as FlashQLA for Qwen models are also supported via specialized guides [docs/en/developer_guide/install_flashqla.md:1-44]().

For details on memory saver hooks, see [Memory Optimization Tools](#12.4). For alternative hardware platforms such as AMD ROCm and Ascend NPUs, see [AMD ROCm and NPU Support](#12.6).

Sources: [docker/Dockerfile:1-125](), [docs/en/developer_guide/install_flashqla.md:1-44]()

---

## CI/CD and Release Validation

Releases and nightly builds are governed by automated checks that enforce consistency across Docker build arguments, version records (`docker/version.txt`) [docker/version.txt:1](), and container definitions [docker/Dockerfile:1-125]().

For details on GitHub Actions workflows and validation pipelines, see [CI/CD System](#12.5).

Sources: [docker/version.txt:1](), [docker/Dockerfile:1-125]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.claude/skills/release/scripts/check_release.py](.claude/skills/release/scripts/check_release.py)
- [build_conda.sh](build_conda.sh)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/justfile](docker/justfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch](docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch)
- [docker/patch/v0.5.15.post1/sglang-deterministic.patch](docker/patch/v0.5.15.post1/sglang-deterministic.patch)
- [docker/version.txt](docker/version.txt)
- [docs/en/developer_guide/install_flashqla.md](docs/en/developer_guide/install_flashqla.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document specifies the Docker-based build architecture, package dependency resolution order, conda build scripting, patch application routines, and runtime compatibility strategies for the `slime` framework. 

The Docker environment establishes a reproducible, production-grade container image combining upstream engines (`lmsysorg/sglang` [docker/Dockerfile:1-3](), NVIDIA Megatron-LM [docker/Dockerfile:61-63]()) with custom acceleration libraries, memory savers, and low-latency communication primitives. Version tracking and pinned components are governed by metadata defined in `docker/version.txt` [docker/README.md:16]() and managed via build automation tools [docker/justfile:1-12]().

Sources: [docker/README.md:1-17](), [docker/Dockerfile:1-125](), [docker/justfile:1-12]()

---

## Base Image and Core Pinned Versions

The primary container build initiates from a base SGLang image and pins exact revisions of critical deep learning frameworks to guarantee numerical determinism and compatibility with custom CUDA extensions.

| Component | Pinned Version / Commit | Description & Source Reference |
|-----------|-------------------------|--------------------------------|
| **SGLang Base Image** | `v0.5.21` (`lmsysorg/sglang`) | Base runtime providing PyTorch stack and SGLang execution engine [docker/Dockerfile:1-3]() |
| **Megatron-LM** | `4b4acac9a1d28ea6829c8d4f566d75698a21249d` (`Core v0.19.2`) | Transformer training backend [docker/Dockerfile:8](), [docker/README.md:14]() |
| **Transformer Engine** | `2.18.0` | Official core wheel with locally compiled PyTorch bindings [docker/Dockerfile:12, 54]() |
| **DeepGEMM** | `8965e4a5cded4041c8dbbe8d35b0be31fd8da90b` | Batch-invariant FP8 kernel selection wheel (`sgl_deep_gemm`) [docker/Dockerfile:9, 77]() |
| **DeepEP** | `6845ffd9d59126ec0030c13e0e155935a61e5b5a` | Low-latency alignment fork for GLM-5 MoE data movement [docker/Dockerfile:10, 113]() |
| **Torch Memory Saver** | `bdab8c55f490a00a746ec34e301391617f5ca878` | Host CPU offloading and memory remapping utilities (`zhuzilin/torch_memory_saver`) [docker/Dockerfile:16, 70]() |
| **Mooncake Engine** | `0.3.11.post1` | KV memory transfer engine for CUDA 13 disaggregation [docker/Dockerfile:14, 91]() |
| **NCCL Runtime** | `2.30.7` | NVIDIA Collective Communications Library (`nvidia-nccl-cu13`) [docker/Dockerfile:13, 120]() |

Sources: [docker/Dockerfile:1-125](), [docker/README.md:12-124]()

---

## Build Process and Dependency Installation Architecture

The container build sequence proceeds through distinct staging layers: apt system packages, Python runtime constraints, compiled tensor extensions, engine checkouts, and patch application.

### Diagram: Build Pipeline to Code Entity Mapping
The following diagram links natural language build phases to concrete source files, shell scripts, and installation functions within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BaseImageSetup"]
        B["SystemDependencies"]
        C["CompiledAccelerators"]
        D["EngineIntegration"]
    end

    subgraph "CodeEntitySpace"
        E["docker/Dockerfile:Dockerfile"]
        F["docker/entrypoint.sh"]
        G["docker/patch/latest/sglang.patch"]
        H["docker/patch/latest/megatron.patch"]
        I["build_conda.sh"]
    end

    A --> E
    B --> F
    C --> I
    D --> G
    D --> H
```
Sources: [docker/Dockerfile:1-125](), [docker/entrypoint.sh:1](), [docker/patch/latest/sglang.patch:1](), [docker/patch/latest/megatron.patch:1](), [build_conda.sh:1-151]()

### Build Automation with Justfile
Local compilation and image releases are orchestrated via `docker/justfile` [docker/justfile:1-36](). 
- The `build` target evaluates `docker/version.txt` [docker/version.txt:1]() to tag images as `slimerl/slime:${VERSION}-cu130` [docker/justfile:6-11]().
- The `release` target triggers a local build followed by pushing both versioned tags and the `latest` / `latest-cu130` pointers to the registry [docker/justfile:14-23]().

Sources: [docker/justfile:1-36](), [docker/version.txt:1]()

---

## Conda Environment Provisioning (`build_conda.sh`)

For non-containerized environments or local development workstations, `build_conda.sh` replicates the Docker dependency stack using `micromamba` [build_conda.sh:1-151]().

### Environment Configuration Workflow
1. **Micromamba Bootstrap**: Installs a local micromamba environment named `slime` targeting Python 3.12 [build_conda.sh:8-21]().
2. **CUDA Toolkit Pinning**: Installs CUDA 13.0 developer libraries (`cuda-nvcc=13.0.88`, `cuda-libraries-dev=13.0.3`) from the `nvidia` channel [build_conda.sh:52-59]().
3. **Compatibility Layer Extraction**: Automatically fetches `cuda-compat-13-0` Debian packages, extracts user-space libraries into `$CONDA_PREFIX/cuda-compat`, and exports `SLIME_CUDA_COMPAT_PATH` [build_conda.sh:61-75]().
4. **Constraint Enforcement**: Writes strict package version limits to `$CONDA_PREFIX/slime-constraints.txt` covering PyTorch 2.13, NumPy 2.3.5, and SGLang kernels [build_conda.sh:83-99]().

### Diagram: Conda Provisioning Sequence
```mermaid
graph TD
    Start["MicromambaInit"] --> CreateEnv["micromamba_create_slime_env"]
    CreateEnv --> InstallCUDA["install_cuda_toolkit_13_0"]
    InstallCUDA --> ExtractCompat["extract_cuda_compat_deb"]
    ExtractCompat --> WriteConstraints["write_slime_constraints_txt"]
    WriteConstraints --> InstallPyTorch["pip_install_torch_and_extensions"]
```
Sources: [build_conda.sh:8-125]()

Sources: [build_conda.sh:1-151]()

---

## Patch System Integration

Slime maintains deterministic behavior and specialized tensor layouts by applying patch sets to both SGLang and Megatron-LM during container construction.

### SGLang Patch Mechanics
Patches located in `docker/patch/latest/sglang.patch` modify SGLang source files to support:
- **Transfer Timeouts**: Configures `DecodePreallocQueue` with `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` (default `600s`) to prevent deadlocks during distributed KV cache exchange [docker/patch/latest/sglang.patch:114-141]().
- **CLI Arg Aliasing**: Extends execution kernel configurations in `python/sglang/srt/arg_groups/fields/exec_.py` to accept alternative option names such as `--fp8-gemm-runner-backend` [docker/patch/latest/sglang.patch:9]().

### Megatron Patch Mechanics
Patches located in `docker/patch/latest/megatron.patch` and `docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch` adjust tensor communication and checkpoint behaviors:
- **Robust Checkpoint Loading**: Updates `load_common` to enforce `weights_only=False` [docker/patch/latest/megatron.patch:10]() and `MCoreLoadPlanner` to support `allow_partial_load=True` [docker/patch/latest/megatron.patch:43](), suppressing fatal exceptions when unexpected state dict keys are encountered.
- **Fused RMSNorm Alignment**: Introduces `_sglang_native_rmsnorm_from_fp32_sum` inside `megatron/core/transformer/transformer_layer.py` when `MEGATRON_USE_SGLANG_FUSED_RESIDUAL_RMS=1` is set, aligning Megatron's residual addition boundaries with SGLang's inference kernels [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-30]()

### Diagram: Patch Subsystem to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["SGLangDisaggregationTimeout"]
        P2["MegatronPartialCheckpointLoading"]
        P3["FusedResidualRMSNormAlignment"]
    end

    subgraph "CodeEntitySpace"
        Q1["python/sglang/srt/disaggregation/decode.py:DecodePreallocQueue"]
        Q2["megatron/core/dist_checkpointing/strategies/torch.py:MCoreLoadPlanner"]
        Q3["megatron/core/transformer/transformer_layer.py:TransformerLayer"]
    end

    P1 --> Q1
    P2 --> Q2
    P3 --> Q3
```
Sources: [docker/patch/latest/sglang.patch:114-141](), [docker/patch/latest/megatron.patch:14-46](), [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:17-51]()

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/patch/latest/megatron.patch:1-135](), [docker/patch/v0.5.15.post1/megatron-sglang-aligned.patch:1-119]()

---

## Runtime Compatibility and Volume Mounts

### Forward Compatibility on Older Drivers
Container images bundle `cuda-compat-13-0` (version `580.178.04`) [docker/Dockerfile:15, 32](). At startup, the entrypoint script `docker/entrypoint.sh` inspects the host driver version; if running on older driver branches (e.g., 535, 550, 565, 570, 575), user-space compatibility libraries are prepended to `LD_LIBRARY_PATH` [docker/README.md:57-68](). This enables execution of CUDA 13 binaries without requiring host kernel driver upgrades.

### Volume Mount Strategies
For distributed training jobs and automated test suites, pre-trained model weights, tokenizers, and training datasets must be mapped into the container runtime. Standard container executions mount external storage directories to `/root/models` and `/root/datasets` to satisfy paths expected by validation scripts such as `tests/test_qwen3_0.6B_parallel_check.py` [docker/README.md:70-75]().

Sources: [docker/Dockerfile:32-36](), [docker/README.md:57-84]()

---

# Page: SGLang Patches

# SGLang Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang-top_p.patch](docker/patch/latest/sglang-top_p.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/patch/v0.5.7/megatron.patch](docker/patch/v0.5.7/megatron.patch)
- [docker/patch/v0.5.7/sglang.patch](docker/patch/v0.5.7/sglang.patch)
- [docker/patch/v0.5.9/megatron.patch](docker/patch/v0.5.9/megatron.patch)
- [docker/patch/v0.5.9/sglang.patch](docker/patch/v0.5.9/sglang.patch)
- [docker/version.txt](docker/version.txt)

</details>



## Purpose and Scope

This page documents all modifications applied to the SGLang framework as part of the Slime deployment environment. These patches enable advanced features required for RL training workflows, improve robustness in distributed inference scenarios, and fix critical issues in prefill-decode disaggregation, memory management, and weight synchronization.

For information about Megatron-LM patches, see [Megatron Patches](12.3). For the overall Docker environment setup, see [Docker Environment](12.1).

The SGLang patch files (`docker/patch/latest/sglang.patch`, `docker/patch/latest/sglang-top_p.patch`, alongside version-specific updates in `docker/patch/v0.5.7/sglang.patch` and `docker/patch/v0.5.9/sglang.patch`) contain modifications across multiple SGLang subsystems. These patches are applied during the Docker image build process and address:

- **Prefill-Decode (PD) Disaggregation**: Timeout handling, memory management, auxiliary buffer registration (`aux_buffer_names`), attention DP support, and robust bootstrap/transfer coordination.
- **Top-p Sampling Replay**: Support for transferring and replaying top-p token IDs and log probabilities in disaggregated scenarios to ensure generation consistency.
- **Memory Management**: Dynamic release and resumption of host memory for cache structures to optimize memory sharing between training and rollout.
- **Weight Management and Pulling**: Integration with weight synchronization mechanisms, allowing hosts to sync local checkpoints from a source directory during runtime, and post-processing hooks for quantization.
- **Fault Tolerance**: Bootstrap/transfer timeouts and cleanup on failure.

Sources: [docker/patch/latest/sglang.patch:1-141](), [docker/patch/latest/sglang-top_p.patch:1-144](), [docker/patch/v0.5.7/sglang.patch:1-160](), [docker/patch/v0.5.9/sglang.patch:1-152](), [docker/Dockerfile:120-137]()

---

## Patch Application Flow

The following diagram bridges natural language configuration steps to code entities executed during the container build phase (`docker/Dockerfile`).

**Docker Build Patch Integration**
```mermaid
graph TB
    BaseImage["lmsysorg/sglang"] --> Workspace["/root/sglang"]
    PatchCore["sglang.patch"] --> Check["git_apply_check"]
    PatchTopP["sglang-top_p.patch"] --> Check
    Workspace --> Check
    Check -->|"Success"| Apply["git_apply"]
    Check -->|"Fail"| Failure["BuildFailure"]
    Apply --> Engine["PatchedSglangEngine"]
    Engine --> Install["pip_install_editable"]
```
Sources: [docker/Dockerfile:120-137]()

**Key Steps**:
1. Docker build copies patch files and applies them directly to the SGLang source tree [docker/Dockerfile:120]() [docker/patch/latest/sglang.patch:1-5]().
2. The build process iterates through patches including core updates and top-p sampling integrations [docker/patch/latest/sglang-top_p.patch:1-10]().
3. `git apply --check` validates that the patch can be applied cleanly to the SGLang source [docker/Dockerfile:130]().
4. `git apply` performs the actual source code modification [docker/Dockerfile:131]().

Sources: [docker/Dockerfile:120-137](), [docker/patch/latest/sglang.patch:1-5]()

---

## Patch Categories and Affected Components

The following architecture diagram bridges natural language subsystems to code entities within SGLang (`DecodePreallocQueue`, `DecodeTransferQueue`, `MetadataBuffers`, `Engine`, `HttpServer`).

**SGLang Component Patch Map**
```mermaid
graph TD
    subgraph "SchedulerAndMemory"
        Sched["Scheduler"]
        KVManager["MooncakeKVManager"]
        HostPool["HiCacheHostPool"]
    end
    
    subgraph "DisaggregationDecodeAndSampling"
        DPQ["DecodePreallocQueue"]
        DTQ["DecodeTransferQueue"]
        MetaBuf["MetadataBuffers"]
        KVArgs["KVArgs"]
    end
    subgraph "WeightAPI"
        Server["app_HttpServer"]
        Eng["Engine"]
    end
    
    Sched --> KVManager
    KVManager --> HostPool
    DPQ --> DTQ
    DTQ --> MetaBuf
    DPQ --> KVArgs
    Eng --> Server
```
Sources: [docker/patch/latest/sglang.patch:1-144](), [docker/patch/v0.5.7/sglang.patch:44-160](), [docker/patch/v0.5.9/sglang.patch:17-106]()

---

## Prefill-Decode Disaggregation Patches

### Bootstrap and Transfer Timeout Handling

The patches add comprehensive timeout detection for the bootstrap and transfer phases in decode servers. This prevents requests from hanging indefinitely when KV transfer fails.

**Disaggregation Timeout Logic**
```mermaid
sequenceDiagram
    participant Req as "Req"
    participant DPQ as "DecodePreallocQueue"
    participant DTQ as "DecodeTransferQueue"
    
    Req->>DPQ: "add(req)"
    DPQ->>Req: "entry_time = time.perf_counter()"
    
    loop DPQPollingCycle
        DPQ->>DPQ: "poll_kv_receivers()"
        alt PollStatus == Bootstrapping
            DPQ->>DPQ: "Check (now - entry_time > timeout)"
            alt TimeoutExceeded
                DPQ->>Req: "prepare_abort(req, GatewayTimeout)"
            end
        end
    end

    Req->>DTQ: "transfer_entry_time = now"

    loop DTQPollingCycle
        alt TimeoutExceeded
            DTQ->>Req: "kv_receiver.abort()"
        end
    end
```
Sources: [docker/patch/latest/sglang.patch:1042](), [docker/patch/v0.5.9/sglang.patch:114-146]()

**Implementation Details**:
- `DecodePreallocQueue` monitors time in `Bootstrapping` using `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` [docker/patch/latest/sglang.patch:1042](), [docker/patch/v0.5.9/sglang.patch:114-146]().
- `DecodeTransferQueue` monitors polling states and triggers abort routines on timeout [docker/patch/latest/sglang.patch:1042]().
- **Memory Occupation**: Added `release_memory_occupation` and `resume_memory_occupation` across prefill and decode queues to manage buffer registration and cleanup [docker/patch/v0.5.7/sglang.patch:26-32](), [docker/patch/v0.5.9/sglang.patch:97-106]().
- **Auxiliary Buffer Support**: Introduced `aux_buffer_names` in `KVArgs` to correctly track auxiliary tensor metadata during disaggregated buffer handoffs [docker/patch/v0.5.9/sglang.patch:17-25]().
- **Attention DP Integration**: Added support for attention DP (`attn_dp_size > 1`) in `CommonKVReceiver` where a single request routed to one decode rank does not stall waiting for all TP shards [docker/patch/v0.5.9/sglang.patch:33-37]().

Sources: [docker/patch/latest/sglang.patch:1042](), [docker/patch/v0.5.7/sglang.patch:26-32](), [docker/patch/v0.5.9/sglang.patch:17-106]()

---

## Top-p Sampling Replay Patches

To support consistent generation in disaggregated Prefill-Decode environments, Slime patches SGLang to capture and transfer the set of token IDs kept by top-p sampling.

- **`MetadataBuffers`**: Added `output_top_p_token_ids_len`, `output_top_p_token_ids`, and `output_top_p_log_probs` tensors to the metadata buffer, bounded by `MAX_PD_TOP_P_TOKEN_IDS` (4096) [docker/patch/latest/sglang-top_p.patch:56-64]().
- **Replay Logic**: `DecodeTransferQueue` populates `decode_req.req.logprob.output_top_p_token_ids` and log probabilities from the metadata buffers during transfer [docker/patch/latest/sglang-top_p.patch:19-27]().

Sources: [docker/patch/latest/sglang-top_p.patch:19-74]()

---

## Memory Management Patches

Memory management patches enable SGLang to release its host memory occupation when the engine is idle or when training needs resources.

- **Buffer Deregistration**: `MooncakeKVManager` integrates batch deregistration of KV, auxiliary, and state buffers (`batch_deregister`) during memory release phases [docker/patch/v0.5.7/sglang.patch:44-56]().
- **Queue Memory Cleanup**: `DecodePreallocQueue` and `PrefillBootstrapQueue` implement `release_memory_occupation` and `resume_memory_occupation` to manage host memory pools and clean pending request queues [docker/patch/v0.5.7/sglang.patch:26-32](), [docker/patch/v0.5.7/sglang.patch:68-74](), [docker/patch/v0.5.9/sglang.patch:97-106]().

Sources: [docker/patch/v0.5.7/sglang.patch:26-74](), [docker/patch/v0.5.9/sglang.patch:97-106]()

---

## Weight and Quantization Management

### Weight Post-Processing & Endpoints
Slime introduces weight post-processing hooks to SGLang to support handling quantization conversions (e.g., Marlin).

- **Endpoints**: `POST /post_process_weights` added to `HttpServer` [docker/patch/v0.5.7/sglang.patch:147-160]().
- **`Engine.post_process_weights`**: Dispatches `PostProcessWeightsReqInput` through the tokenizer manager to run post-load transformations [docker/patch/v0.5.7/sglang.patch:110-126]().

Sources: [docker/patch/v0.5.7/sglang.patch:110-160]()

---

## Environment Variables Reference

| Variable | Default | Purpose |
|----------|---------|---------|
| `SGLANG_DISAGGREGATION_TRANSFER_TIMEOUT` | 600 | Timeout in seconds for KV transfer and bootstrap phases in disaggregated mode [docker/patch/latest/sglang.patch:114-116](). |

Sources: [docker/patch/latest/sglang.patch:114-116]()

---

# Page: Megatron Patches

# Megatron Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)
- [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu](slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu)
- [slime/backends/megatron_utils/kernels/int4_qat/setup.py](slime/backends/megatron_utils/kernels/int4_qat/setup.py)

</details>



This page documents the specific patches and extensions applied to NVIDIA's Megatron-LM framework (`Megatron Core v0.19.2`) within the slime ecosystem. These modifications enable advanced post-training features, including INT4 Quantization-Aware Training (QAT), Multi-Token Prediction (MTP) support via specialized model bridges, flexible checkpoint loading, and rotary embedding optimizations.

The patches are applied to Megatron-LM using unified patch files during environment setup [docker/patch/latest/megatron.patch:1-135]().

---

## Patch Architecture and Integration Flow

The patching system ensures that the training backend (`Megatron-LM`) remains robust and compatible with advanced distributed training patterns while adding features not present in upstream Megatron, such as partial dist-checkpoint loading and hybrid optimizer state tracking.

Title: Megatron Patching and Integration Flow
```mermaid
graph TD
    subgraph "Build_Time_Docker"
        M_SRC["Megatron-LM Source"]
        P_FILE["megatron.patch"]
        GIT_APP["git apply"]
    end

    subgraph "Core_Patched_Modules"
        CHECKPOINT["megatron/core/dist_checkpointing/strategies/"]
        BUFFER["megatron/core/distributed/param_and_grad_buffer.py"]
        ROPE_FUSION["megatron/core/fusions/fused_mla_yarn_rope_apply.py"]
    end

    subgraph "Slime_Integration"
        INT4_KERN["slime/backends/megatron_utils/kernels/int4_qat/"]
        M_BRIDGE["slime/backends/megatron_utils/model_provider.py"]
    end

    M_SRC --> GIT_APP
    P_FILE --> GIT_APP
    GIT_APP --> CHECKPOINT
    GIT_APP --> BUFFER
    GIT_APP --> ROPE_FUSION
    
    INT4_KERN -.-> M_SRC
    M_BRIDGE -.-> M_SRC
```

Sources: [docker/patch/latest/megatron.patch:1-135](), [slime/backends/megatron_utils/kernels/int4_qat/setup.py:1-62]()

---

## Checkpoint Loading Fixes

Standard Megatron-LM checkpoint loading is strict regarding tensor shapes and key matching. Slime patches this to allow "Partial Loading" and flexible key resolution, which is essential for scenarios like loading Critic models from Actor checkpoints or loading models with architectural variations.

### Key Modifications
*   **Flexible Key Matching**: In `MCoreLoadPlanner._validate_global_shapes`, the patch converts strict `KeyError` checks into warnings or skips missing keys, allowing the model to proceed if the checkpoint contains fewer tensors than the model definition [docker/patch/latest/megatron.patch:18-27]().
*   **Partial Load Enablement**: The `TorchDistLoadShardedStrategy` is updated to pass `allow_partial_load=True` to the `MCoreLoadPlanner` [docker/patch/latest/megatron.patch:39-46]().
*   **Shape Mismatch Handling**: The planner skips validation for keys not present in the metadata when `allow_shape_mismatch_sharded_tensors` is active [docker/patch/latest/megatron.patch:31-36]().
*   **Legacy Support**: `torch.load` is forced to use `weights_only=False` in `load_common` to maintain compatibility with legacy serialized objects [docker/patch/latest/megatron.patch:5-10]().

Sources: [docker/patch/latest/megatron.patch:1-46]()

---

## INT4 Quantization-Aware Training (QAT)

Slime provides custom CUDA kernels for INT4 fake quantization to support QAT within the Megatron training backend via Transformer Engine extensions (`TELinear` / `TEGroupedLinear`) [docker/patch/latest/megatron.patch:47-94]().

### Implementation Details
The system includes a specialized CUDA extension `fake_int4_quant_cuda` [slime/backends/megatron_utils/kernels/int4_qat/setup.py:31-60]() with dedicated kernels:

*   **Block-wise Quantization**: Supports `1x32` [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:37-99](), `32x1` [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:102-165](), and common block sizes [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:167-210]() to handle different tensor layouts.
*   **Symmetric/Asymmetric Support**: Performs symmetric (clamping to 7 levels) and asymmetric (clamping to 15 levels) quantization based on the `sym` flag [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:73-89]().
*   **High Performance**: Uses warp-level primitives `WARP_XOR` (mapping to `__shfl_xor_sync` on CUDA or `__shfl_xor` on HIP) for efficient reduction [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:4-12]().

Title: INT4 QAT Kernel Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Code_Entity_Space_CUDA"
        IN_T["const scalar_t* x"] --> W_MAX["float warpReduceMax(float val)"]
        IN_T --> W_MIN["float warpReduceMin(float val)"]
        W_MAX --> CALC["scale = fmaxf(block_max * SYM_CONS, 1e-5f)"]
        W_MIN --> CALC
        CALC --> QUANT["val = rintf(val / scale) + zero"]
        QUANT --> OUT_T["scalar_t* out"]
    end
```

Sources: [slime/backends/megatron_utils/kernels/int4_qat/fake_int4_quant_cuda.cu:1-210](), [slime/backends/megatron_utils/kernels/int4_qat/setup.py:1-62](), [docker/patch/latest/megatron.patch:47-94]()

---

## Rotary Embeddings (RoPE) and Fused Kernels

Megatron's core fusions are patched to support specialized attention and positional encoding patterns. For instance, `fused_mla_yarn_rope_apply.py` is modified to optimize Multi-head Latent Attention (MLA) and YaRN RoPE applications [docker/patch/latest/megatron.patch:95-135](). These changes ensure correct tensor indexing, shape boundaries, and mask handling for advanced model families such as DeepSeek-V3 and GLM variants.

Sources: [docker/patch/latest/megatron.patch:95-135]()

---

## Model Provider and Bridge Integration

Slime extends Megatron's execution flow by integrating custom model configuration hooks, allowing seamless bridging between HuggingFace model weights and Megatron distributed checkpoints, as well as supporting auxiliary loss calculations and custom output layers. Additionally, patches refresh all `HybridDeviceOptimizer` copies after model checkpoint loading (including parameters already in FP32 and offloaded to CPU), preventing the first optimizer step from resetting loaded weights [docker/Dockerfile:1-178]().

Title: Model Provider and Weight Bridge Flow
```mermaid
graph TD
    subgraph "Code_Entity_Space_Megatron"
        TEL["TELinear"] --> W_TENS["_get_weight_tensors()"]
        W_TENS --> QAT_STE["_FakeInt4QuantizationSTE"]
        QAT_STE --> OUT_MOD["Forward Output"]
    end
```

Sources: [docker/patch/latest/megatron.patch:47-94](), [docker/Dockerfile:1-178]()

---

# Page: Memory Optimization Tools

# Memory Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/__init__.py](slime/backends/megatron_utils/__init__.py)
- [slime/backends/megatron_utils/arguments.py](slime/backends/megatron_utils/arguments.py)
- [slime/backends/megatron_utils/checkpoint.py](slime/backends/megatron_utils/checkpoint.py)
- [slime/backends/megatron_utils/model_provider.py](slime/backends/megatron_utils/model_provider.py)
- [slime/utils/memory_utils.py](slime/utils/memory_utils.py)
- [slime_plugins/models/glm4.py](slime_plugins/models/glm4.py)
- [tests/test_deep_ep_tms_patch.py](tests/test_deep_ep_tms_patch.py)
- [tools/convert_hf_to_torch_dist.py](tools/convert_hf_to_torch_dist.py)

</details>



This page documents the memory optimization mechanisms in `slime` that enable large-scale model training with limited GPU memory. These tools work together to reduce peak memory usage during training and inference, allowing colocated training/rollout configurations and efficient handling of large models.

---

## Overview

`slime` employs multiple complementary memory optimization strategies:

1.  **torch_memory_saver**: `LD_PRELOAD`-based hooks that automatically offload model parameters and optimizer states to CPU memory during idle periods [slime/backends/megatron_utils/__init__.py:11]().
2.  **deep_ep Buffer Patching**: Low-latency communication kernels optimized for MoE models, patched to work seamlessly with `torch_memory_saver` [slime/backends/megatron_utils/__init__.py:13-43]().
3.  **Megatron Gradient Buffer Optimization**: Patched support in Megatron-LM to disable CPU backups for specific gradient and parameter buffers using `torch_memory_saver` regions.
4.  **SGLang Disaggregation Memory Management**: Patched methods in SGLang to release and resume memory occupation in disaggregation queues and deregister KV buffers.
5.  **Memory Monitoring Utilities**: Standardized tracking of GPU and host memory usage across distributed ranks [slime/utils/memory_utils.py:73-82]().
6.  **Explicit Memory Clearing**: Manual garbage collection and cache emptying between training and rollout phases [slime/utils/memory_utils.py:43-49]().

**Memory Optimization Architecture**

Title: "Memory Management Data Flow"
```mermaid
graph TD
    subgraph "Training_Backend_[Megatron-LM_Patched]"
        DDP[DistributedDataParallel] -->|initializes| PGB[ParamAndGradBuffer]
        PGB -->|uses| TMS_REG[torch_memory_saver.region]
    end
    
    subgraph "Memory_Saver_[torch_memory_saver]"
        TMS_REG -->|interacts_with| TMS_IMPL[torch_memory_saver._impl]
        TMS_IMPL --> TMS_CDLL[binary_wrapper.cdll]
    end
    
    subgraph "DeepEP_Integration_[megatron_utils/__init__.py]"
        DEEP_EP_INIT[new_init] -->|patches| DEEP_EP_BUF[deep_ep.Buffer.__init__]
        DEEP_EP_BUF -->|disables| TMS_CDLL
        DEEP_EP_BUF -->|calls| SYNC[accelerator.synchronize]
    end

    subgraph "Utilities_[memory_utils.py]"
        CLEAR[clear_memory] --> GC[gc.collect]
        CLEAR --> EMPTY[accelerator.empty_cache]
        CLEAR --> HOST_EMPTY[torch._C._host_emptyCache]
    end
    
    DDP -- "megatron/core/distributed/distributed_data_parallel.py"
    PGB -- "megatron/core/distributed/param_and_grad_buffer.py"
    DEEP_EP_INIT -- "slime/backends/megatron_utils/__init__.py:13"
    SYNC -- "accelerator.synchronize"
    CLEAR -- "clear_memory"
    GC -- "gc.collect"
    EMPTY -- "accelerator.empty_cache"
    HOST_EMPTY -- "torch._C._host_emptyCache"
```

Sources: [slime/backends/megatron_utils/__init__.py:13-43](), [slime/utils/memory_utils.py:43-49]()

---

## deep_ep and torch_memory_saver Patching

`slime` implements a critical patch in the `megatron_utils` initialization to ensure compatibility between `deep_ep` (Expert Parallelism communication) and `torch_memory_saver` (TMS).

### deep_ep Buffer Patch
The `deep_ep.Buffer.__init__` method is monkey-patched to manage TMS "interesting regions" during buffer allocation [slime/backends/megatron_utils/__init__.py:13-43]().

*   **Region Masking**: When `deep_ep.Buffer` is initialized, the patch calls `tms_set_interesting_region(False)` via the TMS CDLL wrapper [slime/backends/megatron_utils/__init__.py:20-22](). This prevents TMS from tracking or attempting to offload the persistent communication buffers owned by `deep_ep`.
*   **Lifetime Independence**: The patch ensures that `deep_ep` persistent buffers, which may be initialized on internal streams, have their lifetime managed independently of TMS [slime/backends/megatron_utils/__init__.py:25-27]().
*   **Synchronization**: After allocation, the patch calls `accelerator.synchronize()` to ensure all allocation operations are complete before restoring the TMS region state [slime/backends/megatron_utils/__init__.py:30-32]().
*   **Safety**: The patch uses a `finally` block to guarantee that the original TMS region state is restored even if buffer initialization fails [slime/backends/megatron_utils/__init__.py:40-41]().

Sources: [slime/backends/megatron_utils/__init__.py:10-45](), [tests/test_deep_ep_tms_patch.py:34-100]()

---

## torch_memory_saver LD_PRELOAD Hooks

For training actors, `slime` automatically configures the `LD_PRELOAD` environment variables to enable `torch_memory_saver` when `args.offload_train` is enabled.

The `torch_memory_saver` library is imported in `slime/backends/megatron_utils/__init__.py` [slime/backends/megatron_utils/__init__.py:11](). If `deep_ep` is installed, a patch is applied to `deep_ep.Buffer.__init__` to interact with `torch_memory_saver`'s internal `_impl` and `_binary_wrapper.cdll` to control the "interesting region" for memory tracking [slime/backends/megatron_utils/__init__.py:16-41]().

*   **Library Detection**: The system searches for compatible `torch_memory_saver` dynamic libraries within the installed package directory.
*   **Environment Configuration**: It sets `LD_PRELOAD` to the detected library and enables CPU backup via initialization flags.
*   **Ray Integration**: These environment variables are injected into the Ray actor's `runtime_env` during allocation.

Sources: [slime/backends/megatron_utils/__init__.py:11](), [slime/backends/megatron_utils/__init__.py:16-41]()

---

## Memory Monitoring and Profiling

### Utilities
The `memory_utils.py` module provides standardized functions for tracking GPU and Host memory usage across the cluster.

*   **clear_memory(clear_host_memory=False)**: Synchronizes CUDA kernels (`accelerator.synchronize()`), runs the Python garbage collector (`gc.collect()`), and empties the PyTorch CUDA caching allocator [slime/utils/memory_utils.py:43-46](). Optionally clears host memory using `torch._C._host_emptyCache()` [slime/utils/memory_utils.py:47-48]().
*   **available_memory()**: Aggregates statistics from `accelerator.mem_get_info`, `accelerator.memory_allocated`, and `psutil.virtual_memory()` [slime/utils/memory_utils.py:51-66]().
*   **print_memory(msg)**: Logs memory usage for all ranks, providing visibility into potential memory imbalances across the distributed setup [slime/utils/memory_utils.py:73-82]().
*   **reset_cuda_stack_size()**: This function is used to release an enlarged CUDA per-thread stack after model offload. It checks if CUDA is initialized and then resets the CUDA stack limit to 1024 bytes if it was previously larger [slime/utils/memory_utils.py:25-41](). This helps in reducing memory footprint when the stack is no longer needed at its enlarged size.

Sources: [slime/utils/memory_utils.py:25-41](), [slime/utils/memory_utils.py:43-49]()

### Implementation Mapping

Title: "Memory Management Code Entities"
```mermaid
classDiagram
    class MegatronUtilsInit {
        +new_init(self, *args, **kwargs)
        +old_init : deep_ep.Buffer.__init__
    }
    class MemoryUtils {
        +clear_memory(clear_host_memory)
        +available_memory()
        +print_memory(msg)
        +reset_cuda_stack_size()
    }
    class torch_memory_saver {
        +_impl
        +tms_set_interesting_region(bool)
        +tms_get_interesting_region()
    }
    class RayTrainGroup {
        +_allocate_gpus_for_actor(pg, num_gpus)
    }
    
    MegatronUtilsInit ..> torch_memory_saver : "patches deep_ep with"
    MemoryUtils ..> "accelerator" : "calls"
    MegatronUtilsInit ..> "deep_ep.Buffer" : "wraps"
    RayTrainGroup ..> torch_memory_saver : "configures LD_PRELOAD for"
```

Sources: [slime/backends/megatron_utils/__init__.py:13-43](), [slime/utils/memory_utils.py:25-41]()

### Memory Metrics Table

| Metric | Source | Description |
| :--- | :--- | :--- |
| `allocated_GB` | `accelerator.memory_allocated` | Memory currently used by tensors [slime/utils/memory_utils.py:60]() |
| `reserved_GB` | `accelerator.memory_reserved` | Memory held by the PyTorch caching allocator [slime/utils/memory_utils.py:61]() |
| `host_available_GB`| `psutil.virtual_memory().available` | System RAM available for offloading [slime/utils/memory_utils.py:63]() |
| `free_GB` | `accelerator.mem_get_info` | Physical GPU memory free [slime/utils/memory_utils.py:53]() |

Sources: [slime/utils/memory_utils.py:51-66](), [slime/backends/megatron_utils/__init__.py:13-43]()

---

# Page: CI/CD System

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/conda-ci.yml](.github/workflows/conda-ci.yml)
- [.github/workflows/pr-test.yml](.github/workflows/pr-test.yml)
- [.github/workflows/pr-test.yml.j2](.github/workflows/pr-test.yml.j2)
- [docker/patch/v0.5.12.post1/megatron.patch](docker/patch/v0.5.12.post1/megatron.patch)
- [docker/patch/v0.5.12.post1/sglang.patch](docker/patch/v0.5.12.post1/sglang.patch)
- [tests/ci/README.md](tests/ci/README.md)
- [tests/ci/github_runner/.env.example](tests/ci/github_runner/.env.example)
- [tests/ci/github_runner/.gitignore](tests/ci/github_runner/.gitignore)
- [tests/ci/github_runner/docker-compose.yml](tests/ci/github_runner/docker-compose.yml)
- [tests/plugin_contracts/test_plugin_path_loading_contracts.py](tests/plugin_contracts/test_plugin_path_loading_contracts.py)
- [tests/test_rollout_buffer_order.py](tests/test_rollout_buffer_order.py)

</details>



The CI/CD system provides automated testing, documentation generation, and validation infrastructure for `slime` using GitHub Actions. Tests are organized into label-triggered suites running on self-hosted GPU runners `[.github/workflows/pr-test.yml:33-145]`, generated dynamically from Jinja2 templates `[.github/workflows/pr-test.yml.j2:1-48]`, and paired with robust CPU-based unit and contract correctness verification.

---

## Workflow Architecture and Generation

The core CI workflow is defined in `.github/workflows/pr-test.yml` `[.github/workflows/pr-test.yml:1-3]`, which is auto-generated from the Jinja2 template file `.github/workflows/pr-test.yml.j2` via `generate_github_workflows.py` `[.github/workflows/pr-test.yml.j2:1-3]`. The workflow organizes tests into isolated jobs triggered by specific pull request labels or manual workflow dispatches `[.github/workflows/pr-test.yml:19-36]`.

### Workflow Generation System

Title: "Workflow Generation System Architecture"

```mermaid
graph TD
    J2["".github/workflows/pr-test.yml.j2""] --> GEN["generate_github_workflows.py"]
    GEN --> YML["".github/workflows/pr-test.yml""]
    JOBS["jobs dictionary"] -.defines.-> J2

    subgraph "Job Configuration Structure"
        JOBDEF["JobDefinition"]
        LABEL["label"]
        TESTS["tests"]
        CPU["cpu"]
        ALWAYS["always"]

        JOBDEF --> LABEL
        JOBDEF --> TESTS
        JOBDEF --> ALWAYS
        JOBDEF --> CPU
    end

    JOBS -.-> JOBDEF
```

Sources: `[.github/workflows/pr-test.yml:1-3]()`, `[.github/workflows/pr-test.yml.j2:1-50]()`

The template at `.github/workflows/pr-test.yml.j2` defines a `jobs` map where each entry specifies:
- `label`: The PR label required to trigger the GPU-backed job (e.g., `'run-ci-megatron'`, `'run-ci-sglang-config'`) `[.github/workflows/pr-test.yml.j2:47-68]`.
- `tests`: A list of test dicts containing `test_file`, `num_gpus`, and runtime flags `[.github/workflows/pr-test.yml.j2:1-46]`.
- `cpu`: Boolean flag identifying standard CPU-only jobs running on `ubuntu-latest` `[.github/workflows/pr-test.yml.j2:87-90]`.
- `always`: Boolean flag for jobs that execute on every push and PR without manual labels `[.github/workflows/pr-test.yml.j2:89]`.

Sources: `[.github/workflows/pr-test.yml.j2:1-115]()`

### Workflow Execution Sequence

Title: "Workflow Execution Sequence"

```mermaid
sequenceDiagram
    participant PR as "PullRequest"
    participant GHA as "GitHubActions"
    participant RUNNER as "SelfHostedRunner"
    participant DOCKER as "DockerContainer"
    participant TEST as "test_*.py"

    PR->>GHA: "PR labeled or synchronized"
    GHA->>GHA: "Check label conditions"
    GHA->>RUNNER: "Dispatch job"
    RUNNER->>DOCKER: "Start container slimerl/slime:latest"
    DOCKER->>DOCKER: "Checkout repository and pip install"
    DOCKER->>TEST: "Execute test file via shell"
    TEST->>TEST: "Run Training or Inference Logic"
    TEST-->>DOCKER: "Exit status"
    DOCKER-->>GHA: "Job result"
```

Sources: `[.github/workflows/pr-test.yml:73-178]()`

---

## Label-Based Test Triggering

GPU-intensive suites are gated behind explicit PR labels to conserve self-hosted runner resources `[.github/workflows/pr-test.yml:33-145]`. The workflow evaluates conditions against `github.event.pull_request.labels.*.name` `[.github/workflows/pr-test.yml:70]`.

### Test Suite Summary

| Label | Job Name | Type | Description |
|-------|----------|------|-------------|
| `run-ci-sglang-config` | `e2e-test-sglang-config` | GPU | SGLang config tests for advanced rollout engine deployments, arguments validation, and mixed offload modes `[.github/workflows/pr-test.yml:68-106]`. |
| `run-ci-megatron` | `e2e-test-megatron` | GPU | Megatron actor core training tests covering dense, MoE, PPO, MTP, OPD, async rollout, PD/Mooncake, and recovery loops `[.github/workflows/pr-test.yml.j2:65-68]`. |
| `run-ci-precision` | `e2e-test-precision` | GPU | Numerical precision validation and parallel consistency checks `[.github/workflows/pr-test.yml.j2:69-75]`. |
| `run-ci-ckpt` | `e2e-test-ckpt` | GPU | Checkpoint save/load correctness, optimizer state persistence, and async saving `[.github/workflows/pr-test.yml.j2:76-85]`. |
| Automatic | `cpu-unittest` | CPU | Always-on unit and contract tests for argument validation, buffer ordering, rewards, samples, and plugin signatures `[.github/workflows/pr-test.yml.j2:87-115]`. |

Sources: `[.github/workflows/pr-test.yml:68-185]()`, `[.github/workflows/pr-test.yml.j2:47-115]()`

---

## CPU Correctness Layer & Plugin Contracts

The initial validation layer runs entirely on CPU-hosted runners for every push and PR to `main` `[.github/workflows/pr-test.yml:14-17]`. It prevents logic regressions before expensive GPU allocations occur.

- **Buffer Ordering**: Tests such as `test_buffer_resumes_oldest_group_first_and_preserves_ties` verify buffer state management and staleness sorting mechanics `[tests/test_rollout_buffer_order.py:12-27]`.
- **Plugin Contracts**: Contract verification tests in `tests/plugin_contracts/test_plugin_path_loading_contracts.py` enforce strict signature and return type guarantees for extension hooks such as `eval-function-path`, `custom-rm-path`, `dynamic-sampling-filter-path`, `buffer-filter-path`, and `data-source-path` `[tests/plugin_contracts/test_plugin_path_loading_contracts.py:53-66]`.

Title: "Plugin Contract Validation Architecture"

```mermaid
graph TD
    TEST["test_plugin_path_loading_contracts.py"] --> LOAD["load_function"]
    LOAD --> CONTRACT["ContractCheckerFunctions"]
    CONTRACT --> EVAL["check_eval_function_path"]
    CONTRACT --> FILTER["check_dynamic_filter_path"]
    CONTRACT --> DS["RolloutDataSourceWithBuffer"]
    
    subgraph "Contract Interfaces"
        EVAL --> OUT1["RolloutFnEvalOutput"]
        FILTER --> OUT2["DynamicFilterOutput"]
        DS --> OUT3["SampleAndRolloutBatch"]
    end
```

Sources: `[tests/plugin_contracts/test_plugin_path_loading_contracts.py:1-204]()`, `[tests/test_rollout_buffer_order.py:12-48]()`

---

## Test Execution Infrastructure and Self-Hosted Runners

GPU jobs execute inside a specialized Docker container environment with strict capability and resource configurations `[.github/workflows/pr-test.yml:128-139]`.

- **Container Image**: `slimerl/slime:latest` `[.github/workflows/pr-test.yml:183]`
- **Runtime Flags**: `--gpus all`, `--privileged`, `--network host`, `--ipc=host`, and `--shm-size=16g` `[.github/workflows/pr-test.yml:146-155]`
- **Volume Mounts**:
  - Workspace sync: `-v $GITHUB_WORKSPACE:$GITHUB_WORKSPACE` and `-v $GITHUB_WORKSPACE:/workspace` `[.github/workflows/pr-test.yml:176-177]`
  - Scratch storage & caching: Mounted NVMe scratch partitions for temporary run dirs, model weights (`/root/models`), and datasets (`/root/datasets`) `[.github/workflows/pr-test.yml:134-135,179-181]`

Self-hosted runners are orchestrated via docker-compose configurations (`tests/ci/github_runner/docker-compose.yml`) which bind Docker sockets, provision externals folders, and register runner agents against GitHub repositories `[tests/ci/github_runner/docker-compose.yml:1-30]`.

Sources: `[.github/workflows/pr-test.yml:128-183]()`, `[tests/ci/github_runner/docker-compose.yml:1-29]()`, `[tests/ci/README.md:1-57]()`

---

## Documentation and Conda Release Workflows

Automated maintenance workflows handle auxiliary tasks like building and deploying documentation and Conda packages `[.github/workflows/conda-ci.yml:1-113]`.

- **Conda CI**: Triggered on pull requests tagged with `[release]`, builds custom conda packages starting from upstream SGLang base images and executes integration tests `[.github/workflows/conda-ci.yml:1-113]`.
- **Release Documentation**: Triggered on pushes to `main` affecting `docs/`, `examples/`, or root README files. It builds both English and Chinese Sphinx documentation targets using `pandoc` and publishes them to GitHub Pages via `peaceiris/actions-gh-pages`.

Sources: `[.github/workflows/conda-ci.yml:1-112]()`

---

# Page: AMD ROCm and NPU Support

# AMD ROCm and NPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker/npu_patch/README.md](docker/npu_patch/README.md)
- [docker/npu_patch/megatron-bridge.patch](docker/npu_patch/megatron-bridge.patch)
- [docker/npu_patch/megatron.patch](docker/npu_patch/megatron.patch)
- [docker/npu_patch/mindspeed.patch](docker/npu_patch/mindspeed.patch)
- [docker/npu_patch/sglang.patch](docker/npu_patch/sglang.patch)
- [docker/npu_patch/slime.patch](docker/npu_patch/slime.patch)
- [docs/en/platform_support/amd_tutorial.md](docs/en/platform_support/amd_tutorial.md)
- [slime/ray/utils.py](slime/ray/utils.py)
- [slime/utils/accelerator/__init__.py](slime/utils/accelerator/__init__.py)
- [slime/utils/accelerator/npu.py](slime/utils/accelerator/npu.py)
- [slime/utils/accelerator/supa.py](slime/utils/accelerator/supa.py)
- [tests/test_accelerator.py](tests/test_accelerator.py)

</details>



This page documents the support for non-NVIDIA hardware accelerators within the `slime` framework, specifically detailing AMD ROCm (Instinct MI300/MI325) and Huawei Ascend NPU platforms. It covers the necessary containerized environments, hardware-specific environment variable handling, patching strategies for SGLang and Megatron-LM, and multi-platform resource orchestration via Ray.

---

## 1. AMD ROCm Support

The `slime` framework supports AMD Instinct GPUs (specifically MI300 and MI325) through a specialized ROCm software stack and configuration flags verified on ROCm 6.3.4 [docker/Dockerfile.rocm:4]() (referenced in `docs/en/platform_support/amd_tutorial.md` [docs/en/platform_support/amd_tutorial.md:8]()).

### Docker Environment & Build Architecture
The AMD environment is built upon a patched ROCm 6.3.4 base image configured to support virtual memory management on MI300X [docs/en/platform_support/amd_tutorial.md:23](). Key components integrated into the container include:
*   **TransformerEngine (ROCm Fork):** Custom-built for AMD hardware with `NVTE_ROCM_ARCH=gfx942` and `NVTE_USE_HIPBLASLT=1`.
*   **AITER Library:** ROCm-specific kernel library utilized by SGLang for high-performance primitives such as Paged Attention, compiled with `GPU_ARCHS=gfx942`.
*   **SGLang (HIP Branch):** Inference engine integration targeting the `gfx942` architecture, installed with the `all_hip` extra.
*   **Performance Environment Variables:** Container execution enforces variables such as `HIP_FORCE_DEV_KERNARG=1`.

Sources: [docs/en/platform_support/amd_tutorial.md:8-23]()

### Hardware-Specific Configurations and Ray Visibility
Executing training and rollout jobs on AMD hardware requires specific environment variables to prevent Ray from incorrectly masking device visibility:
*   `RAY_EXPERIMENTAL_NOSET_HIP_VISIBLE_DEVICES`: Must be set to `"1"` in the launch script to ensure Ray correctly coordinates HIP-visible devices [docs/en/platform_support/amd_tutorial.md:144]().
*   `HIP_VISIBLE_DEVICES`: Specifies the active physical GPU pool [docs/en/platform_support/amd_tutorial.md:145]().
*   `--no-gradient-accumulation-fusion`: Required during Megatron training because gradient accumulation fusion relies on Apex, which is unsupported under ROCm [docs/en/platform_support/amd_tutorial.md:110]().

The framework centrally tracks these visibility bypass keys in `slime.ray.utils.NOSET_VISIBLE_DEVICES_ENV_VARS_LIST`, which includes entries for ROCm (`RAY_EXPERIMENTAL_NOSET_ROCR_VISIBLE_DEVICES`), Ascend NPU (`RAY_EXPERIMENTAL_NOSET_ASCEND_RT_VISIBLE_DEVICES`), and other non-NVIDIA runtimes [slime/ray/utils.py:17-27]().

Sources: [docs/en/platform_support/amd_tutorial.md:110](), [docs/en/platform_support/amd_tutorial.md:144-145](), [slime/ray/utils.py:17-27]()

### AMD Execution Flow and Ray Visibility Integration

```mermaid
graph TD
    subgraph "Code Entity Space"
        RayUtils["slime.ray.utils.ray_noset_visible_devices"]
        EnvList["slime.ray.utils.NOSET_VISIBLE_DEVICES_ENV_VARS_LIST"]
        Actor["slime.backends.megatron_utils.actor.MegatronTrainRayActor"]
    end
    subgraph "Natural Language Space"
        Launcher["AMDRocmLaunchScript"] -->|"sets RAY_EXPERIMENTAL_NOSET_HIP_VISIBLE_DEVICES"| RayHead["RayClusterManager"]
        RayHead -->|"allocates"| Actor
        Actor -->|"evaluates"| RayUtils
        RayUtils -->|"inspects"| EnvList
    end
```
Sources: [docs/en/platform_support/amd_tutorial.md:144-145](), [slime/ray/utils.py:17-49]()

---

## 2. NPU (Huawei Ascend) Support

Support for Huawei Ascend NPUs integrates through the `slime.utils.accelerator.npu.NPUAccelerator` class and patching mechanisms spanning Megatron-LM, SGLang, and model bridges.

### Implementation and Patches
The `NPUAccelerator` class defines the specific behaviors for Ascend NPUs, including:
*   **Device Type and Communication Backend:** Sets `device_type` to `"npu"` and `communication_backend_name` to `"hccl"` [slime/utils/accelerator/npu.py:27-29]().
*   **Visible Devices Environment Variable:** Uses `ASCEND_RT_VISIBLE_DEVICES` for device visibility control [slime/utils/accelerator/npu.py:31-33]().
*   **Weight Update Backend:** Configures the weight update backend to use `cpu:gloo,npu:hccl` [slime/utils/accelerator/npu.py:44-45]().
*   **Distributed Device ID Handling:** The `distributed_device_id` method returns `None`, indicating that HCCL selects the local device through `torch.npu.set_device` or `LOCAL_RANK` [slime/utils/accelerator/npu.py:47-49]().
*   **Empty Cache:** Implements `empty_cache` by calling `torch.npu.empty_cache()` while checking if the current stream is capturing [slime/utils/accelerator/npu.py:51-56]().
*   **Capability Support:** Explicitly disables capabilities like `cuda_int4_extension`, `nvml_affinity`, `sglang_fp8_utils`, and `triton_kernels` for NPU, and indicates that `requires_cpu_initialization` is `True` [slime/utils/accelerator/npu.py:58-62]().
*   **Runtime Bootstrap:** The `_try_import_torch_npu` function attempts to import `torch_npu` if an NPU environment is detected [slime/utils/accelerator/__init__.py:158-167](). This ensures `torch.npu` is available before accelerator selection.
*   **Megatron-LM Integration:** The `MegatronTrainRayActor` checks for NPU and, if present, imports `mindspeed.megatron_adaptor` and calls `repatch(args)` to apply NPU-specific patches [docker/npu_patch/slime.patch:79-82](), [docker/npu_patch/slime.patch:98-99](). It also dynamically sets the communication backend to `"hccl"` for NPU devices [docker/npu_patch/slime.patch:107-111]().
*   **Model Bridge Patches:** Patches are applied to `Qwen3VLTextRotaryEmbedding` and `Qwen3VLMoETextRotaryEmbedding` to handle `packed_seq_params` correctly for NPU [docker/npu_patch/slime.patch:19-29](). Additionally, `Qwen3VLModel.forward` is patched to handle `loss_mask` [docker/npu_patch/slime.patch:37-39](), [docker/npu_patch/slime.patch:47-50]().
*   **HF to Megatron Conversion:** The `convert_qwen3vl_to_hf` function is added to handle Qwen3-VL model conversion for NPU [docker/npu_patch/slime.patch:149-160]().

Sources: [docker/npu_patch/slime.patch:19-29](), [docker/npu_patch/slime.patch:37-39](), [docker/npu_patch/slime.patch:47-50](), [docker/npu_patch/slime.patch:79-82](), [docker/npu_patch/slime.patch:98-99](), [docker/npu_patch/slime.patch:107-111](), [docker/npu_patch/slime.patch:149-160](), [slime/utils/accelerator/npu.py:27-62](), [slime/utils/accelerator/__init__.py:158-167]()

### NPU Accelerator Initialization & Patching Interaction

```mermaid
graph LR
    subgraph "Code Entity Space"
        InitNPU["slime.utils.accelerator._try_import_torch_npu"]
        NPUAcc["slime.utils.accelerator.npu.NPUAccelerator"]
        TrainActor["slime.backends.megatron_utils.actor.MegatronTrainRayActor"]
        MindSpeed["mindspeed.megatron_adaptor"]
    end
    subgraph "Natural Language Space"
        EnvDetect["AscendNPUEnvironmentDetection"] -->|"invokes"| InitNPU
        InitNPU -->|"attaches torch.npu"| NPUAcc
        NPUAcc -->|"sets backend to hccl"| TrainActor
        TrainActor -->|"calls repatch(args)"| MindSpeed
    end
```
Sources: [docker/npu_patch/slime.patch:79-82](), [docker/npu_patch/slime.patch:98-99](), [docker/npu_patch/slime.patch:107-111](), [slime/utils/accelerator/__init__.py:158-184](), [slime/utils/accelerator/npu.py:27-62]()

---

## 3. Multi-Platform Configuration Comparison

The following table summarizes the primary configuration parameters, environment visibility variables, and backend selections across supported accelerator platforms.

| Feature | NVIDIA CUDA | AMD ROCm | Huawei NPU |
| :--- | :--- | :--- | :--- |
| **Visibility Env Variable** | `CUDA_VISIBLE_DEVICES` | `HIP_VISIBLE_DEVICES` | `ASCEND_RT_VISIBLE_DEVICES` |
| **Ray No-Set Flag** | N/A | `RAY_EXPERIMENTAL_NOSET_HIP_VISIBLE_DEVICES` | `RAY_EXPERIMENTAL_NOSET_ASCEND_RT_VISIBLE_DEVICES` |
| **Distributed Backend** | `nccl` | `nccl` (via HIP) | `hccl` |
| **SGLang Engine Device** | `cuda` | `cuda` (HIP patched) | `npu` |
| **Gradient Accumulation** | Fused supported | `--no-gradient-accumulation-fusion` | Backend dependent |
| **Core Adaptation** | Megatron-LM Native | TransformerEngine / AITER | `NPUAccelerator` / `torch_npu` |

Sources: [docs/en/platform_support/amd_tutorial.md:110](), [docs/en/platform_support/amd_tutorial.md:144-145](), [slime/ray/utils.py:17-27](), [slime/utils/accelerator/__init__.py:158-167](), [slime/utils/accelerator/npu.py:27-29]()

---

## 4. Checkpoint Conversion for Non-NVIDIA Platforms

Because Megatron-LM does not directly load native Hugging Face checkpoints, non-NVIDIA platforms utilize dedicated conversion routines:
*   **AMD Conversion Workflow:** Implements a CPU-only conversion script utilizing the `Gloo` communication backend to bypass hardware-specific GPU race conditions during weight translation [docs/en/platform_support/amd_tutorial.md:85-93]().
*   **Execution Arguments:** Training scripts such as `scripts/run-qwen3-4B-amd.sh` point explicitly to converted `torch_dist` directories via `--ref-load` and `--load` while passing model parameters [docs/en/platform_support/amd_tutorial.md:155-160]().

Sources: [docs/en/platform_support/amd_tutorial.md:85-93](), [docs/en/platform_support/amd_tutorial.md:155-160]()

---

# Page: Customization and Extension

# Customization and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/customization.md](docs/en/get_started/customization.md)
- [docs/zh/get_started/customization.md](docs/zh/get_started/customization.md)

</details>



## Purpose and Scope

This page documents slime's extensibility system, which allows users to customize nearly every major component of the training pipeline without modifying core framework code. Through path-based function loading, you can inject custom logic for data generation, reward calculation, loss computation, and data processing to adapt slime to complex scenarios like multi-turn dialogues, tool use, agentic workflows, and domain-specific training objectives [docs/en/get_started/customization.md:1-3]().

As a parent page, this section provides a high-level overview of the extension architecture. For detailed guides and implementations, refer to the child pages:
- [Plugin System Overview](#13.1) — `load_function` utility, plugin contracts, customization points, and `.claude/skills` guides. For details, see [Plugin System Overview](#13.1).
- [Custom Rollout Functions](#13.2) — `custom-generate-function-path`, `rollout-function-path`, and `eval-function-path` interfaces. For details, see [Custom Rollout Functions](#13.2).
- [Custom Reward Models](#13.3) — `custom-rm-path`, `async_rm`, and `batched_async_rm` signatures. For details, see [Custom Reward Models](#13.3).
- [Custom Data Processing](#13.4) — `data-source-path`, filters, postprocess and convert-samples hooks. For details, see [Custom Data Processing](#13.4).
- [Megatron Training Hooks](#13.5) — `custom-megatron-init-path`, before-log-prob/train-step hooks, and custom loss hooks. For details, see [Megatron Training Hooks](#13.5).
- [Internal APIs and Utilities](#13.6) — HTTP client, distributed utils, process groups, whitening, and `ReloadableProcessGroup`. For details, see [Internal APIs and Utilities](#13.6).
- [Debugging and Profiling](#13.7) — Debugging tips, profiling tools, trace timeline viewer, and troubleshooting. For details, see [Debugging and Profiling](#13.7).

Sources: [docs/en/get_started/customization.md:1-3]()

---

## Extension Architecture Overview

slime provides a path-based function loading system where users specify Python module paths in command-line arguments. The framework dynamically imports and invokes these functions at specific execution points using the internal loading utility, enabling deep customization without forking the codebase [docs/en/get_started/customization.md:3-3]().

Title: "Extension Loading and Execution Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIArgs["CLIArguments<br/>(--custom-*-path)"]
        CustomLogic["CustomUserModule<br/>(UserScript.py)"]
    end

    subgraph "CodeEntitySpace"
        LoadFunc["load_function()<br/>(slime.utils)"]
        RolloutMgr["RolloutManager<br/>(slime.rollout.rollout_manager)"]
        GenRollout["generate_rollout<br/>(slime.rollout.sglang_rollout)"]
        TrainActor["MegatronTrainRayActor<br/>(slime.training.actor)"]
    end

    CLIArgs --> LoadFunc
    CustomLogic -. "imported by" .-> LoadFunc
    LoadFunc --> GenRollout
    LoadFunc --> TrainActor
    RolloutMgr --> GenRollout
```
Sources: [docs/en/get_started/customization.md:3-3](), [docs/en/get_started/customization.md:51-60]()

---

## Agentic Extension Patterns

A key strength of slime is its support for agentic workflows through customization interfaces. Instead of forking training kernels, tool use, sandbox interaction, and multi-turn loops are plugged into the existing pipeline via defined hooks [docs/en/get_started/customization.md:32-34]().

The core data structure facilitating this is the `Sample` class, which tracks state across generation, reward scoring, and training [docs/en/get_started/customization.md:99-101](). For instance, `custom_generate` allows per-sample multi-agent generation or tool execution, returning either a single `Sample` or a `list[Sample]` for split trajectories [docs/en/get_started/customization.md:99-101](). For details, see [Custom Rollout Functions](#13.2) and [Custom Reward Models](#13.3).

Title: "Agentic Workflow and Sample Processing Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentScript["AgentLoop / ToolUse<br/>(Search-R1, CodingAgents)"]
        VerifierService["ExternalVerifier<br/>(Sandbox / RuleRM)"]
    end

    subgraph "CodeEntitySpace"
        CustomGen["custom_generate()<br/>(--custom-generate-function-path)"]
        CustomRM["custom_rm()<br/>(--custom-rm-path)"]
        SampleObj["Sample<br/>(slime.utils.types.Sample)"]
        RolloutMgrActor["RolloutManager<br/>(slime.rollout.rollout_manager)"]
    end

    AgentScript --> CustomGen
    VerifierService --> CustomRM
    CustomGen -- "populates tokens / loss_mask" --o SampleObj
    CustomRM -- "populates reward" --o SampleObj
    SampleObj --> RolloutMgrActor
```
Sources: [docs/en/get_started/customization.md:32-47](), [docs/en/get_started/customization.md:99-101](), [docs/en/get_started/customization.md:108-113]()

---

## Available Extension Points Reference

The table below lists the primary customization interfaces available via function path arguments. For detailed specifications, refer to [Plugin System Overview](#13.1).

| Interface Argument | Purpose | Expected Signature |
|-------------------|---------|-------------------|
| `--rollout-function-path` | Override entire rollout logic | `def(args, rollout_id, data_source, evaluation) -> RolloutFnTrainOutput \| RolloutFnEvalOutput` [docs/en/get_started/customization.md:59-59]() |
| `--custom-generate-function-path` | Override only generation step | `async def(args, sample, sampling_params) -> Sample \| list[Sample]` [docs/en/get_started/customization.md:99-101]() |
| `--custom-rm-path` | Implement custom reward computation logic. | `async def(args, sample: Sample) -> float` or `async def(args, samples: list[Sample]) -> list[float]` [docs/en/get_started/customization.md:13-13]() |
| `--dynamic-sampling-filter-path` | Filter during dynamic sampling | `def(args, samples, **kwargs) -> DynamicFilterOutput` [docs/en/get_started/customization.md:14-14]() |
| `--buffer-filter-path` | Filter buffer before training | `def(args, rollout_id, buffer, num_samples) -> list[list[Sample]]` [docs/en/get_started/customization.md:15-15]() |
| `--custom-loss-function-path` | Implement custom training loss computation. | `None (requires --loss-type custom_loss)` [docs/en/get_started/customization.md:19-19]() |
| `--custom-pg-loss-reducer-function-path` | Customize pg_loss reduction | `def(...) -> Callable` [docs/en/get_started/customization.md:21-21]() |
| `--rollout-data-postprocess-path` | Post-process after log probs | `def(args, samples: list[list[Sample]])` [docs/en/get_started/customization.md:18-18]() |
| `--custom-megatron-init-path` | Custom initialization after Megatron setup. | `def(args)` [docs/en/get_started/customization.md:28-28]() |
| `--custom-tis-function-path` | Off-policy correction logic | `def(args, samples: list[Sample])` [docs/en/get_started/customization.md:20-20]() |
| `--rollout-sample-filter-path` | Determine if individual samples participate in loss calculation. | `def(args, samples: list[Sample])` [docs/en/get_started/customization.md:16-16]() |
| `--data-source-path` | Override the data source for rollout prompts. | `def(args, data_path, tokenizer, is_eval) -> DataSource` [docs/en/get_started/customization.md:26-26]() |
| `--eval-function-path` | Override the rollout function specifically for evaluation. | `def(args, rollout_id, data_source, evaluation=True) -> RolloutFnEvalOutput` [docs/en/get_started/customization.md:27-27]() |
| `--custom-megatron-before-log-prob-hook-path` | Custom logic before log probability computation. | `def(args, model, tokens, position_ids, attention_mask, labels)` [docs/en/get_started/customization.md:29-29]() |
| `--custom-megatron-before-train-step-hook-path` | Custom logic before each training step. | `def(args, model, batch, optimizer, lr_scheduler)` [docs/en/get_started/customization.md:30-30]() |
| `--custom-reward-post-process-path` | Custom post-processing of rewards before advantage computation. | `def(args, samples: list[Sample]) -> list[Sample]` [docs/en/get_started/customization.md:22-22]() |
| `--custom-convert-samples-to-train-data-path` | Override the conversion of samples to training data format. | `def(args, samples: list[Sample]) -> list[TrainData]` [docs/en/get_started/customization.md:23-23]() |
| `--custom-rollout-log-function-path` | Custom logging for training rollouts. | `def(args, rollout_id, samples: list[Sample])` [docs/en/get_started/customization.md:24-24]() |
| `--custom-eval-rollout-log-function-path` | Custom logging for evaluation rollouts. | `def(args, rollout_id, samples: list[Sample])` [docs/en/get_started/customization.md:25-25]() |

Sources: [docs/en/get_started/customization.md:9-30](), [docs/zh/get_started/customization.md:9-30]()

---

## Internal APIs and Utilities

Custom extensions can leverage slime's internal infrastructure for networking, data manipulation, and distributed coordination. For detailed implementation guides on these internals, see [Internal APIs and Utilities](#13.6) and [Debugging and Profiling](#13.7).

- **Tracing**: Custom logic like long-running generation or verifier calls can be debugged using the trace utilities provided in `slime.observability.trace_utils` [docs/en/get_started/customization.md:45-45]().
- **CI/CD Validation**: Customizations should be validated using the project's CI suite, which includes contract tests for customization hooks.
- **Weight Conversion**: The weight conversion scripts allow extending model support for new architectures.
- **Megatron Configuration Overrides**: For training configurations, the YAML-based system allows role-specific overrides for actor and critic training parameters.

Sources: [docs/en/get_started/customization.md:45-45]()

---

# Page: Plugin System Overview

# Plugin System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/customization.md](docs/en/get_started/customization.md)
- [docs/zh/get_started/customization.md](docs/zh/get_started/customization.md)
- [tests/plugin_contracts/test_plugin_path_loading_contracts.py](tests/plugin_contracts/test_plugin_path_loading_contracts.py)
- [tests/test_rollout_buffer_order.py](tests/test_rollout_buffer_order.py)

</details>



## Purpose and Scope

The slime framework provides a flexible plugin architecture designed for Large Model (LLM) post-training and Reinforcement Learning (RL) scaling. This system enables users to extend or replace core logic—from reward computation and data sourcing to Megatron training hooks—without modifying the internal framework codebase [docs/en/get_started/customization.md:1-3]().

The architecture relies on dynamic function loading via `load_function` and a robust contract testing suite to ensure that custom extensions remain compatible with the distributed training pipeline. Agentic workflows, such as tool use, multi-turn loops, and sandbox interaction, are treated as data generation plugins rather than separate framework entities [docs/en/get_started/customization.md:32-34]().

Sources: [docs/en/get_started/customization.md:1-3](), [docs/en/get_started/customization.md:32-34]()

## Architecture Overview

The plugin system exposes customization points via command-line arguments that accept Python module paths. These paths are resolved at runtime by `slime.utils.misc.load_function` to inject user logic into the training and rollout components.

### Overall Plugin System Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI_ARGS["User CLI Arguments (--custom-xxx-path)"]
        USER_MODULE["User Custom Module (e.g. my_plugin.my_func)"]
    end

    subgraph "Code Entity Space"
        LOAD_FUNC["slime.utils.misc.load_function"]
        BASE_SAMPLE["Sample (slime/utils/types.py)"]
        ROLLOUT_SYS["Rollout Subsystem (slime/rollout/)"]
        TRAIN_SYS["Training Subsystem (slime/backends/)"]
    end

    CLI_ARGS --> LOAD_FUNC
    USER_MODULE --> LOAD_FUNC
    LOAD_FUNC --> ROLLOUT_SYS
    LOAD_FUNC --> TRAIN_SYS
    ROLLOUT_SYS -. "manipulates" .-> BASE_SAMPLE
    TRAIN_SYS -. "consumes" .-> BASE_SAMPLE
```
Sources: [docs/en/get_started/customization.md:5-30](), [docs/en/get_started/customization.md:51-54](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:44-45]()

## The load_function Utility

The `load_function` utility is the primary mechanism for dynamic extension. It performs a string-to-callable resolution using Python's `importlib` and caches loaded objects via the `@cache` decorator [tests/plugin_contracts/test_plugin_path_loading_contracts.py:44-45](). It supports both standard functions and class constructors, allowing slime to pass arguments directly to underlying backends while enabling user overrides.

### Component Integration Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI_PARSER["CLI Argument Parser"] --> CONFIG_SYS["Configuration System"]
        CONFIG_SYS --> LOAD_FUNCTION_UTIL["slime.utils.misc.load_function"]
        LOAD_FUNCTION_UTIL --> COMPONENT_INIT["Component Initialization"]
        COMPONENT_INIT --> RUNTIME_EXEC["Runtime Execution"]
    end

    subgraph "Natural Language Space"
        CLI_ARG_STR["--custom-reward-post-process-path module.func"] --> CLI_PARSER
    end
```
Sources: [docs/en/get_started/customization.md:9-30](), [docs/en/get_started/customization.md:51-54](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:44-45]()

## Customization Points

The system categorizes plugins based on where they intervene in the lifecycle of a training iteration [docs/en/get_started/customization.md:5-30]().

### Rollout and Generation
These plugins control how the model interacts with the environment to generate training data. In agentic scenarios, users are encouraged to use `custom_generate` to handle tool calls or RAG while reusing the default rollout loop [docs/en/get_started/customization.md:36-40](). A `custom_generate` function can return a `list[Sample]` to split a single prompt into multiple segments, provided they share the same `rollout_id` [docs/en/get_started/customization.md:110-113]().

The `Sample` dataclass encapsulates the prompt, generated response, log probabilities, metadata, and status of a single interaction [tests/plugin_contracts/test_plugin_path_loading_contracts.py:69-80](). Incremental sample updates during streaming generation are handled via methods like `append_response_tokens` [tests/plugin_contracts/test_plugin_path_loading_contracts.py:45]().

| Argument | Purpose | Signature |
| :--- | :--- | :--- |
| `--rollout-function-path` | Overrides the entire generation and reward loop. | `def generate_rollout(args, rollout_id, data_source, evaluation=False) -> RolloutFnTrainOutput | RolloutFnEvalOutput` [docs/en/get_started/customization.md:59-60]() |
| `--custom-generate-function-path` | Overrides only the generation step (e.g., for RAG/Tools). | `async def custom_generate(args, sample: Sample, sampling_params: dict) -> Sample | list[Sample]` [docs/en/get_started/customization.md:99-100]() |
| `--eval-function-path` | Overrides generation specifically for evaluation. | `def generate_rollout(...)` [docs/en/get_started/customization.md:27]() |

Sources: [docs/en/get_started/customization.md:27](), [docs/en/get_started/customization.md:36-40](), [docs/en/get_started/customization.md:59-60](), [docs/en/get_started/customization.md:99-100](), [docs/en/get_started/customization.md:110-113](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:45](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:69-80]()

### Reward and Filtering
These hooks allow for complex reward shaping and sample selection.

| Argument | Purpose | Signature |
| :--- | :--- | :--- |
| `--custom-rm-path` | Custom reward logic (rule-based or model-based). | `async def custom_rm(args, sample: Sample, **kwargs) -> float` [tests/plugin_contracts/test_plugin_path_loading_contracts.py:143-144]() |
| `--dynamic-sampling-filter-path` | Filters samples during dynamic sampling (e.g., DAPO). | `def filter_function(args, samples: list[Sample], **kwargs) -> DynamicFilterOutput` [tests/plugin_contracts/test_plugin_path_loading_contracts.py:122-124]() |
| `--buffer-filter-path` | Selects samples from the buffer before training. | `def buffer_filter(args, rollout_id, buffer: list[list[Sample]], num_samples: int) -> list[list[Sample]]` [docs/en/get_started/customization.md:15]() |
| `--rollout-sample-filter-path` | Determines if individual samples participate in loss calculation. | `def filter_function(args, groups: list[list[Sample]]) -> None` [docs/en/get_started/customization.md:16]() |
| `--rollout-all-samples-process-path` | Processes all samples (including filtered ones) after rollout. | `def process_function(args, all_groups: list[list[Sample]], data_source) -> None` [docs/en/get_started/customization.md:17]() |
| `--custom-reward-post-process-path` | Custom post-processing of rewards before advantage computation. | `def post_process_function(args, samples: list[Sample]) -> None` [docs/en/get_started/customization.md:22]() |

Sources: [docs/en/get_started/customization.md:15](), [docs/en/get_started/customization.md:16](), [docs/en/get_started/customization.md:17](), [docs/en/get_started/customization.md:22](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:122-124](), [tests/plugin_contracts/test_plugin_path_loading_contracts.py:143-144]()

### Data Processing and Source
These plugins manage how data is loaded, transformed, and made available for rollouts and training.

| Argument | Purpose | Signature |
| :--- | :--- | :--- |
| `--data-source-path` | Overrides the data source for rollout prompts. | `class DataSource: get_samples(...) -> list[list[Sample]], add_samples(...)` [docs/en/get_started/customization.md:26]() |
| `--rollout-data-postprocess-path` | Post-processes rollout data after log probabilities are computed. | `def post_process_function(args, samples: list[Sample]) -> None` [docs/en/get_started/customization.md:18]() |
| `--custom-convert-samples-to-train-data-path` | Overrides the conversion of samples to training data format. | `def convert_function(args, samples: list[Sample]) -> list[TrainSample]` [docs/en/get_started/customization.md:23]() |

Sources: [docs/en/get_started/customization.md:18](), [docs/en/get_started/customization.md:23](), [docs/en/get_started/customization.md:26]()

### Training Hooks (Megatron)
These hooks provide entry points into the Megatron-LM training loop for low-level modifications [docs/en/get_started/customization.md:28-30]().

| Argument | Purpose | Signature |
| :--- | :--- | :--- |
| `--custom-loss-function-path` | Implements custom training loss computation. | `def custom_loss(args, model, batch, ...) -> dict` [docs/en/get_started/customization.md:19]() |
| `--custom-tis-function-path` | Implements custom importance sampling for off-policy correction. | `def tis_function(args, samples: list[Sample], ...) -> list[float]` [docs/en/get_started/customization.md:20]() |
| `--custom-pg-loss-reducer-function-path` | Customizes `pg_loss` reduction (e.g., for Dr.GRPO). | `def reducer_function(args, pg_loss_per_sample: torch.Tensor) -> torch.Tensor` [docs/en/get_started/customization.md:21]() |
| `--custom-megatron-init-path` | Custom initialization after Megatron setup. | `def custom_init(args, model, optimizer, ...) -> None` [docs/en/get_started/customization.md:28]() |
| `--custom-megatron-before-log-prob-hook-path` | Custom logic before log probability computation. | `def hook(args, model, batch, ...) -> None` [docs/en/get_started/customization.md:29]() |
| `--custom-megatron-before-train-step-hook-path` | Custom logic before each training step. | `def hook(args, model, optimizer, ...) -> None` [docs/en/get_started/customization.md:30]() |

Sources: [docs/en/get_started/customization.md:19](), [docs/en/get_started/customization.md:20](), [docs/en/get_started/customization.md:21](), [docs/en/get_started/customization.md:28](), [docs/en/get_started/customization.md:29](), [docs/en/get_started/customization.md:30]()

### Logging Functions
These hooks allow for custom logging of rollout data.

| Argument | Purpose | Signature |
| :--- | :--- | :--- |
| `--custom-rollout-log-function-path` | Custom logging for training rollouts. | `def log_function(args, rollout_id, samples: list[Sample], ...) -> None` [docs/en/get_started/customization.md:24]() |
| `--custom-eval-rollout-log-function-path` | Custom logging for evaluation rollouts. | `def log_function(args, rollout_id, samples: list[Sample], ...) -> None` [docs/en/get_started/customization.md:25]() |

Sources: [docs/en/get_started/customization.md:24](), [docs/en/get_started/customization.md:25]()

## CI and Developer Workflow

The slime repository uses contract test suites located in `tests/plugin_contracts/` to verify that plugin interfaces and runtime hooks remain stable across versions [tests/plugin_contracts/test_plugin_path_loading_contracts.py:1-45]().

### CI Logic Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        CONTRACT_TESTS["tests/plugin_contracts/test_plugin_path_loading_contracts.py"]
        LOAD_FUNCTION_UTIL["slime.utils.misc.load_function"]
        SAMPLE_DATACLASS["slime.utils.types.Sample"]
    end

    subgraph "Natural Language Space"
        DEV_ACTION["Developer Adds Customization Hook"]
        CI_EXEC["CI Pipeline Execution"]
        VALIDATION["Signature & Behavior Validation"]
    end

    DEV_ACTION --> CI_EXEC
    CI_EXEC --> CONTRACT_TESTS
    CONTRACT_TESTS --> LOAD_FUNCTION_UTIL
    CONTRACT_TESTS --> SAMPLE_DATACLASS
    CONTRACT_TESTS --> VALIDATION
```
Sources: [tests/plugin_contracts/test_plugin_path_loading_contracts.py:1-45]()

---

# Page: Custom Rollout Functions

# Custom Rollout Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/customization.md](docs/en/get_started/customization.md)
- [docs/zh/get_started/customization.md](docs/zh/get_started/customization.md)
- [slime/rollout/sglang_streaming_rollout.py](slime/rollout/sglang_streaming_rollout.py)
- [slime/rollout/streaming_utils.py](slime/rollout/streaming_utils.py)
- [slime/utils/misc.py](slime/utils/misc.py)
- [tests/plugin_contracts/test_plugin_generate_contracts.py](tests/plugin_contracts/test_plugin_generate_contracts.py)
- [tests/test_sample.py](tests/test_sample.py)
- [tests/test_streaming_rollout.py](tests/test_streaming_rollout.py)

</details>



This page covers the primary mechanisms for customizing rollout (data generation) behavior in `slime`. These interfaces allow developers to inject custom logic at various stages of the training and evaluation pipelines via function path arguments without modifying the core codebase `[docs/en/get_started/customization.md:3-4]()`.

The core customization interfaces for rollout covered in this section include:
1. **Complete Rollout Override** (`--rollout-function-path`) — Replace the entire rollout generation pipeline `[docs/en/get_started/customization.md:11]()`.
2. **Generation Step Override** (`--custom-generate-function-path`) — Customize only the token generation logic within the default rollout loop `[docs/en/get_started/customization.md:12]()`.
3. **Evaluation Override** (`--eval-function-path`) — Provide a specialized generation path for evaluation datasets `[docs/en/get_started/customization.md:27]()`.
4. **Streaming and Transport Interfaces** — Control streaming chunk accumulation, straw transport, and sample persistence via specialized hooks `[docs/en/get_started/customization.md:69-90]()`.

---

## 1. Rollout Customization Hierarchy

Custom rollout functions operate at different levels of the generation pipeline. The following diagram maps natural language requirements to specific code entities and hooks, bridging natural language concepts to the codebase implementation.

### Diagram: Rollout Customization Points (Code Entity Bridge)
```mermaid
graph TB
    subgraph "RolloutManager_Layer"
        RM["RolloutManager.generate()"]
    end
    
    subgraph "Rollout_Function_Layer"
        RF["rollout_function<br/>--rollout-function-path<br/>default: generate_rollout"]
        RF_Async["generate_rollout_fully_async()"]
        RF_Eval["eval_rollout()"]
    end
    
    subgraph "Generation_Layer"
        GF["generate_and_rm_group()"]
        GAR["generate_and_rm()"]
        Gen["custom_generate()<br/>--custom-generate-function-path"]
        RM_Call["Reward Model Call"]
        Stream["generate_streaming()<br/>slime.rollout.sglang_streaming_rollout"]
    end
    
    subgraph "Data_Layer"
        DS["DataSource Interface<br/>--data-source-path"]
        DS_Get["get_samples()"]
        DS_Add["add_samples()"]
    end
    
    RM --> RF
    RF -->|evaluation=False| RF_Async
    RF -->|evaluation=True| RF_Eval
    
    RF_Async --> DS_Get
    RF_Async --> GF
    GF --> GAR
    GAR --> Gen
    GAR --> Stream
    GAR --> RM_Call
    RF_Async --> DS_Add
    
    RF_Eval --> DS_Get
    RF_Eval --> GAR
```
Sources: `[docs/en/get_started/customization.md:34-43]`, `[docs/en/get_started/customization.md:54-63]`, `[docs/en/get_started/customization.md:26-27]`, `[docs/en/get_started/customization.md:11-12]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:31-34]()`

The system supports three primary execution tiers:
* **Rollout Function Layer**: Complete control over the generation loop, filtering, and coordination via `--rollout-function-path` `[docs/en/get_started/customization.md:34-43]()`.
* **Generation Layer**: Control over token generation logic for a single sample via `--custom-generate-function-path` (e.g., RAG, tool use, multi-agent loops) `[docs/en/get_started/customization.md:40-40]`, `[docs/en/get_started/customization.md:54-63]()`.
* **Data Layer**: Control over prompt fetching and buffer management via `--data-source-path` `[docs/en/get_started/customization.md:26-27]()`.

Sources: `[docs/en/get_started/customization.md:32-47]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:37-38]()`

---

## 2. Complete Rollout Override (`--rollout-function-path`)

### Configuration and Signatures
* **Argument**: `--rollout-function-path` `[docs/en/get_started/customization.md:11]()`
* **Default**: `slime.rollout.sglang_rollout.generate_rollout` `[docs/en/get_started/customization.md:53]()`
* **Evaluation Override**: `--eval-function-path` (falls back to the rollout function if unspecified) `[docs/en/get_started/customization.md:27]()`

Custom rollout functions must conform to the following signature:
```python
def generate_rollout(
    args,
    rollout_id: int,
    data_source,
    evaluation: bool = False
) -> RolloutFnTrainOutput | RolloutFnEvalOutput
```
Sources: `[docs/en/get_started/customization.md:59-60]()`

**Return Types:**
* **`RolloutFnTrainOutput`**: Returned when `evaluation=False`. Contains generated sample groups ready for training buffers `[docs/en/get_started/customization.md:59-60]()`.
* **`RolloutFnEvalOutput`**: Returned when `evaluation=True`. Contains evaluation metrics and validation records `[docs/en/get_started/customization.md:59-60]()`.

### Straw Transport and Batch Persistence
When using `--rollout-data-transport straw`, custom rollout functions can return `Sample` lists directly or wrapped in `RolloutFnTrainOutput`. To avoid holding an entire batch in memory during long-running async rollouts, completed groups can be published incrementally using `slime.data.transport.publish_rollout_async` and finalized via `slime.rollout.base_types.finalize_rollout_groups` `[docs/en/get_started/customization.md:69-89]`:

```python
from slime.data.transport import publish_rollout_async
from slime.rollout.base_types import finalize_rollout_groups

async def generate_stored_batch(args, rollout_id, data_source, completed_groups):
    refs = []
    async for group in completed_groups:
        ref = await publish_rollout_async(
            group, args, rollout_id, group=True, controller=data_source.controller
        )
        refs.append(ref)
    return finalize_rollout_groups(args, rollout_id, refs, controller=data_source.controller)
```
Sources: `[docs/en/get_started/customization.md:76-84]()`

The default straw data source (`slime.data.queue_data_source.QueueDataSource`) provides `get_samples(n)` and `add_samples(groups)` to acquire prompt groups and return work for continuation `[docs/en/get_started/customization.md:97-99]()`.

Sources: `[docs/en/get_started/customization.md:51-100]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:161-176]()`

---

## 3. Generation Step Override (`--custom-generate-function-path`)

### Configuration and Signature
* **Argument**: `--custom-generate-function-path` `[docs/en/get_started/customization.md:12]()`
* **Default**: `None` (uses built-in generation) `[docs/en/get_started/customization.md:94-96]`

This interface overrides only the generation step inside the default rollout orchestration, enabling features like function-calling, RAG, or multi-agent loops. Custom generators handle interactions with external APIs, parsing tool outputs, and looping across multiple turns before returning a final `Sample` or list of samples `[docs/en/get_started/customization.md:96-107]()`.

```python
async def custom_generate(
    args, 
    sample: Sample, 
    sampling_params: dict
) -> Sample | list[Sample]
```
Sources: `[docs/en/get_started/customization.md:98-101]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:74-80]()`

### Implementation Details and Dynamic Loading
The `generate_and_rm` function in `slime.rollout.sglang_rollout.py` orchestrates generation for a single sample. It checks for a `custom_generate_function_path` on `args` or directly on `sample`. If specified, it resolves and invokes the target function using `load_function` from `slime.utils.misc` `[slime/utils/misc.py:51-60]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:141-146]()`.

### Fan-Out Pattern (Multiple Samples per Prompt)
In agentic settings (e.g., subagents, multi-agent execution, context compaction), a single prompt rollout may split into multiple trainable segments. `custom_generate` can return a `list[Sample]` `[docs/en/get_started/customization.md:108-114]()`. 

All items in the returned list must share the same `rollout_id` so that `slime` treats sibling segments as part of the same rollout during loss aggregation and advantage computation `[docs/en/get_started/customization.md:121-136]()`:

```python
async def custom_generate(args, sample: Sample, sampling_params: dict) -> list[Sample]:
    segments = await run_agent_and_split_segments(args, sample, sampling_params)
    rollout_id = sample.rollout_id if sample.rollout_id is not None else sample.index

    samples: list[Sample] = []
    for segment in segments:
        s = copy.copy(sample)
        s.tokens = segment.tokens
        s.response = segment.response
        s.response_length = segment.response_length
        s.loss_mask = segment.loss_mask
        s.rollout_log_probs = segment.rollout_log_probs
        s.reward = segment.reward
        s.status = Sample.Status.COMPLETED
        s.rollout_id = rollout_id
        samples.append(s)
    return samples
```
Sources: `[docs/en/get_started/customization.md:120-137]()`

Sources: `[docs/en/get_started/customization.md:92-139]`, `[tests/plugin_contracts/test_plugin_generate_contracts.py:73-188]`

---

## 4. Streaming Rollout Implementation (`slime.rollout.sglang_streaming_rollout`)

The `slime.rollout.sglang_streaming_rollout.generate_streaming` module provides a drop-in streaming alternative to the default generation function `[slime/rollout/sglang_streaming_rollout.py:1-15]()`. 

### Diagram: Streaming and Data Transport Architecture (Code Entity Bridge)
```mermaid
graph TD
    subgraph "Streaming_Invocation"
        GS["generate_streaming()"]
        Client["http_utils._http_client.stream()"]
    end

    subgraph "Stream_Accumulation"
        Acc["SGLangStreamAccumulator"]
        Chk["SGLangStreamUpdate"]
    end

    subgraph "Sample_State"
        Samp["Sample object"]
        App["sample.append_response_tokens()"]
    end

    subgraph "Persistence_Layer"
        Pub["publish_rollout_async()"]
        Fin["finalize_rollout_groups()"]
        QDS["QueueDataSource"]
    end

    GS --> Client
    Client -->|SSE chunks| Acc
    Acc -->|adds chunk| Chk
    Chk -->|updates state| App
    App --> Samp
    Samp --> Pub
    Pub --> Fin
    Fin --> QDS
```
Sources: `[slime/rollout/sglang_streaming_rollout.py:48-125]`, `[slime/rollout/streaming_utils.py:42-120]`, `[docs/en/get_started/customization.md:76-84]()`

### Key Mechanisms
* **Incremental SSE Consumption**: Consumes Server-Sent Events incrementally. When a partial-rollout recycling or weight-update abort fires mid-generation, partial tokens, response texts, and log-probs are already populated on the `Sample` object `[slime/rollout/sglang_streaming_rollout.py:3-9]()`.
* **`SGLangStreamAccumulator`**: Validates and accumulates streaming chunks (`output_token_logprobs`, `output_token_logprobs_length`), supporting both cumulative and incremental output modes `[slime/rollout/streaming_utils.py:43-120]()`.
* **Request-Level Abort**: Cancels active streaming HTTP requests individually rather than relying on server-wide aborts `[slime/rollout/sglang_streaming_rollout.py:16-17]()`.

Sources: `[slime/rollout/sglang_streaming_rollout.py:1-184]`, `[slime/rollout/streaming_utils.py:1-130]`, `[tests/test_streaming_rollout.py:1-107]()`

---

## 5. Evaluation and Filtering Hooks

* **`--eval-function-path`**: Overrides the rollout function specifically for evaluation datasets, enabling deterministic sampling or distinct prompt formats `[docs/en/get_started/customization.md:27]()`.
* **`--dynamic-sampling-filter-path`**: Filters sample groups during dynamic sampling phases (e.g., DAPO variance checking) `[docs/en/get_started/customization.md:14]()`.
* **`--buffer-filter-path`**: Filters items in the rollout buffer prior to training execution `[docs/en/get_started/customization.md:15]()`.
* **`--rollout-sample-filter-path`**: Decides whether individual samples participate in loss calculations `[docs/en/get_started/customization.md:16]()`.

Sources: `[docs/en/get_started/customization.md:14-27]()`

---

## 6. Summary of Configuration Arguments

| Interface Argument | Purpose | Default |
| :--- | :--- | :--- |
| `--rollout-function-path` | Overrides the entire generation and coordination logic. | `slime.rollout.sglang_rollout.generate_rollout` |
| `--custom-generate-function-path` | Overrides only the token generation step (e.g., RAG/tools). | `None` |
| `--eval-function-path` | Specialized rollout function for evaluation datasets. | `None` |
| `--data-source-path` | Customizes prompt loading and buffering. | `None` |
| `--buffer-filter-path` | Filter logic applied to the rollout buffer before training. | `None` |
| `--rollout-sample-filter-path` | Logic to mask specific samples from the loss calculation. | `None` |

Sources: `[docs/en/get_started/customization.md:9-30]()`

---

# Page: Custom Reward Models

# Custom Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/rollout/rm_hub/__init__.py](slime/rollout/rm_hub/__init__.py)

</details>



## Purpose and Scope
This document describes the reward model integration system in `slime`, which computes scalar rewards for generated samples during rollout. Reward models provide the learning signal that guides policy optimization by evaluating the quality of generated responses against ground truth, reference labels, or predefined rules.

**Scope**: This page covers reward model configuration (`--rm-type`, `--custom-rm-path`), the custom reward model interface (`async_rm` and `batched_async_rm` signatures), and reward model integration within the rollout pipeline.

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

---

## Reward Model Integration Architecture

Reward models are invoked during the rollout phase, after sample generation completes but before samples are converted to training data. The system supports both simple rule-based scoring and complex, external reward services.

### Reward Model Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Prompt["UserPrompt"]
        Response["ModelResponse"]
        Label["GroundTruthLabel"]
        RewardValue["ScalarReward"]
    end

    subgraph "CodeEntitySpace"
        SampleEntity["Sample slime.utils.types.Sample"]
        SglRollout["generate_rollout"]
        RMHub["async_rm_and_batched_async_rm"]
        CustomRM["CustomRMFunction from --custom-rm-path"]
        BuiltinRM["BuiltinScorer e.g., f1_score"]
    end

    Prompt --> SampleEntity
    Response --> SampleEntity
    Label --> SampleEntity

    SglRollout --> RMHub
    RMHub --> CustomRM
    RMHub --> BuiltinRM
    CustomRM --> SampleEntity
    BuiltinRM --> SampleEntity
    SampleEntity --> RewardValue
```

**Reward Model Integration Flow**

The reward computation occurs in two possible locations depending on the method invoked:

1.  **Per-sample mode**: Reward computed immediately after each sample generation via `async_rm` [slime/rollout/rm_hub/__init__.py:55-97]().
2.  **Batch mode**: Reward computed for a list of samples via `batched_async_rm` [slime/rollout/rm_hub/__init__.py:99-110]().

**Dynamic Per-Sample Customization**: The system supports per-sample reward model paths. If `sample.custom_rm_path` is present (often provided via evaluation dataset configs), it takes priority over the global `--custom-rm-path` [slime/rollout/rm_hub/__init__.py:57-59]().

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

---

## Built-in Reward Models

Slime provides several built-in reward models via the `--rm-type` argument. These are managed by the `async_rm` function in `slime/rollout/rm_hub/__init__.py` [slime/rollout/rm_hub/__init__.py:55-97]().

| RM Type | Description | Implementation |
| :--- | :--- | :--- |
| `math` | Mathematical answer verification using `verl` grading logic | `grade_answer_verl` [slime/rollout/rm_hub/__init__.py:17]() |
| `dapo` | DAPO-style reward scoring with specialized normalization | `compute_score_dapo` [slime/rollout/rm_hub/__init__.py:15]() |
| `deepscaler` | Rule-based reward with segment splitting (`</think>` or `###Response`) | `get_deepscaler_rule_based_reward` [slime/rollout/rm_hub/__init__.py:12]() |
| `f1` | Token-level F1 score computation | `f1_score` [slime/rollout/rm_hub/__init__.py:13]() |
| `gpqa` | Multiple-choice evaluation with regex extraction | `compute_gpqa_reward` [slime/rollout/rm_hub/__init__.py:14]() |
| `ifbench` | Instruction following benchmark evaluation | `compute_ifbench_reward` [slime/rollout/rm_hub/__init__.py:88-90]() |
| `remote_rm` | Remote reward model service via HTTP | `remote_rm` [slime/rollout/rm_hub/__init__.py:34-53]() |
| `random` | Random binary reward (0 or 1) | `random.randint(0, 1)` [slime/rollout/rm_hub/__init__.py:92]() |

**Automatic Answer Extraction**: If `rm_type` starts with `boxed_`, the system automatically calls `extract_boxed_answer` to strip LaTeX tags before passing the response to the scorer [slime/rollout/rm_hub/__init__.py:69-71](). The `extract_boxed_answer` function is defined in [slime/rollout/rm_hub/__init__.py:16]().

Sources: [slime/rollout/rm_hub/__init__.py:12-97]()

---

## Custom Reward Model Signatures

Custom reward models are specified via `--custom-rm-path`, which points to a Python module containing the reward function.

### Single Sample Mode (`async_rm`)

When `async_rm` is invoked for individual samples, it checks for `sample.custom_rm_path` first, then falls back to `args.custom_rm_path`, loads the function using `load_function`, and executes it [slime/rollout/rm_hub/__init__.py:57-63]().

**Signature**:
```python
async def async_rm(args, sample: Sample, **kwargs) -> int | float
```

**Function requirements**:
*   **Async required**: Must be an `async def` function to support non-blocking I/O.
*   **Loading**: Slime uses `load_function` to import the code at runtime based on the provided string path [slime/rollout/rm_hub/__init__.py:9]().

### Batch Mode (`batched_async_rm`)

When `batched_async_rm` is called with a list of samples, if a custom path is provided via `args.custom_rm_path`, it loads the function and passes the entire list of samples to allow for vectorized inference or group-wise normalization [slime/rollout/rm_hub/__init__.py:104-107](). Otherwise, it falls back to concurrent execution of `async_rm` using `asyncio.gather` [slime/rollout/rm_hub/__init__.py:108-109]().

**Signature**:
```python
async def batched_async_rm(args, samples: list[Sample], **kwargs) -> list[int | float]
```

**Use Cases**:
*   **Neural Reward Models**: Efficiently processing batches on a separate GPU pool.
*   **Comparative Rewards**: Implementing rewards that depend on other responses in the same prompt group (e.g., GRPO-style relative ranking).

Sources: [slime/rollout/rm_hub/__init__.py:55-110]()

---

## Integration with Rollout Pipeline

### Rollout Execution Sequence

```mermaid
sequenceDiagram
    participant RolloutManager as "RolloutManager"
    participant RMHub as "async_rm and batched_async_rm"
    participant CustomRMFunction as "CustomRMFunction"
    participant ClientSession as "aiohttp.ClientSession"

    Note over RolloutManager: "Generation completed"
    
    alt Single Sample Mode
        RolloutManager->>RMHub: "await async_rm(args, sample)"
        RMHub->>CustomRMFunction: "await custom_rm(args, sample)"
        CustomRMFunction-->>RMHub: "float reward"
        RMHub-->>RolloutManager: "float reward"
    else Batch Mode
        RolloutManager->>RMHub: "await batched_async_rm(args, samples)"
        RMHub->>CustomRMFunction: "await batched_custom_rm(args, samples)"
        CustomRMFunction-->>RMHub: "list[float] rewards"
        RMHub-->>RMHub: "list[float] rewards"
    end

    Note over RMHub: "If rm_type == remote_rm"
    RMHub->>ClientSession: "session.post(args.rm_url, json=payload)"
    ClientSession-->>RMHub: "JSON response"
```

**Code Flow Walkthrough**:
1.  `RolloutManager` initiates reward calculation after the generation phase is complete.
2.  `rm_hub` dispatches to the custom function loaded from `args.custom_rm_path` or `sample.custom_rm_path` [slime/rollout/rm_hub/__init__.py:57-63]().
3.  If no custom path is provided, it defaults to the built-in logic in `async_rm` based on `args.rm_type` or `sample.metadata` [slime/rollout/rm_hub/__init__.py:65-97]().
4.  In batch mode without a custom path, `batched_async_rm` parallelizes calls to `async_rm` using `asyncio.gather` [slime/rollout/rm_hub/__init__.py:108-109]().

Sources: [slime/rollout/rm_hub/__init__.py:34-110]()

---

## Remote Reward Models

When `--rm-type` is set to `remote_rm`, slime communicates with an external reward service via HTTP.

*   **Implementation**: `remote_rm` function in `slime/rollout/rm_hub/__init__.py` [slime/rollout/rm_hub/__init__.py:34-53]().
*   **HTTP Client**: Uses a shared `aiohttp.ClientSession` initialized via `_get_shared_session` with a connection limit of 64 and a 120-second timeout [slime/rollout/rm_hub/__init__.py:19-31]().
*   **Payload**: Sends a JSON object containing `prompt`, `response`, and `label` [slime/rollout/rm_hub/__init__.py:35-39]().
*   **Retries**: Implements exponential backoff with jitter (up to 30s) and a maximum of 10 retries [slime/rollout/rm_hub/__init__.py:41-52]().

Sources: [slime/rollout/rm_hub/__init__.py:19-53]()

---

# Page: Custom Data Processing

# Custom Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/data/batch_builder.py](slime/data/batch_builder.py)
- [slime/data/codec.py](slime/data/codec.py)
- [slime/data/queue_data_source.py](slime/data/queue_data_source.py)
- [slime/data/transport.py](slime/data/transport.py)
- [slime/rollout/filter_hub/dynamic_sampling_filters.py](slime/rollout/filter_hub/dynamic_sampling_filters.py)
- [tests/test_rollout_straw_transport.py](tests/test_rollout_straw_transport.py)

</details>



This page documents SLIME's custom data processing interfaces, which allow users to control how training data flows through the system. These interfaces provide hooks for customizing prompt sourcing, sample filtering, buffer management, post-processing, and the conversion of rollout samples into training batches.

For custom generation and reward computation during rollout, see [Custom Rollout Functions](13.2) and [Custom Reward Models](13.3). For custom loss computation and training hooks, see [Megatron Training Hooks](13.5).

---

## Data Processing Pipeline Overview

The data processing pipeline in SLIME consists of several stages where samples flow from initial prompts to final training batches. The pipeline is designed to handle both synchronous and asynchronous data generation and training, coordinating tasks through persistent message structures and queue controllers [slime/data/queue_data_source.py:1-7]().

Title: "SLIME Data Processing Pipeline and Code Entities"
```mermaid
graph TB
    subgraph "Data_Source_Layer"
        DataSource["DataSource slime/data/data_source.py"]
        Dataset["Dataset slime/utils/data.py"]
        Buffer["RolloutDataSourceWithBuffer slime/data/queue_data_source.py"]
        
        Dataset -->|prompts| DataSource
        DataSource <-->|add/get| Buffer
    end
    
    subgraph "Rollout_Phase"
        GetSamples["DataSource.get_samples slime/data/data_source.py"]
        Generation["Generation Pipeline slime/rollout/sglang_rollout.py"]
        RewardComp["Reward Computation slime/rollout/rm_hub.py"]
        
        DataSource --> GetSamples
        GetSamples --> Generation
        Generation --> RewardComp
    end
    
    subgraph "Sample_Processing"
        DynamicFilter["call_dynamic_filter slime/rollout/filter_hub/base_types.py"]
        SampleFilter["Rollout Sample Filter"]
        SampleHook["apply_rollout_sample_hooks slime/rollout/sample_hooks.py"]
        
        RewardComp --> DynamicFilter
        DynamicFilter -->|keep?| SampleFilter
        SampleFilter --> SampleHook
    end
    
    subgraph "Buffer_Management"
        AddToBuffer["add_samples slime/data/queue_data_source.py"]
        BufferFilter["Buffer Filter slime/data/queue_data_source.py"]
        
        SampleHook -->|if_kept| AddToBuffer
        AddToBuffer --> Buffer
        Buffer --> BufferFilter
        BufferFilter -->|filtered_samples| GetSamples
    end
    
    subgraph "Training_Data_Conversion"
        ConvertFn["custom_convert_samples_to_train_data_func slime/data/batch_builder.py"]
        TrainData["train_data_dict"]
        
        SampleHook --> ConvertFn
        ConvertFn --> TrainData
    end
    
    subgraph "Training"
        TrainingActors["MegatronTrainRayActor"]
        
        TrainData --> TrainingActors
    end
```

Sources: [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-15](), [slime/rollout/sample_hooks.py:39-50](), [slime/data/batch_builder.py:41-44](), [slime/data/queue_data_source.py:1-46]()

---

## Data Source Architecture

### DataSource Base Class and Implementations

The `DataSource` abstract base class defines the interface for managing training prompts and sample buffers. The system provides standard implementations for loading from `.jsonl` or `.parquet` files via functions like `read_file` in `slime/utils/data.py` [slime/utils/data.py:24-75](), and managing durable queues via `RolloutQueueController` [slime/data/queue_data_source.py:67-133]() backed by shared storage and the `straw` queue system [slime/data/transport.py:70-108]().

Title: "Code-Entity Space for Data Sourcing and Conversion"
```mermaid
classDiagram
    class DataSource {
        <<abstract>>
        +get_samples(num_samples) list
        +add_samples(samples) void
        +save(rollout_id) void
        +load(rollout_id) void
        +__len__() int
    }
    
    class RolloutDataSource {
        +args Namespace
        +epoch_id int
        +sample_group_index int
        +sample_index int
        +sample_offset int
        +dataset Dataset
        +get_samples(num_samples) list
        +add_samples(samples) void
    }
    
    class RolloutDataSourceWithBuffer {
        +buffer list
        +buffer_filter Callable
        +get_samples(num_samples) list
        +add_samples(samples) void
        +_get_samples_from_buffer(num_samples) list
    }
    
    class RolloutQueueController {
        +args Namespace
        +store SharedFilesystemStore
        +codec SampleCodec
        +Coordinator Coordinator
        +__init__(args, producer, restore_plan) void
    }
    
    class BatchBuilder {
        +args Namespace
        +controller RolloutQueueController
        +begin(samples, replay) DiskPayloadRef
        +publish_converted(data) TrainBatchRef
        +replay_converted(data, batch_id) list
    }

    class SampleCodec {
        +store SharedFilesystemStore
        +publish(value, submission_id, metadata) Ref
        +prepare(value, submission_id, metadata) list
    }
    
    DataSource <|-- RolloutDataSource
    RolloutDataSource <|-- RolloutDataSourceWithBuffer
    RolloutQueueController --> SampleCodec : "uses"
    BatchBuilder --> RolloutQueueController : "coordinates via"
```

Sources: [slime/data/queue_data_source.py:67-133](), [slime/data/batch_builder.py:31-143](), [slime/data/codec.py:30-37](), [slime/data/transport.py:70-108]()

**Key Configuration Arguments**:

| Argument | Purpose |
| :--- | :--- |
| `--data-source-path` | Override the data source for rollout prompts [tests/test_rollout_straw_transport.py:165-165](). |
| `--buffer-filter-path` | Path to a custom function for filtering samples in the rollout buffer. |
| `--input-key` | Key for prompt content in dataset (default: "prompt"). |
| `--label-key` | Key for ground truth label in dataset. |
| `--apply-chat-template` | Applies the tokenizer's chat template to the input. |

Sources: [slime/data/queue_data_source.py:49-143](), [tests/test_rollout_straw_transport.py:136-176]()

---

## Dynamic Sampling Filtering

### Purpose and Logic

Dynamic sampling filters allow the system to discard entire groups of samples during the rollout phase based on specific criteria (e.g., reward variance). This ensures only high-quality or diverse sample groups reach the buffer. The `AsyncRolloutWorker` honors `dynamic-sampling-filter-path`, ensuring that rejected groups do not count towards `rollout_batch_size` and are replaced from the warm queue.

**Interface**: `def filter_function(args, samples: list[Sample], **kwargs) -> DynamicFilterOutput` [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-15]().

**Example: Non-zero Reward Standard Deviation**
This filter ensures that a group of samples has diverse rewards, which is often required for algorithms like GRPO to compute relative advantages correctly.

```python
def check_reward_nonzero_std(args, samples: list[Sample], **kwargs):
    rewards = [sample.get_reward_value(args) for sample in samples]
    keep = torch.tensor(rewards, dtype=torch.float64).std() > 1e-6
    return DynamicFilterOutput(
        keep=keep,
        reason=None if keep else f"zero_std_{round(rewards[0], 1)}",
    )
```
[slime/rollout/filter_hub/dynamic_sampling_filters.py:9-17]()

The `DynamicFilterOutput` dataclass also supports a `keep_when_insufficient` flag [slime/rollout/filter_hub/base_types.py:6-11](). If set to `True`, the system will retain a rejected group if dropping it would cause the rollout batch to fall below the target size, avoiding an expensive additional sampling round [slime/rollout/filter_hub/base_types.py:14-24](). This is used by `check_reward_nonzero_std_with_fallback` to prefer non-zero-std groups without triggering another sampling round [slime/rollout/filter_hub/dynamic_sampling_filters.py:20-25]().

Sources: [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-25](), [slime/rollout/filter_hub/base_types.py:6-24]()

---

## Buffer Filtering

### Purpose and Workflow

The buffer filter determines which samples from the rollout buffer are selected for the next training iteration. It is implemented within `RolloutDataSourceWithBuffer`. If no custom path is provided via `--buffer-filter-path`, the system defaults to standard pop strategies.

**Configuration**:
- **Argument**: `--buffer-filter-path`

**Use Cases**:
- Removing low-quality samples before training.
- Implementing priority-based sample selection.
- Balancing sample distributions across different task types.

Sources: [slime/data/queue_data_source.py:1-46]()

---

## Rollout Post-Processing Hooks

SLIME provides multiple hooks to process data after generation but before training.

### Rollout Sample Hooks
- **Argument**: `--rollout-sample-hook-path`
- **Purpose**: Apply a sequence of hooks to every individual `Sample` leaf. These hooks can modify the sample or replace it entirely [slime/rollout/sample_hooks.py:37-50]().
- **Implementation**: The `apply_rollout_sample_hooks` function recursively traverses lists to find `Sample` objects and applies the loaded functions [slime/rollout/sample_hooks.py:52-64](). The `_accepted_kwargs` helper ensures that only arguments present in the hook's signature are passed [slime/rollout/sample_hooks.py:30-34]().
- **Context Management**: The `rollout_context` context manager [slime/rollout/sample_hooks.py:21-28]() ensures that concurrent worker requests maintain independent hook contexts, as demonstrated in `test_concurrent_groups_keep_their_own_rollout_hook_context` [tests/test_rollout_sample_hooks.py:58-70]().

### Dynamic Filter Metric Gathering
The system includes a `MetricGatherer` to track why samples are being dropped by dynamic filters, reporting these as `rollout/dynamic_filter/drop_{reason}` metrics [slime/rollout/filter_hub/base_types.py:40-53]().

Sources: [slime/rollout/sample_hooks.py:21-64](), [slime/rollout/filter_hub/base_types.py:40-53](), [tests/test_rollout_sample_hooks.py:58-70](), [slime/rollout/sample_hooks.py:30-34]()

---

## Samples to Train Data Conversion

The conversion step transforms high-level `Sample` objects into the low-level dictionary format required by the training backend (e.g., Megatron). This process is critical for handling complex data structures like multimodal inputs or agentic trajectories.

**Configuration**:
- **Argument**: `--custom-convert-samples-to-train-data-path` [slime/data/batch_builder.py:43-46]()

**Scheduling and Packing**:
The converted data is managed by `BatchBuilder` [slime/data/batch_builder.py:31-143]() which schedules items into micro-batches. SLIME uses a strategy where samples are grouped to ensure loss aggregation averages within the rollout correctly. In agentic scenarios, sibling samples (split from one rollout) must be treated as a single unit during training.

**Expected Return Type**:
A dictionary containing lists of tensors or arrays for keys such as `tokens`, `loss_mask`, `rewards`, `log_probs`, and `advantages`. The `SampleCodec` [slime/data/codec.py:30-37]() is responsible for publishing these `Sample` objects and their associated tensors to the underlying `straw` store [slime/data/transport.py:70-108](), handling serialization of various data types including `torch.Tensor` and `numpy.ndarray` [tests/test_queue_sample_codec.py:92-106](), [tests/test_queue_sample_codec.py:123-136](). It also manages lazy loading of large tensors like `rollout_routed_experts` or `rollout_topk_token_ids` to optimize memory usage [tests/test_queue_sample_codec.py:54-89](), [tests/test_queue_sample_codec.py:139-165]().

Sources: [slime/data/batch_builder.py:31-143](), [slime/data/codec.py:30-107](), [slime/data/transport.py:70-108]()

---

## Summary Table of Custom Hooks

| Hook | Argument | Purpose |
| :--- | :--- | :--- |
| **Data Source** | `--data-source-path` | Override the data source for rollout prompts [tests/test_rollout_straw_transport.py:165-165](). |
| **Dynamic Filter** | `--dynamic-sampling-filter-path` | Filter sample groups during rollout (e.g., for diversity) [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-17](). |
| **Buffer Filter** | `--buffer-filter-path` | Select samples from the rollout buffer for training [slime/data/queue_data_source.py:1-46](). |
| **Data Postprocess** | `--rollout-data-postprocess-path` | Post-process data after log prob computation. |
| **Sample Hook** | `--rollout-sample-hook-path` | Per-sample modification logic [slime/rollout/sample_hooks.py:37-50](). |
| **Train Conversion** | `--custom-convert-samples-to-train-data-path` | Override the conversion of samples to training data format [slime/data/batch_builder.py:43-46](). |

Sources: [slime/rollout/sample_hooks.py:37-50](), [slime/data/batch_builder.py:43-46](), [slime/data/queue_data_source.py:1-46](), [slime/rollout/filter_hub/dynamic_sampling_filters.py:9-17](), [tests/test_rollout_straw_transport.py:165-165]()

---

# Page: Megatron Training Hooks

# Megatron Training Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/initialize.py](slime/backends/megatron_utils/initialize.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



This page documents SLIME's Megatron training hook system, which allows users to inject custom logic at critical points in the training pipeline. These hooks enable customization of initialization, pre-computation steps, and per-step training behavior without modifying the core training loop.

**Scope:** This page covers the primary Megatron training hooks: initialization via `init(args)` [slime/backends/megatron_utils/initialize.py:60-114](), before log-probability computation via `get_responses` [slime/backends/megatron_utils/loss.py:103-170]() and log-prob capture mechanisms [slime/backends/megatron_utils/loss.py:55-88](), before training steps [slime/backends/megatron_utils/data.py:152-164](), custom loss functions [slime/utils/ppo_utils.py:11-35](), and custom PG loss reducer functions.

---

## Overview of Training Hooks

The Megatron backend provides multiple hook points that allow custom code execution at different stages of the training pipeline. These are configured via command-line arguments and loaded dynamically using utility functions like `load_function` [slime/backends/megatron_utils/initialize.py:108-114]().

### Megatron Hook Execution Lifecycle
The following diagram illustrates where the hooks are triggered within the training actor and initialization modules, bridging natural language concepts to concrete code functions.

Title: "Megatron Hook Execution Lifecycle"
```mermaid
graph TB
    Init["init"]
    CustomInit["custom_megatron_init_path"]
    ForwardOnly["forward_only"]
    BeforeLogProb["custom_megatron_before_log_prob_hook_path"]
    Train["train"]
    BeforeTrainStep["custom_megatron_before_train_step_hook_path"]
    CustomLoss["custom_loss_function_path"]
    CustomReducer["custom_pg_loss_reducer_function_path"]
    
    Init --> CustomInit
    CustomInit --> ForwardOnly
    ForwardOnly --> BeforeLogProb
    BeforeLogProb --> Train
    Train --> BeforeTrainStep
    BeforeTrainStep --> CustomLoss
    CustomLoss --> CustomReducer
```
Sources: [slime/backends/megatron_utils/initialize.py:108-114](), [slime/utils/misc.py:13-13]()

---

## Megatron Initialization Hook

The `custom-megatron-init-path` allows users to execute arbitrary logic immediately after the Megatron environment, model, and optimizer have been initialized.

### Execution Context
The hook is executed within the initialization routine `init(args)` [slime/backends/megatron_utils/initialize.py:60-114](). It runs after the setup of Megatron-LM distributed groups via `_initialize_distributed(args)` [slime/backends/megatron_utils/initialize.py:37-57]() and random seed configuration via `_set_random_seed` [slime/backends/megatron_utils/initialize.py:18-35]().

This is useful for:
- Injecting custom model wrappers or observers.
- Modifying optimizer state or learning rate schedules.
- Handling specific role-based model logic.

### Configuration
The path is provided via the `--custom-megatron-init-path` argument [slime/backends/megatron_utils/initialize.py:108-113](). The `load_function` utility is used to dynamically load the custom initialization function [slime/backends/megatron_utils/initialize.py:109-112]().

### Function Signature
```python
def custom_init_hook(args: Namespace):
    """
    Args:
        args: The global configuration namespace.
    """
```
Sources: [slime/backends/megatron_utils/initialize.py:37-114]()

---

## Before Log-Probability Hook

The `custom-megatron-before-log-prob-hook-path` is triggered during forward evaluation passes. This hook is typically used to prepare auxiliary data or adjust model states before computing policy log-probabilities or value function predictions.

### Implementation Details
In RL workflows, the system recomputes log-probabilities for rollout data. Functions like `get_responses` are used to align logits and tokens after this stage, handling complex Context Parallel (CP) slicing [slime/backends/megatron_utils/loss.py:103-170]().

The system also supports capturing log-probs during the training forward pass to avoid redundant computation via `enable_log_prob_capture` [slime/backends/megatron_utils/loss.py:55-59]() and `_maybe_capture_log_probs` [slime/backends/megatron_utils/loss.py:69-88](). Captured log-probs can later be drained via `drain_captured_log_probs` [slime/backends/megatron_utils/loss.py:61-66]().

### Forward-Only Hook Data Flow
This diagram bridges the natural language concept of "Log Prob Calculation" to the specific code entities involved.

Title: "Forward-Only Pass Hook Flow"
```mermaid
sequenceDiagram
    participant A as "MegatronTrainRayActor"
    participant H as "CustomHook"
    participant LF as "get_responses"
    participant CP as "enable_log_prob_capture"

    A->>CP: "enable_log_prob_capture"
    A->>H: "custom_megatron_before_log_prob_hook_path"
    Note over H: "Setup buffers or<br/>modify batch data"
    H-->>A: "Return"
    A->>LF: "get_responses"
    LF-->>A: "Return Tensors"
```
Sources: [slime/backends/megatron_utils/loss.py:55-170]()

---

## Before Training Step Hook

The `custom-megatron-before-train-step-hook-path` is executed at the start of each training iteration.

### Key Capabilities
- **Dynamic Parameter Adjustment**: Modify learning rates or optimizer states per-step using the provided configuration and model context.
- **Buffer Updates**: Update moving averages or global statistics used in custom loss functions.
- **Data Preprocessing**: Perform last-minute adjustments to the training batch before it is consumed by data iterators [slime/backends/megatron_utils/data.py:152-164]().

### Execution Flow
The hook is loaded dynamically and executed immediately before the forward-backward pass of the training step.

### Configuration
Configured via the `--custom-megatron-before-train-step-hook-path` argument.

Sources: [slime/backends/megatron_utils/data.py:152-164]()

---

## Custom Loss and Reducer Functions

Beyond hooks, SLIME allows deep customization of the loss calculation and gradient reduction logic via specialized function paths.

### Custom Loss Function (`--custom-loss-function-path`)
This argument specifies a path to a function that replaces the default RL loss computation. It is loaded using dynamic loading utilities [slime/utils/misc.py:13-13]().

Available internal implementations that can be referenced or replaced include:
- `get_pg_loss_type`: Resolves the policy gradient objective type [slime/utils/ppo_utils.py:11-22]().
- `importance_weights`: Computes token-wise importance sampling weights (TIS/MIS) [slime/utils/ppo_utils.py:25-35]().
- `calculate_topk_log_probs`: Full-vocab-normalized log-probs at arbitrary token ids under vocab parallelism [slime/utils/ppo_utils.py:114-134]().

### Context Parallelism (CP) Awareness
When Context Parallelism is active, reducers must handle sliced sequences. Sliced log-probabilities and token offsets are managed via CP utility functions [slime/backends/megatron_utils/cp_utils.py]() (referenced in [slime/backends/megatron_utils/loss.py:33-38]()).

Sources: [slime/utils/ppo_utils.py:11-134](), [slime/backends/megatron_utils/loss.py:33-38]()

---

## Technical Reference: Hook Integration

### Argument Mapping
The following table maps the CLI arguments to their intended roles:

| CLI Argument | Execution Site | Purpose |
|--------------|----------------|---------|
| `--custom-megatron-init-path` | `init(args)` [slime/backends/megatron_utils/initialize.py:60-114]() | Post-initialization model/optimizer modification. |
| `--custom-megatron-before-log-prob-hook-path` | Forward Pass [slime/backends/megatron_utils/loss.py:103-170]() | Data preparation before log-prob forward pass. |
| `--custom-megatron-before-train-step-hook-path` | Training Iteration | Per-step state updates or profiling. |
| `--custom-loss-function-path` | Loss computation | Overriding default RL loss logic. |
| `--custom-pg-loss-reducer-function-path` | Gradient Reduction | Custom batch-wide loss/gradient normalization. |

### Hook System Architecture
This diagram maps the high-level hook system to the class and function entities that manage them.

Title: "Megatron Hook System Architecture"
```mermaid
classDiagram
    class InitializeModule {
        +init(args)
    }
    class MegatronLossUtils {
        +get_responses()
        +calculate_topk_log_probs()
    }
    class HookLoader {
        +load_function(path)
    }

    InitializeModule ..> HookLoader : "custom_megatron_init_path"
    MegatronLossUtils ..> HookLoader : "custom_loss_and_reducer"
```
Sources: [slime/backends/megatron_utils/initialize.py:60-114](), [slime/backends/megatron_utils/loss.py:103-170](), [slime/utils/misc.py:13-13]()

---

# Page: Internal APIs and Utilities

# Internal APIs and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slime/utils/distributed_utils.py](slime/utils/distributed_utils.py)
- [slime/utils/external_utils/command_utils.py](slime/utils/external_utils/command_utils.py)
- [slime/utils/http_utils.py](slime/utils/http_utils.py)

</details>



This page documents the internal utility modules and APIs that support slime's core functionality. These utilities provide HTTP communication with SGLang engines, distributed process management, specialized distributed operations like whitening, and the `ReloadableProcessGroup` for memory-aware NCCL group management.

## HTTP Utilities

### Port Management and Host Resolution

The `http_utils` module provides foundational network utilities for the distributed system `[slime/utils/http_utils.py:17-106]()`.

**Port Allocation:**
- `find_available_port(base_port)`: Searches for an available port using a random offset and collision avoidance `[slime/utils/http_utils.py:16-25]()`.
- `is_port_available(port)`: Tests port availability by attempting to bind with `SO_REUSEADDR` `[slime/utils/http_utils.py:27-39]()`.

**Host Information Resolution:**
The `get_host_info()` function resolves the local hostname and IP address using a multi-strategy approach `[slime/utils/http_utils.py:41-104]()`:

1. **Environment Override**: Checks the `SLIME_HOST_IP` environment variable `[slime/utils/http_utils.py:44-45]()`.
2. **UDP Connect Probe**: Uses the system routing table to determine the LAN IP (preferred). It attempts to connect to `8.8.8.8` (IPv4) or a Google DNS IPv6 address `[slime/utils/http_utils.py:58-66, 94, 101]()`.
3. **Hostname Resolution**: Fallback for offline clusters with `/etc/hosts` configuration via `socket.getaddrinfo` `[slime/utils/http_utils.py:70-81]()`.
4. **Loopback Fallback**: Returns `127.0.0.1` (IPv4) or `::1` (IPv6) if all else fails `[slime/utils/http_utils.py:87-104]()`.

IPv6 support is controlled by the `SLIME_PREFER_IPV6` environment variable, and the `_wrap_ipv6` utility ensures addresses are bracketed correctly for URI construction `[slime/utils/http_utils.py:85, 107-113]`.

Sources: `[slime/utils/http_utils.py:16-113]()`

### HTTP Client Architecture

The system uses a centralized HTTP client initialization logic to manage connections to SGLang engines.

Title: "HTTP Client Request Flow"
```mermaid
graph TB
    subgraph "init_http_client"
        INIT["init_http_client"]
        CALC_CONC["Calculate client_concurrency<br/>sglang_server_concurrency * rollout_num_engines"]
        CREATE_CLIENT["Create httpx.AsyncClient<br/>trust_env=False"]
    end

    subgraph "Request Dispatch"
        POST_CALL["_post(client, url, payload)"]
        RETRY_LOOP["while retry_count < max_retries"]
        SEND["client.post(url, json=payload)"]
        SUCCESS["json.loads(content)"]
        FAIL["asyncio.sleep(1) & retry"]
    end

    INIT --> CALC_CONC
    CALC_CONC --> CREATE_CLIENT
    CREATE_CLIENT --> POST_CALL
    POST_CALL --> RETRY_LOOP
    RETRY_LOOP --> SEND
    SEND -->|Status200| SUCCESS
    SEND -->|Error| FAIL
    FAIL --> RETRY_LOOP
```
Sources: `[slime/utils/http_utils.py:130-197]()`

The client initialization configures an `httpx.AsyncClient` with concurrency bounds derived from SGLang server and rollout configurations `[slime/utils/http_utils.py:130-132]()`. The `_post` function executes asynchronous HTTP POST operations featuring explicit retry mechanics and exponential backoff `[slime/utils/http_utils.py:189-197]()`.

A custom `_ShardedHTTPTransport` is used to reduce `asyncio` CPU stalls by splitting the connection budget across multiple pools, each with a maximum of 128 connections `[slime/utils/http_utils.py:148-177]()`. This allows each pool to retain its entire connection budget as idle keep-alive connections, improving performance by avoiding frequent socket closing and reopening `[slime/utils/http_utils.py:155-158]()`.

Sources: `[slime/utils/http_utils.py:130-132]()`, `[slime/utils/http_utils.py:148-177]()`, `[slime/utils/http_utils.py:189-197]()`

### External Engine Discovery and Routing

Slime supports connecting to pre-launched external SGLang engines via the `external.py` utility module.

- **Discovery**: `discover_external_engines` queries the `/server_info` endpoint of provided addresses to infer topology, worker types (prefill/decode/encoder), and GPU counts.
- **Normalization**: `normalize_external_engine_addr` ensures addresses are valid HTTP URLs, handling IPv6 brackets automatically.
- **External Server Mapping**: The `ExternalRolloutServer` dataclass wraps external engines to present a unified interface to the `RolloutManager`, though features like fault tolerance are disabled for external fleets.

The `SGLangEngine` class handles the initialization of SGLang servers, either by launching a new process or connecting to an external one `[slime/backends/sglang_utils/sglang_engine.py:88-176]()`. It formats IPv6 addresses correctly `[slime/backends/sglang_utils/sglang_engine.py:120-129]()` and registers the worker with the SGLang router if configured `[slime/backends/sglang_utils/sglang_engine.py:177-187]()`.

Sources: `[slime/backends/sglang_utils/sglang_engine.py:88-187]()`

## Distributed Utilities

### Process Group Initialization and Whitening

Slime provides custom wrappers for initializing process groups to allow multiple main groups and handle specific backend options across PyTorch versions `[slime/utils/distributed_utils.py:55-108]()`.

- **`init_process_group`**: A wrapper around `_new_process_group_helper` that handles the renaming of `pg_options` to `backend_options` in PyTorch 2.6+ `[slime/utils/distributed_utils.py:91-104]()`.
- **Gloo Groups**: `init_gloo_group` and `get_gloo_group` provide a standard way to initialize CPU-based communication groups `[slime/utils/distributed_utils.py:20-38]()`.

### Distributed Masked Whitening

The `distributed_masked_whiten` function performs whitening on a tensor using global statistics aggregated across all participating GPUs in a process group `[slime/utils/distributed_utils.py:111-171]()`.

**Data Flow:**
1. **Local Stats**: Calculates `local_sum`, `local_sum_sq`, and `local_mask_sum` `[slime/utils/distributed_utils.py:137-139]()`.
2. **Aggregation**: Performs `dist.all_reduce` on these statistics across the process group `[slime/utils/distributed_utils.py:148]()`.
3. **Global Calculation**: Computes global mean and variance from aggregated totals `[slime/utils/distributed_utils.py:151-158]()`.
4. **Bessel's Correction**: Applies correction for unbiased variance estimate if `global_mask_sum >= 2` `[slime/utils/distributed_utils.py:161-163]()`.
5. **Normalization**: Whitens local data using `torch.rsqrt(global_var + epsilon)` `[slime/utils/distributed_utils.py:166]()`.

Sources: `[slime/utils/distributed_utils.py:20-171]()`

## ReloadableProcessGroup

The `ReloadableProcessGroup` is a critical utility for memory-aware distributed training. It allows the system to destroy and recreate NCCL process groups to reclaim memory when the GPU is under high pressure `[slime/utils/reloadable_process_group.py:186-213]()`.

### Implementation and Monkey Patching

The utility uses monkey patching to intercept standard `torch.distributed` calls `[slime/utils/reloadable_process_group.py:145-210]()`.

- **Interception**: `monkey_patch_torch_dist` replaces `dist.new_group` with a version that returns a `ReloadableProcessGroup` instance `[slime/utils/reloadable_process_group.py:157-193]()`.
- **Communication Wrapping**: Standard communication functions (e.g., `all_gather_into_tensor`, `barrier`) are wrapped with memory checks via `get_new_comm_function` `[slime/utils/reloadable_process_group.py:129-142, 197-204]()`.
- **Registration**: `register_default_process_group` caches the WORLD group state (backend, store, rank, world_size) so it can be rebuilt with a fresh `PrefixStore` namespace to avoid stale rendezvous keys `[slime/utils/reloadable_process_group.py:33-59, 68]()`.

### Group Lifecycle

Title: "Reloadable Process Group Lifecycle"
```mermaid
graph TD
    subgraph "Initialization"
        MP["monkey_patch_torch_dist"] --> NG["dist.new_group"]
        NG --> RPG_INIT["ReloadableProcessGroup"]
        RPG_INIT --> REG["default_process_group_states"]
    end

    subgraph "High Memory Pressure"
        COMM["dist.all_reduce"] --> WRAP["get_new_comm_function"]
        WRAP -->|Memory Trigger| DESTROY["_destroy_default_accelerator_process_group"]
        DESTROY -->|Reclaim| NCCL_MEM["NCCL Internal Buffers Freed"]
        DESTROY --> GLOO_TEMP["Initialize Temporary Gloo WORLD"]
    end

    subgraph "Recovery"
        RELOAD["_reload_default_process_group"] -->|Recreate| NEW_NCCL["_new_default_process_group"]
        NEW_NCCL --> COMM_EXEC["Execute Communication"]
    end
```
Sources: `[slime/utils/reloadable_process_group.py:33-204]()`

Sources: `[slime/utils/reloadable_process_group.py:33-204]()`

## Weight Update Mechanisms

Slime provides several mechanisms for updating weights in rollout engines, catering to different deployment scenarios.

### `UpdateWeightFromTensor` (Colocated Mode)

This class handles weight updates for colocated rollout engines, where the engines share the same node as the training process `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52-58]()`.

**Process:**
1. **Flattening**: Model weights are flattened into a single `torch.Tensor` and metadata is extracted `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-49]()`. This avoids race conditions by not reusing the IPC-facing flattened tensor immediately `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:40-44]()`.
2. **Serialization**: The flattened tensor and metadata are serialized for Ray IPC `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:56]()`.
3. **Gathering**: For colocated engines, a Gloo group is used to gather the serialized data from multiple ranks (if `rollout_num_gpus_per_engine` > 1) `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:160-163]()`.
4. **Ray IPC**: The gathered data is sent via Ray IPC to the SGLang engine actors `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:56]()`.

The `connect_rollout_engines` method distinguishes between colocated and distributed engines and sets up the appropriate communication channels `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:97-163]()`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-163]()`

### `UpdateWeightFromDistributed` (Distributed Mode)

This class manages weight updates for distributed rollout engines, typically across different nodes `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-29]()`.

**Process:**
1. **PP Source Rank**: Only the Pipeline Parallel (PP) source rank (DP=TP=0) initiates the weight transfer `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:77-79]()`.
2. **Pause/Flush**: Rollout engines are paused, and caches are optionally flushed based on `flush_cache_interval` `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:113-121]()`.
3. **NCCL Groups**: Dedicated NCCL process groups (`slime-pp_{pp_rank}`) are created for each PP rank to broadcast weights `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:82-94]()`.
4. **Chunked Transfer**: Weights are transferred in chunks, distinguishing between non-expert (TP) and expert (EP) parameters `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:145-155]()`.
5. **Post-processing**: For quantized models (e.g., `compressed-tensors`), pre- and post-processing steps are applied `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:123-128, 136-141]()`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-155]()`

### `UpdateWeightFromDiskDelta` (Disk-based Delta Sync)

This mechanism uses a shared filesystem to synchronize weight deltas, optimizing for scenarios where full weight transfers are costly `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:32-38]()`.

**Process:**
1. **Baseline Capture**: On the first call, a baseline snapshot of the model weights is captured from the `hf_checkpoint` `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:87-128]()`.
2. **Delta Encoding**: Subsequent calls compute the difference (delta) between the current weights and the baseline snapshot `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:130-131]()`.
3. **Publishing**: The deltas are written as canonical HF checkpoint directories to a shared `delta_dir` `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:132-133]()`.
4. **Engine Reload**: Rollout engines are instructed to pull and apply these deltas, effectively reloading the patched local checkpoint `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:36-38]()`.
5. **Post-write Hook**: An optional `_post_write_hook` can be configured to handle specific filesystem behaviors, such as uploading files to an object store for cross-host consistency `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:60-64]()`.

Sources: `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:32-133]()`

## Model Support Utilities

Slime includes specialized layer implementations for novel architectures that bridge the gap between HuggingFace and Megatron.

- **Qwen3Next / Qwen3.5 GatedDeltaNet**: Specialized linear attention layers with varlen support and custom convolution kernels (`ShortConvolution`). These models use the `fla` or `flashqla` backends for gated delta rule computation `[slime_plugins/models/qwen3_next.py:27-180]()`, `[slime_plugins/models/qwen3_5.py:31-153]()`.
- **DeepGEMM Alignment**: For GLM5 DSA models, slime provides `_SGLangIndexerHeadWeights` and FP8 aligned absorb weight utilities (`_get_fp8_aligned_absorb_weight`) to ensure numerical consistency between training and rollout. The `_SGLangIndexerHeadWeights` function handles the specific FP8 alignment for indexer head weights, ensuring BF16 input and weight types for SGLang indexer head-gate alignment `[slime_plugins/models/glm5/glm5.py:85-102]()`. The `_get_fp8_aligned_absorb_weight` function manages a cache for aligned weights and handles different FP8 quantization schemes (e.g., UE8M0 for Blackwell vs. FP32 block scales for Hopper) to maintain bit-match between training and rollout `[slime_plugins/models/glm5/glm5.py:105-162]()`.

Sources: `[slime_plugins/models/qwen3_next.py:27-180]()`, `[slime_plugins/models/qwen3_5.py:31-153]()`, `[slime_plugins/models/glm5/glm5.py:85-162]()`

## Execution Utilities

The argument system and Ray utilities facilitate distributed deployment and model configuration.

- **Argument Parsing**: `add_sglang_arguments` handles the prefixing of SGLang-specific CLI arguments to avoid collisions with Megatron arguments `[slime/backends/sglang_utils/arguments.py:41-144]()`.
- **Ray Environment**: `add_default_ray_env_vars` injects critical environment variables like `RAY_USE_UVLOOP=0` and `SGLANG_JIT_KERNEL_EXTRA_PATH` to ensure stable execution and kernel availability.
- **Command Execution**: The `command_utils.py` module provides utilities for executing shell commands, converting checkpoints, downloading datasets, and managing Ray jobs `[slime/utils/external_utils/command_utils.py:14-17]()`. The `execute_train` function orchestrates the setup and submission of Ray jobs, including environment variable configuration and cleanup of previous processes `[slime/utils/external_utils/command_utils.py:94-176]()`.

Sources: `[slime/backends/sglang_utils/arguments.py:41-144]()`, `[slime/ray/utils.py]()`, `[slime/utils/external_utils/command_utils.py:14-17]()`, `[slime/utils/external_utils/command_utils.py:94-176]()`

## Data Parallel Scheduling Utilities

The `dp_schedule` module provides pure-Python logic for efficiently grouping samples into micro-batches and distributing them across Data Parallel (DP) ranks `[slime/utils/dp_schedule.py:1-38]`. This is crucial for balancing workload and ensuring consistent `num_microbatches` across ranks, which is required for pipeline parallelism synchronization `[slime/utils/dp_schedule.py:26-27]()`.

**Scheduling Strategy:**
The core strategy is "pack first, distribute second" `[slime/utils/dp_schedule.py:9-13]()`:
1. **Rollout Grouping**: Samples are grouped by `rollout_id` and then split into steps of `global_batch_size` rollouts `[slime/utils/dp_schedule.py:10-13, 127-133]()`.
2. **Micro-batch Packing**: For each step, samples are packed into `K` micro-batches using either a first-fit algorithm for dynamic batching or fixed-size chunking for static batching `[slime/utils/dp_schedule.py:14-16, 63-79]()`.
3. **Micro-batch Alignment**: `K` is adjusted to be a multiple of `dp_size * (mb_group if vpp>1 else 1)` to ensure even distribution `[slime/utils/dp_schedule.py:17-19, 123-126]()`.
4. **Distributed Assignment**: The `K` micro-batches are distributed across `dp_size` ranks, with `K / dp_size` micro-batches per rank, using either a strided round-robin or a Karmarkar-Karp algorithm based on estimated micro-batch FLOPs `[slime/utils/dp_schedule.py:20-23, 150-152]()`.

**Key Functions:**
- `build_dp_schedule`: The main entry point for computing the per-rank DP partition and micro-batch schedule `[slime/utils/dp_schedule.py:82-111]()`.
- `_pack_step_into_mbs`: Groups a step's samples into micro-batches, supporting dynamic batching with `first_fit_pack` or static batching `[slime/utils/dp_schedule.py:63-79]()`.
- `get_seqlen_balanced_partitions`: Utilizes the Karmarkar-Karp algorithm to balance sequence lengths (or FLOPs) across partitions `[slime/utils/seqlen_balancing.py:125-140]()`.

Sources: `[slime/utils/dp_schedule.py:1-209]()`, `[slime/utils/seqlen_balancing.py:125-140]()`

## FLOPs Calculation Utilities

The `flops_utils.py` module provides functions to calculate the floating-point operations (FLOPs) for various components of a transformer model, which is useful for performance analysis and optimization `[slime/utils/flops_utils.py:1-131]()`.

**Key Functions:**
- `calculate_lm_head_flops`: Computes FLOPs for the language model head `[slime/utils/flops_utils.py:1-2]()`.
- `calculate_qkv_projection_flops`: Calculates FLOPs for QKV projections, considering Multi-Latent Attention (MLA) and LoRA ranks `[slime/utils/flops_utils.py:9-35]()`.
- `calculate_attention_flops`: Determines FLOPs for the attention mechanism (QK^T and A*V), also accounting for MLA `[slime/utils/flops_utils.py:38-50]()`.
- `calculate_output_flops`: Computes FLOPs for the output projection `[slime/utils/flops_utils.py:53-54]()`.
- `calculate_mlp_flops`: Calculates FLOPs for the Multi-Layer Perceptron (MLP) `[slime/utils/flops_utils.py:57-58]()`.
- `calculate_layer_flops`: Aggregates FLOPs for a single transformer layer `[slime/utils/flops_utils.py:61-67]()`.
- `calculate_fwd_flops`: Calculates total forward pass FLOPs for a given sequence length, considering dense and MoE layers `[slime/utils/flops_utils.py:70-131]()`. This function handles different MoE configurations, including shared experts and `moe_layer_freq` `[slime/utils/flops_utils.py:86-101]()`.

Sources: `[slime/utils/flops_utils.py:1-131]()`

## Tensor Backup Utility

The `TensorBackuper` class provides a mechanism to backup and restore model parameters to and from CPU memory `[slime/utils/tensor_backper.py:11-38]()`. This is particularly useful for implementing techniques like parameter averaging or for saving/loading specific states during training.

**Key Features:**
- **Source Getter**: Initializes with a `source_getter` callable that returns an iterable of `(name, torch.Tensor)` pairs, typically representing model parameters `[slime/utils/tensor_backper.py:12-13]()`.
- **Backup**: The `backup(tag)` method creates a CPU-pinned memory copy of the current parameters under a given tag `[slime/utils/tensor_backper.py:24-30]()`. It only allocates memory for a parameter if it hasn't been backed up before `[slime/utils/tensor_backper.py:27-28]()`.
- **Restore**: The `restore(tag)` method copies the backed-up parameters from CPU back to their original device `[slime/utils/tensor_backper.py:33-37]()`.
- **No Grad**: All backup and restore operations are performed within `torch.no_grad()` context to avoid impacting the computation graph `[slime/utils/tensor_backper.py:24, 33]()`.
- **Asynchronous Copy**: Uses `non_blocking=True` for copies and `accelerator.synchronize()` to ensure all copies are complete `[slime/utils/tensor_backper.py:29-30, 38]()`.

Sources: `[slime/utils/tensor_backper.py:11-38]()`

## System Integration Map

Title: "Internal Utilities and Distributed Logic Mapping"
```mermaid
graph LR
    subgraph "NetworkAndHTTPUtilities"
        HTTP_CLIENT["_http_client"] --- HTTP_UTILS_FILE["slime/utils/http_utils.py"]
        PORT_FINDER["find_available_port"] --- HTTP_UTILS_FILE
        GET_HOST["get_host_info"] --- HTTP_UTILS_FILE
        EXT_DISCOVERY["discover_external_engines"] --- EXT_UTILS_FILE["slime/backends/sglang_utils/external.py"]
        SGLANG_ENGINE["SGLangEngine"] --- SGLang_ENGINE_FILE["slime/backends/sglang_utils/sglang_engine.py"]
    end

    subgraph "DistributedOperations"
        INIT_PG["init_process_group"] --- DIST_UTILS_FILE["slime/utils/distributed_utils.py"]
        WHITEN["distributed_masked_whiten"] --- DIST_UTILS_FILE
        GLOO["init_gloo_group"] --- DIST_UTILS_FILE
        RPG["ReloadableProcessGroup"] --- RPG_FILE["slime/utils/reloadable_process_group.py"]
        REGISTER_PG["register_default_process_group"] --- RPG_FILE
    end

    subgraph "WeightUpdateMechanisms"
        UPDATE_FROM_TENSOR["UpdateWeightFromTensor"] --- UWT_TENSOR_FILE["slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py"]
        UPDATE_FROM_DIST["UpdateWeightFromDistributed"] --- UWT_DIST_FILE["slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py"]
        UPDATE_FROM_DISK_DELTA["UpdateWeightFromDiskDelta"] --- UWT_DISK_DELTA_FILE["slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py"]
    end

    subgraph "DataParallelScheduling"
        BUILD_DP_SCHEDULE["build_dp_schedule"] --- DP_SCHEDULE_FILE["slime/utils/dp_schedule.py"]
        KARMARKAR_KARP["karmarkar_karp"] --- SEQLEN_BALANCING_FILE["slime/utils/seqlen_balancing.py"]
        FIRST_FIT_PACK["first_fit_pack"] --- SEQLEN_BALANCING_FILE
    end

    subgraph "FLOPsCalculation"
        CALC_FWD_FLOPS["calculate_fwd_flops"] --- FLOPS_UTILS_FILE["slime/utils/flops_utils.py"]
    end

    subgraph "TensorManagement"
        TENSOR_BACKUPER["TensorBackuper"] --- TENSOR_BACKUPER_FILE["slime/utils/tensor_backper.py"]
    end
```
Sources: `[slime/utils/http_utils.py:17-208]()`, `[slime/utils/distributed_utils.py:20-171]()`, `[slime/utils/reloadable_process_group.py:33-210]()`, `[slime/backends/sglang_utils/external.py]()`, `[slime/utils/dp_schedule.py:1-209]()`, `[slime/utils/seqlen_balancing.py:16-170]()`, `[slime/backends/sglang_utils/sglang_engine.py:88-187]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:31-163]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25-155]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:32-133]()`, `[slime/utils/flops_utils.py:1-131]()`, `[slime/utils/tensor_backper.py:11-38]()`

### Code Entity Space Association

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **HTTP Client** | `httpx.AsyncClient` | `[slime/utils/http_utils.py:130]()` |
| **Sharded HTTP Transport** | `_ShardedHTTPTransport` | `[slime/utils/http_utils.py:148]()` |
| **Distributed Whitening** | `distributed_masked_whiten` | `[slime/utils/distributed_utils.py:111]()` |
| **Process Group Wrapper** | `ReloadableProcessGroup` | `[slime/utils/reloadable_process_group.py:186]()` |
| **External Engine Discovery** | `discover_external_engines` | `[slime/backends/sglang_utils/external.py]()` |
| **SGLang Engine Actor** | `SGLangEngine` | `[slime/backends/sglang_utils/sglang_engine.py:88]()` |
| **Update Weights from Tensor** | `UpdateWeightFromTensor` | `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52]()` |
| **Update Weights from Distributed** | `UpdateWeightFromDistributed` | `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25]()` |
| **Update Weights from Disk Delta** | `UpdateWeightFromDiskDelta` | `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:32]()` |
| **Qwen3.5 GatedDeltaNet** | `Qwen3_5GatedDeltaNet` | `[slime_plugins/models/qwen3_5.py:31]()` |
| **Qwen3Next GatedDeltaNet** | `Qwen3NextGatedDeltaNet` | `[slime_plugins/models/qwen3_next.py:27]()` |
| **FP8 Aligned Absorb Weight** | `_get_fp8_aligned_absorb_weight` | `[slime_plugins/models/glm5/glm5.py:105]()` |
| **SGLang Arg Prefixing** | `add_sglang_arguments` | `[slime/backends/sglang_utils/arguments.py:41]()` |
| **DP Schedule Builder** | `build_dp_schedule` | `[slime/utils/dp_schedule.py:82]()` |
| **Sequence Length Balancer** | `get_seqlen_balanced_partitions` | `[slime/utils/seqlen_balancing.py:125]()` |
| **Calculate Forward FLOPs** | `calculate_fwd_flops` | `[slime/utils/flops_utils.py:70]()` |
| **Tensor Backuper** | `TensorBackuper` | `[slime/utils/tensor_backper.py:11]()` |
| **Execute Train Job** | `execute_train` | `[slime/utils/external_utils/command_utils.py:94]()` |

Sources: `[slime/utils/http_utils.py:130]()`, `[slime/utils/http_utils.py:148]()`, `[slime/utils/distributed_utils.py:111]()`, `[slime/utils/reloadable_process_group.py:186]()`, `[slime/backends/sglang_utils/external.py]()`, `[slime/backends/sglang_utils/sglang_engine.py:88]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_tensor.py:52]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_distributed.py:25]()`, `[slime/backends/megatron_utils/update_weight/update_weight_from_disk_delta.py:32]()`, `[slime_plugins/models/qwen3_5.py:31]()`, `[slime_plugins/models/qwen3_next.py:27]()`, `[slime_plugins/models/glm5/glm5.py:105]()`, `[slime/backends/sglang_utils/arguments.py:41]()`, `[slime/utils/dp_schedule.py:82]()`, `[slime/utils/seqlen_balancing.py:125]()`, `[slime/utils/flops_utils.py:70]()`, `[slime/utils/tensor_backper.py:11]()`, `[slime/utils/external_utils/command_utils.py:94]()`

---

# Page: Debugging and Profiling

# Debugging and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/developer_guide/debug.md](docs/en/developer_guide/debug.md)
- [docs/en/developer_guide/trace.md](docs/en/developer_guide/trace.md)
- [docs/zh/developer_guide/debug.md](docs/zh/developer_guide/debug.md)
- [docs/zh/developer_guide/trace.md](docs/zh/developer_guide/trace.md)
- [slime/utils/eval_config.py](slime/utils/eval_config.py)
- [tests/test_advantage_whiten_cp.py](tests/test_advantage_whiten_cp.py)
- [tests/test_block_fp8_zero_block.py](tests/test_block_fp8_zero_block.py)
- [tests/test_eval_config.py](tests/test_eval_config.py)
- [tests/test_filter_long_prompt.py](tests/test_filter_long_prompt.py)
- [tools/convert_hf_to_fp8.py](tools/convert_hf_to_fp8.py)
- [tools/fp8_cast_bf16.py](tools/fp8_cast_bf16.py)
- [tools/trace_timeline_viewer.py](tools/trace_timeline_viewer.py)

</details>



This wiki page provides full technical documentation on debugging, tracing, profiling, and troubleshooting training and inference workflows in the `slime` framework. It details logging infrastructure, execution timeline visualization, numerical stability alignment, quantization and checkpoint troubleshooting, runtime performance profiling tools, and distributed debugging techniques.

## Logging and Monitoring Infrastructure

### WandB Integration

slime provides robust metric logging via Weights & Biases (WandB), supporting online and offline execution modes. The logging infrastructure coordinates across distributed Ray actors by separating primary orchestrator logging from secondary worker logging.

**Primary Logger Initialization**
The primary orchestrator process initializes WandB via `init_wandb_primary()`, which handles authentication, config serialization, and run creation.

```mermaid
graph TB
    subgraph "Natural Language Space: Primary WandB Setup"
        A["User CLI Arguments<br/>--use-wandb"] --> B["init_wandb_primary()"]
    end

    subgraph "Code Entity Space: WandB Initialization"
        B --> C["slime/utils/wandb_utils.py:init_wandb_primary()"]
        C --> D["_compute_config_for_logging()"]
        C --> E["wandb.init()"]
        E --> F["Store wandb_run_id in args"]
    end
```
Sources: [slime/utils/wandb_utils.py:22-80]()

**Secondary Logger for Distributed Components**
Secondary Ray actors attach to the active WandB run using the shared `wandb_run_id` via `init_wandb_secondary()`.

```mermaid
graph TB
    subgraph "Natural Language Space: Secondary Worker Attach"
        A["Ray Actor Spawn<br/>(Rollout / Training Node)"] --> B["init_wandb_secondary()"]
    end

    subgraph "Code Entity Space: Secondary Setup"
        B --> C["slime/utils/wandb_utils.py:init_wandb_secondary()"]
        C --> D["Check args.wandb_run_id"]
        D --> E["wandb.init(id=wandb_run_id, resume='allow')"]
    end
```
Sources: [slime/utils/wandb_utils.py:123-165]()

**Metric Namespaces**
All metrics are grouped into structured namespaces with dedicated step counters defined in `_init_wandb_common()`:

| Namespace | Step Metric | Purpose |
|-----------|-------------|---------|
| `train/*` | `train/step` | Training loss, gradient norms, optimizer statistics |
| `rollout/*` | `rollout/step` | Generation metrics, response length, reward stats |
| `multi_turn/*` | `rollout/step` | Multi-turn agent metrics and tool success rates |
| `passrate/*` | `rollout/step` | Evaluation task pass rates |
| `eval/*` | `eval/step` | Independent evaluation harness metrics |
| `perf/*` | `rollout/step` | Execution performance and throughput telemetry |

Sources: [slime/utils/wandb_utils.py:167-176]()

---

## Execution Tracing and Visualization

slime attaches lightweight execution traces to each rollout sample, recording span-style events across generation, reward scoring, and disaggregated execution phases.

### Trace Timeline Viewer

The `tools/trace_timeline_viewer.py` utility parses rollout debug dump `.pt` files, extracts nested trace spans from `Sample` objects, and generates a self-contained HTML timeline viewer.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["RolloutDebugDumpPt"] --> B["TraceTimelineViewerCLI"]
    end

    subgraph "CodeEntitySpace"
        B --> C["tools/trace_timeline_viewer.py"]
        C --> D["Sample.trace"]
        D --> E["_normalize_trace_events()"]
        E --> F["_compute_span_depths()"]
        F --> G["InteractiveHTMLReport"]
    end
```
Sources: [docs/en/developer_guide/trace.md:19-33](), [tools/trace_timeline_viewer.py:1-220]()

### Custom Instrumentation
Developers can instrument custom routines using `slime.observability.trace_utils`:
*   **`trace_span`**: Context manager for measuring code blocks within async functions.
*   **`trace_function`**: Decorator that automatically wraps synchronous or asynchronous functions into labeled spans.
*   **PD Disaggregation Lanes**: When Prefill-Decode disaggregation is active, the viewer synthesizes distinct `[P]` (Prefill) and `[D]` (Decode) lanes based on SGLang meta attributes.

Sources: [docs/en/developer_guide/trace.md:42-113](), [slime/observability/trace_utils.py:140-199]()

---

## Precision Alignment and Debugging

### Numerical Stability Checks
1.  **First-Step KL Divergence**: At step 1, rollout `log_probs` and reference model `log_probs` must be identical (KL = 0) with small absolute values. Discrepancies usually stem from non-deterministic kernels in Transformer Engine (TE). Enforce `--attention-backend flash` to avoid numerical instability under Context Parallelism (CP).
2.  **MoE Convergence**: Mixture of Experts architectures require `--moe-permute-fusion` to ensure gradient consistency during training.

### Separate Debugging Flags
slime supports decoupling the training backend (Megatron) from the rollout backend (SGLang) to isolate bottlenecks:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DebugFlagsCLI"] --> B["--debug-rollout-only"]
        A --> C["--debug-train-only"]
        A --> D["--load-debug-rollout-data"]
    end

    subgraph "CodeEntitySpace"
        B --> E["slime/rollout/rollout_manager.py"]
        C --> F["slime/training/megatron_train.py"]
        D --> G["slime/utils/types.py:Sample"]
    end
```
*   `--debug-rollout-only`: Skips loading Megatron entirely, enabling lightweight inference debugging on fewer GPUs.
*   `--debug-train-only`: Skips SGLang initialization, testing training loops with static inputs.
*   `--save-debug-rollout-data` / `--load-debug-rollout-data`: Persists rollout tensors into `.pt` files (`Sample` structures) to fix training inputs and eliminate rollout randomness during hyperparameter tuning.
*   `--save-debug-train-data`: Captures training-side tensors (`log_probs`, `ref_log_probs`, `values`, `advantages`, `returns`, `kl`, `entropy`) across Context Parallel ranks directly to CPU memory to inspect convergence without GPU OOM.

Sources: [docs/en/developer_guide/debug.md:1-58]()

---

## Quantization and Checkpoint Troubleshooting

### INT4 and Compressed-Tensors Issues
When utilizing quantized models (e.g., `compressed-tensors` W4A16), checkpoints contain a `quantization_config.ignore` list specifying which tensors to bypass during quantization. Incorrect ignore lists lead to silent training/inference corruption:
1.  **MoE Router Weights Zeroed**: MoE router weights (`mlp.gate.weight`, shape `[num_experts, hidden_size]`) are 2D tensors but **not** Linear layer weights. If not ignored, the online quantizer packages them into integer formats (`weight_packed`, `weight_scale`) that SGLang fails to recognize during `load_weights`, resulting in all-zero gating decisions.
    *   **Fix**: Ensure `"re:.*mlp\\.gate\\..*"` is present in the ignore list.
2.  **Other non-Linear 2D weights**: Similar issues can occur with any 2D `.weight` tensor that is not a true Linear layer, such as `model.embed_tokens.weight`.
3.  **Safetensors Shard Missing & Zero-Block Fixes**: The conversion tool can occasionally produce incomplete checkpoints (`tools/convert_hf_to_fp8.py`). Block-wise FP8 quantization (`block_fp8`) clamps block maximums against zero (`1e-12`) to prevent `NaN` generation in padding blocks or unused MoE experts.
4.  **Troubleshooting commands**:
    *   Use `--check-weight-update-equal` to validate Megatron → SGLang weight synchronization.
    *   Use `--debug-rollout-only` with a small number of GPUs to quickly test generation from quantized checkpoints.

Sources: [docs/en/developer_guide/debug.md:59-98](), [docs/zh/developer_guide/debug.md:87-97](), [tools/convert_hf_to_fp8.py:41-75](), [tests/test_block_fp8_zero_block.py:39-61]()

---

## Distributed Debugging with Ray

For multi-node or multi-actor distributed debugging, Ray provides integration with `debugpy` via its distributed debugger infrastructure [docs/zh/developer_guide/debug.md:117-159]().

1. Install `debugpy`:
   ```bash
   pip install debugpy==1.8.0
   ```
2. Enable `RAY_DEBUG_POSTMORTEM=1` in your environment and runtime environment JSON when submitting jobs via `ray job submit` [docs/zh/developer_guide/debug.md:127-142]().
3. Initialize Ray prior to hitting breakpoints in your driver or training entrypoint:
   ```python
   import ray
   ray.init()
   breakpoint()
   ```
   *Note: `ray.init()` must precede `breakpoint()` because the Ray core worker needs initialization to handle distributed state inspection [docs/zh/developer_guide/debug.md:144-155]*.[docs/zh/developer_guide/debug.md:117-159]()

Sources: [docs/zh/developer_guide/debug.md:117-159]()

---

## Troubleshooting SGLang Illegal Memory Access (IMA)

During large-scale RL rollouts, SGLang occasionally encounters CUDA Illegal Memory Access (IMA) errors. Recommended mitigation steps include:
1. Setting `CUDA_LAUNCH_BLOCKING=1` to pinpoint the failing kernel execution site [docs/zh/developer_guide/debug.md:103]().
2. Toggling speculative decoding and CUDA graph execution to isolate whether padding bugs during CUDA graph replay or draft model discrepancies trigger the fault [docs/zh/developer_guide/debug.md:105-108]().
3. Disabling DeepEP extensions if active to rule out custom communication kernel mismatches [docs/zh/developer_guide/debug.md:109-112]().
4. Capturing CUDA Core Dumps for deep inspection of memory invalidation patterns [docs/zh/developer_guide/debug.md:113-116]().

Sources: [docs/zh/developer_guide/debug.md:99-116]()

---

## Profiling Tools

slime integrates with PyTorch Profiler and system memory profilers to diagnose performance bottlenecks and memory allocation patterns.

### PyTorch Profiler
The `TrainProfiler` class manages activation and step scheduling for `torch.profiler.profile`.

*   **Activation**: Enabled via `--use-pytorch-profiler`.
*   **Configuration**: Controlled by `--profile-step-start` and `--profile-step-end`.
*   **Outputs**: Traces are written to `args.tensorboard_dir` for analysis in TensorBoard.

```mermaid
graph TD
    subgraph "PyTorch Profiler Execution Flow"
        A["TrainProfiler.__init__()"] --> B{"args.use_pytorch_profiler?"}
        B -->|"Yes"| C["_create_torch_profiler()"]
        C --> D["TrainProfiler.on_init_end() starts profiler"]
        D --> E["TrainProfiler.step() advances profiler state"]
        E --> F["tensorboard_trace_handler exports gzip trace"]
    end
```
Sources: [slime/observability/profile_utils.py:14-66]()

### Memory Profiling
slime supports PyTorch memory history and Memray for memory telemetry.

*   **PyTorch Memory Profiler (`--record-memory-history` with `--memory-recorder torch`)**: Records allocation history and automatically dumps a complete memory snapshot and stack trace upon encountering an Out-Of-Memory (OOM) error.
*   **Memray Profiler (`--record-memory-history` with `--memory-recorder memray`)**: Utilizes `memray.Tracker` to track native memory allocations across execution steps.

```mermaid
graph TD
    subgraph "Memory Profiling Subsystem"
        A["--record-memory-history"] --> B{"args.memory_recorder"}
        B -->|"torch"| C["_TorchMemoryProfiler<br/>- _record_memory_history()<br/>- OOM Observer hook"]
        B -->|"memray"| D["_MemrayMemoryProfiler<br/>- memray.Tracker(native_traces=True)"]
        C --> E["Snapshot dumped to args.memory_snapshot_dir"]
        D --> E
    end
```
Sources: [slime/observability/profile_utils.py:69-160]()

---

# Page: Example Applications and Use Cases

# Example Applications and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/strands_sglang/README.md](examples/strands_sglang/README.md)
- [examples/strands_sglang/__init__.py](examples/strands_sglang/__init__.py)
- [examples/strands_sglang/generate_with_strands.py](examples/strands_sglang/generate_with_strands.py)
- [examples/strands_sglang/subprocess_interpreter.py](examples/strands_sglang/subprocess_interpreter.py)

</details>



The `slime` framework is designed to be highly extensible, supporting a wide range of RL post-training workflows beyond simple single-turn text generation. This page provides a high-level overview of the concrete example applications included in the codebase, demonstrating how the system bridges high-performance training with complex, domain-specific data generation.

### System Interaction Overview

The following diagram illustrates how the `slime` infrastructure connects high-level application logic (Natural Language Space) to the underlying execution entities (Code Entity Space).

**Bridging Application Logic to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [A1]["Multi-Turn Search Agent (Search-R1)"]
        [B1]["Math Tool Use (ReTool)"]
        [C1]["Multi-Agent System"]
        [D1]["SWE Coding Agent (coding_agent_rl)"]
        [E1]["OpenAI Agent SDK"]
        [F1]["Fully-Async Math RL"]
        [G1]["Delta Weight Sync"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        [SGL]["SGLangEngine (Rollout Server)"]
        [MGT]["MegatronTrainRayActor (Training)"]
        [AA]["AnthropicAdapter (slime.agent.adapters.AnthropicAdapter)"]
        [OA]["OpenAIAdapter (slime.agent.adapters.OpenAIAdapter)"]
        [ARW]["AsyncRolloutWorker (slime.rollout.fully_async_rollout)"]
        [DWS]["DeltaWeightSync (update_weight_mode=delta)"]
        
        subgraph "CustomLogic"
            [SR1]["search-r1/generate_with_search.py"]
            [RT]["retool/generate_with_retool.py"]
            [MA]["multi_agent/agent_system.py"]
            [CA]["coding_agent_rl/generate.py"]
        end
    end

    [A1] --> [SR1]
    [B1] --> [RT]
    [C1] --> [MA]
    [D1] --> [CA]
    [E1] --> [OA]
    [F1] --> [ARW]
    [G1] --> [DWS]

    [SR1] -.->|"Async HTTP /generate"| [SGL]
    [RT] -.->|"execute_predictions"| [SGL]
    [MA] -.->|"post(url, payload)"| [SGL]
    [CA] -.->|"adapter.app (aiohttp)"| [AA]
    [AA] -.->|"SGLang /generate"| [SGL]
    [OA] -.->|"SGLang /generate"| [SGL]
    [ARW] -.->|"generate_and_rm_group"| [SGL]
    [DWS] -.->|"update_weight_transport=disk"| [SGL]
```
Sources: [examples/README.md:1-21]()

---

## Agentic and Multi-Turn Examples

`slime` supports complex agentic workflows where the model interacts with external tools or environments across multiple turns. These examples often utilize the `slime.agent` SDK to build training trajectories from multi-turn conversation data.

*   **Coding-Agent RL**: A sophisticated end-to-end SWE RL workflow where models drive tools inside fresh sandboxes via the `claude-code` CLI [examples/README.md:7-7](). It uses `AnthropicAdapter` to serve an API that the coding agent interacts with, capturing segments for training.
*   **Fully-Async Rollout**: A high-efficiency pattern where a background `AsyncRolloutWorker` maintains a pool of in-flight generations, overlapping rollout with training to maximize GPU utilization [examples/README.md:9-9]().
*   **Search-R1**: A reproduction of Search-R1 featuring multi-turn conversation and tool-calling with local or Google search backends [examples/README.md:18-18]().
*   **Multi-Agent RL**: Workflows involving multiple interacting agents collaborating to solve problems [examples/README.md:13-13]().
*   **Tau-bench**: Training in an agentic multi-turn tool use environment [examples/README.md:20-20]().
*   **Strands-Agents**: Integration example with the Strands-Agents scaffolding framework [examples/README.md:19-19](), bridging SGLang with tools via `strands-sglang` [examples/strands_sglang/README.md:1-20]().

For details, see [Agentic and Multi-Turn Examples](#14.1).

Sources: [examples/README.md:7-20](), [examples/strands_sglang/README.md:1-20]()

---

## VLM and Multimodal Training Examples

The framework provides native support for Vision-Language Models (VLMs), allowing RL scaling for multimodal reasoning tasks.

**Bridging VLM and Tool Execution Workflows to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [V1]["GEO3K VLM Reasoning"]
        [V2]["ReTool Math Solver"]
    end

    subgraph "CodeEntitySpace"
        [RM]["examples/geo3k_vlm/"]
        [RET]["examples/retool/"]
        [SGL]["SGLangEngine"]
        [TRN]["MegatronTrainRayActor"]
    end

    [V1] --> [RM]
    [V2] --> [RET]
    [RM] -.-> [SGL]
    [RET] -.-> [SGL]
    [RM] -.-> [TRN]
```
Sources: [examples/README.md:10-17]()

*   **GEO3K VLM**: Training VLMs on reasoning tasks using multimodal data (single-turn and multi-turn) [examples/README.md:10-11]().
*   **Multimodal Data Processing**: Native handling of vision inputs through standard processing utilities and multimodal key mapping.

For details, see [VLM and Multimodal Training Examples](#14.2).

Sources: [examples/README.md:10-11]()

---

## Low Precision and Quantization Examples

To optimize for large-scale training and high-throughput inference, `slime` includes examples for reduced precision workflows.

*   **FP8 and INT4 Training**: Launch recipes for training and inference in low precision, including specific hardware optimizations [examples/README.md:12-12]().
*   **Weight Conversion**: Tools for converting HuggingFace checkpoints to `torch_dist` format for distributed training.
*   **Reproducibility**: Guide to bitwise experiment reproduction using deterministic modes [examples/README.md:16-16]().

For details, see [Low Precision and Quantization Examples](#14.3).

Sources: [examples/README.md:12-12](), [examples/README.md:16-16]()

---

## On-Policy Distillation and Rollout Correction

On-Policy Distillation (OPD) and rollout correction techniques ensure the training signal remains accurate even as the model evolves.

**OPD Data and Signal Flow**
```mermaid
graph LR
    subgraph "RolloutPhase"
        [STUDENT_SGL]["SGLangEngine (Student)"] -->|"Generates"| [RESP]["Response"]
    end

    subgraph "DistillationSignal"
        [RESP] -->|"Query"| [TEACHER_MGT]["Megatron (Teacher)"]
        [TEACHER_MGT] -->|"Returns"| [LP]["Teacher Log-Probs"]
    end

    subgraph "TrainingPhase"
        [LP] -->|"Loss Signal"| [MGT_ACTOR]["MegatronTrainRayActor"]
        [MGT_ACTOR] -->|"Weight Sync"| [STUDENT_SGL]
    end
```
Sources: [examples/README.md:14-15]()

*   **On-Policy Distillation**: Supporting teacher-student distillation where the teacher provides log-probabilities for student-generated samples [examples/README.md:14-14]().
*   **Rollout Correction**: Algorithmic methods for correcting train-inference mismatch using Trajectory Importance Sampling (TIS) or Model Importance Sampling (MIS) [examples/README.md:21-21]().
*   **Delta Weight Sync**: An advanced weight synchronization mechanism for non-colocated training and inference, shipping only changed bytes between syncs [examples/README.md:15-15]().

For details, see [On-Policy Distillation and Rollout Correction](#14.4).

Sources: [examples/README.md:14-21]()

---

## Tool Use and Code Execution Examples

`slime` provides specialized execution patterns for models that generate and execute code or call external APIs.

*   **ReTool (Math Tool Use)**: Demonstrates tool-enabled generation where a model uses an interpreter to solve math problems [examples/README.md:17-17]().
*   **Sandbox Lifecycle**: Secure execution environments for agent rollouts and code execution tasks.

For details, see [Tool Use and Code Execution Examples](#14.5).

Sources: [examples/README.md:17-17]()

---

# Page: Agentic and Multi-Turn Examples

# Agentic and Multi-Turn Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/agent.md](docs/en/get_started/agent.md)
- [docs/zh/get_started/agent.md](docs/zh/get_started/agent.md)
- [examples/coding_agent_rl/README.md](examples/coding_agent_rl/README.md)
- [examples/coding_agent_rl/generate.py](examples/coding_agent_rl/generate.py)
- [examples/coding_agent_rl/swe.py](examples/coding_agent_rl/swe.py)
- [examples/multi_agent/agent_system.py](examples/multi_agent/agent_system.py)
- [examples/retool/generate_with_retool.py](examples/retool/generate_with_retool.py)
- [examples/search-r1/generate_with_search.py](examples/search-r1/generate_with_search.py)
- [examples/search-r1/qa_em_format.py](examples/search-r1/qa_em_format.py)
- [examples/tau-bench/README.md](examples/tau-bench/README.md)
- [examples/tau-bench/generate_with_tau.py](examples/tau-bench/generate_with_tau.py)
- [examples/tau-bench/openai_tool_adapter.py](examples/tau-bench/openai_tool_adapter.py)
- [examples/tau-bench/sglang_tool_parser.py](examples/tau-bench/sglang_tool_parser.py)
- [examples/tau-bench/tau1_mock.py](examples/tau-bench/tau1_mock.py)
- [slime/agent/adapters/common.py](slime/agent/adapters/common.py)
- [slime/agent/harness/claude_code.py](slime/agent/harness/claude_code.py)
- [slime/agent/harness/codex.py](slime/agent/harness/codex.py)
- [slime/agent/harness/common.py](slime/agent/harness/common.py)
- [slime/agent/sandbox.py](slime/agent/sandbox.py)
- [slime/agent/trajectory.py](slime/agent/trajectory.py)
- [tests/test_agent/_fakes.py](tests/test_agent/_fakes.py)
- [tests/test_agent/test_harness.py](tests/test_agent/test_harness.py)
- [tests/test_agent/test_sandbox_exec_and_wait.py](tests/test_agent/test_sandbox_exec_and_wait.py)
- [tests/test_agent/test_trajectory_manager_branching.py](tests/test_agent/test_trajectory_manager_branching.py)

</details>



The purpose of this page is to document the implementation details, system architecture, and workflows for agentic and multi-turn reinforcement learning (RL) in `slime`. This encompasses Search-R1, Strands-Agents, SWE-Agent (Coding-Agent RL), Tau-bench, multi-agent RL systems, and the underlying `slime.agent` SDK. These workflows leverage custom rollout generation functions [examples/coding_agent_rl/generate.py:3-3]() and reward models [examples/retool/generate_with_retool.py:15-18]() to manage interactive, multi-turn tool-use loops.

---

## Overview of Agentic Workflows in slime

In `slime`, agentic workflows are implemented by overriding the default rollout generation and reward computation logic via the plugin system. Users specify custom entry points using `--custom-generate-function-path` to point to a function managing the multi-turn interaction loop [examples/coding_agent_rl/generate.py:3-3](), and `--custom-rm-path` to evaluate the final trajectory [examples/retool/generate_with_retool.py:15-18]().

### Data Flow for Multi-Turn Rollouts

The following diagram bridges the natural language agent loop with the underlying code entities in `slime`.

Title: "Agentic Rollout Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Prompt["UserPrompt"] --> NL_Thought["ThoughtAndAction"]
        NL_Thought --> NL_Tool["ToolExecution"]
        NL_Tool --> NL_Thought
        NL_Thought --> NL_Answer["FinalAnswer"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        E["RolloutManager"] --> F["generate()"]
        F --> G["SlimeRouter"]
        G --> H["SGLangEngine"]
        F --> I["E2BSandbox"]
        F --> J["Sample"]
        J --> K["reward_func()"]
    end

    NL_Prompt -.-> E
    NL_Thought -.-> H
    NL_Tool -.-> I
    NL_Answer -.-> J
```
Sources: [examples/coding_agent_rl/generate.py:5-15](), [slime/agent/sandbox.py:33-37](), [slime/utils/types.py:41-42](), [examples/retool/generate_with_retool.py:15-18]()

---

## Coding-Agent RL (SWE-Agent)

The Coding-Agent RL example implements an end-to-end Software Engineering (SWE) agent loop. It uses the `claude-code` CLI to drive tools like `Read`, `Edit`, `Grep`, and `Bash` inside a fresh sandbox per sample [examples/coding_agent_rl/README.md:1-7]().

### Implementation Details
- **Sandboxing**: Uses `E2BSandbox` [slime/agent/sandbox.py:177-182]() to provide isolated environments. It installs Node 22 and the `claude-code` CLI from host tarballs via `HARNESS_CLS().install_cli(cand)` [examples/coding_agent_rl/generate.py:111-135](). The `boot_agent_sandbox` context manager handles sandbox creation, toolchain installation, and error retries [examples/coding_agent_rl/generate.py:110-165]().
- **AnthropicAdapter**: A shim allowing `claude-code` (expecting Anthropic API) to talk to SGLang [examples/coding_agent_rl/README.md:5-7](). It runs an `aiohttp` app in a separate thread via `run_app_in_thread` [examples/coding_agent_rl/generate.py:36-36](). The adapter is configured with a tokenizer, SGLang URL, and optional tool/reasoning parsers [slime/agent/adapters/common.py:73-90]().
- **Trajectory Management**: The adapter tokenizes history and manages `loss_mask` segments using the `TrajectoryManager` [slime/agent/trajectory.py:1-8](). This manager handles message trees and token drift [slime/agent/trajectory.py:132-150]().
- **Evaluation**: Captures a `git diff` via `swe.git_diff` and scores it in a second clean sandbox against the dataset's test harness using `swe.evaluate` [examples/coding_agent_rl/README.md:5-7](). The `generate` function orchestrates these steps: `swe.prepare_workspace`, `harness.run`, `swe.git_diff`, `swe.run_evaluation`, and `adapter.finish_session` [examples/coding_agent_rl/generate.py:5-15]().

Sources: [examples/coding_agent_rl/README.md:1-162](), [examples/coding_agent_rl/generate.py:1-166](), [slime/agent/trajectory.py:1-8](), [slime/agent/adapters/common.py:73-90](), [slime/agent/sandbox.py:177-182]()

---

## Search-R1 and Tool Integration

The Search-R1 example demonstrates a multi-turn agent that uses a search tool to gather information before answering.

### Implementation Features
- **Search Backends**: Supports both **local search** and **Google search** (via `google_search_server`) [examples/search-r1/generate_with_search.py:20-33](). The `search` function abstracts the backend choice based on `SEARCH_R1_CONFIGS["search_backend"]` [examples/search-r1/generate_with_search.py:59-90]().
- **Stop Tag Management**: Explicitly configures stop tokens (e.g., `</search>`, `</answer>`) to ensure the engine stops at tool boundaries, which is critical for maintaining token/logprob alignment during RL [examples/search-r1/generate_with_search.py:164-171]().
- **TIS Support**: Collects log probabilities for Trajectory Importance Sampling (TIS) by setting `return_logprob: True` [examples/search-r1/generate_with_search.py:34-36](). This ensures the trajectory trained on matches the tokens generated, as post-processing is disabled when log probabilities are collected [examples/search-r1/generate_with_search.py:93-98]().
- **Prediction Execution**: The `execute_predictions` function parses the model's output for `<search>` or `<answer>` tags and performs the corresponding action (calling the search backend or marking as done) [examples/search-r1/generate_with_search.py:124-142]().

Sources: [examples/search-r1/generate_with_search.py:1-171]()

---

## ReTool and Tool Use

The ReTool example demonstrates an agent capable of using tools, specifically a `code_interpreter` for mathematical problems.

### Components
- **Jinja2 Templating**: Uses `jinja2.Template` to format conversations with tool definitions, allowing dynamic insertion of tool signatures and user messages [examples/retool/generate_with_retool.py:61-94](). The `TOOL_TEMPLATE` defines the structure for system, user, and assistant messages, including the `<tools>` and `<tool_call>` XML tags [examples/retool/generate_with_retool.py:24-58]().
- **Tool Call Parsing**: `postprocess_predictions` extracts tool calls (e.g., `<tool_call>...</tool_call>`, `<code>...</code>`, ````python...````) and their arguments from the model's output [examples/retool/generate_with_retool.py:97-145](). It prioritizes `Answer:\boxed{...}`, then `<tool_call>`, then `<code>`, and finally ````python``` blocks.
- **Tool Execution**: `execute_predictions` dispatches to registered tools (e.g., `code_interpreter`) based on the parsed action [examples/retool/generate_with_retool.py:183-191](). The `tool_sandbox` module manages the actual tool execution.
- **Reward Models**: Integrates `math_dapo_utils.compute_score` for evaluating mathematical answers [examples/retool/generate_with_retool.py:15-18]().

Sources: [examples/retool/generate_with_retool.py:1-191]()

---

## Multi-Agent RL Workflows

The multi-agent example implements collaborative systems where different agents perform specific roles like `SolverAgent`, `RewriterAgent`, and `SelectorAgent` [examples/multi_agent/agent_system.py:108-160]().

### Implementation Details
- **Multi-Turn Trajectories**: The `TrajectoryManager` builds a per-session message tree. `record_turn` feeds in each turn, and `get_trajectory` linearizes that tree into a list of loss-masked `Sample` objects [slime/agent/trajectory.py:3-7]().
- **Agent Roles**: `SolverAgent` generates initial solutions, while `RewriterAgent` improves them based on previous attempts [examples/multi_agent/agent_system.py:108-138](). `SelectorAgent` chooses the best solution from a set of candidates [examples/multi_agent/agent_system.py:141-160]().
- **`generate_response`**: A utility function that sends prompts to the SGLang router, captures the response, and appends it to the `Sample` object, including log probabilities and status updates [examples/multi_agent/agent_system.py:14-87]().
- **Forking Logic**: If a prompt prefix diverges from held tokens beyond a threshold, the system forks a new branch in the message tree [slime/agent/trajectory.py:132-150](). This is handled by the `_SampleBuilder`'s drift classification [slime/agent/trajectory.py:157-171]().

### Multi-Agent Interaction Flow

Title: "Multi-Agent System Interaction"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Problem["ProblemStatement"] --> NL_InitialSol["InitialSolution"]
        NL_InitialSol --> NL_Rewrite["RewriteSolution"]
        NL_Rewrite --> NL_Select["SelectBestSolution"]
    end

    subgraph "CodeEntitySpace"
        SA["SolverAgent.generate_initial_solution()"] --> GR["generate_response()"]
        RS["RewriterAgent.rewrite()"] --> GR
        SS["SelectorAgent.select()"] --> GR
        GR --> S["Sample"]
    end

    NL_Problem -.-> SA
    NL_InitialSol -.-> RS
    NL_Rewrite -.-> SS
```
Sources: [examples/multi_agent/agent_system.py:14-160](), [slime/agent/trajectory.py:1-171]()

---

## Tau-bench

Tau-bench provides a realistic environment for training agents in multi-turn tool use scenarios like retail or airline booking.

### Components and Integration
- **User Simulation**: Uses external LLMs (e.g., Gemini) to simulate user behavior during the agentic loop.
- **Environment Setup**: Requires the `tau-bench` repository and mock data generation.
- **Training Loop**: Orchestrated via automated script execution using tool-calling strategies. The `generate` function acts as the custom generation entry point.
- **Adapters**: Uses specialized tools and parsers for structured tool integration.

Sources: [docs/en/get_started/agent.md:1-73]()

---

## slime.agent SDK and Trajectory Helpers

The `slime.agent` SDK provides essential utilities for multi-turn training, including protocol adapters and trajectory management.

### Trajectory Management
The `slime.agent.trajectory` module handles the mechanical aspects of turning agent turns into trainable samples.

- **`TurnRecord`**: Captures a snapshot of one assistant generation turn, including `prompt_ids`, `output_ids`, and `output_log_probs` [slime/agent/trajectory.py:40-55](). It also tracks the `finish_reason` and whether the output was `ill_formed`.
- **`MessageNode`**: Represents a node in a session's routing tree. It can be a "generated" node (with a `TurnRecord`) or a "routing-only" node (from prompt/history) [slime/agent/trajectory.py:62-79](). `MessageNode`s form a tree structure, allowing for branching trajectories.
- **`_SampleBuilder`**: Accumulates a chain of turns into the token sequence of one `Sample`. It classifies token drift as `CLEAN`, `REALIGN`, or `FORK` to handle TITO re-tokenization drift [slime/agent/trajectory.py:157-171]().

Sources: [slime/agent/trajectory.py:40-171]()

### Sandbox Abstraction
The `slime.agent.sandbox` module provides a provider-agnostic interface for agent execution environments.
- **`Sandbox` Protocol**: Defines the core interface for async context management, file I/O, and command execution [slime/agent/sandbox.py:32-74](). This protocol ensures that different sandbox implementations can be swapped out.
- **`E2BSandbox`**: A concrete implementation for the E2B SDK, including retry logic and resource management [slime/agent/sandbox.py:177-182]().
- **`exec_and_wait`**: A robust utility for running long-running commands (like test suites) by detaching the process and polling for a completion marker, avoiding severed HTTP streams [slime/agent/sandbox.py:99-123]().

Sources: [slime/agent/sandbox.py:32-182]()

### Protocol Adapters
Adapters provide compatibility with standard agent frameworks while preserving token-level information.
- **`BaseAdapter`**: Shared one-turn pipeline and session lifecycle [slime/agent/adapters/common.py:46-59](). It defines the common interface for all protocol adapters.
- **`AnthropicAdapter`**: Specifically handles Anthropic Messages API, commonly used for `claude-code` rollouts [examples/coding_agent_rl/generate.py:35-35]().
- **`ResponsesAdapter`**: Provides compatibility for OpenAI-style responses and message formats [examples/coding_agent_rl/generate.py:35-35]().

Sources: [slime/agent/adapters/common.py:46-59](), [examples/coding_agent_rl/generate.py:35-35]()

---

## Multi-Turn RL Configuration Summary

Common arguments for multi-turn agentic workflows:

| Argument | Purpose |
| :--- | :--- |
| `--custom-generate-function-path` | Entry point for the agent loop (e.g., `examples.coding_agent_rl.generate.generate`) [examples/coding_agent_rl/generate.py:3-3](). This function orchestrates the entire multi-turn interaction. |
| `--rollout-max-context-len` | Total context window size for multi-turn history [examples/multi_agent/agent_system.py:18-18](). This limits the maximum length of the conversation history. |
| `--sglang-tool-call-parser` | Specifies the tool call parser (e.g., `HermesToolParser`) [examples/strands_sglang/generate_with_strands.py:49-49](). This configures SGLang to correctly interpret tool calls in the model's output. |

Sources: [examples/coding_agent_rl/generate.py:3-3](), [examples/multi_agent/agent_system.py:18-18](), [examples/strands_sglang/generate_with_strands.py:49-49]()

---

# Page: VLM and Multimodal Training Examples

# VLM and Multimodal Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/geo3k_vlm/README.md](examples/geo3k_vlm/README.md)
- [examples/geo3k_vlm/run_geo3k_qwen35.sh](examples/geo3k_vlm/run_geo3k_qwen35.sh)
- [examples/geo3k_vlm_multi_turn/README.md](examples/geo3k_vlm_multi_turn/README.md)
- [examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png](examples/geo3k_vlm_multi_turn/geo3k_vlm_multi_turn_reward.png)
- [examples/geo3k_vlm_multi_turn/rollout.py](examples/geo3k_vlm_multi_turn/rollout.py)
- [examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png](examples/geo3k_vlm_multi_turn/rollout_experiment_result_megatron.png)
- [slime/rollout/sft_rollout.py](slime/rollout/sft_rollout.py)
- [slime/utils/mask_utils.py](slime/utils/mask_utils.py)
- [tests/utils/test_loss_mask_type_qwen35.py](tests/utils/test_loss_mask_type_qwen35.py)

</details>



The purpose of this page is to document the Vision-Language Model (VLM) and multimodal training examples supported by the Slime framework, covering single-turn reasoning on the GEO3K dataset, multi-turn agentic RL workflows, true on-policy VLM training, and key infrastructure components like multimodal input merging and loss mask generation `[examples/geo3k_vlm/README.md:1-3]()`, `[examples/geo3k_vlm_multi_turn/README.md:1-3]()`.

---

## 1. VLM Single-Turn RL Training

The primary VLM example focuses on single-turn reasoning using the **GEO3K dataset**. This workflow utilizes the Megatron training backend combined with the SGLang rollout engine for high-throughput generation `[examples/geo3k_vlm/README.md:1-3]()`.

### Implementation Details
Slime supports VLMs by integrating native Megatron language models with Transformers-based vision models `[examples/geo3k_vlm/README.md:13]()`. For the Qwen3.5 series, the framework loads the Transformers ViT directly and converts only the Megatron language-model parameters, while vision parameters retain their HuggingFace names for loading and synchronization `[examples/geo3k_vlm/README.md:68]()`.

### Data Flow and Multimodal Processing
Multimodal data is handled by mapping dataset keys to expected modal inputs via the `--multimodal-keys` argument `[examples/geo3k_vlm/run_geo3k_qwen35.sh:199]()`.

| Feature | Configuration / Code Entity |
| :--- | :--- |
| **Multimodal Keys** | `'{"image": "images"}'` `[examples/geo3k_vlm/run_geo3k_qwen35.sh:82]()` |
| **Precision Fix** | Reward dtype truncation to `torch.float16` in `_post_process_rewards` to avoid spurious gradients from FP32 artifacts `[examples/geo3k_vlm/README.md:87-89]()` |
| **Attention Backend** | `flash` (Megatron) / `sdpa` (SGLang for Blackwell/B200) `[examples/geo3k_vlm/run_geo3k_qwen35.sh:170]()`, `[examples/geo3k_vlm/README.md:92]()` |
| **Hybrid Attention** | Gated Delta Net (GDN) backend support (e.g., `--micro-batch-size 1`) `[examples/geo3k_vlm/README.md:72]()` |

### VLM Configuration to Code Entity Mapping
The diagram below illustrates the association between the shell configuration and the Python execution entities, bridging natural language script arguments to codebase classes and functions.

Title: Association between Script Arguments and Code Implementation
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        MegatronTrainRayActor["MegatronTrainRayActor"]
        Qwen3_5GatedDeltaNet["Qwen3.5GatedDeltaNet"]
        get_chunk_gated_delta_rule["get_chunk_gated_delta_rule"]
        qwen_gdn_backend["qwen_gdn_backend"]
    end

    subgraph "Script_Space"
        run_geo3k_qwen35_sh["run_geo3k_qwen35.sh"]
        multimodal_keys["--multimodal-keys"]
        tensor_model_parallel_size["--tensor-model-parallel-size 2"]
        qwen_gdn_backend_arg["--qwen-gdn-backend"]
    end

    run_geo3k_qwen35_sh -->|executes| MegatronTrainRayActor
    multimodal_keys -->|configures| MegatronTrainRayActor
    tensor_model_parallel_size -->|sets| MegatronTrainRayActor
    qwen_gdn_backend_arg -->|dispatches| qwen_gdn_backend
    qwen_gdn_backend -->|dispatches| get_chunk_gated_delta_rule
```
Sources: `[examples/geo3k_vlm/run_geo3k_qwen35.sh:154-173]()`, `[examples/geo3k_vlm/run_geo3k_qwen35.sh:199-199]()`

Sources: `[examples/geo3k_vlm/README.md:1-92]()`, `[examples/geo3k_vlm/run_geo3k_qwen35.sh:60-209]()`

---

## 2. VLM Multi-Turn Agentic RL

The multi-turn example extends VLM capabilities to interactive environments. Models learn to use tools to receive feedback over multiple reasoning steps using the geo3k dataset `[examples/geo3k_vlm_multi_turn/README.md:1-2]()`.

### Custom Rollout and Environment
Multi-turn support is implemented by overriding the standard generation logic with a custom function via `--custom-generate-function-path` and specialized rollout logic in `rollout.py` `[examples/geo3k_vlm_multi_turn/README.md:9-11]()`.

1. **`rollout.py`**: A custom rollout implementation that manages the loop between the model (SGLang) and the environment. It handles turn management, token generation, and merges per-turn multimodal inputs `[examples/geo3k_vlm_multi_turn/rollout.py:115-138]()`.
2. **`env_geo3k.py`**: Implements a tool-calling environment that parses `<tool_call>` tags, scores math answers, and provides tool feedback per turn `[examples/geo3k_vlm_multi_turn/README.md:45]()`.

### Interaction Loop Logic
The environment interaction follows a standard cycle defined in the `BaseInteractionEnv` contract. The `Geo3kEnv` class inherits from `BaseInteractionEnv` and implements the `reset`, `step`, and `format_observation` methods.

Title: Multi-Turn VLM Rollout and Environment Interaction
```mermaid
sequenceDiagram
    participant RM as "RolloutManager"
    participant SGL as "SGLang Engine"
    participant ENV as "Geo3kEnv (env_geo3k.py)"
    participant CFN as "rollout.py"

    RM->>CFN: "Invoke custom rollout"
    CFN->>ENV: "build_env(sample, args)"
    loop "max_turns"
        CFN->>SGL: "POST /generate"
        SGL-->>CFN: "response_text"
        CFN->>ENV: "step(response_text)"
        ENV-->>CFN: "observation, done, step_info"
        CFN->>ENV: "format_observation(observation)"
        ENV-->>CFN: "new_chat_message"
    end
    CFN-->>RM: "Return updated Sample"
```
Sources: `[examples/geo3k_vlm_multi_turn/README.md:9-19]()`, `[examples/geo3k_vlm_multi_turn/rollout.py:115-151]()`

Sources: `[examples/geo3k_vlm_multi_turn/README.md:1-45]()`, `[examples/geo3k_vlm_multi_turn/rollout.py:1-178]()`

---

## 3. Advanced Multimodal Features

### Multimodal Input Merging
In multi-turn scenarios, multimodal inputs (images/videos) are collected per turn. The framework provides a utility to merge these into a single batch for the Megatron training backend `[examples/geo3k_vlm_multi_turn/rollout.py:115-138]()`.

* **`_merge_multimodal_train_inputs`**: This function iterates through turn-based chunks, collecting `torch.Tensor` values by key and concatenating them along the batch dimension `[examples/geo3k_vlm_multi_turn/rollout.py:133-138]()`.
* **Encoding**: Images are encoded for the rollout engine using `encode_image_for_rollout_engine` to ensure compatibility with SGLang's HTTP API `[examples/geo3k_vlm_multi_turn/rollout.py:111-112]()`.

### Loss Mask Generation for Qwen3.5
The `MultiTurnLossMaskGenerator` class `[slime/utils/mask_utils.py:9-11]()` is crucial for correctly computing loss masks, especially for multi-turn conversations and models like Qwen3.5.

* **`get_system_message_length`**: This method dynamically calculates the length of system messages and generation prompts by tokenizing dummy messages and analyzing the resulting token IDs `[slime/utils/mask_utils.py:29-53]()`. This is necessary because chat templates can add special tokens that should not contribute to the loss.
* **`gen_multi_turn_loss_mask_qwen3_5`**: This method generates loss masks for Qwen3.5 models by tokenizing the rendered chat template and using offset mappings to identify which tokens correspond to assistant responses that should be included in the loss calculation `[slime/utils/mask_utils.py:140-161]()`. It ensures that only the generated content, and not the prompt or system messages, contributes to the loss.
* **`generate_rollout`**: In SFT rollout, the `MultiTurnLossMaskGenerator` is used to create `loss_mask` and `response_length` for each sample, which are then stored in the `Sample` object `[slime/rollout/sft_rollout.py:48-60]()`.

### Precision and Performance Notes
* **cuDNN Version**: To avoid performance regressions in `conv3d` (used in vision encoders) with Torch 2.9, `nvidia-cudnn-cu12==9.16.0.29` is recommended `[examples/geo3k_vlm/README.md:8-11]()`.
* **Value Temperature**: The framework ensures that rollout sampling temperature parameters do not improperly distort value function estimation during training updates.
* **B200 Support**: For Blackwell GPUs, the framework falls back to `--sglang-mm-attention-backend sdpa` and `--attn-implementation flash_attention_2` as `fa3` is not yet supported `[examples/geo3k_vlm/README.md:91-92]()`.

### Hybrid Attention Constraints
For architectures using hybrid attention (like Qwen3.5 GDN), specific batching configurations are required to ensure stability:
* Use `--micro-batch-size 1` `[examples/geo3k_vlm/README.md:72]()`.
* Remove `--use-dynamic-batch-size` `[examples/geo3k_vlm/README.md:72]()`.

### Multimodal Pipeline to Code Entity Mapping
The diagram below bridges dataset processing abstractions and the corresponding code entities handling vision and loss mask calculations.

Title: Multimodal Pipeline and Loss Mask Code Mapping
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        MultiTurnLossMaskGenerator["MultiTurnLossMaskGenerator"]
        gen_multi_turn_loss_mask_qwen3_5["gen_multi_turn_loss_mask_qwen3_5"]
        _merge_multimodal_train_inputs["_merge_multimodal_train_inputs"]
        process_vision_info["process_vision_info"]
    end

    subgraph "Natural_Language_Processing_Space"
        DatasetPreparation["GEO3K Dataset Processing"]
        VisionEmbedding["Vision Info Extraction"]
        TemplateMasking["Chat Template Loss Masking"]
    end

    DatasetPreparation --> process_vision_info
    VisionEmbedding --> _merge_multimodal_train_inputs
    TemplateMasking --> MultiTurnLossMaskGenerator
    MultiTurnLossMaskGenerator --> gen_multi_turn_loss_mask_qwen3_5
```
Sources: `[slime/utils/mask_utils.py:9-161]()`, `[slime/rollout/sft_rollout.py:17-67]()`, `[examples/geo3k_vlm_multi_turn/rollout.py:92-138]()`

Sources: `[slime/utils/mask_utils.py:1-163]()`, `[slime/rollout/sft_rollout.py:1-67]()`, `[examples/geo3k_vlm_multi_turn/rollout.py:1-178]()`

---

# Page: Low Precision and Quantization Examples

# Low Precision and Quantization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/low-precision.md](docs/en/advanced/low-precision.md)
- [docs/en/advanced/reproducibility.md](docs/en/advanced/reproducibility.md)
- [docs/zh/advanced/low-precision.md](docs/zh/advanced/low-precision.md)
- [docs/zh/advanced/reproducibility.md](docs/zh/advanced/reproducibility.md)
- [scripts/low_precision/run-kimi-k2-Thinking-int4.sh](scripts/low_precision/run-kimi-k2-Thinking-int4.sh)
- [scripts/low_precision/run-qwen3-235B-A22B-int4.sh](scripts/low_precision/run-qwen3-235B-A22B-int4.sh)
- [scripts/low_precision/run-qwen3-30B-A3B-int4.sh](scripts/low_precision/run-qwen3-30B-A3B-int4.sh)
- [scripts/low_precision/run-qwen3-30b-a3b-fp8.sh](scripts/low_precision/run-qwen3-30b-a3b-fp8.sh)
- [scripts/low_precision/run-qwen3-4b-fp8.sh](scripts/low_precision/run-qwen3-4b-fp8.sh)
- [tools/convert_hf_to_int4.py](tools/convert_hf_to_int4.py)
- [tools/convert_hf_to_int4_direct.py](tools/convert_hf_to_int4_direct.py)

</details>



This page documents the low-precision training and inference capabilities of the `slime` framework, focusing on FP8 and INT4 implementations, conversion tools for Hugging Face models, internal quantization logic, and reproducibility frameworks [docs/en/advanced/low-precision.md:1-17](), [docs/en/advanced/reproducibility.md:1-15]().

## Purpose and Scope

The scope of this document covers:
* Production-standard and experimental low-precision configurations (FP8, INT4, and FP8 KV Cache) [docs/en/advanced/low-precision.md:3-17]().
* Weight conversion utilities (`tools/convert_hf_to_int4_direct.py`, `tools/convert_hf_to_int4.py`) [tools/convert_hf_to_int4_direct.py:1-7](), [tools/convert_hf_to_int4.py:1-24]().
* Core codebase implementation entities such as `pack_to_int32` [tools/convert_hf_to_int4_direct.py:32-75](), `pack_layer` [tools/convert_hf_to_int4_direct.py:123-153](), and `quantize` [tools/convert_hf_to_int4_direct.py:92-120]().
* Concrete execution scripts for high-scale MoE and dense models.

Sources: [docs/en/advanced/low-precision.md:1-17](), [tools/convert_hf_to_int4_direct.py:1-153](), [docs/en/advanced/reproducibility.md:1-15]()

---

## 1. Overview of Low Precision Support

The `slime` framework provides native support for high-performance low-precision formats to reduce memory footprint and increase inference throughput during reinforcement learning (RL) scaling [docs/en/advanced/low-precision.md:3-17]().

*   **FP8 (Float8):** Supports `e4m3` format with dynamic activation scaling and block-wise/tensor-wise weight quantization [docs/en/advanced/low-precision.md:26-28](). Block-wise quantization is the recommended production path for large MoE RL recipes [docs/en/advanced/low-precision.md:3-6]().
*   **INT4:** Supported through INT4 Straight-Through Estimator (STE) training (fake QAT) and quantized inference via packed `int32` weights and scaling factors [docs/en/advanced/low-precision.md:97-99](), [tools/convert_hf_to_int4_direct.py:32-153]().
*   **Feature Maturity:** BF16 training combined with FP8 rollout is considered the stable production path, while full FP8 training and INT4 QAT are categorized as experimental and beta, respectively [docs/en/advanced/low-precision.md:11-16]().

| Feature | Status | Recommended Use |
|---|---|---|
| BF16 training + FP8 rollout/inference | Stable | Default path for large MoE RL recipes. Keeps training stable while reducing rollout memory and bandwidth [docs/en/advanced/low-precision.md:11-13](). |
| FP8 KV cache in SGLang rollout | Stable | Increase KV cache capacity for long-context or agentic rollout by passing `--sglang-kv-cache-dtype fp8_e4m3` [docs/en/advanced/low-precision.md:14](). |
| INT4 rollout / INT4 QAT | Beta | Use when rollout memory/throughput pressure is high and the model path has been validated [docs/en/advanced/low-precision.md:15](). |
| FP8 training + FP8 rollout | Experimental | Useful for research on training/inference mismatch and throughput, but still has optimizer and checkpointing caveats [docs/en/advanced/low-precision.md:16](). |

Sources: [docs/en/advanced/low-precision.md:3-17]()

---

## 2. FP8 Training and Inference Implementation

The framework supports multiple FP8 paths, including production-standard BF16 training with FP8 rollout, and experimental full FP8 training [docs/en/advanced/low-precision.md:3-58]().

### BF16 Training with FP8 Rollout
In this main production path, Megatron maintains the trainable checkpoint in BF16/torch_dist format, while SGLang serves an FP8 Hugging Face checkpoint for rollout [docs/en/advanced/low-precision.md:3-7](). During weight updates, `slime` uses the quantization config in `--hf-checkpoint` to quantize updated BF16 weights before sending them to SGLang [docs/en/advanced/low-precision.md:7-8]().

### FP8 KV Cache
For long-context, multi-turn, or agentic workloads, KV cache capacity is often the bottleneck. You can enable FP8 KV cache directly in SGLang by passing [docs/en/advanced/low-precision.md:44-50]():
```bash
--sglang-kv-cache-dtype fp8_e4m3
```
This is a rollout-side setting that increases effective KV cache capacity without altering training precision [docs/en/advanced/low-precision.md:46-52]().

Title: "FP8 Rollout and KV Cache Data Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        BF16_TRAIN["Megatron_BF16_Training"]
        HF_FP8_CKPT["HF_FP8_Rollout_Checkpoint"]
    end

    subgraph "Code_Entity_Space"
        WEIGHT_UPDATE["TensorBackuper_Weight_Update"]
        SGLANG_ENGINE["SGLangEngine_Ray_Actor"]
        KV_CACHE["sglang_kv_cache_fp8_e4m3"]
    end

    BF16_TRAIN --> WEIGHT_UPDATE
    HF_FP8_CKPT --> SGLANG_ENGINE
    WEIGHT_UPDATE --> SGLANG_ENGINE
    SGLANG_ENGINE --> KV_CACHE
```
Sources: [docs/en/advanced/low-precision.md:3-52]()

---

## 3. INT4 QAT and Inference Implementation

INT4 quantization and Straight-Through Estimator (STE) training further reduce rollout memory pressure and improve generation throughput [docs/en/advanced/low-precision.md:97-99]().

### Conversion and Quantization Tooling
*   **Direct Packing Tool:** `tools/convert_hf_to_int4_direct.py` provides layer-by-layer INT4 packing [tools/convert_hf_to_int4_direct.py:123-153](). It uses `pack_to_int32` to pack 4-bit elements into `int32` tensors via bit shifts [tools/convert_hf_to_int4_direct.py:32-75]() and `pack_layer` to extract scales and zero-points using `fake_int4_quant_cuda` [tools/convert_hf_to_int4_direct.py:123-153](). The `quantize` function performs the actual quantization to `int8` or `uint8` based on symmetry [tools/convert_hf_to_int4_direct.py:92-120](), supported by `round_to_quantized_type_dtype` [tools/convert_hf_to_int4_direct.py:78-88](). File processing and workflow coordination are handled by `process_file` [tools/convert_hf_to_int4_direct.py:169-207](), `ConversionResult` [tools/convert_hf_to_int4_direct.py:156-167](), and `convert_int4` [tools/convert_hf_to_int4_direct.py:209-211]().
*   **GPTQ Calibration Tool:** `tools/convert_hf_to_int4.py` uses the `llmcompressor` library and `GPTQModifier` with calibration data to generate quantized models [tools/convert_hf_to_int4.py:8-10](), [tools/convert_hf_to_int4.py:82-88]().

Title: "INT4 Quantization and Packing Code Map"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RAW_W["Raw_BF16_Weight_Tensor"]
        CONFIG_ENV["OPEN_TRAINING_INT4_FAKE_QAT_FLAG=1"]
    end

    subgraph "Code_Entity_Space"
        CONV_TOOL["tools/convert_hf_to_int4_direct.py"]
        PACK_LAYER["pack_layer()"]
        PACK_INT32["pack_to_int32()"]
        QUANT_FUNC["quantize()"]
    end

    RAW_W --> CONV_TOOL
    CONV_TOOL --> PACK_LAYER
    PACK_LAYER --> PACK_INT32
    PACK_INT32 --> QUANT_FUNC
    CONFIG_ENV --> QUANT_FUNC
```
Sources: [docs/en/advanced/low-precision.md:97-125](), [tools/convert_hf_to_int4_direct.py:32-211](), [tools/convert_hf_to_int4.py:8-88]()

---

## 4. Reproducibility and Log-Prob Alignment

Reproducibility is critical for verifiable RL scaling [docs/en/advanced/reproducibility.md:1-3](). By combining SGLang deterministic inference with Megatron-LM deterministic mode, `slime` enables bitwise experiment reproduction [docs/en/advanced/reproducibility.md:3-14]().

### Deterministic Configurations
To enable deterministic training, disable FlashAttention 3 and set the following parameters [docs/en/advanced/reproducibility.md:5-14]():
* SGLang: `--sglang-enable-deterministic-inference` and `--sglang-attention-backend flashinfer` [docs/en/advanced/reproducibility.md:8-10]()
* Megatron: `--deterministic-mode` [docs/en/advanced/reproducibility.md:13]()
* Environment Variables: `NCCL_ALGO=Ring`, `NVTE_ALLOW_NONDETERMINISTIC_ALGO=0`, `CUBLAS_WORKSPACE_CONFIG=:4096:8` [docs/en/advanced/reproducibility.md:21-23]()

Title: "Deterministic Execution Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ENV_SETUP["Deterministic_Environment_Config"]
        MODEL_INIT["Qwen3_4B_Instruct_2507"]
    end

    subgraph "Code_Entity_Space"
        SGLANG_DET["sglang_enable_deterministic_inference"]
        MEGATRON_DET["deterministic_mode"]
        TEST_GATE["tests/test_glm52_6layer_deterministic_e2e.py"]
    end

    ENV_SETUP --> SGLANG_DET
    ENV_SETUP --> MEGATRON_DET
    MODEL_INIT --> TEST_GATE
    SGLANG_DET --> TEST_GATE
    MEGATRON_DET --> TEST_GATE
```
Sources: [docs/en/advanced/reproducibility.md:3-74]()

---

## 5. Performance Examples and Execution Scripts

The repository bundles fully parameterized execution scripts for low-precision training across multiple model scales [docs/en/advanced/low-precision.md:74-82](), [docs/en/advanced/low-precision.md:134-142]().

| Model | Precision | Nodes | Script Path |
| :--- | :--- | :--- | :--- |
| Qwen3-4B | FP8 | 1 | `scripts/low_precision/run-qwen3-4b-fp8.sh` [docs/en/advanced/low-precision.md:78]() |
| Qwen3-30B-A3B | FP8 | 2 | `scripts/low_precision/run-qwen3-30b-a3b-fp8.sh` [docs/en/advanced/low-precision.md:80]() |
| Qwen3-30B-A3B | INT4 | 1 | `scripts/low_precision/run-qwen3-30B-A3B-int4.sh` [docs/en/advanced/low-precision.md:135]() |
| Qwen3-235B-A22B | INT4 | 8 | `scripts/low_precision/run-qwen3-235B-A22B-int4.sh` [docs/en/advanced/low-precision.md:137]() |
| Kimi-k2-Thinking | INT4 | 32 | `scripts/low_precision/run-kimi-k2-Thinking-int4.sh` [docs/en/advanced/low-precision.md:141]() |

Sources: [docs/en/advanced/low-precision.md:76-82](), [docs/en/advanced/low-precision.md:134-142](), [scripts/low_precision/run-qwen3-4b-fp8.sh:1-165](), [scripts/low_precision/run-qwen3-30b-a3b-fp8.sh:1-186](), [scripts/low_precision/run-qwen3-30B-A3B-int4.sh:1-171](), [scripts/low_precision/run-qwen3-235B-A22B-int4.sh:1-177](), [scripts/low_precision/run-kimi-k2-Thinking-int4.sh:1-194]()

---

# Page: On-Policy Distillation and Rollout Correction

# On-Policy Distillation and Rollout Correction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/on-policy-distillation.md](docs/en/advanced/on-policy-distillation.md)
- [docs/zh/advanced/on-policy-distillation.md](docs/zh/advanced/on-policy-distillation.md)
- [examples/on_policy_distillation/README.md](examples/on_policy_distillation/README.md)
- [examples/search-r1/README.md](examples/search-r1/README.md)
- [examples/search-r1/README_zh.md](examples/search-r1/README_zh.md)
- [examples/search-r1/local_dense_retriever/download.py](examples/search-r1/local_dense_retriever/download.py)
- [examples/search-r1/local_dense_retriever/retrieval_server.py](examples/search-r1/local_dense_retriever/retrieval_server.py)
- [examples/search-r1/local_search_server.py](examples/search-r1/local_search_server.py)
- [examples/train_infer_mismatch_helper/README.md](examples/train_infer_mismatch_helper/README.md)
- [examples/train_infer_mismatch_helper/mis.py](examples/train_infer_mismatch_helper/mis.py)
- [examples/train_infer_mismatch_helper/mis.yaml](examples/train_infer_mismatch_helper/mis.yaml)
- [slime/rollout/on_policy_distillation.py](slime/rollout/on_policy_distillation.py)
- [tests/test_qwen2.5_0.5B_opd_sglang.py](tests/test_qwen2.5_0.5B_opd_sglang.py)

</details>



This page documents the implementation, data flow, configuration, and usage of **On-Policy Distillation (OPD)** and **Rollout Correction** techniques (such as Truncated and Masked Importance Sampling) within the `slime` framework [docs/en/advanced/on-policy-distillation.md:1-3](). These methods resolve training-inference discrepancies and enable knowledge transfer from stronger or external teacher models along the student's own generated trajectories [docs/en/advanced/on-policy-distillation.md:1-3](), [examples/train_infer_mismatch_helper/README.md:1-15]().

---

## 1. On-Policy Distillation (OPD) Implementation & Mechanics

On-policy distillation (OPD) trains a student model on response tokens sampled from its own current policy [docs/en/advanced/on-policy-distillation.md:1-3](). At every visited prefix, a fixed teacher evaluates the exact same next token, providing a dense token-level learning signal along the student's trajectories [docs/en/advanced/on-policy-distillation.md:1-3](). OPD is orthogonal to advantage estimators—it acts as an additive KL penalty on top of any estimator (such as GRPO, PPO, or REINFORCE++) [examples/on_policy_distillation/README.md:5-7]().

Mathematically, slime uses a Monte Carlo estimate of the per-token reverse KL divergence [docs/en/advanced/on-policy-distillation.md:17-33]():

$$
\hat{A}_t = A_t - \lambda_{\text{opd}} \cdot \hat d_t
$$

where:
- $A_t$ is the base advantage from the configured estimator [docs/en/advanced/on-policy-distillation.md:38-39]().
- $\lambda_{\text{opd}}$ is specified via `--opd-kl-coef` [docs/en/advanced/on-policy-distillation.md:11-11](), [docs/en/advanced/on-policy-distillation.md:40-40]().
- $\hat d_t = \log \pi_\theta(a_t \mid h_t) - \log \pi_T(a_t \mid h_t)$ is the Monte Carlo token-level log-prob difference [docs/en/advanced/on-policy-distillation.md:30-33]().

Sources:
- [docs/en/advanced/on-policy-distillation.md:1-42]()
- [examples/on_policy_distillation/README.md:5-11]()

---

## 2. Teacher Modes (`sglang` vs. `megatron`)

Slime supports two distinct execution modes for supplying teacher log probabilities [examples/on_policy_distillation/README.md:8-10]():

| Mode | Teacher Location | Mechanism | Use Case |
|------|------------------|-----------|----------|
| `sglang` | External SGLang Server | Log-probs fetched via HTTP during rollout [slime/rollout/on_policy_distillation.py:8-30](), [examples/on_policy_distillation/README.md:9-9](). | Teacher has a different architecture or is too large to fit in GPU memory alongside training [examples/on_policy_distillation/README.md:26-26](). |
| `megatron` | Internal Megatron Model | Log-probs computed during the training forward pass [examples/on_policy_distillation/README.md:10-10](). | Teacher shares the same architecture as the student/reference model and fits in memory [examples/on_policy_distillation/README.md:27-27](). |

Sources:
- [examples/on_policy_distillation/README.md:8-28]()
- [slime/rollout/on_policy_distillation.py:8-30]()

---

## 3. OPD Data Flow and Ray Integration

In `sglang` mode, `slime/rollout/on_policy_distillation.py` defines the reward function `reward_func` [slime/rollout/on_policy_distillation.py:8-30]() and the post-processing hook `post_process_rewards` [slime/rollout/on_policy_distillation.py:32-67](). The rollout manager calls the teacher server with token IDs, extracts token-level log probabilities, trims them to the response length, and stores them in `sample.teacher_log_probs` [slime/rollout/on_policy_distillation.py:32-60]().

Title: "On-Policy Distillation Data Flow (SGLang Mode)"
```mermaid
graph TD
    subgraph RolloutPhase ["Rollout Phase"]
        SGL["SGLangEngine"] -->|"Generates tokens"| SMPL["Sample"]
        TSRV["Teacher SGLang Server"]
    end

    subgraph slime_rollout_on_policy_distillation_py ["slime/rollout/on_policy_distillation.py"]
        SMPL -->|"sample.tokens"| RFUNC["reward_func"]
        RFUNC -->|"POST /generate (return_logprob=True)"| TSRV
        TSRV -->|"Returns input_token_logprobs"| RFUNC
        RFUNC --> PPROC["post_process_rewards"]
        PPROC -->|"Trim to response span"| TLP["sample.teacher_log_probs"]
    end

    subgraph TrainingPhaseMegatron ["Training Phase (Megatron)"]
        TLP --> ADV["compute_advantages_and_returns"]
        ADV -->|"Apply KL Penalty"| LOSS["compute_policy_loss"]
    end
```

Sources:
- [slime/rollout/on_policy_distillation.py:8-67]()
- [examples/on_policy_distillation/README.md:31-33]()
- [docs/en/advanced/on-policy-distillation.md:52-55]()

---

## 4. Rollout Correction: Train-Inference Mismatch (TIS / MIS)

When policy generation is performed by an inference engine (`SGLang`) and gradient updates occur on a training backend (`Megatron`), numerical discrepancies, floating-point rounding, or context parallelism can lead to training-inference mismatch [examples/examples/train_infer_mismatch_helper/README.md:29-32](). Slime provides rollout correction algorithms to mitigate distribution shift.

### 4.1 Algorithms and Policy Roles

Three primary algorithmic setups are supported [examples/train_infer_mismatch_helper/README.md:10-15]():
1. **Standard PPO (Algorithm 0)**: 2 policies ($\pi_\theta, \pi_{\text{old}}$) recomputing log-probs in Megatron [examples/train_infer_mismatch_helper/README.md:101-103]().
2. **Bypassing PPO (Algorithm 3)**: 2 policies ($\pi_\theta, \pi_{\text{SGLang}}$) bypassing recomputation by directly using rollout log-probs [examples/train_infer_mismatch_helper/README.md:101-104]().
3. **Decoupled PPO (Algorithm 2)**: 3 policies ($\pi_\theta, \pi_{\text{old}}, \pi_{\text{SGLang}}$) incorporating importance sampling on behavior policies for batch-independent updates [examples/train_infer_mismatch_helper/README.md:69-86](), [examples/train_infer_mismatch_helper/README.md:101-105]().

Sources:
- [examples/train_infer_mismatch_helper/README.md:1-106]()

---

## 5. Rollout Correction Algorithms & Configs (`mis.py`, `mis.yaml`)

The core correction logic resides in `examples/train_infer_mismatch_helper/mis.py` [examples/train_infer_mismatch_helper/mis.py:150-170]() and is configured via `examples/train_infer_mismatch_helper/mis.yaml` [examples/train_infer_mismatch_helper/mis.yaml:1-39]().

### 5.1 Key Functions in `mis.py`
- `compute_mis_weights(...)`: Computes importance sampling weights from `train_log_probs`, `rollout_log_probs`, and `loss_masks` [examples/train_infer_mismatch_helper/mis.py:150-170]().
- `calculate_veto_mask(...)`: Zeros out entire sequences if any token ratio falls below `veto_threshold` [examples/train_infer_mismatch_helper/mis.py:82-100]().
- `truncate(...)`, `clip(...)`, `mask(...)`: Apply truncation (TIS), clipping (CIS), or masking (MIS) bounds to importance weights [examples/train_infer_mismatch_helper/mis.py:103-148]().
- `metrics_append(...)`: Records truncation fractions, clip fractions, and catastrophic token/sequence ratios [examples/train_infer_mismatch_helper/mis.py:42-80]().

Title: "Rollout Correction Weight Computation Flow"
```mermaid
graph TD
    subgraph Inputs ["Inputs"]
        TLP["train_log_probs"]
        RLP["rollout_log_probs"]
        MSK["loss_masks"]
    end

    subgraph mis_py_Processing ["examples/train_infer_mismatch_helper/mis.py Processing"]
        RATIO_CALC["log_ratio = train_log_probs - rollout_log_probs"]
        TLP & RLP --> RATIO_CALC
        RATIO_CALC --> VETO["calculate_veto_mask"]
        RATIO_CALC --> BND["truncate / clip / mask"]
    end

    subgraph Outputs ["Outputs"]
        W["IS Weights"]
        MRM["Modified Response Masks"]
        BND --> W
        VETO --> MRM
    end
```

Sources:
- [examples/train_infer_mismatch_helper/mis.py:12-170]()
- [examples/train_infer_mismatch_helper/mis.yaml:1-39]()

---

## 6. Code Entity Space Mapping

The following diagrams bridge natural language concepts to their precise code entities and file paths within the `slime` repository.

Title: "Mapping OPD and Rollout Correction to Code Entities"
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        OPDConcept["On-Policy Distillation"]
        MISConcept["Rollout Correction (TIS/MIS)"]
        TeacherServer["External Teacher SGLang Server"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        OPDFile["slime/rollout/on_policy_distillation.py"]
        MISFile["examples/train_infer_mismatch_helper/mis.py"]
        MISConfig["examples/train_infer_mismatch_helper/mis.yaml"]
        CITest["tests/test_qwen2.5_0.5B_opd_sglang.py"]

        OPDFile --> RFUNC["reward_func"]
        OPDFile --> PPROC["post_process_rewards"]
        
        MISFile --> CMW["compute_mis_weights"]
        MISFile --> CVM["calculate_veto_mask"]
    end

    OPDConcept --> OPDFile
    MISConcept --> MISFile
    MISConcept --> MISConfig
    TeacherServer --> RFUNC
    CITest --> OPDFile
```

Sources:
- [slime/rollout/on_policy_distillation.py:1-67]()
- [examples/train_infer_mismatch_helper/mis.py:1-170]()
- [tests/test_qwen2.5_0.5B_opd_sglang.py:1-206]()

Title: "Teacher Integration Code Entities"
```mermaid
graph LR
    subgraph sglang_mode ["SGLang Mode Integration"]
        LAUNCH["sglang.launch_server"]
        RFUNC["reward_func in slime/rollout/on_policy_distillation.py"]
        RFUNC --"HTTP POST"--> LAUNCH
    end

    subgraph megatron_mode ["Megatron Mode Integration"]
        LOAD_ARG["--opd-teacher-load"]
        MEGATRON_INIT["MegatronTrainRayActor"]
        MEGATRON_INIT --"Initializes Teacher Model"--> LOAD_ARG
    end
```

Sources:
- [examples/on_policy_distillation/README.md:8-36]()
- [slime/rollout/on_policy_distillation.py:8-30]()
- [docs/en/advanced/on-policy-distillation.md:45-85]()

---

# Page: Tool Use and Code Execution Examples

# Tool Use and Code Execution Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/multi_agent/agent_system.py](examples/multi_agent/agent_system.py)
- [examples/retool/generate_with_retool.py](examples/retool/generate_with_retool.py)
- [examples/search-r1/generate_with_search.py](examples/search-r1/generate_with_search.py)
- [examples/search-r1/qa_em_format.py](examples/search-r1/qa_em_format.py)
- [examples/strands_sglang/README.md](examples/strands_sglang/README.md)
- [examples/strands_sglang/__init__.py](examples/strands_sglang/__init__.py)
- [examples/strands_sglang/generate_with_strands.py](examples/strands_sglang/generate_with_strands.py)
- [examples/strands_sglang/subprocess_interpreter.py](examples/strands_sglang/subprocess_interpreter.py)
- [examples/tau-bench/token_delta.py](examples/tau-bench/token_delta.py)
- [examples/tau-bench/trainable_agents.py](examples/tau-bench/trainable_agents.py)
- [tests/test_tau_bench_token_delta.py](tests/test_tau_bench_token_delta.py)

</details>



This wiki page documents the implementation and workflows for Reinforcement Learning (RL) training involving tool use, specifically the ReTool code execution framework, search-based agents, Strands-SGLang integration, Tau-bench environments, agent HTTP adapters, and multi-task evaluation workflows. The `slime` framework supports agentic workflows where models interact with sandboxed environments, external APIs, or complex multi-turn environments to solve reasoning tasks.

## Overview of Tool Use RL

Tool use in `slime` is facilitated by integrating a rollout loop with an external execution environment. The model generates code, search queries, or tool calls, which are intercepted, executed, and the results are fed back as observations for subsequent generation turns.

### Key Components

*   **`PythonSandbox`**: A secure execution environment defined for running model-generated Python code safely [examples/retool/tool_sandbox.py:93-94]().
*   **`ToolRegistry`**: Manages tool registration and execution lifecycle management across tool calls [examples/retool/tool_sandbox.py:2-7]().
*   **`SEMAPHORE`**: Global `asyncio.Semaphore` controlling concurrent tool executions to prevent resource exhaustion [examples/retool/tool_sandbox.py:38-38]().
*   **`TOOL_CONFIGS`**: Configuration dictionary defining timeouts, memory limits, and cleanup thresholds for the tool execution infrastructure [examples/retool/tool_sandbox.py:22-35]().

Sources: [examples/retool/tool_sandbox.py:2-94]()

## ReTool Code Execution Implementation

The ReTool implementation handles the extraction and execution of code calls via regex-based post-processing and a robust sandboxed subprocess wrapper.

### Python Sandbox Security
The `PythonSandbox` class implements several layers of security to prevent malicious or runaway code execution:
1.  **Pattern Scanning**: The `_check_code_safety` method scans code strings against regular expression patterns to block dangerous modules and built-ins like `import os`, `subprocess`, `eval`, `exec`, and double underscore attributes [examples/retool/tool_sandbox.py:112-151]().
2.  **Module Restrictions**: Only an explicitly whitelisted set of safe modules is permitted, including `math`, `random`, `datetime`, `collections`, `itertools`, `functools`, `operator`, `statistics`, `decimal`, and `fractions` [examples/retool/tool_sandbox.py:99-110]().
3.  **Memory Monitoring**: Uses `psutil` inside `check_and_cleanup_memory` and `get_memory_usage` to trigger garbage collection thresholds when resident set size exceeds defined limits [examples/retool/tool_sandbox.py:41-90]().

### Execution Flow
The `execute_code` function checks memory usage, validates code safety, and wraps execution inside a temporary directory context [examples/retool/tool_sandbox.py:170-205]().

Title: "Natural Language Space to Code Entity Space Transition for ReTool"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["ModelGeneration"] --> B["ExtractCodeBlock"]
    end

    subgraph CodeEntitySpace
        B --> C["PythonSandbox.execute_code"]
        C --> D["_check_code_safety"]
        D --> E["_create_safe_environment"]
        E --> F["ProcessExecution"]
        F --> G["StringIO_Capture"]
    end

    G --> H["FormatToolResult"]
    H --> A
```
Sources: [examples/retool/tool_sandbox.py:93-206]()

## Search-R1 Agent for Information Retrieval

The `Search-R1` agent demonstrates how `slime` can be used for training models that interact with external search tools. This agent supports both local and Google search backends and includes mechanisms for handling multi-turn interactions and log probability collection.

### `generate_with_search.py` Overview
The `generate_with_search.py` script defines the core logic for generating responses using a search-enabled agent with SGLang [examples/search-r1/generate_with_search.py:145-293]().

*   **`SEARCH_R1_CONFIGS`**: A configuration dictionary specifying parameters like `max_turns`, `topk` search results, `search_concurrency`, and the `search_backend` ("local" or "google") [examples/search-r1/generate_with_search.py:13-38]().
*   **`search` function**: An asynchronous function that performs the search operation, dispatching to either `local_search` or `google_search` [examples/search-r1/generate_with_search.py:59-90]().
*   **`execute_predictions`**: Parses the model's prediction to determine if it is a "search" action or an "answer" action [examples/search-r1/generate_with_search.py:124-142]().
*   **Log Probability Collection**: When `return_logprob` is `True`, post-processing is bypassed to maintain token-to-logp alignment for TIS metrics [examples/search-r1/generate_with_search.py:93-98]().
*   **Stopping at Tool/Answer Boundary**: The inference engine is configured to stop generation at `</search>` or `</answer>` tags to prevent generating trailing junk tokens [examples/search-r1/generate_with_search.py:164-171]().

### Reward Model for Search-R1
The `compute_score_em` function in `qa_em_format.py` evaluates answer correctness:
*   **`normalize_answer`**: Normalizes text by removing articles, fixing whitespace, and stripping punctuation [examples/search-r1/qa_em_format.py:21-35]().
*   **`em_check`**: Performs exact match checks against golden answers [examples/search-r1/qa_em_format.py:38-48]().
*   **`is_valid_sequence`**: Validates the structural format of generated sequences, ensuring correct nesting of tags like `<think>`, `<search>`, `<information>`, and `<answer>` [examples/search-r1/qa_em_format.py:51-123]().
*   **`is_retrieval_correct`**: Checks if retrieved information blocks contain any golden answers [examples/search-r1/qa_em_format.py:147-153]().

Title: "Search-R1 Agent Workflow and Execution Loop"
```mermaid
graph TD
    A["UserQuery"] --> B["LLMGeneratesAction"]
    B -- "Prediction: <search>query</search>" --> C["execute_predictions"]
    C --> D["SearchBackend"]
    D -- "RetrievalResults" --> E["FormatAsInformationTag"]
    E --> F["LLMGeneratesAction"]
    F -- "Prediction: <answer>final answer</answer>" --> G["execute_predictions"]
    G --> H["FinalAnswer"]
    H --> I["compute_score_em"]
    I --> J["RewardSignal"]
```
Sources: [examples/search-r1/generate_with_search.py:13-293](), [examples/search-r1/qa_em_format.py:21-183]()

## Strands-SGLang Integration

The `strands_sglang` integration connects `slime` with the `strands-sglang` scaffolding extension for agentic RL training [examples/README.md:19]().

### Key Features
*   **TITO (Tokens In, Tokens Out)**: Captures exact token IDs during generation without retokenization drift [examples/strands_sglang/README.md:13-18]().
*   **`Rollout` Tracker**: Automatically tracks `loss_mask` via `model.rollout` [examples/strands_sglang/README.md:16]().
*   **`ToolLimiter`**: Provides iteration limits for trajectory truncation [examples/strands_sglang/README.md:17]().
*   **`SubprocessInterpreter`**: Vendored execution environment for running model-generated Python code in a local subprocess [examples/strands_sglang/subprocess_interpreter.py:61-116]().

Sources: [examples/strands_sglang/generate_with_strands.py:41-87](), [examples/strands_sglang/subprocess_interpreter.py:61-116]()

## Multi-Task Evaluation and Reward Modeling

`slime` provides specialized reward models for verifying mathematical answers and instruction-following constraints in multi-task workflows. Evaluation is configured via YAML configuration files [examples/eval_multi_task/multi_task.yaml:1-17]().

### Reward Model Hub (`rm_hub`)
The reward model hub contains logic for grading specific dataset types, selected via `--rm-type` [examples/eval_multi_task/multi_task.sh:46-46]().

| Reward Function | Configuration Key | Purpose |
| :--- | :--- | :--- |
| `gpqa` | `rm_type: gpqa` | Scorer for GPQA multiple-choice evaluation datasets [examples/eval_multi_task/multi_task.yaml:10-13](). |
| `ifbench` | `rm_type: ifbench` | Scores model responses using official IFBench instruction-following rules [slime/rollout/rm_hub/ifbench.py:154-170](). |
| `deepscaler` | `rm_type: deepscaler` | Reward model utility used for mathematical answer verification [examples/eval_multi_task/multi_task.yaml:8-8](). |

Sources: [examples/eval_multi_task/multi_task.yaml:1-17](), [examples/eval_multi_task/multi_task.sh:40-55](), [slime/rollout/rm_hub/ifbench.py:154-170]()

### IFBench Integration
When `ifbench` is specified, `slime/rollout/rm_hub/ifbench.py` handles scoring environment setup:
1.  **Repository Management**: Automatically clones the official [IFBench](https://github.com/allenai/IFBench.git) repository if not present [slime/rollout/rm_hub/ifbench.py:19-44]().
2.  **Dependency Injection**: Installs requirements specified in `examples/eval_multi_task/requirements_ifbench.txt` using a sentinel file [slime/rollout/rm_hub/ifbench.py:47-66]().
3.  **Strict Scoring**: Uses `evaluation_lib.test_instruction_following_strict` via `compute_ifbench_reward` to return a binary score [slime/rollout/rm_hub/ifbench.py:131-170]().

Title: "Natural Language Space to Evaluation Entity Space Transition for IFBench"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["ModelResponse"] --> B["compute_ifbench_reward"]
    end

    subgraph EvaluationEntitySpace
        B --> C["_build_input_example"]
        C --> D["evaluation_lib.test_instruction_following_strict"]
        D --> E["InstructionFollowingResult"]
        E --> F["BinaryRewardComputation"]
    end

    subgraph EnvironmentSetup
        G["_ensure_ifbench_repo"] --> H["_ensure_ifbench_dependencies"]
        H --> I["importlib.import_module"]
    end
```
Sources: [slime/rollout/rm_hub/ifbench.py:1-170](), [examples/eval_multi_task/requirements_ifbench.txt:1-6]()

## Training Workflows for Tool Use

### Tau-Bench Agent Integration
The `tau-bench` examples demonstrate how to integrate `slime` with agent environments for tool-use training.

*   **`TrainableAgentMixin`**: Extends the base `tau-bench` agent with asynchronous LLM interaction capabilities using SGLang servers [examples/tau-bench/trainable_agents.py:68-74]().
*   **`asolve` method**: Orchestrates agent-environment interaction, maintaining conversation history and tracking metadata [examples/tau-bench/trainable_agents.py:177-199]().
*   **Tool Call Reformulation**: Adapts tool call instructions for the `tau-bench` environment [examples/tau-bench/trainable_agents.py:76-90]().
*   **Token Delta Calculation**: The `get_token_delta` function calculates tokens and loss masks contributed by the last chat message, handling cases where chat templates rewrite history [examples/tau-bench/token_delta.py:4-58](). Tested in `tests/test_tau_bench_token_delta.py` [tests/test_tau_bench_token_delta.py:73-183]().

Sources: [examples/tau-bench/trainable_agents.py:68-199](), [examples/tau-bench/token_delta.py:4-58](), [tests/test_tau_bench_token_delta.py:73-183]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/patch/latest/megatron.patch](docker/patch/latest/megatron.patch)
- [docker/patch/latest/sglang.patch](docker/patch/latest/sglang.patch)
- [docker/version.txt](docker/version.txt)
- [slime/backends/megatron_utils/actor.py](slime/backends/megatron_utils/actor.py)
- [slime/backends/megatron_utils/data.py](slime/backends/megatron_utils/data.py)
- [slime/backends/megatron_utils/loss.py](slime/backends/megatron_utils/loss.py)
- [slime/backends/megatron_utils/model.py](slime/backends/megatron_utils/model.py)
- [slime/backends/sglang_utils/sglang_engine.py](slime/backends/sglang_utils/sglang_engine.py)
- [slime/ray/rollout.py](slime/ray/rollout.py)
- [slime/rollout/filter_hub/base_types.py](slime/rollout/filter_hub/base_types.py)
- [slime/rollout/sglang_rollout.py](slime/rollout/sglang_rollout.py)
- [slime/utils/arguments.py](slime/utils/arguments.py)
- [slime/utils/ppo_utils.py](slime/utils/ppo_utils.py)
- [slime/utils/types.py](slime/utils/types.py)
- [tests/test_rollout_metrics.py](tests/test_rollout_metrics.py)

</details>



This page defines codebase-specific terms, abbreviations, and architectural concepts used within the `slime` framework. It serves as a technical reference for onboarding engineers to understand the mapping between high-level RL scaling concepts and their specific implementations in code.

## Core System Entities

The following terms describe the primary actors and data structures that drive the rollout-train loop.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Actor** | The policy model being trained (typically via PPO or GRPO). In Megatron, it is managed by `MegatronTrainRayActor`. | [slime/backends/megatron_utils/actor.py:63-63]() |
| **Critic** | The value function model used to estimate returns and reduce variance in advantage computation. | [slime/backends/megatron_utils/actor.py:123-123]() |
| **RolloutManager** | The central orchestrator for data generation. It manages a pool of SGLang engines and handles request routing. | [slime/ray/rollout.py:35-36]() |
| **SGLangEngine** | A Ray actor wrapper around an SGLang HTTP server instance, used for high-throughput inference. | [slime/backends/sglang_utils/sglang_engine.py:132-132]() |
| **Sample** | The basic unit of data, containing a prompt, generated response, logprobs, and associated rewards. | [slime/rollout/sglang_rollout.py:32-32]() |
| **RolloutBatch** | A collection of `Sample` objects generated in one rollout iteration, passed from the RolloutManager to the Trainers. | [slime/backends/megatron_utils/actor.py:39-39]() |
| **ServerGroup** | A group of homogeneous SGLang engines sharing the same configuration (e.g., TP size, worker type). | [slime/backends/sglang_utils/sglang_engine.py:132-147]() |

Sources: [slime/backends/megatron_utils/actor.py:39-123](), [slime/ray/rollout.py:35-36](), [slime/backends/sglang_utils/sglang_engine.py:132-147](), [slime/rollout/sglang_rollout.py:32-32]()

---

## Technical Jargon & Implementation Concepts

### 1. Colocated Mode (`--colocate`)
A resource optimization strategy where training (Megatron) and inference (SGLang) processes share the same physical GPUs. When enabled, `slime` automatically manages memory offloading via `offload_train` and `offload_rollout` and uses tensor-based weight updates for fast intra-node weight synchronization via shared memory pointers.
Sources: [slime/utils/arguments.py:72-101]()

### 2. Weight Backuper (`TensorBackuper`)
A system that maintains multiple versions of model parameters in host memory (CPU). This allows the system to switch between `actor`, `ref` (reference), `teacher`, `old_actor`, and rollout weights without reloading from disk, saving GPU memory by offloading inactive models.
Sources: [slime/backends/megatron_utils/actor.py:128-132]()

### 3. PD Disaggregation (Prefill-Decode)
An SGLang optimization where the "Prefill" phase (processing the prompt) and "Decode" phase (generating tokens) are handled by separate sets of GPUs to optimize throughput. In `slime`, this is managed via `ServerGroup` configurations with specific `worker_type` (`prefill` or `decode`).
Sources: [slime/backends/sglang_utils/sglang_engine.py:46-48](), [slime/backends/sglang_utils/sglang_engine.py:132-144]()

### 4. THD vs BSHD Formats
These refer to the memory layout of sequences in the Megatron backend:
*   **THD**: `[Total_tokens, Heads, Dim]`. Used for variable-length sequence packing via `PackedSeqParams` to avoid padding waste. `slime` uses this by default for RL efficiency, often combined with `allgather_cp` for DSA (Distributed Sequence Attention).
*   **BSHD**: `[Batch, SeqLen, Heads, Dim]`. Traditional padded format where every sequence in a batch is padded to the maximum length.
Sources: [slime/backends/megatron_utils/data.py:15-27](), [slime/backends/megatron_utils/data.py:107-114]()

### 5. Context Parallelism (CP) Slicing
Methods to handle sequence parallelism during training. `slice_log_prob_with_cp` splits tensors according to the CP rank to ensure each GPU only processes its assigned chunk of the sequence. `allgather_cp` (DSA mode) gathers the full sequence before attention computation.
Sources: [slime/backends/megatron_utils/actor.py:43-43](), [slime/backends/megatron_utils/loss.py:33-38]()

### 6. MBridge (Megatron-Bridge)
A specialized conversion layer that bridges Megatron-LM's distributed checkpoint format with HuggingFace-compatible formats used by SGLang. It handles parameter mapping for complex architectures.
Sources: [slime/backends/megatron_utils/actor.py:45-45]()

Sources: [slime/utils/arguments.py:72-101](), [slime/backends/megatron_utils/actor.py:43-132](), [slime/backends/megatron_utils/data.py:15-114](), [slime/backends/megatron_utils/loss.py:33-38](), [slime/backends/sglang_utils/sglang_engine.py:46-144]()

---

## Data Flow & Entity Mapping

The following diagram bridges the gap between high-level natural language concepts and specific classes/functions in the `slime` codebase.

Title: "Natural Language to Code Entity Mapping for Training and Rollout"
```mermaid
graph TD
    NL_Rollout[""Natural Language: Rollout Orchestrator""] --> Code_RolloutManager[""RolloutManager (slime.ray.rollout.RolloutManager)""]
    NL_Engine[""Natural Language: Inference Engine""] --> Code_SGLangEngine[""SGLangEngine (slime.backends.sglang_utils.sglang_engine.SGLangEngine)""]
    NL_Trainer[""Natural Language: Megatron Actor Trainer""] --> Code_Actor[""MegatronTrainRayActor (slime.backends.megatron_utils.actor.MegatronTrainRayActor)""]
    NL_DataIter[""Natural Language: Data Iterator Pipeline""] --> Code_DataIter[""DataIterator (slime.backends.megatron_utils.data.DataIterator)""]
    NL_Loss[""Natural Language: Advantage & Loss Computation""] --> Code_Loss[""compute_advantages_and_returns (slime.backends.megatron_utils.loss.compute_advantages_and_returns)""]

    Code_RolloutManager --> Code_SGLangEngine
    Code_RolloutManager --> Code_Actor
    Code_Actor --> Code_DataIter
    Code_DataIter --> Code_Loss

    subgraph "Natural Language Space"
        NL_Rollout
        NL_Engine
        NL_Trainer
        NL_DataIter
        NL_Loss
    end

    subgraph "Code Entity Space"
        Code_RolloutManager
        Code_SGLangEngine
        Code_Actor
        Code_DataIter
        Code_Loss
    end
```
Sources: [slime/ray/rollout.py:35-36](), [slime/backends/sglang_utils/sglang_engine.py:132-132](), [slime/backends/megatron_utils/actor.py:63-63](), [slime/backends/megatron_utils/data.py:167-167](), [slime/backends/megatron_utils/loss.py:48-48]()

---

## Weight Synchronization Concepts

Weight synchronization is critical in RL scaling to ensure the Rollout engines are using the latest policy.

| Term | Implementation Detail | Code Pointer |
|:---|:---|:---|
| **UpdateWeightFromTensor** | Used in `--colocate` mode. Pulls weights directly from the Ray Actor's memory. | [slime/backends/megatron_utils/actor.py:153-159]() |
| **UpdateWeightFromDistributed** | Used in distributed mode. Synchronizes weights across different GPU pools via NCCL communication. | [slime/utils/arguments.py:150-164]() |
| **UpdateWeightFromDisk** | Writes a complete HF checkpoint to a shared directory for engines to reload. | [slime/utils/arguments.py:150-164]() |

Title: "Weight Synchronization Natural Language to Code Mapping"
```mermaid
graph LR
    NL_WeightSync[""Natural Language: Weight Update Manager""] --> Code_Updater[""create_weight_updater (slime.backends.megatron_utils.actor.create_weight_updater)""]
    NL_Backuper[""Natural Language: Weight Backup Storage""] --> Code_Backuper[""TensorBackuper (slime.backends.megatron_utils.actor.TensorBackuper)""]
    NL_RolloutServer[""Natural Language: Rollout Engine Loader""] --> Code_Engine[""SGLangEngine (slime.backends.sglang_utils.sglang_engine.SGLangEngine)""]

    Code_Backuper --> Code_Updater
    Code_Updater --> Code_Engine

    subgraph "Natural Language Space"
        NL_WeightSync
        NL_Backuper
        NL_RolloutServer
    end

    subgraph "Code Entity Space"
        Code_Updater
        Code_Backuper
        Code_Engine
    end
```
Sources: [slime/backends/megatron_utils/actor.py:128-159](), [slime/utils/arguments.py:150-164](), [slime/backends/sglang_utils/sglang_engine.py:132-132]()

---

## Abbreviations Summary

*   **CP**: Context Parallelism (Megatron-LM feature for long sequences, handled in `slime` via `slice_log_prob_with_cp` and `allgather_cp` modes). [slime/backends/megatron_utils/actor.py:115-116]()
*   **TP**: Tensor Parallelism. [slime/backends/megatron_utils/actor.py:115-115]()
*   **DP**: Data Parallelism. [slime/backends/megatron_utils/actor.py:115-115]()
*   **EP**: Expert Parallelism (for MoE models). [slime/utils/arguments.py:40-43]()
*   **GAE**: Generalized Advantage Estimation. [slime/backends/megatron_utils/loss.py:48-48]()
*   **GRPO**: Group Relative Policy Optimization. [slime/backends/megatron_utils/loss.py:24-24]()
*   **REINFORCE++**: An RL algorithm variant supported in the loss computation. [slime/backends/megatron_utils/loss.py:26-26]()
*   **NSA**: Non-Sequential Attention (SGLang optimization for long context). [docker/patch/latest/sglang.patch:24-25]()
*   **QAT**: Quantization Aware Training (specifically INT4 QAT support for Megatron models). [slime/utils/arguments.py:140-148]()
*   **MLA**: Multi-head Latent Attention (architecture used in DeepSeek/GLM5). [docker/patch/latest/sglang.patch:24-25]()
*   **MTP**: Multi-Token Prediction (supported via Megatron and SGLang). [slime/backends/megatron_utils/actor.py:63-71]()
*   **VLM**: Vision Language Model (supported via `multimodal_train_inputs`). [slime/backends/megatron_utils/data.py:152-152]()
*   **OPSM**: Off-Policy Sequence Masking (A technique to handle distribution shift in RL). [slime/utils/ppo_utils.py:21-21]()
*   **CISPO**: Conservative Importance Sampling Policy Optimization (mini-batch RL loss variant). [slime/utils/ppo_utils.py:19-20]()
*   **GDN**: Gated Delta Net (Hybrid attention layer used in Qwen linear-attention layers). [slime/utils/arguments.py:121-125]()
*   **OPD**: On-Policy Distillation. A mechanism to distill knowledge from a teacher model during RL. [slime/backends/megatron_utils/actor.py:70-70]()

Sources: [slime/backends/megatron_utils/actor.py:63-116](), [slime/backends/megatron_utils/loss.py:24-48](), [slime/utils/arguments.py:40-148](), [slime/utils/ppo_utils.py:19-21](), [slime/backends/megatron_utils/data.py:152-152](), [docker/patch/latest/sglang.patch:24-25]()