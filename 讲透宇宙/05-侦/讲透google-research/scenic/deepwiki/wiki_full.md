# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



## Purpose and Scope

This page introduces **Scenic**, a JAX-based research framework for computer vision that emphasizes modular library code with flexible project-specific customization. This overview explains Scenic's core philosophy, repository organization, and how its components work together to support rapid prototyping of large-scale vision models.

For detailed information about specific subsystems, see:
- Core infrastructure components: [Core Architecture](#2)
- Step-by-step usage instructions: [Getting Started](#5)
- Individual model architectures: [Models & Architectures](#4)
- Data processing pipelines: [Data Preprocessing](#3)

**Sources:** [README.md:1-27](), [README.md:104-121]()

## What is Scenic?

Scenic is a codebase developed in [JAX](https://github.com/jax-ml/jax) and [Flax](https://github.com/google/flax) that focuses on research around attention-based models for computer vision. It consists of two primary components:

1. **Library-level code**: Shared, lightweight, well-tested libraries for common tasks in large-scale (multi-device, multi-host) vision model training
2. **Project-level code**: Fully-fleshed problem-specific implementations that use, extend, or fork library components

Scenic has been successfully used to develop classification, segmentation, and detection models across multiple modalities including images, video, audio, and multimodal combinations.

**Sources:** [README.md:6-18](), [README.md:147-161]()

## Core Philosophy: Forking Over Abstraction

Scenic's design philosophy prioritizes **rapid prototyping** and **code clarity** over excessive abstraction:

> *"Scenic aims to facilitate rapid prototyping of large-scale vision models. To keep the code simple to understand and extend we prefer **forking and copy-pasting over adding complexity or increasing abstraction**. Only when functionality proves to be widely useful across many models and tasks it may be upstreamed to Scenic's shared libraries."*

This philosophy manifests in a **spectrum of customization**:

| Customization Level | Description | Example |
|---------------------|-------------|---------|
| **Run-as-is** | Use library code with only config changes | ViT on ImageNet via `scenic/main.py` |
| **Light Customization** | Extend standard trainers, add custom evaluation | Transfer learning with `transfer_trainer.py` |
| **Heavy Customization** | Custom training loops and model architectures | OWL-ViT with per-example gradient clipping |
| **Full Customization** | Minimal library dependencies, custom initialization | UnLoc with CLIP embedding interpolation |

**Sources:** [README.md:104-109](), [scenic/projects/README.md:186-196]()

## Repository Structure

The Scenic repository is organized into library-level infrastructure and project-level implementations:

```mermaid
graph TB
    subgraph "Repository Root: scenic/"
        Main["main.py<br/>(Primary Entry Point)"]
        
        subgraph "Library-Level Code"
            DatasetLib["dataset_lib/<br/>Data pipelines, preprocessing"]
            ModelLib["model_lib/<br/>Base models, layers, matchers"]
            TrainLib["train_lib/<br/>Training loops, optimizers"]
            CommonLib["common_lib/<br/>Logging, debugging, utilities"]
        end
        
        subgraph "Project-Level Code"
            Baselines["projects/baselines/<br/>ViT, DETR, ResNet, CLIP, etc."]
            Research["projects/<br/>vivit/, owl_vit/, unloc/, etc."]
        end
    end
    
    Main --> DatasetLib
    Main --> ModelLib
    Main --> TrainLib
    
    Baselines -.->|uses or extends| DatasetLib
    Baselines -.->|uses or extends| ModelLib
    Baselines -.->|uses or extends| TrainLib
    
    Research -.->|uses, extends, or forks| DatasetLib
    Research -.->|uses, extends, or forks| ModelLib
    Research -.->|uses, extends, or forks| TrainLib
    
    Research -.->|may provide custom| Main
```

**Diagram: Scenic Repository Organization**

**Sources:** [README.md:147-185](), [scenic/projects/README.md:199-249]()

### Library-Level Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `dataset_lib/` | Data loading, preprocessing, augmentation pipelines | `datasets.py`, `dataset_utils.py`, `big_transfer/builder.py` |
| `model_lib/` | Abstract model interfaces, base classes, shared layers | `base_models/`, `layers/`, `matchers/` |
| `train_lib/` | Training state management, optimization, trainers | `train_utils.py`, `optax_utils.py`, `classification_trainer.py` |
| `common_lib/` | General utilities for logging, debugging, profiling | N/A |

**Sources:** [README.md:162-184]()

### Project-Level Directories

| Directory | Purpose | Examples |
|-----------|---------|----------|
| `projects/baselines/` | Reference implementations of standard architectures | ViT, DETR, CLIP, ResNet, MLP-Mixer |
| `projects/<name>/` | Research projects with varying customization levels | `vivit/`, `owl_vit/`, `unloc/`, `pointcloud/` |

Each project may contain:
- `main.py`: Custom entry point (optional, can use `scenic/main.py`)
- `model.py`: Model architecture definitions
- `trainer.py`: Training loop customizations (optional)
- `configs/`: Configuration files for experiments
- `train_utils.py`: Project-specific utilities

**Sources:** [scenic/projects/README.md:199-235](), [README.md:197-200]()

## Component Overview

Scenic's architecture consists of several interconnected systems:

```mermaid
graph LR
    subgraph "User Entry"
        Config["ml_collections.ConfigDict"]
        MainPy["scenic/main.py"]
    end
    
    subgraph "Data System"
        Registry["@add_dataset decorator<br/>dataset_lib/datasets.py"]
        Dataset["Dataset dataclass<br/>train_iter, valid_iter, test_iter"]
        Pipeline["Pipeline builders<br/>big_transfer/builder.py"]
    end
    
    subgraph "Model System"
        BaseModel["BaseModel<br/>model_lib/base_models/"]
        TaskModels["ClassificationModel<br/>SegmentationModel<br/>EncoderDecoderModel"]
        FlaxModel["nn.Module<br/>(Flax architecture)"]
    end
    
    subgraph "Training System"
        TrainState["TrainState<br/>params, opt_state, rng, global_step"]
        Trainers["classification_trainer.py<br/>segmentation_trainer.py<br/>transfer_trainer.py"]
        TrainStep["train_step_pmapped<br/>eval_step_pmapped"]
    end
    
    subgraph "Optimization"
        OptaxChain["optax_utils.make<br/>GradientTransformation"]
        LRSchedule["lr_schedules.py<br/>compound, cosine, linear"]
    end
    
    Config --> MainPy
    MainPy --> Registry
    Registry --> Dataset
    Dataset --> Pipeline
    
    MainPy --> BaseModel
    BaseModel --> TaskModels
    TaskModels --> FlaxModel
    
    MainPy --> Trainers
    Trainers --> TrainState
    Trainers --> TrainStep
    Trainers --> OptaxChain
    OptaxChain --> LRSchedule
```

**Diagram: Component Relationships with Code Entities**

**Sources:** [README.md:28-37](), [scenic/model_lib/README.md:1-62]()

### Key Abstractions

**BaseModel Interface** ([model_lib/base_models/base_model.py]()):
- `build_flax_model()`: Returns Flax `nn.Module` architecture
- `loss_function()`: Computes training loss
- `get_metrics_fn()`: Returns metric computation function

**Dataset Dataclass** ([dataset_lib/dataset_utils.py]()):
- `train_iter`, `valid_iter`, `test_iter`: Data iterators
- `meta_data`: Dictionary with dataset statistics (num_classes, etc.)

**TrainState** ([train_lib/train_utils.py]()):
- `params`: Model parameters
- `opt_state`: Optimizer state
- `model_state`: Batch norm statistics, etc.
- `global_step`: Training step counter
- `rng`: Random number generator state

**Sources:** [scenic/model_lib/README.md:1-42]()

## Execution Flow

When you run `python scenic/main.py`, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "scenic/main.py"
    participant GetDataset as "datasets.get_dataset"
    participant ModelCls as "BaseModel subclass"
    participant TrainUtils as "train_utils"
    participant Trainer as "classification_trainer"
    
    User->>MainPy: "--config=config.py --workdir=./"
    MainPy->>MainPy: "Parse config.dataset_name"
    MainPy->>GetDataset: "get_dataset(dataset_name)"
    GetDataset-->>MainPy: "Dataset(train_iter, valid_iter, meta_data)"
    
    MainPy->>MainPy: "Parse config.model_name"
    MainPy->>ModelCls: "model_cls(config, meta_data)"
    ModelCls->>ModelCls: "build_flax_model()"
    ModelCls-->>MainPy: "flax_model, loss_fn, metrics_fn"
    
    MainPy->>TrainUtils: "initialize_model(flax_model, input_spec)"
    TrainUtils-->>MainPy: "params, model_state"
    
    MainPy->>TrainUtils: "TrainState(params, opt_state, ...)"
    MainPy->>TrainUtils: "jax_utils.replicate(train_state)"
    
    MainPy->>Trainer: "train(model, dataset, workdir, train_state)"
    
    loop "Training Loop"
        Trainer->>Trainer: "train_step_pmapped(train_state, batch)"
        Trainer->>Trainer: "eval_step_pmapped(train_state, val_batch)"
        Trainer->>TrainUtils: "save_checkpoint(workdir, train_state)"
    end
    
    Trainer-->>MainPy: "Final train_state"
```

**Diagram: Execution Flow from scenic/main.py**

**Sources:** [README.md:123-138]()

## What Scenic Provides

Scenic offers comprehensive infrastructure for vision research:

### Boilerplate & Infrastructure
- Experiment launching with configuration management via `ml_collections.ConfigDict`
- Summary writing and logging with TensorBoard integration
- Profiling tools for performance analysis
- Distributed training support via `jax.pmap` and gradient synchronization

### Optimized Training Components
- Training and evaluation loops with data parallelism
- Standard losses and metrics for classification, segmentation, detection
- Bipartite matchers for object detection (e.g., DETR)
- Checkpointing with multiple format support

### Data Pipelines
- Input pipelines for popular vision datasets (ImageNet, COCO, etc.)
- BigTransfer preprocessing with 50+ registered operations
- Video augmentation with temporal consistency
- Integration with TensorFlow Datasets

### Baseline Models
Strong reference implementations including:
- **Vision Transformers**: ViT, MLP-Mixer with AugReg checkpoints
- **Object Detection**: DETR, Deformable DETR, OWL-ViT, CenterNet
- **Multimodal**: CLIP for vision-language tasks
- **CNNs**: ResNet, BiT-ResNet
- **Video**: ViViT for video classification
- **3D**: Point Cloud Transformer for 3D data

**Sources:** [README.md:28-37](), [README.md:40-101](), [scenic/projects/baselines/README.md:1-22]()

## Registry System

Scenic uses registries for extensibility without modifying library code:

| Registry Type | Location | Decorator/Function |
|---------------|----------|-------------------|
| **Datasets** | `dataset_lib/datasets.py` | `@add_dataset` decorator |
| **Models** | `model_lib/models.py` (library)<br/>`projects/*/main.py` (projects) | Manual registration in dict |
| **Trainers** | `train_lib/trainers.py` (library)<br/>`projects/*/main.py` (projects) | Manual registration in dict |

The dataset registry uses **lazy importing** to avoid loading all dataset code at startup:

```python
# In dataset_lib/datasets.py
_REGISTRY = {}
_IMPORT_TABLE = {
    'imagenet': 'scenic.dataset_lib.datasets.imagenet_dataset',
    'bit': 'scenic.dataset_lib.datasets.big_transfer.datasets',
    # ...
}

@dataclasses.dataclass
def add_dataset(dataset_name):
    """Decorator to register a dataset function."""
    # Registers dataset_fn under dataset_name
```

**Sources:** [scenic/projects/README.md:236-249]()

## State-of-the-Art Models

Scenic hosts implementations from numerous published papers, including:

**Projects Developed in Scenic:**
- **ViViT**: Video Vision Transformer
- **OWL-ViT**: Open-vocabulary object detection
- **UnLoc**: Unified framework for video localization
- **Token Turing Machines**: Transformers with external memory
- **MatFormer**: Nested transformer for elastic inference

**Baseline Reproductions:**
- **ViT**: Vision Transformer with AugReg training
- **DETR**: Detection Transformer
- **CLIP**: Vision-language contrastive learning
- **MLP-Mixer**: All-MLP architecture
- **SAM**: Segment Anything Model

For complete lists and checkpoint downloads, see:
- Research projects: [scenic/projects/README.md]()
- Baseline models: [scenic/projects/baselines/README.md]()

**Sources:** [README.md:40-101](), [scenic/projects/README.md:1-197]()

## Getting Started Pointer

To begin using Scenic:

1. **Installation**: Clone the repository and install dependencies
   ```shell
   git clone https://github.com/google-research/scenic.git
   cd scenic
   pip install .
   ```

2. **Run a baseline**: Train ViT on ImageNet
   ```shell
   python scenic/main.py -- \
     --config=scenic/projects/baselines/configs/imagenet/imagenet_vit_config.py \
     --workdir=./
   ```

3. **Explore projects**: Browse `projects/baselines/` for reference implementations

For detailed instructions, see [Getting Started](#5) and [Training Your First Model](#5.2).

**Sources:** [README.md:123-144]()

## Design Principles Summary

Scenic's architecture embodies these key principles:

| Principle | Implementation |
|-----------|----------------|
| **Minimal Abstraction** | Fork and customize rather than over-abstract |
| **Spectrum of Customization** | From config-only to fully custom implementations |
| **Production-Ready** | Multi-device, multi-host training with careful batch handling |
| **Well-Tested Core** | Shared libraries thoroughly tested, projects can experiment freely |
| **Lazy Loading** | Registry pattern with deferred imports for fast startup |
| **Configuration-Driven** | `ml_collections.ConfigDict` for reproducible experiments |

**Sources:** [README.md:104-121](), [README.md:147-196]()

---

# Page: Core Architecture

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

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/projects/baselines/pondernet/pondernet_trainer.py](scenic/projects/baselines/pondernet/pondernet_trainer.py)
- [scenic/projects/baselines/universal_transformer/trainer.py](scenic/projects/baselines/universal_transformer/trainer.py)
- [scenic/projects/owl_vit/trainer.py](scenic/projects/owl_vit/trainer.py)
- [scenic/train_lib/classification_trainer.py](scenic/train_lib/classification_trainer.py)
- [scenic/train_lib/tests/test_train_utils.py](scenic/train_lib/tests/test_train_utils.py)
- [scenic/train_lib/train_utils.py](scenic/train_lib/train_utils.py)
- [scenic/train_lib/transfer/linear_probe_utils.py](scenic/train_lib/transfer/linear_probe_utils.py)
- [scenic/train_lib/transfer/transfer_trainer.py](scenic/train_lib/transfer/transfer_trainer.py)

</details>



The Scenic Training System is the core infrastructure that manages the training and evaluation of models in the Scenic library. It provides utilities for initializing models, optimizing parameters, tracking state, and coordinating the training loop across devices. This document explains the key components of the training system, their relationships, and how they work together to train computer vision models.

For information about specific model architectures, see [Model Framework](#2.3), and for dataset handling see [Dataset System](#2.2).

## Training State Management

At the heart of Scenic's training system is the `TrainState` class, which encapsulates the entire state of training.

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
        +__getitem__(item)
        +get(keyname, default)
    }
```

The `TrainState` class is a structured dataclass that holds:

- `tx`: The gradient transformation function from Optax
- `opt_state`: The optimizer state
- `params`: The model parameters
- `global_step`: Current training step counter
- `model_state`: Additional model state (like batch normalization statistics)
- `rng`: JAX random number generator key for reproducibility
- `metadata`: Arbitrary metadata for tracking information

The `TrainState` class supports dictionary-like access to its fields via `__getitem__` and `get` methods, making it easier to access specific components.

Sources: [scenic/train_lib/train_utils.py:49-82]()

## Training Loop Architecture

The training loop orchestrates the entire training process, from initialization to evaluation and checkpointing.

```mermaid
flowchart TD
    start["Train Entry Point"] --> initialize["Initialize Model & Optimizer"]
    initialize --> replicate["Replicate TrainState across devices"]
    replicate --> setup["Set up metrics tracking & logging"]
    setup --> loop["Training Loop"]
    
    subgraph loop["Training Loop"]
        fetch["Fetch next batch"] --> 
        train_step["Execute train_step (pmapped)"] -->
        collect_metrics["Collect & log metrics"] -->
        check_eval{"Evaluation step?"}
        
        check_eval -- Yes --> run_eval["Run evaluation"]
        check_eval -- No --> check_ckpt
        run_eval --> check_ckpt["Checkpoint step?"]
        
        check_ckpt -- Yes --> save_ckpt["Save checkpoint"]
        check_ckpt -- No --> check_continue
        save_ckpt --> check_continue["Continue training?"]
        
        check_continue -- Yes --> fetch
        check_continue -- No --> end["Return final state"]
    end
```

Key components of the training loop include:

1. **Initialization**: Setting up the model, optimizer, dataset iterators, and metrics tracking
2. **Training Step**: Executing `train_step` on each batch to update model parameters
3. **Evaluation**: Periodically evaluating the model on validation data
4. **Checkpointing**: Saving model state at regular intervals
5. **Logging**: Recording metrics for monitoring training progress

Sources: [scenic/train_lib/classification_trainer.py:207-423](), [scenic/train_lib/transfer/transfer_trainer.py:258-551]()

## Training and Evaluation Steps

The core of the training system consists of the `train_step` and `eval_step` functions, which define how parameters are updated during training and how the model is evaluated.

```mermaid
flowchart LR
    subgraph train_step["train_step"]
        direction TB
        t_in["TrainState, Batch"] --> t_prep["Prepare batch & RNG"]
        t_prep --> t_loss["Define loss function"]
        t_loss --> t_grad["Compute gradients"]
        t_grad --> t_clip["Optional: Clip gradients"]
        t_clip --> t_update["Update parameters via tx"]
        t_update --> t_metrics["Calculate metrics"]
        t_metrics --> t_out["New TrainState, Metrics"]
    end
    
    subgraph eval_step["eval_step"]
        direction TB
        e_in["TrainState, Batch"] --> e_apply["Apply model (no gradients)"]
        e_apply --> e_metrics["Calculate metrics"]
        e_metrics --> e_out["Metrics, Logits"]
    end
```

### Train Step

The `train_step` function:
1. Takes the current `TrainState` and a batch of data
2. Prepares the batch (applying any necessary transformations like mixup)
3. Creates a loss function closure 
4. Computes gradients with respect to model parameters
5. Optionally clips gradients to prevent instability
6. Updates parameters using the optimizer (`tx`)
7. Calculates metrics and returns the updated state

### Eval Step

The `eval_step` function:
1. Takes the current `TrainState` and a batch of data
2. Applies the model to the data (in evaluation mode)
3. Calculates evaluation metrics
4. Returns metrics and model outputs

These functions are typically wrapped with `jax.pmap` for parallel execution across devices.

Sources: [scenic/train_lib/classification_trainer.py:50-204](), [scenic/train_lib/transfer/transfer_trainer.py:53-205]()

## Gradient Accumulation and Processing

Scenic supports gradient accumulation to enable training with larger effective batch sizes even when memory is limited.

```mermaid
flowchart TD
    start["accumulate_gradients"] --> check{"accum_steps > 1?"}
    
    check -- Yes --> split["Split batch into micro-batches"]
    split --> loop["For each micro-batch"]
    
    loop --> compute["Compute gradients"]
    compute --> accumulate["Accumulate gradients"]
    accumulate --> loop_continue{"More micro-batches?"}
    loop_continue -- Yes --> compute
    loop_continue -- No --> normalize["Normalize accumulated gradients"]
    
    check -- No --> single["Compute single gradient"]
    
    single --> return["Return gradients, state, metrics"]
    normalize --> return
```

The system also provides utilities for gradient clipping, helping prevent exploding gradients during training.

Sources: [scenic/train_lib/train_utils.py:981-1073]()

## Optimization Integration

Scenic integrates with Optax for optimization, providing a flexible system for configuring optimizers and learning rate schedules.

```mermaid
flowchart TD
    config["Optimizer Config"] --> get_optimizer["get_optimizer()"]
    
    subgraph get_optimizer["get_optimizer()"]
        direction TB
        check_decay{"Has weight decay?"} -- Yes --> add_decay["Add weight decay"]
        check_decay -- No --> check_clip
        
        add_decay --> check_clip{"Has gradient clipping?"}
        check_clip -- Yes --> add_clip["Add gradient clipping"]
        check_clip -- No --> check_freeze
        
        add_clip --> check_freeze{"Has frozen params?"}
        check_freeze -- Yes --> create_mask["Create parameter mask"]
        check_freeze -- No --> create_optim
        
        create_mask --> create_optim["Create main optimizer"]
        create_optim --> chain["Chain optimizers"]
    end
    
    get_optimizer --> tx["GradientTransformation"]
```

The optimization system supports:

1. **Multiple Optimizer Types**: Including SGD, Adam, AdamW, LAMB, and more
2. **Weight Decay**: Configurable L2 regularization with ability to skip biases
3. **Gradient Clipping**: Multiple methods including global norm and adaptive clipping
4. **Parameter Freezing**: Ability to selectively freeze parts of the model
5. **Learning Rate Schedules**: Various schedules including constant, cosine, and stepped

Sources: [scenic/train_lib/optimizers.py:43-163]()

## Model Initialization

Scenic provides utilities for initializing models from scratch or from pretrained weights.

```mermaid
flowchart TD
    start["initialize_model"] --> create_dummy["Create dummy inputs"]
    create_dummy --> init_fn["Create initialization function"]
    init_fn --> init_model["Initialize model on CPU"]
    init_model --> head_bias{"Init head bias specified?"}
    head_bias -- Yes --> set_bias["Set head bias"]
    head_bias -- No --> count_params
    set_bias --> count_params["Count trainable parameters"]
    count_params --> count_flops["Count FLOPs (optional)"]
    count_flops --> return["Return params, state, stats"]
```

For initializing from pretrained weights:

```mermaid
flowchart TD
    start["init_from_pretrain_state"] --> check["Find matching parameters"]
    check --> replace["Replace with pretrained values"]
    replace --> model_state{"Has model state?"}
    model_state -- Yes --> restore_state["Restore model state"]
    model_state -- No --> return["Return updated TrainState"]
    restore_state --> return
```

Sources: [scenic/train_lib/train_utils.py:107-349](), [scenic/train_lib/pretrain_utils.py:84-134]()

## Transfer Learning Support

Scenic has dedicated support for transfer learning, including few-shot learning and linear probing.

```mermaid
flowchart TD
    subgraph transfer_trainer["Transfer Learning Trainer"]
        direction TB
        standard["Standard Training Loop"] 
        few_shot["Few-shot Evaluation"]
        linear_probe["Linear Probe"]
        
        standard --> rep_fn["representation_fn"]
        rep_fn --> few_shot
        rep_fn --> linear_probe
    end
    
    transfer_trainer --> eval_results["Evaluation Results"]
```

The representation function extracts features from the model, which can then be used for efficient transfer learning without fine-tuning the entire model.

Sources: [scenic/train_lib/transfer/transfer_trainer.py:208-256](), [scenic/train_lib/transfer/linear_probe_utils.py:46-420]()

## Checkpointing and Metrics

Scenic provides utilities for saving and restoring checkpoints, as well as collecting and logging metrics.

```mermaid
flowchart TD
    subgraph save_checkpoint["save_checkpoint"]
        direction TB
        save_check{"Is lead host?"} -- Yes --> get_state["Get device state"]
        get_state --> write["Write checkpoint"]
        save_check -- No --> skip["Skip saving"]
    end
    
    subgraph restore_checkpoint["restore_checkpoint"]
        direction TB
        check_exist{"Assert exist?"} -- Yes --> verify["Verify checkpoint exists"]
        check_exist -- No --> restore["Restore from path"]
        verify --> restore
        restore --> return_state["Return restored state"]
    end
    
    subgraph log_metrics["log_eval_summary/log_train_summary"]
        direction TB
        stack["Stack metrics from all steps"] --> 
        normalize["Normalize metrics"] --> 
        write_scalars["Write to metric writer"] -->
        flush["Flush writer"]
    end
```

The metrics system handles:
1. Collecting metrics from distributed training
2. Normalizing metrics based on batch sizes
3. Logging metrics for visualization
4. Detecting NaN values to catch training divergence

Sources: [scenic/train_lib/train_utils.py:611-701](), [scenic/train_lib/train_utils.py:845-906](), [scenic/train_lib/train_utils.py:909-978]()

## Device Management

Scenic handles training across multiple devices using JAX's parallelism primitives.

```mermaid
flowchart TD
    replicate["jax_utils.replicate(train_state)"] --> 
    pmap_train["jax.pmap(train_step)"] -->
    pmap_eval["jax.pmap(eval_step)"] -->
    sync["sync_model_state_across_replicas"]
    
    subgraph sync["sync_model_state_across_replicas"]
        direction TB
        check_state{"Has model state?"} -- Yes --> average["Average batch stats"]
        check_state -- No --> return["Return unchanged"]
        average --> return_new["Return updated state"]
    end
```

Key aspects include:
1. Replicating the training state across devices
2. Using `pmap` to parallelize operations
3. Synchronizing model state (especially batch normalization statistics) across devices
4. Providing utilities like `barrier_across_hosts` for synchronization across hosts

Sources: [scenic/train_lib/train_utils.py:579-608](), [scenic/train_lib/classification_trainer.py:288-316]()

## Complete Training Flow

Putting it all together, here's the complete flow of a training run in Scenic:

```mermaid
flowchart TD
    config["Configuration"] --> get_dataset["Load Dataset"]
    config --> build_model["Build Model"]
    
    get_dataset --> dataset["Dataset w/ Iterators"]
    build_model --> model["Model Definition"]
    
    dataset --> trainer["Trainer"]
    model --> trainer
    config --> trainer
    
    trainer --> init["Initialize Model & State"]
    init --> replicate["Replicate Across Devices"]
    replicate --> main_loop["Main Training Loop"]
    
    main_loop --> train_steps["Execute Training Steps"]
    train_steps --> maybe_log{"Log Summary?"}
    maybe_log -- Yes --> log_train["Log Training Metrics"]
    maybe_log -- No --> maybe_eval
    
    log_train --> maybe_eval{"Evaluation Step?"}
    maybe_eval -- Yes --> eval["Run Evaluation"]
    maybe_eval -- No --> maybe_ckpt
    
    eval --> maybe_ckpt{"Checkpoint Step?"}
    maybe_ckpt -- Yes --> save_ckpt["Save Checkpoint"]
    maybe_ckpt -- No --> continue
    
    save_ckpt --> continue{"Continue Training?"}
    continue -- Yes --> train_steps
    continue -- No --> return_results["Return Results"]
```

This flow shows how all the components of the training system work together to enable efficient training of computer vision models.

Sources: [scenic/train_lib/classification_trainer.py:207-423](), [scenic/train_lib/transfer/transfer_trainer.py:258-551]()

## Project-specific Training Extensions

While the core training system is general, Scenic includes project-specific extensions for specialized models:

1. **ViViT Training**: Extensions for training video vision transformers
2. **DETR Training**: Specialized training for detection transformers
3. **Multimodal Training**: Support for training models with multiple input modalities
4. **Universal Transformer**: Training utilities for transformer-based architectures

These extensions follow the same general pattern but include project-specific logic for handling specialized model architectures and training procedures.

Sources: [scenic/projects/vivit/train_utils.py:58-182](), [scenic/projects/baselines/detr/train_utils.py:42-151]()

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/common_lib/debug_utils.py](scenic/common_lib/debug_utils.py)
- [scenic/common_lib/tests/test_debug_utils.py](scenic/common_lib/tests/test_debug_utils.py)
- [scenic/dataset_lib/dataset_utils.py](scenic/dataset_lib/dataset_utils.py)
- [scenic/dataset_lib/imagenet_dataset.py](scenic/dataset_lib/imagenet_dataset.py)

</details>



## Purpose and Scope

This document describes Scenic's dataset infrastructure, which provides a standardized interface for loading, preprocessing, and batching data for training and evaluation. The system is built around a central `Dataset` dataclass that wraps TensorFlow Datasets iterators and adds Scenic-specific functionality such as device sharding, batch padding, and metadata management.

For information about data preprocessing operations (BigTransfer pipelines, video augmentations), see [Data Preprocessing](#3). For model-specific data requirements, see [Model Framework](#2.3).

---

## Core Data Structure: The Dataset Dataclass

The `Dataset` dataclass defined in [scenic/dataset_lib/dataset_utils.py:42-90]() is the fundamental data structure returned by all dataset constructors in Scenic. It standardizes the interface between data loading and training/evaluation loops.

```mermaid
classDiagram
    class Dataset {
        +DatasetIteratorType train_iter
        +DatasetIteratorType valid_iter
        +DatasetIteratorType test_iter
        +Dict meta_data
        +DatasetType train_ds
        +DatasetType valid_ds
        +DatasetType test_ds
        +List train_multi_iter
        +List valid_multi_iter
        +List test_multi_iter
    }
    
    class DatasetIterator {
        <<interface>>
        yields batches
    }
    
    class Batch {
        +ndarray inputs
        +ndarray label
        +ndarray batch_mask
        +other fields
    }
    
    Dataset --> DatasetIterator : "contains"
    DatasetIterator --> Batch : "yields"
    
    note for Dataset "Frozen dataclass defined at\ndataset_utils.py:42-90"
    note for Batch "Dict of numpy arrays\nwith shape [num_devices, bs_per_device, ...]"
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:42-90]()

### Dataset Fields

| Field | Type | Purpose |
|-------|------|---------|
| `train_iter` | `DatasetIteratorType \| None` | Iterator yielding training batches |
| `valid_iter` | `DatasetIteratorType \| None` | Iterator yielding validation batches |
| `test_iter` | `DatasetIteratorType \| None` | Iterator yielding test batches |
| `meta_data` | `Dict[str, Any]` | Dataset metadata (num_classes, input_shape, etc.) |
| `train_ds` | `DatasetType \| None` | Raw TensorFlow Dataset (before iteration) |
| `valid_ds` | `DatasetType \| None` | Raw validation TensorFlow Dataset |
| `test_ds` | `DatasetType \| None` | Raw test TensorFlow Dataset |
| `train_multi_iter` | `List[DatasetIteratorType] \| None` | Support for multiple training datasets |

### Standard Metadata Fields

The `meta_data` dictionary commonly includes:

| Key | Description | Used By |
|-----|-------------|---------|
| `input_shape` | Shape tuple for model initialization | Model initialization, compilation |
| `num_train_examples` | Total training examples | Computing training steps |
| `num_eval_examples` | Total validation examples | Computing evaluation steps |
| `num_test_examples` | Total test examples | Computing test steps |
| `num_classes` | Number of classes | Classification model heads |
| `target_is_onehot` | Whether labels are one-hot encoded | Loss functions, metrics |
| `input_dtype` | Data type of inputs | Model initialization |

**Sources:** [scenic/dataset_lib/dataset_utils.py:59-71]()

---

## Dataset Registration and Discovery

Scenic uses a registry pattern to enable configuration-driven dataset selection. Datasets are registered using the `@add_dataset` decorator, which allows them to be retrieved by name at runtime.

```mermaid
graph TB
    subgraph "Registration Phase"
        DatasetImpl["Dataset Implementation<br/>(e.g., imagenet_dataset.py)"]
        Decorator["@datasets.add_dataset('name')"]
        Registry["Global Registry<br/>_REGISTRY dict"]
        
        DatasetImpl -->|"decorated with"| Decorator
        Decorator -->|"registers function in"| Registry
    end
    
    subgraph "Lookup Phase"
        Config["Config File<br/>config.dataset_name = 'imagenet'"]
        GetDataset["datasets.get_dataset('imagenet')"]
        LazyImport["_IMPORT_TABLE<br/>Lazy import mapping"]
        DatasetFn["get_dataset function"]
        
        Config -->|"specifies name"| GetDataset
        GetDataset -->|"triggers import from"| LazyImport
        LazyImport -->|"imports module"| DatasetImpl
        GetDataset -->|"retrieves from"| Registry
        Registry -->|"returns"| DatasetFn
    end
    
    subgraph "Execution Phase"
        DatasetFn -->|"called with config params"| DatasetObj["Dataset dataclass instance"]
    end
    
    note1["datasets.py contains registry logic"]
    note2["Each dataset module has @add_dataset decorator"]
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:42-90](), [scenic/dataset_lib/imagenet_dataset.py:286]()

### Dataset Function Signature

A registered dataset function must accept specific keyword arguments and return a `Dataset` instance:

```python
@datasets.add_dataset('dataset_name')
def get_dataset(
    *,
    batch_size: int,
    eval_batch_size: int,
    num_shards: int,
    dtype_str: str = 'float32',
    shuffle_seed: int = 0,
    rng: Optional[Any] = None,
    dataset_configs: Optional[Dict] = None,
    dataset_service_address: Optional[str] = None
) -> dataset_utils.Dataset:
    # Implementation
```

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:286-376]()

---

## Data Pipeline Construction

The dataset system provides utilities to construct efficient data pipelines that integrate with TensorFlow Datasets and prepare data for JAX/Flax training.

```mermaid
flowchart TB
    subgraph "Pipeline Construction Flow"
        TFDS["get_dataset_tfds()<br/>Load from TFDS"]
        Pipeline["make_pipeline()<br/>Apply transformations"]
        Iterator["Create Iterator"]
        TFtoNP["tf_to_numpy()<br/>Convert TF tensors"]
        Pad["maybe_pad_batch()<br/>Pad incomplete batches"]
        Shard["shard() / shard_jit()<br/>Device sharding"]
        Prefetch["prefetch_to_device()<br/>Async loading to devices"]
        
        TFDS -->|"tf.data.Dataset"| Pipeline
        Pipeline -->|"preprocessed Dataset"| Iterator
        Iterator -->|"TF tensor batches"| TFtoNP
        TFtoNP -->|"numpy array batches"| Pad
        Pad -->|"padded batches + mask"| Shard
        Shard -->|"[n_devices, bs_per_dev, ...]"| Prefetch
        Prefetch -->|"async iterator"| TrainLoop["Training Loop"]
    end
    
    subgraph "Pipeline Operations (make_pipeline)"
        Cache["cache()<br/>Cache in memory"]
        Repeat["repeat()<br/>Infinite iteration"]
        Shuffle["shuffle()<br/>Shuffle buffer"]
        Map["map(preprocess_fn)<br/>Apply preprocessing"]
        Batch["batch()<br/>Batch examples"]
        PrefetchDS["prefetch()<br/>TF prefetch"]
        
        Cache --> Repeat
        Repeat --> Shuffle
        Shuffle --> Map
        Map --> Batch
        Batch --> PrefetchDS
    end
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:610-725]()

### Core Pipeline Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `get_dataset_tfds` | [dataset_utils.py:610-633]() | Load dataset from TFDS with even splitting across processes |
| `make_pipeline` | [dataset_utils.py:635-686]() | Construct preprocessing pipeline with caching, shuffling, batching |
| `get_data` | [dataset_utils.py:688-725]() | Convenience wrapper combining get_dataset_tfds + make_pipeline |
| `load_split_from_tfds_builder` | [dataset_utils.py:411-483]() | Load from TFDS builder with custom preprocessing |

**Sources:** [scenic/dataset_lib/dataset_utils.py:610-725]()

### Pipeline Configuration Options

The `make_pipeline` function accepts the following key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cache` | `str` | `'loaded'` | When to cache: `'loaded'`, `'batched'`, `False` |
| `repeats` | `int \| None` | `None` | Number of epochs (None = infinite) |
| `repeat_after_batching` | `bool` | `False` | Whether to repeat after or before batching |
| `shuffle_buffer_size` | `int \| None` | `None` | Size of shuffle buffer |
| `prefetch` | `int \| str` | `2` | Prefetch buffer size or `'autotune'` |
| `ignore_errors` | `bool` | `False` | Skip broken examples |
| `drop_remainder` | `bool` | `True` | Drop incomplete batches |

**Sources:** [scenic/dataset_lib/dataset_utils.py:635-686]()

---

## Batch Processing and Sharding

After loading from TensorFlow, batches must be converted to NumPy, padded if necessary, and sharded across devices for distributed training.

```mermaid
graph LR
    subgraph "Batch Processing Pipeline"
        TFBatch["TF Tensor Batch<br/>[batch_size, ...]"]
        NPBatch["NumPy Batch<br/>[batch_size, ...]"]
        PaddedBatch["Padded Batch<br/>[batch_size, ...]<br/>+ batch_mask"]
        ShardedBatch["Sharded Batch<br/>[n_devices, bs/n_devices, ...]"]
        DeviceBatch["Device-Placed Batch<br/>Async on accelerators"]
        
        TFBatch -->|"tf_to_numpy()"| NPBatch
        NPBatch -->|"maybe_pad_batch()"| PaddedBatch
        PaddedBatch -->|"shard() or shard_jit()"| ShardedBatch
        ShardedBatch -->|"prefetch_to_device()"| DeviceBatch
    end
    
    note1["tf_to_numpy: dataset_utils.py:293-304"]
    note2["maybe_pad_batch: dataset_utils.py:92-179"]
    note3["shard: dataset_utils.py:182-204"]
    note4["shard_jit: dataset_utils.py:207-243"]
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:92-304]()

### tf_to_numpy: TensorFlow to NumPy Conversion

The `tf_to_numpy` function converts TensorFlow tensors to NumPy arrays using zero-copy conversion:

```python
def tf_to_numpy(batch):
    """Convert an input batch from tf Tensors to numpy arrays."""
    convert_data = lambda x: x._numpy()  # Zero-copy conversion
    return jax.tree_util.tree_map(convert_data, batch)
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:293-304]()

### maybe_pad_batch: Handling Incomplete Batches

The `maybe_pad_batch` function ensures all batches have the same size by zero-padding incomplete batches and adding a `batch_mask`:

| Parameter | Purpose |
|-----------|---------|
| `batch` | Input batch dictionary |
| `train` | If `True`, raises error on incomplete batch (training drops remainder) |
| `batch_size` | Target batch size |
| `pixel_level` | If `True`, creates pixel-level mask (for segmentation) |
| `inputs_key` | Key to determine current batch size |
| `batch_dim` | Batch dimension index (default 0, can differ after sharding) |

**Returns:** Batch dictionary with `batch_mask` field added (1.0 for real data, 0.0 for padding)

**Sources:** [scenic/dataset_lib/dataset_utils.py:92-179]()

### shard: pmap-Style Data Parallelism

The `shard` function reshapes batches for `pmap`-based data parallelism:

```python
# Input shape:  [host_batch_size, height, width, channels]
# Output shape: [n_devices, device_batch_size, height, width, channels]
```

```mermaid
graph TB
    subgraph "Sharding Example (n_devices=4, batch_size=32)"
        Input["Input Batch<br/>[32, 224, 224, 3]"]
        Output["Sharded Batch<br/>[4, 8, 224, 224, 3]"]
        
        Input -->|"reshape"| Output
        
        Dev0["Device 0: [8, 224, 224, 3]"]
        Dev1["Device 1: [8, 224, 224, 3]"]
        Dev2["Device 2: [8, 224, 224, 3]"]
        Dev3["Device 3: [8, 224, 224, 3]"]
        
        Output -.-> Dev0
        Output -.-> Dev1
        Output -.-> Dev2
        Output -.-> Dev3
    end
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:182-204]()

### shard_jit: jit-Style Sharding with JAX Arrays

The `shard_jit` function creates globally sharded JAX arrays for use in jit-compiled pipelines, compatible with JAX's new sharding API:

```python
def shard_jit(
    data: PyTree,
    global_devices: np.ndarray,
    mesh_axis: tuple[str, ...] = ('devices',),
) -> PyTree:
    """Shards data for use in jit-based pipelines."""
```

This function:
1. Creates a `jax.sharding.Mesh` over global devices
2. Splits data across local devices
3. Creates globally sharded JAX arrays using `make_array_from_single_device_arrays`

**Sources:** [scenic/dataset_lib/dataset_utils.py:207-243]()

---

## TensorFlow Datasets Integration

Scenic integrates with TensorFlow Datasets (TFDS) for standardized dataset access while providing Scenic-specific enhancements.

```mermaid
graph TB
    subgraph "TFDS Integration Architecture"
        TFDSBuilder["tfds.builder()<br/>Get dataset builder"]
        EvenSplit["tfds.even_splits()<br/>Split across processes"]
        AsDataset["builder.as_dataset()<br/>Load process shard"]
        Options["tf.data.Options<br/>Set threading options"]
        
        TFDSBuilder -->|"dataset builder"| EvenSplit
        EvenSplit -->|"process-specific split"| AsDataset
        AsDataset -->|"tf.data.Dataset"| Options
        Options -->|"optimized dataset"| Pipeline["make_pipeline()"]
    end
    
    subgraph "TFDS Features"
        SkipDecode["Skip Decoding<br/>tfds.decode.SkipDecoding()"]
        ReadConfig["ReadConfig<br/>skip_prefetch, add_tfds_id"]
        DownloadPrepare["download_and_prepare()<br/>Auto-download"]
        
        SkipDecode -.->|"decoders param"| AsDataset
        ReadConfig -.->|"read_config param"| AsDataset
        DownloadPrepare -.->|"ensures availability"| AsDataset
    end
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:610-633]()

### get_dataset_tfds Function

The `get_dataset_tfds` function is the primary interface for loading TFDS datasets:

```python
def get_dataset_tfds(
    dataset: str,
    split: str,
    shuffle_files: bool = True,
    data_dir: Optional[str] = None,
    skip_decode: Optional[Union[Sequence[str], Dict[Any, Any]]] = ('image',),
):
    """Data provider."""
```

Key features:
- **Even splitting**: Uses `tfds.even_splits` to distribute data across processes
- **Skip decoding**: Defers image decoding for efficiency (default: skip 'image' field)
- **TFDS ID tracking**: Adds unique IDs to examples via `add_tfds_id=True`
- **Process-aware**: Each process loads its assigned shard

**Sources:** [scenic/dataset_lib/dataset_utils.py:610-633]()

### Threading and Performance Options

The dataset system configures TensorFlow threading for optimal performance:

```python
def _add_tpu_host_options(data):
    options = tf.data.Options()
    options.threading.private_threadpool_size = 48
    options.threading.max_intra_op_parallelism = 1
    return data.with_options(options)
```

**Sources:** [scenic/dataset_lib/dataset_utils.py:786-791]()

---

## Example: ImageNet Dataset Implementation

The ImageNet dataset implementation demonstrates best practices for creating Scenic-compatible datasets.

```mermaid
graph TB
    subgraph "ImageNet Dataset Flow"
        Register["@datasets.add_dataset('imagenet')<br/>imagenet_dataset.py:286"]
        GetDataset["get_dataset() function<br/>imagenet_dataset.py:287-376"]
        
        LoadTrain["imagenet_load_split(train=True)<br/>imagenet_dataset.py:209-284"]
        LoadEval["imagenet_load_split(train=False)"]
        
        PreprocessTrain["preprocess_for_train()<br/>Random crop, flip<br/>imagenet_dataset.py:155-186"]
        PreprocessEval["preprocess_for_eval()<br/>Center crop<br/>imagenet_dataset.py:188-206"]
        
        TFDSBuilder["tfds.builder('imagenet2012')"]
        ProcessSplit["Process-specific split<br/>train[start:end]"]
        
        Register --> GetDataset
        GetDataset --> LoadTrain
        GetDataset --> LoadEval
        
        LoadTrain --> TFDSBuilder
        LoadTrain --> ProcessSplit
        LoadTrain --> PreprocessTrain
        
        LoadEval --> TFDSBuilder
        LoadEval --> ProcessSplit
        LoadEval --> PreprocessEval
    end
    
    subgraph "Pipeline Construction"
        TrainPipeline["Train Pipeline<br/>cache → repeat → shuffle → map → batch → prefetch"]
        EvalPipeline["Eval Pipeline<br/>cache → map → batch → repeat → prefetch"]
        
        PreprocessTrain --> TrainPipeline
        PreprocessEval --> EvalPipeline
    end
    
    subgraph "Post-Processing"
        TFtoNP["tf_to_numpy()"]
        Pad["maybe_pad_batch()"]
        ShardBatch["shard()"]
        Prefetch["jax_utils.prefetch_to_device()"]
        
        TrainPipeline --> TFtoNP
        EvalPipeline --> TFtoNP
        TFtoNP --> Pad
        Pad --> ShardBatch
        ShardBatch --> Prefetch
        Prefetch --> DatasetObj["Dataset(train_iter, valid_iter, meta_data)"]
    end
```

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:286-376]()

### Dataset Function Structure

The ImageNet `get_dataset` function follows this structure:

1. **Configuration**: Parse dataset configs and set up dtype
2. **Load splits**: Create train and validation `tf.data.Dataset` instances
3. **Optional dataset service**: Distribute training data if service address provided
4. **Post-processing pipeline**: Apply `tf_to_numpy`, `maybe_pad_batch`, `shard`
5. **Device prefetching**: Use `jax_utils.prefetch_to_device` for async loading
6. **Metadata**: Construct metadata dictionary
7. **Return**: Create and return `Dataset` instance

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:286-376]()

### Preprocessing Functions

| Function | Purpose | Applied To |
|----------|---------|------------|
| `distorted_bounding_box_crop` | Random crop with distorted bounding box | Training images |
| `_decode_and_random_crop` | Decode and random crop with fallback | Training images |
| `_decode_and_center_crop` | Decode and deterministic center crop | Evaluation images |
| `normalize_image` | Mean/std normalization | All images |

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:39-207]()

### Training vs. Evaluation Pipeline Differences

| Aspect | Training Pipeline | Evaluation Pipeline |
|--------|------------------|---------------------|
| **Caching** | After decode, before augmentation | After decode |
| **Repeat** | Before batch (`repeat()` first) | After batch |
| **Augmentation** | Random crop, random flip | Center crop only |
| **Shuffling** | 16 * batch_size buffer | No shuffling |
| **Drop remainder** | `drop_remainder=True` | `drop_remainder=False` |
| **Batch padding** | Not needed (remainder dropped) | Applied to last batch |

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:269-282]()

### Complete Iterator Construction Example

From ImageNet dataset implementation:

```python
train_iter = iter(train_ds)
train_iter = map(dataset_utils.tf_to_numpy, train_iter)
train_iter = map(maybe_pad_batches_train, train_iter)
train_iter = map(shard_batches, train_iter)
train_iter = jax_utils.prefetch_to_device(train_iter, prefetch_buffer_size)
```

This pipeline:
1. Creates iterator from `tf.data.Dataset`
2. Converts TF tensors to NumPy (zero-copy)
3. Pads incomplete batches and adds `batch_mask`
4. Shards across devices: `[bs, ...] → [n_devices, bs/n_devices, ...]`
5. Prefetches to accelerator devices asynchronously

**Sources:** [scenic/dataset_lib/imagenet_dataset.py:354-358]()

---

## Additional Utilities

### Data Augmentation: Mixup

The `mixup` function implements mixup augmentation (Zhang et al., 2017):

```python
def mixup(
    batch: Dict['str', jnp.ndarray],
    alpha: float = 1.0,
    image_format: str = 'NHWC',
    input_key: str = 'inputs',
    label_key: str = 'label',
    rng: Optional[Any] = None
) -> Dict['str', jnp.ndarray]:
    """Mixes images and labels within a single batch."""
```

Mixup creates new training examples by linear interpolation:
- `mixed_images[i] = λ * images[i] + (1-λ) * images[-(i+1)]`
- `mixed_labels[i] = λ * labels[i] + (1-λ) * labels[-(i+1)]`
- λ is sampled from `Beta(α, α)`

Supports both NumPy (in input pipeline) and JAX (in train_step) backends.

**Sources:** [scenic/dataset_lib/dataset_utils.py:501-568]()

### Dataset Service Integration

For distributed training, Scenic supports TensorFlow's dataset service:

```python
def distribute(
    dataset: tf.data.Dataset,
    dataset_service_address: str,
    processing_mode: str = 'parallel_epochs'
) -> tf.data.Dataset:
    """Distribute dataset using tf.data service."""
```

This registers the dataset with a remote service and creates a distributed dataset that multiple workers can consume concurrently, avoiding redundant preprocessing work.

**Sources:** [scenic/dataset_lib/dataset_utils.py:769-784]()

### Prefetch Iterator

The `prefetch_iterator` function prefetches batches ahead of consumption:

```python
def prefetch_iterator(it, n):
    """Prefetches batches from an iterator.
    
    Runs iterator `it` ahead for `n` steps.
    """
```

This is a lightweight Python-level prefetching mechanism that complements TensorFlow's prefetching and `jax_utils.prefetch_to_device`.

**Sources:** [scenic/dataset_lib/dataset_utils.py:246-274]()

---

## Summary

The Scenic Dataset System provides a comprehensive infrastructure for data loading:

| Component | Key Classes/Functions | Purpose |
|-----------|----------------------|---------|
| **Core Structure** | `Dataset` dataclass | Standardized container for iterators and metadata |
| **Registration** | `@add_dataset` decorator | Configuration-driven dataset selection |
| **Pipeline** | `get_dataset_tfds`, `make_pipeline`, `get_data` | Efficient data loading with TFDS integration |
| **Batch Processing** | `tf_to_numpy`, `maybe_pad_batch`, `shard`, `shard_jit` | Convert, pad, and distribute batches |
| **Augmentation** | `mixup`, `augment_random_crop_flip` | Training-time data augmentation |
| **Distribution** | `distribute`, `prefetch_iterator` | Multi-process and multi-device support |

All dataset implementations follow this pattern:
1. Register with `@datasets.add_dataset('name')`
2. Accept standard parameters (`batch_size`, `eval_batch_size`, `num_shards`, etc.)
3. Load data from TFDS or custom sources
4. Apply preprocessing and augmentation
5. Construct pipeline with caching, shuffling, batching
6. Apply post-processing: `tf_to_numpy` → `maybe_pad_batch` → `shard` → `prefetch_to_device`
7. Return `Dataset` instance with iterators and metadata

**Sources:** [scenic/dataset_lib/dataset_utils.py:1-791](), [scenic/dataset_lib/imagenet_dataset.py:1-377]()

---

# Page: Model Framework

# Model Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/model_lib/base_models/base_model.py](scenic/model_lib/base_models/base_model.py)
- [scenic/model_lib/base_models/box_utils.py](scenic/model_lib/base_models/box_utils.py)
- [scenic/model_lib/base_models/classification_model.py](scenic/model_lib/base_models/classification_model.py)
- [scenic/model_lib/base_models/encoder_decoder_model.py](scenic/model_lib/base_models/encoder_decoder_model.py)
- [scenic/model_lib/base_models/model_utils.py](scenic/model_lib/base_models/model_utils.py)
- [scenic/model_lib/base_models/multilabel_classification_model.py](scenic/model_lib/base_models/multilabel_classification_model.py)
- [scenic/model_lib/base_models/regression_model.py](scenic/model_lib/base_models/regression_model.py)
- [scenic/model_lib/base_models/segmentation_model.py](scenic/model_lib/base_models/segmentation_model.py)
- [scenic/model_lib/base_models/tests/test_box_utils.py](scenic/model_lib/base_models/tests/test_box_utils.py)
- [scenic/model_lib/base_models/tests/test_model_utils.py](scenic/model_lib/base_models/tests/test_model_utils.py)
- [scenic/model_lib/base_models/tests/test_regression_model.py](scenic/model_lib/base_models/tests/test_regression_model.py)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



This document provides a detailed overview of the model framework in Scenic, which forms the foundation for building different types of machine learning models. The model framework establishes a consistent interface for defining models, computing losses, evaluating metrics, and interacting with the training system (described in [Training System](#2.1)).

## Model Hierarchy

Scenic organizes models into a class hierarchy with a common base class that provides a uniform interface for all models.

```mermaid
classDiagram
    direction TB
    class BaseModel {
        +dataset_meta_data
        +config
        +flax_model
        +get_metrics_fn()
        +get_metrics_fn_jit()
        +loss_function()
        +build_flax_model()
        +default_flax_model_config()
    }
    BaseModel <|-- ClassificationModel
    BaseModel <|-- MultiLabelClassificationModel
    BaseModel <|-- RegressionModel
    BaseModel <|-- SegmentationModel
    BaseModel <|-- EncoderDecoderModel
    
    ClassificationModel --> softmax_cross_entropy
    MultiLabelClassificationModel --> sigmoid_cross_entropy
    RegressionModel --> mean_squared_error
    SegmentationModel --> weighted_softmax_cross_entropy
    
    class ClassificationModel {
        +get_metrics_fn()
        +loss_function()
    }
    
    class MultiLabelClassificationModel {
        +get_metrics_fn()
        +loss_function()
    }
    
    class RegressionModel {
        +get_metrics_fn()
        +loss_function()
    }
    
    class SegmentationModel {
        +get_metrics_fn()
        +loss_function()
        +get_global_metrics_fn()
    }
    
    class EncoderDecoderModel {
        +get_metrics_fn()
        +loss_function()
    }
```

Sources: 
- [scenic/model_lib/base_models/base_model.py:82-191]()
- [scenic/model_lib/base_models/classification_model.py:87-199]()
- [scenic/model_lib/base_models/multilabel_classification_model.py:88-207]()
- [scenic/model_lib/base_models/regression_model.py:70-156]()
- [scenic/model_lib/base_models/segmentation_model.py:114-244]()

## Core Model Interface

Each model in Scenic implements a common interface defined by the `BaseModel` class. This ensures that all models can seamlessly interface with the training system.

```mermaid
flowchart TD
    subgraph "BaseModel Interface"
        A["get_metrics_fn()"] --> C["Returns metric function that computes model metrics"]
        B["loss_function()"] --> D["Computes the loss for a given batch"]
        E["build_flax_model()"] --> F["Creates the neural network architecture"]
        G["default_flax_model_config()"] --> H["Provides default configuration for the model"]
    end
```

Sources:
- [scenic/model_lib/base_models/base_model.py:130-190]()

### Initialization and Configuration

Model initialization follows a standard pattern:

```mermaid
sequenceDiagram
    participant C as Client Code
    participant BM as BaseModel.__init__
    participant CF as default_flax_model_config
    participant BF as build_flax_model
    
    C->>BM: initialize(config, dataset_meta_data)
    alt config is None
        BM->>CF: Get default config
    end
    BM->>BM: store config
    BM->>BM: store dataset_meta_data
    BM->>BF: Build Flax model
    BM->>BM: store flax_model
```

Sources:
- [scenic/model_lib/base_models/base_model.py:118-128]()

## Metrics System

The metrics system enables standardized evaluation across different model types, with metrics appropriate for each task.

```mermaid
flowchart TD
    subgraph "Metrics Computation Flow"
        A["get_metrics_fn()"] --> B["Returns task-specific metrics function"]
        B --> C["Metrics function"]
        C --> D["Computes metrics given logits and batch"]
        D --> E["Returns dict of (metric_sum, normalizer) tuples"]
    end
    
    subgraph "Metric Functions"
        F["weighted_correctly_classified"] 
        G["weighted_unnormalized_softmax_cross_entropy"]
        H["weighted_squared_error"]
        I["weighted_top_one_correctly_classified"]
        J["weighted_precision_at_k"]
        K["weighted_recall"]
        L["mean_iou"]
    end
```

Sources:
- [scenic/model_lib/base_models/model_utils.py:78-111]()
- [scenic/model_lib/base_models/model_utils.py:148-286]()
- [scenic/model_lib/base_models/classification_model.py:36-84]()
- [scenic/model_lib/base_models/multilabel_classification_model.py:36-85]()
- [scenic/model_lib/base_models/regression_model.py:32-67]()
- [scenic/model_lib/base_models/segmentation_model.py:64-111]()

### Task-Specific Metrics

Different model types use different metrics appropriate to their tasks:

| Model Type | Default Metrics |
|------------|-----------------|
| ClassificationModel | accuracy, loss |
| MultiLabelClassificationModel | prec@1, loss |
| RegressionModel | mean_squared_error |
| SegmentationModel | accuracy, loss, mean_iou (global) |

Sources:
- [scenic/model_lib/base_models/classification_model.py:28-33]()
- [scenic/model_lib/base_models/multilabel_classification_model.py:28-33]()
- [scenic/model_lib/base_models/regression_model.py:26-29]()
- [scenic/model_lib/base_models/segmentation_model.py:56-61]()
- [scenic/model_lib/base_models/segmentation_model.py:247-264]()

## Loss Functions

Scenic provides various loss functions suitable for different tasks:

```mermaid
flowchart TD
    subgraph "Loss Functions"
        A["Classification Loss Functions"]
        B["Regression Loss Functions"]
        C["Specialized Loss Functions"]
        
        A --> A1["weighted_softmax_cross_entropy"]
        A --> A2["weighted_sigmoid_cross_entropy"]
        A --> A3["focal_softmax_cross_entropy"]
        A --> A4["focal_sigmoid_cross_entropy"]
        
        B --> B1["weighted_mean_squared_error"]
        B --> B2["weighted_mean_absolute_error"]
        
        C --> C1["weighted_l1_loss"]
        C --> C2["weighted_box_l1_loss"]
        C --> C3["dice_loss"]
    end
```

Sources:
- [scenic/model_lib/base_models/model_utils.py:321-493]()
- [scenic/model_lib/base_models/model_utils.py:591-742]()
- [scenic/model_lib/base_models/model_utils.py:748-872]()
- [scenic/model_lib/base_models/model_utils.py:510-585]()
- [scenic/model_lib/base_models/model_utils.py:967-2492]()

### Loss Computation Flow

Each model type implements its own loss function that uses appropriate base loss functions:

```mermaid
flowchart TD
    subgraph "Model Loss Implementation"
        A["model.loss_function(logits, batch, model_params)"]
        B["Apply task-specific loss calculation"]
        C["Optional: Add L2 regularization"]
        D["Return total loss"]
        
        A --> B
        B --> C
        C --> D
    end
```

Sources:
- [scenic/model_lib/base_models/classification_model.py:154-186]()
- [scenic/model_lib/base_models/multilabel_classification_model.py:158-194]()
- [scenic/model_lib/base_models/regression_model.py:120-143]()
- [scenic/model_lib/base_models/segmentation_model.py:165-198]()

## Using and Extending the Model Framework

To create a new model in Scenic, you need to follow these steps:

1. Choose the appropriate base model class for your task
2. Implement `build_flax_model()` to define your model architecture
3. Implement `default_flax_model_config()` to provide default configuration
4. Optionally override `get_metrics_fn()` if you need custom metrics
5. Optionally override `loss_function()` if you need a custom loss

### Typical Usage Pattern

```mermaid
sequenceDiagram
    participant Main as Main Code
    participant Model as YourModel Class
    participant TrainingSystem as Training System
    
    Main->>Model: model = YourModel(config, dataset_meta_data)
    Model->>Model: build_flax_model()
    Main->>Model: flax_model = model.flax_model
    Main->>Model: Initialize model with dummy input
    
    loop Training
        TrainingSystem->>Model: loss = model.loss_function(logits, batch, params)
        TrainingSystem->>Model: metrics_fn = model.get_metrics_fn()
        TrainingSystem->>Model: metrics = metrics_fn(logits, batch)
    end
```

Sources:
- [scenic/model_lib/base_models/base_model.py:83-116]()
- [scenic/model_lib/base_models/classification_model.py:88-119]()
- [scenic/model_lib/base_models/multilabel_classification_model.py:89-122]()
- [scenic/model_lib/base_models/regression_model.py:71-102]()

## Advanced Attention Components

Scenic provides advanced attention components that can be used when implementing model architectures:

```mermaid
classDiagram
    class MultiHeadAttention {
        +num_heads
        +qkv_features
        +out_features
        +dropout_rate
        +attention_fn
        +__call__(inputs_q, inputs_kv, ...)
    }
    
    class MlpBlock {
        +mlp_dim
        +dropout_rate
        +activation_fn
        +__call__(inputs, deterministic)
    }
    
    class Add1DPositionEmbedding {
        +rescale_from
        +max_len
        +posemb_init
        +__call__(inputs)
    }
    
    class Add2DPositionEmbedding {
        +rescale_from
        +posemb_init
        +__call__(inputs)
    }
    
    class AddFixedSinCosPositionEmbedding {
        +temperature
        +__call__(inputs)
    }
    
    class RelativeAttentionBias {
        +num_heads
        +nd_shape
        +initializer
        +__call__()
    }
```

Sources:
- [scenic/model_lib/layers/attention_layers.py:256-396]()
- [scenic/model_lib/layers/attention_layers.py:399-437]()
- [scenic/model_lib/layers/attention_layers.py:485-535]()
- [scenic/model_lib/layers/attention_layers.py:538-585]()
- [scenic/model_lib/layers/attention_layers.py:637-662]()
- [scenic/model_lib/layers/attention_layers.py:665-756]()

## Box Utilities for Object Detection Models

For models that work with bounding boxes, Scenic provides specialized utilities:

```mermaid
flowchart TD
    subgraph "Box Utilities"
        A["Box Format Conversion"]
        B["Box IoU Computation"]
        C["Rotated Box Utilities"]
        
        A --> A1["box_cxcywh_to_xyxy"]
        A --> A2["box_xyxy_to_cxcywh"]
        A --> A3["box_cxcywh_to_yxyx"]
        
        B --> B1["box_iou"]
        B --> B2["generalized_box_iou"]
        
        C --> C1["cxcywha_to_corners"]
        C --> C2["corners_to_cxcywha"]
        C --> C3["intersect_line_segments"]
        C --> C4["intersect_rbox_edges"]
    end
```

Sources:
- [scenic/model_lib/base_models/box_utils.py:32-57]()
- [scenic/model_lib/base_models/box_utils.py:60-181]()
- [scenic/model_lib/base_models/box_utils.py:187-329]()

## Example Implementation Patterns

The following example shows the typical pattern for implementing model interfaces:

### ClassificationModel Implementation

```python
class ClassificationModel(base_model.BaseModel):
  """Defines commonalities between all classification models."""

  def get_metrics_fn(self, split: Optional[str] = None) -> base_model.MetricFn:
    """Returns a callable metric function for the model."""
    return functools.partial(
        classification_metrics_function,
        target_is_onehot=self.dataset_meta_data.get('target_is_onehot', False),
        metrics=_CLASSIFICATION_METRICS)

  def loss_function(self, logits: jnp.ndarray,
                   batch: base_model.Batch,
                   model_params: Optional[jnp.ndarray] = None) -> float:
    """Returns softmax cross entropy loss with an L2 penalty on the weights."""
    # Extract weights from batch if available
    weights = batch.get('batch_mask')
    
    # Convert labels to one-hot if needed
    if self.dataset_meta_data.get('target_is_onehot', False):
      one_hot_targets = batch['label']
    else:
      one_hot_targets = common_utils.onehot(batch['label'], logits.shape[-1])
    
    # Calculate loss
    sof_ce_loss = model_utils.weighted_softmax_cross_entropy(
        logits, one_hot_targets, weights,
        label_smoothing=self.config.get('label_smoothing'))
    
    # Add L2 regularization if configured
    if self.config.get('l2_decay_factor') is None:
      total_loss = sof_ce_loss
    else:
      l2_loss = model_utils.l2_regularization(model_params)
      total_loss = sof_ce_loss + 0.5 * self.config.l2_decay_factor * l2_loss
    
    return total_loss
```

Sources:
- [scenic/model_lib/base_models/classification_model.py:122-186]()

### MultiLabelClassificationModel Implementation

```python
class MultiLabelClassificationModel(base_model.BaseModel):
  """Defines commonalities between all multi-label classification models."""
  
  def get_metrics_fn(self, split: Optional[str] = None) -> base_model.MetricFn:
    """Returns a callable metric function for the model."""
    return functools.partial(
        multilabel_classification_metrics_function,
        target_is_multihot=self.dataset_meta_data.get('target_is_onehot', False),
        metrics=_MULTI_LABEL_CLASSIFICATION_METRICS)
        
  def loss_function(self, logits: jnp.ndarray,
                   batch: base_model.Batch,
                   model_params: Optional[jnp.ndarray] = None) -> float:
    """Returns sigmoid cross entropy loss with an L2 penalty on the weights."""
    # Similar implementation but uses sigmoid cross entropy instead
```

Sources:
- [scenic/model_lib/base_models/multilabel_classification_model.py:125-194]()

## Summary

The Model Framework in Scenic provides a highly structured yet flexible foundation for building various machine learning models. It enforces a consistent interface through the `BaseModel` class while allowing specialized implementations for different tasks like classification, multi-label classification, regression, and segmentation.

Key components include:
- Common model interfaces for metrics and loss computation
- Task-specific model implementations
- Comprehensive utilities for loss functions, metrics, and evaluation
- Support for various model architectures and extensions

This framework makes it easy to create new models that seamlessly integrate with Scenic's training system, dataset pipelines, and evaluation tools.

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/train_lib/lr_schedules.py](scenic/train_lib/lr_schedules.py)
- [scenic/train_lib/optax.py](scenic/train_lib/optax.py)
- [scenic/train_lib/tests/test_lr_schedules.py](scenic/train_lib/tests/test_lr_schedules.py)
- [scenic/train_lib/tests/test_optax.py](scenic/train_lib/tests/test_optax.py)

</details>



This page documents the optimization system in Scenic, which manages model parameter updates during training. The system provides flexible configuration options for optimizers, learning rate schedules, selective parameter updates, weight decay, and gradient clipping. It leverages the Optax library while adding Scenic-specific functionality.

## 1. Optimization System Overview

The Scenic optimization system consists of four main components that work together to update model parameters during training:

```mermaid
graph TD
    A["Configuration"] --> B["Optimizer Selection"]
    A --> C["Learning Rate Scheduling"]
    A --> D["Parameter Masking"]
    A --> E["Gradient Processing"]
    
    B --> F["Optimizer Chain"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Parameter Updates"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D,E,F,G component
```

The optimization process begins with a configuration that specifies:
- Which optimizer to use (SGD, Adam, Adafactor, etc.)
- Learning rate schedule parameters
- Which parameters to update/freeze
- Whether to apply weight decay
- How to handle gradients (e.g., clipping)

These components are combined into an optimization chain that produces parameter updates during training.

Sources: [scenic/train_lib/optimizers.py:1-164](), [scenic/train_lib/optax.py:1-51]()

## 2. Optimizer Configuration and Creation

### 2.1 Optimizer Creation Flow

The following diagram shows how optimizers are configured and created in Scenic:

```mermaid
flowchart TD
    A["ML Collections Config"] --> B["get_optax_optimizer_config()"]
    B --> C["get_optimizer()"]
    C --> D["Weight Decay Config"]
    C --> E["Gradient Clip Config"] 
    C --> F["Parameter Freezing"]
    
    D --> G["optax.chain()"]
    E --> G
    F --> G
    
    H["Learning Rate Function"] --> G
    
    G --> I["Optax Gradient Transformation"]
    
    J["Model Parameters"] --> C
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The optimizer creation process starts with an ML Collections configuration, which is processed and transformed into an Optax optimizer. The key functions involved are:

1. `get_optax_optimizer_config()`: Processes the configuration and handles backward compatibility
2. `get_optimizer()`: Creates an optimizer based on the configuration
3. `optax.chain()`: Combines multiple optimization operations

Sources: [scenic/train_lib/optimizers.py:43-164](), [scenic/train_lib/optax.py:182-301]()

### 2.2 Available Optimizers

Scenic supports all optimizers provided by Optax, plus some custom ones:

| Optimizer Type | Description | Configuration Key |
|----------------|-------------|------------------|
| SGD | Stochastic Gradient Descent | `optimizer: 'sgd'` |
| Momentum | SGD with momentum | `optimizer: 'sgd', momentum: 0.9` |
| AdamW | Adam with decoupled weight decay | `optimizer: 'adamw'` |
| LAMB | Layer-wise Adaptive Moments for Batch | `optimizer: 'lamb'` |
| Adafactor | Memory-efficient Adam variant | `optimizer: 'adafactor'` or `'scenic.scale_by_adafactor'` |
| Momentum HP | SGD-Momentum with half-precision accumulator | `optimizer: 'scenic.momentum_hp'` |

Example configuration:
```python
optimizer_config = ml_collections.ConfigDict({
    'optimizer': 'adamw',
    'b1': 0.9,
    'b2': 0.999,
    'weight_decay': 0.01,
    'skip_scale_and_bias_regularization': True
})
```

Sources: [scenic/train_lib/optimizers.py:43-164](), [scenic/train_lib/optax.py:332-370]()

## 3. Learning Rate Schedules

### 3.1 Learning Rate Schedule Types

Scenic provides various learning rate schedules that can be combined for complex behaviors:

```mermaid
graph TD
    A["get_learning_rate_fn()"] --> B["compound_lr_scheduler()"]
    B --> C["Base Schedule Types"]
    
    C --> D["constant"]
    C --> E["linear_warmup"]
    C --> F["cosine_decay"]
    C --> G["polynomial"]
    C --> H["exponential_decay"]
    C --> I["piecewise_constant"]
    C --> J["piecewise_linear"]
    C --> K["rsqrt_decay"]
    C --> L["decay_every"]
    C --> M["linear_decay"]
    C --> N["linear_cooldown"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Each schedule type implements a specific learning rate behavior:

| Schedule Type | Description |
|---------------|-------------|
| constant | Fixed learning rate |
| linear_warmup | Linearly increasing learning rate |
| cosine_decay | Cosine decay with optional restarts |
| polynomial | Polynomial decay to an end factor |
| exponential_decay | Exponential decay with optional staircase |
| piecewise_constant | Different rates at specified steps |
| piecewise_linear | Linear interpolation between rates |
| rsqrt_decay | Inverse square root decay |
| decay_every | Multiply by decay factor every n steps |
| linear_decay | Linear decrease to end learning rate |
| linear_cooldown | Linear decrease over cooldown period |

Sources: [scenic/train_lib/lr_schedules.py:21-293]()

### 3.2 Compound Learning Rate Schedules

A powerful feature of Scenic is the ability to combine multiple learning rate schedules through multiplication:

```python
lr_configs = {
    'learning_rate_schedule': 'compound',
    'factors': 'constant*linear_warmup*cosine_decay',
    'base_learning_rate': 0.001,
    'warmup_steps': 1000,
    'steps_per_cycle': 50000,
    'alpha': 0.1
}
```

This example creates a schedule that:
1. Starts at 0 (or `warmup_alpha` * base_lr)
2. Linearly increases to base_lr over 1000 steps
3. Applies cosine decay with a minimum value of 0.1 * base_lr

Sources: [scenic/train_lib/lr_schedules.py:179-291](), [scenic/train_lib/tests/test_lr_schedules.py:1-145]()

## 4. Parameter Selection and Masking

### 4.1 Parameter Masking System

Scenic allows for fine-grained control over which parameters are updated during training through a masking system:

```mermaid
flowchart TD
    A["Model Parameters"] --> B["make_mask_trees()"]
    C["Regular Expressions"] --> B
    B --> D["Parameter Masks"]
    D --> E["frozen_mask"]
    D --> F["weight_decay_mask"]
    D --> G["scheduler_masks"]
    
    E --> H["optax.masked(set_to_zero())"]
    F --> I["optax.masked(add_decayed_weights())"]
    G --> J["optax.masked(scale_by_schedule())"]
    
    H --> K["optax.chain()"]
    I --> K
    J --> K
    
    K --> L["Final Optimizer"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style L fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Parameter masks are created using regular expressions that match parameter names, allowing for:
- Freezing specific parameters
- Applying different learning rates to different parts of the model
- Controlling which parameters receive weight decay

Sources: [scenic/train_lib/optax.py:52-151](), [scenic/train_lib/optimizers.py:165-181]()

### 4.2 Common Parameter Selection Patterns

| Purpose | Configuration Example |
|---------|----------------------|
| Freeze encoder | `freeze_params_reg_exp: 'encoder'` |
| Skip weight decay on biases | `skip_scale_and_bias_regularization: True` |
| Different LRs for different layers | `schedule: {'heads': {'re': '.*/head/.*', 'lr_configs': {'base_learning_rate': 0.01}}, 'backbone': {'re': '.*', 'lr_configs': {'base_learning_rate': 0.001}}}` |

Sources: [scenic/train_lib/optimizers.py:122-161](), [scenic/train_lib/tests/test_optimizers.py:147-204]()

## 5. Weight Decay and Gradient Clipping

### 5.1 Weight Decay Implementation

Weight decay in Scenic can be applied in two ways:

1. **Integrated with optimizer**: For optimizers like AdamW that natively support decoupled weight decay
2. **As a separate operation**: Added to the optimizer chain for optimizers like SGD

The system allows for selective weight decay application:

```python
optimizer_config = {
    'optimizer': 'sgd',
    'weight_decay': 0.001,
    'skip_scale_and_bias_regularization': True  # Skip biases and batch norm scales
}
```

Sources: [scenic/train_lib/optimizers.py:78-101](), [scenic/train_lib/optax.py:266-292]()

### 5.2 Gradient Clipping

Gradient clipping helps stabilize training by limiting gradient magnitudes:

```python
grad_clip_config = {
    'clip_method': 'clip_by_global_norm',
    'clip_value': 1.0
}
```

Supported methods include:
- `clip_by_global_norm`: Clips by the global gradient norm
- `adaptive_grad_clip`: Adaptive gradient clipping
- `clip`: Element-wise clipping
- `clip_by_block_rms`: Clips by the block RMS value

For per-example gradients, additional options include:
- `per_example_clipping`: Enables per-example gradient clipping
- `optax_grad_pmean`: Aggregates gradients using `pmean`

Sources: [scenic/train_lib/optax.py:194-257](), [scenic/train_lib/optimizers.py:102-119]()

## 6. Initialization from Pretrained Models

An important aspect of optimization is parameter initialization, especially from pretrained models:

```mermaid
flowchart TD
    A["restore_pretrained_checkpoint()"] --> B["Load checkpoint"]
    B --> C["init_from_pretrain_state()"]
    C --> D["_replace_dict()"]
    D --> E["Parameter mapping"]
    E --> F["Updated TrainState"]
    
    G["init_params"] --> C
    H["mapping config"] --> C
    I["skip_regex"] --> C
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Key functions for parameter initialization:
- `restore_pretrained_checkpoint()`: Loads a checkpoint from disk
- `init_from_pretrain_state()`: Updates current parameters with pretrained ones
- `_replace_dict()`: Handles the parameter mapping

This system supports:
- Loading parameters from differently structured models
- Skipping certain parameters based on regex patterns
- Converting between parameter naming conventions

Sources: [scenic/train_lib/pretrain_utils.py:36-135](), [scenic/train_lib/pretrain_utils.py:137-204]()

## 7. Integration with Training Loop

The optimization system integrates with the training loop through the train step function:

```mermaid
flowchart TD
    A["Training Step"] --> B["Forward Pass"]
    B --> C["Loss Calculation"]
    C --> D["Gradient Computation"]
    D --> E["Gradient Processing"]
    E --> F["Gradient Clipping"]
    F --> G["Optimizer Update"]
    G --> H["Weight Decay"]
    H --> I["Update Model Parameters"]
    I --> J["New TrainState"]
    
    K["Learning Rate Function"] --> G
    L["Optimizer Configuration"] --> G
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
```

During each training step:
1. Forward pass computes model outputs
2. Loss is calculated
3. Gradients are computed via JAX automatic differentiation
4. Gradients may be processed (e.g., clipped, averaged across devices)
5. Optimizer applies updates based on the gradients and learning rate
6. Weight decay may be applied
7. Parameters are updated to produce a new model state

Sources: [scenic/projects/unloc/train_utils.py:408-541](), [scenic/projects/av_mae/trainer_multimodal.py:155-254]()

## 8. Common Usage Patterns

Below are examples of common optimization configurations in Scenic:

### Basic SGD with Momentum

```python
config.optimizer_configs = ml_collections.ConfigDict({
    'optimizer': 'sgd',
    'momentum': 0.9,
})
config.lr_configs = ml_collections.ConfigDict({
    'base_learning_rate': 0.1,
    'learning_rate_schedule': 'compound',
    'factors': 'constant*linear_warmup',
    'warmup_steps': 5000,
})
```

### AdamW with Cosine Decay

```python
config.optimizer_configs = ml_collections.ConfigDict({
    'optimizer': 'adamw',
    'b1': 0.9,
    'b2': 0.999,
    'weight_decay': 0.01,
    'skip_scale_and_bias_regularization': True,
})
config.lr_configs = ml_collections.ConfigDict({
    'base_learning_rate': 0.001,
    'learning_rate_schedule': 'compound',
    'factors': 'constant*linear_warmup*cosine_decay',
    'warmup_steps': 10000,
    'steps_per_cycle': 100000,
    'alpha': 0.1,
})
```

### Different Learning Rates for Different Parts

```python
config.schedule = ml_collections.ConfigDict({
    'encoder': ml_collections.ConfigDict({
        're': 'encoder/.*',
        'lr_configs': ml_collections.ConfigDict({
            'base_learning_rate': 0.0001,
        }),
    }),
    'decoder': ml_collections.ConfigDict({
        're': 'decoder/.*',
        'lr_configs': ml_collections.ConfigDict({
            'base_learning_rate': 0.001,
        }),
    }),
})
```

Sources: [scenic/train_lib/optax.py:154-181](), [scenic/train_lib/lr_schedules.py:294-329]()

## 9. Advanced Features

### Adafactor Optimizer

Scenic provides a customized version of Adafactor, which is a memory-efficient optimizer:

```python
config.optimizer_configs = ml_collections.ConfigDict({
    'optimizer': 'scenic.scale_by_adafactor',
    'min_dim_size_to_factor': 32,
    'decay_rate': 0.8,
    'decay_offset': 0,
    'beta2_cap': 0.999,
    'clipping_threshold': None,
    'momentum': 0.9,
    'dtype_momentum': 'bfloat16',
})
```

### Half-Precision Momentum

For improved memory efficiency, Scenic provides a half-precision momentum optimizer:

```python
config.optimizer_configs = ml_collections.ConfigDict({
    'optimizer': 'scenic.momentum_hp',
    'momentum': 0.9,
    'dtype': 'bfloat16',
    'nesterov': False,
})
```

Sources: [scenic/train_lib/optax.py:332-370]()

This concludes the documentation of Scenic's optimization system. For information about model architecture and components, see [Model Framework](#2.3), and for training system details, see [Training System](#2.1).

---

# Page: Pretraining & Transfer Learning

# Pretraining & Transfer Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/projects/av_mae/trainer_multimodal.py](scenic/projects/av_mae/trainer_multimodal.py)
- [scenic/projects/baselines/pondernet/pondernet_trainer.py](scenic/projects/baselines/pondernet/pondernet_trainer.py)
- [scenic/projects/baselines/universal_transformer/trainer.py](scenic/projects/baselines/universal_transformer/trainer.py)
- [scenic/projects/owl_vit/trainer.py](scenic/projects/owl_vit/trainer.py)
- [scenic/projects/pixel_llm/auto_regressive_decode.py](scenic/projects/pixel_llm/auto_regressive_decode.py)
- [scenic/projects/robust_segvit/README.md](scenic/projects/robust_segvit/README.md)
- [scenic/projects/streaming_dvc/modeling/auto_regressive_decode.py](scenic/projects/streaming_dvc/modeling/auto_regressive_decode.py)
- [scenic/projects/unloc/train_utils.py](scenic/projects/unloc/train_utils.py)
- [scenic/train_lib/classification_trainer.py](scenic/train_lib/classification_trainer.py)
- [scenic/train_lib/optimizers.py](scenic/train_lib/optimizers.py)
- [scenic/train_lib/pretrain_utils.py](scenic/train_lib/pretrain_utils.py)
- [scenic/train_lib/tests/test_optimizers.py](scenic/train_lib/tests/test_optimizers.py)
- [scenic/train_lib/tests/test_train_utils.py](scenic/train_lib/tests/test_train_utils.py)
- [scenic/train_lib/train_utils.py](scenic/train_lib/train_utils.py)
- [scenic/train_lib/transfer/linear_probe_utils.py](scenic/train_lib/transfer/linear_probe_utils.py)
- [scenic/train_lib/transfer/transfer_trainer.py](scenic/train_lib/transfer/transfer_trainer.py)

</details>



## Purpose & Scope

This page documents Scenic's infrastructure for loading pretrained checkpoints and performing transfer learning. It covers checkpoint format handling, parameter merging strategies, and specialized evaluation workflows. For standard training without pretraining, see [Training System](#2.1). For model export after training, see [Model Export](#2.6).

---

## Core Checkpoint System

### TrainState Structure

Scenic uses `TrainState` as the canonical structure for all training state:

```python
@struct.dataclass
class TrainState:
  tx: Optional[optax.GradientTransformation]
  opt_state: Optional[optax.OptState]
  params: Optional[Any]
  global_step: Optional[int]
  model_state: Optional[Any]
  rng: Optional[jnp.ndarray]
  metadata: Optional[Dict[str, Any]]
```

**Sources:** [scenic/train_lib/train_utils.py:50-84]()

### Checkpoint Formats

Scenic supports three checkpoint formats, automatically detecting and converting between them:

| Format | Source | Detection | Conversion |
|--------|--------|-----------|------------|
| **Optax** | Modern Scenic checkpoints | `'params'` in checkpoint | Direct load |
| **flax.optim** | Legacy Scenic checkpoints | `'optimizer'` in checkpoint | Extract from `optimizer['target']` |
| **BigVision** | BigVision research models | `.bv` extension or `opt/target` structure | `convert_big_vision_to_scenic_checkpoint` |

```mermaid
graph TB
    Checkpoint["Checkpoint File"]
    
    Detect{"Detect Format"}
    
    OptaxPath["Optax Format<br/>checkpoint['params']"]
    FlaxOptimPath["flax.optim Format<br/>checkpoint['optimizer']['target']"]
    BigVisionPath["BigVision Format<br/>checkpoint['opt']['target']"]
    
    Convert["Format Conversion"]
    
    TrainState["TrainState<br/>params, model_state,<br/>global_step, rng"]
    
    Checkpoint --> Detect
    Detect -->|"'params' in ckpt"| OptaxPath
    Detect -->|"'optimizer' in ckpt"| FlaxOptimPath
    Detect -->|".bv or 'opt' in ckpt"| BigVisionPath
    
    OptaxPath --> TrainState
    FlaxOptimPath --> Convert
    BigVisionPath --> Convert
    Convert --> TrainState
    
    style TrainState fill:#f9f9f9
    style Checkpoint fill:#f9f9f9
```

**Sources:** [scenic/train_lib/pretrain_utils.py:137-204](), [scenic/train_lib/pretrain_utils.py:283-354]()

---

## Checkpoint Loading Functions

### restore_pretrained_checkpoint

The primary function for loading pretrained models into a new training run:

```python
def restore_pretrained_checkpoint(
    checkpoint_path: str,
    train_state: Optional[train_utils.TrainState] = None,
    assert_exist: bool = False,
    step: Optional[int] = None
) -> train_utils.TrainState
```

**Key behaviors:**
- Detects checkpoint format automatically
- Converts legacy formats (flax.optim, pre-Linen) to modern format
- Validates parameter shapes via `inspect_params` when `train_state` is provided
- Returns a TrainState with only `params`, `model_state`, `global_step`, and `rng` populated (no optimizer state)

**Sources:** [scenic/train_lib/pretrain_utils.py:137-204]()

### restore_checkpoint

Standard checkpoint restoration that preserves optimizer state (used for resuming training):

```python
def restore_checkpoint(
    checkpoint_path: str,
    train_state: Optional[TrainState] = None,
    assert_exist: bool = False,
    step: Optional[int] = None
) -> Tuple[TrainState, int]
```

**Differences from `restore_pretrained_checkpoint`:**
- Restores full TrainState including optimizer state
- Used in [scenic/train_lib/classification_trainer.py:275-277]() and [scenic/train_lib/transfer/transfer_trainer.py:326-328]()
- Returns both TrainState and the step number

**Sources:** [scenic/train_lib/train_utils.py:664-704]()

---

## Parameter Initialization & Merging

### init_from_pretrain_state

Core function for merging pretrained parameters into a target model:

```python
def init_from_pretrain_state(
    train_state: train_utils.TrainState,
    pretrain_state: Union[PyTree, train_utils.TrainState],
    ckpt_prefix_path: Optional[List[str]] = None,
    model_prefix_path: Optional[List[str]] = None,
    name_mapping: Optional[Mapping[str, str]] = None,
    skip_regex: Optional[str] = None
) -> train_utils.TrainState
```

**Configuration parameters:**

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `ckpt_prefix_path` | Navigate into checkpoint structure | `['encoder', 'backbone']` |
| `model_prefix_path` | Navigate into model structure | `['vision_encoder']` |
| `name_mapping` | Rename parameters during loading | `{'encoder': 'backbone'}` |
| `skip_regex` | Skip parameters matching pattern | `'.*head.*'` to skip classification heads |

```mermaid
graph LR
    subgraph "Pretrained Checkpoint"
        PretrainParams["params:<br/>encoder/layer_0/kernel<br/>encoder/layer_1/kernel<br/>head/kernel"]
    end
    
    subgraph "init_from_pretrain_state"
        LoadParams["Load Parameters"]
        ApplyPrefix["Apply ckpt_prefix_path"]
        ApplyMapping["Apply name_mapping"]
        SkipRegex["Apply skip_regex"]
        Merge["Merge into model params"]
    end
    
    subgraph "Target Model"
        ModelParams["params:<br/>backbone/layer_0/kernel<br/>backbone/layer_1/kernel<br/>new_head/kernel"]
    end
    
    PretrainParams --> LoadParams
    LoadParams --> ApplyPrefix
    ApplyPrefix --> ApplyMapping
    ApplyMapping --> SkipRegex
    SkipRegex --> Merge
    Merge --> ModelParams
    
    style ModelParams fill:#f9f9f9
    style PretrainParams fill:#f9f9f9
```

**Sources:** [scenic/train_lib/pretrain_utils.py:84-134]()

### Parameter Inspection

The `inspect_params` function validates parameter compatibility:

```python
def inspect_params(
    expected_params: PyTree,
    restored_params: PyTree,
    fail_if_extra: bool = True,
    fail_if_missing: bool = True,
    fail_if_shapes_mismatch: bool = False
) -> PyTree
```

**Validation checks:**
- **Missing keys**: Parameters in `expected_params` not in checkpoint
- **Extra keys**: Parameters in checkpoint not in `expected_params`
- **Shape mismatches**: Same parameter with different shapes
- **Empty nodes**: Handles layers without trainable parameters

**Sources:** [scenic/train_lib/pretrain_utils.py:208-279]()

---

## Transfer Learning Configuration

### Standard Transfer Pattern

The most common transfer learning setup uses `config.init_from`:

```python
config.init_from = ml_collections.ConfigDict({
    'checkpoint_path': '/path/to/pretrained/checkpoint',
    'model_config': None,  # Optional: config of pretrained model
    'ckpt_prefix_path': None,  # Navigate into checkpoint
    'model_prefix_path': None,  # Navigate into model
    'name_mapping': {},  # Parameter renaming
    'skip_regex': None,  # Skip certain parameters
})
```

**Usage in transfer_trainer.py:**

```mermaid
sequenceDiagram
    participant Config
    participant Trainer
    participant PretrainUtils
    participant Model
    
    Config->>Trainer: config.init_from set
    Trainer->>Trainer: Check start_step == 0
    Trainer->>PretrainUtils: restore_pretrained_checkpoint
    PretrainUtils-->>Trainer: restored_train_state
    Trainer->>Model: model.init_from_train_state
    Note over Model: Model-specific logic<br/>for parameter adaptation
    Model-->>Trainer: updated_train_state
    Trainer->>Trainer: Continue training
```

**Sources:** [scenic/train_lib/transfer/transfer_trainer.py:331-341]()

### Model-Specific Initialization

Models can implement custom `init_from_train_state` methods for specialized loading:

**Example from ViT with AugReg checkpoints:**
- Interpolates positional embeddings for different input sizes
- Handles classifier head replacement
- Manages representation size changes

**Example from UnLoc:**
- Loads CLIP image and text encoders separately
- Interpolates class embeddings for different temporal lengths
- Reshapes conv1 kernels for 3D convolution compatibility

**Sources:** [scenic/projects/unloc/train_utils.py:84-223]()

---

## Transfer Learning Workflows

### Transfer Trainer

`transfer_trainer.py` extends `classification_trainer.py` with transfer-specific features:

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **Pretrained initialization** | Calls `restore_pretrained_checkpoint` + `model.init_from_train_state` | `config.init_from` |
| **Linear probing** | Trains linear head on frozen features | `config.linear_probe` |
| **Few-shot evaluation** | K-nearest neighbors on representations | `config.fewshot` |
| **Representation extraction** | `representation_fn` extracts intermediate features | `config.{linear_probe,fewshot}.representation_layer` |

```mermaid
graph TB
    subgraph "Transfer Trainer Extensions"
        Init["Initialize from Pretrained<br/>restore_pretrained_checkpoint"]
        Train["Standard Training Loop<br/>train_step_pmapped"]
        LinearProbe["Linear Probe Evaluation<br/>LinearEvaluator.run_all"]
        FewShot["Few-Shot Evaluation<br/>FewShotEvaluator.run_all"]
    end
    
    subgraph "Representation Extraction"
        RepFn["representation_fn<br/>flax_model.apply with<br/>capture_intermediates"]
        Layer["Extract layer output<br/>model_state['intermediates']"]
    end
    
    Init --> Train
    Train --> LinearProbe
    Train --> FewShot
    LinearProbe --> RepFn
    FewShot --> RepFn
    RepFn --> Layer
    
    style Train fill:#f9f9f9
```

**Sources:** [scenic/train_lib/transfer/transfer_trainer.py:258-551]()

### Linear Probe Evaluation

The `LinearEvaluator` class trains and evaluates linear classifiers on frozen representations:

**Workflow:**
1. Extract representations via `representation_fn` (freezes base model via `jax.lax.stop_gradient`)
2. Train linear probe with separate optimizer (typically SGD)
3. Evaluate on validation/test sets
4. Log metrics with prefix `linear_eval/{dataset_name}/`

**Key classes:**
- `LinearProbe`: Simple `nn.Dense` layer with gradient stopping
- `LinearEvaluator`: Manages multiple dataset evaluations
- `train_step` and `eval_step`: Pmapped training/evaluation functions

**Sources:** [scenic/train_lib/transfer/linear_probe_utils.py:46-420]()

### Few-Shot Evaluation

Few-shot evaluation uses K-nearest neighbors on extracted representations (referenced but not shown in provided files). Configuration is similar to linear probing:

```python
config.fewshot = ml_collections.ConfigDict({
    'representation_layer': 'encoder/Transformer/encoderblock_11',
    'log_eval_steps': 1000,
    'datasets': {
        'imagenet': dataset_config,
    }
})
```

**Sources:** [scenic/train_lib/transfer/transfer_trainer.py:374-380](), [scenic/train_lib/transfer/transfer_trainer.py:518-529]()

---

## Parameter Freezing

### Regex-Based Freezing

The optimizer system supports freezing parameters via regular expressions:

```python
config.optimizer_configs.freeze_params_reg_exp = 'encoder/.*'
```

**Implementation:** Creates a `freeze_mask` pytree that matches parameter structure, using `optax.masked` to zero out gradients:

```mermaid
graph LR
    Params["params:<br/>encoder/layer_0/kernel<br/>encoder/layer_1/kernel<br/>head/kernel"]
    
    Regex["freeze_params_reg_exp:<br/>'encoder/.*'"]
    
    Mask["freeze_mask:<br/>True (encoder/layer_0/kernel)<br/>True (encoder/layer_1/kernel)<br/>False (head/kernel)"]
    
    Optax["optax.chain:<br/>optimizer (frozen masked)<br/>set_to_zero (frozen masked)"]
    
    Params --> Regex
    Regex --> Mask
    Mask --> Optax
    
    style Params fill:#f9f9f9
    style Mask fill:#f9f9f9
```

**Key behaviors:**
- Optimizer state is NOT updated for frozen parameters (uses `optax.MaskedNode`)
- Prevents frozen parameters from being affected by weight decay
- Must match at least one unfrozen parameter (safety check)

**Sources:** [scenic/train_lib/optimizers.py:122-162]()

### skip_scale_and_bias_regularization

Special handling to exclude bias and batch norm scale parameters from weight decay:

```python
config.optimizer_configs.skip_scale_and_bias_regularization = True
```

Creates a mask where `True` indicates parameters to apply weight decay (all parameters with `ndim != 1`).

**Sources:** [scenic/train_lib/optimizers.py:79-87]()

---

## Advanced Patterns

### BigVision Checkpoint Conversion

For loading checkpoints from BigVision research codebase:

```python
def convert_big_vision_to_scenic_checkpoint(
    checkpoint_path: str,
    train_state: Optional[train_utils.TrainState] = None,
    convert_to_linen: bool = True
) -> train_utils.TrainState
```

**Conversion steps:**
1. Load BigVision checkpoint (flat dictionary with `/` separators)
2. Unflatten to nested structure
3. Extract params from `opt/target` or `params`
4. Convert pre-Linen naming if `convert_to_linen=True`
5. Validate shapes via `inspect_params`

**Sources:** [scenic/train_lib/pretrain_utils.py:283-354]()

### Project-Specific Initialization Examples

#### UnLoc (Pattern 4: Full Customization)

Initializes from CLIP checkpoints with custom interpolation:

```python
def init_from_unloc_checkpoint(config, train_state):
    # Load UnLoc checkpoint
    restored_train_state = pretrain_utils.restore_pretrained_checkpoint(...)
    # Custom parameter initialization
    return initialize_from_unloc_train_state(train_state, restored_train_state)
```

**Custom handling:**
- Interpolates `class_embedding` for different temporal lengths
- Interpolates `positional_embedding` for different spatial resolutions
- Reshapes `conv1` kernels from 5D to 2D for backward compatibility

**Sources:** [scenic/projects/unloc/train_utils.py:189-222]()

#### OWL-ViT (Pattern 3: Heavy Customization)

Three-tier initialization strategy:

```mermaid
graph TB
    Check1{"Checkpoint in<br/>workdir?"}
    Check2{"config.resume_from<br/>set?"}
    Check3{"config.init_from<br/>set?"}
    
    Option1["Option 1:<br/>Continue training<br/>restore_checkpoint"]
    Option2["Option 2:<br/>Resume from previous job<br/>Load params + optimizer"]
    Option3["Option 3:<br/>Fine-tune<br/>model.flax_model.load"]
    Option4["Option 4:<br/>Train from scratch"]
    
    Check1 -->|Yes| Option1
    Check1 -->|No| Check2
    Check2 -->|Yes| Option2
    Check2 -->|No| Check3
    Check3 -->|Yes| Option3
    Check3 -->|No| Option4
    
    style Option1 fill:#f9f9f9
    style Option2 fill:#f9f9f9
    style Option3 fill:#f9f9f9
    style Option4 fill:#f9f9f9
```

**Sources:** [scenic/projects/owl_vit/trainer.py:262-291]()

---

## Configuration Reference

### Complete init_from Example

```python
config.init_from = ml_collections.ConfigDict({
    # Option 1: Direct checkpoint path
    'checkpoint_path': '/path/to/checkpoint',
    
    # Option 2: Model configuration (for compatibility checks)
    'model_config': pretrained_model_config,
    
    # Parameter loading customization
    'ckpt_prefix_path': ['encoder'],  # Navigate into checkpoint
    'model_prefix_path': ['backbone'],  # Navigate into model
    'name_mapping': {
        'old_name': 'new_name',
    },
    'skip_regex': '.*head.*',  # Skip classification heads
})
```

### Optimizer Freezing Example

```python
config.optimizer_configs = ml_collections.ConfigDict({
    'optimizer': 'sgd',
    'momentum': 0.9,
    'freeze_params_reg_exp': 'encoder/.*',  # Freeze encoder
    'skip_scale_and_bias_regularization': True,  # Skip L2 on bias
    'weight_decay': 1e-4,
})
```

### Linear Probe Example

```python
config.linear_probe = ml_collections.ConfigDict({
    'representation_layer': 'encoder/Transformer/encoderblock_11',
    'log_eval_steps': 5000,
    'log_train_summary_steps': 100,
    'datasets': {
        'cifar10': {
            'dataset_name': 'cifar10',
            'batch_size': 512,
            'num_training_epochs': 100,
            # ... dataset-specific config
        },
    },
})
```

**Sources:** [scenic/train_lib/transfer/transfer_trainer.py:382-392](), [scenic/train_lib/transfer/linear_probe_utils.py:169-420]()

---

## Common Patterns Summary

| Use Case | Functions | Config Keys | Notes |
|----------|-----------|-------------|-------|
| **Resume training** | `restore_checkpoint` | `config.checkpoint=True` | Loads optimizer state |
| **Fine-tune all params** | `restore_pretrained_checkpoint` | `config.init_from.checkpoint_path` | No optimizer state |
| **Fine-tune subset** | `restore_pretrained_checkpoint` + freezing | `config.optimizer_configs.freeze_params_reg_exp` | Uses `optax.masked` |
| **Linear probe** | `LinearEvaluator` | `config.linear_probe` | Trains separate head |
| **Cross-architecture transfer** | `init_from_pretrain_state` | `config.init_from.{name_mapping,skip_regex}` | Handles different structures |
| **BigVision models** | `convert_big_vision_to_scenic_checkpoint` | N/A | Automatic format detection |

**Sources:** [scenic/train_lib/pretrain_utils.py:1-354](), [scenic/train_lib/train_utils.py:664-704](), [scenic/train_lib/optimizers.py:122-162]()

---

# Page: Model Export

# Model Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/common_lib/export_utils.py](scenic/common_lib/export_utils.py)
- [scenic/model_lib/base_models/tests/test_multilabel_classification_model.py](scenic/model_lib/base_models/tests/test_multilabel_classification_model.py)
- [scenic/projects/adversarialtraining/train_utils.py](scenic/projects/adversarialtraining/train_utils.py)
- [scenic/projects/baselines/centernet/modeling/centernet_utils.py](scenic/projects/baselines/centernet/modeling/centernet_utils.py)
- [scenic/projects/baselines/clip/README.md](scenic/projects/baselines/clip/README.md)
- [scenic/projects/baselines/clip/model.py](scenic/projects/baselines/clip/model.py)
- [scenic/projects/boundary_attention/README.md](scenic/projects/boundary_attention/README.md)
- [scenic/projects/boundary_attention/kaleidoshapes/README.md](scenic/projects/boundary_attention/kaleidoshapes/README.md)
- [scenic/projects/densevoc/modeling/auto_regressive_decode.py](scenic/projects/densevoc/modeling/auto_regressive_decode.py)
- [scenic/projects/owl_vit/clip/model.py](scenic/projects/owl_vit/clip/model.py)
- [scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb](scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb)

</details>



## Purpose and Scope

Model export in Scenic converts trained JAX/Flax models to TensorFlow SavedModel format for deployment and serving. This enables models trained in JAX to be deployed using TensorFlow infrastructure such as TensorFlow Serving, TensorFlow Lite, or other TensorFlow-compatible deployment platforms. The export system handles the conversion of JAX functions and parameters to TensorFlow equivalents while preserving model behavior and supporting flexible inference patterns through multiple input signatures.

For information about model training and checkpoint management, see [Training System](#2.1) and [Pretraining & Transfer Learning](#2.5).

Sources: [scenic/common_lib/export_utils.py:15](), [Diagram 6 from architecture overview]()

## Export Workflow

The model export process follows a structured pipeline that separates model parameters from computation graphs:

```mermaid
graph TB
    subgraph "Input: JAX Model"
        JAXFunc["JAX Function<br/>(params, inputs) → outputs"]
        Params["Model Parameters<br/>(PyTree of arrays)"]
    end
    
    subgraph "Conversion: jax2tf"
        Convert["jax2tf.convert()<br/>JAX → TensorFlow ops"]
        ParamVars["TF Variables<br/>from parameters"]
        PolyShapes["Polymorphic Shapes<br/>(optional)"]
    end
    
    subgraph "TF Graph Construction"
        TFFunc["tf.function<br/>(wrapped converted function)"]
        InputSigs["Input Signatures<br/>(TensorSpec definitions)"]
        Concrete["Concrete Functions<br/>(traced for each signature)"]
    end
    
    subgraph "Output: SavedModel"
        Wrapper["_ReusableSavedModelWrapper<br/>(tf.train.Checkpoint)"]
        SavedModel["TensorFlow SavedModel<br/>(model_dir/)"]
        Signatures["Serving Signatures<br/>(DEFAULT + custom)"]
    end
    
    JAXFunc --> Convert
    Params --> ParamVars
    PolyShapes --> Convert
    
    Convert --> TFFunc
    ParamVars --> TFFunc
    InputSigs --> TFFunc
    TFFunc --> Concrete
    
    Concrete --> Wrapper
    ParamVars --> Wrapper
    Wrapper --> SavedModel
    Concrete --> Signatures
    Signatures --> SavedModel
```

**Key Design Principles:**

1. **Separation of Concerns**: The computation graph is saved independently from parameters, reducing `GraphDef` size and enabling parameter fine-tuning
2. **Multiple Signatures**: A single SavedModel can support different input/output patterns through multiple traced functions
3. **Shape Polymorphism**: Dynamic input dimensions (e.g., batch size) are supported via polymorphic shape specifications

Sources: [scenic/common_lib/export_utils.py:30-165]()

## Core Export Function

### `convert_and_save_model`

The primary export interface is `convert_and_save_model`, which orchestrates the entire conversion process:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `jax_fn` | `Callable[[PyTree, PyTree], PyTree]` | JAX function taking (params, inputs) → outputs |
| `params` | `PyTree` | Model parameters (nested structure of arrays) |
| `model_dir` | `str` | Output directory for SavedModel |
| `input_signatures` | `Sequence[tf.TensorSpec]` or nested | TensorSpec definitions for each input pattern |
| `polymorphic_shapes` | `Optional[Union[str, dict]]` | Shape polymorphism specification (e.g., `"(batch, ...)"`) |
| `with_gradient` | `bool` | Whether to enable gradient computation |
| `enable_xla` | `bool` | Allow TF XLA ops in conversion |
| `compile_model` | `bool` | Use TF JIT compilation (required for TF Serving) |
| `native_serialization` | `str \| bool` | Serialize to StableHLO with guarantees |
| `native_serialization_platforms` | `Sequence[str]` | Target platforms (cpu, tpu, cuda, rocm) |

**Example Usage Pattern:**

For a Scenic model, the typical conversion setup looks like:

```python
# From model training state
params = train_state.optimizer.target
flax_model = model.flax_model

def _predict_fn(params, input_data):
    return flax_model.apply({'params': params}, input_data, train=False)

# Convert and save
convert_and_save_model(
    _predict_fn,
    params,
    model_dir='/path/to/export',
    input_signatures=[tf.TensorSpec([None, 224, 224, 3], tf.float32)],
    polymorphic_shapes='(batch, ...)'
)
```

Sources: [scenic/common_lib/export_utils.py:30-113](), [scenic/common_lib/export_utils.py:56-65]()

## Conversion Implementation

### Parameter Conversion

Model parameters are converted to TensorFlow Variables using a path-based naming scheme:

```mermaid
graph LR
    subgraph "JAX Parameter PyTree"
        ParamTree["Nested dict/list<br/>of numpy arrays"]
    end
    
    subgraph "Parameter Mapping"
        MapFunc["dm_tree.map_structure_with_path<br/>get_tf_variable()"]
        Paths["Path tuples<br/>(e.g., ('layer1', 'kernel'))"]
    end
    
    subgraph "TensorFlow Variables"
        TFVars["tf.Variable instances<br/>name='path/to/param'"]
        Trainable["trainable=with_gradient"]
    end
    
    ParamTree --> MapFunc
    MapFunc --> Paths
    Paths --> TFVars
    Trainable --> TFVars
```

The conversion function `get_tf_variable` at [scenic/common_lib/export_utils.py:127-128]() creates variables with names derived from their parameter tree path:

- Path components are joined with `"/"` separators
- Trainability is controlled by the `with_gradient` flag
- Variables are marked non-trainable by default to prevent accidental fine-tuning due to SavedModel gradient limitations

Sources: [scenic/common_lib/export_utils.py:127-135]()

### Function Conversion

The JAX function is converted to TensorFlow through `jax2tf.convert`:

```python
tf_fn = jax2tf.convert(
    jax_fn,
    with_gradient=with_gradient,
    polymorphic_shapes=[None, polymorphic_shapes],
    enable_xla=enable_xla,
    native_serialization=native_serialization,
    native_serialization_platforms=native_serialization_platforms
)
```

The converted function is then wrapped in `tf.function` to enable graph mode execution:

```python
tf_graph = tf.function(
    lambda inputs: tf_fn(param_vars, inputs),
    autograph=False,
    jit_compile=compile_model
)
```

**Key Options:**

- `polymorphic_shapes=[None, polymorphic_shapes]`: First argument (params) has fixed shape, second (inputs) may be polymorphic
- `autograph=False`: Disables AutoGraph transformation (already in graph form)
- `jit_compile=compile_model`: Enables XLA compilation for serving

Sources: [scenic/common_lib/export_utils.py:119-139]()

## Multiple Input Signatures

A powerful feature of the export system is support for multiple input signatures, enabling a single SavedModel to handle different inference patterns:

```mermaid
graph TB
    subgraph "Signature Definition"
        Sig1["Signature 1:<br/>DEFAULT_SERVING<br/>(full inference)"]
        Sig2["Signature 2:<br/>(image embedding only)"]
        Sig3["Signature 3:<br/>(text embedding only)"]
        Sig4["Signature 4+:<br/>(custom patterns)"]
    end
    
    subgraph "Input Signature Specification"
        InputSigs["input_signatures list<br/>[sig1_spec, sig2_spec, ...]"]
        TensorSpecs["TensorSpec or nested<br/>(dict/list/tuple of TensorSpec)"]
    end
    
    subgraph "Concrete Functions"
        Concrete1["get_concrete_function(sig1)"]
        Concrete2["get_concrete_function(sig2)"]
        Concrete3["get_concrete_function(sig3)"]
    end
    
    subgraph "Saved Signatures"
        DefaultSig["Default signature<br/>(signatures[DEFAULT_SERVING_SIGNATURE_DEF_KEY])"]
        CachedFuncs["Additional cached traces<br/>(for other signatures)"]
    end
    
    InputSigs --> TensorSpecs
    TensorSpecs --> Sig1
    TensorSpecs --> Sig2
    TensorSpecs --> Sig3
    TensorSpecs --> Sig4
    
    Sig1 --> Concrete1
    Sig2 --> Concrete2
    Sig3 --> Concrete3
    
    Concrete1 --> DefaultSig
    Concrete2 --> CachedFuncs
    Concrete3 --> CachedFuncs
```

### Implementation

The first signature becomes the default serving signature:

```python
signatures = {
    tf.saved_model.DEFAULT_SERVING_SIGNATURE_DEF_KEY:
        tf_graph.get_concrete_function(input_signatures[0])
}

for input_signature in input_signatures[1:]:
    # Trace and cache additional signatures
    tf_graph.get_concrete_function(input_signature)
```

Each call to `get_concrete_function` traces the function for the specific input shape, creating optimized execution paths for different use cases.

Sources: [scenic/common_lib/export_utils.py:142-149]()

## Practical Example: OWL-ViT Export

The OWL-ViT model demonstrates a comprehensive multi-signature export pattern supporting various inference modes:

### Signature Definitions

```python
MAX_NUM_QUERIES = 100  # Fixed for shape polymorphism compatibility

input_signatures = [
    # 1. End-to-end prediction (default)
    {
        'images': tf.TensorSpec((None, 768, 768, 3), tf.float32),
        'tokenized_queries': tf.TensorSpec((None, MAX_NUM_QUERIES, 16), tf.int32),
    },
    
    # 2. Image embedding only
    {'images': tf.TensorSpec((None, 768, 768, 3), tf.float32)},
    
    # 3. Text embedding only
    {'tokenized_queries': tf.TensorSpec((None, MAX_NUM_QUERIES, 16), tf.int32)},
    
    # 4. Box prediction from features
    {'feature_map': tf.TensorSpec((None, 24, 24, 768), tf.float32)},
    
    # 5. Classification from embeddings
    {
        'feature_map': tf.TensorSpec((None, 24, 24, 768), tf.float32),
        'query_embeddings': tf.TensorSpec((None, MAX_NUM_QUERIES, 512), tf.float32),
    },
]
```

### Dynamic Dispatch Function

The model uses input key inspection to dispatch to different methods:

```python
def predict_fn(variables, inputs):
    """Routes to appropriate method based on input keys."""
    
    if set(inputs.keys()) == {'images', 'tokenized_queries'}:
        # Full end-to-end detection
        return module.apply(
            variables, inputs['images'], inputs['tokenized_queries'], train=False)
    
    elif set(inputs.keys()) == {'images'}:
        # Image embedding extraction
        return module.apply(
            variables, inputs['images'], train=False, method=module.image_embedder)
    
    elif set(inputs.keys()) == {'tokenized_queries'}:
        # Text embedding extraction
        return module.apply(
            variables, text_queries=inputs['tokenized_queries'], 
            train=False, method=module.text_embedder)
    
    elif set(inputs.keys()) == {'feature_map'}:
        # Box prediction from features
        shape = inputs['feature_map'].shape
        return module.apply(
            variables,
            jnp.reshape(inputs['feature_map'], (shape[0], -1, shape[-1])),
            inputs['feature_map'],
            method=module.box_predictor)
    
    elif set(inputs.keys()) == {'feature_map', 'query_embeddings'}:
        # Classification from embeddings
        shape = inputs['feature_map'].shape
        return module.apply(
            variables,
            jnp.reshape(inputs['feature_map'], (shape[0], -1, shape[-1])),
            inputs['query_embeddings'],
            method=module.class_predictor)
    
    else:
        raise ValueError(f'Unknown input signature: {inputs.keys()}')
```

### Polymorphic Shapes

The export uses polymorphic shapes to support dynamic batch sizes:

```python
polymorphic_shapes = '(batch, ...)'

convert_and_save_model(
    predict_fn,
    variables,
    input_signatures=input_signatures,
    polymorphic_shapes=polymorphic_shapes,
    model_dir=EXPORT_DIR,
    with_gradient=True,
    enable_xla=True,
    compile_model=True
)
```

**Note**: When using polymorphic shapes with multiple signatures, certain dimensions (like `MAX_NUM_QUERIES`) must be fixed to avoid shape conflicts during tracing.

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb:300-422]()

## SavedModel Structure

### `_ReusableSavedModelWrapper`

The exported model is wrapped in a class implementing the TensorFlow Hub reusable SavedModel interface:

```python
class _ReusableSavedModelWrapper(tf.train.Checkpoint):
    """Wraps a function and its parameters for SavedModel export.
    
    Implements interface from:
    https://www.tensorflow.org/hub/reusable_saved_models
    """
    
    def __init__(self, tf_graph, param_vars):
        super().__init__()
        self.variables = tf.nest.flatten(param_vars)
        self.trainable_variables = [v for v in self.variables if v.trainable]
        self.__call__ = tf_graph
```

**Key Attributes:**

- `variables`: Flattened list of all model parameters
- `trainable_variables`: Subset that can be fine-tuned (when `with_gradient=True`)
- `__call__`: Direct callable interface using the converted function

Sources: [scenic/common_lib/export_utils.py:167-187]()

### Save Options

Additional SavedModel features are configured via `SaveOptions`:

```python
if saved_model_options:
    saved_model_options.function_aliases = {"inference_func": tf_graph}
else:
    saved_model_options = tf.saved_model.SaveOptions(
        function_aliases={"inference_func": tf_graph}
    )

if with_gradient:
    saved_model_options.experimental_custom_gradients = True

tf.saved_model.save(
    wrapper, model_dir, signatures=signatures, options=saved_model_options
)
```

**Options:**

- `function_aliases`: Named aliases for functions (enables `model.inference_func(...)` access)
- `experimental_custom_gradients`: Required for gradient support (note: has limitations)

Sources: [scenic/common_lib/export_utils.py:152-164]()

## Gradient Support Limitations

**Important**: The export system has a known limitation with gradient computation:

```python
# Due to a bug in SavedModel it is not possible to use `tf.GradientTape`
# on a function converted with jax2tf and loaded from SavedModel. Thus, we
# mark the variables as non-trainable to ensure that users of the
# SavedModel will not try to fine tune them.
```

When `with_gradient=True`:
- Custom gradients are saved via `experimental_custom_gradients=True`
- However, loading and using `tf.GradientTape` on the loaded model may not work correctly
- Variables are marked non-trainable by default as a safeguard

When `with_gradient=False`:
- A `tf.raw_ops.PreventGradient` operation is inserted to explicitly error if gradients are attempted
- This ensures clear error messages rather than silent failures

Sources: [scenic/common_lib/export_utils.py:88-92](), [scenic/common_lib/export_utils.py:131-134]()

## Native Serialization and StableHLO

Recent versions support native serialization to StableHLO for improved portability:

```python
convert_and_save_model(
    ...,
    native_serialization="default",  # or True/False
    native_serialization_platforms=("cpu", "tpu")  # target platforms
)
```

**Benefits:**

- **Compatibility Guarantees**: StableHLO provides versioned compatibility across JAX and TensorFlow versions
- **Exact Semantics**: Ensures the exported model executes identically to native JAX
- **Multi-Platform**: Can target specific accelerator platforms (CPU, TPU, CUDA, ROCm)

**Parameters:**

- `native_serialization="default"`: Use default behavior (typically enabled)
- `native_serialization_platforms`: Tuple of platform strings, or `None` for default backend

Sources: [scenic/common_lib/export_utils.py:99-108]()

## Loading and Using Exported Models

### Basic Loading

```python
# Load the SavedModel
model = tf.saved_model.load('/path/to/model_dir')

# Inference using default signature
result = model(input_tensor)

# Or using named function alias
result = model.inference_func(input_tensor)
```

### Multi-Signature Access

```python
# Access specific signatures via serving_default
result = model.signatures['serving_default'](
    images=image_tensor,
    tokenized_queries=query_tensor
)

# For OWL-ViT example, different input patterns route to different methods
image_embeddings = model({'images': image_tensor})
text_embeddings = model({'tokenized_queries': query_tensor})
boxes = model({'feature_map': feature_map_tensor})
```

### Variable Access

```python
# Access all parameters
all_params = model.variables

# Access trainable parameters (if with_gradient=True)
trainable_params = model.trainable_variables

# Individual variable access by name
layer_kernel = [v for v in model.variables if 'layer1/kernel' in v.name][0]
```

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb:431-442]()

## Integration with Training Pipeline

The export system integrates with Scenic's training infrastructure through the standard checkpoint format:

```mermaid
graph LR
    subgraph "Training"
        Training["Train Model<br/>(JAX/Flax)"]
        TrainState["TrainState<br/>(optimizer + params)"]
        Checkpoint["Checkpoint<br/>(workdir/)"]
    end
    
    subgraph "Export Preparation"
        LoadCkpt["Load Checkpoint"]
        ExtractParams["Extract params<br/>(train_state.optimizer.target)"]
        CreateFn["Create predict_fn<br/>(model.flax_model.apply)"]
    end
    
    subgraph "Export"
        ConvertSave["convert_and_save_model()"]
        SavedModel["TensorFlow SavedModel"]
    end
    
    Training --> TrainState
    TrainState --> Checkpoint
    Checkpoint --> LoadCkpt
    LoadCkpt --> ExtractParams
    LoadCkpt --> CreateFn
    ExtractParams --> ConvertSave
    CreateFn --> ConvertSave
    ConvertSave --> SavedModel
```

**Typical Export Script Pattern:**

```python
from scenic.train_lib import train_utils
from scenic.common_lib import export_utils

# Restore checkpoint
train_state = train_utils.restore_checkpoint(workdir, None, assert_exist=True)

# Extract parameters
params = train_state.optimizer.target  # or train_state.params for newer Optax

# Create inference function
flax_model = model.flax_model
def predict_fn(params, inputs):
    return flax_model.apply({'params': params}, inputs, train=False)

# Export
export_utils.convert_and_save_model(
    predict_fn,
    params,
    model_dir=export_dir,
    input_signatures=[...],
    compile_model=True
)
```

Sources: [scenic/common_lib/export_utils.py:56-65]()

## Common Export Patterns

### Single Input Pattern

For simple classification or regression models:

```python
input_signatures = [
    tf.TensorSpec([None, 224, 224, 3], tf.float32)  # (batch, height, width, channels)
]

def predict_fn(params, inputs):
    return flax_model.apply({'params': params}, inputs, train=False)
```

### Multi-Input Pattern

For models with multiple input modalities:

```python
input_signatures = [
    {
        'image': tf.TensorSpec([None, 224, 224, 3], tf.float32),
        'text': tf.TensorSpec([None, 77], tf.int32),
    }
]

def predict_fn(params, inputs):
    return flax_model.apply(
        {'params': params},
        inputs['image'],
        inputs['text'],
        train=False
    )
```

### Shape Polymorphic Pattern

For variable-size inputs:

```python
input_signatures = [
    {
        'image': tf.TensorSpec([None, None, None, 3], tf.float32),  # Variable H, W
        'text': tf.TensorSpec([None, None], tf.int32),  # Variable sequence length
    }
]

polymorphic_shapes = {
    'image': '(batch, height, width, _)',
    'text': '(batch, length)'
}
```

### Feature Extraction Pattern

For intermediate representations:

```python
input_signatures = [
    tf.TensorSpec([None, 224, 224, 3], tf.float32),  # Full inference
    tf.TensorSpec([None, 224, 224, 3], tf.float32),  # Features only
]

def predict_fn(params, inputs):
    # Dispatch based on signature trace or external logic
    outputs = flax_model.apply({'params': params}, inputs, train=False)
    if len(outputs) == 2:  # Features requested
        return outputs[0]  # Return only features
    return outputs  # Return full predictions
```

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb:331-356]()

## Technical Considerations

### Performance

- **XLA Compilation**: Enable with `compile_model=True` for optimal serving performance
- **Signature Count**: Each signature requires separate tracing; excessive signatures increase model size
- **Shape Specialization**: Fixed shapes enable better optimization than polymorphic shapes

### Compatibility

- **JAX Version**: Export behavior depends on JAX and jax2tf versions; test with target deployment environment
- **TensorFlow Version**: SavedModel format is forward-compatible but verify with serving infrastructure
- **Operator Coverage**: Not all JAX operations have TensorFlow equivalents; `enable_xla=True` helps bridge gaps

### Debugging

- **Conversion Errors**: Check `enable_xla` setting if encountering unsupported ops
- **Shape Mismatches**: Verify polymorphic shape specifications match actual usage patterns
- **Signature Conflicts**: Ensure input structures are distinct when using multiple signatures

Sources: [scenic/common_lib/export_utils.py:93-97](), [scenic/common_lib/export_utils.py:119-125]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/common_lib/debug_utils.py](scenic/common_lib/debug_utils.py)
- [scenic/common_lib/tests/test_debug_utils.py](scenic/common_lib/tests/test_debug_utils.py)
- [scenic/dataset_lib/bair_dataset.py](scenic/dataset_lib/bair_dataset.py)
- [scenic/dataset_lib/big_transfer/README.md](scenic/dataset_lib/big_transfer/README.md)
- [scenic/dataset_lib/big_transfer/__init__.py](scenic/dataset_lib/big_transfer/__init__.py)
- [scenic/dataset_lib/big_transfer/bit.py](scenic/dataset_lib/big_transfer/bit.py)
- [scenic/dataset_lib/big_transfer/builder.py](scenic/dataset_lib/big_transfer/builder.py)
- [scenic/dataset_lib/big_transfer/preprocessing/__init__.py](scenic/dataset_lib/big_transfer/preprocessing/__init__.py)
- [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py](scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py)
- [scenic/dataset_lib/big_transfer/preprocessing/ops.py](scenic/dataset_lib/big_transfer/preprocessing/ops.py)
- [scenic/dataset_lib/big_transfer/preprocessing/utils.py](scenic/dataset_lib/big_transfer/preprocessing/utils.py)
- [scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py](scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py)
- [scenic/dataset_lib/big_transfer/registry.py](scenic/dataset_lib/big_transfer/registry.py)
- [scenic/dataset_lib/dataset_utils.py](scenic/dataset_lib/dataset_utils.py)
- [scenic/dataset_lib/datasets.py](scenic/dataset_lib/datasets.py)
- [scenic/dataset_lib/imagenet_dataset.py](scenic/dataset_lib/imagenet_dataset.py)

</details>



This document describes Scenic's data preprocessing infrastructure, which transforms raw dataset examples into training-ready batches. The preprocessing system supports both image and video data through a flexible, registry-based architecture that allows composable transformations specified via pipeline strings.

For information about the overall dataset system and batch construction, see [Dataset System](#2.2). For specific preprocessing implementations, see [BigTransfer Preprocessing Pipeline](#3.1) and [Video Augmentation](#3.2).

## Overview

Scenic's preprocessing system consists of two main components:

1. **BigTransfer Pipeline System** - A registry-based framework for composing image preprocessing operations using string-based pipeline specifications
2. **Video Augmentation** - Specialized operations that maintain temporal consistency across video frames

The preprocessing pipeline integrates with the dataset loading flow as follows:

```mermaid
graph TB
    TFDS["TensorFlow Datasets<br/>(TFDS)"]
    LoadSplit["get_dataset_tfds()<br/>dataset_utils.py:610"]
    PreprocessFn["preprocess_fn<br/>(user-specified)"]
    Pipeline["make_pipeline()<br/>dataset_utils.py:635"]
    TFToNumpy["tf_to_numpy()<br/>dataset_utils.py:293"]
    MaybePad["maybe_pad_batch()<br/>dataset_utils.py:92"]
    Shard["shard() / shard_jit()<br/>dataset_utils.py:182-243"]
    Iterator["Python Iterator"]
    
    TFDS --> LoadSplit
    LoadSplit --> Pipeline
    PreprocessFn --> Pipeline
    Pipeline --> TFToNumpy
    TFToNumpy --> MaybePad
    MaybePad --> Shard
    Shard --> Iterator
    
    style PreprocessFn fill:#ffcccc
    style Pipeline fill:#ccffcc
```

**Diagram: Data Preprocessing Flow**

The `preprocess_fn` is applied within the TensorFlow data pipeline before batching, allowing efficient data augmentation. After preprocessing, data flows through conversion (`tf_to_numpy`), padding (`maybe_pad_batch`), and sharding (`shard` or `shard_jit`) before reaching the training loop.

Sources: [scenic/dataset_lib/dataset_utils.py:610-725](), [scenic/dataset_lib/dataset_utils.py:293-304](), [scenic/dataset_lib/dataset_utils.py:92-179]()

## Preprocessing Function Construction

### Pipeline String Syntax

The BigTransfer preprocessing system uses a domain-specific language for specifying preprocessing pipelines. A pipeline string consists of operation names separated by pipe characters (`|`), where each operation can optionally take arguments:

```
operation1|operation2(arg1, arg2, key=value)|operation3|...
```

**Example pipeline strings:**

| Pipeline String | Description |
|----------------|-------------|
| `decode\|resize(224)` | Decode JPEG and resize to 224×224 |
| `inception_crop(224)\|flip_lr\|value_range(-1, 1)` | Inception crop, horizontal flip, normalize to [-1, 1] |
| `decode_jpeg_and_inception_crop(224)\|flip_lr\|randaug(2, 10)` | Fused decode+crop, flip, RandAugment with 2 layers and magnitude 10 |

### Pipeline Builder

The pipeline string is parsed and converted into a preprocessing function by `get_preprocess_fn()`:

```mermaid
graph TB
    PipelineStr["Pipeline String<br/>'decode|resize(224)|flip_lr'"]
    Parser["get_preprocess_fn()<br/>builder.py:30"]
    Split["Split by '|'"]
    Lookup["Registry.lookup()<br/>registry.py:182"]
    Ops["List of Operation Functions"]
    ComposeOps["Composed Preprocessing Function"]
    Apply["Apply to tf.data.Dataset"]
    
    PipelineStr --> Parser
    Parser --> Split
    Split --> Lookup
    Lookup --> Ops
    Ops --> ComposeOps
    ComposeOps --> Apply
    
    style Parser fill:#ffcccc
    style Lookup fill:#ccffcc
```

**Diagram: Pipeline String Parsing and Construction**

The builder performs the following steps:

1. **Parse** - Split pipeline string by `|` delimiter [scenic/dataset_lib/big_transfer/builder.py:62-66]()
2. **Lookup** - For each operation name, retrieve the registered function from `Registry._GLOBAL_REGISTRY` [scenic/dataset_lib/big_transfer/registry.py:182-196]()
3. **Compose** - Chain operations into a single preprocessing function [scenic/dataset_lib/big_transfer/builder.py:68-93]()
4. **Validate** - Ensure input is a dictionary with required keys [scenic/dataset_lib/big_transfer/builder.py:71-74]()
5. **Clean** - Remove TPU-incompatible dtypes if requested [scenic/dataset_lib/big_transfer/builder.py:82-90]()

Sources: [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/registry.py:182-196]()

## Operation Registry

All preprocessing operations are registered in a global registry that maps operation names to their implementation functions. The registry supports lazy evaluation with argument binding.

```mermaid
graph TB
    subgraph "Registry System (registry.py)"
        GlobalReg["_GLOBAL_REGISTRY<br/>{name: (function, type)}"]
        Register["@Registry.register()<br/>decorator"]
        Lookup["Registry.lookup()<br/>with parse_name()"]
    end
    
    subgraph "Operation Definitions (ops.py)"
        ColorOp["@Registry.register<br/>('preprocess_ops.color_distort')"]
        ResizeOp["@Registry.register<br/>('preprocess_ops.resize')"]
        CropOp["@Registry.register<br/>('preprocess_ops.inception_crop')"]
        FlipOp["@Registry.register<br/>('preprocess_ops.flip_lr')"]
        RandAugOp["@Registry.register<br/>('preprocess_ops.randaug')"]
        MoreOps["50+ other operations..."]
    end
    
    ColorOp --> Register
    ResizeOp --> Register
    CropOp --> Register
    FlipOp --> Register
    RandAugOp --> Register
    MoreOps --> Register
    Register --> GlobalReg
    
    Lookup --> GlobalReg
    
    style GlobalReg fill:#ffcccc
    style Register fill:#ccffcc
```

**Diagram: Operation Registry Architecture**

### Registration Pattern

Operations are registered using the `@Registry.register()` decorator:

```python
@Registry.register("preprocess_ops.operation_name", "function")
@utils.InKeyOutKey()
@utils.BatchedImagePreprocessing()
def get_operation(arg1, arg2=default):
    def _operation(image):
        # Transform image
        return transformed_image
    return _operation
```

The registration system supports several item types [scenic/dataset_lib/big_transfer/registry.py:164-179]():
- **"function"** - Returns a callable with partial argument application
- **"object"** - Instantiates a class with provided arguments  
- **"factory"** - Returns a factory function for creating instances
- **"class"** - Returns a class with partial argument binding

Sources: [scenic/dataset_lib/big_transfer/registry.py:151-197](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:35-836]()

## Common Preprocessing Operations

The following table lists frequently used preprocessing operations available in the registry:

| Operation | Arguments | Description | Line Reference |
|-----------|-----------|-------------|----------------|
| `decode` | `channels=3` | Decode JPEG/PNG image | [ops.py:107-118]() |
| `resize` | `resize_size, method, antialias` | Resize to fixed size | [ops.py:159-193]() |
| `resize_small` | `smaller_size, method, antialias` | Resize smaller dimension, preserve aspect ratio | [ops.py:195-227]() |
| `inception_crop` | `resize_size, area_min, area_max` | Random crop with area/aspect ratio constraints | [ops.py:229-272]() |
| `central_crop` | `crop_size` | Center crop to fixed size | [ops.py:412-435]() |
| `random_crop` | `crop_size` | Random spatial crop | [ops.py:390-410]() |
| `flip_lr` | - | Random horizontal flip (50% probability) | [ops.py:461-471]() |
| `flip_ud` | - | Random vertical flip (50% probability) | [ops.py:473-483]() |
| `color_distort` | - | Random brightness, saturation, hue, contrast | [ops.py:35-48]() |
| `value_range` | `vmin, vmax, in_min, in_max` | Normalize values to range | [ops.py:569-603]() |
| `randaug` | `num_layers, magnitude` | RandAugment data augmentation | [ops.py:773-800]() |
| `onehot` | `depth, key, multi` | One-hot encode labels | [ops.py:700-740]() |

### Decorator Utilities

Preprocessing operations use two key decorators to simplify implementation:

**`@utils.InKeyOutKey()`** [scenic/dataset_lib/big_transfer/preprocessing/utils.py:84-119]() - Adds `inkey` and `outkey` parameters to operations, allowing them to read from and write to specific dictionary keys:

```python
@utils.InKeyOutKey()
def get_resize(size):
    def _resize(image):
        return tf.image.resize(image, size)
    return _resize

# Usage: operation reads from data['image'] by default,
# writes to data['image'], but can be configured:
# resize(224, inkey='raw_image', outkey='processed_image')
```

**`@utils.BatchedImagePreprocessing()`** [scenic/dataset_lib/big_transfer/preprocessing/utils.py:59-82]() - Extends operations to handle both single images (HWC) and batched images (BHWC or ...HWC):

```python
@utils.BatchedImagePreprocessing()
def get_operation():
    def _operation(image):
        # Implementation assumes single image
        return transformed_image
    return _operation

# Automatically handles:
# - [H, W, C] -> applies operation directly
# - [B, H, W, C] -> applies operation via tf.map_fn
# - [..., H, W, C] -> reshapes, applies, restores shape
```

Sources: [scenic/dataset_lib/big_transfer/preprocessing/utils.py:24-120](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:35-836]()

## AutoAugment and RandAugment

Scenic supports advanced augmentation strategies from the AutoAugment and RandAugment papers.

### RandAugment

RandAugment applies `N` randomly selected augmentation operations with uniform magnitude `M`:

```mermaid
graph LR
    Input["Input Image"]
    SelectOp1["Randomly Select<br/>Operation 1"]
    ApplyOp1["Apply with<br/>Magnitude M"]
    SelectOp2["Randomly Select<br/>Operation 2"]
    ApplyOp2["Apply with<br/>Magnitude M"]
    SelectOpN["..."]
    Output["Augmented Image"]
    
    Input --> SelectOp1
    SelectOp1 --> ApplyOp1
    ApplyOp1 --> SelectOp2
    SelectOp2 --> ApplyOp2
    ApplyOp2 --> SelectOpN
    SelectOpN --> Output
```

**Diagram: RandAugment Sequential Application**

RandAugment is registered as `preprocess_ops.randaug` and can be used in pipeline strings:

```
# Apply 2 operations with magnitude 10
"decode|resize(224)|randaug(2, 10)|value_range(-1, 1)"
```

The implementation selects from 14 augmentation operations [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:624-660]():
- **Identity** operations: AutoContrast, Equalize, Invert
- **Geometric**: Rotate, ShearX, ShearY, TranslateX, TranslateY
- **Color**: Posterize, Solarize, Color, Contrast, Brightness, Sharpness

Each operation's magnitude is linearly scaled from the input magnitude parameter (typically 0-30) to operation-specific ranges defined in `level_to_arg()` [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:513-552]().

### AutoAugment

AutoAugment uses learned policies, where each policy is a sequence of sub-policies, and each sub-policy contains two operations with associated probabilities and magnitudes. The default policy (`policy_v0()`) contains 25 sub-policies learned on ImageNet [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:43-75]().

Example sub-policy:
```python
[('Equalize', 0.8, 1), ('ShearY', 0.8, 4)]
# 80% probability of Equalize with magnitude 1
# 80% probability of ShearY with magnitude 4
```

Sources: [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:1-875](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:773-800]()

## Integration with Dataset Loading

Preprocessing functions integrate with the dataset loading pipeline through the `preprocess_fn` parameter:

```mermaid
sequenceDiagram
    participant Config as Config File
    participant BitDataset as bit.py:get_dataset()
    participant Builder as builder.py:get_preprocess_fn()
    participant Registry as Registry
    participant Utils as dataset_utils.py
    participant TFDS as tf.data.Dataset
    
    Config->>BitDataset: pp_train='decode|resize(224)|flip_lr'
    BitDataset->>Builder: get_preprocess_fn(pp_train)
    Builder->>Registry: Lookup each operation
    Registry-->>Builder: Return operation functions
    Builder-->>BitDataset: Composed preprocess_fn
    
    BitDataset->>Utils: get_data(preprocess_fn=...)
    Utils->>Utils: get_dataset_tfds()
    Utils->>Utils: make_pipeline(data, preprocess_fn, ...)
    Utils->>TFDS: data.map(preprocess_fn)
    TFDS-->>BitDataset: Preprocessed tf.data.Dataset
```

**Diagram: Preprocessing Integration Sequence**

### BigTransfer Dataset Integration

The `bit` dataset (registered via `@datasets.add_dataset('bit')`) constructs preprocessing functions for training and evaluation splits:

```python
# From scenic/dataset_lib/big_transfer/bit.py:84-92
def pp_fn(x, how):
    pp = builder.get_preprocess_fn(
        how, remove_tpu_dtypes=config.get('remove_tpu_dtypes', True))
    example = pp(x)
    # Convert to scenic format
    return_dict = {'inputs': example['image'], 'label': example['labels']}
    return return_dict
```

The preprocessing pipeline is applied through `dataset_utils.get_data()`:

```python
# From scenic/dataset_lib/big_transfer/bit.py:104-114
train_ds = dataset_utils.get_data(
    dataset=config.dataset,
    split=config.train_split,
    batch_size=batch_size,
    preprocess_fn=functools.partial(pp_fn, how=config.pp_train),
    shuffle_buffer_size=shuffle_buffer_size,
    cache='loaded',
    ignore_errors=True,
    skip_decode=('image',))
```

Sources: [scenic/dataset_lib/big_transfer/bit.py:48-218](), [scenic/dataset_lib/dataset_utils.py:635-725]()

## Typical Preprocessing Pipelines

The following table shows common preprocessing pipeline configurations for different tasks:

| Task | Training Pipeline | Evaluation Pipeline |
|------|------------------|-------------------|
| **ImageNet Classification** | `decode_jpeg_and_inception_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize_small(256)\|central_crop(224)\|value_range(-1, 1)` |
| **Transfer Learning (fine-tune)** | `decode\|inception_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize(224)\|value_range(-1, 1)` |
| **Transfer Learning (linear probe)** | `decode\|resize(224)\|central_crop(224)\|value_range(-1, 1)` | `decode\|resize(224)\|central_crop(224)\|value_range(-1, 1)` |
| **Small Images (CIFAR)** | `decode\|value_range(-1, 1)` | `decode\|value_range(-1, 1)` |
| **RandAugment** | `decode\|resize(224)\|randaug(2, 10)\|random_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize(224)\|value_range(-1, 1)` |

### Fused Operations for Performance

Several operations support fused execution for improved performance:

- **`decode_jpeg_and_inception_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:274-329]() - Combines JPEG decoding with crop sampling in a single operation
- **`decode_jpeg_and_center_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:331-359]() - Fuses decoding with center cropping
- **`decode_jpeg_and_random_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:361-388]() - Fuses decoding with random cropping

These operations use `tf.image.extract_jpeg_shape()` to determine crop windows before decoding, then decode only the required region with `tf.image.decode_and_crop_jpeg()`, reducing memory bandwidth and computation.

Sources: [scenic/dataset_lib/big_transfer/preprocessing/ops.py:274-388]()

## Pipeline Execution and Caching

The `make_pipeline()` function in `dataset_utils.py` provides fine-grained control over when preprocessing and caching occur:

```mermaid
graph TB
    Start["tf.data.Dataset"]
    Cache1["cache='loaded'<br/>Cache after loading"]
    Repeat1["repeat(repeats)"]
    Shuffle["shuffle(buffer_size)"]
    Preprocess["map(preprocess_fn)"]
    IgnoreErrors["ignore_errors()"]
    Batch["batch(batch_size)"]
    Cache2["cache='batched'<br/>Cache after batching"]
    Repeat2["repeat(repeats)"]
    Prefetch["prefetch(n)"]
    End["Output Iterator"]
    
    Start --> Cache1
    Cache1 --> Repeat1
    Repeat1 --> Shuffle
    Shuffle --> Preprocess
    Preprocess --> IgnoreErrors
    IgnoreErrors --> Batch
    Batch --> Cache2
    Cache2 --> Repeat2
    Repeat2 --> Prefetch
    Prefetch --> End
    
    style Cache1 fill:#ffcccc
    style Cache2 fill:#ffcccc
    style Preprocess fill:#ccffcc
```

**Diagram: make_pipeline Execution Order with Caching Options**

Key parameters [scenic/dataset_lib/dataset_utils.py:635-686]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cache` | When to cache: `'loaded'` (before preprocessing), `'batched'` (after batching), or `False` | `'loaded'` |
| `repeat_after_batching` | Whether to repeat before or after batching | `False` |
| `shuffle_buffer_size` | Size of shuffle buffer (applied before preprocessing) | `None` |
| `prefetch` | Number of batches to prefetch, or `'autotune'` | `2` |
| `ignore_errors` | Skip broken examples (useful for web-scale datasets) | `False` |

**Cache='loaded'** is optimal for deterministic preprocessing (resize, crop to fixed size), as it caches raw loaded data before augmentation is applied. **Cache='batched'** is useful for expensive preprocessing with few unique augmentations.

Sources: [scenic/dataset_lib/dataset_utils.py:635-686]()

## Data Format Conversion

After preprocessing in TensorFlow, data must be converted to NumPy arrays for JAX training:

```mermaid
graph LR
    TFTensor["TensorFlow Tensors<br/>(tf.Tensor)"]
    TFToNumpy["tf_to_numpy()<br/>dataset_utils.py:293"]
    NumpyArray["NumPy Arrays<br/>(np.ndarray)"]
    MaybePad["maybe_pad_batch()<br/>dataset_utils.py:92"]
    Shard["shard()<br/>dataset_utils.py:182"]
    DeviceArray["Sharded Arrays<br/>[n_devices, bs, ...]"]
    
    TFTensor --> TFToNumpy
    TFToNumpy --> NumpyArray
    NumpyArray --> MaybePad
    MaybePad --> Shard
    Shard --> DeviceArray
    
    style TFToNumpy fill:#ffcccc
```

**Diagram: Data Format Conversion Pipeline**

The `tf_to_numpy()` function performs zero-copy conversion using `._numpy()` method [scenic/dataset_lib/dataset_utils.py:293-304]():

```python
def tf_to_numpy(batch):
    """Convert an input batch from tf Tensors to numpy arrays."""
    convert_data = lambda x: x._numpy()  # Zero-copy conversion
    return jax.tree_util.tree_map(convert_data, batch)
```

For the BigTransfer dataset, a specialized version uses `np.asarray(memoryview(x))` for additional memory efficiency [scenic/dataset_lib/big_transfer/bit.py:32-44]().

Sources: [scenic/dataset_lib/dataset_utils.py:293-304](), [scenic/dataset_lib/big_transfer/bit.py:32-44]()

## Example Configuration

A complete dataset configuration using BigTransfer preprocessing:

```python
# From a typical config file
config.dataset_configs = ml_collections.ConfigDict()
config.dataset_configs.dataset = 'imagenet2012'
config.dataset_configs.train_split = 'train'
config.dataset_configs.val_split = 'validation'
config.dataset_configs.num_classes = 1000

# Training preprocessing pipeline
config.dataset_configs.pp_train = (
    'decode_jpeg_and_inception_crop(224)|'
    'flip_lr|'
    'randaug(2, 10)|'
    'value_range(-1, 1)|'
    'onehot(1000, key="labels", key_result="labels")'
)

# Evaluation preprocessing pipeline  
config.dataset_configs.pp_eval = (
    'decode|'
    'resize_small(256)|'
    'central_crop(224)|'
    'value_range(-1, 1)|'
    'onehot(1000, key="labels", key_result="labels")'
)

config.dataset_configs.shuffle_buffer_size = 250_000
config.dataset_configs.prefetch_to_device = 2
```

This configuration results in:
1. Training: Inception-style crop → horizontal flip → RandAugment → normalize → one-hot labels
2. Evaluation: Resize smaller dimension to 256 → center crop 224 → normalize → one-hot labels

Sources: [scenic/dataset_lib/big_transfer/bit.py:48-218](), [scenic/dataset_lib/big_transfer/builder.py:30-96]()

---

# Page: BigTransfer Preprocessing Pipeline

# BigTransfer Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/dataset_lib/bair_dataset.py](scenic/dataset_lib/bair_dataset.py)
- [scenic/dataset_lib/big_transfer/README.md](scenic/dataset_lib/big_transfer/README.md)
- [scenic/dataset_lib/big_transfer/__init__.py](scenic/dataset_lib/big_transfer/__init__.py)
- [scenic/dataset_lib/big_transfer/bit.py](scenic/dataset_lib/big_transfer/bit.py)
- [scenic/dataset_lib/big_transfer/builder.py](scenic/dataset_lib/big_transfer/builder.py)
- [scenic/dataset_lib/big_transfer/preprocessing/__init__.py](scenic/dataset_lib/big_transfer/preprocessing/__init__.py)
- [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py](scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py)
- [scenic/dataset_lib/big_transfer/preprocessing/ops.py](scenic/dataset_lib/big_transfer/preprocessing/ops.py)
- [scenic/dataset_lib/big_transfer/preprocessing/utils.py](scenic/dataset_lib/big_transfer/preprocessing/utils.py)
- [scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py](scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py)
- [scenic/dataset_lib/big_transfer/registry.py](scenic/dataset_lib/big_transfer/registry.py)
- [scenic/dataset_lib/datasets.py](scenic/dataset_lib/datasets.py)

</details>



## Purpose and Scope

The BigTransfer preprocessing pipeline provides a **string-based, composable image preprocessing system** that allows users to specify complex data augmentation pipelines using a simple mini-language. Instead of writing Python code for each preprocessing step, users can define pipelines like `"decode|inception_crop(224)|flip_lr|value_range(-1,1)"` which are parsed and executed as TensorFlow operations.

This system originated from the [Task Adaptation Benchmark](https://arxiv.org/pdf/1910.04867.pdf) and [BigTransfer](https://arxiv.org/abs/1912.11370) papers and provides 50+ registered preprocessing operations ranging from basic image transforms to sophisticated augmentation techniques.

**Related pages:**
- For video-specific preprocessing operations, see [Video Augmentation](#3.2)
- For the broader dataset system that uses this pipeline, see [Dataset System](#2.2)
- For actual dataset implementations using this system, see the `bit` dataset in [scenic/dataset_lib/big_transfer/bit.py:47-218]()

**Sources:** [scenic/dataset_lib/big_transfer/README.md]()

---

## System Architecture

The preprocessing pipeline follows a **builder pattern** where pipeline strings are parsed into a sequence of preprocessing functions that operate on dictionary-structured data.

### High-Level Flow

```mermaid
graph LR
    User["User Config<br/>pp_train = 'decode|resize(224)|flip_lr'"]
    Builder["builder.get_preprocess_fn()"]
    Registry["Registry.lookup()"]
    Ops["Preprocessing Operations<br/>ops.py"]
    Function["Preprocessing Function<br/>data -> transformed_data"]
    Data["Input Data Dict<br/>{image, labels, ...}"]
    Output["Transformed Data<br/>{image, labels, ...}"]
    
    User --> Builder
    Builder --> Registry
    Registry --> Ops
    Ops --> Function
    Data --> Function
    Function --> Output
```

**Sources:** [scenic/dataset_lib/big_transfer/builder.py:30-96]()

### Component Interaction

```mermaid
graph TB
    subgraph "Pipeline Definition"
        ConfigStr["Pipeline String<br/>'decode|resize(224)|flip_lr|value_range(-1,1)'"]
    end
    
    subgraph "Builder Module"
        Parser["builder.get_preprocess_fn()"]
        Split["Split by '|'"]
        LookupOps["For each: Registry.lookup('preprocess_ops.{name}')"]
    end
    
    subgraph "Registry System"
        GlobalRegistry["Registry._GLOBAL_REGISTRY<br/>{name: (item, type)}"]
        ParseName["registry.parse_name()<br/>Extract function + args"]
        Partial["functools.partial()<br/>Bind arguments"]
    end
    
    subgraph "Operation Definitions"
        OpsModule["ops.py<br/>50+ operations"]
        Decorators["@Registry.register<br/>@InKeyOutKey<br/>@BatchedImagePreprocessing"]
        AutoAug["autoaugment.py<br/>RandAugment/AutoAugment"]
        VTABOps["vtab_ops.py<br/>VTAB-specific operations"]
    end
    
    subgraph "Execution"
        DataDict["{image: tensor,<br/>labels: tensor}"]
        ApplyOps["Apply ops sequentially"]
        FilterTPU["Remove TPU-incompatible dtypes"]
        Result["{image: transformed,<br/>labels: tensor}"]
    end
    
    ConfigStr --> Parser
    Parser --> Split
    Split --> LookupOps
    LookupOps --> GlobalRegistry
    GlobalRegistry --> ParseName
    ParseName --> Partial
    
    Decorators --> GlobalRegistry
    OpsModule --> Decorators
    AutoAug --> Decorators
    VTABOps --> Decorators
    
    Partial --> ApplyOps
    DataDict --> ApplyOps
    ApplyOps --> FilterTPU
    FilterTPU --> Result
```

**Sources:** [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/registry.py:151-197](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:1-836]()

---

## Registry System

The preprocessing pipeline uses a **global registry pattern** to map operation names to implementation functions. This enables dynamic lookup and composition of operations.

### Registry Structure

The `Registry` class in [scenic/dataset_lib/big_transfer/registry.py:151-197]() provides a global dictionary that stores `(item, item_type)` tuples:

```python
_GLOBAL_REGISTRY = {
    "preprocess_ops.decode": (get_decode_fn, "function"),
    "preprocess_ops.resize": (get_resize_fn, "function"),
    "preprocess_ops.flip_lr": (get_random_flip_lr, "function"),
    ...
}
```

### Registration Process

Operations register themselves using the `@Registry.register()` decorator:

| Decorator Parameters | Purpose |
|---------------------|---------|
| `name` | Full registry key (e.g., `"preprocess_ops.resize"`) |
| `item_type` | One of: `"function"`, `"object"`, `"factory"`, `"class"` |
| `replace` | Whether to allow overwriting existing registrations |

**Example from [scenic/dataset_lib/big_transfer/preprocessing/ops.py:159-193]():**

```python
@Registry.register("preprocess_ops.resize", "function")
@utils.InKeyOutKey()
@utils.BatchedImagePreprocessing()
def get_resize(resize_size, method=tf2.image.ResizeMethod.BILINEAR, antialias=False):
    # Returns a function that resizes images
    ...
```

### Lookup Mechanism

The `Registry.lookup()` method in [scenic/dataset_lib/big_transfer/registry.py:182-197]() parses the lookup string and returns an appropriate callable:

```mermaid
graph LR
    Input["'resize(224, method=bilinear)'"]
    Parse["registry.parse_name()"]
    Extract["name='resize'<br/>args=(224,)<br/>kwargs={method:'bilinear'}"]
    Retrieve["Get from _GLOBAL_REGISTRY"]
    Bind["functools.partial(fn, *args, **kwargs)"]
    Output["Callable function"]
    
    Input --> Parse
    Parse --> Extract
    Extract --> Retrieve
    Retrieve --> Bind
    Bind --> Output
```

**Sources:** [scenic/dataset_lib/big_transfer/registry.py:94-149](), [scenic/dataset_lib/big_transfer/registry.py:182-197]()

---

## Pipeline String Syntax

The pipeline mini-language uses pipe-separated operation names with optional arguments.

### Syntax Rules

```
fn1|fn2(arg1, arg2, kwarg1=val1)|fn3|...
```

- **Operations separated by `|`**: Applied sequentially left-to-right
- **Function-style arguments**: Positional and keyword arguments supported
- **Argument parsing**: Uses `ast.literal_eval()` for type-safe parsing
- **No spaces around operators**: String is parsed as Python expressions

### Example Pipelines

| Pipeline String | Description |
|----------------|-------------|
| `"decode|resize(224)|flip_lr|value_range(-1,1)"` | Decode JPEG, resize to 224×224, random horizontal flip, normalize to [-1,1] |
| `"inception_crop(224)|randaug(2,10)"` | Inception-style crop, then RandAugment with 2 layers at magnitude 10 |
| `"decode_jpeg_and_inception_crop(224)|value_range(-1,1)|onehot(1000)"` | Fused decode+crop for efficiency, normalize, one-hot encode labels |
| `"resize_small(256)|central_crop(224)"` | Resize smaller side to 256, then center crop 224×224 |

### Parsing Implementation

The parser in [scenic/dataset_lib/big_transfer/builder.py:60-66]() splits by `|` and looks up each operation:

```python
ops = []
if pp_pipeline:
    for fn_name in pp_pipeline.split("|"):
        try:
            ops.append(registry.Registry.lookup(f"preprocess_ops.{fn_name}")())
        except SyntaxError as err:
            raise ValueError(f"Syntax error on: {fn_name}") from err
```

**Sources:** [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/registry.py:94-149]()

---

## Builder Pattern

The `get_preprocess_fn()` function in [scenic/dataset_lib/big_transfer/builder.py:30-96]() constructs a preprocessing function from a pipeline string.

### Builder Function Signature

```python
def get_preprocess_fn(pp_pipeline, remove_tpu_dtypes=True, log_data=True):
    """Transform an input string into the preprocessing function.
    
    Args:
        pp_pipeline: String describing the preprocessing pipeline
        remove_tpu_dtypes: Whether to remove TPU-incompatible data types
        log_data: Whether to log data before/after preprocessing
        
    Returns:
        preprocessing function that accepts a dictionary
    """
```

### Execution Flow

```mermaid
graph TB
    Input["pp_pipeline string"]
    Parse["Parse and lookup operations"]
    OpsList["List of preprocessing functions"]
    
    InputData["Input: data dict"]
    Validate["Validate input is dict"]
    Log1["Log before (if log_data=True)"]
    ApplyOps["Apply each op sequentially"]
    FilterDtypes["Filter TPU-incompatible dtypes"]
    Log2["Log after (if log_data=True)"]
    OutputData["Output: transformed data dict"]
    
    Input --> Parse
    Parse --> OpsList
    
    InputData --> Validate
    Validate --> Log1
    Log1 --> ApplyOps
    OpsList -.-> ApplyOps
    ApplyOps --> FilterDtypes
    FilterDtypes --> Log2
    Log2 --> OutputData
```

### TPU Dtype Filtering

The builder removes data with TPU-incompatible types (defined in [scenic/dataset_lib/big_transfer/builder.py:24-27]()):

```python
TPU_SUPPORTED_DTYPES = [
    tf.bool, tf.int32, tf.int64, tf.bfloat16, tf.float32, tf.complex64, tf.uint32,
]
```

Fields like `filename` (type `tf.string`) are automatically removed when `remove_tpu_dtypes=True`.

**Sources:** [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/builder.py:24-27]()

---

## Preprocessing Operations

The system provides 50+ preprocessing operations registered in [scenic/dataset_lib/big_transfer/preprocessing/ops.py](). Operations are categorized by functionality.

### Image Decoding

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_decode()` | `preprocess_ops.decode` | Decode JPEG/PNG to tensor | `channels=3` |
| `get_decode_grayscale()` | `preprocess_ops.decode_grayscale` | Decode to grayscale | `channels=1` |

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:107-133]()

### Resizing Operations

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_resize()` | `preprocess_ops.resize` | Resize to exact size | `resize_size`, `method`, `antialias` |
| `get_resize_small()` | `preprocess_ops.resize_small` | Resize smaller dimension | `smaller_size`, `method` |

**Example:** `"resize(224)"` resizes to 224×224, while `"resize_small(256)"` resizes so the smaller dimension is 256 (preserving aspect ratio).

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:159-227]()

### Cropping Operations

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_inception_crop()` | `preprocess_ops.inception_crop` | Random crop with random aspect ratio | `resize_size`, `area_min=5`, `area_max=100` |
| `get_decode_jpeg_and_inception_crop()` | `preprocess_ops.decode_jpeg_and_inception_crop` | Fused decode+inception crop | `resize_size`, `area_min`, `area_max` |
| `get_random_crop()` | `preprocess_ops.random_crop` | Random crop of fixed size | `crop_size` |
| `get_central_crop()` | `preprocess_ops.central_crop` | Center crop of fixed size | `crop_size` |
| `get_decode_jpeg_and_center_crop()` | `preprocess_ops.decode_jpeg_and_center_crop` | Fused decode+center crop | `crop_size` |

**Performance note:** Fused operations like `decode_jpeg_and_inception_crop` are more efficient as they avoid decoding the entire image.

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:229-388](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:390-459]()

### Color Augmentation

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_color_distortion()` | `preprocess_ops.color_distort` | Random brightness, saturation, hue, contrast | None |
| `get_random_brightness()` | `preprocess_ops.random_brightness` | Random brightness adjustment | `max_delta=0.1` |
| `get_random_saturation()` | `preprocess_ops.random_saturation` | Random saturation adjustment | `lower=0.5`, `upper=2.0` |
| `get_random_hue()` | `preprocess_ops.random_hue` | Random hue adjustment | `max_delta=0.1` |
| `get_random_contrast()` | `preprocess_ops.random_contrast` | Random contrast adjustment | `lower=0.5`, `upper=2.0` |

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:35-105]()

### Spatial Augmentation

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_random_flip_lr()` | `preprocess_ops.flip_lr` | Horizontal flip (50% prob) | None |
| `get_random_flip_ud()` | `preprocess_ops.flip_ud` | Vertical flip (50% prob) | None |
| `get_random_rotation()` | `preprocess_ops.random_rotate` | Random rotation in angle range | `min_angle=0`, `max_angle=360` |
| `get_random_rotation90()` | `preprocess_ops.random_rotate90` | Random 90° rotation | None |
| `get_pad()` | `preprocess_ops.pad` | Pad image | `pad_size` |

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:461-523]()

### Value Range Operations

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_value_range()` | `preprocess_ops.value_range` | Rescale values to range | `vmin=-1`, `vmax=1`, `in_min=0`, `in_max=255.0` |
| `get_standardize()` | `preprocess_ops.standardize` | Standardize with mean/std | `mean`, `std` |

**Common usage:** `"value_range(-1,1)"` converts images from [0,255] to [-1,1] for many neural networks.

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:569-652]()

### Advanced Augmentation

| Operation | Registry Key | Description | Key Parameters |
|-----------|-------------|-------------|----------------|
| `get_randaug()` | `preprocess_ops.randaug` | RandAugment policy | `num_layers=2`, `magnitude=10` |
| `get_rotate()` | `preprocess_ops.rotate` | 4 rotations (0°, 90°, 180°, 270°) | `create_labels='rotation'` |

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:773-800](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:525-567]()

### Data Manipulation

| Operation | Registry Key | Description |
|-----------|-------------|-------------|
| `get_onehot()` | `preprocess_ops.onehot` | One-hot encode labels |
| `get_keep()` | `preprocess_ops.keep` | Keep only specified keys |
| `get_drop()` | `preprocess_ops.drop` | Drop specified keys |
| `get_copy()` | `preprocess_ops.copy` | Copy value between keys |
| `get_replicate()` | `preprocess_ops.replicate` | Replicate image N times |

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:700-771]()

---

## Decorator System

Preprocessing operations use decorators to add consistent behavior for key handling and batch processing.

### InKeyOutKey Decorator

The `@InKeyOutKey()` decorator in [scenic/dataset_lib/big_transfer/preprocessing/utils.py:84-120]() allows operations to specify input/output dictionary keys:

```python
@Registry.register("preprocess_ops.resize", "function")
@utils.InKeyOutKey()  # Adds inkey/outkey parameters
@utils.BatchedImagePreprocessing()
def get_resize(resize_size, ...):
    def _resize(image):
        # Operates on image tensor
        return resized_image
    return _resize
```

**Behavior:**
- Default: reads from `data["image"]`, writes to `data["image"]`
- Can specify: `inkey="input_image"`, `outkey="resized_image"`
- Handles legacy `key` parameter for backward compatibility

### BatchedImagePreprocessing Decorator

The `@BatchedImagePreprocessing()` decorator in [scenic/dataset_lib/big_transfer/preprocessing/utils.py:59-82]() enables operations to handle both single images (HWC) and batches (BHWC):

```python
@utils.BatchedImagePreprocessing(output_dtype=tf.float32)
def get_value_range(vmin=-1, vmax=1, ...):
    # Function automatically handles 3D or 4D tensors
    ...
```

**Behavior:**
- **Rank 3 (HWC)**: Apply directly to single image
- **Rank 4 (BHWC)**: Use `tf.map_fn()` to apply to each image in batch
- **Rank >4**: Flatten batch dimensions, apply, reshape back

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/utils.py:84-120](), [scenic/dataset_lib/big_transfer/preprocessing/utils.py:59-82](), [scenic/dataset_lib/big_transfer/preprocessing/utils.py:30-57]()

---

## AutoAugment and RandAugment

The system integrates advanced augmentation policies from research literature through [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py]().

### RandAugment

**RandAugment** (from [arxiv.org/abs/1909.13719](https://arxiv.org/abs/1909.13719)) randomly selects N operations from a fixed set and applies them with magnitude M.

```python
@Registry.register("preprocess_ops.randaug", "function")
@utils.InKeyOutKey()
def get_randaug(num_layers: int = 2, magnitude: int = 10):
    """Creates a function that applies RandAugment."""
    def _randaug(image):
        return autoaugment.distort_image_with_randaugment(
            image=image,
            num_layers=num_layers,
            magnitude=magnitude,
        )
    return _randaug
```

**Usage:** `"decode|resize(224)|randaug(2,10)|value_range(-1,1)"`

**Available operations in [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:703-707]():**
- AutoContrast, Equalize, Invert, Rotate, Posterize
- Solarize, Color, Contrast, Brightness, Sharpness
- ShearX, ShearY, TranslateX, TranslateY
- Cutout, SolarizeAdd

### AutoAugment

**AutoAugment** (from [arxiv.org/abs/1805.09501](https://arxiv.org/abs/1805.09501)) uses learned policies with specific operation sequences:

```mermaid
graph LR
    Policy["Policy v0<br/>25 sub-policies"]
    Random["Randomly select one"]
    Ops["Apply 2 operations<br/>with probabilities"]
    Output["Augmented image"]
    
    Policy --> Random
    Random --> Ops
    Ops --> Output
```

Each sub-policy is a sequence of `(operation, probability, magnitude)` tuples. Example from [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:48-49]():

```python
[('Equalize', 0.8, 1), ('ShearY', 0.8, 4)],  # Sub-policy
```

### Implementation Details

The augmentation functions use:
- **Helper functions** for PIL-equivalent operations (blend, cutout, solarize, etc.)
- **Level mapping** to convert magnitude [0, 10] to operation-specific ranges
- **Probabilistic application** via `tf.cond` for each operation
- **Replace values** for empty pixels in geometric transforms (default: 128)

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:1-727](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:773-800]()

---

## Usage in Dataset Loading

The preprocessing pipeline integrates with Scenic's dataset system through the `bit` dataset loader.

### Integration Flow

```mermaid
graph TB
    Config["dataset_configs<br/>{pp_train, pp_eval, dataset}"]
    BitDataset["get_dataset() in bit.py"]
    Builder["builder.get_preprocess_fn()"]
    TFDSLoad["dataset_utils.get_data()"]
    Pipeline["tf.data.Dataset pipeline"]
    
    Config --> BitDataset
    BitDataset --> Builder
    Builder --> PPFn["Preprocessing function"]
    BitDataset --> TFDSLoad
    TFDSLoad --> Pipeline
    PPFn --> Pipeline
    Pipeline --> Batches["Batched, preprocessed data"]
```

### Example Configuration

```python
config = ml_collections.ConfigDict()
config.dataset_configs = ml_collections.ConfigDict()
config.dataset_configs.dataset = 'imagenet2012'
config.dataset_configs.pp_train = 'decode_jpeg_and_inception_crop(224)|flip_lr|value_range(-1,1)'
config.dataset_configs.pp_eval = 'decode|resize_small(256)|central_crop(224)|value_range(-1,1)'
config.dataset_configs.train_split = 'train'
config.dataset_configs.val_split = 'validation'
```

### Preprocessing Function Construction

In [scenic/dataset_lib/big_transfer/bit.py:84-92](), the pipeline string is converted to a function:

```python
def pp_fn(x, how):
    pp = builder.get_preprocess_fn(
        how, remove_tpu_dtypes=dataset_configs.get('remove_tpu_dtypes', True))
    example = pp(x)
    # Convert to Scenic format
    return_dict = {'inputs': example['image'], 'label': example['labels']}
    return return_dict
```

### Application in tf.data Pipeline

The preprocessing function is applied via `map()`:

```python
train_ds = dataset_utils.get_data(
    dataset=dataset_configs.dataset,
    split=dataset_configs.train_split,
    data_dir=dataset_configs.get('dataset_dir'),
    batch_size=batch_size,
    preprocess_fn=functools.partial(pp_fn, how=dataset_configs.pp_train),
    shuffle_buffer_size=shuffle_buffer_size,
    prefetch=dataset_configs.get('prefetch_to_host', 2),
    cache=cache,
    ignore_errors=True,
    skip_decode=skip_decode
)
```

**Sources:** [scenic/dataset_lib/big_transfer/bit.py:47-218](), [scenic/dataset_lib/big_transfer/bit.py:84-114]()

---

## Common Pipeline Patterns

### Training Pipeline (Strong Augmentation)

```
decode_jpeg_and_inception_crop(224,area_min=5)|flip_lr|color_distort|value_range(-1,1)
```

- Fused decode+inception crop (random size/aspect ratio)
- Random horizontal flip
- Random color distortion
- Normalize to [-1, 1]

### Evaluation Pipeline (Deterministic)

```
decode|resize_small(256)|central_crop(224)|value_range(-1,1)
```

- Decode full image
- Resize smaller dimension to 256
- Center crop to 224×224
- Normalize to [-1, 1]

### RandAugment Pipeline

```
decode|inception_crop(224)|randaug(2,10)|value_range(-1,1)
```

- Standard inception crop
- Apply 2 random augmentations at magnitude 10
- Normalize

### Transfer Learning Pipeline

```
decode|resize(224)|onehot(1000,key=labels)
```

- Simple resize (no augmentation for fine-tuning)
- One-hot encode labels for 1000 classes

**Sources:** [scenic/dataset_lib/big_transfer/README.md:10-16]()

---

## VTAB-Specific Operations

For Visual Task Adaptation Benchmark (VTAB) datasets, additional preprocessing operations are provided in [scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py]().

### VTAB Operations

| Operation | Description | Parameters |
|-----------|-------------|------------|
| `get_dsprites_pp()` | dSprites attribute prediction | `predicted_attribute`, `num_classes` |
| `get_clevr_pp()` | CLEVR reasoning tasks | `task` (count_all, closest_object_distance) |
| `get_kitti_pp()` | KITTI vehicle detection | `task` (closest_vehicle_distance) |

These operations transform dataset-specific annotations into standardized label formats for evaluation.

**Sources:** [scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py:1-112]()

---

## Key Design Principles

### Composability

Operations are designed to be **chainable** - each operation accepts a data dictionary and returns a modified data dictionary. This enables arbitrary composition:

```
op1|op2|op3 ≡ op3(op2(op1(data)))
```

### Efficiency

**Fused operations** like `decode_jpeg_and_inception_crop` avoid intermediate full-resolution decoding, significantly reducing memory and computation.

### Extensibility

New operations can be registered by:
1. Implementing a function that returns a preprocessing function
2. Decorating with `@Registry.register("preprocess_ops.my_op", "function")`
3. Optionally adding `@InKeyOutKey()` and `@BatchedImagePreprocessing()` decorators

### Type Safety

The registry system uses `ast.literal_eval()` for parsing arguments, ensuring **type-safe** parameter binding at construction time rather than runtime.

**Sources:** [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/registry.py:94-149]()

---

# Page: Video Augmentation

# Video Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/dataset_lib/video_ops.py](scenic/dataset_lib/video_ops.py)
- [scenic/projects/baselines/bert/README.md](scenic/projects/baselines/bert/README.md)
- [scenic/projects/baselines/bert/requirements.txt](scenic/projects/baselines/bert/requirements.txt)
- [scenic/projects/baselines/clip/requirements.txt](scenic/projects/baselines/clip/requirements.txt)
- [scenic/projects/baselines/detr/README.md](scenic/projects/baselines/detr/README.md)
- [scenic/projects/baselines/detr/requirements.txt](scenic/projects/baselines/detr/requirements.txt)
- [scenic/projects/baselines/detr/tests/test_transforms.py](scenic/projects/baselines/detr/tests/test_transforms.py)
- [scenic/projects/vivit/README.md](scenic/projects/vivit/README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes Scenic's video-specific data augmentation infrastructure, which provides preprocessing operations that maintain temporal consistency across video frames. The system extends standard image augmentation techniques to the video domain while ensuring that transformations are applied consistently throughout a video clip.

For general image preprocessing operations and the BigTransfer pipeline system, see [BigTransfer Preprocessing Pipeline](#3.1). For information about how augmented video data flows into the training loop, see [Dataset System](#2.2).

---

## Overview

Video augmentation in Scenic is implemented in [scenic/dataset_lib/video_ops.py](). The system addresses the unique challenge of video data: augmentations must be applied consistently across all frames in a temporal sequence to preserve motion coherence and temporal relationships.

The video augmentation system provides:

- **Temporal consistency** - Augmentations use the same random parameters across all frames in a clip
- **SimCLR-style augmentation** - Contrastive learning augmentations adapted for video
- **Random erasing** - Video-aware cutout/erasing that preserves temporal structure
- **Crop and resize** - Area-based random cropping with aspect ratio constraints
- **RandAugment** - AutoML-style augmentation adapted to avoid spatial transformations
- **DMVR integration** - Compatibility with DeepMind Video Reader preprocessing

The system is designed to integrate with the DMVR preprocessing pipeline through the `additional_augmentations` function, which modifies the DMVR preprocessor builder graph.

**Sources:** [scenic/dataset_lib/video_ops.py:1-845]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Dataset Pipeline (dataset_utils.py)"
        GetData["get_data()<br/>Orchestrates pipeline"]
        Dataset["Dataset dataclass<br/>train_iter, valid_iter, test_iter"]
    end
    
    subgraph "DMVR Integration"
        DSFactory["ds_factory<br/>DMVR preprocessor builder"]
        Builders["builders.py<br/>IMAGE_FEATURE_NAME"]
        AddAugs["additional_augmentations()<br/>video_ops.py:480-600"]
    end
    
    subgraph "Video Augmentation Operations (video_ops.py)"
        SimCLR["simclr_style_augmentation()<br/>Lines 393-417"]
        CropResize["crop_resize()<br/>Lines 240-304"]
        RandomErase["RandomErasing class<br/>Lines 90-207"]
        RandAugment["distort_image_with_randaugment()<br/>Lines 758-844"]
    end
    
    subgraph "SimCLR Integration"
        SimCLRData["simclr.tf2.data_util<br/>color_jitter, random_blur"]
        Download["setup.py DownloadSimCLRAugmentationCommand<br/>Lines 34-54"]
    end
    
    subgraph "Configuration"
        AugParams["augmentation_params dict<br/>do_simclr_crop_resize<br/>do_simclr_style_augmentations<br/>do_rand_augment<br/>do_random_erasing"]
    end
    
    GetData --> DSFactory
    DSFactory --> AddAugs
    AugParams --> AddAugs
    
    AddAugs --> SimCLR
    AddAugs --> CropResize
    AddAugs --> RandomErase
    AddAugs --> RandAugment
    
    SimCLR --> SimCLRData
    Download -.->|"downloads at install"| SimCLRData
    
    AddAugs --> Builders
    DSFactory --> Dataset
    
    style AddAugs fill:#e6f3ff
    style SimCLR fill:#ffe6e6
    style CropResize fill:#ffe6e6
    style RandomErase fill:#ffe6e6
    style RandAugment fill:#ffe6e6
```

**Sources:** [scenic/dataset_lib/video_ops.py:480-600](), [setup.py:30-54]()

---

## Temporal Consistency Strategy

The core innovation in video augmentation is maintaining temporal consistency. Unlike image augmentation where each sample is independent, video frames within a clip must be transformed identically.

```mermaid
graph LR
    subgraph "Image Augmentation (Independent)"
        I1["Frame 1"] --> A1["Augment<br/>params = random()"]
        I2["Frame 2"] --> A2["Augment<br/>params = random()"]
        I3["Frame 3"] --> A3["Augment<br/>params = random()"]
        
        A1 --> O1["Output 1"]
        A2 --> O2["Output 2"]
        A3 --> O3["Output 3"]
    end
    
    subgraph "Video Augmentation (Consistent)"
        V1["Frame 1"] --> Concat["tf.concat<br/>along height"]
        V2["Frame 2"] --> Concat
        V3["Frame 3"] --> Concat
        
        Concat --> BigImg["Big Image<br/>[t*h, w, c]"]
        BigImg --> AugOnce["Single Augment<br/>params = random()"]
        AugOnce --> Split["tf.split<br/>num_or_size_splits=t"]
        
        Split --> R1["Output 1"]
        Split --> R2["Output 2"]
        Split --> R3["Output 3"]
    end
    
    style BigImg fill:#e6f3ff
    style AugOnce fill:#ffe6e6
```

**Temporal Consistency Techniques:**

| Technique | Implementation | Usage |
|-----------|---------------|-------|
| **Concatenate-Transform-Split** | Concat frames along height dimension `[t*h, w, c]`, apply augmentation once, then split | `simclr_aug_fn` [scenic/dataset_lib/video_ops.py:337-341]() |
| **Shared Random Seeds** | Sample random parameters once, apply to all frames | `crop_resize` uses `sample_distorted_bounding_box` once [scenic/dataset_lib/video_ops.py:279-287]() |
| **Frame-Independent Ops** | Operations that don't depend on spatial extent | `distort_image_with_randaugment` excludes Rotate, Shear, Translate [scenic/dataset_lib/video_ops.py:786-799]() |
| **Time-Aware Masking** | Replicate masks across time dimension | `_fill_rectangle_video` tiles mask `[1, 1, 1, 3]` [scenic/dataset_lib/video_ops.py:77]() |

**Sources:** [scenic/dataset_lib/video_ops.py:337-341](), [scenic/dataset_lib/video_ops.py:279-287](), [scenic/dataset_lib/video_ops.py:786-799]()

---

## SimCLR-Style Augmentation

SimCLR-style augmentation adapts contrastive learning augmentations for video by applying color transformations, blur, solarization, and temporal reversal consistently across frames.

### Function: `simclr_style_augmentation`

```mermaid
graph TB
    Input["Input frames<br/>[t, h, w, 3]<br/>Range: [0, 1]"]
    
    SimCLRAug["simclr_aug_fn()<br/>Lines 307-341"]
    BatchBlur["batch_random_blur()<br/>Lines 344-372<br/>p=0.5"]
    Solarize["random_solarization()<br/>Lines 375-382<br/>p=0.2"]
    TimeReverse["random_time_reverse()<br/>Lines 385-390<br/>p=0.5"]
    Clip["tf.clip_by_value<br/>0.0 to 1.0"]
    
    ZeroCentre{"zero_centre?"}
    Normalize["* 2.0 - 1.0<br/>Range: [-1, 1]"]
    
    Output["Output frames<br/>[t, h, w, 3]"]
    
    Input --> SimCLRAug
    SimCLRAug --> BatchBlur
    BatchBlur --> Solarize
    Solarize --> TimeReverse
    TimeReverse --> Clip
    Clip --> ZeroCentre
    ZeroCentre -->|"True"| Normalize
    ZeroCentre -->|"False"| Output
    Normalize --> Output
    
    subgraph "simclr_aug_fn Details"
        Unstack["tf.unstack frames"]
        ConcatH["tf.concat along height<br/>[t*h, w, c]"]
        ColorJitter["random_color_jitter<br/>strength=0.75, p=0.8"]
        Grayscale["to_grayscale p=0.2"]
        SplitH["tf.split into t frames"]
        Stack["tf.stack to [t, h, w, c]"]
        
        Unstack --> ConcatH
        ConcatH --> ColorJitter
        ColorJitter --> Grayscale
        Grayscale --> SplitH
        SplitH --> Stack
    end
```

**Key Implementation Details:**

1. **Color Jitter** - Applied to concatenated frames for consistency [scenic/dataset_lib/video_ops.py:322-325]()
   - Brightness, contrast, saturation, hue adjustments
   - Strength parameter of 0.75
   - Applied with probability 0.8

2. **Batch Random Blur** - All frames blurred or none [scenic/dataset_lib/video_ops.py:344-372]()
   - Generates single selector for entire clip: `generate_selector(blur_probability, 1)`
   - Applies Gaussian blur from SimCLR with `p=1.0`, then selectively keeps

3. **Solarization** - Inverts pixels above threshold [scenic/dataset_lib/video_ops.py:375-382]()
   - Pixels >= 0.5 become `1.0 - pixel_value`
   - Applied with probability 0.2

4. **Temporal Reversal** - Reverses frame order [scenic/dataset_lib/video_ops.py:385-390]()
   - `image[::-1, :, :, :]` reverses first dimension
   - Applied with probability 0.5
   - Useful for temporal invariance in contrastive learning

**Sources:** [scenic/dataset_lib/video_ops.py:393-417](), [scenic/dataset_lib/video_ops.py:307-341](), [scenic/dataset_lib/video_ops.py:344-372]()

---

## Random Erasing

The `RandomErasing` class implements video-aware random erasing (cutout) that erases rectangular regions consistently across all frames.

### Class: `RandomErasing`

```mermaid
graph TB
    Init["RandomErasing.__init__()<br/>Lines 97-129"]
    Distort["distort(video)<br/>Lines 131-144"]
    Erase["_erase(video)<br/>Lines 146-207"]
    
    subgraph "Configuration Parameters"
        Prob["probability: 0.25<br/>Apply augmentation"]
        Area["min_area: 0.02<br/>max_area: 1/3"]
        Aspect["min_aspect: 0.3<br/>max_aspect: 1/min_aspect"]
        Count["min_count: 1<br/>max_count: 1"]
        Trials["trials: 10<br/>Max attempts"]
    end
    
    subgraph "Erase Algorithm"
        SampleArea["Sample erase_area<br/>between min_area*total and max_area*total"]
        SampleAspect["Sample aspect_ratio<br/>log-uniform in [min_log_aspect, max_log_aspect]"]
        CalcDims["Calculate half_height, half_width<br/>from area and aspect ratio"]
        ValidCheck{"Dimensions<br/>valid?"}
        SampleCenter["Sample center_height, center_width<br/>uniformly in valid range"]
        FillRect["_fill_rectangle_video()<br/>Lines 51-87"]
    end
    
    Init --> Prob & Area & Aspect & Count & Trials
    Distort --> Erase
    Erase --> SampleArea
    SampleArea --> SampleAspect
    SampleAspect --> CalcDims
    CalcDims --> ValidCheck
    ValidCheck -->|"Yes"| SampleCenter
    ValidCheck -->|"No, retry"| SampleArea
    SampleCenter --> FillRect
    
    style FillRect fill:#ffe6e6
```

### Function: `_fill_rectangle_video`

This helper creates a mask and fills the specified rectangle across all frames:

**Implementation [scenic/dataset_lib/video_ops.py:51-87]():**

1. **Calculate padding** - Determine how much to pad around the cutout region
2. **Create cutout shape** - `[image_time, image_height - pads, image_width - pads]`
3. **Pad to create mask** - Pad zeros to create binary mask
4. **Tile across channels** - `tf.tile(mask, [1, 1, 1, 3])`
5. **Fill with random noise or constant** - `replace` parameter controls fill value

**Key Feature:** The time dimension `image_time` is preserved in the cutout shape, ensuring the same spatial region is erased in all frames.

**Sources:** [scenic/dataset_lib/video_ops.py:90-207](), [scenic/dataset_lib/video_ops.py:51-87]()

---

## Crop and Resize Operations

### Function: `crop_resize`

Performs area-based random cropping with aspect ratio constraints, commonly used in data augmentation for video classification.

```mermaid
graph TB
    Input["Input frames<br/>[t, input_h, input_w, c]"]
    
    SampleBBox["tf.image.sample_distorted_bounding_box()<br/>Lines 279-286"]
    
    subgraph "Bounding Box Parameters"
        BBInit["bbox = [0.0, 0.0, 1.0, 1.0]"]
        AreaRange["area_range: (0.3, 1)<br/>Fraction of original area"]
        AspectRatio["aspect_ratio: (0.5, 2.0)<br/>Adjusted by output_w/output_h factor"]
        MinCovered["min_object_covered: 0.1"]
        MaxAttempts["max_attempts: 100"]
    end
    
    Unstack["Unstack bbox_begin, bbox_size"]
    
    Slice["tf.slice(frames, offset, size)<br/>Lines 293"]
    
    Resize["tf.image.resize<br/>to (output_h, output_w)<br/>Lines 294-301"]
    
    SetShape["Set static shape<br/>(num_frames, output_h, output_w, num_channels)"]
    
    Output["Output frames<br/>[t, output_h, output_w, c]"]
    
    Input --> SampleBBox
    BBInit & AreaRange & AspectRatio & MinCovered & MaxAttempts --> SampleBBox
    SampleBBox --> Unstack
    Unstack --> Slice
    Slice --> Resize
    Resize --> SetShape
    SetShape --> Output
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `area_range` | tuple | Range `(min, max)` for proportion of area preserved |
| `aspect_ratio` | tuple | Range for aspect ratio of crop |
| `resize_method` | str | TensorFlow resize method (default: `BICUBIC`) |
| `resize_antialias` | bool | Apply anti-aliasing during resize |

**Temporal Consistency:** The `sample_distorted_bounding_box` is called once with the spatial shape `shape[1:]` [scenic/dataset_lib/video_ops.py:279-286](), so the same crop region is applied to all frames. The offset includes time dimension as 0: `offset = tf.convert_to_tensor((0, offset_y, offset_x, 0))` [scenic/dataset_lib/video_ops.py:291]().

**Sources:** [scenic/dataset_lib/video_ops.py:240-304]()

---

## RandAugment for Video

### Function: `distort_image_with_randaugment`

Applies RandAugment policy adapted for video by excluding spatial transformations that would break temporal consistency.

```mermaid
graph TB
    Input["Input frames<br/>[t, h, w, 3]"]
    
    Reshape1["Reshape to [t*h, w, c]<br/>Lines 803"]
    
    CastUint8["Cast to uint8 if needed<br/>Lines 806-808"]
    
    subgraph "Apply num_layers Augmentations"
        SelectOp["Select random operation<br/>from available_ops"]
        SampleProb["Sample probability<br/>uniform in [0.2, 0.8]"]
        ApplyOp["Apply operation<br/>via tf.switch_case"]
    end
    
    Reshape2["Reshape back to [t, h, w, 3]<br/>Line 844"]
    
    Output["Output frames"]
    
    Input --> Reshape1
    Reshape1 --> CastUint8
    CastUint8 --> SelectOp
    SelectOp --> SampleProb
    SampleProb --> ApplyOp
    ApplyOp --> Reshape2
    Reshape2 --> Output
    
    subgraph "Available Operations (Lines 786-799)"
        AutoContrast["AutoContrast"]
        Equalize["Equalize"]
        Invert["Invert"]
        Posterize["Posterize"]
        Solarize["Solarize"]
        Color["Color"]
        Contrast["Contrast"]
        Brightness["Brightness"]
        Sharpness["Sharpness"]
        CutoutOp["Cutout<br/>(modified for video)"]
        SolarizeAdd["SolarizeAdd"]
        Excluded["EXCLUDED:<br/>Rotate, ShearX, ShearY<br/>TranslateX, TranslateY"]
    end
```

**Key Design Decisions:**

1. **Excluded Operations** [scenic/dataset_lib/video_ops.py:798]():
   - Rotate, ShearX, ShearY, TranslateX, TranslateY are commented out
   - These operations depend on spatial extent and would require per-frame application
   - Excluding them maintains temporal consistency

2. **Modified Cutout** [scenic/dataset_lib/video_ops.py:656-712]():
   - Takes `num_frames` parameter
   - Reshapes big image to `[num_frames, h, w, c]` temporarily
   - Samples cutout location once
   - Tiles mask across time dimension
   - Reshapes back to `[num_frames * h, w, c]`

3. **Operation Registry** [scenic/dataset_lib/video_ops.py:715-732]():
   - `NAME_TO_FUNC` maps operation names to functions
   - Functions from `official.vision.image_classification.augment`
   - Replace functions receive additional `replace_value` parameter

**Sources:** [scenic/dataset_lib/video_ops.py:758-844](), [scenic/dataset_lib/video_ops.py:715-732](), [scenic/dataset_lib/video_ops.py:656-712]()

---

## DMVR Integration

### Function: `additional_augmentations`

This function integrates video augmentation operations into the DMVR (DeepMind Video Reader) preprocessing pipeline by modifying the preprocessor builder graph.

```mermaid
graph TB
    Input["ds_factory with<br/>preprocessor_builder"]
    
    ParseParams["Parse augmentation_params dict"]
    
    subgraph "Configuration Flags"
        SimCLRCrop["do_simclr_crop_resize"]
        SimCLRStyle["do_simclr_style_augmentations"]
        RandAug["do_rand_augment"]
        ColorAug["do_color_augment"]
        JitterScale["do_jitter_scale"]
        RandomErase["do_random_erasing"]
    end
    
    subgraph "Modify Preprocessor Builder"
        RemoveResize["Remove resize_smallest<br/>Line 513-514"]
        RemoveCrop["Remove random_crop<br/>Line 524"]
        AddCropResize["Add crop_resize<br/>Lines 525-540"]
        AddJitter["Add scale_jitter_augm<br/>Lines 543-551"]
        AddRandAug["Add distort_image_with_randaugment<br/>Lines 565-573"]
        AddSimCLR["Add simclr_style_augmentation<br/>Lines 577-582"]
        AddColorAug["Add color_default_augm<br/>Lines 585-591"]
        AddErase["Add random_erasing<br/>Lines 596-598"]
    end
    
    Output["Modified ds_factory"]
    
    Input --> ParseParams
    ParseParams --> SimCLRCrop & SimCLRStyle & RandAug & ColorAug & JitterScale & RandomErase
    
    SimCLRCrop -->|"True"| RemoveResize
    SimCLRCrop -->|"True"| RemoveCrop
    RemoveCrop --> AddCropResize
    
    JitterScale -->|"True"| AddJitter
    
    RandAug -->|"True"| AddRandAug
    SimCLRStyle -->|"True"| AddSimCLR
    ColorAug -->|"True"| AddColorAug
    
    RandomErase -->|"True"| AddErase
    
    AddCropResize & AddJitter & AddRandAug & AddSimCLR & AddColorAug & AddErase --> Output
    
    style AddCropResize fill:#e6f3ff
    style AddSimCLR fill:#e6f3ff
    style AddRandAug fill:#e6f3ff
```

### Preprocessor Builder Modification Pattern

**Adding Functions:**
```python
ds_factory.preprocessor_builder.add_fn(
    functools.partial(operation_fn, **kwargs),
    feature_name=rgb_feature_name,
    fn_name=f'{rgb_feature_name}_operation_name',
    add_before_fn_name=next_fn_name  # Optional
)
```

**Removing Functions:**
```python
ds_factory.preprocessor_builder.remove_fn(fn_name)
```

**Priority Order [scenic/dataset_lib/video_ops.py:557-561]():**

1. **RandAugment** - Highest priority if enabled
2. **SimCLR-style augmentation** - Second priority
3. **Color augmentation** - Lowest priority

Only one of these three is applied, even if multiple are enabled.

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `do_simclr_crop_resize` | bool | False | Replace random crop with SimCLR-style crop |
| `simclr_area_lower_bound` | float | 0.5 | Minimum area for SimCLR crop |
| `aspect_ratio_crop` | tuple | (0.5, 2.0) | Aspect ratio range |
| `do_simclr_style_augmentations` | bool | False | Apply SimCLR augmentation pipeline |
| `do_rand_augment` | bool | False | Apply RandAugment |
| `rand_augment_num_layers` | int | - | Number of RandAugment layers |
| `rand_augment_magnitude` | int | - | Magnitude parameter |
| `do_color_augment` | bool | False | Apply DMVR color augmentation |
| `prob_color_augment` | float | - | Probability for color augmentation |
| `do_jitter_scale` | bool | False | Apply scale jittering |
| `do_random_erasing` | bool | False | Apply random erasing |
| `random_erasing_prob` | float | 0.25 | Probability for random erasing |

**Sources:** [scenic/dataset_lib/video_ops.py:480-600]()

---

## Video Sampling Utilities

### Function: `random_sample_sequence_with_centre`

Samples a video segment that is guaranteed to contain the center frame of the sequence.

```mermaid
graph TB
    Input["sequence tensor<br/>[sequence_length, ...]"]
    
    CalcBounds["Calculate offset bounds<br/>lower = max(seq_len/2 - num_steps*stride, 0)<br/>upper = seq_len/2"]
    
    SampleOffset["Sample offset uniformly<br/>in [lower_bound, upper_bound)"]
    
    SampleIndices["dmvr_processors.sample_or_pad_sequence_indices<br/>with stride and offset"]
    
    Gather["tf.gather(sequence, indices)"]
    
    UpdateState{"state dict<br/>provided?"}
    
    StoreOffset["state['sample_offset_proportion']<br/>= offset / sequence_length"]
    
    Output["Sampled segment<br/>[num_steps, ...]"]
    
    Input --> CalcBounds
    CalcBounds --> SampleOffset
    SampleOffset --> SampleIndices
    SampleIndices --> Gather
    Gather --> UpdateState
    UpdateState -->|"Yes"| StoreOffset
    UpdateState -->|"No"| Output
    StoreOffset --> Output
```

**Use Case:** This function is useful for action localization tasks where the action of interest occurs in the middle of the video clip.

**Parameters:**

- `num_steps`: Number of frames to sample
- `stride`: Temporal stride between frames
- `seed`: Optional deterministic seed
- `state`: Mutable dictionary for storing metadata (e.g., offset proportion)

**Sources:** [scenic/dataset_lib/video_ops.py:603-653]()

---

## Deterministic Evaluation Utilities

### Functions: `deterministic_crop` and `three_spatial_crops`

These functions support deterministic multi-crop evaluation, a common protocol in video understanding research.

```mermaid
graph TB
    Input["Input frames<br/>[t, h, w, c]"]
    
    GetDims["Get height, width<br/>from tf.shape(images)"]
    
    CalcOffsets["Calculate base offsets<br/>y_offset = (height - size) / 2<br/>x_offset = (width - size) / 2"]
    
    CheckDim{"height > width?"}
    
    AdjustY["Adjust y_offset<br/>based on spatial_idx<br/>0=top, 1=center, 2=bottom"]
    
    AdjustX["Adjust x_offset<br/>based on spatial_idx<br/>0=left, 1=center, 2=right"]
    
    Slice["tf.slice(images,<br/>[0, y_offset, x_offset, 0],<br/>[-1, size, size, -1])"]
    
    Output["Cropped frames<br/>[t, crop_size, crop_size, c]"]
    
    Input --> GetDims
    GetDims --> CalcOffsets
    CalcOffsets --> CheckDim
    CheckDim -->|"Yes"| AdjustY
    CheckDim -->|"No"| AdjustX
    AdjustY --> Slice
    AdjustX --> Slice
    Slice --> Output
    
    subgraph "three_spatial_crops Usage"
        ThreeCrops["Calls deterministic_crop<br/>with spatial_idx in [0, 1, 2]"]
        Concat["tf.concat along time axis"]
        OutputMulti["Output: [3*t, h, w, c]"]
        
        ThreeCrops --> Concat
        Concat --> OutputMulti
    end
```

**`deterministic_crop` [scenic/dataset_lib/video_ops.py:420-452]():**
- Takes a single `spatial_idx` parameter (0, 1, or 2)
- Crops at top/left (0), center (1), or bottom/right (2)
- Choice depends on whether height or width is larger

**`three_spatial_crops` [scenic/dataset_lib/video_ops.py:455-477]():**
- Applies all three spatial crops
- Concatenates results along time axis: `[3*t, h, w, c]`
- Enables multi-view evaluation as done in SlowFast and other prior works

**Typical Evaluation Protocol:**
1. Sample multiple temporal clips (e.g., 4 temporal views)
2. Apply three spatial crops to each (3 spatial views)
3. Total: 4×3 = 12 views per video
4. Average predictions across all views

**Sources:** [scenic/dataset_lib/video_ops.py:420-452](), [scenic/dataset_lib/video_ops.py:455-477]()

---

## Usage in Projects

### ViViT Example

The ViViT video transformer project uses video augmentation extensively. Configuration typically includes:

```python
augmentation_params = {
    'do_simclr_crop_resize': True,
    'simclr_area_lower_bound': 0.5,
    'aspect_ratio_crop': (0.5, 2.0),
    'do_rand_augment': True,
    'rand_augment_num_layers': 2,
    'rand_augment_magnitude': 10,
    'do_random_erasing': True,
    'random_erasing_prob': 0.25,
}
```

This configuration:
1. Replaces standard random crop with SimCLR-style area-based crop
2. Applies 2 layers of RandAugment with magnitude 10
3. Applies random erasing with 25% probability

**Sources:** [scenic/projects/vivit/README.md](), [scenic/dataset_lib/video_ops.py:480-600]()

---

## SimCLR Dependency

Scenic uses SimCLR's data augmentation utilities, which are downloaded during installation.

**Installation Process [setup.py:30-60]():**

1. **`DownloadSimCLRAugmentationCommand`** - Custom setup command that:
   - Downloads `data_util.py` from the SimCLR GitHub repository
   - Saves to `simclr/tf2/data_util.py` in the build directory
   - URL: `https://raw.githubusercontent.com/google-research/simclr/master/tf2/data_util.py`

2. **`InstallCommand`** - Custom install command that:
   - Runs `simclr_download` command before standard installation
   - Ensures SimCLR utilities are available at import time

3. **Import in video_ops** [scenic/dataset_lib/video_ops.py:33]():
   ```python
   import simclr.tf2.data_util as simclr_data
   ```

**SimCLR Functions Used:**
- `simclr_data.color_jitter` - Color transformation with adjustable strength
- `simclr_data.random_apply` - Applies function with given probability
- `simclr_data.to_grayscale` - Converts to grayscale
- `simclr_data.random_blur` - Gaussian blur

**Sources:** [setup.py:30-60](), [scenic/dataset_lib/video_ops.py:33](), [scenic/dataset_lib/video_ops.py:322-325]()

---

## Summary

Video augmentation in Scenic provides a comprehensive suite of operations designed specifically for temporal data:

**Core Capabilities:**
- Temporal consistency through concatenate-transform-split pattern
- SimCLR-style contrastive learning augmentations
- Random erasing with temporal awareness
- Area-based cropping with aspect ratio constraints
- RandAugment adapted to exclude spatial transformations
- Integration with DMVR preprocessing pipeline

**Key Design Principles:**
1. **Consistency First** - All augmentations preserve temporal relationships
2. **Composability** - Operations integrate seamlessly with DMVR builder pattern
3. **Research Proven** - Based on SimCLR and RandAugment methodologies
4. **Flexible Configuration** - Parameter-driven augmentation selection

**Common Usage Pattern:**
```python
# In dataset configuration
augmentation_params = ml_collections.ConfigDict()
augmentation_params.do_simclr_style_augmentations = True
augmentation_params.do_random_erasing = True
augmentation_params.random_erasing_prob = 0.25

# Applied in data pipeline
ds_factory = additional_augmentations(
    ds_factory=ds_factory,
    augmentation_params=augmentation_params,
    crop_size=224,
    num_frames=32,
    zero_centering=True,
)
```

**Sources:** [scenic/dataset_lib/video_ops.py:1-845](), [scenic/projects/vivit/README.md]()

---

# Page: Models & Architectures

# Models & Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/model_lib/layers/nn_layers.py](scenic/model_lib/layers/nn_layers.py)
- [scenic/model_lib/layers/tests/test_nn_layers.py](scenic/model_lib/layers/tests/test_nn_layers.py)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/mixer.py](scenic/projects/baselines/mixer.py)
- [scenic/projects/baselines/tests/test_mixer.py](scenic/projects/baselines/tests/test_mixer.py)
- [scenic/projects/baselines/tests/test_vit.py](scenic/projects/baselines/tests/test_vit.py)
- [scenic/projects/baselines/vit.py](scenic/projects/baselines/vit.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



This document surveys the major model architectures implemented in Scenic, covering both baseline reimplementations and novel research models. It explains the organizational structure separating baselines from research projects, details the implementation of key architecture families, and describes common patterns for building models on top of Scenic's base classes.

For information about the abstract `BaseModel` interface and task-specific base classes (`ClassificationModel`, `SegmentationModel`, etc.), see [Model Framework](#2.3). For guidance on training these models, see [Getting Started](#5).

---

## Architecture Organization

Scenic organizes models into two categories: **baselines** and **research projects**, each serving different purposes in the framework's design philosophy.

```mermaid
graph TB
    subgraph "Baselines (projects/baselines/)"
        ViT["ViT<br/>scenic/projects/baselines/vit.py<br/>ViTMultiLabelClassificationModel"]
        Mixer["MLP-Mixer<br/>scenic/projects/baselines/mixer.py<br/>MixerMultiLabelClassificationModel"]
        DETR["DETR<br/>projects/baselines/detr/"]
        ResNet["ResNet/BiT-ResNet<br/>projects/baselines/resnet.py"]
        CLIP["CLIP<br/>projects/baselines/clip/"]
        UNet["UNet<br/>projects/baselines/unet.py"]
        PCT["PCT<br/>projects/baselines/pointcloud/"]
        CenterNet["CenterNet<br/>projects/baselines/centernet/"]
        SAM["SAM<br/>projects/baselines/segment_anything/"]
    end
    
    subgraph "Research Projects (projects/)"
        ViViT["ViViT<br/>projects/vivit/<br/>Video classification"]
        OWLViT["OWL-ViT<br/>projects/owl_vit/<br/>Open-vocabulary detection"]
        MTV["MTV<br/>projects/mtv/<br/>Multiview video"]
        UnLoc["UnLoc<br/>projects/unloc/<br/>Video localization"]
        PolyViT["PolyViT<br/>projects/polyvit/<br/>Multi-modal co-training"]
        MatViT["MatViT<br/>projects/matvit/<br/>Nested elastic ViT"]
        UniVRD["UniVRD<br/>projects/univrd/<br/>Visual relationship detection"]
        AVATAR["AVATAR<br/>projects/avatar/<br/>Audiovisual speech recognition"]
    end
    
    subgraph "Model Lib Base Classes"
        BaseModel["BaseModel<br/>model_lib/base_models/base_model.py"]
        ClassificationModel["ClassificationModel<br/>MultiLabelClassificationModel"]
        SegmentationModel["SegmentationModel"]
        EncoderDecoderModel["EncoderDecoderModel"]
    end
    
    ViT --> ClassificationModel
    Mixer --> ClassificationModel
    ResNet --> ClassificationModel
    UNet --> SegmentationModel
    
    ViViT -.->|extends ViT| ViT
    OWLViT -.->|uses CLIP| CLIP
    
    ClassificationModel --> BaseModel
    SegmentationModel --> BaseModel
    EncoderDecoderModel --> BaseModel
    
    style BaseModel fill:#e1f5e1
    style ViT fill:#fff4e6
    style OWLViT fill:#e6f3ff
```

**Sources:** [README.md:40-101](), [scenic/projects/README.md:1-197](), [scenic/projects/baselines/README.md:1-109]()

### Baselines

Baseline models are reference implementations of established architectures, designed to be production-ready and well-tested. These live in `projects/baselines/` and include:

- **Vision Transformers**: ViT, MLP-Mixer
- **Object Detection**: DETR, Deformable DETR, CenterNet, SAM
- **CNNs**: ResNet, BiT-ResNet, Axial-ResNet
- **Multimodal**: CLIP, BERT
- **Specialized**: UNet (segmentation), PCT (point clouds), Universal Transformers, PonderNet

Baselines typically extend standard base classes and use Scenic's default training infrastructure with minimal customization. They serve as starting points for new projects.

**Sources:** [README.md:80-101](), [scenic/projects/baselines/README.md:5-22]()

### Research Projects

Research projects implement novel architectures or extend baselines with custom training procedures. Projects can range from configuration-only modifications to complete reimplementations of training loops. Notable projects include:

| Project | Base Architecture | Innovation |
|---------|------------------|------------|
| ViViT | ViT | Video temporal modeling |
| OWL-ViT | CLIP | Open-vocabulary object detection |
| MTV | Multi-encoder | Multiview video transformers |
| UnLoc | Transformer | Unified video localization |
| PolyViT | ViT | Multi-modal co-training |
| MatViT | ViT | Nested elastic inference |
| UniVRD | Vision-Language | Visual relationship detection |
| AVATAR | Encoder-Decoder | Audiovisual speech recognition |

**Sources:** [scenic/projects/README.md:6-197]()

---

## Vision Transformers

Vision Transformers (ViT) form the foundation of many Scenic models, providing a pure-attention architecture for image classification that extends naturally to other tasks and modalities.

### ViT Architecture

The ViT implementation in Scenic follows the original paper design with additional flexibility for positional embeddings and classifier heads.

```mermaid
graph LR
    Input["Input Image<br/>[B, H, W, C]"]
    Patch["Conv Embedding<br/>nn.Conv(hidden_size, patch_size)<br/>scenic/projects/baselines/vit.py:275-280"]
    Reshape["Reshape to Tokens<br/>[B, num_patches, hidden_size]"]
    CLS["Optional CLS Token<br/>vit.py:285-288"]
    PosEmb["Add Position Embeddings<br/>AddPositionEmbs or<br/>AddFixedSinCosPositionEmbedding<br/>vit.py:186-215"]
    Encoder["Transformer Encoder<br/>Encoder class<br/>vit.py:143-231"]
    Classifier["Classifier Head<br/>token/gap/gmp/map<br/>vit.py:303-314"]
    Output["Output Logits<br/>[B, num_classes]"]
    
    Input --> Patch
    Patch --> Reshape
    Reshape --> CLS
    CLS --> PosEmb
    PosEmb --> Encoder
    Encoder --> Classifier
    Classifier --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:234-330]()

#### Core Components

**Patch Embedding**: Images are divided into patches and linearly embedded via a single convolution operation:

```python
# From vit.py:275-280
x = nn.Conv(
    self.hidden_size, (fh, fw),
    strides=(fh, fw),
    padding='VALID',
    name='embedding')(x)
```

**Positional Embeddings**: Three types are supported via the `positional_embedding` configuration:
- `learned_1d`: Learned 1D positional embeddings (default, from BERT)
- `sinusoidal_1d`: Fixed sinusoidal 1D embeddings
- `sinusoidal_2d`: Fixed 2D sinusoidal embeddings (MAE-style)
- `none`: No positional embeddings

**Sources:** [scenic/projects/baselines/vit.py:35-54, 186-215]()

**Transformer Encoder**: Stacked `Encoder1DBlock` modules implementing standard transformer layers:

```mermaid
graph TB
    Input["Input Tokens<br/>[B, N, D]"]
    LN1["LayerNorm"]
    MHSA["MultiHeadDotProductAttention<br/>num_heads, attention_dropout<br/>vit.py:118-124"]
    Drop1["Dropout"]
    SD1["StochasticDepth<br/>nn_layers.StochasticDepth<br/>vit.py:126"]
    Add1["Residual Add"]
    LN2["LayerNorm"]
    MLP["MlpBlock<br/>mlp_dim, gelu activation<br/>vit.py:131-138"]
    Drop2["Dropout"]
    SD2["StochasticDepth<br/>vit.py:139"]
    Add2["Residual Add"]
    Output["Output Tokens"]
    
    Input --> LN1
    LN1 --> MHSA
    MHSA --> Drop1
    Drop1 --> SD1
    SD1 --> Add1
    Input --> Add1
    Add1 --> LN2
    LN2 --> MLP
    MLP --> Drop2
    Drop2 --> SD2
    SD2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:82-141](), [scenic/model_lib/layers/nn_layers.py:230-266]()

**Classifier Heads**: Multiple classifier strategies are supported:
- `token`: Use CLS token (index 0)
- `gap`: Global average pooling
- `gmp`: Global max pooling
- `gsp`: Global sum pooling
- `map`: Multi-head attention pooling (MAPHead)
- `none`: Return all tokens (for downstream tasks)

**Sources:** [scenic/projects/baselines/vit.py:303-314, 57-80]()

#### Model Class Structure

```mermaid
graph TB
    MultiLabel["MultiLabelClassificationModel<br/>model_lib/base_models/<br/>multilabel_classification_model.py"]
    ViTModel["ViTMultiLabelClassificationModel<br/>vit.py:332-441"]
    FlaxModule["ViT (nn.Module)<br/>vit.py:234-330"]
    
    BuildMethod["build_flax_model()<br/>Returns ViT nn.Module<br/>vit.py:335-356"]
    DefaultConfig["default_flax_model_config()<br/>Provides default hyperparams<br/>vit.py:358-372"]
    InitMethod["init_from_train_state()<br/>Position embedding interpolation<br/>vit.py:374-394"]
    LoadAugReg["load_augreg_params()<br/>Load pretrained checkpoints<br/>vit.py:396-441"]
    
    MultiLabel --> ViTModel
    ViTModel --> BuildMethod
    ViTModel --> DefaultConfig
    ViTModel --> InitMethod
    ViTModel --> LoadAugReg
    BuildMethod --> FlaxModule
```

The `ViTMultiLabelClassificationModel` extends `MultiLabelClassificationModel` and implements:
- `build_flax_model()`: Constructs the ViT Flax module with configured hyperparameters
- `default_flax_model_config()`: Provides sensible defaults for quick experimentation
- `init_from_train_state()`: Handles parameter surgery for resolution changes (position embedding interpolation)
- `load_augreg_params()`: Loads parameters from AugReg pretrained checkpoints

**Sources:** [scenic/projects/baselines/vit.py:332-441]()

#### Position Embedding Interpolation

When fine-tuning at different resolutions, position embeddings must be interpolated:

```python
# From vit.py:513-526
restored_gs = int(np.sqrt(len(restored_posemb_grid)))
gs = int(np.sqrt(ntok))
if restored_gs != gs:  # We need resolution change.
    logging.info('Grid-size from %s to %s.', restored_gs, gs)
    restored_posemb_grid = restored_posemb_grid.reshape(
        restored_gs, restored_gs, -1)
    zoom = (gs / restored_gs, gs / restored_gs, 1)
    restored_posemb_grid = scipy.ndimage.zoom(
        restored_posemb_grid, zoom, order=1)
```

This enables transferring models trained at 224px resolution to higher resolutions like 384px or 448px.

**Sources:** [scenic/projects/baselines/vit.py:462-542]()

### MLP-Mixer

MLP-Mixer replaces self-attention with two types of MLP operations: token-mixing (across patches) and channel-mixing (across features).

```mermaid
graph TB
    Input["Input Tokens<br/>[B, N, C]"]
    
    subgraph "MixerBlock (mixer.py:27-94)"
        LN1["LayerNorm"]
        Transpose1["Transpose(1,2)<br/>[B, C, N]"]
        TokenMLP["Token Mixing MLP<br/>sequence_mlp_dim<br/>mixer.py:68-73"]
        Transpose2["Transpose(1,2)<br/>[B, N, C]"]
        LayerScale1["Optional LayerScale<br/>mixer.py:75-76"]
        StochDep1["StochasticDepth<br/>mixer.py:78"]
        Add1["Residual Add<br/>mixer.py:79"]
        
        LN2["LayerNorm"]
        ChannelMLP["Channel Mixing MLP<br/>channels_mlp_dim<br/>mixer.py:83-88"]
        LayerScale2["Optional LayerScale<br/>mixer.py:89-90"]
        StochDep2["StochasticDepth<br/>mixer.py:92"]
        Add2["Residual Add<br/>mixer.py:93"]
    end
    
    Output["Output Tokens<br/>[B, N, C]"]
    
    Input --> LN1
    LN1 --> Transpose1
    Transpose1 --> TokenMLP
    TokenMLP --> Transpose2
    Transpose2 --> LayerScale1
    LayerScale1 --> StochDep1
    StochDep1 --> Add1
    Input --> Add1
    
    Add1 --> LN2
    LN2 --> ChannelMLP
    ChannelMLP --> LayerScale2
    LayerScale2 --> StochDep2
    StochDep2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Key Differences from ViT:**
- **No Self-Attention**: Token mixing via MLP on transposed tokens
- **Two MLP Stages**: Separate token-mixing and channel-mixing MLPs
- **Simpler Architecture**: No attention heads or query-key-value projections
- **Layer Scale**: Optional per-layer scaling for improved training stability

**Sources:** [scenic/projects/baselines/mixer.py:27-94, 96-155]()

The `MixerMultiLabelClassificationModel` follows the same pattern as ViT, extending `MultiLabelClassificationModel` and implementing `build_flax_model()` to construct the Mixer architecture.

**Sources:** [scenic/projects/baselines/mixer.py:157-186]()

### Model Variants and Checkpoints

Scenic provides pretrained checkpoints for various ViT and ResNet configurations:

| Model | Dataset | Pretraining | ImageNet Accuracy | Checkpoint |
|-------|---------|-------------|-------------------|------------|
| ViT-B/16 | ImageNet | - | 73.7 | gs://scenic-bucket/baselines/ViT_B_16_ImageNet1k |
| ViT-AugReg-B/16 | ImageNet | - | 79.7 | gs://scenic-bucket/baselines/ViT-AugReg_B_16_ImageNet1k |
| ViT-B/16 | - | ImageNet-21K | - | gs://scenic-bucket/baselines/ViT_B_16_ImageNet21k |
| ViT-AugReg-B/16 | - | ImageNet-21K | 84.0 | gs://vit_models/augreg/B_16-i21k-300ep... |
| ResNet50 | ImageNet | - | 76.1 | gs://scenic-bucket/baselines/ResNet50_ImageNet1k |
| BiT-ResNet50 | ImageNet | - | 77.0 | gs://scenic-bucket/baselines/BiTResNet50_ImageNet1k |

**Sources:** [scenic/projects/baselines/README.md:23-75]()

---

## Object Detection Models

Scenic implements several transformer-based object detection architectures, moving beyond traditional region proposal methods to end-to-end learnable detection.

### DETR (Detection Transformer)

DETR reformulates object detection as a direct set prediction problem, eliminating hand-crafted components like non-maximum suppression and anchor generation.

```mermaid
graph TB
    subgraph "DETR Architecture"
        Image["Input Image"]
        Backbone["CNN Backbone<br/>ResNet-50/101"]
        PosEmbed["2D Positional Encoding"]
        TEncoder["Transformer Encoder<br/>Self-attention on image features"]
        ObjQueries["Object Queries<br/>Learned embeddings (100 queries)"]
        TDecoder["Transformer Decoder<br/>Cross-attention to encoder output"]
        
        FFNClass["FFN: Classification Head<br/>num_classes + 1 (background)"]
        FFNBox["FFN: Bounding Box Head<br/>4 coordinates (center, w, h)"]
        
        HungarianMatcher["Hungarian Matcher<br/>model_lib/matchers/<br/>Bipartite matching"]
        
        Loss["Set Prediction Loss<br/>Classification + L1 + GIoU"]
    end
    
    Image --> Backbone
    Backbone --> PosEmbed
    PosEmbed --> TEncoder
    TEncoder --> TDecoder
    ObjQueries --> TDecoder
    TDecoder --> FFNClass
    TDecoder --> FFNBox
    
    FFNClass --> HungarianMatcher
    FFNBox --> HungarianMatcher
    HungarianMatcher --> Loss
```

**Key Innovations:**
- **Set Prediction**: Predicts fixed-size set of N predictions (typically 100)
- **Bipartite Matching**: Hungarian algorithm matches predictions to ground truth
- **No NMS**: Direct prediction eliminates post-processing
- **Transformer Decoder**: Object queries cross-attend to encoder features

**Sources:** [README.md:83-84](), [scenic/projects/baselines/README.md:8-9, 77-79]()

### OWL-ViT (Open-Vocabulary Detection)

OWL-ViT extends CLIP to open-vocabulary object detection, enabling detection of arbitrary object categories described in natural language.

```mermaid
graph TB
    subgraph "OWL-ViT Architecture (projects/owl_vit/)"
        Image["Input Image"]
        TextQueries["Text Queries<br/>Free-form descriptions"]
        
        ViTBackbone["Vision Transformer<br/>ViT-B/16 or ViT-L/14"]
        TextEncoder["CLIP Text Encoder<br/>Transformer-based"]
        
        ImageEmbed["Image Patch Embeddings<br/>[B, num_patches, D]"]
        TextEmbed["Text Query Embeddings<br/>[B, num_queries, D]"]
        
        ObjectHead["Object Classification Head<br/>Dot product similarity"]
        BoxHead["Box Prediction Head<br/>Per-patch box regression"]
        
        ZeroShot["Zero-Shot Detection<br/>Match text to patches"]
        OneShot["One-Shot Detection<br/>Image exemplar queries"]
    end
    
    Image --> ViTBackbone
    TextQueries --> TextEncoder
    ViTBackbone --> ImageEmbed
    TextEncoder --> TextEmbed
    
    ImageEmbed --> ObjectHead
    TextEmbed --> ObjectHead
    ImageEmbed --> BoxHead
    
    ObjectHead --> ZeroShot
    BoxHead --> ZeroShot
    ObjectHead --> OneShot
    BoxHead --> OneShot
```

**Key Features:**
- **Open-Vocabulary**: Detect objects from free-text descriptions
- **CLIP Initialization**: Uses pretrained CLIP embeddings
- **Zero-Shot + One-Shot**: Support both text and image queries
- **Vision Transformer Backbone**: Replaces CNN with ViT for better scaling

**Sources:** [README.md:59](), [scenic/projects/README.md:106-112]()

The OWL-ViT project demonstrates Scenic's "heavy customization" pattern with custom training loops supporting differential privacy and per-example gradient clipping.

**Sources:** [scenic/projects/owl_vit/]() (directory reference from README)

---

## Point Cloud Models

Scenic implements Point Cloud Transformer (PCT) for processing 3D point cloud data without voxelization.

### PCT Architecture

PCT applies transformer attention directly to 3D point coordinates for classification and segmentation tasks.

```mermaid
graph TB
    subgraph "PCT Pipeline (projects/baselines/pointcloud/)"
        PointCloud["Input Point Cloud<br/>[B, N, 3]<br/>xyz coordinates"]
        
        InputEmbed["Input Embedding<br/>MLP projection"]
        Neighbors["K-Nearest Neighbors<br/>Local structure"]
        
        SABlock1["Self-Attention Block 1<br/>Local + global attention"]
        SABlock2["Self-Attention Block 2"]
        SABlock3["Self-Attention Block 3"]
        SABlock4["Self-Attention Block 4"]
        
        Performer["Performer Attention<br/>performer.py<br/>Sub-quadratic complexity"]
        
        ClassHead["Classification Head<br/>Global pooling + MLP"]
        SegHead["Segmentation Head<br/>Per-point classification"]
    end
    
    PointCloud --> InputEmbed
    InputEmbed --> Neighbors
    Neighbors --> SABlock1
    SABlock1 --> SABlock2
    SABlock2 --> SABlock3
    SABlock3 --> SABlock4
    
    SABlock1 -.->|uses| Performer
    SABlock2 -.->|uses| Performer
    SABlock3 -.->|uses| Performer
    SABlock4 -.->|uses| Performer
    
    SABlock4 --> ClassHead
    SABlock4 --> SegHead
```

**Key Techniques:**
- **Direct Point Processing**: No voxelization or 3D convolutions
- **Neighborhood Attention**: K-NN for local structure
- **Performer Attention**: Sub-quadratic attention for efficiency on large point clouds
- **Multi-Task**: Supports classification, segmentation, and normal estimation

**Sources:** [README.md:92](), [scenic/projects/README.md:121-125](), [scenic/projects/baselines/README.md:17]()

---

## Video Models

Scenic extends image models to video through temporal modeling, with ViViT as the flagship video architecture.

### ViViT (Video Vision Transformer)

ViViT explores multiple strategies for incorporating temporal information into Vision Transformers.

```mermaid
graph TB
    subgraph "ViViT Variants (projects/vivit/)"
        Video["Input Video<br/>[B, T, H, W, C]"]
        
        Tubelet["Tubelet Embedding<br/>3D conv (t×h×w)"]
        
        Model1["Model 1: Spatio-temporal<br/>Joint space-time attention"]
        Model2["Model 2: Factorized<br/>Spatial then temporal attention"]
        Model3["Model 3: Factorized Pool<br/>Spatial ViT + temporal transformer"]
        Model4["Model 4: Late Fusion<br/>Per-frame ViT + temporal fusion"]
        
        ClassHead["Classification Head<br/>Action recognition"]
    end
    
    Video --> Tubelet
    Tubelet --> Model1
    Tubelet --> Model2
    Tubelet --> Model3
    Tubelet --> Model4
    
    Model1 --> ClassHead
    Model2 --> ClassHead
    Model3 --> ClassHead
    Model4 --> ClassHead
```

**Factorization Strategies:**
1. **Spatio-temporal**: Single transformer with joint attention over space and time
2. **Factorized Encoder**: Separate spatial and temporal attention within each block
3. **Factorized Pool**: Spatial ViT followed by temporal transformer on pooled features
4. **Late Fusion**: Independent per-frame processing with late temporal aggregation

**Temporal Augmentation**: ViViT uses video-specific augmentations that maintain temporal consistency:
- SimCLR-style augmentation applied consistently across frames
- Random erasing with temporal coherence
- Crop-resize with temporal alignment

**Sources:** [README.md:46](), [scenic/projects/README.md:41-45](), [Diagram 1]()

---

## Multimodal Models

Scenic implements CLIP and extensions for vision-language learning and zero-shot transfer.

### CLIP Architecture

CLIP learns aligned vision and language representations through contrastive learning on image-text pairs.

```mermaid
graph TB
    subgraph "CLIP (projects/baselines/clip/)"
        Image["Images<br/>[B, H, W, C]"]
        Text["Text Descriptions<br/>[B, seq_len]"]
        
        VisionEncoder["Vision Encoder<br/>ViT or ResNet"]
        TextEncoder["Text Encoder<br/>Transformer"]
        
        ImageEmbed["Image Embeddings<br/>[B, D]<br/>L2 normalized"]
        TextEmbed["Text Embeddings<br/>[B, D]<br/>L2 normalized"]
        
        Similarity["Cosine Similarity Matrix<br/>[B, B]"]
        
        ContrastiveLoss["Contrastive Loss<br/>Symmetric cross-entropy"]
        
        ZeroShot["Zero-Shot Classification<br/>Match to class descriptions"]
        Retrieval["Image-Text Retrieval<br/>Nearest neighbor search"]
    end
    
    Image --> VisionEncoder
    Text --> TextEncoder
    VisionEncoder --> ImageEmbed
    TextEncoder --> TextEmbed
    
    ImageEmbed --> Similarity
    TextEmbed --> Similarity
    Similarity --> ContrastiveLoss
    
    ImageEmbed --> ZeroShot
    TextEmbed --> ZeroShot
    ImageEmbed --> Retrieval
    TextEmbed --> Retrieval
```

**Key Components:**
- **Dual Encoders**: Separate vision and text encoders (no early fusion)
- **Contrastive Learning**: Maximize similarity for positive pairs, minimize for negatives
- **Temperature Scaling**: Learnable temperature parameter for similarity scaling
- **L2 Normalization**: Embeddings normalized to unit sphere

**Applications:**
- **Zero-Shot Classification**: Match images to class name embeddings
- **Image-Text Retrieval**: Nearest neighbor search in joint embedding space
- **Transfer Learning**: Initialize downstream models (e.g., OWL-ViT)

**Sources:** [README.md:85](), [scenic/projects/baselines/README.md:11, 86-88](), [Diagram 3]()

### CLIP-Based Extensions

Several projects build on CLIP:
- **OWL-ViT**: Open-vocabulary object detection
- **UniVRD**: Visual relationship detection using CLIP embeddings
- **UnLoc**: Video localization with CLIP initialization

**Sources:** [scenic/projects/univrd/README.md:1-19](), [scenic/projects/README.md:163-167]()

---

## Common Architectural Components

Scenic models share common building blocks implemented in `model_lib/layers/`.

### Attention Layers

Transformer architectures rely on multi-head self-attention and MLP blocks:

```mermaid
graph LR
    subgraph "Standard Transformer Block Components"
        Input["Input [B, N, D]"]
        
        LN1["LayerNorm"]
        MHSA["MultiHeadDotProductAttention<br/>nn.MultiHeadDotProductAttention"]
        Dropout1["Dropout"]
        
        Add1["Residual Add"]
        
        LN2["LayerNorm"]
        MLP["MlpBlock<br/>attention_layers.MlpBlock<br/>Dense → Activation → Dropout → Dense"]
        Dropout2["Dropout"]
        
        Add2["Residual Add"]
        Output["Output [B, N, D]"]
    end
    
    Input --> LN1
    LN1 --> MHSA
    MHSA --> Dropout1
    Dropout1 --> Add1
    Input --> Add1
    
    Add1 --> LN2
    LN2 --> MLP
    MLP --> Dropout2
    Dropout2 --> Add2
    Add1 --> Add2
    Add2 --> Output
```

**Sources:** [scenic/projects/baselines/vit.py:82-141]()

### Regularization Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **StochasticDepth** | Layer dropout (drop entire residual paths) | [nn_layers.py:230-266]() |
| **Dropout** | Standard neuron dropout | Flax `nn.Dropout` |
| **LayerScale** | Per-layer learnable scaling (for MLP-Mixer) | [nn_layers.py:206-228]() |
| **SqueezeAndExcite** | Channel-wise feature recalibration | [nn_layers.py:152-185]() |

**Stochastic Depth**: Increasingly popular for training deep transformers, randomly dropping entire layers during training:

```python
# From nn_layers.py:247-265
@nn.compact
def __call__(self, x: jnp.ndarray, deterministic: Optional[bool] = None):
    broadcast_dims = range(1, x.ndim)
    return nn.Dropout(rate=self.rate, broadcast_dims=broadcast_dims)(x, deterministic)
```

The rate typically increases linearly with layer depth in ViT and Mixer implementations.

**Sources:** [scenic/model_lib/layers/nn_layers.py:230-266](), [scenic/projects/baselines/vit.py:154-156, 225-226]()

### Residual Connections

Scenic implements multiple residual connection types beyond simple addition:

```mermaid
graph TB
    subgraph "Residual Types (nn_layers.py:29-150)"
        Add["add: x + y<br/>Standard residual"]
        Highway["highway: gate·y + (1-gate)·x<br/>Learned gating"]
        ReZero["rezero: x + α·y<br/>Learnable scalar α"]
        SigTanh["sigtanh: x + σ(W_g·y)·tanh(U_g·y)<br/>Gated with tanh"]
        Gated["gated: (1-z)·x + z·h<br/>GRU-style gating"]
    end
```

Most models use standard `add` residuals, but these variants can improve training stability for very deep networks.

**Sources:** [scenic/model_lib/layers/nn_layers.py:29-150]()

---

## Model Implementation Patterns

### Extending Base Classes

All Scenic models follow a consistent pattern:

```mermaid
graph TB
    ConfigDict["ml_collections.ConfigDict<br/>Hyperparameters"]
    MetaData["Dataset Metadata<br/>num_classes, etc."]
    
    BaseModelClass["Task-Specific Base Class<br/>e.g., MultiLabelClassificationModel"]
    
    CustomModel["Custom Model Class<br/>e.g., ViTMultiLabelClassificationModel"]
    
    BuildMethod["build_flax_model()<br/>Constructs nn.Module"]
    LossMethod["loss_function()<br/>From base class"]
    MetricsMethod["get_metrics_fn()<br/>From base class"]
    
    FlaxModule["Flax nn.Module<br/>e.g., ViT class"]
    
    ConfigDict --> CustomModel
    MetaData --> CustomModel
    BaseModelClass --> CustomModel
    
    CustomModel --> BuildMethod
    CustomModel --> LossMethod
    CustomModel --> MetricsMethod
    
    BuildMethod --> FlaxModule
```

**Required Methods:**
- `build_flax_model()`: Returns a Flax `nn.Module` implementing the architecture
- `default_flax_model_config()`: (Optional) Provides default hyperparameters

**Inherited Methods from Base Classes:**
- `loss_function()`: Task-specific loss (e.g., cross-entropy for classification)
- `get_metrics_fn()`: Task-specific metrics (e.g., accuracy, precision)

**Sources:** [scenic/model_lib/README.md:1-62](), [scenic/projects/baselines/vit.py:332-441]()

### Parameter Initialization

Models support multiple initialization strategies:

1. **Random Initialization**: Default JAX/Flax initialization
2. **Pretrained Checkpoints**: Load from Scenic checkpoints
3. **AugReg Checkpoints**: Load ViT AugReg pretrained models
4. **Cross-Framework**: Initialize from TensorFlow, PyTorch, or other frameworks

Example loading AugReg parameters:

```python
# From vit.py:396-414
def load_augreg_params(self, train_state, params_path, model_cfg):
    """Loads parameters from an AugReg checkpoint."""
    restored_model_cfg = _get_augreg_cfg(params_path)
    # Validate configurations match
    assert tuple(restored_model_cfg.patches.size) == tuple(model_cfg.patches.size)
    
    # Load and unflatten parameters
    flattened = np.load(gfile.GFile(params_path, 'rb'))
    restored_params = flax.traverse_util.unflatten_dict(
        {tuple(k.split('/')): v for k, v in flattened.items()})
    restored_params['output_projection'] = restored_params.pop('head')
    
    # Merge with current parameters (handles classifier head, pos embeddings)
    params = flax.core.unfreeze(train_state.params)
    _merge_params(params, restored_params, model_cfg, restored_model_cfg)
    return train_state.replace(params=flax.core.freeze(params))
```

**Sources:** [scenic/projects/baselines/vit.py:396-441, 462-542]()

### Transfer Learning Surgery

When fine-tuning at different resolutions, position embeddings must be interpolated:

```mermaid
graph TB
    PretrainedPosEmb["Pretrained Pos Embeddings<br/>[1, 196, 768]<br/>14×14 grid at 224px"]
    
    ExtractGrid["Extract Spatial Grid<br/>Remove CLS token if present"]
    Reshape["Reshape to 2D<br/>[14, 14, 768]"]
    Interpolate["Scipy Zoom Interpolation<br/>Bilinear upsampling"]
    ReshapeBack["Reshape to 1D<br/>[1, 784, 768]"]
    AddCLS["Concatenate CLS Token<br/>If target uses CLS"]
    
    FinetuneModel["Fine-tune Model<br/>28×28 grid at 448px"]
    
    PretrainedPosEmb --> ExtractGrid
    ExtractGrid --> Reshape
    Reshape --> Interpolate
    Interpolate --> ReshapeBack
    ReshapeBack --> AddCLS
    AddCLS --> FinetuneModel
```

This enables smooth transfer across resolutions without retraining from scratch.

**Sources:** [scenic/projects/baselines/vit.py:483-542]()

---

## Model Testing

Scenic includes comprehensive tests for model architectures:

```mermaid
graph LR
    subgraph "Test Coverage"
        ForwardPass["Forward Pass Test<br/>test_vit.py:41-94<br/>test_mixer.py:59-99"]
        ShapeCheck["Output Shape Validation"]
        TrainMode["Training Mode (dropout)"]
        EvalMode["Evaluation Mode"]
        PosEmbedVariants["Position Embedding Variants<br/>learned_1d, sinusoidal_1d/2d, none"]
    end
    
    ForwardPass --> ShapeCheck
    ForwardPass --> TrainMode
    ForwardPass --> EvalMode
    ForwardPass --> PosEmbedVariants
```

Tests verify:
- Correct output shapes
- Training vs. evaluation mode differences
- Different positional embedding configurations
- Parameter count and memory usage

**Sources:** [scenic/projects/baselines/tests/test_vit.py:1-98](), [scenic/projects/baselines/tests/test_mixer.py:1-103](), [scenic/model_lib/layers/tests/test_nn_layers.py:1-103]()

---

## Summary

Scenic's model architecture system provides:

1. **Two-Tier Organization**: Well-tested baselines for standard architectures, flexible project structure for research
2. **Common Base Classes**: Task-specific abstractions (classification, segmentation, detection) with shared losses and metrics
3. **Modular Components**: Reusable layers (attention, MLP, regularization) across models
4. **Transfer Learning Support**: Position embedding interpolation, checkpoint format conversion, parameter surgery
5. **Production Readiness**: Pretrained checkpoints, comprehensive tests, documented best practices

This design enables rapid prototyping of new architectures while maintaining code quality and reproducibility.

**Sources:** [README.md:1-218](), [scenic/projects/README.md:199-249](), [Diagram 3 (Model System Architecture)]()

---

# Page: Vision Transformers

# Vision Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/model_lib/layers/nn_layers.py](scenic/model_lib/layers/nn_layers.py)
- [scenic/model_lib/layers/tests/test_nn_layers.py](scenic/model_lib/layers/tests/test_nn_layers.py)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/mixer.py](scenic/projects/baselines/mixer.py)
- [scenic/projects/baselines/tests/test_mixer.py](scenic/projects/baselines/tests/test_mixer.py)
- [scenic/projects/baselines/tests/test_vit.py](scenic/projects/baselines/tests/test_vit.py)
- [scenic/projects/baselines/vit.py](scenic/projects/baselines/vit.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



Vision Transformer (ViT) implementation in Scenic follows the architecture from "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale". The implementation treats images as sequences of patches and processes them through transformer encoder blocks. The primary implementation resides in `scenic/projects/baselines/vit.py` and extends `MultiLabelClassificationModel` from the model framework.

## Architecture Overview

The ViT model processes images through the following pipeline:

1. **Patch Embedding**: `nn.Conv` with kernel/stride equal to patch size ([scenic/projects/baselines/vit.py:275-282]())
2. **Position Embeddings**: Added via `AddPositionEmbs` or `Add1DPositionEmbedding` ([scenic/projects/baselines/vit.py:186-215]())
3. **Encoder**: Stack of `Encoder1DBlock` modules ([scenic/projects/baselines/vit.py:219-229]())
4. **Classification**: Token, pooling, or attention-based head ([scenic/projects/baselines/vit.py:303-314]())

### ViT Forward Pass Pipeline

```mermaid
flowchart TD
    Input["Input: (batch, height, width, channels)"] --> Conv["nn.Conv(hidden_size, patch_size)<br/>Patch Extraction"]
    Conv --> Reshape["Reshape to<br/>(batch, num_patches, hidden_size)"]
    Reshape --> ClsToken{"classifier == 'token'?"}
    ClsToken -->|Yes| AddCls["Concatenate CLS token"]
    ClsToken -->|No| Encoder
    AddCls --> Encoder
    Encoder["Encoder<br/>(num_layers x Encoder1DBlock)"] --> ClassHead["Classification Head<br/>(token/gap/gmp/gsp/map)"]
    ClassHead --> PreLogits["Pre-logits<br/>(optional representation_size)"]
    PreLogits --> Output["nn.Dense(num_classes)<br/>output_projection"]
    
    Encoder -.-> E1["Encoder1DBlock"]
    E1 -.-> LN1["LayerNorm"]
    LN1 -.-> MHDPA["MultiHeadDotProductAttention"]
    MHDPA -.-> Drop1["Dropout + StochasticDepth"]
    Drop1 -.-> Res1["+ Residual"]
    Res1 -.-> LN2["LayerNorm"]
    LN2 -.-> MLP["MlpBlock"]
    MLP -.-> Drop2["Dropout + StochasticDepth"]
    Drop2 -.-> Res2["+ Residual"]
```

Sources: 
- [scenic/projects/baselines/vit.py:270-329]()
- [scenic/projects/baselines/vit.py:82-140]()

## Core Components

### Key Classes and Their Roles

```mermaid
classDiagram
    class ViTMultiLabelClassificationModel {
        +build_flax_model() nn.Module
        +init_from_train_state() TrainState
        +load_augreg_params() TrainState
        +default_flax_model_config() ConfigDict
    }
    
    class ViT {
        +num_classes: int
        +mlp_dim: int
        +num_layers: int
        +num_heads: int
        +patches: ConfigDict
        +hidden_size: int
        +positional_embedding: str
        +__call__(x, train, debug)
    }
    
    class Encoder {
        +num_layers: int
        +mlp_dim: int
        +num_heads: int
        +positional_embedding: str
        +__call__(inputs, train)
    }
    
    class Encoder1DBlock {
        +mlp_dim: int
        +num_heads: int
        +dropout_rate: float
        +attention_dropout_rate: float
        +stochastic_depth: float
        +__call__(inputs, deterministic)
    }
    
    class AddPositionEmbs {
        +posemb_init: Initializer
        +__call__(inputs)
    }
    
    class MAPHead {
        +mlp_dim: int
        +num_heads: int
        +__call__(x)
    }
    
    MultiLabelClassificationModel <|-- ViTMultiLabelClassificationModel
    ViTMultiLabelClassificationModel --> ViT : builds
    ViT --> Encoder : contains
    Encoder --> Encoder1DBlock : stacks
    Encoder --> AddPositionEmbs : uses
    ViT --> MAPHead : optional
```

Sources:
- [scenic/projects/baselines/vit.py:332-440]()
- [scenic/projects/baselines/vit.py:234-329]()
- [scenic/projects/baselines/vit.py:143-231]()
- [scenic/projects/baselines/vit.py:82-140]()
- [scenic/projects/baselines/vit.py:35-54]()
- [scenic/projects/baselines/vit.py:57-79]()

### AddPositionEmbs

Adds learned positional embeddings to input tokens. The embeddings are initialized with `nn.initializers.normal(stddev=0.02)` following BERT.

```python
# Shape: (1, seq_len, emb_dim)
pe = self.param('pos_embedding', self.posemb_init, pos_emb_shape, inputs.dtype)
return inputs + pe
```

Sources:
- [scenic/projects/baselines/vit.py:35-54]()

### Positional Embedding Options

The `Encoder` class supports multiple positional embedding schemes via the `positional_embedding` parameter:

| Option | Implementation | Source |
|--------|----------------|--------|
| `learned_1d` | `AddPositionEmbs` with learnable parameters | [vit.py:186-190]() |
| `sinusoidal_1d` | `Add1DPositionEmbedding` with fixed sinusoids | [vit.py:191-192]() |
| `sinusoidal_2d` | `AddFixedSinCosPositionEmbedding` with 2D sinusoids | [vit.py:193-210]() |
| `none` | No positional embeddings | [vit.py:211-212]() |

For `sinusoidal_2d`, the implementation handles CLS tokens specially by applying positional embeddings only to non-CLS tokens and concatenating the CLS token back.

Sources:
- [scenic/projects/baselines/vit.py:186-215]()
- [scenic/model_lib/layers/attention_layers.py]() (Add1DPositionEmbedding, AddFixedSinCosPositionEmbedding)

### Encoder1DBlock

Single transformer encoder layer with pre-normalization and stochastic depth. The stochastic depth rate increases linearly with layer depth: `rate = (layer_idx / max(num_layers - 1, 1)) * stochastic_depth`.

```mermaid
flowchart TD
    Input["x: (batch, seq_len, channels)"] --> LN1["nn.LayerNorm"]
    LN1 --> MHDPA["nn.MultiHeadDotProductAttention<br/>num_heads, kernel_init=xavier_uniform"]
    MHDPA --> Dropout1["nn.Dropout(dropout_rate)"]
    Dropout1 --> SD1["StochasticDepth(layer_depth_rate)"]
    SD1 --> Add1["x = x + attention_output"]
    Input --> Add1
    
    Add1 --> LN2["nn.LayerNorm"]
    LN2 --> MlpBlock["MlpBlock(mlp_dim, dropout_rate)<br/>activation_fn=gelu"]
    MlpBlock --> SD2["StochasticDepth(layer_depth_rate)"]
    SD2 --> Add2["x = x + mlp_output"]
    Add1 --> Add2
    Add2 --> Output["Output"]
```

Key implementation details:
- Uses `nn.initializers.xavier_uniform()` for attention kernels
- Uses `nn.initializers.normal(stddev=1e-6)` for MLP bias
- `broadcast_dropout=False` in attention
- Stochastic depth follows timm library implementation (per-example layer dropping)

Sources:
- [scenic/projects/baselines/vit.py:82-140]()
- [scenic/model_lib/layers/nn_layers.py:230-266]() (StochasticDepth)
- [scenic/model_lib/layers/attention_layers.py]() (MlpBlock)

### Encoder

Stacks `num_layers` of `Encoder1DBlock` with positional embeddings and final layer normalization.

Implementation flow:
1. Add positional embeddings based on `positional_embedding` config
2. Apply dropout to embeddings
3. Process through `num_layers` encoder blocks
4. Apply final `nn.LayerNorm(name='encoder_norm')`

Sources:
- [scenic/projects/baselines/vit.py:143-231]()

### Classification Heads

The `classifier` parameter in `ViT.__call__` determines how to aggregate the encoder output:

| Classifier | Operation | Code Reference |
|------------|-----------|----------------|
| `token` or `0` | Extract first token (CLS) | `x = x[:, 0]` |
| `gap` | Global average pooling | `x = jnp.mean(x, axis=1)` |
| `gmp` | Global max pooling | `x = jnp.max(x, axis=1)` |
| `gsp` | Global sum pooling | `x = jnp.sum(x, axis=1)` |
| `map` | Multi-head attention pooling | `MAPHead(num_heads, mlp_dim)` |
| `none` | No aggregation (return all tokens) | Pass through |

#### MAPHead

Attention-based pooling using a learnable probe token:
1. Initialize probe with `nn.initializers.xavier_uniform()`
2. Apply `nn.MultiHeadDotProductAttention` with probe as query and encoder output as key/value
3. Apply MLP block with residual connection
4. Return aggregated representation

Sources:
- [scenic/projects/baselines/vit.py:57-79]() (MAPHead)
- [scenic/projects/baselines/vit.py:303-314]() (Classification strategies)

## ViT Model Class

The `ViT` Flax module ([scenic/projects/baselines/vit.py:234-329]()) implements the complete Vision Transformer architecture. It is instantiated via `ViTMultiLabelClassificationModel.build_flax_model()`.

### Forward Pass

```python
def __call__(self, x: jnp.ndarray, *, train: bool, debug: bool = False):
    # 1. Patch embedding
    x = nn.Conv(self.hidden_size, (fh, fw), strides=(fh, fw), name='embedding')(x)
    x = jnp.reshape(x, [n, h * w, c])
    
    # 2. Optional CLS token
    if self.classifier == 'token':
        cls = self.param('cls', nn.initializers.zeros, (1, 1, c), x.dtype)
        x = jnp.concatenate([cls, x], axis=1)
    
    # 3. Encoder
    x = Encoder(...)(x, train=train)
    
    # 4. Classification head
    # (token/gap/gmp/gsp/map/none)
    
    # 5. Optional representation layer
    if self.representation_size is not None:
        x = nn.Dense(self.representation_size, name='pre_logits')(x)
        x = nn.tanh(x)
    
    # 6. Output projection
    x = nn.Dense(self.num_classes, kernel_init=nn.initializers.zeros,
                 name='output_projection')(x)
```

Sources:
- [scenic/projects/baselines/vit.py:270-329]()

## Configuration

The `ViTMultiLabelClassificationModel` reads configuration from `config.model` and constructs the `ViT` module:

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_classes` | int | from metadata | Number of output classes |
| `mlp_dim` | int | required | Hidden dimension of MLP blocks |
| `num_layers` | int | required | Number of transformer layers |
| `num_heads` | int | required | Number of attention heads |
| `patches.size` | tuple | required | Patch size (height, width) |
| `hidden_size` | int | required | Embedding dimension |
| `positional_embedding` | str | `'learned_1d'` | Positional embedding type |
| `representation_size` | int | `None` | Pre-logits projection size |
| `dropout_rate` | float | `0.1` | Dropout rate |
| `attention_dropout_rate` | float | `0.1` | Attention dropout rate |
| `stochastic_depth` | float | `0.0` | Maximum stochastic depth rate |
| `classifier` | str | `'gap'` | Classification head type |
| `model_dtype_str` | str | `'float32'` | Computation dtype |

### Default Configuration

```python
default_config = {
    'model': {
        'num_heads': 2,
        'num_layers': 1,
        'representation_size': 16,
        'mlp_dim': 32,
        'dropout_rate': 0.,
        'attention_dropout_rate': 0.,
        'hidden_size': 16,
        'patches': {'size': (4, 4)},
        'classifier': 'gap',
        'data_dtype_str': 'float32'
    }
}
```

Sources:
- [scenic/projects/baselines/vit.py:335-356]() (build_flax_model)
- [scenic/projects/baselines/vit.py:358-372]() (default_flax_model_config)

## MLP-Mixer

MLP-Mixer ([scenic/projects/baselines/mixer.py]()) is an alternative architecture that replaces self-attention with MLP layers that mix tokens and channels separately.

### MixerBlock Structure

```mermaid
flowchart TD
    Input["x: (batch, num_tokens, channels)"] --> LN1["nn.LayerNorm"]
    LN1 --> Transpose1["Transpose: (batch, channels, num_tokens)"]
    Transpose1 --> TokenMLP["MlpBlock(sequence_mlp_dim)<br/>name='token_mixing'"]
    TokenMLP --> Transpose2["Transpose back"]
    Transpose2 --> LS1{"layer_scale?"}
    LS1 -->|Yes| Affine1["Affine(scale_init=layer_scale)"]
    LS1 -->|No| SD1
    Affine1 --> SD1["StochasticDepth"]
    SD1 --> Add1["+ Input"]
    Input --> Add1
    
    Add1 --> LN2["nn.LayerNorm"]
    LN2 --> ChanMLP["MlpBlock(channels_mlp_dim)<br/>name='channel_mixing'"]
    ChanMLP --> LS2{"layer_scale?"}
    LS2 -->|Yes| Affine2["Affine(scale_init=layer_scale)"]
    LS2 -->|No| SD2
    Affine2 --> SD2["StochasticDepth"]
    SD2 --> Add2["+ Previous Output"]
    Add1 --> Add2
    Add2 --> Output["Output"]
```

Key differences from ViT:
- No self-attention layers
- Token mixing via transposed MLP (mixing across spatial dimension)
- Channel mixing via standard MLP (mixing across feature dimension)
- Optional layer scaling for improved training stability

Sources:
- [scenic/projects/baselines/mixer.py:27-93]() (MixerBlock)
- [scenic/projects/baselines/mixer.py:96-155]() (Mixer)
- [scenic/projects/baselines/mixer.py:157-186]() (MixerMultiLabelClassificationModel)

## Transfer Learning and Initialization

### init_from_train_state

The `ViTMultiLabelClassificationModel.init_from_train_state()` method ([scenic/projects/baselines/vit.py:374-394]()) delegates to `init_vit_from_train_state()` ([scenic/projects/baselines/vit.py:544-581]()) to handle parameter transfer with resolution adaptation.

#### Position Embedding Interpolation

When transferring to different input resolutions, positional embeddings are resized using `scipy.ndimage.zoom`:

```python
# Extract grid of positional embeddings (excluding CLS token if present)
restored_gs = int(np.sqrt(len(restored_posemb_grid)))  # Original grid size
gs = int(np.sqrt(ntok))  # Target grid size

if restored_gs != gs:
    restored_posemb_grid = restored_posemb_grid.reshape(restored_gs, restored_gs, -1)
    zoom = (gs / restored_gs, gs / restored_gs, 1)
    restored_posemb_grid = scipy.ndimage.zoom(restored_posemb_grid, zoom, order=1)
```

The function in `_merge_params()` handles:
- CLS token presence/absence in source and target models
- Different `representation_size` configurations
- Output projection layer replacement (randomly initialized for new tasks)

Sources:
- [scenic/projects/baselines/vit.py:462-541]() (_merge_params)
- [scenic/projects/baselines/vit.py:544-581]() (init_vit_from_train_state)

### load_augreg_params

Loads parameters from AugReg checkpoints (from "How to train your ViT?"). These are NumPy arrays stored in NPZ format from the Vision Transformer repository.

```python
train_state = model.load_augreg_params(
    train_state,
    params_path='gs://vit_models/augreg/B_32-i21k-300ep-lr_0.001-aug_light1-wd_0.1-do_0.0-sd_0.0.npz',
    model_cfg=config.model
)
```

Implementation:
1. Parse model configuration from filename (e.g., "B_16" → ViT-B/16)
2. Load flattened NumPy parameters from NPZ file
3. Convert flat dict to nested structure via `flax.traverse_util.unflatten_dict`
4. Rename `'head'` to `'output_projection'`
5. Call `_merge_params()` to handle resolution changes

Sources:
- [scenic/projects/baselines/vit.py:396-440]() (load_augreg_params)
- [scenic/projects/baselines/vit.py:443-459]() (_get_augreg_cfg)

## Usage Example

Below is a typical usage pattern for creating and testing a Vision Transformer model:

```python
config = ml_collections.ConfigDict({
    'model': {
        'num_heads': 12,
        'num_layers': 12,
        'hidden_size': 768,
        'mlp_dim': 3072,
        'dropout_rate': 0.1,
        'attention_dropout_rate': 0.1,
        'patches': {'size': (16, 16)},
        'classifier': 'token',
    }
})

model = vit.ViTMultiLabelClassificationModel(
    config=config,
    dataset_meta_data={
        'num_classes': 1000,
        'target_is_onehot': False,
    })

# Create dummy input
dummy_input = jnp.zeros((1, 224, 224, 3), jnp.float32)

# Initialize model
rng = jax.random.PRNGKey(0)
init_model_state, params = model.flax_model.init_with_output(
    rng, dummy_input, train=False, debug=False)

# Forward pass
outputs = model.flax_model.apply(
    {'params': params, **init_model_state}, 
    dummy_input, 
    train=False)
```

Sources:
- [scenic/projects/baselines/tests/test_vit.py:31-93]()

## Conclusion

Vision Transformers in Scenic provide a flexible and modular implementation of the ViT architecture and its variants. The codebase supports various configuration options, initialization methods, and architectural variations, making it suitable for a wide range of computer vision tasks.

The core implementation is extensible, allowing for adaptations like Universal Vision Transformers (UViT), PonderViT, and integration with models like CLIP for multimodal learning. The library also includes utilities for transfer learning from pre-trained weights, enabling efficient fine-tuning for downstream tasks.

---

# Page: Object Detection Models

# Object Detection Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/owl_vit/README.md](scenic/projects/owl_vit/README.md)
- [scenic/projects/owl_vit/clip/layers.py](scenic/projects/owl_vit/clip/layers.py)
- [scenic/projects/owl_vit/data/owl_v2_speed.png](scenic/projects/owl_vit/data/owl_v2_speed.png)
- [scenic/projects/owl_vit/layers.py](scenic/projects/owl_vit/layers.py)
- [scenic/projects/owl_vit/models.py](scenic/projects/owl_vit/models.py)
- [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb](scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb)
- [scenic/projects/owl_vit/requirements.txt](scenic/projects/owl_vit/requirements.txt)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



This page documents the object detection model implementations available in Scenic. Object detection is the task of identifying and localizing objects in images by predicting bounding boxes and class labels. Scenic provides implementations of modern transformer-based detection models including:

- **DETR**: End-to-end detection using transformers with bipartite matching
- **Deformable DETR**: Improved DETR with deformable attention and multi-scale features
- **OWL-ViT**: Open-vocabulary detection using CLIP embeddings for zero-shot and few-shot detection
- **CenterNet/CenterNet2**: Keypoint-based object detection

These models eliminate the need for hand-designed components like non-maximum suppression and anchor generation.

Sources: [scenic/projects/baselines/README.md:1-108](), [scenic/projects/owl_vit/README.md:1-235]()

## Model Architecture Overview

Scenic implements several transformer-based object detection models that can be grouped into two main families:

1. **DETR Family**: End-to-end detection with bipartite matching (`DETRModel`, `DeformableDETRModel`)
2. **Open-Vocabulary Detection**: Zero-shot detection using vision-language models (`TextZeroShotDetectionModel`)

### Model Class Hierarchy

```mermaid
classDiagram
    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- ObjectDetectionModel
    EncoderDecoderModel <|-- BaseModelWithMatching
    BaseModelWithMatching <|-- ObjectDetectionWithMatchingModel
    ObjectDetectionWithMatchingModel <|-- DETRModel
    ObjectDetectionWithMatchingModel <|-- DeformableDETRModel
    ObjectDetectionModel <|-- TextZeroShotDetectionModel
    ObjectDetectionModel <|-- ObjectDetectionModelWithMasks
    
    class BaseModel {
        +build_flax_model()
        +loss_function()
        +get_metrics_fn()
    }

    class EncoderDecoderModel {
        +loss_function()
        +get_metrics_fn()
    }

    class ObjectDetectionModel {
        +loss_function()
        +get_metrics_fn()
    }

    class BaseModelWithMatching {
        +matcher()
        +compute_cost_matrix()
        +labels_losses_and_metrics()
    }

    class ObjectDetectionWithMatchingModel {
        +compute_cost_matrix()
        +boxes_losses_and_metrics()
    }

    class DETRModel {
        +build_flax_model()
    }

    class DeformableDETRModel {
        +build_flax_model()
        +compute_loss_for_layer()
    }

    class TextZeroShotDetectionModel {
        +build_flax_model()
        "Returns TextZeroShotDetectionModule"
    }

    class ObjectDetectionModelWithMasks {
        +loss_function()
        +get_metrics_fn()
    }
```

Sources: [scenic/model_lib/base_models/encoder_decoder_model.py:126-222](), [scenic/projects/baselines/detr/detr_base_model.py:133-596](), [scenic/projects/owl_vit/models.py:404-424](), [scenic/projects/owl_vit/matching_base_models.py:1-100]()

## Core Concepts

### Set-Based Prediction

Unlike traditional object detection models that use predefined anchors and non-maximum suppression, DETR and related models use a set-based approach. They output a fixed set of predictions in a single pass, with each prediction consisting of a class label and a bounding box.

### Bipartite Matching Loss

A key innovation in these models is the use of bipartite matching to match predictions to ground truth objects. This allows direct set-to-set prediction without requiring post-processing like non-maximum suppression.

```mermaid
flowchart LR
    subgraph "Model Predictions"
        P1["Pred 1: class, box"]
        P2["Pred 2: class, box"]
        P3["Pred 3: class, box"]
        PN["Pred N: class, box"]
    end

    subgraph "Ground Truth"
        G1["GT 1: class, box"]
        G2["GT 2: class, box"]
        G3["GT 3: class, box"]
    end

    CM["Cost Matrix Computation"] 
    
    P1 --> CM
    P2 --> CM
    P3 --> CM
    PN --> CM
    G1 --> CM
    G2 --> CM
    G3 --> CM
    
    CM --> HM["Hungarian Matcher"]
    HM --> M["Optimal Matching"]
    
    M --> CL["Classification Loss"]
    M --> BL["Box Regression Loss"]
    M --> GL["GIoU Loss"]
    
    CL --> TL["Total Loss"]
    BL --> TL
    GL --> TL
```

Sources: [scenic/projects/baselines/detr/detr_base_model.py:34-130](scenic/projects/baselines/detr/detr_base_model.py), [scenic/projects/baselines/deformable_detr/model.py:41-111](scenic/projects/baselines/deformable_detr/model.py)

## Base Detection Model

The foundation for object detection models in Scenic is the `BaseModelWithMatching` class, which extends `EncoderDecoderModel` to add functionality for matching predicted objects to ground truth objects. This is further extended by `ObjectDetectionWithMatchingModel` which adds box-specific losses and metrics.

### Matching

The matching process computes a cost matrix between predictions and ground truth objects, then uses a matching algorithm (such as Hungarian algorithm) to find the optimal assignment. Scenic supports several matchers:

- `hungarian_matcher`: Uses the Hungarian algorithm
- `sinkhorn_matcher`: Uses the Sinkhorn algorithm for optimal transport
- `greedy_matcher`: Uses a greedy approach
- `lazy_matcher`: A simpler matching approach
- Various TPU-specific implementations

```mermaid
flowchart TD
    subgraph "Cost Matrix Computation"
        CC["Class Cost: -P(class)*alpha*(1-P)^gamma*log(P)"]
        BC["Box Cost: L1 Loss"]
        GC["GIoU Cost: 1-GIoU"]
        
        CC --> TC["Total Cost"]
        BC --> TC
        GC --> TC
    end
    
    TC --> M{"Matcher Selection"}
    
    M -->|"config.matcher='hungarian'"| HM["Hungarian Matcher"]
    M -->|"config.matcher='sinkhorn'"| SM["Sinkhorn Matcher"]
    M -->|"config.matcher='greedy'"| GM["Greedy Matcher"]
    M -->|"config.matcher='lazy'"| LM["Lazy Matcher"]
    
    HM --> A["Assignment of\npredictions to\nground truth"]
    SM --> A
    GM --> A
    LM --> A
    
    A --> L["Loss Computation"]
```

Sources: [scenic/projects/baselines/detr/detr_base_model.py:177-220](scenic/projects/baselines/detr/detr_base_model.py)

### Loss Functions

Object detection models in Scenic use a combination of losses:

1. **Classification Loss**: Cross-entropy or focal loss for object class prediction
2. **Bounding Box Regression Loss**: L1 loss for box coordinate regression
3. **GIoU Loss**: Generalized IoU loss for better box overlap

These losses are weighted by configurable coefficients and combined to form the total loss.

## OWL-ViT: Open-Vocabulary Object Detection

OWL-ViT (Open-World Localization with Vision Transformers) is an open-vocabulary object detector that can detect objects based on free-text queries or image examples. It extends CLIP with detection capabilities, achieving 44.6% zero-shot LVIS APr with a ViT-L/14 backbone.

### Architecture

OWL-ViT consists of three main components:

1. **CLIP Backbone** (`ClipImageTextEmbedder`): Embeds images and text into a shared space
2. **Detection Heads**: Predict bounding boxes, classes, and optionally objectness/masks
3. **Bipartite Matching**: Matches predictions to ground truth during training

```mermaid
flowchart TB
    subgraph "Input Processing"
        IMG["Image\n[B, H, W, 3]"]
        TXT["Text Queries\n[B, Q, L]\ntokenized"]
    end
    
    subgraph "ClipImageTextEmbedder\n(backbone/clip)"
        IMG --> VE["CLIP Visual Encoder\nVisionTransformer or ModifiedResNet"]
        TXT --> TE["CLIP Text Encoder\nTextEncoder"]
        
        VE --> VF["Image Features\n[B, P, D]\nP=patches, D=embed_dim"]
        TE --> TF["Text Features\n[B, Q, D]"]
    end
    
    subgraph "Detection Heads"
        VF --> CP["ClassPredictor\nclass_head"]
        VF --> BP["PredictorMLP\nobj_box_head"]
        VF --> OP["PredictorMLP\nobjectness_head\n(optional)"]
        
        TF --> CP
        
        CP --> CL["Class Logits\n[B, P, Q]"]
        BP --> BX["Pred Boxes\n[B, P, 4]\ncxcywh normalized"]
        OP --> OBJ["Objectness\n[B, P]"]
    end
    
    subgraph "Optional Mask Head"
        VF --> MH["BoxMaskHead\nobj_mask_head"]
        BX --> MH
        MH --> MSK["Pred Masks\n[B, P, M, M]"]
    end
    
    CL --> OUT["Outputs"]
    BX --> OUT
    OBJ --> OUT
    MSK --> OUT
```

**Key Classes:**
- `TextZeroShotDetectionModule` [scenic/projects/owl_vit/models.py:88-402](): Main Flax module
- `ClipImageTextEmbedder` [scenic/projects/owl_vit/layers.py:276-371](): CLIP-based embedder
- `ClassPredictor` [scenic/projects/owl_vit/layers.py:189-251](): Open-vocabulary classification head
- `PredictorMLP` [scenic/projects/owl_vit/layers.py:155-186](): MLP for box/objectness prediction
- `BoxMaskHead` [scenic/projects/owl_vit/layers.py:373-500](): Optional segmentation mask head

Sources: [scenic/projects/owl_vit/models.py:88-402](), [scenic/projects/owl_vit/layers.py:155-500](), [scenic/projects/owl_vit/README.md:1-235]()

### OWL-ViT Versions

OWL-ViT has two versions with different training recipes:

| Feature | OWL-ViT v1 | OWL-ViT v2 |
|---------|-----------|-----------|
| Training | Detection datasets only | Self-training on web image-text data |
| Objectness Head | No | Yes (query-agnostic objectness score) |
| Performance | 34.6 LVIS AP (L/14) | 48.8 LVIS AP (L/14 ST+FT) |
| Config | `clip_b32.py`, `clip_b16.py`, `clip_l14.py` | `owl_v2_clip_b16.py`, `owl_v2_clip_l14.py` |

The v2 objectness head predicts the likelihood that a box contains any object (as opposed to background), allowing for ranking predictions independently of text queries.

Sources: [scenic/projects/owl_vit/README.md:54-65](), [scenic/projects/owl_vit/configs/]()

### Text-Conditioned vs Image-Conditioned Detection

OWL-ViT supports two inference modes:

1. **Text-Conditioned (Open-Vocabulary)**:
   - Input: Image + text queries (e.g., "face", "rocket", "nasa badge")
   - Queries are tokenized using `module.tokenize()` and embedded by the text encoder
   - Matches image regions to text embeddings

2. **Image-Conditioned (One-Shot)**:
   - Input: Image + example image crops
   - Example crops are embedded by the image encoder
   - Matches image regions to example embeddings

Both modes use the same `ClassPredictor` head, which computes similarity between image patch embeddings and query embeddings.

Sources: [scenic/projects/owl_vit/README.md:119-127](), [scenic/projects/owl_vit/models.py:210-251]()

### Key Methods in TextZeroShotDetectionModule

| Method | Purpose | Returns |
|--------|---------|---------|
| `image_embedder(images, train)` | Embeds images into 2D feature maps | `[B, H, W, D]` feature map |
| `text_embedder(text_queries, train)` | Embeds tokenized text queries | `[B, Q, D]` text features |
| `class_predictor(image_features, query_embeddings, query_mask)` | Computes class logits | Dict with `pred_logits`, `class_embeddings` |
| `box_predictor(image_features, feature_map, keep_image_tokens)` | Predicts bounding boxes | Dict with `pred_boxes` |
| `objectness_predictor(image_features, train)` | Predicts objectness scores (v2 only) | Dict with `objectness_logits` |
| `mask_predictor(image, image_tokens, boxes, true_boxes)` | Predicts segmentation masks (optional) | Dict with `pred_masks` |
| `load_variables(checkpoint_path)` | Loads pretrained checkpoint | Variables dict |

Sources: [scenic/projects/owl_vit/models.py:146-375]()

## DETR Model

DETR (DEtection TRansformer) is the foundational transformer-based object detection model in Scenic. It consists of a CNN backbone, a transformer encoder-decoder, and prediction heads for class and box regression.

### DETR Architecture

```mermaid
flowchart TD
    I["Input Image\n[B, H, W, 3]"] --> BB["CNN Backbone\nResNet50/101"]
    BB --> FM["Feature Map\n[B, H/32, W/32, 2048]"]
    
    FM --> PROJ["1x1 Conv\nProjection to D=256"]
    PROJ --> PE["2D Positional\nEncoding Added"]
    
    PE --> TE["Transformer Encoder\n6 layers, 8 heads"]
    TE --> ENC_OUT["Encoded Features\n[B, HW, D]"]
    
    subgraph "Object Queries"
        OQ["Learnable Embeddings\nN=100 queries\n[N, D]"]
    end
    
    ENC_OUT --> TD["Transformer Decoder\n6 layers, 8 heads"]
    OQ --> TD
    
    TD --> DEC_OUT["Decoder Output\n[B, N, D]"]
    
    DEC_OUT --> CH["FFN Classification Head\nclass_embed"]
    DEC_OUT --> BH["MLP Box Head\nbbox_embed"]
    
    CH --> CL["Class Logits\n[B, N, num_classes+1]"]
    BH --> BL["Box Coordinates\n[B, N, 4]\ncxcywh normalized"]
    
    CL --> OUT["Outputs"]
    BL --> OUT
```

**Key Classes:**
- `DETRModel` [scenic/projects/baselines/detr/detr_base_model.py:502-596](): Main model class
- `DETR` [scenic/projects/baselines/detr/model.py:1-200](): Flax module implementation
- `Transformer` [scenic/projects/baselines/detr/model.py:1-200](): Encoder-decoder transformer

Sources: [scenic/projects/baselines/detr/configs/detr_config.py:27-134](), [scenic/projects/baselines/detr/model.py:1-200](), [scenic/projects/baselines/detr/detr_base_model.py:502-596]()

### Configuration

DETR can be configured with various settings. Key configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_queries` | Number of object queries | 100 |
| `hidden_dim` | Transformer hidden dimension | 256 |
| `transformer_num_heads` | Number of attention heads | 8 |
| `transformer_num_encoder_layers` | Number of encoder layers | 6 |
| `transformer_num_decoder_layers` | Number of decoder layers | 6 |
| `backbone_num_layers` | Number of layers in the backbone | 50 |
| `matcher` | Matching algorithm | 'hungarian_cover_tpu' |
| `bbox_loss_coef` | Weight for bbox L1 loss | 5.0 |
| `giou_loss_coef` | Weight for GIoU loss | 2.0 |
| `class_loss_coef` | Weight for classification loss | 1.0 |

Sources: [scenic/projects/baselines/detr/configs/detr_config.py:27-134](scenic/projects/baselines/detr/configs/detr_config.py), [scenic/projects/baselines/detr/configs/detr_sinkhorn_config.py:27-136](scenic/projects/baselines/detr/configs/detr_sinkhorn_config.py)

## Deformable DETR

Deformable DETR extends DETR with deformable attention, which improves training efficiency and performance. It uses multi-scale features and focuses attention on a small set of key sampling points around a reference point.

```mermaid
flowchart TD
    I["Input Image"] --> BB["CNN Backbone\n(e.g., ResNet50)"]
    
    BB --> F1["Feature Map 1\n(e.g., 1/8 scale)"]
    BB --> F2["Feature Map 2\n(e.g., 1/16 scale)"]
    BB --> F3["Feature Map 3\n(e.g., 1/32 scale)"]
    
    subgraph "Feature Pyramid"
        F1 --> P1["Projection 1"]
        F2 --> P2["Projection 2"]
        F3 --> P3["Projection 3"]
        P3 --> P4["Extra Feature 4\n(via strided conv)"]
    end
    
    P1 --> DA["Deformable Attention\nTransformer Encoder"]
    P2 --> DA
    P3 --> DA
    P4 --> DA
    
    DA --> DTD["Deformable Transformer Decoder"]
    
    subgraph "Reference Points"
        RP["Initial Reference Points\n(e.g., 300 points)"]
    end
    
    RP --> DTD
    
    DTD --> CH["Classification Head"]
    DTD --> BH["Box Refinement Head"]
    
    CH --> CL["Class Logits"]
    BH --> BL["Box Coordinates"]
    
    CL --> O["Outputs"]
    BL --> O
```

Sources: [scenic/projects/baselines/deformable_detr/model.py:297-454](scenic/projects/baselines/deformable_detr/model.py)

### Key Differences from DETR

1. **Multi-scale Features**: Utilizes multiple feature levels from the backbone for better detection of objects at different scales
2. **Deformable Attention**: Focuses attention on a small set of key sampling points instead of all points
3. **Reference Points**: Uses explicit reference points that are refined through decoder layers
4. **Faster Convergence**: Typically converges in 10-20× fewer training iterations than DETR

## Additional Object Detection Models

### CenterNet

CenterNet is a keypoint-based object detector that models objects as the center point of their bounding boxes. The Scenic implementation includes CenterNet and CenterNet2 variants.

### SAM (Segment Anything Model)

While primarily a segmentation model, SAM can be used for object detection as well. It takes an image and a prompt (such as points or boxes) as input and produces segmentation masks, which can be converted to bounding boxes.

```mermaid
flowchart TD
    I["Input Image"] --> IE["Image Encoder\n(ViT)"]
    
    subgraph "Prompt Encoder"
        SP["Sparse Prompts\n(points, boxes)"]
        DP["Dense Prompts\n(masks)"]
        
        SP --> SPE["Sparse Prompt Encoder"]
        DP --> DPE["Dense Prompt Encoder"]
    end
    
    IE --> MD["Mask Decoder"]
    SPE --> MD
    DPE --> MD
    
    MD --> M["Masks"]
    MD --> S["IoU Scores"]
    
    M --> B["Boxes\n(derived from masks)"]
```

Sources: [scenic/projects/baselines/segment_anything/modeling/sam.py:49-387](scenic/projects/baselines/segment_anything/modeling/sam.py)

## Training and Inference Patterns

### DETR/Deformable DETR Training

DETR models use the standard Scenic training pattern with bipartite matching:

1. **Configuration**: Define model parameters in config file
2. **Model Instantiation**: Use `DETRModel` or `DeformableDETRModel`
3. **Training**: Use `detr_trainer` [scenic/projects/baselines/detr/trainer.py:1-500]()
4. **Evaluation**: Compute AP metrics using COCO API

Example configuration structure:

```python
config = ml_collections.ConfigDict()
config.model_name = 'detr'  # or 'deformable_detr'
config.matcher = 'hungarian_cover_tpu'  # or 'sinkhorn'
config.hidden_dim = 256
config.num_queries = 100
config.bbox_loss_coef = 5.0
config.giou_loss_coef = 2.0
config.class_loss_coef = 1.0
```

Sources: [scenic/projects/baselines/detr/configs/detr_config.py:27-134]()

### OWL-ViT Training and Fine-tuning

OWL-ViT supports two training modes:

1. **Detection Training** [scenic/projects/owl_vit/main.py:1-300](): Train from CLIP-initialized backbone
2. **Fine-tuning** [scenic/projects/owl_vit/configs/clip_b32_finetune.py:1-200](): Fine-tune on target dataset

**Training Command:**
```bash
python -m scenic.projects.owl_vit.main \
  --config=scenic/projects/owl_vit/configs/clip_b32.py \
  --workdir=/tmp/training
```

**Evaluation Command:**
```bash
python -m scenic.projects.owl_vit.evaluator \
  --config=scenic/projects/owl_vit/configs/clip_b32.py \
  --checkpoint_path=gs://scenic-bucket/owl_vit/checkpoints/... \
  --annotations_path=/path/to/lvis_v1_val.json
```

Sources: [scenic/projects/owl_vit/README.md:145-196]()

### Inference Example

**OWL-ViT Inference:**
```python
# Load model and variables
module = TextZeroShotDetectionModule(
    body_configs=config.model.body,
    objectness_head_configs=config.model.objectness_head,
    normalize=config.model.normalize,
    box_bias=config.model.box_bias)

variables = module.load_variables(checkpoint_path)

# Prepare inputs
image = preprocess_image(raw_image)  # [1, H, W, 3]
text_queries = ['cat', 'dog', 'person']
tokenized = np.array([module.tokenize(q) for q in text_queries])

# Run inference
predictions = jax.jit(module.apply, static_argnames=('train',))(
    variables, image, tokenized, train=False)

# predictions contains:
# - pred_logits: [1, num_patches, num_queries]
# - pred_boxes: [1, num_patches, 4]
# - objectness_logits: [1, num_patches] (v2 only)
```

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb:1-400]()

## Conclusion

Scenic provides a comprehensive set of object detection models centered around the DETR family. These models leverage transformers and bipartite matching to perform direct set prediction, eliminating the need for hand-designed components like non-maximum suppression and anchor generation. The modular design allows for consistent interfaces across models while enabling specialized implementations for different use cases.

Sources: [scenic/projects/baselines/README.md:1-108](scenic/projects/baselines/README.md)

---

# Page: Point Cloud Models

# Point Cloud Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/projects/performer/performer.py](scenic/projects/performer/performer.py)
- [scenic/projects/performer/subquadratic_attention.py](scenic/projects/performer/subquadratic_attention.py)
- [scenic/projects/performer/subquadratic_attention_test.py](scenic/projects/performer/subquadratic_attention_test.py)
- [scenic/projects/performer/utils.py](scenic/projects/performer/utils.py)
- [scenic/projects/pointcloud/models.py](scenic/projects/pointcloud/models.py)
- [scenic/projects/pointcloud/models_test.py](scenic/projects/pointcloud/models_test.py)
- [scenic/projects/pointcloud/segmentation_model.py](scenic/projects/pointcloud/segmentation_model.py)
- [scenic/projects/tasseo/vit.py](scenic/projects/tasseo/vit.py)

</details>



## Purpose

This document covers the Point Cloud Transformer (PCT) architecture implemented in Scenic for processing 3D point cloud data. The PCT architecture supports both classification and segmentation tasks on unordered sets of 3D points using transformer-based attention mechanisms with sub-quadratic complexity via Performer attention.

For general model architecture patterns in Scenic, see [Model Framework](#2.3). For video-based transformers that extend spatial transformers to temporal modeling, see [Video Models](#4.4).

## Architecture Overview

The point cloud models in Scenic implement a transformer-based architecture designed to process unordered 3D point cloud data. The key innovation is integration with Performer attention mechanisms that reduce computational complexity from O(N²) to O(N) for point cloud sequences, enabling efficient processing of large point clouds.

```mermaid
graph TB
    subgraph "Task-Specific Models"
        ClassModel["PointCloudTransformerClassificationModel<br/>(extends MultiLabelClassificationModel)"]
        SegModel["PointCloudTransformerSegmentationModel<br/>(extends SegmentationModel)"]
    end
    
    subgraph "Architecture Modules"
        Classifier["PointCloudTransformerClassifier<br/>scenic/projects/pointcloud/models.py"]
        Segmentation["PointCloudTransformerSegmentation<br/>scenic/projects/pointcloud/segmentation_model.py"]
        Encoder["PointCloudTransformerEncoder<br/>scenic/projects/pointcloud/models.py"]
        SelfAttn["SelfAttentionLayer<br/>scenic/projects/pointcloud/models.py"]
    end
    
    subgraph "Attention Backend"
        PerformerLib["scenic/projects/performer/performer.py"]
        SubQuadAttn["scenic/projects/performer/subquadratic_attention.py"]
        RegularAttn["Regular O(N²) Attention"]
    end
    
    ClassModel -->|"build_flax_model"| Classifier
    SegModel -->|"build_flax_model"| Segmentation
    
    Classifier --> Encoder
    Segmentation --> Encoder
    
    Encoder --> SelfAttn
    
    SelfAttn -->|"attention_fn_configs['attention_kind']='performer'"| PerformerLib
    SelfAttn -->|"attention_fn_configs['attention_kind']='regular'"| RegularAttn
    
    PerformerLib --> SubQuadAttn
    
    style Encoder fill:#f9f9f9
    style SelfAttn fill:#f9f9f9
```

Sources: [scenic/projects/pointcloud/models.py:1-367](), [scenic/projects/pointcloud/segmentation_model.py:1-240]()

## Point Cloud Transformer Encoder

The `PointCloudTransformerEncoder` is the core architectural component that processes point cloud data through multiple self-attention layers with residual connections.

### Encoder Architecture

```mermaid
graph LR
    Input["Input Point Cloud<br/>[B, N, 3]"]
    PreConv["Pre-convolution Layers<br/>num_pre_conv_layers × Conv1D"]
    AttnStack["Self-Attention Stack<br/>num_attention_layers layers"]
    Concat["Concatenate Outputs<br/>from all attention layers"]
    FinalConv["Final Convolution<br/>to encoder_feature_dim"]
    Output["Encoded Features<br/>[B, N, encoder_feature_dim]"]
    
    Input --> PreConv
    PreConv --> AttnStack
    AttnStack --> Concat
    Concat --> FinalConv
    FinalConv --> Output
```

The encoder processes input through the following stages defined in [scenic/projects/pointcloud/models.py:239-288]():

| Stage | Component | Purpose |
|-------|-----------|---------|
| Pre-processing | `num_pre_conv_layers` Conv1D layers | Initial feature extraction from 3D coordinates |
| Self-attention | `SelfAttentionLayer` × `num_attention_layers` | Capture global point relationships |
| Aggregation | Concatenate all attention outputs | Multi-scale feature fusion |
| Projection | Final Conv1D to `encoder_feature_dim` | Dimensionality adjustment |

Key configuration parameters:

- `in_dim`: Input dimensionality (typically 3 for xyz coordinates)
- `feature_dim`: Dimension of features in attention layers
- `encoder_feature_dim`: Output feature dimension (default 1024)
- `num_attention_layers`: Number of self-attention layers (default 4)
- `num_pre_conv_layers`: Number of pre-processing convolutions (default 2)
- `attention_fn_configs`: Configuration for attention mechanism type

Sources: [scenic/projects/pointcloud/models.py:223-288]()

## Self-Attention Layer

The `SelfAttentionLayer` module implements the attention mechanism with support for both regular and Performer-based attention variants.

### Attention Flow

```mermaid
graph TB
    Input["inputs: [B, N, feature_dim]<br/>coords: [B, N, 3]"]
    
    QKVGen{{"attention_fn_configs<br/>neighbor_attn?"}}
    
    CoordBased["Q=coords, K=coords<br/>V=inputs"]
    ConvBased["Q=Conv(inputs)<br/>K=Conv(inputs)<br/>V=Conv(inputs)"]
    
    AttentionType{{"attention_fn_configs<br/>attention_kind?"}}
    
    RegularPath["Regular Attention<br/>QK^T softmax"]
    PerformerPath["Performer Attention<br/>favor_attention or<br/>masked variants"]
    
    Output["Conv + LayerNorm<br/>+ ReLU + Residual"]
    
    Input --> QKVGen
    QKVGen -->|"neighbor_attn=True"| CoordBased
    QKVGen -->|"neighbor_attn=False"| ConvBased
    
    CoordBased --> AttentionType
    ConvBased --> AttentionType
    
    AttentionType -->|"'regular'"| RegularPath
    AttentionType -->|"'performer'"| PerformerPath
    
    RegularPath --> Output
    PerformerPath --> Output
```

### Regular Attention Implementation

For regular attention [scenic/projects/pointcloud/models.py:115-128]():

1. Compute attention scores: `attention = einsum('...MC,...NC->...MN', input_q, input_k)`
2. Apply optional mask to attention scores
3. Softmax normalization: `attention = softmax(attention, axis=-1)`
4. Apply to values: `output = einsum('...MN,...NC->...NC', attention, input_v)`

### Performer Attention Variants

The model supports multiple Performer attention masking types via `attention_fn_configs['performer']['masking_type']`:

| Masking Type | Description | Function |
|--------------|-------------|----------|
| `'nomask'` | Standard unmasked Performer | `performer.regular_performer_dot_product_attention` |
| `'fftmasked'` | FFT-based Toeplitz masking | `performer.masked_performer_dot_product_attention` |
| `'sharpmasked'` | Sharp masking with Fourier params | `performer.sharp_masked_performer_dot_product_attention` |
| `'pseudolocal'` | Pseudo-local attention with spatial bias | `performer.pseudolocal_subquadratic_attention` |
| `'pseudolocal_learnable'` | Learnable anisotropic matrix | `performer.pseudolocal_subquadratic_attention` with learnable params |

Sources: [scenic/projects/pointcloud/models.py:66-220]()

## Performer Attention Integration

The Performer library provides sub-quadratic attention mechanisms that linearize the attention operation through random feature approximations.

### Kernel Transformation Pipeline

```mermaid
graph LR
    Q["Query<br/>[B, L, H, D]"]
    K["Key<br/>[B, L, H, D]"]
    V["Value<br/>[B, L, H, D]"]
    
    Proj["Projection Matrix<br/>GaussianOrthogonalRandomMatrix<br/>[M, D]"]
    
    Transform["Kernel Transformation<br/>exp_softmax_kernel_transformation<br/>or generic_kernel_transformation"]
    
    QPrime["query_prime<br/>[B, L, H, M]"]
    KPrime["key_prime<br/>[B, L, H, M]"]
    
    Numerator["noncausal_numerator<br/>einsum('...lhm,...hmd->...lhd')"]
    Denominator["noncausal_denominator<br/>einsum('...lhm,...hm->...lh')"]
    
    Result["Attention Output<br/>[B, L, H, D]"]
    
    Q --> Transform
    K --> Transform
    Proj -.->|"if use_random_projections"| Transform
    
    Transform --> QPrime
    Transform --> KPrime
    
    QPrime --> Numerator
    KPrime --> Numerator
    V --> Numerator
    
    QPrime --> Denominator
    KPrime --> Denominator
    
    Numerator --> Result
    Denominator --> Result
```

### Kernel Transformation Options

The kernel transformation is configured via `attention_fn_configs['performer']['kernel_transformation']`:

**Softmax Kernel** (`'softmax'`): Approximates standard softmax attention using exponential random features [scenic/projects/performer/performer.py:246-305]():

```
data_dash = einsum('...lhd,md->...lhm', data_normalizer * data, projection_matrix)
kernel_features = ratio * exp(data_dash - diag_data) + numerical_stabilizer
```

**ReLU Kernel** (`'relu'`): Uses ReLU activation for positive features [scenic/projects/performer/performer.py:203-243]():

```
data_dash = ratio * einsum('...lhd,md->...lhm', data, projection_matrix)
kernel_features = relu(data_dash) + numerical_stabilizer
```

**Linear Gaussian Kernel** (`'linear_gaussian'`): Positive random features from [scenic/projects/performer/subquadratic_attention.py:60-93]():

```
h(X) = exp(-0.5 * temp * ||X||²)
activation = h(X) * exp(temp * (P - max(P)))
```

Sources: [scenic/projects/performer/performer.py:684-830](), [scenic/projects/performer/subquadratic_attention.py:27-133]()

## Classification Model

The `PointCloudTransformerClassificationModel` extends `MultiLabelClassificationModel` to provide shape classification on point clouds.

### Classification Architecture

```mermaid
graph TB
    Input["Point Cloud Input<br/>[B, N, 3]"]
    Encoder["PointCloudTransformerEncoder<br/>Extract point features<br/>[B, N, encoder_feature_dim]"]
    Pool["Max Pooling<br/>max(axis=1)<br/>[B, encoder_feature_dim]"]
    
    FC1["Dense(4 × feature_dim)<br/>+ LayerNorm<br/>+ LeakyReLU<br/>+ Dropout"]
    FC2["Dense(2 × feature_dim)<br/>+ LayerNorm<br/>+ LeakyReLU<br/>+ Dropout"]
    Head["Classification Head<br/>Dense(num_classes)"]
    
    Logits["Logits<br/>[B, num_classes]"]
    
    Input --> Encoder
    Encoder --> Pool
    Pool --> FC1
    FC1 --> FC2
    FC2 --> Head
    Head --> Logits
```

The classifier implements a standard point cloud classification pipeline [scenic/projects/pointcloud/models.py:291-334]():

1. **Encoder**: Process points through `PointCloudTransformerEncoder`
2. **Global Pooling**: Max pooling across all points to create global shape descriptor
3. **MLP Classifier**: Two fully-connected layers with LayerNorm, LeakyReLU (slope=0.2), and Dropout
4. **Classification Head**: Final linear layer outputting class logits

Configuration parameters:
- `num_classes`: Number of shape categories (default 40 for ModelNet40)
- `dropout_rate`: Dropout probability (default 0.5)
- `feature_dim`: Base feature dimension

Sources: [scenic/projects/pointcloud/models.py:291-366]()

## Segmentation Model

The `PointCloudTransformerSegmentationModel` extends `SegmentationModel` for part segmentation, predicting a class label for each point.

### Segmentation Architecture

```mermaid
graph TB
    Input["Point Cloud Input<br/>[B, N, 3]"]
    ClsLabel["Optional Category Label<br/>[B, C]"]
    
    Encoder["PointCloudTransformerEncoder<br/>[B, N, encoder_feature_dim]"]
    
    MaxPool["Max Pooling<br/>max(axis=1, keepdims=True)<br/>repeat N times"]
    MeanPool["Mean Pooling<br/>mean(axis=1, keepdims=True)<br/>repeat N times"]
    
    Concat["Concatenate<br/>pointwise + max + mean<br/>[B, N, 3×encoder_feature_dim]"]
    
    ClsProc["Process Category Label<br/>Conv + BatchNorm + LeakyReLU<br/>repeat N times"]
    
    ConcatAll["Concatenate with Class Features<br/>[B, N, 3×encoder_feature_dim + feature_dim/2]"]
    
    MLP1["Conv(4 × feature_dim)<br/>+ BatchNorm<br/>+ LeakyReLU<br/>+ Dropout"]
    MLP2["Conv(2 × feature_dim)<br/>+ BatchNorm<br/>+ LeakyReLU"]
    
    SegHead["Segmentation Head<br/>Dense(num_classes)"]
    
    Output["Per-point Logits<br/>[B, N, num_classes]"]
    
    Input --> Encoder
    Encoder --> MaxPool
    Encoder --> MeanPool
    
    MaxPool --> Concat
    MeanPool --> Concat
    Encoder --> Concat
    
    ClsLabel -.->|"if provided"| ClsProc
    ClsProc -.-> ConcatAll
    Concat --> ConcatAll
    
    ConcatAll --> MLP1
    MLP1 --> MLP2
    MLP2 --> SegHead
    SegHead --> Output
```

The segmentation model [scenic/projects/pointcloud/segmentation_model.py:113-192]() implements:

1. **Point-wise Features**: Encode each point through transformer layers
2. **Global Context**: Compute max and mean pooling over all points, then broadcast back to per-point features
3. **Category Conditioning** (optional): If `cls_label` provided, process category one-hot and concatenate
4. **MLP Decoder**: Two convolutional layers with BatchNorm and LeakyReLU
5. **Segmentation Head**: Dense layer outputs per-point class logits

### Segmentation Metrics

The segmentation model uses specialized metrics [scenic/projects/pointcloud/segmentation_model.py:56-110]():

| Metric | Computation | Normalizer |
|--------|-------------|------------|
| `accuracy` | `weighted_correctly_classified` | `point_count` |
| `loss` | `weighted_softmax_cross_entropy` | 1.0 (already normalized) |

The `point_count` function accounts for padding in the input by summing non-zero weights.

Sources: [scenic/projects/pointcloud/segmentation_model.py:1-240]()

## Configuration Reference

### Attention Configuration Structure

The `attention_fn_configs` dictionary controls the attention mechanism behavior:

```python
attention_fn_configs = {
    'attention_kind': 'performer',  # or 'regular'
    'neighbor_attn': False,  # Use coordinate-based Q/K
    'performer': {
        'masking_type': 'nomask',  # or 'fftmasked', 'sharpmasked', 'pseudolocal', 'pseudolocal_learnable'
        'kernel_transformation': 'softmax',  # or 'relu', 'linear_gaussian', 'quartet'
        'use_random_projections': True,
        'num_features': 64,  # Number of random features M
        'seed': 41,
        'rpe_method': None,  # or 'sinespe' for relative positional encoding
        'num_realizations': 10,  # For RPE
        'num_sines': 1,  # For RPE
        'favor_type': 'favorplus',  # FAVOR+ variant
        'sigma': 0.1,  # For pseudolocal masking
        'rf_type': 'regular',  # Random feature type for pseudolocal
    }
}
```

### Model Configuration Examples

**Classification Model**:
```python
config = ml_collections.ConfigDict({
    'in_dim': 3,
    'feature_dim': 128,
    'kernel_size': 1,
    'num_classes': 40,
    'dropout_rate': 0.5,
    'attention_type': 'standard',
    'attention_fn_configs': attention_fn_configs,
    'use_attention_masking': False,
    'attention_masking_configs': {
        'use_knn_mask': False,
        'nearest_neighbour_count': 256,
        'mask_function': 'linear'
    }
})
```

**Segmentation Model**:
```python
config = ml_collections.ConfigDict({
    'in_dim': 3,
    'feature_dim': 128,
    'kernel_size': 1,
    'sequence_length': 2048,  # Number of points
    'num_classes': 50,  # Part categories
    'dropout_rate': 0.5,
    # ... same attention configs as classification
})
```

Sources: [scenic/projects/pointcloud/models.py:359-366](), [scenic/projects/pointcloud/segmentation_model.py:232-239](), [scenic/projects/pointcloud/models_test.py:45-211]()

## Implementation Details

### Coordinate Processing

The model can operate in two modes for query/key generation:

1. **Feature-based** (default, `neighbor_attn=False`): Standard learned projections via Conv1D layers
2. **Coordinate-based** (`neighbor_attn=True`): Use 3D coordinates directly as queries and keys, with features as values

This is configured at [scenic/projects/pointcloud/models.py:98-113]().

### Pairwise Distance Computation

For k-NN masking (if enabled), pairwise distances are computed efficiently:

```python
def _pairwise_distances(coordinates):
    xx = sum(coordinates**2, axis=-1)
    xy = einsum('...xy,...zy->...xz', coordinates, coordinates)
    sq_distances = expand_dims(xx, 1) + expand_dims(xx, 1) - 2 * xy
    return sq_distances
```

Sources: [scenic/projects/pointcloud/models.py:31-38]()

### Performer Random Features

The Performer attention uses structured random matrices for better approximation quality:

**GaussianOrthogonalRandomMatrix**: Constructs block-orthogonal random matrices by:
1. Generating full-rank blocks via QR decomposition
2. Scaling rows appropriately 
3. Stacking blocks to reach desired dimensions

This provides lower variance estimates compared to unstructured Gaussian matrices, as described in [scenic/projects/performer/performer.py:75-121]().

Sources: [scenic/projects/performer/performer.py:64-122](), [scenic/projects/performer/utils.py:24-62]()

---

# Page: Video Models

# Video Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/dataset_lib/video_ops.py](scenic/dataset_lib/video_ops.py)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/bert/README.md](scenic/projects/baselines/bert/README.md)
- [scenic/projects/baselines/bert/requirements.txt](scenic/projects/baselines/bert/requirements.txt)
- [scenic/projects/baselines/clip/requirements.txt](scenic/projects/baselines/clip/requirements.txt)
- [scenic/projects/baselines/detr/README.md](scenic/projects/baselines/detr/README.md)
- [scenic/projects/baselines/detr/requirements.txt](scenic/projects/baselines/detr/requirements.txt)
- [scenic/projects/baselines/detr/tests/test_transforms.py](scenic/projects/baselines/detr/tests/test_transforms.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)
- [scenic/projects/vivit/README.md](scenic/projects/vivit/README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers video-specific models implemented in Scenic, with a focus on architectures that extend image-based Vision Transformers for temporal modeling. The primary model discussed is ViViT (Video Vision Transformer), along with video-specific data loading, augmentation strategies, and training procedures. For information about the underlying Vision Transformer architecture, see [Vision Transformers](#4.1). For details on the video augmentation pipeline, see [Video Augmentation](#3.2).

## Overview

Scenic provides infrastructure for video understanding tasks through models that process temporal sequences of frames. Video models in Scenic share the following characteristics:

- **Temporal modeling**: Extend image architectures with temporal attention or factorized encoders
- **Efficient processing**: Handle the increased computational cost of video (spatial × temporal dimensions)
- **Transfer learning**: Initialize from pretrained image models
- **Temporally consistent augmentation**: Apply preprocessing that maintains temporal coherence across frames

The following table summarizes video-related projects in Scenic:

| Project | Description | Key Feature |
|---------|-------------|-------------|
| ViViT | Pure-transformer video classification | Factorised spatial-temporal attention |
| MTV | Multiview Transformers for video | Multiple encoder views with lateral connections |
| ObjectViViT | Action recognition with object detection | Integrates external object detectors |
| PolyViT | Multi-modal co-training | Single backbone for images, videos, audio |
| Vid2Seq | Dense video captioning | Single-stage captioning model |

Sources: [README.md:44-78](), [scenic/projects/README.md:41-167]()

## ViViT: Video Vision Transformer

### Architecture Overview

ViViT extends the Vision Transformer (ViT) architecture to handle video by treating video clips as sequences of frames. The key architectural innovation is the **Factorised Encoder**, which separates spatial and temporal modeling into two stages.

```mermaid
graph TB
    Input["Video Input<br/>[T×H×W×3]"]
    
    subgraph "Spatial Processing"
        Patch["Patch Embedding<br/>Per-frame tokenization"]
        SpatialAttn["Spatial Transformer<br/>Process each frame independently"]
    end
    
    subgraph "Temporal Processing"
        TemporalPool["Temporal Pooling<br/>Extract per-frame tokens"]
        TemporalAttn["Temporal Transformer<br/>Model temporal relationships"]
    end
    
    ClassHead["Classification Head"]
    Output["Class Predictions"]
    
    Input --> Patch
    Patch --> SpatialAttn
    SpatialAttn --> TemporalPool
    TemporalPool --> TemporalAttn
    TemporalAttn --> ClassHead
    ClassHead --> Output
    
    Note1["T = number of frames<br/>H×W = spatial resolution"]
    
    style SpatialAttn fill:#f9f9f9
    style TemporalAttn fill:#f9f9f9
```

**ViViT Architecture: Factorised Encoder**

The Factorised Encoder architecture provides computational efficiency by:

1. **Spatial Transformer**: Processes each frame independently using standard ViT spatial attention, producing per-frame representations
2. **Temporal Transformer**: Models temporal relationships across frames using a smaller transformer that operates on temporally pooled tokens

This design reduces computational complexity from O(T²H²W²) for joint spatial-temporal attention to O(THW)² + O(T²), making it tractable for high-resolution videos.

Sources: [scenic/projects/vivit/README.md:1-73](), [README.md:46]()

### Model Variants and Configurations

ViViT supports multiple configurations through its config files:

| Variant | Spatial Resolution | Temporal Sampling | Key Configuration |
|---------|-------------------|-------------------|-------------------|
| ViViT-B/16x2 | 224×224 | 32 frames, stride 2 | Base model, 16×16 patches |
| ViViT-L/16x2 | 224×224 | 32 frames, stride 2 | Large model, 16×16 patches |
| ViViT-B/16x2 FE | 224×224 | 32 frames, stride 2 | Factorised Encoder variant |

The notation "16x2" indicates 16×16 spatial patches with temporal tubelet size of 2 frames.

Sources: [scenic/projects/vivit/README.md:34-53]()

## Video Data Loading

### Integration with DMVR

Scenic uses DeepMind Video Reader (DMVR) for efficient video data loading. DMVR provides a preprocessing pipeline builder that can be customized with video-specific operations.

```mermaid
graph LR
    subgraph "DMVR Pipeline"
        RawVideo["Raw Video<br/>TFRecord"]
        Decode["dmvr.builders<br/>Decode frames"]
        Sample["Temporal Sampling<br/>sample_sequence()"]
        Resize["resize_smallest"]
        Crop["random_crop"]
        Flip["random_flip"]
        Normalize["normalize"]
    end
    
    subgraph "Scenic Extensions"
        SimCLR["simclr_crop_resize()"]
        Augment["additional_augmentations()"]
        Erase["random_erasing()"]
    end
    
    Dataset["Dataset Iterator"]
    
    RawVideo --> Decode
    Decode --> Sample
    Sample --> Resize
    Resize --> Crop
    Crop --> Flip
    Flip --> SimCLR
    SimCLR --> Augment
    Augment --> Erase
    Erase --> Normalize
    Normalize --> Dataset
    
    style SimCLR fill:#f9f9f9
    style Augment fill:#f9f9f9
    style Erase fill:#f9f9f9
```

**Video Data Pipeline with DMVR and Scenic Extensions**

The `additional_augmentations()` function in [scenic/dataset_lib/video_ops.py:480-600]() modifies the DMVR preprocessing builder to add Scenic-specific augmentations:

- Replaces standard resize+crop with `crop_resize()` for SimCLR-style augmentation
- Adds temporally consistent color augmentation via `simclr_style_augmentation()`
- Adds `random_erasing()` for improved regularization
- Integrates RandAugment via `distort_image_with_randaugment()`

Sources: [scenic/dataset_lib/video_ops.py:480-600](), [setup.py:63-69]()

### Temporal Sampling Strategies

Video models must sample frames from longer videos. Scenic provides several sampling strategies:

```mermaid
graph TB
    subgraph "Standard Sampling"
        UniformSample["Uniform Sampling<br/>sample_sequence()<br/>Fixed stride across video"]
    end
    
    subgraph "Center-Biased Sampling"
        CenterSample["random_sample_sequence_with_centre()<br/>Ensures middle frame is included"]
        OffsetCalc["offset in [middle - num_steps*stride, middle]"]
    end
    
    subgraph "Evaluation"
        ThreeCrop["three_spatial_crops()<br/>Left/Center/Right or Top/Center/Bottom"]
        MultiView["Multi-view evaluation<br/>4 temporal × 3 spatial views"]
    end
    
    Video["Input Video<br/>Variable length"]
    Frames["Sampled Frames<br/>[T, H, W, 3]"]
    
    Video --> UniformSample
    Video --> CenterSample
    UniformSample --> Frames
    CenterSample --> Frames
    
    Frames --> ThreeCrop
    ThreeCrop --> MultiView
    
    style CenterSample fill:#f9f9f9
    style ThreeCrop fill:#f9f9f9
```

**Temporal Sampling Strategies**

The `random_sample_sequence_with_centre()` function [scenic/dataset_lib/video_ops.py:603-653]() implements center-biased sampling, which is useful for datasets where the action of interest occurs near the middle of the clip. This ensures the sampled segment contains the middle element of the sequence.

Sources: [scenic/dataset_lib/video_ops.py:603-653](), [scenic/dataset_lib/video_ops.py:420-453]()

## Video-Specific Augmentation

### Temporally Consistent Augmentations

A critical challenge in video augmentation is maintaining **temporal consistency** – ensuring that augmentations applied to different frames in the same clip are coherent. Scenic addresses this by reshaping videos before applying augmentations.

```mermaid
graph TB
    Input["Video Frames<br/>[T, H, W, 3]"]
    
    subgraph "SimCLR-Style Augmentation"
        Reshape1["Reshape to [T*H, W, 3]<br/>Concatenate frames vertically"]
        ColorJitter["Apply color_jitter()<br/>Single random operation"]
        GrayScale["Apply to_grayscale()<br/>Single random decision"]
        Reshape2["Split back to [T, H, W, 3]"]
    end
    
    subgraph "Additional Operations"
        Blur["batch_random_blur()<br/>Same blur for all frames"]
        Solar["random_solarization()<br/>Threshold inversion"]
        Reverse["random_time_reverse()<br/>Temporal flip"]
    end
    
    Output["Augmented Video<br/>[T, H, W, 3]"]
    
    Input --> Reshape1
    Reshape1 --> ColorJitter
    ColorJitter --> GrayScale
    GrayScale --> Reshape2
    Reshape2 --> Blur
    Blur --> Solar
    Solar --> Reverse
    Reverse --> Output
    
    style Reshape1 fill:#f9f9f9
    style Blur fill:#f9f9f9
```

**Temporally Consistent Augmentation Pipeline**

The implementation in `simclr_aug_fn()` [scenic/dataset_lib/video_ops.py:307-341]() concatenates all frames vertically into a "big image" before applying color operations. This ensures that:

- Color jittering uses the same parameters for all frames
- Grayscale conversion applies to all frames or none
- Temporal consistency is maintained throughout the clip

### Random Erasing for Video

The `RandomErasing` class [scenic/dataset_lib/video_ops.py:90-207]() implements video-specific random erasing (cutout) that applies the same rectangular mask position across all frames:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `probability` | 0.25 | Probability of applying erasing |
| `min_area` | 0.02 | Minimum erased area (fraction of image) |
| `max_area` | 0.33 | Maximum erased area (fraction of image) |
| `min_aspect` | 0.3 | Minimum aspect ratio of erased rectangle |
| `min_count` | 1 | Minimum number of erased rectangles |
| `max_count` | 1 | Maximum number of erased rectangles |

The function `_fill_rectangle_video()` [scenic/dataset_lib/video_ops.py:51-87]() fills the erased region with random noise, maintaining the temporal dimension while applying the same spatial mask.

Sources: [scenic/dataset_lib/video_ops.py:90-237]()

### Crop and Resize with Area Range

The `crop_resize()` function [scenic/dataset_lib/video_ops.py:240-304]() performs area-based random cropping followed by resizing, similar to SimCLR's augmentation strategy:

```python
# Key parameters from scenic/dataset_lib/video_ops.py:240-304
# area_range: (0.3, 1.0) - preserve 30-100% of original area
# aspect_ratio: (0.5, 2.0) - aspect ratio range for crops
# Uses tf.image.sample_distorted_bounding_box for sampling
```

This function:
1. Samples a random bounding box using `tf.image.sample_distorted_bounding_box()`
2. Preserves the specified proportion of the original frame area
3. Maintains the temporal dimension unchanged
4. Resizes the cropped region to the target output size

Sources: [scenic/dataset_lib/video_ops.py:240-304]()

### RandAugment for Video

Video-specific RandAugment [scenic/dataset_lib/video_ops.py:758-844]() modifies the standard RandAugment to maintain temporal consistency:

```mermaid
graph TB
    Input["Video [T, H, W, 3]"]
    Reshape["Reshape to [T*H, W, 3]"]
    
    subgraph "RandAugment Operations"
        Select["Random operation selection"]
        Ops["Available ops:<br/>AutoContrast, Equalize,<br/>Posterize, Solarize,<br/>Color, Contrast, Brightness,<br/>Sharpness, Cutout"]
        Apply["Apply operation<br/>to big image"]
    end
    
    Loop["Repeat num_layers times"]
    ReshapeBack["Reshape to [T, H, W, 3]"]
    Output["Augmented Video"]
    
    Input --> Reshape
    Reshape --> Select
    Select --> Ops
    Ops --> Apply
    Apply --> Loop
    Loop --> Select
    Loop --> ReshapeBack
    ReshapeBack --> Output
    
    Note1["Operations like Rotate, Shear,<br/>Translate are excluded<br/>to avoid spatial distortion"]
    
    style Apply fill:#f9f9f9
```

**RandAugment for Video with Temporal Consistency**

The implementation excludes operations that depend on spatial extent (rotate, shear, translate) to prevent artifacts when operating on the concatenated frames. The `cutout()` function [scenic/dataset_lib/video_ops.py:656-712]() is modified to apply the same cutout mask position across all frames.

Sources: [scenic/dataset_lib/video_ops.py:758-844](), [scenic/dataset_lib/video_ops.py:656-712]()

## Evaluation Strategies

### Multi-View Evaluation

Video models in Scenic follow the standard protocol of multi-view evaluation, as described in [scenic/projects/vivit/README.md:43-44]():

```mermaid
graph LR
    subgraph "Temporal Views"
        T1["Sample 1<br/>Offset 1"]
        T2["Sample 2<br/>Offset 2"]
        T3["Sample 3<br/>Offset 3"]
        T4["Sample 4<br/>Offset 4"]
    end
    
    subgraph "Spatial Views"
        S1["Left/Top Crop"]
        S2["Center Crop"]
        S3["Right/Bottom Crop"]
    end
    
    Video["Input Video"]
    Predictions["12 Predictions<br/>(4×3 views)"]
    Final["Average Prediction"]
    
    Video --> T1
    Video --> T2
    Video --> T3
    Video --> T4
    
    T1 --> S1
    T1 --> S2
    T1 --> S3
    T2 --> S1
    T2 --> S2
    T2 --> S3
    T3 --> S1
    T3 --> S2
    T3 --> S3
    T4 --> S1
    T4 --> S2
    T4 --> S3
    
    S1 --> Predictions
    S2 --> Predictions
    S3 --> Predictions
    Predictions --> Final
```

**Multi-View Evaluation Protocol (4×3 views)**

The `three_spatial_crops()` function [scenic/dataset_lib/video_ops.py:455-477]() implements spatial cropping:

- If width > height: takes left, center, and right crops
- If height > width: takes top, center, and bottom crops

Combined with temporal sampling, this produces 12 views (4 temporal × 3 spatial) that are averaged for final predictions.

Sources: [scenic/dataset_lib/video_ops.py:455-477](), [scenic/projects/vivit/README.md:43-44]()

### Deterministic Cropping

The `deterministic_crop()` function [scenic/dataset_lib/video_ops.py:420-452]() provides deterministic spatial cropping based on a `spatial_idx` parameter (0, 1, or 2), enabling reproducible evaluation:

| `spatial_idx` | Height > Width | Width > Height |
|---------------|----------------|----------------|
| 0 | Top crop | Left crop |
| 1 | Center crop | Center crop |
| 2 | Bottom crop | Right crop |

Sources: [scenic/dataset_lib/video_ops.py:420-452]()

## Training Video Models

### Initialization from Pretrained Image Models

Video models in Scenic typically initialize from pretrained image models (e.g., ViT pretrained on ImageNet). The initialization process involves:

1. **Spatial encoder initialization**: Load pretrained ViT weights for the spatial transformer
2. **Positional embedding adaptation**: Interpolate or replicate embeddings for different resolutions
3. **Temporal encoder initialization**: Initialize temporal transformer randomly or from scratch

From [scenic/projects/vivit/README.md:17-19]():

```
To train a model, please download a pretrained ViT image model trained using
Scenic or the original implementation.
```

This transfer learning approach significantly reduces training time and improves final accuracy, as the spatial encoder already has strong visual feature extractors.

Sources: [scenic/projects/vivit/README.md:9-31]()

### Training Configuration Example

A typical ViViT training configuration includes:

| Setting | Value | Purpose |
|---------|-------|---------|
| Input frames | 32 | Number of frames per clip |
| Spatial resolution | 224×224 | Frame size |
| Patch size | 16×16 | Spatial tokenization |
| Temporal stride | 2 | Temporal sampling |
| Batch size | Device-dependent | Per-device examples |

Training command from [scenic/projects/vivit/README.md:27-31]():

```bash
python -m scenic.projects.vivit.main \
  --config=scenic/projects/vivit/configs/kinetics400/vivit_base_factorised_encoder.py \
  --workdir=vivit_base_factorised_encoder/
```

Sources: [scenic/projects/vivit/README.md:15-31]()

## Code Organization

### Key Files and Functions

The following table maps video model functionality to specific code locations:

| Functionality | File Path | Key Symbols |
|---------------|-----------|-------------|
| Video augmentation ops | `scenic/dataset_lib/video_ops.py` | `simclr_style_augmentation()`, `random_erasing()`, `crop_resize()` |
| DMVR integration | `scenic/dataset_lib/video_ops.py` | `additional_augmentations()` |
| Temporal sampling | `scenic/dataset_lib/video_ops.py` | `random_sample_sequence_with_centre()` |
| RandAugment for video | `scenic/dataset_lib/video_ops.py` | `distort_image_with_randaugment()` |
| Evaluation crops | `scenic/dataset_lib/video_ops.py` | `three_spatial_crops()`, `deterministic_crop()` |
| ViViT configs | `scenic/projects/vivit/configs/` | Config files for different datasets |
| ViViT main entry | `scenic/projects/vivit/main.py` | Training entry point |

### DMVR Dependency

The setup file [setup.py:63-69]() lists DMVR as a required dependency for projects:

```python
install_requires_projects = [
    "dmvr @ git+https://github.com/google-deepmind/dmvr.git",
    ...
]
```

DMVR (DeepMind Video Reader) provides the low-level video decoding and basic preprocessing pipeline. Scenic extends this with video-specific augmentations through the `additional_augmentations()` function.

Sources: [setup.py:63-69](), [scenic/dataset_lib/video_ops.py:30-32]()

## Other Video Projects

Beyond ViViT, Scenic hosts several other video-related projects:

### MTV: Multiview Transformers

MTV [scenic/projects/README.md:98-104]() uses separate encoders for different views of the input video with lateral connections and a global encoder for fusion. This architecture enables efficient processing of multiple video views.

### ObjectViViT

ObjectViViT [scenic/projects/README.md:145-149]() integrates object detection results from external detectors to improve action recognition, demonstrating how video models can benefit from structured spatial information.

### PolyViT

PolyViT [scenic/projects/README.md:127-133]() co-trains a single transformer backbone on multiple modalities including video, demonstrating parameter-efficient multi-modal learning.

### Vid2Seq

Vid2Seq [scenic/projects/README.md:139-143]() is a single-stage dense video captioning model that combines video understanding with language generation.

Sources: [scenic/projects/README.md:41-197]()

## Model Zoo

Scenic provides pretrained ViViT checkpoints for various datasets:

| Model | Dataset | Top-1 Accuracy | Views | Checkpoint Link |
|-------|---------|----------------|-------|-----------------|
| ViViT-B/16x2 | Kinetics 400 | 79.9% | 4×3 | [Link](https://storage.googleapis.com/scenic-bucket/vivit/kinetics_400/vivit_base_16x2_unfactorized/checkpoint) |
| ViViT-B/16x2 FE | Kinetics 400 | 78.4% | 4×3 | [Link](https://storage.googleapis.com/scenic-bucket/vivit/kinetics_400/vivit_base_16x2_fe/checkpoint) |
| ViViT-L/16x2 FE | Kinetics 400 | 80.3% | 4×3 | [Link](https://storage.googleapis.com/scenic-bucket/vivit/kinetics_400/vivit_large_16x2_fe/checkpoint) |
| ViViT-L/16x2 FE | Kinetics 600 | 81.6% | 4×3 | [Link](https://storage.googleapis.com/scenic-bucket/vivit/kinetics_600/vivit_large_16x2_fe/checkpoint) |
| ViViT-L/16x2 FE | Epic Kitchens | 43.6% | 4×1 | [Link](https://storage.googleapis.com/scenic-bucket/vivit/epic_kitchens/vivit_large_16x2_fe/checkpoint) |

Checkpoints are provided both as Scenic checkpoints (compatible with Flax) and as TensorFlow SavedModels for inference.

Sources: [scenic/projects/vivit/README.md:34-53]()

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/owl_vit/README.md](scenic/projects/owl_vit/README.md)
- [scenic/projects/owl_vit/clip/layers.py](scenic/projects/owl_vit/clip/layers.py)
- [scenic/projects/owl_vit/data/owl_v2_speed.png](scenic/projects/owl_vit/data/owl_v2_speed.png)
- [scenic/projects/owl_vit/layers.py](scenic/projects/owl_vit/layers.py)
- [scenic/projects/owl_vit/models.py](scenic/projects/owl_vit/models.py)
- [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb](scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb)
- [scenic/projects/owl_vit/requirements.txt](scenic/projects/owl_vit/requirements.txt)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)

</details>



## Purpose and Scope

This page documents Scenic's multimodal model architectures that combine vision and language modalities. The primary focus is on **CLIP** (Contrastive Language-Image Pre-training) and **OWL-ViT** (Open-World Localization with Vision Transformers), which enable tasks like zero-shot classification, open-vocabulary object detection, and cross-modal retrieval through learned joint embeddings of images and text.

For single-modality vision models like standard ViT, see [Vision Transformers](#4.1). For object detection without text conditioning, see [Object Detection Models](#4.2). For other multimodal approaches like video-language models, see [Video Models](#4.4).

---

## CLIP: Dual Encoder Architecture

CLIP learns transferable visual representations by training dual encoders (image and text) with a contrastive objective. The model maps images and text into a shared embedding space where semantically similar pairs have high cosine similarity.

### Architecture Overview

```mermaid
graph TB
    subgraph "CLIP Dual Encoder"
        Image["Image Input<br/>[B, H, W, 3]"]
        Text["Text Input<br/>[B, L] tokenized"]
        
        VisualEncoder["VisionTransformer<br/>or ModifiedResNet<br/>scenic/projects/owl_vit/clip/layers.py"]
        TextEncoder["TextEncoder<br/>Transformer with<br/>causal masking"]
        
        ImageEmbed["Image Embeddings<br/>[B, embed_dim]"]
        TextEmbed["Text Embeddings<br/>[B, embed_dim]"]
        
        Normalize["L2 Normalize<br/>both embeddings"]
        
        Similarity["Cosine Similarity<br/>logits = img @ txt.T * scale"]
        
        Image --> VisualEncoder
        Text --> TextEncoder
        
        VisualEncoder --> ImageEmbed
        TextEncoder --> TextEmbed
        
        ImageEmbed --> Normalize
        TextEmbed --> Normalize
        
        Normalize --> Similarity
    end
    
    subgraph "Vision Encoder Options"
        VisionTransformerPath["VisionTransformer<br/>patch_size, features,<br/>num_layers, num_heads"]
        ModifiedResNetPath["ModifiedResNet<br/>features, num_layers,<br/>attention pooling"]
    end
    
    VisualEncoder -.->|ViT variant| VisionTransformerPath
    VisualEncoder -.->|ResNet variant| ModifiedResNetPath
```

**Sources:** [scenic/projects/owl_vit/clip/layers.py:453-519](), [scenic/projects/owl_vit/clip/model.py](), [scenic/projects/baselines/README.md:86]()

### CLIP Module Implementation

The `CLIP` class in [scenic/projects/owl_vit/clip/layers.py:453-519]() implements the dual encoder:

| Component | Type | Description |
|-----------|------|-------------|
| `visual` | `VisionTransformer` or `ModifiedResNet` | Image encoder producing embeddings |
| `text` | `TextEncoder` | Text encoder with causal attention |
| `logit_scale` | Learnable parameter | Temperature scaling for similarity |
| `encode_image()` | Method | Maps images to `[B, embed_dim]` |
| `encode_text()` | Method | Maps tokenized text to `[B, embed_dim]` |

The vision encoder can be either:
- **VisionTransformer** [scenic/projects/owl_vit/clip/layers.py:321-408](): Standard ViT with configurable patch size (16 or 32), producing token embeddings
- **ModifiedResNet** [scenic/projects/owl_vit/clip/layers.py:157-232](): Modified ResNet with attention pooling instead of standard average pooling

The text encoder [scenic/projects/owl_vit/clip/layers.py:411-450]() uses a Transformer with causal masking to process tokenized text sequences, extracting the embedding at the final token position.

**Sources:** [scenic/projects/owl_vit/clip/layers.py:321-519]()

---

## Image-Text Embedding Layer

The `ClipImageTextEmbedder` provides a unified interface for embedding images and text using CLIP within the Scenic framework.

```mermaid
graph TB
    subgraph "ClipImageTextEmbedder"
        Config["embed_configs<br/>ConfigDict with<br/>variant, merge_class_token"]
        
        ImgInput["images: Optional[jnp.ndarray]<br/>[B, H, W, 3]<br/>range (0.0, 1.0)"]
        TxtInput["texts: Optional[jnp.ndarray]<br/>[..., L] tokenized"]
        
        Normalize["normalize_image()<br/>shift to CLIP range"]
        
        CLIPModel["CLIP model<br/>variant from config<br/>e.g., 'B/32', 'B/16', 'L/14'"]
        
        DropClass["Drop or merge<br/>class token<br/>options: 'drop', 'mul-ln'"]
        
        ImgEmbed["Image embeddings<br/>[B, P, embed_dim]<br/>P = num_patches"]
        TxtEmbed["Text embeddings<br/>[..., embed_dim]"]
        
        ImgInput --> Normalize
        Normalize --> CLIPModel
        TxtInput --> CLIPModel
        
        CLIPModel --> DropClass
        CLIPModel --> TxtEmbed
        
        DropClass --> ImgEmbed
        
        Config -.->|configures| CLIPModel
    end
```

**Sources:** [scenic/projects/owl_vit/layers.py:276-331]()

### Key Features

The `ClipImageTextEmbedder` [scenic/projects/owl_vit/layers.py:276-371]() handles several important preprocessing steps:

1. **Image Normalization**: Converts input images from `[0, 1]` range to CLIP's expected input range via `clip_model.normalize_image()`
2. **Class Token Handling**: Processes the class token from ViT output with two strategies:
   - `drop`: Removes class token, returns only patch embeddings `[:, 1:, :]`
   - `mul-ln`: Broadcasts class token to all patches, multiplies elementwise, applies LayerNorm
3. **Text Reshaping**: Flattens multi-dimensional text inputs for processing, then reshapes back to original structure
4. **Config-driven Loading**: Supports loading pretrained CLIP checkpoints via `load_backbone()` [scenic/projects/owl_vit/layers.py:333-370]()

**Sources:** [scenic/projects/owl_vit/layers.py:276-371]()

---

## OWL-ViT: Open-Vocabulary Object Detection

OWL-ViT extends CLIP for open-vocabulary object detection by using text embeddings as class prototypes and predicting boxes at each image location. It supports both text-conditioned (zero-shot) and image-conditioned (one-shot) detection.

### TextZeroShotDetectionModule Architecture

```mermaid
graph TB
    subgraph "TextZeroShotDetectionModule"
        InputImg["Input Image<br/>[B, H, W, 3]"]
        InputText["Text Queries<br/>[B, Q, L] tokenized"]
        
        Embedder["ClipImageTextEmbedder<br/>backbone"]
        
        ImgFeats["Image Features<br/>[B, P, D]<br/>P = H*W patches"]
        TxtEmbs["Query Embeddings<br/>[B, Q, D]"]
        QueryMask["Query Mask<br/>[B, Q]<br/>padding indicators"]
        
        FeatureMap["Feature Map<br/>[B, H', W', D]<br/>2D spatial arrangement"]
        
        ClassHead["ClassPredictor<br/>class_head<br/>dense + logit shift/scale"]
        BoxHead["PredictorMLP<br/>obj_box_head<br/>3-layer MLP → 4 coords"]
        ObjectnessHead["PredictorMLP<br/>objectness_head<br/>optional, → 1 score"]
        
        ClassLogits["pred_logits<br/>[B, P, Q]<br/>similarity scores"]
        PredBoxes["pred_boxes<br/>[B, P, 4]<br/>cxcywh normalized"]
        ObjectnessScores["objectness_logits<br/>[B, P]<br/>object likelihood"]
        
        InputImg --> Embedder
        InputText --> Embedder
        
        Embedder --> ImgFeats
        Embedder --> TxtEmbs
        Embedder --> FeatureMap
        
        InputText -.->|compute mask| QueryMask
        
        ImgFeats --> ClassHead
        TxtEmbs --> ClassHead
        QueryMask --> ClassHead
        
        ImgFeats --> BoxHead
        FeatureMap --> BoxHead
        
        ImgFeats --> ObjectnessHead
        
        ClassHead --> ClassLogits
        BoxHead --> PredBoxes
        ObjectnessHead --> ObjectnessScores
    end
```

**Sources:** [scenic/projects/owl_vit/models.py:88-375]()

### Component Details

The `TextZeroShotDetectionModule` [scenic/projects/owl_vit/models.py:88-402]() consists of:

| Component | Implementation | Output Shape | Purpose |
|-----------|---------------|--------------|---------|
| `_embedder` | `ClipImageTextEmbedder` | Image: `[B, P, D]`, Text: `[B, Q, D]` | Extract joint embeddings |
| `_class_head` | `ClassPredictor` | `[B, P, Q]` | Compute similarity logits between image patches and text queries |
| `_box_head` | `PredictorMLP` | `[B, P, 4]` | Predict box coordinates (center_x, center_y, width, height) |
| `_objectness_head` | `PredictorMLP` (optional) | `[B, P]` | Predict objectness scores (query-agnostic) |
| `_mask_head` | `BoxMaskHead` (optional) | `[B, P, M, M]` | Predict segmentation masks |

**Box Bias Mechanism**: The box predictor uses spatial biases [scenic/projects/owl_vit/models.py:196-207]() computed from the feature map grid positions, encouraging each patch to predict boxes near its spatial location. This is implemented in `utils.compute_box_bias()`.

**Sources:** [scenic/projects/owl_vit/models.py:88-261](), [scenic/projects/owl_vit/layers.py:155-186,189-251]()

### ClassPredictor: Query-Based Classification

The `ClassPredictor` [scenic/projects/owl_vit/layers.py:189-251]() computes class logits through embedding similarity:

```mermaid
graph LR
    ImageFeats["Image Features<br/>[B, P, emb_dim]"]
    QueryEmbs["Query Embeddings<br/>[B, Q, emb_dim]"]
    
    DenseLayer["Dense(out_dim)<br/>project to query space"]
    
    ImgClassEmb["Image Class Embeddings<br/>[B, P, out_dim]"]
    
    Normalization["L2 Normalize<br/>if normalize=True"]
    
    DotProduct["Einsum: '...pd,...qd->...pq'<br/>compute similarities"]
    
    LogitShift["Dense(1)<br/>learnable shift"]
    LogitScale["Dense(1) + ELU + 1<br/>learnable scale"]
    
    FinalLogits["pred_logits<br/>[B, P, Q]"]
    
    ImageFeats --> DenseLayer
    DenseLayer --> ImgClassEmb
    
    ImgClassEmb --> Normalization
    QueryEmbs --> Normalization
    
    Normalization --> DotProduct
    
    DotProduct --> LogitShift
    LogitShift --> LogitScale
    LogitScale --> FinalLogits
    
    ImageFeats -.->|also used for| LogitShift
    ImageFeats -.->|also used for| LogitScale
```

**Sources:** [scenic/projects/owl_vit/layers.py:189-251]()

The learnable logit shift and scale [scenic/projects/owl_vit/layers.py:241-244]() allow the model to calibrate confidence scores per spatial location, improving detection accuracy.

---

## Text Tokenization and Query Processing

OWL-ViT uses CLIP's tokenizer for processing text queries:

| Method | Location | Description |
|--------|----------|-------------|
| `tokenize()` | [scenic/projects/owl_vit/models.py:109-110]() | Wrapper around `clip_tokenizer.tokenize()` |
| `clip_tokenizer.tokenize()` | `scenic/projects/owl_vit/clip/tokenizer.py` | Byte-pair encoding tokenizer with max length |

### Query Mask Computation

Text queries are batched and padded to a fixed length. The query mask [scenic/projects/owl_vit/models.py:329]() identifies valid queries:

```python
# In TextZeroShotDetectionModule.__call__():
query_mask = (text_queries[..., 0] > 0).astype(jnp.float32)  # [B, Q]
```

Padding queries (starting with token 0) are masked out when computing classification logits [scenic/projects/owl_vit/layers.py:246-249](), setting their scores to `-1e6` to effectively remove them from consideration.

**Sources:** [scenic/projects/owl_vit/models.py:109-110,329](), [scenic/projects/owl_vit/layers.py:246-249]()

---

## Training Features: Objectness and Top-K Sampling

OWL-ViT v2 introduces an objectness head for query-agnostic object detection and training efficiency improvements:

```mermaid
graph TB
    subgraph "Training with Objectness"
        ImgTokens["Image Features<br/>[B, num_tokens, D]"]
        
        ObjHead["objectness_head<br/>3-layer MLP → 1"]
        
        ObjLogits["Objectness Logits<br/>[B, num_tokens]"]
        
        TopK["jax.lax.top_k<br/>sample top_k tokens"]
        
        SelectedTokens["Selected Tokens<br/>[B, top_k, D]"]
        KeepIndices["keep_tokens<br/>[B, top_k]"]
        
        ClassHead["ClassPredictor<br/>on selected tokens"]
        BoxHead["BoxPredictor<br/>on selected tokens"]
        
        ImgTokens --> ObjHead
        ObjHead --> ObjLogits
        
        ObjLogits --> TopK
        ImgTokens --> TopK
        
        TopK --> SelectedTokens
        TopK --> KeepIndices
        
        SelectedTokens --> ClassHead
        SelectedTokens --> BoxHead
        
        KeepIndices -.->|for box bias| BoxHead
    end
    
    TrainFlag["train=True<br/>0 < top_k < num_tokens"]
    TrainFlag -.->|enables| TopK
```

**Sources:** [scenic/projects/owl_vit/models.py:336-351]()

The objectness-based sampling [scenic/projects/owl_vit/models.py:341-351]() reduces training computation by processing only the `top_k` most object-like image tokens. This is configured via `config.model.body.objectness_top_k` and only active during training.

At inference, the objectness scores [scenic/projects/owl_vit/models.py:146-166]() can be used for:
- Filtering low-confidence detections independent of text queries
- Ranking predictions by object likelihood
- Post-processing with non-maximum suppression

**Sources:** [scenic/projects/owl_vit/models.py:146-166,336-351](), [scenic/projects/owl_vit/README.md:60-65]()

---

## Model Configurations and Checkpoints

OWL-ViT supports multiple CLIP backbone variants configured via `body_configs.variant`:

| Variant | Vision Encoder | Patch Size | Parameters | Use Case |
|---------|---------------|------------|------------|----------|
| `B/32` | ViT-B | 32×32 | ~150M | Fast inference, lower accuracy |
| `B/16` | ViT-B | 16×16 | ~150M | Balanced speed/accuracy |
| `L/14` | ViT-L | 14×14 | ~430M | Highest accuracy |

Configuration files are in [scenic/projects/owl_vit/configs/]():
- `clip_b32.py`, `clip_b16.py`, `clip_l14.py` for OWL-ViT v1
- `owl_v2_clip_b16.py`, `owl_v2_clip_l14.py` for OWL-ViT v2

Checkpoints are loaded via:
- `module.load_variables()` [scenic/projects/owl_vit/models.py:113-121](): Load complete model checkpoint
- `module.load()` [scenic/projects/owl_vit/models.py:377-401](): Initialize from CLIP checkpoint or Scenic checkpoint with parameter merging

**Sources:** [scenic/projects/owl_vit/models.py:113-121,377-401](), [scenic/projects/owl_vit/README.md:69-113]()

---

## Inference Pipeline

The complete inference flow for text-conditioned detection:

```mermaid
sequenceDiagram
    participant User
    participant Module as TextZeroShotDetectionModule
    participant Embedder as ClipImageTextEmbedder
    participant ClassHead as ClassPredictor
    participant BoxHead as PredictorMLP
    participant ObjHead as ObjectnessHead
    
    User->>Module: __call__(images, text_queries, train=False)
    
    Module->>Module: tokenize text queries
    Note over Module: query_mask = (text[..., 0] > 0)
    
    Module->>Embedder: image_embedder(images, train)
    Embedder-->>Module: feature_map [B, H, W, D]
    
    Module->>Module: reshape to [B, H*W, D]
    
    Module->>Embedder: text_embedder(text_queries, train)
    Embedder-->>Module: query_embeddings [B, Q, D]
    
    alt objectness_head_configs is not None
        Module->>ObjHead: objectness_predictor(image_features)
        ObjHead-->>Module: objectness_logits [B, P]
    end
    
    Module->>ClassHead: class_predictor(image_features, query_embeddings, query_mask)
    ClassHead-->>Module: pred_logits [B, P, Q]
    
    Module->>BoxHead: box_predictor(image_features, feature_map)
    Note over BoxHead: Add box_bias from grid positions<br/>Apply sigmoid
    BoxHead-->>Module: pred_boxes [B, P, 4]
    
    Module-->>User: {pred_logits, pred_boxes, objectness_logits, feature_map, query_embeddings}
```

**Sources:** [scenic/projects/owl_vit/models.py:292-375]()

### Post-Processing for Detection

After inference, predictions require post-processing:

1. **Score Thresholding**: Filter predictions by `pred_logits` scores (typically > 0.0 or 0.1)
2. **Objectness Filtering**: Apply `objectness_logits` threshold if available (OWL-ViT v2)
3. **Non-Maximum Suppression**: Remove duplicate detections via IoU thresholding
4. **Top-K Selection**: Keep only top predictions per query or globally

The OWL-ViT Colab notebooks [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb]() demonstrate complete inference including visualization.

**Sources:** [scenic/projects/owl_vit/README.md:119-130](), [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb:280-329]()

---

## Integration with Base Models

OWL-ViT integrates with Scenic's model framework through task-specific base classes:

```mermaid
graph TB
    BaseModel["BaseModel<br/>scenic/model_lib/base_models/<br/>abstract interface"]
    
    ObjDetModel["ObjectDetectionModel<br/>matching_base_models<br/>bipartite matching loss"]
    
    ObjDetModelMasks["ObjectDetectionModelWithMasks<br/>matching_base_models<br/>+ mask loss"]
    
    TextZeroShotModel["TextZeroShotDetectionModel<br/>scenic/projects/owl_vit/models.py"]
    
    TextZeroShotModelMasks["TextZeroShotDetectionModelWithMasks<br/>scenic/projects/owl_vit/models.py"]
    
    BaseModel --> ObjDetModel
    BaseModel --> ObjDetModelMasks
    
    ObjDetModel --> TextZeroShotModel
    ObjDetModelMasks --> TextZeroShotModelMasks
    
    TextZeroShotModel -.->|build_flax_model| TextZeroShotModule["TextZeroShotDetectionModule"]
    TextZeroShotModelMasks -.->|build_flax_model<br/>with mask_head_configs| TextZeroShotModule
```

**Sources:** [scenic/projects/owl_vit/models.py:404-424](), [scenic/model_lib/README.md:1-58]()

The `ObjectDetectionModel` base class (from `matching_base_models`) provides:
- Bipartite matching between predictions and ground truth
- Detection-specific losses (classification, box regression, GIoU)
- Standard detection metrics (AP, AP50, AP75)

OWL-ViT models [scenic/projects/owl_vit/models.py:404-424]() override only `build_flax_model()`, inheriting the training loop and evaluation logic.

**Sources:** [scenic/projects/owl_vit/models.py:404-424](), [scenic/projects/owl_vit/matching_base_models.py]()

---

## Related Multimodal Projects

Other multimodal models in Scenic extending the vision-language paradigm:

| Project | Directory | Description |
|---------|-----------|-------------|
| UniVRD | [scenic/projects/univrd/]() | Visual relationship detection using vision-language models [scenic/projects/univrd/README.md:1-20]() |
| REVEAL | [scenic/projects/knowledge_visual_language/]() | Retrieval-augmented visual language model [scenic/projects/README.md:169-174]() |
| AVATAR | [scenic/projects/avatar/]() | Audiovisual speech recognition with transformers [scenic/projects/README.md:19-24]() |
| AV-MAE | [scenic/projects/av-mae/]() | Audiovisual masked autoencoders [scenic/projects/README.md:26-31]() |

These projects demonstrate Scenic's extensibility for diverse multimodal learning tasks beyond image-text.

**Sources:** [scenic/projects/README.md:1-249](), [scenic/projects/univrd/README.md:1-20]()

---

# Page: Getting Started

# Getting Started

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



This document provides a practical guide for beginning your journey with Scenic, a JAX library for computer vision research. Scenic focuses on attention-based models for tasks including classification, segmentation, and detection across multiple modalities (images, video, audio, and multimodal combinations).

This guide will help you install Scenic, run your first model, and understand the basic workflows. For information about the core architecture, see [Core Architecture](#2).

## System Overview

```mermaid
flowchart TD
    A["Scenic Library"] --> B["Configuration & Setup"]
    A --> C["Models"]
    A --> D["Datasets"]
    A --> E["Training"]
    
    B --> B1["app.run Main Entrypoint"]
    B --> B2["Configuration Files"]
    
    C --> C1["Base Models"]
    C --> C2["Project-Specific Models"]
    
    D --> D1["Dataset Loading"]
    D --> D2["Preprocessing Pipeline"]
    
    E --> E1["Training Loop"]
    E --> E2["Evaluation"]
    E --> E3["Checkpointing"]
    
    C1 --> F["ClassificationModel, SegmentationModel, etc."]
    C2 --> G["ViT, DETR, CLIP, ViViT, etc."]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:1-120](https://github.com/google-research/scenic/blob/main/README.md), [README.md:147-196](https://github.com/google-research/scenic/blob/main/README.md)

## Installation

### Basic Installation

To install Scenic, you need Python 3.9 or later. Download the code from GitHub and install it using pip:

```shell
git clone https://github.com/google-research/scenic.git
cd scenic
pip install .
```

This installs the core dependencies needed to run basic Scenic functionality.

### Core Dependencies

Scenic relies on the following core dependencies:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| JAX        | 0.4.3           | Machine learning framework |
| Flax       | 0.4.0           | Neural network library |
| TensorFlow | 2.7             | Data loading & preprocessing |
| NumPy      | 1.12            | Numerical operations |
| ML Collections | 0.1.1       | Configuration management |
| ABSL       | 1.0.0           | Command-line utilities |

### Project-Specific Dependencies

Different projects within Scenic may require additional dependencies. Check project-specific `requirements.txt` files or READMEs for details. For example:

```shell
# For CLIP (Contrastive Language-Image Pre-training):
pip install -r scenic/projects/baselines/clip/requirements.txt

# For ViViT (Video Vision Transformer):
pip install -r scenic/projects/vivit/requirements.txt
```

Sources: [setup.py:63-83](https://github.com/google-research/scenic/blob/main/setup.py), [README.md:123-145](https://github.com/google-research/scenic/blob/main/README.md), [projects/baselines/clip/requirements.txt:1-3](https://github.com/google-research/scenic/blob/main/projects/baselines/clip/requirements.txt), [projects/vivit/README.md:9-13](https://github.com/google-research/scenic/blob/main/projects/vivit/README.md)

## Running Your First Model

Let's run a Vision Transformer (ViT) model on ImageNet:

```shell
python scenic/main.py -- \
  --config=scenic/projects/baselines/configs/imagenet/imagenet_vit_config.py \
  --workdir=./
```

This command:
1. Loads the ViT configuration for ImageNet
2. Sets up the model, dataset, and training parameters
3. Runs training with results saved to the current directory

### Understanding Configuration Files

Configuration files specify all aspects of model training:

```mermaid
classDiagram
    class ConfigDict {
        +model_name: str
        +dataset_configs: Dict
        +trainer_configs: Dict
        +init_from: Dict
    }
    
    class DatasetConfigs {
        +dataset_name: str
        +batch_size: int
        +preprocessing: Dict
    }
    
    class TrainerConfigs {
        +optimizer: Dict
        +lr_configs: Dict
        +num_training_steps: int
        +checkpoint: Dict
    }
    
    ConfigDict --> DatasetConfigs: dataset_configs
    ConfigDict --> TrainerConfigs: trainer_configs
    
    note for ConfigDict "Defines complete experiment"
    note for DatasetConfigs "Controls data loading & preprocessing"
    note for TrainerConfigs "Controls training behavior"
```

### Interactive Example with Colab

You can also try Scenic without installing anything using this Colab notebook:
[Scenic Playground](https://colab.research.google.com/github/google-research/scenic/blob/main/scenic/common_lib/colabs/scenic_playground.ipynb)

Sources: [README.md:132-144](https://github.com/google-research/scenic/blob/main/README.md)

## Using Pretrained Models

Scenic provides many pretrained models that can be used for inference or fine-tuning.

### CLIP Example

Here's how to use a pretrained CLIP model:

```python
from scenic.projects.baselines.clip import model as clip
from scenic.projects.baselines.clip import tokenizer as clip_tokenizer

# Load the model
model_name = 'vit_b16'
model = clip.MODELS[model_name]()
clip_vars = clip.load_model_vars(model_name)
model_bound = model.bind(clip_vars)

# Process inputs
tokenizer = clip_tokenizer.build_tokenizer()
text = tokenizer('This is a cat.')
image = jnp.zeros((1, 224, 224, 3))
image = clip.normalize_image(image)

# Get embeddings
encoded_image, encoded_text = model_bound(image, text)

# Or individually:
encoded_text = model_bound.encode_text(text)
encoded_image = model_bound.encode_image(image)
```

### Model Export

You can export trained models using the export utilities:

```python
from scenic.common_lib import export_utils

def _predict_fn(params, input_data):
  return flax_model.apply({'params': params}, input_data, train=False)

export_utils.convert_and_save_model(
    _predict_fn, params, 'saved_model_dir',
    input_signatures=[tf.TensorSpec([None, 224, 224, 3], tf.float32)])
```

Sources: [projects/baselines/clip/README.md:17-41](https://github.com/google-research/scenic/blob/main/projects/baselines/clip/README.md), [common_lib/export_utils.py:30-164](https://github.com/google-research/scenic/blob/main/common_lib/export_utils.py)

## Working with Projects

Scenic organizes implementations into projects, which are collections of models, datasets, and configurations for specific research areas.

### Project Structure

```mermaid
graph TB
    A["scenic/projects/"] --> B["baselines/"]
    A --> C["vivit/"]
    A --> D["owl_vit/"]
    A --> E["boundary_attention/"]
    A --> F["other projects..."]
    
    B --> B1["bert/"]
    B --> B2["clip/"]
    B --> B3["detr/"]
    B --> B4["centernet/"]
    
    subgraph "Project Internal Structure"
        X["project_name/"] --> X1["main.py"]
        X --> X2["modeling/"]
        X --> X3["configs/"]
        X --> X4["dataset_lib/"]
        X --> X5["README.md"]
    end
```

### Example: Running ViViT

To train a ViViT model on Kinetics-400 dataset:

1. Install dependencies:
   ```shell
   pip install -r scenic/projects/vivit/requirements.txt
   ```

2. Run the training:
   ```shell
   python -m scenic.projects.vivit.main \
     --config=scenic/projects/vivit/configs/kinetics400/vivit_base_factorised_encoder.py \
     --workdir=vivit_base_factorised_encoder/
   ```

### Example: Using Boundary Attention

To use a pretrained Boundary Attention model on new images:

```shell
PRETRAINED_PATH='scenic/projects/boundary_attention/pretrained_weights/'
IMAGE_PATH='scenic/projects/boundary_attention/noisy_flower.png'
SAVE_PATH='scenic/projects/boundary_attention/workdir/'

python scenic/projects/boundary_attention/helpers/test_new_images.py \
  --weights_dir=${PRETRAINED_PATH} \
  --img_path=${IMAGE_PATH} \
  --save_path=${SAVE_PATH} \
  --height=216 \
  --width=216
```

Sources: [projects/vivit/README.md:10-31](https://github.com/google-research/scenic/blob/main/projects/vivit/README.md), [projects/boundary_attention/README.md:52-66](https://github.com/google-research/scenic/blob/main/projects/boundary_attention/README.md)

## Data Handling

Scenic provides utilities for handling various datasets and implementing preprocessing pipelines.

### Video Processing Example

For video datasets, Scenic offers tools for operations like random cropping, resizing, and augmentation:

```python
import ml_collections
from scenic.dataset_lib import video_ops

# Configure augmentations
augmentation_params = ml_collections.ConfigDict()
augmentation_params.do_simclr_crop_resize = True
augmentation_params.do_color_augment = True
augmentation_params.do_random_erasing = True
augmentation_params.random_erasing_prob = 0.25

# Apply to dataset factory
ds_factory = additional_augmentations(
    ds_factory,
    augmentation_params,
    crop_size=224,
    num_frames=32,
    zero_centering=True)
```

The core preprocessing operations include:
- Random cropping and resizing
- Color augmentation (brightness, contrast, saturation)
- Random erasing (for occlusion robustness)
- Random horizontal flipping
- Temporal augmentations (e.g., random time reversal)

Sources: [dataset_lib/video_ops.py:477-598](https://github.com/google-research/scenic/blob/main/dataset_lib/video_ops.py)

## Development Patterns

### Model Hierarchy

Scenic uses an inheritance-based model structure:

```mermaid
classDiagram
    BaseModel <|-- ClassificationModel
    BaseModel <|-- SegmentationModel
    BaseModel <|-- EncoderDecoderModel
    BaseModel <|-- MultiLabelClassificationModel
    
    ClassificationModel <|-- ViTClassificationModel
    SegmentationModel <|-- UNetSegmentationModel
    EncoderDecoderModel <|-- DETRModel
    MultiLabelClassificationModel <|-- PointCloudClassificationModel
    
    class BaseModel {
        +get_metrics_fn(split)
        +loss_function(logits, batch, params)
        +build_flax_model()
    }
    
    class ClassificationModel {
        +loss_function: softmax_cross_entropy
    }
    
    class MultiLabelClassificationModel {
        +loss_function: sigmoid_cross_entropy
    }
```

### Scenic Philosophy

Scenic follows the principle of "forking and copy-pasting over adding complexity or increasing abstraction." To extend functionality:

1. Find a similar implementation in the codebase
2. Copy and modify the code for your needs
3. Functionality is only abstracted when it proves widely useful across many models

This approach keeps the codebase simple to understand and extend.

Sources: [README.md:103-111](https://github.com/google-research/scenic/blob/main/README.md), [model_lib/base_models/tests/test_multilabel_classification_model.py:29-45](https://github.com/google-research/scenic/blob/main/model_lib/base_models/tests/test_multilabel_classification_model.py)

## Next Steps

After getting familiar with the basics, you might want to explore:

- [Core Architecture](#2) for details on Scenic's components
- [Training System](#2.1) to understand how training works
- [Dataset System](#2.2) for more on data handling
- [Model Framework](#2.3) to learn about the model interfaces

You can also check specific model implementations in [Models](#3) section.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/dataset_lib/video_ops.py](scenic/dataset_lib/video_ops.py)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/baselines/bert/README.md](scenic/projects/baselines/bert/README.md)
- [scenic/projects/baselines/bert/requirements.txt](scenic/projects/baselines/bert/requirements.txt)
- [scenic/projects/baselines/clip/requirements.txt](scenic/projects/baselines/clip/requirements.txt)
- [scenic/projects/baselines/detr/README.md](scenic/projects/baselines/detr/README.md)
- [scenic/projects/baselines/detr/requirements.txt](scenic/projects/baselines/detr/requirements.txt)
- [scenic/projects/baselines/detr/tests/test_transforms.py](scenic/projects/baselines/detr/tests/test_transforms.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)
- [scenic/projects/vivit/README.md](scenic/projects/vivit/README.md)
- [setup.py](setup.py)

</details>



This page provides step-by-step instructions for installing Scenic and its dependencies. Installation covers the core framework and optional project-specific packages.

For information about running your first training job after installation, see [Training Your First Model](#5.2). For working with pre-existing checkpoints, see [Using Pretrained Models](#5.3).

---

## Overview

Scenic installation consists of two stages:

1. **Core Installation**: Installs the base framework with JAX, Flax, and essential vision research libraries
2. **Project-Specific Installation**: Adds optional dependencies for specific models or research projects

The installation is managed through [setup.py:1-121]() which defines dependency groups and handles specialized setup tasks like downloading external augmentation utilities.

---

## Prerequisites

Scenic requires:
- **Python 3.9 or later** [README.md:124]()
- pip package manager
- (Optional) CUDA toolkit if using GPU acceleration with JAX

---

## Core Installation

### Basic Installation

Clone the repository and install the core package:

```shell
git clone https://github.com/google-research/scenic.git
cd scenic
pip install .
```

Sources: [README.md:124-130]()

This installs all packages listed in `install_requires_core` from the setup script.

### Installation Dependency Flow

```mermaid
graph TB
    User["User runs:<br/>pip install ."]
    Setup["setup.py"]
    InstallCmd["InstallCommand class"]
    SimCLR["DownloadSimCLRAugmentationCommand"]
    CoreDeps["install_requires_core"]
    
    User --> Setup
    Setup --> InstallCmd
    InstallCmd --> SimCLR
    InstallCmd --> CoreDeps
    
    SimCLR --> SimCLRFile["Download from GitHub:<br/>google-research/simclr/tf2/data_util.py"]
    SimCLRFile --> BuildDir["Place in:<br/>build_lib/simclr/tf2/"]
    
    CoreDeps --> JAX["jax>=0.4.3<br/>jaxlib>=0.4.3"]
    CoreDeps --> Flax["flax>=0.4.0"]
    CoreDeps --> TF["tensorflow>=2.7"]
    CoreDeps --> MLCol["ml-collections>=0.1.1"]
    CoreDeps --> Others["clu, optax, tensorflow-datasets,<br/>immutabledict, absl-py, numpy"]
```

Sources: [setup.py:56-61](), [setup.py:34-54](), [setup.py:71-83]()

### Core Dependencies Breakdown

The core installation installs the following dependency groups:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `jax` | >=0.4.3 | Numerical computing framework |
| `jaxlib` | >=0.4.3 | JAX backend implementation |
| `flax` | >=0.4.0 | Neural network library built on JAX |
| `tensorflow` | >=2.7 | Data pipeline and preprocessing |
| `ml-collections` | >=0.1.1 | Configuration management via ConfigDict |
| `optax` | from main branch | Gradient transformation and optimization |
| `clu` | >=0.0.6 | Common loop utils for training loops |
| `tensorflow-datasets` | latest | Standard dataset loading |
| `immutabledict` | >=2.2.1 | Immutable dictionary utilities |
| `absl-py` | >=1.0.0 | Command-line flag parsing and logging |
| `numpy` | >=1.12 | Numerical arrays |

Sources: [setup.py:71-83]()

### Custom Installation Steps

The setup script performs custom actions during installation:

#### SimCLR Augmentation Download

The `DownloadSimCLRAugmentationCommand` automatically downloads the SimCLR data utilities that are used for video augmentation:

```mermaid
graph LR
    Build["build command"]
    Download["DownloadSimCLRAugmentationCommand"]
    Retrieve["urllib.request.URLopener.retrieve"]
    
    Build --> Download
    Download --> Retrieve
    Retrieve --> Source["Source:<br/>https://raw.githubusercontent.com/<br/>google-research/simclr/master/<br/>tf2/data_util.py"]
    Retrieve --> Dest["Destination:<br/>build_lib/simclr/tf2/data_util.py"]
```

This file is required by [scenic/dataset_lib/video_ops.py:33]() which imports `simclr.tf2.data_util` for temporal augmentation operations.

Sources: [setup.py:34-54](), [setup.py:56-61](), [scenic/dataset_lib/video_ops.py:33]()

---

## Project-Specific Installation

Many research projects require additional dependencies beyond the core framework.

### Installing All Project Dependencies

To install all optional project dependencies at once:

```shell
pip install -e ".[testing]"
```

This installs the `tests_require` group which includes both testing utilities and all project dependencies.

Sources: [setup.py:85-89](), [setup.py:108-110]()

### Project Dependencies Overview

The following packages are included in project-specific installations:

| Package | Purpose | Used By |
|---------|---------|---------|
| `ott-jax>=0.2.0` | Optimal transport for bipartite matching | DETR, Deformable DETR |
| `sklearn` | Machine learning utilities | BERT, multiple projects |
| `lingvo==0.12.6` | Sequence modeling utilities | Various language models |
| `seaborn>=0.11.2` | Visualization | Analysis and plotting |
| `dmvr` | DeepMind Video Reader | Video datasets and augmentation |
| `pycocotools` | COCO dataset evaluation | Object detection projects |
| `torch>=1.10.2` | PyTorch framework | CLIP checkpoint loading |

Sources: [setup.py:63-69](), [scenic/projects/baselines/detr/requirements.txt:1-3](), [scenic/projects/baselines/bert/requirements.txt:1](), [scenic/projects/baselines/clip/requirements.txt:1-4]()

### Individual Project Installation

For specific projects, install only required dependencies:

```mermaid
graph TB
    User["User working on project"]
    
    Check{"Check project<br/>directory for:"}
    User --> Check
    
    Check --> ReadmeFile["README.md"]
    Check --> ReqFile["requirements.txt"]
    
    ReadmeFile --> Commands["Installation commands<br/>in 'Getting Started' or<br/>'Additional Requirements'"]
    ReqFile --> PipInstall["pip install -r<br/>scenic/projects/PROJECT/requirements.txt"]
    
    Commands --> Install["Install project-specific deps"]
    PipInstall --> Install
```

#### Example: ViViT Installation

For the ViViT video classification project:

```shell
pip install -r scenic/projects/vivit/requirements.txt
```

Sources: [scenic/projects/vivit/README.md:10-13]()

#### Example: DETR Installation

For the DETR object detection project:

```shell
pip install -r scenic/projects/baselines/detr/requirements.txt
```

This installs `pycocotools` for COCO evaluation and `ott-jax` for optimal transport-based matching.

Sources: [scenic/projects/baselines/detr/README.md:5-9](), [scenic/projects/baselines/detr/requirements.txt:1-3]()

#### Example: CLIP Installation

For the CLIP vision-language project:

```shell
pip install -r scenic/projects/baselines/clip/requirements.txt
```

This installs PyTorch and the official CLIP implementation for checkpoint compatibility.

Sources: [scenic/projects/baselines/clip/requirements.txt:1-4]()

---

## Installation Components Mapping

This diagram maps the installation system to its code components:

```mermaid
graph TB
    subgraph "setup.py Components"
        SetupFunc["setup() function<br/>[setup.py:90-120]"]
        CustomCmds["cmdclass dict<br/>[setup.py:103-106]"]
        CoreReq["install_requires<br/>[setup.py:102]"]
        ExtrasReq["extras_require<br/>[setup.py:108-110]"]
    end
    
    subgraph "Custom Commands"
        InstallCmd["InstallCommand<br/>[setup.py:56-61]"]
        SimCLRCmd["DownloadSimCLRAugmentationCommand<br/>[setup.py:34-54]"]
    end
    
    subgraph "Dependency Lists"
        CoreList["install_requires_core<br/>[setup.py:71-83]"]
        ProjList["install_requires_projects<br/>[setup.py:63-69]"]
        TestList["tests_require<br/>[setup.py:85-89]"]
    end
    
    subgraph "External Resources"
        SimCLRURL["DATA_UTILS_URL<br/>[setup.py:31]"]
        SimCLRDir["SIMCLR_DIR<br/>[setup.py:30]"]
    end
    
    SetupFunc --> CustomCmds
    SetupFunc --> CoreReq
    SetupFunc --> ExtrasReq
    
    CustomCmds --> InstallCmd
    CustomCmds --> SimCLRCmd
    
    CoreReq --> CoreList
    ExtrasReq --> TestList
    TestList --> ProjList
    
    SimCLRCmd --> SimCLRURL
    SimCLRCmd --> SimCLRDir
```

Sources: [setup.py:1-121]()

---

## Verification

After installation, verify the setup by checking imports:

```python
import jax
import flax
import scenic

print(f"JAX version: {jax.__version__}")
print(f"Flax version: {flax.__version__}")
print(f"JAX devices: {jax.devices()}")
```

You can also run a minimal training example:

```shell
python scenic/main.py -- \
  --config=scenic/projects/baselines/configs/imagenet/imagenet_vit_config.py \
  --workdir=./
```

Sources: [README.md:132-138]()

---

## Development Installation

For development work, install in editable mode with testing dependencies:

```shell
pip install -e ".[testing]"
```

The `-e` flag creates a symlink to your source directory, so code changes are immediately reflected without reinstalling. The `[testing]` extra includes:
- `pytest` for unit testing
- `shapely` for geometry operations in tests
- All project dependencies for comprehensive testing

Sources: [setup.py:19](), [setup.py:85-89]()

---

## Package Metadata

The setup configuration defines the following package metadata:

| Field | Value |
|-------|-------|
| **name** | `scenic` |
| **version** | `0.0.1` |
| **description** | A Jax Library for Computer Vision Research and Beyond |
| **url** | http://github.com/google-research/scenic |
| **license** | Apache 2.0 |
| **packages** | Auto-discovered via `find_packages()` |
| **include_package_data** | `True` (includes non-Python files) |

Sources: [setup.py:90-102]()

---

## Dependency Resolution Notes

### Optax Installation

Optax is installed from the main branch of the GitHub repository rather than a versioned release:

```python
"optax @ git+https://github.com/google-deepmind/optax.git@main"
```

This ensures compatibility with the latest gradient transformation features used in Scenic's optimizers.

Sources: [setup.py:82]()

### DMVR Installation

The DeepMind Video Reader (DMVR) is also installed from source:

```python
"dmvr @ git+https://github.com/google-deepmind/dmvr.git"
```

DMVR provides video preprocessing utilities used by [scenic/dataset_lib/video_ops.py:31-32]().

Sources: [setup.py:68](), [scenic/dataset_lib/video_ops.py:31-32]()

### Lingvo Pinned Version

The Lingvo package is pinned to version 0.12.6 for stability:

```python
"lingvo==0.12.6"
```

Sources: [setup.py:66]()

---

## Common Installation Issues

### Issue: JAX Device Detection

If JAX doesn't detect your GPU/TPU:
- Ensure CUDA toolkit matches JAX version requirements
- Install JAX with CUDA support: `pip install --upgrade "jax[cuda]" -f https://storage.googleapis.com/jax-releases/jax_cuda_releases.html`

### Issue: TensorFlow Conflicts

If TensorFlow versions conflict with JAX:
- Scenic uses TensorFlow primarily for data loading, not training
- Ensure `tensorflow>=2.7` is installed but avoid TensorFlow 1.x

### Issue: SimCLR Download Failure

If the SimCLR augmentation download fails during installation:
- Check network connectivity to GitHub
- Manually download from the URL in [setup.py:31]()
- Place in `simclr/tf2/data_util.py` within your installation directory

Sources: [setup.py:31]()

---

## Next Steps

After successful installation:
- See [Training Your First Model](#5.2) for running a training job
- See [Using Pretrained Models](#5.3) for loading checkpoints
- Explore baseline models in [projects/baselines](https://github.com/google-research/scenic/tree/main/scenic/projects/baselines)

---

# Page: Training Your First Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/common_lib/debug_utils.py](scenic/common_lib/debug_utils.py)
- [scenic/common_lib/tests/test_debug_utils.py](scenic/common_lib/tests/test_debug_utils.py)
- [scenic/dataset_lib/dataset_utils.py](scenic/dataset_lib/dataset_utils.py)
- [scenic/dataset_lib/imagenet_dataset.py](scenic/dataset_lib/imagenet_dataset.py)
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



This document explains how to train a model using the Scenic library, detailing the core training process from start to finish. For information about installation, see [Installation](#5.1), and for using pretrained models, see [Using Pretrained Models](#5.3).

Scenic provides a comprehensive training framework that makes it easy to train complex vision models while handling training state management, metrics computation, checkpointing, and evaluation. The framework is designed to be flexible, supporting various model types and training paradigms while maintaining a consistent interface.

## Training Architecture Overview

Scenic's training system is built around a clear separation between generic training utilities and model-specific implementations. The core training loop handles gradient computation, parameter updates, metric logging, and checkpointing, while model-specific code defines the network architecture, loss function, and metrics.

```mermaid
flowchart TD
    A["Training Entry Point"] --> B["Model Initialization"]
    B --> C["Create TrainState"]
    C --> D["Training Loop"]
    
    D --> E["Train Step"]
    D --> F["Evaluation Step"]
    D --> G["Checkpoint"]
    D --> H["Metric Logging"]
    
    E --> E1["Forward Pass"]
    E --> E2["Loss Computation"]
    E --> E3["Gradient Computation"]
    E --> E4["Parameter Update"]
    
    F --> F1["Forward Pass"]
    F --> F2["Metrics Computation"]

    subgraph "Customization Points"
        I["Model Definition"] --> E1
        I --> F1
        J["Loss Function"] --> E2
        K["Metrics Function"] --> F2
    end
```

Sources: 
- [scenic/train_lib/train_utils.py:983-1166]()
- [scenic/train_lib/classification_trainer.py:50-205]()
- [scenic/train_lib/classification_trainer.py:207-423]()

## TrainState: The Core of Training

The `TrainState` class is the central element in Scenic's training system, encapsulating all mutable state needed during training. It is implemented as a [flax.struct.dataclass](https://flax.readthedocs.io/en/latest/_modules/flax/struct.html) to enable compatibility with JAX transformations.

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
        +__getitem__(item)
        +get(keyname, default)
    }
```

Key components:
- `tx`: The gradient transformation (optimizer) from Optax
- `opt_state`: Optimizer state
- `params`: Model parameters
- `global_step`: Current training step counter
- `model_state`: Model-specific state (e.g., batch normalization statistics)
- `rng`: Random number generator key for reproducibility
- `metadata`: Additional information to store with checkpoints

Sources:
- [scenic/train_lib/train_utils.py:49-82]()

## Model Initialization

Before training, you need to initialize your model parameters and state. Scenic provides utility functions like `initialize_model` to handle this process.

```mermaid
flowchart TD
    A["initialize_model"] --> B["Create dummy inputs"]
    B --> C["Initialize flax model"]
    C --> D["Extract initial params & model state"]
    D --> E["Set bias in the head (optional)"]
    E --> F["Count trainable parameters"]
    F --> G["Count GFLOPs (optional)"]
    G --> H["Return params, model_state, params_count, gflops"]
```

The initialization process:
1. Creates dummy inputs based on the input specification
2. Initializes the Flax model to get initial parameters and state
3. Optionally adjusts initial biases
4. Counts trainable parameters and GFLOPs
5. Returns the initialized parameters and model state

Sources:
- [scenic/train_lib/train_utils.py:107-203]()

## The Training Step

The training step is the core function that runs a single iteration of training, updating model parameters based on a batch of data. It's typically wrapped with `jax.pmap` for parallel execution on multiple devices.

```mermaid
flowchart TD
    A["train_step"] --> B["Data preprocessing (e.g., Mixup)"]
    B --> C["Create RNG for dropout"]
    C --> D["Define training_loss_fn closure"]
    D --> E["Compute gradients using JAX"]
    E --> F["Average gradients across devices"]
    F --> G["Clip gradients (optional)"]
    G --> H["Update parameters using optimizer"]
    H --> I["Compute metrics"]
    I --> J["Create new TrainState"]
    J --> K["Return new state, metrics, logs"]
    
    D1["training_loss_fn"] --> D2["Apply model to inputs"]
    D2 --> D3["Compute loss"]
    D3 --> D4["Return loss and new model state"]
```

Key aspects:
- Applies data augmentation (e.g., Mixup) if configured
- Manages random number generation for reproducibility
- Uses JAX's automatic differentiation for gradient computation
- Synchronizes gradients across multiple devices
- Updates parameters using the configured optimizer
- Computes and returns training metrics

Sources:
- [scenic/train_lib/classification_trainer.py:50-159]()
- [scenic/train_lib/transfer/transfer_trainer.py:53-160]()

## The Evaluation Step

The evaluation step computes model predictions and metrics on validation data, without updating model parameters.

```mermaid
flowchart TD
    A["eval_step"] --> B["Extract model variables"]
    B --> C["Apply model to inputs"]
    C --> D["Compute metrics"]
    D --> E["Return metrics and logits"]
```

Key aspects:
- Uses the current model parameters and state
- Runs the model in evaluation mode (train=False)
- Computes metrics but no parameter updates
- Returns metrics and optionally model outputs

Sources:
- [scenic/train_lib/classification_trainer.py:162-204]()
- [scenic/train_lib/transfer/transfer_trainer.py:163-205]()

## Main Training Loop

The main training loop coordinates the entire training process, from initialization to final evaluation.

```mermaid
flowchart TD
    A["train function"] --> B["Build model and loss function"]
    B --> C["Initialize model"]
    C --> D["Create optimizer"]
    D --> E["Create TrainState"]
    E --> F["Restore checkpoint (if any)"]
    F --> G["PMapped training and eval functions"]
    
    G --> H["Main loop over training steps"]
    
    H --> I["Run train_step"]
    I --> J["Accumulate metrics"]
    J --> K["Log summaries periodically"]
    K --> L["Evaluate periodically"]
    L --> M["Save checkpoints periodically"]
    
    N["End of training"] --> O["Final evaluation"]
    O --> P["Return final state and metrics"]
```

Key components of the training loop:
1. **Initialization**: Creates model, optimizer, and initial state
2. **Restoration**: Loads from checkpoint if available
3. **Training loop**: Iterates over training steps
4. **Periodic actions**:
   - Logging training metrics
   - Evaluating on validation data
   - Saving checkpoints
5. **Finalization**: Final evaluation and returning results

Sources:
- [scenic/train_lib/classification_trainer.py:207-423]()
- [scenic/train_lib/transfer/transfer_trainer.py:258-551]()

## Checkpointing and Restoration

Scenic provides utilities for saving and loading model checkpoints to support resuming training and model sharing.

```mermaid
flowchart TD
    A["save_checkpoint"] --> B["Get state from first replica"]
    B --> C["Save using Flax checkpoints"]
    
    D["restore_checkpoint"] --> E["Load checkpoint to target state"]
    E --> F["Return state and global step"]
```

Key functions:
- `save_checkpoint`: Saves the current training state to disk
- `restore_checkpoint`: Loads a training state from a checkpoint

Checkpointing is typically done periodically during training and at the end of training.

Sources:
- [scenic/train_lib/train_utils.py:611-702]()

## Training Configuration

Training is highly configurable through Scenic's configuration system. Here are key configuration sections:

| Configuration Section | Description | Example Settings |
|-----------------------|-------------|------------------|
| `batch_size` | Batch size for training | `32`, `64`, `128` |
| `num_training_epochs` | Number of training epochs | `90`, `300` |
| `optimizer` | Optimizer configuration | `{'type': 'sgd', 'momentum': 0.9}` |
| `lr_configs` | Learning rate schedule | `{'base_learning_rate': 0.1, 'schedule': 'cosine'}` |
| `mixup` | Mixup data augmentation | `{'alpha': 0.2}` |
| `checkpoint` | Enable checkpointing | `True` |
| `log_eval_steps` | Steps between evaluations | `1000` |

Example of training loop configuration:

```python
config.batch_size = 64
config.num_training_epochs = 90
config.checkpoint = True
config.log_eval_steps = 1000
config.checkpoint_steps = 5000
```

Sources:
- [scenic/train_lib/classification_trainer.py:285-323]()
- [scenic/train_lib/classification_trainer.py:397-416]()

## Trainers for Specific Tasks

Scenic provides specialized trainers for different tasks and model architectures.

```mermaid
classDiagram
    class BaseTrainer {
        +train_step()
        +eval_step()
        +train()
    }
    
    BaseTrainer <|-- ClassificationTrainer
    BaseTrainer <|-- TransferTrainer
    BaseTrainer <|-- BERTTrainer
    BaseTrainer <|-- DETRTrainer
    BaseTrainer <|-- PonderNetTrainer
    
    ClassificationTrainer: Standard image classification
    TransferTrainer: Transfer learning
    BERTTrainer: NLP tasks with BERT
    DETRTrainer: Object detection with DETR
    PonderNetTrainer: Conditional computation
```

Each trainer implements the same core interface but adds specialized functionality for specific model types or training approaches.

Sources:
- [scenic/train_lib/classification_trainer.py:15-423]()
- [scenic/train_lib/transfer/transfer_trainer.py:15-551]()
- [scenic/projects/baselines/bert/trainer.py:15-543]()
- [scenic/projects/baselines/detr/trainer.py:15-743]()
- [scenic/projects/baselines/pondernet/pondernet_trainer.py:15-756]()

## Training Process Steps

The complete training process follows these steps:

1. **Define the model class**: Implement a model that inherits from `BaseModel`
2. **Configure the training**: Set up a ConfigDict with training parameters
3. **Create the dataset**: Use Scenic's dataset utilities
4. **Initialize the training infrastructure**: Set up the model, optimizer, and logging
5. **Run the training loop**: Call the appropriate train function
6. **Save and evaluate the model**: Save the final model and compute metrics

Example model training flow:

```mermaid
sequenceDiagram
    participant A as "Entry Point"
    participant B as "Model Class"
    participant C as "Dataset"
    participant D as "Trainer"
    participant E as "Checkpointing"
    participant F as "Metrics"
    
    A->>B: Initialize model
    A->>C: Create dataset
    A->>D: Initialize trainer
    
    loop Training Loop
        D->>B: Forward pass
        B->>D: Return predictions
        D->>B: Compute loss
        D->>D: Update parameters
        
        alt Evaluation Step
            D->>B: Evaluate model
            B->>F: Compute metrics
            F->>D: Return metrics
        end
        
        alt Checkpoint Step
            D->>E: Save checkpoint
        end
    end
    
    D->>A: Return final model and metrics
```

Sources:
- [scenic/train_lib/classification_trainer.py:207-423]()
- [scenic/train_lib/train_utils.py:983-1166]()

## Advanced Training Features

Scenic supports several advanced training features:

1. **Gradient Accumulation**: For effective training with larger batch sizes
   ```python
   config.grad_accum_steps = 4  # Accumulate gradients over 4 steps
   ```

2. **Mixed Precision Training**: For faster training with reduced precision
   ```python
   config.half_precision = True
   ```

3. **Transfer Learning**: Fine-tuning from pretrained models
   ```python
   config.init_from.checkpoint_path = '/path/to/checkpoint'
   ```

4. **Linear Probing**: Evaluating representations through linear classifiers
   ```python
   config.linear_probe.representation_layer = 'encoder'
   ```

5. **Few-Shot Evaluation**: Testing model performance with limited examples
   ```python
   config.fewshot.log_eval_steps = 1000
   ```

Sources:
- [scenic/train_lib/train_utils.py:981-1124]()
- [scenic/train_lib/transfer/linear_probe_utils.py:386-420]()

## Practical Example

To train a model with Scenic:

1. Define your model configuration
2. Create your dataset
3. Call the `train` function

```python
# Create configuration
config = ml_collections.ConfigDict()
config.batch_size = 128
config.num_training_epochs = 90
config.optimizer = 'sgd'
config.learning_rate = 0.1

# Train the model
train_state, train_summary, eval_summary = train(
    rng=rng,
    config=config,
    model_cls=ResNetClassificationModel,
    dataset=dataset,
    workdir='./checkpoints',
    writer=metric_writers.create_default_writer('./logs')
)
```

Sources:
- [scenic/train_lib/classification_trainer.py:207-423]()
- [scenic/train_lib/train_utils.py:983-1166]()

## Conclusion

Training a model with Scenic involves setting up the model architecture, configuring training parameters, and running the training loop. The library handles many of the complexities of modern deep learning training, including distributed computation, checkpointing, and metric logging, allowing you to focus on the model architecture and learning process.

---

# Page: Using Pretrained Models

# Using Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scenic/model_lib/README.md](scenic/model_lib/README.md)
- [scenic/projects/README.md](scenic/projects/README.md)
- [scenic/projects/av_mae/trainer_multimodal.py](scenic/projects/av_mae/trainer_multimodal.py)
- [scenic/projects/baselines/README.md](scenic/projects/baselines/README.md)
- [scenic/projects/pixel_llm/auto_regressive_decode.py](scenic/projects/pixel_llm/auto_regressive_decode.py)
- [scenic/projects/robust_segvit/README.md](scenic/projects/robust_segvit/README.md)
- [scenic/projects/streaming_dvc/modeling/auto_regressive_decode.py](scenic/projects/streaming_dvc/modeling/auto_regressive_decode.py)
- [scenic/projects/univrd/README.md](scenic/projects/univrd/README.md)
- [scenic/projects/unloc/train_utils.py](scenic/projects/unloc/train_utils.py)
- [scenic/train_lib/optimizers.py](scenic/train_lib/optimizers.py)
- [scenic/train_lib/pretrain_utils.py](scenic/train_lib/pretrain_utils.py)
- [scenic/train_lib/tests/test_optimizers.py](scenic/train_lib/tests/test_optimizers.py)

</details>



This page explains how to load and use pretrained models in Scenic. It covers the core utilities for loading pretrained checkpoints, initializing models from pretrained weights, and using specific pretrained models like OWL-ViT for tasks like object detection. For information about training models from scratch, see [Training a Model](#5.2).

## Overview of Pretrained Models in Scenic

Scenic provides utilities that make it easy to load pretrained model weights and use them for inference or fine-tuning. The core functionality is built around JAX and Flax, with options to convert models to TensorFlow when needed.

The main workflows for using pretrained models include:

1. **Loading pretrained checkpoints**: Using utility functions to restore model parameters from checkpoints
2. **Initializing models from pretrained states**: Transferring weights from pretrained models to your current model
3. **Inference with pretrained models**: Using the loaded models for prediction tasks
4. **Fine-tuning pretrained models**: Adapting pretrained models to new tasks or datasets

```mermaid
flowchart LR
    A["Pretrained Checkpoint"] --> B["Restore Checkpoint"]
    B --> C["TrainState with Pretrained Params"]
    C --> D1["Inference"]
    C --> D2["Fine-tuning"]
    C --> D3["Model Conversion"]
    D3 --> E["TensorFlow Model"]
```

Sources: [scenic/train_lib/pretrain_utils.py:137-204](). [scenic/projects/owl_vit/README.md:35-51]()

## Loading Pretrained Checkpoints

Scenic provides several utility functions for loading pretrained model weights. The main entry point is the `restore_pretrained_checkpoint` function from the `train_lib.pretrain_utils` module.

### Basic Checkpoint Loading

```python
from scenic.train_lib import pretrain_utils

# Load a pretrained checkpoint
train_state = pretrain_utils.restore_pretrained_checkpoint(
    checkpoint_path='/path/to/checkpoint',
    train_state=None,  # Optional: provide a train_state to restore into
    assert_exist=True  # Ensure the checkpoint exists
)
```

The `restore_pretrained_checkpoint` function handles both newer Flax checkpoints (with optax optimizers) and older checkpoints (with flax.optim), automatically converting pre-Linen checkpoints if needed.

```mermaid
flowchart TD
    A["restore_pretrained_checkpoint(checkpoint_path, train_state)"] --> B{"train_state\nprovided?"}
    B -- "Yes" --> C1["Load checkpoint into existing structure"]
    B -- "No" --> C2["Create new TrainState"]
    C1 --> D["inspect_params()\nCompare checkpoint with expected structure"]
    C2 --> E["Return TrainState with loaded params"]
    D --> E
```

Sources: [scenic/train_lib/pretrain_utils.py:137-204]()

### Big Vision Model Conversion

Scenic also supports loading from Big Vision checkpoints using the `convert_big_vision_to_scenic_checkpoint` function:

```python
from scenic.train_lib import pretrain_utils

# Convert a Big Vision checkpoint to Scenic
train_state = pretrain_utils.convert_big_vision_to_scenic_checkpoint(
    checkpoint_path='/path/to/big_vision_checkpoint',
    train_state=None,  # Optional: provide a train_state to restore into
    convert_to_linen=True  # Convert to Linen format
)
```

Sources: [scenic/train_lib/pretrain_utils.py:283-353]()

## Initializing Models from Pretrained States

Once you have loaded a checkpoint, you often need to initialize your current model with the pretrained weights. This is particularly useful for transfer learning or fine-tuning.

### Using the Initialization Utilities

The `init_from_pretrain_state` function handles the mapping between pretrained parameters and your current model's parameters:

```python
from scenic.train_lib import pretrain_utils

# Initialize current model from pretrained state
updated_train_state = pretrain_utils.init_from_pretrain_state(
    train_state=current_train_state,
    pretrain_state=pretrained_train_state,
    ckpt_prefix_path=None,  # Optional path prefix in checkpoint
    model_prefix_path=None,  # Optional path prefix in model
    name_mapping=None,  # Optional mapping between parameter names
    skip_regex=None     # Optional regex to skip certain parameters
)
```

This function allows you to:
- Map between different parameter names using `name_mapping`
- Skip loading certain parameters using `skip_regex`
- Handle nested parameter structures with prefix paths

```mermaid
flowchart TD
    A["init_from_pretrain_state()"] --> B["Extract params and model_state"]
    B --> C["_replace_dict() for params"]
    B --> D["_replace_dict() for model_state"]
    C --> E["Create updated TrainState"]
    D --> E
    
    subgraph "_replace_dict() Process"
    F["Flatten parameter dictionaries"] --> G["For each parameter in restored model:"]
    G --> H{"Parameter exists\nin current model?"}
    H -- "No" --> I["Skip (log warning)"]
    H -- "Yes" --> J{"Matches skip_regex?"}
    J -- "Yes" --> K["Skip (log info)"]
    J -- "No" --> L["Copy parameter to current model"]
    end
```

Sources: [scenic/train_lib/pretrain_utils.py:84-134](), [scenic/train_lib/pretrain_utils.py:36-81]()

## Using OWL-ViT Pretrained Models

OWL-ViT (Open-Vocabulary Object Detection with Vision Transformers) is one of the well-documented pretrained models available in Scenic. It allows for open-vocabulary object detection and one-shot object detection.

### Available OWL-ViT Models

Scenic provides multiple OWL-ViT variants with different backbones and training approaches:

| Model | LVIS AP | LVIS APr | Description |
|:---|:---:|:---:|:---|
| OWLv1 CLIP ViT-B/32 | 19.3 | 16.9 | Original OWL-ViT with CLIP ViT-B/32 backbone |
| OWLv1 CLIP ViT-B/16 | 20.8 | 17.1 | Original OWL-ViT with CLIP ViT-B/16 backbone |
| OWLv1 CLIP ViT-L/14 | 34.6 | 31.2 | Original OWL-ViT with CLIP ViT-L/14 backbone |
| OWLv2 CLIP B/16 ST+FT | 41.4 | 36.2 | OWL-ViT v2 with self-training and fine-tuning |
| OWLv2 CLIP L/14 ST+FT | 48.8 | 44.0 | OWL-ViT v2 with self-training and fine-tuning |

Sources: [scenic/projects/owl_vit/README.md:54-113]()

### Loading an OWL-ViT Model

The following example demonstrates how to load an OWL-ViT model and use it for inference:

```python
import jax
import numpy as np
from scenic.projects.owl_vit import configs
from scenic.projects.owl_vit import models

# Choose a configuration
config = configs.owl_v2_clip_b16.get_config(init_mode='canonical_checkpoint')

# Create the model
module = models.TextZeroShotDetectionModule(
    body_configs=config.model.body,
    normalize=config.model.normalize,
    box_bias=config.model.box_bias)

# Load variables from checkpoint
variables = module.load_variables(config.init_from.checkpoint_path)
```

```mermaid
flowchart TD
    A["Choose configuration"] --> B["Initialize model module"]
    B --> C["Load variables from checkpoint"]
    C --> D["Preprocess input image"]
    D --> E["Tokenize text queries"]
    E --> F["Apply model to get predictions"]
    
    subgraph "Model Architecture"
    G["TextZeroShotDetectionModule"] --> H1["Image Encoder\n(CLIP Vision Transformer)"]
    G --> H2["Text Encoder\n(CLIP Text Transformer)"]
    G --> H3["Detection Heads"]
    H3 --> I1["Class Predictor"]
    H3 --> I2["Box Predictor"]
    end
```

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb:102-155](), [scenic/projects/owl_vit/README.md:133-137]()

### Inference with OWL-ViT

After loading the model, you can use it for text-conditioned or image-conditioned object detection:

```python
# Prepare an image
image = preprocess_image(input_image)

# For text-conditioned detection
text_queries = ['face', 'rocket', 'nasa badge']
tokenized_queries = np.array([
    module.tokenize(q, config.dataset_configs.max_query_length)
    for q in text_queries
])

# Get predictions
predictions = module.apply(
    variables,
    image[None, ...],  # Add batch dimension
    tokenized_queries[None, ...],  # Add batch dimension
    train=False
)
```

The predictions include bounding boxes, class predictions, and prediction scores that can be used to visualize the detected objects.

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_minimal_example.ipynb:228-329](), [scenic/projects/owl_vit/README.md:121-127]()

## Converting Models to TensorFlow

For deployment or integration with TensorFlow-based systems, Scenic models can be converted to TensorFlow's SavedModel format.

### Example: Converting OWL-ViT to TensorFlow

```python
import tensorflow as tf
from scenic.common_lib import export_utils

# Define a prediction function
def predict_fn(variables, inputs):
    if set(inputs.keys()) == {'images', 'tokenized_queries'}:
        # End-to-end prediction
        return module.apply(
            variables, 
            inputs['images'], 
            inputs['tokenized_queries'], 
            train=False)
    elif set(inputs.keys()) == {'images'}:
        # Image embeddings only
        return module.apply(
            variables, 
            inputs['images'], 
            train=False, 
            method=module.image_embedder)
    # ... additional signatures ...

# Export the model
export_utils.convert_and_save_model(
    predict_fn,
    variables,
    model_dir='/path/to/save',
    input_signatures=[...],  # Specify input signatures
    polymorphic_shapes='(batch, ...)'  # For variable batch sizes
)
```

This allows you to use the model with TensorFlow Serving or in environments where JAX may not be available.

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_Export_JAX_model_to_TensorFlow_SavedModel.ipynb:359-421](), [scenic/projects/owl_vit/README.md:128-130]()

## Fine-tuning Pretrained Models

Scenic enables fine-tuning pretrained models on new datasets through its optimizer and training utilities.

### Setting Up for Fine-tuning

To fine-tune a pretrained model:

1. Load the pretrained checkpoint
2. Initialize your model with the pretrained weights
3. Configure the optimizer with appropriate settings for fine-tuning
4. Run the training loop with your new dataset

```python
from scenic.train_lib import optimizers, pretrain_utils

# 1. Load pretrained checkpoint
pretrained_state = pretrain_utils.restore_pretrained_checkpoint(
    checkpoint_path='/path/to/pretrained',
    assert_exist=True
)

# 2. Initialize model with pretrained weights
train_state = pretrain_utils.init_from_pretrain_state(
    train_state=current_model_state,
    pretrain_state=pretrained_state,
    # Optionally specify which parameters to freeze or skip
    skip_regex='decoder/.*'  # Skip updating decoder parameters
)

# 3. Configure optimizer for fine-tuning
optimizer_config = ml_collections.ConfigDict()
optimizer_config.optimizer = 'adam'
optimizer_config.learning_rate = 0.0001  # Lower learning rate for fine-tuning
optimizer_config.weight_decay = 0.0001
optimizer_config.freeze_params_reg_exp = 'encoder/.*'  # Freeze encoder params

# Get the optimizer
optimizer = optimizers.get_optimizer(
    optimizer_config, 
    learning_rate_fn,
    train_state.params
)
```

```mermaid
flowchart TD
    A["Pretrained Checkpoint"] --> B["Initialize Model with Pretrained Weights"]
    B --> C["Configure Fine-tuning Optimizer"]
    C --> D["Select Parameters to Freeze"]
    D --> E["Set Lower Learning Rate"]
    E --> F["Train on New Dataset"]
    
    subgraph "Parameter Freezing Options"
    G["freeze_params_reg_exp"] --> G1["Optional regex to select frozen parameters"]
    H["skip_scale_and_bias_regularization"] --> H1["Skip weight decay for bias and scaling"]
    end
```

Sources: [scenic/train_lib/optimizers.py:43-163](), [scenic/projects/owl_vit/README.md:177-180]()

### Freezing Parameters During Fine-tuning

Scenic provides utilities to selectively freeze parts of the model during fine-tuning:

```python
# Freeze encoder parameters using a regex pattern
optimizer_config.freeze_params_reg_exp = 'encoder/.*'

# Skip weight decay for bias parameters
optimizer_config.skip_scale_and_bias_regularization = True
```

The `freeze_params_reg_exp` option specifies a regular expression pattern to match parameter names that should be frozen (not updated during training). The `skip_scale_and_bias_regularization` option prevents weight decay from being applied to scale and bias parameters.

Sources: [scenic/train_lib/optimizers.py:124-162](), [scenic/train_lib/tests/test_optimizers.py:147-185]()

## Interactive Exploration

For exploratory use of pretrained models, Scenic provides several interactive notebooks. For example, the OWL-ViT Inference Playground notebook allows you to interactively query the model with text prompts or example images.

```python
# Load and initialize the model
config = configs.owl_v2_clip_b16.get_config(init_mode='canonical_checkpoint')
module = models.TextZeroShotDetectionModule(
    body_configs=config.model.body,
    normalize=config.model.normalize,
    box_bias=config.model.box_bias)
variables = module.load_variables(config.init_from.checkpoint_path)
model = inference.Model(config, module, variables)

# Perform text-conditioned detection
image = images[IMAGE_ID]
_, _, boxes = model.embed_image(image)
interactive.register_text_input_callback(model, image, colab_output)
```

These notebooks provide a user-friendly way to explore model capabilities without writing extensive code.

Sources: [scenic/projects/owl_vit/notebooks/OWL_ViT_inference_playground.ipynb:113-120](), [scenic/projects/owl_vit/notebooks/OWL_ViT_inference_playground.ipynb:196-198]()

## Advanced Usage with Other Models

While OWL-ViT is well-documented, Scenic contains other pretrained models that follow similar patterns for loading and using pretrained weights.

For example, in AV-MAE (Audio-Visual Masked Autoencoder) and UnLoc (Unified Localization) projects, there are specialized functions for initializing from pretrained checkpoints:

```python
# UnLoc example
from scenic.projects.unloc import train_utils as unloc_train_utils

# Initialize the video encoder from a CLIP checkpoint
train_state = unloc_train_utils.init_video_encoder_from_clip_checkpoint(
    config, train_state, modality_name='video')

# Initialize the text encoder from a CLIP checkpoint
train_state = unloc_train_utils.init_text_encoder_from_clip_checkpoint(
    config, train_state)
```

Each project may have specialized utilities tailored to their architecture and pretrained model formats.

Sources: [scenic/projects/unloc/train_utils.py:224-262](), [scenic/projects/av_mae/trainer_multimodal.py:54-113]()

## Conclusion

Using pretrained models in Scenic involves loading the model checkpoint, initializing your model with the pretrained weights, and then using the model for inference or fine-tuning. The library provides utilities that handle the complexities of parameter loading, mapping between different model structures, and converting between different formats.

For specific models like OWL-ViT, the process is streamlined with dedicated configurations and example notebooks that demonstrate how to use these models for tasks like open-vocabulary object detection.