<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 2 Getting Started · fetched 2026-11-24 -->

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

