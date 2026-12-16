<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/nn/external.py](vmoe/nn/external.py)
- [vmoe/nn/vit_moe.py](vmoe/nn/vit_moe.py)
- [vmoe/nn/vit_moe_test.py](vmoe/nn/vit_moe_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

VMoE (Vision Mixture of Experts) is a JAX/Flax framework for training Vision Transformer models with Sparse Mixture of Experts (MoE) layers. This system enables efficient scaling of vision models by conditionally routing inputs to specialized expert sub-networks, reducing computational cost during inference while maintaining model capacity.

This document provides a high-level overview of the VMoE system architecture, its major components, and how they interact. For specific implementation details:
- For model architecture details, see [Model Architecture](#3)
- For training procedures, see [Training System](#4)  
- For distributed execution, see [Distributed Computing](#5)
- For checkpoint management, see [Checkpoint Management](#6)
- For evaluation procedures, see [Evaluation Systems](#7)

**Sources:** [vmoe/train/trainer.py:1-56](), [vmoe/nn/vit_moe.py:1-24](), [vmoe/moe.py:15-28]()

## System Architecture Overview

VMoE consists of six major subsystems that work together to enable distributed training and evaluation of Vision Transformer models with MoE layers:

```mermaid
graph TB
    subgraph "Core Systems"
        Trainer["trainer.py<br/>train_and_evaluate()"]
        Model["vit_moe.py<br/>VisionTransformerMoe"]
        MoE["moe.py<br/>sparse_moe_spmd()"]
    end
    
    subgraph "Support Systems"
        Data["input_pipeline.py<br/>get_datasets()"]
        Partition["partitioning.py<br/>Mesh / PartitionSpec"]
        Ckpt["initialization.py<br/>initialize_from_*()"]
        Eval["evaluator.py / fewshot.py"]
    end
    
    Trainer -->|"creates"| Model
    Trainer -->|"loads"| Data
    Trainer -->|"configures"| Partition
    Trainer -->|"saves/restores"| Ckpt
    Trainer -->|"evaluates"| Eval
    
    Model -->|"uses"| MoE
    Model -->|"uses"| Partition
    
    MoE -->|"uses"| Partition
```

**Sources:** [vmoe/train/trainer.py:689-840](), [vmoe/nn/vit_moe.py:311-383](), [vmoe/moe.py:388-448]()

## Major Subsystems

### 1. Training Orchestration

The `train_and_evaluate()` function in `trainer.py` serves as the main entry point that orchestrates the entire training lifecycle:

| Component | File | Key Functions |
|-----------|------|---------------|
| Main Loop | `trainer.py` | `train_and_evaluate()` |
| Train State | `train_state.py` | `TrainState.create()`, `apply_gradients_and_compute_global_norms()` |
| Train Step | `trainer.py` | `train_step()`, `accumulate_gradients_and_metrics()` |
| Periodic Actions | `periodic_actions.py` | `ReportProgress`, `SingleProcessPeriodicAction` |

**Sources:** [vmoe/train/trainer.py:689-840](), [vmoe/train/trainer.py:650-687](), [vmoe/train/trainer.py:76-131]()

### 2. Model Architecture

The model architecture centers around `VisionTransformerMoe`, which extends the standard Vision Transformer with sparse MoE layers:

```mermaid
graph LR
    Input["Image Input<br/>(B, H, W, C)"]
    PatchEmbed["nn.Conv<br/>patch_size kernel"]
    PosEmb["AddPositionEmbs /<br/>sincos2d"]
    Encoder["EncoderMoe<br/>num_layers blocks"]
    Head["Classification Head<br/>token/gap/map"]
    Output["Logits + Metrics"]
    
    Input --> PatchEmbed
    PatchEmbed --> PosEmb
    PosEmb --> Encoder
    Encoder --> Head
    Head --> Output
    
    subgraph "Encoder Blocks"
        Attn["MultiHeadDotProductAttention"]
        MLP["MlpBlock or MlpMoeBlock"]
    end
    
    Encoder -.->|"contains"| Attn
    Encoder -.->|"contains"| MLP
```

Key classes:
- `VisionTransformerMoe`: Top-level model ([vit_moe.py:311-383]())
- `EncoderMoe`: Transformer encoder with optional MoE layers ([vit_moe.py:186-309]())
- `MlpMoeBlock`: Sparse MoE layer of MLPs ([vit_moe.py:48-124]())
- `EncoderBlock`: Individual transformer block ([vit_moe.py:151-183]())

**Sources:** [vmoe/nn/vit_moe.py:311-383](), [vmoe/nn/vit_moe.py:186-309](), [vmoe/nn/vit_moe.py:48-124]()

### 3. MoE Core Implementation

The MoE system uses SPMD (Single Program Multiple Data) execution to apply different experts in parallel:

```mermaid
graph TB
    Router["Router<br/>NoisyTopExpertsPerItemRouter"]
    Dispatcher["BaseDispatcher<br/>EinsumDispatcher /<br/>ExpertIndicesDispatcher"]
    SparseMoE["sparse_moe_spmd()<br/>Lift transform"]
    Experts["Expert MLPs<br/>vmap over parameters"]
    
    Input["Input Tokens<br/>(G, S, D)"]
    Gates["Gate Scores<br/>(S, E)"]
    Routed["Dispatched Data<br/>(E, G*C, D)"]
    Output["Combined Output<br/>(G, S, D)"]
    
    Input --> Router
    Router --> Gates
    Gates --> Dispatcher
    Dispatcher -->|"dispatch()"| Routed
    Routed --> SparseMoE
    SparseMoE --> Experts
    Experts --> Dispatcher
    Dispatcher -->|"combine()"| Output
```

Core functions:
- `sparse_moe_spmd()`: Lift transform for SPMD execution ([moe.py:388-448]())
- `get_top_experts_per_item_dispatcher()`: Creates dispatcher for routing ([moe.py:267-327]())
- `BaseDispatcher`: Abstract interface for dispatch/combine ([moe.py:50-90]())
- `_dispatch()` / `_receive()`: All-to-all communication primitives ([moe.py:488-519]())

**Sources:** [vmoe/moe.py:388-448](), [vmoe/moe.py:267-327](), [vmoe/moe.py:50-90](), [vmoe/moe.py:488-519]()

### 4. Distributed Computing Infrastructure

The distributed execution system maps logical computation to physical hardware:

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| Hardware Mesh | Physical device layout | `np.ndarray` of `Device` objects |
| Logical Mesh | Named axis abstraction | `jax.sharding.Mesh` with ('expert', 'replica') |
| Partition Spec | Array sharding specification | `jax.sharding.PartitionSpec` |
| Named Sharding | Mesh + Spec combination | `jax.sharding.NamedSharding` |

```mermaid
graph TB
    Devices["jax.devices()"]
    HWMesh["get_hardware_mesh_tpu() /<br/>get_hardware_mesh_other()"]
    LogicalMesh["get_auto_logical_mesh()<br/>Mesh with axis_names"]
    PartSpec["tree_axis_resources_from_regexes()<br/>PartitionSpec per parameter"]
    Pjit["pjit() compilation<br/>with in/out_shardings"]
    
    Devices --> HWMesh
    HWMesh --> LogicalMesh
    LogicalMesh --> PartSpec
    PartSpec --> Pjit
    
    LogicalMesh -.->|"('expert', 'replica')"| PartSpec
```

**Sources:** [vmoe/partitioning.py:117-181](), [vmoe/partitioning.py:223-230](), [vmoe/partitioning.py:233-270](), [vmoe/partitioning.py:359-421]()

### 5. Data Pipeline

The data pipeline provides declarative preprocessing and efficient distributed loading:

```mermaid
graph LR
    Config["dataset config"]
    GetDatasets["get_datasets()"]
    Variants["train / validation / test"]
    ProcessStr["process string<br/>'decode|resize|flip_lr'"]
    Ops["pp_ops functions<br/>decode, resize, etc."]
    Iterator["TfDatasetIterator<br/>with VALID_KEY"]
    
    Config --> GetDatasets
    GetDatasets --> Variants
    Variants --> ProcessStr
    ProcessStr --> Ops
    Ops --> Iterator
```

Key components:
- `get_datasets()`: Creates multiple dataset variants ([input_pipeline.py]())
- `process` string: Declarative preprocessing DSL ([pp_ops.py]())
- `TfDatasetIterator`: Wrapper with validity tracking ([input_pipeline.py]())

**Sources:** [vmoe/data/input_pipeline.py](), [vmoe/data/pp_ops.py]()

### 6. Checkpoint Management

The checkpoint system supports multiple formats and parameter transformations:

```mermaid
graph TB
    subgraph "Initialization Methods"
        InitVMoE["initialize_from_vmoe()"]
        InitViT["initialize_from_vit()"]
        InitOrbax["initialize_from_orbax()"]
    end
    
    subgraph "Mapping System"
        Rules["Rules.parse()"]
        Transforms["Transformations<br/>Reshape, Zoom, Stack"]
        MapState["map_state_dict()"]
    end
    
    subgraph "Checkpoint Formats"
        VMoECkpt["VMoE sharded<br/>.index + .data"]
        ViTCkpt["ViT single file"]
        OrbaxCkpt["Orbax directory"]
    end
    
    VMoECkpt --> InitVMoE
    ViTCkpt --> InitViT
    OrbaxCkpt --> InitOrbax
    
    InitVMoE --> MapState
    InitViT --> MapState
    InitOrbax --> MapState
    
    Rules --> MapState
    Transforms --> MapState
    
    MapState --> TrainState["TrainState"]
```

**Sources:** [vmoe/initialization.py](), [vmoe/checkpoints/partitioned.py](), [vmoe/checkpoints/rules.py]()

### 7. Evaluation Systems

VMoE provides two evaluation modes:

| System | File | Purpose | Key Function |
|--------|------|---------|--------------|
| Multi-Dataset | `evaluator.py` | Standard classification eval | `EvaluateMultipleDatasets` |
| Few-Shot | `fewshot.py` | Transfer learning assessment | `FewShotPeriodicAction` |

Both integrate with the training loop via CLU's `PeriodicAction` interface.

**Sources:** [vmoe/evaluate/evaluator.py](), [vmoe/evaluate/fewshot.py]()

## Core Data Flow

The typical data flow during training follows this sequence:

```mermaid
sequenceDiagram
    participant Iter as Dataset Iterator
    participant Train as train_step()
    participant State as TrainState
    participant Model as VisionTransformerMoe
    participant MoE as sparse_moe_spmd
    participant Experts as Expert MLPs
    
    Iter->>Train: batch (images, labels)
    Train->>Model: apply_fn(params, images)
    Model->>Model: patch embedding
    Model->>Model: position embedding
    loop For each encoder block
        Model->>Model: self-attention
        alt MoE Layer
            Model->>MoE: MlpMoeBlock
            MoE->>MoE: Router creates Dispatcher
            MoE->>Experts: vmap with dispatch
            Experts->>MoE: expert outputs
            MoE->>Model: combine outputs
        else Dense Layer
            Model->>Model: MlpBlock
        end
    end
    Model->>Train: logits, metrics
    Train->>Train: compute loss & gradients
    Train->>State: apply_gradients
    State->>Train: updated state
```

**Sources:** [vmoe/train/trainer.py:650-687](), [vmoe/nn/vit_moe.py:334-383](), [vmoe/moe.py:426-448]()

## Key Configuration Structure

VMoE uses `ml_collections.ConfigDict` for configuration. The typical structure is:

```python
config = {
    'model': {
        'name': 'VisionTransformerMoe',
        'num_classes': 1000,
        'patch_size': (16, 16),
        'hidden_size': 768,
        'encoder': {
            'num_layers': 12,
            'mlp_dim': 3072,
            'num_heads': 12,
            'moe': {
                'layers': (3, 5, 7, 9),  # Which layers use MoE
                'num_experts': 32,
                'group_size': 1024,
                'router': {
                    'num_selected_experts': 2,
                    'dispatcher': {'name': 'einsum'},
                },
            },
        },
    },
    'dataset': { /* ... */ },
    'optimizer': { /* ... */ },
    'params_axis_resources': [ /* PartitionSpec patterns */ ],
}
```

**Sources:** [vmoe/train/trainer.py:232-241](), [vmoe/nn/vit_moe.py:311-326]()

## Entry Points and Main Functions

The following table maps high-level operations to their entry points:

| Operation | Entry Point | File | Line Range |
|-----------|-------------|------|------------|
| Train a model | `train_and_evaluate()` | `trainer.py` | 689-840 |
| Create model | `create_flax_model()` | `trainer.py` | 233-241 |
| Initialize from checkpoint | `initialize_train_state_from_checkpoint()` | `trainer.py` | 502-538 |
| Evaluate model | `EvaluateMultipleDatasets()` | `evaluator.py` | - |
| Few-shot evaluation | `FewShotPeriodicAction()` | `fewshot.py` | - |
| Create mesh | `get_auto_logical_mesh()` | `partitioning.py` | 117-133 |
| Save checkpoint | `create_checkpoint_manager()` | `trainer.py` | 134-165 |

**Sources:** [vmoe/train/trainer.py:689-840](), [vmoe/train/trainer.py:233-241](), [vmoe/train/trainer.py:502-538](), [vmoe/train/trainer.py:134-165](), [vmoe/partitioning.py:117-133]()

## Code Organization

The codebase is organized into the following main modules:

```
vmoe/
├── train/
│   ├── trainer.py              # Main training orchestration
│   ├── train_state.py          # TrainState management
│   └── optimizer.py            # Optimizer creation
├── nn/
│   ├── vit_moe.py             # Vision Transformer + MoE models
│   ├── routing.py             # Router implementations
│   └── models.py              # Model registry
├── moe.py                      # Core MoE SPMD implementation
├── partitioning.py            # Mesh and sharding utilities
├── data/
│   ├── input_pipeline.py      # Dataset loading
│   └── pp_ops.py              # Preprocessing operations
├── evaluate/
│   ├── evaluator.py           # Multi-dataset evaluation
│   └── fewshot.py             # Few-shot evaluation
├── checkpoints/
│   ├── partitioned.py         # Sharded checkpoint I/O
│   ├── serialization.py       # Custom type serialization
│   └── rules.py               # Parameter transformation rules
└── initialization.py          # Multi-format checkpoint loading
```

**Sources:** [vmoe/train/trainer.py:1-16](), [vmoe/nn/vit_moe.py:1-15](), [vmoe/moe.py:1-14](), [vmoe/partitioning.py:1-14]()

## Dependencies and Integration

VMoE builds on several key libraries:

- **JAX**: Core array programming and auto-differentiation
- **Flax**: Neural network library and Linen module system
- **Orbax**: Checkpoint management
- **TensorFlow Datasets (TFDS)**: Data loading
- **CLU**: Common Loop Utilities for training loops and metrics
- **Optax**: Gradient transformations and optimizers

The framework integrates these via:
- `pjit` for parallel compilation ([moe.py:426-448]())
- `NamedSharding` for array placement ([partitioning.py:78-79]())
- `PeriodicAction` for training hooks ([train/periodic_actions.py:28-29]())

**Sources:** [vmoe/train/trainer.py:16-56](), [vmoe/moe.py:1-48](), [vmoe/partitioning.py:64-84]()

---

