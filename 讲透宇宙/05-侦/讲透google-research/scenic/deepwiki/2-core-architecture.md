<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/scenic · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/pondernet/pondernet_trainer.py](scenic/projects/baselines/pondernet/pondernet_trainer.py)
- [scenic/projects/baselines/universal_transformer/trainer.py](scenic/projects/baselines/universal_transformer/trainer.py)
- [scenic/projects/owl_vit/trainer.py](scenic/projects/owl_vit/trainer.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)
- [scenic/train_lib/classification_trainer.py](scenic/train_lib/classification_trainer.py)
- [scenic/train_lib/tests/test_train_utils.py](scenic/train_lib/tests/test_train_utils.py)
- [scenic/train_lib/train_utils.py](scenic/train_lib/train_utils.py)
- [scenic/train_lib/transfer/linear_probe_utils.py](scenic/train_lib/transfer/linear_probe_utils.py)
- [scenic/train_lib/transfer/transfer_trainer.py](scenic/train_lib/transfer/transfer_trainer.py)

</details>



This document explains the fundamental architecture of Scenic, a JAX-based computer vision library designed for research and experimentation. It provides an overview of Scenic's core components and how they interact with each other to support vision model training. For specific details about individual components, see [Training System](#2.1), [Dataset System](#2.2), [Model Framework](#2.3), and [Optimization](#2.4).

## System Overview

Scenic's architecture is organized into four primary subsystems that work together to support vision model training and research:

**Core System Modules and Their Importance**

```mermaid
graph TB
    subgraph "Entry Point"
        Main[scenic/main.py]
    end
    
    subgraph "Training Infrastructure 99.87"
        TrainUtils[train_lib/train_utils.py<br/>TrainState, initialize_model<br/>save_checkpoint, restore_checkpoint]
        Trainers[train_lib/*_trainer.py<br/>classification_trainer<br/>transfer_trainer]
        TrainStep[train_step & eval_step<br/>pmapped functions]
    end
    
    subgraph "Dataset Infrastructure 53.17"
        DatasetRegistry[dataset_lib/datasets.py<br/>get_dataset, _REGISTRY]
        DatasetUtils[dataset_lib/dataset_utils.py<br/>Dataset dataclass<br/>make_pipeline, shard]
    end
    
    subgraph "Model Abstraction 38.84"
        BaseModel[model_lib/base_models/base_model.py<br/>BaseModel abstract interface]
        TaskModels[ClassificationModel<br/>SegmentationModel<br/>EncoderDecoderModel]
        ModelUtils[model_lib/base_models/model_utils.py<br/>Loss functions, Metrics]
    end
    
    subgraph "Optimization 37.87"
        OptaxUtils[train_lib/optax.py<br/>optimizer construction]
        LRSchedules[train_lib/lr_schedules.py<br/>get_learning_rate_fn]
        Optimizers[train_lib/optimizers.py<br/>freeze params, weight decay]
    end
    
    Main --> DatasetRegistry
    Main --> BaseModel
    Main --> Trainers
    
    Trainers --> TrainUtils
    Trainers --> TrainStep
    Trainers --> OptaxUtils
    
    OptaxUtils --> LRSchedules
    OptaxUtils --> Optimizers
    
    DatasetRegistry --> DatasetUtils
    BaseModel --> TaskModels
    BaseModel --> ModelUtils
    
    style TrainUtils fill:#ffcccc
    style DatasetUtils fill:#cce5ff
    style BaseModel fill:#ccffcc
```

The numbers indicate relative importance based on code modification frequency. The **Training Infrastructure** (99.87) is the most critical component, managing state, checkpointing, and distributed execution. The **Dataset Infrastructure** (53.17) handles data loading with a registry pattern. The **Model Abstraction** (38.84) provides task-specific interfaces, and **Optimization** (37.87) manages learning rate schedules and gradient transformations.

