<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 6 Training Engines · fetched 2026-11-19 -->

# Training Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/models/test_engine.py](tests/models/test_engine.py)
- [tests/special_e2e/run_ppo_trainer_megatron.sh](tests/special_e2e/run_ppo_trainer_megatron.sh)
- [verl/trainer/config/engine/megatron.yaml](verl/trainer/config/engine/megatron.yaml)
- [verl/workers/engine/base.py](verl/workers/engine/base.py)
- [verl/workers/engine/fsdp/transformer_impl.py](verl/workers/engine/fsdp/transformer_impl.py)
- [verl/workers/engine/megatron/transformer_impl.py](verl/workers/engine/megatron/transformer_impl.py)
- [verl/workers/engine_workers.py](verl/workers/engine_workers.py)
- [verl/workers/engine_workers_tinker.py](verl/workers/engine_workers_tinker.py)

</details>



## Purpose and Scope

Training engines provide the abstraction layer between model training logic and distributed execution strategies. An engine encapsulates a PyTorch model, optimizer, learning rate scheduler, and distributed training primitives (data parallelism, model parallelism, sequence parallelism) behind a unified interface defined by `BaseEngine` at [verl/workers/engine/base.py:30-36]().

This page documents:
- The `BaseEngine` abstract interface and common operations (`forward_backward_batch`, `train_batch`, `infer_batch`) at [verl/workers/engine/base.py:30-181]()
- Concrete distributed training backends: FSDP, Megatron, TorchTitan, VeOmni, Automodel, MindSpeed, Megatron Lite, and FSDP-Turbo
- Weight synchronization contracts via `BaseEngine` shard specifications at [verl/workers/engine/base.py:171-181]()

