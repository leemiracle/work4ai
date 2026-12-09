<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 5 Distributed Training · fetched 2026-11-28 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)

</details>



## Purpose and Scope

This document covers TorchTune's distributed training infrastructure for multi-GPU fine-tuning. It explains the parallelism strategies (FSDP, Tensor Parallelism, Context Parallelism), configuration mechanisms, and state management utilities that enable efficient training across multiple devices.

For specific parallelism strategies and memory optimizations, see [Parallelism Strategies](#5.1) and [Memory Optimizations](#5.2). For checkpoint handling in distributed settings, see [Checkpointing System](#6).

---

## Overview

TorchTune's distributed training system is built on PyTorch's native distributed APIs and supports multi-dimensional parallelism for efficient large model training. The system is designed to work seamlessly with all training recipes (full fine-tuning, LoRA, DPO, QAT, etc.) and provides a unified interface for configuring various parallelism strategies.

### Key Components

| Component | Purpose | Primary File |
|-----------|---------|--------------|
| `ParallelDims` | Configuration object for multi-dimensional parallelism | [torchtune/training/_distributed.py:62-177]() |
| `DeviceMesh` | N-dimensional device organization | [torchtune/training/_distributed.py:92-134]() |
| `shard_model` | Apply FSDP sharding to model | [torchtune/training/_distributed.py:492-576]() |
| `prepare_mha_for_tp` | Prepare attention layers for tensor parallelism | [torchtune/training/_distributed.py:724-784]() |
| `load_from_full_model_state_dict` | Load distributed model from full state dict | [torchtune/training/_distributed.py:336-445]() |

**Sources:** [torchtune/training/_distributed.py:1-1000](), [torchtune/training/__init__.py:1-155]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Recipe Layer"
        RECIPE["Recipe (e.g., FullFinetuneRecipeDistributed)"]
    end
    
    subgraph "Configuration"
        CFG["DictConfig<br/>(YAML Configuration)"]
        PDIMS["ParallelDims<br/>dp_replicate, dp_shard, tp, cp"]
    end
    
    subgraph "Device Organization"
        MESH["DeviceMesh<br/>build_mesh()"]
        SUBMESH["Submeshes<br/>dp, tp, cp, dp_shard_cp"]
    end
    
    subgraph "Model Sharding"
        SHARD["shard_model()<br/>Apply FSDP"]
        TP_PREP["prepare_mha_for_tp()<br/>Scale attention heads"]
        PARALLELIZE["parallelize_module()<br/>Tensor parallel plan"]
    end
    
    subgraph "State Management"
        LOAD_SD["load_from_full_model_state_dict()"]
        SAVE_SD["gather_cpu_state_dict()"]
        OPT_SD["get_full_optimizer_state_dict()"]
    end
    
    subgraph "PyTorch Primitives"
        FSDP["torch.distributed.fsdp<br/>fully_shard()"]
        PG["torch.distributed<br/>ProcessGroup"]
        DTENSOR["DTensor"]
    end
    
    CFG --> RECIPE
    CFG --> PDIMS
    PDIMS --> MESH
    MESH --> SUBMESH
    
    RECIPE --> SHARD
    RECIPE --> TP_PREP
    RECIPE --> PARALLELIZE
    RECIPE --> LOAD_SD
    RECIPE --> SAVE_SD
    RECIPE --> OPT_SD
    
    SHARD --> FSDP
    TP_PREP --> DTENSOR
    PARALLELIZE --> DTENSOR
    MESH --> FSDP
    MESH --> DTENSOR
    
    LOAD_SD --> FSDP
    SAVE_SD --> FSDP
    OPT_SD --> FSDP
    
    FSDP --> PG
    DTENSOR --> PG
```

**Diagram: Distributed Training System Components**

This diagram shows how distributed training configuration flows from YAML configs through `ParallelDims` and `DeviceMesh` to PyTorch's distributed primitives (FSDP, DTensor). Recipes like `FullFinetuneRecipeDistributed` [recipes/full_finetune_distributed.py:53]() or `LoRAFinetuneRecipeDistributed` [recipes/lora_finetune_distributed.py:49]() orchestrate model sharding and state management operations.

**Sources:** [recipes/full_finetune_distributed.py:53-151](), [torchtune/training/_distributed.py:62-177]()

---

## Parallelism Configuration with ParallelDims

The `ParallelDims` [torchtune/training/_distributed.py:62]() dataclass is the central configuration object for multi-dimensional parallelism. It defines how GPUs are organized across different parallelism dimensions.

### ParallelDims Fields

```mermaid
classDiagram
    class ParallelDims {
        +int dp_replicate
        +int dp_shard
        +int tp
        +int cp
        +int world_size
        +_validate()
        +build_mesh(device_type) DeviceMesh
        +bool dp_enabled
        +bool tp_enabled
        +bool cp_enabled
        +int min_seq_len_divisor
    }
    
    class Recipe {
        +ParallelDims parallel_dims
        +DeviceMesh world_mesh
        +setup()
    }
    
    class DeviceMesh {
        +ProcessGroup
        +get_local_rank()
        +size()
    }
    
    Recipe --> ParallelDims
    ParallelDims --> DeviceMesh : builds
```

**Diagram: ParallelDims Class Structure**

**Sources:** [torchtune/training/_distributed.py:62-177]()

### Dimension Semantics

| Dimension | Purpose | Default | Config Key |
|-----------|---------|---------|------------|
| `dp_replicate` | Data parallel replication (FSDP NO_SHARD) | 1 | `data_parallel_replicate_dim` |
| `dp_shard` | Data parallel sharding (FSDP FULL_SHARD) | -1 (inferred) | `data_parallel_shard_dim` |
| `tp` | Tensor parallel degree | 1 | `tensor_parallel_dim` |
| `cp` | Context parallel degree | 1 | `context_parallel_dim` |

The constraint `dp_replicate * dp_shard * tp * cp = world_size` must hold. When `dp_shard=-1`, it is automatically inferred [torchtune/training/_distributed.py:83-85]().

**Sources:** [torchtune/training/_distributed.py:62-90]()

---

## Device Mesh Construction

The `DeviceMesh` [torchtune/training/_distributed.py:31]() organizes GPUs into an N-dimensional grid for multi-dimensional parallelism. It creates submeshes for different parallelism types and initializes all required process groups.

```mermaid
graph TB
    subgraph "Example: 8 GPUs with TP=2, CP=2, DP_SHARD=2"
        MESH["DeviceMesh(dims=[2,2,2], names=['dp_shard','cp','tp'])"]
        
        MESH --> DP_MESH["dp submesh<br/>dims: [dp_shard]<br/>flattened"]
        MESH --> TP_MESH["tp submesh<br/>dims: [tp]"]
        MESH --> CP_MESH["cp submesh<br/>dims: [cp]"]
        MESH --> DPCP_MESH["dp_shard_cp submesh<br/>dims: [dp_shard, cp]<br/>flattened"]
    end
    
    subgraph "GPU Layout"
        G0["GPU 0"] --> G1["GPU 1"]
        G1 --> G2["GPU 2"]
        G2 --> G3["GPU 3"]
        G3 --> G4["GPU 4"]
        G4 --> G5["GPU 5"]
        G5 --> G6["GPU 6"]
        G6 --> G7["GPU 7"]
    end
```

**Diagram: Device Mesh Construction**

The `build_mesh()` [torchtune/training/_distributed.py:92]() method creates submeshes for data loading (`dp`), FSDP sharding (`dp_shard_cp`), and other parallelism dimensions. The `dp_shard_cp` submesh is used for FSDP when context parallelism is enabled [torchtune/training/_distributed.py:127-130]().

**Sources:** [torchtune/training/_distributed.py:92-134]()

---

## Distributed Recipes

TorchTune provides specialized recipes for distributed training. These classes implement the `FTRecipeInterface` [torchtune/recipe_interfaces.py:33]() and handle the complexities of multi-GPU orchestration.

### Supported Distributed Recipes

| Recipe Class | Purpose | Primary File |
|--------------|---------|--------------|
| `FullFinetuneRecipeDistributed` | Standard full parameter fine-tuning | [recipes/full_finetune_distributed.py:53]() |
| `LoRAFinetuneRecipeDistributed` | Parameter-efficient fine-tuning with LoRA | [recipes/lora_finetune_distributed.py:49]() |
| `LoRADPORecipeDistributed` | Preference optimization with LoRA | [recipes/lora_dpo_distributed.py:45]() |
| `QATRecipeDistributed` | Quantization-aware full fine-tuning | [recipes/qat_distributed.py:48]() |
| `QATLoRAFinetuneRecipeDistributed` | Combined QAT and LoRA training | [recipes/qat_lora_finetune_distributed.py:51]() |
| `KDRecipeDistributed` | Knowledge Distillation in distributed settings | [recipes/knowledge_distillation_distributed.py:43]() |

### Recipe Features

Distributed recipes typically support:
- **FSDP**: Sharding of parameters, gradients, and optimizer states [recipes/full_finetune_distributed.py:59]().
- **Activation Checkpointing/Offloading**: Memory-saving techniques that recompute or move activations to CPU [recipes/full_finetune_distributed.py:65-82]().
- **Gradient Accumulation**: Simulating larger batch sizes across multiple steps [recipes/full_finetune_distributed.py:91]().
- **Precision**: Full `fp32` and `bf16` training [recipes/full_finetune_distributed.py:84]().

**Sources:** [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_finetune_distributed.py:49-132]()

---

## State Management in Distributed Training

Managing model and optimizer states across multiple GPUs is handled via specialized utilities in `torchtune.training`.

### Loading and Saving

- `load_from_full_model_state_dict`: Converts a full state dict into a sharded state dict compatible with FSDP models [torchtune/training/_distributed.py:336]().
- `gather_cpu_state_dict`: Collects sharded parameters from all ranks into a full state dict on rank 0 for saving [torchtune/training/_distributed.py:447]().
- `get_full_optimizer_state_dict`: Aggregates sharded optimizer states into a single state dict [torchtune/training/_distributed.py:16]().

```mermaid
graph LR
    FULL_SD["Full State Dict<br/>(all parameters on rank 0)"] --> CONVERT["load_from_full_model_state_dict()"]
    META_SD["Model state_dict()<br/>(meta tensors)"] --> CONVERT
    
    CONVERT --> DTYPE["Convert dtypes"]
    DTYPE --> SET_SD["set_model_state_dict()"]
    SET_SD --> SHARDED["Sharded State Dict<br/>(distributed across ranks)"]
```

**Diagram: State Dict Loading Flow**

**Sources:** [torchtune/training/_distributed.py:336-445](), [torchtune/training/__init__.py:12-30]()

---

## Summary

TorchTune's distributed training infrastructure provides:

1. **Multi-dimensional parallelism** via `ParallelDims` [torchtune/training/_distributed.py:62]() and `DeviceMesh` [torchtune/training/_distributed.py:31]().
2. **Flexible FSDP sharding** with CPU offload and custom shard conditions [torchtune/training/_distributed.py:492]().
3. **Tensor parallelism** for splitting layers across GPUs [torchtune/training/_distributed.py:724]().
4. **Context parallelism** for longer sequences [torchtune/training/_distributed.py:835]().
5. **Distributed-aware recipes** that handle initialization and synchronization [recipes/full_finetune_distributed.py:53]().
6. **Unified State Management** for loading and saving consolidated checkpoints [torchtune/training/_distributed.py:336]().

For deep dives into these specific areas, see the child pages on [Parallelism Strategies](#5.1) and [Memory Optimizations](#5.2).

**Sources:** [torchtune/training/_distributed.py:1-1000](), [recipes/full_finetune_distributed.py:1-1000]()

---