All components coordinate through `scenic/main.py`, which loads datasets and models via registries, initializes the `TrainState`, and delegates to trainers that execute `train_step` and `eval_step` functions using JAX's `pmap` for distributed execution.

Sources: [scenic/main.py](). [scenic/train_lib/train_utils.py:50-84](). [scenic/train_lib/classification_trainer.py:207-423](). [scenic/dataset_lib/datasets.py](). [scenic/model_lib/base_models/base_model.py](). [README.md:147-185]().

## Entry Point and Execution Flow

Scenic's execution starts through `scenic/main.py`, which orchestrates initialization and training:

**Training Execution Flow (End-to-End)**

```mermaid
sequenceDiagram
    participant User
    participant Main as scenic/main.py
    participant Registry as datasets.get_dataset
    participant Dataset as Dataset Pipeline
    participant Model as BaseModel.build_flax_model
    participant Trainer as classification_trainer.train
    participant TrainState as TrainState Manager
    participant OptaxChain as optimizers.get_optimizer
    
    User->>Main: python main.py --config=...
    Main->>Registry: get_dataset(dataset_name)
    Registry-->>Dataset: Return Dataset with iterators
    
    Main->>Model: model_cls(config, metadata)
    Model-->>Main: flax_model + loss_fn + metrics_fn
    
    Main->>TrainState: initialize_model(model_def, input_spec)
    TrainState-->>Main: params, model_state, num_params
    
    Main->>OptaxChain: get_optimizer(config, lr_fn, params)
    OptaxChain-->>Main: GradientTransformation
    
    Main->>TrainState: Create TrainState(params, opt_state, ...)
    
    alt Restore from checkpoint
        Main->>TrainState: restore_checkpoint(workdir, train_state)
    end
    
    Main->>TrainState: jax_utils.replicate(train_state)
    
    Main->>Trainer: train(model, dataset, config, train_state)
    
    loop Training Loop
        Trainer->>Dataset: next(dataset.train_iter)
        Trainer->>Trainer: train_step_pmapped(train_state, batch)
        Note over Trainer: jax.lax.pmean(gradients)
        Trainer->>Trainer: optimizer.update + apply_updates
        Trainer->>TrainState: Update params, opt_state, global_step
        
        alt Evaluation Step
            Trainer->>Trainer: eval_step_pmapped(train_state, val_batch)
            Trainer->>Trainer: sync_model_state_across_replicas
        end
        
        alt Checkpoint Step
            Trainer->>TrainState: save_checkpoint(workdir, train_state)
        end
    end
    
    Trainer-->>Main: Final train_state, metrics
```

The execution flow shows:
1. **Configuration-driven initialization**: Datasets and models are loaded via registries using string names from config
2. **TrainState creation**: Parameters, optimizer state, and RNG are bundled into a single replicated state
3. **Distributed training setup**: `jax_utils.replicate` copies state across devices for data parallelism
4. **Training loop**: `train_step_pmapped` executes in parallel with gradient synchronization via `jax.lax.pmean`
5. **Periodic operations**: Evaluation with state synchronization and checkpointing at configured intervals

Sources: [scenic/main.py](). [scenic/train_lib/train_utils.py:108-204](). [scenic/train_lib/train_utils.py:353-435](). [scenic/train_lib/classification_trainer.py:207-423](). [scenic/train_lib/classification_trainer.py:50-159]().

## TrainState: The Core State Management

At the heart of Scenic's architecture is the `TrainState` dataclass, which encapsulates all state information needed during training:

```mermaid
classDiagram
    class TrainState {
        +tx: GradientTransformation
        +opt_state: OptState
        +params: PyTree
        +global_step: int
        +model_state: PyTree
        +rng: PRNGKey
        +metadata: Dict
    }
```

The `TrainState` holds:
- Model parameters (`params`)
- Optimizer state (`opt_state`) and transformation (`tx`)
- Model state for stateful models (like batch normalization statistics)
- Current training step (`global_step`)
- Random number generator key (`rng`)
- Optional metadata

