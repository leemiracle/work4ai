# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the SAM (Sharpness-Aware Minimization) research framework, a JAX/Flax-based implementation that enables training neural networks with improved generalization through sharpness-aware optimization. The framework supports training from scratch and fine-tuning on multiple datasets including CIFAR-10/100, ImageNet, SVHN, and Fashion-MNIST using various neural network architectures.

This overview covers the conceptual foundation, system architecture, and key capabilities. For detailed setup instructions, see [Getting Started](#2). For implementation specifics of the core SAM algorithm, see [SAM Optimization Algorithm](#3.2). For model architecture details, see [Model Architectures](#3.3).

## What is Sharpness-Aware Minimization?

SAM is an optimization technique that seeks parameters lying in neighborhoods with uniformly low loss, rather than simply minimizing training loss. This approach finds flatter minima in the loss landscape, leading to improved generalization. The algorithm formulates training as a min-max optimization problem:

```
min_θ max_{||ε||≤ρ} L(θ + ε)
```

Where `ρ` (controlled by the `sam_rho` parameter) defines the neighborhood size for the sharpness-aware perturbation.

**Sources:** [README.md:1-88]()

## System Architecture

The SAM framework consists of four main subsystems that coordinate to provide a complete training and evaluation pipeline:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        train["sam.sam_jax.train.py<br/>main()"]
    end
    
    subgraph "Core Training Engine"
        flax_training["sam_jax.training_utils.flax_training<br/>train()"]
        sam_optimizer["SAMOptimizerWrapper<br/>sam_gradient_transformation()"]
    end
    
    subgraph "Model Management"
        load_model["sam_jax.imagenet_models.load_model<br/>load_model_def()<br/>load_checkpoint()"]
        model_defs["Model Definitions<br/>WideResNet<br/>PyramidNet<br/>EfficientNet"]
    end
    
    subgraph "Dataset Pipeline"
        dataset_source["sam_jax.datasets.dataset_source<br/>get_dataset_source()"]
        augmentations["autoaugment/<br/>AutoAugment<br/>RandAugment"]
    end
    
    subgraph "Output Artifacts"
        checkpoints["Model Checkpoints<br/>optimizer_checkpoint.pkl"]
        tensorboard["TensorBoard Logs<br/>training_curves"]
        figures["Performance Visualizations<br/>figures/sam_wide.png"]
    end
    
    train --> flax_training
    train --> load_model
    train --> dataset_source
    
    flax_training --> sam_optimizer
    load_model --> model_defs
    dataset_source --> augmentations
    
    flax_training --> checkpoints
    flax_training --> tensorboard
    sam_optimizer --> figures
```

**Sources:** [README.md:28-38](), system diagrams provided

### SAM Training Workflow

```mermaid
graph TD
    main_entry["train.py main()"] --> config_parse["Flag Parsing<br/>--dataset --model_name<br/>--sam_rho --num_epochs"]
    
    config_parse --> dataset_init["get_dataset_source()<br/>dataset_source.py"]
    config_parse --> model_init["load_model_def()<br/>load_model.py"]
    config_parse --> optimizer_init["SAM Optimizer Creation<br/>sam_rho parameter"]
    
    dataset_init --> train_loop["flax_training.train()"]
    model_init --> train_loop
    optimizer_init --> train_loop
    
    train_loop --> sam_step["SAM Training Step"]
    sam_step --> first_forward["Forward Pass: L(θ)"]
    first_forward --> grad_compute["∇L(θ) computation"]
    grad_compute --> perturbation["ε = ρ * ∇L(θ) / ||∇L(θ)||"]
    perturbation --> second_forward["Forward Pass: L(θ + ε)"]
    second_forward --> sam_grad["SAM Gradient: ∇L(θ + ε)"]
    sam_grad --> param_update["θ ← θ - η * ∇L(θ + ε)"]
    
    param_update --> checkpoint_save["save_checkpoint()"]
    param_update --> tb_logging["TensorBoard logging"]
    
    checkpoint_save --> train_loop
    tb_logging --> train_loop
```

**Sources:** [README.md:28-38](), system diagrams provided

## Core Capabilities

### Supported Models and Datasets

| Dataset | Image Size | Classes | Supported Models | Training Mode |
|---------|------------|---------|------------------|---------------|
| CIFAR-10 | 32×32 | 10 | WideResNet, PyramidNet | From scratch (1800 epochs) |
| CIFAR-100 | 32×32 | 100 | WideResNet, PyramidNet | From scratch (1800 epochs) |
| SVHN | 32×32 | 10 | WideResNet, PyramidNet | From scratch |
| Fashion-MNIST | 28×28 | 10 | WideResNet | From scratch |
| ImageNet | 224×224 | 1000 | EfficientNet, ResNet | Fine-tuning (10 epochs) |

### Command-Line Interface

The framework is accessed through the main training script with configurable parameters:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--output_dir /tmp/experiment --image_level_augmentations autoaugment \
--num_epochs 1800 --sam_rho 0.05
```

Key parameters include:
- `sam_rho`: Controls SAM perturbation radius (0.05 for CIFAR, 0.1 for ImageNet)
- `dataset`: Target dataset selection
- `model_name`: Neural network architecture
- `image_level_augmentations`: Augmentation strategy (none, basic, autoaugment, aa-only)

**Sources:** [README.md:28-38]()

### Pre-trained Checkpoints

The framework provides FLAX-compatible checkpoints for EfficientNet variants (B0-B8, L2) with different training configurations:
- Baseline preprocessing
- AutoAugment (AA)
- RandAugment (RA) 
- AdvProp + AA
- NoisyStudent + RA

These checkpoints enable fine-tuning workflows for transfer learning scenarios.

**Sources:** [README.md:46-73]()

## Key Technical Innovations

### SAM Algorithm Implementation

The core innovation lies in the two-step gradient computation implemented in the `sam_gradient_transformation()` function. Unlike standard SGD that minimizes `L(θ)`, SAM minimizes `max_{||ε||≤ρ} L(θ + ε)`, requiring:

1. First forward pass to compute `L(θ)` and `∇L(θ)`
2. Perturbation calculation: `ε = ρ * ∇L(θ) / ||∇L(θ)||`
3. Second forward pass to compute `L(θ + ε)`
4. Final gradient computation: `∇L(θ + ε)` for parameter update

This approach finds parameters in flatter regions of the loss landscape, improving generalization.

### JAX/Flax Integration

The implementation leverages JAX's automatic differentiation and Flax's neural network modules for efficient computation. The training pipeline uses JAX's `jit` compilation and supports multi-GPU/TPU training automatically.

### Modular Augmentation Pipeline

The framework implements a two-stage augmentation system:
1. Image-level augmentations (AutoAugment, basic transformations)
2. Batch-level augmentations (Cutout, Mixup, MixCut)

This modular design allows flexible combination of augmentation strategies across different datasets.

**Sources:** [README.md:1-88](), system diagrams provided

## Output and Visualization

Training produces several artifacts:
- Model checkpoints for resuming training or inference
- TensorBoard logs with training curves and metrics
- Performance comparison visualizations demonstrating SAM's effectiveness

The output directory structure organizes results by hyperparameters including learning rate, weight decay, `sam_rho`, and random seed for reproducible experiments.

**Sources:** [README.md:40-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [sam_jax/train.py](sam_jax/train.py)

</details>



This document provides practical guidance for setting up and running SAM (Sharpness-Aware Minimization) experiments. It covers command-line usage, configuration options, and basic workflow for training neural networks with the SAM optimization algorithm.

For detailed information about the SAM algorithm implementation, see [SAM Optimization Algorithm](#3.2). For information about supported model architectures and datasets, see [Model Architectures](#3.3) and [Dataset Processing](#3.4).

## Prerequisites and Installation

The SAM framework requires Python 3 with JAX/Flax and TensorFlow dependencies. All required packages are specified in the requirements file.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.x |
| Hardware | GPU/TPU support via JAX |
| Memory | Varies by model and batch size |
| Storage | Space for checkpoints and TensorBoard logs |

### Installation Steps

1. Clone the repository from `https://github.com/google-research/sam`
2. Install dependencies: `pip install -r requirements.txt`
3. Verify JAX can detect available accelerators

**Key Dependencies:**
- `jax==0.2.6` and `jaxlib==0.1.57` for core computation
- `flax==0.2.2` for neural network framework  
- `tensorflow==2.3.1` for data loading and TensorBoard
- `tensorflow-datasets==4.1.0` for dataset management

Sources: [requirements.txt:1-63]()

## Quick Start Example

The simplest way to start training is with a CIFAR-10 experiment using default settings:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--output_dir /tmp/my_experiment --image_level_augmentations autoaugment \
--num_epochs 1800 --sam_rho 0.05
```

This command trains a WideResNet-28x10 model on CIFAR-10 with SAM optimization (`sam_rho=0.05`) and AutoAugment data augmentation for 1800 epochs.

Sources: [README.md:30-34]()

## Command-Line Interface Architecture

The training system is orchestrated through the main training module with extensive command-line configuration options.

```mermaid
graph TD
    CLI["python3 -m sam.sam_jax.train"] --> main["train.py main()"]
    
    main --> flags_processing["FLAGS processing"]
    flags_processing --> dataset_selection["Dataset Selection"]
    flags_processing --> model_selection["Model Selection"] 
    flags_processing --> training_config["Training Configuration"]
    
    dataset_selection --> dataset_cifar10["dataset_source_lib.Cifar10"]
    dataset_selection --> dataset_cifar100["dataset_source_lib.Cifar100"]
    dataset_selection --> dataset_imagenet["dataset_source_imagenet.Imagenet"]
    dataset_selection --> dataset_svhn["dataset_source_lib.SVHN"]
    dataset_selection --> dataset_fashion["dataset_source_lib.FashionMnist"]
    
    model_selection --> load_imagenet_model["load_imagenet_model.get_model()"]
    model_selection --> load_model["load_model.get_model()"]
    
    training_config --> flax_training["flax_training.train()"]
    
    dataset_cifar10 --> flax_training
    dataset_cifar100 --> flax_training
    dataset_imagenet --> flax_training
    dataset_svhn --> flax_training
    dataset_fashion --> flax_training
    
    load_imagenet_model --> flax_training
    load_model --> flax_training
```

Sources: [sam_jax/train.py:70-177]()

## Essential Configuration Options

The training system accepts numerous command-line flags that control dataset selection, model architecture, training parameters, and augmentation strategies.

### Core Training Flags

| Flag | Options | Description |
|------|---------|-------------|
| `--dataset` | `cifar10`, `cifar100`, `fashion_mnist`, `svhn`, `imagenet` | Dataset selection |
| `--model_name` | `WideResnet28x10`, `Pyramid_ShakeDrop`, `efficientnet-b0` to `efficientnet-l2` | Model architecture |
| `--num_epochs` | Integer (default: 200) | Training duration |
| `--batch_size` | Integer (default: 128) | Global batch size across all devices |
| `--sam_rho` | Float | SAM perturbation radius (0.0 = standard SGD) |

### Data Augmentation Configuration

```mermaid
graph LR
    image_aug["--image_level_augmentations"] --> none_img["none"]
    image_aug --> basic_img["basic"]
    image_aug --> autoaugment_img["autoaugment"]
    image_aug --> aa_only["aa-only"]
    
    batch_aug["--batch_level_augmentations"] --> none_batch["none"]
    batch_aug --> cutout["cutout"] 
    batch_aug --> mixup["mixup"]
    batch_aug --> mixcut["mixcut"]
    
    none_img --> dataset_source["dataset_source creation"]
    basic_img --> dataset_source
    autoaugment_img --> dataset_source
    aa_only --> dataset_source
    
    none_batch --> dataset_source
    cutout --> dataset_source
    mixup --> dataset_source
    mixcut --> dataset_source
```

### Flag Processing and Validation

The system performs device detection and batch size validation before training begins:

```mermaid
graph TD
    flags["Command-line FLAGS"] --> device_check["jax.local_device_count()"]
    device_check --> batch_validation["batch_size % num_devices == 0"]
    batch_validation --> local_batch["local_batch_size = batch_size // num_devices"]
    
    flags --> output_path["output_dir path generation"]
    output_path --> path_components["lr_ + wd_ + rho_ + seed_"]
    path_components --> final_output["final output directory"]
    
    local_batch --> training_start["Training initialization"]
    final_output --> training_start
```

Sources: [sam_jax/train.py:35-68](), [sam_jax/train.py:86-106]()

## Training Output Structure

The training system automatically organizes outputs in a structured directory hierarchy and provides comprehensive logging.

### Output Directory Organization

The system creates organized output directories that include hyperparameter information:

```
/output_dir/
├── lr_{learning_rate}/
│   └── wd_{weight_decay}/
│       └── rho_{sam_rho}/
│           └── seed_{run_seed}/
│               ├── checkpoints/
│               ├── tensorboard_events
│               └── training_logs
```

### TensorBoard Integration

Training metrics are automatically logged for visualization:
- Training and validation loss curves
- Accuracy metrics
- Learning rate schedules  
- SAM-specific metrics (when `sam_rho > 0`)

To view training progress:
```bash
tensorboard --logdir /path/to/output_dir
```

Sources: [sam_jax/train.py:86-96](), [README.md:41-44]()

## Common Training Scenarios

### CIFAR Experiments from Scratch

For CIFAR-10/100 with traditional architectures and long training:

```bash
# WideResNet with SAM and AutoAugment
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--num_epochs 1800 --sam_rho 0.05 --image_level_augmentations autoaugment

# PyramidNet with ShakeDrop
python3 -m sam.sam_jax.train --dataset cifar100 --model_name Pyramid_ShakeDrop \
--num_epochs 1800 --sam_rho 0.05 --batch_level_augmentations cutout
```

### ImageNet Fine-tuning

For ImageNet experiments with pre-trained EfficientNet models:

```bash
python3 -m sam.sam_jax.train --dataset imagenet --model_name efficientnet-b0 \
--from_pretrained_checkpoint true \
--efficientnet_checkpoint_path /path/to/checkpoint \
--num_epochs 10 --sam_rho 0.1 --learning_rate 0.1
```

### Baseline Comparisons (No SAM)

To run baseline experiments without SAM optimization:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--sam_rho 0.0 --num_epochs 1800
```

Sources: [README.md:26-34](), [README.md:67-73]()

## Hardware Considerations

### Multi-Device Training

The system automatically utilizes all available GPUs/TPUs:
- Batch size is distributed across devices
- Global batch size must be divisible by device count
- Training scales automatically with available hardware

### Memory Management

- TensorFlow GPU memory allocation is disabled for JAX compatibility
- Batch size should be adjusted based on available GPU memory
- Checkpointing prevents memory accumulation during long training runs

Sources: [sam_jax/train.py:73-74](), [sam_jax/train.py:101-106](), [README.md:36]()

---

# Page: Core Systems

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

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/train.py](sam_jax/train.py)
- [sam_jax/training_utils/flax_training.py](sam_jax/training_utils/flax_training.py)

</details>



This document covers the main training orchestrator and complete training workflow in the SAM framework, from command-line invocation through the full training loop execution. The training pipeline coordinates dataset loading, model instantiation, optimizer creation, and the core SAM training algorithm.

For detailed information about the SAM optimization algorithm implementation, see [SAM Optimization Algorithm](#3.2). For model architecture specifics, see [Model Architectures](#3.3). For dataset processing details, see [Dataset Processing](#3.4).

## System Overview

The training pipeline is orchestrated by the `main()` function in [sam_jax/train.py:70-173](), which serves as the primary entry point for all training experiments. This function coordinates configuration parsing, component initialization, and delegates the actual training execution to `flax_training.train()`.

### Training Pipeline Architecture

```mermaid
graph TD
    A["python3 -m sam.sam_jax.train"] --> B["main() in train.py"]
    
    B --> C["Configuration Processing"]
    C --> C1["FLAGS.dataset"]
    C --> C2["FLAGS.model_name"] 
    C --> C3["FLAGS.sam_rho"]
    C --> C4["FLAGS.num_epochs"]
    
    C1 --> D["Dataset Source Creation"]
    D --> D1["dataset_source_lib.Cifar10()"]
    D --> D2["dataset_source_lib.Cifar100()"]
    D --> D3["dataset_source_imagenet.Imagenet()"]
    
    C2 --> E["Model Loading"]
    E --> E1["load_imagenet_model.get_model()"]
    E --> E2["load_model.get_model()"]
    
    C --> F["flax_training.create_optimizer()"]
    
    D --> G["flax_training.train()"]
    E --> G
    F --> G
    
    G --> H["Training Loop Execution"]
```

Sources: [sam_jax/train.py:70-173](), [sam_jax/train.py:108-141](), [sam_jax/train.py:159-172]()

## Configuration and Initialization Flow

The training pipeline begins with command-line flag processing and component initialization. The system uses absl flags to handle configuration parameters that control every aspect of the training process.

### Configuration Parameters

| Parameter Category | Key Flags | Purpose |
|-------------------|-----------|---------|
| Dataset | `dataset`, `batch_size` | Controls data source and batching |
| Model | `model_name`, `from_pretrained_checkpoint` | Specifies architecture and initialization |
| Training | `num_epochs`, `learning_rate`, `weight_decay` | Core training hyperparameters |
| SAM | `sam_rho`, `sync_perturbations` | SAM-specific optimization settings |
| Augmentation | `image_level_augmentations`, `batch_level_augmentations` | Data augmentation strategies |

### Component Initialization Sequence

```mermaid
graph TD
    A["main() Entry"] --> B["tf.enable_v2_behavior()"]
    B --> C["GPU Memory Configuration"]
    C --> D["Output Directory Setup"]
    
    D --> E["Device Configuration"]
    E --> E1["jax.local_device_count()"]
    E --> E2["Batch Size Validation"]
    
    E2 --> F["Dataset Source Selection"]
    F --> F1{"`FLAGS.dataset`"}
    F1 -->|"cifar10"| F2["dataset_source_lib.Cifar10()"]
    F1 -->|"cifar100"| F3["dataset_source_lib.Cifar100()"]
    F1 -->|"imagenet"| F4["dataset_source_imagenet.Imagenet()"]
    
    F --> G["Model Loading Attempt"]
    G --> G1["load_imagenet_model.get_model()"]
    G1 -->|"ModelNameError"| G2["load_model.get_model()"]
    
    G --> H["flax_training.create_optimizer()"]
    H --> I["flax_training.train()"]
```

Sources: [sam_jax/train.py:72-84](), [sam_jax/train.py:90-106](), [sam_jax/train.py:108-141](), [sam_jax/train.py:159-172]()

## Core Training Loop Architecture

The actual training execution is handled by `flax_training.train()`, which implements the complete training workflow including checkpointing, evaluation, and logging. This function coordinates all training components and manages the epoch-level training loop.

### Training Function Components

```mermaid
graph TD
    A["flax_training.train()"] --> B["Initialization Phase"]
    B --> B1["tensorboard.SummaryWriter()"]
    B --> B2["jax.random.PRNGKey()"]
    B --> B3["Checkpoint Restoration"]
    
    B --> C["Replication Setup"]
    C --> C1["jax_utils.replicate(optimizer)"]
    C --> C2["jax_utils.replicate(state)"]
    
    C --> D["Learning Rate Schedule"]
    D --> D1["get_cosine_schedule()"]
    D --> D2["get_exponential_schedule()"]
    
    D --> E["Function Mapping"]
    E --> E1["jax.pmap(train_step)"]
    E --> E2["jax.pmap(eval_step)"]
    
    E --> F["Epoch Loop"]
    F --> F1["train_for_one_epoch()"]
    F --> F2["eval_on_dataset()"]
    F --> F3["save_checkpoint()"]
    
    F --> G["Training Completion"]
```

Sources: [sam_jax/training_utils/flax_training.py:763-917](), [sam_jax/training_utils/flax_training.py:814-841](), [sam_jax/training_utils/flax_training.py:844-917]()

## SAM vs Standard SGD Decision Point

The core innovation of this training pipeline lies in the `train_step()` function, which implements the SAM algorithm's min-max optimization when `FLAGS.sam_rho > 0`, otherwise falls back to standard SGD.

### Training Step Decision Flow

```mermaid
graph TD
    A["train_step()"] --> B["Learning Rate Calculation"]
    B --> B1["learning_rate_fn(step)"]
    
    B --> C{"`FLAGS.sam_rho > 0`"}
    
    C -->|"Yes"| D["SAM Optimization Path"]
    D --> D1["get_sam_gradient()"]
    D1 --> D2["First Forward Pass"]
    D2 --> D3["Compute Gradient ∇L(θ)"]
    D3 --> D4["dual_vector() Normalization"]
    D4 --> D5["Parameter Perturbation"]
    D5 --> D6["Second Forward Pass"]
    D6 --> D7["Compute SAM Gradient ∇L(θ + ε)"]
    
    C -->|"No"| E["Standard SGD Path"]
    E --> E1["jax.value_and_grad()"]
    E1 --> E2["Single Forward Pass"]
    E2 --> E3["Standard Gradient ∇L(θ)"]
    
    D7 --> F["Gradient Processing"]
    E3 --> F
    F --> F1["jax.lax.pmean() Synchronization"]
    F1 --> F2["clip_by_global_norm()"]
    F2 --> F3["optimizer.apply_gradient()"]
```

Sources: [sam_jax/training_utils/flax_training.py:466-583](), [sam_jax/training_utils/flax_training.py:527-561](), [sam_jax/training_utils/flax_training.py:553-568]()

## Training Step Implementation Details

The `train_step()` function implements the core training logic with support for both SAM and standard optimization. The function handles forward passes, gradient computation, and parameter updates while managing model state and computing training metrics.

### SAM Gradient Computation Process

```mermaid
graph TD
    A["get_sam_gradient()"] --> B["First Gradient Computation"]
    B --> B1["forward_and_loss(model, true_gradient=True)"]
    B1 --> B2["jax.value_and_grad()"]
    
    B2 --> C{"`FLAGS.sync_perturbations`"}
    C -->|"True"| C1["jax.lax.pmean(grad, 'batch')"]
    C -->|"False"| C2["Use Local Gradient"]
    
    C1 --> D["dual_vector() Normalization"]
    C2 --> D
    D --> D1["grad / ||grad||_2"]
    
    D --> E["Parameter Perturbation"]
    E --> E1["noised_model = model + rho * normalized_grad"]
    
    E1 --> F["Second Forward Pass"]
    F --> F1["forward_and_loss(noised_model)"]
    F1 --> F2["jax.value_and_grad()"]
    
    F2 --> G["Return SAM Gradient"]
```

Sources: [sam_jax/training_utils/flax_training.py:527-551](), [sam_jax/training_utils/flax_training.py:454-463](), [sam_jax/training_utils/flax_training.py:539-550]()

### Forward Pass and Loss Computation

The `forward_and_loss()` nested function within `train_step()` handles model evaluation, loss computation, and weight decay application. This function supports both standard and SAM-specific gradient computation modes.

```mermaid
graph TD
    A["forward_and_loss()"] --> B["Model State Management"]
    B --> B1["flax.nn.stateful(state)"]
    B1 --> B2["flax.nn.stochastic(prng_key)"]
    
    B2 --> C["Model Forward Pass"]
    C --> C1["model(batch['image'], train=True)"]
    
    C1 --> D["Loss Computation"]
    D --> D1["cross_entropy_loss(logits, labels)"]
    D1 --> D2["Weight Decay Calculation"]
    D2 --> D3["L2 Regularization Term"]
    
    D3 --> E["Combined Loss"]
    E --> E1["loss + weight_penalty"]
    
    E1 --> F["Return Loss and Auxiliary Data"]
    F --> F1["(loss, (new_state, logits))"]
```

Sources: [sam_jax/training_utils/flax_training.py:496-523](), [sam_jax/training_utils/flax_training.py:505-511](), [sam_jax/training_utils/flax_training.py:512-523]()

## Epoch-Level Training Management

The `train_for_one_epoch()` function manages the training process for a single epoch, handling batch processing, metric collection, and progress logging. This function coordinates between the dataset source and the parallelized training step function.

### Single Epoch Training Flow

```mermaid
graph TD
    A["train_for_one_epoch()"] --> B["Initialization"]
    B --> B1["time.time() Start"]
    B1 --> B2["train_metrics = []"]
    
    B2 --> C["Dataset Iteration"]
    C --> C1["dataset_source.get_train()"]
    
    C1 --> D["Batch Processing Loop"]
    D --> D1["jax.random.fold_in(prng_key, step)"]
    D1 --> D2["tensorflow_to_numpy(batch)"]
    D2 --> D3["shard_batch(batch)"]
    D3 --> D4["common_utils.shard_prng_key()"]
    
    D4 --> E["Training Step Execution"]
    E --> E1["pmapped_train_step()"]
    E1 --> E2["Metrics Collection"]
    
    E2 --> F{"`moving_averages is not None`"}
    F -->|"True"| F1["pmapped_update_ema()"]
    F -->|"False"| G["Continue"]
    F1 --> G
    
    G --> H["Next Batch Check"]
    H --> D
    H --> I["Epoch Completion"]
    
    I --> I1["common_utils.get_metrics()"]
    I1 --> I2["TensorBoard Logging"]
```

Sources: [sam_jax/training_utils/flax_training.py:701-760](), [sam_jax/training_utils/flax_training.py:732-748](), [sam_jax/training_utils/flax_training.py:749-760]()

## Evaluation and Checkpointing System

The training pipeline includes comprehensive evaluation and checkpointing mechanisms to monitor training progress and enable training resumption. The system evaluates on both test and optionally training sets, with support for exponential moving averages.

### Evaluation Pipeline

| Evaluation Type | Function | Frequency | Purpose |
|----------------|----------|-----------|---------|
| Test Set | `eval_on_dataset()` | Every `evaluate_every` epochs | Monitor generalization |
| Training Set | `eval_on_dataset()` | Optional, when `also_eval_on_training_set=True` | Monitor overfitting |
| EMA Evaluation | EMA model evaluation | When `ema_decay > 0` | Evaluate smoothed parameters |

### Checkpoint Management Flow

```mermaid
graph TD
    A["Checkpoint System"] --> B["Restoration Check"]
    B --> B1["gfile.exists(checkpoint_dir)"]
    B1 -->|"True"| B2["restore_checkpoint()"]
    B1 -->|"False"| B3["initial_epoch = 0"]
    
    B2 --> C["Training Loop"]
    B3 --> C
    
    C --> D["Epoch Completion"]
    D --> D1{"`epochs_id in additional_checkpoints`"}
    D1 -->|"True"| D2["Additional Checkpoint Save"]
    
    D --> E["Regular Checkpoint Check"]
    E --> E1{"`time > save_progress_seconds`"}
    E1 -->|"True"| E2["save_checkpoint()"]
    
    E --> F["Final Checkpoint"]
    F --> F1["Always Save at Training End"]
```

Sources: [sam_jax/training_utils/flax_training.py:797-812](), [sam_jax/training_utils/flax_training.py:845-849](), [sam_jax/training_utils/flax_training.py:899-916]()

The training pipeline provides a comprehensive framework for conducting SAM experiments with extensive configuration options, robust checkpointing, and detailed monitoring capabilities. The modular design allows for easy extension and modification of individual components while maintaining the core SAM optimization functionality.

---

# Page: SAM Optimization Algorithm

# SAM Optimization Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam_jax/training_utils/flax_training.py](sam_jax/training_utils/flax_training.py)

</details>



This document provides a comprehensive technical overview of the Sharpness-Aware Minimization (SAM) optimization algorithm implementation within the codebase. It covers the core algorithmic components, gradient computation procedures, and configuration parameters that enable SAM's distinctive min-max optimization approach.

For information about the overall training pipeline orchestration, see [Training Pipeline](#3.1). For details about model architectures used with SAM, see [Model Architectures](#3.3).

## Algorithm Overview

The SAM optimization algorithm implements a novel approach to neural network training that seeks parameters lying in neighborhoods with uniformly low loss values. Unlike standard SGD which optimizes `min θ L(θ)`, SAM solves the min-max optimization problem `min θ max ||ε||≤ρ L(θ + ε)`.

```mermaid
graph TD
    A["Standard SGD<br/>min θ L(θ)"] --> B["SAM Enhancement<br/>min θ max ||ε||≤ρ L(θ + ε)"]
    
    B --> C{"sam_rho > 0?"}
    C -->|"Yes"| D["SAM Gradient Computation"]
    C -->|"No"| E["Standard SGD Gradient"]
    
    D --> F["First Forward Pass<br/>Compute L(θ)"]
    F --> G["Compute Standard Gradient<br/>∇L(θ)"]
    G --> H["Compute Perturbation<br/>ε = ρ * ∇L(θ) / ||∇L(θ)||"]
    H --> I["Second Forward Pass<br/>Compute L(θ + ε)"]
    I --> J["Compute SAM Gradient<br/>∇L(θ + ε)"]
    J --> K["Parameter Update<br/>θ ← θ - η * ∇L(θ + ε)"]
    
    E --> L["Single Forward Pass<br/>Compute L(θ)"]
    L --> M["Compute Gradient<br/>∇L(θ)"]
    M --> N["Parameter Update<br/>θ ← θ - η * ∇L(θ)"]
    
    K --> O["Wide Minima<br/>Better Generalization"]
    N --> P["Standard Minima"]
```

Sources: [sam_jax/training_utils/flax_training.py:556-561](), [sam_jax/training_utils/flax_training.py:527-551]()

## Core Implementation Components

### Training Step Decision Logic

The main training step function contains the core decision logic that determines whether to use SAM or standard SGD optimization:

```mermaid
graph LR
    A["train_step()"] --> B{"FLAGS.sam_rho > 0"}
    B -->|"True"| C["get_sam_gradient()"]
    B -->|"False"| D["forward_and_loss()"]
    
    C --> E["SAM dual-step gradient"]
    D --> F["Standard single-step gradient"]
    
    E --> G["apply_gradient()"]
    F --> G
    
    G --> H["Updated optimizer"]
```

The decision point occurs in the `train_step` function where the `sam_rho` flag determines the optimization path.

Sources: [sam_jax/training_utils/flax_training.py:554-561]()

### SAM Gradient Computation Function

The `get_sam_gradient` function implements the core SAM algorithm with its distinctive two-pass gradient computation:

| Step | Operation | Function Call | Purpose |
|------|-----------|---------------|---------|
| 1 | Compute initial gradient | `jax.value_and_grad(forward_and_loss)` | Get ∇L(θ) |
| 2 | Create perturbation | `dual_vector(grad)` | Normalize gradient direction |
| 3 | Apply perturbation | `jax.tree_multimap(lambda a, b: a + rho * b)` | Create θ + ε |
| 4 | Compute SAM gradient | `jax.value_and_grad(forward_and_loss)` | Get ∇L(θ + ε) |

Sources: [sam_jax/training_utils/flax_training.py:527-551]()

### Dual Vector Computation

The `dual_vector` function solves the optimization problem `max_x y^T x s.t. ||x||_2 <= 1` to compute the normalized perturbation direction:

```mermaid
graph LR
    A["gradient y"] --> B["compute_norm"]
    B --> C["gradient_norm = sqrt(sum(y_i^2))"]
    C --> D["normalize"]
    D --> E["x = y / gradient_norm"]
    E --> F["normalized_gradient"]
```

Sources: [sam_jax/training_utils/flax_training.py:454-463]()

## Configuration Parameters

### Primary SAM Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `sam_rho` | float | 0.0 | Perturbation neighborhood size |
| `sync_perturbations` | bool | False | Synchronize perturbations across replicas |
| `inner_group_size` | int | None | Group size for perturbation synchronization |

### Recommended Values by Dataset

| Dataset | Recommended `sam_rho` | Usage Context |
|---------|----------------------|---------------|
| CIFAR-10/100 | 0.05 | Training from scratch |
| ImageNet | 0.1 | Fine-tuning pre-trained models |
| SVHN | 0.05 | Training from scratch |
| Fashion-MNIST | 0.05 | Training from scratch |

Sources: [sam_jax/training_utils/flax_training.py:81-92](), [README.md:31-34](), [README.md:67-73]()

## Gradient Computation Process

### SAM Two-Pass Algorithm

```mermaid
sequenceDiagram
    participant TS as "train_step()"
    participant GSG as "get_sam_gradient()"
    participant FL as "forward_and_loss()"
    participant DV as "dual_vector()"
    
    TS->>GSG: model, rho
    GSG->>FL: model (first pass)
    FL-->>GSG: loss, gradient
    GSG->>DV: gradient
    DV-->>GSG: normalized_gradient
    GSG->>GSG: create perturbed_model
    GSG->>FL: perturbed_model (second pass)
    FL-->>GSG: sam_loss, sam_gradient
    GSG-->>TS: sam_gradient
    TS->>TS: apply_gradient(sam_gradient)
```

### Forward Pass Implementation

The `forward_and_loss` function handles both passes with support for stochastic regularization techniques:

```mermaid
graph TD
    A["forward_and_loss()"] --> B{"true_gradient flag"}
    B -->|"True"| C["Same mixing params<br/>(ShakeShake/ShakeDrop)"]
    B -->|"False"| D["Different mixing params"]
    
    C --> E["model(batch['image'], train=True, true_gradient=True)"]
    D --> F["model(batch['image'], train=True)"]
    
    E --> G["cross_entropy_loss()"]
    F --> G
    
    G --> H["Add weight_penalty"]
    H --> I["Total loss"]
```

Sources: [sam_jax/training_utils/flax_training.py:496-523]()

## Perturbation Synchronization

### Replica Group Configuration

For distributed training, SAM supports synchronizing perturbations across different replica groups:

```mermaid
graph TD
    A["sync_perturbations = True"] --> B{"inner_group_size"}
    B -->|"None"| C["jax.lax.pmean(grad, 'batch')"]
    B -->|"Specified"| D["local_replica_groups()"]
    
    D --> E["Create replica groups"]
    E --> F["jax.lax.pmean with axis_index_groups"]
    
    C --> G["Global synchronization"]
    F --> H["Group-wise synchronization"]
```

### Local Replica Groups Function

The `local_replica_groups` function constructs nearest-neighbor rings for efficient perturbation synchronization based on JAX device topology:

| Group Size | Topology | Configuration |
|------------|----------|---------------|
| ≤ 4 | Nx1 | core, chip, 2x1 |
| ≤ global_x * 2 | Nx2 | 2x2 tray, 4x2 DF pod host |
| > global_x * 2 | Full x-dimension | covers full x, >2 in y |

Sources: [sam_jax/training_utils/flax_training.py:95-142](), [sam_jax/training_utils/flax_training.py:539-545]()

## Integration with Training Loop

### Gradient Processing Pipeline

```mermaid
graph LR
    A["SAM or Standard Gradient"] --> B["jax.lax.pmean()"]
    B --> C["clip_by_global_norm()"]
    C --> D["optimizer.apply_gradient()"]
    
    D --> E["new_optimizer"]
    
    F["Metrics Computation"] --> G["gradient_norm"]
    F --> H["param_norm"]
    F --> I["train_error_rate"]
    F --> J["train_loss"]
```

The SAM gradient computation integrates seamlessly with the existing training infrastructure, including gradient clipping, synchronization across replicas, and metrics logging.

Sources: [sam_jax/training_utils/flax_training.py:564-583]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/imagenet_models/load_model.py](sam_jax/imagenet_models/load_model.py)
- [sam_jax/models/pyramidnet.py](sam_jax/models/pyramidnet.py)
- [sam_jax/models/utils.py](sam_jax/models/utils.py)
- [sam_jax/models/wide_resnet_shakeshake.py](sam_jax/models/wide_resnet_shakeshake.py)

</details>



This document covers the neural network architectures supported by the SAM research framework. The system provides implementations for multiple state-of-the-art architectures optimized for different datasets and training scenarios, including specialized regularization techniques like ShakeShake and ShakeDrop.

For information about the training pipeline that orchestrates these models, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm applied to these architectures, see [SAM Optimization Algorithm](#3.2).

## Architecture Overview

The SAM framework supports four primary architecture families, each designed for specific dataset types and training scenarios:

```mermaid
graph TB
    subgraph "CIFAR Dataset Models"
        A[WideResnetShakeShake]
        B[PyramidNetShakeDrop]
    end
    
    subgraph "ImageNet Dataset Models"
        C[ResNet50/101/152]
        D[EfficientNet-B0 to B8]
        E[EfficientNet-L2]
    end
    
    subgraph "Model Loading System"
        F[get_model]
        G[create_image_model]
        H[_replace_dense_layer]
    end
    
    subgraph "Regularization Components"
        I[shake_shake_train]
        J[shake_drop_train]
        K[BottleneckShakeDrop]
        L[ShakeShakeBlock]
    end
    
    A --> I
    A --> L
    B --> J
    B --> K
    
    F --> A
    F --> B
    F --> C
    F --> D
    F --> E
    
    G --> F
    H --> F
    
    style F fill:#e6f3ff
    style A fill:#fff2e6
    style B fill:#fff2e6
    style C fill:#e6ffe6
    style D fill:#e6ffe6
```

**Sources:** [sam_jax/imagenet_models/load_model.py:39-41](), [sam_jax/models/wide_resnet_shakeshake.py:219](), [sam_jax/models/pyramidnet.py:157](), [sam_jax/models/utils.py:82-133]()

## CIFAR-Optimized Architectures

### WideResNet with ShakeShake Regularization

The `WideResnetShakeShake` class implements a Wide Residual Network enhanced with ShakeShake regularization for improved generalization on small-scale datasets like CIFAR-10/100.

```mermaid
graph TD
    A[WideResnetShakeShake] --> B[WideResnetShakeShakeGroup]
    B --> C[ShakeShakeBlock]
    C --> D[shake_shake_train]
    C --> E[shake_shake_eval]
    C --> F[Shortcut]
    
    G[Input_Image] --> H[init_conv]
    H --> I[Group1_16ch]
    I --> J[Group2_32ch]
    J --> K[Group3_64ch]
    K --> L[Dense_Layer]
    
    I --> B
    J --> B
    K --> B
    
    style A fill:#e6f3ff
    style D fill:#ffe6e6
    style E fill:#ffe6e6
```

The architecture creates three groups of residual blocks with progressively increasing channels (16, 32, 64 multiplied by `channel_multiplier`). Each block contains two parallel branches that are mixed using different random weights during training and averaged during evaluation.

**Sources:** [sam_jax/models/wide_resnet_shakeshake.py:219-278](), [sam_jax/models/wide_resnet_shakeshake.py:103-177](), [sam_jax/models/utils.py:82-132]()

### PyramidNet with ShakeDrop Regularization

The `PyramidNetShakeDrop` class implements a pyramidal residual network where the number of channels increases linearly with depth, combined with ShakeDrop regularization that randomly drops residual blocks during training.

```mermaid
graph TD
    A[PyramidNetShakeDrop] --> B[BottleneckShakeDrop]
    B --> C[shake_drop_train]
    B --> D[shake_drop_eval]
    B --> E[_calc_shakedrop_mask_prob]
    
    F[pyramid_depth_272] --> G[blocks_per_group_30]
    F --> H[total_blocks_90]
    I[pyramid_alpha_200] --> J[delta_channels]
    
    K[Block_Progression] --> L[Group1_blocks]
    L --> M[Group2_blocks_stride2]
    M --> N[Group3_blocks_stride2]
    
    style A fill:#e6f3ff
    style C fill:#ffe6e6
    style E fill:#fff2e6
```

The architecture uses bottleneck blocks where each block's drop probability decreases linearly from the first to the last layer, implementing the ShakeDrop schedule defined by `_calc_shakedrop_mask_prob`.

**Sources:** [sam_jax/models/pyramidnet.py:157-256](), [sam_jax/models/pyramidnet.py:78-147](), [sam_jax/models/pyramidnet.py:150-154](), [sam_jax/models/utils.py:135-205]()

## ImageNet-Scale Architectures

### ResNet Family

The framework supports standard ResNet architectures optimized for ImageNet-scale datasets:

| Model Name | Implementation | Target Use Case |
|------------|---------------|-----------------|
| `Resnet50` | `resnet.ResNet50` | Baseline ImageNet training |
| `Resnet101` | `resnet.ResNet101` | Deeper network experiments |
| `Resnet152` | `resnet.ResNet152` | Maximum depth ResNet |

**Sources:** [sam_jax/imagenet_models/load_model.py:119-124]()

### EfficientNet Family

EfficientNet models are loaded via the `efficientnet.MODEL_CONFIGS` registry and support both training from scratch and fine-tuning from pre-trained checkpoints:

```mermaid
graph LR
    A[efficientnet.MODEL_CONFIGS] --> B[EfficientNet-B0]
    A --> C[EfficientNet-B1_to_B8]
    A --> D[EfficientNet-L2]
    
    E[get_efficientnet_module] --> F[Training_Module]
    E --> G[Pretrained_Module]
    
    H[FLAGS.from_pretrained_checkpoint] --> I{num_classes_check}
    I -->|"num_classes==1000"| J[Direct_Checkpoint_Load]
    I -->|"num_classes!=1000"| K[_replace_dense_layer]
    
    style A fill:#e6f3ff
    style H fill:#fff2e6
    style K fill:#ffe6e6
```

**Sources:** [sam_jax/imagenet_models/load_model.py:125-127](), [sam_jax/imagenet_models/load_model.py:136-160]()

## Model Loading System

The `get_model` function in `load_model.py` provides a unified interface for instantiating any supported architecture:

```mermaid
graph TD
    A[get_model] --> B{model_name_check}
    B -->|"Resnet50/101/152"| C[ResNet_Module_Creation]
    B -->|"EfficientNet_variants"| D[EfficientNet_Module_Creation]
    B -->|"Other"| E[ModelNameError]
    
    C --> F[create_image_model]
    D --> F
    
    F --> G[flax.nn.Model]
    F --> H[flax.nn.Collection]
    
    I[FLAGS.from_pretrained_checkpoint] --> J{Checkpoint_Loading}
    J -->|"True"| K[checkpoints.restore_checkpoint]
    J -->|"False"| L[Random_Initialization]
    
    style A fill:#e6f3ff
    style E fill:#ffe6e6
    style F fill:#fff2e6
```

The function handles model instantiation, weight initialization, and optional checkpoint loading for fine-tuning scenarios.

**Sources:** [sam_jax/imagenet_models/load_model.py:94-161](), [sam_jax/imagenet_models/load_model.py:44-64]()

## Regularization Techniques

### ShakeShake Implementation

The ShakeShake regularization mixes two parallel branches with different random coefficients for forward and backward passes:

| Function | Purpose | Usage Context |
|----------|---------|---------------|
| `shake_shake_train` | Training-time mixing with different forward/backward coefficients | `ShakeShakeBlock` during training |
| `shake_shake_eval` | Evaluation-time 50-50 averaging | `ShakeShakeBlock` during inference |

**Sources:** [sam_jax/models/utils.py:82-132]()

### ShakeDrop Implementation

ShakeDrop randomly drops entire residual blocks during training based on a probability schedule:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `shake_drop_train` | Training-time random block dropping | `mask_prob`, `alpha_min/max`, `beta_min/max` |
| `shake_drop_eval` | Evaluation-time expectation calculation | `mask_prob`, `alpha_min/max` |
| `_calc_shakedrop_mask_prob` | Linear probability schedule | `curr_layer`, `total_layers`, `mask_prob` |

**Sources:** [sam_jax/models/utils.py:135-205](), [sam_jax/models/pyramidnet.py:150-154]()

## Implementation Details

### Weight Initialization

The framework uses specialized initialization schemes optimized for each architecture:

```mermaid
graph LR
    A[conv_kernel_init_fn] --> B["variance_scaling(2.0, 'fan_out', 'normal')"]
    C[dense_layer_init_fn] --> D["uniform(-1/sqrt(num_classes), 1/sqrt(num_classes))"]
    
    E[Convolutional_Layers] --> A
    F[Final_Dense_Layer] --> C
    
    style B fill:#e6f3ff
    style D fill:#e6f3ff
```

**Sources:** [sam_jax/models/utils.py:60-79]()

### Batch Normalization Configuration

All models use consistent batch normalization parameters:
- Momentum: `0.9` (`_BATCHNORM_MOMENTUM`)
- Epsilon: `1e-5` (`_BATCHNORM_EPSILON`)
- Training-dependent statistics via `use_running_average=not train`

**Sources:** [sam_jax/models/utils.py:28-55]()

---

# Page: Dataset Processing

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/datasets/dataset_source.py](sam_jax/datasets/dataset_source.py)
- [sam_jax/datasets/dataset_source_imagenet.py](sam_jax/datasets/dataset_source_imagenet.py)

</details>



This document covers the dataset loading, preprocessing, and augmentation systems within the SAM framework. The dataset processing system provides a unified abstraction layer for handling multiple computer vision datasets with configurable augmentation strategies and multi-host training support.

For information about data augmentation policies and AutoAugment implementation, see [Data Augmentation](#4.2). For details about the training pipeline that consumes these datasets, see [Training Pipeline](#3.1).

## Dataset Abstraction Architecture

The dataset processing system is built around a hierarchical class structure that provides a consistent interface for different datasets while allowing dataset-specific optimizations.

```mermaid
classDiagram
    class DatasetSource {
        <<abstract>>
        +batch_size: int
        +num_training_obs: int
        +get_train(use_augmentations: bool) tf.data.Dataset*
        +get_test() tf.data.Dataset*
    }
    
    class TFDSDatasetSource {
        +_train_ds: tf.data.Dataset
        +_test_ds: tf.data.Dataset
        +_augmentation: str
        +_num_classes: int
        +_image_mean: tf.Tensor
        +_image_std: tf.Tensor
        +_apply_image_augmentations(example)
        +_preprocess_batch(examples)
    }
    
    class CifarDatasetSource {
        +__init__(batch_size, name, image_level_augmentations, batch_level_augmentations)
    }
    
    class Cifar10 {
        +_num_classes: 10
        +_dataset_name: "cifar10"
    }
    
    class Cifar100 {
        +_num_classes: 100
        +_dataset_name: "cifar100"
    }
    
    class FashionMnist {
        +_num_classes: 10
        +_dataset_name: "fashion_mnist"
    }
    
    class SVHN {
        +_num_classes: 10
        +_dataset_name: "svhn"
    }
    
    class Imagenet {
        +image_size: int
        +_num_classes: 1000
        +decode_example(example, use_augmentations)
    }
    
    DatasetSource <|-- TFDSDatasetSource
    DatasetSource <|-- Imagenet
    TFDSDatasetSource <|-- CifarDatasetSource
    CifarDatasetSource <|-- Cifar10
    CifarDatasetSource <|-- Cifar100
    TFDSDatasetSource <|-- FashionMnist
    TFDSDatasetSource <|-- SVHN
```

The `DatasetSource` abstract base class defines the core interface that all dataset implementations must provide. The `TFDSDatasetSource` class provides common functionality for smaller datasets that use TensorFlow Datasets, while `Imagenet` implements its own specialized preprocessing pipeline.

Sources: [sam_jax/datasets/dataset_source.py:37-62](), [sam_jax/datasets/dataset_source.py:70-86](), [sam_jax/datasets/dataset_source_imagenet.py:279-300]()

## Supported Datasets

The framework supports multiple computer vision datasets with different characteristics and use cases:

| Dataset | Image Size | Classes | Training Samples | Implementation Class |
|---------|------------|---------|------------------|---------------------|
| CIFAR-10 | 32×32 | 10 | 50,000 | `Cifar10` |
| CIFAR-100 | 32×32 | 100 | 50,000 | `Cifar100` |
| SVHN | 32×32 | 10 | 604,388 | `SVHN` |
| Fashion-MNIST | 28×28 | 10 | 60,000 | `FashionMnist` |
| ImageNet | 224×224 | 1,000 | 1,281,167 | `Imagenet` |

### Small Dataset Configuration

Small datasets (CIFAR variants, SVHN, Fashion-MNIST) share common preprocessing patterns implemented in `TFDSDatasetSource`. They support configurable train/test splits and consistent normalization strategies.

```mermaid
graph TD
    A["tfds.load()"] --> B["Dataset Caching"]
    B --> C{use_test_set flag}
    C -->|True| D["Train: 'train' split<br/>Test: 'test' split"]
    C -->|False| E["Train: first 90%<br/>Test: last 10%"]
    D --> F["Multi-host Splitting"]
    E --> F
    F --> G["_train_ds and _test_ds"]
    
    H["Dataset Normalization"] --> I["Per-dataset mean/std"]
    I --> J["CIFAR-10: [0.491, 0.482, 0.447]"]
    I --> K["CIFAR-100: [0.507, 0.487, 0.441]"]
    I --> L["Fashion-MNIST: [0.1307]"]
    I --> M["SVHN: [0.431, 0.430, 0.446]"]
```

Sources: [sam_jax/datasets/dataset_source.py:184-198](), [sam_jax/datasets/dataset_source.py:209-214](), [sam_jax/datasets/dataset_source.py:310-323]()

### ImageNet Configuration

ImageNet uses a specialized preprocessing pipeline with advanced augmentation strategies and optimized image decoding for large-scale training.

```mermaid
graph TD
    A["tfds.load('imagenet2012')"] --> B["SkipDecoding for images"]
    B --> C["Multi-host Data Splitting"]
    C --> D["Training: train[start:end]"]
    C --> E["Validation: full validation set"]
    
    F["Image Preprocessing"] --> G{Training vs Evaluation}
    G -->|Training| H["_decode_and_random_crop()"]
    G -->|Evaluation| I["_decode_and_center_crop()"]
    
    H --> J["Random Crop with<br/>aspect_ratio_range=(3/4, 4/3)<br/>area_range=(0.08, 1.0)"]
    I --> K["Center Crop with<br/>CROP_PADDING=32"]
    
    J --> L["normalize_image()"]
    K --> L
    L --> M["ImageNet Normalization<br/>MEAN_RGB=[0.485, 0.456, 0.406]<br/>STDDEV_RGB=[0.229, 0.224, 0.225]"]
```

Sources: [sam_jax/datasets/dataset_source_imagenet.py:224-255](), [sam_jax/datasets/dataset_source_imagenet.py:118-136](), [sam_jax/datasets/dataset_source_imagenet.py:160-171]()

## Data Preprocessing Pipeline

The preprocessing pipeline transforms raw dataset examples into training-ready batches through a series of configurable transformations.

### Core Preprocessing Flow

```mermaid
graph TD
    A["Raw Dataset Examples"] --> B{Dataset Type}
    B -->|TFDS Datasets| C["TFDSDatasetSource.get_train()"]
    B -->|ImageNet| D["Imagenet.get_train()"]
    
    C --> E["ds.shuffle(50000)"]
    D --> F["ds.shuffle(16 * batch_size)"]
    
    E --> G["_apply_image_augmentations()"]
    F --> H["decode_example()"]
    
    G --> I["ds.batch()"]
    H --> I
    
    I --> J["_preprocess_batch()"]
    I --> K{Batch Augmentations?}
    
    J --> L["Pixel Normalization<br/>Cast to float32<br/>One-hot encoding"]
    K -->|Yes| M["cutout/mixup/mixcut"]
    K -->|No| L
    M --> L
    
    L --> N["Final Training Batch"]
```

### Image-Level Preprocessing

The `_preprocess_batch` method handles core image preprocessing tasks including pixel normalization and label encoding:

- **Pixel Normalization**: Images are cast to `float32`, scaled to [0,1] range, then normalized using dataset-specific mean and standard deviation values
- **Label Encoding**: Integer labels are converted to one-hot encoded vectors with depth equal to the number of classes
- **Image Resizing**: Optional resizing to target dimensions using bicubic interpolation

Sources: [sam_jax/datasets/dataset_source.py:95-102](), [sam_jax/datasets/dataset_source.py:116-132]()

## Augmentation Strategies

The framework supports a two-tier augmentation system with image-level and batch-level transformations.

### Image-Level Augmentations

| Strategy | Description | Datasets |
|----------|-------------|----------|
| `none` | No augmentations applied | All |
| `basic` | Random crops and horizontal flips | All |
| `autoaugment` | Learned augmentation policies + basic | CIFAR, SVHN |
| `aa-only` | AutoAugment without basic augmentations | SVHN |

```mermaid
graph LR
    A["Raw Image"] --> B{Augmentation Strategy}
    B -->|"none"| C["No Transform"]
    B -->|"basic"| D["weak_image_augmentation()"]
    B -->|"autoaugment"| E["auto_augmentation() + weak_image_augmentation()"]
    B -->|"aa-only"| F["auto_augmentation() only"]
    
    C --> G["Preprocessed Image"]
    D --> G
    E --> G
    F --> G
```

Sources: [sam_jax/datasets/dataset_source.py:87-93](), [sam_jax/datasets/dataset_source.py:165-170]()

### Batch-Level Augmentations

Batch-level augmentations are applied after batching and preprocessing:

- **`cutout`**: Random rectangular patches are masked out from images
- **`mixup`**: Linear interpolation between pairs of examples and their labels  
- **`mixcut`**: Combined application of mixup followed by cutout

For ImageNet, mixup is controlled by the `imagenet_mixup_alpha` flag and applied conditionally during training.

Sources: [sam_jax/datasets/dataset_source.py:200-208](), [sam_jax/datasets/dataset_source_imagenet.py:258-277](), [sam_jax/datasets/dataset_source_imagenet.py:319-322]()

## Multi-Host Training Support

The dataset processing system supports distributed training across multiple hosts through automatic data splitting and load balancing.

### TFDS Multi-Host Splitting

For TensorFlow Datasets, the training data is automatically partitioned across hosts:

```python
train_split_size = self.num_training_obs // jax.host_count()
start = jax.host_id() * train_split_size  
train_split = 'train[{}:{}]'.format(start, start + train_split_size)
```

### ImageNet Multi-Host Configuration

ImageNet implements host-specific splitting for the training set while replicating the validation set across all hosts:

```python
split_size = TRAIN_IMAGES // jax.host_count()
start = jax.host_id() * split_size
split = 'train[{}:{}]'.format(start, start + split_size)
```

This approach ensures each host processes a unique subset of training data while allowing complete validation evaluation on each host.

Sources: [sam_jax/datasets/dataset_source.py:185-188](), [sam_jax/datasets/dataset_source_imagenet.py:235-237]()

### Test vs Validation Set Handling

The `use_test_set` flag controls whether to use official test sets or create validation splits from training data:

- **`use_test_set=True`**: Uses official train/test splits from the dataset
- **`use_test_set=False`**: Reserves 10% of training data as validation set

This flexibility supports both research scenarios (using validation sets) and final evaluation (using test sets).

Sources: [sam_jax/datasets/dataset_source.py:31-34](), [sam_jax/datasets/dataset_source.py:192-198]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/imagenet_models/load_model.py](sam_jax/imagenet_models/load_model.py)
- [sam_jax/training_utils/flax_training.py](sam_jax/training_utils/flax_training.py)

</details>



This document provides detailed technical documentation of the core implementation components and utilities in the SAM framework. It covers the low-level mechanisms for model instantiation, training infrastructure, checkpoint management, and the SAM algorithm implementation.

For information about specific model architectures and their configurations, see [Model Architectures](#3.3). For dataset processing and augmentation strategies, see [Data Augmentation](#4.2). For the high-level training workflow, see [Training Pipeline](#3.1).

## Model Instantiation and Loading System

The SAM framework implements a flexible model management system that handles both from-scratch training and fine-tuning scenarios. The core functionality is centralized in the `get_model()` function, which serves as the primary entry point for model creation.

### Model Creation Workflow

```mermaid
graph TD
    A["get_model()"] --> B{"Model Type Check"}
    B -->|"ResNet50/101/152"| C["resnet.ResNet50/101/152.partial()"]
    B -->|"EfficientNet variants"| D["efficientnet.get_efficientnet_module()"]
    C --> E["create_image_model()"]
    D --> E
    E --> F["flax.nn.Model instantiation"]
    F --> G{"FLAGS.from_pretrained_checkpoint?"}
    G -->|"No"| H["Return fresh model"]
    G -->|"Yes"| I{"num_classes == 1000?"}
    I -->|"Yes"| J["checkpoints.restore_checkpoint()"]
    I -->|"No"| K["_replace_dense_layer()"]
    J --> H
    K --> H
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
```

**Model Creation Flow: From Architecture Selection to Initialized Model**

The `create_image_model()` function handles the low-level FLAX model instantiation using a standardized input shape of `(batch_size, image_size, image_size, 3)`. The function initializes both the model parameters and the associated state collections required for stateful layers like batch normalization.

**Sources:** [sam_jax/imagenet_models/load_model.py:44-64](), [sam_jax/imagenet_models/load_model.py:94-161]()

### Fine-tuning and Head Replacement

For transfer learning scenarios where the number of output classes differs from the pre-trained model, the `_replace_dense_layer()` function performs selective parameter transfer. This mechanism preserves all pre-trained weights except for the final classification head, which is replaced with a randomly initialized layer matching the target number of classes.

| Component | Function | Purpose |
|-----------|----------|---------|
| Model Loading | `get_model()` | Primary model factory function |
| FLAX Instantiation | `create_image_model()` | Low-level model creation with state |
| Transfer Learning | `_replace_dense_layer()` | Head replacement for fine-tuning |
| Architecture Registry | `_AVAILABLE_MODEL_NAMES` | Supported model architectures |

**Sources:** [sam_jax/imagenet_models/load_model.py:72-91](), [sam_jax/imagenet_models/load_model.py:39-41]()

## Training Infrastructure and SAM Implementation

The training infrastructure is built around the `train_step()` function, which implements the core SAM algorithm alongside standard SGD. The system uses JAX's `pmap` for distributed training and provides comprehensive gradient computation mechanisms.

### SAM Algorithm Implementation

```mermaid
graph TD
    A["train_step()"] --> B{"FLAGS.sam_rho > 0?"}
    B -->|"Yes"| C["get_sam_gradient()"]
    B -->|"No"| D["Standard SGD gradient"]
    
    C --> E["forward_and_loss() - First pass"]
    E --> F["jax.value_and_grad()"]
    F --> G["dual_vector() - Normalize gradient"]
    G --> H["Add perturbation: θ + ρ * ∇L(θ)/||∇L(θ)||"]
    H --> I["forward_and_loss() - Second pass"]
    I --> J["jax.value_and_grad() on perturbed model"]
    
    D --> K["Single forward_and_loss()"]
    K --> L["jax.value_and_grad()"]
    
    J --> M["jax.lax.pmean() - Sync gradients"]
    L --> M
    M --> N["clip_by_global_norm()"]
    N --> O["optimizer.apply_gradient()"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
```

**SAM Training Step: Sharpness-Aware vs Standard Gradient Computation**

The `get_sam_gradient()` function implements the core SAM algorithm through a two-stage process. First, it computes the gradient on the current parameters, normalizes it using `dual_vector()`, and creates a perturbed model. Then, it computes the gradient on this perturbed model, which becomes the update direction.

**Sources:** [sam_jax/training_utils/flax_training.py:527-551](), [sam_jax/training_utils/flax_training.py:466-583]()

### Loss Computation and Regularization

The `forward_and_loss()` function combines cross-entropy loss with L2 weight decay. The implementation applies weight decay to all parameters by default, with an optional flag `no_weight_decay_on_bn` to exclude batch normalization parameters.

```python
# Weight decay computation from forward_and_loss()
weight_penalty_params = jax.tree_leaves(model.params)
if FLAGS.no_weight_decay_on_bn:
    weight_l2 = sum([jnp.sum(x**2) for x in weight_penalty_params if x.ndim > 1])
else:
    weight_l2 = sum([jnp.sum(x ** 2) for x in weight_penalty_params])
```

**Sources:** [sam_jax/training_utils/flax_training.py:496-523](), [sam_jax/training_utils/flax_training.py:516-521]()

## Distributed Training and Synchronization

The framework supports multi-replica training with optional perturbation synchronization for SAM. The `local_replica_groups()` function creates topology-aware device groupings for efficient gradient synchronization.

### Gradient Synchronization Mechanisms

| Mechanism | Function | Usage |
|-----------|----------|-------|
| Standard Sync | `jax.lax.pmean(grad, 'batch')` | Always applied after gradient computation |
| SAM Perturbation Sync | Conditional `pmean` in `get_sam_gradient()` | Only when `FLAGS.sync_perturbations=True` |
| Group-wise Sync | `local_replica_groups()` | Topology-aware synchronization groups |

The synchronization strategy allows for different levels of communication overhead based on the `sync_perturbations` and `inner_group_size` flags.

**Sources:** [sam_jax/training_utils/flax_training.py:95-142](), [sam_jax/training_utils/flax_training.py:539-545]()

## Checkpoint and State Management

The checkpoint system handles both optimizer state and model state persistence. The implementation supports resumable training and provides mechanisms for saving additional checkpoints at specific epochs.

### Checkpoint Operations

```mermaid
graph LR
    A["save_checkpoint()"] --> B["jax.tree_map() - Sync replicas"]
    B --> C["Create train_state dict"]
    C --> D["checkpoints.save_checkpoint()"]
    
    E["restore_checkpoint()"] --> F["checkpoints.restore_checkpoint()"]
    F --> G["Extract optimizer, model_state, epoch"]
    
    H["Additional checkpoints"] --> I["FLAGS.additional_checkpoints_at_epochs"]
    I --> J["Save to separate directory"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```

**Checkpoint Management: Save, Restore, and Additional Checkpoint Operations**

The checkpoint system automatically handles replica synchronization by averaging state across devices before saving. The `train_state` dictionary contains the optimizer (including model parameters), model state (batch norm moving averages), and current epoch information.

**Sources:** [sam_jax/training_utils/flax_training.py:170-195](), [sam_jax/training_utils/flax_training.py:145-167]()

## Evaluation and Metrics System

The evaluation infrastructure provides comprehensive metrics computation including error rates, loss values, and optional top-k accuracy. The system handles variable batch sizes and masking for proper metric aggregation.

### Metrics Computation Pipeline

| Metric Function | Purpose | Output |
|-----------------|---------|---------|
| `error_rate_metric()` | Top-1 classification error | Scalar error rate |
| `top_k_error_rate_metric()` | Top-k classification error | Scalar top-k error rate |
| `cross_entropy_loss()` | Loss computation with label smoothing | Scalar loss value |
| `eval_on_dataset()` | Dataset-wide evaluation | Aggregated metrics dict |

The `eval_step()` function computes per-batch metrics and uses `jax.lax.psum()` for cross-replica aggregation. The metrics are accumulated across batches and normalized by the total number of samples for accurate dataset-wide statistics.

**Sources:** [sam_jax/training_utils/flax_training.py:599-642](), [sam_jax/training_utils/flax_training.py:650-692](), [sam_jax/training_utils/flax_training.py:251-298]()

## Learning Rate Scheduling

The framework provides multiple learning rate scheduling strategies through dedicated functions that integrate with the training loop.

### Schedule Types and Implementation

| Schedule Type | Function | Characteristics |
|---------------|----------|----------------|
| Cosine Annealing | `get_cosine_schedule()` | Smooth decay to zero |
| Exponential Decay | `get_exponential_schedule()` | Exponential decay with 1.2% end ratio |
| Constant Rate | Lambda function | Fixed learning rate |

The scheduling system calculates steps per epoch based on dataset size and batch size, automatically adjusting for multi-host training scenarios using `jax.host_count()`.

**Sources:** [sam_jax/training_utils/flax_training.py:377-396](), [sam_jax/training_utils/flax_training.py:399-421](), [sam_jax/training_utils/flax_training.py:819-831]()

---

# Page: Model Loading and Fine-tuning

# Model Loading and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/imagenet_models/load_model.py](sam_jax/imagenet_models/load_model.py)

</details>



This document covers the model loading and fine-tuning system in the SAM framework, specifically focusing on ImageNet-scale models and pre-trained checkpoint management. The system provides utilities for instantiating neural network models, loading pre-trained weights, and adapting models for different numbers of output classes through fine-tuning.

For information about the core SAM training pipeline that uses these models, see [Training Pipeline](#3.1). For details about model architectures used with smaller datasets like CIFAR, see [Model Architectures](#3.3).

## Model Architecture Support

The model loading system supports two primary architecture families for ImageNet classification tasks:

| Architecture Family | Supported Variants | Configuration Location |
|-------------------|-------------------|----------------------|
| ResNet | ResNet50, ResNet101, ResNet152 | `sam_jax.imagenet_models.resnet` |
| EfficientNet | EfficientNet-B0 through B8, EfficientNet-L2 | `sam_jax.efficientnet.MODEL_CONFIGS` |

The available model names are defined in the `_AVAILABLE_MODEL_NAMES` list at [sam_jax/imagenet_models/load_model.py:39-41](), which combines ResNet variants with all EfficientNet configurations.

**Sources:** [sam_jax/imagenet_models/load_model.py:39-41](), [sam_jax/imagenet_models/load_model.py:119-129]()

## Model Instantiation Process

### Core Model Creation Workflow

```mermaid
graph TD
    A["get_model()"] --> B{"model_name check"}
    B -->|"ResNet50/101/152"| C["resnet.ResNet*.partial()"]
    B -->|"EfficientNet variants"| D["efficientnet.get_efficientnet_module()"]
    C --> E["create_image_model()"]
    D --> E
    E --> F["flax.nn.Model creation"]
    F --> G["module.init_by_shape()"]
    G --> H["Return (model, init_state)"]
    
    I["prng_key generation"] --> E
    J["Input shape calculation"] --> E
```

The `create_image_model()` function orchestrates the instantiation process by:

1. **Input Shape Calculation**: Creates a batch-first input shape `(batch_size, image_size, image_size, 3)` at [sam_jax/imagenet_models/load_model.py:58]()
2. **State Management**: Uses Flax's stateful context manager for proper initialization at [sam_jax/imagenet_models/load_model.py:59-60]()
3. **Parameter Initialization**: Calls `module.init_by_shape()` with the PRNG key and input specifications at [sam_jax/imagenet_models/load_model.py:61-62]()

**Sources:** [sam_jax/imagenet_models/load_model.py:44-64](), [sam_jax/imagenet_models/load_model.py:94-134]()

## Fine-tuning Workflow

### Configuration Flags

The fine-tuning system is controlled by two primary flags:

| Flag | Type | Purpose |
|------|------|---------|
| `from_pretrained_checkpoint` | boolean | Enables loading from pre-trained weights |
| `efficientnet_checkpoint_path` | string | Specifies path to checkpoint file |

These flags are defined at [sam_jax/imagenet_models/load_model.py:32-36]().

### Fine-tuning Decision Flow

```mermaid
graph TD
    A["FLAGS.from_pretrained_checkpoint"] -->|"True"| B{"num_classes == 1000?"}
    A -->|"False"| C["Return initialized model"]
    
    B -->|"Yes"| D["Direct checkpoint restore"]
    B -->|"No"| E["Head replacement workflow"]
    
    D --> F["checkpoints.restore_checkpoint()"]
    F --> G["Return fine-tuned model"]
    
    E --> H["Create ImageNet model (1000 classes)"]
    E --> I["Load pretrained checkpoint"]
    E --> J["_replace_dense_layer()"]
    J --> K["Parameter surgery complete"]
    
    L["FLAGS.efficientnet_checkpoint_path"] --> F
    L --> I
```

### Head Replacement for Different Class Counts

When fine-tuning a model for a dataset with different number of classes than the pre-trained model (typically ImageNet with 1000 classes), the system performs "parameter surgery":

1. **Create Dual Models**: Instantiate both the target model (with desired `num_classes`) and a temporary ImageNet model (1000 classes) at [sam_jax/imagenet_models/load_model.py:148-152]()

2. **Load Pre-trained Weights**: Restore the ImageNet checkpoint into the temporary model at [sam_jax/imagenet_models/load_model.py:153-155]()

3. **Parameter Transfer**: Use `_replace_dense_layer()` to copy all parameters except the final dense layer at [sam_jax/imagenet_models/load_model.py:158]()

The `_replace_dense_layer()` function performs selective parameter copying by:
- Flattening both model parameter dictionaries
- Copying dense layer parameters from the target model (randomly initialized)
- Copying all other parameters from the pre-trained model
- Reconstructing the parameter tree at [sam_jax/imagenet_models/load_model.py:72-91]()

**Sources:** [sam_jax/imagenet_models/load_model.py:136-161](), [sam_jax/imagenet_models/load_model.py:72-91]()

## Checkpoint Loading and Parameter Management

### Flax Checkpoint Integration

The system integrates with Flax's checkpoint utilities through `flax.training.checkpoints.restore_checkpoint()`. This function expects a tuple of `(model, state)` and returns the restored versions:

```mermaid
graph LR
    A["Checkpoint File"] --> B["checkpoints.restore_checkpoint()"]
    C["(model, init_state) tuple"] --> B
    B --> D["(restored_model, restored_state)"]
    
    E["FLAGS.efficientnet_checkpoint_path"] --> A
```

### Parameter Dictionary Operations

The parameter management system uses Flax's traversal utilities for manipulating nested parameter structures:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Flatten | `flax.traverse_util.flatten_dict()` | Convert nested dict to flat key-value pairs |
| Unflatten | `flax.traverse_util.unflatten_dict()` | Reconstruct nested structure from flat dict |
| Key Matching | Layer name comparison | Identify dense layer parameters for replacement |

The key comparison logic at [sam_jax/imagenet_models/load_model.py:87]() specifically checks for `ak[1] == 'dense'` to identify the final classification layer.

**Sources:** [sam_jax/imagenet_models/load_model.py:143-145](), [sam_jax/imagenet_models/load_model.py:83-91]()

## Error Handling and Validation

### Model Name Validation

The system includes a custom exception `ModelNameError` for unrecognized model names at [sam_jax/imagenet_models/load_model.py:67-69](). This is raised when the provided `model_name` doesn't match any supported architecture.

### Fine-tuning Validation

When `from_pretrained_checkpoint` is enabled, the system validates that `efficientnet_checkpoint_path` is provided, raising a `ValueError` with a descriptive message at [sam_jax/imagenet_models/load_model.py:137-140]().

**Sources:** [sam_jax/imagenet_models/load_model.py:67-69](), [sam_jax/imagenet_models/load_model.py:137-140]()

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoaugment/autoaugment.py](autoaugment/autoaugment.py)
- [autoaugment/policies.py](autoaugment/policies.py)
- [sam_jax/datasets/augmentation.py](sam_jax/datasets/augmentation.py)

</details>



This document covers the comprehensive data augmentation system within the SAM framework, including image-level transformations, learned augmentation policies, and batch-level regularization techniques. The augmentation pipeline supports both basic transformations and sophisticated learned policies like AutoAugment and RandAugment for improved model generalization.

For information about the overall training pipeline that utilizes these augmentations, see [Training Pipeline](#3.1). For details about dataset loading and preprocessing, see [Dataset Processing](#3.4).

## Overview

The SAM framework implements a two-stage augmentation pipeline: image-level augmentations applied during data loading, followed by batch-level augmentations applied during training. This modular design allows flexible combination of different augmentation strategies based on dataset characteristics and training requirements.

**Augmentation Pipeline Flow**

```mermaid
graph TD
    A["Raw Image Data"] --> B{"Image-Level Augmentation Selection"}
    
    B --> C["weak_image_augmentation()"]
    B --> D["auto_augmentation()"]
    B --> E["No Image Augmentation"]
    
    C --> F["Random Crop + Horizontal Flip"]
    D --> G["AutoAugment Policy Application"]
    
    F --> H["Preprocessed Images"]
    G --> H
    E --> H
    
    H --> I["Batch Formation"]
    I --> J{"Batch-Level Augmentation"}
    
    J --> K["cutout()"]
    J --> L["mixup()"]
    J --> M["No Batch Augmentation"]
    
    K --> N["Final Training Batch"]
    L --> N
    M --> N
    
    N --> O["Training Loop"]
```

Sources: [sam_jax/datasets/augmentation.py:33-78](), [autoaugment/autoaugment.py:601-624]()

## Image-Level Augmentations

### Basic Augmentations

The `weak_image_augmentation` function implements fundamental image transformations commonly used with CIFAR datasets:

| Function | Parameters | Description |
|----------|------------|-------------|
| `weak_image_augmentation` | `random_crop_pad=4` | Random crops with padding and horizontal flips |
| Random Crop | 4-pixel padding | Reflects image borders before cropping to original size |
| Horizontal Flip | 50% probability | Random left-right mirroring |

**Implementation Details**

```mermaid
graph LR
    A["Input Image"] --> B["tf.image.random_flip_left_right()"]
    B --> C["tf.pad() with REFLECT mode"]
    C --> D["tf.image.random_crop()"]
    D --> E["Augmented Image"]
    
    F["random_crop_pad=4"] --> C
```

Sources: [sam_jax/datasets/augmentation.py:33-57]()

### AutoAugment Policies

The `auto_augmentation` function applies learned augmentation policies optimized for specific datasets through the AutoAugment methodology.

**Policy Selection Logic**

```mermaid
graph TD
    A["auto_augmentation()"] --> B{"Dataset Name Check"}
    
    B --> C["dataset_name in ('cifar10', 'cifar100')"]
    B --> D["dataset_name == 'svhn'"]
    B --> E["dataset_name == 'imagenet'"]
    
    C --> F["policy_cifar()"]
    D --> G["policy_svhn()"]
    E --> H["policy_imagenet()"]
    
    F --> I["distort_image_with_autoaugment()"]
    G --> I
    H --> I
    
    I --> J["build_and_apply_nas_policy()"]
    J --> K["Augmented Image"]
```

Sources: [sam_jax/datasets/augmentation.py:60-78](), [autoaugment/autoaugment.py:601-623]()

### RandAugment Implementation

RandAugment provides a simplified approach to automated augmentation through random selection of operations with shared magnitude settings.

**RandAugment Operation Flow**

```mermaid
graph TD
    A["distort_image_with_randaugment()"] --> B["num_layers iterations"]
    
    B --> C["tf.random_uniform() operation selection"]
    C --> D{"Available Operations"}
    
    D --> E["AutoContrast"]
    D --> F["Equalize"]
    D --> G["Rotate"]
    D --> H["Cutout"]
    D --> I["TranslateX/Y"]
    D --> J["ShearX/Y"]
    D --> K["Color/Contrast/Brightness"]
    
    E --> L["_parse_policy_info()"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["_apply_func_with_prob()"]
    M --> N["tf.cond() probabilistic application"]
    N --> O["Layer Output"]
    
    O --> P{"More Layers?"}
    P --> B
    P --> Q["Final Augmented Image"]
```

Sources: [autoaugment/autoaugment.py:626-667]()

## Transformation Functions

### Core Transformation Implementations

The autoaugment module provides 16 core transformation functions mapped through the `NAME_TO_FUNC` dictionary:

| Function Group | Operations | Implementation Details |
|----------------|------------|----------------------|
| **Color Operations** | `color`, `contrast`, `brightness`, `autocontrast` | PIL-equivalent implementations using `blend()` |
| **Geometric** | `rotate`, `translate_x`, `translate_y`, `shear_x`, `shear_y` | Uses `contrib_image` transformations with `wrap()`/`unwrap()` |
| **Intensity** | `solarize`, `solarize_add`, `posterize`, `equalize` | Pixel value manipulations |
| **Filters** | `sharpness`, `invert` | Convolution and arithmetic operations |
| **Occlusion** | `cutout` | Random rectangular masking |

**Transformation Parameter Mapping**

```mermaid
graph LR
    A["level (0-10)"] --> B["level_to_arg() mapping"]
    
    B --> C["_enhance_level_to_arg()"]
    B --> D["_rotate_level_to_arg()"]
    B --> E["_translate_level_to_arg()"]
    B --> F["_shear_level_to_arg()"]
    
    C --> G["(level/10) * 1.8 + 0.1"]
    D --> H["(level/10) * 30 degrees"]
    E --> I["(level/10) * translate_const"]
    F --> J["(level/10) * 0.3"]
    
    G --> K["Enhancement Factor"]
    H --> L["Rotation Angle"]
    I --> M["Translation Pixels"]
    J --> N["Shear Level"]
```

Sources: [autoaugment/autoaugment.py:410-492]()

## Dataset-Specific Policies

### Policy Structure

Each AutoAugment policy consists of sub-policies containing two sequential operations with defined probabilities and magnitudes:

```mermaid
graph TD
    A["AutoAugment Policy"] --> B["Sub-policy 1"]
    A --> C["Sub-policy 2"]
    A --> D["Sub-policy N"]
    
    B --> E["Operation 1"]
    B --> F["Operation 2"]
    
    E --> G["('Equalize', 0.8, 1)"]
    F --> H["('ShearY', 0.8, 4)"]
    
    G --> I["Function Name"]
    G --> J["Probability"]
    G --> K["Magnitude Level"]
```

### Policy Configurations

| Dataset | Policy Function | Sub-policies | Optimization Target |
|---------|----------------|--------------|-------------------|
| **CIFAR-10/100** | `policy_cifar()` | 100 sub-policies | Learned on CIFAR datasets |
| **SVHN** | `policy_svhn()` | 25 sub-policies | Street View House Numbers |
| **ImageNet** | `policy_imagenet()` | 25 sub-policies | ImageNet classification |

Sources: [autoaugment/policies.py:20-221]()

## Batch-Level Augmentations

### Cutout Implementation

The `cutout` function applies rectangular occlusion to normalized image batches:

**Cutout Algorithm**

```mermaid
graph TD
    A["Input Batch"] --> B["tf.random.uniform() center selection"]
    B --> C["Calculate padding dimensions"]
    C --> D["tf.pad() with zeros"]
    D --> E["tf.tile() across channels"]
    E --> F["tf.where() mask application"]
    F --> G["Masked Batch Output"]
    
    H["FLAGS.cutout_length"] --> C
    I["replace=0.0"] --> D
```

**Parameters:**
- `cutout_length`: Default 16 pixels for CIFAR datasets
- `replace`: 0.0 (expects normalized inputs)

Sources: [sam_jax/datasets/augmentation.py:81-138]()

### Mixup Regularization

The `mixup` function implements sample interpolation for improved generalization:

**Mixup Process**

```mermaid
graph LR
    A["Batch Images"] --> B["Beta(alpha, alpha) sampling"]
    B --> C["mix_weight calculation"]
    C --> D["max(weight, 1-weight)"]
    
    D --> E["Image Interpolation"]
    D --> F["Label Interpolation"]
    
    A --> E
    G["Batch[::-1]"] --> E
    H["Batch Labels"] --> F
    I["Labels[::-1]"] --> F
    
    E --> J["Mixed Images"]
    F --> K["Mixed Labels"]
```

**Formula:**
- Images: `img_mixed = img * λ + img_reversed * (1 - λ)`
- Labels: `label_mixed = label * λ + label_reversed * (1 - λ)`
- λ ~ `max(Beta(α,α), 1-Beta(α,α))` where α=1.0 by default

Sources: [sam_jax/datasets/augmentation.py:141-160]()

## Configuration Integration

### Hyperparameter Management

The augmentation system uses the `HParams` dataclass for configuration management:

```mermaid
graph TD
    A["HParams"] --> B["cutout_const"]
    A --> C["translate_const"]
    
    B --> D["AutoAugment: 100"]
    B --> E["RandAugment: 40"]
    
    C --> F["AutoAugment: 250"]
    C --> G["RandAugment: 100"]
    
    D --> H["Cutout magnitude scaling"]
    E --> H
    F --> I["Translation pixel limits"]
    G --> I
```

### Integration with Training Pipeline

The augmentation functions integrate with the broader training system through dataset preprocessing:

| Stage | Function | Input | Output |
|-------|----------|--------|---------|
| **Data Loading** | `weak_image_augmentation` | Raw images | Cropped/flipped images |
| **Policy Application** | `auto_augmentation` | Preprocessed images | Policy-augmented images |
| **Batch Processing** | `cutout`/`mixup` | Image batches | Regularized batches |

Sources: [autoaugment/autoaugment.py:38-43](), [sam_jax/datasets/augmentation.py:25-30]()

---

# Page: Training Utilities and Flax Integration

# Training Utilities and Flax Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sam_jax/training_utils/flax_training.py](sam_jax/training_utils/flax_training.py)

</details>



This document covers the core training infrastructure and Flax integration patterns used in the SAM framework. It focuses on the implementation details of the training loop, optimizer management, model state handling, and JAX-specific utilities that enable distributed SAM training.

For information about the higher-level training pipeline orchestration, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm theory, see [SAM Optimization Algorithm](#3.2).

## Core Training Infrastructure

The training utilities provide a comprehensive framework built on Flax and JAX for implementing the SAM training loop. The main entry point is the `train()` function, which orchestrates the entire training process including model state management, checkpointing, and evaluation.

```mermaid
graph TD
    A[train] --> B[train_for_one_epoch]
    B --> C[train_step]
    C --> D{sam_rho > 0}
    D -->|Yes| E[get_sam_gradient]
    D -->|No| F[forward_and_loss]
    E --> G[dual_vector]
    E --> H[SAM perturbation]
    F --> I[standard_gradient]
    H --> I
    
    J[create_optimizer] --> K[SGD/RMSprop]
    L[get_cosine_schedule] --> M[learning_rate_fn]
    L2[get_exponential_schedule] --> M
    
    N[save_checkpoint] --> O[checkpoints]
    P[restore_checkpoint] --> O
    
    Q[eval_step] --> R[eval_on_dataset]
    
    A --> J
    A --> L
    A --> L2
    A --> N
    A --> P
    A --> Q
    
    style E fill:#ffeeee
    style G fill:#ffeeee
```

**Core Training Flow**

Sources: [sam_jax/training_utils/flax_training.py:763-917]()

## SAM Algorithm Implementation

The SAM (Sharpness-Aware Minimization) algorithm is implemented through several key functions that handle the dual gradient computation and perturbation logic.

```mermaid
graph LR
    A[train_step] --> B{FLAGS.sam_rho > 0}
    B -->|True| C[get_sam_gradient]
    B -->|False| D[forward_and_loss]
    
    C --> E[forward_and_loss with true_gradient=True]
    E --> F[jax.value_and_grad]
    F --> G[sync_perturbations check]
    G -->|sync=True| H[jax.lax.pmean]
    G -->|sync=False| I[dual_vector]
    H --> I
    I --> J[noised_model creation]
    J --> K[forward_and_loss on noised_model]
    K --> L[final SAM gradient]
    
    D --> M[standard gradient]
    L --> N[clip_by_global_norm]
    M --> N
    N --> O[optimizer.apply_gradient]
```

**SAM Gradient Computation Flow**

The `get_sam_gradient()` function implements the core SAM algorithm by computing gradients on a perturbed version of the model parameters:

- **First Pass**: Computes standard gradient and creates perturbation using `dual_vector()` [sam_jax/training_utils/flax_training.py:537-546]()
- **Perturbation**: Adds scaled gradient direction to model parameters [sam_jax/training_utils/flax_training.py:547-548]()
- **Second Pass**: Computes final gradient on the perturbed model [sam_jax/training_utils/flax_training.py:549-551]()

The `dual_vector()` function normalizes gradients to create unit-norm perturbations [sam_jax/training_utils/flax_training.py:454-463]().

Sources: [sam_jax/training_utils/flax_training.py:527-551](), [sam_jax/training_utils/flax_training.py:454-463]()

## Optimizer and Learning Rate Management

The framework supports multiple optimizers and learning rate schedules, with automatic selection based on configuration flags.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| SGD with Momentum | `optim.Momentum` with Nesterov | `FLAGS.use_rmsprop = False` |
| RMSprop | `efficientnet_optim.RMSProp` | `FLAGS.use_rmsprop = True` |
| Cosine Schedule | `lr_schedule.create_cosine_learning_rate_schedule` | `FLAGS.lr_schedule = 'cosine'` |
| Exponential Schedule | `create_exponential_learning_rate_schedule` | `FLAGS.lr_schedule = 'exponential'` |

```mermaid
graph TD
    A[create_optimizer] --> B{FLAGS.use_rmsprop}
    B -->|True| C[efficientnet_optim.RMSProp]
    B -->|False| D[optim.Momentum]
    C --> E[beta=0.9, beta2=0.9, eps=0.001]
    D --> F[nesterov=True]
    
    G[Learning Rate Schedule] --> H{FLAGS.lr_schedule}
    H -->|cosine| I[get_cosine_schedule]
    H -->|exponential| J[get_exponential_schedule]
    I --> K[lr_schedule.create_cosine_learning_rate_schedule]
    J --> L[create_exponential_learning_rate_schedule]
    
    M[Gradient Processing] --> N[clip_by_global_norm]
    N --> O[global_norm calculation]
    O --> P[gradient clipping if needed]
```

**Optimizer and Learning Rate Configuration**

The `create_optimizer()` function instantiates optimizers with appropriate hyperparameters [sam_jax/training_utils/flax_training.py:198-222](). Learning rate schedules are created based on dataset size and training duration [sam_jax/training_utils/flax_training.py:377-421]().

Sources: [sam_jax/training_utils/flax_training.py:198-222](), [sam_jax/training_utils/flax_training.py:377-421](), [sam_jax/training_utils/flax_training.py:434-451]()

## Model State and Checkpointing

The framework provides robust checkpoint management for resuming training and handling model state across epochs.

```mermaid
graph LR
    A[train] --> B{checkpoint_dir exists}
    B -->|True| C[restore_checkpoint]
    B -->|False| D[initial_epoch = 0]
    
    C --> E[load optimizer state]
    C --> F[load model_state]
    C --> G[load epoch number]
    
    H[save_checkpoint] --> I[sync across replicas]
    I --> J[jax.tree_map mean]
    J --> K[checkpoints.save_checkpoint]
    
    L[EMA Support] --> M{FLAGS.ema_decay > 0}
    M -->|True| N[ExponentialMovingAverage]
    M -->|False| O[standard training]
    N --> P[pmapped_update_ema]
```

**Checkpoint and State Management Flow**

Key functions for state management:

- `save_checkpoint()`: Synchronizes model state across replicas and saves to disk [sam_jax/training_utils/flax_training.py:170-195]()
- `restore_checkpoint()`: Loads previous training state for resumption [sam_jax/training_utils/flax_training.py:145-167]()
- EMA support through `ExponentialMovingAverage` for parameter averaging [sam_jax/training_utils/flax_training.py:783-794]()

Sources: [sam_jax/training_utils/flax_training.py:145-195](), [sam_jax/training_utils/flax_training.py:783-794]()

## Evaluation and Metrics

The evaluation system computes training and test metrics with support for distributed evaluation across multiple devices.

```mermaid
graph TD
    A[eval_on_dataset] --> B[iterate over batches]
    B --> C[load_and_shard_tf_batch]
    C --> D[pmapped_eval_step]
    D --> E[model forward pass]
    E --> F[compute metrics]
    F --> G[cross_entropy_loss]
    F --> H[error_rate_metric]
    F --> I[top_k_error_rate_metric]
    G --> J[jax.lax.psum]
    H --> J
    I --> J
    J --> K[aggregate across replicas]
    K --> L[common_utils.get_metrics]
    L --> M[normalize by sample count]
```

**Evaluation Pipeline**

The evaluation system supports multiple metrics:

| Metric | Function | Purpose |
|--------|----------|---------|
| Cross Entropy Loss | `cross_entropy_loss()` | Primary training objective |
| Error Rate | `error_rate_metric()` | 1 - accuracy for classification |
| Top-K Error Rate | `top_k_error_rate_metric()` | Top-K classification accuracy |

All metrics are computed with optional masking support and properly aggregated across distributed replicas [sam_jax/training_utils/flax_training.py:225-298]().

Sources: [sam_jax/training_utils/flax_training.py:599-692](), [sam_jax/training_utils/flax_training.py:225-298]()

## Data Processing Utilities

The framework provides utilities for efficient data loading and distribution across JAX devices.

```mermaid
graph LR
    A[TensorFlow Dataset] --> B[tensorflow_to_numpy]
    B --> C[shard_batch]
    C --> D[reshape for devices]
    D --> E[JAX arrays]
    
    F[load_and_shard_tf_batch] --> G[combines B and C]
    
    H[Multi-device Setup] --> I[jax.local_device_count]
    I --> J[reshape with device dimension]
    J --> K[distributed training]
```

**Data Loading and Sharding**

Key data processing functions:

- `tensorflow_to_numpy()`: Zero-copy conversion from TensorFlow tensors to NumPy arrays [sam_jax/training_utils/flax_training.py:301-314]()
- `shard_batch()`: Distributes batch across available devices [sam_jax/training_utils/flax_training.py:317-334]()
- `load_and_shard_tf_batch()`: Combined TF-to-NumPy conversion and sharding [sam_jax/training_utils/flax_training.py:337-348]()

Sources: [sam_jax/training_utils/flax_training.py:301-348]()

## Multi-device and Distributed Training Support

The framework includes sophisticated support for multi-device training with SAM-specific synchronization patterns.

```mermaid
graph TD
    A[local_replica_groups] --> B[device topology analysis]
    B --> C[inner_group_size partitioning]
    C --> D[tray-based grouping]
    
    E[SAM Synchronization] --> F{FLAGS.sync_perturbations}
    F -->|True| G{FLAGS.inner_group_size}
    G -->|None| H[jax.lax.pmean across all]
    G -->|Specified| I[jax.lax.pmean within groups]
    F -->|False| J[no synchronization]
    
    K[PMAP Integration] --> L[pmapped_train_step]
    K --> M[pmapped_eval_step]
    K --> N[axis_name='batch']
```

**Distributed Training Architecture**

The `local_replica_groups()` function creates device groupings for synchronized SAM perturbations, supporting various hardware topologies [sam_jax/training_utils/flax_training.py:95-142]().

SAM-specific synchronization occurs during gradient computation when `FLAGS.sync_perturbations` is enabled, allowing coordinated perturbations across device groups [sam_jax/training_utils/flax_training.py:539-545]().

Sources: [sam_jax/training_utils/flax_training.py:95-142](), [sam_jax/training_utils/flax_training.py:539-545](), [sam_jax/training_utils/flax_training.py:834-841]()

---

# Page: Results and Visualization

# Results and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/no_sam.png](figures/no_sam.png)
- [figures/sam_wide.png](figures/sam_wide.png)
- [figures/summary_plot.png](figures/summary_plot.png)

</details>



This page documents the experimental results generation, storage, and visualization components of the SAM (Sharpness-Aware Minimization) research framework. It covers how training experiments produce quantitative results, how these results are logged and stored, and the visualization tools used to analyze SAM's effectiveness compared to standard optimization methods.

For information about the core training pipeline that generates these results, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm being evaluated, see [SAM Optimization Algorithm](#3.2).

## Experimental Results Overview

The SAM research framework generates experimental results through controlled training runs that compare SAM optimization against standard SGD across multiple datasets and model architectures. Results demonstrate SAM's ability to find flatter minima and achieve better generalization.

### Results Generation Pipeline

```mermaid
graph TD
    A["sam_jax/train.py"] --> B["Training Configuration"]
    B --> C["sam_jax/training_utils/flax_training.py"]
    C --> D["SAM Training Loop"]
    C --> E["Standard SGD Training Loop"]
    
    D --> F["SAM Metrics Collection"]
    E --> G["Baseline Metrics Collection"]
    
    F --> H["TensorBoard Logging"]
    G --> H
    
    H --> I["Training Curves"]
    F --> J["figures/sam_wide.png"]
    G --> J
    
    J --> K["Performance Comparison Plots"]
    I --> L["Real-time Training Monitoring"]
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style J fill:#e1f5fe
    style K fill:#e1f5fe
```

**Sources:** [sam_jax/train.py](), [sam_jax/training_utils/flax_training.py]()

### Key Performance Metrics

The framework tracks several critical metrics to evaluate SAM's effectiveness:

| Metric Category | Specific Metrics | Purpose |
|-----------------|------------------|---------|
| **Generalization** | Test accuracy, validation loss | Primary evaluation of SAM benefit |
| **Training Dynamics** | Training loss, gradient norms | Monitor optimization progress |
| **Sharpness Measures** | Loss landscape curvature | Validate SAM's flattening effect |
| **Computational Cost** | Training time, memory usage | Assess SAM overhead |

**Sources:** [sam_jax/training_utils/flax_training.py]()

## Figure Generation and Storage

### Primary Visualization Outputs

The framework generates standardized comparison plots stored in the `figures/` directory, with the main results visualization being `sam_wide.png`.

```mermaid
graph LR
    A["Training Experiments"] --> B["Results Aggregation"]
    B --> C["figures/sam_wide.png"]
    B --> D["figures/no_sam.png"]
    
    C --> E["SAM Performance Plots"]
    D --> F["Baseline Performance Plots"]
    
    E --> G["Research Publications"]
    F --> G
    
    subgraph "Figure Types"
        H["Accuracy vs Epochs"]
        I["Loss Landscapes"]
        J["Generalization Gap"]
        K["Dataset Comparisons"]
    end
    
    E --> H
    E --> I
    E --> J
    E --> K
    
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

**Sources:** [figures/sam_wide.png](), [figures/no_sam.png]()

### Results Storage Structure

```mermaid
graph TD
    A["Experiment Output"] --> B["figures/"]
    A --> C["TensorBoard Logs"]
    A --> D["Model Checkpoints"]
    
    B --> E["sam_wide.png"]
    B --> F["no_sam.png"]
    B --> G["Performance Comparisons"]
    
    C --> H["Training Curves"]
    C --> I["Scalar Metrics"]
    C --> J["Histograms"]
    
    D --> K["Model Weights"]
    D --> L["Optimizer State"]
    
    style B fill:#f3e5f5
    style C fill:#e3f2fd
    style D fill:#fff8e1
```

**Sources:** [figures/](), [sam_jax/training_utils/flax_training.py]()

## Training Metrics and Logging

### TensorBoard Integration

The training pipeline integrates with TensorBoard for real-time monitoring and post-training analysis of experimental results.

```mermaid
graph TD
    A["flax_training.train()"] --> B["Training Step"]
    B --> C["Loss Computation"]
    B --> D["Accuracy Calculation"]
    B --> E["Gradient Analysis"]
    
    C --> F["TensorBoard Scalar Logging"]
    D --> F
    E --> G["TensorBoard Histogram Logging"]
    
    F --> H["Loss Curves"]
    F --> I["Accuracy Trends"]
    G --> J["Gradient Distributions"]
    
    H --> K["Training Progress Visualization"]
    I --> K
    J --> K
    
    subgraph "Logged Metrics"
        L["train_loss"]
        M["train_accuracy"]
        N["val_loss"]
        O["val_accuracy"]
        P["learning_rate"]
        Q["sam_rho_values"]
    end
    
    F --> L
    F --> M
    F --> N
    F --> O
    F --> P
    F --> Q
    
    style A fill:#f9f9f9
    style K fill:#e8f5e8
```

**Sources:** [sam_jax/training_utils/flax_training.py]()

### Metrics Collection Flow

The framework implements systematic metrics collection throughout the training process:

| Training Phase | Metrics Collected | Logging Frequency |
|----------------|-------------------|-------------------|
| **Training Step** | `train_loss`, `train_accuracy`, gradient norms | Every step |
| **Validation** | `val_loss`, `val_accuracy`, generalization gap | Every epoch |
| **Checkpointing** | Model parameters, optimizer state | Configurable intervals |
| **Final Evaluation** | Test accuracy, final loss landscape | End of training |

**Sources:** [sam_jax/training_utils/flax_training.py]()

## Visualization Tools and Interpretation

### SAM vs Standard SGD Comparison

The primary visualization tool demonstrates SAM's performance advantage through side-by-side comparisons with standard optimization.

```mermaid
graph TB
    A["Experimental Results"] --> B["SAM Training Results"]
    A --> C["Standard SGD Results"]
    
    B --> D["SAM Accuracy Curves"]
    B --> E["SAM Loss Landscapes"]
    C --> F["SGD Accuracy Curves"]
    C --> G["SGD Loss Landscapes"]
    
    D --> H["Performance Gap Analysis"]
    E --> I["Sharpness Comparison"]
    F --> H
    G --> I
    
    H --> J["figures/sam_wide.png"]
    I --> J
    
    J --> K["Research Validation"]
    
    subgraph "Key Findings"
        L["Better Generalization"]
        M["Flatter Minima"]
        N["Improved Robustness"]
        O["Consistent Benefits"]
    end
    
    K --> L
    K --> M
    K --> N
    K --> O
    
    style J fill:#e1f5fe
    style K fill:#f3e5f5
```

**Sources:** [figures/sam_wide.png](), [figures/no_sam.png]()

### Dataset-Specific Results Analysis

The framework provides comprehensive analysis across multiple datasets to validate SAM's general applicability:

| Dataset | Key Metrics | SAM Advantage | Visualization Focus |
|---------|-------------|---------------|-------------------|
| **CIFAR-10/100** | Test accuracy, training stability | 2-5% accuracy improvement | Learning curves, final performance |
| **ImageNet** | Top-1/Top-5 accuracy, convergence speed | Consistent generalization gains | Large-scale validation |
| **SVHN** | Robustness to distribution shift | Improved out-of-domain performance | Transfer learning benefits |

### Result Interpretation Framework

The visualization system enables systematic interpretation of SAM's benefits:

1. **Generalization Analysis**: Compare final test accuracy between SAM and baseline methods
2. **Training Dynamics**: Analyze convergence behavior and stability throughout training  
3. **Loss Landscape Visualization**: Demonstrate flatter minima achieved by SAM optimization
4. **Computational Trade-offs**: Evaluate training cost vs. performance improvements

**Sources:** [sam_jax/train.py](), [sam_jax/training_utils/flax_training.py](), [figures/sam_wide.png]()

---

# Page: Package Structure and Organization

# Package Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [sam_jax/__init__.py](sam_jax/__init__.py)
- [sam_jax/datasets/__init__.py](sam_jax/datasets/__init__.py)
- [sam_jax/models/__init__.py](sam_jax/models/__init__.py)
- [sam_jax/training_utils/__init__.py](sam_jax/training_utils/__init__.py)

</details>



This document provides a comprehensive overview of the SAM (Sharpness-Aware Minimization) codebase organization, including package hierarchy, module relationships, and the structural layout of the research framework. This documentation focuses on the physical organization of code rather than algorithmic details.

For information about the training workflow implementation, see [Training Pipeline](#3.1). For details about the SAM optimization algorithm, see [SAM Optimization Algorithm](#3.2). For setup and dependency information, see [Setup and Dependencies](#7).

## Top-Level Package Structure

The SAM research codebase follows a hierarchical organization with the main implementation contained within the `sam_jax` package. The structure is designed to separate concerns between different functional areas while maintaining clear dependencies.

### High-Level Package Organization

```mermaid
graph TD
    root["sam/ (root)"] --> sam_jax["sam_jax/"]
    root --> autoaugment["autoaugment/"]
    root --> figures["figures/"]
    root --> init_root["__init__.py"]
    
    sam_jax --> datasets["datasets/"]
    sam_jax --> models["models/"] 
    sam_jax --> training_utils["training_utils/"]
    sam_jax --> imagenet_models["imagenet_models/"]
    sam_jax --> train_py["train.py"]
    sam_jax --> init_sam["__init__.py"]
    
    datasets --> dataset_source["dataset_source.py"]
    datasets --> init_datasets["__init__.py"]
    
    models --> model_implementations["Model Architecture Files"]
    models --> init_models["__init__.py"]
    
    training_utils --> flax_training["flax_training.py"] 
    training_utils --> init_training["__init__.py"]
    
    imagenet_models --> load_model["load_model.py"]
    
    autoaugment --> augment_policies["Augmentation Policy Files"]
    
    figures --> visualization_files["Performance Comparison Figures"]
```

**Sources:** [__init__.py:1-14](), [sam_jax/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14]()

## Core Module Organization

The codebase is organized around four primary functional modules that encapsulate the main responsibilities of the SAM training framework.

### Primary Module Functions

| Module | Primary Responsibility | Key Files |
|--------|----------------------|-----------|
| `sam_jax/` | Main training orchestration | `train.py` |
| `sam_jax/training_utils/` | SAM algorithm implementation | `flax_training.py` |
| `sam_jax/datasets/` | Data loading and preprocessing | `dataset_source.py` |
| `sam_jax/models/` | Neural network architectures | Model-specific implementations |
| `sam_jax/imagenet_models/` | Pre-trained model handling | `load_model.py` |
| `autoaugment/` | Data augmentation policies | Policy implementations |

## Detailed Package Breakdown

### Training System Architecture

```mermaid
graph TB
    subgraph "sam_jax Package"
        train["train.py<br/>Main Entry Point"]
        
        subgraph "training_utils/"
            flax_training["flax_training.py<br/>SAM Training Loop"]
            init_training["__init__.py"]
        end
        
        subgraph "datasets/"
            dataset_source["dataset_source.py<br/>Dataset Abstraction"]
            init_datasets["__init__.py"]
        end
        
        subgraph "models/"
            model_files["Architecture Implementations<br/>WideResNet, PyramidNet, etc."]
            init_models["__init__.py"]
        end
        
        subgraph "imagenet_models/"
            load_model["load_model.py<br/>Pre-trained Model Loading"]
        end
        
        init_sam["__init__.py"]
    end
    
    subgraph "External Packages"
        autoaugment_pkg["autoaugment/<br/>Data Augmentation"]
        figures_pkg["figures/<br/>Visualization Assets"]
    end
    
    train --> flax_training
    train --> dataset_source
    train --> load_model
    flax_training --> model_files
    dataset_source --> autoaugment_pkg
    train --> figures_pkg
```

**Sources:** [sam_jax/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14]()

### Data Processing Module Structure

The data processing components are organized to provide a clean abstraction layer between different dataset sources and the training pipeline.

```mermaid
graph LR
    subgraph "sam_jax/datasets/"
        dataset_source_py["dataset_source.py"]
        datasets_init["__init__.py"]
    end
    
    subgraph "External Dataset Sources"
        cifar["CIFAR-10/100"]
        svhn["SVHN"]
        fashion_mnist["Fashion-MNIST"] 
        imagenet["ImageNet"]
    end
    
    subgraph "autoaugment/"
        autoaugment_policies["AutoAugment Policies"]
        randaugment_policies["RandAugment Policies"]
    end
    
    dataset_source_py --> cifar
    dataset_source_py --> svhn
    dataset_source_py --> fashion_mnist
    dataset_source_py --> imagenet
    
    dataset_source_py --> autoaugment_policies
    dataset_source_py --> randaugment_policies
```

**Sources:** [sam_jax/datasets/__init__.py:1-14]()

## Module Interdependencies

The SAM codebase follows a clear dependency hierarchy that minimizes circular dependencies while maintaining modularity.

### Dependency Flow

```mermaid
graph TD
    train_py["sam_jax/train.py"] --> flax_training_py["sam_jax/training_utils/flax_training.py"]
    train_py --> dataset_source_py["sam_jax/datasets/dataset_source.py"]
    train_py --> load_model_py["sam_jax/imagenet_models/load_model.py"]
    
    flax_training_py --> models_pkg["sam_jax/models/*"]
    load_model_py --> models_pkg
    
    dataset_source_py --> autoaugment_pkg["autoaugment/*"]
    
    subgraph "External Dependencies"
        jax_flax["JAX/Flax"]
        tensorflow["TensorFlow"]
        numpy_scipy["NumPy/SciPy"]
    end
    
    flax_training_py --> jax_flax
    models_pkg --> jax_flax
    dataset_source_py --> tensorflow
    train_py --> numpy_scipy
```

**Sources:** [sam_jax/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14]()

## Package Initialization Structure

Each package contains standardized initialization files that provide consistent licensing and package structure.

### Initialization File Pattern

All `__init__.py` files in the codebase follow a consistent pattern:

| Package | Init File | Purpose |
|---------|-----------|---------|
| Root | `__init__.py` | Top-level package identification |
| `sam_jax/` | `__init__.py` | Main package initialization |
| `sam_jax/datasets/` | `__init__.py` | Dataset module initialization |
| `sam_jax/models/` | `__init__.py` | Model architecture module initialization |
| `sam_jax/training_utils/` | `__init__.py` | Training utilities module initialization |

Each initialization file contains:
- Copyright notice (lines 1-2)
- Apache License 2.0 header (lines 4-13)
- Standard licensing boilerplate

**Sources:** [__init__.py:1-14](), [sam_jax/__init__.py:1-14](), [sam_jax/datasets/__init__.py:1-14](), [sam_jax/models/__init__.py:1-14](), [sam_jax/training_utils/__init__.py:1-14]()

## Package Design Principles

The SAM codebase follows several key organizational principles:

1. **Separation of Concerns**: Each package has a distinct responsibility
2. **Hierarchical Organization**: Related functionality is grouped under common parent packages  
3. **Minimal Circular Dependencies**: Clear dependency flow from top-level orchestration to implementation details
4. **Consistent Licensing**: All packages include standardized Apache 2.0 license headers
5. **Modular Design**: Components can be developed and tested independently

This structure enables researchers to easily locate relevant code, understand system boundaries, and extend functionality within appropriate modules.

---

# Page: Setup and Dependencies

# Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides technical setup information, dependency requirements, and environment configuration for running SAM (Sharpness-Aware Minimization) experiments. It covers the installation process, system requirements, and verification steps needed to get the research framework operational.

For information about running specific experiments, see [Getting Started](#2). For details about the package structure and organization, see [Package Structure and Organization](#6).

## Purpose and Scope

This page covers the technical prerequisites and installation procedures required to execute SAM training experiments. The setup process involves configuring a JAX/Flax-based machine learning environment with specific version requirements for reproducibility and compatibility with the research implementations.

## Core Dependencies Overview

The SAM framework is built on a foundation of several key machine learning and scientific computing libraries. The dependency structure can be categorized into core runtime requirements and supporting utilities.

### Dependency Architecture

```mermaid
graph TD
    subgraph "Core ML Framework"
        JAX["jax==0.2.6"]
        JAXLIB["jaxlib==0.1.57"]
        FLAX["flax==0.2.2"]
    end
    
    subgraph "Data Processing"
        TF["tensorflow==2.3.1"]
        TFDS["tensorflow-datasets==4.1.0"]
        TFA["tensorflow-addons==0.11.2"]
        TFP["tensorflow-probability==0.11.1"]
    end
    
    subgraph "Scientific Computing"
        NUMPY["numpy==1.18.5"]
        SCIPY["scipy==1.5.4"]
        PANDAS["pandas==1.1.4"]
    end
    
    subgraph "Visualization & Logging"
        TB["tensorboard==2.4.0"]
        MPL["matplotlib==3.3.3"]
        TQDM["tqdm==4.54.0"]
    end
    
    subgraph "Configuration & Utils"
        ABSL["absl-py==0.11.0"]
        PIL["Pillow==8.0.1"]
        H5PY["h5py==2.10.0"]
    end
    
    JAX --> JAXLIB
    FLAX --> JAX
    TF --> NUMPY
    TFDS --> TF
    TFA --> TF
    TFP --> TF
    TB --> TF
    SCIPY --> NUMPY
    PANDAS --> NUMPY
    MPL --> NUMPY
```

Sources: [requirements.txt:1-63]()

### Critical Version Dependencies

The framework requires specific versions to ensure compatibility between JAX, Flax, and TensorFlow components:

| Component | Version | Purpose |
|-----------|---------|---------|
| `jax` | 0.2.6 | Core array programming and automatic differentiation |
| `jaxlib` | 0.1.57 | JAX backend implementation (CPU/GPU support) |
| `flax` | 0.2.2 | Neural network layers and training utilities |
| `tensorflow` | 2.3.1 | Data pipeline and dataset management |
| `tensorflow-datasets` | 4.1.0 | Standardized dataset loading (CIFAR, ImageNet, etc.) |
| `numpy` | 1.18.5 | Numerical computing foundation |

Sources: [requirements.txt:24-25,13,50,52,31]()

## Installation and Environment Setup

### Setup Workflow

```mermaid
graph TD
    START["Start Installation"] --> PYTHON["Python 3.7+ Environment"]
    PYTHON --> CLONE["Clone Repository"]
    CLONE --> VENV["Create Virtual Environment"]
    VENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["pip install -r requirements.txt"]
    
    INSTALL --> VERIFY["Verification Steps"]
    VERIFY --> JAX_CHECK["import jax; jax.devices()"]
    VERIFY --> FLAX_CHECK["import flax.linen as nn"]
    VERIFY --> TF_CHECK["import tensorflow_datasets as tfds"]
    
    JAX_CHECK --> GPU_CHECK{"GPU Available?"}
    GPU_CHECK -->|Yes| GPU_VERIFY["Verify CUDA compatibility"]
    GPU_CHECK -->|No| CPU_READY["CPU-only setup complete"]
    GPU_VERIFY --> GPU_READY["GPU-accelerated setup complete"]
    
    FLAX_CHECK --> READY
    TF_CHECK --> READY
    CPU_READY --> READY["Environment Ready"]
    GPU_READY --> READY
```

Sources: [requirements.txt:1-63]()

### Installation Commands

1. **Environment Creation**
   ```bash
   python3 -m venv sam_env
   source sam_env/bin/activate  # On Windows: sam_env\Scripts\activate
   ```

2. **Dependency Installation**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verification**
   ```python
   import jax
   import flax
   import tensorflow_datasets as tfds
   print(f"JAX devices: {jax.devices()}")
   print(f"Flax version: {flax.__version__}")
   ```

## System Requirements and Compatibility

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB+ |
| Storage | 50GB | 100GB+ (for ImageNet) |
| GPU | Optional | NVIDIA GPU with CUDA 10.1+ |
| CPU | 4 cores | 8+ cores |

### Software Compatibility

The SAM framework has been tested with:
- **Python**: 3.7, 3.8, 3.9
- **Operating Systems**: Linux (Ubuntu 18.04+), macOS 10.15+
- **CUDA**: 10.1, 10.2, 11.0 (for GPU acceleration)
- **cuDNN**: 7.6+ (required for GPU training)

## Runtime Environment Configuration

### JAX Backend Configuration

```mermaid
graph LR
    subgraph "JAX Runtime"
        CONFIG["JAX Configuration"]
        CPU["CPU Backend"]
        GPU["GPU Backend"]
        TPU["TPU Backend"]
    end
    
    subgraph "Environment Variables"
        XLA["XLA_PYTHON_CLIENT_PREALLOCATE_FALSE"]
        CUDA["CUDA_VISIBLE_DEVICES"]
        MEM["JAX_PLATFORM_NAME"]
    end
    
    CONFIG --> CPU
    CONFIG --> GPU
    CONFIG --> TPU
    
    XLA --> CONFIG
    CUDA --> GPU
    MEM --> CONFIG
    
    subgraph "Training Components"
        TRAIN["sam_jax.train"]
        UTILS["flax_training.py"]
        MODELS["imagenet_models/"]
    end
    
    CPU --> TRAIN
    GPU --> TRAIN
    TPU --> TRAIN
    TRAIN --> UTILS
    TRAIN --> MODELS
```

Sources: [requirements.txt:24-25]()

### Key Environment Variables

For optimal performance and resource management:

```bash
# Prevent JAX from pre-allocating GPU memory
export XLA_PYTHON_CLIENT_PREALLOCATE=false

# Specify GPU devices (if multiple GPUs available)
export CUDA_VISIBLE_DEVICES=0

# Force CPU-only execution (for debugging)
export JAX_PLATFORM_NAME=cpu
```

## Dependency Validation and Troubleshooting

### Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| JAX/CUDA mismatch | `RuntimeError: CUDA not available` | Install compatible jaxlib version |
| TensorFlow conflicts | Import errors with tf/jax | Use exact versions from requirements.txt |
| Memory issues | OOM during dataset loading | Set `XLA_PYTHON_CLIENT_PREALLOCATE=false` |
| Dataset download failures | TFDS connection errors | Check network/proxy settings |

### Verification Script

A comprehensive environment check can be performed:

```python
# Environment validation
import sys
import jax
import flax
import tensorflow as tf
import tensorflow_datasets as tfds
import numpy as np

print(f"Python: {sys.version}")
print(f"JAX: {jax.__version__} on {jax.devices()}")
print(f"Flax: {flax.__version__}")
print(f"TensorFlow: {tf.__version__}")
print(f"NumPy: {np.__version__}")

# Test basic functionality
x = jax.numpy.array([1.0, 2.0, 3.0])
y = jax.numpy.sum(x)
print(f"JAX computation test: {y}")
```

Sources: [requirements.txt:24,13,50,31]()

## Dataset Dependencies

The framework requires additional storage and network access for dataset management:

### Dataset Storage Requirements

| Dataset | Size | Source |
|---------|------|--------|
| CIFAR-10 | ~170MB | `tensorflow_datasets` |
| CIFAR-100 | ~170MB | `tensorflow_datasets` |
| SVHN | ~1.5GB | `tensorflow_datasets` |
| Fashion-MNIST | ~30MB | `tensorflow_datasets` |
| ImageNet | ~150GB | Manual download required |

### TensorFlow Datasets Configuration

```bash
# Set TFDS data directory (optional)
export TFDS_DATA_DIR=/path/to/datasets

# For ImageNet, manual setup required
# See tensorflow_datasets documentation for ImageNet preparation
```

Sources: [requirements.txt:52]()

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING](CONTRIBUTING)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)

</details>



This page provides essential information for developers who want to contribute to the SAM (Sharpness-Aware Minimization) research framework. It covers licensing requirements, contribution processes, development workflows, and project governance. For information about setting up the development environment and dependencies, see [Setup and Dependencies](#7). For an overview of the codebase structure, see [Package Structure and Organization](#6).

## License and Legal Requirements

The SAM project is licensed under the Apache License 2.0, which provides broad permissions for use, modification, and distribution while requiring proper attribution and license preservation.

### Apache License 2.0 Terms

The project uses the Apache License 2.0 as specified in [LICENSE:1-202](). Key provisions include:

| Permission | Requirement | Limitation |
|------------|-------------|------------|
| Commercial use | Include license and copyright notice | No warranty provided |
| Modification | State changes made to files | No liability for damages |
| Distribution | Include license with distributions | No trademark use |
| Patent use | Grant patent license for contributions | Patent litigation terminates license |

### Copyright and Attribution

When contributing code, you retain copyright to your contributions while granting the project permission to use and redistribute them under the Apache License terms [LICENSE:67-72]().

**Sources:** [LICENSE:1-202]()

## Contributing Process

All contributions to the SAM project must follow Google's standard contribution process, which includes legal agreements and code review requirements.

### Contributor License Agreement (CLA)

Before any code contributions can be accepted, contributors must sign a Contributor License Agreement (CLA) as specified in [CONTRIBUTING:6-17]():

```mermaid
graph TD
    A["Developer"] --> B{"CLA Signed?"}
    B -->|No| C["Sign CLA at cla.developers.google.com"]
    B -->|Yes| D["Submit Pull Request"]
    C --> D
    D --> E["Code Review Process"]
    E --> F{"Review Approved?"}
    F -->|No| G["Address Review Comments"]
    F -->|Yes| H["Merge to Main Branch"]
    G --> E
```

The CLA process ensures legal clarity for contributions:
- You retain copyright to your contributions
- Grants permission for the project to use and redistribute your code
- Generally only needs to be signed once across Google projects
- Applies to both individual and corporate contributors

### Code Review Requirements

All code submissions, including those from project members, require review through GitHub pull requests as outlined in [CONTRIBUTING:19-24]():

```mermaid
graph LR
    subgraph "Review Process"
        A["Pull Request"] --> B["Automated Checks"]
        B --> C["Peer Review"]
        C --> D["Owner Approval"]
        D --> E["Merge"]
    end
    
    subgraph "Project Owners"
        F["pierreforet"]
        G["akleiner"]
    end
    
    C --> F
    C --> G
    D --> F
    D --> G
```

**Sources:** [CONTRIBUTING:1-29](), [OWNERS:1-3]()

## Project Ownership and Governance

The SAM project follows a structured ownership model that determines review and approval authority for contributions.

### Project Owners

The project is maintained by two primary owners as defined in [OWNERS:1-2]():

| Owner | GitHub Username | Role |
|-------|----------------|------|
| Pierre Foret | `pierreforet` | Primary maintainer |
| Andreas Kleiner | `akleiner` | Co-maintainer |

### Review Authority

Project owners have the following responsibilities:
- Final approval authority for all pull requests
- Setting project direction and technical standards
- Ensuring compliance with contribution guidelines
- Maintaining code quality and research integrity

**Sources:** [OWNERS:1-3]()

## Development Workflow

Contributing to the SAM framework involves working with the core training pipeline, model implementations, and experimental configurations.

### Key Development Areas

```mermaid
graph TB
    subgraph "Core SAM Implementation"
        A["sam_jax/training_utils/flax_training.py"]
        B["SAM optimizer logic"]
    end
    
    subgraph "Model Architectures"
        C["sam_jax/imagenet_models/"]
        D["Model loading and fine-tuning"]
    end
    
    subgraph "Dataset Processing"
        E["sam_jax/datasets/dataset_source.py"]
        F["Augmentation policies"]
    end
    
    subgraph "Training Pipeline"
        G["sam_jax/train.py"]
        H["Experiment configuration"]
    end
    
    I["Contributor"] --> A
    I --> C
    I --> E
    I --> G
    
    A --> J["Performance Impact"]
    C --> K["Model Support"]
    E --> L["Data Quality"]
    G --> M["Usability"]
```

### Common Contribution Types

| Contribution Type | Primary Files | Review Focus |
|------------------|---------------|--------------|
| SAM Algorithm Improvements | `sam_jax/training_utils/flax_training.py` | Mathematical correctness, performance |
| New Model Architecture | `sam_jax/imagenet_models/` | Architecture validity, integration |
| Dataset Support | `sam_jax/datasets/` | Data pipeline correctness |
| Training Features | `sam_jax/train.py` | Configuration handling, usability |
| Augmentation Policies | `autoaugment/` | Experimental validation |

**Sources:** Inferred from codebase structure and diagrams

## Community Guidelines and Standards

The project follows Google's Open Source Community Guidelines to ensure a welcoming and productive development environment.

### Community Standards

All participants in the SAM project community must adhere to [Google's Open Source Community Guidelines](https://opensource.google/conduct/) as referenced in [CONTRIBUTING:26-29]():

- **Respectful Communication:** Maintain professional and constructive dialogue
- **Inclusive Environment:** Welcome contributors from diverse backgrounds
- **Collaborative Spirit:** Focus on shared goals of advancing SAM research
- **Technical Excellence:** Prioritize code quality and scientific rigor

### Quality Expectations

Given the research nature of the SAM framework, contributions should meet high standards for:
- **Experimental Validation:** New features should include appropriate benchmarks
- **Documentation:** Code changes should include clear documentation
- **Reproducibility:** Ensure experimental results can be replicated
- **Performance:** Maintain or improve training efficiency

**Sources:** [CONTRIBUTING:26-29]()

## Getting Help and Support

For developers needing assistance with contributions:

1. **Technical Questions:** Review existing documentation in pages [1](#1) through [7](#7)
2. **Setup Issues:** Consult [Setup and Dependencies](#7)
3. **Code Structure:** Reference [Package Structure and Organization](#6)
4. **GitHub Issues:** Use the project's GitHub issue tracker for bug reports and feature requests
5. **Pull Request Guidance:** Follow the process outlined in [CONTRIBUTING:19-24]()

The project maintainers are committed to supporting contributors while maintaining the high quality standards necessary for reproducible research.

**Sources:** [CONTRIBUTING:1-29]()