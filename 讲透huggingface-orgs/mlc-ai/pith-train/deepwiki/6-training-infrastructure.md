<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/pith-train · page 6 Training Infrastructure · fetched 2026-11-18 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pithtrain/modules/training.py](pithtrain/modules/training.py)
- [pithtrain/tasks/pretrain_lm.py](pithtrain/tasks/pretrain_lm.py)

</details>



The training infrastructure in PithTrain provides the orchestration layer that connects the model architecture and distributed engine to the data and logging systems. It manages the lifecycle of a training run, including data ingestion with context-parallel sharding, MoE-specific load balancing, distributed checkpointing, and performance monitoring.

The core of this infrastructure is built on a **Configuration (Cfg) and Context (Ctx)** pattern, where static settings are defined in `SlottedDefault` dataclasses and runtime state is held in corresponding context objects.

### System Overview

The training infrastructure is composed of four primary subsystems:

| Subsystem | Primary Responsibility | Key Entities |
| :--- | :--- | :--- |
| **Training Loop** | Orchestrates the step execution, gradient clipping, and optimization. | `pretrain_lm.py`, `TrainingCtx` |
| **MoE Load Balancing** | Manages expert utilization and auxiliary loss injection. | `MoELoadBalanceLossTracker`, `make_load_balance_loss_fn` |
| **Data Pipeline** | Handles mmap-backed sequence loading and zigzag CP sharding. | `MemmapDataset`, `get_global_batch` |
| **Checkpointing** | Provides reshardable, PP-independent state saving and loading. | `AppState`, `to_canonical_model` |

### Code Entity Relationship

The following diagram illustrates how the training task (`pretrain_lm.py`) composes various infrastructure modules to execute a training step.

**Training Infrastructure Composition**
```mermaid
graph TD
    subgraph "Task Layer"
        Task["pretrain_lm.py"]
    end

    subgraph "Infrastructure Modules"
        DL["dataset.py<br/>(MemmapDataset)"]
        LB["load_balance.py<br/>(MoELoadBalanceLossTracker)"]
        CKP["checkpoint.py<br/>(to_canonical_model)"]
        TR["training.py<br/>(TrainingCtx)"]
    end

    subgraph "Execution Flow"
        Task -->|"1. Load Data"| DL
        Task -->|"2. Track MoE"| LB
        Task -->|"3. Save/Load"| CKP
        Task -->|"4. Step Logic"| TR
    end

    style Task stroke-width:2px
```
Sources: [pithtrain/tasks/pretrain_lm.py:42-68](), [pithtrain/modules/training.py:176-193]()

---

### [Training Loop and Pretraining Task](#6.1)

The training loop is centered around `pretrain_lm.py`, which implements the `get_global_batch` logic and the high-level `train` function. It handles the complexities of **Zigzag Context Parallel (CP) sharding**, where global sequences are split into blocks and assigned to ranks to balance causal attention workloads [pithtrain/tasks/pretrain_lm.py:93-104]().

The loop manages:
* **Gradient Clipping**: A custom `clip_grad_norm_` function that performs an all-reduce across both FSDP and Pipeline Parallel groups [pithtrain/tasks/pretrain_lm.py:135-163]().
* **Context Management**: Uses `training_context`, `distributed_context`, and `logging_context` to ensure clean initialization and teardown of hardware resources [pithtrain/tasks/pretrain_lm.py:35-38]().

For details, see [Training Loop and Pretraining Task](#6.1).

### [MoE Load Balance Loss](#6.2)

For Mixture-of-Experts (MoE) models, PithTrain implements sophisticated load balancing to ensure experts are utilized uniformly. The `MoELoadBalanceLossTracker` manages the lifecycle of these losses, while `make_load_balance_loss_fn` supports multiple strategies including micro-batch, global-batch, and sequence-level balancing [pithtrain/modules/training.py:108-119]().

Key features include:
* **Gradient Injection**: Automated injection of auxiliary losses into the backward pass.
* **Distributed Sync**: Global-batch balancing synchronizes expert frequencies across DP and EP ranks [pithtrain/modules/training.py:114-116]().

For details, see [MoE Load Balance Loss](#6.2).

### [Dataset and Corpus Tokenization](#6.3)

The data pipeline is designed for high-throughput training on large-scale corpora. It utilizes `MemmapDataset` for memory-efficient access to binary-packed tokens [pithtrain/modules/training.py:195-199](). 

The infrastructure supports:
* **ConcatDataset**: Seamlessly combining multiple tokenized sources with deterministic seeding [pithtrain/modules/training.py:198-199]().
* **Tokenization Tasks**: Standardized workflows for preparing DCLM datasets for specific model tokenizers (DeepSeek, Qwen3, GPT-OSS).

For details, see [Dataset and Corpus Tokenization](#6.3).

### [Checkpointing and Checkpoint Conversion](#6.4)

PithTrain uses PyTorch Distributed Checkpoint (DCP) but adds a layer of "canonicalization" to ensure checkpoints are reshardable. The `to_canonical_model` and `to_localized_model` functions strip or restore pipeline-specific prefixes (e.g., `module.{N}.`) so that a model trained with one Pipeline Parallel (PP) degree can be resumed with another [pithtrain/tasks/pretrain_lm.py:185-190]().

The `AppState` class encapsulates the model, optimizer, and scheduler state, ensuring that the training state remains consistent across saves [pithtrain/tasks/pretrain_lm.py:166-179]().

For details, see [Checkpointing and Checkpoint Conversion](#6.4).

---

**Code Entity Map**
```mermaid
graph LR
    subgraph "Data Entities"
        MD["MemmapDataset"]
        CD["ConcatDataset"]
    end

    subgraph "State Entities"
        AS["AppState"]
        TC["TrainingCtx"]
    end

    subgraph "Logic Entities"
        GGB["get_global_batch"]
        MLB["MoELoadBalanceLossTracker"]
    end

    GGB -.-> MD
    AS -.-> TC
    TC -.-> CD
    MLB -.-> TC
```
Sources: [pithtrain/modules/training.py:176-199](), [pithtrain/tasks/pretrain_lm.py:70-126](), [pithtrain/tasks/pretrain_lm.py:166-180]()

---