This centralized state management makes it easy to checkpoint training progress and restore from interruptions.

Sources: [scenic/train_lib/train_utils.py:49-66](). [scenic/train_lib/classification_trainer.py:50-159]().

## Model Framework

Scenic's model framework uses a three-tier architecture that separates abstract interfaces, task-specific implementations, and concrete models:

**Model System Architecture**

```mermaid
graph TB
    subgraph "Abstract Base"
        BaseModel[model_lib/base_models/base_model.py<br/>BaseModel]
        API["Core API:<br/>build_flax_model<br/>loss_function<br/>get_metrics_fn"]
        BaseModel --> API
    end
    
    subgraph "Task-Specific Base Models"
        ClassificationModel[ClassificationModel<br/>weighted_softmax_cross_entropy<br/>classification_metrics_function]
        MultiLabelModel[MultiLabelClassificationModel<br/>weighted_sigmoid_cross_entropy<br/>multi-label metrics]
        SegmentationModel[SegmentationModel<br/>pixel-wise cross-entropy<br/>IoU metrics]
        EncoderDecoderModel[EncoderDecoderModel<br/>sequence cross-entropy]
    end
    
    subgraph "Concrete Implementations"
        ViT[projects/baselines/vit.py<br/>Vision Transformer]
        DETR[projects/baselines/detr/<br/>Detection Transformer]
        OWLViT[projects/owl_vit/<br/>Open-Vocabulary Detection]
    end
    
    subgraph "Shared Utilities"
        ModelUtils[model_lib/base_models/model_utils.py]
        Losses[weighted_softmax_cross_entropy<br/>weighted_sigmoid_cross_entropy<br/>focal_loss, dice_loss]
        Metrics[weighted_correctly_classified<br/>psum_metric_normalizer<br/>precision, recall, IoU]
        BoxUtils[box_iou, generalized_box_iou<br/>box coordinate conversions]
        
        ModelUtils --> Losses
        ModelUtils --> Metrics
        ModelUtils --> BoxUtils
    end
    
    BaseModel --> ClassificationModel
    BaseModel --> MultiLabelModel
    BaseModel --> SegmentationModel
    BaseModel --> EncoderDecoderModel
    
    ClassificationModel --> ViT
    ClassificationModel --> Losses
    ClassificationModel --> Metrics
    
    MultiLabelModel --> Losses
    MultiLabelModel --> Metrics
    
    DETR --> BoxUtils
    OWLViT --> BoxUtils
    
    style BaseModel fill:#ccffcc
    style ModelUtils fill:#ffe6e6
```

**The Three Tiers:**

1. **Abstract `BaseModel` Interface**: Defines the core API that all models must implement:
   - `build_flax_model()`: Returns a Flax `nn.Module` 
   - `loss_function(logits, batch, model_params)`: Computes training loss
   - `get_metrics_fn(split)`: Returns metrics computation function
   - `default_flax_model_config`: Provides default model configuration

2. **Task-Specific Base Models**: Provide default implementations for common tasks:
   - `ClassificationModel`: Uses `weighted_softmax_cross_entropy` from `model_utils.py`
   - `MultiLabelClassificationModel`: Uses `weighted_sigmoid_cross_entropy`
   - `SegmentationModel`: Implements pixel-wise losses and IoU metrics
   - `EncoderDecoderModel`: Provides sequence-to-sequence functionality

3. **Concrete Model Implementations**: Extend task-specific bases with actual architectures:
   - ViT, ResNet (extend `ClassificationModel` or `MultiLabelClassificationModel`)
   - DETR, OWL-ViT (custom models using box utilities from `model_utils.py`)

The shared `model_utils.py` provides battle-tested implementations of losses, metrics, and specialized utilities (like box operations for detection) that are reused across multiple models.

Sources: [scenic/model_lib/base_models/base_model.py](). [scenic/model_lib/base_models/classification_model.py](). [scenic/model_lib/base_models/multilabel_classification_model.py](). [scenic/model_lib/base_models/model_utils.py](). [scenic/model_lib/README.md:1-62]().

