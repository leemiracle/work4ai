<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 3 Core Systems · fetched 2026-11-24 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam_jax/train.py](sam_jax/train.py)

</details>



This document provides an overview of the main system components and their interactions within the SAM (Sharpness-Aware Minimization) framework. It covers the high-level architecture, component relationships, and data flow patterns that enable SAM's novel optimization approach for improving model generalization.

For detailed implementation of the training workflow, see [Training Pipeline](#3.1). For specifics on the SAM optimization algorithm, see [SAM Optimization Algorithm](#3.2). For model architecture details, see [Model Architectures](#3.3). For dataset processing specifics, see [Dataset Processing](#3.4).

## System Architecture Overview

The SAM framework is built around a modular architecture with four primary systems that work together to implement sharpness-aware optimization:

### Core System Components

```mermaid
graph TB
    subgraph "Entry Point"
        A["sam_jax/train.py<br/>main()"]
    end
    
    subgraph "Training System"
        B["sam_jax/training_utils/<br/>flax_training.py"]
        B1["flax_training.train()"]
        B2["flax_training.create_optimizer()"]
    end
    
    subgraph "Model Loading System"
        C["sam_jax/models/<br/>load_model.py"]
        C1["load_model.get_model()"]
        D["sam_jax/imagenet_models/<br/>load_model.py"]
        D1["load_imagenet_model.get_model()"]
        E["sam_jax/efficientnet/<br/>efficientnet.py"]
        E1["MODEL_CONFIGS"]
        E2["name_to_image_size()"]
    end
    
    subgraph "Dataset System"
        F["sam_jax/datasets/<br/>dataset_source.py"]
        F1["dataset_source_lib.Cifar10"]
        F2["dataset_source_lib.Cifar100"]
        F3["dataset_source_lib.SVHN"]
        F4["dataset_source_lib.FashionMnist"]
        G["sam_jax/datasets/<br/>dataset_source_imagenet.py"]
        G1["dataset_source_imagenet.Imagenet"]
    end
    
    subgraph "Configuration System"
        H["FLAGS"]
        H1["dataset"]
        H2["model_name"]
        H3["sam_rho"]
        H4["image_level_augmentations"]
        H5["batch_level_augmentations"]
    end
    
    A --> B1
    A --> C1
    A --> D1
    A --> F1
    A --> F2
    A --> F3
    A --> F4
    A --> G1
    
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    E --> E1
    E --> E2
    F --> F1
    F --> F2
    F --> F3
    F --> F4
    G --> G1
    
    H --> H1
    H --> H2
    H --> H3
    H --> H4
    H --> H5
    
    H1 --> F
    H1 --> G
    H2 --> C
    H2 --> D
    H2 --> E
    H3 --> B
    H4 --> F
    H4 --> G
    H5 --> F
```

**Sources:** [sam_jax/train.py:1-178](), [README.md:17-89]()

## Component Interaction Flow

The following diagram shows how the core systems interact during a typical training session, from configuration parsing through model training:

### Training Orchestration Flow

```mermaid
graph TD
    A["main() entry point"] --> B["tf.enable_v2_behavior()"]
    B --> C["jax.local_device_count()"]
    C --> D["FLAGS configuration parsing"]
    
    D --> E{Dataset Selection}
    E -->|"FLAGS.dataset == 'cifar10'"| F["dataset_source_lib.Cifar10()"]
    E -->|"FLAGS.dataset == 'cifar100'"| G["dataset_source_lib.Cifar100()"]
    E -->|"FLAGS.dataset == 'svhn'"| H["dataset_source_lib.SVHN()"]
    E -->|"FLAGS.dataset == 'fashion_mnist'"| I["dataset_source_lib.FashionMnist()"]
    E -->|"FLAGS.dataset == 'imagenet'"| J["dataset_source_imagenet.Imagenet()"]
    
    F --> K["Dataset Configuration"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L{Model Loading Strategy}
    L -->|"try"| M["load_imagenet_model.get_model()"]
    L -->|"except ModelNameError"| N["load_model.get_model()"]
    
    M --> O["Model and State Objects"]
    N --> O
    
    O --> P["flax_training.create_optimizer()"]
    P --> Q["flax_training.train()"]
    
    Q --> R["Training Loop with SAM"]
    R --> S["Output Directory with Results"]
```

**Sources:** [sam_jax/train.py:70-173]()

## Data Flow Architecture

The system processes data through a series of transformations from raw datasets to trained models:

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        A1["Raw CIFAR-10/100"]
        A2["Raw SVHN"]
        A3["Raw Fashion-MNIST"]
        A4["Raw ImageNet"]
    end
    
    subgraph "Dataset Source Layer"
        B1["dataset_source_lib.Cifar10"]
        B2["dataset_source_lib.Cifar100"]
        B3["dataset_source_lib.SVHN"]
        B4["dataset_source_lib.FashionMnist"]
        B5["dataset_source_imagenet.Imagenet"]
    end
    
    subgraph "Augmentation Processing"
        C1["FLAGS.image_level_augmentations"]
        C2["FLAGS.batch_level_augmentations"]
        C3["batch_size // jax.host_count()"]
    end
    
    subgraph "Model Processing"
        D1["Model Architecture"]
        D2["State Initialization"]
        D3["Optimizer Creation"]
    end
    
    subgraph "Training Engine"
        E1["flax_training.train()"]
        E2["SAM Optimization Loop"]
    end
    
    subgraph "Outputs"
        F1["Trained Model Checkpoints"]
        F2["TensorBoard Logs"]
        F3["Training Metrics"]
    end
    
    A1 --> B1
    A2 --> B3
    A3 --> B4
    A4 --> B5
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    B4 --> C1
    B5 --> C1
    
    C1 --> C2
    C2 --> C3
    
    C3 --> D1
    D1 --> D2
    D2 --> D3
    
    D3 --> E1
    E1 --> E2
    
    E2 --> F1
    E2 --> F2
    E2 --> F3
```

**Sources:** [sam_jax/train.py:108-142](), [sam_jax/train.py:159-172]()

## Configuration and Control System

The SAM framework uses a comprehensive flag-based configuration system that controls all aspects of training:

### Configuration Parameters

| Parameter Category | Flag Name | Purpose | Code Reference |
|-------------------|-----------|---------|----------------|
| Dataset Selection | `FLAGS.dataset` | Selects training dataset | [sam_jax/train.py:35-39]() |
| Model Architecture | `FLAGS.model_name` | Selects model architecture | [sam_jax/train.py:40-43]() |
| Training Duration | `FLAGS.num_epochs` | Controls training length | [sam_jax/train.py:44-45]() |
| Batch Configuration | `FLAGS.batch_size` | Sets global batch size | [sam_jax/train.py:46-50]() |
| Output Management | `FLAGS.output_dir` | Defines output directory | [sam_jax/train.py:51-53]() |
| Data Augmentation | `FLAGS.image_level_augmentations` | Image-level augmentation strategy | [sam_jax/train.py:54-63]() |
| Batch Augmentation | `FLAGS.batch_level_augmentations` | Batch-level augmentation strategy | [sam_jax/train.py:64-67]() |
| SAM Parameter | `FLAGS.sam_rho` | SAM perturbation radius | Referenced in training utils |

### System Initialization Flow

```mermaid
graph TD
    A["Application Start"] --> B["tf.enable_v2_behavior()"]
    B --> C["tf.config.experimental.set_visible_devices()"]
    C --> D["jax.random.bernoulli hardware optimization"]
    
    D --> E["Output Directory Construction"]
    E --> F["output_dir_suffix creation<br/>lr_wd_rho_seed pattern"]
    F --> G["gfile.makedirs(output_dir)"]
    
    G --> H["Device Configuration"]
    H --> I["jax.local_device_count()"]
    I --> J["jax.host_count()"]
    J --> K["local_batch_size calculation"]
    
    K --> L["Dataset Source Instantiation"]
    L --> M["Model Loading Strategy"]
    M --> N["Optimizer Creation"]
    N --> O["Training Execution"]
```

**Sources:** [sam_jax/train.py:72-106](), [sam_jax/train.py:86-96]()

## System Dependencies and Integration

The SAM framework integrates with several key external libraries and follows specific architectural patterns:

### Core Dependencies

- **JAX/Flax**: Primary computation and neural network framework
- **TensorFlow**: Data pipeline and preprocessing  
- **NumPy**: Numerical operations
- **Abseil**: Command-line flag management and logging

### Key Integration Points

1. **JAX Device Management**: Multi-device training support through `jax.local_device_count()` and `jax.host_count()`
2. **Flax Model State**: State management through Flax's functional approach
3. **TensorFlow Data Pipeline**: Input preprocessing while avoiding GPU memory allocation
4. **Absl Flags**: Comprehensive configuration management system

**Sources:** [sam_jax/train.py:17-31](), [sam_jax/train.py:101-106]()

---

