<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 6 Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multi-gpu.qmd](docs/multi-gpu.qmd)
- [src/axolotl/core/trainers/mixins/distributed_parallel.py](src/axolotl/core/trainers/mixins/distributed_parallel.py)
- [src/axolotl/integrations/expert_parallel/args.py](src/axolotl/integrations/expert_parallel/args.py)
- [src/axolotl/integrations/expert_parallel/experts_fn.py](src/axolotl/integrations/expert_parallel/experts_fn.py)
- [src/axolotl/integrations/expert_parallel/shard.py](src/axolotl/integrations/expert_parallel/shard.py)
- [src/axolotl/monkeypatch/accelerate/fsdp2.py](src/axolotl/monkeypatch/accelerate/fsdp2.py)
- [src/axolotl/monkeypatch/accelerate/parallelism_config.py](src/axolotl/monkeypatch/accelerate/parallelism_config.py)
- [tests/core/test_quantized_lora_checkpoint_resume.py](tests/core/test_quantized_lora_checkpoint_resume.py)

</details>



This page provides a high-level overview of the distributed training strategies and synchronization mechanisms available in Axolotl. Axolotl leverages industry-standard backends like PyTorch FSDP, DeepSpeed, and Ray to enable training of large models across multiple GPUs and nodes.

For details, see child pages: [FSDP Setup](#6.1), [DeepSpeed Integration](#6.2), [Ray Distributed Training](#6.3), [Multi-GPU Testing](#6.4), [Distributed Synchronization](#6.5), and [N-D Parallelism](#6.6).

Sources: [docs/multi-gpu.qmd:13-24]()

## Overview of Distributed Strategies

Axolotl supports three primary sharding and parallelism strategies, which are generally mutually exclusive [docs/multi-gpu.qmd:17-19](). These strategies allow for scaling models that exceed the VRAM of a single accelerator.

*   **FSDP (Fully Sharded Data Parallel)**: PyTorch's native implementation for sharding model parameters, gradients, and optimizer states. Axolotl supports FSDP2, with FSDP1 having been removed [docs/multi-gpu.qmd:72-80]().
*   **DeepSpeed**: A powerful optimization library supporting ZeRO stages 1, 2, and 3. Axolotl handles DeepSpeed environment setup and config normalization, supporting various offloading and precision modes [docs/multi-gpu.qmd:30-62]().
*   **DDP (Distributed Data Parallel)**: The default PyTorch parallelism implementation used if neither FSDP nor DeepSpeed is configured [docs/multi-gpu.qmd:21-23]().

### Advanced Parallelism Layers
In addition to data parallelism, Axolotl supports N-Dimensional parallelism by layering the following:
*   **Sequence Parallelism (SP)**: Splits long sequences across multiple GPUs via `ring-flash-attention` [docs/multi-gpu.qmd:27-27]()
*   **Tensor Parallelism (TP)**: Can be combined with FSDP2 for large-scale training using `DeviceMesh` [src/axolotl/monkeypatch/accelerate/parallelism_config.py:170-174]()
*   **Expert Parallelism (EP)**: Integrates expert-parallel placement inside the data-parallel group [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-8]()

Sources: [docs/multi-gpu.qmd:17-29](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-8]()

## Distributed Training Architecture

The transition from a single-device setup to a distributed environment involves several key components across orchestration, patching, and synchronization modules.

### System Mapping: Logic to Code

The following diagram maps high-level distributed concepts to the specific code entities that implement them.

**Diagram: Distributed Logic to Code Entity Mapping**
```mermaid
graph TD
    OrchestrationLayer["OrchestrationLayer"] --> Config["YAMLConfig"]
    Config --> DistState["init_distributed_state"]
    DistState --> PState["PartialState"]
    
    ExecutionLayer["ExecutionLayer"] --> FSDP_Schema["FSDPConfig"]
    FSDP_Schema --> FSDP_Logic["shard_norms_fp32"]
    Trainer["setup_trainer"] --> DistParallelMixin["DistributedParallelMixin"]
    
    SynchronizationUtilities["SynchronizationUtilities"] --> Barrier["barrier"]
    SynchronizationUtilities --> Broadcast["broadcast_dict"]
    SynchronizationUtilities --> Gather["gather_scalar_from_all_ranks"]

    DistState -.-> [src/axolotl/utils/distributed.py:50-59]()
    FSDP_Logic -.-> [src/axolotl/utils/fp32_norms.py:15-15]()
    DistParallelMixin -.-> [src/axolotl/core/trainers/mixins/distributed_parallel.py:20-20]()
```
Sources: [src/axolotl/utils/distributed.py:50-59](), [src/axolotl/utils/fp32_norms.py:15-15](), [src/axolotl/core/trainers/mixins/distributed_parallel.py:20-20]()

## Key Distributed Components

### 1. FSDP Setup
Axolotl provides a robust schema for FSDP via `FSDPConfig` [docs/multi-gpu.qmd:84-93](). It handles FSDP2 migration, sharded state dict checkpointing, and advanced features like `fp32_norms` to maintain stability [docs/multi-gpu.qmd:72-80](), [src/axolotl/monkeypatch/accelerate/fsdp2.py:1-154]().
For details, see [FSDP Setup](#6.1).

### 2. DeepSpeed Integration
DeepSpeed integration allows using various ZeRO stages to offload optimizer states and parameters to CPU. Axolotl provides default configurations for ZeRO 1, 2, and 3, including variants with CPU offloading and `torch.compile` support [docs/multi-gpu.qmd:52-62](), [src/axolotl/core/trainers/mixins/distributed_parallel.py:52-83]().
For details, see [DeepSpeed Integration](#6.2).

### 3. Ray Distributed Training
Ray Train integration allows for multi-node setup using the `TorchTrainer` interface. This is particularly useful for complex orchestration where Axolotl is part of a larger pipeline.
For details, see [Ray Distributed Training](#6.3).

### 4. Distributed Synchronization
Axolotl provides utilities in `src/axolotl/utils/distributed.py` to handle cross-process communication. These ensure that tasks like dataset downloading or model saving are synchronized via barriers or performed only on the main process.

**Diagram: Process Synchronization Flow**
```mermaid
sequenceDiagram
    participant P0 as "MainProcessRank0"
    participant Pn as "WorkerProcessRankN"
    participant DS as "PartialState"

    Note over P0,Pn: init_distributed_state
    P0->>DS: is_main_process_True
    Pn->>DS: is_main_process_False

    rect gray
    Note right of P0: zero_first
    P0->>P0: prepare_datasets
    end

    Pn->>Pn: barrier
    P0->>P0: barrier

    Note over P0,Pn: TrainingLoopStarts
    P0->>Pn: broadcast_dict
```
Sources: [src/axolotl/utils/distributed.py:50-138]()

For details, see [Distributed Synchronization](#6.5).

### 5. N-D Parallelism
Axolotl supports composing multiple parallelism strategies (TP + CP + EP + FSDP) via `ParallelismConfig` extensions and device meshes [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-24](), [src/axolotl/integrations/expert_parallel/args.py:20-55]().
For details, see [N-D Parallelism](#6.6).

## Multi-GPU Testing Infrastructure
Distributed training logic is validated using multi-GPU E2E testing suites on Modal runners, covering FSDP, DeepSpeed, and expert parallel configurations [docs/multi-gpu.qmd:1-204]().
For details, see [Multi-GPU Testing](#6.4).

## Summary Table: Distributed Configs

| Feature | YAML Config Key | Code Reference |
| :--- | :--- | :--- |
| **FSDP Version** | `fsdp_version` | [docs/multi-gpu.qmd:85-85]() |
| **FSDP Config** | `fsdp_config` | [docs/multi-gpu.qmd:86-86]() |
| **DeepSpeed** | `deepspeed` | [docs/multi-gpu.qmd:37-37]() |
| **Expert Parallel Size** | `expert_parallel_size` | [src/axolotl/integrations/expert_parallel/args.py:23-23]() |
| **Parallelism Mesh Order** | `MESH_ORDER` | [src/axolotl/monkeypatch/accelerate/parallelism_config.py:24-24]() |

Sources: [docs/multi-gpu.qmd:37-86](), [src/axolotl/integrations/expert_parallel/args.py:23-23](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:24-24]()

---