## Training Loop and Steps

The training loop in Scenic follows a standardized pattern:

```mermaid
flowchart TD
    A["train() function"] --> B["Initialize model & optimizer"]
    B --> C["Create TrainState"]
    C --> D{"Checkpoint exists?"}
    D -->|"Yes"| E["Restore checkpoint"]
    D -->|"No"| F["Start from scratch"]
    E --> G["Main training loop"]
    F --> G
    
    G --> H["train_step"]
    H --> I["Update TrainState"]
    I --> J["Log metrics periodically"]
    J --> K{"Time for evaluation?"}
    K -->|"Yes"| L["eval_step"]
    K -->|"No"| G
    L --> M["Save checkpoint"]
    M --> G
```

The `train_step` function handles a single training iteration:
1. Process a batch of data
2. Forward pass through the model
3. Compute loss and gradients
4. Update model parameters
5. Return updated state and metrics

The `eval_step` function evaluates model performance on validation data without parameter updates.

Sources: [scenic/train_lib/classification_trainer.py:207-423](). [scenic/train_lib/train_utils.py:578-608]().

## Dataset System

Scenic's dataset system uses a lazy-loading registry pattern that enables flexible dataset selection and preprocessing:

**Dataset System Architecture**

```mermaid
graph TB
    subgraph "Dataset Registry"
        Registry[dataset_lib/datasets.py<br/>_REGISTRY dict<br/>_IMPORT_TABLE]
        AddDataset[@add_dataset decorator]
        GetDataset[get_dataset function]
        
        AddDataset -->|registers| Registry
        GetDataset -->|looks up| Registry
    end
    
    subgraph "Dataset Core"
        DatasetClass[dataset_utils.py<br/>Dataset dataclass]
        TrainIter[train_iter: Iterator]
        ValidIter[valid_iter: Iterator]
        MetaData[meta_data: Dict]
        
        DatasetClass --> TrainIter
        DatasetClass --> ValidIter
        DatasetClass --> MetaData
        
        Pipeline[Pipeline Operations:<br/>make_pipeline<br/>maybe_pad_batch<br/>shard / shard_jit<br/>tf_to_numpy<br/>prefetch_to_device]
    end
    
    subgraph "Specific Datasets"
        ImageNet[imagenet_dataset.py<br/>@add_dataset'imagenet']
        BAIR[bair_dataset.py<br/>@add_dataset'bair_robot_pushing']
        BiT[big_transfer/registry.py<br/>@add_dataset'bit']
    end
    
    subgraph "Preprocessing"
        Builder[big_transfer/builder.py<br/>get_preprocess_fn]
        OpsRegistry[big_transfer/ops.py<br/>50+ registered ops]
        AutoAugment[autoaugment.py<br/>RandAugment]
        VideoOps[video_ops.py<br/>temporal consistency ops]
    end
    
    User[train_utils.get_dataset] --> GetDataset
    GetDataset --> Registry
    Registry -.->|lazy import| ImageNet
    Registry -.->|lazy import| BAIR
    Registry -.->|lazy import| BiT
    
    ImageNet --> DatasetClass
    BAIR --> DatasetClass
    BiT --> Builder
    Builder --> OpsRegistry
    Builder --> AutoAugment
    
    DatasetClass --> Pipeline
    DatasetClass --> VideoOps
    
    style DatasetClass fill:#cce5ff
    style Registry fill:#ffffcc
```

**Key Components:**

1. **Registry Pattern** (`dataset_lib/datasets.py`):
   - `_REGISTRY`: Global dict mapping dataset names to builder functions
   - `_IMPORT_TABLE`: Enables lazy imports to reduce startup time
   - `@add_dataset`: Decorator for registering dataset builders
   - `get_dataset(name)`: Retrieves registered builder by name