As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages ([Engine Abstraction](#6.1) through [Model Extension Guide](#6.10)).

Sources: [verl/workers/engine/base.py:30-181]()

---

## Engine Architecture Overview

The training engine layer bridges worker orchestration (`TrainingWorker` at [verl/workers/engine_workers.py:112-117]()) and specific distributed training libraries (PyTorch FSDP/FSDP2, Megatron-Core, TorchTitan).

### System Component Diagram
The following diagram illustrates the relationship between the abstract engine layer and its concrete implementations, bridging natural language concepts to code entities in `verl/workers/engine/` and `verl/workers/engine_workers.py`.

Title: "EngineClassHierarchyAndComponents"
```mermaid
graph TB
    subgraph Engine_Abstraction_Layer ["Engine Abstraction Layer"]
        BaseEngine["BaseEngine (verl/workers/engine/base.py)"]
    end

    subgraph Concrete_Implementations ["Concrete Implementations"]
        FSDPEngine["FSDPEngine (verl/workers/engine/fsdp/transformer_impl.py)"]
        MegatronEngine["MegatronEngine (verl/workers/engine/megatron/transformer_impl.py)"]
        VeOmniEngine["VeOmniEngine (verl/workers/engine/veomni/transformer_impl.py)"]
        FSDPTurboEngine["FSDPTurboEngine (verl/workers/engine/fsdp/fsdp_turbo_impl.py)"]
        TorchTitanEngine["TorchTitanEngine (verl/workers/engine/torchtitan/transformer_impl.py)"]
        AutomodelEngine["AutomodelEngine (verl/workers/engine/automodel/transformer_impl.py)"]
        MindspeedEngine["MindspeedEngine (verl/workers/engine/mindspeed/transformer_impl.py)"]
    end

    subgraph Worker_Space ["Worker Space"]
        TrainingWorker["TrainingWorker (verl/workers/engine_workers.py)"]
    end

    BaseEngine -.->|"implements"| FSDPEngine
    BaseEngine -.->|"implements"| MegatronEngine
    BaseEngine -.->|"implements"| VeOmniEngine
    BaseEngine -.->|"implements"| FSDPTurboEngine
    BaseEngine -.->|"implements"| TorchTitanEngine
    BaseEngine -.->|"implements"| AutomodelEngine
    BaseEngine -.->|"implements"| MindspeedEngine

    TrainingWorker -->|"uses"| BaseEngine
```

Sources: [verl/workers/engine/base.py:30-181](), [verl/workers/engine_workers.py:112-165]()

---

## BaseEngine Interface

The `BaseEngine` abstract class at [verl/workers/engine/base.py:30-181]() defines the core interface for all training engines, ensuring a consistent API for model updates regardless of the underlying parallelism strategy.

### Core Operations
- **Initialization**: `initialize()` instantiates or loads the model, optimizer, and learning rate scheduler [verl/workers/engine/base.py:38-44]().
- **Context Modes**: `train_mode()` and `eval_mode()` handle training and evaluation context switches [verl/workers/engine/base.py:58-76]().
- **Batch Processing**: `train_batch()` and `infer_batch()` execute forward-backward passes and optimization steps [verl/workers/engine/base.py:113-149]().

For details on the interface design and common operations, see [Engine Abstraction](#6.1).

Sources: [verl/workers/engine/base.py:30-181]()

---

## Concrete Engine Backends

Verl supports multiple distributed training backends suited for different hardware topologies and model architectures.

### 6.2 FSDP Engine
The `FSDPEngine` utilizes PyTorch's Fully Sharded Data Parallelism. It supports parameter and optimizer offloading, Ulysses sequence parallelism, and QAT (Quantization-Aware Training) integration [verl/workers/engine/fsdp/transformer_impl.py:115-120]().
For details, see [FSDP Engine](#6.2).

Sources: [verl/workers/engine/fsdp/transformer_impl.py:115-120]()

### 6.3 Megatron Engine
The `MegatronEngine` integrates Megatron-Core to support Tensor Parallelism (TP), Pipeline Parallelism (PP), Expert Parallelism (EP), and Context Parallelism (CP) via `mbridge`.
For details, see [Megatron Engine](#6.3).

Sources: [verl/workers/engine_workers.py:68-91]()

### 6.4 TorchTitan Engine
The `TorchTitanEngine` provides support for FSDP2 combined with TP and PP, along with context parallelism and activation offloading.
For details, see [TorchTitan Engine](#6.4).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.5 VeOmni Engine
The `VeOmniEngine` is specialized for multimodal training, handling complex input transformations and MoE parameter layouts.
For details, see [VeOmni Engine](#6.5).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.6 Automodel Engine
The `AutomodelEngine` (`nemo_automodel`) backend is tailored for SFT and distributed execution.
For details, see [Automodel Engine](#6.6).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.7 MindSpeed Engine
The `MindSpeed Engine` extends `MegatronEngine` for Huawei Ascend NPUs, applying NPU patches and context parallelism via the MindSpeed library.
For details, see [MindSpeed Engine](#6.7).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.8 Megatron Lite Engine
An experimental agent-friendly Megatron training backend for alternative model architectures.
For details, see [Megatron Lite Engine](#6.8).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.9 FSDP-Turbo Engine
The `FSDPTurboEngine` combines FSDP, Expert Parallelism, and Context Parallelism on a single `DeviceMesh`.
For details, see [FSDP-Turbo Engine](#6.9).

Sources: [verl/workers/engine/base.py:30-36]()

### 6.10 Model Extension Guide
A comprehensive guide for integrating new model architectures, covering configuration converters, forward functions, and monkey patching.
For details, see [Model Extension Guide](#6.10).

Sources: [verl/workers/engine/base.py:30-36]()

---

## Weight Synchronization and Delta Engine

Training engines interact with checkpoint managers and synchronization primitives to distribute updated weights to inference replicas efficiently. The shard export functions at [verl/workers/engine/base.py:171-181]() allow engines to operate on local parameter shards.

### Sharded Delta Architecture
The following diagram illustrates the weight synchronization flow using sparse parameter generators, connecting natural language concepts to code entities in `verl/workers/engine/base.py`.

Title: "ShardedDeltaSynchronizationFlow"
```mermaid
graph LR
    subgraph Trainer_Side ["Trainer Side (Sender)"]
        GetShard["get_per_tensor_param_shard (verl/workers/engine/base.py)"]
        EngineImpl["FSDPEngine / MegatronEngine"]
    end

    subgraph Wire ["Wire (NCCL / Checkpoint Engine)"]
        DeltaFlush["CheckpointEngine / DeltaSync"]
    end

    subgraph Rollout_Side ["Rollout Side (Receiver)"]
        DeltaLoader["apply_delta / Weights Receiver"]
    end

    EngineImpl --> GetShard
    GetShard --> DeltaFlush
    DeltaFlush --> DeltaLoader
```

Sources: [verl/workers/engine/base.py:171-181]()

---

