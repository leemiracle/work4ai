# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/initialization/initialization.py](vmoe/initialization/initialization.py)
- [vmoe/initialization/initialization_test.py](vmoe/initialization/initialization_test.py)
- [vmoe/initialization/mapping.py](vmoe/initialization/mapping.py)
- [vmoe/initialization/mapping_test.py](vmoe/initialization/mapping_test.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



This page provides practical guides for the three most common VMoE workflows: **training a model from scratch**, **evaluating a trained model**, and **fine-tuning from pre-trained checkpoints**. Each workflow is orchestrated through the `train_and_evaluate()` function in [vmoe/train/trainer.py](), with different configuration options.

For detailed architecture information about the models themselves, see [Model Architecture](#3). For in-depth distributed computing concepts, see [Distributed Computing](#5). For checkpoint format details, see [Checkpoint Management](#6).

---

## Prerequisites

Before starting, ensure you have:

1. **JAX installed** with appropriate accelerator support (TPU/GPU)
2. **VMoE repository cloned** and dependencies installed
3. **Access to datasets** via TensorFlow Datasets or custom builders
4. **Understanding of ml_collections.ConfigDict** for configuration management

The system uses JAX's `pjit` for distributed execution, requiring a device mesh to be configured. All workflows start with a configuration dictionary and call the main training function.

---

## Workflow Overview

The following diagram shows how all three common workflows converge on the same execution path:

```mermaid
graph TB
    subgraph "Entry Points"
        Config["ml_collections.ConfigDict<br/>Configuration"]
        Workdir["workdir: str<br/>Output directory"]
        Writer["MetricWriter<br/>Logging"]
    end
    
    subgraph "Initialization Options"
        FromScratch["From Scratch<br/>config.initialization = None"]
        FromVMoE["From VMoE Checkpoint<br/>initialize_from_vmoe"]
        FromViT["From ViT Checkpoint<br/>initialize_from_vit"]
        FromOrbax["From Orbax Checkpoint<br/>initialize_from_orbax"]
    end
    
    subgraph "Main Execution"
        TrainAndEval["train_and_evaluate()<br/>trainer.py:689"]
        GetDatasets["get_datasets()<br/>input_pipeline.py"]
        CreateModel["create_flax_model()<br/>trainer.py:233"]
        RestoreOrCreate["restore_or_create_train_state()<br/>trainer.py:371"]
        TrainLoop["Training Loop<br/>train_step_pjit"]
        EvalHooks["Evaluation Hooks<br/>EvaluateMultipleDatasets<br/>FewShotPeriodicAction"]
        SaveCkpt["save_checkpoint()<br/>Orbax CheckpointManager"]
    end
    
    Config --> TrainAndEval
    Workdir --> TrainAndEval
    Writer --> TrainAndEval
    
    TrainAndEval --> GetDatasets
    TrainAndEval --> CreateModel
    TrainAndEval --> RestoreOrCreate
    
    FromScratch --> RestoreOrCreate
    FromVMoE --> RestoreOrCreate
    FromViT --> RestoreOrCreate
    FromOrbax --> RestoreOrCreate
    
    RestoreOrCreate --> TrainLoop
    TrainLoop --> EvalHooks
    TrainLoop --> SaveCkpt
    
    style TrainAndEval fill:#f9f9f9,stroke:#333,stroke-width:3px
    style RestoreOrCreate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vmoe/train/trainer.py:689-840](), [vmoe/train/trainer.py:371-440](), [vmoe/initialization/initialization.py:68-267]()

---

## Configuration Structure

All workflows use `ml_collections.ConfigDict` to specify parameters. The configuration has several key sections:

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `dataset` | Data pipeline configuration | `train`, `validation`, `test` variants |
| `model` | Model architecture | `name`, `num_classes`, `encoder` config |
| `optimizer` | Optimization settings | Learning rate, weight decay, schedule |
| `loss` | Loss function | `name` (e.g., 'softmax_xent') |
| `train_steps` or `train_epochs` | Training duration | Integer step count or float epoch count |
| `initialization` | Checkpoint loading (optional) | `name`, checkpoint path, `rules` |
| `save_checkpoint` | Checkpoint saving | `every_steps`, `keep_last` |
| `evaluate` | Standard evaluation | Dataset configs, `every_steps` |
| `fewshot` | Few-shot evaluation (optional) | Dataset list, `shots`, `l2_regs` |
| `params_axis_resources` | Distributed sharding | Regex patterns for parameter partitioning |

**Sources:** [vmoe/train/trainer.py:689-840]()

---

## Workflow 1: Training from Scratch

### Minimal Configuration

```python
config = ml_collections.ConfigDict({
    'dataset': {
        'train': {
            'name': 'imagenet2012',
            'split': 'train',
            'batch_size': 1024,
            'process': 'decode|resize(224)|flip_lr|value_range(-1,1)|onehot(1000)',
        },
        'validation': {
            'name': 'imagenet2012',
            'split': 'validation',
            'batch_size': 1024,
            'process': 'decode|resize(224)|value_range(-1,1)|onehot(1000)',
        },
    },
    'model': {
        'name': 'VisionTransformerMoe',
        'num_classes': 1000,
        'patch_size': (16, 16),
        'encoder': {...},  # See Model Architecture page
    },
    'optimizer': {
        'name': 'adam',
        'learning_rate': 0.001,
    },
    'loss': {'name': 'softmax_xent'},
    'train_epochs': 90,
    'params_axis_resources': [
        ('.*', PartitionSpec('replica')),  # Default: replicate all
    ],
})
```

### Execution Flow

```mermaid
graph LR
    Config["ConfigDict"] --> GetDatasets["get_datasets()"]
    Config --> CreateModel["create_flax_model()"]
    Config --> MakeCreateFn["make_create_train_state_fn()"]
    
    GetDatasets --> TrainIter["Train Iterator"]
    GetDatasets --> EvalIters["Eval Iterators"]
    
    CreateModel --> FlaxModel["Flax Module"]
    FlaxModel --> MakeCreateFn
    
    MakeCreateFn --> InitFn["initialize()"]
    InitFn --> ModelInit["model.init()"]
    InitFn --> TrainState["TrainState.create()"]
    
    TrainState --> TrainLoop["for step in range(...)"]
    TrainIter --> TrainLoop
    
    TrainLoop --> TrainStepPjit["train_step_pjit()"]
    TrainStepPjit --> UpdatedState["Updated TrainState"]
    UpdatedState --> TrainLoop
    
    TrainLoop --> PeriodicSave["Periodic: save_checkpoint()"]
    TrainLoop --> PeriodicEval["Periodic: evaluation_hook()"]
    
    style TrainLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vmoe/train/trainer.py:689-840](), [vmoe/train/trainer.py:331-368](), [vmoe/train/trainer.py:650-686]()

### Key Components

The `train_and_evaluate()` function creates several key objects:

1. **TrainState**: Created via [vmoe/train/trainer.py:331-368]() with:
   - `params`: Model parameters initialized via `model.init()`
   - `tx`: Optimizer (optax.GradientTransform)
   - `opt_state`: Optimizer state
   - `rngs`: PRNGKeys for dropout, etc.
   - `step`: Training step counter

2. **train_step_pjit**: Compiled training function [vmoe/train/trainer.py:753-760]() that:
   - Computes forward pass and loss
   - Computes gradients via `jax.grad`
   - Updates parameters via optimizer
   - Returns updated state and metrics

3. **Periodic Hooks**: Execute at specified intervals:
   - `ReportProgress`: [vmoe/train/periodic_actions.py]()
   - `EvaluateMultipleDatasets`: [vmoe/evaluate/evaluator.py]()
   - `FewShotPeriodicAction`: [vmoe/evaluate/fewshot.py]()
   - `Profile`: Standard profiling

**Sources:** [vmoe/train/trainer.py:689-840]()

For detailed training mechanics, see [Training Loop and Orchestration](#4.1).

---

## Workflow 2: Evaluating a Model

### Configuration for Evaluation Only

To evaluate an existing checkpoint without training:

```python
config = ml_collections.ConfigDict({
    'dataset': {
        'validation': {...},  # As above
        'test': {...},
    },
    'model': {...},  # Must match checkpoint
    'loss': {'name': 'softmax_xent'},
    'train_steps': 1,  # Minimal - just trigger evaluation hooks
    'train_epochs': None,
    'initialization': {
        'name': 'initialize_from_vmoe',
        'prefix': '/path/to/checkpoint',
        'rules': [('(.*)', r'\1')],  # Identity mapping
    },
    'evaluate': {
        'every_steps': 1,  # Evaluate immediately
        'on_steps': [1],
    },
    'save_checkpoint': {
        'every_steps': 999999,  # Don't save
    },
})
```

### Evaluation Hooks

The system supports two evaluation modes:

```mermaid
graph TB
    subgraph "Standard Evaluation"
        EvalMulti["EvaluateMultipleDatasets<br/>evaluator.py:185"]
        EvalStepPjit["eval_step_pjit<br/>Compiled per dataset"]
        EvalState["EvalState<br/>Accumulate: num, correct, loss"]
        EvalStepPjit --> EvalState
        EvalState --> Metrics1["Metrics:<br/>prec@1, loss"]
    end
    
    subgraph "Few-Shot Evaluation"
        FewShot["FewShotPeriodicAction<br/>fewshot.py:187"]
        RepFn["representation_fn<br/>Extract features"]
        LinearReg["Linear Regression<br/>Ridge with eigendecomp"]
        BestL2["_find_best_l2_reg<br/>Ranking-based"]
        RepFn --> LinearReg
        LinearReg --> BestL2
        BestL2 --> Metrics2["Metrics:<br/>fewshot/dataset/Nshot"]
    end
    
    EvalMulti --> MetricWriter["MetricWriter"]
    FewShot --> MetricWriter
    Metrics1 --> MetricWriter
    Metrics2 --> MetricWriter
    
    style EvalMulti fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FewShot fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vmoe/evaluate/evaluator.py:185-284](), [vmoe/evaluate/fewshot.py:187-324]()

For detailed evaluation mechanics, see [Multi-Dataset Evaluation](#7.1) and [Few-Shot Evaluation](#7.2).

---

## Workflow 3: Fine-tuning from Checkpoints

### Initialization System

VMoE supports initializing from three checkpoint formats:

```mermaid
graph TB
    subgraph "Checkpoint Formats"
        VMoECkpt["VMoE Checkpoint<br/>.index + .data shards"]
        ViTCkpt["ViT Checkpoint<br/>Single .npz file"]
        OrbaxCkpt["Orbax Checkpoint<br/>Directory with zarr arrays"]
    end
    
    subgraph "Initialization Functions"
        InitVMoE["initialize_from_vmoe()<br/>initialization.py:205"]
        InitViT["initialize_from_vit()<br/>initialization.py:149"]
        InitOrbax["initialize_from_orbax()<br/>initialization.py:68"]
    end
    
    subgraph "Mapping Process"
        Rules["Rules.parse()<br/>mapping.py:114"]
        MapStateDict["map_state_dict()<br/>mapping.py:86"]
        Transformations["Transformations:<br/>- CopyTransformation<br/>- ReshapeTransformation<br/>- ExpandTileTransformation<br/>- VitZoomTransformation"]
    end
    
    VMoECkpt --> InitVMoE
    ViTCkpt --> InitViT
    OrbaxCkpt --> InitOrbax
    
    InitVMoE --> MapStateDict
    InitViT --> MapStateDict
    InitOrbax --> MapStateDict
    
    Rules --> MapStateDict
    MapStateDict --> Transformations
    Transformations --> TargetState["TrainState<br/>with loaded params"]
    
    style MapStateDict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vmoe/initialization/initialization.py:68-267](), [vmoe/initialization/mapping.py:86-104]()

### Configuration Example: Fine-tuning from ViT

```python
config = ml_collections.ConfigDict({
    'dataset': {...},  # Target dataset
    'model': {...},  # Target model (may differ from source)
    'optimizer': {...},
    'loss': {'name': 'softmax_xent'},
    'train_epochs': 30,
    'initialization': {
        'name': 'initialize_from_vit',
        'filepath': '/path/to/vit_checkpoint.npz',
        'rules': [
            # Map ViT parameter names to VMoE names
            (r'Transformer/posembed_input/pos_embedding', 
             r'params/Encoder/posembed_input/pos_embedding', 
             'vit_zoom', 224, 384),  # Resize position embeddings
            (r'Transformer/encoder_norm/(scale|bias)', 
             r'params/Encoder/encoder_norm/\1'),
            # Expand MLP layers to initialize MoE experts
            (r'Transformer/encoderblock_(\d+)/MlpBlock_0/(Dense_\d+)/(kernel|bias)',
             r'params/Encoder/encoderblock_\1/Moe/Mlp/\2/\3',
             'expand_tile', 0, 8),  # 8 experts
            # Drop unused parameters
            (r'.*head.*', None),
        ],
        'raise_if_target_unmatched': False,  # Some params random init
    },
})
```

### Rule Syntax

Rules are tuples with the following formats:

| Format | Purpose | Example |
|--------|---------|---------|
| `(src_pattern, dst_pattern)` | Rename only | `('foo/(.+)', r'bar/\1')` |
| `(src_pattern, dst_pattern, transform, *args)` | Rename + transform | `('a', 'b', 'expand_tile', 0, 4)` |
| `(src_pattern, None)` | Drop parameter | `('.*head.*', None)` |
| `(src_pattern, dst_pattern, 'stack', axis)` | Stack multiple sources | `(r'expert_(\d+)', 'experts', 'stack', 0)` |

Available transformations (from [vmoe/initialization/rules.py]()):
- `copy`: Identity transformation
- `reshape`: Change shape
- `squeeze`: Remove dimensions
- `expand_tile`: Add dimension and tile
- `vit_zoom`: Resize position embeddings with interpolation
- `stack`: Stack multiple source arrays

**Sources:** [vmoe/initialization/mapping.py:86-104](), [vmoe/initialization/rules.py]()

For comprehensive rule documentation, see [Parameter Mapping Rules](#6.3).

---

## Distributed Execution Setup

All workflows require a device mesh for distributed execution:

```mermaid
graph LR
    Devices["jax.devices()"] --> CreateMesh["partitioning.get_auto_logical_mesh()"]
    CreateMesh --> Mesh["Mesh<br/>axes: ('expert', 'replica')"]
    
    Mesh --> PartSpec1["PartitionSpec for model"]
    Mesh --> PartSpec2["PartitionSpec for data"]
    
    PartSpec1 --> Pjit["pjit.pjit()<br/>Compile with sharding"]
    PartSpec2 --> Pjit
    
    Pjit --> ExecuteOnDevices["Execute on all devices"]
    
    style Mesh fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vmoe/partitioning.py](), [vmoe/train/trainer.py:753-760]()

The `params_axis_resources` configuration section uses regex patterns to specify how model parameters are sharded:

```python
'params_axis_resources': [
    # Replicate most parameters
    ('.*', PartitionSpec('replica')),
    # Shard expert parameters across expert axis
    ('.*expert.*', PartitionSpec('expert', 'replica')),
    # Shard large embeddings
    ('.*embedding.*', PartitionSpec('replica', 'expert')),
]
```

For detailed information, see [Mesh and Partitioning](#5.1).

---

## Common Configuration Patterns

### Training Enhancements

| Enhancement | Config Section | Purpose |
|-------------|----------------|---------|
| Mixup | `mixup` | Data augmentation via example mixing |
| Adversarial training | `adversarial` | PGD adversarial training |
| Gradient accumulation | `microsteps` | Accumulate gradients over multiple batches |

Example with enhancements:

```python
config.mixup = ml_collections.ConfigDict({
    'concentration': 0.2,  # Dirichlet concentration
    'granularity': 'device',  # Per-device mixing
    'size': 2,  # Mix 2 examples
})

config.adversarial = ml_collections.ConfigDict({
    'attack_auxiliary_loss': True,
    'max_epsilon': 0.01,
    'num_updates': 7,  # PGD steps
})

config.microsteps = 4  # Accumulate over 4 micro-batches
```

**Sources:** [vmoe/train/trainer.py:558-637]() (mixup), [vmoe/train/trainer.py:843-888]() (adversarial), [vmoe/train/trainer.py:76-131]() (microsteps)

For details, see [Training Enhancements](#4.3).

---

## Complete Example: Training Command

Given a configuration file `config.py`, the typical usage pattern is:

```python
# In your training script
import jax
from clu import metric_writers
from vmoe import partitioning
from vmoe.train import trainer

# Load configuration
config = load_config()  # Your config loading logic

# Setup device mesh
mesh = partitioning.get_auto_logical_mesh(
    num_expert_partitions=config.get('num_expert_partitions', 1),
    devices=jax.devices())

# Setup metric writer
workdir = '/path/to/workdir'
writer = metric_writers.create_default_writer(
    workdir, just_logging=False)

# Run training
with mesh:
    trainer.train_and_evaluate(
        config=config,
        workdir=workdir,
        mesh=mesh,
        writer=writer)
```

The `train_and_evaluate()` function handles:
1. Dataset creation via `get_datasets()` [vmoe/data/input_pipeline.py]()
2. Model instantiation via `create_flax_model()` [vmoe/train/trainer.py:233-241]()
3. State initialization/restoration via `restore_or_create_train_state()` [vmoe/train/trainer.py:371-440]()
4. Checkpoint management via Orbax [vmoe/train/trainer.py:134-165]()
5. Training loop with periodic evaluation [vmoe/train/trainer.py:822-838]()

**Sources:** [vmoe/train/trainer.py:689-840]()

---

## Next Steps

For more detailed information on each workflow:

- **Training Details**: See [Training a Model](#2.1) for dataset setup, training loop internals, and monitoring
- **Evaluation Details**: See [Evaluating a Model](#2.2) for evaluation metrics, datasets, and batch handling
- **Fine-tuning Details**: See [Fine-tuning from Checkpoints](#2.3) for advanced rule patterns and transformation examples

For understanding the underlying systems:

- **Model Architecture**: [VisionTransformerMoe](#3) and [MoE Layers and Routing](#3.2)
- **Data Pipeline**: [Data Pipeline](#4.2) for preprocessing operations
- **Distributed Computing**: [Mesh and Partitioning](#5.1) for sharding strategies
- **Checkpoints**: [Checkpoint Management](#6) for format details

---

**Sources:** [vmoe/train/trainer.py](), [vmoe/initialization/initialization.py](), [vmoe/initialization/mapping.py](), [vmoe/evaluate/evaluator.py](), [vmoe/evaluate/fewshot.py]()

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/data/input_pipeline.py](vmoe/data/input_pipeline.py)
- [vmoe/data/pp_ops.py](vmoe/data/pp_ops.py)
- [vmoe/data/pp_ops_test.py](vmoe/data/pp_ops_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This page provides a step-by-step guide to training a VMoE model from scratch or resuming training from a checkpoint. It covers the complete training workflow including configuration, dataset setup, model initialization, the training loop, checkpointing, and monitoring.

For information about evaluating an already-trained model, see [Evaluating a Model](#2.2). For fine-tuning from pre-trained checkpoints in different formats, see [Fine-tuning from Checkpoints](#2.3).

## Overview

Training a VMoE model is orchestrated by the `train_and_evaluate()` function in [vmoe/train/trainer.py](). This function coordinates all major subsystems: data loading, model creation, distributed execution, checkpointing, and periodic evaluation.

**Training Flow Diagram**

```mermaid
graph TB
    Config["Configuration<br/>(ml_collections.ConfigDict)"]
    
    subgraph "Initialization Phase"
        LoadData["get_datasets()<br/>Load train/eval datasets"]
        CreateModel["create_flax_model()<br/>VisionTransformerMoe"]
        InitState["restore_or_create_train_state()<br/>TrainState with params"]
        CreateIter["get_dataset_iterator()<br/>Device prefetching"]
    end
    
    subgraph "Training Loop"
        TrainStepFn["train_step()<br/>Compute gradients & update"]
        TrainStepPjit["pjit(train_step)<br/>Compiled for distributed execution"]
        UpdateState["state.apply_gradients_and_compute_global_norms()"]
    end
    
    subgraph "Periodic Actions"
        SaveCkpt["CheckpointManager.save()<br/>Orbax async saving"]
        EvalHook["EvaluateMultipleDatasets<br/>Validation metrics"]
        FewshotHook["FewShotPeriodicAction<br/>Transfer learning metrics"]
        ProgressHook["ReportProgress<br/>Log metrics"]
    end
    
    Config --> LoadData
    Config --> CreateModel
    Config --> InitState
    
    LoadData --> CreateIter
    CreateIter --> TrainStepPjit
    CreateModel --> InitState
    InitState --> TrainStepFn
    
    TrainStepFn --> TrainStepPjit
    TrainStepPjit --> UpdateState
    UpdateState --> SaveCkpt
    UpdateState --> EvalHook
    UpdateState --> FewshotHook
    UpdateState --> ProgressHook
    
    SaveCkpt --> TrainStepPjit
    EvalHook --> TrainStepPjit
    FewshotHook --> TrainStepPjit
    ProgressHook --> TrainStepPjit
```

Sources: [vmoe/train/trainer.py:689-840]()

## Configuration Structure

Training is configured through a `ml_collections.ConfigDict` object with the following key sections:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `dataset` | Dataset specifications | `train`, `validation`, `test` variants with `name`, `split`, `batch_size`, `process` |
| `model` | Model architecture | `name`, `num_experts`, `num_selected_experts`, `encoder` config |
| `optimizer` | Optimization settings | Learning rate schedule, optimizer type, gradient clipping |
| `loss` | Loss function | `name` (e.g., 'softmax_xent', 'ensemble_softmax_xent') |
| `train_steps` or `train_epochs` | Training duration | Number of optimization steps or epochs |
| `params_axis_resources` | Sharding specification | Regex patterns mapping parameters to mesh axes |
| `save_checkpoint` | Checkpoint settings | `every_steps`, `keep_last`, `keep_steps_multiple_of` |
| `initialization` (optional) | Pre-trained initialization | `name`, checkpoint path, mapping rules |
| `evaluate` (optional) | Validation evaluation | `every_steps`, dataset configurations |
| `fewshot` (optional) | Few-shot evaluation | `every_steps`, target datasets, shots configuration |
| `mixup` (optional) | Mixup augmentation | `concentration`, `granularity`, `size` |
| `adversarial` (optional) | Adversarial training | `max_epsilon`, `num_updates` |

Sources: [vmoe/train/trainer.py:689-840]()

## Dataset Preparation

The training system loads datasets using `input_pipeline.get_datasets()`, which returns a dictionary mapping variant names to dataset iterators.

**Dataset Loading Process**

```mermaid
graph LR
    ConfigDataset["config.dataset<br/>{train, validation, ...}"]
    GetDatasets["get_datasets()"]
    
    subgraph "Per Variant Processing"
        GetDataset["get_dataset()<br/>Single variant"]
        Builder["DatasetBuilder<br/>TFDS or custom"]
        ProcessStr["process string<br/>'decode|resize(224)|flip_lr'"]
        PPOps["pp_ops functions<br/>decode, resize, flip_lr, etc"]
        BatchAndPrefetch["batch + prefetch<br/>Per-process batch size"]
    end
    
    Iterators["Dict[str, DatasetIterator]<br/>train, validation, test"]
    
    ConfigDataset --> GetDatasets
    GetDatasets --> GetDataset
    GetDataset --> Builder
    GetDataset --> ProcessStr
    ProcessStr --> PPOps
    Builder --> PPOps
    PPOps --> BatchAndPrefetch
    BatchAndPrefetch --> Iterators
```

### Key Dataset Configuration Parameters

- **`batch_size`**: Global batch size, automatically divided among processes and devices
- **`process`**: Declarative string defining preprocessing operations (e.g., `"decode|resize(224)|flip_lr|value_range(-1,1)|onehot(1000)"`)
- **`cache`**: Optional caching strategy (`'loaded'` or `'batched'`)
- **`shuffle_buffer`**: Size of shuffle buffer for training (default: 50,000)
- **`prefetch`**: Number of batches to prefetch (or `'autotune'`)

The training iterator is created with device prefetching via `get_dataset_iterator()`, which wraps the dataset with `pjit_utils.prefetch_to_device()` for efficient data staging to accelerators.

Sources: [vmoe/train/trainer.py:692-733](), [vmoe/data/input_pipeline.py:41-151]()

## Model Creation

Models are created using `create_flax_model()`, which instantiates a Flax Linen module based on the configuration. The model config must include a `name` field specifying the model class.

```mermaid
graph TB
    ConfigModel["config.model<br/>{name, num_experts, ...}"]
    CreateFlax["create_flax_model()<br/>Parse name and create instance"]
    ParseCall["utils.parse_call()<br/>Parse class name and args"]
    ModelsModule["vmoe.nn.models<br/>VisionTransformerMoe, etc"]
    FlaxModule["nn.Module instance<br/>deterministic=False for training"]
    
    ConfigModel --> CreateFlax
    CreateFlax --> ParseCall
    ParseCall --> ModelsModule
    ModelsModule --> FlaxModule
```

The `deterministic` parameter controls whether dropout and stochastic depth are enabled. It is set to `False` for training and `True` for evaluation.

Sources: [vmoe/train/trainer.py:233-241](), [vmoe/train/trainer.py:714-715]()

## TrainState Initialization

The `TrainState` object encapsulates the complete training state: model parameters, optimizer state, and PRNGKeys. It is created or restored using `restore_or_create_train_state()`.

**TrainState Initialization Flow**

```mermaid
graph TB
    CkptManager["CheckpointManager<br/>Orbax-based"]
    InitFn["make_create_train_state_fn()<br/>Creates initializer"]
    AxisResources["params_axis_resources<br/>Sharding regex patterns"]
    
    RestoreOrCreate["restore_or_create_train_state()"]
    
    CheckLatest{"Latest checkpoint<br/>exists?"}
    
    Restore["Restore from checkpoint<br/>Orbax restore with sharding"]
    
    CheckInit{"initialization config<br/>provided?"}
    
    InitFromCkpt["initialize_train_state_from_checkpoint()<br/>Load pre-trained weights"]
    CreateOrReuse["create_or_reuse_train_state()<br/>Initialize missing parts"]
    
    TrainStateReady["TrainState<br/>params, opt_state, rngs, step"]
    
    CkptManager --> RestoreOrCreate
    InitFn --> RestoreOrCreate
    AxisResources --> RestoreOrCreate
    
    RestoreOrCreate --> CheckLatest
    
    CheckLatest -->|Yes| Restore
    CheckLatest -->|No| CheckInit
    
    CheckInit -->|Yes| InitFromCkpt
    CheckInit -->|No| CreateOrReuse
    
    InitFromCkpt --> CreateOrReuse
    Restore --> TrainStateReady
    CreateOrReuse --> TrainStateReady
```

### TrainState Creation Process

1. **Create initialization function**: `make_create_train_state_fn()` returns a function that:
   - Initializes model parameters using random PRNGKeys
   - Creates optimizer state using the optimizer configuration
   - Bundles everything into a `TrainState` object

2. **Compute sharding specifications**: `tree_axis_resources_from_regexes()` applies regex patterns from `params_axis_resources` to determine how each parameter array should be sharded across devices

3. **Restore or create**:
   - If a checkpoint exists: Restore the complete `TrainState` with proper sharding
   - If `initialization` config provided: Load pre-trained weights (see [Fine-tuning from Checkpoints](#2.3))
   - Otherwise: Initialize from scratch with random parameters

Sources: [vmoe/train/trainer.py:331-368](), [vmoe/train/trainer.py:371-440](), [vmoe/train/trainer.py:714-726]()

## Training Loop

The core training loop executes the following steps for each training iteration:

**Training Step Internals**

```mermaid
graph TB
    Input["Batch<br/>{image, labels}"]
    TrainState1["TrainState(t)"]
    
    subgraph "train_step() function"
        Forward["state.apply_fn()<br/>Forward pass with rngs"]
        Logits["logits, metrics"]
        LossFn["loss_fn(logits, labels)<br/>Compute main_loss"]
        AuxLoss["Add auxiliary_loss<br/>(e.g., MoE load balancing)"]
        TotalLoss["total_loss = main_loss + auxiliary_loss"]
        Backward["jax.grad()<br/>Compute gradients"]
    end
    
    ApplyGrad["state.apply_gradients_and_compute_global_norms()<br/>Update params, opt_state"]
    TrainState2["TrainState(t+1)<br/>Updated params, step++"]
    Metrics["metrics dict<br/>loss, global_norm/*"]
    
    Input --> Forward
    TrainState1 --> Forward
    Forward --> Logits
    Logits --> LossFn
    LossFn --> AuxLoss
    AuxLoss --> TotalLoss
    TotalLoss --> Backward
    Backward --> ApplyGrad
    TrainState1 --> ApplyGrad
    ApplyGrad --> TrainState2
    ApplyGrad --> Metrics
```

### train_step() Function

The `train_step()` function ([vmoe/train/trainer.py:650-686]()) performs one training iteration:

1. **Forward pass**: Applies the model to input images with current parameters and PRNGKeys
2. **Compute metrics**: The model returns auxiliary metrics (e.g., MoE routing statistics)
3. **Compute loss**: Applies the loss function to logits and labels
4. **Add auxiliary loss**: Includes MoE auxiliary loss if present
5. **Backward pass**: Computes gradients via `jax.grad`
6. **Update state**: Applies gradients using the optimizer, updates parameters and optimizer state
7. **Compute global norms**: Calculates gradient and parameter norms for monitoring

### Compilation and Distributed Execution

The `train_step()` function is compiled using `pjit.pjit()` for efficient distributed execution:

```python
train_step_pjit = pjit.pjit(
    fun=train_step_fn,
    out_shardings=(
        jax.tree_util.tree_map(lambda x: x.sharding, train_state),
        None,
    ),
    donate_argnums=(0, 1, 2),
)
```

- **Output sharding**: The updated `TrainState` maintains the same sharding as the input
- **Argument donation**: Enables memory reuse for `state`, `images`, and `labels` arrays

The compiled function is explicitly lowered and compiled before the training loop to measure compilation time.

Sources: [vmoe/train/trainer.py:650-686](), [vmoe/train/trainer.py:753-760](), [vmoe/train/trainer.py:803-807]()

### Main Training Loop

The main loop ([vmoe/train/trainer.py:822-833]()) iterates from `init_step + 1` to `train_steps`:

```python
for step, batch in zip(range(init_step + 1, train_steps + 1), tr_iter):
    profile_hook(step)
    with jax.profiler.StepTraceAnnotation('train', step_num=step):
        train_state, metrics = train_step_pjit(train_state, batch['image'], batch['labels'])
    progress_hook(step, scalar_metrics={...})
    _save_checkpoint(step, train_state, tr_iter)
    evaluation_hook(step, params=train_state.params, ...)
    fewshot_hook(step, variables={'params': train_state.params}, ...)
```

Sources: [vmoe/train/trainer.py:822-833]()

## Checkpoint Management

Checkpoints are managed using Orbax's `CheckpointManager`, which supports asynchronous saving and automatic retention policies.

**Checkpoint System Components**

```mermaid
graph TB
    subgraph "CheckpointManager Creation"
        Config["save_checkpoint config<br/>every_steps, keep_last"]
        CreateMgr["create_checkpoint_manager()"]
        OrbaxMgr["orbax.checkpoint.CheckpointManager<br/>Async saving"]
    end
    
    subgraph "Checkpoint Structure"
        StateItem["state:<br/>PyTreeCheckpointHandler<br/>TrainState with params, opt_state"]
        IterItem["dataset_iterator:<br/>JsonCheckpointHandler<br/>{last_seen_index}"]
    end
    
    subgraph "Save/Restore Operations"
        SaveOp["save(step, items)<br/>Periodic during training"]
        RestoreOp["restore(step)<br/>On training start"]
        WaitFinish["wait_until_finished()<br/>Complete async saves"]
    end
    
    Config --> CreateMgr
    CreateMgr --> OrbaxMgr
    
    OrbaxMgr --> StateItem
    OrbaxMgr --> IterItem
    
    StateItem --> SaveOp
    IterItem --> SaveOp
    StateItem --> RestoreOp
    IterItem --> RestoreOp
    
    SaveOp --> WaitFinish
```

### Checkpoint Manager Configuration

The checkpoint manager is created with the following settings:

- **`every_steps`**: Save frequency (e.g., every 1000 steps)
- **`keep_last`**: Maximum number of recent checkpoints to retain
- **`keep_steps_multiple_of`**: Keep checkpoints at specific step multiples (e.g., every 10000 steps)
- **`wait_seconds`**: Timeout for async checkpoint operations (default: 300 seconds)

### Checkpoint Contents

Each checkpoint contains two items:

1. **`state`**: The complete `TrainState` object, saved as a PyTree using `PyTreeCheckpointHandler`. This includes model parameters, optimizer state, and PRNGKeys, all properly sharded across devices.

2. **`dataset_iterator`**: A JSON file with `last_seen_index`, tracking the dataset position for resuming training.

### Checkpoint Saving

Checkpoints are saved periodically during training:

- **Automatic saving**: The `CheckpointManager` automatically saves every `every_steps` steps
- **Initial checkpoint**: Saved at step 0 if starting new training
- **Final checkpoint**: Explicitly saved at the end of training
- **Async execution**: Saving happens asynchronously to minimize training overhead

### Checkpoint Restoration

When training starts, `restore_or_create_train_state()` checks for existing checkpoints:

1. If a checkpoint exists at the latest step:
   - Restore the `TrainState` with proper array sharding
   - Restore the `last_seen_index` for the dataset iterator
   - Resume training from the next step

2. If no checkpoint exists:
   - Optionally initialize from a pre-trained checkpoint (see [Fine-tuning from Checkpoints](#2.3))
   - Initialize remaining parameters randomly
   - Start training from step 0

Sources: [vmoe/train/trainer.py:134-165](), [vmoe/train/trainer.py:371-440](), [vmoe/train/trainer.py:712-713](), [vmoe/train/trainer.py:789-801](), [vmoe/train/trainer.py:830](), [vmoe/train/trainer.py:834-839]()

## Monitoring and Metrics

Training progress is monitored through periodic actions that log metrics, run evaluations, and create performance profiles.

### Periodic Actions

| Action | Class | Purpose | Configuration |
|--------|-------|---------|---------------|
| Progress reporting | `ReportProgress` | Log training metrics and timing | `report_progress.every_steps` |
| Evaluation | `EvaluateMultipleDatasets` | Run validation on multiple datasets | `evaluate.every_steps` |
| Few-shot evaluation | `FewShotPeriodicAction` | Assess transfer learning | `fewshot.every_steps` |
| Profiling | `ProfileAllHosts` or `Profile` | Generate performance traces | `profile.every_steps` |
| Checkpointing | `CheckpointManager` | Save training state | `save_checkpoint.every_steps` |

### Training Metrics

The following metrics are logged during training:

**Step-level metrics**:
- `train/main_loss`: Primary loss (e.g., cross-entropy)
- `train/auxiliary_loss`: MoE load balancing loss
- `train/total_loss`: Sum of main and auxiliary losses
- `train/global_norm/grads`: L2 norm of gradients
- `train/global_norm/params`: L2 norm of parameters
- `train/global_norm/updates`: L2 norm of parameter updates

**Compilation metrics** (reported once):
- `train/compile_secs`: Time to compile the training step
- `train/step_flops_per_device`: FLOPs per device per step
- `train/step_seconds_per_device`: Optimal execution time per device

**Cost metrics** (cumulative):
- `flops`: Total FLOPs consumed
- `device_seconds`: Total device-seconds consumed

### Progress Reporting

The `ReportProgress` hook ([vmoe/train/periodic_actions.py:43-77]()) extends CLU's `ReportProgress` to:

1. Log timing information for different phases (training, evaluation, checkpointing)
2. Write scalar metrics to the metric writer
3. Optionally track host memory usage using `memory_profiler`

Sources: [vmoe/train/trainer.py:763-786](), [vmoe/train/trainer.py:810-820](), [vmoe/train/trainer.py:827-829](), [vmoe/train/periodic_actions.py:43-77]()

## Training Enhancements

The training system supports optional enhancements that can be enabled through configuration.

### Gradient Accumulation (Microsteps)

When `config.microsteps` is specified, gradients are accumulated across multiple sub-batches before applying an optimizer update. This enables training with larger effective batch sizes than fit in memory.

**Microsteps Process**

```mermaid
graph TB
    Input["Batch of size B"]
    Split["Split into M microsteps<br/>Each of size B/M"]
    
    subgraph "Accumulation Loop"
        Microstep1["Forward + backward<br/>microstep 1"]
        Microstep2["Forward + backward<br/>microstep 2"]
        MicrostepM["Forward + backward<br/>microstep M"]
        Accumulate["Sum gradients<br/>Sum metrics"]
    end
    
    Average["Average gradients and metrics<br/>Divide by M"]
    ApplyUpdate["Apply optimizer update"]
    
    Input --> Split
    Split --> Microstep1
    Microstep1 --> Microstep2
    Microstep2 --> MicrostepM
    Microstep1 --> Accumulate
    Microstep2 --> Accumulate
    MicrostepM --> Accumulate
    Accumulate --> Average
    Average --> ApplyUpdate
```

The `accumulate_gradients_and_metrics()` function ([vmoe/train/trainer.py:76-131]()) wraps the gradient computation to:

1. Reshape the input batch to `(batch_size // microsteps, microsteps, ...)`
2. Loop over microsteps using `jax.lax.fori_loop`
3. Accumulate gradients and metrics for each microstep
4. Average the accumulated values

Sources: [vmoe/train/trainer.py:76-131](), [vmoe/train/trainer.py:736-740]()

### Mixup Augmentation

Mixup can be enabled by setting `config.mixup`. It creates synthetic training examples by linearly interpolating between pairs of examples.

**Configuration parameters**:
- **`concentration`**: Dirichlet concentration parameter (higher = more uniform mixing)
- **`granularity`**: Mixing granularity (`'batch'`, `'device'`, or `'example'`)
- **`size`**: Number of examples to mix (typically 2)

The `wrap_train_step_with_mixup()` function ([vmoe/train/trainer.py:891-957]()) wraps the training step to apply mixup to images and labels before the forward pass.

Sources: [vmoe/train/trainer.py:558-636](), [vmoe/train/trainer.py:746-751](), [vmoe/train/trainer.py:891-957]()

### Adversarial Training

Adversarial training can be enabled by setting `config.adversarial`. It generates adversarial examples using Projected Gradient Descent (PGD) and uses them for training.

**Configuration parameters**:
- **`max_epsilon`**: Maximum perturbation magnitude
- **`num_updates`**: Number of PGD iterations
- **`attack_auxiliary_loss`**: Whether to attack the auxiliary loss in addition to the main loss

The `wrap_train_step_with_adversarial_attack()` function ([vmoe/train/trainer.py:843-888]()) wraps the training step to:

1. Generate adversarial examples using `stateless_attack_pgd()`
2. Train on the adversarial examples instead of clean examples

Sources: [vmoe/train/trainer.py:741-744](), [vmoe/train/trainer.py:843-888]()

## Entry Point Summary

The complete training workflow is encapsulated in `train_and_evaluate()`:

```mermaid
graph TB
    Start["train_and_evaluate()<br/>Entry point"]
    
    LoadDatasets["Load datasets<br/>get_datasets()"]
    CreateCkptMgr["Create checkpoint manager<br/>create_checkpoint_manager()"]
    CreateInitFn["Create initialization function<br/>make_create_train_state_fn()"]
    RestoreState["Restore or create TrainState<br/>restore_or_create_train_state()"]
    CreateIter["Create dataset iterator<br/>get_dataset_iterator()"]
    CompileStep["Compile training step<br/>pjit(train_step).compile()"]
    
    subgraph "Training Loop"
        Step["Execute train_step_pjit()"]
        Report["Report progress and metrics"]
        Save["Save checkpoint periodically"]
        Evaluate["Run evaluation hooks"]
    end
    
    FinalSave["Save final checkpoint<br/>wait_until_finished()"]
    Complete["Training completed"]
    
    Start --> LoadDatasets
    LoadDatasets --> CreateCkptMgr
    CreateCkptMgr --> CreateInitFn
    CreateInitFn --> RestoreState
    RestoreState --> CreateIter
    CreateIter --> CompileStep
    CompileStep --> Step
    
    Step --> Report
    Report --> Save
    Save --> Evaluate
    Evaluate --> Step
    
    Evaluate --> FinalSave
    FinalSave --> Complete
```

Key function signature:

```python
def train_and_evaluate(
    config: ml_collections.ConfigDict,
    workdir: str,
    mesh: Mesh,
    writer: metric_writers.MetricWriter
)
```

**Parameters**:
- **`config`**: Complete training configuration
- **`workdir`**: Working directory for checkpoints and logs
- **`mesh`**: Logical device mesh for distributed execution (see [Mesh and Partitioning](#5.1))
- **`writer`**: Metric writer for logging (e.g., TensorBoard)

Sources: [vmoe/train/trainer.py:689-840]()

---

# Page: Evaluating a Model

# Evaluating a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/configs/common_fewshot.py](vmoe/configs/common_fewshot.py)
- [vmoe/evaluate/evaluator.py](vmoe/evaluate/evaluator.py)
- [vmoe/evaluate/fewshot.py](vmoe/evaluate/fewshot.py)
- [vmoe/evaluate/fewshot_test.py](vmoe/evaluate/fewshot_test.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This document explains how to evaluate trained VMoE models using the framework's built-in evaluation systems. It covers both standard supervised evaluation on multiple datasets and few-shot transfer learning assessment. For information about the training loop that calls these evaluation systems, see [Training a Model](#2.1). For checkpoint loading and initialization, see [Fine-tuning from Checkpoints](#2.3).

The VMoE framework provides two complementary evaluation systems:

1. **Standard Multi-Dataset Evaluation** - Supervised evaluation computing accuracy and loss across multiple validation/test datasets
2. **Few-Shot Evaluation** - Transfer learning assessment using linear probing with varying numbers of training examples per class

Both systems are implemented as periodic actions that run at specified intervals during training, though they can also be used standalone for evaluating checkpointed models.

---

## System Architecture

The evaluation infrastructure integrates with the training pipeline through the CLU periodic action framework. Both evaluation systems compile model application functions with `pjit` for distributed execution and report metrics through a shared `MetricWriter`.

### Evaluation System Overview

```mermaid
graph TB
    TrainingLoop["Training Loop<br/>trainer.py:train_and_evaluate"]
    
    subgraph "Standard Evaluation"
        EvalHook["EvaluateMultipleDatasets<br/>evaluator.py:61-224"]
        EvalStepPjit["eval_step_pjit<br/>Compiled per dataset"]
        EvalState["EvalState<br/>num, sum_correct, sum_loss"]
        EvalDatasets["Validation/Test Datasets<br/>Multiple datasets"]
    end
    
    subgraph "Few-Shot Evaluation"
        FewshotHook["FewShotPeriodicAction<br/>fewshot.py:52-224"]
        RepFn["representation_fn<br/>Extract features"]
        LinearReg["Linear Regression<br/>Ridge with eigen decomposition"]
        FewshotDatasets["Few-Shot Datasets<br/>9 standard tasks"]
    end
    
    subgraph "Shared Infrastructure"
        MetricWriter["MetricWriter<br/>clu.metric_writers"]
        ReportProgress["ReportProgress<br/>Timing and progress"]
        Mesh["Mesh<br/>Device mesh for pjit"]
    end
    
    TrainingLoop -->|"create_evaluation_hook<br/>trainer.py:168-198"| EvalHook
    TrainingLoop -->|"create_fewshot_hook<br/>trainer.py:201-230"| FewshotHook
    TrainingLoop -->|"step, params=..."| EvalHook
    TrainingLoop -->|"step, variables=..."| FewshotHook
    
    EvalHook --> EvalStepPjit
    EvalHook --> EvalState
    EvalDatasets --> EvalStepPjit
    EvalStepPjit --> EvalState
    
    FewshotHook --> RepFn
    FewshotDatasets --> RepFn
    RepFn --> LinearReg
    
    EvalHook --> MetricWriter
    FewshotHook --> MetricWriter
    EvalHook --> ReportProgress
    FewshotHook --> ReportProgress
    EvalHook -.-> Mesh
    FewshotHook -.-> Mesh
```

**Sources:** [vmoe/train/trainer.py:168-230](), [vmoe/evaluate/evaluator.py:61-224](), [vmoe/evaluate/fewshot.py:52-224]()

---

## Standard Multi-Dataset Evaluation

The `EvaluateMultipleDatasets` class provides supervised evaluation across multiple datasets. It compiles a separate evaluation function for each dataset, accumulates statistics during evaluation, and reports precision@1 and loss metrics.

### Standard Evaluation Flow

```mermaid
graph TB
    Init["Initialization<br/>EvaluateMultipleDatasets.__init__"]
    MakeCallback["_make_callback_fn<br/>evaluator.py:130-223"]
    MakeEvalStep["make_eval_step_pjit<br/>evaluator.py:266-281"]
    
    subgraph "Per-Dataset Compilation"
        CompileForDataset["compile_for_dataset<br/>evaluator.py:171-190"]
        Lower["eval_step_pjit.lower()"]
        Compile["compile()"]
        ReportCompileMetrics["Report compile_secs,<br/>step_flops_per_device,<br/>step_seconds_per_device"]
    end
    
    subgraph "Evaluation Execution"
        CallbackFn["callback_fn<br/>evaluator.py:192-223"]
        MakeEvalState["make_eval_state_pjit<br/>evaluator.py:161-167"]
        GetIterator["get_dataset_iterator<br/>evaluator.py:261-263"]
        EvaluateDataset["evaluate_dataset<br/>evaluator.py:226-237"]
        
        subgraph "Per-Batch Processing"
            EvalStepLoop["For each batch"]
            EvalStep["evaluate_step<br/>evaluator.py:240-258"]
            ApplyFn["apply_fn<br/>Model forward pass"]
            LossFn["loss_fn<br/>Compute loss"]
            LabelPredFn["label_pred_fn<br/>Predict labels"]
            UpdateState["state.update<br/>evaluator.py:53-58"]
        end
    end
    
    subgraph "Metrics"
        ComputeMetrics["Compute metrics:<br/>prec@1 = sum_correct / num<br/>loss = sum_loss / num"]
        WriteMetrics["metric_writer.write_scalars"]
    end
    
    Init --> MakeCallback
    MakeCallback --> MakeEvalStep
    
    CallbackFn --> CompileForDataset
    CompileForDataset --> Lower
    Lower --> Compile
    Compile --> ReportCompileMetrics
    
    CallbackFn --> MakeEvalState
    CallbackFn --> GetIterator
    MakeEvalState --> EvaluateDataset
    GetIterator --> EvaluateDataset
    EvaluateDataset --> EvalStepLoop
    
    EvalStepLoop --> EvalStep
    EvalStep --> ApplyFn
    EvalStep --> LossFn
    EvalStep --> LabelPredFn
    ApplyFn --> UpdateState
    LossFn --> UpdateState
    LabelPredFn --> UpdateState
    UpdateState --> EvalStepLoop
    
    EvaluateDataset --> ComputeMetrics
    ComputeMetrics --> WriteMetrics
```

**Sources:** [vmoe/evaluate/evaluator.py:61-281]()

### Key Components

#### EvalState

The `EvalState` class tracks evaluation statistics across batches:

| Field | Type | Purpose |
|-------|------|---------|
| `num` | `int` | Total number of valid examples processed |
| `sum_correct` | `int` | Sum of correct predictions |
| `sum_loss` | `float` | Sum of loss values |
| `rngs` | `Dict[str, PRNGKey]` | PRNG keys for stochastic evaluation |

**Sources:** [vmoe/evaluate/evaluator.py:46-59]()

#### EvaluateMultipleDatasets

This periodic action compiles evaluation functions per dataset and executes them at specified intervals:

**Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apply_fn` | `Callable` | Model application function (typically `model.apply`) |
| `loss_fn` | `Callable[[Array, Array], Array]` | Loss function taking (outputs, labels) |
| `label_pred_fn` | `Callable[[Array], Array]` | Function to predict labels from outputs (e.g., `argmax`) |
| `datasets` | `Mapping[str, DatasetIterator]` | Named datasets to evaluate |
| `metric_writer` | `metric_writers.MetricWriter` | Writer for metrics |
| `rng_keys` | `Sequence[str]` | PRNG keys required by `apply_fn` |
| `every_steps` | `Optional[int]` | Evaluation frequency in steps |
| `on_steps` | `Optional[Iterable[int]]` | Specific steps to evaluate on |

**Sources:** [vmoe/evaluate/evaluator.py:72-110]()

#### Compilation and Caching

The evaluation system compiles a separate `pjit` function for each dataset on first use, caching the compiled function for subsequent evaluations. This approach:

- Minimizes compilation overhead when datasets share the same input/output shapes
- Reports compilation time and estimated FLOPs/seconds per device
- Uses `cachetools` to cache compiled functions by dataset name

**Sources:** [vmoe/evaluate/evaluator.py:169-190]()

#### evaluate_step Function

The core evaluation step performs:

1. **Split RNGs** - Updates PRNG state for stochastic operations
2. **Forward Pass** - Applies model to get logits and metrics
3. **Compute Loss** - Calculates per-example loss, masked by `valid` array
4. **Compute Correct** - Identifies correct predictions using one-hot comparison
5. **Update State** - Accumulates statistics in `EvalState`

**Sources:** [vmoe/evaluate/evaluator.py:240-258]()

#### Valid Key Handling

Evaluation datasets include a `VALID_KEY` boolean array to distinguish real examples from padding/fake examples added for even batch sizes across devices. The evaluation step masks loss and accuracy computations using this array:

```python
loss = valid * jnp.sum(loss, axis=tuple(range(1, loss.ndim)))
correct = (valid[:, None] * labels * 
           jax.nn.one_hot(label_pred_fn(logits), labels.shape[1]))
```

**Sources:** [vmoe/evaluate/evaluator.py:254-256](), [vmoe/data/input_pipeline.py:VALID_KEY]()

---

## Few-Shot Evaluation

The `FewShotPeriodicAction` class assesses transfer learning capabilities by training linear classifiers on small labeled datasets (few-shot learning). It evaluates performance across 9 diverse tasks with varying numbers of training examples per class.

### Few-Shot Evaluation Flow

```mermaid
graph TB
    Init["Initialization<br/>FewShotPeriodicAction.__init__"]
    MakeCallback["_make_callback_fn<br/>fewshot.py:140-224"]
    GetDatasets["_get_datasets<br/>fewshot.py:310-329"]
    MakeFewshotStep["_make_fewshot_step_pjit<br/>fewshot.py:332-350"]
    
    subgraph "Per-Step Execution"
        CallbackLoop["For each sub_seed"]
        MakeState["make_fewshot_state_pjit<br/>fewshot.py:154-164"]
        
        subgraph "Per-Dataset Evaluation"
            DatasetLoop["For each dataset"]
            ComputeMetrics["_compute_fewshot_metrics<br/>fewshot.py:227-257"]
            
            subgraph "Feature Extraction"
                ComputeRepTrain["_compute_representation<br/>Train split"]
                ComputeRepTest["_compute_representation<br/>Test split"]
                RepFn["representation_fn<br/>Apply model + extract features"]
                CollectBatches["Collect batches,<br/>filter by VALID_KEY"]
            end
            
            subgraph "Per-Shot Evaluation"
                ShotLoop["For each shot in [1,5,10,25]"]
                SelectExamples["Select shot examples<br/>per class (permuted)"]
                PrecomputeCache["_precompute_cache<br/>fewshot.py:376-418"]
                
                subgraph "Eigen Decomposition"
                    Whiten["Whiten features:<br/>x = (x - mean) / std"]
                    AddBias["Add bias constant feature"]
                    OneHot["One-hot encode labels<br/>rescaled to {-1, 1}"]
                    EigDecomp["Eigen decomposition<br/>of x^T x or x x^T"]
                end
                
                subgraph "Per-L2 Evaluation"
                    L2Loop["For each l2_reg"]
                    EigFewshot["_eig_fewshot_acc_fn<br/>fewshot.py:354-371"]
                    ComputeWeights["w = lhs * (1/(eigs + l2)) * rhs"]
                    Predict["Predict: argmax(x_test @ w)"]
                    ComputeAcc["Compute accuracy"]
                end
            end
        end
        
        FindBestL2["_find_best_l2_reg<br/>fewshot.py:294-307"]
        ReportMetrics["Report metrics:<br/>name/Nshot,<br/>Nshot_best_l2"]
    end
    
    Init --> MakeCallback
    MakeCallback --> GetDatasets
    MakeCallback --> MakeFewshotStep
    
    CallbackLoop --> MakeState
    MakeState --> DatasetLoop
    
    DatasetLoop --> ComputeMetrics
    ComputeMetrics --> ComputeRepTrain
    ComputeMetrics --> ComputeRepTest
    ComputeRepTrain --> RepFn
    ComputeRepTest --> RepFn
    RepFn --> CollectBatches
    
    CollectBatches --> ShotLoop
    ShotLoop --> SelectExamples
    SelectExamples --> PrecomputeCache
    
    PrecomputeCache --> Whiten
    Whiten --> AddBias
    AddBias --> OneHot
    OneHot --> EigDecomp
    
    EigDecomp --> L2Loop
    L2Loop --> EigFewshot
    EigFewshot --> ComputeWeights
    ComputeWeights --> Predict
    Predict --> ComputeAcc
    ComputeAcc --> L2Loop
    
    ShotLoop --> FindBestL2
    FindBestL2 --> ReportMetrics
```

**Sources:** [vmoe/evaluate/fewshot.py:52-418]()

### Key Components

#### FewShotState

The `FewShotState` class manages PRNG state for stochastic feature extraction:

| Field | Type | Purpose |
|-------|------|---------|
| `rngs` | `Dict[str, PRNGKey]` | PRNG keys passed to model's `apply_fn` |

**Sources:** [vmoe/evaluate/fewshot.py:48-50]()

#### FewShotPeriodicAction

This periodic action orchestrates few-shot evaluation across multiple datasets, shots, and L2 regularization values:

**Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apply_fn` | `Callable` | Model application function (returns features, not logits) |
| `shots` | `Sequence[int]` | Training examples per class (e.g., `[1, 5, 10, 25]`) |
| `l2_regs` | `Sequence[float]` | L2 regularization values to explore |
| `datasets` | `Mapping[str, Tuple[str, str, str]]` | Dataset specs: `(tfds_name, train_split, test_split)` |
| `metric_writer` | `metric_writers.MetricWriter` | Writer for metrics |
| `rng_keys` | `Sequence[str]` | PRNG keys for model |
| `seed` | `int` | Base seed for PRNG |
| `seeds_per_step` | `int` | Number of independent runs per evaluation |
| `main_task` | `Optional[Tuple[str, int]]` | Main task `(name, shot)` to report separately |

**Sources:** [vmoe/evaluate/fewshot.py:55-110]()

#### Standard Few-Shot Datasets

The framework provides a standard configuration for 9 few-shot evaluation tasks:

| Dataset | TFDS Name | Train Split | Test Split |
|---------|-----------|-------------|------------|
| `birds` | `caltech_birds2011` | `train` | `test` |
| `caltech` | `caltech101` | `train` | `test` |
| `cars` | `cars196:2.1.0` | `train` | `test` |
| `cifar100` | `cifar100` | `train` | `test` |
| `col_hist` | `colorectal_histology` | `train[:2000]` | `train[2000:]` |
| `dtd` | `dtd` | `train` | `test` |
| `imagenet` | `imagenet2012_subset/10pct` | `train` | `validation` |
| `pets` | `oxford_iiit_pet` | `train` | `test` |
| `uc_merced` | `uc_merced` | `train[:1000]` | `train[1000:]` |

**Sources:** [vmoe/configs/common_fewshot.py:31-41]()

#### Feature Extraction

The `_compute_representation` function extracts features from all batches of a dataset:

1. **Iterate Batches** - Process each batch through the dataset iterator
2. **Apply Model** - Call `representation_fn` (pjit-compiled `_fewshot_step`)
3. **Filter Valid** - Use `VALID_KEY` to exclude padding examples
4. **Concatenate** - Combine features and labels from all batches

The model must be configured with `num_classes=None` to return pre-logit features instead of final class logits.

**Sources:** [vmoe/evaluate/fewshot.py:260-277](), [vmoe/configs/common_fewshot.py:55-56]()

#### Ridge Regression with Eigen Decomposition

The few-shot evaluation uses ridge regression (L2-regularized least squares) to train linear classifiers. For efficiency, it precomputes an eigen decomposition that allows rapid evaluation of multiple L2 values:

**Algorithm (_precompute_cache):**

1. **Whitening** - Normalize features: `x = (x - mean) / std`
2. **Bias Feature** - Add constant feature with large value (100.0) for nearly unregularized bias
3. **One-Hot Labels** - Convert to `{-1, 1}` representation: `y = 2 * one_hot - 1`
4. **Eigen Decomposition**:
   - If `N >= D`: Compute `eigs, q = eigh(x^T @ x)`, set `lhs = q`, `rhs = q^T @ x^T @ y`
   - If `D > N`: Compute `eigs, q = eigh(x @ x^T)`, set `lhs = x^T @ q`, `rhs = q^T @ y`

**Prediction (_eig_fewshot_acc_fn):**

For any L2 value, compute weights: `w = lhs @ diag(1 / (eigs + l2)) @ rhs`

Then predict: `labels = argmax(x_test @ w, axis=1)`

This approach enables efficient grid search over L2 values using cached decomposition.

**Sources:** [vmoe/evaluate/fewshot.py:353-418]()

#### L2 Regularization Selection

The `_find_best_l2_reg` function selects the best L2 value per shot using a ranking-based approach across all datasets:

1. **Rank L2 Values** - For each dataset and shot, rank L2 values by accuracy
2. **Average Ranks** - Compute mean rank across all datasets
3. **Select Best** - Choose L2 with highest average rank

This strategy mirrors the ATARI benchmark philosophy: select hyperparameters that work well across diverse tasks rather than optimizing for individual tasks.

**Sources:** [vmoe/evaluate/fewshot.py:294-307]()

---

## Configuration

### Standard Evaluation Configuration

Configure standard evaluation in the training config using the `evaluate` section:

```python
config.evaluate = {
    'every_steps': 10000,  # Evaluation frequency
    'on_steps': [1, 50000, 100000],  # Additional specific steps
}
```

The evaluation hook is created in the training script:

```python
evaluation_hook, config_model_eval = create_evaluation_hook(
    base_model_config=config.model,
    writer=writer,
    progress_hook=progress_hook,
    datasets={name: ds for name, ds in datasets.items() if name != 'train'},
    loss_fn=eval_loss_fn,
    label_pred_fn=label_pred_fn,
    first_step=init_step + 1,
    train_steps=train_steps,
    extra_rng_keys=config.get('extra_rng_keys', []),
    **config.get('evaluate', {}))
```

**Sources:** [vmoe/train/trainer.py:168-198](), [vmoe/train/trainer.py:768-778]()

### Few-Shot Evaluation Configuration

Configure few-shot evaluation using the `fewshot` section, typically imported from a standard config:

```python
from vmoe.configs import common_fewshot

config.fewshot = common_fewshot.get_fewshot(
    batch_size=1024,
    resize_resolution=256,
    target_resolution=224,
    every_steps=25000,
    seeds_per_step=1,
)
```

Key configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `shots` | `[1, 5, 10, 25]` | Training examples per class |
| `l2_regs` | `[2^i for i in range(-10, 20)]` | L2 regularization grid |
| `datasets` | 9 tasks | Dictionary of `(tfds_name, train_split, test_split)` |
| `main_task` | `('imagenet', 10)` | Main task for prominent metric reporting |
| `model_overrides.num_classes` | `None` | Forces model to output pre-logit features |
| `every_steps` | `25000` | Evaluation frequency |
| `seeds_per_step` | `1` | Number of independent runs per evaluation |

**Sources:** [vmoe/configs/common_fewshot.py:20-62](), [vmoe/train/trainer.py:779-786]()

### Model Override for Few-Shot

Few-shot evaluation requires pre-logit features rather than class logits. Configure this by overriding `num_classes`:

```python
config.fewshot.model_overrides = ml_collections.ConfigDict()
config.fewshot.model_overrides.num_classes = None
```

The training script applies these overrides when creating the evaluation model:

```python
model_config = override_base_config(base_model_config, model_overrides)
apply_fn = create_flax_model(config=model_config.to_dict(), 
                              deterministic=True).apply
```

**Sources:** [vmoe/configs/common_fewshot.py:55-56](), [vmoe/train/trainer.py:182-184](), [vmoe/train/trainer.py:212-218]()

---

## Metrics and Outputs

### Standard Evaluation Metrics

The `EvaluateMultipleDatasets` system reports the following metrics per dataset:

| Metric Key | Description |
|------------|-------------|
| `{dataset}/prec@1` | Top-1 accuracy (sum_correct / num) |
| `{dataset}/loss` | Average loss (sum_loss / num) |
| `{dataset}/duration_secs` | Evaluation time in seconds |
| `{dataset}/compile_secs` | Compilation time (first evaluation only) |
| `{dataset}/step_flops_per_device` | Estimated FLOPs per device per step |
| `{dataset}/step_seconds_per_device` | Estimated optimal seconds per device per step |

**Sources:** [vmoe/evaluate/evaluator.py:182-189](), [vmoe/evaluate/evaluator.py:210-212]()

### Few-Shot Evaluation Metrics

The `FewShotPeriodicAction` system reports:

| Metric Key | Description |
|------------|-------------|
| `fewshot/{dataset}/{shot}shot` | Accuracy for dataset at given shot using best L2 |
| `fewshot/{shot}shot_best_l2` | Best L2 regularization value for given shot |
| `fewshot/{dataset}/duration_secs` | Per-dataset evaluation time |
| `fewshot/duration_secs` | Total few-shot evaluation time |
| `{prefix}/{dataset}/{shot}shot` | Main task accuracy (if `main_task` configured) |

When `seeds_per_step > 1`, the system runs multiple independent evaluations and reports results separately (e.g., `fewshot/imagenet-seed-0/10shot`, `fewshot/imagenet-seed-1/10shot`) with the main task metric averaged across seeds.

**Sources:** [vmoe/evaluate/fewshot.py:192-218]()

### Metric Writing

Both evaluation systems write metrics through a `metric_writer.write_scalars(step, metrics)` call, where:

- `step` - Training step at which evaluation occurs
- `metrics` - Dictionary mapping metric keys to scalar values

Additional metrics passed as `kwargs` to the evaluation hooks (e.g., `flops`, `device_seconds` from training cost functions) are merged into the reported metrics.

**Sources:** [vmoe/evaluate/evaluator.py:217](), [vmoe/evaluate/fewshot.py:217](), [vmoe/train/trainer.py:831-833]()

---

## Integration with Training

### Periodic Action Execution

Both evaluation systems extend CLU's `PeriodicCallback` base class, which executes the callback function at specified intervals during training. The training loop invokes evaluation hooks by passing the current step and relevant state:

```python
# Standard evaluation (params only)
evaluation_hook(step, params=train_state.params, **train_cost_fn(step))

# Few-shot evaluation (full variables dict)
fewshot_hook(step, variables={'params': train_state.params}, 
             **train_cost_fn(step))
```

**Sources:** [vmoe/train/trainer.py:831-833]()

### Evaluation Timing

Evaluations typically occur:

1. **First Step** - Always evaluate on `init_step + 1`
2. **Periodic Steps** - Every `every_steps` steps
3. **Specific Steps** - Any steps in `on_steps` set
4. **Final Step** - Always evaluate on `train_steps`

The training script ensures first and last steps are always included:

```python
on_steps = set(kwargs.pop('on_steps', []))
on_steps.update([first_step, train_steps])
```

**Sources:** [vmoe/train/trainer.py:185-187](), [vmoe/train/trainer.py:219-221]()

### Progress Reporting

Evaluation hooks can integrate with `ReportProgress` for timing instrumentation:

```python
return report_progress.timed(
    report_progress_name, wait_jax_async_dispatch=False)(callback_fn)
```

This wraps the evaluation callback to measure and report evaluation duration through the progress reporting system.

**Sources:** [vmoe/evaluate/evaluator.py:219-223](), [vmoe/evaluate/fewshot.py:220-224]()

---

## Advanced Topics

### Compilation Caching

The standard evaluation system caches compiled evaluation functions per dataset using `cachetools`:

```python
@cachetools.cached(cache={}, key=lambda name, *_: cachetools.keys.hashkey(name))
def compile_for_dataset(name, params, train_step):
    t0 = time.time()
    eval_step_pjit_ds = eval_step_pjit.lower(...).compile()
    t1 = time.time()
    # Report compilation metrics
    return eval_step_pjit_ds
```

This ensures datasets with identical shapes share compiled functions, minimizing compilation overhead during training.

**Sources:** [vmoe/evaluate/evaluator.py:169-190]()

### Device Prefetching

Both evaluation systems support prefetching batches to devices for improved performance:

```python
# Standard evaluation - no prefetching (size=0)
return pjit_utils.prefetch_to_device(iter(dataset), size=0, mesh=mesh)

# Few-shot evaluation - configurable prefetching
return vmoe.data.pjit_utils.prefetch_to_device(
    iterator=dataset_iterator, size=prefetch_to_device)
```

**Sources:** [vmoe/evaluate/evaluator.py:261-263](), [vmoe/evaluate/fewshot.py:146-149]()

### CPU-Based Linear Regression

Few-shot linear regression computations run on CPU via `@functools.partial(jax.jit, backend='cpu')` decorators:

- `_precompute_cache` - Eigen decomposition
- `_eig_fewshot_acc_fn` - Accuracy computation

This avoids consuming TPU/GPU memory for the linear classifier training, allowing larger batch sizes for feature extraction.

**Sources:** [vmoe/evaluate/fewshot.py:353-354](), [vmoe/evaluate/fewshot.py:375-376]()

### Multiple Seeds Per Evaluation

The few-shot system supports running multiple independent evaluations per step using different random seeds. When `seeds_per_step > 1`:

1. Each seed gets independent training example permutations
2. Results are reported separately per seed (e.g., `{dataset}-seed-0`, `{dataset}-seed-1`)
3. Main task metric is averaged across all seeds
4. L2 selection uses results from all seeds

This provides more robust few-shot performance estimates at the cost of increased evaluation time.

**Sources:** [vmoe/evaluate/fewshot.py:172-190](), [vmoe/evaluate/fewshot.py:206-215]()

---

# Page: Fine-tuning from Checkpoints

# Fine-tuning from Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/initialization/initialization.py](vmoe/initialization/initialization.py)
- [vmoe/initialization/initialization_test.py](vmoe/initialization/initialization_test.py)
- [vmoe/initialization/mapping.py](vmoe/initialization/mapping.py)
- [vmoe/initialization/mapping_test.py](vmoe/initialization/mapping_test.py)
- [vmoe/initialization/rules.py](vmoe/initialization/rules.py)
- [vmoe/initialization/rules_test.py](vmoe/initialization/rules_test.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



This guide covers how to fine-tune VMoE models from pre-trained checkpoints in multiple formats. Fine-tuning allows you to initialize a new model from existing parameters, either partially or completely, which is particularly useful for transfer learning scenarios.

For information about training models from scratch, see [Training a Model](#2.1). For details on the checkpoint file formats and low-level checkpoint management, see [Checkpoint Management](#6).

## Overview

VMoE supports initializing model parameters from three checkpoint formats:

| Format | Function | Use Case |
|--------|----------|----------|
| **VMoE** | `initialize_from_vmoe` | Resume training or fine-tune from existing VMoE checkpoints |
| **ViT** | `initialize_from_vit` | Initialize from Vision Transformer checkpoints (e.g., pre-trained dense models) |
| **Orbax** | `initialize_from_orbax` | Initialize from Orbax-format checkpoints |

During fine-tuning, you can:
- Initialize all parameters from a checkpoint
- Initialize only a subset of parameters (partial initialization)
- Apply transformations to parameters (reshape, stack, zoom, etc.)
- Leave other parameters to be randomly initialized

**Sources:** [vmoe/train/trainer.py:502-538](), [vmoe/initialization/initialization.py:43-47]()

## Initialization Flow

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(config.initialization)"]
    RestoreOrCreate["restore_or_create_train_state"]
    CheckLatest{"Latest<br/>Checkpoint<br/>Exists?"}
    RestoreLatest["Restore from<br/>Latest Checkpoint"]
    InitFromCkpt{"initialization<br/>config<br/>provided?"}
    InitDispatch["initialize_train_state_from_checkpoint"]
    
    MethodSwitch{"Initialization<br/>Method"}
    InitVMoE["initialize_from_vmoe"]
    InitViT["initialize_from_vit"]
    InitOrbax["initialize_from_orbax"]
    
    MapStateDict["map_state_dict"]
    CreateOrReuse["create_or_reuse_train_state"]
    TrainState["TrainState<br/>(Ready for Training)"]
    
    ConfigFile --> RestoreOrCreate
    RestoreOrCreate --> CheckLatest
    CheckLatest -->|Yes| RestoreLatest
    CheckLatest -->|No| InitFromCkpt
    
    RestoreLatest --> TrainState
    InitFromCkpt -->|Yes| InitDispatch
    InitFromCkpt -->|No| CreateOrReuse
    
    InitDispatch --> MethodSwitch
    MethodSwitch -->|name='initialize_from_vmoe'| InitVMoE
    MethodSwitch -->|name='initialize_from_vit'| InitViT
    MethodSwitch -->|name='initialize_from_orbax'| InitOrbax
    
    InitVMoE --> MapStateDict
    InitViT --> MapStateDict
    InitOrbax --> MapStateDict
    
    MapStateDict --> CreateOrReuse
    CreateOrReuse --> TrainState
```

**Sources:** [vmoe/train/trainer.py:371-441](), [vmoe/train/trainer.py:502-538]()

## Configuration Setup

To enable checkpoint initialization, add an `initialization` section to your training configuration:

```python
config.initialization = ml_collections.ConfigDict()
config.initialization.name = 'initialize_from_vmoe'  # or 'initialize_from_vit', 'initialize_from_orbax'
config.initialization.prefix = '/path/to/checkpoint'  # VMoE: prefix for .index and .data files
# config.initialization.filepath = '/path/to/checkpoint'  # ViT: single file path
# config.initialization.directory = '/path/to/checkpoint'  # Orbax: directory path

# Rules for mapping checkpoint parameters to target model
config.initialization.rules = [
    # (source_pattern, target_pattern, [transformation, *args])
]
```

The `restore_or_create_train_state` function checks for existing checkpoints in order:
1. If a checkpoint exists in the workdir, resume from it (ignores initialization config)
2. Otherwise, if `initialization` config is provided, initialize from the specified checkpoint
3. Otherwise, initialize parameters randomly from scratch

**Sources:** [vmoe/train/trainer.py:371-441](), [vmoe/train/trainer.py:721-726]()

## Checkpoint Format Details

### VMoE Checkpoints

VMoE checkpoints use a sharded format with an index file (`.index`) and multiple data files (`.data-*`).

```mermaid
graph LR
    subgraph "VMoE Checkpoint Structure"
        Index[".index File<br/>(metadata + shapes)"]
        Data1[".data-00000"]
        Data2[".data-00001"]
        DataN[".data-NNNNN"]
    end
    
    InitVMoE["initialize_from_vmoe"]
    RestoreIndex["restore_checkpoint<br/>(index only)"]
    RestorePart["restore_checkpoint_partitioned"]
    Target["Target TrainState<br/>(ShapeDtypeStruct)"]
    MapState["map_state_dict"]
    Output["Initialized TrainState"]
    
    InitVMoE --> RestoreIndex
    Index --> RestoreIndex
    RestoreIndex --> RestorePart
    Data1 --> RestorePart
    Data2 --> RestorePart
    DataN --> RestorePart
    Target --> MapState
    RestorePart --> MapState
    MapState --> Output
```

**Key Parameters:**
- `prefix`: Path prefix for checkpoint files (e.g., `/path/to/ckpt` for files `/path/to/ckpt.index`, `/path/to/ckpt.data-*`)
- `rules`: Mapping rules for parameter names
- `axis_resources_regexes`: Optional regex patterns specifying how checkpoint arrays are sharded when loaded
- `thread_pool`: Optional thread pool to speed up loading

**Sources:** [vmoe/initialization/initialization.py:205-267]()

### ViT Checkpoints

ViT checkpoints are single NumPy files containing the model parameters.

```mermaid
graph LR
    subgraph "ViT Checkpoint Structure"
        VitFile["Single .npz File<br/>(all parameters)"]
    end
    
    InitViT["initialize_from_vit"]
    LoadVit["vit_jax.checkpoint.load"]
    FixDtype["Fix bfloat16 dtype"]
    Pjit["pjit<br/>(copy to devices)"]
    Target["Target TrainState"]
    MapState["map_state_dict"]
    Output["Initialized TrainState"]
    
    VitFile --> LoadVit
    InitViT --> LoadVit
    LoadVit --> FixDtype
    FixDtype --> Pjit
    Target --> MapState
    Pjit --> MapState
    MapState --> Output
```

**Key Parameters:**
- `filepath`: Path to the ViT checkpoint file
- `rules`: Mapping rules for parameter names (ViT and VMoE have different naming conventions)
- `axis_resources_regexes`: Optional sharding specification for checkpoint arrays

**Sources:** [vmoe/initialization/initialization.py:149-202]()

### Orbax Checkpoints

Orbax checkpoints use a directory structure with `.zarray` metadata files.

```mermaid
graph LR
    subgraph "Orbax Checkpoint Structure"
        Dir["Checkpoint Directory"]
        ZArray1["param1/.zarray<br/>(shape, dtype)"]
        ZArray2["param2/.zarray"]
        ZArrayN["paramN/.zarray"]
    end
    
    InitOrbax["initialize_from_orbax"]
    GetStruct["AsyncCheckpointer.structure"]
    ReadZArray["Read .zarray files<br/>(parallel)"]
    Restore["AsyncCheckpointer.restore"]
    Target["Target TrainState"]
    MapState["map_state_dict"]
    Output["Initialized TrainState"]
    
    Dir --> GetStruct
    ZArray1 --> ReadZArray
    ZArray2 --> ReadZArray
    ZArrayN --> ReadZArray
    InitOrbax --> GetStruct
    GetStruct --> ReadZArray
    ReadZArray --> Restore
    Target --> MapState
    Restore --> MapState
    MapState --> Output
```

**Key Parameters:**
- `directory`: Path to the Orbax checkpoint directory
- `rules`: Mapping rules for parameter names
- `axis_resources_regexes`: Optional sharding specification for checkpoint arrays

**Sources:** [vmoe/initialization/initialization.py:68-146]()

## Parameter Mapping System

The mapping system transforms checkpoint parameters to match the target model structure. This is implemented through the `map_state_dict` function.

```mermaid
graph TD
    Source["Source Checkpoint<br/>(flattened dict)"]
    Target["Target Model<br/>(flattened dict)"]
    Rules["Rules<br/>(regex patterns)"]
    
    BuildTx["_flat_state_dict_mapping_build"]
    Transformations["Dict[str, Transformation]"]
    ApplyTx["_flat_state_dict_mapping_apply"]
    
    Output["Updated Target<br/>(with checkpoint values)"]
    
    Source --> BuildTx
    Target --> BuildTx
    Rules --> BuildTx
    
    BuildTx --> Transformations
    Transformations --> ApplyTx
    Target --> ApplyTx
    ApplyTx --> Output
```

**Sources:** [vmoe/initialization/mapping.py:86-104]()

### Rules Syntax

Rules are tuples that specify how to map source parameters to target parameters:

| Rule Type | Syntax | Description |
|-----------|--------|-------------|
| **Rename** | `(r'source_pattern', r'target_pattern')` | Rename matching parameters |
| **Drop** | `(r'source_pattern', None)` or `(r'source_pattern', '')` | Skip matching parameters |
| **Reshape** | `(r'source_pattern', r'target_pattern', 'reshape', shape)` | Reshape arrays |
| **Squeeze** | `(r'source_pattern', r'target_pattern', 'squeeze', axis)` | Remove dimension |
| **Stack** | `(r'source_pattern', r'target_pattern', 'stack', axis)` | Stack multiple arrays |
| **Expand + Tile** | `(r'source_pattern', r'target_pattern', 'expand_tile', axis, reps)` | Add dimension and tile |
| **ViT Zoom** | `(r'source_pattern', r'target_pattern', 'vit_zoom')` | Resize positional embeddings |
| **Zoom** | `(r'source_pattern', r'target_pattern', 'zoom')` | Generic array resizing |

**Sources:** [vmoe/initialization/rules.py:52-120]()

### Transformations

Each rule produces a `Transformation` object that is executed on-device during initialization:

```mermaid
graph TD
    subgraph "Transformation Classes"
        Base["Transformation<br/>(abstract base)"]
        Copy["CopyTransformation"]
        Reshape["ReshapeTransformation"]
        Squeeze["SqueezeTransformation"]
        Stack["StackTransformation"]
        ExpandTile["ExpandTileTransformation"]
        Zoom["ZoomTransformation"]
        VitZoom["VitZoomTransformation"]
    end
    
    Base --> Copy
    Base --> Reshape
    Base --> Squeeze
    Base --> Stack
    Base --> ExpandTile
    Base --> Zoom
    Base --> VitZoom
    
    VitZoom -.->|extends| Zoom
```

**Common Transformations:**

| Transformation | Purpose | Example |
|----------------|---------|---------|
| `CopyTransformation` | Direct copy of array | Copy kernel weights unchanged |
| `ReshapeTransformation` | Change array shape | Reshape `(768, 3072)` to `(768, 4, 768)` |
| `ExpandTileTransformation` | Replicate array along new dimension | Initialize 32 experts from 1 dense MLP |
| `StackTransformation` | Stack multiple arrays | Combine layer-wise parameters into scanned layers |
| `VitZoomTransformation` | Resize positional embeddings | Adapt 14×14 to 16×16 grid |
| `ZoomTransformation` | Generic linear interpolation | Resize any spatial features |

**Sources:** [vmoe/initialization/rules.py:226-382]()

## Common Fine-tuning Scenarios

### Scenario 1: Fine-tune VMoE on New Dataset

When fine-tuning an existing VMoE model on a new dataset, you typically want to:
- Keep all encoder parameters
- Re-initialize the classification head

```python
config.initialization = ml_collections.ConfigDict()
config.initialization.name = 'initialize_from_vmoe'
config.initialization.prefix = '/path/to/pretrained/vmoe'
config.initialization.rules = [
    # Copy all encoder parameters
    (r'params/encoder/(.*)', r'params/encoder/\1'),
    # Drop the old classification head (will be randomly initialized)
    (r'params/head/.*', None),
]
config.initialization.raise_if_target_unmatched = False  # Allow head to be unmatched
```

### Scenario 2: Initialize VMoE from Dense ViT

Converting a dense Vision Transformer to a sparse MoE model requires expanding MLP parameters:

```python
config.initialization = ml_collections.ConfigDict()
config.initialization.name = 'initialize_from_vit'
config.initialization.filepath = '/path/to/vit/checkpoint.npz'
config.initialization.rules = [
    # Copy embedding layer
    (r'params/embedding/(kernel|bias)', r'params/encoder/embedding/\1'),
    
    # Copy positional embeddings, resizing if necessary
    (r'params/Transformer/posembed_input/pos_embedding',
     r'params/encoder/posembed_input/pos_embedding',
     'vit_zoom'),
    
    # Copy attention parameters from each ViT layer to VMoE layers
    (r'params/Transformer/encoderblock_(\d+)/LayerNorm_0/(scale|bias)',
     r'params/encoder/encoderblock_\1/LayerNorm_0/\2'),
    (r'params/Transformer/encoderblock_(\d+)/MultiHeadDotProductAttention_1/(.*)',
     r'params/encoder/encoderblock_\1/MultiHeadDotProductAttention_0/\2'),
    
    # Expand and tile MLP parameters to initialize experts
    # For each of 32 experts, tile the dense MLP parameters
    (r'params/Transformer/encoderblock_(\d+)/MlpBlock_3/Dense_0/(kernel|bias)',
     r'params/encoder/encoderblock_\1/Moe_0/Mlp/Dense_0/\2',
     'expand_tile', 0, 32),
    (r'params/Transformer/encoderblock_(\d+)/MlpBlock_3/Dense_1/(kernel|bias)',
     r'params/encoder/encoderblock_\1/Moe_0/Mlp/Dense_1/\2',
     'expand_tile', 0, 32),
    
    # Initialize router from scratch (not in source)
    (r'params/Transformer/encoderblock_(\d+)/MlpBlock_3/.*', None),
    
    # Copy layer norms after MLP
    (r'params/Transformer/encoderblock_(\d+)/LayerNorm_2/(scale|bias)',
     r'params/encoder/encoderblock_\1/LayerNorm_1/\2'),
    
    # Copy head parameters
    (r'params/head/(.*)', r'params/head/\1'),
]
```

**Sources:** [vmoe/initialization/initialization.py:149-202](), [vmoe/initialization/rules.py:159-168]()

### Scenario 3: Partial Initialization

Initialize only specific layers while leaving others random:

```python
config.initialization = ml_collections.ConfigDict()
config.initialization.name = 'initialize_from_vmoe'
config.initialization.prefix = '/path/to/pretrained/vmoe'
config.initialization.rules = [
    # Only initialize first 12 encoder blocks
    (r'params/encoder/encoderblock_(0[0-9]|1[0-1])/(.*)',
     r'params/encoder/encoderblock_\1/\2'),
    # Drop remaining blocks (will be randomly initialized)
    (r'params/encoder/encoderblock_\d+/.*', None),
]
config.initialization.raise_if_target_unmatched = False
```

### Scenario 4: Resize Positional Embeddings

When changing input resolution, resize positional embeddings using bilinear interpolation:

```python
config.initialization = ml_collections.ConfigDict()
config.initialization.name = 'initialize_from_vmoe'
config.initialization.prefix = '/path/to/pretrained/vmoe'
config.initialization.rules = [
    # Resize positional embeddings from 224×224 to 384×384
    (r'params/encoder/posembed_input/pos_embedding',
     r'params/encoder/posembed_input/pos_embedding',
     'vit_zoom'),
    # Copy everything else
    (r'params/(.*)', r'params/\1'),
]
```

The `VitZoomTransformation` automatically handles:
- Detecting whether the model uses a class token
- Extracting and resizing the grid embeddings
- Re-concatenating the class token if present

**Sources:** [vmoe/initialization/rules.py:328-382]()

## Advanced Topics

### Sharding Control

When loading checkpoints, you can specify how arrays should be sharded across devices:

```python
config.initialization.axis_resources_regexes = [
    # Shard expert parameters along the 'expert' axis
    (r'.*/Moe_\d+/Mlp/Dense_\d+/kernel', ('expert', None, None)),
    # Replicate attention parameters
    (r'.*/MultiHeadDotProductAttention_\d+/.*', ()),
]
```

This is separate from the target model's sharding specification and controls only how checkpoint data is loaded.

**Sources:** [vmoe/initialization/initialization.py:74-89](), [vmoe/initialization/initialization.py:155-170]()

### Error Handling

The `map_state_dict` function provides several options for handling mismatches:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `raise_if_dtype_mismatched` | `False` | Raise error if dtypes don't match (otherwise converts) |
| `raise_if_shape_mismatched` | `True` | Raise error if shapes don't match (otherwise broadcasts) |
| `raise_if_source_unmatched` | `True` | Raise error if checkpoint params have no rule |
| `raise_if_target_unmatched` | `True` | Raise error if target params are not initialized |

These can be overridden in the initialization config:

```python
config.initialization.raise_if_target_unmatched = False  # Allow random init for unmatched
config.initialization.raise_if_source_unmatched = False  # Allow unused checkpoint params
```

**Sources:** [vmoe/initialization/mapping.py:86-104]()

### On-Device Execution

All transformations are executed on-device using `pjit` to support:
- Large models that don't fit in host memory
- Sharded arrays distributed across multiple devices
- Efficient device-to-device transfers

The transformation pipeline:
1. Build transformation objects (on host)
2. Execute transformations using `pjit` (on devices)
3. Return sharded arrays according to target specification

**Sources:** [vmoe/initialization/mapping.py:172-218]()

## Implementation Details

### The create_or_reuse_train_state Function

This function enables partial initialization by:
1. Taking a `TrainState` with some arrays and some `jax.ShapeDtypeStruct` placeholders
2. Calling `initialize_fn()` to create missing arrays
3. Replacing placeholders with newly created arrays

```mermaid
graph TD
    InputState["Input TrainState<br/>(mix of arrays and structs)"]
    Flatten["Flatten and identify<br/>ShapeDtypeStruct leaves"]
    CreateMissing["initialize_fn()<br/>(only for missing arrays)"]
    Pjit["pjit<br/>(shard new arrays)"]
    Merge["Replace structs with<br/>new arrays"]
    OutputState["Complete TrainState<br/>(all arrays)"]
    
    InputState --> Flatten
    Flatten --> CreateMissing
    CreateMissing --> Pjit
    Pjit --> Merge
    Flatten --> Merge
    Merge --> OutputState
```

**Sources:** [vmoe/train/trainer.py:272-319]()

### Checkpoint Loading Priority

The `restore_or_create_train_state` function implements this priority order:

1. **Resume from latest checkpoint** (if exists in workdir)
   - Takes precedence over initialization config
   - Ensures training can always resume
   
2. **Initialize from external checkpoint** (if `initialization` config provided)
   - Uses `initialize_train_state_from_checkpoint`
   - Applies parameter mapping rules
   - Can be partial initialization
   
3. **Random initialization** (default)
   - Uses `initialize_fn` to create fresh parameters

**Sources:** [vmoe/train/trainer.py:371-441]()

### The map_state_dict Workflow

```mermaid
graph TD
    Source["Source Tree"]
    Target["Target Tree"]
    Rules["Rules"]
    
    FlattenSrc["Flatten to dict<br/>(sep='/')"]
    FlattenTgt["Flatten to dict<br/>(sep='/')"]
    ParseRules["Rules.parse"]
    
    BuildPhase["Build Phase:<br/>Create Transformation objects"]
    ApplyPhase["Apply Phase:<br/>Execute with pjit"]
    
    Unflatten["Unflatten dict"]
    Output["Output Tree"]
    
    Source --> FlattenSrc
    Target --> FlattenTgt
    Rules --> ParseRules
    
    FlattenSrc --> BuildPhase
    FlattenTgt --> BuildPhase
    ParseRules --> BuildPhase
    
    BuildPhase --> ApplyPhase
    ApplyPhase --> Unflatten
    Unflatten --> Output
```

**Build Phase:**
- Iterate through source keys in natural sort order
- Match each key against rules
- Create `Transformation` objects for matched pairs
- Track which target keys are matched

**Apply Phase:**
- Execute all transformations using `pjit`
- Verify dtype and shape compatibility
- Update target tree with transformed values

**Sources:** [vmoe/initialization/mapping.py:86-218]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/nn/external.py](vmoe/nn/external.py)
- [vmoe/nn/vit_moe.py](vmoe/nn/vit_moe.py)
- [vmoe/nn/vit_moe_test.py](vmoe/nn/vit_moe_test.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Vision Transformer with Mixture of Experts (VMoE) model architecture. It covers the core architectural components, including patch and position embeddings, the transformer encoder with sparse MoE layers, and classification heads. 

For detailed information about specific components:
- See [VisionTransformerMoe](#3.1) for implementation details of the top-level model class
- See [MoE Layers and Routing](#3.2) for in-depth coverage of routing strategies and dispatcher implementations
- See [Distributed Computing](#5) for information about how the model is parallelized across devices

## Architecture Overview

VMoE extends the Vision Transformer (ViT) architecture by replacing selected dense MLP layers with sparse Mixture of Experts (MoE) layers. This design scales model capacity without proportionally increasing computational cost during inference, as each token is routed to only a subset of experts.

The model processes images through the following stages:

1. **Patch Embedding**: Converts input images into sequences of tokens via a convolutional layer
2. **Position Embedding**: Adds positional information (learned, sinusoidal, or none)
3. **Transformer Encoder**: Processes tokens through multiple encoder blocks, where selected blocks use MoE layers instead of dense MLPs
4. **Classification Head**: Aggregates the sequence representation and produces class logits

```mermaid
graph TB
    Input["Input Image<br/>(B, H, W, C)"]
    PatchEmbed["Patch Embedding<br/>nn.Conv<br/>patch_size stride"]
    PosEmbed["Position Embedding<br/>AddPositionEmbs /<br/>sincos2d / none"]
    
    subgraph EncoderMoe["EncoderMoe"]
        Block0["EncoderBlock 0<br/>MlpBlock (dense)"]
        BlockN["EncoderBlock N<br/>MlpMoeBlock (sparse)"]
        BlockM["EncoderBlock M<br/>MlpBlock (dense)"]
        
        Block0 --> BlockN
        BlockN -.-> BlockM
    end
    
    Classifier["Classification Head<br/>token / gap / map"]
    Head["Dense Head<br/>nn.Dense<br/>num_classes"]
    Output["Logits<br/>(B, num_classes)"]
    
    Input --> PatchEmbed
    PatchEmbed --> PosEmbed
    PosEmbed --> Block0
    BlockM --> Classifier
    Classifier --> Head
    Head --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
    style EncoderMoe fill:#e8e8e8
```

**Sources:** [vmoe/nn/vit_moe.py:311-383]()

## Core Model Components

### VisionTransformerMoe

The `VisionTransformerMoe` class serves as the top-level model container, orchestrating all architectural components. It is defined in [vmoe/nn/vit_moe.py:311-383]().

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_classes` | `Optional[int]` | Number of output classes; if None, returns representations |
| `patch_size` | `Tuple[int, int]` | Size of image patches (height, width) |
| `hidden_size` | `int` | Dimensionality of token embeddings |
| `encoder` | `KwArgs` | Configuration dictionary for the EncoderMoe |
| `classifier` | `str` | Classifier type: 'token', 'gap', or 'map' |
| `representation_size` | `Optional[int]` | If set, adds a pre-logits dense layer |
| `deterministic` | `bool` | Whether to run in deterministic mode (no dropout) |

The model returns a tuple of `(logits, metrics)` where metrics include auxiliary losses from MoE routing.

**Sources:** [vmoe/nn/vit_moe.py:311-326]()

### Patch Embedding

Patch embedding converts 2D images into sequences of 1D tokens using a convolutional layer with kernel size and stride equal to `patch_size`. This operation is implemented at [vmoe/nn/vit_moe.py:337-339]().

For an input image of shape `(B, H, W, C)` and patch size `(P, P)`:
- Output shape after convolution: `(B, H/P, W/P, hidden_size)`
- After reshaping to sequence: `(B, (H/P)×(W/P), hidden_size)`

If using the `'token'` classifier, a learnable `cls` token is prepended, resulting in sequence length `(H/P)×(W/P) + 1`.

**Sources:** [vmoe/nn/vit_moe.py:337-353]()

### Position Embeddings

VMoE supports three position embedding strategies, configured via the `position_emb` parameter in the encoder configuration:

#### Learned Position Embeddings (default)
- Uses `AddPositionEmbs` from vit_jax
- Adds a learnable embedding matrix of shape `(1, seq_len, hidden_size)`
- Initialized with normal distribution (stddev=0.02, from BERT)
- Implementation: [vmoe/nn/vit_moe.py:273-276]()

#### Sinusoidal 2D Position Embeddings
- Uses 2D sinusoidal embeddings like MoCo v3
- Requires `position_emb={'name': 'sincos2d', 'h': height, 'w': width}`
- Optional `temperature` parameter (default: 10,000)
- Separately encodes x and y coordinates using sine/cosine functions
- For `cls` token classifier, the first token receives zero positional embedding
- Implementation: [vmoe/nn/vit_moe.py:277-307]()

#### No Position Embeddings
- Configured with `position_emb={'name': 'none'}`
- Returns input unchanged
- Implementation: [vmoe/nn/vit_moe.py:271-272]()

**Sources:** [vmoe/nn/vit_moe.py:266-308]()

### Encoder Architecture

The encoder is implemented by the `EncoderMoe` class [vmoe/nn/vit_moe.py:186-264](), which constructs a stack of encoder blocks with selective MoE layer placement.

```mermaid
graph TD
    subgraph Config["Configuration"]
        NumLayers["num_layers: int<br/>Total encoder blocks"]
        MlpDim["mlp_dim: int<br/>MLP hidden dimension"]
        MoeConfig["moe: dict<br/>'layers': (6, 7)<br/>'num_experts': 8<br/>'group_size': 256"]
    end
    
    subgraph EncoderMoe["EncoderMoe.__call__()"]
        AddPosEmb["add_position_emb()<br/>Apply position embedding"]
        Dropout1["nn.Dropout"]
        
        subgraph Loop["for block in range(num_layers)"]
            CheckMoe{"block in<br/>moe['layers']?"}
            DenseBlock["EncoderBlock<br/>mlp_block=MlpBlock"]
            MoeBlock["EncoderBlock<br/>mlp_block=MlpMoeBlock"]
        end
        
        FinalNorm["nn.LayerNorm<br/>encoder_norm"]
        SumLosses["Sum auxiliary_loss<br/>from all MoE blocks"]
    end
    
    Input["Input Tokens<br/>(B, S, D)"] --> AddPosEmb
    AddPosEmb --> Dropout1
    Dropout1 --> Loop
    CheckMoe -->|No| DenseBlock
    CheckMoe -->|Yes| MoeBlock
    DenseBlock --> CheckMoe
    MoeBlock --> CheckMoe
    Loop --> FinalNorm
    FinalNorm --> Output["Encoded Tokens<br/>(B, S, D)"]
    FinalNorm --> SumLosses
    SumLosses --> Metrics["metrics dict<br/>auxiliary_loss"]
    
    Config --> EncoderMoe
```

**Encoder Block Structure:**

Each `EncoderBlock` [vmoe/nn/vit_moe.py:151-183]() follows the standard transformer architecture:

1. **Self-Attention Sub-layer:**
   - Layer normalization
   - Multi-head self-attention
   - Dropout (if enabled)
   - Residual connection

2. **MLP Sub-layer:**
   - Layer normalization
   - MLP block (either `MlpBlock` for dense or `MlpMoeBlock` for sparse)
   - Residual connection

**MoE Layer Selection:**

The `moe` configuration dictionary specifies which encoder blocks use MoE layers via the `'layers'` key. For example:
```python
encoder_config = {
    'num_layers': 12,
    'moe': {
        'layers': (8, 9, 10, 11),  # Last 4 blocks use MoE
        'num_experts': 8,
        'group_size': 256,
        # ... other MoE parameters
    }
}
```

**Sources:** [vmoe/nn/vit_moe.py:186-264](), [vmoe/nn/vit_moe.py:151-183]()

### Classification Heads

VMoE supports three methods for aggregating the sequence representation before the final classification layer, configured via the `classifier` attribute:

#### Token Classifier (`'token'` or `'0'`)
- Uses the first token (typically the `cls` token) as the sequence representation
- Shape: `(B, S, D)` → `(B, D)` via `x[:, 0]`
- Most common in ViT architectures
- Implementation: [vmoe/nn/vit_moe.py:358-359]()

#### Global Average Pooling (`'gap'`)
- Averages all token representations across the sequence dimension
- Shape: `(B, S, D)` → `(B, D)` via `x.mean(axis=1)`
- No learnable parameters
- Implementation: [vmoe/nn/vit_moe.py:360-361]()

#### Multi-head Attention Pooling (`'map'`)
- Uses a learnable probe token with multi-head attention
- Implemented by `MapHead` class [vmoe/nn/vit_moe.py:127-148]()
- Attention mechanism: `probe` (query) attends to all `x` (keys/values)
- Followed by LayerNorm and MLP
- Shape: `(B, S, D)` → `(B, 1, D)` → `(B, D)`
- More expressive but adds parameters
- Implementation: [vmoe/nn/vit_moe.py:362-366]()

**Optional Pre-logits Layer:**

If `representation_size` is specified, a dense layer with tanh activation is inserted before the final classification layer [vmoe/nn/vit_moe.py:369-373]().

**Sources:** [vmoe/nn/vit_moe.py:127-148](), [vmoe/nn/vit_moe.py:358-373]()

## Mixture of Experts Integration

### MoE Layer Architecture

The `MlpMoeBlock` class [vmoe/nn/vit_moe.py:48-124]() implements sparse MoE layers that replace standard dense MLP blocks in selected encoder layers.

**Key Components:**

```mermaid
graph LR
    Input["Input Tokens<br/>(num_seqs, seq_length, D)"]
    Reshape1["Reshape to Groups<br/>(num_groups, group_size, D)"]
    
    subgraph Router["Router (e.g., NoisyTopExpertsPerItemRouter)"]
        Logits["Compute Expert Logits<br/>nn.Dense(num_experts)"]
        Noise["Add Noise (training)"]
        Selection["Select Top-K Experts"]
        CreateDisp["Create Dispatcher<br/>(combine_weights, indices)"]
    end
    
    subgraph SparseMoe["sparse_moe_spmd"]
        Dispatch["dispatcher.dispatch()<br/>Route tokens to experts"]
        VmapExperts["vmap(MlpBlock)<br/>Apply experts in parallel"]
        Combine["dispatcher.combine()<br/>Aggregate expert outputs"]
    end
    
    Reshape2["Reshape to Original<br/>(num_seqs, seq_length, D)"]
    Output["Output Tokens<br/>(num_seqs, seq_length, D)"]
    Metrics["Routing Metrics<br/>(auxiliary_loss, etc.)"]
    
    Input --> Reshape1
    Reshape1 --> Router
    Router --> CreateDisp
    CreateDisp --> SparseMoe
    Dispatch --> VmapExperts
    VmapExperts --> Combine
    SparseMoe --> Reshape2
    Reshape2 --> Output
    Router --> Metrics
```

**MlpMoeBlock Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `mlp_dim` | `int` | Bottleneck dimension in expert MLPs |
| `num_experts` | `int` | Total number of experts (E) |
| `group_size` | `int` | Number of tokens processed together (S) |
| `dropout_rate` | `float` | Dropout rate in expert MLPs |
| `router` | `Optional[KwArgs]` | Router configuration (type, capacity, etc.) |
| `split_rngs` | `Union[bool, Iterable[str]]` | Whether to use different RNG for each expert |

**Sources:** [vmoe/nn/vit_moe.py:48-124]()

### Router Creation

The router is created dynamically based on the `router` configuration dictionary [vmoe/nn/vit_moe.py:76-88]():

```python
router_kwargs = {
    'num_experts': 8,
    'num_selected_experts': 2,  # K experts per token
    'noise_std': 1e-2,
    'importance_loss_weight': 0.01,
    'load_loss_weight': 0.01,
    'dispatcher': {
        'name': 'einsum',
        'capacity_factor': 1.25,
        'batch_priority': True,
    }
}
```

The router class is resolved via `vmoe.utils.parse_call()`, defaulting to `NoisyTopExpertsPerItemRouter`. The router returns a `(dispatcher, metrics)` tuple where:
- `dispatcher`: A `BaseDispatcher` instance (e.g., `EinsumDispatcher`, `ExpertIndicesDispatcher`)
- `metrics`: Dictionary containing routing metrics like auxiliary losses

**Sources:** [vmoe/nn/vit_moe.py:76-88]()

### SPMD Expert Application

The `sparse_moe_spmd` function [vmoe/moe.py:388-448]() is a Flax lift transformation that applies the same expert function (an `MlpBlock`) to different data and parameters using `vmap`:

**Key Features:**

1. **Single Program, Multiple Data (SPMD)**: All experts share the same code but operate on different parameters
2. **Variable Axes**: Specifies which axes to vectorize (typically `{'params': 0}` to shard along expert dimension)
3. **RNG Splitting**: Controls whether each expert uses a different random seed
4. **Dispatcher Integration**: Uses dispatcher for token routing and output combination

**Usage in MlpMoeBlock:**

```python
mlp_moe_layer = vmoe.moe.sparse_moe_spmd(
    MlpBlock,
    has_aux=False,
    variable_axes={'params': 0, 'intermediates': 0},
    split_rngs=self.create_split_rngs())(
        mlp_dim=self.mlp_dim,
        dropout_rate=self.dropout_rate,
        dtype=self.dtype,
        deterministic=self.deterministic,
        name='Mlp')
outputs = mlp_moe_layer(dispatcher, inputs)
```

This creates `num_experts` instances of `MlpBlock`, each with independent parameters, and applies them in parallel using JAX's `vmap`.

**Sources:** [vmoe/moe.py:388-448](), [vmoe/nn/vit_moe.py:110-120]()

## Dispatcher Abstraction

Dispatchers handle the mechanics of routing tokens to experts and combining their outputs. All dispatchers implement the `BaseDispatcher` interface [vmoe/moe.py:50-91]():

```mermaid
graph TD
    subgraph BaseDispatcher["BaseDispatcher (Abstract)"]
        DispatchMethod["dispatch(data)<br/>(G, S, ...) → (E, G×C, ...)"]
        CombineMethod["combine(data)<br/>(E, G×C, ...) → (G, S, ...)"]
    end
    
    subgraph Implementations["Concrete Implementations"]
        EinsumDisp["EinsumDispatcher<br/>Uses einsum operations<br/>combine_weights: (G,S,E,C)"]
        IndicesDisp["ExpertIndicesDispatcher<br/>Uses gather/scatter<br/>indices: (G,S,K,2)"]
        DenseDisp["DenseEinsumDispatcher<br/>All tokens to all experts<br/>combine_weights: (G,S,E)"]
        Bfloat16Disp["Bfloat16Dispatcher<br/>Wraps another dispatcher<br/>Converts to bfloat16"]
    end
    
    BaseDispatcher --> EinsumDisp
    BaseDispatcher --> IndicesDisp
    BaseDispatcher --> DenseDisp
    BaseDispatcher --> Bfloat16Disp
```

**Array Shape Notation:**
- **G**: Number of groups (batch is divided into independent groups)
- **S**: Group size (tokens per group)
- **E**: Number of experts
- **C**: Capacity (buffer size per expert per group)
- **K**: Number of selected experts per token

**Key Dispatcher Types:**

| Dispatcher | Use Case | Key Attributes |
|------------|----------|----------------|
| `EinsumDispatcher` | Sparse routing with einsum operations | `combine_weights: (G,S,E,C)` |
| `ExpertIndicesDispatcher` | Sparse routing with gather/scatter | `indices: (G,S,K,2)`, more memory efficient |
| `DenseEinsumDispatcher` | Dense routing (all tokens to all experts) | `combine_weights: (G,S,E)` where C=S |
| `Bfloat16Dispatcher` | Wrapper to reduce bandwidth | Wraps another dispatcher |

**Sources:** [vmoe/moe.py:50-228]()

## Complete Data Flow

The following diagram illustrates the complete end-to-end data flow through VisionTransformerMoe, mapping natural language concepts to specific code entities:

```mermaid
graph TB
    InputImage["Input: Image Tensor<br/>(batch, height, width, channels)"]
    
    subgraph VisionTransformerMoe["VisionTransformerMoe.__call__()"]
        Conv["nn.Conv layer<br/>name='embedding'<br/>kernel_size=patch_size<br/>strides=patch_size"]
        ReshapeSeq["Reshape<br/>(B,H/P,W/P,D) → (B,S,D)"]
        AddCls["Add cls token (if classifier=='token')<br/>jnp.concatenate([cls, x], axis=1)"]
        
        subgraph EncoderMoeBlock["EncoderMoe (encoder_cls)"]
            PosEmb["add_position_emb()<br/>AddPositionEmbs / sincos2d / none"]
            Drop1["nn.Dropout<br/>dropout_rate"]
            
            subgraph EncoderLoop["For block 0..num_layers-1"]
                IsMoe{"block in<br/>moe['layers']?"}
                
                subgraph DenseEncoder["EncoderBlock (mlp_block=MlpBlock)"]
                    LN1["nn.LayerNorm"]
                    MHSA["MultiHeadDotProductAttention<br/>num_heads"]
                    Drop2["nn.Dropout"]
                    Res1["Residual +"]
                    LN2["nn.LayerNorm"]
                    DenseMLP["MlpBlock<br/>mlp_dim"]
                    Res2["Residual +"]
                end
                
                subgraph MoeEncoder["EncoderBlock (mlp_block=MlpMoeBlock)"]
                    LN3["nn.LayerNorm"]
                    MHSA2["MultiHeadDotProductAttention"]
                    Drop3["nn.Dropout"]
                    Res3["Residual +"]
                    LN4["nn.LayerNorm"]
                    
                    subgraph MlpMoeBlockInner["MlpMoeBlock"]
                        ReshapeGroups["Reshape<br/>(B,S,D) → (G,group_size,D)"]
                        RouterCall["Router (create_router())<br/>→ (dispatcher, metrics)"]
                        SpmdCall["sparse_moe_spmd(MlpBlock)<br/>vmap over experts"]
                        ReshapeBack["Reshape<br/>(G,group_size,D) → (B,S,D)"]
                    end
                    
                    Res4["Residual +"]
                end
            end
            
            EncNorm["nn.LayerNorm<br/>name='encoder_norm'"]
        end
        
        GetRepr["Get Representation"]
        TokenClass["classifier=='token'<br/>x[:, 0]"]
        GapClass["classifier=='gap'<br/>x.mean(axis=1)"]
        MapClass["classifier=='map'<br/>MapHead(x)"]
        
        PreLogits["representation_size layer<br/>nn.Dense + nn.tanh (optional)"]
        HeadDense["nn.Dense<br/>name='head'<br/>features=num_classes"]
    end
    
    OutputLogits["Output: Logits<br/>(batch, num_classes)"]
    OutputMetrics["Output: Metrics<br/>{'auxiliary_loss': ...}"]
    
    InputImage --> Conv
    Conv --> ReshapeSeq
    ReshapeSeq --> AddCls
    AddCls --> PosEmb
    PosEmb --> Drop1
    Drop1 --> EncoderLoop
    
    IsMoe -->|No| DenseEncoder
    DenseEncoder --> IsMoe
    
    IsMoe -->|Yes| MoeEncoder
    ReshapeGroups --> RouterCall
    RouterCall --> SpmdCall
    SpmdCall --> ReshapeBack
    MoeEncoder --> IsMoe
    
    EncoderLoop --> EncNorm
    EncNorm --> GetRepr
    
    GetRepr --> TokenClass
    GetRepr --> GapClass
    GetRepr --> MapClass
    
    TokenClass --> PreLogits
    GapClass --> PreLogits
    MapClass --> PreLogits
    
    PreLogits --> HeadDense
    HeadDense --> OutputLogits
    EncNorm --> OutputMetrics
```

**Key Code Entity Mappings:**

| Natural Language | Code Entity | Location |
|------------------|-------------|----------|
| Model Container | `VisionTransformerMoe` | [vmoe/nn/vit_moe.py:311]() |
| Patch Embedding | `nn.Conv` with `name='embedding'` | [vmoe/nn/vit_moe.py:337-339]() |
| Encoder Stack | `EncoderMoe` | [vmoe/nn/vit_moe.py:186]() |
| Encoder Block | `EncoderBlock` | [vmoe/nn/vit_moe.py:151]() |
| Dense MLP | `MlpBlock` | [vmoe/nn/vit_moe.py:38]() |
| Sparse MoE Layer | `MlpMoeBlock` | [vmoe/nn/vit_moe.py:48]() |
| Router | `create_router()` method | [vmoe/nn/vit_moe.py:76-88]() |
| Expert Application | `sparse_moe_spmd` | [vmoe/moe.py:388]() |
| Token Dispatcher | `BaseDispatcher` subclasses | [vmoe/moe.py:50-228]() |
| Attention Pooling | `MapHead` | [vmoe/nn/vit_moe.py:127]() |

**Sources:** [vmoe/nn/vit_moe.py:311-383](), [vmoe/nn/vit_moe.py:186-264](), [vmoe/nn/vit_moe.py:48-124](), [vmoe/moe.py:388-448]()

## Expert Parameter Initialization

The `split_rngs` parameter in `MlpMoeBlock` controls whether each expert is initialized with a different random seed. This is implemented via the `create_split_rngs()` method [vmoe/nn/vit_moe.py:90-99]():

**Options:**
- `split_rngs=False`: All experts share the same initialization (identical parameters at initialization)
- `split_rngs=True`: Both `params` and `dropout` RNGs are split per expert
- `split_rngs=('params',)`: Only parameter RNGs are split; dropout RNGs are shared
- `split_rngs=('dropout',)`: Only dropout RNGs are split; parameter RNGs are shared

The split RNGs mapping is passed to `sparse_moe_spmd`, which uses Flax's `vmap` with the `split_rngs` argument to control RNG behavior across experts.

**Sources:** [vmoe/nn/vit_moe.py:90-99](), [vmoe/nn/vit_moe.py:110-120]()

## External Model Support

The codebase also provides wrappers for external models to work with the VMoE training infrastructure [vmoe/nn/external.py:1-50]():

- `MlpMixer`: Official MLP-Mixer implementation wrapped with deterministic mode
- `VisionTransformer`: Official ViT implementation wrapped with deterministic mode

Both wrappers:
1. Convert `deterministic` flag to `train` flag (inverted logic)
2. Return a tuple `(output, {})` to match VMoE's `(output, metrics)` signature
3. Handle `ml_collections.ConfigDict` conversions for patches/resnet configurations

**Sources:** [vmoe/nn/external.py:1-50]()

---

# Page: VisionTransformerMoe

# VisionTransformerMoe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/nn/external.py](vmoe/nn/external.py)
- [vmoe/nn/vit_moe.py](vmoe/nn/vit_moe.py)
- [vmoe/nn/vit_moe_test.py](vmoe/nn/vit_moe_test.py)

</details>



## Purpose and Scope

This page documents the `VisionTransformerMoe` model class and its components, which implement a Vision Transformer architecture with optional Mixture of Experts (MoE) layers. The model processes images through patch embedding, position encoding, transformer encoder blocks, and classification heads. This page covers the overall model structure, patch embedding, position encoding strategies, encoder architecture, and classification head variants.

For detailed documentation of MoE layer internals (routing strategies, dispatchers, and SPMD execution), see [MoE Layers and Routing](#3.2).

**Sources:** [vmoe/nn/vit_moe.py:1-384]()

---

## Architecture Overview

The `VisionTransformerMoe` class implements the vision transformer with sparse MoE architecture described in the [V-MoE paper](https://arxiv.org/abs/2106.05974). The model follows this processing pipeline:

```mermaid
graph TB
    Input["Input Image<br/>(batch, H, W, channels)"]
    PatchEmbed["Patch Embedding<br/>Conv(kernel=patch_size, stride=patch_size)"]
    Flatten["Flatten to Sequence<br/>(batch, num_patches, hidden_size)"]
    ClsToken["Optional: Add CLS Token<br/>if classifier='token'"]
    PosEmbed["Add Position Embeddings<br/>learned | sincos2d | none"]
    EncoderMoe["EncoderMoe<br/>N transformer blocks"]
    ClassHead["Classification Head<br/>token | gap | map"]
    PreLogits["Optional: Representation Layer<br/>Dense + tanh"]
    Output["Output Logits<br/>(batch, num_classes)"]
    
    Input --> PatchEmbed
    PatchEmbed --> Flatten
    Flatten --> ClsToken
    ClsToken --> PosEmbed
    PosEmbed --> EncoderMoe
    EncoderMoe --> ClassHead
    ClassHead --> PreLogits
    PreLogits --> Output
```

**Sources:** [vmoe/nn/vit_moe.py:311-383]()

---

## VisionTransformerMoe Class

### Class Definition

The `VisionTransformerMoe` class is defined in [vmoe/nn/vit_moe.py:311-383]() with the following key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_classes` | `Optional[int]` | Number of output classes. If `None`, returns features instead of logits |
| `patch_size` | `Tuple[int, int]` | Height and width of each patch (e.g., `(16, 16)`) |
| `hidden_size` | `int` | Dimensionality of token embeddings throughout the model |
| `encoder` | `KwArgs` | Configuration dictionary passed to `EncoderMoe` |
| `classifier` | `str` | Pooling strategy: `'token'`, `'gap'`, or `'map'` (default: `'token'`) |
| `representation_size` | `Optional[int]` | If set, adds a dense layer before classification head |
| `deterministic` | `bool` | If `True`, disables dropout (default: `False`) |
| `head_bias_init` | `float` | Initial bias value for classification head (default: `0.0`) |
| `head_kernel_zero_init` | `bool` | If `True`, initializes head kernel to zeros (default: `True`) |
| `encoder_cls` | `Type[nn.Module]` | Encoder class to use (default: `EncoderMoe`) |

**Sources:** [vmoe/nn/vit_moe.py:311-325]()

### Forward Pass

The `__call__` method [vmoe/nn/vit_moe.py:335-383]() implements the forward pass:

```mermaid
graph LR
    subgraph "Stage 1: Patch Embedding"
        A["Input<br/>(B, H, W, C)"] --> B["Conv Layer<br/>kernel=patch_size<br/>stride=patch_size"]
        B --> C["Output<br/>(B, h, w, hidden_size)"]
    end
    
    subgraph "Stage 2: Sequence Formation"
        C --> D["Reshape<br/>(B, h*w, hidden_size)"]
        D --> E{"classifier<br/>=='token'?"}
        E -->|Yes| F["Prepend CLS<br/>(B, h*w+1, hidden_size)"]
        E -->|No| G["Keep as-is<br/>(B, h*w, hidden_size)"]
        F --> H["Sequence Ready"]
        G --> H
    end
    
    subgraph "Stage 3: Encoding"
        H --> I["EncoderMoe"]
        I --> J["Encoded<br/>+ metrics"]
    end
    
    subgraph "Stage 4: Pooling & Classification"
        J --> K["Classification Head"]
        K --> L["Optional: Representation Layer"]
        L --> M["Final Output<br/>logits or features"]
    end
```

**Returns:** A tuple `(output, metrics)` where:
- `output`: Logits of shape `(batch, num_classes)` if `num_classes` is set, otherwise features
- `metrics`: Dictionary containing auxiliary losses from MoE layers

**Sources:** [vmoe/nn/vit_moe.py:335-383]()

---

## Patch Embedding

The patch embedding layer converts images into sequences of tokens. It uses a single convolutional layer with kernel size and stride equal to the patch size, effectively non-overlapping patch extraction.

**Implementation:** [vmoe/nn/vit_moe.py:337-339]()

```python
x = nn.Conv(
    features=self.hidden_size, 
    kernel_size=self.patch_size,
    strides=self.patch_size, 
    padding='VALID', 
    name='embedding')(inputs)
```

**Behavior:**
- Input: `(batch, height, width, channels)`
- Output: `(batch, height/patch_size[0], width/patch_size[1], hidden_size)`
- The output is then reshaped to `(batch, num_patches, hidden_size)` where `num_patches = (H/pH) × (W/pW)`

**Example Configuration:**
- Image size: `224 × 224 × 3`
- Patch size: `16 × 16`
- Hidden size: `768`
- Result: `(batch, 196, 768)` where `196 = 14 × 14`

**Sources:** [vmoe/nn/vit_moe.py:337-348](), [vmoe/nn/vit_moe_test.py:179]()

---

## Position Embeddings

The `EncoderMoe` class supports three position embedding strategies, configured via the `position_emb` parameter in the encoder configuration.

### Position Embedding Types

```mermaid
graph TB
    PosEmb["Position Embedding Strategy"]
    
    PosEmb --> Learned["'learned'<br/>(default)"]
    PosEmb --> SinCos["'sincos2d'"]
    PosEmb --> None["'none'"]
    
    Learned --> L1["Trainable parameter<br/>shape: (1, seq_len, hidden_size)"]
    Learned --> L2["Initialized: N(0, 0.02)"]
    Learned --> L3["Added to input sequence"]
    
    SinCos --> S1["Fixed 2D sin/cos encoding"]
    SinCos --> S2["Requires: h, w, temperature"]
    SinCos --> S3["Handles CLS token if present"]
    
    None --> N1["No position information"]
    None --> N2["Purely content-based"]
```

**Sources:** [vmoe/nn/vit_moe.py:266-308]()

### Learned Position Embeddings

**Configuration:**
```python
encoder: {
  'position_emb': {'name': 'learned'}  # or omit for default
}
```

**Implementation:** [vmoe/nn/vit_moe.py:273-276]()
- Uses `AddPositionEmbs` from `vit_jax.models_vit`
- Initialized with `nn.initializers.normal(stddev=0.02)` (from BERT)
- Trainable parameter of shape `(1, seq_length, hidden_size)`
- Added element-wise to input sequence

**Sources:** [vmoe/nn/vit_moe.py:273-276](), [vmoe/nn/vit_moe_test.py:79-91]()

### Sincos2D Position Embeddings

**Configuration:**
```python
encoder: {
  'position_emb': {
    'name': 'sincos2d',
    'h': 14,  # grid height (auto-set by VisionTransformerMoe)
    'w': 14,  # grid width (auto-set by VisionTransformerMoe)
    'temperature': 10000.0  # optional, default: 10000.0
  }
}
```

**Implementation:** [vmoe/nn/vit_moe.py:277-307]()

The 2D sinusoidal-cosine position embedding follows the MoCo v3 approach:

1. Create 2D grid coordinates: `y, x = jnp.mgrid[:h, :w]`
2. Compute frequency bands: `omega = 1 / (temperature ** (d / (d-1)))` for `d = 0..hidden_size/4-1`
3. Generate four embedding components:
   - `sin(x * omega)` - shape `(n, hidden_size/4)`
   - `cos(x * omega)` - shape `(n, hidden_size/4)`
   - `sin(y * omega)` - shape `(n, hidden_size/4)`
   - `cos(y * omega)` - shape `(n, hidden_size/4)`
4. Concatenate to form `(num_patches, hidden_size)`

**Special Handling:**
- If sequence length equals `h × w`: Apply to all tokens
- If sequence length equals `h × w + 1`: Skip first token (CLS token), apply to rest
- Otherwise: Raise `ValueError`

**Requirements:**
- `hidden_size` must be divisible by 4 and ≥ 8
- Sequence length must match grid size (with optional CLS token)

**Sources:** [vmoe/nn/vit_moe.py:277-307](), [vmoe/nn/vit_moe_test.py:93-137]()

### No Position Embeddings

**Configuration:**
```python
encoder: {
  'position_emb': {'name': 'none'}
}
```

**Implementation:** [vmoe/nn/vit_moe.py:271-272]()
- Simply returns the input unchanged
- Model relies purely on content information

**Sources:** [vmoe/nn/vit_moe.py:271-272]()

---

## EncoderMoe Structure

The `EncoderMoe` class [vmoe/nn/vit_moe.py:186-308]() implements a transformer encoder where specific layers can optionally use MoE blocks instead of dense MLPs.

### Configuration

| Attribute | Type | Description |
|-----------|------|-------------|
| `num_layers` | `int` | Total number of encoder blocks |
| `mlp_dim` | `int` | Hidden dimension of MLP bottleneck |
| `num_heads` | `int` | Number of attention heads |
| `dropout_rate` | `float` | Dropout rate after attention and in MLPs (default: `0.0`) |
| `attention_dropout_rate` | `float` | Dropout rate within attention (default: `0.0`) |
| `attention_qk_norm` | `bool` | Whether to normalize queries and keys in attention (default: `False`) |
| `moe` | `Optional[KwArgs]` | Configuration for MoE layers (see below) |
| `deterministic` | `bool` | If `True`, disables dropout (default: `False`) |
| `dtype` | `Optional[DType]` | Data type for computations (default: `None`) |
| `position_emb` | `Optional[KwArgs]` | Position embedding configuration (default: learned) |

**Sources:** [vmoe/nn/vit_moe.py:186-224]()

### MoE Layer Selection

MoE layers are specified via the `moe` configuration dictionary. The `'layers'` key contains a tuple of block indices (0-indexed) that should use MoE instead of dense MLPs.

**Example:**
```python
encoder = EncoderMoe(
  num_layers=12,
  mlp_dim=3072,
  num_heads=12,
  moe={
    'layers': (6, 8, 10),  # Blocks 6, 8, 10 use MoE
    'num_experts': 32,
    'group_size': 2048,
    'router': { ... }
  }
)
```

```mermaid
graph TB
    subgraph "Encoder Blocks"
        B0["Block 0<br/>Dense MLP"]
        B1["Block 1<br/>Dense MLP"]
        B2["..."]
        B6["Block 6<br/>MoE MLP"]
        B7["Block 7<br/>Dense MLP"]
        B8["Block 8<br/>MoE MLP"]
        B9["Block 9<br/>Dense MLP"]
        B10["Block 10<br/>MoE MLP"]
        B11["Block 11<br/>Dense MLP"]
    end
    
    B0 --> B1
    B1 --> B2
    B2 --> B6
    B6 --> B7
    B7 --> B8
    B8 --> B9
    B9 --> B10
    B10 --> B11
```

**Implementation Details:** [vmoe/nn/vit_moe.py:236-259]()
1. Extract `moe['layers']` to determine which blocks use MoE
2. Create `MlpBlock` class with dense MLP parameters
3. Create `MlpMoeBlock` class with MoE parameters
4. Iterate through blocks, selecting appropriate MLP class
5. Accumulate auxiliary losses from MoE blocks

**Sources:** [vmoe/nn/vit_moe.py:228-264](), [vmoe/nn/vit_moe_test.py:36-52]()

---

## EncoderBlock Structure

The `EncoderBlock` class [vmoe/nn/vit_moe.py:151-183]() implements a single transformer block with two sub-layers: multi-head self-attention and an MLP (either dense or MoE).

### Architecture

```mermaid
graph TB
    Input["Input<br/>(batch, seq_len, hidden)"]
    
    subgraph "Attention Sub-layer"
        LN1["LayerNorm"]
        MHSA["MultiHeadDotProductAttention<br/>num_heads, dropout_rate"]
        Drop1["Dropout"]
        Res1["Residual +"]
    end
    
    subgraph "MLP Sub-layer"
        LN2["LayerNorm"]
        MLP["MlpBlock or MlpMoeBlock<br/>mlp_dim, dropout_rate"]
        Res2["Residual +"]
    end
    
    Input --> LN1
    LN1 --> MHSA
    MHSA --> Drop1
    Drop1 --> Res1
    Input --> Res1
    
    Res1 --> LN2
    LN2 --> MLP
    MLP --> Res2
    Res1 --> Res2
    
    Res2 --> Output["Output<br/>(batch, seq_len, hidden)<br/>+ optional metrics"]
```

**Key Features:**
1. **Pre-normalization:** LayerNorm is applied before each sub-layer
2. **Residual connections:** Skip connections around both sub-layers
3. **Configurable attention:** Supports QK normalization and configurable dropout
4. **Flexible MLP:** Accepts either `MlpBlock` (dense) or `MlpMoeBlock` (sparse) via `mlp_block` parameter

**Sources:** [vmoe/nn/vit_moe.py:151-183]()

### MlpBlock (Dense)

The `MlpBlock` class [vmoe/nn/vit_moe.py:38-45]() is a simple two-layer MLP with GELU activation:

**Structure:**
1. `Dense(mlp_dim)` - Expansion layer
2. `gelu` activation
3. `Dropout(dropout_rate)`
4. `Dense(hidden_size)` - Projection layer
5. `Dropout(dropout_rate)`

**Parameters:**
- Inherits from `vit_jax.models_vit.MlpBlock`
- Modified to accept `dtype`, `dropout_rate`, and `deterministic` attributes

**Sources:** [vmoe/nn/vit_moe.py:38-45]()

### MlpMoeBlock (Sparse)

The `MlpMoeBlock` class [vmoe/nn/vit_moe.py:48-124]() implements a sparse mixture of experts where tokens are routed to a subset of expert MLPs.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `mlp_dim` | `int` | Hidden dimension for each expert MLP |
| `num_experts` | `int` | Total number of expert networks |
| `group_size` | `int` | Tokens are grouped and routed independently per group |
| `dropout_rate` | `float` | Dropout rate within expert MLPs |
| `deterministic` | `bool` | If `True`, disables router noise and dropout |
| `router` | `Optional[KwArgs]` | Router configuration (see page 3.2) |
| `dtype` | `Optional[DType]` | Data type for computations |
| `split_rngs` | `Union[bool, Iterable[str]]` | Whether to use different RNG keys for each expert |

**Processing Flow:**

```mermaid
graph TB
    Input["Input<br/>(num_seqs, seq_length, hidden)"]
    Reshape1["Reshape to Groups<br/>(num_groups, group_size, hidden)"]
    Router["Router<br/>Returns dispatcher + metrics"]
    SparseMoe["sparse_moe_spmd<br/>Apply experts via dispatcher"]
    Reshape2["Reshape to Original<br/>(num_seqs, seq_length, hidden)"]
    
    Input --> Reshape1
    Reshape1 --> Router
    Router --> SparseMoe
    SparseMoe --> Reshape2
    
    subgraph "sparse_moe_spmd internals"
        Dispatch["_dispatch<br/>Scatter tokens to experts"]
        ApplyExperts["Apply MlpBlock<br/>per expert in parallel"]
        Receive["_receive<br/>Gather tokens from experts"]
        
        Dispatch --> ApplyExperts
        ApplyExperts --> Receive
    end
    
    SparseMoe -.-> Dispatch
```

**Implementation Details:** [vmoe/nn/vit_moe.py:102-123]()
1. Input is reshaped from `(num_seqs, seq_length, hidden)` to `(num_groups, group_size, hidden)` where `num_groups = (num_seqs × seq_length) / group_size`
2. Router produces a dispatcher that determines token-to-expert assignments
3. `vmoe.moe.sparse_moe_spmd` applies expert MLPs in parallel across devices
4. Output is reshaped back to original dimensions
5. Returns both output tokens and routing metrics (including auxiliary losses)

**Split RNGs:** [vmoe/nn/vit_moe.py:91-99]()
- If `split_rngs=True`: Each expert uses a different random seed for initialization and dropout
- If `split_rngs=False`: All experts share the same random seed
- Can specify specific RNG streams: `split_rngs=['params', 'dropout']`

**Sources:** [vmoe/nn/vit_moe.py:48-124](), [vmoe/nn/vit_moe_test.py:200-222]()

---

## Classification Heads

The `VisionTransformerMoe` supports three pooling strategies to convert the sequence of token embeddings into a single vector for classification.

### Classification Head Types

```mermaid
graph TB
    Encoded["Encoded Sequence<br/>(batch, seq_len, hidden)"]
    
    Encoded --> Token["classifier='token'<br/>or '0'"]
    Encoded --> GAP["classifier='gap'"]
    Encoded --> MAP["classifier='map'"]
    
    Token --> T1["Extract First Token<br/>x = x[:, 0]"]
    GAP --> G1["Global Average Pooling<br/>x = x.mean(axis=1)"]
    MAP --> M1["Multihead Attention Pooling<br/>MapHead module"]
    
    T1 --> Rep["Optional: Representation Layer"]
    G1 --> Rep
    M1 --> Rep
    
    Rep --> Head["Classification Head<br/>Dense(num_classes)"]
    Head --> Output["Logits<br/>(batch, num_classes)"]
```

**Sources:** [vmoe/nn/vit_moe.py:358-368]()

### Token Classifier

**Configuration:** `classifier='token'` or `classifier='0'`

**Behavior:** [vmoe/nn/vit_moe.py:350-353, 358-359]()
1. Prepends a learnable CLS token to the sequence before encoding
2. After encoding, extracts the first token: `x = x[:, 0]`
3. This token attends to all other tokens and aggregates information

**Parameter:**
- `'cls'`: Learnable parameter of shape `(1, 1, hidden_size)`, initialized to zeros

**Sources:** [vmoe/nn/vit_moe.py:350-353, 358-359](), [vmoe/nn/vit_moe_test.py:232]()

### Global Average Pooling (GAP)

**Configuration:** `classifier='gap'`

**Behavior:** [vmoe/nn/vit_moe.py:360-361]()
- Computes mean across the sequence dimension: `x = x.mean(axis=1)`
- No additional parameters
- Simple and efficient

**Sources:** [vmoe/nn/vit_moe.py:360-361](), [vmoe/nn/vit_moe_test.py:231]()

### Multihead Attention Pooling (MAP)

**Configuration:** `classifier='map'`

**Implementation:** The `MapHead` class [vmoe/nn/vit_moe.py:127-148]() implements learned attention pooling:

```mermaid
graph TB
    Input["Input Sequence<br/>(batch, seq_len, hidden)"]
    Probe["Learnable Probe<br/>(1, 1, hidden)<br/>Tiled to (batch, 1, hidden)"]
    MHSA["MultiHeadDotProductAttention<br/>query=probe, kv=input"]
    LN["LayerNorm"]
    MLP["MlpBlock"]
    Res["Residual +"]
    Extract["Extract Single Token<br/>x = x[:, 0]"]
    
    Input --> MHSA
    Probe --> MHSA
    MHSA --> LN
    LN --> MLP
    MLP --> Res
    MHSA --> Res
    Res --> Extract
```

**Parameters:**
- `'probe'`: Learnable query vector, shape `(1, 1, hidden_size)`, Xavier initialized
- Attention parameters: `num_heads`, `qk_norm`
- MLP parameters: `mlp_dim`

**Behavior:**
1. A learnable probe attends to all sequence tokens via multi-head attention
2. The attended representation passes through LayerNorm and MLP
3. Residual connection from attention output
4. Extract the single resulting token: `x[:, 0, :]`

**Sources:** [vmoe/nn/vit_moe.py:127-148](), [vmoe/nn/vit_moe_test.py:225-230]()

---

## Representation Layer and Head

### Optional Representation Layer

If `representation_size` is specified, an additional layer is inserted before the classification head:

**Implementation:** [vmoe/nn/vit_moe.py:369-373]()
```python
if self.representation_size is not None:
  x = nn.Dense(features=self.representation_size, name='pre_logits')(x)
  x = nn.tanh(x)
```

**Purpose:**
- Projects features to a different dimensionality
- Applies tanh activation
- Named `'pre_logits'` in the parameter tree
- Common in transfer learning scenarios

**Sources:** [vmoe/nn/vit_moe.py:369-373]()

### Classification Head

**Implementation:** [vmoe/nn/vit_moe.py:374-383]()

If `num_classes` is specified:
```python
logits = nn.Dense(
    features=self.num_classes,
    name='head',
    kernel_init=self.kernel_init,  # zeros if head_kernel_zero_init=True
    bias_init=nn.initializers.constant(self.head_bias_init))(x)
return logits, metrics
```

If `num_classes` is `None`:
```python
return x, metrics  # Return features instead of logits
```

**Default Initialization:**
- `head_kernel_zero_init=True`: Kernel initialized to zeros
- `head_bias_init=0.0`: Bias initialized to zero

**Rationale:** Zero initialization for the head is common when fine-tuning, allowing the model to start from uniform predictions.

**Sources:** [vmoe/nn/vit_moe.py:328-333, 374-383]()

---

## Configuration Examples

### Standard ViT-like Configuration (No MoE)

```python
config = {
  'num_classes': 1000,
  'patch_size': (16, 16),
  'hidden_size': 768,
  'encoder': {
    'num_layers': 12,
    'mlp_dim': 3072,
    'num_heads': 12,
    'dropout_rate': 0.1,
    'attention_dropout_rate': 0.0,
    # No 'moe' key means all layers use dense MLPs
  },
  'classifier': 'token',
  'representation_size': None,
}
```

**Sources:** [vmoe/nn/vit_moe_test.py:28-58]()

### V-MoE Configuration

```python
config = {
  'num_classes': 1000,
  'patch_size': (16, 16),
  'hidden_size': 768,
  'encoder': {
    'num_layers': 12,
    'mlp_dim': 3072,
    'num_heads': 12,
    'dropout_rate': 0.1,
    'attention_dropout_rate': 0.0,
    'moe': {
      'layers': (6, 7, 8, 9, 10, 11),  # Last 6 layers use MoE
      'num_experts': 32,
      'group_size': 2048,
      'router': {
        'name': 'NoisyTopExpertsPerItemRouter',
        'num_selected_experts': 2,
        'noise_std': 1.0,
        'importance_loss_weight': 0.01,
        'load_loss_weight': 0.01,
        'dispatcher': {
          'name': 'einsum',
          'capacity': 1.25,  # capacity_factor
          'batch_priority': True,
          'bfloat16': True,
        }
      },
      'split_rngs': ['params'],  # Each expert uses different random seed
    },
    'position_emb': {'name': 'learned'},
  },
  'classifier': 'token',
  'representation_size': None,
}
```

**Sources:** [vmoe/nn/vit_moe_test.py:28-58]()

### Sincos2D Position Embeddings

```python
config = {
  'num_classes': 1000,
  'patch_size': (16, 16),
  'hidden_size': 768,
  'encoder': {
    'num_layers': 12,
    'mlp_dim': 3072,
    'num_heads': 12,
    'position_emb': {
      'name': 'sincos2d',
      'temperature': 10000.0,
      # h and w are auto-populated by VisionTransformerMoe
    },
    # ... rest of config
  },
  'classifier': 'gap',  # Often used with sincos2d
}
```

**Note:** When using `sincos2d`, the `VisionTransformerMoe` automatically populates the `'h'` and `'w'` fields based on the patch embedding output shape [vmoe/nn/vit_moe.py:343-346]().

**Sources:** [vmoe/nn/vit_moe.py:343-346](), [vmoe/nn/vit_moe_test.py:143-145]()

---

## Initialization and Usage

### Basic Initialization

```python
import jax
import jax.numpy as jnp
from vmoe.nn import vit_moe

# Create model
model = vit_moe.VisionTransformerMoe(
    num_classes=1000,
    patch_size=(16, 16),
    hidden_size=768,
    encoder={
        'num_layers': 12,
        'mlp_dim': 3072,
        'num_heads': 12,
        'moe': {
            'layers': (10, 11),
            'num_experts': 32,
            'group_size': 2048,
        }
    },
    classifier='token',
)

# Initialize parameters
rng = jax.random.PRNGKey(0)
rngs = {
    'params': jax.random.PRNGKey(0),
    'gating': jax.random.PRNGKey(1),  # For router noise
}
inputs = jnp.zeros((2, 224, 224, 3))  # Batch of 2 images
variables = model.init(rngs, inputs)

# Forward pass
logits, metrics = model.apply(variables, inputs, rngs={'gating': jax.random.PRNGKey(2)})
```

**PRNG Keys Required:**
- `'params'`: For parameter initialization
- `'gating'`: For router noise (if using stochastic routing)
- `'dropout'`: For dropout (if `deterministic=False` and `dropout_rate > 0`)

**Sources:** [vmoe/nn/vit_moe_test.py:148-198]()

### Parameter Tree Structure

The parameter tree for a model with MoE layers has the following structure:

```
params/
├── embedding/                    # Patch embedding conv layer
│   ├── kernel: (patch_h, patch_w, channels, hidden_size)
│   └── bias: (hidden_size,)
├── Encoder/
│   ├── posembed_input/           # If using learned position embeddings
│   │   └── pos_embedding: (1, seq_len, hidden_size)
│   ├── encoderblock_0/           # Dense block
│   │   ├── LayerNorm_0/
│   │   ├── SelfAttention/
│   │   ├── LayerNorm_1/
│   │   └── Mlp/
│   │       ├── Dense_0/
│   │       └── Dense_1/
│   ├── encoderblock_1/           # MoE block
│   │   ├── LayerNorm_0/
│   │   ├── SelfAttention/
│   │   ├── LayerNorm_1/
│   │   └── Moe/
│   │       ├── Router/
│   │       │   └── dense/
│   │       │       └── kernel: (hidden_size, num_experts)
│   │       └── Mlp/
│   │           ├── Dense_0/
│   │           │   ├── kernel: (num_experts, hidden_size, mlp_dim)
│   │           │   └── bias: (num_experts, mlp_dim)
│   │           └── Dense_1/
│   │               ├── kernel: (num_experts, mlp_dim, hidden_size)
│   │               └── bias: (num_experts, hidden_size)
│   └── encoder_norm/
├── cls/                          # If classifier='token'
├── MapHead/                      # If classifier='map'
│   ├── probe: (1, 1, hidden_size)
│   ├── MultiHeadDotProductAttention/
│   ├── LayerNorm/
│   └── Mlp/
├── pre_logits/                   # If representation_size is set
│   ├── kernel: (hidden_size, representation_size)
│   └── bias: (representation_size,)
└── head/
    ├── kernel: (hidden_size or representation_size, num_classes)
    └── bias: (num_classes,)
```

**Key Observations:**
- MoE expert parameters have an extra leading dimension for `num_experts`
- Router parameters are separate from expert parameters
- Position embeddings are optional depending on configuration

**Sources:** [vmoe/nn/vit_moe_test.py:159-187]()

---

## Metrics Output

The model returns a `metrics` dictionary containing auxiliary losses from MoE layers:

### Metrics Structure

```python
metrics = {
  'encoderblock_6': {
    'auxiliary_loss': <scalar>,
    'fraction_tokens_left_behind': <scalar>,
    'router_z_loss': <scalar>,
    # ... other router-specific metrics
  },
  'encoderblock_8': { ... },
  'encoderblock_10': { ... },
  'auxiliary_loss': <sum of all auxiliary losses>
}
```

**Key Metrics:**
- `'auxiliary_loss'`: Total auxiliary loss (sum across all MoE blocks)
- `'fraction_tokens_left_behind'`: Fraction of tokens that couldn't be routed due to capacity constraints
- `'router_z_loss'`: Router logit regularization loss
- Per-block metrics under `'encoderblock_{i}'` keys

**Usage:** The `'auxiliary_loss'` is typically added to the main training loss to encourage load balancing across experts.

**Sources:** [vmoe/nn/vit_moe.py:262-263](), [vmoe/nn/vit_moe_test.py:197]()

---

## Relation to Standard Vision Transformer

The `vmoe.nn.external` module [vmoe/nn/external.py:1-50]() provides wrappers for standard Vision Transformer and MLP-Mixer models to work with the VMoE codebase:

```mermaid
graph TB
    subgraph "Standard Models (vit_jax)"
        StandardViT["models_vit.VisionTransformer"]
        StandardMixer["models_mixer.MlpMixer"]
    end
    
    subgraph "VMoE Wrappers"
        WrappedViT["external.VisionTransformer<br/>+deterministic attribute<br/>+returns (output, {})"]
        WrappedMixer["external.MlpMixer<br/>+deterministic attribute<br/>+returns (output, {})"]
    end
    
    subgraph "VMoE Model"
        VitMoe["vit_moe.VisionTransformerMoe<br/>+deterministic attribute<br/>+returns (output, metrics)"]
    end
    
    StandardViT -.->|wrapped by| WrappedViT
    StandardMixer -.->|wrapped by| WrappedMixer
    
    WrappedViT -.->|similar API| VitMoe
    WrappedMixer -.->|similar API| VitMoe
```

**Key Differences:**
1. **Return signature:** Standard ViT returns logits; VMoE models return `(logits, metrics)`
2. **Deterministic flag:** VMoE uses `deterministic` attribute instead of `train` argument
3. **MoE layers:** Only `VisionTransformerMoe` supports sparse MoE layers

**Sources:** [vmoe/nn/external.py:1-50]()

---

# Page: MoE Layers and Routing

# MoE Layers and Routing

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

</details>



## Purpose and Scope

This document provides a comprehensive guide to Mixture of Experts (MoE) layers and routing mechanisms in VMoE. It covers the implementation of sparse MoE layers that replace standard MLP blocks in specific encoder layers, the routing strategies that determine how tokens are assigned to experts, the dispatcher implementations that manage data flow, and the SPMD (Single Program, Multiple Data) execution pattern that distributes experts across devices.

For information about the overall Vision Transformer architecture and how MoE layers integrate into the encoder, see [VisionTransformerMoe](#3.1). For distributed computing infrastructure including device mesh management and partitioning strategies, see [Mesh and Partitioning](#5.1).

---

## Overview: MoE Layers in VMoE

MoE layers replace standard MLP blocks in selected transformer encoder layers. Instead of processing all tokens through a single MLP, each token is routed to a subset of "expert" MLPs based on a learned routing function. This enables scaling model capacity without proportionally increasing computation cost.

### Key Components

| Component | Purpose | Primary Implementation |
|-----------|---------|----------------------|
| **Router** | Computes gating scores and selects experts for each token | `vmoe.nn.routing` module |
| **Dispatcher** | Manages data movement between tokens and experts | `BaseDispatcher` and subclasses in [vmoe/moe.py]()|
| **Expert Networks** | Individual MLP blocks, one per expert | `MlpBlock` wrapped with `sparse_moe_spmd` |
| **SPMD Transform** | Distributes experts across devices | `sparse_moe_spmd` in [vmoe/moe.py:388-448]()|

**Architectural Context**

```mermaid
graph TB
    Input["Input Tokens<br/>(G, S, hidden_size)"]
    Router["Router<br/>NoisyTopExpertsPerItemRouter"]
    Dispatcher["Dispatcher<br/>BaseDispatcher"]
    SparseMoe["sparse_moe_spmd<br/>SPMD Transform"]
    Experts["Expert MLPs<br/>(E experts)"]
    Output["Output Tokens<br/>(G, S, hidden_size)"]
    Metrics["Routing Metrics<br/>auxiliary_loss, etc"]
    
    Input --> Router
    Router -->|"gates, routing decisions"| Dispatcher
    Dispatcher -->|"dispatch(data)"| SparseMoe
    SparseMoe --> Experts
    Experts --> SparseMoe
    SparseMoe -->|"expert outputs"| Dispatcher
    Dispatcher -->|"combine(outputs)"| Output
    Router -.->|"metrics"| Metrics
    
    classDef moe fill:#f9f9f9,stroke:#333,stroke-width:2px
    class Router,Dispatcher,SparseMoe,Experts moe
```

**Diagram: MoE Layer Data Flow**

Sources: [vmoe/nn/vit_moe.py:48-124](), [vmoe/moe.py:388-448]()

---

## Routing Strategies

VMoE supports two primary routing strategies that determine how tokens are assigned to experts. Each strategy makes different trade-offs between load balancing and routing flexibility.

### Routing Strategy Comparison

| Strategy | Description | Guarantees | Use Case |
|----------|-------------|------------|----------|
| **Top-Experts-Per-Item** | Each token selects K experts | Fixed K experts per token | Standard MoE training |
| **Top-Items-Per-Expert** | Each expert selects C tokens | Balanced expert load (all experts process C tokens) | Perfect load balancing |

### Top-Experts-Per-Item Routing

Each token selects its top-K experts based on gating scores. Experts have a fixed capacity C, so some assignments may be dropped if an expert's buffer is full.

**Algorithm Variants:**
- **Vanilla**: Items in earlier positions have priority
- **Batch Priority Routing (BPR)**: Items with higher max gate scores have priority [arxiv:2106.05974](https://arxiv.org/abs/2106.05974)

```mermaid
graph TB
    Gates["Gates (S, E)<br/>Gating scores per token-expert pair"]
    TopK["jax.lax.top_k<br/>Select K experts per token"]
    Priority{"Batch Priority?"}
    Sort["Sort by max gate score<br/>argsort(-combine_weights[:, 0])"]
    BufferAlloc["Buffer Allocation<br/>cumsum to assign buffer indices"]
    CapacityCheck["Capacity Check<br/>Drop assignments if buffer_idx >= C"]
    Dispatcher["Create Dispatcher<br/>EinsumDispatcher or<br/>ExpertIndicesDispatcher"]
    
    Gates --> TopK
    TopK --> Priority
    Priority -->|"Yes (BPR)"| Sort
    Priority -->|"No (Vanilla)"| BufferAlloc
    Sort --> BufferAlloc
    BufferAlloc --> CapacityCheck
    CapacityCheck --> Dispatcher
    
    classDef routing fill:#f9f9f9,stroke:#333,stroke-width:2px
    class TopK,Sort,BufferAlloc,CapacityCheck routing
```

**Diagram: Top-Experts-Per-Item Routing Flow**

**Implementation Details:**

The routing logic is implemented in [vmoe/moe.py:547-590]() in `_get_top_experts_per_item_common`:

1. **Expert Selection**: Use `jax.lax.top_k` to select K experts with highest gates per token
2. **Priority Sorting** (if BPR): Sort tokens by their maximum gate score
3. **Buffer Index Assignment**: Use cumsum on one-hot expert indices to assign buffer positions
4. **Capacity Enforcement**: Assignments with `buffer_idx >= capacity` are automatically dropped

**Configuration:**
```python
router_config = {
    'name': 'NoisyTopExpertsPerItemRouter',
    'num_selected_experts': 2,  # K = 2
    'dispatcher': {
        'name': 'einsum',  # or 'indices'
        'capacity': 64,    # or use capacity_factor
        'batch_priority': True,  # Enable BPR
    }
}
```

Sources: [vmoe/moe.py:267-328](), [vmoe/moe.py:547-653]()

### Top-Items-Per-Expert Routing

Each expert selects its top-C tokens based on gating scores. This ensures perfect load balancing but means tokens may be processed by varying numbers of experts.

```mermaid
graph TB
    Gates["Gates (S, E)<br/>Gating scores"]
    Transpose["Transpose to (E, S)<br/>Expert-centric view"]
    TopC["jax.lax.top_k<br/>Each expert selects C tokens"]
    OneHot["One-Hot Encoding<br/>Convert to (S, E, C) dispatch matrix"]
    Combine["Compute Combine Weights<br/>einsum('SE,SEC->SEC', gates, dispatch)"]
    Dispatcher["EinsumDispatcher"]
    Metrics["Compute Metrics<br/>num_experts_per_item, gate ranges"]
    
    Gates --> Transpose
    Transpose --> TopC
    TopC --> OneHot
    OneHot --> Combine
    Combine --> Dispatcher
    TopC -.-> Metrics
    
    classDef routing fill:#f9f9f9,stroke:#333,stroke-width:2px
    class TopC,OneHot,Combine routing
```

**Diagram: Top-Items-Per-Expert Routing Flow**

**Key Characteristics:**
- **Perfect Load Balancing**: Every expert processes exactly C tokens
- **Variable Expert Coverage**: Each token may be processed by 0 to E experts
- **Metrics Tracking**: Reports `num_experts_per_item_min`, `num_experts_per_item_max`, and coverage ratios

**Implementation**: [vmoe/moe.py:655-694]()

Sources: [vmoe/moe.py:330-386](), [vmoe/moe.py:655-694]()

---

## Dispatcher Implementations

Dispatchers implement the `BaseDispatcher` interface, providing `dispatch()` and `combine()` methods to move data between tokens and experts. Different implementations offer different performance characteristics.

### Dispatcher Interface

```mermaid
classDiagram
    class BaseDispatcher {
        <<abstract>>
        +dispatch(data: Array) Array
        +combine(data: Array) Array
    }
    
    class EinsumDispatcher {
        +combine_weights: Array
        +dispatch_weights: Array
        +partition_spec: PartitionSpec
        +einsum_precision: Precision
        +dispatch(data: Array) Array
        +combine(data: Array) Array
    }
    
    class ExpertIndicesDispatcher {
        +indices: Array
        +combine_weights: Array
        +num_experts: int
        +capacity: int
        +partition_spec: PartitionSpec
        +dispatch(data: Array) Array
        +combine(data: Array) Array
    }
    
    class DenseEinsumDispatcher {
        +combine_weights: Array
        +partition_spec: PartitionSpec
        +dispatch(data: Array) Array
        +combine(data: Array) Array
    }
    
    class Bfloat16Dispatcher {
        +dispatcher: BaseDispatcher
        +dispatch(data: Array) Array
        +combine(data: Array) Array
    }
    
    BaseDispatcher <|-- EinsumDispatcher
    BaseDispatcher <|-- ExpertIndicesDispatcher
    BaseDispatcher <|-- DenseEinsumDispatcher
    BaseDispatcher <|-- Bfloat16Dispatcher
    Bfloat16Dispatcher o-- BaseDispatcher
```

**Diagram: Dispatcher Class Hierarchy**

Sources: [vmoe/moe.py:50-228]()

### Dispatcher Comparison

| Dispatcher | Shape Notation | Memory Pattern | Best For |
|------------|----------------|----------------|----------|
| **EinsumDispatcher** | `(G,S,E,C)` weights | Dense einsum operations | Sparse routing with moderate K and C |
| **ExpertIndicesDispatcher** | `(G,S,K,2)` indices | Scatter/gather with indices | Sparse routing with small K |
| **DenseEinsumDispatcher** | `(G,S,E)` weights (C=S) | Full dispatch to all experts | Dense MoE or ensemble models |
| **Bfloat16Dispatcher** | Wraps another dispatcher | Reduced bandwidth (bfloat16) | Memory/bandwidth constrained |

**Array Shape Conventions:**
- `G` = num_groups (input is divided into independent groups)
- `S` = group_size (tokens per group)
- `E` = num_experts
- `C` = capacity (max tokens per expert per group)
- `K` = num_selected_experts (for Top-K routing)

### EinsumDispatcher

Uses einsum operations with weight matrices to dispatch and combine data.

**Data Flow:**
```mermaid
graph LR
    subgraph Dispatch
        Input1["data<br/>(G, S, ...)"]
        DW1["dispatch_weights<br/>(G, S, E, C)"]
        Einsum1["einsum<br/>'GSEC,GS...->GEC...'"]
        AllToAll1["_dispatch<br/>All-to-all communication"]
        Output1["dispatched<br/>(E, G*C, ...)"]
        
        Input1 --> Einsum1
        DW1 --> Einsum1
        Einsum1 --> AllToAll1
        AllToAll1 --> Output1
    end
    
    subgraph Combine
        Input2["expert_output<br/>(E, G*C, ...)"]
        AllToAll2["_receive<br/>All-to-all communication"]
        CW2["combine_weights<br/>(G, S, E, C)"]
        Einsum2["einsum<br/>'GSEC,GEC...->GS...'"]
        Output2["combined<br/>(G, S, ...)"]
        
        Input2 --> AllToAll2
        AllToAll2 --> Einsum2
        CW2 --> Einsum2
        Einsum2 --> Output2
    end
```

**Diagram: EinsumDispatcher Data Flow**

**Key Features:**
- `dispatch_weights`: Boolean or float array indicating which items go to which (expert, buffer_position)
- `combine_weights`: Float array with gating scores for weighted combination
- Supports optional `partition_spec` for sharding constraints

**Implementation**: [vmoe/moe.py:127-161]()

Sources: [vmoe/moe.py:127-161]()

### ExpertIndicesDispatcher

Uses scatter/gather operations with explicit (expert, buffer) index pairs.

**Data Flow:**
```mermaid
graph LR
    subgraph Dispatch
        Input1["data<br/>(G, S, ...)"]
        Repeat["repeat K times<br/>(G, S*K, ...)"]
        Indices1["indices<br/>(G, S, K, 2)"]
        Scatter["_scatter_nd<br/>per group"]
        AllToAll1["_dispatch"]
        Output1["dispatched<br/>(E, G*C, ...)"]
        
        Input1 --> Repeat
        Repeat --> Scatter
        Indices1 --> Scatter
        Scatter --> AllToAll1
        AllToAll1 --> Output1
    end
    
    subgraph Combine
        Input2["expert_output<br/>(E, G*C, ...)"]
        AllToAll2["_receive"]
        Indices2["indices<br/>(G, S, K, 2)"]
        Gather["x[expert_idx, buffer_idx]<br/>Gather per group"]
        Weights["combine_weights<br/>(G, S, K)"]
        Einsum["einsum<br/>'GSK...,GSK->GS...'"]
        Output2["combined<br/>(G, S, ...)"]
        
        Input2 --> AllToAll2
        AllToAll2 --> Gather
        Indices2 --> Gather
        Gather --> Einsum
        Weights --> Einsum
        Einsum --> Output2
    end
```

**Diagram: ExpertIndicesDispatcher Data Flow**

**Key Features:**
- Stores explicit `(expert_index, buffer_index)` tuples for each token and K choice
- More memory efficient when K is small
- Uses scatter_nd for dispatch and advanced indexing for combine
- Invalid indices (buffer_idx >= C) are masked during combine

**Implementation**: [vmoe/moe.py:164-210]()

Sources: [vmoe/moe.py:164-210](), [vmoe/moe.py:522-544]()

### All-to-All Communication

Both dispatcher types use `_dispatch` and `_receive` functions to implement all-to-all communication patterns that reshard data between group-first and expert-first layouts.

**Communication Pattern:**

```mermaid
graph TB
    subgraph "_dispatch: Group-first to Expert-first"
        Input1["Input: (G, E, C, ...)<br/>Group-first layout"]
        Reshape1["Reshape based on<br/>G % E divisibility"]
        Swap1["Swapaxes"]
        Constraint1["with_sharding_constraint"]
        Output1["Output: (E, G*C, ...)<br/>Expert-first layout"]
        
        Input1 --> Reshape1
        Reshape1 --> Swap1
        Swap1 --> Constraint1
        Constraint1 --> Output1
    end
    
    subgraph "_receive: Expert-first to Group-first"
        Input2["Input: (E, G*C, ...)<br/>Expert-first layout"]
        Reshape2["Reshape to<br/>(E*G, C, ...)"]
        Constraint2["with_sharding_constraint"]
        Swap2["Swapaxes"]
        Output2["Output: (G, E, C, ...)<br/>Group-first layout"]
        
        Input2 --> Reshape2
        Reshape2 --> Constraint2
        Constraint2 --> Swap2
        Swap2 --> Output2
    end
```

**Diagram: All-to-All Communication for Expert Distribution**

**Logic:**
- When `num_groups % num_experts == 0`: Use efficient 4D reshape and swap [vmoe/moe.py:493-496]()
- Otherwise: Use simpler 2D swap [vmoe/moe.py:497]()
- `with_sharding_constraint` ensures proper device placement

Sources: [vmoe/moe.py:488-519]()

---

## SPMD Execution with sparse_moe_spmd

The `sparse_moe_spmd` function is a Flax lift transformation that wraps a target module (typically `MlpBlock`) to create a Sparse MoE layer. It uses SPMD (Single Program, Multiple Data) to distribute expert computation across devices.

### Transformation Mechanism

```mermaid
graph TB
    Target["Target Module<br/>(e.g., MlpBlock)"]
    Transform["sparse_moe_spmd<br/>Lift Transformation"]
    Wrapped["Wrapped MoE Module"]
    
    Init["init(rng, dispatcher, inputs)"]
    Apply["apply(variables, dispatcher, inputs)"]
    
    VMap["vmap<br/>Map over expert axis"]
    Experts["E Expert Instances<br/>Different parameters"]
    
    Target --> Transform
    Transform --> Wrapped
    Wrapped --> Init
    Wrapped --> Apply
    
    Apply --> VMap
    VMap --> Experts
    
    subgraph "Execution Flow"
        DispatchIn["dispatcher.dispatch(inputs)"]
        ExpertFn["expert_fn(expert_params, expert_inputs)"]
        CombineOut["dispatcher.combine(expert_outputs)"]
        
        DispatchIn --> ExpertFn
        ExpertFn --> CombineOut
    end
    
    Apply -.-> DispatchIn
```

**Diagram: sparse_moe_spmd Transformation Architecture**

### Function Signature and Parameters

**Function**: `sparse_moe_spmd` [vmoe/moe.py:388-448]()

| Parameter | Type | Purpose |
|-----------|------|---------|
| `target` | `flax.linen.transforms.Target` | Module class to expertify (e.g., `MlpBlock`) |
| `variable_axes` | `Mapping` | Axis mapping for each variable collection (e.g., `{'params': 0}`) |
| `split_rngs` | `Mapping` | Whether to split PRNGs for each expert (e.g., `{'params': True}`) |
| `has_aux` | `bool` | If True, target returns `(output, aux)` tuple |
| `methods` | `Optional` | Methods to transform (default: `__call__`) |

**Usage Example:**
```python
# Create a MoE layer wrapping MlpBlock
moe_layer = sparse_moe_spmd(
    MlpBlock,
    variable_axes={'params': 0, 'intermediates': 0},
    split_rngs={'params': True, 'dropout': True}
)(mlp_dim=2048, dropout_rate=0.1, name='Mlp')

# Call with dispatcher and inputs
outputs = moe_layer(dispatcher, inputs)
```

Sources: [vmoe/moe.py:388-448](), [vmoe/nn/vit_moe.py:110-120]()

### Variable Axes and Parameter Sharding

The `variable_axes` parameter specifies which axis of each variable collection corresponds to the expert dimension.

**Parameter Shape Transformation:**

| Without MoE | With MoE (`variable_axes={'params': 0}`) |
|-------------|------------------------------------------|
| Dense kernel: `(hidden_size, mlp_dim)` | Expert kernels: `(num_experts, hidden_size, mlp_dim)` |
| Dense bias: `(mlp_dim,)` | Expert biases: `(num_experts, mlp_dim)` |

**Implementation Flow:**
```mermaid
graph LR
    Variables["Input Variables<br/>(params, opt_state, etc)"]
    VMap["flax.core.lift.vmap"]
    ExpertParams["Expert Parameters<br/>Sharded along axis 0"]
    ExpertCompute["Expert Computation<br/>E parallel computations"]
    
    Variables --> VMap
    VMap --> ExpertParams
    ExpertParams --> ExpertCompute
    
    classDef compute fill:#f9f9f9,stroke:#333,stroke-width:2px
    class VMap,ExpertParams,ExpertCompute compute
```

**Diagram: Parameter Transformation in sparse_moe_spmd**

The `vmap` operation in [vmoe/moe.py:434-439]() maps the target function over the expert axis, creating E instances with different parameters.

Sources: [vmoe/moe.py:434-439]()

### PRNG Splitting with split_rngs

The `split_rngs` parameter controls whether each expert gets a unique PRNG key or shares the same key.

**Behavior:**

| Configuration | Effect |
|---------------|--------|
| `split_rngs={'params': True}` | Each expert initialized with different seed |
| `split_rngs={'params': False}` | All experts share same initialization |
| `split_rngs={'dropout': True}` | Each expert uses different dropout masks |
| `split_rngs={'dropout': False}` | All experts share dropout pattern |

**Testing**: The behavior is validated in [vmoe/moe_test.py:425-445](), which verifies that expert parameters are different when `split_rngs['params']=True` and identical when False.

Sources: [vmoe/moe.py:434-439](), [vmoe/moe_test.py:419-445]()

### Integration with Partitioning

The SPMD transform integrates with JAX's `pjit` and VMoE's partitioning system to distribute expert computation:

```mermaid
graph TB
    Mesh["Device Mesh<br/>('expert', 'replica') axes"]
    PartSpec["PartitionSpec<br/>Array sharding specs"]
    
    ExpertParams["Expert Parameters<br/>Sharded along 'expert' axis"]
    DataGroups["Data Groups<br/>Sharded along 'replica' axis"]
    
    Dispatcher["Dispatcher<br/>with partition_spec"]
    AllToAll["All-to-All Communication<br/>_dispatch / _receive"]
    
    Mesh --> PartSpec
    PartSpec --> ExpertParams
    PartSpec --> DataGroups
    
    DataGroups --> Dispatcher
    Dispatcher --> AllToAll
    AllToAll --> ExpertParams
    ExpertParams --> AllToAll
    AllToAll --> Dispatcher
    Dispatcher --> DataGroups
```

**Diagram: SPMD and Partitioning Integration**

**Key Points:**
- Expert parameters sharded along 'expert' mesh axis: `PartitionSpec(('expert',))`
- Data batches sharded along 'replica' mesh axis: `PartitionSpec(('replica',))`
- Dispatcher's all-to-all communication reshards between layouts
- See [Mesh and Partitioning](#5.1) for device mesh details

Sources: [vmoe/moe.py:488-519](), [vmoe/partitioning.py:117-182]()

---

## MlpMoeBlock: High-Level MoE Layer

The `MlpMoeBlock` class in [vmoe/nn/vit_moe.py:48-124]() provides a high-level interface for creating MoE layers in the Vision Transformer encoder.

### Component Structure

```mermaid
graph TB
    MlpMoeBlock["MlpMoeBlock Module"]
    
    CreateRouter["create_router()<br/>Instantiate router class"]
    CreateSplitRngs["create_split_rngs()<br/>Configure PRNG splitting"]
    
    Call["__call__(inputs)"]
    
    Reshape1["Reshape inputs<br/>(batch, seq_len, hidden) -><br/>(num_groups, group_size, hidden)"]
    
    Router["Router(inputs)<br/>Returns (dispatcher, metrics)"]
    
    SparseMoe["sparse_moe_spmd(MlpBlock)<br/>Apply expert MLPs"]
    
    Reshape2["Reshape outputs<br/>(num_groups, group_size, hidden) -><br/>(batch, seq_len, hidden)"]
    
    Return["Return (outputs, metrics)"]
    
    MlpMoeBlock --> CreateRouter
    MlpMoeBlock --> CreateSplitRngs
    MlpMoeBlock --> Call
    
    Call --> Reshape1
    Reshape1 --> Router
    Router --> SparseMoe
    SparseMoe --> Reshape2
    Reshape2 --> Return
```

**Diagram: MlpMoeBlock Execution Flow**

### Configuration

**Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `mlp_dim` | `int` | Hidden dimension in expert MLPs |
| `num_experts` | `int` | Total number of experts |
| `group_size` | `int` | Number of tokens per routing group |
| `dropout_rate` | `float` | Dropout rate in expert MLPs |
| `deterministic` | `bool` | Whether to run in deterministic mode |
| `router` | `Optional[KwArgs]` | Router configuration dictionary |
| `dtype` | `Optional[DType]` | Data type for computation |
| `split_rngs` | `Union[bool, Iterable[str]]` | PRNG splitting configuration |

**Router Configuration:**

The `router` dictionary is passed to `create_router()` [vmoe/nn/vit_moe.py:76-88]() and typically includes:

```python
router_config = {
    'name': 'NoisyTopExpertsPerItemRouter',  # Router class name
    'num_selected_experts': 2,               # K experts per token
    'noise_std': 0.01,                       # Gating noise
    'importance_loss_weight': 0.01,          # Auxiliary loss weight
    'load_loss_weight': 0.01,                # Load balancing loss weight
    'dispatcher': {
        'name': 'einsum',                    # Dispatcher type
        'capacity_factor': 1.25,             # Capacity = capacity_factor * S*K/E
        'batch_priority': True,              # Use BPR
    },
    'deterministic': False,  # Can override module-level setting
}
```

Sources: [vmoe/nn/vit_moe.py:48-124]()

### Grouping and Reshaping

MoE layers process inputs in independent groups of size `group_size`:

**Input Reshaping** [vmoe/nn/vit_moe.py:104-107]():
```
Input:  (num_seqs, seq_length, hidden_size)
           ↓
Reshape:  (num_groups, group_size, hidden_size)
where num_groups = num_seqs * seq_length / group_size
```

**Output Reshaping** [vmoe/nn/vit_moe.py:122-123]():
```
MoE Output:  (num_groups, group_size, hidden_size)
           ↓
Reshape:  (num_seqs, seq_length, hidden_size)
```

**Rationale:**
- Groups enable independent routing decisions
- Smaller groups reduce memory for routing matrices
- `group_size` is a hyperparameter (commonly 64, 128, or 256)

Sources: [vmoe/nn/vit_moe.py:102-124]()

---

## Capacity Computation

The capacity parameter determines the maximum number of tokens each expert processes per group. VMoE provides the `compute_capacity` function [vmoe/moe.py:230-257]() to calculate this value.

### Capacity Formula

```
capacity = ceil_or_round(num_tokens * capacity_factor / num_experts)
capacity = round_up_to_multiple_of(capacity, multiple_of)
```

Where:
- `num_tokens`: Total tokens to distribute (for Top-K: `group_size * K`)
- `capacity_factor`: Overprovisioning factor (typically 1.0 to 2.0)
- `multiple_of`: Round up to this multiple (typically 4 for TPU efficiency)

**Example:**
```
group_size = 128
num_experts = 32
num_selected_experts = 2
capacity_factor = 1.25

num_tokens = 128 * 2 = 256
capacity = ceil(256 * 1.25 / 32) = ceil(10.0) = 10
capacity = round_up(10, 4) = 12  # Multiple of 4
```

### Capacity Factor Trade-offs

| Factor | Effect | Use Case |
|--------|--------|----------|
| 1.0 | Tight fit, some tokens dropped | Memory constrained |
| 1.25 | Moderate buffer, few drops | Standard training |
| 1.5-2.0 | Large buffer, minimal drops | Quality prioritized |

Sources: [vmoe/moe.py:230-257](), [vmoe/moe.py:310-318]()

---

## Integration with EncoderMoe

The `EncoderMoe` class [vmoe/nn/vit_moe.py:186-264]() integrates MoE layers into specific transformer blocks.

### Layer Selection

MoE layers replace standard MLPs in selected encoder blocks, specified via the `layers` parameter:

```python
encoder_config = {
    'num_layers': 12,
    'mlp_dim': 3072,
    'num_heads': 12,
    'moe': {
        'layers': (9, 10, 11),  # Replace last 3 layers with MoE
        'num_experts': 32,
        'group_size': 128,
        # ... other MoE config
    }
}
```

**Construction Flow:**

```mermaid
graph TB
    Config["Encoder Configuration<br/>num_layers, moe['layers']"]
    
    Loop["For block in range(num_layers)"]
    
    Check{"block in<br/>moe['layers']?"}
    
    Dense["EncoderBlock with<br/>MlpBlock"]
    Moe["EncoderBlock with<br/>MlpMoeBlock"]
    
    Metrics["Aggregate metrics<br/>from MoE blocks"]
    
    Config --> Loop
    Loop --> Check
    Check -->|No| Dense
    Check -->|Yes| Moe
    Dense --> Loop
    Moe --> Metrics
    Metrics --> Loop
```

**Diagram: MoE Layer Integration in EncoderMoe**

**Implementation:** [vmoe/nn/vit_moe.py:252-264]()

- Dense blocks: Return only outputs
- MoE blocks: Return `(outputs, metrics)` tuple
- Metrics include `auxiliary_loss` for training

Sources: [vmoe/nn/vit_moe.py:186-264]()

---

## Auxiliary Losses and Metrics

MoE layers typically return metrics alongside outputs, including auxiliary losses for load balancing and routing quality.

### Common Metrics

| Metric | Purpose | Typical Range |
|--------|---------|---------------|
| `auxiliary_loss` | Combined routing loss (importance + load) | 0.0 - 0.1 |
| `importance_loss` | Encourages even importance across experts | 0.0 - 1.0 |
| `load_loss` | Encourages balanced token distribution | 0.0 - 1.0 |
| `router_z_loss` | Regularizes router logits | 0.0 - 0.01 |
| `fraction_tokens_left_behind` | Tokens not routed to any expert | 0.0 - 0.5 |

### Metrics Aggregation

The `EncoderMoe.__call__` method [vmoe/nn/vit_moe.py:262-263]() aggregates auxiliary losses from all MoE blocks:

```python
metrics['auxiliary_loss'] = sum(
    m['auxiliary_loss'] for m in metrics.values()
)
```

This sum is typically added to the main training loss with a small weight (e.g., 0.01).

**For Top-Items-Per-Expert Routing**, additional metrics track coverage [vmoe/moe.py:682-692]():
- `num_experts_per_item_min/max`: Range of experts per token
- `min/max_selected_gate`: Gate score ranges
- `ratio_processed_items_by_at_least_N_experts`: Coverage statistics

Sources: [vmoe/nn/vit_moe.py:252-264](), [vmoe/moe.py:655-694]()

---

## Advanced: sparse_moe_spmd_with_axes

For integration with Flax's partitioning utilities, VMoE provides `sparse_moe_spmd_with_axes` [vmoe/moe.py:451-474](), which extends `sparse_moe_spmd` with named logical axes.

**Purpose:** Enables using `nn.partitioning.param_with_axes` in expert modules to specify logical axis names that are automatically mapped to physical mesh axes.

**Usage:**
```python
class ExpertWithAxes(nn.Module):
    @nn.compact
    def __call__(self, x):
        # Specify logical axis name 'expert_dim'
        kernel = nn.partitioning.param_with_axes(
            'kernel',
            nn.initializers.normal(),
            (x.shape[-1], 2048),
            axes=('hidden', 'expert_dim')
        )
        return x @ kernel

# Use with axis name mapping
moe_layer = sparse_moe_spmd_with_axes(
    ExpertWithAxes,
    variable_axes={'params': 0},
    split_rngs={'params': True},
    partitioning_axis_names={'params': 'expert'}  # Maps to 'expert' mesh axis
)
```

**Testing**: Validated in [vmoe/moe_test.py:546-625]() with pjit and mesh integration.

Sources: [vmoe/moe.py:451-474](), [vmoe/moe_test.py:546-625]()

---

## Summary: MoE Execution Pipeline

The complete MoE execution pipeline integrates all components:

```mermaid
graph TB
    Input["Input Tokens<br/>(batch, seq_len, hidden)"]
    
    subgraph "MlpMoeBlock"
        Reshape1["Reshape to groups<br/>(G, S, hidden)"]
        
        subgraph "Router"
            Gates["Compute gates<br/>(S, E)"]
            Route["Routing algorithm<br/>Top-K or Top-C"]
            CreateDisp["Create Dispatcher<br/>Einsum or Indices"]
        end
        
        subgraph "sparse_moe_spmd"
            Dispatch["dispatcher.dispatch<br/>(G,S,hidden) -> (E,G*C,hidden)"]
            AllToAll1["All-to-all<br/>_dispatch"]
            VMap["vmap over experts<br/>E parallel MlpBlocks"]
            AllToAll2["All-to-all<br/>_receive"]
            Combine["dispatcher.combine<br/>(E,G*C,hidden) -> (G,S,hidden)"]
        end
        
        Reshape2["Reshape from groups<br/>(batch, seq_len, hidden)"]
    end
    
    Output["Output Tokens"]
    Metrics["Routing Metrics<br/>auxiliary_loss, etc"]
    
    Input --> Reshape1
    Reshape1 --> Gates
    Gates --> Route
    Route --> CreateDisp
    CreateDisp --> Dispatch
    Dispatch --> AllToAll1
    AllToAll1 --> VMap
    VMap --> AllToAll2
    AllToAll2 --> Combine
    Combine --> Reshape2
    Reshape2 --> Output
    
    Route -.-> Metrics
    
    classDef moe fill:#f9f9f9,stroke:#333,stroke-width:2px
    class Reshape1,Gates,Route,CreateDisp,Dispatch,VMap,Combine,Reshape2 moe
```

**Diagram: Complete MoE Layer Execution Pipeline**

**Key Takeaways:**
1. **MlpMoeBlock** orchestrates the high-level flow
2. **Router** computes gating and creates dispatcher
3. **Dispatcher** manages token-expert assignments and data movement
4. **sparse_moe_spmd** distributes expert computation via vmap and SPMD
5. **All-to-all communication** reshards data between group and expert axes
6. **Metrics** track routing quality and load balancing

Sources: [vmoe/nn/vit_moe.py:48-124](), [vmoe/moe.py:388-448](), [vmoe/moe.py:488-519]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/data/input_pipeline.py](vmoe/data/input_pipeline.py)
- [vmoe/data/pp_ops.py](vmoe/data/pp_ops.py)
- [vmoe/data/pp_ops_test.py](vmoe/data/pp_ops_test.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This document provides an overview of the VMoE training system, which orchestrates the complete training lifecycle from data loading through model updates to checkpointing. The training system integrates multiple subsystems to enable efficient distributed training of Mixture of Experts vision models.

This page covers:
- High-level training architecture and orchestration
- Core training components and their interactions
- Data pipeline integration
- Training enhancement mechanisms

For detailed information about specific subsystems, see:
- **Training Loop and Orchestration** ([4.1](#4.1)) - Detailed documentation of `train_and_evaluate`, `TrainState`, optimization steps, and periodic actions
- **Data Pipeline** ([4.2](#4.2)) - Comprehensive guide to dataset loading, preprocessing operations, and the declarative process string DSL
- **Training Enhancements** ([4.3](#4.3)) - Documentation of mixup augmentation, adversarial training, and gradient accumulation
- **Model Architecture** ([3](#3)) - Details about the VisionTransformerMoe model
- **Distributed Computing** ([5](#5)) - Information about mesh management and SPMD execution
- **Checkpoint Management** ([6](#6)) - Checkpoint saving, loading, and initialization

## System Architecture

The training system is centered around the `train_and_evaluate` function in [vmoe/train/trainer.py:689-841](), which orchestrates all training activities. The following diagram shows the high-level architecture:

```mermaid
graph TB
    subgraph "Configuration"
        Config["ml_collections.ConfigDict"]
    end
    
    subgraph "Initialization Phase"
        GetDatasets["get_datasets()"]
        CreateModel["create_flax_model()"]
        MakeCreateFn["make_create_train_state_fn()"]
        RestoreCreate["restore_or_create_train_state()"]
    end
    
    subgraph "Training Components"
        TrainState["TrainState<br/>params, opt_state, rngs"]
        TrainStepFn["train_step_fn<br/>core update logic"]
        TrainStepPjit["train_step_pjit<br/>compiled pjit version"]
    end
    
    subgraph "Data System"
        TrainDataset["Training Dataset Iterator"]
        EvalDatasets["Evaluation Dataset Iterators"]
    end
    
    subgraph "Periodic Actions"
        ProgressHook["ReportProgress"]
        ProfileHook["ProfileAction"]
        EvalHook["EvaluateMultipleDatasets"]
        FewshotHook["FewShotPeriodicAction"]
        CkptSave["save_checkpoint()"]
    end
    
    subgraph "Enhancements"
        Mixup["wrap_train_step_with_mixup()"]
        Adversarial["wrap_train_step_with_adversarial_attack()"]
        GradAccum["accumulate_gradients_and_metrics()"]
    end
    
    Config --> GetDatasets
    Config --> CreateModel
    Config --> MakeCreateFn
    Config --> RestoreCreate
    
    GetDatasets --> TrainDataset
    GetDatasets --> EvalDatasets
    CreateModel --> MakeCreateFn
    MakeCreateFn --> RestoreCreate
    RestoreCreate --> TrainState
    
    TrainState --> TrainStepFn
    Mixup -.wraps.-> TrainStepFn
    Adversarial -.wraps.-> TrainStepFn
    GradAccum -.used by.-> TrainStepFn
    
    TrainStepFn --> TrainStepPjit
    
    TrainDataset --> TrainStepPjit
    TrainStepPjit --> TrainState
    
    TrainState --> ProgressHook
    TrainState --> ProfileHook
    TrainState --> EvalHook
    TrainState --> FewshotHook
    TrainState --> CkptSave
    
    EvalDatasets --> EvalHook
    EvalDatasets --> FewshotHook
```

**Sources:** [vmoe/train/trainer.py:689-841]()

## Core Training Components

### The train_and_evaluate Function

The `train_and_evaluate` function is the main entry point for training. It coordinates initialization, training loop execution, evaluation, and checkpointing.

**Key responsibilities:**
1. Load and validate datasets
2. Create or restore `TrainState`
3. Set up the training step function with optional enhancements
4. Compile the training step with `pjit`
5. Execute the training loop
6. Trigger periodic actions (evaluation, checkpointing, profiling)

**Function signature:**
```python
def train_and_evaluate(
    config: ml_collections.ConfigDict,
    workdir: str,
    mesh: Mesh,
    writer: metric_writers.MetricWriter
)
```

The function flow is illustrated in the following diagram:

```mermaid
graph TD
    Start["train_and_evaluate() called"]
    
    LoadData["Load datasets via get_datasets()"]
    ValidateTrain["Validate 'train' variant exists"]
    ComputeSteps["Compute train_steps and train_epochs"]
    
    CreateCkptMgr["Create CheckpointManager"]
    CreateInitFn["Create train_state_initialize_fn via<br/>make_create_train_state_fn()"]
    RestoreState["Restore or create TrainState via<br/>restore_or_create_train_state()"]
    
    GetIterator["Get dataset iterator with prefetching"]
    GetLossFn["Get loss functions via get_loss_fn()"]
    CreateSummarizer["Create TreeSummarizer (optional)"]
    
    CreateTrainStep["Create train_step_fn with partial()"]
    
    WrapAdversarial{"Adversarial<br/>enabled?"}
    ApplyAdversarial["Wrap with wrap_train_step_with_adversarial_attack()"]
    
    WrapMixup{"Mixup<br/>enabled?"}
    ApplyMixup["Wrap with wrap_train_step_with_mixup()"]
    
    CreatePjit["Create train_step_pjit with pjit()"]
    Compile["Explicitly compile train_step_pjit"]
    ReportCompile["Report compilation metrics"]
    
    SetupHooks["Setup periodic hooks:<br/>profile, progress, evaluation, fewshot"]
    
    SaveInit{"Init step == 0<br/>and no ckpt?"}
    SaveInitCkpt["Save initial checkpoint"]
    
    TrainLoop["Training Loop<br/>for step in range(init_step+1, train_steps+1)"]
    ExecuteStep["Execute train_step_pjit(state, images, labels)"]
    UpdateState["Update TrainState"]
    ReportProgress["Call progress_hook()"]
    SaveCkpt["Call save_checkpoint() (periodic)"]
    RunEval["Call evaluation_hook() (periodic)"]
    RunFewshot["Call fewshot_hook() (periodic)"]
    
    WaitCkpt["Wait for checkpoints to finish"]
    SaveFinal{"Final step saved?"}
    SaveFinalCkpt["Force save final checkpoint"]
    
    Sync["Sync devices"]
    End["Training completed"]
    
    Start --> LoadData
    LoadData --> ValidateTrain
    ValidateTrain --> ComputeSteps
    ComputeSteps --> CreateCkptMgr
    CreateCkptMgr --> CreateInitFn
    CreateInitFn --> RestoreState
    RestoreState --> GetIterator
    GetIterator --> GetLossFn
    GetLossFn --> CreateSummarizer
    CreateSummarizer --> CreateTrainStep
    CreateTrainStep --> WrapAdversarial
    
    WrapAdversarial -->|Yes| ApplyAdversarial
    WrapAdversarial -->|No| WrapMixup
    ApplyAdversarial --> WrapMixup
    
    WrapMixup -->|Yes| ApplyMixup
    WrapMixup -->|No| CreatePjit
    ApplyMixup --> CreatePjit
    
    CreatePjit --> Compile
    Compile --> ReportCompile
    ReportCompile --> SetupHooks
    SetupHooks --> SaveInit
    
    SaveInit -->|Yes| SaveInitCkpt
    SaveInit -->|No| TrainLoop
    SaveInitCkpt --> TrainLoop
    
    TrainLoop --> ExecuteStep
    ExecuteStep --> UpdateState
    UpdateState --> ReportProgress
    ReportProgress --> SaveCkpt
    SaveCkpt --> RunEval
    RunEval --> RunFewshot
    RunFewshot --> TrainLoop
    
    TrainLoop -->|Complete| WaitCkpt
    WaitCkpt --> SaveFinal
    
    SaveFinal -->|No| SaveFinalCkpt
    SaveFinal -->|Yes| Sync
    SaveFinalCkpt --> Sync
    
    Sync --> End
```

**Sources:** [vmoe/train/trainer.py:689-841]()

### TrainState

The `TrainState` object encapsulates all training state, including model parameters, optimizer state, and PRNG keys. It is defined in `vmoe/train/train_state.py` and extends `flax.training.train_state.TrainState`.

**Key attributes:**
- `params`: Model parameters (PyTree)
- `opt_state`: Optimizer state
- `rngs`: Dictionary of PRNG keys for different purposes
- `step`: Current training step
- `apply_fn`: Model's apply function
- `tx`: Optax optimizer (GradientTransformation)

**Creation flow:**

```mermaid
graph LR
    Config["Configuration"]
    Model["Flax Model"]
    Optimizer["Optimizer Config"]
    InputShapes["Input Shapes/Dtypes"]
    
    MakeFn["make_create_train_state_fn()"]
    InitFn["initialize() closure"]
    
    InitModel["model.init() with random inputs"]
    Variables["Variables (params, etc)"]
    CreateState["TrainState.create()"]
    
    NewState["TrainState instance"]
    
    Config --> MakeFn
    Model --> MakeFn
    Optimizer --> MakeFn
    InputShapes --> MakeFn
    
    MakeFn --> InitFn
    
    InitFn --> InitModel
    InitModel --> Variables
    Variables --> CreateState
    CreateState --> NewState
```

**Sources:** [vmoe/train/trainer.py:331-368]()

### The train_step Function

The `train_step` function performs a single optimization step. It computes gradients, applies them to parameters, and returns updated state and metrics.

**Function signature:**
```python
def train_step(
    state: TrainState,
    images: Array,
    labels: Array,
    loss_fn: Callable[[Array, Array], Array],
    microsteps: Optional[int] = None,
    summarizer: Optional[TreeSummarizer] = None,
) -> Tuple[TrainState, Mapping[str, Any]]
```

**Internal structure:**

```mermaid
graph TD
    Input["train_step() called<br/>state, images, labels"]
    
    DefineGrad["Define compute_grads_and_metrics()<br/>with @jax.grad(has_aux=True)"]
    
    SplitRngs["Split RNGs for next step"]
    ApplyFn["Call state.apply_fn() for forward pass"]
    GetMetrics["Extract metrics from model"]
    ComputeLoss["Compute main_loss via loss_fn()"]
    TotalLoss["Compute total_loss = main_loss + auxiliary_loss"]
    ReturnGrad["Return (total_loss, (next_rngs, metrics))"]
    
    WrapMicrosteps{"microsteps > 1?"}
    WrapFn["Wrap with accumulate_gradients_and_metrics()"]
    
    CallCompute["Call compute_grads_and_metrics()"]
    Grads["Receive grads and metrics"]
    
    ApplyGrads["Call state.apply_gradients_and_compute_global_norms()"]
    UpdatedState["Receive updated state and global_norms"]
    
    AddNorms["Add global_norm/* metrics"]
    
    CheckSummarizer{"summarizer<br/>exists?"}
    SummarizeArrays["Summarize arrays in state/gradients"]
    
    Return["Return (state, metrics)"]
    
    Input --> DefineGrad
    
    DefineGrad --> SplitRngs
    SplitRngs --> ApplyFn
    ApplyFn --> GetMetrics
    GetMetrics --> ComputeLoss
    ComputeLoss --> TotalLoss
    TotalLoss --> ReturnGrad
    
    ReturnGrad --> WrapMicrosteps
    
    WrapMicrosteps -->|Yes| WrapFn
    WrapMicrosteps -->|No| CallCompute
    WrapFn --> CallCompute
    
    CallCompute --> Grads
    Grads --> ApplyGrads
    ApplyGrads --> UpdatedState
    UpdatedState --> AddNorms
    AddNorms --> CheckSummarizer
    
    CheckSummarizer -->|Yes| SummarizeArrays
    CheckSummarizer -->|No| Return
    SummarizeArrays --> Return
```

**Sources:** [vmoe/train/trainer.py:650-687]()

## Data Pipeline Integration

The training system integrates with the data pipeline to load and preprocess training and evaluation data.

### Dataset Loading

Datasets are loaded through the `get_datasets` function, which returns a dictionary mapping variant names (e.g., "train", "validation") to `DatasetIterator` objects.

**Key functions:**
- `get_datasets(config)` - Returns dictionary of iterators for all variants ([vmoe/data/input_pipeline.py:41-52]())
- `get_dataset(variant, name, split, batch_size, process, ...)` - Returns a single dataset iterator ([vmoe/data/input_pipeline.py:55-151]())
- `get_data_process_fn(process_str)` - Converts processing string to function ([vmoe/data/input_pipeline.py:166-182]())

### Processing String DSL

The data pipeline uses a declarative mini-language to specify preprocessing operations:

```
"decode|resize(224)|flip_lr|value_range(-1, 1)|onehot(1000)|keep('image', 'labels')"
```

The processing string is parsed and composed into a single function that transforms data dictionaries.

**Common operations** (from `vmoe/data/pp_ops.py`):

| Operation | Description | Example |
|-----------|-------------|---------|
| `decode` | Decode image from bytes | `decode(channels=3)` |
| `decode_jpeg_and_inception_crop` | Decode JPEG and apply inception crop | `decode_jpeg_and_inception_crop(224)` |
| `resize` | Resize image | `resize(224)` or `resize([224, 224])` |
| `resize_small` | Resize smaller dimension | `resize_small(256)` |
| `central_crop` | Central crop | `central_crop(224)` |
| `inception_crop` | Random inception-style crop | `inception_crop(224)` |
| `flip_lr` | Random horizontal flip | `flip_lr()` |
| `value_range` | Normalize value range | `value_range(-1, 1)` |
| `onehot` | One-hot encode labels | `onehot(1000)` |
| `randaug` | RandAugment | `randaug(num_layers=2, magnitude=10)` |
| `keep` | Keep only specified keys | `keep('image', 'labels')` |
| `copy` | Copy value to new key | `copy('image', 'image_orig')` |
| `flatten` | Flatten dictionary keys | `flatten()` |

### Training vs Evaluation Pipelines

The data pipeline creates different processing paths for training and evaluation variants:

| Aspect | Training | Evaluation |
|--------|----------|------------|
| **Repeat** | `data.repeat()` - infinite loop | No repeat - single pass |
| **Shuffle** | `data.shuffle(buffer_size)` | No shuffle - deterministic order |
| **Fake Examples** | Not added | Added to ensure even batch distribution |
| **VALID_KEY** | Not included | Included to mark real vs fake examples |
| **Caching** | Optional | Optional |

**Sources:** [vmoe/data/input_pipeline.py:55-151](), [vmoe/data/pp_ops.py:1-434]()

## Training Enhancements

The training system supports several optional enhancements that wrap the core `train_step` function. These are configured through the main config and applied conditionally.

### Enhancement Architecture

```mermaid
graph LR
    BaseStep["train_step<br/>(base function)"]
    
    Microsteps["accumulate_gradients_and_metrics()<br/>(if microsteps > 1)"]
    
    Adversarial["wrap_train_step_with_adversarial_attack()<br/>(if adversarial config exists)"]
    
    Mixup["wrap_train_step_with_mixup()<br/>(if mixup config exists)"]
    
    Pjit["pjit()<br/>(compilation)"]
    
    Final["train_step_pjit<br/>(compiled function)"]
    
    BaseStep --> Microsteps
    Microsteps -.wraps gradient computation.-> BaseStep
    
    BaseStep --> Adversarial
    Adversarial -.wraps entire step.-> BaseStep
    
    Adversarial --> Mixup
    Mixup -.wraps entire step.-> Adversarial
    
    Mixup --> Pjit
    Pjit --> Final
```

### Gradient Accumulation (Microsteps)

The `accumulate_gradients_and_metrics` function enables gradient accumulation across multiple micro-batches. This is useful when the desired batch size is too large to fit in memory.

**Key mechanism:**
1. Split input batch into `microsteps` chunks
2. Compute gradients and metrics for each chunk
3. Sum gradients and metrics across chunks
4. Average the accumulated values

**Configuration:**
```python
config.microsteps = 4  # Accumulate gradients over 4 micro-batches
```

**Sources:** [vmoe/train/trainer.py:76-131]()

### Mixup Augmentation

The `wrap_train_step_with_mixup` function applies mixup augmentation, which creates synthetic training examples by linearly interpolating between pairs of examples.

**Key parameters:**
- `concentration`: Dirichlet concentration parameter (alpha)
- `granularity`: "batch", "device", or "example" level mixing
- `size`: Number of examples to mix (typically 2)

**Requires:** A PRNGKey named "mixup" in `TrainState.rngs`

**Sources:** [vmoe/train/trainer.py:891-970](), [vmoe/train/trainer.py:558-637]()

### Adversarial Training

The `wrap_train_step_with_adversarial_attack` function performs adversarial training using Projected Gradient Descent (PGD) attacks.

**Key parameters:**
- `max_epsilon`: Maximum perturbation per pixel
- `num_updates`: Number of PGD iterations
- `attack_auxiliary_loss`: Whether to attack the MoE auxiliary loss

**Mechanism:**
1. Before each training step, generate adversarial examples
2. Apply PGD to maximize the loss
3. Train on the adversarial examples

**Sources:** [vmoe/train/trainer.py:843-888]()

## Loss Functions and Metrics

The training system supports multiple loss functions through the `get_loss_fn` function:

| Loss Type | Training Loss | Evaluation Loss | Use Case |
|-----------|---------------|-----------------|----------|
| `softmax_xent` | `optax.softmax_cross_entropy` | `optax.softmax_cross_entropy` | Standard classification |
| `sigmoid_xent` | Binary cross-entropy | Binary cross-entropy | Multi-label classification |
| `ensemble_softmax_xent` | Ensemble training loss | Ensemble eval loss | Ensemble models |
| `ensemble_sigmoid_xent` | Ensemble binary CE | Ensemble binary CE | Ensemble multi-label |

**Returned tuple:**
```python
train_loss_fn, eval_loss_fn, label_pred_fn = get_loss_fn(name="softmax_xent")
```

**Sources:** [vmoe/train/trainer.py:443-479]()

## Checkpoint Management Integration

The training system creates and manages checkpoints through the `create_checkpoint_manager` function, which returns an `orbax.checkpoint.CheckpointManager`.

**Checkpoint contents:**
- `state`: The complete `TrainState` object
- `dataset_iterator`: Metadata including `last_seen_index` for resuming

**Configuration parameters:**
- `every_steps`: Save checkpoint every N steps
- `keep_last`: Maximum number of checkpoints to keep
- `keep_steps_multiple_of`: Keep checkpoints at multiples of this value
- `wait_seconds`: Timeout for async checkpoint operations

**Checkpoint locations:**
- Directory: `{workdir}/ckpt/`
- Format: `{workdir}/ckpt/{step}/`

**Sources:** [vmoe/train/trainer.py:134-165]()

## Periodic Actions and Hooks

The training system executes periodic actions throughout training using the CLU library's `PeriodicAction` framework.

### Hook Types

```mermaid
graph TB
    TrainLoop["Training Loop"]
    
    subgraph "Reporting"
        Progress["ReportProgress<br/>Report training metrics"]
        Profile["ProfileAction<br/>Performance profiling"]
    end
    
    subgraph "Evaluation"
        MultiDataset["EvaluateMultipleDatasets<br/>Standard evaluation"]
        Fewshot["FewShotPeriodicAction<br/>Few-shot evaluation"]
    end
    
    subgraph "Persistence"
        Checkpoint["save_checkpoint<br/>Save TrainState"]
    end
    
    TrainLoop --> Progress
    TrainLoop --> Profile
    TrainLoop --> MultiDataset
    TrainLoop --> Fewshot
    TrainLoop --> Checkpoint
    
    Progress -.writes to.-> Writer["MetricWriter"]
    MultiDataset -.writes to.-> Writer
    Fewshot -.writes to.-> Writer
```

### Hook Creation Functions

| Function | Purpose | Configuration |
|----------|---------|---------------|
| `create_progress_hook` | Create progress reporting hook | `config.report_progress` |
| `create_profile_hook` | Create profiling hook | `config.profile` |
| `create_evaluation_hook` | Create multi-dataset evaluation hook | `config.evaluate` |
| `create_fewshot_hook` | Create few-shot evaluation hook | `config.fewshot` |

**Common pattern:**
All hooks support an `on_steps` parameter that specifies when they should execute. By default, they run on the first and last training steps.

**Sources:** [vmoe/train/trainer.py:168-261]()

## PRNG Key Management

The training system maintains multiple PRNG keys for different sources of randomness:

**Standard keys:**
- `params`: Used for parameter initialization (consumed during `model.init`)
- `dropout`: Used for dropout layers (if present)

**Optional keys (configured via `config.extra_rng_keys`):**
- `mixup`: Required for mixup augmentation
- `gating`: Used by MoE router layers
- Other model-specific keys

**Key splitting:**
PRNG keys are automatically split and updated after each forward pass using `utils.tree_rngs_split`, ensuring that each step uses unique random values.

**Sources:** [vmoe/train/trainer.py:331-368](), [vmoe/train/trainer.py:650-687]()

## Distributed Training Integration

The training system integrates with the distributed computing infrastructure through several mechanisms:

### Mesh Context

The `train_and_evaluate` function receives a `Mesh` object that defines the logical device layout. This mesh is used throughout training for:
- Device prefetching of data
- Sharding specifications in `pjit`
- Checkpoint restoration with correct sharding

### Compilation with pjit

The training step is compiled using `pjit` to enable efficient distributed execution:

```python
train_step_pjit = pjit.pjit(
    fun=train_step_fn,
    out_shardings=(
        jax.tree_util.tree_map(lambda x: x.sharding, train_state),
        None,  # metrics are not sharded
    ),
    donate_argnums=(0, 1, 2),  # donate state, images, labels
)
```

The `out_shardings` specification ensures that the updated `TrainState` maintains the same sharding as the input state.

### Explicit Compilation

The training step is explicitly compiled before the training loop to measure and report compilation time:

```python
train_step_pjit = train_step_pjit.lower(
    train_state,
    dataset_element_shape_dtype['image'],
    dataset_element_shape_dtype['labels']
).compile()
```

**Sources:** [vmoe/train/trainer.py:753-821]()

## Utility Functions

### Configuration Utilities

| Function | Purpose |
|----------|---------|
| `override_base_config` | Merge base config with overrides |
| `create_flax_model` | Instantiate Flax model from config |
| `get_train_steps_and_epochs` | Convert between steps and epochs |

### Initialization Utilities

| Function | Purpose |
|----------|---------|
| `make_create_train_state_fn` | Create factory function for TrainState |
| `create_or_reuse_train_state` | Partially initialize TrainState |
| `restore_or_create_train_state` | Restore from checkpoint or create new |

### Training Utilities

| Function | Purpose |
|----------|---------|
| `make_train_cost_fn` | Compute training cost metrics (FLOPs, device-seconds) |
| `create_tree_summarizer` | Create array summarizer for gradient monitoring |
| `get_dataset_iterator` | Wrap dataset with device prefetching |

**Sources:** [vmoe/train/trainer.py:233-261](), [vmoe/train/trainer.py:272-320](), [vmoe/train/trainer.py:482-556]()

## Configuration Schema

The training system expects a configuration with the following structure:

```python
config = ml_collections.ConfigDict({
    # Dataset configuration
    'dataset': {
        'train': {...},      # Training dataset config
        'validation': {...}, # Validation dataset config
        # Additional variants as needed
    },
    
    # Model configuration
    'model': {
        'name': 'VisionTransformerMoe',  # Model class name
        # Model-specific parameters
    },
    
    # Optimizer configuration
    'optimizer': {
        'name': 'adam',
        'learning_rate': {...},
        # Optimizer-specific parameters
    },
    
    # Training duration (specify one)
    'train_steps': 10000,      # Number of steps
    # OR
    'train_epochs': 100,        # Number of epochs
    
    # Loss function
    'loss': {
        'name': 'softmax_xent',
        # Loss-specific parameters
    },
    
    # Distributed training
    'params_axis_resources': [...],  # Sharding specifications
    
    # Optional: Training enhancements
    'microsteps': 4,           # Gradient accumulation
    'mixup': {                 # Mixup augmentation
        'concentration': 0.2,
        'granularity': 'device',
        'size': 2,
    },
    'adversarial': {           # Adversarial training
        'max_epsilon': 0.1,
        'num_updates': 7,
        'attack_auxiliary_loss': False,
    },
    
    # Optional: Monitoring and evaluation
    'report_progress': {...},
    'profile': {...},
    'evaluate': {...},
    'fewshot': {...},
    
    # Optional: Checkpointing
    'save_checkpoint': {
        'every_steps': 1000,
        'keep_last': 5,
    },
    
    # Optional: Initialization from checkpoint
    'initialization': {
        'name': 'initialize_from_vmoe',
        'checkpoint_path': '/path/to/checkpoint',
        # Initialization-specific parameters
    },
    
    # Optional: Additional PRNG keys
    'extra_rng_keys': ['mixup', 'gating'],
    
    # Random seed
    'seed': 0,
})
```

**Sources:** [vmoe/train/trainer.py:689-841]()

---

# Page: Training Loop and Orchestration

# Training Loop and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/train/trainer.py](vmoe/train/trainer.py)
- [vmoe/train/trainer_test.py](vmoe/train/trainer_test.py)

</details>



## Purpose and Scope

This page documents the core training orchestration system in VMoE, focusing on the `train_and_evaluate()` function, `TrainState` management, training step execution, checkpoint handling, and periodic actions. For details on data pipeline setup, see [Data Pipeline](#4.2). For training enhancements like mixup and adversarial training, see [Training Enhancements](#4.3). For checkpoint initialization from pre-trained models, see [Checkpoint Initialization](#6.2).

**Sources:** [vmoe/train/trainer.py:1-971]()

## Overview

The training system is orchestrated by the `train_and_evaluate()` function in [vmoe/train/trainer.py:689-841](), which coordinates model initialization, data loading, training loop execution, periodic evaluation, and checkpointing. The system is designed for distributed training with support for gradient accumulation, optional augmentations, and comprehensive monitoring.

### Training System Architecture

```mermaid
graph TB
    Config["Configuration<br/>(ml_collections.ConfigDict)"]
    TAE["train_and_evaluate()<br/>Main orchestration function"]
    
    subgraph "Initialization Phase"
        GetDatasets["input_pipeline.get_datasets()"]
        CreateModel["create_flax_model()"]
        InitFn["make_create_train_state_fn()"]
        RestoreState["restore_or_create_train_state()"]
        CkptMgr["create_checkpoint_manager()"]
    end
    
    subgraph "Training Loop"
        Iterator["Dataset Iterator<br/>(prefetch_to_device)"]
        TrainStepPjit["train_step_pjit<br/>(compiled with pjit)"]
        TrainState["TrainState<br/>(params, opt_state, rngs, step)"]
        SaveCkpt["Checkpoint Saving<br/>(async via Orbax)"]
    end
    
    subgraph "Periodic Actions"
        ProgressHook["ReportProgress"]
        EvalHook["EvaluateMultipleDatasets"]
        FewshotHook["FewShotPeriodicAction"]
        ProfileHook["ProfileAction"]
    end
    
    Config --> TAE
    TAE --> GetDatasets
    TAE --> CreateModel
    TAE --> InitFn
    TAE --> CkptMgr
    TAE --> RestoreState
    
    InitFn --> RestoreState
    CkptMgr --> RestoreState
    
    RestoreState --> TrainState
    GetDatasets --> Iterator
    
    Iterator --> TrainStepPjit
    TrainState --> TrainStepPjit
    TrainStepPjit --> TrainState
    
    TrainStepPjit --> SaveCkpt
    SaveCkpt -.-> CkptMgr
    
    TrainStepPjit --> ProgressHook
    TrainStepPjit --> EvalHook
    TrainStepPjit --> FewshotHook
    TrainStepPjit --> ProfileHook
```

**Sources:** [vmoe/train/trainer.py:689-841]()

## TrainState Management

The `TrainState` class from [vmoe/train/train_state.py]() encapsulates all mutable training state, including model parameters, optimizer state, PRNGKeys, and the current training step.

### TrainState Structure

| Field | Type | Description |
|-------|------|-------------|
| `step` | `int` | Current training step number |
| `apply_fn` | `Callable` | Model's apply function |
| `params` | `PyTree` | Model parameters |
| `tx` | `optax.GradientTransform` | Optimizer |
| `opt_state` | `PyTree` | Optimizer state |
| `rngs` | `Dict[str, PRNGKey]` | Random number generator keys |

**Sources:** [vmoe/train/trainer.py:70](), [vmoe/train/train_state.py]()

### Creating TrainState from Scratch

The `make_create_train_state_fn()` function at [vmoe/train/trainer.py:331-368]() returns a function that creates and initializes a new `TrainState`:

```mermaid
graph LR
    Config["Configuration<br/>(model, optimizer, seed)"]
    MakeCreateFn["make_create_train_state_fn()"]
    InitFn["initialize() function"]
    
    subgraph "Initialization Steps"
        CreateRngs["utils.make_rngs()<br/>(params + extra_rng_keys)"]
        CreateInputs["Zero-filled inputs<br/>(with sharding constraints)"]
        ModelInit["model.init(rngs, inputs)"]
        CreateOptimizer["optimizer.create_optimizer()"]
        CreateTS["TrainState.create()"]
    end
    
    Config --> MakeCreateFn
    MakeCreateFn --> InitFn
    
    InitFn --> CreateRngs
    InitFn --> CreateInputs
    InitFn --> CreateOptimizer
    CreateRngs --> ModelInit
    CreateInputs --> ModelInit
    ModelInit --> CreateTS
    CreateOptimizer --> CreateTS
```

Key implementation details:
- **PRNG Keys**: Created for `'params'` and any extra keys specified in config (e.g., `'dropout'`, `'mixup'`)
- **Input Sharding**: Zero-filled inputs are annotated with sharding constraints to ensure proper distribution
- **Optimizer**: Created via `optimizer.create_optimizer()` with learning rate schedule based on total training steps
- **Variables**: Model initialization returns a dictionary with `'params'` and potentially other collections

**Sources:** [vmoe/train/trainer.py:331-368]()

### Restoring or Creating TrainState

The `restore_or_create_train_state()` function at [vmoe/train/trainer.py:371-441]() handles three scenarios:

```mermaid
graph TD
    Start["restore_or_create_train_state()"]
    CheckLatest{"ckpt_manager.latest_step()"}
    CheckInit{"initialization_kwargs<br/>provided?"}
    
    RestoreCkpt["Restore from<br/>latest checkpoint"]
    InitFromCkpt["initialize_train_state_from_checkpoint()<br/>(partial initialization)"]
    CreateReuse["create_or_reuse_train_state()<br/>(complete remaining fields)"]
    RandomInit["create_or_reuse_train_state()<br/>(all fields from scratch)"]
    
    Output["TrainState + last_seen_index"]
    
    Start --> CheckLatest
    CheckLatest -->|"step is not None"| RestoreCkpt
    CheckLatest -->|"step is None"| CheckInit
    CheckInit -->|"Yes"| InitFromCkpt
    CheckInit -->|"No"| RandomInit
    InitFromCkpt --> CreateReuse
    
    RestoreCkpt --> Output
    CreateReuse --> Output
    RandomInit --> Output
```

**Scenario 1: Resume Training** (lines 409-426)
- Loads complete `TrainState` and `last_seen_index` from Orbax checkpoint
- Uses `ArrayRestoreArgs` to specify dtype, sharding, and global shape for each array
- Returns restored state and the dataset iterator position

**Scenario 2: Initialize from Checkpoint** (lines 428-435)
- Calls `initialize_train_state_from_checkpoint()` with method name (`'initialize_from_vmoe'`, `'initialize_from_vit'`, or `'initialize_from_orbax'`)
- Partially initializes parameters; returns `TrainState` with some fields as `jax.ShapeDtypeStruct`
- Passes to `create_or_reuse_train_state()` to fill remaining fields

**Scenario 3: From Scratch** (lines 436-440)
- Directly calls `create_or_reuse_train_state()` with initialize function
- All fields created from scratch using random initialization

**Sources:** [vmoe/train/trainer.py:371-441]()

### Selective Initialization with create_or_reuse_train_state

The `create_or_reuse_train_state()` function at [vmoe/train/trainer.py:272-320]() enables partial initialization:

1. **Flatten Input State**: Converts `TrainState` to flat dictionary with '/' separator
2. **Identify Missing Fields**: Collects `ShapeDtypeStruct` objects (placeholders for arrays to be created)
3. **Wrap Initialize Function**: Modifies to return only missing fields
4. **Execute with pjit**: Runs wrapped function inside mesh context with proper sharding
5. **Merge Results**: Replaces `ShapeDtypeStruct` objects with newly created arrays

This pattern is critical for fine-tuning, where parameters are loaded from checkpoints but optimizer state must be initialized fresh.

**Sources:** [vmoe/train/trainer.py:272-320]()

## The Training Loop

The `train_and_evaluate()` function orchestrates the entire training process. Here's the execution flow:

### Training Loop Flow Diagram

```mermaid
sequenceDiagram
    participant Config
    participant TAE as train_and_evaluate()
    participant Init as Initialization
    participant Loop as Training Loop
    participant Hooks as Periodic Actions
    participant Ckpt as Checkpoint Manager
    
    Config->>TAE: Configuration
    TAE->>Init: Setup phase
    Init->>Init: Create datasets
    Init->>Init: Create model & optimizer
    Init->>Init: Restore or create TrainState
    Init->>Init: Compile train_step_pjit
    Init-->>TAE: Ready to train
    
    TAE->>Loop: Start loop (init_step+1 to train_steps)
    loop Each Training Step
        Loop->>Loop: Get batch from iterator
        Loop->>Loop: train_step_pjit(state, images, labels)
        Loop->>Hooks: profile_hook(step)
        Loop->>Hooks: progress_hook(step, metrics)
        Loop->>Ckpt: _save_checkpoint(step, state)
        Loop->>Hooks: evaluation_hook(step, params)
        Loop->>Hooks: fewshot_hook(step, variables)
    end
    
    Loop->>Ckpt: Final checkpoint save
    Loop->>TAE: Training complete
```

**Sources:** [vmoe/train/trainer.py:689-841]()

### Initialization Phase (lines 692-821)

| Step | Function/Operation | Purpose |
|------|-------------------|---------|
| 1 | `input_pipeline.get_datasets()` | Load train and evaluation datasets |
| 2 | `get_train_steps_and_epochs()` | Calculate total training steps from epochs or steps config |
| 3 | `create_checkpoint_manager()` | Setup Orbax checkpoint manager |
| 4 | `make_create_train_state_fn()` | Create TrainState initialization function |
| 5 | `restore_or_create_train_state()` | Get initial TrainState |
| 6 | `get_dataset_iterator()` | Create prefetching iterator for training data |
| 7 | `get_loss_fn()` | Get train/eval loss functions and label prediction function |
| 8 | Create hooks | Setup profile, progress, evaluation, and few-shot hooks |
| 9 | Compile train_step | Explicit compilation via `.lower().compile()` |
| 10 | Report compilation metrics | Write compilation time and FLOP estimates |

**Sources:** [vmoe/train/trainer.py:692-821]()

### Main Training Loop (lines 822-833)

```python
for step, batch in zip(range(init_step + 1, train_steps + 1), tr_iter):
    profile_hook(step)
    with jax.profiler.StepTraceAnnotation('train', step_num=step):
        train_state, metrics = train_step_pjit(train_state, batch['image'],
                                               batch['labels'])
    progress_hook(step, scalar_metrics=(
        train_cost_fn(step) | {f'train/{k}': v for k, v in metrics.items()}
    ))
    _save_checkpoint(step, train_state, tr_iter)
    evaluation_hook(step, params=train_state.params, **train_cost_fn(step))
    fewshot_hook(step, variables={'params': train_state.params},
                 **train_cost_fn(step))
```

Key aspects:
- **Step Annotation**: `jax.profiler.StepTraceAnnotation` marks each training step for profiling
- **Metrics Collection**: Combines cost metrics (FLOPS, device-seconds) with training metrics (loss, gradients)
- **Hook Execution**: All periodic actions receive step number and can conditionally execute
- **Checkpoint Saving**: Handled asynchronously by Orbax; doesn't block training

**Sources:** [vmoe/train/trainer.py:822-833]()

### Finalization (lines 834-840)

After the loop completes:
1. Wait for pending checkpoints: `ckpt_manager.wait_until_finished()`
2. Force save final checkpoint if not already saved
3. Synchronize all devices: `multihost_utils.sync_devices('training:completed')`

**Sources:** [vmoe/train/trainer.py:834-840]()

## Training Step Execution

The `train_step()` function at [vmoe/train/trainer.py:650-687]() performs a single optimization step.

### Training Step Internals

```mermaid
graph TB
    Input["Inputs:<br/>TrainState, images, labels, loss_fn"]
    
    subgraph "train_step() Execution"
        GradFn["compute_grads_and_metrics()<br/>(with jax.grad, has_aux=True)"]
        
        subgraph "Inside compute_grads_and_metrics"
            SplitRngs["utils.tree_rngs_split(rngs)<br/>Split PRNGKeys"]
            ApplyFn["state.apply_fn()<br/>Forward pass"]
            ComputeLoss["loss_fn(logits, labels)<br/>Main loss"]
            AuxLoss["metrics.get('auxiliary_loss')<br/>MoE router loss"]
            TotalLoss["total_loss = main_loss + aux_loss"]
        end
        
        Microsteps["accumulate_gradients_and_metrics()<br/>(if microsteps > 0)"]
        ApplyGrads["state.apply_gradients_and_compute_global_norms()"]
        Summarize["summarizer(state_flat)<br/>(optional array summaries)"]
    end
    
    Output["Outputs:<br/>Updated TrainState, metrics dict"]
    
    Input --> GradFn
    GradFn --> SplitRngs
    SplitRngs --> ApplyFn
    ApplyFn --> ComputeLoss
    ApplyFn --> AuxLoss
    ComputeLoss --> TotalLoss
    AuxLoss --> TotalLoss
    
    GradFn --> Microsteps
    Microsteps --> ApplyGrads
    ApplyGrads --> Summarize
    Summarize --> Output
```

**Sources:** [vmoe/train/trainer.py:650-687]()

### Gradient Computation (lines 660-669)

The `compute_grads_and_metrics()` nested function:
1. **Splits RNGs**: `utils.tree_rngs_split()` generates new keys for next step while keeping current keys
2. **Forward Pass**: Calls `state.apply_fn()` with parameters, images, and RNGs
3. **Loss Calculation**: Computes main loss via `loss_fn()` and adds optional auxiliary loss
4. **Gradient Computation**: `jax.grad` with `has_aux=True` returns gradients and auxiliary outputs (next_rngs, metrics)

**Sources:** [vmoe/train/trainer.py:660-669]()

### Gradient Accumulation with Microsteps

When `microsteps > 0`, the `accumulate_gradients_and_metrics()` wrapper at [vmoe/train/trainer.py:76-131]() splits inputs into chunks:

```mermaid
graph LR
    Input["images, labels<br/>(batch_size, ...)"]
    Reshape["Reshape to<br/>(batch_size/microsteps, microsteps, ...)"]
    
    subgraph "fori_loop over microsteps"
        Extract["dynamic_index_in_dim()<br/>Extract chunk i"]
        Compute["grad_and_metrics_fn()<br/>Compute grads/metrics"]
        Accumulate["Sum gradients<br/>Sum metrics"]
    end
    
    Average["Divide by microsteps"]
    Output["Averaged grads, metrics"]
    
    Input --> Reshape
    Reshape --> Extract
    Extract --> Compute
    Compute --> Accumulate
    Accumulate --> Average
    Average --> Output
```

**Implementation Details**:
- Reshapes inputs to `(devices, microsteps, examples_per_device, ...)`
- Uses `jax.lax.fori_loop` for efficient iteration
- Applies `with_sharding_constraint` to maintain proper device distribution
- Ensures `batch_size_per_device % microsteps == 0`

**Sources:** [vmoe/train/trainer.py:76-131]()

### Applying Gradients (line 675-677)

The `apply_gradients_and_compute_global_norms()` method:
1. Updates parameters via optimizer: `params = params - learning_rate * grads`
2. Updates optimizer state (momentum, adaptive terms, etc.)
3. Computes global norms for gradients and parameters
4. Increments step counter
5. Updates RNGs for next iteration

**Sources:** [vmoe/train/trainer.py:675-677]()

### Optional Array Summarization (lines 679-684)

If a `TreeSummarizer` is provided via config, it computes statistics (norms, means, histograms) for selected arrays in the gradient tree or train state. These are added to the metrics dictionary.

**Sources:** [vmoe/train/trainer.py:679-684]()

## Checkpoint Management

### Creating Checkpoint Manager

The `create_checkpoint_manager()` function at [vmoe/train/trainer.py:134-165]() creates an Orbax `CheckpointManager`:

```python
ckpt_manager = orbax.checkpoint.CheckpointManager(
    directory,
    {
        'state': orbax.checkpoint.AsyncCheckpointer(
            orbax.checkpoint.PyTreeCheckpointHandler(),
            timeout_secs=wait_seconds,
        ),
        'dataset_iterator': orbax.checkpoint.Checkpointer(
            orbax.checkpoint.JsonCheckpointHandler()
        ),
    },
    options=ckpt_options,
)
```

**Configuration Options**:
- `save_interval_steps`: Checkpoint every N steps
- `max_to_keep`: Maximum number of checkpoints to retain
- `keep_period`: Additionally keep checkpoints at multiples of this value

**Checkpointed Items**:
- `'state'`: TrainState (parameters, optimizer state, RNGs, step) - saved asynchronously
- `'dataset_iterator'`: Dictionary with `'last_seen_index'` - saved synchronously

**Sources:** [vmoe/train/trainer.py:134-165]()

### Saving Checkpoints

The `_save_checkpoint()` helper function at [vmoe/train/trainer.py:789-798]() wraps the checkpoint save operation:

```python
def _save_checkpoint(step, ts, it, force=False):
    last_seen_index = step * train_batch_size
    with progress_hook.timed('ckpt', wait_jax_async_dispatch=False):
        ckpt_manager.save(
            step,
            items={
                'state': ts,
                'dataset_iterator': {'last_seen_index': last_seen_index},
            },
            force=force)
```

**Behavior**:
- **Automatic Saving**: Respects `save_interval_steps` from manager options
- **Forced Saving**: Used for initial checkpoint (step 0) and final checkpoint
- **Async Operation**: TrainState saving doesn't block; next training step can proceed
- **Dataset Position**: Tracks number of examples seen for reproducible resumption

**Sources:** [vmoe/train/trainer.py:789-798](), [vmoe/train/trainer.py:799-838]()

### Checkpoint Save Points

The training loop saves checkpoints at three specific points:

1. **Initial Checkpoint** (lines 799-801): Before training starts (step 0)
2. **Periodic Checkpoints** (line 830): Every N steps during training
3. **Final Checkpoint** (lines 835-838): After training completes (step = train_steps)

**Sources:** [vmoe/train/trainer.py:799-801](), [vmoe/train/trainer.py:830](), [vmoe/train/trainer.py:835-838]()

## Periodic Actions and Hooks

Periodic actions execute at specified steps during training to monitor progress, evaluate models, and profile performance.

### Hook Creation and Types

| Hook Type | Function | Purpose | Key Parameters |
|-----------|----------|---------|----------------|
| Progress | `create_progress_hook()` | Report training progress and metrics | `num_train_steps`, `on_steps` |
| Evaluation | `create_evaluation_hook()` | Multi-dataset evaluation | `datasets`, `loss_fn`, `model_overrides` |
| Few-Shot | `create_fewshot_hook()` | Few-shot learning evaluation | `datasets`, `shots`, `l2_regs` |
| Profile | `create_profile_hook()` | Performance profiling | `workdir`, `all_processes` |

**Sources:** [vmoe/train/trainer.py:244-270]()

### Hook Creation Functions

```mermaid
graph TD
    Config["Configuration"]
    
    subgraph "Hook Creation"
        ProgressHook["create_progress_hook()<br/>Lines 253-260"]
        EvalHook["create_evaluation_hook()<br/>Lines 168-198"]
        FewshotHook["create_fewshot_hook()<br/>Lines 201-230"]
        ProfileHook["create_profile_hook()<br/>Lines 244-250"]
    end
    
    subgraph "Hook Instances"
        Progress["ReportProgress<br/>(CLU periodic action)"]
        Eval["EvaluateMultipleDatasets<br/>(vmoe.evaluate.evaluator)"]
        Fewshot["FewShotPeriodicAction<br/>(vmoe.evaluate.fewshot)"]
        Profile["Profile/ProfileAllHosts<br/>(CLU periodic action)"]
    end
    
    Config --> ProgressHook
    Config --> EvalHook
    Config --> FewshotHook
    Config --> ProfileHook
    
    ProgressHook --> Progress
    EvalHook --> Eval
    FewshotHook --> Fewshot
    ProfileHook --> Profile
```

**Sources:** [vmoe/train/trainer.py:168-270]()

### Progress Reporting Hook

The `create_progress_hook()` function at [vmoe/train/trainer.py:253-260]() creates a `ReportProgress` instance:
- Always reports on first step (`init_step + 1`) and last step (`train_steps`)
- Writes scalar metrics to metric writer
- Provides timing context for operations (e.g., checkpoint saving)
- Displays ETA and step/second information

**Sources:** [vmoe/train/trainer.py:253-260]()

### Evaluation Hook

The `create_evaluation_hook()` function at [vmoe/train/trainer.py:168-198]() sets up multi-dataset evaluation:

**Key Features**:
- **Model Override**: Can use different model config for evaluation (e.g., disable dropout)
- **Deterministic Mode**: Creates model with `deterministic=True`
- **Multiple Datasets**: Evaluates on all non-train datasets
- **Custom Steps**: Evaluates at configured steps plus first and last steps
- **Compiled per Dataset**: Creates separate pjit-compiled functions for each evaluation dataset

Returns tuple of `(EvaluateMultipleDatasets, model_config_eval)`.

**Sources:** [vmoe/train/trainer.py:168-198]()

### Few-Shot Evaluation Hook

The `create_fewshot_hook()` function at [vmoe/train/trainer.py:201-230]() creates few-shot evaluation:

**Key Features**:
- **Optional**: Returns no-op function if no config provided
- **Linear Probing**: Extracts features and trains linear classifiers
- **Multiple Shots**: Tests with different numbers of training examples per class
- **L2 Regularization**: Searches over regularization values
- **No-op if Empty**: Returns `lambda *args, **kw: None` if kwargs empty

**Sources:** [vmoe/train/trainer.py:201-230]()

### Profile Hook

The `create_profile_hook()` function at [vmoe/train/trainer.py:244-250]() enables performance profiling:
- **Single Process Mode**: Profiles only process 0 (wrapped in `SingleProcessPeriodicAction`)
- **All Processes Mode**: Profiles all hosts when `all_processes=True`
- Writes trace files to `workdir` for analysis in TensorBoard or Perfetto

**Sources:** [vmoe/train/trainer.py:244-250]()

### Hook Execution Pattern

Hooks are called at specific points in the training loop:

```python
# Line 823 - Before training step
profile_hook(step)

# Lines 827-829 - After training step (scalars only)
progress_hook(step, scalar_metrics=...)

# Line 830 - After training step (checkpoint)
_save_checkpoint(step, train_state, tr_iter)

# Line 831 - After training step (evaluation)
evaluation_hook(step, params=train_state.params, **train_cost_fn(step))

# Lines 832-833 - After training step (few-shot)
fewshot_hook(step, variables={'params': train_state.params}, **train_cost_fn(step))
```

Each hook internally checks if it should execute based on:
- The current step number
- Its configured `on_steps` set
- Its configured execution interval (every N steps)

**Sources:** [vmoe/train/trainer.py:822-833]()

## Training Step Wrappers

VMoE supports optional augmentations applied by wrapping the train step function.

### Wrapper Application Pattern

```mermaid
graph LR
    BaseTrainStep["train_step<br/>(base function)"]
    MaybeAdv["wrap_train_step_with_adversarial_attack()<br/>(if config.adversarial)"]
    MaybeMixup["wrap_train_step_with_mixup()<br/>(if config.mixup)"]
    Pjit["pjit()<br/>(compilation)"]
    CompiledFn["train_step_pjit<br/>(compiled function)"]
    
    BaseTrainStep --> MaybeAdv
    MaybeAdv --> MaybeMixup
    MaybeMixup --> Pjit
    Pjit --> CompiledFn
```

Wrappers are applied in order at [vmoe/train/trainer.py:736-751]():
1. Base `train_step` with optional summarizer
2. Adversarial attack wrapper (if configured)
3. Mixup wrapper (if configured)
4. pjit compilation

**Sources:** [vmoe/train/trainer.py:736-751]()

### Adversarial Training Wrapper

The `wrap_train_step_with_adversarial_attack()` function at [vmoe/train/trainer.py:843-888]() implements PGD adversarial training:

**Algorithm**:
1. Before normal training step, perturb inputs using PGD attack
2. Attack maximizes loss (optionally including auxiliary MoE loss)
3. Update inputs: `images = images + max_epsilon * sign(grad_images)`
4. Pass perturbed inputs to original train step

**Configuration Parameters**:
- `attack_auxiliary_loss`: Whether to include MoE routing loss in attack objective
- `max_epsilon`: Maximum perturbation magnitude per pixel
- `num_updates`: Number of PGD iterations

**Sources:** [vmoe/train/trainer.py:843-888]()

### Mixup Wrapper

The `wrap_train_step_with_mixup()` function at [vmoe/train/trainer.py:891-970]() implements mixup augmentation:

**Algorithm**:
1. Sample mixing weights from Dirichlet distribution
2. Create mixed examples: `x_mixed = alpha * x + (1-alpha) * x_rolled`
3. Apply to both images and labels
4. Pass to original train step

**Configuration Parameters**:
- `concentration`: Dirichlet concentration parameter (higher = more uniform mixing)
- `granularity`: `'batch'`, `'device'`, or `'example'` - controls mixing weight sharing
- `size`: Number of original examples mixed into each new example
- `partition_spec`: Sharding specification for sampled weights

**Granularity Options**:

| Granularity | Mixing Weights Shape | Behavior |
|-------------|---------------------|----------|
| `'batch'` | `(1, 1, size)` | Same weights for entire batch |
| `'device'` | `(num_devices, 1, size)` | Different weights per device |
| `'example'` | `(num_devices, examples_per_device, size)` | Different weights per example |

**PRNG Management**: Requires `'mixup'` key in `state.rngs`; wrapper manages splitting and updating this key.

**Sources:** [vmoe/train/trainer.py:891-970]()

## Supporting Functions

### Loss Function Selection

The `get_loss_fn()` function at [vmoe/train/trainer.py:443-479]() returns three functions:

```python
train_loss_fn, eval_loss_fn, label_pred_fn = get_loss_fn(name='softmax_xent')
```

**Supported Loss Types**:

| Name | Train Loss | Eval Loss | Use Case |
|------|-----------|-----------|----------|
| `'softmax_xent'` | `optax.softmax_cross_entropy` | `optax.softmax_cross_entropy` | Standard classification |
| `'sigmoid_xent'` | Summed sigmoid BCE | Summed sigmoid BCE | Multi-label classification |
| `'ensemble_softmax_xent'` | Ensemble train loss | Ensemble eval loss | Ensemble models (see Appendix D.1) |
| `'ensemble_sigmoid_xent'` | Ensemble sigmoid train | Ensemble sigmoid eval | Multi-label ensembles |

For ensemble losses, train and eval losses differ: training loss repeats labels for each ensemble member, while eval loss averages predictions before computing loss.

**Sources:** [vmoe/train/trainer.py:443-479]()

### Training Steps and Epochs Calculation

The `get_train_steps_and_epochs()` function at [vmoe/train/trainer.py:482-499]() computes total training steps:

```python
train_steps, train_epochs = get_train_steps_and_epochs(
    train_steps=None,
    train_epochs=10.0,
    train_batch_size=1024,
    train_examples=1281167,
)
# Returns: (12520, 10.0)
```

**Logic**:
- Requires exactly one of `train_steps` or `train_epochs` to be specified
- If epochs provided: `train_steps = ceil(train_epochs * train_examples / train_batch_size)`
- If steps provided: `train_epochs = train_steps * train_batch_size / train_examples`

**Sources:** [vmoe/train/trainer.py:482-499]()

### Model Creation

The `create_flax_model()` function at [vmoe/train/trainer.py:233-241]() creates a Flax model from configuration:

```python
model = create_flax_model(
    config={'name': 'VisionTransformerMoe', 'num_layers': 12, ...},
    deterministic=False,
)
```

**Process**:
1. Extract `name` field from config
2. Parse name using `utils.parse_call()` to handle callable strings (e.g., `'functools.partial(Foo, a=1)'`)
3. Instantiate model class with remaining config as kwargs
4. Set `deterministic` parameter (False for training, True for evaluation)

**Sources:** [vmoe/train/trainer.py:233-241]()

### Train Cost Function

The `make_train_cost_fn()` function at [vmoe/train/trainer.py:541-555]() creates a function that estimates training cost:

```python
train_cost_fn = make_train_cost_fn(compiled_train_step)
cost = train_cost_fn(step=100)  # Returns: {'flops': ..., 'device_seconds': ...}
```

**Computed Metrics**:
- `'flops'`: Total floating-point operations (FLOPS per device × step × num_devices)
- `'device_seconds'`: Total device time (seconds per device × step × num_devices)

Uses `utils.get_flops_and_seconds_per_device()` to extract estimates from compiled function.

**Sources:** [vmoe/train/trainer.py:541-555]()

### Dataset Iterator Creation

The `get_dataset_iterator()` function at [vmoe/train/trainer.py:322-328]() wraps a dataset with device prefetching:

```python
tr_iter = get_dataset_iterator(
    dataset=datasets['train'],
    prefetch_size=1,
    mesh=mesh,
    last_seen_index=None,
)
```

**Features**:
- Uses `pjit_utils.prefetch_to_device()` to stage data on accelerators
- `prefetch_size` controls number of batches prefetched
- Note: Currently doesn't support checkpointable iterators (warning logged)

**Sources:** [vmoe/train/trainer.py:322-328]()

## Configuration Example

Here's a typical configuration structure for `train_and_evaluate()`:

```python
config = ml_collections.ConfigDict({
    # Dataset configuration
    'dataset': {
        'train': {'batch_size': 1024, ...},
        'validation': {'batch_size': 1024, ...},
    },
    
    # Training duration
    'train_epochs': 300,  # Or 'train_steps': 100000
    
    # Model configuration
    'model': {
        'name': 'VisionTransformerMoe',
        'num_layers': 12,
        'num_heads': 12,
        # ... other model params
    },
    
    # Optimizer configuration
    'optimizer': {
        'name': 'adamw',
        'learning_rate': 0.001,
        'weight_decay': 0.0001,
    },
    
    # Loss function
    'loss': {'name': 'softmax_xent'},
    
    # Distributed training
    'params_axis_resources': [
        ('.*expert.*', 'expert'),  # Shard experts across expert axis
    ],
    
    # Optional: Checkpoint initialization
    'initialization': {
        'name': 'initialize_from_vit',
        'filepath': '/path/to/vit/checkpoint',
        'rules': [...],
    },
    
    # Optional: Training enhancements
    'mixup': {'concentration': 0.2, 'granularity': 'device'},
    'adversarial': {'max_epsilon': 0.1, 'num_updates': 5},
    'microsteps': 2,
    
    # Checkpointing
    'save_checkpoint': {
        'every_steps': 1000,
        'keep_last': 5,
    },
    
    # Evaluation
    'evaluate': {
        'every_steps': 1000,
    },
    
    # Few-shot evaluation
    'fewshot': {
        'datasets': {'imagenet': (...)},
        'shots': [1, 5, 10],
        'l2_regs': [1e-6, 1e-5, 1e-4],
        'every_steps': 5000,
    },
    
    # Progress reporting
    'report_progress': {
        'every_steps': 100,
    },
    
    # Profiling
    'profile': {
        'every_steps': 500,
        'num_profile_steps': 5,
    },
})
```

**Sources:** [vmoe/train/trainer.py:689-841](), [vmoe/train/trainer_test.py:505-590]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/data/input_pipeline.py](vmoe/data/input_pipeline.py)
- [vmoe/data/pp_ops.py](vmoe/data/pp_ops.py)
- [vmoe/data/pp_ops_test.py](vmoe/data/pp_ops_test.py)

</details>



## Purpose and Scope

The Data Pipeline system handles all aspects of loading, preprocessing, and batching data for training and evaluation in VMoE. This includes dataset creation from TensorFlow Datasets (TFDS), applying transformations through a declarative process string DSL, and managing distributed data loading across multiple processes and devices. The pipeline is designed to support both training (with repeat/shuffle) and evaluation (with fake example padding) variants.

For information about dataset builders and data sources, see the `vmoe.data.builder` module. For training loop integration, see [Training Loop and Orchestration](#4.1). For evaluation-specific data handling, see [Multi-Dataset Evaluation](#7.1) and [Few-Shot Evaluation](#7.2).

## Architecture Overview

The data pipeline follows a functional composition pattern where operations are chained together through TensorFlow's `tf.data.Dataset` API. The system is structured in three main layers:

```mermaid
graph TB
    subgraph "Dataset Creation Layer"
        GetDatasets["get_datasets()"]
        GetDataset["get_dataset()"]
        Builder["DatasetBuilder"]
    end
    
    subgraph "Processing Layer"
        ProcessStr["Process String Parser"]
        PpOps["pp_ops Module"]
        ComposeOps["Function Composition"]
    end
    
    subgraph "Dataset Operations Layer"
        Filter["pre_filter_fn"]
        Cache["cache()"]
        RepeatShuffle["repeat() + shuffle()"]
        ProcessMap["map(process_fn)"]
        AddFakes["Add Fake Examples"]
        Batch["batch()"]
        Prefetch["prefetch()"]
    end
    
    subgraph "Output"
        Iterator["TfDatasetIterator"]
        ValidKey["VALID_KEY marker"]
    end
    
    GetDatasets -->|"per variant"| GetDataset
    GetDataset --> Builder
    Builder -->|"as_dataset()"| Filter
    
    GetDataset --> ProcessStr
    ProcessStr -->|"parse"| PpOps
    PpOps --> ComposeOps
    
    Filter --> Cache
    Cache --> RepeatShuffle
    RepeatShuffle --> ProcessMap
    ProcessMap --> AddFakes
    AddFakes --> Batch
    Batch --> Prefetch
    
    ComposeOps -.->|"provides function"| ProcessMap
    
    Prefetch --> Iterator
    Iterator --> ValidKey
    
    style GetDataset fill:#f9f9f9
    style ProcessStr fill:#f9f9f9
    style Iterator fill:#f9f9f9
```

Sources: [vmoe/data/input_pipeline.py:41-151]()

## Dataset Creation Functions

### get_datasets

The `get_datasets` function creates multiple dataset variants (e.g., train, validation, test) from a configuration dictionary. Each variant is independently configured and processed.

```mermaid
graph LR
    Config["ConfigDict"]
    Train["train variant"]
    Val["validation variant"]
    Test["test variant"]
    
    Config -->|"config['train']"| Train
    Config -->|"config['validation']"| Val
    Config -->|"config['test']"| Test
    
    Train --> TrainIter["TfDatasetIterator"]
    Val --> ValIter["TfDatasetIterator"]
    Test --> TestIter["TfDatasetIterator"]
    
    TrainIter --> Output["Dict[str, DatasetIterator]"]
    ValIter --> Output
    TestIter --> Output
```

**Function Signature:**
```python
def get_datasets(config: ml_collections.ConfigDict) -> Dict[str, DatasetIterator]
```

The function iterates through each variant in the config, extracts its parameters, and calls `get_dataset` for each one.

Sources: [vmoe/data/input_pipeline.py:41-52]()

### get_dataset

The `get_dataset` function is the core pipeline construction function. It accepts detailed parameters for a single dataset variant and returns a `TfDatasetIterator`.

**Key Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `variant` | `str` | Variant name (e.g., 'train', 'validation') |
| `name` | `str` | TFDS dataset name |
| `split` | `str` | Dataset split (e.g., 'train', 'validation[:100]') |
| `batch_size` | `int` | Global batch size (divided across processes) |
| `process` | `str` | Process string DSL (e.g., 'decode\|resize(224)\|flip_lr') |
| `cache` | `Optional[str]` | Cache point: 'loaded', 'batched', or None |
| `num_parallel_calls` | `int` | Parallelism for map operations (default: 128) |
| `pre_filter_fn` | `Optional[Callable]` | Optional filtering function |
| `prefetch` | `Optional[Union[int, str]]` | Prefetch buffer size or 'autotune' |
| `shuffle_buffer` | `int` | Shuffle buffer size for training (default: 50,000) |
| `shuffle_seed` | `Optional[int]` | Seed for shuffling (non-deterministic training warned) |

**Pipeline Construction Flow:**

```mermaid
graph TD
    Start["get_dataset() called"]
    
    CreateBuilder["Create DatasetBuilder<br/>shuffle_files=(variant=='train')"]
    CalcBatch["Calculate batch_size_per_process<br/>= batch_size // jax.process_count()"]
    LoadData["builder.as_dataset()"]
    
    FilterCheck{"pre_filter_fn<br/>provided?"}
    Filter["Apply filter"]
    
    CacheCheck{"cache=='loaded'?"}
    CacheLoaded["data.cache()"]
    
    VariantCheck{"variant=='train'?"}
    
    TrainPath["Training Path:<br/>- data.repeat()<br/>- data.shuffle(shuffle_buffer)<br/>- process_fn = get_data_process_fn(process)"]
    
    EvalPath["Evaluation Path:<br/>- Add VALID_KEY=True<br/>- process_fn includes _mask_fn<br/>- Calculate num_fake_examples<br/>- Add fake examples if needed"]
    
    MapProcess["data.map(process_fn,<br/>num_parallel_calls,<br/>deterministic=False)"]
    
    BatchData["data.batch(batch_size_per_process,<br/>drop_remainder=True)"]
    
    CacheBatchedCheck{"cache=='batched'?"}
    CacheBatched["data.cache()"]
    
    PrefetchCheck{"prefetch provided?"}
    PrefetchData["data.prefetch(prefetch)"]
    
    CreateIterator["TfDatasetIterator(data,<br/>checkpoint=False)"]
    
    Start --> CreateBuilder
    CreateBuilder --> CalcBatch
    CalcBatch --> LoadData
    LoadData --> FilterCheck
    FilterCheck -->|Yes| Filter
    FilterCheck -->|No| CacheCheck
    Filter --> CacheCheck
    
    CacheCheck -->|Yes| CacheLoaded
    CacheCheck -->|No| VariantCheck
    CacheLoaded --> VariantCheck
    
    VariantCheck -->|Train| TrainPath
    VariantCheck -->|Other| EvalPath
    
    TrainPath --> MapProcess
    EvalPath --> MapProcess
    
    MapProcess --> BatchData
    BatchData --> CacheBatchedCheck
    
    CacheBatchedCheck -->|Yes| CacheBatched
    CacheBatchedCheck -->|No| PrefetchCheck
    CacheBatched --> PrefetchCheck
    
    PrefetchCheck -->|Yes| PrefetchData
    PrefetchCheck -->|No| CreateIterator
    PrefetchData --> CreateIterator
```

Sources: [vmoe/data/input_pipeline.py:55-151]()

## Process String DSL

The process string provides a declarative mini-language for composing preprocessing operations. Operations are separated by pipe characters (`|`) and can accept arguments.

### Syntax

```
"op1|op2(arg1, arg2)|op3(kwarg1='value')|op4"
```

### Parsing

The `get_data_process_fn` function parses the process string and returns a composed function:

```mermaid
graph LR
    ProcessStr["Process String<br/>'decode|resize(224)|flip_lr|value_range(-1,1)'"]
    
    Split["Split by '|'"]
    
    Op1["decode"]
    Op2["resize(224)"]
    Op3["flip_lr"]
    Op4["value_range(-1,1)"]
    
    Parse1["parse_call(op_str, pp_ops)"]
    Parse2["parse_call(op_str, pp_ops)"]
    Parse3["parse_call(op_str, pp_ops)"]
    Parse4["parse_call(op_str, pp_ops)"]
    
    Fn1["pp_ops.decode()"]
    Fn2["pp_ops.resize(224)"]
    Fn3["pp_ops.flip_lr()"]
    Fn4["pp_ops.value_range(-1,1)"]
    
    Compose["_compose_fns(fn1, fn2, fn3, fn4)"]
    
    ProcessStr --> Split
    Split --> Op1
    Split --> Op2
    Split --> Op3
    Split --> Op4
    
    Op1 --> Parse1 --> Fn1
    Op2 --> Parse2 --> Fn2
    Op3 --> Parse3 --> Fn3
    Op4 --> Parse4 --> Fn4
    
    Fn1 --> Compose
    Fn2 --> Compose
    Fn3 --> Compose
    Fn4 --> Compose
```

The `_compose_fns` function chains operations sequentially, passing the output dictionary from one operation as input to the next.

Sources: [vmoe/data/input_pipeline.py:166-193]()

### Example Process Strings

| Use Case | Process String | Effect |
|----------|----------------|--------|
| Standard ImageNet training | `decode|resize(224)|flip_lr|value_range(-1,1)` | Decode, resize to 224×224, random horizontal flip, normalize to [-1,1] |
| Inception-style augmentation | `decode_jpeg_and_inception_crop(224)|flip_lr|value_range(-1,1)` | Decode with random crop, flip, normalize |
| Evaluation | `decode|resize(256)|central_crop(224)|value_range(-1,1)` | Decode, resize to 256, center crop to 224, normalize |
| With RandAugment | `decode|resize(224)|randaug(2,10)|flip_lr|value_range(-1,1)` | Standard pipeline with RandAugment |
| Multi-modal | `decode|resize(224)|keep('image','labels')|onehot(1000)` | Keep only specific keys, one-hot encode labels |

## Preprocessing Operations

All preprocessing operations are defined in the `vmoe.data.pp_ops` module. Operations follow a factory pattern: they return functions that transform data dictionaries.

### Operation Categories

```mermaid
graph TB
    subgraph "Decode Operations"
        Decode["decode(channels=3)"]
        DecodeInception["decode_jpeg_and_inception_crop(resize_size, area_min, area_max)"]
    end
    
    subgraph "Geometric Operations"
        Resize["resize(resize_size, resize_method)"]
        ResizeSmall["resize_small(smaller_size)"]
        Reshape["reshape(new_shape)"]
        CentralCrop["central_crop(crop_size)"]
        InceptionCrop["inception_crop(resize_size, area_min, area_max)"]
    end
    
    subgraph "Augmentation Operations"
        FlipLr["flip_lr()"]
        RandAug["randaug(num_layers, magnitude)"]
    end
    
    subgraph "Value Operations"
        ValueRange["value_range(vmin, vmax, in_min, in_max, clip_values)"]
    end
    
    subgraph "Label Operations"
        Onehot["onehot(depth, multi, on, off)"]
        IgnoreNoLabels["ignore_no_labels(labels_key, valid_key)"]
    end
    
    subgraph "Text Operations"
        Tokenize["tokenize(max_len, eos, model, lower, sample_if_multi, pad_value)"]
    end
    
    subgraph "Dictionary Operations"
        Keep["keep(*keys)"]
        Copy["copy(inkey, outkey)"]
        Flatten["flatten()"]
    end
```

Sources: [vmoe/data/pp_ops.py:1-434]()

### InKeyOutKey Decorator

Most operations use the `InKeyOutKey` decorator, which adds `inkey` and `outkey` parameters for flexible key mapping:

```python
@InKeyOutKey(indefault='image', outdefault='image')
def resize(resize_size, resize_method='bilinear'):
    # Returns a function that resizes images
    ...
```

This allows operations to work on different keys:
- `resize(224)` - operates on 'image' key (default)
- `resize(224, inkey='image_orig', outkey='image_resized')` - custom keys
- `resize(224, key='thumbnail')` - shorthand for same inkey/outkey

Sources: [vmoe/data/pp_ops.py:41-63]()

### Key Operations Details

#### Decode Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `decode` | Decode image strings | `channels`: Number of channels (default: 3) |
| `decode_jpeg_and_inception_crop` | Combined decode and random crop | `resize_size`: Target size<br/>`area_min`, `area_max`: Crop area range (%) |

#### Geometric Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `resize` | Resize to specific dimensions | `resize_size`: (H, W) or int<br/>`resize_method`: 'bilinear', 'nearest', etc. |
| `resize_small` | Resize preserving aspect ratio | `smaller_size`: Target size for smaller dimension |
| `central_crop` | Center crop to size | `crop_size`: (H, W) or int |
| `inception_crop` | Random crop (Inception-style) | `resize_size`: Target size<br/>`area_min`, `area_max`: Area range (%) |

#### Augmentation Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `flip_lr` | Random horizontal flip (50%) | None |
| `randaug` | RandAugment from EfficientNet | `num_layers`: Number of ops (N)<br/>`magnitude`: Strength (M) |

#### Value Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `value_range` | Rescale pixel values | `vmin`, `vmax`: Output range<br/>`in_min`, `in_max`: Input range<br/>`clip_values`: Whether to clip |

#### Label Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `onehot` | One-hot or multi-hot encoding | `depth`: Number of classes<br/>`multi`: Merge multi-labels<br/>`on`, `off`: Label smoothing values |
| `ignore_no_labels` | Mark examples without labels as invalid | `labels_key`, `valid_key`: Dictionary keys |

#### Dictionary Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `keep` | Keep only specified keys | `*keys`: Keys to retain |
| `copy` | Copy value to another key | `inkey`, `outkey`: Source and target |
| `flatten` | Flatten nested dictionaries | None (uses '/' separator) |

Sources: [vmoe/data/pp_ops.py:65-434]()

## Dataset Operations

After preprocessing, the pipeline applies standard TensorFlow dataset operations. The sequence differs between training and evaluation variants.

### Training Pipeline Operations

```mermaid
graph TD
    Dataset["tf.data.Dataset"]
    
    Filter{"pre_filter_fn<br/>provided?"}
    ApplyFilter["data.filter(pre_filter_fn)"]
    
    CacheLoaded{"cache=='loaded'?"}
    CacheL["data.cache()"]
    
    Repeat["data.repeat()<br/>(infinite repetition)"]
    Shuffle["data.shuffle(shuffle_buffer, seed)"]
    Map["data.map(process_fn,<br/>num_parallel_calls=128,<br/>deterministic=False)"]
    Batch["data.batch(batch_size_per_process,<br/>drop_remainder=True)"]
    
    CacheBatched{"cache=='batched'?"}
    CacheB["data.cache()"]
    
    Prefetch{"prefetch provided?"}
    Pref["data.prefetch(prefetch)"]
    
    Output["TfDatasetIterator"]
    
    Dataset --> Filter
    Filter -->|Yes| ApplyFilter --> CacheLoaded
    Filter -->|No| CacheLoaded
    
    CacheLoaded -->|Yes| CacheL --> Repeat
    CacheLoaded -->|No| Repeat
    
    Repeat --> Shuffle
    Shuffle --> Map
    Map --> Batch
    Batch --> CacheBatched
    
    CacheBatched -->|Yes| CacheB --> Prefetch
    CacheBatched -->|No| Prefetch
    
    Prefetch -->|Yes| Pref --> Output
    Prefetch -->|No| Output
```

**Key Training Characteristics:**
- **Repeat**: Training data repeats infinitely to support arbitrary epoch counts
- **Shuffle**: Large shuffle buffer (default 50,000) for randomization
- **Deterministic Warning**: If `shuffle_seed` is provided, a warning is logged because deterministic training isn't fully supported (restarts may cause data repetition)

Sources: [vmoe/data/input_pipeline.py:113-151]()

### Evaluation Pipeline Operations

```mermaid
graph TD
    Dataset["tf.data.Dataset"]
    
    Filter{"pre_filter_fn<br/>provided?"}
    ApplyFilter["data.filter(pre_filter_fn)"]
    
    CacheLoaded{"cache=='loaded'?"}
    CacheL["data.cache()"]
    
    AddValidKey["Add VALID_KEY=True<br/>to all examples"]
    Map["data.map(process_fn with _mask_fn,<br/>num_parallel_calls=128,<br/>deterministic=False)"]
    
    CalcFakes["num_fake_examples =<br/>builder.get_num_fake_examples(batch_size_per_process)"]
    
    FakesNeeded{"num_fake_examples > 0?"}
    
    CreateFakes["Create fake dataset:<br/>- Zero tensors matching element_spec<br/>- VALID_KEY=False<br/>- Repeat num_fake_examples times<br/>- Cache"]
    
    Concat["data.concatenate(fake_data)"]
    
    Batch["data.batch(batch_size_per_process,<br/>drop_remainder=True)"]
    
    CacheBatched{"cache=='batched'?"}
    CacheB["data.cache()"]
    
    Prefetch{"prefetch provided?"}
    Pref["data.prefetch(prefetch)"]
    
    Output["TfDatasetIterator"]
    
    Dataset --> Filter
    Filter -->|Yes| ApplyFilter --> CacheLoaded
    Filter -->|No| CacheLoaded
    
    CacheLoaded -->|Yes| CacheL --> AddValidKey
    CacheLoaded -->|No| AddValidKey
    
    AddValidKey --> Map
    Map --> CalcFakes
    CalcFakes --> FakesNeeded
    
    FakesNeeded -->|Yes| CreateFakes --> Concat --> Batch
    FakesNeeded -->|No| Batch
    
    Batch --> CacheBatched
    
    CacheBatched -->|Yes| CacheB --> Prefetch
    CacheBatched -->|No| Prefetch
    
    Prefetch -->|Yes| Pref --> Output
    Prefetch -->|No| Output
```

**Key Evaluation Characteristics:**
- **No Repeat**: Each example processed exactly once
- **No Shuffle**: Deterministic ordering for reproducibility
- **VALID_KEY**: Added to all examples (True for real, False for fake)
- **Fake Examples**: Zero-valued padding examples added to ensure even batch counts

Sources: [vmoe/data/input_pipeline.py:120-151]()

### VALID_KEY Mechanism

The `VALID_KEY` constant (`'__valid__'`) marks whether an example is real or fake padding. This is critical for correct metric computation during distributed evaluation.

**How It Works:**

1. Real examples get `VALID_KEY=True` added during processing
2. Fake examples (zero tensors) get `VALID_KEY=False`
3. Evaluation code filters or masks based on this key

**Why Fake Examples Are Needed:**

In distributed evaluation, each process must have the same number of batches to avoid hanging. If the dataset size isn't evenly divisible by `batch_size_per_process`, fake examples pad the final batch.

Example:
- Dataset size: 10,000 examples
- Global batch size: 1024
- Process count: 8
- Batch size per process: 128
- Batches needed per process: 79 (ceil(10000 / 8 / 128))
- Fake examples needed: 79 × 128 - (10000 / 8) = 10112 - 10000 = 112

Sources: [vmoe/data/input_pipeline.py:32, 122-138]()

## Distributed Data Loading

The pipeline is aware of JAX's distributed execution model and automatically handles per-process batching.

### Batch Size Calculation

```mermaid
graph LR
    GlobalBatch["Global batch_size<br/>(config parameter)"]
    
    ProcessCount["jax.process_count()"]
    DeviceCount["jax.device_count()"]
    
    Validate["Validate:<br/>batch_size % process_count == 0<br/>batch_size % device_count == 0"]
    
    Calculate["batch_size_per_process =<br/>batch_size // jax.process_count()"]
    
    LocalBatch["Local batch loaded<br/>per process"]
    
    GlobalBatch --> Validate
    ProcessCount --> Validate
    DeviceCount --> Validate
    
    Validate --> Calculate
    ProcessCount --> Calculate
    
    Calculate --> LocalBatch
```

The validation ensures that the global batch size can be evenly divided:
1. **Across processes**: For multi-host training/evaluation
2. **Across devices**: For proper device placement

Each process loads only its portion of the global batch, reducing memory overhead and enabling efficient distributed data loading.

Sources: [vmoe/data/input_pipeline.py:102-107]()

### Multi-Process Coordination

```mermaid
graph TB
    subgraph "Process 0"
        Builder0["DatasetBuilder<br/>(host 0)"]
        Data0["Dataset shard 0"]
        Batch0["Batches 0..N"]
    end
    
    subgraph "Process 1"
        Builder1["DatasetBuilder<br/>(host 1)"]
        Data1["Dataset shard 1"]
        Batch1["Batches 0..N"]
    end
    
    subgraph "Process N"
        BuilderN["DatasetBuilder<br/>(host N)"]
        DataN["Dataset shard N"]
        BatchN["Batches 0..N"]
    end
    
    TFDS["TensorFlow Datasets"]
    
    TFDS --> Builder0
    TFDS --> Builder1
    TFDS --> BuilderN
    
    Builder0 --> Data0 --> Batch0
    Builder1 --> Data1 --> Batch1
    BuilderN --> DataN --> BatchN
    
    Batch0 --> Training["Training Step<br/>(synchronized)"]
    Batch1 --> Training
    BatchN --> Training
```

Each process independently:
1. Creates its own `DatasetBuilder` instance
2. Loads its shard of the data (handled by TFDS internally)
3. Applies the same preprocessing pipeline
4. Produces batches with `batch_size_per_process`

The training step synchronizes across processes via JAX's collective operations.

Sources: [vmoe/data/input_pipeline.py:96-108]()

## Iterator Interface

The pipeline returns a `TfDatasetIterator` from the CLU library, which wraps the TensorFlow dataset and provides a unified interface.

### TfDatasetIterator Properties

```python
class TfDatasetIterator(DatasetIterator):
    """Iterator over TensorFlow datasets with optional checkpointing."""
    
    # Key properties:
    # - element_spec: Describes the structure and dtypes of elements
    # - checkpoint: Whether to checkpoint iterator state (disabled for VMoE)
```

**Checkpointing Note:** The pipeline explicitly disables iterator checkpointing (`checkpoint=False`) because:
1. Checkpointing TensorFlow dataset iterators is disk and time intensive
2. VMoE uses infinite repeat for training (position in iterator is less critical)
3. Alternative mechanisms exist for reproducibility if needed

### Usage Pattern

```python
# Get datasets
datasets = get_datasets(config.dataset)

# Access specific variants
train_iter = datasets['train']
val_iter = datasets['validation']

# Iterate
for batch in train_iter:
    # batch is a dictionary with keys like 'image', 'labels', 'VALID_KEY'
    images = batch['image']
    labels = batch['labels']
    valid = batch.get(VALID_KEY, True)  # True for training
```

Sources: [vmoe/data/input_pipeline.py:151]()

## Configuration Example

Here's a complete example of a dataset configuration in `ml_collections.ConfigDict` format:

```python
config.dataset = ml_collections.ConfigDict({
    'train': {
        'name': 'imagenet2012',
        'split': 'train',
        'batch_size': 4096,
        'process': 'decode_jpeg_and_inception_crop(224)|flip_lr|value_range(-1,1)',
        'cache': None,
        'shuffle_buffer': 50_000,
        'prefetch': 'autotune',
    },
    'validation': {
        'name': 'imagenet2012',
        'split': 'validation',
        'batch_size': 4096,
        'process': 'decode|resize(256)|central_crop(224)|value_range(-1,1)',
        'cache': 'batched',
        'prefetch': 2,
    },
    'test': {
        'name': 'imagenet2012:5.0.0',
        'split': 'test',
        'batch_size': 2048,
        'process': 'decode|resize(256)|central_crop(224)|value_range(-1,1)|keep("image","labels")',
        'cache': 'loaded',
        'prefetch': 'autotune',
    },
})
```

### Configuration Best Practices

| Setting | Training | Evaluation | Rationale |
|---------|----------|------------|-----------|
| `cache` | `None` or `'loaded'` | `'batched'` | Training data too large; evaluation reuses batches |
| `shuffle_buffer` | 50,000+ | N/A | Large buffer for randomization |
| `prefetch` | `'autotune'` | `2` or `'autotune'` | Overlap data loading with computation |
| `process` | Augmentation ops | Deterministic ops | Training needs randomness; eval needs reproducibility |
| `batch_size` | Larger | Smaller or same | Training benefits from large batches; eval memory-limited |

Sources: [vmoe/data/input_pipeline.py:31, 55-68]()

## Integration with Training Loop

The data pipeline integrates with the training loop through the iterator pattern:

```mermaid
graph LR
    Config["Configuration"]
    GetDatasets["get_datasets(config)"]
    Datasets["Dict[str, DatasetIterator]"]
    
    TrainLoop["Training Loop"]
    EvalLoop["Evaluation Loop"]
    
    Config --> GetDatasets
    GetDatasets --> Datasets
    
    Datasets -->|"datasets['train']"| TrainLoop
    Datasets -->|"datasets['validation']"| EvalLoop
    
    TrainLoop -->|"for batch in train_iter"| TrainStep["train_step(batch)"]
    EvalLoop -->|"for batch in eval_iter"| EvalStep["eval_step(batch)"]
    
    TrainStep -->|"filter by VALID_KEY<br/>(always True)"| Compute["Compute loss<br/>Update params"]
    EvalStep -->|"filter by VALID_KEY<br/>(True for real data)"| Metrics["Accumulate metrics"]
```

The training loop consumes the training iterator indefinitely (due to `.repeat()`), while evaluation loops consume each evaluation iterator exactly once per evaluation period.

Sources: [vmoe/data/input_pipeline.py:41-52](), referenced by trainer.py

---

# Page: Training Enhancements

# Training Enhancements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/train/trainer.py](vmoe/train/trainer.py)
- [vmoe/train/trainer_test.py](vmoe/train/trainer_test.py)

</details>



## Purpose and Scope

This document covers optional training enhancements in VMoE that improve model performance and training efficiency. These enhancements wrap the base training step to add data augmentation, adversarial robustness, or enable larger effective batch sizes. For information about the core training loop and orchestration, see [Training Loop and Orchestration](#4.1). For data preprocessing operations, see [Data Pipeline](#4.2).

The three main training enhancements are:
- **Mixup Augmentation**: Mixes training examples to improve generalization
- **Adversarial Training**: Uses PGD attacks to improve robustness
- **Gradient Accumulation (Microsteps)**: Splits batches to enable larger effective batch sizes

## Enhancement Architecture

Training enhancements are implemented as function wrappers that transform the base `train_step` function. They are composed together during training orchestration, allowing flexible combinations of enhancements.

### Enhancement Composition Flow

```mermaid
graph TB
    BaseTrainStep["train_step<br/>(base function)"]
    MicrostepWrapper["accumulate_gradients_and_metrics<br/>(optional wrapping)"]
    AdversarialWrapper["wrap_train_step_with_adversarial_attack<br/>(optional wrapping)"]
    MixupWrapper["wrap_train_step_with_mixup<br/>(optional wrapping)"]
    CompiledStep["train_step_pjit<br/>(compiled with pjit)"]
    TrainingLoop["Training Loop<br/>(train_and_evaluate)"]
    
    BaseTrainStep -->|"microsteps config"| MicrostepWrapper
    MicrostepWrapper -->|"adversarial config"| AdversarialWrapper
    AdversarialWrapper -->|"mixup config"| MixupWrapper
    MixupWrapper --> CompiledStep
    CompiledStep --> TrainingLoop
    
    Config["Configuration<br/>config.microsteps<br/>config.adversarial<br/>config.mixup"]
    Config -.->|"controls wrapping"| MicrostepWrapper
    Config -.->|"controls wrapping"| AdversarialWrapper
    Config -.->|"controls wrapping"| MixupWrapper
```

**Sources:** [vmoe/train/trainer.py:689-841]()

### Integration in train_and_evaluate

The enhancements are applied in [vmoe/train/trainer.py:736-751]() within the `train_and_evaluate` function:

```python
# Base train step with optional microsteps
train_step_fn = functools.partial(
    train_step,
    loss_fn=train_loss_fn,
    microsteps=config.get('microsteps'),
    summarizer=summarizer)

# Optionally wrap with adversarial training
if config.get('adversarial', {}):
    train_step_fn = wrap_train_step_with_adversarial_attack(
        train_step_fn, train_loss_fn, **adversarial_config)

# Optionally wrap with mixup
if config.get('mixup', {}):
    train_step_fn = wrap_train_step_with_mixup(
        train_step_fn,
        partition_spec=jax.sharding.PartitionSpec(mesh.axis_names,),
        **mixup_config)
```

**Sources:** [vmoe/train/trainer.py:689-841]()

## Mixup Augmentation

Mixup is a data augmentation technique that creates synthetic training examples by linearly interpolating between pairs of examples and their labels. This improves model generalization and calibration.

### Core Mixup Function

The `mixup` function [vmoe/train/trainer.py:558-636]() implements the core mixing logic:

**Algorithm:**
1. Sample mixing weights from a Dirichlet distribution
2. Sort weights in descending order (preserves original examples)
3. Mix each example with rolled versions of the batch
4. Apply same mixing weights to all arrays in the input tree

**Key parameters:**
- `concentration`: Dirichlet concentration parameter (controls mixing strength)
- `shape`: Determines mixing granularity (batch, device, or example level)
- `roll_axis`: Axis along which examples are rolled for mixing
- `partition_spec`: Sharding specification for distributed execution

```mermaid
graph LR
    subgraph "Mixup Process"
        Input["Input Batch<br/>(images, labels)"]
        SampleWeights["Sample Dirichlet Weights<br/>alpha ~ Dir(concentration)"]
        SortWeights["Sort Weights<br/>alpha = -sort(-alpha)"]
        RollBatch["Roll Batch<br/>roll(batch, -i, axis)"]
        WeightedSum["Weighted Sum<br/>Σ alpha[i] * roll(batch, i)"]
        Output["Mixed Batch<br/>(mixed images, mixed labels)"]
    end
    
    Input --> SampleWeights
    SampleWeights --> SortWeights
    SortWeights --> RollBatch
    SortWeights --> WeightedSum
    RollBatch --> WeightedSum
    WeightedSum --> Output
```

**Sources:** [vmoe/train/trainer.py:558-636]()

### Mixup Granularity Levels

The `wrap_train_step_with_mixup` function [vmoe/train/trainer.py:891-970]() supports three granularity levels:

| Granularity | Shape | PartitionSpec | Description |
|-------------|-------|---------------|-------------|
| `'batch'` | `(1, 1, size)` | `PartitionSpec()` | Single set of weights for entire batch |
| `'device'` | `(num_devices, 1, size)` | `PartitionSpec()` | Independent weights per device (recommended) |
| `'example'` | `(num_devices, per_device, size)` | User-provided | Independent weights per example |

**Implementation details:**
- Batch is reshaped to `(jax.device_count(), -1, ...)` for device-level mixing
- Mixing uses `jnp.roll` on axis 1 to avoid cross-device communication
- PRNGKey named `'mixup'` must be in `TrainState.rngs`
- The mixup RNG is split and updated after each step

```mermaid
graph TB
    subgraph "Mixup Wrapper Flow"
        WrapperEntry["wrapped_train_step_fn entry"]
        ExtractRNG["Extract 'mixup' RNG<br/>from state.rngs"]
        ReshapeInputs["Reshape to<br/>(num_devices, batch_per_device, ...)"]
        ApplyMixup["Apply mixup function<br/>with appropriate shape"]
        ReshapeBack["Reshape to<br/>(total_batch, ...)"]
        CallBaseStep["Call base train_step_fn<br/>with mixed inputs"]
        UpdateRNG["Update 'mixup' RNG<br/>in returned state"]
        WrapperReturn["Return new state, metrics"]
    end
    
    WrapperEntry --> ExtractRNG
    ExtractRNG --> ReshapeInputs
    ReshapeInputs --> ApplyMixup
    ApplyMixup --> ReshapeBack
    ReshapeBack --> CallBaseStep
    CallBaseStep --> UpdateRNG
    UpdateRNG --> WrapperReturn
```

**Sources:** [vmoe/train/trainer.py:891-970]()

### Configuration Example

```python
config.mixup = ml_collections.ConfigDict({
    'concentration': 0.2,      # Dirichlet concentration
    'granularity': 'device',   # Mixing granularity
    'size': 2,                 # Number of examples to mix
})
config.extra_rng_keys = ('mixup',)  # Required RNG key
```

**Sources:** [vmoe/train/trainer.py:745-751](), [vmoe/train/trainer_test.py:505-548]()

## Adversarial Training

Adversarial training uses Projected Gradient Descent (PGD) attacks to generate adversarial examples during training, improving model robustness to input perturbations.

### PGD Attack Integration

The `wrap_train_step_with_adversarial_attack` function [vmoe/train/trainer.py:843-888]() implements adversarial training:

**Algorithm:**
1. Generate adversarial examples using PGD attack on current model
2. Optionally attack the auxiliary MoE loss in addition to main loss
3. Update model parameters using adversarial examples

**Key parameters:**
- `max_epsilon`: Maximum L∞ perturbation per pixel
- `num_updates`: Number of PGD iterations
- `attack_auxiliary_loss`: Whether to include MoE auxiliary loss in attack objective

```mermaid
graph TB
    subgraph "Adversarial Training Wrapper"
        Entry["wrapped_train_step_fn entry"]
        DefineApplyFn["Define apply_fn<br/>using state.params"]
        DefineLossFn["Define loss_fn<br/>(main + optional aux loss)"]
        PGDAttack["stateless_attack_pgd<br/>(generate adversarial examples)"]
        UpdateRNGs["Update state.rngs<br/>(consumed by attack)"]
        CallBaseStep["Call base train_step_fn<br/>(with adversarial inputs)"]
        Return["Return new state, metrics"]
    end
    
    Entry --> DefineApplyFn
    DefineApplyFn --> DefineLossFn
    DefineLossFn --> PGDAttack
    PGDAttack --> UpdateRNGs
    UpdateRNGs --> CallBaseStep
    CallBaseStep --> Return
    
    AttackModule["vmoe.projects.adversarial_attacks<br/>stateless_attack_pgd"]
    PGDAttack -.->|"uses"| AttackModule
```

**Sources:** [vmoe/train/trainer.py:843-888]()

### Loss Function for Attack

The attack loss [vmoe/train/trainer.py:866-870]() can include both main and auxiliary losses:

```python
def loss_with_auxiliary_attack_fn(logits, labels, metrics):
    loss = loss_fn(logits, labels)
    if attack_auxiliary_loss:
        loss = loss + jnp.mean(metrics['auxiliary_loss'])
    return loss
```

This allows attacking the MoE routing decisions in addition to the main classification objective.

**Sources:** [vmoe/train/trainer.py:866-870]()

### Configuration Example

```python
config.adversarial = ml_collections.ConfigDict({
    'max_epsilon': 0.03,              # L∞ perturbation bound
    'num_updates': 10,                # PGD iterations
    'attack_auxiliary_loss': False,   # Attack MoE aux loss
})
```

**Sources:** [vmoe/train/trainer.py:741-744](), [vmoe/train/trainer_test.py:653-711]()

## Gradient Accumulation (Microsteps)

Gradient accumulation splits each training batch into smaller microsteps, accumulating gradients across them. This enables training with larger effective batch sizes than fit in device memory.

### Microstep Implementation

The `accumulate_gradients_and_metrics` function [vmoe/train/trainer.py:76-131]() wraps a gradient computation function to use microsteps:

**Algorithm:**
1. Reshape inputs to `(batch_per_device, microsteps, ...)`
2. Apply sharding constraint to ensure proper device placement
3. Compute gradients on first microstep
4. Use `jax.lax.fori_loop` to accumulate gradients from remaining microsteps
5. Average accumulated gradients and metrics by number of microsteps

```mermaid
graph TB
    subgraph "Gradient Accumulation Flow"
        Entry["new_grad_and_metrics_fn entry"]
        ComputeBatchSize["Compute batch_size_per_device<br/>= batch_size / device_count"]
        ReshapeInputs["Reshape inputs to<br/>(batch_per_device, microsteps, ...)"]
        ApplySharding["Apply sharding constraint<br/>PartitionSpec(('expert', 'replica'))"]
        FirstStep["Compute grads on microstep 0<br/>(base case)"]
        AccumLoop["jax.lax.fori_loop<br/>(accumulate remaining microsteps)"]
        Average["Average grads and metrics<br/>by microsteps count"]
        Return["Return averaged grads, metrics"]
    end
    
    Entry --> ComputeBatchSize
    ComputeBatchSize --> ReshapeInputs
    ReshapeInputs --> ApplySharding
    ApplySharding --> FirstStep
    FirstStep --> AccumLoop
    AccumLoop --> Average
    Average --> Return
    
    subgraph "Accumulation Loop Body"
        ExtractMicrostep["dynamic_index_in_dim<br/>(extract microstep i)"]
        ComputeGrads["grad_and_metrics_fn<br/>(compute for microstep)"]
        SumGrads["Sum with accumulated<br/>grads and metrics"]
    end
    
    AccumLoop -.->|"body"| ExtractMicrostep
    ExtractMicrostep --> ComputeGrads
    ComputeGrads --> SumGrads
```

**Sources:** [vmoe/train/trainer.py:76-131]()

### Memory and Computation Trade-offs

| Microsteps | Effective Batch Size | Memory per Device | Gradient Accuracy |
|------------|---------------------|-------------------|-------------------|
| 1 (no accumulation) | `batch_size` | High | Exact |
| 2 | `batch_size` | ~50% of base | Exact |
| 4 | `batch_size` | ~25% of base | Exact |
| 8+ | `batch_size` | Very low | Exact |

**Key constraints:**
- `batch_size_per_device` must be divisible by `microsteps`
- Each microstep uses a fresh PRNGKey (for dropout, etc.)
- Gradients are mathematically identical to non-accumulated version
- Slight overhead from `fori_loop` and reshape operations

**Sources:** [vmoe/train/trainer.py:76-131](), [vmoe/train/trainer_test.py:606-651]()

### Integration with train_step

Microsteps are integrated directly in the `train_step` function [vmoe/train/trainer.py:650-686]():

```python
def train_step(
    state: TrainState,
    images: Array,
    labels: Array,
    loss_fn: Callable[[Array, Array], Array],
    microsteps: Optional[int] = None,
    summarizer: Optional[TreeSummarizer] = None,
) -> Tuple[TrainState, Mapping[str, Any]]:
    # ... gradient computation function ...
    
    compute_grads_and_metrics = accumulate_gradients_and_metrics(
        compute_grads_and_metrics, microsteps)
    
    grads, (next_rngs, metrics) = compute_grads_and_metrics(
        state.params, images, labels, state.rngs)
    # ... apply gradients ...
```

**Sources:** [vmoe/train/trainer.py:650-686]()

### Configuration Example

```python
config.microsteps = 4  # Split each batch into 4 microsteps
```

**Sources:** [vmoe/train/trainer.py:736-740]()

## Enhancement Interactions

When multiple enhancements are enabled, they interact in specific ways:

### Composition Order

The composition order in [vmoe/train/trainer.py:736-751]() is:
1. **Microsteps** (innermost): Applied to gradient computation
2. **Adversarial**: Modifies inputs before gradient computation
3. **Mixup** (outermost): Modifies inputs before adversarial attack

This order ensures:
- Mixup creates synthetic examples first
- Adversarial perturbations are computed on mixed examples
- Microsteps reduce memory for the full pipeline

```mermaid
graph LR
    subgraph "Call Stack (innermost to outermost)"
        InnerGrad["compute_grads_and_metrics<br/>(with microsteps)"]
        BaseStep["train_step<br/>(base function)"]
        AdvWrapper["adversarial wrapper<br/>(if enabled)"]
        MixupWrapper["mixup wrapper<br/>(if enabled)"]
    end
    
    TrainLoop["Training Loop"] --> MixupWrapper
    MixupWrapper -->|"mixed inputs"| AdvWrapper
    AdvWrapper -->|"adversarial inputs"| BaseStep
    BaseStep -->|"uses"| InnerGrad
    
    InnerGrad -->|"gradients"| BaseStep
    BaseStep -->|"state, metrics"| AdvWrapper
    AdvWrapper -->|"state, metrics"| MixupWrapper
    MixupWrapper -->|"state, metrics"| TrainLoop
```

**Sources:** [vmoe/train/trainer.py:736-751]()

### RNG Management

Each enhancement manages PRNGKeys differently:

| Enhancement | RNG Requirements | RNG Update |
|-------------|------------------|------------|
| Microsteps | Uses existing model RNGs | Split for each microstep |
| Adversarial | Uses `state.rngs` | Consumed by PGD attack |
| Mixup | Requires `'mixup'` key in `state.rngs` | Split and replaced each step |

**Important:** When using mixup, `'mixup'` must be added to `extra_rng_keys` configuration.

**Sources:** [vmoe/train/trainer.py:558-636](), [vmoe/train/trainer.py:843-888](), [vmoe/train/trainer.py:891-970]()

## Performance Considerations

### Mixup Performance

- **Device granularity** (recommended): Minimal communication overhead, uses `jnp.roll` on device-local axis
- **Example granularity**: Inefficient due to JAX limitations with `jax.random.gamma` and pjit sharding (see warning in [vmoe/train/trainer.py:923-926]())
- **Batch granularity**: Cheapest but least effective mixing

**Sources:** [vmoe/train/trainer.py:891-970]()

### Adversarial Training Overhead

- Each training step performs `num_updates` forward passes for PGD attack
- Total forward passes per step: `1 + num_updates`
- Typical overhead: 10-20x slower training for `num_updates=10`
- Attack is computed on current (not updated) model parameters

**Sources:** [vmoe/train/trainer.py:843-888]()

### Microstep Efficiency

- Memory savings scale linearly with `microsteps`
- Computational overhead from `fori_loop` is minimal (<5%)
- Best used when memory-constrained or when batch size needs to exceed device capacity
- No approximation: gradients are mathematically identical to standard training

**Sources:** [vmoe/train/trainer.py:76-131]()

## Testing

The training enhancements have comprehensive test coverage:

| Test Class | Coverage |
|------------|----------|
| `MixupTest` | Core mixup function with various granularities |
| `WrapTrainStepWithMixupTest` | Wrapper integration and RNG handling |
| `WrapTrainStepWithAdversarialAttackTest` | Adversarial attack integration |
| `TrainStepTest` | Microsteps correctness |
| `TrainAndEvaluateTest` | End-to-end integration |

**Sources:** [vmoe/train/trainer_test.py:279-336](), [vmoe/train/trainer_test.py:713-759](), [vmoe/train/trainer_test.py:653-711](), [vmoe/train/trainer_test.py:606-651](), [vmoe/train/trainer_test.py:457-604]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)

</details>



## Purpose and Scope

This document covers the distributed computing infrastructure in VMoE, which enables efficient multi-device execution of Mixture of Experts models. The system handles device mesh management, array sharding, and SPMD (Single Program Multiple Data) parallel execution patterns.

**Scope**:
- Hardware and logical mesh creation for TPUs, GPUs, and CPUs
- Partition specifications and axis resource mapping
- SPMD execution with `pjit` and sharding constraints
- MoE-specific all-to-all communication patterns

**Related Pages**:
- For MoE layer implementation details, see [MoE Layers and Routing](#3.2)
- For checkpoint management with sharded arrays, see [Sharded Checkpoints](#6.1)
- For training loop integration, see [Training Loop and Orchestration](#4.1)

## Overview

VMoE's distributed computing system transforms a collection of physical devices into a logical computation mesh optimized for Mixture of Experts models. The system operates in three layers:

**Physical Hardware Layer**: Detects and organizes available devices (TPUs, GPUs, CPUs) into platform-specific hardware meshes.

**Logical Mesh Layer**: Maps hardware devices to logical axes named `'expert'` and `'replica'`, abstracting physical topology.

**Execution Layer**: Implements SPMD patterns where the same program runs on multiple devices with different data and parameters, using JAX's `pjit` for compilation and sharding constraints for data distribution.

The system supports two parallelism strategies:
- **Model Parallelism** (expert axis): Experts distributed across devices
- **Data Parallelism** (replica axis): Model replicas process different data batches

### Key Design Principles

1. **Platform Adaptation**: Different mesh topologies for TPUs (4D) vs GPUs/CPUs (2D)
2. **Expert Partitioning**: Experts divided across devices where `num_partitions` divides `num_experts`
3. **Contiguous Device Slicing**: Process-local devices form contiguous slices in the mesh for efficient communication
4. **Regex-Based Sharding**: Flexible PartitionSpec assignment using regular expressions

Sources: [vmoe/partitioning.py:15-63]()

---

## Mesh and Partitioning

The mesh and partitioning system creates a logical view of physical devices optimized for MoE computation. This involves three stages: hardware mesh construction, logical mesh creation, and partition specification assignment.

### Hardware Mesh Construction

Hardware meshes organize physical devices according to platform-specific topologies:

```mermaid
graph TB
    subgraph "Device Detection"
        Devices["jax.devices()"]
        Platform{"Platform Detection"}
    end
    
    subgraph "TPU Hardware Mesh"
        TPUCoords["Device Coordinates<br/>(core_on_chip, x, y, z)"]
        TPUMesh["4D numpy array<br/>shape: (nc, nx, ny, nz)"]
        TPUFunc["get_hardware_mesh_tpu()"]
    end
    
    subgraph "GPU/CPU Hardware Mesh"
        OtherCoords["Device Coordinates<br/>(device_on_process, process)"]
        OtherMesh["2D numpy array<br/>shape: (nd, nh)"]
        OtherFunc["get_hardware_mesh_other()"]
    end
    
    Devices --> Platform
    Platform -->|"platform == 'tpu'"| TPUFunc
    Platform -->|"platform != 'tpu'"| OtherFunc
    
    TPUFunc --> TPUCoords
    TPUCoords --> TPUMesh
    
    OtherFunc --> OtherCoords
    OtherCoords --> OtherMesh
```

**TPU Hardware Mesh** (4D):
- Dimensions: `(core_on_chip, x, y, z)` representing TPU topology
- Created by `get_hardware_mesh_tpu()` which maps device coordinates to a 4D array
- Device coordinates extracted via `get_device_coords_tpu()` using `device.core_on_chip` and `device.coords` attributes

**GPU/CPU Hardware Mesh** (2D):
- Dimensions: `(device_on_process, process)` representing multi-process setup
- Created by `get_hardware_mesh_other()` which maps device IDs and process indices
- Device coordinates extracted via `get_device_coords_other()` using `device.id` and `device.process_index`

| Function | Platform | Output Shape | Key Attributes Used |
|----------|----------|--------------|---------------------|
| `get_hardware_mesh_tpu()` | TPU | `(nc, nx, ny, nz)` | `device.core_on_chip`, `device.coords` |
| `get_hardware_mesh_other()` | GPU/CPU | `(nd, nh)` | `device.id`, `device.process_index` |
| `get_device_coords_tpu()` | TPU | `(core_on_chip, x, y, z)` | Device attributes |
| `get_device_coords_other()` | GPU/CPU | `(device_on_process, process)` | Device ID and process |

Sources: [vmoe/partitioning.py:184-230]()

### Logical Mesh Creation

The logical mesh transforms hardware topology into axes named `'expert'` and `'replica'`:

```mermaid
graph TB
    subgraph "Input"
        NumPart["num_partitions<br/>(expert parallelism)"]
        HWMesh["Hardware Mesh<br/>numpy array"]
    end
    
    subgraph "Partitioning Logic"
        AutoMesh["get_auto_logical_mesh()"]
        TPULogic["get_auto_logical_mesh_tpu()<br/>Heuristic for TPUs"]
        OtherLogic["get_auto_logical_mesh_other()<br/>Heuristic for GPU/CPU"]
    end
    
    subgraph "Mesh Construction"
        CalcReplicas["Calculate replicas<br/>per dimension"]
        Reshape["Reshape and transpose<br/>hardware mesh"]
        LogicalMesh["get_logical_mesh()<br/>Create Mesh object"]
    end
    
    subgraph "Output"
        Mesh["jax.sharding.Mesh<br/>axis_names=('expert', 'replica')<br/>devices: (num_partitions, num_replicas)"]
    end
    
    NumPart --> AutoMesh
    HWMesh --> AutoMesh
    
    AutoMesh -->|TPU| TPULogic
    AutoMesh -->|Other| OtherLogic
    
    TPULogic --> CalcReplicas
    OtherLogic --> CalcReplicas
    
    CalcReplicas --> Reshape
    Reshape --> LogicalMesh
    LogicalMesh --> Mesh
```

**Automatic Mesh Selection** via `get_auto_logical_mesh()`:
- Takes `num_partitions` (number of expert partitions) and optional `devices` list
- Selects platform-specific heuristic based on `devices[0].platform`
- Returns `Mesh` with shape `(num_partitions, num_replicas)`

**TPU-Specific Heuristics** in `get_auto_logical_mesh_tpu()`:
- For TPUv2/v3 (single core per chip): prioritize x-axis, then y-axis, then core-axis
- For TPUv4 (multiple cores per chip): prioritize z-axis, then y, then x, then core
- These heuristics optimize for average performance across ViT-{B,L,H} + Experts

**GPU/CPU Heuristics** in `get_auto_logical_mesh_other()`:
- Maximizes partitions within single process to minimize cross-process communication
- Factors `num_partitions` into divisors of hardware mesh shape `(nd, nh)`

**Contiguous Device Slicing**:
- `get_logical_mesh()` calls `get_logical_mesh_tile_by_process()` if processes don't have contiguous device slices
- Ensures all devices in a process form a contiguous slice for efficient local operations
- Checked by `processes_have_contiguous_device_slices()`

Sources: [vmoe/partitioning.py:117-181](), [vmoe/partitioning.py:233-306]()

### Partition Specifications

Partition specifications (`PartitionSpec`) define how array axes map to mesh axes:

```mermaid
graph LR
    subgraph "Input"
        PyTree["PyTree (TrainState, dict, etc.)"]
        Regexes["axis_resources_regexes<br/>List of (regex, spec) tuples"]
    end
    
    subgraph "Processing"
        Flatten["Flatten PyTree<br/>to dict with '/' keys"]
        Match["Match regex patterns<br/>to parameter names"]
        CreateSpec["Create PartitionSpec<br/>for each parameter"]
    end
    
    subgraph "Output"
        SpecTree["PyTree of PartitionSpec<br/>matching input structure"]
    end
    
    PyTree --> Flatten
    Regexes --> Match
    Flatten --> Match
    Match --> CreateSpec
    CreateSpec --> SpecTree
    
    style Flatten fill:#f9f9f9
    style Match fill:#f9f9f9
    style CreateSpec fill:#f9f9f9
```

**Function**: `tree_axis_resources_from_regexes(tree, axis_resources_regexes)`

Creates a PyTree with `PartitionSpec` leaves by matching parameter names against regex patterns.

**Example Usage**:
```python
tree = {
  'dense': {'kernel': np.zeros((5, 10))},
  'moe': {
    'kernel': np.zeros((32, 10, 10)),  # Expert dimension = 32
    'router': np.zeros((10, 32)),
  },
}
axis_resources_regexes = [
  ('.*/moe/kernel', ('expert',)),  # Shard first axis across experts
]
resources = tree_axis_resources_from_regexes(
  tree=tree, axis_resources_regexes=axis_resources_regexes)
# Result:
# {
#   'dense': {'kernel': PartitionSpec()},
#   'moe': {
#     'kernel': PartitionSpec(('expert',)),
#     'router': PartitionSpec(),
#   },
# }
```

**Implementation Details**:
- Flattens PyTree using `flax.traverse_util.flatten_dict()` with `sep='/'`
- Compiles regex patterns and converts unparsed specs to `PartitionSpec` objects
- Searches each flattened key against all patterns, returning first match
- Unmatched parameters get `PartitionSpec()` (replicated across all devices)
- Skips arrays with single element (`np.prod(value.shape) <= 1`)

| Parameter Pattern | PartitionSpec | Meaning |
|-------------------|---------------|---------|
| `.*/moe/.*/kernel` | `PartitionSpec('expert')` | First axis sharded across expert axis |
| `.*/moe/.*/bias` | `PartitionSpec()` | Replicated across all devices |
| `.*/encoder/.*` | `PartitionSpec('replica')` | First axis sharded across replica axis |
| `.*/dense_.*` | `PartitionSpec(None, 'expert')` | Second axis sharded across expert axis |

Sources: [vmoe/partitioning.py:359-421]()

### Sharding Constraints

The `with_sharding_constraint()` function provides explicit sharding hints during compilation:

**Function Signature**:
```python
def with_sharding_constraint(x: PyTree, partition_spec: PartitionSpec)
```

**Behavior**:
- If no mesh is active (`pxla.thread_resources.env.physical_mesh.empty`), returns input unchanged
- Otherwise, wraps `lax.with_sharding_constraint()` to enforce the specified sharding
- Used throughout MoE layers to ensure data is sharded correctly before and after operations

**Common Usage Pattern**:
```python
# Before dispatch to experts
data = with_sharding_constraint(data, PartitionSpec(('expert', 'replica')))
# After receive from experts  
data = with_sharding_constraint(data, PartitionSpec(('expert', 'replica')))
```

Sources: [vmoe/partitioning.py:424-429](), [vmoe/moe.py:46]()

### Mesh Logging and Debugging

The `log_logical_mesh()` function provides detailed mesh information:

**Output Format**:
- Logs axis names and shape
- Displays device coordinates in a formatted grid
- Shows process index for each device
- Example output for 2x4 mesh:
```
Logical device mesh has axis_names = ('expert', 'replica')
Logical device mesh has shape = (2, 4)
Logical device mesh:
+--------------------------------+
| (0, 0, 0, 0)[0] (0, 1, 0, 0)[0] (0, 0, 1, 0)[0] (0, 1, 1, 0)[0] |
| (0, 0, 0, 1)[1] (0, 1, 0, 1)[1] (0, 0, 1, 1)[1] (0, 1, 1, 1)[1] |
+--------------------------------+
```

Sources: [vmoe/partitioning.py:318-356]()

---

## SPMD Execution Patterns

SPMD (Single Program Multiple Data) execution patterns enable efficient parallel computation where the same program runs on multiple devices with different data and parameters. VMoE uses JAX's `pjit` for compilation and implements custom communication primitives for MoE layers.

### Core SPMD Transform: sparse_moe_spmd

The `sparse_moe_spmd()` function is a Flax lift transformation that wraps a target module to execute in SPMD fashion across experts:

```mermaid
graph TB
    subgraph "Input"
        Target["Target Module<br/>(e.g., MlpBlock)"]
        VarAxes["variable_axes<br/>{'params': 0}"]
        SplitRngs["split_rngs<br/>{'params': True/False}"]
    end
    
    subgraph "Transformation"
        Wrapper["sparse_moe_spmd()<br/>lift_transform wrapper"]
        Dispatch["dispatcher.dispatch()<br/>Prepare inputs"]
        Vmap["flax.core.lift.vmap()<br/>Apply across experts"]
        Combine["dispatcher.combine()<br/>Combine outputs"]
    end
    
    subgraph "Execution"
        ExpertFn["Expert function<br/>on (E, G*C, ...) data"]
        Params["Expert parameters<br/>sharded on axis 0"]
    end
    
    subgraph "Output"
        TransformedTarget["Transformed Module<br/>Callable with dispatcher arg"]
    end
    
    Target --> Wrapper
    VarAxes --> Wrapper
    SplitRngs --> Wrapper
    
    Wrapper --> Dispatch
    Dispatch --> Vmap
    Vmap --> ExpertFn
    ExpertFn --> Params
    Vmap --> Combine
    Combine --> TransformedTarget
```

**Function Signature**:
```python
def sparse_moe_spmd(
    target: flax.linen.transforms.Target,
    variable_axes: Mapping[flax.core.lift.CollectionFilter, flax.core.lift.InOutAxis],
    split_rngs: Mapping[flax.core.lift.PRNGSequenceFilter, bool],
    has_aux: bool = False,
    methods=None
) -> TransformedTarget
```

**Parameters**:
- `target`: Flax module class to "expertify" (e.g., `MlpBlock`)
- `variable_axes`: Maps variable collections to vmap axis. Typically `{'params': 0}` means parameters are stacked along axis 0
- `split_rngs`: Controls whether PRNGKeys are split per expert. `{'params': True}` gives each expert unique initialization
- `has_aux`: Set to `True` if target returns auxiliary outputs (e.g., metrics) that shouldn't be combined
- `methods`: Methods to wrap (defaults to `__call__`)

**Execution Flow**:
1. Dispatcher prepares inputs: `(G, S, ...) -> (E, G*C, ...)`
2. `vmap` applies expert function with different parameters and inputs per expert
3. Dispatcher combines outputs: `(E, G*C, ...) -> (G, S, ...)`

**Usage Example** (from tests):
```python
# Define expert module
class DummyExpert(nn.Module):
  @nn.compact
  def __call__(self, x):
    p = self.param('p', nn.initializers.normal(), ())
    return x + p

# Wrap with sparse_moe_spmd
moe_layer = sparse_moe_spmd(
    DummyExpert,
    variable_axes={'params': 0},
    split_rngs={'params': True}
)()

# Call with dispatcher
output = moe_layer.apply(variables, dispatcher, input_data)
```

Sources: [vmoe/moe.py:388-448]()

### SPMD with Named Axes: sparse_moe_spmd_with_axes

Extension of `sparse_moe_spmd()` that integrates with Flax's logical axis naming system:

**Function Signature**:
```python
def sparse_moe_spmd_with_axes(
    target: flax.linen.transforms.Target,
    variable_axes: Mapping[flax.core.lift.CollectionFilter, flax.core.lift.InOutAxis],
    split_rngs: Mapping[flax.core.lift.PRNGSequenceFilter, bool],
    partitioning_axis_names: Mapping[str, str],
    has_aux: bool = False,
    methods=None
) -> TransformedTarget
```

**Additional Parameter**:
- `partitioning_axis_names`: Maps collection names to logical axis names. E.g., `{'params': 'expert'}` means parameters are associated with the 'expert' logical axis

**Integration with Flax Partitioning**:
- Automatically creates `{collection}_axes` metadata for each collection in `partitioning_axis_names`
- Uses `_add_axis_to_metadata()` to annotate parameters with logical axis names
- Enables use of `nn.partitioning.logical_to_mesh_axes()` and `nn.partitioning.axis_rules`

**Usage Pattern**:
```python
# Expert with explicit axis annotation
class DummyExpertWithAxes(nn.Module):
  @nn.compact
  def __call__(self, x):
    p = nn.partitioning.param_with_axes(
        'p', nn.initializers.normal(), (1,), axes=('dim',))
    return x + p

# Wrap with named axes
moe_layer = sparse_moe_spmd_with_axes(
    DummyExpertWithAxes,
    variable_axes={'params': 0},
    split_rngs={'params': True},
    partitioning_axis_names={'params': 'expert'}
)(name='moe')

# Define axis rules for pjit
axis_rules = [('expert', 'Y'), ('dim', None)]
with nn.partitioning.axis_rules(axis_rules):
    output = pjit.pjit(...)(variables, x, w)
```

Sources: [vmoe/moe.py:451-474]()

### All-to-All Communication: _dispatch and _receive

MoE layers require all-to-all communication to redistribute data between the data-parallel and expert-parallel layouts:

```mermaid
graph TB
    subgraph "Before Dispatch (Data-Parallel Layout)"
        BeforeData["Data shape: (G, E, C, ...)<br/>Sharded on G axis<br/>(groups distributed across devices)"]
    end
    
    subgraph "_dispatch() Operation"
        DispatchConstraint1["with_sharding_constraint<br/>partition_spec"]
        ReshapeDispatch["Reshape and transpose<br/>to enable all-to-all"]
        DispatchConstraint2["with_sharding_constraint<br/>partition_spec"]
    end
    
    subgraph "After Dispatch (Expert-Parallel Layout)"
        AfterDispatch["Data shape: (E, G*C, ...)<br/>Sharded on E axis<br/>(experts distributed across devices)"]
    end
    
    subgraph "Expert Processing"
        ExpertCompute["Apply expert functions<br/>Each device processes its experts"]
    end
    
    subgraph "_receive() Operation"
        ReceiveConstraint1["with_sharding_constraint<br/>partition_spec"]
        ReshapeReceive["Reshape and transpose<br/>to enable all-to-all"]
        ReceiveConstraint2["with_sharding_constraint<br/>partition_spec"]
    end
    
    subgraph "After Receive (Data-Parallel Layout)"
        AfterReceive["Data shape: (G, E, C, ...)<br/>Sharded on G axis"]
    end
    
    BeforeData --> DispatchConstraint1
    DispatchConstraint1 --> ReshapeDispatch
    ReshapeDispatch --> DispatchConstraint2
    DispatchConstraint2 --> AfterDispatch
    
    AfterDispatch --> ExpertCompute
    ExpertCompute --> ReceiveConstraint1
    
    ReceiveConstraint1 --> ReshapeReceive
    ReshapeReceive --> ReceiveConstraint2
    ReceiveConstraint2 --> AfterReceive
```

**_dispatch() Function**:

Transforms data from group-parallel to expert-parallel layout:

```python
def _dispatch(data: Array, partition_spec: Optional[PartitionSpec]) -> Array:
  """Dispatches data to experts using all_to_all.
  
  Args:
    data: (G, E, C, ...) array in group-parallel layout
    partition_spec: Optional sharding constraint
    
  Returns:
    (E, G*C, ...) array in expert-parallel layout
  """
```

**Implementation Steps**:
1. Apply initial sharding constraint to input
2. If `num_groups % num_experts == 0`: reshape to `(E, G//E, E, C, ...)` and swap axes
3. Otherwise: swap group and expert axes directly
4. Reshape to flatten group and capacity dimensions
5. Apply final sharding constraint
6. Reshape to final output shape `(E, G*C, ...)`

**_receive() Function**:

Inverse operation, transforming data from expert-parallel to group-parallel layout:

```python
def _receive(data: Array, num_groups: int, 
             partition_spec: Optional[PartitionSpec]) -> Array:
  """Receives data from experts using all_to_all.
  
  Args:
    data: (E, G*C, ...) array in expert-parallel layout
    num_groups: Number of groups (for reshaping)
    partition_spec: Optional sharding constraint
    
  Returns:
    (G, E, C, ...) array in group-parallel layout
  """
```

**Why Two Patterns?**:
- When `num_groups % num_experts == 0`: Can factor groups into `(experts, groups_per_expert)` for more efficient communication
- Otherwise: Simple transpose between group and expert axes

**Performance Considerations**:
- All-to-all communication is the main bottleneck in MoE layers
- Proper sharding constraints are critical for performance
- The reshape operations are designed to minimize data movement

Sources: [vmoe/moe.py:488-519]()

### Dispatcher Integration with SPMD

Dispatchers implement the `BaseDispatcher` interface and handle data preparation for experts:

| Dispatcher Type | Communication Pattern | Use Case |
|-----------------|----------------------|----------|
| `EinsumDispatcher` | Einsum-based dispatch/combine | Flexible routing with arbitrary weights |
| `ExpertIndicesDispatcher` | Scatter/gather with indices | Memory-efficient sparse routing |
| `DenseEinsumDispatcher` | All-to-all (capacity = group_size) | Dense MoE (all tokens to all experts) |
| `Bfloat16Dispatcher` | Wrapper converting to bfloat16 | Reduced bandwidth for dispatch/receive |

**BaseDispatcher Interface**:
```python
class BaseDispatcher(abc.ABC):
  @abc.abstractmethod
  def dispatch(self, data: Array) -> Array:
    """(G, S, ...) -> (E, G*C, ...)"""
    
  @abc.abstractmethod
  def combine(self, data: Array) -> Array:
    """(E, G*C, ...) -> (G, S, ...)"""
```

**Integration with _dispatch/_receive**:
- Dispatcher's `dispatch()` method reshapes `(G, S, ...) -> (G, E, C, ...)`
- Then `_dispatch()` performs all-to-all to get `(E, G*C, ...)`
- After expert computation, `_receive()` performs inverse all-to-all to get `(G, E, C, ...)`
- Dispatcher's `combine()` method reshapes `(G, E, C, ...) -> (G, S, ...)`

**Example: EinsumDispatcher.dispatch()**:
```python
def dispatch(self, data: Array) -> Array:
  # data shape: (G, S, ...)
  dispatch_weights = self.combine_weights > 0  # (G, S, E, C)
  data = jnp.einsum("GSEC,GS...->GEC...", dispatch_weights, data)
  # data shape: (G, E, C, ...)
  return _dispatch(data, self.partition_spec)
  # output shape: (E, G*C, ...)
```

Sources: [vmoe/moe.py:50-228]()

### Compilation with pjit

SPMD execution requires compilation with `pjit` (parallel JIT):

**Key Concepts**:
- `pjit` compiles a function with awareness of array sharding across devices
- `in_shardings`: Specifies how input arrays are sharded
- `out_shardings`: Specifies how output arrays should be sharded
- Uses `NamedSharding(mesh, partition_spec)` to combine mesh and partition specs

**Usage Pattern with Mesh**:
```python
from jax.experimental import pjit
import jax.sharding

# Create mesh
devices = np.asarray(jax.devices()[:num_devices])
devices = devices.reshape(num_experts, num_devices // num_experts)
mesh = jax.sharding.Mesh(devices, ('expert', 'replica'))

# Define sharding
data_sharding = jax.sharding.NamedSharding(
    mesh, jax.sharding.PartitionSpec(('expert', 'replica')))
param_sharding = jax.sharding.NamedSharding(
    mesh, jax.sharding.PartitionSpec(('expert',)))

# Compile with pjit
@pjit.pjit(
    in_shardings=(param_sharding, data_sharding),
    out_shardings=data_sharding
)
def apply_fn(variables, x):
  return model.apply(variables, dispatcher, x)

# Execute within mesh context
with mesh:
  output = apply_fn(variables, input_data)
```

**Mesh Context Manager**:
- `with jax.sharding.Mesh(devices, axis_names):` establishes active mesh
- All `pjit` compilations and `with_sharding_constraint` calls use this mesh
- Must be active during both compilation and execution

Sources: [vmoe/moe_test.py:497-543]()

### Testing SPMD Execution

The test suite demonstrates key SPMD patterns:

**Test: Initialize with Split RNGs**:
- Creates MoE layer with `split_rngs={'params': True}` vs `False`
- Verifies that with `split_rngs=True`, each expert gets unique random initialization
- With `split_rngs=False`, all experts share the same initialization

**Test: Apply Across Different Device Counts**:
- Tests cases where `num_devices == num_experts`, `num_devices > num_experts`, and `num_devices < num_experts`
- Verifies correct output regardless of device/expert ratio
- Demonstrates that logical mesh adapts to available hardware

**Test: Named Axes Integration**:
- Uses `sparse_moe_spmd_with_axes` with `partitioning_axis_names`
- Combines with Flax's `nn.partitioning.axis_rules` and `nn.partitioning.logical_to_mesh_axes`
- Demonstrates integration with Flax's partitioning utilities

Sources: [vmoe/moe_test.py:349-626]()

### Performance Optimization Patterns

**1. Contiguous Device Slices**:
- Ensures process-local devices form contiguous slice in mesh
- Reduces inter-process communication overhead
- Implemented via `get_logical_mesh_tile_by_process()`

**2. Platform-Specific Heuristics**:
- TPU mesh prioritizes specific axis orderings based on hardware topology
- Different strategies for TPUv2/v3 vs TPUv4
- Optimized for common ViT-{B,L,H} + Expert configurations

**3. Precision Control**:
- All dispatchers support `einsum_precision` parameter
- Can use `jax.lax.Precision.HIGHEST` for numerical stability
- `Bfloat16Dispatcher` wrapper reduces bandwidth at cost of precision

**4. Capacity Factor Tuning**:
- `compute_capacity()` function calculates expert buffer sizes
- Supports `ceil_or_round` and `multiple_of` parameters
- Making capacity multiple of 4 avoids padding on accelerators

Sources: [vmoe/partitioning.py:117-181](), [vmoe/partitioning.py:273-306](), [vmoe/moe.py:230-257]()

---

# Page: Mesh and Partitioning

# Mesh and Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/partitioned_test.py](vmoe/checkpoints/partitioned_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/partitioning_test.py](vmoe/partitioning_test.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)

</details>



## Purpose and Scope

This document covers the mesh and partitioning infrastructure in VMoE, which enables distributed execution of MoE models across multiple devices (TPUs, GPUs, or CPUs). The system provides abstractions for managing physical device layouts (hardware meshes), logical device arrangements (logical meshes), and array sharding specifications (partition specs).

For information about how these meshes are used during SPMD execution, see [SPMD Execution Patterns](#5.2). For details about how partitioned arrays are saved and loaded in checkpoints, see [Sharded Checkpoints](#6.1).

**Sources:** [vmoe/partitioning.py:15-63]()

---

## Core Concepts

The partitioning system distinguishes between two types of device arrangements:

### Hardware Mesh

A numpy array indicating how devices are **physically arranged** in hardware:
- **TPU**: 4-dimensional array with shape `(core_on_chip, x, y, z)`
- **GPU/CPU**: 2-dimensional array with shape `(device_on_process, process)`

The hardware mesh directly reflects the physical topology of the accelerator hardware.

### Logical Mesh

A JAX `Mesh` object indicating how devices are **logically arranged** into named axes. In VMoE, the logical mesh has two axes:
- **`expert`**: Axis for partitioning experts across devices (model parallelism)
- **`replica`**: Axis for replicating computation across devices (data parallelism)

The logical mesh abstracts away hardware details and provides a programming model based on named axes.

### Partition Specification

A `PartitionSpec` defines how each dimension of an array maps to logical mesh axes. For example:
- `PartitionSpec()`: Array is fully replicated across all devices
- `PartitionSpec('expert')`: First dimension is partitioned along the `expert` axis
- `PartitionSpec('expert', 'replica')`: First dimension along `expert`, second along `replica`

**Sources:** [vmoe/partitioning.py:17-24](), [vmoe/partitioning.py:75-83]()

---

## Hardware Mesh Construction

The system automatically detects the platform and constructs the appropriate hardware mesh:

```mermaid
graph TB
    Devices["jax.devices()"]
    GetHWMesh["get_hardware_mesh_*()"]
    Platform{"device.platform"}
    
    TPU["get_hardware_mesh_tpu()"]
    Other["get_hardware_mesh_other()"]
    
    TPUCoords["get_device_coords_tpu()<br/>(core_on_chip, x, y, z)"]
    OtherCoords["get_device_coords_other()<br/>(device_on_process, process)"]
    
    TPUMesh["4D Hardware Mesh<br/>(core_on_chip, x, y, z)"]
    OtherMesh["2D Hardware Mesh<br/>(device_on_process, process)"]
    
    Devices --> GetHWMesh
    GetHWMesh --> Platform
    Platform -->|"'tpu'"| TPU
    Platform -->|"other"| Other
    
    TPU --> TPUCoords
    Other --> OtherCoords
    
    TPUCoords --> TPUMesh
    OtherCoords --> OtherMesh
```

**Platform Detection and Mesh Construction**

### TPU Hardware Mesh

For TPU devices, the system extracts 4D coordinates from device attributes:

```python
# Device coordinates: (core_on_chip, x, y, z)
# Example: TPUv3 pod with 8 devices arranged in 4D space
```

The `get_hardware_mesh_tpu()` function creates a 4D numpy array where each element is a `Device` object positioned at its hardware coordinates.

**Sources:** [vmoe/partitioning.py:184-204](), [vmoe/partitioning.py:223-231]()

### CPU/GPU Hardware Mesh

For non-TPU devices, the system uses 2D coordinates:

```python
# Device coordinates: (device_on_process, process_index)
# device_on_process = device.id % jax.local_device_count()
```

The `get_hardware_mesh_other()` function creates a 2D numpy array indexed by these coordinates.

**Sources:** [vmoe/partitioning.py:191-194](), [vmoe/partitioning.py:213-221]()

---

## Automatic Logical Mesh Creation

The primary entry point for mesh creation is `get_auto_logical_mesh()`, which automatically determines the best logical mesh layout based on the number of expert partitions and available devices:

```mermaid
graph TB
    Input["get_auto_logical_mesh(num_partitions, devices)"]
    Platform{"device[0].platform"}
    
    AutoTPU["get_auto_logical_mesh_tpu(num_partitions, hardware_mesh)"]
    AutoOther["get_auto_logical_mesh_other(num_partitions, hardware_mesh)"]
    
    GetLogical["get_logical_mesh(partitions_tuple, hardware_mesh)"]
    
    CheckContiguous{"processes_have_contiguous_device_slices()"}
    
    DefaultMesh["get_logical_mesh_default()"]
    TileMesh["get_logical_mesh_tile_by_process()"]
    
    LogicalMesh["Mesh(devices, axis_names=('expert', 'replica'))"]
    
    Input --> Platform
    Platform -->|"'tpu'"| AutoTPU
    Platform -->|"other"| AutoOther
    
    AutoTPU --> GetLogical
    AutoOther --> GetLogical
    
    GetLogical --> CheckContiguous
    CheckContiguous -->|"True"| DefaultMesh
    CheckContiguous -->|"False"| TileMesh
    
    DefaultMesh --> LogicalMesh
    TileMesh --> LogicalMesh
```

**Automatic Logical Mesh Creation Flow**

### Platform-Specific Heuristics

**TPU Mesh Strategy:**

For TPUv2/v3 (where `hardware_mesh_shape[3] == 1`):
- Place experts along x-axis first, then y-axis, then core-axis
- Heuristic: `(c, x, y, z)` where `z=1`

For TPUv4 (where `hardware_mesh_shape[3] > 1`):
- Place experts along z-axis first, then y, then x, then core-axis
- Heuristic: `(c, x, y, z)` where each is minimized in order

**Sources:** [vmoe/partitioning.py:154-182]()

**GPU/CPU Mesh Strategy:**

- Place experts within single process first (along device axis)
- Then across processes if needed
- Minimizes cross-process communication

**Sources:** [vmoe/partitioning.py:136-152]()

### Contiguous Device Slicing

After creating the default logical mesh, the system checks if each process's devices form a contiguous slice in the mesh. If not, it uses `get_logical_mesh_tile_by_process()` to rearrange devices so that each process's devices are contiguous, which can improve communication efficiency.

**Sources:** [vmoe/partitioning.py:233-251](), [vmoe/partitioning.py:273-307]()

---

## Logical Mesh Transformation

The transformation from hardware mesh to logical mesh involves several steps:

```mermaid
graph TB
    HWMesh["Hardware Mesh<br/>Shape: (C, X, Y, Z) or (D, H)"]
    Partitions["Partitions Tuple<br/>(p_c, p_x, p_y, p_z) or (p_d, p_h)"]
    
    Reverse["Transpose to reverse order<br/>(Z, Y, X, C) or (H, D)"]
    
    Reshape["Reshape and split each axis<br/>(Z_P, Z_R, Y_P, Y_R, ...)"]
    
    Transpose["Transpose: partition axes first,<br/>then replica axes"]
    
    Final["Reshape to (num_partitions, num_replicas)"]
    
    LogicalMesh["Mesh(devices, axis_names=('expert', 'replica'))"]
    
    HWMesh --> Reverse
    Partitions --> Reverse
    Reverse --> Reshape
    Reshape --> Transpose
    Transpose --> Final
    Final --> LogicalMesh
```

**Hardware to Logical Mesh Transformation**

### Example: 8-Device TPUv3

Consider 8 TPU devices arranged in hardware mesh:
```
[[[[0], [4]], [[2], [6]]],
 [[[1], [5]], [[3], [7]]]]
```

With 32 experts and 8 partitions (4 experts per device), the logical mesh becomes:
```
[[0],
 [1],
 [2],
 [3],
 [4],
 [5],
 [6],
 [7]]
```

Each device handles 4 experts, with shape `(8, 1)` representing 8 expert partitions and 1 replica per partition.

**Sources:** [vmoe/partitioning.py:30-63](), [vmoe/partitioning.py:253-271]()

---

## Partition Specifications

Partition specifications define how arrays are sharded across the logical mesh:

### Creating Partition Specs

The `parse_partition_spec()` function converts various formats into `PartitionSpec` objects:

```python
# Empty/None -> fully replicated
parse_partition_spec(None)  # PartitionSpec()

# String -> single axis
parse_partition_spec('expert')  # PartitionSpec('expert')

# Tuple -> multiple axes
parse_partition_spec(('expert', 'replica'))  # PartitionSpec('expert', 'replica')

# Nested tuple -> multiple logical axes per dimension
parse_partition_spec(('expert', ('replica', 'batch')))  
# PartitionSpec('expert', ('replica', 'batch'))
```

**Sources:** [vmoe/partitioning.py:309-316]()

### Common Sharding Patterns in VMoE

| Array Type | Shape | PartitionSpec | Meaning |
|------------|-------|---------------|---------|
| Expert weights | `(num_experts, d_in, d_out)` | `PartitionSpec('expert')` | Experts sharded across expert axis |
| Router logits | `(batch, num_experts)` | `PartitionSpec('replica', 'expert')` | Batch sharded across replica, experts across expert axis |
| Dense weights | `(d_in, d_out)` | `PartitionSpec()` | Fully replicated |
| Batch activations | `(batch, seq, hidden)` | `PartitionSpec('replica')` | Batch dimension sharded |

**Sources:** [vmoe/partitioning.py:359-422]()

---

## Regex-Based Axis Resources

The `tree_axis_resources_from_regexes()` function enables pattern-based assignment of partition specs to parameters:

```mermaid
graph TB
    Tree["Parameter Tree<br/>(e.g., TrainState)"]
    Regexes["Axis Resources Regexes<br/>[(pattern, spec), ...]"]
    
    Flatten["Flatten dict with '/' separator"]
    
    Match["Match each key against regexes"]
    
    FirstMatch{"First match found?"}
    
    UseSpec["Use matched PartitionSpec"]
    UseDefault["Use PartitionSpec()"]
    
    Unflatten["Unflatten back to tree structure"]
    
    AxisResources["Axis Resources Tree<br/>(same structure, PartitionSpec leaves)"]
    
    Tree --> Flatten
    Regexes --> Match
    Flatten --> Match
    
    Match --> FirstMatch
    FirstMatch -->|"Yes"| UseSpec
    FirstMatch -->|"No"| UseDefault
    
    UseSpec --> Unflatten
    UseDefault --> Unflatten
    
    Unflatten --> AxisResources
```

**Regex-Based Axis Resources Assignment**

### Example Usage

```python
tree = {
  'dense': {'kernel': np.zeros((5, 10))},
  'moe': {
    'kernel': np.zeros((32, 10, 10)),  # 32 experts
    'router': np.zeros((10, 32)),
  },
}

axis_resources_regexes = [
  ('.*/moe/kernel', ('expert',)),  # MoE expert kernels
  ('.*/moe/router', (None, 'expert')),  # Router logits
]

resources = tree_axis_resources_from_regexes(
  tree=tree, 
  axis_resources_regexes=axis_resources_regexes
)

# Result:
# {
#   'dense': {'kernel': PartitionSpec()},
#   'moe': {
#     'kernel': PartitionSpec('expert'),
#     'router': PartitionSpec(None, 'expert'),
#   },
# }
```

### Implementation Details

The function:
1. Flattens the tree using `flax.traverse_util.flatten_dict()` with `'/'` separator
2. Compiles regex patterns and matches each key
3. Returns the **first matching** `PartitionSpec` for each key
4. Defaults to `PartitionSpec()` (replicated) for non-matches
5. Skips scalar arrays (`np.prod(value.shape) == 1`)
6. Unflattens the result to match the original tree structure

**Sources:** [vmoe/partitioning.py:359-422]()

---

## Sharding Constraints

The `with_sharding_constraint()` function provides explicit hints to JAX's compiler about desired array sharding:

```python
def with_sharding_constraint(x: PyTree, partition_spec: PartitionSpec):
  """Specifies a partition_spec for a given array to help pjit's sharding."""
  if pxla.thread_resources.env.physical_mesh.empty or partition_spec is None:
    return x
  else:
    return lax.with_sharding_constraint(x, partition_spec)
```

### When to Use Sharding Constraints

Sharding constraints are useful when:
1. JAX's automatic sharding inference produces suboptimal layouts
2. You want to ensure specific communication patterns (e.g., all-to-all)
3. You need to control where data movement occurs in the computation graph

### Conditional Application

The function checks if a mesh is active (`physical_mesh.empty`) before applying the constraint. If no mesh is active (e.g., during single-device testing), it returns the input unchanged.

**Sources:** [vmoe/partitioning.py:424-430]()

---

## Mesh Logging and Inspection

The `log_logical_mesh()` function provides detailed visualization of the logical mesh:

```python
# Example output for 2x4 mesh:
# Logical device mesh has axis_names = ('expert', 'replica')
# Logical device mesh has shape = (2, 4)
# Logical device mesh:
# +--------------------------------------------------------------+
# | (0, 0, 0, 0)[0] (1, 0, 0, 0)[1] (0, 10, 0, 0)[2] ... |
# | (0, 0, 1, 0)[0] (1, 0, 1, 0)[1] (0, 10, 1, 0)[2] ... |
# +--------------------------------------------------------------+
```

The output shows:
- **Device coordinates**: Hardware position `(core_on_chip, x, y, z)` for TPU or `(device, process)` for others
- **Process index**: `[N]` indicates which process owns each device
- **Logical layout**: Rows correspond to expert partitions, columns to replicas

**Sources:** [vmoe/partitioning.py:318-357]()

---

## Integration with Training

The mesh and partitioning system integrates with the training pipeline at multiple points:

```mermaid
graph TB
    Config["Training Configuration<br/>num_expert_partitions"]
    
    CreateMesh["get_auto_logical_mesh(num_partitions)"]
    
    MeshContext["with Mesh(...):<br/>context manager"]
    
    CreateModel["Create model in mesh context"]
    
    RegexRules["tree_axis_resources_from_regexes()"]
    
    Pjit["pjit(train_step, in_shardings, out_shardings)"]
    
    TrainLoop["Training Loop<br/>with sharded arrays"]
    
    Config --> CreateMesh
    CreateMesh --> MeshContext
    MeshContext --> CreateModel
    CreateModel --> RegexRules
    RegexRules --> Pjit
    Pjit --> TrainLoop
```

**Mesh Integration in Training Pipeline**

### Typical Usage Pattern

```python
# 1. Create logical mesh
mesh = get_auto_logical_mesh(num_partitions=config.num_expert_partitions)
log_logical_mesh(mesh)

# 2. Use mesh context for model creation and training
with mesh:
  # 3. Define axis resources using regexes
  axis_resources = tree_axis_resources_from_regexes(
    tree=params,
    axis_resources_regexes=[
      ('.*/Encoder_\d+/MlpBlock_\d+/Moe/Mlp_\d+/.*', ('expert',)),
      ('.*/Encoder_\d+/MlpBlock_\d+/Moe/Router/.*', (None, 'expert')),
    ]
  )
  
  # 4. Compile training step with pjit
  train_step_pjit = pjit.pjit(
    train_step,
    in_shardings=(axis_resources, ...),
    out_shardings=axis_resources
  )
  
  # 5. Execute training with sharded arrays
  state = train_step_pjit(state, batch)
```

**Sources:** [vmoe/partitioning.py:117-134](), [vmoe/train/periodic_actions.py:1-77]()

---

## Summary of Key Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `get_auto_logical_mesh()` | Main entry point for mesh creation | `num_partitions`, `devices` | `Mesh` |
| `get_hardware_mesh_tpu()` | Create TPU hardware mesh | `devices` | 4D numpy array |
| `get_hardware_mesh_other()` | Create CPU/GPU hardware mesh | `devices` | 2D numpy array |
| `get_logical_mesh()` | Map hardware to logical mesh | `partitions`, `hardware_mesh` | `Mesh` |
| `parse_partition_spec()` | Parse spec from various formats | `spec` (str/tuple/PartitionSpec) | `PartitionSpec` |
| `tree_axis_resources_from_regexes()` | Pattern-based sharding assignment | `tree`, `axis_resources_regexes` | Tree of `PartitionSpec` |
| `with_sharding_constraint()` | Apply sharding hint | `x`, `partition_spec` | Sharded `x` |
| `log_logical_mesh()` | Visualize mesh structure | `mesh` | Logs to console |

**Sources:** [vmoe/partitioning.py:1-430]()

---

# Page: SPMD Execution Patterns

# SPMD Execution Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This page documents the Single Program Multiple Data (SPMD) execution patterns used throughout VMoE for distributed computing. SPMD is a programming model where the same program executes on multiple devices with different data and parameters. This page covers:

- Compilation with `pjit` for parallel execution
- Sharding constraints to guide data placement
- MoE-specific all-to-all communication patterns
- Expert parallelism using `vmap`
- Common patterns in training and inference

For information about device mesh setup and partition specifications, see [Mesh and Partitioning](#5.1). For model architecture details, see [MoE Layers and Routing](#3.2).

---

## pjit Compilation

VMoE uses JAX's `pjit` (parallel JIT compilation) to compile functions that execute across multiple devices with explicit sharding specifications.

### Basic pjit Usage

The `pjit` function compiles a JAX function while specifying how inputs and outputs are sharded across devices:

```python
train_step_pjit = pjit.pjit(
    fun=train_step_fn,
    out_shardings=(
        jax.tree_util.tree_map(lambda x: x.sharding, train_state),
        None,  # metrics are replicated
    ),
    donate_argnums=(0, 1, 2),  # donate state and batch arrays
)
```

**Key Components:**

| Component | Purpose | Example |
|-----------|---------|---------|
| `fun` | Function to compile | `train_step_fn` |
| `in_shardings` | Input sharding specs (optional if inferred) | `(param_sharding, data_sharding)` |
| `out_shardings` | Output sharding specs | `(state_sharding, None)` |
| `donate_argnums` | Input buffer donation for memory efficiency | `(0, 1, 2)` |

Sources: [vmoe/train/trainer.py:753-760]()

### Two-Stage Compilation

VMoE explicitly lowers and compiles functions to measure compilation time and extract performance metrics:

```python
# Lower to IR
lowered = train_step_pjit.lower(
    train_state,
    dataset_element['image'],
    dataset_element['labels'])

# Compile to executable
compiled = lowered.compile()

# Extract performance metrics
flops_per_device, seconds_per_device = (
    utils.get_flops_and_seconds_per_device(compiled))
```

This two-stage process allows inspection of compilation artifacts and measurement of compilation overhead before execution.

Sources: [vmoe/train/trainer.py:804-820]()

### Sharding Specification from TrainState

Output shardings are commonly derived from the sharding of existing arrays. This ensures the compiled function produces outputs with the same sharding as the input state:

```mermaid
graph LR
    TrainState["TrainState<br/>(with sharded arrays)"]
    ExtractSharding["tree_map<br/>(lambda x: x.sharding)"]
    ShardingTree["PyTree of<br/>NamedSharding"]
    Pjit["pjit<br/>(out_shardings=...)"]
    
    TrainState --> ExtractSharding
    ExtractSharding --> ShardingTree
    ShardingTree --> Pjit
    
    style TrainState fill:#f9f9f9
    style Pjit fill:#f9f9f9
```

Sources: [vmoe/train/trainer.py:753-760]()

---

## Sharding Constraints

Sharding constraints are hints that tell the XLA compiler how to lay out data across devices. VMoE uses `with_sharding_constraint` extensively to ensure efficient data placement.

### The with_sharding_constraint Function

The core utility wraps JAX's `lax.with_sharding_constraint`:

```python
def with_sharding_constraint(x: PyTree, partition_spec: PartitionSpec):
    """Specifies a partition_spec for a given array to help pjit's sharding."""
    if pxla.thread_resources.env.physical_mesh.empty or partition_spec is None:
        return x
    else:
        return lax.with_sharding_constraint(x, partition_spec)
```

This no-ops if no mesh is active or if the partition spec is None, making it safe to use unconditionally.

Sources: [vmoe/partitioning.py:424-429]()

### Common Sharding Constraint Patterns

**Pattern 1: Input Sharding**

Ensure inputs to a function have the correct sharding before computation:

```python
inputs = tuple(jnp.zeros(x.shape, dtype=x.dtype)
               for x in input_shape_dtypes)
inputs = tuple(partitioning.with_sharding_constraint(x, s.sharding)
               for x, s in zip(inputs, input_shape_dtypes))
variables = model.init(rngs, *inputs)
```

Sources: [vmoe/train/trainer.py:359-363]()

**Pattern 2: Gradient Accumulation with Microsteps**

When accumulating gradients across microsteps, sharding constraints ensure proper data layout:

```python
pspec = jax.sharding.PartitionSpec(('expert', 'replica'))
images = images.reshape((-1, microsteps) + images.shape[1:])
labels = labels.reshape((-1, microsteps) + labels.shape[1:])
images = lax.with_sharding_constraint(images, pspec)
labels = lax.with_sharding_constraint(labels, pspec)
```

This reshapes batch data to include a microstep dimension and ensures it's sharded correctly across expert and replica axes.

Sources: [vmoe/train/trainer.py:104-108]()

**Pattern 3: Dispatcher Sharding**

Dispatchers use sharding constraints to control data layout during dispatch and receive operations:

```python
data = with_sharding_constraint(data, partition_spec)
# ... reshape and transpose operations ...
data = with_sharding_constraint(data, partition_spec)
```

This pattern appears multiple times in `_dispatch` and `_receive` to maintain proper sharding through complex reshapes.

Sources: [vmoe/moe.py:492-500, 509-518]()

### Sharding Constraint Diagram

```mermaid
graph TB
    Input["Input Array<br/>arbitrary sharding"]
    Constraint["with_sharding_constraint<br/>(array, PartitionSpec)"]
    XLA["XLA Compiler"]
    Output["Output Array<br/>desired sharding"]
    Compute["Computation"]
    
    Input --> Constraint
    Constraint -->|"hint"| XLA
    XLA --> Output
    Output --> Compute
    
    Note["PartitionSpec examples:<br/>- PartitionSpec('expert')<br/>- PartitionSpec('expert', 'replica')<br/>- PartitionSpec(None, 'replica')"]
    
    style Constraint fill:#f9f9f9
    style XLA fill:#f9f9f9
```

Sources: [vmoe/partitioning.py:424-429](), [vmoe/moe.py:488-519]()

---

## MoE All-to-All Communication Patterns

The core of MoE SPMD execution involves redistributing data among experts using all-to-all collective operations. VMoE implements this through the `_dispatch` and `_receive` functions.

### The _dispatch Function

The `_dispatch` function redistributes data from groups to experts:

**Input:** `(G, E, C, ...)` - Groups × Experts × Capacity  
**Output:** `(E, G*C, ...)` - Experts × Total Capacity

```python
def _dispatch(data: Array, partition_spec: Optional[PartitionSpec]) -> Array:
    """Dispatches data to experts using all_to_all."""
    partition_spec = _convert_partition_spec(partition_spec)
    num_groups, num_experts, capacity, *item_shape = data.shape
    data = with_sharding_constraint(data, partition_spec)
    
    if num_groups % num_experts == 0:
        # Reshape and transpose for balanced case
        data = data.reshape(num_experts, -1, num_experts, capacity, *item_shape)
        data = jnp.swapaxes(data, 0, 2)
    else:
        # Simple transpose for general case
        data = jnp.swapaxes(data, 0, 1)
    
    data = data.reshape(-1, *item_shape)
    data = with_sharding_constraint(data, partition_spec)
    return data.reshape(num_experts, num_groups * capacity, *item_shape)
```

Sources: [vmoe/moe.py:488-500]()

### The _receive Function

The `_receive` function reverses the dispatch operation, redistributing data from experts back to groups:

**Input:** `(E, G*C, ...)` - Experts × Total Capacity  
**Output:** `(G, E, C, ...)` - Groups × Experts × Capacity

```python
def _receive(data: Array, num_groups: int,
             partition_spec: Optional[PartitionSpec]) -> Array:
    """Receives data from experts using all_to_all."""
    partition_spec = _convert_partition_spec(partition_spec)
    num_experts, num_groups_time_capacity, *item_shape = data.shape
    capacity = num_groups_time_capacity // num_groups
    data = data.reshape(num_experts * num_groups, capacity, *item_shape)
    data = with_sharding_constraint(data, partition_spec)
    
    if num_groups % num_experts == 0:
        data = data.reshape(num_experts, -1, num_experts, capacity, *item_shape)
        data = jnp.swapaxes(data, 0, 2)
        data = data.reshape(num_groups, num_experts, capacity, *item_shape)
    else:
        data = data.reshape(num_experts, num_groups, capacity, *item_shape)
        data = jnp.swapaxes(data, 0, 1)
    
    data = with_sharding_constraint(data, partition_spec)
    return data
```

Sources: [vmoe/moe.py:503-519]()

### All-to-All Communication Flow

```mermaid
graph TB
    subgraph "Dispatch: Group → Expert"
        DispatchInput["Input: (G, E, C, ...)<br/>Data organized by groups"]
        DispatchConstraint1["with_sharding_constraint"]
        DispatchReshape["Reshape based on<br/>num_groups % num_experts"]
        DispatchSwap["Swap axes to move<br/>expert dimension first"]
        DispatchConstraint2["with_sharding_constraint"]
        DispatchOutput["Output: (E, G*C, ...)<br/>Data organized by experts"]
        
        DispatchInput --> DispatchConstraint1
        DispatchConstraint1 --> DispatchReshape
        DispatchReshape --> DispatchSwap
        DispatchSwap --> DispatchConstraint2
        DispatchConstraint2 --> DispatchOutput
    end
    
    ExpertProcessing["Expert Processing<br/>vmap over expert dimension"]
    
    subgraph "Receive: Expert → Group"
        ReceiveInput["Input: (E, G*C, ...)<br/>Processed by experts"]
        ReceiveConstraint1["with_sharding_constraint"]
        ReceiveSwap["Swap axes to move<br/>group dimension first"]
        ReceiveReshape["Reshape to recover<br/>(G, E, C, ...) shape"]
        ReceiveConstraint2["with_sharding_constraint"]
        ReceiveOutput["Output: (G, E, C, ...)<br/>Ready for combining"]
    end
    
    DispatchOutput --> ExpertProcessing
    ExpertProcessing --> ReceiveInput
    ReceiveInput --> ReceiveConstraint1
    ReceiveConstraint1 --> ReceiveSwap
    ReceiveSwap --> ReceiveReshape
    ReceiveReshape --> ReceiveConstraint2
    ReceiveConstraint2 --> ReceiveOutput
    
    style DispatchInput fill:#f9f9f9
    style ExpertProcessing fill:#f9f9f9
    style ReceiveOutput fill:#f9f9f9
```

Sources: [vmoe/moe.py:488-519]()

### Balanced vs General Case

The dispatch/receive logic handles two cases:

| Case | Condition | Strategy |
|------|-----------|----------|
| **Balanced** | `num_groups % num_experts == 0` | Four-dimensional reshape and transpose for optimal communication |
| **General** | Otherwise | Simple two-dimensional transpose |

The balanced case enables more efficient communication patterns when the number of groups is divisible by the number of experts.

Sources: [vmoe/moe.py:493-498, 511-517]()

---

## Expert Parallelism with vmap

The `sparse_moe_spmd` function is a Flax lift transformation that implements expert parallelism using `vmap`. It wraps a single expert implementation and applies it across multiple experts in parallel.

### sparse_moe_spmd Function

```python
def sparse_moe_spmd(target: flax.linen.transforms.Target,
                    variable_axes: Mapping[flax.core.lift.CollectionFilter,
                                           flax.core.lift.InOutAxis],
                    split_rngs: Mapping[flax.core.lift.PRNGSequenceFilter,
                                        bool],
                    has_aux: bool = False,
                    methods=None):
    """Lift transformation that wraps a target with a Sparse MoE using SPMD."""
    
    def wrapper(expert_fn: Callable[..., Any]):
        def transformed(scopes, dispatcher, *inputs):
            # 1. Dispatch inputs to experts
            inputs = jax.tree_util.tree_map(dispatcher.dispatch, inputs)
            
            # 2. Apply expert function with vmap
            outputs = flax.core.lift.vmap(
                expert_fn,
                in_axes=0,
                out_axes=0,
                variable_axes=variable_axes,
                split_rngs=split_rngs)(scopes, *inputs)
            
            # 3. Combine outputs
            if has_aux:
                outputs, aux = outputs
            outputs = jax.tree_util.tree_map(dispatcher.combine, outputs)
            return (outputs, aux) if has_aux else outputs
        
        return transformed
    
    return flax.linen.transforms.lift_transform(wrapper, target, methods=methods)
```

Sources: [vmoe/moe.py:388-448]()

### SPMD Execution Flow

```mermaid
graph TB
    Input["Input Data<br/>(G, S, D)"]
    Dispatcher["BaseDispatcher"]
    
    subgraph "Dispatch Phase"
        DispatchFn["dispatcher.dispatch"]
        DispatchedData["Dispatched Data<br/>(E, G*C, D)"]
    end
    
    subgraph "Expert Processing with vmap"
        VmapSetup["flax.core.lift.vmap<br/>in_axes=0, out_axes=0"]
        ExpertParams["Expert Parameters<br/>variable_axes={'params': 0}"]
        ExpertRNGs["Expert RNGs<br/>split_rngs={'params': True/False}"]
        ExpertFn["Expert Function<br/>(target module)"]
        ProcessedData["Processed Data<br/>(E, G*C, D')"]
    end
    
    subgraph "Combine Phase"
        CombineFn["dispatcher.combine"]
        Output["Output Data<br/>(G, S, D')"]
    end
    
    Input --> DispatchFn
    Dispatcher --> DispatchFn
    DispatchFn --> DispatchedData
    
    DispatchedData --> VmapSetup
    ExpertParams --> VmapSetup
    ExpertRNGs --> VmapSetup
    VmapSetup --> ExpertFn
    ExpertFn --> ProcessedData
    
    ProcessedData --> CombineFn
    Dispatcher --> CombineFn
    CombineFn --> Output
    
    style Input fill:#f9f9f9
    style VmapSetup fill:#f9f9f9
    style Output fill:#f9f9f9
```

Sources: [vmoe/moe.py:388-448]()

### Variable and RNG Configuration

The `variable_axes` and `split_rngs` parameters control how variables and random keys are handled across experts:

**variable_axes:**
- Specifies which axis of each variable collection is the "expert" axis
- Commonly `{'params': 0}` to indicate expert parameters are in the first dimension
- Can include `{'params': 0, 'batch_stats': 0}` for batch normalization statistics

**split_rngs:**
- Controls whether each expert gets a different PRNG key
- `{'params': True}` gives each expert unique initialization
- `{'params': False}` gives all experts identical initialization
- `{'dropout': True}` gives each expert different dropout masks

Sources: [vmoe/moe.py:388-422](), [vmoe/moe_test.py:425-445]()

### Example Usage in Tests

```python
# Initialize with different parameters per expert
variables = self._run_initialize(
    batch_size=32,
    group_size=8,
    capacity=2,
    num_experts=4,
    num_devices=num_devices,
    split_rngs={'params': True},  # Each expert uses different PRNG
    generate_dispatcher_fn=generate_dispatcher_fn)

# Apply with shared computation across experts
moe_layer = moe.sparse_moe_spmd(
    DummyExpert,
    variable_axes={'params': 0},
    split_rngs={'params': False})()
output = moe_layer.apply(variables, dispatcher, x)
```

Sources: [vmoe/moe_test.py:477-489, 514-521]()

---

## Common SPMD Patterns in Training

### Pattern 1: Creating Sharded TrainState

The initialization process creates a TrainState with proper sharding:

```python
# 1. Evaluate shape without computation
train_state_shape_dtype = jax.eval_shape(initialize_fn)

# 2. Generate axis resources from regexes
train_state_axis_resources = partitioning.tree_axis_resources_from_regexes(
    tree=train_state_shape_dtype,
    axis_resources_regexes=axis_resources_regexes)

# 3. Convert to NamedSharding objects
train_state_axis_resources = jax.tree_util.tree_map(
    lambda spec: jax.sharding.NamedSharding(mesh, spec),
    train_state_axis_resources)

# 4. Create ShapeDtypeStruct with sharding annotations
train_state = jax.tree_util.tree_map(
    lambda x, y: jax.ShapeDtypeStruct(x.shape, x.dtype, sharding=y),
    train_state_shape_dtype, train_state_axis_resources)
```

Sources: [vmoe/train/trainer.py:397-407]()

### Pattern 2: Partial Initialization with pjit

When initializing only some parameters from scratch while loading others from checkpoints:

```python
def create_or_reuse_train_state(
    *,
    train_state: TrainState,  # Contains ShapeDtypeStruct for arrays to create
    initialize_fn: Callable[[], TrainState],
    mesh: Optional[Mesh] = None,
) -> TrainState:
    # Extract sharding specs for arrays that need initialization
    out_axis_resources = {
        k: v.sharding for k, v in train_state_dict.items()
        if isinstance(v, jax.ShapeDtypeStruct)
    }
    
    # Wrap initialize_fn to return only needed arrays
    def _initialize_fn():
        train_state = initialize_fn()
        # ... flatten and filter ...
        return {k: v for k, v in train_state.items() if k in out_axis_resources}
    
    # Run with pjit to create sharded arrays
    with mesh:
        new_train_state_dict = pjit.pjit(
            _initialize_fn, in_shardings=(), out_shardings=out_axis_resources
        )()
    
    # Merge with existing arrays
    # ...
```

Sources: [vmoe/train/trainer.py:272-319]()

### Pattern 3: Training Step Compilation

The full training step compilation pattern:

```python
# Define train step function with optional enhancements
train_step_fn = functools.partial(
    train_step,
    loss_fn=train_loss_fn,
    microsteps=config.get('microsteps'),
    summarizer=summarizer)

# Wrap with mixup if configured
if config.get('mixup', {}):
    train_step_fn = wrap_train_step_with_mixup(
        train_step_fn,
        partition_spec=jax.sharding.PartitionSpec(mesh.axis_names,),
        **mixup_config)

# Compile with pjit
train_step_pjit = pjit.pjit(
    fun=train_step_fn,
    out_shardings=(
        jax.tree_util.tree_map(lambda x: x.sharding, train_state),
        None,  # metrics are replicated
    ),
    donate_argnums=(0, 1, 2),
)

# Explicit lower and compile
train_step_pjit = train_step_pjit.lower(
    train_state,
    dataset_element_shape_dtype['image'],
    dataset_element_shape_dtype['labels']).compile()
```

Sources: [vmoe/train/trainer.py:736-807]()

### Pattern 4: Dispatcher Usage in MoE Layers

Dispatchers integrate with the SPMD execution model:

```python
# In EinsumDispatcher.dispatch
def dispatch(self, data: Array) -> Array:
    dispatch_weights = (
        self.combine_weights > 0
        if self.dispatch_weights is None else self.dispatch_weights)
    data = jnp.einsum("GSEC,GS...->GEC...", dispatch_weights, data,
                      precision=self.einsum_precision)
    return _dispatch(data, self.partition_spec)  # All-to-all communication

# In EinsumDispatcher.combine
def combine(self, data: Array) -> Array:
    num_groups, _, _, _ = self.combine_weights.shape
    data = _receive(data, num_groups, self.partition_spec)  # All-to-all communication
    return jnp.einsum("GSEC,GEC...->GS...", self.combine_weights, data,
                      precision=self.einsum_precision)
```

Sources: [vmoe/moe.py:148-161]()

---

## Integration Example

Here's how all SPMD patterns integrate in a complete training step:

```mermaid
graph TB
    subgraph "Before Compilation"
        Config["Configuration<br/>axis_resources_regexes"]
        InitFn["initialize_fn"]
        EvalShape["jax.eval_shape"]
        AxisResources["tree_axis_resources_from_regexes"]
        ShapeDtype["ShapeDtypeStruct<br/>with sharding"]
    end
    
    subgraph "Compilation with pjit"
        TrainStepFn["train_step_fn<br/>(wrapped with mixup, etc.)"]
        PjitCall["pjit.pjit<br/>(out_shardings=...)"]
        Lower["lower()"]
        Compile["compile()"]
        Executable["Compiled Executable"]
    end
    
    subgraph "Execution Loop"
        Batch["Batch Data"]
        TrainStep["Compiled train_step"]
        
        subgraph "Inside train_step"
            Forward["Model Forward<br/>(with MoE layers)"]
            
            subgraph "MoE SPMD Execution"
                MoeDispatch["dispatcher.dispatch<br/>(_dispatch all-to-all)"]
                VmapExperts["vmap over experts"]
                MoeCombine["dispatcher.combine<br/>(_receive all-to-all)"]
            end
            
            Backward["Gradient Computation"]
            OptUpdate["Optimizer Update"]
        end
        
        UpdatedState["Updated TrainState"]
    end
    
    Config --> AxisResources
    InitFn --> EvalShape
    EvalShape --> AxisResources
    AxisResources --> ShapeDtype
    
    ShapeDtype --> PjitCall
    TrainStepFn --> PjitCall
    PjitCall --> Lower
    Lower --> Compile
    Compile --> Executable
    
    Batch --> TrainStep
    Executable --> TrainStep
    TrainStep --> Forward
    Forward --> MoeDispatch
    MoeDispatch --> VmapExperts
    VmapExperts --> MoeCombine
    MoeCombine --> Backward
    Backward --> OptUpdate
    OptUpdate --> UpdatedState
    
    style EvalShape fill:#f9f9f9
    style Compile fill:#f9f9f9
    style VmapExperts fill:#f9f9f9
```

Sources: [vmoe/train/trainer.py:397-407, 736-807](), [vmoe/moe.py:388-519]()

---

## Key Takeaways

**SPMD Compilation:**
- Use `pjit.pjit` with explicit `in_shardings` and `out_shardings`
- Derive shardings from existing arrays with `tree_map(lambda x: x.sharding, ...)`
- Lower and compile explicitly to measure compilation time

**Sharding Constraints:**
- Use `with_sharding_constraint` to guide XLA's layout decisions
- Apply constraints before and after complex reshapes
- Safe to use unconditionally (no-ops when mesh is inactive)

**MoE All-to-All:**
- `_dispatch` redistributes from `(G, E, C, ...)` to `(E, G*C, ...)`
- `_receive` reverses to `(G, E, C, ...)` for combining
- Different strategies for balanced vs general cases

**Expert Parallelism:**
- `sparse_moe_spmd` applies single expert across all experts with `vmap`
- Configure `variable_axes` for parameter sharding
- Configure `split_rngs` for initialization diversity

**Training Integration:**
- Create ShapeDtypeStruct trees with sharding annotations
- Use `donate_argnums` to reduce memory footprint
- Combine patterns for efficient distributed training

Sources: [vmoe/train/trainer.py:272-807](), [vmoe/moe.py:388-519](), [vmoe/partitioning.py:424-429]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/partitioned.py](vmoe/checkpoints/partitioned.py)
- [vmoe/initialization/initialization.py](vmoe/initialization/initialization.py)
- [vmoe/initialization/initialization_test.py](vmoe/initialization/initialization_test.py)
- [vmoe/initialization/mapping.py](vmoe/initialization/mapping.py)
- [vmoe/initialization/mapping_test.py](vmoe/initialization/mapping_test.py)
- [vmoe/initialization/rules.py](vmoe/initialization/rules.py)
- [vmoe/initialization/rules_test.py](vmoe/initialization/rules_test.py)

</details>



## Purpose and Scope

The Checkpoint Management system provides functionality for saving, loading, and transforming model checkpoints in distributed multi-device environments. This includes:

1. **Sharded checkpoint persistence**: Efficiently saving and restoring large models partitioned across multiple devices/hosts
2. **Multi-format initialization**: Loading checkpoints from different frameworks (VMoE, ViT, Orbax)
3. **Parameter transformation**: Mapping and transforming parameters between different model architectures

For details on distributed array partitioning used by the checkpoint system, see [Distributed Computing](#5). For information about the training loop that uses checkpoints, see [Training System](#4).

**Sources:** [vmoe/checkpoints/partitioned.py:15-33](), [vmoe/initialization/initialization.py:15]()

## System Architecture

The checkpoint management system consists of three major subsystems that work together to provide flexible checkpoint handling:

```mermaid
graph TB
    subgraph "Checkpoint Formats"
        VMoEFmt["VMoE Format<br/>.index + .data-NNNNN-of-NNNNN"]
        ViTFmt["ViT Format<br/>Single .npz file"]
        OrbaxFmt["Orbax Format<br/>Directory with .zarray files"]
    end
    
    subgraph "Initialization Layer"
        InitVMoE["initialize_from_vmoe()<br/>vmoe/initialization/initialization.py"]
        InitViT["initialize_from_vit()<br/>vmoe/initialization/initialization.py"]
        InitOrbax["initialize_from_orbax()<br/>vmoe/initialization/initialization.py"]
    end
    
    subgraph "Parameter Mapping"
        MapStateDict["map_state_dict()<br/>vmoe/initialization/mapping.py"]
        Rules["Rules.parse()<br/>vmoe/initialization/rules.py"]
        Transformations["Transformations:<br/>Reshape, Stack, Zoom, etc."]
    end
    
    subgraph "Sharded Checkpoint I/O"
        SaveCkpt["save_checkpoint()<br/>vmoe/checkpoints/partitioned.py"]
        RestoreCkpt["restore_checkpoint()<br/>vmoe/checkpoints/partitioned.py"]
        IndexMgmt["Index Management<br/>IndexInfo, SliceNd"]
        ChunkMgmt["Chunk Management<br/>ArrayChunks, LazyArrayChunks"]
    end
    
    subgraph "Target State"
        TrainState["TrainState<br/>params, opt_state, rngs"]
    end
    
    VMoEFmt --> InitVMoE
    ViTFmt --> InitViT
    OrbaxFmt --> InitOrbax
    
    InitVMoE --> MapStateDict
    InitViT --> MapStateDict
    InitOrbax --> MapStateDict
    
    MapStateDict --> Rules
    Rules --> Transformations
    MapStateDict --> TrainState
    
    TrainState --> SaveCkpt
    SaveCkpt --> IndexMgmt
    SaveCkpt --> ChunkMgmt
    SaveCkpt --> VMoEFmt
    
    VMoEFmt --> RestoreCkpt
    RestoreCkpt --> IndexMgmt
    RestoreCkpt --> ChunkMgmt
    RestoreCkpt --> InitVMoE
```

**Diagram: Checkpoint Management System Architecture**

The system is organized into four layers:

1. **Checkpoint Formats**: Three supported formats for loading checkpoints
2. **Initialization Layer**: Format-specific loaders that read checkpoint data
3. **Parameter Mapping**: Core logic for transforming parameters between architectures
4. **Sharded Checkpoint I/O**: Low-level reading/writing of distributed checkpoints

**Sources:** [vmoe/initialization/initialization.py:43-47](), [vmoe/checkpoints/partitioned.py:53](), [vmoe/initialization/mapping.py:86-104]()

## Checkpoint Formats

VMoE supports three checkpoint formats for initialization:

| Format | Description | File Structure | Use Case |
|--------|-------------|----------------|----------|
| **VMoE** | Native sharded format | `.index` file + `.data-NNNNN-of-NNNNN` shards | Distributed VMoE models, resume training |
| **ViT** | Vision Transformer single-file | Single `.npz` file | Fine-tuning from ViT pre-trained models |
| **Orbax** | Google's checkpoint format | Directory with `.zarray` metadata | Fine-tuning from models using Orbax |

### VMoE Format Structure

```mermaid
graph LR
    subgraph "VMoE Checkpoint"
        Index[".index file<br/>JSON metadata"]
        Shard0[".data-00000-of-N<br/>Binary data"]
        Shard1[".data-00001-of-N<br/>Binary data"]
        ShardN[".data-NNNNN-of-N<br/>Binary data"]
    end
    
    Index --> IndexContent["version: Version<br/>shard_count: int<br/>index: PyTree[IndexInfo]"]
    
    IndexContent --> IndexInfo["IndexInfo:<br/>global_shape<br/>global_slices<br/>shards"]
    
    Shard0 --> ArrayChunks0["ArrayChunks:<br/>chunks: Dict[int, List]<br/>global_slices: Dict[int, List]"]
    Shard1 --> ArrayChunks1["ArrayChunks:<br/>..."]
    ShardN --> ArrayChunksN["ArrayChunks:<br/>..."]
```

**Diagram: VMoE Sharded Checkpoint Format**

The `.index` file contains metadata about array shapes and which shards contain which array slices. Each `.data` shard contains actual array data chunks serialized using msgpack.

**Sources:** [vmoe/checkpoints/partitioned.py:84-87](), [vmoe/checkpoints/types.py]()

## Key Components

### Sharded Checkpoint Functions

The `vmoe.checkpoints.partitioned` module provides the core checkpoint I/O functions:

```mermaid
graph TB
    subgraph "save_checkpoint()"
        Input1["PyTree[jax.Array]"]
        Flatten1["Flatten tree structure"]
        Chunk1["Chunk arrays<br/>max_chunk_bytes"]
        Assign1["Assign chunks to shards<br/>Load balancing"]
        LazyChunks["LazyArrayChunks<br/>per shard"]
        WriteAsync["Async write<br/>ThreadPool"]
    end
    
    subgraph "restore_checkpoint()"
        ReadIndex["Read .index file<br/>Get IndexInfo"]
        FindShards["Find shards to read<br/>Based on addressable devices"]
        ReadShards["Read shard files<br/>ArrayChunks"]
        Reassemble["Reassemble local buffers"]
        MakeArrays["jax.make_array_from_callback()"]
        Output1["PyTree[jax.Array]"]
    end
    
    Input1 --> Flatten1
    Flatten1 --> Chunk1
    Chunk1 --> Assign1
    Assign1 --> LazyChunks
    LazyChunks --> WriteAsync
    
    ReadIndex --> FindShards
    FindShards --> ReadShards
    ReadShards --> Reassemble
    Reassemble --> MakeArrays
    MakeArrays --> Output1
```

**Diagram: Checkpoint Save and Restore Data Flow**

**Key functions:**
- `save_checkpoint(prefix, tree, num_shards, ...)` - [vmoe/checkpoints/partitioned.py:127-213]()
- `restore_checkpoint(prefix, tree, ...)` - [vmoe/checkpoints/partitioned.py:89-124]()

**Sources:** [vmoe/checkpoints/partitioned.py:127-213](), [vmoe/checkpoints/partitioned.py:89-124]()

### Initialization Functions

The `vmoe.initialization.initialization` module provides format-specific initialization:

```mermaid
graph TB
    subgraph "Initialization Functions"
        InitVMoE["initialize_from_vmoe()<br/>prefix, target, rules, mesh"]
        InitViT["initialize_from_vit()<br/>filepath, target, rules, mesh"]
        InitOrbax["initialize_from_orbax()<br/>directory, target, rules, mesh"]
    end
    
    subgraph "Common Processing"
        LoadCkpt["Load checkpoint<br/>Format-specific"]
        ApplySharding["Apply axis_resources_regexes<br/>Partition checkpoint arrays"]
        MapState["map_state_dict()<br/>Apply rules & transforms"]
        Output["Updated target PyTree"]
    end
    
    InitVMoE --> LoadCkpt
    InitViT --> LoadCkpt
    InitOrbax --> LoadCkpt
    
    LoadCkpt --> ApplySharding
    ApplySharding --> MapState
    MapState --> Output
```

**Diagram: Initialization Function Processing Pipeline**

All three functions share a common pattern:
1. Load checkpoint in format-specific way
2. Apply sharding specification via `axis_resources_regexes`
3. Map and transform parameters using `map_state_dict()`

**Sources:** [vmoe/initialization/initialization.py:205-267](), [vmoe/initialization/initialization.py:149-202](), [vmoe/initialization/initialization.py:68-146]()

### Parameter Mapping System

The parameter mapping system enables flexible transformation of checkpoint parameters to match the target model architecture:

```mermaid
graph TB
    subgraph "Rules System"
        UnparsedRules["UnparsedRules<br/>List of tuples"]
        Parse["Rules.parse()"]
        ParsedRules["Rules object"]
        
        RegexRule["RegexRule<br/>pattern + replacement"]
        DropRule["DropRule<br/>Skip parameter"]
        ReshapeRule["ReshapeRule<br/>Reshape array"]
        StackRule["StackRule<br/>Stack multiple arrays"]
        ExpandTileRule["ExpandTileRule<br/>Expand + tile"]
        VitZoomRule["VitZoomRule<br/>Zoom positional embeddings"]
    end
    
    subgraph "Mapping Process"
        SourceFlat["Source state dict<br/>Flattened"]
        TargetFlat["Target state dict<br/>Flattened"]
        BuildTx["_flat_state_dict_mapping_build()<br/>Match rules, create transformations"]
        ApplyTx["_flat_state_dict_mapping_apply()<br/>Execute transformations on-device"]
        OutputFlat["Updated target state dict"]
    end
    
    UnparsedRules --> Parse
    Parse --> ParsedRules
    ParsedRules --> RegexRule
    ParsedRules --> DropRule
    ParsedRules --> ReshapeRule
    ParsedRules --> StackRule
    ParsedRules --> ExpandTileRule
    ParsedRules --> VitZoomRule
    
    SourceFlat --> BuildTx
    TargetFlat --> BuildTx
    ParsedRules --> BuildTx
    BuildTx --> ApplyTx
    ApplyTx --> OutputFlat
```

**Diagram: Parameter Mapping System Components**

The `map_state_dict()` function takes source and target PyTrees along with transformation rules, then:
1. Flattens both trees into dictionaries with string keys
2. Matches source keys to target keys using regex patterns
3. Creates transformation objects for each matched pair
4. Executes transformations on-device using `pjit`

**Sources:** [vmoe/initialization/mapping.py:86-104](), [vmoe/initialization/rules.py:40-121]()

## Typical Usage Patterns

### Saving a Checkpoint During Training

```python
# In training loop
from vmoe.checkpoints import partitioned

# Save checkpoint periodically
partitioned.save_checkpoint(
    prefix=f'/path/to/checkpoint_{step}',
    tree=train_state,
    num_shards=None,  # Defaults to jax.process_count()
    overwrite=True,
    thread_pool=thread_pool,
    max_chunk_bytes=268_435_456,  # 256MB chunks
)
```

The checkpoint is saved as sharded files distributed across processes for efficient I/O.

**Sources:** [vmoe/checkpoints/partitioned.py:127-213]()

### Resuming Training from Checkpoint

```python
# Restore latest checkpoint
train_state = partitioned.restore_checkpoint(
    prefix=f'/path/to/checkpoint_{step}',
    tree=None,  # Returns state dict
    thread_pool=thread_pool,
)
```

**Sources:** [vmoe/checkpoints/partitioned.py:89-124]()

### Fine-tuning from ViT Checkpoint

```python
from vmoe.initialization import initialization

# Define transformation rules
rules = [
    # Copy encoder parameters
    (r'params/Transformer/encoder/(.*)', r'params/encoder/\1'),
    # Zoom positional embeddings to match new resolution
    (r'params/Transformer/posembed_input/pos_embedding',
     r'params/pos_embedding', 'vit_zoom'),
    # Drop unused parameters
    (r'params/pre_logits/.*', None),
]

# Initialize from ViT checkpoint
target = initialization.initialize_from_vit(
    target=train_state,
    filepath='/path/to/vit_checkpoint.npz',
    rules=rules,
    mesh=mesh,
    raise_if_target_unmatched=False,  # Keep unmatched target params
)
```

**Sources:** [vmoe/initialization/initialization.py:149-202](), [vmoe/initialization/rules.py:209-224]()

### Expanding Dense Model to MoE

```python
# Rules to expand dense MLP to multiple experts
rules = [
    # Stack dense layers into expert dimension
    (r'params/encoder/encoderblock_(\d+)/mlp/(Dense_\d+)/(kernel|bias)',
     r'params/encoder/encoderblock_\1/moe/\2/\3',
     'expand_tile', 0, 32),  # Expand and tile to 32 experts
    # Copy other parameters normally
    (r'params/encoder/(.*)', r'params/encoder/\1'),
]

target = initialization.initialize_from_vit(
    target=moe_train_state,
    filepath='/path/to/dense_checkpoint.npz',
    rules=rules,
    mesh=mesh,
)
```

This pattern is commonly used to initialize a sparse MoE model from a dense pre-trained model by replicating dense layer weights across all experts.

**Sources:** [vmoe/initialization/rules.py:159-168]()

## Multi-Process Coordination

The checkpoint system handles multi-process coordination automatically:

```mermaid
graph TB
    subgraph "Process 0"
        P0Write["Write shards 0, N, 2N, ..."]
        P0Index["Write .index file"]
    end
    
    subgraph "Process 1"
        P1Write["Write shards 1, N+1, 2N+1, ..."]
    end
    
    subgraph "Process K"
        PKWrite["Write shards K, N+K, 2N+K, ..."]
    end
    
    subgraph "Load Balancing"
        ChunkAssign["Assign chunks to shards<br/>Balance by bytes"]
        ProcessSelect["Each process handles<br/>shard % process_count == process_index"]
    end
    
    ChunkAssign --> ProcessSelect
    ProcessSelect --> P0Write
    ProcessSelect --> P1Write
    ProcessSelect --> PKWrite
    
    P0Write --> P0Index
```

**Diagram: Multi-Process Checkpoint Coordination**

Key properties:
- Each process writes only its assigned shards (determined by `shard_id % process_count`)
- Process 0 additionally writes the `.index` file
- Shards are load-balanced to contain roughly equal amounts of data
- Reading is similarly distributed: each process reads only needed shards

**Sources:** [vmoe/checkpoints/partitioned.py:171-186](), [vmoe/checkpoints/partitioned.py:292-330]()

## Data Types and Structures

### Core Types

The checkpoint system uses several custom data types defined in `vmoe.checkpoints.types`:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `Slice` | Represents a 1D slice | `start: int`, `stop: int` |
| `SliceNd` | N-dimensional slice | `Tuple[Slice, ...]` |
| `IndexInfo` | Checkpoint index entry | `global_shape`, `global_slices`, `shards` |
| `ArrayChunks` | Container for array chunks | `chunks: Dict[int, List]`, `global_slices: Dict[int, List]` |
| `LazyArrayChunks` | Lazy chunk container | Similar to `ArrayChunks`, constructed during save |

**Sources:** [vmoe/checkpoints/types.py](), [vmoe/checkpoints/partitioned.py:55-66]()

### Version Management

Checkpoint versions are tracked using the `Version` enum:

```python
class Version(enum.Enum):
  UNKNOWN = None  # Old checkpoints before 2022/06/22
  V1 = '20220622'  # Current version
```

Different versions are handled by separate restore functions: `_restore_checkpoint_from_index_unknown()` and `_restore_checkpoint_from_index_v1()`.

**Sources:** [vmoe/checkpoints/partitioned.py:84-87](), [vmoe/checkpoints/partitioned.py:481-509]()

## Advanced Features

### Chunking Strategy

Large arrays are automatically chunked into smaller pieces (default 256MB per chunk) to:
1. Enable parallel writing across multiple checkpoint shards
2. Improve I/O performance by distributing large arrays
3. Facilitate concurrent reading during restoration

The chunking algorithm (`_split_slicend()`) divides arrays by trying divisors in increasing dimension order.

**Sources:** [vmoe/checkpoints/partitioned.py:549-580](), [vmoe/checkpoints/partitioned.py:259-289]()

### Concurrent Read Limits

During checkpoint restoration, the system limits concurrent memory usage via `max_concurrent_bytes` parameter (default 8GB). This prevents OOM errors when loading very large checkpoints.

**Sources:** [vmoe/checkpoints/partitioned.py:70-75](), [vmoe/checkpoints/partitioned.py:455-463]()

### Custom Serialization

The checkpoint system uses `msgpack` with custom type extensions for `Slice`, `SliceNd`, `ArrayChunks`, etc. This is handled by `vmoe.checkpoints.serialization`.

**Sources:** [vmoe/checkpoints/serialization.py]()

## Related Pages

For detailed information about specific subsystems:
- **Sharded checkpoint format and I/O**: See [Sharded Checkpoints](#6.1)
- **Initializing from different checkpoint formats**: See [Checkpoint Initialization](#6.2)  
- **Parameter transformation rules and transformations**: See [Parameter Mapping Rules](#6.3)
- **Distributed array partitioning concepts**: See [Mesh and Partitioning](#5.1)

---

# Page: Sharded Checkpoints

# Sharded Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/partitioned.py](vmoe/checkpoints/partitioned.py)
- [vmoe/checkpoints/partitioned_test.py](vmoe/checkpoints/partitioned_test.py)
- [vmoe/partitioning_test.py](vmoe/partitioning_test.py)

</details>



## Purpose and Scope

This document describes the sharded checkpoint system for saving and loading distributed JAX arrays in VMoE. The system enables efficient checkpointing of large models across multiple processes and devices by partitioning checkpoint data into multiple files.

For information about initializing models from checkpoints in various formats (VMoE, ViT, Orbax), see [Checkpoint Initialization](#6.2). For details on parameter transformation rules used during initialization, see [Parameter Mapping Rules](#6.3).

**Sources:** [vmoe/checkpoints/partitioned.py:15-34]()

---

## Overview

### What Are Sharded Checkpoints?

Sharded checkpoints store PyTrees of `jax.Array` objects by distributing the data across multiple files. Each checkpoint consists of:

- **Index file** (`.index` suffix): Contains metadata about array shapes, types, and the location of chunks in data shards
- **Data shards** (`.data-nnnnn-of-NNNNN` suffix): Store the actual array data, split across multiple files

The system is designed to work efficiently in multi-process environments where arrays are already partitioned across devices. Each process handles saving and restoring only the data chunks it owns, enabling parallel I/O operations.

**Key benefits:**
- Efficient multi-process checkpointing with parallel I/O
- Support for arrays larger than available memory on a single device
- Flexible restore: can restore with different sharding configurations than the original save
- Version tracking for backward compatibility

**Sources:** [vmoe/checkpoints/partitioned.py:15-34](), [vmoe/checkpoints/partitioned.py:127-162]()

---

## Checkpoint Structure

### File Organization

A checkpoint with prefix `/path/to/checkpoint_step_1000` consists of:

| File | Purpose | Writer |
|------|---------|--------|
| `.index` | Metadata and array information | Process 0 only |
| `.data-00000-of-00008` | Data shard 0 | Process 0 (if handles this shard) |
| `.data-00001-of-00008` | Data shard 1 | Process 1 (if handles this shard) |
| ... | ... | ... |
| `.data-00007-of-00008` | Data shard 7 | Process 7 (if handles this shard) |

The number of data shards typically equals the number of processes (`jax.process_count()`), though this is configurable via the `num_shards` parameter.

**Sources:** [vmoe/checkpoints/partitioned.py:27-32](), [vmoe/checkpoints/partitioned.py:171-177]()

### Index File Contents

The index file (written by process 0) contains:

```python
{
    'version': '20220622',  # Version.V1
    'shard_count': 8,
    'index': {
        'params': {
            'layer1': {
                'kernel': IndexInfo(
                    global_shape=ShapedArray(shape=(1024, 512), dtype=float32),
                    global_slices=[SliceNd(Slice(0, 512), Slice(0, 512)), ...],
                    shards=[0, 1, ...]
                ),
                ...
            },
            ...
        },
        ...
    }
}
```

The `IndexInfo` structure maps array chunks (identified by `SliceNd`) to the data shard that stores them.

**Sources:** [vmoe/checkpoints/partitioned.py:389-398](), [vmoe/checkpoints/partitioned.py:230-256]()

### Version Handling

The system supports two checkpoint versions:

| Version | Value | Behavior |
|---------|-------|----------|
| `UNKNOWN` | `None` | Legacy format; requires explicit tree structure on restore |
| `V1` | `'20220622'` | Current format; stores structure in index, supports restore without tree |

The `V1` format is the default and recommended version.

**Sources:** [vmoe/checkpoints/partitioned.py:84-87](), [vmoe/checkpoints/partitioned.py:113-124]()

---

## Key Data Structures

### Slice and SliceNd

```python
Slice = namedtuple('Slice', ['start', 'stop'])
SliceNd = tuple[Slice, ...]
```

These structures represent multi-dimensional array slices used to identify chunks within arrays:

- `Slice(0, 10)`: Items from index 0 to 10
- `SliceNd(Slice(0, 10), Slice(5, 15))`: A 2D slice `[0:10, 5:15]`

**Sources:** [vmoe/checkpoints/types.py]() (referenced in [vmoe/checkpoints/partitioned.py:64-65]())

### IndexInfo

```python
@dataclass
class IndexInfo:
    global_shape: core.ShapedArray
    global_slices: List[SliceNd]
    shards: List[int]
```

Describes how an array is stored in the checkpoint:
- `global_shape`: The full shape and dtype of the array
- `global_slices`: List of chunk locations in the global array
- `shards`: Corresponding checkpoint shard IDs for each chunk

**Sources:** [vmoe/checkpoints/types.py]() (referenced in [vmoe/checkpoints/partitioned.py:56]())

### ArrayChunks and LazyArrayChunks

```python
@dataclass
class ArrayChunks:
    chunks: Dict[int, List[np.ndarray]]
    global_slices: Dict[int, List[SliceNd]]

@dataclass  
class LazyArrayChunks:
    chunks: Dict[int, List[Tuple[array, SliceNd, SliceNd]]]
```

- **`ArrayChunks`**: Stores materialized numpy arrays and their global locations, used when reading from checkpoint
- **`LazyArrayChunks`**: Stores references to jax.Arrays with local and global slices, used when writing to checkpoint. The "lazy" aspect refers to deferring the conversion to numpy until necessary.

**Sources:** [vmoe/checkpoints/types.py]() (referenced in [vmoe/checkpoints/partitioned.py:55-57]())

---

## Saving Checkpoints

### High-Level Flow

The `save_checkpoint` function orchestrates the following steps:

```mermaid
graph TD
    Start["save_checkpoint(prefix, tree)"]
    Flatten["Flatten PyTree to leaves"]
    AsyncCopy["Start async copy to host<br/>(copy_to_host_async)"]
    CreateMaps["For each array:<br/>1. Map SliceNd to array shards<br/>2. Map SliceNd to checkpoint shard"]
    BuildLazy["Build LazyArrayChunks<br/>for each checkpoint shard"]
    Convert["Convert jax.Arrays to numpy<br/>(async write safety)"]
    BuildIndex["Process 0: Build index file"]
    AsyncWrite["Async write all files"]
    
    Start --> Flatten
    Flatten --> AsyncCopy
    AsyncCopy --> CreateMaps
    CreateMaps --> BuildLazy
    BuildLazy --> Convert
    Convert --> BuildIndex
    BuildIndex --> AsyncWrite
    
    style Start fill:#f9f9f9
    style AsyncWrite fill:#f9f9f9
```

**Sources:** [vmoe/checkpoints/partitioned.py:127-212]()

### Function: save_checkpoint

```python
def save_checkpoint(
    prefix: str,
    tree: PyTree,
    *,
    num_shards: Optional[int] = None,
    overwrite: bool = True,
    makedirs: bool = True,
    thread_pool: Optional[ThreadPool] = None,
    max_chunk_bytes: Optional[int] = MAX_CHUNK_BYTES,
    version: Version = Version.V1) -> MapResult
```

**Key parameters:**
- `prefix`: Checkpoint file prefix (e.g., `/tmp/checkpoint_step_2`)
- `tree`: PyTree with `jax.Array` leaves to save
- `num_shards`: Number of checkpoint shards (defaults to `jax.process_count()`)
- `max_chunk_bytes`: Maximum size per chunk (default: 256MB)

**Sources:** [vmoe/checkpoints/partitioned.py:127-136]()

### Chunking Strategy

Arrays are chunked to prevent single large arrays from dominating checkpoint shard sizes. The `_create_map_slicend_to_array_shards` function splits array shards into smaller pieces:

```mermaid
graph LR
    Array["Array<br/>shape=(1024, 2048)<br/>sharded across 4 devices"]
    Split1["Device 0 shard<br/>[0:256, 0:2048]"]
    Split2["Device 1 shard<br/>[256:512, 0:2048]"]
    
    Chunk1["Chunk 1<br/>[0:256, 0:1024]"]
    Chunk2["Chunk 2<br/>[0:256, 1024:2048]"]
    Chunk3["Chunk 3<br/>[256:512, 0:1024]"]
    Chunk4["Chunk 4<br/>[256:512, 1024:2048]"]
    
    Array --> Split1
    Array --> Split2
    Split1 --> Chunk1
    Split1 --> Chunk2
    Split2 --> Chunk3
    Split2 --> Chunk4
```

The `_split_slicend` function recursively splits dimensions to ensure each chunk has at most `max_chunk_bytes` (default: 256MB).

**Sources:** [vmoe/checkpoints/partitioned.py:259-289](), [vmoe/checkpoints/partitioned.py:549-580]()

### Checkpoint Shard Assignment

The `_create_map_slicend_to_checkpoint_shard` function assigns chunks to checkpoint shards using a load-balancing strategy:

1. For each chunk (identified by `SliceNd`), determine which processes hold the corresponding array shards
2. Among checkpoint shards handled by those processes, select the smallest one (by bytes)
3. Assign the chunk to that shard and update the byte count

This ensures balanced checkpoint shard sizes and that each process only writes data it owns.

**Sources:** [vmoe/checkpoints/partitioned.py:292-330]()

### Multi-Process Coordination

Each process handles checkpoint shards where `shard_id % jax.process_count() == jax.process_index()`:

| Process | Handles Shards | Action |
|---------|----------------|--------|
| 0 | 0, 4, 8, ... | Writes data shards + index file |
| 1 | 1, 5, 9, ... | Writes data shards only |
| 2 | 2, 6, 10, ... | Writes data shards only |
| 3 | 3, 7, 11, ... | Writes data shards only |

Process 0 has the additional responsibility of writing the index file.

**Sources:** [vmoe/checkpoints/partitioned.py:182-186](), [vmoe/checkpoints/partitioned.py:247-254]()

### Async Write Safety

Before writing, the system converts `jax.Array` objects to numpy arrays:

```python
# 1. Start async copy to host
tree_map(lambda x: x.copy_to_host_async(), leaves)

# 2. Later, replace jax.Arrays with numpy arrays in LazyArrayChunks
_replace_jax_with_numpy_in_lazy_array_chunks(ckpt_shard_to_lazy_array_chunks)
```

This prevents device buffers from being released before checkpoint data is written, which is critical for asynchronous checkpointing.

**Sources:** [vmoe/checkpoints/partitioned.py:168-169](), [vmoe/checkpoints/partitioned.py:197-200](), [vmoe/checkpoints/partitioned.py:401-414]()

---

## Restoring Checkpoints

### High-Level Flow

The `restore_checkpoint` function follows these steps:

```mermaid
graph TD
    Start["restore_checkpoint(prefix, tree)"]
    LoadIndex["Load index file"]
    DetermineSharding["Determine sharding:<br/>from tree or default replicated"]
    CreateBuffers["Create local numpy buffers<br/>for addressable shards"]
    FindShards["Determine which checkpoint<br/>shards to read"]
    ReadShards["Multi-threaded read from<br/>checkpoint shards"]
    FillBuffers["Fill local buffers with<br/>intersecting chunks"]
    CreateArrays["Create jax.Arrays from buffers<br/>using make_array_from_callback"]
    Return["Return restored PyTree"]
    
    Start --> LoadIndex
    LoadIndex --> DetermineSharding
    DetermineSharding --> CreateBuffers
    CreateBuffers --> FindShards
    FindShards --> ReadShards
    ReadShards --> FillBuffers
    FillBuffers --> CreateArrays
    CreateArrays --> Return
    
    style Start fill:#f9f9f9
    style Return fill:#f9f9f9
```

**Sources:** [vmoe/checkpoints/partitioned.py:89-124](), [vmoe/checkpoints/partitioned.py:417-478]()

### Function: restore_checkpoint

```python
def restore_checkpoint(
    prefix: str,
    tree: Optional[PyTree],
    *,
    thread_pool: Optional[ThreadPool] = None,
    max_concurrent_bytes: Optional[int] = MAX_CONCURRENT_BYTES) -> PyTree
```

**Key parameters:**
- `prefix`: Checkpoint file prefix
- `tree`: Optional PyTree with expected structure (for V1, can be None)
- `max_concurrent_bytes`: Limit concurrent reads (default: 8GB)

**Behavior by version:**
- **V1**: If `tree=None`, returns fully replicated state dict; if `tree` provided, uses its sharding
- **UNKNOWN**: Requires `tree` to be provided

**Sources:** [vmoe/checkpoints/partitioned.py:89-124]()

### Local Buffer Creation

For each array to restore, the system creates numpy buffers for addressable shards:

```python
def _create_local_buffers(
    sharding: Sharding,
    global_shape: Tuple[int, ...],
    dtype,
) -> Dict[SliceNd, np.ndarray]
```

For example, if a process holds shards `[0:10]` and `[20:30]` of a 1D array:
- Buffer 1: `np.zeros(10, dtype=dtype)` for slice `[0:10]`
- Buffer 2: `np.zeros(10, dtype=dtype)` for slice `[20:30]`

**Sources:** [vmoe/checkpoints/partitioned.py:215-227]()

### Checkpoint Shard Selection

The `_find_ckpt_shards_to_restore` function determines which checkpoint shards contain data needed by the current process:

```mermaid
graph LR
    LocalShard1["Local shard [0:100]"]
    LocalShard2["Local shard [200:300]"]
    
    CkptChunks["Checkpoint chunks:<br/>[0:50] in shard 0<br/>[50:120] in shard 1<br/>[180:250] in shard 2<br/>[250:300] in shard 3"]
    
    Result["Read from shards:<br/>0, 1, 2, 3"]
    
    LocalShard1 --> CkptChunks
    LocalShard2 --> CkptChunks
    CkptChunks --> Result
```

The function yields checkpoint shard IDs where chunks intersect with local shards.

**Sources:** [vmoe/checkpoints/partitioned.py:333-345]()

### Restoring Local Buffers

The `_restore_local_buffers` function reads chunks from checkpoint shards and fills local buffers:

1. Load `ArrayChunks` from checkpoint shard file
2. For each chunk in the file:
   - Check if it intersects with any local buffer
   - Calculate the intersection slices (relative to both buffer and chunk)
   - Copy the intersecting data: `buffer[local_slice] = chunk[chunk_slice]`

This handles partial overlaps gracefully, which occurs when restore sharding differs from save sharding.

**Sources:** [vmoe/checkpoints/partitioned.py:512-539]()

### Concurrent Loading Control

To prevent out-of-memory errors, the system limits concurrent reads:

```python
if max_concurrent_bytes:
    total_bytes_to_restore = sum(file sizes)
    num_ckpt_shards_per_thread = round(total_bytes / max_concurrent_bytes)
    num_ckpt_shards_per_thread = max(num_ckpt_shards_per_thread, 1)
```

The threadpool's `chunksize` parameter controls how many files are processed concurrently.

**Sources:** [vmoe/checkpoints/partitioned.py:452-463]()

### Array Creation from Buffers

After filling local buffers, the system creates `jax.Array` objects:

```python
def _make_jax_array(i: int) -> jax.Array:
    shape, sharding = index[i].global_shape.shape, shardings[i]
    cb = lambda idx: local_buffers[i][_shard_index_to_slicend(idx, shape)]
    array = jax.make_array_from_callback(shape, sharding, cb)
    local_buffers[i] = None  # Free memory
    return array
```

The `make_array_from_callback` function creates a distributed array where each device retrieves its shard via the callback function.

**Sources:** [vmoe/checkpoints/partitioned.py:471-477]()

---

## Configuration Constants

| Constant | Default | Purpose |
|----------|---------|---------|
| `MAX_CHUNK_BYTES` | 256 MB | Maximum size of each array chunk during save |
| `MAX_CONCURRENT_BYTES` | 8 GB | Maximum bytes to read concurrently during restore |

These can be overridden via function parameters:
- `save_checkpoint(..., max_chunk_bytes=512_000_000)`
- `restore_checkpoint(..., max_concurrent_bytes=4_000_000_000)`

**Sources:** [vmoe/checkpoints/partitioned.py:70-75]()

---

## Usage Examples

### Saving a Checkpoint

```python
import jax
from vmoe.checkpoints import partitioned

# Create a PyTree of jax.Arrays
tree = {
    'params': {
        'layer1': {'kernel': jax.numpy.ones((1024, 512))},
    },
    'opt_state': {...},
}

# Save asynchronously
async_result = partitioned.save_checkpoint(
    prefix='/path/to/checkpoint_step_1000',
    tree=tree,
    num_shards=8,
    max_chunk_bytes=256_000_000,
)

# Wait for completion (optional)
created_files = async_result.get()
```

### Restoring a Checkpoint

```python
# Restore with specific sharding (V1 or UNKNOWN)
restored = partitioned.restore_checkpoint(
    prefix='/path/to/checkpoint_step_1000',
    tree=tree,  # Use same structure and sharding
)

# Restore without tree (V1 only, fully replicated)
restored = partitioned.restore_checkpoint(
    prefix='/path/to/checkpoint_step_1000',
    tree=None,
)
```

**Sources:** [vmoe/checkpoints/partitioned.py:89-212]()

---

## Implementation Details

### Device-Aware Chunking

The system respects device sharding when creating chunks. The `_create_map_slicend_to_array_shards` function:

1. Groups array shards by their global slice
2. Splits large slices into sub-chunks based on `max_chunk_bytes`
3. Ensures each chunk maps to the corresponding device shards

**Sources:** [vmoe/checkpoints/partitioned.py:259-289]()

### Process-to-Shard Mapping

Checkpoint shards are distributed to processes in round-robin fashion:
- Shard `i` is handled by process `i % jax.process_count()`

This ensures even distribution of work across processes.

**Sources:** [vmoe/checkpoints/partitioned.py:182-186](), [vmoe/checkpoints/partitioned.py:354-359]()

### Error Handling

The system validates:
- All PyTree leaves must be `jax.Array` objects (raises `ValueError` otherwise)
- During restore, tree structure must match index structure for V1
- For UNKNOWN version, tree must be provided

**Sources:** [vmoe/checkpoints/partitioned.py:166-167](), [vmoe/checkpoints/partitioned.py:429-433](), [vmoe/checkpoints/partitioned.py:485-488]()

### Directory Creation

Before saving, the system ensures the output directory exists:

```python
def _make_dir_sync(workdir: str):
    if jax.process_index() == 0:
        base.gfile.makedirs(workdir)
    multihost_utils.sync_devices(f'checkpoints:mkdir:{workdir}')
```

Process 0 creates the directory, then all processes synchronize.

**Sources:** [vmoe/checkpoints/partitioned.py:381-386]()

---

## Integration with Base Checkpoint System

The sharded checkpoint system uses lower-level functions from `vmoe.checkpoints.base`:

| Function | Purpose |
|----------|---------|
| `base.save_checkpoint` | Saves individual index/shard files |
| `base.restore_checkpoint` | Restores individual index/shard files |
| `base.save_multiple_checkpoints_async` | Asynchronously writes multiple files |
| `base.add_shard_suffix` | Generates shard filenames |

The serialization layer handles custom types like `Slice`, `SliceNd`, `ArrayChunks`, etc. See [Custom Type Serialization](#8.2) for details.

**Sources:** [vmoe/checkpoints/partitioned.py:49-50](), [vmoe/checkpoints/partitioned.py:208-212]()

---

# Page: Checkpoint Initialization

# Checkpoint Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/initialization/initialization.py](vmoe/initialization/initialization.py)
- [vmoe/initialization/initialization_test.py](vmoe/initialization/initialization_test.py)
- [vmoe/initialization/mapping.py](vmoe/initialization/mapping.py)
- [vmoe/initialization/mapping_test.py](vmoe/initialization/mapping_test.py)
- [vmoe/initialization/rules.py](vmoe/initialization/rules.py)
- [vmoe/initialization/rules_test.py](vmoe/initialization/rules_test.py)

</details>



## Purpose and Scope

This document describes the checkpoint initialization system in VMoE, which enables loading pre-trained model weights from various checkpoint formats into a target `TrainState`. The system supports three checkpoint formats: VMoE's native sharded format, ViT (Vision Transformer) checkpoints, and Orbax checkpoints. The initialization process handles format-specific loading, parameter name mapping, shape transformations, and proper array sharding across devices.

For information about saving and loading VMoE's native checkpoint format, see [Sharded Checkpoints](#6.1). For details on the parameter mapping rules and transformation system, see [Parameter Mapping Rules](#6.3).

## System Overview

The checkpoint initialization system consists of three format-specific loader functions that read checkpoint data and a unified mapping function that transforms source parameters to match the target model structure. The workflow follows this pattern:

```mermaid
graph TB
    subgraph "Checkpoint Formats"
        VMoE["VMoE Checkpoint<br/>prefix.index + prefix.data-*"]
        ViT["ViT Checkpoint<br/>Single .npz file"]
        Orbax["Orbax Checkpoint<br/>Directory with .zarray"]
    end
    
    subgraph "Format-Specific Loaders"
        InitVMoE["initialize_from_vmoe()"]
        InitViT["initialize_from_vit()"]
        InitOrbax["initialize_from_orbax()"]
    end
    
    subgraph "Core Mapping"
        MapStateDict["map_state_dict()"]
        Rules["Rules"]
        Transform["Transformations"]
    end
    
    subgraph "Target"
        TrainState["Target TrainState<br/>with ShapeDtypeStruct"]
        Output["Initialized TrainState<br/>with jax.Array"]
    end
    
    VMoE --> InitVMoE
    ViT --> InitViT
    Orbax --> InitOrbax
    
    InitVMoE --> MapStateDict
    InitViT --> MapStateDict
    InitOrbax --> MapStateDict
    
    Rules --> MapStateDict
    Transform --> MapStateDict
    
    TrainState --> MapStateDict
    MapStateDict --> Output
```

**Sources:** [vmoe/initialization/initialization.py:15-267](), [vmoe/initialization/mapping.py:86-104]()

## Checkpoint Format Support

The system supports three distinct checkpoint formats, each with its own loading strategy:

| Format | File Structure | Loader Function | Primary Use Case |
|--------|---------------|-----------------|------------------|
| VMoE | `.index` file + `.data-*` shards | `initialize_from_vmoe()` | Loading VMoE checkpoints, resuming training |
| ViT | Single `.npz` file | `initialize_from_vit()` | Fine-tuning from ViT pre-trained models |
| Orbax | Directory with `.zarray` metadata | `initialize_from_orbax()` | Loading checkpoints from Orbax format |

### Format Detection and Loading Strategy

```mermaid
graph LR
    subgraph "VMoE Format"
        VMoEIndex["Read .index file"]
        VMoEVersion{"Check version"}
        VMoEStruct["Build ShapeDtypeStruct tree"]
        VMoELoad["Load partitioned arrays"]
        
        VMoEIndex --> VMoEVersion
        VMoEVersion -->|V1| VMoEStruct
        VMoEVersion -->|Unknown| VMoEStruct
        VMoEStruct --> VMoELoad
    end
    
    subgraph "ViT Format"
        ViTLoad["vit_jax.checkpoint.load()"]
        ViTFixDtype["Fix bfloat16 void types"]
        ViTPjit["pjit to devices"]
        
        ViTLoad --> ViTFixDtype
        ViTFixDtype --> ViTPjit
    end
    
    subgraph "Orbax Format"
        OrbaxStruct["Read directory structure"]
        OrbaxZarray["Read .zarray metadata"]
        OrbaxRestore["orbax.restore()"]
        
        OrbaxStruct --> OrbaxZarray
        OrbaxZarray --> OrbaxRestore
    end
```

**Sources:** [vmoe/initialization/initialization.py:68-267]()

## Initialization Functions

### initialize_from_vmoe

The `initialize_from_vmoe()` function loads VMoE checkpoints, which consist of an index file describing the array structure and multiple data shards containing the actual array data.

**Function Signature:**
```python
def initialize_from_vmoe(
    *,
    target: PyTree,
    prefix: str,
    rules: Rules,
    mesh: Mesh,
    axis_resources_regexes: Optional[partitioning.AxisResourcesRegexes] = None,
    thread_pool: Optional[ThreadPool] = None,
    **map_state_dict_kwargs,
) -> PyTree
```

**Key Parameters:**
- `target`: PyTree containing `jax.ShapeDtypeStruct` leaves specifying the expected structure and sharding
- `prefix`: Filepath prefix for the checkpoint (e.g., `/path/to/ckpt` for files `/path/to/ckpt.index`, `/path/to/ckpt.data-00000-of-00001`)
- `rules`: Rules for mapping checkpoint parameter names to target names (see [Parameter Mapping Rules](#6.3))
- `mesh`: Device mesh for partitioning arrays
- `axis_resources_regexes`: Optional regexes specifying how checkpoint arrays should be sharded when loaded
- `thread_pool`: Optional thread pool to accelerate loading of sharded checkpoints

**Loading Process:**

1. **Read Index**: Load the `.index` file containing metadata about array shapes and sharding
2. **Version Handling**: Check checkpoint version (`Version.V1` vs `Version.UNKNOWN`)
3. **Build Structure**: Create a PyTree with `jax.ShapeDtypeStruct` leaves matching checkpoint structure
4. **Apply Sharding**: Determine array sharding based on `axis_resources_regexes` or target structure
5. **Restore Arrays**: Call `restore_checkpoint_partitioned()` to load arrays directly to device memory
6. **Map Parameters**: Apply rules to transform checkpoint parameters to target structure

**Version-Specific Behavior:**

- **V1 Checkpoints** (created after 2022/06/22): Index contains full tree structure; flexible mapping allowed
- **Unknown Version** (created before 2022/06/22): Requires checkpoint and target structures to match exactly

**Sources:** [vmoe/initialization/initialization.py:205-267]()

### initialize_from_vit

The `initialize_from_vit()` function loads Vision Transformer checkpoints from the `vit_jax` library, which stores all parameters in a single `.npz` file.

**Function Signature:**
```python
def initialize_from_vit(
    *,
    target: PyTree,
    filepath: str,
    rules: Rules,
    mesh: Mesh,
    axis_resources_regexes: Optional[partitioning.AxisResourcesRegexes] = None,
    **map_state_dict_kwargs,
) -> PyTree
```

**Loading Process:**

1. **Load Checkpoint**: Use `vit_jax.checkpoint.load()` to load the entire checkpoint into host memory
2. **Fix Data Types**: Convert `bfloat16` arrays stored as `void` types (NumPy limitation)
3. **Determine Sharding**: Apply `axis_resources_regexes` or default to full replication
4. **Transfer to Devices**: Use `pjit` to copy arrays from host to devices with specified sharding
5. **Map Parameters**: Apply rules to transform ViT parameters to target structure

**Common Use Case:**
Fine-tuning a VMoE model initialized from a pre-trained ViT checkpoint, often using transformations like `expand_tile` to initialize MoE experts from dense layers.

**Sources:** [vmoe/initialization/initialization.py:149-202]()

### initialize_from_orbax

The `initialize_from_orbax()` function loads checkpoints saved with the Orbax library, which stores arrays in a directory structure with Zarr metadata files.

**Function Signature:**
```python
def initialize_from_orbax(
    *,
    target: PyTree,
    directory: str,
    rules: Rules,
    mesh: Mesh,
    axis_resources_regexes: Optional[partitioning.AxisResourcesRegexes] = None,
    **map_state_dict_kwargs) -> PyTree
```

**Loading Process:**

1. **Read Structure**: Call `ckptr.structure()` to get checkpoint tree structure with placeholder paths
2. **Parse Metadata**: Read `.zarray` files in parallel (using thread pool of 4096) to extract shapes and dtypes
3. **Build ShapeDtypeStruct Tree**: Create a PyTree with `jax.ShapeDtypeStruct` leaves containing metadata
4. **Determine Sharding**: Apply `axis_resources_regexes` to determine how arrays should be sharded
5. **Create Restore Args**: Build `ArrayRestoreArgs` for each array specifying dtype, sharding, and shape
6. **Restore Arrays**: Call `ckptr.restore()` with the restore args to load arrays directly to device memory
7. **Map Parameters**: Apply rules to transform Orbax parameters to target structure

**Implementation Details:**

The function uses custom `AsyncCheckpointerWithStructure` and `PyTreeCheckpointHandlerWithStructure` classes to extend Orbax's functionality with structure reading capabilities.

**Sources:** [vmoe/initialization/initialization.py:50-146]()

## Core Mapping Function: map_state_dict

The `map_state_dict()` function is the core of the initialization system, responsible for transforming source checkpoint parameters to match the target structure. All three format-specific loaders ultimately call this function.

```mermaid
graph TB
    subgraph "Input Processing"
        Source["Source PyTree"]
        Target["Target PyTree"]
        Rules["Rules"]
        
        FlatSource["Flatten source dict<br/>serialization.to_state_dict()"]
        FlatTarget["Flatten target dict<br/>serialization.to_state_dict()"]
        ParseRules["Parse rules<br/>Rules.parse()"]
    end
    
    subgraph "Build Phase"
        IterSource["Iterate source keys<br/>(natural sorted)"]
        FindRule["Find matching rule"]
        RenameKey["Apply rule.rename()"]
        CreateTx["Create Transformation"]
        
        IterSource --> FindRule
        FindRule --> RenameKey
        RenameKey --> CreateTx
    end
    
    subgraph "Apply Phase"
        ExecuteTx["Execute transformations<br/>on-device via pjit"]
        CheckDtype["Check/convert dtypes"]
        CheckShape["Check/broadcast shapes"]
        UpdateTarget["Update target values"]
        
        ExecuteTx --> CheckDtype
        CheckDtype --> CheckShape
        CheckShape --> UpdateTarget
    end
    
    subgraph "Output Processing"
        UnflatDict["Unflatten dict"]
        FromStateDict["serialization.from_state_dict()"]
        Output["Output PyTree"]
        
        UnflatDict --> FromStateDict
        FromStateDict --> Output
    end
    
    Source --> FlatSource
    Target --> FlatTarget
    Rules --> ParseRules
    
    FlatSource --> IterSource
    FlatTarget --> IterSource
    ParseRules --> FindRule
    
    CreateTx --> ExecuteTx
    UpdateTarget --> UnflatDict
```

**Function Signature:**
```python
def map_state_dict(source,
                   target,
                   rules: Union[Rules, UnparsedRules],
                   raise_if_dtype_mismatched: bool = False,
                   raise_if_shape_mismatched: bool = True,
                   raise_if_source_unmatched: bool = True,
                   raise_if_target_unmatched: bool = True)
```

**Parameters:**
- `source`: Source PyTree with checkpoint parameters
- `target`: Target PyTree with expected structure (can contain `jax.Array` or `jax.ShapeDtypeStruct`)
- `rules`: Rules for mapping and transforming parameters (see [Parameter Mapping Rules](#6.3))
- `raise_if_dtype_mismatched`: Whether to raise exception on dtype mismatch (default: False, warns and converts)
- `raise_if_shape_mismatched`: Whether to raise exception on shape mismatch (default: True, warns and broadcasts if False)
- `raise_if_source_unmatched`: Whether to raise exception for unmatched source keys (default: True)
- `raise_if_target_unmatched`: Whether to raise exception for unmatched target keys (default: True)

**Processing Stages:**

### 1. Flattening Stage

Both source and target PyTrees are flattened into dictionaries with string keys representing the path to each leaf:

```
{'params': {'layer_0': {'kernel': array(...)}}}
→
{'params/layer_0/kernel': array(...)}
```

**Sources:** [vmoe/initialization/mapping.py:94-97]()

### 2. Build Stage

The build stage iterates through source keys in natural sorted order and constructs `Transformation` objects:

**Key Matching Process:**
1. For each source key, find the first matching rule using regex pattern
2. If no rule matches:
   - Raise exception if `raise_if_source_unmatched=True`
   - Otherwise warn and apply identity rule
3. Apply `rule.rename()` to get target key
4. Create appropriate `Transformation` based on rule type

**Special Cases:**
- `DropRule`: Skip this source key (not mapped to target)
- `StackRule`: Accumulate multiple source arrays to stack later
- Other rules: Create transformation immediately

**Sources:** [vmoe/initialization/mapping.py:107-169]()

### 3. Apply Stage

The apply stage executes transformations on-device using `pjit`:

**Execution Flow:**
1. For each transformation, call `tx()` to compute the result array
2. Check dtype and convert if needed (based on `raise_if_dtype_mismatched`)
3. Check shape and broadcast if needed (based on `raise_if_shape_mismatched`)
4. Store result with target sharding specification

**On-Device Execution:**
All transformations are executed within a single `pjit` call to ensure operations happen on-device and respect sharding specifications. This is critical for large models where arrays don't fit in host memory.

**Sources:** [vmoe/initialization/mapping.py:172-218]()

### 4. Unflattening Stage

Results are unflattened back into the target PyTree structure:

```
{'params/layer_0/kernel': array(...)}
→
{'params': {'layer_0': {'kernel': array(...)}}}
```

**Sources:** [vmoe/initialization/mapping.py:103-104]()

## Natural Sorting for Consistent Ordering

The mapping system uses natural sorting when iterating source keys to ensure consistent ordering when using `StackRule`. This means `'layer_2'` comes before `'layer_11'` (not after, as would happen with lexicographic sorting).

**Example:**
```python
# Input order (lexicographic)
['layer_0', 'layer_1', 'layer_11', 'layer_2']

# Natural sort order
['layer_0', 'layer_1', 'layer_2', 'layer_11']
```

This ensures that when stacking layers with a rule like `(r'layer_\d+/kernel', 'stacked/kernel', 'stack', 0)`, the layers are stacked in numerical order.

**Sources:** [vmoe/initialization/mapping.py:221-230]()

## Common Initialization Patterns

### Pattern 1: Fine-tuning from ViT to VMoE

```python
# Target contains MoE layers with multiple experts
target = get_train_state_shape(model, ...)

# Rules expand dense ViT layers into MoE experts
rules = [
    # Expand MLP kernels: (hidden, 4*hidden) → (num_experts, hidden, 4*hidden)
    (r'Transformer/encoderblock_(\d+)/MlpBlock_0/Dense_0/kernel',
     r'encoder/encoderblock_\1/moe/Mlp_0/kernel',
     'expand_tile', 0, 8),  # 8 experts
    # Regular parameters copy directly
    (r'Transformer/(.*)',
     r'encoder/\1'),
]

output = initialize_from_vit(
    target=target,
    filepath='gs://bucket/vit-b16.npz',
    rules=rules,
    mesh=mesh,
    raise_if_target_unmatched=False,  # Some params initialized randomly
)
```

### Pattern 2: Resuming from VMoE Checkpoint

```python
# Simple 1:1 mapping when resuming
rules = [(r'(.*)', r'\1')]  # Identity mapping

output = initialize_from_vmoe(
    target=target,
    prefix='gs://bucket/checkpoint_000100',
    rules=rules,
    mesh=mesh,
)
```

### Pattern 3: Changing Image Resolution

When fine-tuning at a different resolution, positional embeddings need to be resized:

```python
rules = [
    # Resize positional embeddings with interpolation
    (r'posembed_input/pos_embedding',
     r'encoder/posembed_input/pos_embedding',
     'vit_zoom'),
    # Regular parameters
    (r'(.*)', r'\1'),
]

output = initialize_from_vit(
    target=target,
    filepath='gs://bucket/vit-224.npz',
    rules=rules,
    mesh=mesh,
)
```

**Sources:** [vmoe/initialization/initialization.py:15-48](), [vmoe/initialization/rules.py:52-120]()

## Error Handling and Validation

The system provides configurable error handling through boolean flags:

### Dtype Mismatches

When `raise_if_dtype_mismatched=False` (default):
- Log warning about dtype mismatch
- Automatically convert using `.astype()`

When `raise_if_dtype_mismatched=True`:
- Raise `ValueError` immediately

### Shape Mismatches

When `raise_if_shape_mismatched=True` (default):
- Raise `ValueError` for incompatible shapes

When `raise_if_shape_mismatched=False`:
- Log warning
- Attempt to broadcast to target shape using `jnp.broadcast_to()`

### Unmatched Keys

**Source Keys:**
- `raise_if_source_unmatched=True` (default): Raise `KeyError` for unmatched checkpoint parameters
- `raise_if_source_unmatched=False`: Log warning and apply identity rule

**Target Keys:**
- `raise_if_target_unmatched=True` (default): Raise `ValueError` for target parameters with no source
- `raise_if_target_unmatched=False`: Log warning and preserve original target values

**Sources:** [vmoe/initialization/mapping.py:89-92](), [vmoe/initialization/mapping.py:176-203](), [vmoe/initialization/mapping.py:233-237]()

## Sharding and Distributed Loading

### axis_resources_regexes Parameter

All three initialization functions accept an optional `axis_resources_regexes` parameter that specifies how checkpoint arrays should be sharded when loaded to devices:

```python
axis_resources_regexes = [
    (r'.*kernel.*', ('expert', None)),  # Shard kernels along expert axis
    (r'.*bias.*', ()),                  # Replicate biases
]
```

This is distinct from the target sharding (specified in target `jax.ShapeDtypeStruct` leaves), allowing the checkpoint to be loaded with one sharding and then transformed to a different target sharding.

### Loading Performance

For VMoE checkpoints, passing a `thread_pool` can significantly accelerate loading:

```python
from multiprocessing.pool import ThreadPool

output = initialize_from_vmoe(
    target=target,
    prefix='gs://bucket/large_checkpoint',
    rules=rules,
    mesh=mesh,
    thread_pool=ThreadPool(128),  # Parallel shard loading
)
```

**Sources:** [vmoe/initialization/initialization.py:68-90](), [vmoe/initialization/initialization.py:149-171](), [vmoe/initialization/initialization.py:205-232]()

## Integration with Training Loop

The initialization functions integrate with the training system through the `restore_or_create_train_state()` function in the trainer, which determines which initialization function to use based on configuration:

```mermaid
graph LR
    Config["Training Config"]
    Decision{"Initialize from?"}
    
    Config --> Decision
    
    Decision -->|"'vmoe'"| InitVMoE["initialize_from_vmoe()"]
    Decision -->|"'vit'"| InitViT["initialize_from_vit()"]
    Decision -->|"'orbax'"| InitOrbax["initialize_from_orbax()"]
    Decision -->|"None"| Random["Random initialization"]
    Decision -->|"Resume"| Latest["Load latest checkpoint"]
    
    InitVMoE --> CreateReuse["create_or_reuse_train_state()"]
    InitViT --> CreateReuse
    InitOrbax --> CreateReuse
    Random --> CreateReuse
    Latest --> CreateReuse
    
    CreateReuse --> TrainState["TrainState ready"]
```

**Sources:** [vmoe/initialization/initialization.py:43-47]()

---

# Page: Parameter Mapping Rules

# Parameter Mapping Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/initialization/rules.py](vmoe/initialization/rules.py)
- [vmoe/initialization/rules_test.py](vmoe/initialization/rules_test.py)

</details>



## Purpose and Scope

This document describes the parameter mapping rules system used to transform model parameters when initializing from checkpoints. The Rules system enables flexible parameter mapping between source and target models with different architectures, handling common transformation scenarios like renaming, reshaping, stacking layers, and resizing embeddings.

This page focuses on the rule definition and transformation logic. For checkpoint loading mechanics, see [Checkpoint Initialization](#6.2). For the underlying sharded checkpoint format, see [Sharded Checkpoints](#6.1).

**Sources:** [vmoe/initialization/rules.py:1-382]()

## System Overview

The parameter mapping system consists of three layers:

1. **Rule Definitions** - Pattern matching and transformation specifications
2. **Transformation Objects** - Concrete operations to apply to arrays
3. **Parser** - Converts declarative tuple syntax into Rule objects

The system is invoked during checkpoint initialization when `map_state_dict` applies rules to transform source parameters into target model parameters.

### Core Workflow

```mermaid
graph TB
    UnparsedRules["UnparsedRules<br/>(Sequence of tuples)"]
    Parser["Rules.parse()"]
    RulesObject["Rules<br/>(List of Rule objects)"]
    FindRule["rules.find(key)"]
    MatchedRule["Matched Rule"]
    GetTransform["rule.get_transformation()"]
    Transform["Transformation object"]
    ApplyTransform["transformation()"]
    OutputArray["Transformed Array"]
    
    UnparsedRules --> Parser
    Parser --> RulesObject
    RulesObject --> FindRule
    FindRule --> MatchedRule
    MatchedRule --> GetTransform
    GetTransform --> Transform
    Transform --> ApplyTransform
    ApplyTransform --> OutputArray
```

**Sources:** [vmoe/initialization/rules.py:40-121]()

## Rules Class

The `Rules` class is a container that manages a collection of rule objects and provides pattern matching functionality.

### Key Methods

| Method | Purpose |
|--------|---------|
| `Rules.parse(rules)` | Converts sequence of tuples into `Rules` object with typed rule instances |
| `rules.find(key)` | Searches for first rule whose pattern matches the given key string |

The `find` method returns `None` if no rule matches the key, allowing selective transformation of parameters.

**Sources:** [vmoe/initialization/rules.py:40-50](), [vmoe/initialization/rules.py:52-121]()

## Rule Types

Rules are defined using a tuple-based syntax that is parsed into strongly-typed rule objects. The general format is:

```python
(pattern, replacement, [transform_type, *transform_args])
```

### Rule Type Reference

```mermaid
graph TD
    Rule["Rule<br/>(base class)"]
    DropRule["DropRule<br/>pattern → drop"]
    RegexRule["RegexRule<br/>pattern, replacement"]
    ExpandTileRule["ExpandTileRule<br/>+ axis, reps"]
    ReshapeRule["ReshapeRule<br/>+ shape"]
    SqueezeRule["SqueezeRule<br/>+ axis"]
    StackRule["StackRule<br/>+ axis"]
    VitZoomRule["VitZoomRule<br/>(positional embeddings)"]
    ZoomRule["ZoomRule<br/>(general resizing)"]
    
    Rule --> DropRule
    Rule --> RegexRule
    RegexRule --> ExpandTileRule
    RegexRule --> ReshapeRule
    RegexRule --> SqueezeRule
    RegexRule --> StackRule
    RegexRule --> VitZoomRule
    RegexRule --> ZoomRule
```

**Sources:** [vmoe/initialization/rules.py:123-224]()

### DropRule

Discards arrays matching the pattern. Used to skip parameters that don't exist in the target model.

**Syntax:**
```python
(r'pattern', None)  # or empty string ''
```

**Example:**
```python
(r'expert_\d+/unused_param', '')  # Drop all unused_param arrays
```

**Sources:** [vmoe/initialization/rules.py:135-137]()

### RegexRule

Renames arrays using Python regex substitution. This is the most common rule type for simple parameter name mapping.

**Syntax:**
```python
(r'pattern', r'replacement')
```

**Example:**
```python
(r'layer_(\d+)/(kernel|bias)', r'block_\1/\2')
# Transforms: layer_0/kernel → block_0/kernel
```

**Sources:** [vmoe/initialization/rules.py:140-156]()

### ReshapeRule

Reshapes the source array to a specified shape or the target array's shape.

**Syntax:**
```python
(r'pattern', r'replacement', 'reshape', shape)
(r'pattern', r'replacement', 'reshape')  # Uses target shape
```

**Example:**
```python
(r'mha/query/kernel', r'\1', 'reshape', (8, 64, 32))
# Reshapes query kernel to specific dimensions
```

**Sources:** [vmoe/initialization/rules.py:171-184]()

### SqueezeRule

Removes a dimension at the specified axis.

**Syntax:**
```python
(r'pattern', r'replacement', 'squeeze', axis)
```

**Sources:** [vmoe/initialization/rules.py:187-194]()

### StackRule

Stacks multiple source arrays matching the pattern along a specified axis. Arrays are stacked in natural sort order of their source names.

**Syntax:**
```python
(r'pattern', r'replacement', 'stack', axis)
```

**Example:**
```python
(r'layer_\d+/kernel', r'scanned_layer/kernel', 'stack', 0)
# Stacks layer_0/kernel, layer_1/kernel, ... into single array
```

**Sources:** [vmoe/initialization/rules.py:197-206]()

### ExpandTileRule

Expands array dimensions and tiles along them to match target shape.

**Syntax:**
```python
(r'pattern', r'replacement', 'expand_tile', axis, reps)
```

**Parameters:**
- `axis`: int or tuple of ints indicating dimensions to expand
- `reps`: int or tuple of ints indicating repetitions along each axis

**Sources:** [vmoe/initialization/rules.py:159-168]()

### VitZoomRule

Specialized rule for resizing Vision Transformer positional embeddings. Handles both grid embeddings and optional classification tokens.

**Syntax:**
```python
(r'pattern', r'replacement', 'vit_zoom')
```

**Use Case:** When fine-tuning a ViT model with different input resolution, positional embeddings must be resized. This rule handles the complex logic of separating grid embeddings from class tokens and resizing appropriately.

**Sources:** [vmoe/initialization/rules.py:208-215]()

### ZoomRule

General-purpose array resizing using linear interpolation via `scipy.ndimage.zoom`.

**Syntax:**
```python
(r'pattern', r'replacement', 'zoom')
```

**Sources:** [vmoe/initialization/rules.py:217-224]()

## Transformation Classes

Each rule type produces a corresponding `Transformation` object that encapsulates the actual array operation. All transformations are callable and return the transformed array.

### Transformation Hierarchy

```mermaid
graph TB
    Transformation["Transformation<br/>(abstract base)<br/>+ target_shape_dtype<br/>+ __call__() → Array"]
    Copy["CopyTransformation<br/>+ array"]
    ExpandTile["ExpandTileTransformation<br/>+ array, axis, reps"]
    Reshape["ReshapeTransformation<br/>+ array, shape"]
    Squeeze["SqueezeTransformation<br/>+ array, axis"]
    Stack["StackTransformation<br/>+ axis, to_stack[]<br/>+ append()"]
    Zoom["ZoomTransformation<br/>+ source, target"]
    VitZoom["VitZoomTransformation<br/>+ source, target<br/>+ _get_tok_and_grid_shape()"]
    
    Transformation --> Copy
    Transformation --> ExpandTile
    Transformation --> Reshape
    Transformation --> Squeeze
    Transformation --> Stack
    Transformation --> Zoom
    Zoom --> VitZoom
```

**Sources:** [vmoe/initialization/rules.py:226-381]()

### CopyTransformation

Simplest transformation that returns the source array unchanged (though it may have been renamed).

**Sources:** [vmoe/initialization/rules.py:235-239]()

### ExpandTileTransformation

Implements dimension expansion and tiling. Uses `jnp.expand_dims` followed by `jnp.tile`.

**Implementation Details:**
- Converts scalar axis/reps to tuples
- Constructs repetition pattern matching array dimensionality
- Tiles along newly expanded dimensions

**Sources:** [vmoe/initialization/rules.py:242-258]()

### ReshapeTransformation

Applies `jnp.reshape` with the specified or inferred shape.

**Sources:** [vmoe/initialization/rules.py:261-266]()

### SqueezeTransformation

Applies `jnp.squeeze` along the specified axis.

**Sources:** [vmoe/initialization/rules.py:269-274]()

### StackTransformation

Accumulates arrays to be stacked via the `append` method, then stacks them using `jnp.stack` when called.

**Special Behavior:** This transformation is unique in that it maintains a list of arrays and is updated as multiple source arrays match the pattern.

**Sources:** [vmoe/initialization/rules.py:277-287]()

### ZoomTransformation

Resizes arrays using scipy's linear interpolation, wrapped in JAX operations for compatibility with distributed execution.

**Implementation Strategy:**

```mermaid
graph TD
    Source["Source Array"]
    CheckMesh{"Mesh available?"}
    Replicate["Replicate array<br/>(P() sharding)"]
    ShardMap["shard_map wrapper"]
    PureCallback["jax.pure_callback<br/>(scipy.ndimage.zoom)"]
    DirectCallback["Direct pure_callback"]
    Output["Zoomed Array"]
    
    Source --> CheckMesh
    CheckMesh -->|"Yes (distributed)"| Replicate
    CheckMesh -->|"No (single device)"| DirectCallback
    Replicate --> ShardMap
    ShardMap --> PureCallback
    PureCallback --> Output
    DirectCallback --> Output
```

**Key Features:**
- Computes zoom factor from source/target shapes
- Uses `jax.pure_callback` to invoke `scipy.ndimage.zoom`
- Handles distributed execution via `shard_map` when mesh is available
- Replicates array before zooming to avoid sharding issues

**Sources:** [vmoe/initialization/rules.py:290-326]()

### VitZoomTransformation

Specialized zoom transformation for Vision Transformer positional embeddings. Handles the specific structure of ViT embeddings with optional classification tokens.

**Array Structure:**
- Shape: `(1, num_tokens, hidden_size)`
- `num_tokens` may be `N²` (grid only) or `N² + 1` (grid + class token)

**Algorithm:**

1. **Detect token presence** - Determine if source/target use class token
2. **Extract grid embedding** - Separate grid from optional class token
3. **Reshape to 2D grid** - Convert flat tokens to `(sqrt_tokens, sqrt_tokens, hidden_size)`
4. **Apply zoom** - Resize grid using parent `ZoomTransformation._zoom`
5. **Flatten grid** - Convert back to token sequence
6. **Handle token** - Concatenate class token if needed:
   - If source has token: copy it
   - If source lacks token but target needs one: initialize with Gaussian noise
   - If target lacks token: omit it

**Example Transformation:**
```
Source: (1, 65, 768)  → 64 grid tokens + 1 class token
Target: (1, 17, 768)  → 16 grid tokens + 1 class token

Steps:
1. Extract grid: (1, 64, 768) → reshape to (1, 8, 8, 768)
2. Zoom: (1, 8, 8, 768) → (1, 4, 4, 768)
3. Flatten: (1, 4, 4, 768) → (1, 16, 768)
4. Concatenate class token: (1, 1, 768) + (1, 16, 768) → (1, 17, 768)
```

**Sources:** [vmoe/initialization/rules.py:328-381]()

## Rule Parsing

The `Rules.parse` class method converts declarative tuple syntax into strongly-typed rule objects.

### Parsing Logic

```mermaid
graph TD
    Input["Tuple: (pattern, replacement, ...)"]
    IsRule{"Already Rule<br/>instance?"}
    CheckTransform{"Has transform<br/>argument?"}
    EmptyReplacement{"replacement is<br/>None or ''?"}
    ParseTransform{"What transform<br/>type?"}
    
    RegexRule["Create RegexRule"]
    DropRule["Create DropRule"]
    ReshapeRule["Create ReshapeRule"]
    SqueezeRule["Create SqueezeRule"]
    StackRule["Create StackRule"]
    ExpandTileRule["Create ExpandTileRule"]
    VitZoomRule["Create VitZoomRule"]
    ZoomRule["Create ZoomRule"]
    Error["ValueError"]
    
    Input --> IsRule
    IsRule -->|Yes| RegexRule
    IsRule -->|No| CheckTransform
    CheckTransform -->|No| EmptyReplacement
    EmptyReplacement -->|Yes| DropRule
    EmptyReplacement -->|No| RegexRule
    CheckTransform -->|Yes| ParseTransform
    ParseTransform -->|"'reshape'"| ReshapeRule
    ParseTransform -->|"'squeeze'"| SqueezeRule
    ParseTransform -->|"'stack'"| StackRule
    ParseTransform -->|"'expand_tile'"| ExpandTileRule
    ParseTransform -->|"'vit_zoom'"| VitZoomRule
    ParseTransform -->|"'zoom'"| ZoomRule
    ParseTransform -->|Unknown| Error
```

**Sources:** [vmoe/initialization/rules.py:52-120]()

### Parsing Examples

```python
# Drop rule
(r'expert_\d+/unused', '')
→ DropRule(pattern=re.compile(r'expert_\d+/unused'))

# Simple rename
(r'layer_(\d+)/kernel', r'block_\1/kernel')
→ RegexRule(pattern=..., replacement=r'block_\1/kernel')

# Reshape with explicit shape
(r'query/kernel', r'query/kernel', 'reshape', (8, 64, 32))
→ ReshapeRule(pattern=..., replacement=..., shape=(8, 64, 32))

# Reshape to target shape
(r'query/kernel', r'query/kernel', 'reshape')
→ ReshapeRule(pattern=..., replacement=..., shape=None)

# Stack layers
(r'layer_\d+/kernel', r'scanned_layer/kernel', 'stack', 0)
→ StackRule(pattern=..., replacement=..., axis=0)

# ViT zoom
(r'posembed_input/pos_embedding', r'posembed_input/pos_embedding', 'vit_zoom')
→ VitZoomRule(pattern=..., replacement=...)
```

**Sources:** [vmoe/initialization/rules.py:52-120]()

## Usage Examples

### Common Parameter Mapping Scenarios

#### Scenario 1: Renaming Parameter Paths

When loading a checkpoint from a model with different naming conventions:

```python
rules = Rules.parse([
    (r'encoder/layer_(\d+)/', r'encoder/block_\1/'),
    (r'mlp/dense_(\d+)/', r'mlp/layer\1/'),
])
```

#### Scenario 2: Converting Dense to MoE

When initializing an MoE model from a dense model by replicating expert parameters:

```python
rules = Rules.parse([
    (r'mlp/kernel', r'moe/mlp/kernel', 'expand_tile', 0, num_experts),
    (r'mlp/bias', r'moe/mlp/bias', 'expand_tile', 0, num_experts),
])
```

#### Scenario 3: Stacking Unscanned Layers

When converting multiple layer instances to a scanned representation:

```python
rules = Rules.parse([
    (r'layer_(\d+)/attention/kernel', r'scanned_layers/attention/kernel', 'stack', 0),
    (r'layer_(\d+)/mlp/kernel', r'scanned_layers/mlp/kernel', 'stack', 0),
])
```

#### Scenario 4: Resizing for Different Input Resolution

When fine-tuning a ViT with different image resolution:

```python
rules = Rules.parse([
    (r'posembed_input/pos_embedding', r'posembed_input/pos_embedding', 'vit_zoom'),
])
```

**Sources:** [vmoe/initialization/rules.py:52-121](), [vmoe/initialization/rules_test.py:40-143]()

## Distributed Execution Considerations

The zoom transformations (`ZoomTransformation` and `VitZoomTransformation`) handle distributed execution specially:

### Mesh-Aware Processing

```mermaid
graph TD
    SourceArray["Sharded Source Array"]
    GetMesh["Check thread_resources.env.physical_mesh"]
    MeshEmpty{"Mesh empty?"}
    ReplicateArray["Apply P() sharding<br/>(with_sharding_constraint)"]
    WrapShardMap["Wrap in shard_map<br/>in_specs=P(*None)<br/>out_specs=P(*None)"]
    DirectZoom["Direct pure_callback"]
    ZoomedArray["Zoomed Array"]
    
    SourceArray --> GetMesh
    GetMesh --> MeshEmpty
    MeshEmpty -->|Yes| DirectZoom
    MeshEmpty -->|No| ReplicateArray
    ReplicateArray --> WrapShardMap
    WrapShardMap --> ZoomedArray
    DirectZoom --> ZoomedArray
```

**Key Mechanisms:**
- **Mesh detection**: Uses `pxla.thread_resources.env.physical_mesh`
- **Replication**: Applies `P()` sharding constraint to replicate array across devices
- **shard_map wrapper**: Ensures scipy callback runs independently on each device
- **check_rep=False**: Allows replicated input/output in shard_map

This approach ensures compatibility with both single-device and distributed execution contexts while avoiding sharding-related issues with the scipy callback.

**Sources:** [vmoe/initialization/rules.py:295-317]()

## Implementation Details

### ShapeDtypeStruct Usage

Transformations store `target_shape_dtype` as a `jax.ShapeDtypeStruct` which includes:
- `shape`: Target array shape
- `dtype`: Target array dtype  
- `sharding`: Optional sharding specification (obtained via `get_array_sharding_or_default`)

This struct provides metadata needed for transformations without requiring the actual target array to exist.

**Sources:** [vmoe/initialization/rules.py:154-156](), [vmoe/initialization/rules.py:226-228]()

### FlaxStruct Integration

All `Transformation` classes inherit from `flax.struct.PyTreeNode`, making them compatible with JAX pytree operations. The `pytree_node` field specification controls which fields are included in JAX transformations:

- `pytree_node=True`: Array fields that should be transformed by JAX
- `pytree_node=False`: Metadata fields that remain constant

**Sources:** [vmoe/initialization/rules.py:226-228](), [vmoe/initialization/rules.py:235-281]()

### Compilation Compatibility

The zoom transformations use `jax.pure_callback` with `vmap_method='sequential'` to invoke scipy functions. This design allows:
- JIT compilation of functions containing zoom transformations
- Compatibility with pjit for distributed execution
- Proper handling of non-JAX operations (scipy) within JAX computation graphs

**Sources:** [vmoe/initialization/rules.py:298-304]()

---

**Sources:** [vmoe/initialization/rules.py:1-382](), [vmoe/initialization/rules_test.py:1-147]()

---

# Page: Evaluation Systems

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/configs/common_fewshot.py](vmoe/configs/common_fewshot.py)
- [vmoe/evaluate/evaluator.py](vmoe/evaluate/evaluator.py)
- [vmoe/evaluate/fewshot.py](vmoe/evaluate/fewshot.py)
- [vmoe/evaluate/fewshot_test.py](vmoe/evaluate/fewshot_test.py)

</details>



## Purpose and Scope

This document describes the evaluation infrastructure in VMoE, which provides two complementary approaches for assessing model performance: standard supervised evaluation on multiple datasets and few-shot transfer learning evaluation. These systems integrate with the training loop via periodic callbacks and report metrics to monitoring systems.

For information about the training loop orchestration, see [Training Loop and Orchestration](#4.1). For details on the data pipeline used by evaluators, see [Data Pipeline](#4.2).

## Overview

VMoE implements two distinct evaluation systems that run periodically during training:

1. **Standard Multi-Dataset Evaluation** - Evaluates models on multiple supervised learning benchmarks, computing accuracy and loss metrics
2. **Few-Shot Evaluation** - Assesses transfer learning capabilities by training linear classifiers on top of frozen representations with limited examples per class

Both systems inherit from `periodic_actions.PeriodicCallback` and execute at configurable intervals without blocking the training loop.

```mermaid
graph TB
    subgraph "Training Loop"
        TrainStep["train_step()<br/>Update parameters"]
        PeriodicHooks["Periodic Hooks<br/>PeriodicCallback"]
    end
    
    subgraph "Standard Evaluation"
        EvalMulti["EvaluateMultipleDatasets<br/>vmoe/evaluate/evaluator.py"]
        EvalStep["evaluate_step()<br/>Compute logits, loss, correct"]
        EvalState["EvalState<br/>num, sum_correct, sum_loss, rngs"]
    end
    
    subgraph "Few-Shot Evaluation"
        FewShot["FewShotPeriodicAction<br/>vmoe/evaluate/fewshot.py"]
        RepFn["_fewshot_step()<br/>Extract features"]
        LinearReg["_eig_fewshot_acc_fn()<br/>Ridge regression"]
    end
    
    subgraph "Output"
        Writer["MetricWriter<br/>write_scalars()"]
        Metrics["Metrics:<br/>prec@1, loss,<br/>fewshot/dataset/Nshot"]
    end
    
    TrainStep --> PeriodicHooks
    PeriodicHooks --> EvalMulti
    PeriodicHooks --> FewShot
    
    EvalMulti --> EvalStep
    EvalStep --> EvalState
    EvalState --> Writer
    
    FewShot --> RepFn
    RepFn --> LinearReg
    LinearReg --> Writer
    
    Writer --> Metrics
```

**Sources:** [vmoe/evaluate/evaluator.py:61-282](), [vmoe/evaluate/fewshot.py:52-225]()

## Integration with Training Loop

Both evaluation systems integrate with training through the CLU library's `PeriodicCallback` mechanism. They are instantiated during training initialization and called at each training step, but only execute when the configured conditions are met.

### Periodic Execution Configuration

Evaluators support three execution modes:

| Configuration Parameter | Description | Example |
|------------------------|-------------|---------|
| `every_steps` | Execute every N training steps | `every_steps=1000` |
| `every_secs` | Execute every N seconds | `every_secs=3600` |
| `on_steps` | Execute on specific step numbers | `on_steps=[10000, 20000, 50000]` |

These parameters are passed to the parent `PeriodicCallback` constructor at [vmoe/evaluate/evaluator.py:121-127]() and [vmoe/evaluate/fewshot.py:132-138]().

### Execution Flow

```mermaid
graph LR
    subgraph "Each Training Step"
        StepN["step = N"]
        CheckCondition{"Periodic condition<br/>satisfied?"}
        ContinueTrain["Continue training"]
        ExecuteEval["Execute evaluation"]
    end
    
    subgraph "Evaluation Execution"
        CompileCheck{"Compiled?"}
        Compile["Compile evaluation<br/>function"]
        RunEval["Run evaluation"]
        WriteMetrics["Write metrics"]
        Reset["Reset dataset<br/>iterator"]
    end
    
    StepN --> CheckCondition
    CheckCondition -->|No| ContinueTrain
    CheckCondition -->|Yes| ExecuteEval
    
    ExecuteEval --> CompileCheck
    CompileCheck -->|No| Compile
    CompileCheck -->|Yes| RunEval
    Compile --> RunEval
    RunEval --> WriteMetrics
    WriteMetrics --> Reset
    Reset --> ContinueTrain
```

**Sources:** [vmoe/evaluate/evaluator.py:61-127](), [vmoe/evaluate/fewshot.py:52-138]()

## Standard Multi-Dataset Evaluation

The `EvaluateMultipleDatasets` class implements standard supervised evaluation across multiple validation and test datasets. It compiles separate evaluation functions for each dataset and accumulates metrics across all examples.

### Architecture

```mermaid
graph TB
    subgraph "Initialization"
        ApplyFn["apply_fn<br/>Model.apply"]
        LossFn["loss_fn<br/>Compute per-example loss"]
        LabelPredFn["label_pred_fn<br/>Extract predictions"]
        Datasets["datasets: Dict[str, Iterator]<br/>Name -> DatasetIterator"]
    end
    
    subgraph "Compilation (Cached)"
        MakeEvalStep["make_eval_step_pjit()<br/>Create pjitted eval step"]
        CompileDataset["compile_for_dataset()<br/>Compile per dataset"]
        EvalStepPjit["eval_step_pjit<br/>Compiled function"]
    end
    
    subgraph "Evaluation Loop"
        InitState["make_eval_state_pjit()<br/>num=0, sum_correct=0,<br/>sum_loss=0"]
        EvaluateDataset["evaluate_dataset()<br/>Iterate batches"]
        EvaluateStep["evaluate_step()<br/>Update state"]
        FinalState["EvalState<br/>Accumulated metrics"]
    end
    
    subgraph "Metrics Computation"
        Precision["prec@1 = sum_correct / num"]
        Loss["loss = sum_loss / num"]
        Duration["duration_secs"]
    end
    
    ApplyFn --> MakeEvalStep
    LossFn --> MakeEvalStep
    LabelPredFn --> MakeEvalStep
    
    MakeEvalStep --> CompileDataset
    Datasets --> CompileDataset
    CompileDataset --> EvalStepPjit
    
    InitState --> EvaluateDataset
    EvalStepPjit --> EvaluateDataset
    EvaluateDataset --> EvaluateStep
    EvaluateStep --> FinalState
    
    FinalState --> Precision
    FinalState --> Loss
    FinalState --> Duration
```

**Sources:** [vmoe/evaluate/evaluator.py:61-224]()

### EvalState

The `EvalState` class accumulates statistics across batches:

```python
# From vmoe/evaluate/evaluator.py:46-58
class EvalState(flax.struct.PyTreeNode):
  num: int                    # Total number of valid examples
  sum_correct: int            # Sum of correct predictions
  sum_loss: float             # Sum of losses
  rngs: Dict[str, PRNGKey]    # PRNG states for stochastic evaluation
```

The state is updated at each evaluation step at [vmoe/evaluate/evaluator.py:240-258]():

| Field | Update Rule | Purpose |
|-------|-------------|---------|
| `num` | `+= sum(valid)` | Count valid examples (excludes fake padding) |
| `sum_correct` | `+= sum(valid * correct)` | Accumulate correct predictions |
| `sum_loss` | `+= sum(valid * loss)` | Accumulate loss values |
| `rngs` | `tree_rngs_split(rngs)` | Update PRNG keys for next batch |

**Sources:** [vmoe/evaluate/evaluator.py:46-58]()

### Compilation and Caching

To avoid repeated compilation overhead, `EvaluateMultipleDatasets` implements a caching mechanism at [vmoe/evaluate/evaluator.py:169-190]():

1. **Shape/dtype detection** - Extract dataset shapes at initialization using `pjit_utils.get_dataset_shape_dtype_struct()` at [vmoe/evaluate/evaluator.py:133-136]()
2. **Cached compilation** - Use `cachetools.cached()` decorator to compile once per unique dataset signature at [vmoe/evaluate/evaluator.py:169-170]()
3. **Performance metrics** - Record compilation time and FLOPS at [vmoe/evaluate/evaluator.py:182-189]()

When multiple datasets share the same shape/dtype, they reuse the same compiled function, significantly reducing compilation overhead.

**Sources:** [vmoe/evaluate/evaluator.py:133-190]()

### Evaluation Step Implementation

The core evaluation logic is in `evaluate_step()` at [vmoe/evaluate/evaluator.py:240-258]():

```mermaid
graph LR
    subgraph "Input"
        State["EvalState"]
        Params["params"]
        Images["images"]
        Labels["labels"]
        Valid["valid mask"]
    end
    
    subgraph "Computation"
        Split["tree_rngs_split()<br/>Split RNGs"]
        Apply["apply_fn()<br/>Compute logits"]
        ComputeLoss["loss_fn()<br/>Per-example loss"]
        MaskLoss["valid * loss<br/>Mask invalid examples"]
        ComputeCorrect["correct = valid * labels *<br/>one_hot(argmax(logits))"]
    end
    
    subgraph "Output"
        UpdateState["state.update()<br/>Accumulate metrics"]
    end
    
    State --> Split
    Split --> Apply
    Params --> Apply
    Images --> Apply
    
    Apply --> ComputeLoss
    Labels --> ComputeLoss
    ComputeLoss --> MaskLoss
    Valid --> MaskLoss
    
    Apply --> ComputeCorrect
    Labels --> ComputeCorrect
    Valid --> ComputeCorrect
    
    MaskLoss --> UpdateState
    ComputeCorrect --> UpdateState
    Split --> UpdateState
```

**Sources:** [vmoe/evaluate/evaluator.py:240-258]()

### Reported Metrics

For each dataset with name `{name}`, the following metrics are reported:

| Metric Key | Formula | Description |
|------------|---------|-------------|
| `{name}/prec@1` | `sum_correct / num` | Top-1 accuracy |
| `{name}/loss` | `sum_loss / num` | Average loss |
| `{name}/duration_secs` | Wall clock time | Evaluation duration |
| `{name}/compile_secs` | Wall clock time | Compilation duration (first eval only) |
| `{name}/step_flops_per_device` | Extracted from XLA | FLOPS per device (if available) |
| `{name}/step_seconds_per_device` | Extracted from XLA | Seconds per device (if available) |

**Sources:** [vmoe/evaluate/evaluator.py:182-217]()

## Few-Shot Evaluation

The `FewShotPeriodicAction` class implements few-shot transfer learning evaluation by training lightweight linear classifiers on frozen representations. This approach assesses how well learned representations transfer to new tasks with limited supervision.

### Overview

```mermaid
graph TB
    subgraph "Configuration"
        Datasets["datasets<br/>9 TFDS datasets"]
        Shots["shots<br/>[1, 5, 10, 25]"]
        L2Regs["l2_regs<br/>2^-10 to 2^19"]
        MainTask["main_task<br/>(imagenet, 10)"]
    end
    
    subgraph "Feature Extraction"
        ApplyFn["apply_fn()<br/>Model with num_classes=None"]
        TrainIter["Training split iterator"]
        TestIter["Test split iterator"]
        FewshotStep["_fewshot_step()<br/>Extract features + labels"]
        TrainFeats["Train features"]
        TestFeats["Test features"]
    end
    
    subgraph "Linear Regression"
        SelectExamples["Select N-shot examples<br/>per class"]
        Precompute["_precompute_cache()<br/>Eigen decomposition"]
        EigAcc["_eig_fewshot_acc_fn()<br/>Compute accuracy per L2"]
        Results["Results[shot, l2_reg]<br/>Accuracy values"]
    end
    
    subgraph "L2 Selection"
        FindBest["_find_best_l2_reg()<br/>Rank-based selection"]
        BestL2["Best L2 per shot"]
    end
    
    subgraph "Output"
        Metrics["Metrics:<br/>fewshot/{dataset}/{shot}shot<br/>fewshot/{shot}shot_best_l2<br/>0/{main_task}/{shot}shot"]
    end
    
    Datasets --> TrainIter
    Datasets --> TestIter
    ApplyFn --> FewshotStep
    TrainIter --> FewshotStep
    TestIter --> FewshotStep
    FewshotStep --> TrainFeats
    FewshotStep --> TestFeats
    
    TrainFeats --> SelectExamples
    Shots --> SelectExamples
    SelectExamples --> Precompute
    Precompute --> EigAcc
    L2Regs --> EigAcc
    TestFeats --> EigAcc
    EigAcc --> Results
    
    Results --> FindBest
    FindBest --> BestL2
    BestL2 --> Metrics
    MainTask --> Metrics
```

**Sources:** [vmoe/evaluate/fewshot.py:52-225]()

### FewShotState

The `FewShotState` class is simpler than `EvalState`, only managing PRNG keys:

```python
# From vmoe/evaluate/fewshot.py:48-49
class FewShotState(flax.struct.PyTreeNode):
  rngs: Dict[str, PRNGKey]
```

This state is created at [vmoe/evaluate/fewshot.py:151-164]() and updated during feature extraction.

**Sources:** [vmoe/evaluate/fewshot.py:48-49]()

### Few-Shot Datasets

The standard few-shot configuration includes 9 diverse datasets defined at [vmoe/configs/common_fewshot.py:31-41]():

| Dataset Key | TFDS Name | Train Split | Test Split | Domain |
|-------------|-----------|-------------|------------|--------|
| `birds` | `caltech_birds2011` | `train` | `test` | Fine-grained recognition |
| `caltech` | `caltech101` | `train` | `test` | Object categories |
| `cars` | `cars196:2.1.0` | `train` | `test` | Fine-grained recognition |
| `cifar100` | `cifar100` | `train` | `test` | Natural images |
| `col_hist` | `colorectal_histology` | `train[:2000]` | `train[2000:]` | Medical imaging |
| `dtd` | `dtd` | `train` | `test` | Textures |
| `imagenet` | `imagenet2012_subset/10pct` | `train` | `validation` | Natural images |
| `pets` | `oxford_iiit_pet` | `train` | `test` | Fine-grained recognition |
| `uc_merced` | `uc_merced` | `train[:1000]` | `train[1000:]` | Aerial imagery |

**Sources:** [vmoe/configs/common_fewshot.py:31-41]()

### Feature Extraction

Feature extraction is implemented in `_fewshot_step()` at [vmoe/evaluate/fewshot.py:280-291]():

```mermaid
graph LR
    subgraph "Input Batch"
        Images["images<br/>[B, H, W, C]"]
        Labels["labels<br/>[B]"]
        Valid["valid<br/>[B] mask"]
    end
    
    subgraph "Processing"
        SplitRNGs["tree_rngs_split()<br/>Update RNGs"]
        ApplyModel["apply_fn()<br/>Extract features"]
        Features["features<br/>[B, D]"]
    end
    
    subgraph "Output"
        NextState["FewShotState<br/>Updated RNGs"]
        FilterValid["Filter by valid mask"]
        ValidFeats["Valid features<br/>[N, D] where N <= B"]
        ValidLabels["Valid labels<br/>[N]"]
    end
    
    Images --> ApplyModel
    Labels --> FilterValid
    Valid --> FilterValid
    
    SplitRNGs --> ApplyModel
    SplitRNGs --> NextState
    
    ApplyModel --> Features
    Features --> FilterValid
    FilterValid --> ValidFeats
    FilterValid --> ValidLabels
```

The function is wrapped with `pjit` at [vmoe/evaluate/fewshot.py:332-350]() with `PartitionSpec()` for features, labels, and valid mask, ensuring each host receives a complete copy of all data.

**Sources:** [vmoe/evaluate/fewshot.py:280-291](), [vmoe/evaluate/fewshot.py:332-350]()

### Linear Regression with Ridge Regularization

The few-shot evaluation uses ridge regression (L2-regularized least squares) to train linear classifiers. The implementation at [vmoe/evaluate/fewshot.py:375-418]() uses eigen decomposition for efficient computation across multiple L2 values.

#### Mathematical Formulation

Given training features $X \in \mathbb{R}^{N \times D}$ and labels $Y \in \mathbb{R}^{N \times C}$ (one-hot encoded and scaled to {-1, 1}), ridge regression solves:

$$W^* = \arg\min_W ||XW - Y||^2 + \lambda ||W||^2$$

The solution depends on whether $N \geq D$ or $D > N$:

- **Case A** ($N \geq D$): $W^* = (X^T X + \lambda I)^{-1} X^T Y$
- **Case B** ($D > N$): $W^* = X^T (X X^T + \lambda I)^{-1} Y$

The implementation precomputes an eigen decomposition at [vmoe/evaluate/fewshot.py:408-415]() and reuses it for all L2 values at [vmoe/evaluate/fewshot.py:353-371]().

**Sources:** [vmoe/evaluate/fewshot.py:375-418](), [vmoe/evaluate/fewshot.py:353-371]()

### L2 Regularization Selection

The system explores a wide range of L2 regularization values (default: $2^{-10}$ to $2^{19}$) and selects the best value using a ranking-based approach at [vmoe/evaluate/fewshot.py:294-307]():

```mermaid
graph TB
    subgraph "Input"
        AllResults["all_results<br/>Dict[dataset_name]<br/> -> Dict[(shot, l2)] -> accuracy"]
        Shots["shots<br/>[1, 5, 10, 25]"]
        L2Regs["l2_regs<br/>[2^-10, ..., 2^19]"]
    end
    
    subgraph "Per Shot"
        ForEachShot["For each shot value"]
        ForEachDataset["For each dataset"]
        GetAccuracies["Get accuracies<br/>for all L2 values"]
        ComputeRanks["argsort(argsort(accuracies))<br/>Compute ranks"]
        AccumulateRanks["Accumulate ranks<br/>across datasets"]
    end
    
    subgraph "Selection"
        MeanRank["mean(ranks)<br/>Average rank per L2"]
        SelectBest["argmax(mean_rank)<br/>Best L2 value"]
        BestL2["best_l2[shot]"]
    end
    
    AllResults --> ForEachShot
    Shots --> ForEachShot
    ForEachShot --> ForEachDataset
    ForEachDataset --> GetAccuracies
    L2Regs --> GetAccuracies
    GetAccuracies --> ComputeRanks
    ComputeRanks --> AccumulateRanks
    AccumulateRanks --> MeanRank
    MeanRank --> SelectBest
    SelectBest --> BestL2
```

This ranking-based approach (inspired by the ATARI benchmark) prevents overfitting to any single dataset by selecting the L2 value that performs best on average across all tasks.

**Sources:** [vmoe/evaluate/fewshot.py:294-307]()

### Example Selection and Permutation

For each N-shot evaluation at [vmoe/evaluate/fewshot.py:244-256]():

1. Group training examples by class: `class_indices[c] = indices where tr_labels == c`
2. Permute indices within each class using `np.random.permutation()` with a deterministic seed
3. Select first N examples per class: `indices[:shot]`
4. Concatenate across all classes

The permutation seed at [vmoe/evaluate/fewshot.py:174-175]() is computed as:
```python
permute_seed = hash((seed, step, sub_seed) if seed_fold_in_step else (seed, sub_seed))
```

This ensures reproducible example selection while allowing variation across evaluation runs if `seed_fold_in_step=True`.

**Sources:** [vmoe/evaluate/fewshot.py:244-256](), [vmoe/evaluate/fewshot.py:174-175]()

### Multi-Seed Evaluation

The `seeds_per_step` parameter at [vmoe/evaluate/fewshot.py:66]() enables running few-shot evaluation with multiple random seeds in a single evaluation run. When `seeds_per_step > 1`:

- Each seed uses different PRNG states for feature extraction
- Each seed uses different example permutations
- Results are reported separately as `fewshot/{dataset}-seed-{i}/{shot}shot`
- Main task accuracy is averaged across all seeds at [vmoe/evaluate/fewshot.py:210-214]()

**Sources:** [vmoe/evaluate/fewshot.py:66](), [vmoe/evaluate/fewshot.py:172-184](), [vmoe/evaluate/fewshot.py:210-214]()

### Reported Metrics

Few-shot evaluation reports the following metrics:

| Metric Key | Description |
|------------|-------------|
| `fewshot/{dataset}/{shot}shot` | Accuracy using best L2 for given shot |
| `fewshot/{shot}shot_best_l2` | Best L2 regularization value for shot |
| `fewshot/{dataset}/duration_secs` | Evaluation time per dataset |
| `fewshot/duration_secs` | Total evaluation time |
| `0/{main_task_name}/{main_task_shot}shot` | Main task accuracy (for primary metric tracking) |

When using multiple seeds, dataset-specific metrics include the seed index: `fewshot/{dataset}-seed-{i}/{shot}shot`.

**Sources:** [vmoe/evaluate/fewshot.py:196-218]()

## Metric Writing and Monitoring

Both evaluation systems write metrics using CLU's `MetricWriter` interface. The metric writer is passed during initialization and receives scalar metrics via `write_scalars(step, metrics_dict)`.

### Timing and Performance Metrics

Both evaluators track timing information:

```mermaid
graph LR
    subgraph "EvaluateMultipleDatasets"
        EvalTime1["Record t0"]
        EvalDataset["evaluate_dataset()"]
        EvalTime2["Record t1"]
        EvalDuration["{name}/duration_secs = t1 - t0"]
    end
    
    subgraph "FewShotPeriodicAction"
        FewshotTime1["Record t0"]
        FewshotCompute["Compute all shots/L2s"]
        FewshotTime2["Record t1"]
        FewshotDuration["fewshot/duration_secs = t1 - t0"]
    end
    
    EvalTime1 --> EvalDataset
    EvalDataset --> EvalTime2
    EvalTime2 --> EvalDuration
    
    FewshotTime1 --> FewshotCompute
    FewshotCompute --> FewshotTime2
    FewshotTime2 --> FewshotDuration
```

**Sources:** [vmoe/evaluate/evaluator.py:204-212](), [vmoe/evaluate/fewshot.py:171-192]()

### Integration with ReportProgress

Both evaluators support optional integration with CLU's `ReportProgress` for enhanced monitoring:

```python
# From vmoe/evaluate/evaluator.py:219-223
if report_progress is None:
  return callback_fn
else:
  return report_progress.timed(
      report_progress_name, wait_jax_async_dispatch=False)(callback_fn)
```

This wraps the callback function with timing and progress reporting functionality.

**Sources:** [vmoe/evaluate/evaluator.py:219-223](), [vmoe/evaluate/fewshot.py:220-224]()

## Summary

The VMoE evaluation systems provide comprehensive model assessment through two complementary approaches:

| System | Class | Purpose | Key Metrics |
|--------|-------|---------|-------------|
| Standard | `EvaluateMultipleDatasets` | Multi-dataset supervised evaluation | `prec@1`, `loss` per dataset |
| Few-Shot | `FewShotPeriodicAction` | Transfer learning assessment | `{shot}shot` accuracy across 9 datasets |

Both systems:
- Integrate via `PeriodicCallback` for non-blocking evaluation
- Support flexible scheduling (`every_steps`, `every_secs`, `on_steps`)
- Use compiled `pjit` functions for efficient distributed execution
- Handle fake examples in padded batches via `VALID_KEY` masks
- Write metrics to CLU `MetricWriter` for monitoring
- Reset dataset iterators between evaluations for reproducibility

The standard evaluator focuses on direct task performance, while the few-shot evaluator assesses representation quality and generalization to new tasks with limited supervision.

**Sources:** [vmoe/evaluate/evaluator.py:1-282](), [vmoe/evaluate/fewshot.py:1-419]()

---

# Page: Multi-Dataset Evaluation

# Multi-Dataset Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/evaluate/evaluator.py](vmoe/evaluate/evaluator.py)
- [vmoe/train/trainer.py](vmoe/train/trainer.py)

</details>



## Purpose and Scope

This document covers the standard multi-dataset evaluation system in VMoE, implemented primarily through the `EvaluateMultipleDatasets` class. This system enables periodic evaluation of trained models across multiple validation/test datasets during training, computing standard supervised learning metrics such as precision@1 and loss.

For few-shot transfer learning evaluation, see [Few-Shot Evaluation](#7.2). For the overall training orchestration that integrates this evaluation system, see [Training Loop and Orchestration](#4.1).

**Sources:** [vmoe/evaluate/evaluator.py:1-282]()

## System Overview

The multi-dataset evaluation system is a periodic action that:
1. Compiles separate evaluation functions for each dataset (with caching)
2. Iterates through entire evaluation datasets
3. Accumulates statistics (number of examples, correct predictions, losses)
4. Computes and reports per-dataset metrics (precision@1, loss, duration)
5. Resets dataset iterators for subsequent evaluation runs

The system is designed to work efficiently with JAX's `pjit` for distributed evaluation and integrates seamlessly with the CLU periodic actions framework.

**Sources:** [vmoe/evaluate/evaluator.py:61-127](), [vmoe/train/trainer.py:168-199]()

## Core Components

### EvaluateMultipleDatasets

The `EvaluateMultipleDatasets` class extends `periodic_actions.PeriodicCallback` to provide periodic evaluation during training.

```mermaid
graph TB
    subgraph "Initialization"
        Init["EvaluateMultipleDatasets.__init__<br/>periodic_actions.PeriodicCallback"]
        MakeCallback["_make_callback_fn<br/>Creates evaluation callback"]
        MakeEvalStep["make_eval_step_pjit<br/>Creates pjitted eval function"]
    end
    
    subgraph "Callback Execution"
        Callback["callback_fn<br/>step, params, **kwargs"]
        CompileForDataset["compile_for_dataset<br/>@cachetools.cached"]
        MakeEvalState["make_eval_state_pjit<br/>Initialize EvalState"]
        EvaluateDataset["evaluate_dataset<br/>Iterate and accumulate"]
        WriteMetrics["metric_writer.write_scalars"]
    end
    
    subgraph "Evaluation Step"
        EvalStepPjit["eval_step_pjit<br/>pjit.pjit(evaluate_step)"]
        EvaluateStep["evaluate_step<br/>Single batch evaluation"]
        UpdateState["EvalState.update<br/>Accumulate metrics"]
    end
    
    Init --> MakeCallback
    MakeCallback --> MakeEvalStep
    MakeCallback --> Callback
    
    Callback --> CompileForDataset
    CompileForDataset --> EvalStepPjit
    Callback --> MakeEvalState
    Callback --> EvaluateDataset
    Callback --> WriteMetrics
    
    EvaluateDataset --> EvalStepPjit
    EvalStepPjit --> EvaluateStep
    EvaluateStep --> UpdateState
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `apply_fn` | `Callable` | Model's apply function (typically `model.apply`) |
| `loss_fn` | `Callable[[Array, Array], Array]` | Loss function taking (logits, labels) |
| `label_pred_fn` | `Callable[[Array], Array]` | Function to predict labels from logits |
| `datasets` | `Mapping[str, DatasetIterator]` | Named evaluation datasets |
| `metric_writer` | `metric_writers.MetricWriter` | CLU metric writer for reporting |
| `rng_keys` | `Sequence[str]` | PRNG keys required by model |
| `seed` | `int` | Seed for PRNG initialization (default: 0) |
| `every_steps` | `Optional[int]` | Evaluation frequency in steps |
| `every_secs` | `Optional[float]` | Evaluation frequency in seconds |
| `on_steps` | `Optional[Iterable[int]]` | Specific steps to evaluate on |

**Sources:** [vmoe/evaluate/evaluator.py:61-127]()

### EvalState

The `EvalState` is a `flax.struct.PyTreeNode` that maintains evaluation statistics across batches:

```mermaid
graph LR
    EvalState["EvalState<br/>flax.struct.PyTreeNode"]
    
    EvalState --> Num["num: int<br/>Total valid examples"]
    EvalState --> SumCorrect["sum_correct: int<br/>Sum of correct predictions"]
    EvalState --> SumLoss["sum_loss: float<br/>Sum of losses"]
    EvalState --> Rngs["rngs: Dict[str, PRNGKey]<br/>PRNG state"]
    
    EvalState --> Update["update(num, correct, loss, rngs)<br/>Accumulate statistics"]
```

The `update` method accumulates statistics across evaluation batches:

**Sources:** [vmoe/evaluate/evaluator.py:46-58]()

### Evaluation Functions

#### evaluate_step

The core evaluation step function that processes a single batch:

```mermaid
graph TD
    Input["evaluate_step<br/>state, params, images, labels, valid"]
    
    Input --> SplitRngs["utils.tree_rngs_split(state.rngs)"]
    SplitRngs --> ApplyFn["apply_fn({'params': params}, images, rngs)"]
    ApplyFn --> Logits["logits, _"]
    
    Logits --> ComputeLoss["loss_fn(logits, labels)"]
    ComputeLoss --> MaskLoss["valid * sum(loss)"]
    
    Logits --> PredLabels["label_pred_fn(logits)"]
    PredLabels --> ComputeCorrect["valid * labels * one_hot(pred)"]
    
    MaskLoss --> StateUpdate["state.update(num_valid, correct, loss, next_rngs)"]
    ComputeCorrect --> StateUpdate
    
    StateUpdate --> Output["Updated EvalState"]
```

The function:
1. Splits PRNG keys for the current step
2. Applies the model to get logits
3. Computes loss and masks invalid examples using the `valid` array
4. Predicts labels and computes correct predictions
5. Updates the `EvalState` with accumulated statistics

**Sources:** [vmoe/evaluate/evaluator.py:240-258]()

#### make_eval_step_pjit

Creates a `pjit`-compiled evaluation step function:

```python
# Conceptual structure from evaluator.py:266-281
def make_eval_step_pjit(apply_fn, loss_fn, label_pred_fn, out_shardings):
    eval_step_pjit = pjit.pjit(
        fun=functools.partial(evaluate_step, 
                             apply_fn=apply_fn,
                             loss_fn=loss_fn, 
                             label_pred_fn=label_pred_fn),
        out_shardings=out_shardings,
        donate_argnums=(0, 2, 3, 4))
    return eval_step_pjit
```

The `donate_argnums=(0, 2, 3, 4)` indicates that the `EvalState`, images, labels, and valid mask can be donated (reused) for memory efficiency.

**Sources:** [vmoe/evaluate/evaluator.py:266-281]()

#### evaluate_dataset

Orchestrates evaluation over an entire dataset:

```python
# From evaluator.py:226-237
def evaluate_dataset(eval_step_pjit, eval_state, dataset, params):
    for batch in dataset:
        eval_state = eval_step_pjit(eval_state, params, 
                                   batch['image'],
                                   batch['labels'], 
                                   batch[VALID_KEY])
    return tree_map(lambda x: x.block_until_ready(), eval_state)
```

The function ensures all computations complete with `block_until_ready()` before returning.

**Sources:** [vmoe/evaluate/evaluator.py:226-237]()

## Evaluation Workflow

### Complete Evaluation Pipeline

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant Hook as "EvaluateMultipleDatasets"
    participant Cache as "compile_for_dataset<br/>@cachetools.cached"
    participant Eval as "evaluate_dataset"
    participant Step as "eval_step_pjit"
    participant Writer as "MetricWriter"
    
    Train->>Hook: __call__(step, params=params)
    
    loop For each dataset
        Hook->>Cache: compile_for_dataset(name, params, step)
        alt First time for dataset
            Cache->>Cache: eval_step_pjit.lower(...).compile()
            Cache->>Writer: write_scalars(compile_secs, flops, seconds)
        end
        Cache-->>Hook: compiled eval_step_pjit
        
        Hook->>Hook: make_eval_state_pjit(seed)
        Hook->>Hook: get_dataset_iterator(dataset, mesh)
        
        Hook->>Eval: evaluate_dataset(eval_step_pjit, eval_state, dataset, params)
        loop For each batch
            Eval->>Step: eval_step_pjit(eval_state, params, image, labels, valid)
            Step-->>Eval: updated eval_state
        end
        Eval-->>Hook: final eval_state
        
        Hook->>Hook: compute metrics (prec@1, loss, duration)
        Hook->>Hook: dataset.reset()
    end
    
    Hook->>Writer: write_scalars(step, all_metrics)
```

**Sources:** [vmoe/evaluate/evaluator.py:192-223]()

### Metric Computation

After evaluating a dataset, metrics are computed as:

| Metric | Formula | Description |
|--------|---------|-------------|
| `{name}/prec@1` | `eval_state.sum_correct / eval_state.num` | Top-1 precision |
| `{name}/loss` | `eval_state.sum_loss / eval_state.num` | Average loss |
| `{name}/duration_secs` | `t1 - t0` | Evaluation duration |
| `{name}/compile_secs` | Compilation time | Only on first run |
| `{name}/step_flops_per_device` | From XLA HLO | Only on first run |
| `{name}/step_seconds_per_device` | From XLA HLO | Only on first run |

**Sources:** [vmoe/evaluate/evaluator.py:182-212]()

## Integration with Training

### Creating the Evaluation Hook

The evaluation hook is created in the training setup:

```mermaid
graph TB
    Config["config.evaluate<br/>ConfigDict"]
    CreateHook["create_evaluation_hook<br/>trainer.py:168-199"]
    
    Config --> CreateHook
    
    CreateHook --> OverrideConfig["override_base_config<br/>Apply model_overrides"]
    CreateHook --> CreateModel["create_flax_model<br/>deterministic=True"]
    CreateHook --> OnSteps["on_steps calculation<br/>first_step, train_steps"]
    CreateHook --> Constructor["EvaluateMultipleDatasets(...)"]
    
    OverrideConfig --> CreateModel
    CreateModel --> ApplyFn["apply_fn = model.apply"]
    ApplyFn --> Constructor
    OnSteps --> Constructor
    
    Constructor --> Hook["evaluation_hook<br/>PeriodicAction"]
    Constructor --> ModelConfig["model_config<br/>Used config"]
```

The `create_evaluation_hook` function:
1. Applies optional model overrides to the base configuration
2. Creates a deterministic version of the model
3. Sets up evaluation steps (always includes first and last training steps)
4. Constructs the `EvaluateMultipleDatasets` instance

**Sources:** [vmoe/train/trainer.py:168-199]()

### Hook Execution in Training Loop

```python
# Conceptual flow from trainer.py:822-831
for step, batch in zip(range(init_step + 1, train_steps + 1), tr_iter):
    train_state, metrics = train_step_pjit(train_state, 
                                          batch['image'],
                                          batch['labels'])
    # ... checkpoint and progress reporting ...
    
    evaluation_hook(step, params=train_state.params, **train_cost_fn(step))
```

The hook receives:
- `step`: Current training step
- `params`: Model parameters to evaluate
- Additional kwargs (e.g., training costs) to log alongside evaluation metrics

**Sources:** [vmoe/train/trainer.py:822-833]()

### Configuration Example

```python
# Typical configuration structure
config.evaluate = ml_collections.ConfigDict({
    'every_steps': 1000,           # Evaluate every 1000 steps
    'on_steps': [],                # Additional specific steps
    'model_overrides': None,       # Optional model config overrides
})

# Datasets are configured separately
config.dataset = {
    'train': {...},
    'validation': {...},
    'test': {...},
}
```

**Sources:** [vmoe/train/trainer.py:768-778]()

## Performance Optimizations

### Compilation Caching

The system uses `cachetools` to cache compiled evaluation functions per dataset:

```mermaid
graph TD
    CompileForDataset["compile_for_dataset<br/>@cachetools.cached"]
    
    Cache{{"Cache<br/>Key: dataset name"}}
    
    CompileForDataset --> CheckCache["Check cache by name"]
    CheckCache --> Cache
    
    Cache -->|Hit| Return["Return cached function"]
    Cache -->|Miss| Compile["eval_step_pjit.lower(...).compile()"]
    
    Compile --> Time["Measure compilation time"]
    Time --> GetStats["get_flops_and_seconds_per_device"]
    GetStats --> WriteMetrics["Write compile metrics"]
    WriteMetrics --> StoreCache["Store in cache"]
    StoreCache --> Return
```

The caching key is based solely on the dataset name, meaning:
- Each dataset is compiled once across all evaluation runs
- Recompilation occurs if the dataset name changes
- Different datasets with the same structure may be compiled separately

**Sources:** [vmoe/evaluate/evaluator.py:169-190]()

### Sharding Strategy

The evaluation state is replicated across all devices:

```python
# From evaluator.py:146-151
mesh = pxla.thread_resources.env.physical_mesh
sharding = jax.sharding.NamedSharding(mesh, PartitionSpec())
eval_state_dtype_struct = tree_map(
    lambda x: jax.ShapeDtypeStruct(x.shape, x.dtype, sharding=sharding),
    eval_state_dtype_struct)
```

The `PartitionSpec()` (empty) indicates full replication, which is appropriate for scalar accumulation.

**Sources:** [vmoe/evaluate/evaluator.py:146-156]()

### Array Donation

The evaluation step donates input arrays for memory efficiency:

```python
# From evaluator.py:273-280
eval_step_pjit = pjit.pjit(
    fun=...,
    out_shardings=out_shardings,
    donate_argnums=(0, 2, 3, 4))  # Donate: state, images, labels, valid
```

This allows JAX to reuse memory buffers during evaluation.

**Sources:** [vmoe/evaluate/evaluator.py:273-280]()

## Dataset Iterator Management

### Prefetching

Datasets are prefetched to devices using `pjit_utils.prefetch_to_device`:

```python
# From evaluator.py:261-263
def get_dataset_iterator(dataset, mesh):
    return pjit_utils.prefetch_to_device(iter(dataset), size=0, mesh=mesh)
```

The `size=0` indicates immediate prefetching without buffering.

**Sources:** [vmoe/evaluate/evaluator.py:261-263]()

### Valid Key Handling

The evaluation system uses the `VALID_KEY` from the input pipeline to distinguish real examples from padding:

```python
# In evaluate_step (evaluator.py:254)
loss = valid * jnp.sum(loss, axis=tuple(range(1, loss.ndim)))
correct = (valid[:, None] * labels * 
           jax.nn.one_hot(label_pred_fn(logits), labels.shape[1]))
num_valid = jnp.sum(valid, dtype=jnp.float32)
```

This ensures that fake examples added for even batch sizes (see [Data Pipeline](#4.2)) don't affect evaluation metrics.

**Sources:** [vmoe/evaluate/evaluator.py:254-258](), [vmoe/data/input_pipeline.py]()

### Iterator Reset

After each evaluation run, iterators are reset for the next evaluation:

```python
# From evaluator.py:214
dataset.reset()
```

This ensures each evaluation starts from the beginning of the dataset.

**Sources:** [vmoe/evaluate/evaluator.py:214]()

## Relationship to Few-Shot Evaluation

The multi-dataset evaluation system differs from few-shot evaluation (see [Few-Shot Evaluation](#7.2)) in several ways:

| Aspect | Multi-Dataset Evaluation | Few-Shot Evaluation |
|--------|-------------------------|---------------------|
| **Purpose** | Standard supervised evaluation | Transfer learning assessment |
| **Method** | Direct model prediction | Feature extraction + linear classifier |
| **Datasets** | Any validation/test datasets | 9 specific few-shot benchmarks |
| **Training** | No training during evaluation | Trains linear classifiers |
| **Metrics** | Precision@1, loss | Accuracy per shot count and L2 value |
| **Implementation** | `EvaluateMultipleDatasets` | `FewShotPeriodicAction` |

Both systems integrate with training via periodic actions and share the same `ReportProgress` infrastructure.

**Sources:** [vmoe/evaluate/evaluator.py:1-282](), [vmoe/evaluate/fewshot.py](), [vmoe/train/trainer.py:768-786]()

---

# Page: Few-Shot Evaluation

# Few-Shot Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/configs/common_fewshot.py](vmoe/configs/common_fewshot.py)
- [vmoe/evaluate/fewshot.py](vmoe/evaluate/fewshot.py)
- [vmoe/evaluate/fewshot_test.py](vmoe/evaluate/fewshot_test.py)

</details>



## Purpose and Scope

This document describes the few-shot evaluation system in VMoE, which assesses a model's transfer learning capabilities by training linear classifiers on top of frozen feature representations using limited labeled examples per class. This evaluation measures how well the learned representations generalize to new tasks with minimal supervision.

For standard supervised evaluation on full datasets, see [Multi-Dataset Evaluation](#7.1). For overall training orchestration including when evaluations are triggered, see [Training Loop and Orchestration](#4.1).

**Sources:** [vmoe/evaluate/fewshot.py:15-19]()

## System Overview

The few-shot evaluation system extracts feature representations from a pre-trained model, then trains lightweight linear classifiers with varying numbers of training examples per class (shots) and L2 regularization values. A ranking-based method selects the best L2 hyperparameter across multiple diverse datasets, avoiding overfitting to any single task.

```mermaid
graph TB
    subgraph "Integration Layer"
        PA["FewShotPeriodicAction<br/>(PeriodicCallback)"]
        TL["Training Loop"]
        MW["MetricWriter"]
    end
    
    subgraph "Feature Extraction"
        FS["FewShotState<br/>(PRNG management)"]
        FSS["_fewshot_step<br/>(apply model)"]
        CR["_compute_representation<br/>(iterate batches)"]
        RepFn["representation_fn<br/>(pjit-wrapped)"]
    end
    
    subgraph "Linear Regression"
        CFM["_compute_fewshot_metrics<br/>(orchestrator)"]
        PC["_precompute_cache<br/>(eigendecomposition)"]
        EFA["_eig_fewshot_acc_fn<br/>(predict & measure)"]
    end
    
    subgraph "Hyperparameter Selection"
        FBL["_find_best_l2_reg<br/>(ranking-based)"]
    end
    
    subgraph "Data Sources"
        DS["9 Few-Shot Datasets<br/>(birds, cars, cifar100, etc)"]
        GD["_get_datasets<br/>(cached loaders)"]
    end
    
    TL -->|"periodic trigger"| PA
    PA -->|"creates"| FS
    PA -->|"uses"| RepFn
    RepFn -->|"wraps"| FSS
    CR -->|"calls repeatedly"| RepFn
    PA -->|"calls per dataset"| CFM
    CFM -->|"extracts features"| CR
    CFM -->|"for each (shot, l2)"| PC
    PC -->|"cache to"| EFA
    EFA -->|"returns accuracy"| CFM
    CFM -->|"all results to"| FBL
    FBL -->|"best l2 values"| PA
    PA -->|"write metrics"| MW
    DS -->|"loaded by"| GD
    GD -->|"provides iterators"| CR
    
    style PA fill:#f9f9f9
    style CFM fill:#f9f9f9
    style FBL fill:#f9f9f9
```

**Sources:** [vmoe/evaluate/fewshot.py:52-225](), [vmoe/evaluate/fewshot.py:227-258]()

## Core Components

### FewShotPeriodicAction

The `FewShotPeriodicAction` class extends CLU's `PeriodicCallback` to execute few-shot evaluations at configured intervals during training. It manages dataset iterators, coordinates feature extraction and linear regression, and reports metrics.

**Key initialization parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `shots` | `Sequence[int]` | Number of training examples per class (e.g., [1, 5, 10, 25]) |
| `l2_regs` | `Sequence[float]` | L2 regularization values to explore (e.g., [2^-10, ..., 2^19]) |
| `datasets` | `Mapping[str, Tuple[str, str, str]]` | Maps name to (tfds_name, train_split, test_split) |
| `apply_fn` | `Callable` | Model's apply function for feature extraction |
| `rng_keys` | `Sequence[str]` | PRNG key names required by apply_fn |
| `seed` | `int` | Base seed for reproducibility |
| `seeds_per_step` | `int` | Number of independent evaluations per step |
| `main_task` | `Optional[Tuple[str, int]]` | (dataset_name, shot) to report separately |

**Sources:** [vmoe/evaluate/fewshot.py:52-138](), [vmoe/configs/common_fewshot.py:20-62]()

### FewShotState

A simple PyTree structure that manages PRNG keys for stochastic model operations during feature extraction:

```python
class FewShotState(flax.struct.PyTreeNode):
  rngs: Dict[str, PRNGKey]
```

The state is created at the beginning of each evaluation run and updated after each batch to ensure proper PRNG key splitting.

**Sources:** [vmoe/evaluate/fewshot.py:48-50](), [vmoe/evaluate/fewshot.py:154-164]()

## Evaluation Workflow

The complete few-shot evaluation workflow proceeds in four main stages:

```mermaid
graph LR
    subgraph "Stage 1: Initialization"
        S1A["Create FewShotState<br/>(seed + fold_in)"]
        S1B["Load train/test datasets<br/>(_get_datasets)"]
    end
    
    subgraph "Stage 2: Feature Extraction"
        S2A["Iterate train batches<br/>(_compute_representation)"]
        S2B["Apply model<br/>(_fewshot_step)"]
        S2C["Accumulate features/labels<br/>(filter by VALID_KEY)"]
        S2D["Repeat for test batches"]
    end
    
    subgraph "Stage 3: Linear Regression"
        S3A["Permute & sample k-shot<br/>(per class)"]
        S3B["Precompute cache<br/>(whitening + eigendecomp)"]
        S3C["For each l2_reg<br/>(solve regression)"]
        S3D["Compute test accuracy<br/>(_eig_fewshot_acc_fn)"]
    end
    
    subgraph "Stage 4: Selection & Reporting"
        S4A["Find best L2<br/>(_find_best_l2_reg)"]
        S4B["Write metrics<br/>(per dataset, per shot)"]
    end
    
    S1A --> S2A
    S1B --> S2A
    S2A --> S2B
    S2B --> S2C
    S2C --> S2D
    S2D --> S3A
    S3A --> S3B
    S3B --> S3C
    S3C --> S3D
    S3D --> S4A
    S4A --> S4B
```

**Sources:** [vmoe/evaluate/fewshot.py:166-224](), [vmoe/evaluate/fewshot.py:227-258]()

### Stage 1: Initialization

The callback function creates a `FewShotState` with appropriately seeded PRNG keys:

```python
make_fewshot_state_pjit(seed, sub_seed, step)
```

This function is wrapped with `pjit` to ensure proper device placement. If `seed_fold_in_step` is enabled, the step number is folded into the seed for different randomness at each evaluation checkpoint.

**Sources:** [vmoe/evaluate/fewshot.py:154-164]()

### Stage 2: Feature Extraction

The `_compute_representation` function extracts features from all batches:

**Process:**
1. Iterate through dataset batches
2. Call `representation_fn` (pjit-wrapped `_fewshot_step`) on each batch
3. Filter examples using `VALID_KEY` to exclude fake padding examples
4. Accumulate features and labels as NumPy arrays
5. Concatenate all batches

The `_fewshot_step` function applies the model and manages PRNG state:

```python
def _fewshot_step(state, variables, images, label, valid, apply_fn):
  rngs, next_rngs = vmoe.utils.tree_rngs_split(state.rngs)
  features, _ = apply_fn(variables, images, rngs=rngs)
  return FewShotState(rngs=next_rngs), features, label, valid
```

**Sources:** [vmoe/evaluate/fewshot.py:260-278](), [vmoe/evaluate/fewshot.py:280-292](), [vmoe/evaluate/fewshot.py:332-350]()

### Stage 3: Linear Regression with Ridge Regularization

For each (shot, l2_reg) combination, the system trains a linear classifier using efficient eigendecomposition:

**Sampling k-shot examples:**
```python
class_indices = [rng.permutation(np.where(tr_labels == c)[0]) for c in range(num_classes)]
all_idx = [indices[:shot] for indices in class_indices]
```

**Precomputation for efficiency:**

The `_precompute_cache` function computes an eigendecomposition once per shot value, enabling rapid evaluation of multiple L2 values:

```mermaid
graph TD
    Input["Input: x (features), y (labels)"]
    Whiten["Whiten features<br/>(mean=0, std=1)"]
    AddBias["Add bias feature<br/>(constant=100.0)"]
    OneHot["One-hot labels → {-1, +1}"]
    Branch{"N ≥ D?"}
    PathA["Compute x^T x<br/>(D × D matrix)"]
    PathB["Compute x x^T<br/>(N × N matrix)"]
    EigA["eigs, Q = eigh(x^T x)"]
    EigB["eigs, Q = eigh(x x^T)"]
    CacheA["lhs = Q<br/>rhs = Q^T (x^T y)"]
    CacheB["lhs = x^T Q<br/>rhs = Q^T y"]
    Cache["Return: eigs, lhs, rhs<br/>mean, std"]
    
    Input --> Whiten
    Whiten --> AddBias
    AddBias --> OneHot
    OneHot --> Branch
    Branch -->|"Yes (more points)"| PathA
    Branch -->|"No (more dims)"| PathB
    PathA --> EigA
    PathB --> EigB
    EigA --> CacheA
    EigB --> CacheB
    CacheA --> Cache
    CacheB --> Cache
```

The algorithm chooses between two equivalent formulations based on whether the number of points (N) exceeds the dimensionality (D):
- **N ≥ D:** Compute eigendecomposition of x^T x (D × D)
- **D > N:** Compute eigendecomposition of x x^T (N × N)

Both yield the same solution but optimize computational efficiency.

**Sources:** [vmoe/evaluate/fewshot.py:375-418]()

### Computing Accuracy for Each L2 Value

The `_eig_fewshot_acc_fn` uses the precomputed cache to rapidly solve the ridge regression for any L2 value:

**Mathematical formulation:**
```
w = lhs * diag(1 / (eigs + l2_reg)) * rhs
predictions = argmax(x_test @ w, axis=1)
accuracy = mean(predictions == y_test)
```

This approach avoids recomputing matrix inversions for each L2 value, making it efficient to explore a large grid of regularization parameters.

**Sources:** [vmoe/evaluate/fewshot.py:353-372]()

## Dataset Configuration

### Standard Few-Shot Datasets

The system evaluates on 9 diverse datasets by default:

| Dataset | TFDS Name | Task Type | Train Split | Test Split |
|---------|-----------|-----------|-------------|------------|
| birds | caltech_birds2011 | Fine-grained recognition | train | test |
| caltech | caltech101 | Object classification | train | test |
| cars | cars196:2.1.0 | Fine-grained recognition | train | test |
| cifar100 | cifar100 | Natural images | train | test |
| col_hist | colorectal_histology | Medical imaging | train[:2000] | train[2000:] |
| dtd | dtd | Texture classification | train | test |
| imagenet | imagenet2012_subset/10pct | Natural images | train | validation |
| pets | oxford_iiit_pet | Fine-grained recognition | train | test |
| uc_merced | uc_merced | Aerial imagery | train[:1000] | train[1000:] |

**Sources:** [vmoe/configs/common_fewshot.py:31-41]()

### Dataset Loading and Preprocessing

Datasets are loaded with caching to avoid redundant I/O:

```python
@cachetools.cached(cache={})
def _get_dataset(name: str, split: str) -> DatasetIterator:
  return vmoe.data.input_pipeline.get_dataset(
      variant='fewshot', name=name, split=split, **dataset_kwargs)
```

Standard preprocessing pipeline:
1. Decode images
2. Resize to 256×256
3. Central crop to 224×224
4. Normalize to [-1, 1] range
5. Keep only 'image' and 'label' keys

**Sources:** [vmoe/evaluate/fewshot.py:310-329](), [vmoe/configs/common_fewshot.py:43-46]()

## L2 Regularization Selection Strategy

The `_find_best_l2_reg` function uses a **ranking-based selection** approach to choose L2 values that generalize across all datasets:

```mermaid
graph TD
    Input["Input: all_results<br/>(dict of accuracies)"]
    Loop["For each shot value"]
    InitRanks["reg_ranks = []"]
    PerDataset["For each dataset's results"]
    GetAccs["reg_accus = [acc for each l2]"]
    Rank["ranks = argsort(argsort(reg_accus))"]
    Append["Append ranks to reg_ranks"]
    Mean["mean_ranks = mean(reg_ranks, axis=0)"]
    Best["best_l2 = l2_regs[argmax(mean_ranks)]"]
    Output["Return: {shot: best_l2}"]
    
    Input --> Loop
    Loop --> InitRanks
    InitRanks --> PerDataset
    PerDataset --> GetAccs
    GetAccs --> Rank
    Rank --> Append
    Append --> PerDataset
    PerDataset --> Mean
    Mean --> Best
    Best --> Output
```

**Ranking mechanism:**
1. For each dataset, rank the L2 values by accuracy (0 = worst, len(l2_regs)-1 = best)
2. Average ranks across all datasets
3. Select the L2 value with the highest average rank

This approach is inspired by the ATARI benchmark's single-hyperparameter philosophy and the BiT-HyperRule. It avoids overfitting to any single dataset while eliminating the need for per-task cross-validation.

**Sources:** [vmoe/evaluate/fewshot.py:294-307]()

## Integration with Training Loop

### Periodic Execution

The `FewShotPeriodicAction` integrates with the training loop as a periodic callback:

```python
periodic_action = FewShotPeriodicAction(
    every_steps=25_000,  # Evaluate every 25k steps
    # or
    every_secs=3600,     # Evaluate every hour
    # or
    on_steps=[10000, 50000, 100000],  # Evaluate at specific steps
    ...
)

# In training loop
periodic_action(step=step, variables=train_state.params)
```

**Sources:** [vmoe/evaluate/fewshot.py:52-138]()

### Multiple Seeds Per Step

To reduce variance in few-shot results, the system supports multiple independent evaluations per checkpoint:

```python
seeds_per_step=3  # Run 3 independent evaluations with different seeds
```

When `seeds_per_step > 1`:
- Each dataset is evaluated multiple times with different PRNG seeds
- Results are reported separately (e.g., `fewshot/birds-seed-0/5shot`, `fewshot/birds-seed-1/5shot`)
- The main task metric is averaged across all seeds

**Sources:** [vmoe/evaluate/fewshot.py:172-214](), [vmoe/configs/common_fewshot.py:60-61]()

## Metrics Output

The system writes comprehensive metrics to the `MetricWriter`:

### Per-Shot Best L2 Values
```
fewshot/1shot_best_l2: 0.0078125
fewshot/5shot_best_l2: 0.03125
fewshot/10shot_best_l2: 0.125
fewshot/25shot_best_l2: 0.5
```

### Per-Dataset Per-Shot Accuracy
```
fewshot/birds/1shot: 0.342
fewshot/birds/5shot: 0.573
fewshot/birds/10shot: 0.654
fewshot/birds/25shot: 0.721
...
```

### Main Task Metric (Optional)
```
0/imagenet/10shot: 0.683
```

When a `main_task` is specified (e.g., `('imagenet', 10)`), its accuracy is reported with a configurable prefix (default `'0'`), making it easy to track in monitoring dashboards alongside the primary training task.

### Duration Metrics
```
fewshot/duration_secs: 245.3
fewshot/birds/duration_secs: 28.7
fewshot/caltech/duration_secs: 31.2
...
```

**Sources:** [vmoe/evaluate/fewshot.py:194-218](), [vmoe/configs/common_fewshot.py:51-52]()

## PJIT Compilation for Distributed Execution

All computational functions are wrapped with `pjit` for efficient distributed execution:

### Feature Extraction Function

```python
fewshot_step_pjit = jax.experimental.pjit.pjit(
    functools.partial(_fewshot_step, apply_fn=apply_fn),
    out_shardings=(
        state_axis_resources,  # FewShotState
        PartitionSpec(),       # features (replicated)
        PartitionSpec(),       # labels (replicated)
        PartitionSpec(),       # valid (replicated)
    ),
)
```

Features, labels, and valid masks are **not partitioned** (using `PartitionSpec()`) to ensure each host receives a complete copy of all data. This is necessary for the subsequent CPU-based linear regression.

**Sources:** [vmoe/evaluate/fewshot.py:332-350]()

### Linear Regression on CPU

The eigendecomposition and accuracy computation run on CPU to avoid consuming TPU/GPU memory:

```python
@functools.partial(jax.jit, backend='cpu')
def _precompute_cache(x, y, num_classes):
  ...

@functools.partial(jax.jit, backend='cpu')
def _eig_fewshot_acc_fn(cache, x_test, y_test, l2_reg):
  ...
```

This design decision prevents few-shot evaluation from interfering with training memory requirements.

**Sources:** [vmoe/evaluate/fewshot.py:353-354](), [vmoe/evaluate/fewshot.py:375-376]()

## Configuration Example

A typical few-shot evaluation configuration:

```python
config.fewshot = common_fewshot.get_fewshot(
    batch_size=512,
    resize_resolution=256,
    target_resolution=224,
    every_steps=25_000,
    seeds_per_step=1,
)

# Override to use pre-logit features
config.fewshot.model_overrides.num_classes = None

# Customize datasets
config.fewshot.datasets = {
    'imagenet': ('imagenet2012_subset/10pct', 'train', 'validation'),
    'cifar100': ('cifar100', 'train', 'test'),
}

# Customize shots and L2 grid
config.fewshot.shots = [1, 5, 10, 25]
config.fewshot.l2_regs = [2.**i for i in range(-10, 20)]

# Specify main task for dashboard monitoring
config.fewshot.main_task = ('imagenet', 10)
```

**Sources:** [vmoe/configs/common_fewshot.py:20-62]()

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/serialization.py](vmoe/checkpoints/serialization.py)
- [vmoe/checkpoints/serialization_test.py](vmoe/checkpoints/serialization_test.py)
- [vmoe/checkpoints/types.py](vmoe/checkpoints/types.py)
- [vmoe/utils.py](vmoe/utils.py)
- [vmoe/utils_test.py](vmoe/utils_test.py)

</details>



## Purpose and Scope

This page documents utility modules and support systems that provide foundational functionality across the VMoE codebase. These include general-purpose helper functions for PRNG management, safe iteration, string parsing, and performance analysis ([vmoe/utils.py]()), as well as a custom serialization system for checkpoint-specific data types ([vmoe/checkpoints/serialization.py]()).

For checkpoint saving/loading mechanics, see [Sharded Checkpoints](#6.1). For parameter transformation during initialization, see [Parameter Mapping Rules](#6.3). For distributed computing utilities, see [Mesh and Partitioning](#5.1).

---

## General Utilities

The [vmoe/utils.py]() module provides general-purpose utility functions used throughout the codebase, organized into several categories: PRNG management, safe iteration, callable parsing, and performance analysis.

### Utility Functions Overview

```mermaid
graph TB
    subgraph "PRNG Management"
        MakeRngs["make_rngs()<br/>Create dict of PRNG keys"]
        TreeRngsSplit["tree_rngs_split()<br/>Split PyTree of keys"]
    end
    
    subgraph "Safe Iteration"
        SafeZipIter["SafeZipIterator<br/>Class ensuring equal lengths"]
        SafeZip["safe_zip()<br/>Returns SafeZipIterator"]
        SafeMap["safe_map()<br/>Map with length check"]
    end
    
    subgraph "String Processing"
        ParseCall["parse_call()<br/>String to callable conversion"]
        MatchFn["make_match_fn_from_regex_list()<br/>Create regex matcher"]
    end
    
    subgraph "Miscellaneous"
        MultiplyNoNan["multiply_no_nan()<br/>Safe multiplication"]
        PartialClass["partialclass()<br/>Subclass with partial args"]
        GetFlops["get_flops_and_seconds_per_device()<br/>Performance metrics"]
    end
    
    MakeRngs -->|"seed: int"| Dict["Dict[str, PRNGKey]"]
    TreeRngsSplit -->|"num_splits"| Tuple["Tuple of PyTrees"]
    
    SafeZipIter -->|"raises"| Error["SafeZipIteratorError<br/>if lengths differ"]
    SafeZip -->|"uses"| SafeZipIter
    SafeMap -->|"uses"| SafeZipIter
    
    ParseCall -->|"returns"| CallableTuple["(callable, args, kwargs)"]
    MatchFn -->|"returns"| MatchFnOut["Callable[[str], bool]"]
    
    GetFlops -->|"compiled_fn"| CostAnalysis["(flops, seconds)<br/>from XLA"]
```

**Utility Functions and Their Roles**

Sources: [vmoe/utils.py:1-190]()

### PRNG Management

The codebase provides utilities for managing JAX PRNG keys, which are essential for reproducible random operations in training and evaluation.

#### make_rngs

Creates a dictionary of PRNG keys from a seed value. Used during initialization to create separate random number streams for different purposes (e.g., 'params', 'dropout', 'gating').

```python
# Usage example
rngs = make_rngs(('params', 'dropout'), seed=42)
# Returns: {'params': PRNGKey(...), 'dropout': PRNGKey(...)}
```

**Implementation:** [vmoe/utils.py:43-47]()

#### tree_rngs_split

Splits a PyTree of PRNG keys into multiple PyTrees, maintaining the tree structure. This is used when multiple independent random operations need to be performed while preserving PRNG state organization.

```python
# Usage example
rngs = {'params': key1, 'dropout': key2}
rng1, rng2 = tree_rngs_split(rngs, num_splits=2)
# Each output has the same structure: {'params': ..., 'dropout': ...}
```

**Implementation:** [vmoe/utils.py:168-173]()

Sources: [vmoe/utils.py:43-47](), [vmoe/utils.py:168-173]()

### Safe Iteration Utilities

The safe iteration utilities ensure that all iterables being zipped have the same length, raising an error if they don't. This prevents silent bugs where mismatched iterator lengths could lead to data loss.

#### SafeZipIterator

A class that implements lazy zip over multiple iterators, enforcing equal lengths. When one iterator is exhausted before others, it raises `SafeZipIteratorError`.

**Key Methods:**
- `__init__(*iterators)`: Initializes with multiple iterators
- `__next__()`: Returns tuple of next elements, raises `SafeZipIteratorError` if lengths differ

**Implementation:** [vmoe/utils.py:130-156]()

#### safe_zip and safe_map

Convenience functions that use `SafeZipIterator`:

- `safe_zip(*iterables)`: Returns a `SafeZipIterator` instance
- `safe_map(f, *iterables)`: Applies function `f` to tuples from `SafeZipIterator`

**Usage Example:**
```python
# This will raise SafeZipIteratorError
try:
    list(safe_zip([1, 2], ['a']))  # Different lengths
except SafeZipIteratorError:
    print("Caught mismatched lengths")

# This works
list(safe_zip([1, 2], ['a', 'b']))  # [(1, 'a'), (2, 'b')]
```

Sources: [vmoe/utils.py:126-166](), [vmoe/utils_test.py:71-88]()

### String-to-Callable Conversion

#### parse_call

Parses a string representing a function or class call, returning the callable object along with positional and keyword arguments. This enables configuration-driven callable creation.

```mermaid
graph LR
    Input["String Input<br/>Examples"]
    ParseCall["parse_call()"]
    Output["Output Tuple"]
    
    Input -->|"'foo'"| ParseCall
    Input -->|"'foo(25)'"| ParseCall
    Input -->|"'foo.bar.baz'"| ParseCall
    Input -->|"'module.Class(x=1)'"| ParseCall
    
    ParseCall --> Output
    Output -->|"(callable, args, kwargs)"| Usage["Usage:<br/>callable(*args, **kwargs)"]
    
    ParseCall -.->|"uses"| AST["ast.parse()<br/>ast.literal_eval()"]
    ParseCall -.->|"uses"| Import["importlib.import_module()"]
```

**Parsing Rules:**
1. Simple name: `'foo'` → `(module.foo, (), {})`
2. Call with args: `'foo(25)'` → `(module.foo, (25,), {})`
3. Dotted path: `'foo.bar.baz'` → `(foo.bar.baz, (), {})`
4. Full call: `'foo(1, x=2)'` → `(module.foo, (1,), {'x': 2})`

**Restrictions:**
- No nested calls (e.g., `'foo().bar()'` not allowed)
- Arguments must be Python literals (parsed via `ast.literal_eval`)

**Implementation:** [vmoe/utils.py:59-109]()

Sources: [vmoe/utils.py:59-109](), [vmoe/utils_test.py:25-43]()

### Performance Analysis

#### get_flops_and_seconds_per_device

Extracts FLOPs and optimal execution time from a compiled JAX function's cost analysis. Returns `None` for values that are unavailable or negative (common on GPU platforms).

**Returns:** `Tuple[float | None, float | None]`
- `flops_per_device`: Floating-point operations per device
- `seconds_per_device`: Optimal execution time per device

**Implementation:** [vmoe/utils.py:27-40]()

### Miscellaneous Utilities

#### multiply_no_nan

Safely multiplies two arrays, returning 0 when `x` is 0, even if `y` is NaN or infinite. Provides safe gradients. Equivalent to `tf.math.multiply_no_nan`.

**Implementation:** [vmoe/utils.py:50-56]()

#### partialclass

Creates a subclass with partial application of constructor arguments. Similar to `functools.partial` but for classes.

```python
@dataclasses.dataclass
class Config:
    learning_rate: float
    batch_size: int

# Create subclass with pre-set learning_rate
FixedLRConfig = partialclass(Config, learning_rate=0.001)
config = FixedLRConfig(batch_size=256)
# config.learning_rate == 0.001, config.batch_size == 256
```

**Implementation:** [vmoe/utils.py:112-123]()

#### make_match_fn_from_regex_list

Creates a function that returns `True` if a string matches any regex in a list. Used for pattern matching in parameter rules and configuration.

**Implementation:** [vmoe/utils.py:176-189]()

Sources: [vmoe/utils.py:27-40](), [vmoe/utils.py:50-56](), [vmoe/utils.py:112-123](), [vmoe/utils.py:176-189]()

---

## Custom Type Serialization

The serialization system extends Flax's msgpack-based serialization to support custom checkpoint types. This enables efficient serialization of sparse array representations and checkpoint metadata.

### Architecture Overview

```mermaid
graph TB
    subgraph "High-Level API"
        ToBytes["to_bytes()<br/>PyTree → bytes"]
        FromBytes["from_bytes()<br/>bytes → PyTree"]
    end
    
    subgraph "Mid-Level API"
        MsgpackSerialize["msgpack_serialize()<br/>Chunking + encoding"]
        MsgpackRestore["msgpack_restore()<br/>Decoding + unchunking"]
    end
    
    subgraph "Low-Level Encoders"
        ExtPack["_msgpack_ext_pack()<br/>Custom type encoder"]
        ExtUnpack["_msgpack_ext_unpack()<br/>Custom type decoder"]
    end
    
    subgraph "Custom Types"
        Slice["Slice<br/>Hashable slice"]
        SliceNd["SliceNd<br/>Multi-axis slice"]
        SliceNdArray["SliceNdArray<br/>Array of SliceNd"]
        ArrayChunks["ArrayChunks<br/>Chunked arrays"]
        LazyArrayChunks["LazyArrayChunks<br/>Lazy chunking"]
        IndexInfo["IndexInfo<br/>Checkpoint metadata"]
        ShapedArray["ShapedArray<br/>JAX shape info"]
    end
    
    ToBytes -->|"uses"| ToStateDict["to_state_dict()"]
    ToStateDict --> MsgpackSerialize
    MsgpackSerialize --> ExtPack
    
    FromBytes -->|"uses"| FromStateDict["from_state_dict()"]
    MsgpackRestore --> FromStateDict
    ExtUnpack --> MsgpackRestore
    
    ExtPack -.->|"encodes"| Slice
    ExtPack -.->|"encodes"| SliceNd
    ExtPack -.->|"encodes"| SliceNdArray
    ExtPack -.->|"encodes"| ArrayChunks
    ExtPack -.->|"encodes"| LazyArrayChunks
    ExtPack -.->|"encodes"| IndexInfo
    ExtPack -.->|"encodes"| ShapedArray
    
    ExtUnpack -.->|"decodes"| Slice
    ExtUnpack -.->|"decodes"| SliceNd
    ExtUnpack -.->|"decodes"| SliceNdArray
    ExtUnpack -.->|"decodes"| ArrayChunks
    ExtUnpack -.->|"decodes"| IndexInfo
    ExtUnpack -.->|"decodes"| ShapedArray
```

**Serialization System Architecture**

Sources: [vmoe/checkpoints/serialization.py:1-314]()

### Serializable Custom Types

The serialization system supports the following custom types defined in [vmoe/checkpoints/types.py]():

| Type | Purpose | Key Properties |
|------|---------|----------------|
| `Slice` | Hashable, comparable slice object | Supports equality, hashing, ordering |
| `SliceNd` | Tuple of `Slice` for multi-axis slicing | Immutable, supports `chunk(array)` |
| `SliceNdArray` | NumPy array of `SliceNd` elements | Supports reshape, tiling |
| `ArrayChunks` | Container for chunked array data | Maps array IDs to chunks + slices |
| `LazyArrayChunks` | Lazy version avoiding data copies | Delays slicing until serialization |
| `IndexInfo` | Checkpoint metadata | Global shape, slices, shard indices |
| `ShapedArray` | JAX shape/dtype information | Used in checkpoint metadata |

#### Slice

A hashable and comparable wrapper around Python's `slice` object. Unlike built-in slices, `Slice` can be used in sets and as dictionary keys.

**Constructor Patterns:**
```python
Slice()              # slice(None)
Slice(5)             # slice(5)
Slice(2, 5)          # slice(2, 5)
Slice(2, 5, 2)       # slice(2, 5, 2)
Slice(slice(2, 5))   # From existing slice
```

**Properties:**
- `.start`, `.stop`, `.step`: Access slice components
- `.slice`: Returns underlying `slice` object
- `.tuple`: Returns `(start, stop, step)` tuple

**Implementation:** [vmoe/checkpoints/types.py:31-84]()

#### SliceNd

A tuple of `Slice` objects for slicing multi-dimensional arrays. Immutable and provides a `chunk(array)` method to apply the slices.

```python
# Create multi-axis slice
slice_nd = SliceNd(Slice(0, 10), Slice(5, 15), Slice(None))

# Apply to array
chunk = slice_nd.chunk(array)
# Equivalent to: array[0:10, 5:15, :]
```

**Implementation:** [vmoe/checkpoints/types.py:86-102]()

#### SliceNdArray

A NumPy array where each element is a `SliceNd`. Used to represent complex slicing patterns across multiple chunks.

**Creation Methods:**
```python
# From sequence
slices = [SliceNd(Slice(0, 5)), SliceNd(Slice(5, 10))]
slice_array = SliceNdArray.create(slices, shape=(2,))

# With tiling
slice_array = SliceNdArray.create(slices, tile=(2, 3))
```

**Implementation:** [vmoe/checkpoints/types.py:104-126]()

Sources: [vmoe/checkpoints/types.py:31-126]()

### Array Chunking Types

#### ArrayChunks

Stores chunks of one or more arrays, where each array is identified by an integer ID. A "chunk" is the result of slicing an array.

**Structure:**
- `chunks: Dict[int, List[Array]]` - Maps array IDs to chunks
- `global_slices: Dict[int, List[SliceNd]]` - Maps IDs to corresponding slices

**Methods:**
- `add(index, chunk, global_slice)`: Add a chunk
- `has_index(index)`: Check if array ID exists
- `iter_chunks(index)`: Iterate over `(chunk, global_slice)` pairs

**Usage Pattern:**
```python
array_chunks = ArrayChunks()
array_chunks.add(0, chunk_data, SliceNd(Slice(0, 100)))
array_chunks.add(0, chunk_data2, SliceNd(Slice(100, 200)))

for chunk, global_slice in array_chunks.iter_chunks(0):
    # Process each chunk
    pass
```

**Implementation:** [vmoe/checkpoints/types.py:133-163]()

#### LazyArrayChunks

A lazy version of `ArrayChunks` that avoids creating chunk copies during construction. Instead, it stores references to the original array along with local and global slices, performing the actual slicing during iteration or serialization.

**Structure:**
- `chunks: Dict[int, List[Tuple[Array, SliceNd, SliceNd]]]`
  - Each tuple: `(array, local_slice, global_slice)`

**Benefit:** Reduces memory overhead by not duplicating data until necessary.

**Implementation:** [vmoe/checkpoints/types.py:165-179]()

Sources: [vmoe/checkpoints/types.py:133-179]()

### IndexInfo

Metadata structure for checkpointed arrays, storing information about how array chunks are distributed across shard files.

**Attributes:**
- `global_shape: core.ShapedArray` - Global array shape and dtype
- `global_slices: Sequence[SliceNd]` - Global slice for each chunk
- `shards: Sequence[int]` - Shard file index for each chunk

**Usage:** Written to checkpoint index files to enable reconstruction of distributed arrays.

**Implementation:** [vmoe/checkpoints/types.py:181-195]()

Sources: [vmoe/checkpoints/types.py:181-195]()

### Msgpack Extensions

The serialization system registers custom msgpack extension types to handle the checkpoint types. Each type has a unique code and corresponding encoder/decoder functions.

#### Extension Type Codes

```python
class _MsgpackExtType(enum.IntEnum):
    ndarray = 1
    native_complex = 2
    npscalar = 3
    shaped_array = 4
    slice = 5
    slice_nd = 6
    slice_nd_array = 7
    index_info = 8
```

**Implementation:** [vmoe/checkpoints/serialization.py:149-159]()

#### Encoding Process

```mermaid
graph TD
    Input["Python Object"]
    CheckType{"Check Type"}
    
    Input --> CheckType
    
    CheckType -->|"ShapedArray"| EncodeShapedArray["_shaped_array_to_bytes()<br/>Encode shape, dtype, weak_type"]
    CheckType -->|"Slice"| EncodeSlice["_slice_to_bytes()<br/>Encode start, stop, step"]
    CheckType -->|"SliceNd"| EncodeSliceNd["_slice_nd_to_bytes()<br/>Encode tuple of Slices"]
    CheckType -->|"SliceNdArray"| EncodeSliceNdArray["_slice_nd_array_to_bytes()<br/>Encode shape + flattened SliceNds"]
    CheckType -->|"LazyArrayChunks"| EncodeLazyChunks["_lazy_array_chunks_encode()<br/>Process chunks + subchunking"]
    CheckType -->|"IndexInfo"| EncodeIndexInfo["_index_info_to_bytes()<br/>Encode shape, slices, shards"]
    CheckType -->|"ndarray/Array"| EncodeArray["_ndarray_to_bytes()<br/>Flax serialization"]
    
    EncodeShapedArray --> ExtType["msgpack.ExtType(code, data)"]
    EncodeSlice --> ExtType
    EncodeSliceNd --> ExtType
    EncodeSliceNdArray --> ExtType
    EncodeLazyChunks --> SpecialDict["Dict with magic key"]
    EncodeIndexInfo --> ExtType
    EncodeArray --> ExtType
    
    ExtType --> Msgpack["msgpack.packb()"]
    SpecialDict --> Msgpack
```

**Encoder Function: _msgpack_ext_pack**

The main encoder function checks the object type and delegates to type-specific encoders:

**Implementation:** [vmoe/checkpoints/serialization.py:266-290]()

#### Decoding Process

The decoding process mirrors encoding, using `_msgpack_ext_unpack` to reconstruct objects from their byte representations.

**Decoder Function: _msgpack_ext_unpack**

**Implementation:** [vmoe/checkpoints/serialization.py:293-313]()

Sources: [vmoe/checkpoints/serialization.py:149-313]()

### API Functions

#### High-Level API

| Function | Purpose | Returns |
|----------|---------|---------|
| `to_bytes(target)` | Serialize object to msgpack bytes | `bytes` |
| `from_bytes(target, encoded_bytes)` | Deserialize from msgpack bytes | Restored object |

These use Flax's `to_state_dict` / `from_state_dict` for state-dict registration support.

**Implementations:** [vmoe/checkpoints/serialization.py:118-129](), [vmoe/checkpoints/serialization.py:58-72]()

#### Low-Level API

| Function | Purpose | Notes |
|----------|---------|-------|
| `msgpack_serialize(pytree)` | Serialize PyTree to msgpack | Chunks large arrays |
| `msgpack_restore(encoded_pytree)` | Deserialize PyTree from msgpack | Reconstructs chunked arrays |

**Features:**
- **Array Chunking:** Arrays larger than `MAX_CHUNK_SIZE` are split into multiple chunks to work around msgpack size limits
- **In-Place Modification:** `msgpack_serialize` can modify the input PyTree in-place for efficiency
- **Custom Type Handling:** Uses `_msgpack_ext_pack` and `_msgpack_ext_unpack` hooks

**Implementations:** [vmoe/checkpoints/serialization.py:96-115](), [vmoe/checkpoints/serialization.py:75-93]()

Sources: [vmoe/checkpoints/serialization.py:58-129]()

### Usage in Checkpointing System

The custom serialization system integrates with the checkpoint system to enable efficient storage of distributed arrays:

```mermaid
graph LR
    TrainState["TrainState<br/>(params, opt_state)"]
    SaveCkpt["save_checkpoint()"]
    
    TrainState --> SaveCkpt
    
    SaveCkpt --> Chunking["Array Chunking<br/>Create LazyArrayChunks"]
    Chunking --> Index["Index File<br/>Contains IndexInfo"]
    Chunking --> Shards["Shard Files<br/>Contains array chunks"]
    
    Index -.->|"uses"| Serialize["msgpack_serialize()<br/>with custom types"]
    Shards -.->|"uses"| Serialize
    
    Serialize --> Disk["Disk Storage"]
    
    Disk --> Deserialize["msgpack_restore()<br/>with custom types"]
    Deserialize --> Reconstruct["Reconstruct Arrays<br/>from chunks"]
    Reconstruct --> LoadedState["Restored TrainState"]
```

**Integration Points:**

1. **LazyArrayChunks Encoding:** During checkpoint saving, large arrays are chunked and represented as `LazyArrayChunks`, which are then serialized using the custom encoder [vmoe/checkpoints/serialization.py:209-227]()

2. **IndexInfo Storage:** Checkpoint index files contain `IndexInfo` objects that describe array shapes, chunk locations, and shard assignments [vmoe/checkpoints/serialization.py:251-263]()

3. **SliceNd Usage:** Array chunks are identified by their global slices (`SliceNd`), enabling precise reconstruction [vmoe/checkpoints/serialization.py:185-192]()

Sources: [vmoe/checkpoints/serialization.py:209-263]()

### Testing

The serialization system includes comprehensive tests verifying round-trip serialization for all custom types:

**Test Coverage:**
- All custom types (Slice, SliceNd, SliceNdArray, ArrayChunks, LazyArrayChunks, IndexInfo, ShapedArray)
- Complex nested structures
- Large arrays requiring chunking
- NumPy scalars and complex numbers

**Test Implementation:** [vmoe/checkpoints/serialization_test.py:31-70]()

Sources: [vmoe/checkpoints/serialization_test.py:31-70]()

---

## Summary

The utilities and support systems provide essential infrastructure for the VMoE codebase:

**General Utilities ([vmoe/utils.py]()):**
- **PRNG Management:** `make_rngs`, `tree_rngs_split` for reproducible randomness
- **Safe Iteration:** `SafeZipIterator`, `safe_zip`, `safe_map` for error detection
- **String Parsing:** `parse_call` for configuration-driven object creation
- **Performance Analysis:** `get_flops_and_seconds_per_device` for profiling

**Custom Type Serialization ([vmoe/checkpoints/serialization.py]()):**
- **Custom Types:** Slice, SliceNd, SliceNdArray, ArrayChunks, LazyArrayChunks, IndexInfo
- **Msgpack Extensions:** Type-specific encoders/decoders for efficient serialization
- **Checkpoint Integration:** Enables sparse representation of distributed arrays

These systems are used throughout the codebase, particularly in checkpoint management ([Sharded Checkpoints](#6.1)), distributed computing ([Mesh and Partitioning](#5.1)), and training orchestration ([Training Loop and Orchestration](#4.1)).

---

# Page: General Utilities

# General Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/utils.py](vmoe/utils.py)
- [vmoe/utils_test.py](vmoe/utils_test.py)

</details>



## Purpose and Scope

This document describes the general utility functions provided by the `vmoe.utils` module. These utilities support various aspects of the VMoE training system, including PRNG management, performance analysis, configuration parsing, and safe iteration patterns. The utilities are designed to be reusable across different components of the codebase.

For documentation on custom type serialization utilities, see [Custom Type Serialization](#8.2). For distributed computing utilities like mesh and partitioning helpers, see [Mesh and Partitioning](#5.1).

## Overview

The `vmoe/utils.py` module provides utility functions that fall into several categories:

| Category | Functions | Primary Use Cases |
|----------|-----------|-------------------|
| PRNG Management | `make_rngs`, `tree_rngs_split` | Random number generation for training, dropout, data augmentation |
| Performance Analysis | `get_flops_and_seconds_per_device` | Profiling compiled JAX functions |
| String Parsing | `parse_call`, `make_match_fn_from_regex_list` | Configuration parsing, pattern matching |
| Safe Iteration | `SafeZipIterator`, `safe_zip`, `safe_map` | Preventing silent errors in multi-iterator operations |
| Math Operations | `multiply_no_nan` | Safe gradient computation |
| Class Utilities | `partialclass` | Creating specialized class variants |

Sources: [vmoe/utils.py:1-190]()

### Utility System Integration

```mermaid
graph TB
    subgraph "Training System"
        Trainer["trainer.py<br/>train_and_evaluate"]
        TrainState["TrainState<br/>with rngs"]
    end
    
    subgraph "Model System"
        Model["VisionTransformerMoe<br/>model execution"]
        MoeLayer["MoE Layers<br/>routing & dispatch"]
    end
    
    subgraph "Configuration System"
        Config["ml_collections.ConfigDict"]
        StringConfigs["String-based configs<br/>e.g., 'module.class(args)'"]
    end
    
    subgraph "Utils Module"
        PRNGUtils["PRNG Utilities<br/>make_rngs<br/>tree_rngs_split"]
        PerfUtils["Performance Utilities<br/>get_flops_and_seconds_per_device"]
        ParseUtils["Parsing Utilities<br/>parse_call<br/>make_match_fn_from_regex_list"]
        IterUtils["Iteration Utilities<br/>safe_zip<br/>safe_map<br/>SafeZipIterator"]
        MathUtils["Math Utilities<br/>multiply_no_nan"]
        ClassUtils["Class Utilities<br/>partialclass"]
    end
    
    Trainer -->|"creates initial RNGs"| PRNGUtils
    Trainer -->|"profiles steps"| PerfUtils
    Config -->|"parses strings"| ParseUtils
    StringConfigs -->|"instantiates"| ParseUtils
    
    TrainState -->|"splits RNGs"| PRNGUtils
    Model -->|"uses RNGs"| PRNGUtils
    MoeLayer -->|"safe math ops"| MathUtils
    
    Trainer -->|"zips datasets"| IterUtils
    ParseUtils -->|"regex matching"| ParseUtils
    
    style PRNGUtils fill:#e8f4f8
    style PerfUtils fill:#fff4e6
    style ParseUtils fill:#f0e6ff
    style IterUtils fill:#e6ffe6
```

Sources: [vmoe/utils.py:1-190]()

## PRNG Management

The VMoE codebase requires careful management of pseudo-random number generators (PRNGs) for reproducibility and proper stochastic behavior. The utilities provide functions for creating and splitting PRNG keys.

### make_rngs Function

The `make_rngs` function creates a dictionary of named PRNG keys from a single seed value.

**Function Signature:**
```python
def make_rngs(rng_keys: Tuple[str, ...], seed: int) -> Dict[str, PRNGKey]
```

**Behavior:**
- Takes a tuple of key names and a seed
- Splits the seed into separate PRNG keys
- Returns a dictionary mapping names to keys
- Returns empty dict if no keys are provided

**Usage Pattern:**
```python
# Create multiple named RNG streams
rngs = make_rngs(('dropout', 'params', 'mixup'), seed=42)
# Returns: {'dropout': PRNGKey, 'params': PRNGKey, 'mixup': PRNGKey}
```

Sources: [vmoe/utils.py:43-47]()

### tree_rngs_split Function

The `tree_rngs_split` function splits an entire PyTree of PRNG keys, enabling parallel random operations.

**Function Signature:**
```python
def tree_rngs_split(rngs, num_splits=2)
```

**Behavior:**
- Splits each PRNG key in a PyTree structure
- Returns a tuple of PyTrees with the same structure
- Each output PyTree has independent PRNG keys
- Default splits into 2 PyTrees

**Usage Pattern:**
```python
# Split RNGs for two parallel operations
rngs = {'dropout': key1, 'data': key2}
rngs_a, rngs_b = tree_rngs_split(rngs, num_splits=2)
# Each output has same structure but independent keys
```

Sources: [vmoe/utils.py:168-173]()

### PRNG Flow in Training

```mermaid
graph TB
    Seed["Initial Seed<br/>(config.seed)"]
    
    subgraph "Initialization"
        MakeRngs["make_rngs(rng_keys, seed)<br/>Creates named RNG dict"]
        InitRngs["Initial RNGs<br/>{'params', 'dropout', 'mixup', ...}"]
    end
    
    subgraph "Training Loop"
        TrainState["TrainState.rngs<br/>Current iteration RNGs"]
        TreeSplit["tree_rngs_split(rngs, 2)<br/>Split for train & next"]
        StepRngs["Step RNGs<br/>Used in current step"]
        NextRngs["Next RNGs<br/>Stored in updated TrainState"]
    end
    
    subgraph "Model Execution"
        ModelApply["model.apply(..., rngs=step_rngs)"]
        DropoutRng["Dropout layers<br/>use rngs['dropout']"]
        MixupRng["Data augmentation<br/>use rngs['mixup']"]
    end
    
    Seed --> MakeRngs
    MakeRngs --> InitRngs
    InitRngs --> TrainState
    
    TrainState --> TreeSplit
    TreeSplit --> StepRngs
    TreeSplit --> NextRngs
    
    StepRngs --> ModelApply
    ModelApply --> DropoutRng
    ModelApply --> MixupRng
    
    NextRngs -.->|"Update TrainState"| TrainState
```

Sources: [vmoe/utils.py:43-47](), [vmoe/utils.py:168-173]()

## Performance Analysis

### get_flops_and_seconds_per_device Function

This function extracts performance metrics from compiled JAX functions, enabling profiling and optimization analysis.

**Function Signature:**
```python
def get_flops_and_seconds_per_device(
    compiled_fn
) -> Tuple[float | None, float | None]
```

**Behavior:**
- Calls `cost_analysis()` on a compiled function
- Extracts FLOPs and optimal seconds per device
- Returns `None` for platforms that report negative values (e.g., GPUs)
- Handles platform-specific limitations gracefully

**Return Values:**
| Value | Meaning | Platform Support |
|-------|---------|------------------|
| `flops_per_device` | Floating point operations per device | TPU (positive), GPU (often None) |
| `seconds_per_device` | Estimated optimal execution time | TPU (positive), GPU (often None) |

**Implementation Notes:**
- XLA returns negative values for unsupported platforms
- The function filters these to `None` for clarity

Sources: [vmoe/utils.py:27-40]()

## String Parsing Utilities

### parse_call Function

The `parse_call` function parses string representations of function calls, enabling flexible configuration systems.

**Function Signature:**
```python
def parse_call(string: str, default_module: Union[str, Any])
```

**Supported Formats:**

| Input String | Default Module | Returns |
|--------------|----------------|---------|
| `'foo'` | `module` | `(module.foo, (), {})` |
| `'foo(25)'` | `module` | `(module.foo, (25,), {})` |
| `'foo(a=1, b=2)'` | `module` | `(module.foo, (), {'a': 1, 'b': 2})` |
| `'numpy.ceil'` | any | `(numpy.ceil, (), {})` |
| `'pkg.module.Class(x=5)'` | any | `(pkg.module.Class, (), {'x': 5})` |

**Parsing Process:**

```mermaid
graph TD
    Input["String Input<br/>'module.foo(a, b=c)'"]
    
    subgraph "AST Parsing"
        ParseExpr["ast.parse(string, mode='eval')"]
        CheckType{"Expression Type?"}
        CallExpr["ast.Call<br/>Extract args & kwargs"]
        NameExpr["ast.Name<br/>Simple name"]
        AttrExpr["ast.Attribute<br/>Dotted path"]
    end
    
    subgraph "Argument Extraction"
        PosArgs["Positional Args<br/>ast.literal_eval(arg)"]
        KwArgs["Keyword Args<br/>{k: ast.literal_eval(v)}"]
    end
    
    subgraph "Module Resolution"
        GetModule{"Module Type?"}
        ImportModule["importlib.import_module(module)"]
        UseModule["Use provided module"]
    end
    
    subgraph "Output"
        GetAttr["getattr(module, name)"]
        Result["(callable, args, kwargs)"]
    end
    
    Input --> ParseExpr
    ParseExpr --> CheckType
    CheckType -->|"Call"| CallExpr
    CheckType -->|"Name"| NameExpr
    CheckType -->|"Attribute"| AttrExpr
    
    CallExpr --> PosArgs
    CallExpr --> KwArgs
    CallExpr --> AttrExpr
    
    AttrExpr --> GetModule
    NameExpr --> GetModule
    
    GetModule -->|"string"| ImportModule
    GetModule -->|"object"| UseModule
    
    ImportModule --> GetAttr
    UseModule --> GetAttr
    GetAttr --> Result
    PosArgs --> Result
    KwArgs --> Result
```

**Limitations:**
- Cannot parse nested calls (e.g., `'foo().bar()'`)
- Arguments must be Python literals
- Expression-based strings (e.g., `'2 + 2'`) are not supported

Sources: [vmoe/utils.py:59-109](), [vmoe/utils_test.py:25-43]()

### make_match_fn_from_regex_list Function

This function creates a matcher function from a list of regular expressions, useful for parameter filtering and selection.

**Function Signature:**
```python
def make_match_fn_from_regex_list(
    regexes: Optional[Sequence[str]]
) -> Optional[Callable[[str], bool]]
```

**Behavior:**
- Combines multiple regex patterns with OR logic
- Returns a function that tests if a string matches any pattern
- Returns `None` if no regexes provided
- Accepts single string or sequence of strings

**Example Usage:**
```python
# Create matcher for multiple patterns
match_fn = make_match_fn_from_regex_list(['encoder.*bias', 'head.*'])

# Test strings
match_fn('encoder.layer.0.bias')  # True
match_fn('head.kernel')           # True
match_fn('decoder.bias')          # False
```

**Implementation Details:**
- Joins patterns using `(?:pattern1|pattern2|...)`
- Uses `re.search()` for substring matching
- Efficient single-pass compilation

Sources: [vmoe/utils.py:176-189](), [vmoe/utils_test.py:89-104]()

## Safe Iteration Utilities

### SafeZipIterator Class

The `SafeZipIterator` class provides a lazy zip operation that ensures all input iterators have the same length, preventing silent errors.

**Class Structure:**
```python
class SafeZipIterator:
    def __init__(self, *iterators)
    def __iter__(self)
    def __next__(self) -> Tuple[Any, ...]
```

**Error Detection:**
- Raises `SafeZipIteratorError` if iterators have different lengths
- Detects which iterator stopped first
- Provides informative error messages

**Behavior Comparison:**

| Operation | Python `zip()` | `SafeZipIterator` |
|-----------|---------------|-------------------|
| `zip([1, 2], ['a'])` | `[(1, 'a')]` (silent truncation) | Raises `SafeZipIteratorError` |
| `zip([1], ['a', 'b'])` | `[(1, 'a')]` (silent truncation) | Raises `SafeZipIteratorError` |
| `zip([1], ['a'])` | `[(1, 'a')]` | `[(1, 'a')]` |

Sources: [vmoe/utils.py:126-157]()

### safe_zip and safe_map Functions

Convenience functions wrapping `SafeZipIterator`.

**Function Signatures:**
```python
def safe_zip(*iterables) -> Iterator[Tuple[Any, ...]]
def safe_map(f: Callable[..., Any], *iterables) -> Iterator[Any]
```

**Usage Examples:**
```python
# Safe zip usage
for x, y in safe_zip([1, 2, 3], ['a', 'b', 'c']):
    process(x, y)

# Safe map usage
results = list(safe_map(lambda x, y: x + y, [1, 2], [10, 20]))
# results = [11, 22]
```

Sources: [vmoe/utils.py:159-165](), [vmoe/utils_test.py:71-87]()

### Safe Iteration Use Cases

```mermaid
graph LR
    subgraph "Common Pitfall"
        UnsafeZip["zip(train_data, val_data)"]
        SilentError["Silent truncation<br/>if lengths differ"]
        WrongResults["Incomplete training<br/>or evaluation"]
    end
    
    subgraph "Safe Alternative"
        SafeZipCall["safe_zip(train_data, val_data)"]
        ErrorDetection["SafeZipIteratorError<br/>with diagnostic message"]
        EarlyFix["Fix data pipeline<br/>before training"]
    end
    
    subgraph "Use Cases"
        MultiDataset["Zipping multiple datasets"]
        ParallelIter["Parallel evaluation iterators"]
        BatchSync["Syncing batches across sources"]
    end
    
    UnsafeZip --> SilentError
    SilentError --> WrongResults
    
    SafeZipCall --> ErrorDetection
    ErrorDetection --> EarlyFix
    
    MultiDataset -.->|"should use"| SafeZipCall
    ParallelIter -.->|"should use"| SafeZipCall
    BatchSync -.->|"should use"| SafeZipCall
```

Sources: [vmoe/utils.py:126-165]()

## Math Utilities

### multiply_no_nan Function

This function provides safe multiplication that returns zero when the first argument is zero, even if the second argument is NaN or infinity.

**Function Signature:**
```python
def multiply_no_nan(x, y)
```

**Behavior:**
- If `x == 0`, returns `0` regardless of `y`
- If `x != 0`, returns `x * y`
- Gradients are safe and well-defined
- Equivalent to TensorFlow's `tf.math.multiply_no_nan`

**Mathematical Definition:**
```
multiply_no_nan(x, y) = {
    0       if x == 0
    x * y   otherwise
}
```

**Gradient Behavior:**

| Case | Value | Gradient w.r.t. x | Gradient w.r.t. y |
|------|-------|-------------------|-------------------|
| `x = 0, y = NaN` | `0` | `0` | `0` |
| `x = 0, y = Inf` | `0` | `0` | `0` |
| `x = 2, y = 3` | `6` | `3` | `2` |

**Implementation Strategy:**
- Uses conditional masking with `jnp.where`
- Replaces potentially problematic values with safe ones
- Ensures gradient computation doesn't encounter NaN/Inf

Sources: [vmoe/utils.py:50-56](), [vmoe/utils_test.py:48-55]()

## Class Utilities

### partialclass Function

The `partialclass` function creates a subclass with partial application of constructor arguments, similar to `functools.partial` but for classes.

**Function Signature:**
```python
def partialclass(cls: Type[Any], *base_args, **base_kwargs)
```

**Behavior:**
- Creates a new class inheriting from `cls`
- Pre-binds some constructor arguments
- Allows additional arguments at instantiation
- Returns a proper subclass (not an instance)

**Usage Example:**
```python
@dataclasses.dataclass
class Config:
    learning_rate: float
    batch_size: int
    epochs: int

# Create specialized config class
SmallConfig = partialclass(Config, learning_rate=0.001)

# Instantiate with remaining arguments
config = SmallConfig(batch_size=32, epochs=10)
# Equivalent to: Config(learning_rate=0.001, batch_size=32, epochs=10)
```

**Type Relationships:**
```mermaid
graph TD
    BaseClass["Base Class<br/>cls"]
    Partial["partialclass(cls, ...)<br/>Returns new class"]
    NewClass["Generated Subclass<br/>issubclass(NewClass, cls) == True"]
    Instance["Instance<br/>isinstance(obj, cls) == True"]
    
    BaseClass -->|"input to"| Partial
    Partial -->|"creates"| NewClass
    NewClass -->|"inherits from"| BaseClass
    NewClass -->|"instantiate"| Instance
    Instance -->|"is instance of"| BaseClass
```

Sources: [vmoe/utils.py:112-123](), [vmoe/utils_test.py:57-69]()

## Integration with Training System

The utilities module provides foundational support for the training system. Here's how key utilities integrate:

### Utility Usage Across VMoE Components

| Component | Utilities Used | Purpose |
|-----------|---------------|---------|
| `trainer.py` | `make_rngs`, `tree_rngs_split` | Initialize and manage RNG state |
| `trainer.py` | `get_flops_and_seconds_per_device` | Profile train/eval steps |
| Configuration loading | `parse_call` | Parse optimizer, model config strings |
| `partitioning.py` | `make_match_fn_from_regex_list` | Match parameter names for sharding specs |
| Dataset processing | `safe_zip`, `safe_map` | Safely iterate over multiple data sources |
| MoE routing | `multiply_no_nan` | Safe gradient computation in routing |

Sources: [vmoe/utils.py:1-190]()

### Configuration Parsing Example

```mermaid
graph LR
    subgraph "Configuration File"
        ConfigStr["optimizer: 'optax.adam(1e-3)'<br/>model: 'VisionTransformerMoe'<br/>scheduler: 'warmup_cosine(1000)'"]
    end
    
    subgraph "Parse Process"
        ParseOpt["parse_call('optax.adam(1e-3)', 'optax')"]
        ParseModel["parse_call('VisionTransformerMoe', 'vmoe.vit_moe')"]
        ParseSched["parse_call('warmup_cosine(1000)', 'vmoe.nn')"]
    end
    
    subgraph "Instantiation"
        OptimInstance["optax.adam(learning_rate=1e-3)"]
        ModelInstance["VisionTransformerMoe(...)"]
        SchedInstance["warmup_cosine(warmup_steps=1000)"]
    end
    
    ConfigStr --> ParseOpt
    ConfigStr --> ParseModel
    ConfigStr --> ParseSched
    
    ParseOpt --> OptimInstance
    ParseModel --> ModelInstance
    ParseSched --> SchedInstance
```

Sources: [vmoe/utils.py:59-109]()

## Summary

The `vmoe.utils` module provides essential utility functions organized into six categories:

1. **PRNG Management**: Functions for creating and splitting random number generators (`make_rngs`, `tree_rngs_split`)
2. **Performance Analysis**: Tools for extracting performance metrics from compiled functions (`get_flops_and_seconds_per_device`)
3. **String Parsing**: Utilities for parsing configuration strings and creating regex matchers (`parse_call`, `make_match_fn_from_regex_list`)
4. **Safe Iteration**: Classes and functions that prevent silent errors from length mismatches (`SafeZipIterator`, `safe_zip`, `safe_map`)
5. **Math Operations**: Safe mathematical operations with well-defined gradients (`multiply_no_nan`)
6. **Class Utilities**: Tools for creating specialized class variants (`partialclass`)

These utilities are designed to be reusable across the VMoE codebase and provide critical infrastructure for training, configuration, and data processing.

Sources: [vmoe/utils.py:1-190]()

---

# Page: Custom Type Serialization

# Custom Type Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/partitioned.py](vmoe/checkpoints/partitioned.py)
- [vmoe/checkpoints/serialization.py](vmoe/checkpoints/serialization.py)
- [vmoe/checkpoints/serialization_test.py](vmoe/checkpoints/serialization_test.py)
- [vmoe/checkpoints/types.py](vmoe/checkpoints/types.py)

</details>



## Purpose and Scope

This document describes the custom type serialization system in VMoE, which extends Flax's msgpack-based serialization to support specialized data structures used in checkpoint management. The serialization module enables efficient storage and retrieval of custom types including slice objects, array chunks, and checkpoint metadata.

For information about how these serialized types are used in checkpoint operations, see [Sharded Checkpoints](#6.1). For the overall checkpoint system architecture, see [Checkpoint Management](#6).

**Sources:** [vmoe/checkpoints/serialization.py:1-314]()

## Overview

The serialization system is implemented in [vmoe/checkpoints/serialization.py]() and provides msgpack-based encoding/decoding for types defined in [vmoe/checkpoints/types.py](). The system extends Flax's standard serialization by registering custom msgpack extension types and implementing bidirectional conversion functions.

### Custom Types Requiring Serialization

| Type | Purpose | Defined In |
|------|---------|------------|
| `Slice` | Hashable, comparable slice object | [vmoe/checkpoints/types.py:31-84]() |
| `SliceNd` | Multi-dimensional slice (tuple of Slices) | [vmoe/checkpoints/types.py:86-102]() |
| `SliceNdArray` | Numpy array containing SliceNd elements | [vmoe/checkpoints/types.py:104-126]() |
| `ArrayChunks` | Container for array data chunks with slices | [vmoe/checkpoints/types.py:133-163]() |
| `LazyArrayChunks` | Lazy version avoiding data duplication | [vmoe/checkpoints/types.py:165-179]() |
| `IndexInfo` | Checkpoint metadata for arrays | [vmoe/checkpoints/types.py:181-195]() |
| `core.ShapedArray` | JAX's shaped array metadata | JAX library |

**Sources:** [vmoe/checkpoints/types.py:1-195](), [vmoe/checkpoints/serialization.py:42-48]()

## Type Relationships and Data Flow

```mermaid
graph TB
    subgraph "Core Types"
        Slice["Slice<br/>(hashable slice)"]
        SliceNd["SliceNd<br/>(tuple of Slices)"]
        SliceNdArray["SliceNdArray<br/>(np.ndarray of SliceNds)"]
    end
    
    subgraph "Container Types"
        ArrayChunks["ArrayChunks<br/>(chunks + global_slices)"]
        LazyArrayChunks["LazyArrayChunks<br/>(array + local/global slices)"]
    end
    
    subgraph "Metadata Types"
        ShapedArray["core.ShapedArray<br/>(shape, dtype, weak_type)"]
        IndexInfo["IndexInfo<br/>(global_shape, global_slices, shards)"]
    end
    
    subgraph "Checkpoint Files"
        IndexFile["checkpoint.index<br/>(PyTree of IndexInfo)"]
        DataShard["checkpoint.data-00000-of-00008<br/>(ArrayChunks)"]
    end
    
    Slice -->|"tuple of"| SliceNd
    SliceNd -->|"array of"| SliceNdArray
    SliceNd -->|"stored in"| ArrayChunks
    SliceNd -->|"stored in"| LazyArrayChunks
    SliceNd -->|"used by"| IndexInfo
    ShapedArray -->|"used by"| IndexInfo
    
    LazyArrayChunks -->|"serialized as"| ArrayChunks
    IndexInfo -->|"written to"| IndexFile
    ArrayChunks -->|"written to"| DataShard
```

**Sources:** [vmoe/checkpoints/types.py:31-195](), [vmoe/checkpoints/serialization.py:42-48]()

## Msgpack Extension System

The serialization module uses msgpack's extension type mechanism to encode custom objects. Each custom type is assigned a unique integer code in the `_MsgpackExtType` enum:

```mermaid
graph LR
    subgraph "Encoding Flow"
        PyObject["Python Object<br/>(custom type)"]
        ExtType["msgpack.ExtType<br/>(code, bytes)"]
        Packed["Packed Bytes"]
    end
    
    subgraph "Decoding Flow"
        Unpacked["Unpacked Bytes"]
        ExtType2["msgpack.ExtType<br/>(code, bytes)"]
        PyObject2["Python Object<br/>(custom type)"]
    end
    
    PyObject -->|"_msgpack_ext_pack"| ExtType
    ExtType -->|"msgpack.packb"| Packed
    
    Unpacked -->|"msgpack.unpackb"| ExtType2
    ExtType2 -->|"_msgpack_ext_unpack"| PyObject2
```

### Extension Type Codes

The `_MsgpackExtType` enum defines unique codes for each custom type:

| Code | Type | Handler Functions |
|------|------|-------------------|
| 1 | `ndarray` | `_ndarray_to_bytes`, `_ndarray_from_bytes` (from Flax) |
| 2 | `native_complex` | Inline handling in pack/unpack functions |
| 3 | `npscalar` | Uses ndarray handlers |
| 4 | `shaped_array` | `_shaped_array_to_bytes`, `_shaped_array_from_bytes` |
| 5 | `slice` | `_slice_to_bytes`, `_slice_from_bytes` |
| 6 | `slice_nd` | `_slice_nd_to_bytes`, `_slice_nd_from_bytes` |
| 7 | `slice_nd_array` | `_slice_nd_array_to_bytes`, `_slice_nd_array_from_bytes` |
| 8 | `index_info` | `_index_info_to_bytes`, `_index_info_from_bytes` |

**Sources:** [vmoe/checkpoints/serialization.py:149-160](), [vmoe/checkpoints/serialization.py:266-314]()

## Type-Specific Serialization

### Slice Serialization

The `Slice` class is a hashable wrapper around Python's `slice` object. It stores `(start, stop, step)` as a tuple.

**Encoding:** [vmoe/checkpoints/serialization.py:175-177]()
```python
def _slice_to_bytes(x: Slice) -> bytes:
  tpl = (x.start, x.stop, x.step)
  return msgpack.packb(tpl, use_bin_type=True)
```

**Decoding:** [vmoe/checkpoints/serialization.py:180-182]()
```python
def _slice_from_bytes(data: bytes) -> Slice:
  start, stop, step = msgpack.unpackb(data, raw=True)
  return Slice(start, stop, step)
```

**Sources:** [vmoe/checkpoints/serialization.py:175-182](), [vmoe/checkpoints/types.py:31-84]()

### SliceNd Serialization

`SliceNd` is a tuple of `Slice` objects representing multi-dimensional array slicing.

**Encoding:** [vmoe/checkpoints/serialization.py:185-187]()
- Converts each `Slice` to bytes
- Packs the tuple of byte strings

**Decoding:** [vmoe/checkpoints/serialization.py:190-192]()
- Unpacks tuple of byte strings
- Reconstructs each `Slice` from bytes

**Sources:** [vmoe/checkpoints/serialization.py:185-192](), [vmoe/checkpoints/types.py:86-102]()

### SliceNdArray Serialization

`SliceNdArray` is a numpy array where each element is a `SliceNd` object.

**Encoding:** [vmoe/checkpoints/serialization.py:195-197]()
- Stores shape and flattened array of serialized SliceNd objects

**Decoding:** [vmoe/checkpoints/serialization.py:200-206]()
- Reconstructs SliceNd objects
- Reshapes to original array shape

**Sources:** [vmoe/checkpoints/serialization.py:195-206](), [vmoe/checkpoints/types.py:104-126]()

### ShapedArray Serialization

JAX's `core.ShapedArray` stores metadata about array shape and dtype.

**Encoding:** [vmoe/checkpoints/serialization.py:162-164]()
```python
def _shaped_array_to_bytes(x: core.ShapedArray) -> bytes:
  tpl = (x.shape, x.dtype.name, x.weak_type, {})
  return msgpack.packb(tpl, use_bin_type=True)
```

**Decoding:** [vmoe/checkpoints/serialization.py:167-172]()
- Unpacks shape, dtype name, and weak_type
- Reconstructs `core.ShapedArray` with converted dtype

**Sources:** [vmoe/checkpoints/serialization.py:162-172]()

### IndexInfo Serialization

`IndexInfo` contains checkpoint metadata: global shape, global slices, and shard assignments.

**Encoding:** [vmoe/checkpoints/serialization.py:251-255]()
```python
def _index_info_to_bytes(index_info: IndexInfo) -> bytes:
  tpl = (_shaped_array_to_bytes(index_info.global_shape),
         tuple(map(_slice_nd_to_bytes, index_info.global_slices)),
         tuple(index_info.shards))
  return msgpack.packb(tpl, use_bin_type=True)
```

**Decoding:** [vmoe/checkpoints/serialization.py:258-263]()
- Decodes ShapedArray, sequence of SliceNd, and shard indices
- Reconstructs `IndexInfo` dataclass

**Sources:** [vmoe/checkpoints/serialization.py:251-263](), [vmoe/checkpoints/types.py:181-195]()

### LazyArrayChunks and ArrayChunks

`LazyArrayChunks` is a special case that uses a custom encoding strategy to avoid storing duplicate array data. It is serialized as an `ArrayChunks` object.

```mermaid
graph TB
    subgraph "LazyArrayChunks Encoding"
        LAC["LazyArrayChunks<br/>chunks: Dict[int, List[Tuple[Array, local_slice, global_slice]]]"]
        Encode["_lazy_array_chunks_encode"]
        Dict["Dict with magic key<br/>_ARRAY_CHUNKS_MAGIC_KEY"]
        Chunks["array_index -> List[subchunks, global_slice]"]
    end
    
    subgraph "ArrayChunks Decoding"
        Dict2["Dict with magic key"]
        Decode["_array_chunks_decode"]
        AC["ArrayChunks<br/>chunks: Dict[int, List[Array]]<br/>global_slices: Dict[int, List[SliceNd]]"]
    end
    
    LAC -->|"iterate chunks"| Encode
    Encode -->|"flatten and split"| Chunks
    Chunks -->|"add magic key"| Dict
    
    Dict2 -->|"detect magic key"| Decode
    Decode -->|"concatenate subchunks"| AC
```

**Encoding Process:** [vmoe/checkpoints/serialization.py:209-227]()
1. For each array index in LazyArrayChunks
2. Iterate chunks using `iter_chunks()` which extracts data from arrays
3. Flatten each chunk and split into sub-chunks (max size: `_MAX_CHUNK_SIZE`)
4. Store as dict with `_ARRAY_CHUNKS_MAGIC_KEY` marker

**Decoding Process:** [vmoe/checkpoints/serialization.py:230-248]()
1. Detect dict with `_ARRAY_CHUNKS_MAGIC_KEY`
2. For each array index, concatenate sub-chunks
3. Reshape to original chunk shape
4. Create `ArrayChunks` object

**Sources:** [vmoe/checkpoints/serialization.py:209-248](), [vmoe/checkpoints/types.py:133-179]()

## Integration with Checkpoint System

The serialization module integrates with VMoE's sharded checkpoint system through several key functions:

### Top-Level API Functions

| Function | Purpose | Source |
|----------|---------|--------|
| `to_bytes(target)` | Convert PyTree to msgpack bytes | [vmoe/checkpoints/serialization.py:118-129]() |
| `from_bytes(target, encoded_bytes)` | Restore PyTree from msgpack bytes | [vmoe/checkpoints/serialization.py:58-72]() |
| `msgpack_serialize(pytree)` | Low-level serialization with chunking | [vmoe/checkpoints/serialization.py:96-115]() |
| `msgpack_restore(encoded_pytree)` | Low-level deserialization with unchunking | [vmoe/checkpoints/serialization.py:75-93]() |
| `to_state_dict(target)` | Convert to state dict (from Flax) | [vmoe/checkpoints/serialization.py:54]() |
| `from_state_dict(target, state)` | Restore from state dict (from Flax) | [vmoe/checkpoints/serialization.py:53]() |

**Sources:** [vmoe/checkpoints/serialization.py:31-39](), [vmoe/checkpoints/serialization.py:58-129]()

### Checkpoint File Structure

```mermaid
graph TB
    subgraph "Saving Process"
        TrainState["TrainState<br/>(params, opt_state, etc.)"]
        StateDict["State Dict<br/>(nested dicts)"]
        Index["Index PyTree<br/>(IndexInfo leaves)"]
        Chunks["LazyArrayChunks<br/>(per shard)"]
        
        TrainState -->|"to_state_dict"| StateDict
        StateDict -->|"save_checkpoint"| Index
        StateDict -->|"save_checkpoint"| Chunks
    end
    
    subgraph "Checkpoint Files"
        IndexFile["checkpoint.index<br/>msgpack(version, shard_count, index)"]
        Shard0["checkpoint.data-00000-of-00008<br/>msgpack(LazyArrayChunks)"]
        Shard1["checkpoint.data-00001-of-00008"]
        ShardN["checkpoint.data-00007-of-00008"]
    end
    
    subgraph "Loading Process"
        IndexFile2["checkpoint.index"]
        Shards["checkpoint.data shards"]
        IndexPyTree["Index PyTree<br/>(IndexInfo leaves)"]
        LocalBuffers["Local Buffers<br/>(np.ndarrays)"]
        Arrays["JAX Arrays"]
        
        IndexFile2 -->|"msgpack_restore"| IndexPyTree
        Shards -->|"msgpack_restore"| LocalBuffers
        LocalBuffers -->|"make_array_from_callback"| Arrays
    end
    
    Index -->|"msgpack_serialize"| IndexFile
    Chunks -->|"msgpack_serialize"| Shard0
    Chunks -->|"msgpack_serialize"| Shard1
    Chunks -->|"msgpack_serialize"| ShardN
```

**Sources:** [vmoe/checkpoints/partitioned.py:127-213](), [vmoe/checkpoints/partitioned.py:417-510]()

### Usage in save_checkpoint

When `save_checkpoint` is called in [vmoe/checkpoints/partitioned.py:127-213]():

1. **Convert to state dict:** [vmoe/checkpoints/partitioned.py:163]()
   ```python
   tree = to_state_dict(tree)
   ```

2. **Create index with IndexInfo:** [vmoe/checkpoints/partitioned.py:180-198]()
   - Each leaf gets an `IndexInfo` with global shape, slices, and shards
   - `IndexInfo` objects are serializable via custom msgpack extension

3. **Create LazyArrayChunks:** [vmoe/checkpoints/partitioned.py:182-186]()
   - Per-shard LazyArrayChunks containing references to array data
   - Serialized using special encoding that extracts and chunks data

4. **Save to files:** [vmoe/checkpoints/partitioned.py:206-212]()
   - Index file: `msgpack_serialize` with PyTree of IndexInfo
   - Data shards: `msgpack_serialize` with LazyArrayChunks

**Sources:** [vmoe/checkpoints/partitioned.py:127-213](), [vmoe/checkpoints/serialization.py:78-79]()

### Usage in restore_checkpoint

When `restore_checkpoint` is called in [vmoe/checkpoints/partitioned.py:89-124]():

1. **Restore index:** [vmoe/checkpoints/partitioned.py:112]()
   ```python
   index = base.restore_checkpoint(prefix + '.index')
   ```
   - Uses `msgpack_restore` to decode IndexInfo objects

2. **Restore data shards:** [vmoe/checkpoints/partitioned.py:525]()
   ```python
   ckpt_chunks = base.restore_checkpoint(filepath, ArrayChunks())
   ```
   - Uses `msgpack_restore` with `_array_chunks_decode` hook
   - LazyArrayChunks are decoded as ArrayChunks

3. **Reconstruct arrays:** [vmoe/checkpoints/partitioned.py:471-477]()
   - Create JAX Arrays from deserialized chunks

**Sources:** [vmoe/checkpoints/partitioned.py:89-124](), [vmoe/checkpoints/partitioned.py:512-540]()

## Example: Serialization Round-Trip

This example from the test file demonstrates serialization of multiple custom types:

```mermaid
graph LR
    subgraph "Original PyTree"
        OrigTree["tree = {<br/>'b': ShapedArray,<br/>'f': Slice,<br/>'g': SliceNd,<br/>'h': SliceNdArray,<br/>'i': LazyArrayChunks,<br/>'j': IndexInfo<br/>}"]
    end
    
    subgraph "Serialization"
        ToBytes["to_bytes(tree)"]
        Bytes["msgpack bytes"]
    end
    
    subgraph "Deserialization"
        FromBytes["from_bytes(tree, bytes)"]
        RestTree["restored_tree"]
    end
    
    OrigTree -->|"encode custom types"| ToBytes
    ToBytes --> Bytes
    Bytes -->|"decode custom types"| FromBytes
    FromBytes --> RestTree
```

**Test Code:** [vmoe/checkpoints/serialization_test.py:33-69]()

Key observations from the test:
- All custom types are preserved through serialization
- `LazyArrayChunks` is deserialized as `ArrayChunks` (by design)
- Large arrays are automatically chunked into sub-chunks
- The restored tree structure matches the original

**Sources:** [vmoe/checkpoints/serialization_test.py:33-69]()

## Summary

The custom type serialization system extends Flax's msgpack-based serialization to handle VMoE-specific data structures. Key features:

1. **Extension Types:** Uses msgpack extension mechanism with unique codes for each type
2. **Bidirectional Conversion:** Every type has `_to_bytes` and `_from_bytes` functions
3. **Lazy Evaluation:** `LazyArrayChunks` avoids data duplication during serialization
4. **Automatic Chunking:** Large arrays are split into manageable sub-chunks
5. **Checkpoint Integration:** Seamlessly integrates with sharded checkpoint system

The serialization module is fundamental to VMoE's checkpoint system, enabling efficient storage and retrieval of distributed model state across multiple processes and devices.

**Sources:** [vmoe/checkpoints/serialization.py:1-314](), [vmoe/checkpoints/types.py:1-195](), [vmoe/checkpoints/partitioned.py:1-627]()