2. **Dataset Dataclass** (`dataset_lib/dataset_utils.py`):
   - `train_iter`, `valid_iter`, `test_iter`: Device-sharded batch iterators
   - `meta_data`: Dictionary containing `input_shape`, `num_classes`, `num_train_examples`, etc.
   - Standardizes data representation across all datasets

3. **Pipeline Operations**:
   - `make_pipeline`: Constructs preprocessing pipeline from string specification
   - `shard` / `shard_jit`: Distributes data across devices for data parallelism
   - `maybe_pad_batch`: Handles incomplete batches in validation/test sets
   - `tf_to_numpy`: Converts TensorFlow tensors to NumPy for JAX consumption
   - `prefetch_to_device`: Async data loading to overlap with computation

4. **BigTransfer Integration** (`dataset_lib/big_transfer/`):
   - String-based pipeline language: e.g., `"decode|resize(224)|flip_lr|value_range(-1,1)"`
   - `builder.get_preprocess_fn`: Parses pipeline strings and composes operations
   - `ops.py`: Registry of 50+ preprocessing operations (crop, color_distort, etc.)
   - `autoaugment.py`: RandAugment and AutoAugment implementations

5. **Video-Specific Operations** (`dataset_lib/video_ops.py`):
   - `simclr_style_augmentation`: Consistent augmentation across frames
   - `random_erasing`: Temporal consistency for occlusion simulation
   - `crop_resize`: Spatiotemporal cropping

**Example Usage:**
```python
# In config
config.dataset_name = 'imagenet'

# In train_utils.py
dataset = get_dataset(config, data_rng)
# Returns Dataset object with train_iter, valid_iter, meta_data

# Internally uses registry:
dataset_builder = datasets.get_dataset('imagenet')  # Lazy imports imagenet_dataset.py
dataset = dataset_builder(batch_size=256, ...)  # Returns Dataset with iterators
```

Sources: [scenic/dataset_lib/datasets.py](). [scenic/dataset_lib/dataset_utils.py:42-89](). [scenic/train_lib/train_utils.py:353-435](). [scenic/dataset_lib/big_transfer/builder.py](). [scenic/dataset_lib/big_transfer/ops.py](). [scenic/dataset_lib/video_ops.py]().

## Initialization and Utilities

Scenic provides essential utilities for initializing models and managing their parameters:

```mermaid
flowchart TD
    A["initialize_model()"] --> B["Create dummy input"]
    B --> C["Initialize parameters & state"]
    C --> D["Count trainable parameters"]
    D --> E["Compute theoretical FLOPs"]
    
    F["restore_checkpoint()"] --> G["Load parameters from disk"]
    G --> H["Return updated TrainState"]
    
    I["save_checkpoint()"] --> J["Extract device parameters"]
    J --> K["Write to disk"]
```

Key utilities include:
- `initialize_model`: Creates and initializes model parameters and state
- `restore_checkpoint`: Loads parameters from saved checkpoints
- `save_checkpoint`: Saves model parameters to disk
- Debugging utilities for calculating model complexity

Sources: [scenic/train_lib/train_utils.py:106-203](). [scenic/train_lib/train_utils.py:611-702]().

## Configuration System

Scenic uses a configuration-based approach to define experiments:

```mermaid
flowchart TD
    A["Config Dict"] --> B["Model Configuration"]
    A --> C["Dataset Configuration"]
    A --> D["Training Configuration"]
    A --> E["Optimization Configuration"]
    
    B --> B1["model_name"]
    B --> B2["model parameters"]
    
    C --> C1["dataset_name"]
    C --> C2["batch_size"]
    C --> C3["dataset_configs"]
    
    D --> D1["num_training_steps/epochs"]
    D --> D2["eval_steps"]
    D --> D3["checkpoint_steps"]
    
    E --> E1["optimizer"]
    E --> E2["learning_rate"]
    E --> E3["weight_decay"]
```

The configuration system allows:
- Defining model architecture and hyperparameters
- Specifying dataset options
- Setting training parameters
- Configuring optimization strategies

