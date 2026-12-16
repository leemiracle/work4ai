<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/scenic · page 1 Overview · fetched 2026-11-24 -->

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