This configuration-based approach makes experiments reproducible and easily modifiable.

Sources: [scenic/app.py:35-57](). [scenic/train_lib/train_utils.py:543-576]().

## Distributed Training and Cross-Cutting Concerns

Scenic integrates JAX, Flax, and Optax to provide production-ready training infrastructure with several cross-cutting concerns:

**Key Cross-Cutting Concerns**

```mermaid
graph LR
    subgraph "Distributed Training 99.87"
        Pmap[jax.pmap<br/>Data parallelism]
        PMean[jax.lax.pmean<br/>Gradient sync]
        Replicate[jax_utils.replicate<br/>State replication]
        Prefetch[prefetch_to_device<br/>Async data loading]
    end
    
    subgraph "Checkpointing 36.76"
        Save[save_checkpoint<br/>Lead host only]
        Restore[restore_checkpoint<br/>Handle formats]
        InitFrom[init_from_pretrain_state<br/>Parameter merging]
    end
    
    subgraph "Optimization 37.87"
        Schedule[lr_schedules.py<br/>compound, cosine, linear]
        WeightDecay[Weight Decay:<br/>Decoupled, masked]
        GradClip[Gradient Clipping:<br/>Global or per-example]
        Freeze[Parameter Freezing:<br/>Regex-based masking]
    end
    
    subgraph "Data Processing"
        TFToNumPy[tf_to_numpy<br/>TF to NumPy]
        Sharding[shard / shard_jit<br/>Device distribution]
        Batching[maybe_pad_batch<br/>Handle incomplete batches]
    end
    
    TrainLoop[classification_trainer.train] --> Pmap
    TrainLoop --> PMean
    TrainLoop --> Replicate
    TrainLoop --> Prefetch
    
    TrainLoop --> Save
    TrainLoop --> Restore
    TrainLoop --> InitFrom
    
    TrainLoop --> Schedule
    TrainLoop --> WeightDecay
    TrainLoop --> GradClip
    TrainLoop --> Freeze
    
    DataLoader[Dataset Pipeline] --> TFToNumPy
    DataLoader --> Sharding
    DataLoader --> Batching
    
    style TrainLoop fill:#ffcccc
    style DataLoader fill:#cce5ff
```

**1. Distributed Training (Importance: 99.87)**

Scenic uses JAX's `pmap` for data parallelism across devices and hosts:

- **`jax.pmap`** (`classification_trainer.py:288-310`): Parallelizes `train_step` and `eval_step` across devices with `axis_name='batch'`
- **`jax.lax.pmean`** (`classification_trainer.py:127`): Synchronizes gradients across all devices: `grad = jax.lax.pmean(grad, axis_name='batch')`
- **`jax_utils.replicate`** (`classification_trainer.py:281`): Replicates `TrainState` to all devices before training
- **`prefetch_to_device`** (`dataset_utils.py`): Async data loading to overlap I/O with computation

**2. Checkpointing and Transfer Learning (Importance: 36.76)**

Robust checkpoint management for long-running experiments:

- **`save_checkpoint`** (`train_utils.py:613-640`): Only lead host (process 0) saves to avoid conflicts
- **`restore_checkpoint`** (`train_utils.py:664-704`): Loads parameters and optimizer state from disk
- **`init_from_pretrain_state`** (`pretrain_utils.py`): Merges parameters from pretrained models with shape/name matching
- Multiple checkpoint format support: Optax, `flax.optim`, BigVision, AugReg

**3. Optimization Infrastructure (Importance: 37.87)**

Flexible optimizer construction with learning rate schedules:

- **Learning Rate Schedules** (`lr_schedules.py`):
  - `get_learning_rate_fn(config)`: Factory function returning schedule function
  - Compound schedules: Combine warmup, cosine decay, linear decay
  - Step-based schedules: Piecewise constant, polynomial decay
  
- **Optimizer Construction** (`optimizers.py` and `train_lib/optax.py`):
  - `get_optimizer(config, lr_fn, params)`: Constructs Optax transformation chain
  - Decoupled weight decay: Applied after gradient updates
  - Gradient clipping: Global norm or per-example (for differential privacy)
  - Parameter freezing: Regex-based masking of gradients via `replace_frozen`

**4. Data Processing**

Bridge between TensorFlow (data loading) and JAX (training):

- **`tf_to_numpy`** (`dataset_utils.py`): Converts TF tensors to NumPy arrays for JAX
- **`shard` / `shard_jit`**: Reshapes `[batch_size, ...]` to `[num_devices, per_device_batch, ...]`
- **`maybe_pad_batch`**: Pads incomplete batches with dummy examples (marked by `batch_mask`)
- **Batch masking**: Validation metrics account for padding via normalizers

**5. State Synchronization**

Essential for models with mutable state (e.g., batch normalization):

- **`sync_model_state_across_replicas`** (`train_utils.py:589-610`): 
  - Averages batch statistics across devices using `pmap_mean`
  - Called before evaluation to ensure consistent statistics

**Integration with JAX/Flax/Optax:**

| Library | Purpose | Key Usage in Scenic |
|---------|---------|---------------------|
| **JAX** | Automatic differentiation, JIT compilation, parallelism | `jax.grad`, `jax.jit`, `jax.pmap`, `jax.lax.pmean` |
| **Flax** | Neural network modules, parameter management | `nn.Module`, `flax_model.apply`, `flax.core.freeze/unfreeze` |
| **Optax** | Gradient transformations, optimizers | `optax.adam`, `optax.chain`, `optax.apply_updates` |

Sources: [scenic/train_lib/train_utils.py:581-610](). [scenic/train_lib/train_utils.py:613-704](). [scenic/train_lib/classification_trainer.py:288-310](). [scenic/train_lib/classification_trainer.py:50-159](). [scenic/train_lib/optimizers.py](). [scenic/train_lib/lr_schedules.py](). [scenic/train_lib/pretrain_utils.py](). [scenic/dataset_lib/dataset_utils.py]().

## Project Structure

Scenic follows a modular organization that separates common functionality from project-specific implementations:

```mermaid
flowchart TD
    A["scenic/"] --> B["app.py"]
    A --> C["main.py"]
    A --> D["dataset_lib/"]
    A --> E["model_lib/"]
    A --> F["train_lib/"]
    A --> G["common_lib/"]
    A --> H["projects/"]
    
    D --> D1["dataset_utils.py"]
    D --> D2["datasets.py"]
    D --> D3["[dataset implementations]"]
    
    E --> E1["base_models/"]
    E --> E2["layers/"]
    E --> E3["matchers/"]
    
    F --> F1["train_utils.py"]
    F --> F2["classification_trainer.py"]
    F --> F3["optimizers.py"]
    F --> F4["lr_schedules.py"]
    
    G --> G1["debug_utils.py"]
    G --> G2["export_utils.py"]
    
    H --> H1["baselines/"]
    H --> H2["owl_vit/"]
    H --> H3["vivit/"]
    H --> H4["[other projects]"]
```

The structure consists of:
- Core entry points (`app.py`, `main.py`)
- Shared libraries (`dataset_lib`, `model_lib`, `train_lib`, `common_lib`)
- Project-specific implementations (`projects/`)

This organization enables code reuse while allowing specialization for specific research projects.

Sources: [README.md:167-185](). [scenic/app.py](). [scenic/main.py]().

## Summary

Scenic's core architecture provides a flexible yet structured framework for computer vision research, with:

1. A standardized entry point and execution flow
2. Centralized state management through `TrainState`
3. A hierarchical model framework for different vision tasks
4. Modular dataset and training systems
5. Efficient integration with JAX and Flax
6. A clear project structure separating common and specialized code

This architecture enables researchers to focus on model innovation while leveraging shared infrastructure for common tasks.

---

